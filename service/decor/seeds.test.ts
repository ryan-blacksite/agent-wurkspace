import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import { loadCatalog } from "./catalog.ts";
import type { DecorSpec } from "./hire.ts";
import { buildDecorSeeds, buildFloorFixture, FIXTURE_PATH, SEEDS_PATH } from "./regenerate.ts";
import { SEED_ROSTER } from "./roster.ts";
import { validateAgainstSchema } from "./validate.ts";

interface FixtureOffice {
  agent_id: string;
  decor_id: string | null;
}
interface FixtureFloor {
  floor: number;
  offices: FixtureOffice[];
}

const CONTRACT = path.resolve(import.meta.dirname, "..", "..", "contract");
const decorSchema = JSON.parse(readFileSync(path.join(CONTRACT, "decor.schema.json"), "utf8"));
const officeSchema = JSON.parse(readFileSync(path.join(CONTRACT, "office-state.schema.json"), "utf8"));

const catalog = loadCatalog();
const seeds = JSON.parse(readFileSync(SEEDS_PATH, "utf8")) as DecorSpec[];
const fixture = JSON.parse(readFileSync(FIXTURE_PATH, "utf8")) as { floors: FixtureFloor[] };

test("every committed seed validates against contract/decor.schema.json", () => {
  assert.equal(seeds.length, SEED_ROSTER.length);
  for (const seed of seeds) {
    assert.deepEqual(validateAgainstSchema(seed, decorSchema), [], seed.decor_id);
  }
});

test("the committed floor fixture validates against contract/office-state.schema.json", () => {
  assert.deepEqual(validateAgainstSchema(fixture, officeSchema), []);
});

test("fixture offices point at real seeds and every seed places real catalog pieces", () => {
  const byDecorId = new Map(seeds.map((s) => [s.decor_id, s]));
  const offices = fixture.floors.flatMap((f) => f.offices);
  assert.equal(offices.length, SEED_ROSTER.length);
  for (const office of offices) {
    const seed = byDecorId.get(office.decor_id ?? "");
    assert.ok(seed, `${office.agent_id} decor_id has no seed`);
    assert.equal(seed.agent_id, office.agent_id);
    for (const placement of Object.values(seed.slots)) {
      if (placement === null) continue;
      const piece = catalog.byId.get(placement.piece_id);
      assert.ok(piece, `${office.agent_id}: unknown piece ${placement.piece_id}`);
    }
  }
});

test("committed files match what the hire step produces right now (drift check)", () => {
  assert.deepEqual(buildDecorSeeds(catalog), seeds);
  assert.deepEqual(buildFloorFixture(buildDecorSeeds(catalog)), fixture);
});