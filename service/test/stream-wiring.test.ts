import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { SqliteOfficeStorage, createOfficeServer } from "../src/server.ts";

async function withServer<T>(fn: (base: string) => Promise<T>): Promise<T> {
  const directory = mkdtempSync(join(tmpdir(), "office-stream-"));
  const server = createOfficeServer(new SqliteOfficeStorage(join(directory, "office.sqlite")));
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  assert.ok(address && typeof address === "object");
  try { return await fn(`http://127.0.0.1:${address.port}`); }
  finally {
    server.closeAllConnections();
    await new Promise<void>((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
    rmSync(directory, { recursive: true, force: true });
  }
}

async function readEvents(base: string, abort: AbortController, count: number, trigger: () => Promise<void>) {
  const response = await fetch(`${base}/v1/stream`, { signal: abort.signal });
  assert.equal(response.status, 200);
  assert.match(response.headers.get("content-type") ?? "", /text\/event-stream/);
  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  await trigger();
  let text = "";
  while ((text.match(/\n\n/g) ?? []).length < count + 1) {
    const { value, done } = await reader.read();
    if (done) break;
    text += decoder.decode(value);
  }
  abort.abort();
  return text.split("\n\n").filter((frame) => frame.includes("event:")).map((frame) => {
    const eventLine = frame.split("\n").find((line) => line.startsWith("event: "));
    const dataLine = frame.split("\n").find((line) => line.startsWith("data: "));
    assert.ok(eventLine && dataLine);
    return { event: eventLine.slice(7), data: JSON.parse(dataLine.slice(6)) };
  });
}

const post = (base: string, path: string, payload: unknown) => fetch(`${base}${path}`, {
  method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(payload),
});
const officeOf = async (base: string, id: string) => {
  const floors = (await (await fetch(`${base}/v1/floor`)).json()).floors as { offices: { agent_id: string; lit: boolean; last_seen: string | null }[] }[];
  return floors.flatMap((floor) => floor.offices).find((office) => office.agent_id === id)!;
};

test("a heartbeat lights an office and the stream sends office.updated", async () => withServer(async (base) => {
  assert.equal((await officeOf(base, "bridget")).lit, false);
  const abort = new AbortController();
  const events = await readEvents(base, abort, 1, async () => {
    const response = await post(base, "/v1/heartbeat", { agent_id: "bridget" });
    assert.equal(response.status, 200);
    const office = await response.json();
    assert.equal(office.lit, true);
    assert.ok(office.last_seen);
  });
  assert.equal(events[0].event, "office.updated");
  assert.equal(events[0].data.type, "office.updated");
  assert.equal(events[0].data.data.office.agent_id, "bridget");
  assert.equal(events[0].data.data.office.lit, true);
  const lit = await officeOf(base, "bridget");
  assert.equal(lit.lit, true);
  assert.notEqual(lit.last_seen, null);
}));

test("heartbeat rejects bad input and unknown offices", async () => withServer(async (base) => {
  assert.equal((await post(base, "/v1/heartbeat", {})).status, 400);
  assert.equal((await post(base, "/v1/heartbeat", { agent_id: "nobody" })).status, 404);
  assert.equal((await post(base, "/v1/heartbeat", { agent_id: "kori", status: "asleep" })).status, 400);
}));

test("mail delivery sends mail.delivered on the stream", async () => withServer(async (base) => {
  const abort = new AbortController();
  const events = await readEvents(base, abort, 1, async () => {
    assert.equal((await post(base, "/v1/mail", { to: "kori", subject: "hi", body: "hello" })).status, 201);
  });
  assert.equal(events[0].event, "mail.delivered");
  assert.equal(events[0].data.data.agent_id, "kori");
  assert.equal(events[0].data.data.unread_mail, 1);
}));

test("a heartbeat can set the office status, and one without a status keeps it", async () => withServer(async (base) => {
  const first = await (await post(base, "/v1/heartbeat", { agent_id: "kori", status: "working" })).json() as { status: string; lit: boolean };
  assert.equal(first.status, "working");
  assert.equal(first.lit, true);
  const second = await (await post(base, "/v1/heartbeat", { agent_id: "kori" })).json() as { status: string };
  assert.equal(second.status, "working");
}));
