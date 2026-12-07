// The hosted office's SQL (AWK-5) run against a real Postgres: the migration applies, mail flows, and what
// office.floor() and office.events return matches contract/office-state.schema.json.
// Uses OFFICE_PG_URL when set; otherwise starts a throwaway Postgres if its binaries are installed
// (GitHub's Ubuntu runners have them); otherwise skips.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const root = new URL("..", import.meta.url).pathname;
const migration = join(root, "supabase/migrations/20261207050000_office.sql");
const schema = JSON.parse(readFileSync(join(root, "contract/office-state.schema.json"), "utf8"));

function validate(value, rule = schema, path = "$") {
  if (rule.$ref) return validate(value, rule.$ref.split("/").slice(1).reduce((o, k) => o[k], schema), path);
  if (rule.oneOf) {
    const hits = rule.oneOf.filter((c) => { try { validate(value, c, path); return true; } catch { return false; } });
    if (hits.length !== 1) {
      for (const c of rule.oneOf) validate(value, c, path);   // throws the first real reason
      assert.fail(`${path} matches ${hits.length} alternatives`);
    }
    return;
  }
  if (rule.type) {
    const types = [rule.type].flat();
    const actual = value === null ? "null" : Array.isArray(value) ? "array" : Number.isInteger(value) ? "integer" : typeof value;
    assert.ok(types.includes(actual) || (actual === "integer" && types.includes("number")), `${path} expected ${types}, got ${actual}`);
  }
  if (rule.enum) assert.ok(rule.enum.includes(value), `${path} is outside enum`);
  if (typeof value === "number") {
    if (rule.minimum !== undefined) assert.ok(value >= rule.minimum, `${path} below minimum`);
    if (rule.maximum !== undefined) assert.ok(value <= rule.maximum, `${path} above maximum`);
  }
  if (typeof value === "string") {
    if (rule.minLength !== undefined) assert.ok(value.length >= rule.minLength, `${path} too short`);
    if (rule.pattern) assert.match(value, new RegExp(rule.pattern), `${path} pattern mismatch`);
    if (rule.format === "date-time") assert.ok(Number.isFinite(Date.parse(value)), `${path} invalid date-time`);
  }
  if (Array.isArray(value)) {
    if (rule.minItems !== undefined) assert.ok(value.length >= rule.minItems, `${path} too few items`);
    if (rule.maxItems !== undefined) assert.ok(value.length <= rule.maxItems, `${path} too many items`);
    if (rule.items) value.forEach((v, i) => validate(v, rule.items, `${path}[${i}]`));
  }
  if (value !== null && typeof value === "object" && !Array.isArray(value)) {
    for (const key of rule.required ?? []) assert.ok(key in value, `${path}.${key} required`);
    for (const [key, child] of Object.entries(value)) {
      if (rule.properties?.[key]) validate(child, rule.properties[key], `${path}.${key}`);
      else assert.ok(rule.additionalProperties !== false, `${path}.${key} is not allowed`);
    }
  }
}

function startPostgres() {
  if (process.env.OFFICE_PG_URL) return { url: process.env.OFFICE_PG_URL, stop() {} };
  if (process.getuid?.() === 0) return null;   // initdb refuses to run as root
  const base = "/usr/lib/postgresql";
  const version = existsSync(base) ? readdirSync(base).sort((a, b) => Number(b) - Number(a))[0] : null;
  const bin = version && join(base, version, "bin");
  if (!bin || !existsSync(join(bin, "initdb")) || spawnSync("psql", ["--version"]).status !== 0) return null;
  const dir = mkdtempSync(join(tmpdir(), "office-pg-"));
  execFileSync(join(bin, "initdb"), ["-D", join(dir, "data"), "-A", "trust", "-U", "postgres"], { stdio: "ignore" });
  const port = String(40000 + Math.floor(Math.random() * 20000));
  execFileSync(join(bin, "pg_ctl"), ["-D", join(dir, "data"), "-o", `-k ${dir} -p ${port} -c listen_addresses=`, "-l", join(dir, "log"), "-w", "start"], { stdio: "ignore" });
  return {
    url: `postgresql://postgres@/postgres?host=${dir}&port=${port}`,
    stop: () => execFileSync(join(bin, "pg_ctl"), ["-D", join(dir, "data"), "-m", "immediate", "stop"], { stdio: "ignore" }),
  };
}

