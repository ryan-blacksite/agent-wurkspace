# service/decor — decorate at hire

When a new agent joins, this picks and places their office decor from Katrina's
catalog, so every office is unique inside the same shell without anyone dressing
it by hand. The office's `decor_id` (office-state contract) points at a decor
spec of the shape in `contract/decor.schema.json` (PR #3, draft).

## What is here

| File | Purpose |
| --- | --- |
| `catalog.ts` | Reads and validates `blender/katrina/catalog.json` (the source of truth for pieces; Katrina owns it, we never edit it). Indexes pieces by id, slot and agent. |
| `hire.ts` | The hire step: `decorateForAgent(input, catalog, overrides)` returns one decor spec. Deterministic — no randomness, no hidden state. |
| `roster.ts` | The twelve offices dressed on day one (Taylor's brief list). |
| `regenerate.ts` | `npm run decor:seeds` rebuilds `seeds.json` and `fixtures/floor.json` from the hire step plus `overrides.json`. |
| `seeds.json` | One committed decor spec per roster agent. |
| `fixtures/floor.json` | An office-state floor collection (Ryan on floor 1, the eleven agents on floor 2) whose `decor_id`s point at the seeds. Validates against `contract/office-state.schema.json`; this is what Quinn's mock can serve and what we validate against until it lands. |
| `validate.ts` | Minimal zero-dependency JSON Schema validator covering the subset both contract schemas use. |
| `validate-spec.ts` | `validateDecorSpec(spec, catalog)`: schema check first, then every `piece_id` must exist in the catalog and fit its slot. The schema cannot do the piece part alone because it cannot see the catalog. |
| `overrides.json` | Optional. `agentId -> slot -> piece_id` swaps that survive regeneration. Not committed until someone needs one. |

Blender-side drift checks live in `blender/katrina/check-decor.mjs` (catalog
file paths, colors, and spec/c catalog agreement). `validateDecorSpec` is the
in-service check at hire/load time with JSON Schema plus slot fit; the two
overlap on piece ids and colors but serve different layers (CI fence vs TypeScript
hire path).

## How a piece gets picked

Ryan (Dec 7): the office should look high-end and real, so decor is generic,
real-looking pieces only. The made-up personal props (every catalog piece with an
`agent`) and the blank wall frame, trophy and globe are retired: they stay in
Katrina's catalog, but `isRetired` in `hire.ts` keeps the hire step from picking them.

1. The agent's own catalog pieces come first, unless retired (today that is all of
   them). If an agent has several pieces for one slot, the first in catalog order wins.
2. Otherwise the shared everyday set fills the slot: `kt.furn.desk.standard`
   (desk), `kt.decor.shelf.books` (shelf), `kt.furn.chair.task` (floor). The `wall`
   slot stays empty until real-looking prints exist, and the `window` slot stays
   empty until window pieces exist.
3. `overrides.json` (if present) replaces any pick. A swap that names an
   unknown or wrong-slot piece fails loudly instead of being ignored.

A missing catalog fallback piece is also a loud failure: the catalog is the
contract, and silence here would mean an undressed office.

## Swapping a piece later

Edit `overrides.json` (create it if absent), then `npm run decor:seeds`. The
seed tests re-run the generator and fail on drift, so committed files always
match the code. `seeds.json` and the fixture are generated output — do not
hand-edit them.

## Open items (PR #3, awaiting Kori and Bridget)

- One decor piece per slot for v0 (desk, wall, shelf, floor, window).
- One optional `#RRGGBB` color per placement.
- The task chair comes from the base office scene, not a decor slot (signature
  floor pieces such as Zane's hockeystick use the floor slot without competing
  with the chair).
- Arrays can come later as a versioned contract change with Kori.
- Placement transforms (position, rotation, scale) stay out of the spec; the
  scene owns them, per `blender/katrina/README.md` pivot conventions.

Settled 2026-12-06: the color model is Kori's sign-off — one optional
`#RRGGBB` per placement (pattern-validated), a null placement leaves the slot
empty. Per-material colors stay open if the scene ever needs them.