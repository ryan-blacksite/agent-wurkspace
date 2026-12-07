import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";

const floor = JSON.parse(readFileSync("layout/floor1.json", "utf8"));
const seeds = JSON.parse(readFileSync("service/decor/seeds.json", "utf8"));
const catalog = JSON.parse(readFileSync("blender/katrina/catalog.json", "utf8"));
const known = new Set(catalog.pieces.map((p) => p.id));

test("every decor seed's pieces are placed in that agent's office", () => {
  const byRoom = new Map();
  for (const it of floor.items) {
    if (!byRoom.has(it.room)) byRoom.set(it.room, new Set());
    byRoom.get(it.room).add(it.piece);
  }
  for (const seed of seeds) {
    const room = byRoom.get(`office_${seed.agent_id}`) ?? new Set();
    for (const slot of Object.values(seed.slots)) {
      if (slot) assert.ok(room.has(slot.piece_id), `${seed.agent_id}: ${slot.piece_id} not placed`);
    }
  }
});

test("every layout item is a box or a catalog piece the Unreal dressing script can import", () => {
  const hq = (id) => existsSync(`blender/katrina/assets_hq/${id}.glb`);
  for (const it of floor.items) {
    if (it.piece.startsWith("@")) {
      assert.ok(Array.isArray(it.size) && it.size.length >= 2, `${it.piece} needs a size`);
      continue;
    }
    // the lounge sofa is only in the photoreal set, so it isn't in Katrina's catalog
    assert.ok(known.has(it.piece) || hq(it.piece), `${it.piece} is not in the catalog`);
    assert.ok(hq(it.piece) || existsSync(`blender/katrina/assets/${it.piece}.glb`), `${it.piece} has no GLB`);
  }
});
