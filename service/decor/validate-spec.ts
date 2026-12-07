// Catalog-aware validation for one decor spec (contract/decor.schema.json).
// The schema covers structure: shape, required fields, the #RRGGBB color
// pattern and unknown slot names (additionalProperties: false). It cannot
// see Katrina's catalog, so this adds the piece checks the schema cannot do:
// every non-null placement's piece_id must exist in the catalog, and the
// piece must fit the slot it sits in. Returns every error found; an empty
// list means the spec is valid to place in the scene.
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { validateAgainstSchema, type SchemaError } from "./validate.ts";
import { loadCatalog, type Catalog } from "./catalog.ts";

const REPO_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
export const DEFAULT_DECOR_SCHEMA_PATH = path.join(REPO_ROOT, "contract", "decor.schema.json");

export function loadDecorSchema(schemaPath: string = DEFAULT_DECOR_SCHEMA_PATH): unknown {
  try {
    return JSON.parse(readFileSync(schemaPath, "utf8"));
  } catch (cause) {
    throw new Error(
      `decor schema: cannot read ${schemaPath}: ${cause instanceof Error ? cause.message : String(cause)}`,
    );
  }
}

export function validateDecorSpec(
  spec: unknown,
  catalog: Catalog = loadCatalog(),
  decorSchema: unknown = loadDecorSchema(),
): SchemaError[] {
  const errors = validateAgainstSchema(spec, decorSchema);
  if (errors.length > 0) return errors; // structural problems first
  const slots = (spec as { slots: Record<string, unknown> }).slots;
  for (const [slot, placement] of Object.entries(slots)) {
    if (placement === null) continue; // an empty slot is valid
    const pieceId = (placement as { piece_id: unknown }).piece_id;
    if (typeof pieceId !== "string") continue; // the schema already flags non-strings
    if (!catalog.byId.has(pieceId)) {
      errors.push({
        path: `slots.${slot}.piece_id`,
        message: `piece "${pieceId}" is not in the catalog`,
      });
      continue;
    }
    const piece = catalog.byId.get(pieceId);
    if (piece && piece.slot !== slot) {
      errors.push({
        path: `slots.${slot}.piece_id`,
        message: `piece "${pieceId}" fits slot "${piece.slot}", not "${slot}"`,
      });
    }
  }
  return errors;
}