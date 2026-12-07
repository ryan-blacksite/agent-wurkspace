import { randomUUID } from "node:crypto";
import { DatabaseSync } from "node:sqlite";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { isLit } from "../doorbells/heartbeat.ts";
import { createOfficeStreamHub, mailDeliveredEvent, officeUpdatedEvent, type OfficeStreamHub } from "../doorbells/stream.ts";

export type OfficeStatus = "offline" | "idle" | "working" | "waiting";
const OFFICE_STATUSES: readonly OfficeStatus[] = ["offline", "idle", "working", "waiting"];
export type Office = {
  agent_id: string; name: string; role: string; status: OfficeStatus; lit: boolean; floor: number;
  location: { kind: "own_office" | "meeting_room" | "lounge" | "away"; location_id: string | null };
  current_task: { title: string; link: string | null } | null; unread_mail: number;
  last_seen: string | null; decor_id: string | null; avatar_id: string | null;
  actor_names: { office: string; light: string; person: string };
};
export type Room = { id: string; name: string; kind: "meeting_room" | "lounge"; floor: number; actor_name: string };
export type Floor = { floor: number; rooms: Room[]; offices: Office[] };
export type OfficeSeed = { agents: readonly (readonly [string, string, string])[]; rooms: readonly Room[] };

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
  deliverMail(to: string, subject: string, body: string, files: string[]): { mail_id: string; unread_mail: number };
  heartbeat(agentId: string, status?: OfficeStatus): Office | undefined;
  close(): void;
}

