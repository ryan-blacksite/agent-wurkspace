import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { SqliteOfficeStorage, createOfficeServer } from "../src/server.ts";

type Schema = {
  $ref?: string; oneOf?: Schema[]; type?: string | string[]; enum?: unknown[]; minimum?: number; maximum?: number;
  $defs?: Record<string, Schema>;
  minLength?: number; pattern?: string; format?: string; minItems?: number; maxItems?: number; items?: Schema;
  required?: string[]; properties?: Record<string, Schema>; additionalProperties?: boolean;
};
const schema = JSON.parse(readFileSync(new URL("../../contract/office-state.schema.json", import.meta.url), "utf8")) as Schema;
function validate(value: unknown, rule: Schema = schema, path = "$", root: Schema = schema): void {
  if (rule.$ref) {
    const target = (rule.$ref as string).split("/").slice(1).map((part) => part.replaceAll("~1", "/").replaceAll("~0", "~"))
      .reduce<Record<string, unknown>>((current, key) => current[key] as Record<string, unknown>, root as unknown as Record<string, unknown>) as Schema;
    validate(value, target, path, root); return;
  }
  if (rule.oneOf) {
    const matches = rule.oneOf.filter((candidate) => { try { validate(value, candidate, path, root); return true; } catch { return false; } });
    assert.equal(matches.length, 1, `${path} must match exactly one schema alternative`); return;
  }
  if (rule.type) {
    const types = Array.isArray(rule.type) ? rule.type : [rule.type];
    const actual = value === null ? "null" : Array.isArray(value) ? "array" : typeof value === "number" && Number.isInteger(value) ? "integer" : typeof value;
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
    if (rule.format === "uri-reference") { try { new URL(value, "https://schema.invalid"); } catch { assert.fail(`${path} invalid uri-reference`); } }
  }
  if (Array.isArray(value)) {
    if (rule.minItems !== undefined) assert.ok(value.length >= rule.minItems, `${path} too few items`);
    if (rule.maxItems !== undefined) assert.ok(value.length <= rule.maxItems, `${path} too many items`);
    if (rule.items) value.forEach((item, index) => validate(item, rule.items, `${path}[${index}]`, root));
  }
  if (value !== null && typeof value === "object" && !Array.isArray(value)) {
    for (const key of rule.required ?? []) assert.ok(key in value, `${path}.${key} required`);
    for (const [key, child] of Object.entries(value)) {
      const properties = rule.properties;
      if (properties?.[key]) validate(child, properties[key], `${path}.${key}`, root);
      else assert.ok(rule.additionalProperties !== false, `${path}.${key} is not allowed`);
    }
  }
}

async function withServer<T>(fn: (base: string, dbPath: string) => Promise<T>): Promise<T> {
  const directory = mkdtempSync(join(tmpdir(), "office-service-"));
  const dbPath = join(directory, "office.sqlite");
  const server = createOfficeServer(new SqliteOfficeStorage(dbPath));
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  assert.ok(address && typeof address === "object");
  try { return await fn(`http://127.0.0.1:${address.port}`, dbPath); }
  finally {
    await new Promise<void>((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
    rmSync(directory, { recursive: true, force: true });
  }
}

test("floor responses conform to the shared contract", async () => withServer(async (base) => {
  const allResponse = await fetch(`${base}/v1/floor`);
  assert.equal(allResponse.status, 200);
  validate(await allResponse.json());
  const floorResponse = await fetch(`${base}/v1/floor?floor=1`);
  validate(await floorResponse.json());
  assert.equal((await fetch(`${base}/v1/floor?floor=6`)).status, 400);
}));

test("concurrent mail deliveries each persist and increment unread_mail", async () => withServer(async (base) => {
  const deliveries = await Promise.all(Array.from({ length: 10 }, (_, index) => fetch(`${base}/v1/mail`, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ to: "kori", subject: `Message ${index}`, body: "hello", files: [`${index}.txt`] }),
  })));
  assert.ok(deliveries.every((response) => response.status === 201));
  const floor = await (await fetch(`${base}/v1/floor?floor=1`)).json();
  const kori = floor.offices.find((office: { agent_id: string }) => office.agent_id === "kori");
  validate({ floors: [{ floor: 1, rooms: [], offices: [kori] }] });
  assert.equal(kori.unread_mail, 10);
}));
