// flip.mjs sends the right heartbeat and prints what comes back (AWK-7).
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { createServer } from "node:http";
import { fileURLToPath } from "node:url";
import { flip } from "./flip.mjs";

async function fakeOffice(handler) {
  const seen = [];
  const server = createServer((req, res) => {
    let body = "";
    req.on("data", (chunk) => { body += chunk; });
    req.on("end", () => {
      seen.push({ method: req.method, url: req.url, headers: req.headers, body: body ? JSON.parse(body) : null });
      const [status, value] = handler(seen.at(-1));
      res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify(value));
    });
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  return { url: `http://127.0.0.1:${server.address().port}`, seen, close: () => new Promise((r) => server.close(r)) };
}

test("posts the agent and status to /v1/heartbeat and returns the office", async () => {
  const office = await fakeOffice((r) => [200, { agent_id: r.body.agent_id, status: r.body.status, lit: true }]);
  try {
    const result = await flip("katrina", "working", { baseUrl: `${office.url}/` });
    assert.deepEqual(result, { agent_id: "katrina", status: "working", lit: true });
    assert.equal(office.seen.length, 1);
    assert.deepEqual([office.seen[0].method, office.seen[0].url], ["POST", "/v1/heartbeat"]);
    assert.deepEqual(office.seen[0].body, { agent_id: "katrina", status: "working" });
    assert.equal(office.seen[0].headers["x-office-key"], undefined);
  } finally { await office.close(); }
});

test("sends the machine key for the hosted office", async () => {
  const office = await fakeOffice(() => [200, { ok: true }]);
  try {
    await flip("max", "idle", { baseUrl: office.url, key: "k".repeat(40) });
    assert.equal(office.seen[0].headers["x-office-key"], "k".repeat(40));
  } finally { await office.close(); }
});

test("rejects a bad status or agent before sending anything, and reports a refused heartbeat", async () => {
  const office = await fakeOffice(() => [404, { error: "unknown_office" }]);
  try {
    await assert.rejects(flip("katrina", "asleep", { baseUrl: office.url }), /status must be one of/);
    await assert.rejects(flip("Not An Id", "idle", { baseUrl: office.url }), /bad agent id/);
    assert.equal(office.seen.length, 0);
    await assert.rejects(flip("nobody", "idle", { baseUrl: office.url }), /404 .*unknown_office/);
  } finally { await office.close(); }
});

test("the command line uses OFFICE_SERVICE_URL and prints the office", async () => {
  const office = await fakeOffice((r) => [200, { agent_id: r.body.agent_id, status: r.body.status }]);
  try {
    const stdout = await new Promise((res, rej) => execFile(process.execPath, [fileURLToPath(new globalThis.URL("./flip.mjs", import.meta.url)), "zane", "waiting"],
      { env: { ...process.env, OFFICE_SERVICE_URL: office.url, OFFICE_KEY_FILE: "" } }, (e, out) => (e ? rej(e) : res(out))));
    assert.deepEqual(JSON.parse(stdout), { agent_id: "zane", status: "waiting" });
  } finally { await office.close(); }
});
