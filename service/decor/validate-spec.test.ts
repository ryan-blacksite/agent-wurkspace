import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { loadCatalog } from "./catalog.ts";
import { loadDecorSchema, validateDecorSpec } from "./validate-spec.ts";
import { SEEDS_PATH } from "./regenerate.ts";

const catalog = loadCatalog();
const decorSchema = loadDecorSchema();

function validSpec() {
  return {
    decor_id: "decor_test",
    agent_id: "test",
    slots: {
      desk: { piece_id: "kt.furn.desk.standard" },
      wall: { piece_id: "kt.decor.eli.orgchart", color: "#1a2b3c" },
      shelf: null,
      floor: { piece_id: "kt.furn.chair.task" },
      window: null,
    },
  };
}

test("a valid spec passes the schema and catalog checks", () => {
  assert.deepEqual(validateDecorSpec(validSpec(), catalog, decorSchema), []);
});

test("an unknown piece_id is rejected", () => {
  const spec = validSpec();
  spec.slots.desk = { piece_id: "kt.decor.no.such.piece" };
  const errors = validateDecorSpec(spec, catalog, decorSchema);
  assert.equal(errors.length, 1);
  assert.equal(errors[0].path, "slots.desk.piece_id");
  assert.match(errors[0].message, /not in the catalog/);
});

test("a piece placed in a slot it does not fit is rejected", () => {
  const spec = validSpec();
  spec.slots.desk = { piece_id: "kt.decor.globe" }; // a shelf piece on the desk
  const errors = validateDecorSpec(spec, catalog, decorSchema);
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /fits slot "shelf"/);
});

test("schema errors still surface, including a bad color pattern", () => {
  const spec = validSpec();
  spec.slots.wall = { piece_id: "kt.decor.eli.orgchart", color: "red" };
  const errors = validateDecorSpec(spec, catalog, decorSchema);
  assert.ok(errors.length > 0);
  assert.match(errors[0].message, /pattern/);
});

test("an unknown slot name is still rejected", () => {
  const spec = validSpec();
  (spec.slots as Record<string, unknown>).back_wall = null;
  assert.ok(validateDecorSpec(spec, catalog, decorSchema).length > 0);
});

test("every committed seed passes the full check", () => {
  const seeds = JSON.parse(readFileSync(SEEDS_PATH, "utf8")) as { decor_id: string }[];
  for (const seed of seeds) {
    assert.deepEqual(validateDecorSpec(seed, catalog, decorSchema), [], seed.decor_id);
  }
});