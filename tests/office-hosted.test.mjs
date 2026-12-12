// Hosted Office Service (AWK-5): the Edge Function's HTTP rules, run under Node with an in-memory store.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash, randomUUID } from "node:crypto";
import { createOfficeApp, sha256Hex } from "../supabase/functions/office/app.ts";

const KEY = "k".repeat(64);
const OTHER = "o".repeat(64);
const hash = (k) => createHash("sha256").update(k).digest("hex");

function fakeStore() {
  const offices = new Map(["kori", "katrina", "grady"].map((id) => [id, { agent_id: id, status: "offline", unread_mail: 0, on_office: id !== "grady", last_seen: null }]));
  const mail = [];
  const events = [];
  const keys = new Map([[hash(KEY), ["katrina"]], [hash(OTHER), ["kori"]]]);
  const doorbells = [];
  const store = {
    mail, events, doorbells, offices,
    async keyAgents(h) { return keys.get(h) ?? null; },
    async floor() { return { floors: [1, 2, 3, 4, 5].map((floor) => ({ floor, rooms: [], offices: floor === 1 ? [...offices.values()] : [] })) }; },
    async heartbeat(agent, status) {
      const o = offices.get(agent); if (!o) return null;
      Object.assign(o, { status: status ?? o.status, last_seen: new Date().toISOString() });
      events.push({ id: events.length + 1, type: "office.updated", occurred_at: new Date().toISOString(), data: { office: o } });
      return o;
    },
    async deliver(input) {
      const letter = { mail_id: randomUUID(), recipient: input.to, sender: input.from, subject: input.subject, need: input.need, body: input.body, files: input.files, machine: input.machine, delivered_at: new Date().toISOString(), read_at: null };
      mail.push(letter);
      const o = offices.get(input.to); o.unread_mail++;
      events.push({ id: events.length + 1, type: "mail.delivered", occurred_at: letter.delivered_at, data: { agent_id: input.to, unread_mail: o.unread_mail, mail_id: letter.mail_id } });
      return { mail_id: letter.mail_id, unread_mail: o.unread_mail, on_office: o.on_office, github_inbox: o.on_office ? null : 3, github_mention: null, webhooks: doorbells.filter((d) => d.agent === input.to).map((d) => d.url) };
    },
    async inbox(agent, limit, machine) {
      if (offices.has(agent)) offices.get(agent).on_office = true;
      return mail.filter((m) => m.recipient === agent && !m.read_at && (!machine || !m.machine || m.machine === "either" || m.machine === machine)).slice(0, limit);
    },
    async ack(agent, ids) { let n = 0; for (const m of mail) if (m.recipient === agent && ids.includes(m.mail_id) && !m.read_at) { m.read_at = 1; n++; } offices.get(agent).unread_mail -= n; return n; },
    async eventsAfter(id, limit) { return events.filter((e) => e.id > id).slice(0, limit); },
    async lastEventId() { return events.length; },
    async addDoorbell(agent, url) { doorbells.push({ agent, url }); },
    async knownAgent(agent) { return offices.has(agent); },
    requests: [],
    async conversation(me, other, limit) { return mail.filter((m) => (m.sender === me && m.recipient === other) || (m.sender === other && m.recipient === me)).slice(-limit); },
    async taggedThread(me, tag, limit) { return mail.filter((m) => (m.sender === me || m.recipient === me) && m.subject.includes(`[${tag}]`)).slice(-limit); },
    async requestKey(h) { this.requests.push(h); return true; },
    async listOffices() { return [...offices.values()]; },
  };
  return store;
}

function setup(extra = {}) {
  const store = fakeStore();
  let clock = 0;
  const rung = [];
  const app = createOfficeApp({ store, sleep: async (ms) => { clock += ms; }, now: () => clock, pollMs: 1000, maxWaitSeconds: 5, streamSeconds: 2, ring: async (url, payload) => { rung.push({ url, payload }); }, ...extra });
  const call = (method, path, { key = KEY, body, headers = {} } = {}) => app(new Request(`https://x.supabase.co/functions/v1/office${path}`, {
    method, headers: { ...(key ? { "x-office-key": key } : {}), ...(body ? { "content-type": "application/json" } : {}), ...headers },
    body: body ? JSON.stringify(body) : undefined,
  }));
  return { store, call, rung };
}

