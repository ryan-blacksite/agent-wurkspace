// Hosted Office Service (AWK-5): the HTTP side of the "office" Supabase Edge Function.
// Runtime-neutral on purpose (no Deno or Node globals), so CI tests it under Node with a fake store and
// index.ts runs it on Supabase with Postgres. All data rules live in SQL (supabase/migrations/*_office.sql).
//
// Routes (all JSON; every route but /v1/health needs the header x-office-key: <machine key>):
//   GET  /v1/health                       -> { ok: true }
//   GET  /v1/floor[?floor=n]              -> contract floors (same shape as the local service)
//   GET  /v1/stream                       -> server-sent events, replay from Last-Event-ID or ?after=
//   POST /v1/heartbeat {agent_id,status}  -> office (lights it for 5 minutes; reading mail is what moves an agent over)
//   POST /v1/mail {from,to,subject,body,need?,files?,machine?}
//                                         -> { mail_id, unread_mail, github_inbox, github_mention, webhooks }
//   GET  /v1/mail?agent=a&wait=25[&machine=pc|mac]
//                                         -> { mail: [...] } long-poll: answers as soon as mail is waiting;
//                                            machine leaves out letters tagged for the other machine
//   POST /v1/mail/ack {agent, mail_ids}   -> { acked }
//   POST /v1/doorbells {agent, url}       -> { ok } adds a webhook doorbell (https only)
//   GET  /v1/offices                      -> { offices: [{agent_id,name,role,status,last_polled,github_inbox}] }
//   GET  /v1/conversation?me=a&with=b     -> { mail: [...] } every letter between a and b, oldest first
//   GET  /v1/thread?me=a&tag=t            -> { mail: [...] } letters to or from a whose subject holds [t]
//   POST /v1/enroll {key_hash,label}      -> { requested } no key needed: asks Bridget to approve a browser key
// Every response carries CORS headers so the chat dashboard can call the service from a browser.
// A key may only act for the agents listed with it (office.keys.agents); "*" means any agent.

export type OfficeStatus = "offline" | "idle" | "working" | "waiting";
export const STATUSES: readonly OfficeStatus[] = ["offline", "idle", "working", "waiting"];

export type Letter = {
  mail_id: string; recipient: string; sender: string; subject: string; need: string | null; body: string;
  files: string[]; machine: string | null; delivered_at: string;
};
export type Delivery = {
  mail_id: string; unread_mail: number; on_office: boolean;
  github_inbox: number | null; github_mention: string | null; webhooks: string[];
};
export type StreamEventRow = { id: number; type: string; occurred_at: string; data: unknown };

export interface OfficeStore {
  keyAgents(keyHash: string): Promise<string[] | null>;
  floor(): Promise<{ floors: unknown[] }>;
  heartbeat(agent: string, status: OfficeStatus | null): Promise<unknown | null>;
  deliver(input: { from: string; to: string; subject: string; body: string; need: string | null; files: string[]; machine: string | null }): Promise<Delivery>;
  inbox(agent: string, limit: number, machine: "pc" | "mac" | null): Promise<Letter[]>;
  ack(agent: string, ids: string[]): Promise<number>;
  eventsAfter(id: number, limit: number): Promise<StreamEventRow[]>;
  lastEventId(): Promise<number>;
  addDoorbell(agent: string, url: string): Promise<void>;
  knownAgent(agent: string): Promise<boolean>;
  listOffices?(): Promise<unknown[]>;
  conversation?(me: string, other: string, limit: number): Promise<Letter[]>;
  taggedThread?(me: string, tag: string, limit: number): Promise<Letter[]>;
  requestKey?(hash: string, label: string): Promise<boolean>;
}

export type AppOptions = {
  store: OfficeStore;
  /** Ring a webhook doorbell. Failures are swallowed: the letter is already delivered. */
  ring?: (url: string, payload: unknown) => Promise<void>;
  sleep?: (ms: number) => Promise<void>;
  now?: () => number;
  /** Long-poll and stream limits, shortened in tests. */
  maxWaitSeconds?: number;
  pollMs?: number;
  streamSeconds?: number;
};

export const CORS: Record<string, string> = {
  "access-control-allow-origin": "*",
  "access-control-allow-methods": "GET, POST, OPTIONS",
  "access-control-allow-headers": "x-office-key, content-type, last-event-id",
  "access-control-max-age": "86400",
};

const json = (status: number, value: unknown): Response =>
  new Response(JSON.stringify(value), { status, headers: { "content-type": "application/json; charset=utf-8", ...CORS } });