const pg = startPostgres();
const psql = (args) => execFileSync("psql", [pg.url, "-v", "ON_ERROR_STOP=1", "-qAt", ...args], { encoding: "utf8" }).trim();
const sql = (query) => psql(["-c", query]);
const json = (query) => { const out = sql(query); return out === "" ? null : JSON.parse(out); };

test("hosted office SQL against Postgres", { skip: pg ? false : "no Postgres here" }, async (t) => {
  t.after(() => pg.stop());
  sql("drop schema if exists office cascade");
  sql("do $$ begin create role anon; exception when duplicate_object then null; end $$;" +
      "do $$ begin create role authenticated; exception when duplicate_object then null; end $$;");
  psql(["-f", migration]);

  await t.test("floor() matches the contract, with every agent seeded on floors 1 and 2", () => {
    const floor = json("select office.floor()");
    validate(floor);
    const ids = floor.floors.flatMap((f) => f.offices.map((o) => o.agent_id));
    for (const id of ["eli", "taylor", "grady", "bridget", "kori", "katrina", "trinity", "alex", "zane", "quinn", "max", "derek", "ryan"]) {
      assert.ok(ids.includes(id), `${id} has an office`);
    }
    assert.equal(floor.floors.length, 5, "all five floors, like the local service");
    assert.deepEqual(floor.floors.map((f) => f.offices.length > 0), [true, true, false, false, false]);
  });

  await t.test("a heartbeat lights the office and moves the agent onto the office", () => {
    const office = json("select office.heartbeat('katrina', 'working')");
    validate(office, { $ref: "#/$defs/office" });
    assert.equal(office.lit, true);
    assert.equal(office.status, "working");
    assert.equal(json("select office.heartbeat('nobody', null)"), null);
  });

  await t.test("mail: delivered, waiting in the inbox, acked once; unmoved agents keep their GitHub inbox", () => {
    const toKatrina = json("select office.deliver('eli', 'katrina', 'Sofa', 'Finish it.', 'reply with the PR link', '[]'::jsonb, 'mac', 'http')");
    assert.deepEqual([toKatrina.unread_mail, toKatrina.on_office, toKatrina.github_inbox], [1, true, null]);
    const toGrady = json("select office.deliver('katrina', 'grady', 'FYI', 'Shipped.', null, '[]'::jsonb, null, 'http')");
    assert.deepEqual([toGrady.on_office, toGrady.github_inbox], [false, 3]);
    assert.equal(json("select office.deliver('eli', 'bridget', 'x', 'y', null, '[]'::jsonb, null, 'http')").github_mention, "@claude");
    const id = sql("select mail_id from office.inbox('katrina', 20)");
    assert.match(id, /^[0-9a-f-]{36}$/);
    assert.equal(sql(`select office.ack('katrina', array['${id}']::uuid[])`), "1");
    assert.equal(sql(`select office.ack('katrina', array['${id}']::uuid[])`), "0");
    assert.equal(sql("select count(*) from office.inbox('katrina', 20)"), "0");
    assert.equal(sql(`select office.ack('grady', array['${id}']::uuid[])`), "0", "nobody acks someone else's mail");
  });

  await t.test("every stream event matches the contract", () => {
    const events = json("select coalesce(jsonb_agg(jsonb_build_object('type', type, 'occurred_at', to_char(occurred_at at time zone 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"'), 'data', data) order by id), '[]') from office.events");
    assert.ok(events.length >= 4);
    for (const event of events) validate(event, { $ref: "#/$defs/streamEvent" });
  });

  await t.test("machine keys: only a stored hash works, and a revoked key stops working", () => {
    const hash = "a".repeat(64);
    sql(`insert into office.keys (key_hash, label, agents) values ('${hash}', 'test', array['katrina'])`);
    assert.deepEqual(json(`select to_jsonb(office.key_agents('${hash}'))`), ["katrina"]);
    sql(`update office.keys set revoked_at = now() where key_hash = '${hash}'`);
    assert.equal(json(`select to_jsonb(office.key_agents('${hash}'))`), null);
  });

  await t.test("anon and authenticated can't read any office table", () => {
    for (const role of ["anon", "authenticated"]) {
      const result = spawnSync("psql", [pg.url, "-qAt", "-c", `set role ${role}; select count(*) from office.mail`], { encoding: "utf8" });
      assert.match(result.stderr, /permission denied/);
    }
  });
});
