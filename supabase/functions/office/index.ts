// Supabase Edge Function entrypoint for the hosted Office Service (AWK-5).
// Deploy: supabase functions deploy office --no-verify-jwt   (the function checks its own machine keys)
// Needs the schema from supabase/migrations/*_office.sql. SUPABASE_DB_URL is provided by Supabase.
import postgres from "npm:postgres@3.4.5";
import { createOfficeApp, type Delivery, type Letter, type OfficeStore, type StreamEventRow } from "./app.ts";

declare const Deno: { env: { get(name: string): string | undefined }; serve(handler: (req: Request) => Promise<Response>): void };

const sql = postgres(Deno.env.get("SUPABASE_DB_URL") ?? "", { prepare: false, max: 3 });

const store: OfficeStore = {
  async keyAgents(hash) {
    const [row] = await sql`select office.key_agents(${hash}) as agents`;
    return (row?.agents as string[] | null) ?? null;
  },
  async floor() {
    const [row] = await sql`select office.floor() as floor`;
    return row.floor as { floors: unknown[] };
  },
  async heartbeat(agent, status) {
    const [row] = await sql`select office.heartbeat(${agent}, ${status}) as office`;
    return row?.office ?? null;
  },
  async deliver(input) {
    const [row] = await sql`select office.deliver(${input.from}, ${input.to}, ${input.subject}, ${input.body},
      ${input.need}, ${sql.json(input.files)}, ${input.machine}, 'http') as delivery`;
    return row.delivery as Delivery;
  },
  async inbox(agent, limit, machine) {
    const rows = await sql`select mail_id, recipient, sender, subject, need, body, files, machine, delivered_at
      from office.inbox(${agent}, ${limit}, ${machine})`;
    return rows.map((r) => ({ ...r, delivered_at: new Date(r.delivered_at as string).toISOString() })) as unknown as Letter[];
  },
  async ack(agent, ids) {
    const [row] = await sql`select office.ack(${agent}, ${ids}::uuid[]) as acked`;
    return Number(row.acked);
  },
  async eventsAfter(id, limit) {
    const rows = await sql`select id, type, occurred_at, data from office.events where id > ${id} order by id limit ${limit}`;
    return rows.map((r) => ({ id: Number(r.id), type: String(r.type), occurred_at: new Date(r.occurred_at as string).toISOString(), data: r.data })) as StreamEventRow[];
  },
  async lastEventId() {
    const [row] = await sql`select coalesce(max(id), 0) as id from office.events`;
    return Number(row.id);
  },
  async addDoorbell(agent, url) {
    await sql`insert into office.doorbells (agent_id, url) values (${agent}, ${url}) on conflict do nothing`;
  },
  async listOffices() {
    const rows = await sql`select agent_id, name, role, status, last_polled, github_inbox from office.offices order by agent_id`;
    return rows.map((r) => ({ ...r, last_polled: r.last_polled ? new Date(r.last_polled as string).toISOString() : null }));
  },
  async conversation(me, other, limit) {
    const rows = await sql`select mail_id, recipient, sender, subject, need, body, files, machine, delivered_at, read_at
      from office.conversation(${me}, ${other}, ${limit})`;
    return rows.map((r) => ({ ...r, delivered_at: new Date(r.delivered_at as string).toISOString() })) as unknown as Letter[];
  },
  async taggedThread(me, tag, limit) {
    const rows = await sql`select mail_id, recipient, sender, subject, need, body, files, machine, delivered_at, read_at
      from office.tagged_thread(${me}, ${tag}, ${limit})`;
    return rows.map((r) => ({ ...r, delivered_at: new Date(r.delivered_at as string).toISOString() })) as unknown as Letter[];
  },
  async requestKey(hash, label) {
    const [row] = await sql`select office.request_key(${hash}, ${label}) as ok`;
    return Boolean(row.ok);
  },
  async knownAgent(agent) {
    const [row] = await sql`select exists(select 1 from office.offices where agent_id = ${agent}) as known`;
    return Boolean(row.known);
  },
};

const app = createOfficeApp({
  store,
  ring: async (url, payload) => {
    await fetch(url, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(payload), signal: AbortSignal.timeout(5000) });
  },
});

Deno.serve(app);