const AGENT_ID = /^[a-z][a-z0-9_-]{0,31}$/;
const TAG = /^[a-z0-9-]{4,40}$/;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export async function sha256Hex(text: string): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
}

async function readJson(req: Request): Promise<Record<string, unknown> | null> {
  const text = await req.text();
  if (text.length > 200_000) return null;
  try {
    const value: unknown = JSON.parse(text || "{}");
    return value !== null && typeof value === "object" && !Array.isArray(value) ? value as Record<string, unknown> : null;
  } catch { return null; }
}

const str = (v: unknown, max: number): string | null =>
  typeof v === "string" && v.trim().length > 0 && v.length <= max ? v : null;

export function createOfficeApp(options: AppOptions) {
  const { store } = options;
  const sleep = options.sleep ?? ((ms: number) => new Promise<void>((r) => setTimeout(r, ms)));
  const now = options.now ?? (() => Date.now());
  const maxWait = options.maxWaitSeconds ?? 25;
  const pollMs = options.pollMs ?? 1500;
  const streamSeconds = options.streamSeconds ?? 120;
  const ring = options.ring ?? (async () => {});

  async function allowed(req: Request): Promise<string[] | null> {
    const key = req.headers.get("x-office-key");
    if (!key || key.length < 32 || key.length > 256) return null;
    return store.keyAgents(await sha256Hex(key));
  }
  const mayActFor = (agents: string[], agent: string) => agents.includes("*") || agents.includes(agent);

  function stream(req: Request, url: URL): Response {
    const fromHeader = Number(req.headers.get("last-event-id") ?? url.searchParams.get("after") ?? NaN);
    const encoder = new TextEncoder();
    let closed = false;
    const body = new ReadableStream<Uint8Array>({
      async start(controller) {
        const send = (text: string) => { if (!closed) controller.enqueue(encoder.encode(text)); };
        let after = Number.isInteger(fromHeader) && fromHeader >= 0 ? fromHeader : await store.lastEventId();
        send(`retry: 2000\n: office stream from ${after}\n\n`);
        const until = now() + streamSeconds * 1000;
        while (!closed && now() < until) {
          for (const event of await store.eventsAfter(after, 100)) {
            after = event.id;
            send(`id: ${event.id}\nevent: ${event.type}\ndata: ${JSON.stringify({ type: event.type, occurred_at: event.occurred_at, data: event.data })}\n\n`);
          }
          send(": keep-alive\n\n");
          await sleep(pollMs);
        }
        if (!closed) { closed = true; controller.close(); }
      },
      cancel() { closed = true; },
    });
    return new Response(body, { status: 200, headers: { "content-type": "text/event-stream", "cache-control": "no-cache", ...CORS } });
  }

  return async function handle(req: Request): Promise<Response> {
    const url = new URL(req.url);
    // Supabase serves the function at /functions/v1/office/...; locally it may be mounted at the root.
    const path = url.pathname.replace(/^.*?\/office(?=\/v1\/)/, "").replace(/^\/functions\/v1/, "");
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
    if (req.method === "GET" && path === "/v1/health") return json(200, { ok: true });

    if (req.method === "POST" && path === "/v1/enroll") {
      const v = await readJson(req);
      const hash = v && typeof v.key_hash === "string" && /^[0-9a-f]{64}$/.test(v.key_hash) ? v.key_hash : null;
      const label = (v && str(v.label, 60)) ?? "dashboard";
      if (!hash || !store.requestKey) return json(400, { error: "invalid_enroll" });
      return json(200, { requested: await store.requestKey(hash, label) });
    }

    const agents = await allowed(req);
    if (!agents) return json(401, { error: "unknown_key" });

    if (req.method === "GET" && path === "/v1/floor") {
      const all = await store.floor();
      const raw = url.searchParams.get("floor");
      if (raw === null) return json(200, all);
      const n = Number(raw);
      if (!Number.isInteger(n) || n < 1 || n > 5) return json(400, { error: "invalid_floor" });
      return json(200, all.floors[n - 1]);
    }

    if (req.method === "GET" && path === "/v1/stream") return stream(req, url);

    if (req.method === "POST" && path === "/v1/heartbeat") {
      const value = await readJson(req);
      const agent = value && str(value.agent_id, 32);
      const status = value?.status ?? null;
      if (!agent || (status !== null && !STATUSES.includes(status as OfficeStatus))) return json(400, { error: "invalid_heartbeat" });
      if (!mayActFor(agents, agent)) return json(403, { error: "not_your_office" });
      const office = await store.heartbeat(agent, status as OfficeStatus | null);
      return office ? json(200, office) : json(404, { error: "unknown_office" });
    }

    if (req.method === "POST" && path === "/v1/mail") {
      const v = await readJson(req);
      const from = v && str(v.from, 32);
      const to = v && str(v.to, 32);
      const subject = v && str(v.subject, 300);
      const body = v && str(v.body, 100_000);
      const need = v && v.need !== undefined && v.need !== null ? str(v.need, 300) : null;
      const files = v?.files ?? [];
      const machine = v?.machine ?? null;
      if (!v || !from || !to || !subject || !body || !AGENT_ID.test(from) || !AGENT_ID.test(to) ||
          (v.need !== undefined && v.need !== null && need === null) ||
          !Array.isArray(files) || files.some((f) => typeof f !== "string") ||
          (machine !== null && !["pc", "mac", "either"].includes(machine as string))) {
        return json(400, { error: "invalid_mail" });
      }
      if (!mayActFor(agents, from)) return json(403, { error: "not_your_office" });
      if (!(await store.knownAgent(to)) || !(await store.knownAgent(from))) return json(404, { error: "unknown_office" });
      const delivery = await store.deliver({ from, to, subject, body, need, files: files as string[], machine: machine as string | null });
      await Promise.all(delivery.webhooks.map((hook) =>
        ring(hook, { to, from, mail_id: delivery.mail_id, subject, need }).catch(() => undefined)));
      return json(201, delivery);
    }

    if (req.method === "GET" && path === "/v1/mail") {
      const agent = url.searchParams.get("agent") ?? "";
      if (!AGENT_ID.test(agent)) return json(400, { error: "invalid_agent" });
      if (!mayActFor(agents, agent)) return json(403, { error: "not_your_office" });
      const machine = url.searchParams.get("machine");
      if (machine !== null && machine !== "pc" && machine !== "mac") return json(400, { error: "invalid_machine" });
      const wait = Math.max(0, Math.min(maxWait, Number(url.searchParams.get("wait") ?? 0) || 0));
      const until = now() + wait * 1000;
      for (;;) {
        const mail = await store.inbox(agent, 20, machine);
        if (mail.length > 0 || now() >= until) return json(200, { mail });
        await sleep(pollMs);
      }
    }

    if (req.method === "POST" && path === "/v1/mail/ack") {
      const v = await readJson(req);
      const agent = v && str(v.agent, 32);
      const ids = v?.mail_ids;
      if (!agent || !Array.isArray(ids) || ids.length === 0 || ids.length > 100 || ids.some((id) => typeof id !== "string" || !UUID.test(id))) {
        return json(400, { error: "invalid_ack" });
      }
      if (!mayActFor(agents, agent)) return json(403, { error: "not_your_office" });
      return json(200, { acked: await store.ack(agent, ids as string[]) });
    }

    if (req.method === "GET" && path === "/v1/offices" && store.listOffices) {
      return json(200, { offices: await store.listOffices() });
    }

    if (req.method === "GET" && (path === "/v1/conversation" || path === "/v1/thread")) {
      const me = url.searchParams.get("me") ?? "";
      if (!AGENT_ID.test(me)) return json(400, { error: "invalid_agent" });
      if (!mayActFor(agents, me)) return json(403, { error: "not_your_office" });
      const limit = Math.max(1, Math.min(300, Number(url.searchParams.get("limit") ?? 150) || 150));
      if (path === "/v1/conversation") {
        const other = url.searchParams.get("with") ?? "";
        if (!AGENT_ID.test(other) || !store.conversation) return json(400, { error: "invalid_agent" });
        return json(200, { mail: await store.conversation(me, other, limit) });
      }
      const tag = url.searchParams.get("tag") ?? "";
      if (!TAG.test(tag) || !store.taggedThread) return json(400, { error: "invalid_tag" });
      return json(200, { mail: await store.taggedThread(me, tag, limit) });
    }

    if (req.method === "POST" && path === "/v1/doorbells") {
      const v = await readJson(req);
      const agent = v && str(v.agent, 32);
      const hook = v && str(v.url, 500);
      if (!agent || !hook || !/^https:\/\/[^\s]+$/.test(hook)) return json(400, { error: "invalid_doorbell" });
      if (!mayActFor(agents, agent)) return json(403, { error: "not_your_office" });
      await store.addDoorbell(agent, hook);
      return json(200, { ok: true });
    }

    return json(404, { error: "not_found" });
  };
}
