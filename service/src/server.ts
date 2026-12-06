import { randomUUID } from "node:crypto";
import { DatabaseSync } from "node:sqlite";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export type OfficeStatus = "offline" | "idle" | "working" | "waiting";
export type Office = {
  agent_id: string; name: string; role: string; status: OfficeStatus; lit: boolean; floor: number;
  location: { kind: "own_office" | "meeting_room" | "lounge" | "away"; location_id: string | null };
  current_task: { title: string; link: string | null } | null; unread_mail: number;
  last_seen: string | null; decor_id: string | null; avatar_id: string | null;
  actor_names: { office: string; light: string; person: string };
};
export type Room = { id: string; name: string; kind: "meeting_room" | "lounge"; floor: number; actor_name: string };
export type Floor = { floor: number; rooms: Room[]; offices: Office[] };
export type StreamEvent = { type: "office.updated" | "mail.delivered" | "room.updated"; occurred_at: string; data: unknown };

const agents = [
  ["eli", "Eli", "CTO"], ["taylor", "Taylor", "Chief of Staff"], ["grady", "Grady", "Release Lead"],
  ["bridget", "Bridget", "Frontend Lead"], ["kori", "Kori", "Backend Lead"], ["katrina", "Katrina", "Developer"],
  ["trinity", "Trinity", "Social Media"], ["alex", "Alex", "Backend Engineer"], ["zane", "Zane", "QA"],
  ["quinn", "Quinn", "Backend Developer"], ["ryan", "Ryan", "CEO"],
] as const;
const rooms: Room[] = [
  { id: "boardroom", name: "Boardroom", kind: "meeting_room", floor: 1, actor_name: "room_boardroom" },
  { id: "recharge-lounge", name: "Recharge Lounge", kind: "lounge", floor: 1, actor_name: "room_recharge-lounge" },
];
const timestamp = () => new Date().toISOString();

export interface OfficeStorage {
  listOffices(): Office[];
  listRooms(): Room[];
  heartbeat(agentId: string, status: OfficeStatus, location?: Office["location"], currentTask?: Office["current_task"]): Office;
  deliverMail(to: string, subject: string, body: string, files: string[]): { mail_id: string; unread_mail: number };
  updateRoom(id: string, name: string): Room;
  readEvents(afterId: number): Array<{ id: number; event: StreamEvent }>;
  close(): void;
}

