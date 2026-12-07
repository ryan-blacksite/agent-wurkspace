// AWK-9: keep the furniture catalog and the office decor specs in agreement.
//
// Reads blender/katrina/catalog.json (Katrina's pieces) and the decor specs in
// service/decor/ (Derek's seeds, and overrides.json when it exists) and fails on
// drift that would otherwise show up as a missing or wrong object in the scene.
//
// Fails on:
//   - a bad or duplicate piece id
//   - a slot outside desk, wall, shelf, floor, window (back_wall is a wall alias)
//   - a piece missing its model (.glb), render, or .blend
//   - a color that is not #RRGGBB (piece default or spec placement)
//   - a decor spec piece_id that is not in the catalog
//
// An empty catalog passes: it is a valid starting point, not drift.
//
// Usage: node blender/katrina/tools/check-decor.mjs [--catalog <path>] [--spec <path>]...
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const SLOTS = ["desk", "wall", "shelf", "floor", "window"];
const SLOT_ALIASES = { back_wall: "wall" };
const COLOR = /^#[0-9a-fA-F]{6}$/;
const DEFAULT_COLOR_KEYS = ["color", "defaultColor", "default_color"];

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(HERE, "..", "..", "..");

export const DEFAULT_CATALOG = path.join(HERE, "..", "catalog.json");
const SEEDS_PATH = path.join(REPO_ROOT, "service", "decor", "seeds.json");
const OVERRIDES_PATH = path.join(REPO_ROOT, "service", "decor", "overrides.json");

function isRecord(value) {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isText(value) {
  return typeof value === "string" && value.trim() !== "";
}

export function normalizeSlot(slot) {
  if (typeof slot !== "string") return slot;
  const key = slot.trim().toLowerCase();
  return SLOT_ALIASES[key] ?? key;
}

export function isColor(value) {
  return typeof value === "string" && COLOR.test(value);
}

function isBadId(id) {
  return !isText(id) || id.trim() !== id || /\s/.test(id);
}

function modelFile(files) {
  return files.model ?? files.glb;
}

function badPieceFiles(files) {
  if (!isRecord(files)) return ['"files" must be an object with model (.glb), render and blend'];
  const problems = [];
  if (!isText(modelFile(files))) problems.push("missing model (files.glb or files.model)");
  if (!isText(files.render)) problems.push("missing render (files.render)");
  if (!isText(files.blend)) problems.push("missing blend (files.blend)");
  return problems;
}

export function validateCatalog(catalog) {
  const errors = [];
  if (!isRecord(catalog)) {
    return [{ where: "catalog", message: "root must be a JSON object" }];
  }
  const pieces = catalog.pieces === undefined ? [] : catalog.pieces;
  if (!Array.isArray(pieces)) {
    return [{ where: "catalog.pieces", message: "must be an array" }];
  }
  const seen = new Map();
  pieces.forEach((piece, index) => {
    const where = `catalog.pieces[${index}]`;
    if (!isRecord(piece)) {
      errors.push({ where, message: "must be an object" });
      return;
    }
    const id = piece.id;
    const label = isBadId(id) ? where : `${where} (${id})`;
    if (isBadId(id)) {
      errors.push({ where, message: 'piece "id" must be a non-empty string with no whitespace' });
    } else if (seen.has(id)) {
      errors.push({ where: label, message: `duplicate piece id "${id}" (also at index ${seen.get(id)})` });
    } else {
      seen.set(id, index);
    }
    const slot = normalizeSlot(piece.slot);
    if (!SLOTS.includes(slot)) {
      errors.push({
        where: label,
        message: `slot "${String(piece.slot)}" is not one of ${SLOTS.join(", ")}`,
      });
    }
    for (const message of badPieceFiles(piece.files)) errors.push({ where: label, message });
    for (const key of DEFAULT_COLOR_KEYS) {
      const value = piece[key];
      if (value !== undefined && value !== null && !isColor(value)) {
        errors.push({ where: label, message: `${key} "${String(value)}" is not #RRGGBB` });
      }
    }
  });
  return errors;
}

function validatePlacement(slotName, placement, where, catalogIds, errors) {
  const slot = normalizeSlot(slotName);
  if (!SLOTS.includes(slot)) {
    errors.push({ where, message: `slot "${slotName}" is not one of ${SLOTS.join(", ")}` });
    return;
  }
  if (placement === null) return;
  if (!isRecord(placement)) {
    errors.push({ where, message: "placement must be an object or null" });
    return;
  }
  const pieceId = placement.piece_id;
  if (!isText(pieceId)) {
    errors.push({ where, message: 'placement "piece_id" must be a non-empty string' });
  } else if (catalogIds !== null && !catalogIds.has(pieceId)) {
    errors.push({ where, message: `piece_id "${pieceId}" is not in the catalog` });
  }
  if (placement.color !== undefined && placement.color !== null && !isColor(placement.color)) {
    errors.push({ where, message: `color "${String(placement.color)}" is not #RRGGBB` });
  }
}

function validateSpec(spec, where, catalogIds, errors) {
  if (!isRecord(spec)) {
    errors.push({ where, message: "decor spec must be an object" });
    return;
  }
  if (!isRecord(spec.slots)) {
    errors.push({ where, message: '"slots" must be an object' });
    return;
  }
  for (const [slotName, placement] of Object.entries(spec.slots)) {
    validatePlacement(slotName, placement, `${where}.slots.${slotName}`, catalogIds, errors);
  }
}

// A spec file is either an array of decor specs (seeds.json) or an
// agentId -> slot -> piece_id overrides map (overrides.json).
export function validateSpecFile(value, file, catalogIds) {
  const errors = [];
  if (Array.isArray(value)) {
    value.forEach((spec, index) => validateSpec(spec, `${file}[${index}]`, catalogIds, errors));
    return errors;
  }
  if (!isRecord(value)) {
    errors.push({
      where: file,
      message: "must be an array of decor specs or an agent -> slot -> piece_id map",
    });
    return errors;
  }
  for (const [agentId, slots] of Object.entries(value)) {
    if (isRecord(slots) && isRecord(slots.slots)) {
      validateSpec({ agent_id: agentId, ...slots }, `${file}:${agentId}`, catalogIds, errors);
      continue;
    }
    if (!isRecord(slots)) {
      errors.push({ where: `${file}:${agentId}`, message: "overrides must map a slot to a piece_id" });
      continue;
    }
    for (const [slotName, pieceId] of Object.entries(slots)) {
      const where = `${file}:${agentId}.${slotName}`;
      const slot = normalizeSlot(slotName);
      if (!SLOTS.includes(slot)) {
        errors.push({ where, message: `slot "${slotName}" is not one of ${SLOTS.join(", ")}` });
        continue;
      }
      if (!isText(pieceId)) {
        errors.push({ where, message: "override must name a non-empty piece_id" });
      } else if (catalogIds !== null && !catalogIds.has(pieceId)) {
        errors.push({ where, message: `piece_id "${pieceId}" is not in the catalog` });
      }
    }
  }
  return errors;
}

function catalogIdSet(catalog) {
  if (!isRecord(catalog) || !Array.isArray(catalog.pieces)) return null;
  return new Set(
    catalog.pieces.filter((piece) => isRecord(piece) && !isBadId(piece.id)).map((piece) => piece.id),
  );
}

export function checkDecor(catalog, specEntries) {
  const errors = validateCatalog(catalog);
  const ids = catalogIdSet(catalog);
  for (const { file, value } of specEntries) errors.push(...validateSpecFile(value, file, ids));
  return errors;
}

function parseArgs(argv) {
  const options = { catalog: DEFAULT_CATALOG, specs: [], explicitSpecs: false, help: false };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--catalog") options.catalog = argv[++i];
    else if (arg === "--spec") {
      options.specs.push(argv[++i]);
      options.explicitSpecs = true;
    } else if (arg === "--help" || arg === "-h") options.help = true;
    else throw new Error(`unknown argument "${arg}"`);
  }
  if (!options.explicitSpecs) {
    options.specs = [SEEDS_PATH];
    if (existsSync(OVERRIDES_PATH)) options.specs.push(OVERRIDES_PATH);
  }
  return options;
}

