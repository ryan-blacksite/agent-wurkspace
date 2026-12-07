import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createOfficeServer, SqliteOfficeStorage, type OfficeSeed, type Room } from "./src/server.ts";

type LayoutRoom = { id: string; kind: string; name: string; agent_id?: string };
type FloorLayout = { rooms: LayoutRoom[] };

const roleByAgent: Record<string, string> = {
  alex: "Backend Engineer", bridget: "Frontend Lead", derek: "Developer", eli: "CTO", grady: "Release Lead",
  katrina: "Developer", kori: "Backend Lead", max: "Developer", quinn: "Backend Developer", ryan: "CEO",
  taylor: "Chief of Staff", trinity: "Social Media", zane: "QA",
};

function floorOneSeed(): OfficeSeed {
  const layout = JSON.parse(readFileSync(new URL("../layout/floor1.json", import.meta.url), "utf8")) as FloorLayout;
  const offices = layout.rooms.filter((room) => room.kind === "office" && room.agent_id);
  const seededRooms: Room[] = layout.rooms
    .filter((room) => room.kind === "meeting_room" || room.kind === "lounge")
    .map((room) => ({
      id: room.id,
      name: room.name,
      kind: room.kind as Room["kind"],
      floor: 1,
      actor_name: `room_${room.id}`,
    }));
  return {
    agents: offices.map((room) => {
      const agentId = room.agent_id!;
      return [agentId, room.name.replace(/'s office$/, ""), roleByAgent[agentId] ?? "Agent"] as const;
    }),
    rooms: seededRooms,
  };
}

export function getOfficeDbPath(): string {
  if (process.env.OFFICE_DB) return process.env.OFFICE_DB;
  if (process.platform === "win32" && process.env.LOCALAPPDATA) {
    return join(process.env.LOCALAPPDATA, "AgentWurkspace", "office.db");
  }
  return "./office.db";
}

export async function startOfficeServer(port = Number(process.env.PORT ?? 3000), dbPath = getOfficeDbPath()) {
  const server = createOfficeServer(new SqliteOfficeStorage(dbPath, floorOneSeed()));
  await new Promise<void>((resolveListen, reject) => {
    server.once("error", reject);
    server.listen(port, "127.0.0.1", () => {
      server.off("error", reject);
      resolveListen();
    });
  });
  return server;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  const server = await startOfficeServer();
  const address = server.address();
  if (address && typeof address === "object") {
    console.log(`Office Service listening on 127.0.0.1:${address.port}`);
  }
}
