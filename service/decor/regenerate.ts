// Regenerates the committed decor artifacts from the hire step:
//   service/decor/seeds.json          one decor spec per roster agent
//   service/decor/fixtures/floor.json an office-state floor collection pointing at them
// Run: npm run decor:seeds   (after editing service/decor/overrides.json to swap pieces)
// The seed tests re-run this in memory and fail on drift, so committed files
// always match what the hire step produces.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { loadCatalog } from "./catalog.ts";
import { decorateForAgent, type DecorOverrides, type DecorSpec } from "./hire.ts";
import { SEED_ROSTER } from "./roster.ts";

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const SEEDS_PATH = path.join(HERE, "seeds.json");
export const OVERRIDES_PATH = path.join(HERE, "overrides.json");
export const FIXTURE_PATH = path.join(HERE, "fixtures", "floor.json");

export function loadOverrides(overridesPath: string = OVERRIDES_PATH): DecorOverrides {
  if (!existsSync(overridesPath)) return {};
  try {
    return JSON.parse(readFileSync(overridesPath, "utf8")) as DecorOverrides;
  } catch (cause) {
    throw new Error(`overrides: cannot parse ${overridesPath}: ${cause instanceof Error ? cause.message : String(cause)}`);
  }
}

export function buildDecorSeeds(catalog = loadCatalog(), overrides: DecorOverrides = loadOverrides()): DecorSpec[] {
  return SEED_ROSTER.map((entry) => decorateForAgent(entry, catalog, overrides));
}

export function buildFloorFixture(seeds: DecorSpec[]): unknown {
  const seedsByAgent = new Map(seeds.map((seed) => [seed.agent_id, seed]));
  const officeFor = (entry: (typeof SEED_ROSTER)[number], floor: number) => {
    const seed = seedsByAgent.get(entry.agentId);
    if (!seed) throw new Error(`fixture: no decor seed for ${entry.agentId}`);
    return {
      agent_id: entry.agentId,
      name: entry.name,
      role: entry.role,
      status: "idle",
      lit: false,
      floor,
      location: { kind: "own_office", location_id: null },
      current_task: null,
      unread_mail: 0,
      last_seen: null,
      decor_id: seed.decor_id,
      avatar_id: null,
    };
  };
  const ryan = SEED_ROSTER.find((e) => e.agentId === "ryan");
  if (!ryan) throw new Error("fixture: roster is missing ryan");
  return {
    floors: [
      { floor: 1, rooms: [], offices: [officeFor(ryan, 1)] },
      { floor: 2, rooms: [], offices: SEED_ROSTER.filter((e) => e.agentId !== "ryan").map((e) => officeFor(e, 2)) },
    ],
  };
}

function writeJson(file: string, value: unknown): void {
  mkdirSync(path.dirname(file), { recursive: true });
  writeFileSync(file, `${JSON.stringify(value, null, 2)}\n`, "utf8");
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const seeds = buildDecorSeeds();
  writeJson(SEEDS_PATH, seeds);
  writeJson(FIXTURE_PATH, buildFloorFixture(seeds));
  console.log(`Wrote ${seeds.length} decor seeds to ${path.relative(process.cwd(), SEEDS_PATH)} and the floor fixture to ${path.relative(process.cwd(), FIXTURE_PATH)}.`);
}