function usage() {
  return "Usage: node blender/katrina/tools/check-decor.mjs [--catalog <path>] [--spec <path>]...";
}

function readJson(file, label, errors, { optional = false } = {}) {
  try {
    return JSON.parse(readFileSync(file, "utf8"));
  } catch (cause) {
    if (optional && cause.code === "ENOENT") return undefined;
    errors.push({ where: file, message: `cannot read ${label}: ${cause.message}` });
    return undefined;
  }
}

export function main(argv = process.argv.slice(2)) {
  const options = parseArgs(argv);
  if (options.help) {
    console.log(usage());
    return 0;
  }

  const errors = [];
  const catalog = readJson(options.catalog, "catalog", errors);

  const specEntries = [];
  for (const file of options.specs) {
    const optional = !options.explicitSpecs;
    const value = readJson(file, "decor spec", errors, { optional });
    if (value !== undefined) specEntries.push({ file, value });
  }

  if (catalog !== undefined) errors.push(...checkDecor(catalog, specEntries));

  if (errors.length > 0) {
    console.error(`decor check: FAIL (${errors.length} problem${errors.length === 1 ? "" : "s"})`);
    for (const error of errors) console.error(`  - ${error.where}: ${error.message}`);
    return 1;
  }

  const pieceCount = isRecord(catalog) && Array.isArray(catalog.pieces) ? catalog.pieces.length : 0;
  console.log(
    `decor check: OK (${pieceCount} piece${pieceCount === 1 ? "" : "s"}, ${specEntries.length} spec file${specEntries.length === 1 ? "" : "s"})`,
  );
  return 0;
}

const invokedPath = process.argv[1] ? path.resolve(process.argv[1]) : "";
if (invokedPath === fileURLToPath(import.meta.url)) process.exitCode = main();
