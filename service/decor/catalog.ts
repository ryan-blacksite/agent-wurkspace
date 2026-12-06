// Catalog loader for decorate-at-hire. Katrina owns blender/katrina/catalog.json;
// this file only reads it, validates it, and indexes it. Never edit the catalog here.
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export type CatalogSlot = "desk" | "wall" | "shelf" | "floor" | "window";

export interface PieceFiles {
  glb: string;
  render: string;
  [key: string]: string;
}

export interface Piece {
  id: string;
  name: string;
  category: string;
  agent: string;
  slot: CatalogSlot;
  pivot: string;
  tags: string[];
  materials: string[];
  dimensions: { w: number; d: number; h: number };
  files: PieceFiles;
}

export interface Catalog {
  version: number;
  owner: string;
  slots: CatalogSlot[];
  pivotConventions: Record<string, string>;
  pieces: Piece[];
  byId: Map<string, Piece>;
  bySlot: Map<CatalogSlot, Piece[]>;
  byAgent: Map<string, Piece[]>;
}

const REPO_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
export const DEFAULT_CATALOG_PATH = path.join(REPO_ROOT, "blender", "katrina", "catalog.json");

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function requireString(record: Record<string, unknown>, key: string, where: string): string {
  const value = record[key];
  if (typeof value !== "string" || value.length === 0) {
    throw new Error(`${where}: "${key}" must be a non-empty string`);
  }
  return value;
}

function parsePiece(raw: unknown, index: number, slots: Set<string>): Piece {
  const where = `pieces[${index}]`;
  if (!isRecord(raw)) throw new Error(`${where}: must be an object`);
  const id = requireString(raw, "id", where);
  const slot = requireString(raw, "slot", where);
  if (!slots.has(slot)) {
    throw new Error(`${where} (${id}): slot "${slot}" is not in the catalog slot list [${[...slots].join(", ")}]`);
  }
  const files = raw.files;
  if (!isRecord(files)) throw new Error(`${where} (${id}): "files" must be an object`);
  const glb = requireString(files, "glb", `${where} (${id}).files`);
  const render = requireString(files, "render", `${where} (${id}).files`);
  return {
    id,
    name: requireString(raw, "name", where),
    category: typeof raw.category === "string" ? raw.category : "",
    agent: typeof raw.agent === "string" ? raw.agent : "",
    slot: slot as CatalogSlot,
    pivot: requireString(raw, "pivot", where),
    tags: Array.isArray(raw.tags) ? raw.tags.filter((t): t is string => typeof t === "string") : [],
    materials: Array.isArray(raw.materials) ? raw.materials.filter((m): m is string => typeof m === "string") : [],
    dimensions: isRecord(raw.dimensions)
      ? { w: Number(raw.dimensions.w), d: Number(raw.dimensions.d), h: Number(raw.dimensions.h) }
      : { w: 0, d: 0, h: 0 },
    files: { ...files, glb, render } as PieceFiles,
  };
}

export function parseCatalog(raw: unknown): Catalog {
  if (!isRecord(raw)) throw new Error("catalog: root must be an object");
  const version = raw.version;
  if (typeof version !== "number") throw new Error('catalog: "version" must be a number');
  if (!Array.isArray(raw.slots) || raw.slots.length === 0) {
    throw new Error('catalog: "slots" must be a non-empty array');
  }
  const slots = raw.slots.map((s, i) => {
    if (typeof s !== "string" || s.length === 0) throw new Error(`catalog: slots[${i}] must be a non-empty string`);
    return s as CatalogSlot;
  });
  const slotSet = new Set<string>(slots);
  if (!Array.isArray(raw.pieces)) throw new Error('catalog: "pieces" must be an array');
  const pieces = raw.pieces.map((p, i) => parsePiece(p, i, slotSet));
  const byId = new Map<string, Piece>();
  for (const piece of pieces) {
    if (byId.has(piece.id)) throw new Error(`catalog: duplicate piece id "${piece.id}"`);
    byId.set(piece.id, piece);
  }
  const bySlot = new Map<CatalogSlot, Piece[]>();
  for (const slot of slots) bySlot.set(slot, []);
  const byAgent = new Map<string, Piece[]>();
  for (const piece of pieces) {
    bySlot.get(piece.slot)!.push(piece);
    if (piece.agent.length > 0) {
      const list = byAgent.get(piece.agent) ?? [];
      list.push(piece);
      byAgent.set(piece.agent, list);
    }
  }
  const pivotConventions: Record<string, string> = {};
  if (isRecord(raw.pivotConventions)) {
    for (const [key, value] of Object.entries(raw.pivotConventions)) {
      if (typeof value === "string") pivotConventions[key] = value;
    }
  }
  return {
    version,
    owner: typeof raw.owner === "string" ? raw.owner : "",
    slots,
    pivotConventions,
    pieces,
    byId,
    bySlot,
    byAgent,
  };
}

export function loadCatalog(catalogPath: string = DEFAULT_CATALOG_PATH): Catalog {
  let raw: unknown;
  try {
    raw = JSON.parse(readFileSync(catalogPath, "utf8"));
  } catch (cause) {
    throw new Error(`catalog: cannot read ${catalogPath}: ${cause instanceof Error ? cause.message : String(cause)}`);
  }
  return parseCatalog(raw);
}

export function piecesForSlot(catalog: Catalog, slot: CatalogSlot): Piece[] {
  return catalog.bySlot.get(slot) ?? [];
}

export function piecesForAgent(catalog: Catalog, agentId: string): Piece[] {
  return catalog.byAgent.get(agentId) ?? [];
}