#!/usr/bin/env node
// Flip one office's lights for testing (AWK-7): posts a heartbeat with a status and prints the office back.
//
//   node service/mock/flip.mjs <agent_id> <offline|idle|working|waiting>
//
// Talks to OFFICE_SERVICE_URL (default http://127.0.0.1:3000, the local service). For the hosted office, set
// OFFICE_SERVICE_URL to its https address and OFFICE_KEY_FILE to this machine's key file; the key is sent as the
// x-office-key header and never printed.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const STATUSES = ["offline", "idle", "working", "waiting"];

export async function flip(agentId, status, { baseUrl = "http://127.0.0.1:3000", key = null, fetchImpl = globalThis.fetch } = {}) {
  if (!/^[a-z][a-z0-9_-]{0,31}$/.test(agentId ?? "")) throw new Error(`bad agent id: ${agentId}`);
  if (!STATUSES.includes(status)) throw new Error(`status must be one of ${STATUSES.join(", ")}`);
  const headers = { "content-type": "application/json" };
  if (key) headers["x-office-key"] = key;
  const res = await fetchImpl(`${baseUrl.replace(/\/+$/, "")}/v1/heartbeat`, {
    method: "POST", headers, body: JSON.stringify({ agent_id: agentId, status }),
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`heartbeat failed: ${res.status} ${text}`);
  return JSON.parse(text);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  const [agentId, status] = process.argv.slice(2);
  const keyFile = process.env.OFFICE_KEY_FILE;
  flip(agentId, status, {
    baseUrl: process.env.OFFICE_SERVICE_URL ?? "http://127.0.0.1:3000",
    key: keyFile ? readFileSync(keyFile, "utf8").trim() : null,
  }).then(
    (office) => console.log(JSON.stringify(office, null, 2)),
    (error) => { console.error(error.message); process.exitCode = 1; },
  );
}