test("health needs no key, everything else does", async () => {
  const { call } = setup();
  assert.equal((await call("GET", "/v1/health", { key: null })).status, 200);
  assert.equal((await call("GET", "/v1/floor", { key: null })).status, 401);
  assert.equal((await call("GET", "/v1/floor", { key: "z".repeat(64) })).status, 401);
  assert.equal((await call("GET", "/v1/floor")).status, 200);
});

test("sha256Hex matches node's hash", async () => {
  assert.equal(await sha256Hex(KEY), hash(KEY));
});

test("a key only acts for its own agents", async () => {
  const { call } = setup();
  assert.equal((await call("POST", "/v1/heartbeat", { body: { agent_id: "kori", status: "idle" } })).status, 403);
  assert.equal((await call("POST", "/v1/mail", { body: { from: "kori", to: "katrina", subject: "s", body: "b" } })).status, 403);
  assert.equal((await call("GET", "/v1/mail?agent=kori")).status, 403);
});

test("heartbeat lights the office and rejects a bad status", async () => {
  const { call, store } = setup();
  assert.equal((await call("POST", "/v1/heartbeat", { body: { agent_id: "katrina", status: "dancing" } })).status, 400);
  const res = await call("POST", "/v1/heartbeat", { body: { agent_id: "katrina", status: "working" } });
  assert.equal(res.status, 200);
  assert.equal(store.offices.get("katrina").status, "working");
});

test("mail goes in, long-poll hands it out, ack clears it", async () => {
  const { call } = setup();
  const sent = await call("POST", "/v1/mail", { key: OTHER, body: { from: "kori", to: "katrina", subject: "Sofa", body: "Hi", need: "reply" } });
  assert.equal(sent.status, 201);
  const { mail_id } = await sent.json();
  const got = await (await call("GET", "/v1/mail?agent=katrina&wait=5")).json();
  assert.equal(got.mail.length, 1);
  assert.equal(got.mail[0].mail_id, mail_id);
  assert.equal((await (await call("POST", "/v1/mail/ack", { body: { agent: "katrina", mail_ids: [mail_id] } })).json()).acked, 1);
  const empty = await (await call("GET", "/v1/mail?agent=katrina&wait=5")).json();
  assert.deepEqual(empty.mail, []);
});

test("long-poll waits for mail that arrives while it waits", async () => {
  const store = fakeStore();
  let clock = 0;
  const app = createOfficeApp({ store, now: () => clock, pollMs: 1000, maxWaitSeconds: 25,
    sleep: async (ms) => { clock += ms; if (clock === 3000) await store.deliver({ from: "kori", to: "katrina", subject: "s", body: "b", need: null, files: [], machine: null }); } });
  const res = await app(new Request("https://x/functions/v1/office/v1/mail?agent=katrina&wait=25", { headers: { "x-office-key": KEY } }));
  const { mail } = await res.json();
  assert.equal(mail.length, 1);
  assert.equal(clock, 3000);
});

test("bad mail is refused; unknown recipient is 404", async () => {
  const { call } = setup();
  assert.equal((await call("POST", "/v1/mail", { body: { from: "katrina", to: "kori", subject: "", body: "b" } })).status, 400);
  assert.equal((await call("POST", "/v1/mail", { body: { from: "katrina", to: "kori", subject: "s", body: "b", machine: "phone" } })).status, 400);
  assert.equal((await call("POST", "/v1/mail", { body: { from: "katrina", to: "nobody", subject: "s", body: "b" } })).status, 404);
});

test("a recipient not on the office comes back with its GitHub inbox to ring", async () => {
  const { call } = setup();
  const res = await (await call("POST", "/v1/mail", { body: { from: "katrina", to: "grady", subject: "s", body: "b" } })).json();
  assert.equal(res.github_inbox, 3);
});