export class SqliteOfficeStorage implements OfficeStorage {
  private readonly db: DatabaseSync;
  constructor(path: string) {
    if (path !== ":memory:") mkdirSync(dirname(path), { recursive: true });
    this.db = new DatabaseSync(path, { timeout: 5000 });
    this.db.exec(`PRAGMA journal_mode = WAL;
      CREATE TABLE IF NOT EXISTS offices (
        agent_id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL, status TEXT NOT NULL,
        floor INTEGER NOT NULL, location_kind TEXT NOT NULL, location_id TEXT, current_task TEXT,
        last_seen TEXT, decor_id TEXT, avatar_id TEXT, unread_mail INTEGER NOT NULL DEFAULT 0
      );
      CREATE TABLE IF NOT EXISTS mail (
        mail_id TEXT PRIMARY KEY, recipient TEXT NOT NULL REFERENCES offices(agent_id), subject TEXT NOT NULL,
        body TEXT NOT NULL, files TEXT NOT NULL, delivered_at TEXT NOT NULL, read_at TEXT
      );
      CREATE TABLE IF NOT EXISTS stream_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT NOT NULL, occurred_at TEXT NOT NULL, data TEXT NOT NULL
      );
      CREATE TABLE IF NOT EXISTS rooms (id TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL, floor INTEGER NOT NULL);`);
    const insert = this.db.prepare(`INSERT OR IGNORE INTO offices(agent_id,name,role,status,floor,location_kind)
      VALUES(?,?,?,'offline',?, 'own_office')`);
    agents.forEach(([id, name, role], index) => insert.run(id, name, role, index < 11 ? 1 : 2));
    const insertRoom = this.db.prepare("INSERT OR IGNORE INTO rooms(id,name,kind,floor) VALUES(?,?,?,?)");
    rooms.forEach((room) => insertRoom.run(room.id, room.name, room.kind, room.floor));
  }
  private office(row: Record<string, unknown>, at = Date.now()): Office {
    const lastSeen = row.last_seen === null ? null : String(row.last_seen);
    const locationKind = String(row.location_kind) as Office["location"]["kind"];
    return {
      agent_id: String(row.agent_id), name: String(row.name), role: String(row.role),
      status: String(row.status) as OfficeStatus, lit: lastSeen !== null && at - Date.parse(lastSeen) <= 300_000,
      floor: Number(row.floor), location: { kind: locationKind, location_id: row.location_id === null ? null : String(row.location_id) },
      current_task: row.current_task === null ? null : JSON.parse(String(row.current_task)) as Office["current_task"],
      unread_mail: Number(row.unread_mail), last_seen: lastSeen,
      decor_id: row.decor_id === null ? null : String(row.decor_id), avatar_id: row.avatar_id === null ? null : String(row.avatar_id),
      actor_names: { office: `office_${row.agent_id}`, light: `light_${row.agent_id}`, person: `person_${row.agent_id}` },
    };
  }
  listOffices(): Office[] { return (this.db.prepare("SELECT * FROM offices ORDER BY floor, agent_id").all() as Record<string, unknown>[]).map((r) => this.office(r)); }
  listRooms(): Room[] {
    return (this.db.prepare("SELECT id,name,kind,floor FROM rooms ORDER BY floor,id").all() as Record<string, unknown>[])
      .map((room) => ({ id: String(room.id), name: String(room.name), kind: String(room.kind) as Room["kind"], floor: Number(room.floor), actor_name: `room_${room.id}` }));
  }
  private record(type: StreamEvent["type"], data: unknown): void {
    this.db.prepare("INSERT INTO stream_events(type,occurred_at,data) VALUES(?,?,?)").run(type, timestamp(), JSON.stringify(data));
  }
  heartbeat(agentId: string, status: OfficeStatus, location?: Office["location"], currentTask?: Office["current_task"]): Office {
    this.db.exec("BEGIN IMMEDIATE");
    try {
      const update = this.db.prepare(`UPDATE offices SET status=?,last_seen=?,location_kind=?,location_id=?,current_task=? WHERE agent_id=?`);
      const result = update.run(status, timestamp(), location?.kind ?? "own_office", location?.location_id ?? null, currentTask == null ? null : JSON.stringify(currentTask), agentId);
      if (Number(result.changes) !== 1) throw new RangeError("unknown_agent");
      const office = this.office(this.db.prepare("SELECT * FROM offices WHERE agent_id=?").get(agentId) as Record<string, unknown>);
      this.record("office.updated", { office });
      this.db.exec("COMMIT");
      return office;
    } catch (error) { this.db.exec("ROLLBACK"); throw error; }
  }
  deliverMail(to: string, subject: string, body: string, files: string[]): { mail_id: string; unread_mail: number } {
    const mailId = randomUUID();
    this.db.exec("BEGIN IMMEDIATE");
    try {
      const insert = this.db.prepare("INSERT INTO mail(mail_id,recipient,subject,body,files,delivered_at) VALUES(?,?,?,?,?,?)");
      insert.run(mailId, to, subject, body, JSON.stringify(files), timestamp());
      this.db.prepare("UPDATE offices SET unread_mail=unread_mail+1 WHERE agent_id=?").run(to);
      const unread = Number((this.db.prepare("SELECT unread_mail FROM offices WHERE agent_id=?").get(to) as { unread_mail: number }).unread_mail);
      this.record("mail.delivered", { agent_id: to, unread_mail: unread, mail_id: mailId });
      this.db.exec("COMMIT");
      return { mail_id: mailId, unread_mail: unread };
    } catch (error) { this.db.exec("ROLLBACK"); throw error; }
  }
  updateRoom(id: string, name: string): Room {
    const result = this.db.prepare("UPDATE rooms SET name=? WHERE id=?").run(name, id);
    if (Number(result.changes) !== 1) throw new RangeError("unknown_room");
    const room = this.listRooms().find((candidate) => candidate.id === id);
    if (!room) throw new RangeError("unknown_room");
    this.record("room.updated", { room });
    return room;
  }
  readEvents(afterId: number): Array<{ id: number; event: StreamEvent }> {
    return (this.db.prepare("SELECT id,type,occurred_at,data FROM stream_events WHERE id>? ORDER BY id").all(afterId) as Record<string, unknown>[])
      .map((row) => ({ id: Number(row.id), event: { type: String(row.type) as StreamEvent["type"], occurred_at: String(row.occurred_at), data: JSON.parse(String(row.data)) as unknown } }));
  }
  close(): void { this.db.close(); }
}

function send(res: ServerResponse, status: number, value: unknown): void {
  res.writeHead(status, { "content-type": "application/json; charset=utf-8" });
  res.end(JSON.stringify(value));
}
async function body(req: IncomingMessage): Promise<Record<string, unknown>> {
  let raw = "";
  for await (const chunk of req) { raw += chunk; if (raw.length > 1_000_000) throw new RangeError("body_too_large"); }
  const value: unknown = JSON.parse(raw || "{}");
  if (value === null || typeof value !== "object" || Array.isArray(value)) throw new TypeError("body_must_be_object");
  return value as Record<string, unknown>;
}
const validStatus = (value: unknown): value is OfficeStatus => ["offline", "idle", "working", "waiting"].includes(String(value));
function validLocation(value: unknown): value is Office["location"] {
  if (value === undefined) return true;
  if (!value || typeof value !== "object" || Array.isArray(value)) return false;
  const location = value as Record<string, unknown>;
  if (!["own_office", "meeting_room", "lounge", "away"].includes(String(location.kind))) return false;
  if (location.kind === "meeting_room" || location.kind === "lounge") return typeof location.location_id === "string" && location.location_id.length > 0;
  return location.location_id === null;
}
function validTask(value: unknown): value is Office["current_task"] {
  if (value === undefined || value === null) return true;
  if (typeof value !== "object" || Array.isArray(value)) return false;
  const task = value as Record<string, unknown>;
  if (typeof task.title !== "string" || task.title.length === 0 || !(typeof task.link === "string" || task.link === null)) return false;
  if (typeof task.link === "string") { try { new URL(task.link, "https://schema.invalid"); } catch { return false; } }
  return true;
}

