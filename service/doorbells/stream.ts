// Office live stream (GET /v1/stream) backend piece.
// Kori owns storage, GET /v1/floor and mail delivery. This module owns
// the SSE event shape and fan-out so Kori's service can mount it:
//   import { createOfficeStreamHub } from "./stream.js";
//   const hub = createOfficeStreamHub();
//   app.get("/v1/stream", (req, res) => hub.handleConnection(req, res));
//   hub.publish(officeUpdatedEvent(office));
// SSE wire rule (contract/office-state.schema.json): the SSE event name
// equals the streamEvent type, and data is a JSON streamEvent.

export type StreamEventType = "office.updated" | "mail.delivered" | "room.updated";

export const STREAM_EVENT_TYPES: readonly StreamEventType[] = [
  "office.updated",
  "mail.delivered",
  "room.updated",
];

export const HEARTBEAT_MAX_AGE_SECONDS = 300;

export interface OfficeLocation {
  kind: "own_office" | "meeting_room" | "lounge" | "away";
  location_id: string | null;
}

export interface Office {
  agent_id: string;
  name: string;
  role: string;
  status: "offline" | "idle" | "working" | "waiting";
  lit: boolean;
  floor: number;
  location: OfficeLocation;
  current_task: { title: string; link: string | null } | null;
  unread_mail: number;
  last_seen: string | null;
  decor_id: string | null;
  avatar_id: string | null;
  actor_names?: { office: string; light: string; person: string };
  [key: string]: unknown;
}

export interface Room {
  id: string;
  name: string;
  kind: "meeting_room" | "lounge";
  floor?: number;
  actor_name?: string;
  [key: string]: unknown;
}

export interface OfficeUpdatedData {
  office: Office;
}

export interface MailDeliveredData {
  agent_id: string;
  unread_mail: number;
  mail_id?: string;
}

export interface RoomUpdatedData {
  room: Room;
}

export type StreamEventData = OfficeUpdatedData | MailDeliveredData | RoomUpdatedData;

