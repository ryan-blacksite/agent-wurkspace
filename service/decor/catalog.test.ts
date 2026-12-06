import { test } from "node:test";
import assert from "node:assert/strict";
import { loadCatalog, parseCatalog, piecesForAgent, piecesForSlot } from "./catalog.ts";

test("the real catalog loads from the default path", () => {
  const catalog = loadCatalog();
  assert.equal(catalog.pieces.length, 47);
  assert.deepEqual(catalog.slots, ["desk", "wall", "shelf", "floor", "window"]);
  assert.equal(catalog.byId.size, 47);
  assert.equal(catalog.owner, "katrina");
});

test("every piece has the fields the scene and hire step need", () => {
  const catalog = loadCatalog();
  for (const piece of catalog.pieces) {
    assert.ok(piece.id.length > 0 && piece.name.length > 0, piece.id);
    assert.ok(catalog.slots.includes(piece.slot), `${piece.id} slot`);
    assert.ok(piece.files.glb.length > 0, `${piece.id} glb`);
    assert.ok(piece.files.render.length > 0, `${piece.id} render`);
    assert.ok(piece.pivot.length > 0, `${piece.id} pivot`);
  }
});

test("indexes find pieces by slot and agent", () => {
  const catalog = loadCatalog();
  const eli = piecesForAgent(catalog, "eli");
  assert.equal(eli.length, 3);
  assert.ok(eli.some((p) => p.id === "kt.decor.eli.orgchart" && p.slot === "wall"));
  assert.deepEqual(piecesForAgent(catalog, "nobody"), []);
  const desks = piecesForSlot(catalog, "desk");
  assert.ok(desks.length > 0);
  assert.ok(desks.every((p) => p.slot === "desk"));
});

test("parseCatalog fails loudly on a broken catalog", () => {
  const piece = { id: "a", name: "A", pivot: "p", files: { glb: "g", render: "r" } };
  const base = { version: 1, owner: "katrina", slots: ["desk", "wall"], pieces: [] };
  assert.throws(() => parseCatalog({ ...base, pieces: [{ ...piece, slot: "shelf" }] }), /not in the catalog slot list/);
  assert.throws(
    () => parseCatalog({ ...base, pieces: [{ ...piece, slot: "desk" }, { ...piece, slot: "desk" }] }),
    /duplicate piece id "a"/,
  );
  assert.throws(() => parseCatalog({ ...base, pieces: [{ ...piece, slot: "desk", files: { render: "r" } }] }), /"glb" must be a non-empty string/);
  assert.throws(() => parseCatalog({ ...base, pieces: "nope" }), /"pieces" must be an array/);
  assert.throws(() => parseCatalog({ version: "1", slots: ["desk"], pieces: [] }), /"version" must be a number/);
});