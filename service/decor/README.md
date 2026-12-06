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

## How a piece gets picked

1. The agent's own catalog pieces come first. Persona lives in the catalog's
   `agent` field (Katrina's per-agent pieces come from Taylor's briefs). If an
   agent has several pieces for one slot, the first in catalog order wins.
2. Otherwise the shared everyday set fills the slot: `kt.furn.desk.standard`
   (desk), `kt.decor.frame.wall` (wall), `kt.decor.shelf.books` (shelf),
   `kt.furn.chair.task` (floor). The `window` slot stays empty until window
   pieces exist; the building shell shows through.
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

- One piece per slot. Zane's signature `kt.decor.zane.hockeystick` takes his
  floor slot from the task chair. If the scene wants chair plus signature
  piece, slots become arrays in the contract — Bridget's and Kori's call.
- Placement transforms (position, rotation, scale) stay out of the spec; the
  scene owns them, per `blender/katrina/README.md` pivot conventions.

Settled 2026-12-06: the color model is Kori's sign-off — one optional
`#RRGGBB` per placement (pattern-validated), a null placement leaves the slot
empty. Per-material colors stay open if the scene ever needs them.