export interface StreamEvent {
  type: StreamEventType;
  occurred_at: string;
  data: StreamEventData;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isValidDateTime(value: unknown): value is string {
  if (typeof value !== "string" || value.length === 0) return false;
  const ms = Date.parse(value);
  return !Number.isNaN(ms);
}

function checkOffice(office: unknown, where: string): void {
  if (!isRecord(office)) throw new Error(`${where} needs an office object`);
  const o = office as Record<string, unknown>;
  for (const key of [
    "agent_id",
    "name",
    "role",
    "status",
    "lit",
    "floor",
    "location",
    "current_task",
    "unread_mail",
    "last_seen",
    "decor_id",
    "avatar_id",
  ]) {
    if (!(key in o)) throw new Error(`${where}.office is missing ${key}`);
  }
  if (typeof o["agent_id"] !== "string" || (o["agent_id"] as string).length === 0) {
    throw new Error(`${where}.office needs a non-empty agent_id`);
  }
  if (!["offline", "idle", "working", "waiting"].includes(o["status"] as string)) {
    throw new Error(`${where}.office has a bad status`);
  }
  if (typeof o["lit"] !== "boolean") {
    throw new Error(`${where}.office needs a boolean lit`);
  }
  if (typeof o["floor"] !== "number" || (o["floor"] as number) < 1 || (o["floor"] as number) > 5) {
    throw new Error(`${where}.office needs floor 1-5`);
  }
  if (!isRecord(o["location"])) throw new Error(`${where}.office needs a location object`);
  const loc = o["location"] as Record<string, unknown>;
  if (!["own_office", "meeting_room", "lounge", "away"].includes(loc["kind"] as string)) {
    throw new Error(`${where}.office.location has a bad kind`);
  }
  if (!("location_id" in loc)) throw new Error(`${where}.office.location is missing location_id`);
  if (typeof o["unread_mail"] !== "number" || (o["unread_mail"] as number) < 0) {
    throw new Error(`${where}.office needs unread_mail >= 0`);
  }
  if (o["last_seen"] !== null && !isValidDateTime(o["last_seen"])) {
    throw new Error(`${where}.office needs last_seen as date-time or null`);
  }
}

function checkRoom(room: unknown, where: string): void {
  if (!isRecord(room)) throw new Error(`${where} needs a room object`);
  const r = room as Record<string, unknown>;
  for (const key of ["id", "name", "kind"]) {
    if (!(key in r)) throw new Error(`${where}.room is missing ${key}`);
  }
  if (typeof r["id"] !== "string" || (r["id"] as string).length === 0) {
    throw new Error(`${where}.room needs a non-empty id`);
  }
  if (typeof r["name"] !== "string" || (r["name"] as string).length === 0) {
    throw new Error(`${where}.room needs a non-empty name`);
  }
  if (!["meeting_room", "lounge"].includes(r["kind"] as string)) {
    throw new Error(`${where}.room has a bad kind`);
  }
}

/** Throw when the event does not match the office-state contract. */
export function validateStreamEvent(event: unknown): asserts event is StreamEvent {
  if (!isRecord(event)) throw new Error("stream event must be an object");
  const e = event as Record<string, unknown>;
  if (!STREAM_EVENT_TYPES.includes(e["type"] as StreamEventType)) {
    throw new Error(`stream event needs type one of ${STREAM_EVENT_TYPES.join(", ")}`);
  }
  if (!isValidDateTime(e["occurred_at"])) {
    throw new Error("stream event needs occurred_at as a date-time string");
  }
  if (!isRecord(e["data"])) throw new Error("stream event needs a data object");
  const data = e["data"] as Record<string, unknown>;
  switch (e["type"]) {
    case "office.updated":
      if (!("office" in data)) throw new Error("office.updated needs data.office");
      checkOffice(data["office"], "office.updated");
      break;
    case "mail.delivered":
      if (typeof data["agent_id"] !== "string" || (data["agent_id"] as string).length === 0) {
        throw new Error("mail.delivered needs a non-empty data.agent_id");
      }
      if (typeof data["unread_mail"] !== "number" || (data["unread_mail"] as number) < 0) {
        throw new Error("mail.delivered needs data.unread_mail >= 0");
      }
      if ("mail_id" in data && data["mail_id"] !== undefined) {
        if (typeof data["mail_id"] !== "string" || (data["mail_id"] as string).length === 0) {
          throw new Error("mail.delivered needs data.mail_id as a non-empty string when present");
        }
      }
      break;
    case "room.updated":
      if (!("room" in data)) throw new Error("room.updated needs data.room");
      checkRoom(data["room"], "room.updated");
      break;
    default:
      throw new Error(`unknown stream event type: ${String(e["type"])}`);
  }
}

/** Build helpers so publishers never hand-format the envelope. */
export function officeUpdatedEvent(office: Office, occurredAt?: string): StreamEvent {
  const event: StreamEvent = {
    type: "office.updated",
    occurred_at: occurredAt ?? new Date().toISOString(),
    data: { office },
  };
  validateStreamEvent(event);
  return event;
}

export function mailDeliveredEvent(
  agentId: string,
  unreadMail: number,
  occurredAt?: string,
  mailId?: string,
): StreamEvent {
  const data: MailDeliveredData = { agent_id: agentId, unread_mail: unreadMail };
  if (mailId !== undefined) data.mail_id = mailId;
  const event: StreamEvent = {
    type: "mail.delivered",
    occurred_at: occurredAt ?? new Date().toISOString(),
    data,
  };
  validateStreamEvent(event);
  return event;
}

export function roomUpdatedEvent(room: Room, occurredAt?: string): StreamEvent {
  const event: StreamEvent = {
    type: "room.updated",
    occurred_at: occurredAt ?? new Date().toISOString(),
    data: { room },
  };
  validateStreamEvent(event);
  return event;
}

/** One SSE frame: optional monotonic id (required on the wire for replay), event name equals type. */
export function formatSseEvent(event: StreamEvent, id?: number): string {
  validateStreamEvent(event);
  const idLine = id === undefined ? "" : `id: ${id}\n`;
  return `${idLine}event: ${event.type}\ndata: ${JSON.stringify(event)}\n\n`;
}

export interface StoredStreamEvent {
  id: number;
  event: StreamEvent;
}

export type StreamListener = (stored: StoredStreamEvent) => void;

export interface SseConnection {
  writeHead(status: number, headers: Record<string, string>): void;
  write(chunk: string): void;
  on(event: "close", listener: () => void): void;
}

export interface StreamConnectionRequest {
  headers?: Record<string, string | string[] | undefined>;
  on(event: "close", listener: () => void): void;
}

export interface OfficeStreamHub {
  publish(event: StreamEvent): void;
  subscribe(listener: StreamListener): () => void;
  subscriberCount(): number;
  /** Count of events persisted for Last-Event-ID replay. */
  persistedEventCount(): number;
  /** Mount on GET /v1/stream. Works with Express or plain Node http. */
  handleConnection(req: StreamConnectionRequest, res: SseConnection): () => void;
}

function readLastEventId(headers: StreamConnectionRequest["headers"]): number {
  if (!headers) return 0;
  const raw = headers["last-event-id"] ?? headers["Last-Event-ID"];
  if (raw === undefined) return 0;
  const value = Array.isArray(raw) ? raw[0] : raw;
  const parsed = Number(value);
  return Number.isFinite(parsed) && parsed >= 0 ? parsed : 0;
}

export function createOfficeStreamHub(): OfficeStreamHub {
  const listeners = new Set<StreamListener>();
  const history: StoredStreamEvent[] = [];
  let nextId = 1;
  return {
    publish(event: StreamEvent): void {
      validateStreamEvent(event);
      const stored: StoredStreamEvent = { id: nextId++, event };
      history.push(stored);
      for (const listener of [...listeners]) listener(stored);
    },
    subscribe(listener: StreamListener): () => void {
      if (typeof listener !== "function") throw new Error("stream listener must be a function");
      listeners.add(listener);
      return () => {
        listeners.delete(listener);
      };
    },
    subscriberCount(): number {
      return listeners.size;
    },
    persistedEventCount(): number {
      return history.length;
    },
    handleConnection(req, res): () => void {
      res.writeHead(200, {
        "content-type": "text/event-stream",
        "cache-control": "no-cache",
        connection: "keep-alive",
      });
      res.write(": ok\n\n");
      const lastEventId = readLastEventId(req.headers);
      for (const stored of history) {
        if (stored.id > lastEventId) {
          res.write(formatSseEvent(stored.event, stored.id));
        }
      }
      const listener: StreamListener = (stored) => {
        res.write(formatSseEvent(stored.event, stored.id));
      };
      listeners.add(listener);
      const cleanup = (): void => {
        listeners.delete(listener);
      };
      req.on("close", cleanup);
      if (typeof (res.on as unknown) === "function") {
        res.on("close", cleanup);
      }
      return cleanup;
    },
  };
}