export class SqliteOfficeStorage implements OfficeStorage {
  private readonly db: DatabaseSync;
  constructor(path: string, seed?: OfficeSeed) {
    if (path !== ":memory:") mkdirSync(dirname(path), { recursive: true });
    this.db = new DatabaseSync(path, { timeout: 5000 });
    this.db.exec(`PRAGMA journal_mode = WAL;
      PRAGMA foreign_keys = ON;
      CREATE TABLE IF NOT EXISTS offices (
        agent_id TEXT PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL, status TEXT NOT NULL,
        floor INTEGER NOT NULL, location_kind TEXT NOT NULL, location_id TEXT, current_task TEXT,
        last_seen TEXT, decor_id TEXT, avatar_id TEXT, unread_mail INTEGER NOT NULL DEFAULT 0
      );
      CREATE TABLE IF NOT EXISTS mail (
        mail_id TEXT PRIMARY KEY, recipient TEXT NOT NULL REFERENCES offices(agent_id), subject TEXT NOT NULL,
        body TEXT NOT NULL, files TEXT NOT NULL, delivered_at TEXT NOT NULL, read_at TEXT
      );
      CREATE TABLE IF NOT EXISTS rooms (id TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL, floor INTEGER NOT NULL);`);
    const officeCount = Number((this.db.prepare("SELECT COUNT(*) AS count FROM offices").get() as { count: number }).count);
    if (seed ? officeCount === 0 : true) {
      const insert = this.db.prepare(`INSERT OR IGNORE INTO offices(agent_id,name,role,status,floor,location_kind)
        VALUES(?,?,?,'offline',?, 'own_office')`);
      (seed?.agents ?? agents).forEach(([id, name, role], index) => insert.run(id, name, role, seed ? 1 : index < 11 ? 1 : 2));
      const insertRoom = this.db.prepare("INSERT OR IGNORE INTO rooms(id,name,kind,floor) VALUES(?,?,?,?)");
      (seed?.rooms ?? rooms).forEach((room) => insertRoom.run(room.id, room.name, room.kind, room.floor));
    }
  }
  private office(row: Record<string, unknown>, at = Date.now()): Office {
    const lastSeen = row.last_seen === null ? null : String(row.last_seen);
    const locationKind = String(row.location_kind) as Office["location"]["kind"];
    return {
      agent_id: String(row.agent_id), name: String(row.name), role: String(row.role),
      status: String(row.status) as OfficeStatus, lit: isLit(lastSeen, at),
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
  deliverMail(to: string, subject: string, body: string, files: string[]): { mail_id: string; unread_mail: number } {
    const mailId = randomUUID();
    this.db.exec("BEGIN IMMEDIATE");
    try {
      const insert = this.db.prepare("INSERT INTO mail(mail_id,recipient,subject,body,files,delivered_at) VALUES(?,?,?,?,?,?)");
      insert.run(mailId, to, subject, body, JSON.stringify(files), timestamp());
      this.db.prepare("UPDATE offices SET unread_mail=unread_mail+1 WHERE agent_id=?").run(to);
      const unread = Number((this.db.prepare("SELECT unread_mail FROM offices WHERE agent_id=?").get(to) as { unread_mail: number }).unread_mail);
      this.db.exec("COMMIT");
      return { mail_id: mailId, unread_mail: unread };
    } catch (error) { this.db.exec("ROLLBACK"); throw error; }
  }
  /** Record a heartbeat: set last_seen to now (lit follows the 300-second rule on read), and the status when the
   *  watcher sends one. Offices are seeded offline, so without a status an office stays dark however often it beats.
   *  Undefined for an unknown agent. */
  heartbeat(agentId: string, status?: OfficeStatus): Office | undefined {
    const result = status === undefined
      ? this.db.prepare("UPDATE offices SET last_seen=? WHERE agent_id=?").run(timestamp(), agentId)
      : this.db.prepare("UPDATE offices SET last_seen=?, status=? WHERE agent_id=?").run(timestamp(), status, agentId);
    if (Number(result.changes) === 0) return undefined;
    return this.office(this.db.prepare("SELECT * FROM offices WHERE agent_id=?").get(agentId) as Record<string, unknown>);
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
export function createOfficeServer(storage: OfficeStorage = new SqliteOfficeStorage(process.env.OFFICE_DB_PATH ?? "./data/office.sqlite"), hub: OfficeStreamHub = createOfficeStreamHub()) {
  const server = createServer(async (req: IncomingMessage, res: ServerResponse) => {
    const url = new URL(req.url ?? "/", "http://localhost");
    if (req.method === "GET" && url.pathname === "/v1/floor") {
      const raw = url.searchParams.get("floor");
      const floor = raw === null ? undefined : Number(raw);
      if (floor !== undefined && (!Number.isInteger(floor) || floor < 1 || floor > 5)) { send(res, 400, { error: "invalid_floor" }); return; }
      const offices = storage.listOffices();
      const floors = Array.from({ length: 5 }, (_, i) => i + 1).map((n) => ({ floor: n, rooms: storage.listRooms().filter((r) => r.floor === n), offices: offices.filter((o) => o.floor === n) }));
      send(res, 200, raw === null ? { floors } : floors[floor! - 1]); return;
    }
    if (req.method === "GET" && url.pathname === "/v1/stream") { hub.handleConnection(req, res); return; }
    if (req.method === "POST" && url.pathname === "/v1/heartbeat") {
      try {
        const value = await body(req);
        if (typeof value.agent_id !== "string" || value.agent_id.length === 0 ||
            (value.status !== undefined && !OFFICE_STATUSES.includes(value.status as OfficeStatus))) {
          send(res, 400, { error: "invalid_heartbeat" }); return;
        }
        const office = storage.heartbeat(value.agent_id, value.status as OfficeStatus | undefined);
        if (!office) { send(res, 404, { error: "unknown_office" }); return; }
        hub.publish(officeUpdatedEvent(office));
        send(res, 200, office);
      } catch { send(res, 400, { error: "heartbeat_failed" }); }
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
        hub.publish(mailDeliveredEvent(value.to, result.unread_mail, undefined, result.mail_id));
        send(res, 201, result);
      } catch (error) { send(res, error instanceof Error && error.message.includes("FOREIGN KEY") ? 404 : 400, { error: "mail_delivery_failed" }); }
      return;
    }
    send(res, 404, { error: "not_found" });
  });
  server.on("close", () => storage.close());
  return server;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  const port = Number(process.env.PORT ?? 3000);
  createOfficeServer().listen(port, "127.0.0.1", () => console.log(`Office Service listening on 127.0.0.1:${port}`));
}
