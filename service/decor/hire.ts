// The decorate-at-hire step. Given a new agent, pick catalog pieces for the
// five office slots and write the office's decor spec (contract/decor.schema.json).
// Deterministic by design: same catalog + same input + same overrides -> same spec.
// Persona signal is the catalog's `agent` field (Katrina's pieces come from Taylor's
// briefs). No randomness, no hidden state, so Ryan can reason about any office.
import type { Catalog, CatalogSlot, Piece } from "./catalog.ts";

export interface HireInput {
  agentId: string;
  name?: string;
  role?: string;
}

export interface DecorPlacement {
  piece_id: string;
}

export interface DecorSpec {
  decor_id: string;
  agent_id: string;
  slots: Record<CatalogSlot, DecorPlacement | null>;
}

// agentId -> slot -> piece_id. Ryan swaps a piece by editing overrides.json;
// the seed generator applies these on top of the automatic picks.
export type DecorOverrides = Record<string, Partial<Record<CatalogSlot, string>>>;

// When an agent has no piece of their own for a slot, the shared everyday set
// fills it. null means the slot stays empty and the building shell shows through.
const FALLBACKS: Record<CatalogSlot, string | null> = {
  desk: "kt.furn.desk.standard",
  wall: "kt.decor.frame.wall",
  shelf: "kt.decor.shelf.books",
  floor: "kt.furn.chair.task",
  window: null,
};

function agentPiece(catalog: Catalog, agentId: string, slot: CatalogSlot): Piece | undefined {
  return (catalog.byAgent.get(agentId) ?? []).find((p) => p.slot === slot);
}

export function decorateForAgent(input: HireInput, catalog: Catalog, overrides: DecorOverrides = {}): DecorSpec {
  const { agentId } = input;
  if (typeof agentId !== "string" || agentId.length === 0) {
    throw new Error("hire: agentId must be a non-empty string");
  }
  const slots = {} as Record<CatalogSlot, DecorPlacement | null>;
  for (const slot of catalog.slots) {
    let piece = agentPiece(catalog, agentId, slot);
    const overrideId = overrides[agentId]?.[slot];
    if (overrideId !== undefined) {
      const override = catalog.byId.get(overrideId);
      if (!override) throw new Error(`hire: override piece "${overrideId}" for ${agentId}.${slot} is not in the catalog`);
      if (override.slot !== slot) {
        throw new Error(`hire: override piece "${overrideId}" does not fit slot "${slot}"`);
      }
      piece = override;
    }
    if (!piece) {
      const fallbackId = FALLBACKS[slot] ?? null;
      if (fallbackId !== null) {
        piece = catalog.byId.get(fallbackId);
        if (!piece) throw new Error(`hire: fallback piece "${fallbackId}" for slot "${slot}" is missing from the catalog`);
      }
    }
    slots[slot] = piece ? { piece_id: piece.id } : null;
  }
  return { decor_id: `decor_${agentId}`, agent_id: agentId, slots };
}