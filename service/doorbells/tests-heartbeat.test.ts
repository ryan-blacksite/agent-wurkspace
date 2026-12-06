import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import {
  HEARTBEAT_MAX_AGE_SECONDS,
  applyHeartbeat,
  isLit,
  recordHeartbeat,
  refreshLit,
  type HeartbeatOffice,
  type HeartbeatStore,
} from "./heartbeat.ts";

const here = dirname(fileURLToPath(import.meta.url));
const candidates = [
  join(here, "..", "..", "contract", "office-state.schema.json"),
  join(here, "..", "..", "..", "contract", "office-state.schema.json"),
];

type SchemaDoc = { [key: string]: SchemaDoc };

function loadSchema(): SchemaDoc | null {
  for (const path of candidates) {
    if (existsSync(path)) return JSON.parse(readFileSync(path, "utf8")) as SchemaDoc;
  }
  return null;
}

function office(lastSeen: string | null, lit: boolean): HeartbeatOffice {
  return { agent_id: "alex", last_seen: lastSeen, lit };
}

function memoryStore(seed: HeartbeatOffice[] = []): HeartbeatStore<HeartbeatOffice> & { saved: number } {
  const map = new Map<string, HeartbeatOffice>();
  for (const o of seed) map.set(o["agent_id"] as string, o);
  const store: HeartbeatStore<HeartbeatOffice> & { saved: number } = {
    saved: 0,
    getOffice: (agentId) => map.get(agentId),
    saveOffice: (next) => {
      store.saved += 1;
      map.set(next["agent_id"] as string, next);
    },
  };
  return store;
}

describe("heartbeat lit rule", () => {
  it("matches the contract 300-second rule", () => {
    assert.equal(HEARTBEAT_MAX_AGE_SECONDS, 300);
    const schema = loadSchema();
    if (schema) {
      assert.equal(schema?.["x-lit-rule"]?.heartbeatMaximumAgeSeconds, 300);
      assert.match(String(schema?.$defs?.office?.properties?.lit?.description ?? ""), /300 seconds/);
    }
  });

  it("is lit only within 300 seconds of last_seen", () => {
    const now = new Date("2026-12-06T10:05:00.000Z");
    assert.equal(isLit(new Date("2026-12-06T10:04:00.000Z").toISOString(), now), true);
    assert.equal(isLit(new Date("2026-12-06T10:00:00.000Z").toISOString(), now), true);
    assert.equal(isLit(new Date("2026-12-06T09:59:59.000Z").toISOString(), now), false);
    assert.equal(isLit(null, now), false);
    assert.equal(isLit("", now), false);
    assert.equal(isLit("not-a-date", now), false);
  });

  it("treats a fresh heartbeat as lit", () => {
    const now = new Date();
    const o = office(null, false);
    applyHeartbeat(o, now);
    assert.ok(typeof o.last_seen === "string");
    assert.equal(o.lit, true);
    assert.equal(isLit(o.last_seen, now), true);
  });

  it("goes dark again after 300 seconds without a heartbeat", () => {
    const at = new Date("2026-12-06T10:00:00.000Z");
    const o = office(at.toISOString(), true);
    assert.equal(refreshLit(o, new Date("2026-12-06T10:04:59.000Z")), true);
    assert.equal(o.lit, true);
    assert.equal(refreshLit(o, new Date("2026-12-06T10:05:01.000Z")), false);
    assert.equal(o.lit, false);
  });

  it("records through Kori's store and fails loudly on unknown offices", () => {
    const store = memoryStore([office(null, false)]);
    const now = new Date("2026-12-06T10:05:00.000Z");
    const saved = recordHeartbeat(store, "alex", now);
    assert.equal(saved.last_seen, now.toISOString());
    assert.equal(saved.lit, true);
    assert.equal(store.saved, 1);
    assert.throws(() => recordHeartbeat(store, "nobody", now), /unknown office/);
    assert.throws(() => recordHeartbeat(store, "", now), /non-empty agent id/);
  });
});