export function createOfficeServer(storage: OfficeStorage = new SqliteOfficeStorage(process.env.OFFICE_DB_PATH ?? "./data/office.sqlite")) {
  const clients = new Set<ServerResponse>();
  const publish = (client: ServerResponse, row: { id: number; event: StreamEvent }) => {
    client.write(`id: ${row.id}\nevent: ${row.event.type}\ndata: ${JSON.stringify(row.event)}\n\n`);
  };
  const server = createServer(async (req: IncomingMessage, res: ServerResponse) => {
    const url = new URL(req.url ?? "/", "http://localhost");
    if (req.method === "GET" && url.pathname === "/v1/stream") {
      const requested = Number(req.headers["last-event-id"] ?? 0);
      let cursor = Number.isSafeInteger(requested) && requested >= 0 ? requested : 0;
      res.writeHead(200, { "content-type": "text/event-stream", "cache-control": "no-cache", connection: "keep-alive" });
      res.write(": connected\n\n");
      for (const row of storage.readEvents(cursor)) { publish(res, row); cursor = row.id; }
      clients.add(res);
      const timer = setInterval(() => {
        const rows = storage.readEvents(cursor);
        for (const row of rows) { publish(res, row); cursor = row.id; }
        res.write(": keepalive\n\n");
      }, 250);
      res.on("close", () => { clearInterval(timer); clients.delete(res); });
      return;
    }
    if (req.method === "GET" && url.pathname === "/v1/floor") {
      const raw = url.searchParams.get("floor");
      const floor = raw === null ? undefined : Number(raw);
      if (floor !== undefined && (!Number.isInteger(floor) || floor < 1 || floor > 5)) { send(res, 400, { error: "invalid_floor" }); return; }
      const offices = storage.listOffices();
      const floors = Array.from({ length: 5 }, (_, i) => i + 1).map((n) => ({ floor: n, rooms: storage.listRooms().filter((r) => r.floor === n), offices: offices.filter((o) => o.floor === n) }));
      send(res, 200, raw === null ? { floors } : floors[floor! - 1]); return;
    }
    if (req.method === "POST" && url.pathname === "/v1/heartbeat") {
      try {
        const value = await body(req);
        if (typeof value.agent_id !== "string" || !validStatus(value.status) || !validLocation(value.location) || !validTask(value.current_task)) {
          send(res, 400, { error: "invalid_heartbeat" }); return;
        }
        const office = storage.heartbeat(value.agent_id, value.status,
          value.location as Office["location"] | undefined, value.current_task as Office["current_task"] | undefined);
        send(res, 200, office);
      } catch (error) { send(res, error instanceof RangeError && error.message === "unknown_agent" ? 404 : 400, { error: error instanceof Error ? error.message : "invalid_heartbeat" }); }
      return;
    }
    if (req.method === "POST" && url.pathname === "/v1/mail") {
      try {
        const value = await body(req);
        if (typeof value.to !== "string" || typeof value.subject !== "string" || typeof value.body !== "string" ||
            (value.files !== undefined && (!Array.isArray(value.files) || value.files.some((file) => typeof file !== "string")))) {
          send(res, 400, { error: "invalid_mail" }); return;
        }
        const result = storage.deliverMail(value.to, value.subject, value.body, (value.files ?? []) as string[]);
        send(res, 201, result);
      } catch (error) { send(res, error instanceof Error && error.message.includes("FOREIGN KEY") ? 404 : 400, { error: "mail_delivery_failed" }); }
      return;
    }
    if (req.method === "PUT" && /^\/v1\/rooms\/[^/]+$/.test(url.pathname)) {
      try {
        const value = await body(req);
        if (typeof value.name !== "string" || value.name.trim().length === 0) { send(res, 400, { error: "invalid_room" }); return; }
        send(res, 200, storage.updateRoom(decodeURIComponent(url.pathname.split("/").at(-1)!), value.name.trim()));
      } catch (error) { send(res, error instanceof RangeError ? 404 : 400, { error: error instanceof Error ? error.message : "invalid_room" }); }
      return;
    }
    send(res, 404, { error: "not_found" });
  });
  server.on("close", () => { for (const client of clients) client.end(); clients.clear(); storage.close(); });
  return server;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  const port = Number(process.env.PORT ?? 3000);
  createOfficeServer().listen(port, "127.0.0.1", () => console.log(`Office Service listening on 127.0.0.1:${port}`));
}
