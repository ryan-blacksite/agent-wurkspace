import assert from "node:assert/strict";
import { test } from "node:test";

import {
  DEFAULT_CATALOG,
  SLOTS,
  checkDecor,
  main,
  normalizeSlot,
  validateCatalog,
  validateSpecFile,
} from "./check-decor.mjs";

function piece(overrides = {}) {
  return {
    id: "kt.furn.desk.standard",
    slot: "desk",
    files: {
      glb: "assets/kt.furn.desk.standard.glb",
      render: "renders/kt.furn.desk.standard.svg",
      blend: "assets/blend/katrina_set.blend",
    },
    ...overrides,
  };
}

function catalog(pieces = [piece()]) {
  return { version: 1, pieces };
}

function spec(placements, overrides = {}) {
  return {
    decor_id: "decor_test",
    agent_id: "test",
    slots: { desk: null, wall: null, shelf: null, floor: null, window: null, ...placements },
    ...overrides,
  };
}

const messages = (errors) => errors.map((error) => error.message);

test("a catalog with valid pieces and a matching spec passes", () => {
  const errors = checkDecor(
    catalog(),
    [{ file: "seeds.json", value: [spec({ desk: { piece_id: "kt.furn.desk.standard" } })] }],
  );
  assert.deepEqual(errors, []);
});

test("an empty catalog passes", () => {
  assert.deepEqual(validateCatalog({ pieces: [] }), []);
  assert.deepEqual(validateCatalog({}), []);
});

test("back_wall is accepted as a wall alias", () => {
  assert.equal(normalizeSlot("back_wall"), "wall");
  assert.equal(normalizeSlot(" Back_Wall "), "wall");
  assert.deepEqual(validateCatalog(catalog([piece({ slot: "back_wall" })])), []);
  const errors = checkDecor(catalog(), [
    { file: "seeds.json", value: [spec({ back_wall: { piece_id: "kt.furn.desk.standard" } })] },
  ]);
  assert.deepEqual(errors, []);
});

test("a slot outside desk, wall, shelf, floor, window fails", () => {
  const errors = validateCatalog(catalog([piece({ slot: "ceiling" })]));
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /slot "ceiling" is not one of/);
  assert.deepEqual(SLOTS, ["desk", "wall", "shelf", "floor", "window"]);
});

test("a bad piece id fails", () => {
  assert.match(validateCatalog(catalog([piece({ id: "" })]))[0].message, /non-empty string/);
  assert.match(validateCatalog(catalog([piece({ id: "has space" })]))[0].message, /no whitespace/);
  assert.match(validateCatalog(catalog([piece({ id: " padded" })]))[0].message, /no whitespace/);
});

test("a duplicate piece id fails and names both entries", () => {
  const errors = validateCatalog(catalog([piece(), piece()]));
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /duplicate piece id "kt.furn.desk.standard" \(also at index 0\)/);
});

test("a piece without a model fails", () => {
  const files = { render: "renders/a.svg", blend: "assets/blend/katrina_set.blend" };
  const errors = validateCatalog(catalog([piece({ files })]));
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /missing model/);
});

test("a piece without a render fails", () => {
  const files = { glb: "assets/a.glb", blend: "assets/blend/katrina_set.blend" };
  const errors = validateCatalog(catalog([piece({ files })]));
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /missing render/);
});

test("a piece without a .blend fails", () => {
  const files = { glb: "assets/a.glb", render: "renders/a.svg" };
  const errors = validateCatalog(catalog([piece({ files })]));
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /missing blend/);
});

test("a piece default color must be #RRGGBB", () => {
  assert.deepEqual(validateCatalog(catalog([piece({ color: "#1A2B3C" })])), []);
  const errors = validateCatalog(catalog([piece({ defaultColor: "blue" })]));
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /not #RRGGBB/);
});

test("a spec placement color must be #RRGGBB", () => {
  const errors = checkDecor(catalog(), [
    {
      file: "seeds.json",
      value: [spec({ desk: { piece_id: "kt.furn.desk.standard", color: "#GG0000" } })],
    },
  ]);
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /color "#GG0000" is not #RRGGBB/);
});

test("a spec piece_id not in the catalog fails", () => {
  const errors = checkDecor(catalog(), [
    { file: "seeds.json", value: [spec({ wall: { piece_id: "kt.decor.missing" } })] },
  ]);
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /piece_id "kt.decor.missing" is not in the catalog/);
});

test("an empty catalog cannot satisfy a spec", () => {
  const errors = checkDecor({ pieces: [] }, [
    { file: "seeds.json", value: [spec({ desk: { piece_id: "kt.furn.desk.standard" } })] },
  ]);
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /is not in the catalog/);
});

test("a spec slot outside the five fails", () => {
  const errors = checkDecor(catalog(), [
    { file: "seeds.json", value: [spec({ ceiling: { piece_id: "kt.furn.desk.standard" } })] },
  ]);
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /slot "ceiling" is not one of/);
});

test("an overrides map is checked against the catalog", () => {
  const ok = validateSpecFile(
    { eli: { desk: "kt.furn.desk.standard", back_wall: "kt.furn.desk.standard" } },
    "overrides.json",
    new Set(["kt.furn.desk.standard"]),
  );
  assert.deepEqual(ok, []);

  const bad = validateSpecFile(
    { eli: { desk: "kt.decor.missing" } },
    "overrides.json",
    new Set(["kt.furn.desk.standard"]),
  );
  assert.equal(bad.length, 1);
  assert.match(bad[0].message, /is not in the catalog/);
});

test("a spec file of the wrong shape fails", () => {
  const errors = validateSpecFile("not a spec", "seeds.json", new Set());
  assert.equal(errors.length, 1);
  assert.match(errors[0].message, /must be an array of decor specs/);
  const messagesOf = messages(validateSpecFile([{ decor_id: "x" }], "seeds.json", new Set()));
  assert.ok(messagesOf.some((message) => message.includes('"slots" must be an object')));
});

test("the real catalog and decor specs on this checkout pass", () => {
  assert.equal(main(["--catalog", DEFAULT_CATALOG]), 0);
});