test("the mail query can leave out letters tagged for the other machine", async () => {
  const { call } = setup();
  await call("POST", "/v1/mail", { body: { from: "katrina", to: "kori", subject: "For the PC", body: "b", machine: "pc" } });
  await call("POST", "/v1/mail", { body: { from: "katrina", to: "kori", subject: "For the Mac", body: "b", machine: "mac" } });
  await call("POST", "/v1/mail", { body: { from: "katrina", to: "kori", subject: "Anywhere", body: "b" } });
  const subjects = async (q) => (await (await call("GET", `/v1/mail?agent=kori${q}`, { key: OTHER })).json()).mail.map((m) => m.subject);
  assert.deepEqual(await subjects("&machine=mac"), ["For the Mac", "Anywhere"]);
  assert.deepEqual(await subjects(""), ["For the PC", "For the Mac", "Anywhere"]);
  assert.equal((await call("GET", "/v1/mail?agent=kori&machine=phone", { key: OTHER })).status, 400);
});

test("webhook doorbells ring on delivery, https only", async () => {
  const { call, rung } = setup();
  assert.equal((await call("POST", "/v1/doorbells", { key: OTHER, body: { agent: "kori", url: "http://insecure" } })).status, 400);
  assert.equal((await call("POST", "/v1/doorbells", { key: OTHER, body: { agent: "kori", url: "https://hooks.example/kori" } })).status, 200);
  await call("POST", "/v1/mail", { body: { from: "katrina", to: "kori", subject: "Ping", body: "b" } });
  assert.equal(rung.length, 1);
  assert.equal(rung[0].url, "https://hooks.example/kori");
  assert.equal(rung[0].payload.subject, "Ping");
});

test("stream replays events after Last-Event-ID in the SSE wire format", async () => {
  const { call, store } = setup();
  await store.heartbeat("katrina", "idle");
  await store.deliver({ from: "kori", to: "katrina", subject: "s", body: "b", need: null, files: [], machine: null });
  const res = await call("GET", "/v1/stream", { headers: { "last-event-id": "1" } });
  assert.equal(res.headers.get("content-type"), "text/event-stream");
  const text = await res.text();
  assert.match(text, /id: 2\nevent: mail\.delivered\ndata: \{"type":"mail\.delivered"/);
  assert.doesNotMatch(text, /id: 1\n/);
});

test("floor answers one floor or all, and rejects floor 9", async () => {
  const { call } = setup();
  assert.equal((await (await call("GET", "/v1/floor")).json()).floors.length, 5);
  assert.equal((await (await call("GET", "/v1/floor?floor=1")).json()).floor, 1);
  assert.equal((await call("GET", "/v1/floor?floor=9")).status, 400);
});

test("dashboard routes: CORS, offices, conversation both ways, tagged threads, key requests", async () => {
  const { call, store } = setup();
  const pre = await call("OPTIONS", "/v1/conversation", { key: null });
  assert.equal(pre.status, 204);
  assert.match(pre.headers.get("access-control-allow-headers"), /x-office-key/);
  assert.equal((await call("GET", "/v1/health", { key: null })).headers.get("access-control-allow-origin"), "*");
  assert.equal((await (await call("GET", "/v1/offices")).json()).offices.length, 3);
  await call("POST", "/v1/mail", { body: { from: "katrina", to: "kori", subject: "Hi [br-abcd]", body: "one" } });
  await call("POST", "/v1/mail", { key: OTHER, body: { from: "kori", to: "katrina", subject: "Re: Hi [br-abcd]", body: "two" } });
  await call("POST", "/v1/mail", { key: OTHER, body: { from: "kori", to: "grady", subject: "Other", body: "three" } });
  const convo = await (await call("GET", "/v1/conversation?me=katrina&with=kori")).json();
  assert.deepEqual(convo.mail.map((m) => m.body), ["one", "two"]);
  assert.equal((await call("GET", "/v1/conversation?me=kori&with=katrina")).status, 403);
  assert.equal((await (await call("GET", "/v1/thread?me=katrina&tag=br-abcd")).json()).mail.length, 2);
  assert.equal((await call("GET", "/v1/thread?me=katrina&tag=x")).status, 400);
  assert.equal((await call("POST", "/v1/enroll", { key: null, body: { key_hash: "nope" } })).status, 400);
  const ok = await call("POST", "/v1/enroll", { key: null, body: { key_hash: "a".repeat(64), label: "ryan dashboard" } });
  assert.equal(ok.status, 200);
  assert.deepEqual(store.requests, ["a".repeat(64)]);
});
