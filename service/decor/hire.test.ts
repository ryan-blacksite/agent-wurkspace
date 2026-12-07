import { test } from "node:test";
import assert from "node:assert/strict";
import { loadCatalog } from "./catalog.ts";
import { decorateForAgent, isRetired, type DecorSpec } from "./hire.ts";
import { SEED_ROSTER } from "./roster.ts";
import { buildDecorSeeds, buildFloorFixture } from "./regenerate.ts";

const catalog = loadCatalog();

function slotsOf(spec: DecorSpec): Record<string, string | null> {
  const out: Record<string, string | null> = {};
  for (const [slot, placement] of Object.entries(spec.slots)) out[slot] = placement?.piece_id ?? null;
  return out;
}

test("the hire step is deterministic", () => {
  const a = decorateForAgent({ agentId: "eli" }, catalog);
  const b = decorateForAgent({ agentId: "eli" }, catalog);
  assert.deepEqual(a, b);
});

test("retired personal props and the blank frame are never picked (Ryan, Dec 7: real-looking decor only)", () => {
  const eli = decorateForAgent({ agentId: "eli" }, catalog);
  assert.equal(eli.decor_id, "decor_eli");
  assert.equal(eli.agent_id, "eli");
  assert.ok(catalog.byAgent.get("eli")?.length, "eli still has pieces in Katrina's catalog");
  assert.equal(eli.slots.desk?.piece_id, "kt.furn.desk.standard");
  assert.equal(eli.slots.wall, null);
  const zane = decorateForAgent({ agentId: "zane" }, catalog);
  assert.equal(zane.slots.floor?.piece_id, "kt.furn.chair.task");
  for (const id of ["kt.decor.frame.wall", "kt.decor.trophy", "kt.decor.globe", "kt.decor.zane.hockeystick"]) {
    const piece = catalog.byId.get(id);
    assert.ok(piece, id);
    assert.ok(isRetired(piece), `${id} should be retired`);
  }
  assert.equal(isRetired(catalog.byId.get("kt.decor.shelf.books")!), false);
});

test("an agent with no pieces of their own gets the shared set", () => {
  const newbie = decorateForAgent({ agentId: "newbie", name: "New", role: "Developer" }, catalog);
  assert.deepEqual(slotsOf(newbie), {
    desk: "kt.furn.desk.standard",
    wall: null,
    shelf: "kt.decor.shelf.books",
    floor: "kt.furn.chair.task",
    window: null,
  });
  assert.equal(newbie.decor_id, "decor_newbie");
});

test("overrides swap a piece and fail loudly when wrong", () => {
  const swapped = decorateForAgent({ agentId: "eli" }, catalog, { eli: { wall: "kt.decor.frame.wall" } });
  assert.equal(swapped.slots.wall?.piece_id, "kt.decor.frame.wall");
  // the swap does not leak into other agents
  const eliAgain = decorateForAgent({ agentId: "eli" }, catalog);
  assert.notEqual(eliAgain.slots.wall?.piece_id, "kt.decor.frame.wall");

  assert.throws(() => decorateForAgent({ agentId: "eli" }, catalog, { eli: { wall: "kt.nope" } }), /is not in the catalog/);
  assert.throws(
    () => decorateForAgent({ agentId: "eli" }, catalog, { eli: { wall: "kt.furn.desk.standard" } }),
    /does not fit slot "wall"/,
  );
  assert.throws(() => decorateForAgent({ agentId: "" }, catalog), /agentId must be a non-empty string/);
});

test("every generated seed places only real catalog pieces in fitting slots", () => {
  const seeds = buildDecorSeeds(catalog, {});
  assert.equal(seeds.length, SEED_ROSTER.length);
  const ids = new Set<string>();
  for (const seed of seeds) {
    assert.ok(!ids.has(seed.decor_id), `duplicate ${seed.decor_id}`);
    ids.add(seed.decor_id);
    for (const [slot, placement] of Object.entries(seed.slots)) {
      if (placement === null) continue;
      const piece = catalog.byId.get(placement.piece_id);
      assert.ok(piece, `${seed.agent_id}.${slot}: unknown piece ${placement.piece_id}`);
      assert.equal(piece.slot, slot, `${seed.agent_id}.${slot}: piece does not fit`);
    }
  }
  // every roster agent is dressed, and every agent's own pieces are used somewhere
  for (const entry of SEED_ROSTER) {
    assert.ok(ids.has(`decor_${entry.agentId}`));
  }
});

test("the floor fixture points every office at its decor seed", () => {
  const seeds = buildDecorSeeds(catalog, {});
  const fixture = buildFloorFixture(seeds) as { floors: { floor: number; offices: { agent_id: string; decor_id: string | null; floor: number }[] }[] };
  assert.equal(fixture.floors.length, 2);
  const officeCount = fixture.floors.reduce((n, f) => n + f.offices.length, 0);
  assert.equal(officeCount, SEED_ROSTER.length);
  const decorIds = new Set(seeds.map((s) => s.decor_id));
  for (const floor of fixture.floors) {
    for (const office of floor.offices) {
      assert.equal(office.floor, floor.floor);
      assert.ok(decorIds.has(office.decor_id ?? ""), `${office.agent_id} has no seed`);
    }
  }
});