import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import { validateAgainstSchema } from "./validate.ts";

const CONTRACT = path.resolve(import.meta.dirname, "..", "..", "contract");
const decorSchema = JSON.parse(readFileSync(path.join(CONTRACT, "decor.schema.json"), "utf8"));
const officeSchema = JSON.parse(readFileSync(path.join(CONTRACT, "office-state.schema.json"), "utf8"));

function paths(errors: { path: string }[]): string[] {
  return errors.map((e) => e.path);
}

test("validator basics: type, required, enum, bounds, pattern, ref, oneOf", () => {
  const schema = {
    type: "object",
    required: ["n"],
    properties: { n: { type: "integer", minimum: 1, maximum: 3 }, s: { type: "string", pattern: "^a" } },
    additionalProperties: false,
  };
  assert.deepEqual(validateAgainstSchema({ n: 2, s: "ab" }, schema), []);
  assert.deepEqual(paths(validateAgainstSchema({ n: 0 }, schema)), ["n"]);
  assert.deepEqual(paths(validateAgainstSchema({ n: 2.5 }, schema)), ["n"]);
  assert.deepEqual(paths(validateAgainstSchema({ n: 2, s: "ba" }, schema)), ["s"]);
  assert.deepEqual(paths(validateAgainstSchema({ n: 2, extra: 1 }, schema)), ["extra"]);
  assert.deepEqual(paths(validateAgainstSchema({ s: "ab" }, schema)), ["n"]);

  const oneOf = { oneOf: [{ type: "string" }, { type: "integer" }] };
  assert.deepEqual(validateAgainstSchema("x", oneOf), []);
  assert.deepEqual(validateAgainstSchema(1, oneOf), []);
  assert.equal(validateAgainstSchema(1.5, oneOf).length, 1);

  const rootSchema = {
    properties: { n: { $ref: "#/$defs/pos" } },
    $defs: { pos: { type: "integer", minimum: 1 } },
  };
  assert.deepEqual(validateAgainstSchema({ n: 2 }, rootSchema), []);
  assert.deepEqual(paths(validateAgainstSchema({ n: -1 }, rootSchema)), ["n"]);
  assert.equal(validateAgainstSchema({ n: 2 }, { $ref: "#/missing" }).length, 1);
});

test("a valid decor spec passes the real contract schema", () => {
  const spec = {
    decor_id: "decor_eli",
    agent_id: "eli",
    slots: {
      desk: { piece_id: "kt.furn.desk.standard" },
      wall: { piece_id: "kt.decor.eli.orgchart", color: "#1a2b3c" },
      shelf: null,
      floor: { piece_id: "kt.furn.chair.task" },
      window: null,
    },
  };
  assert.deepEqual(validateAgainstSchema(spec, decorSchema), []);
});

test("the real decor schema rejects bad specs loudly", () => {
  const base = {
    decor_id: "decor_x",
    agent_id: "x",
    slots: { desk: null, wall: null, shelf: null, floor: null, window: null },
  };
  assert.ok(paths(validateAgainstSchema({ ...base, slots: { ...base.slots, back_wall: null } }, decorSchema)).length > 0);
  assert.ok(validateAgainstSchema({ ...base, decor_id: "" }, decorSchema).length > 0);
  assert.ok(validateAgainstSchema({ agent_id: "x", slots: base.slots }, decorSchema).length > 0);
  assert.ok(validateAgainstSchema({ ...base, extra: 1 }, decorSchema).length > 0);
  assert.ok(
    validateAgainstSchema(
      { ...base, slots: { ...base.slots, desk: { piece_id: "p", color: "red" } } },
      decorSchema,
    ).length > 0,
  );
  assert.ok(validateAgainstSchema({ ...base, slots: { ...base.slots, desk: { color: "#111111" } } }, decorSchema).length > 0);
});

test("a valid floor passes the real office-state schema, both oneOf branches", () => {
  const office = {
    agent_id: "eli",
    name: "Eli",
    role: "CTO",
    status: "working",
    lit: true,
    floor: 1,
    location: { kind: "own_office", location_id: null },
    current_task: { title: "ship", link: null },
    unread_mail: 0,
    last_seen: "2026-12-06T05:00:00Z",
    decor_id: "decor_eli",
    avatar_id: null,
  };
  const floor = { floor: 1, rooms: [], offices: [office] };
  assert.deepEqual(validateAgainstSchema(floor, officeSchema), []);
  const collection = { floors: [floor] };
  assert.deepEqual(validateAgainstSchema(collection, officeSchema), []);
});

test("the real office-state schema rejects broken offices", () => {
  const office = {
    agent_id: "eli",
    name: "Eli",
    role: "CTO",
    status: "working",
    lit: true,
    floor: 1,
    location: { kind: "own_office", location_id: null },
    current_task: null,
    unread_mail: 0,
    last_seen: null,
    decor_id: null,
    avatar_id: null,
  };
  assert.ok(validateAgainstSchema({ floor: 1, rooms: [], offices: [{ ...office, status: "sleeping" }] }, officeSchema).length > 0);
  assert.ok(validateAgainstSchema({ floor: 6, rooms: [], offices: [] }, officeSchema).length > 0);
  assert.ok(validateAgainstSchema({ floor: 1, rooms: [], offices: [{ ...office, lit: "yes" }] }, officeSchema).length > 0);
  assert.ok(validateAgainstSchema({ floor: 1, rooms: [], offices: [{}] }, officeSchema).length > 0);
});