import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import {
  createOfficeStreamHub,
  formatSseEvent,
  mailDeliveredEvent,
  officeUpdatedEvent,
  roomUpdatedEvent,
  validateStreamEvent,
  STREAM_EVENT_TYPES,
  type Office,
  type Room,
  type StreamEvent,
} from "./stream.ts";

const here = dirname(fileURLToPath(import.meta.url));
const candidates = [
  join(here, "..", "..", "contract", "office-state.schema.json"),
  join(here, "..", "..", "..", "contract", "office-state.schema.json"),
  join(here, "contract", "office-state.schema.json"),
];

type SchemaDoc = { [key: string]: SchemaDoc };

function loadSchema(): { schema: SchemaDoc; path: string } {
  for (const path of candidates) {
    if (existsSync(path)) {
      return { schema: JSON.parse(readFileSync(path, "utf8")) as SchemaDoc, path };
    }
  }
  throw new Error(
    `office-state.schema.json not found; tried ${candidates.join(", ")}. ` +
      `In agent-wurkspace it lives at contract/office-state.schema.json.`,
  );
}

function sampleOffice(overrides: Partial<Office> = {}): Office {
  return {
    agent_id: "alex",
    name: "Alex Rivera",
    role: "Backend engineer",
    status: "working",
    lit: true,
    floor: 1,
    location: { kind: "own_office", location_id: null },
    current_task: null,
    unread_mail: 0,
    last_seen: new Date().toISOString(),
    decor_id: null,
    avatar_id: null,
    ...overrides,
  };
}

function sampleRoom(overrides: Partial<Room> = {}): Room {
  return { id: "focus-1", name: "Focus room", kind: "meeting_room", ...overrides };
}

describe("stream contract", () => {
  it("matches the office-state schema event types and lit rule", () => {
    const { schema, path } = loadSchema();
    assert.ok(path.length > 0);
    const eventDef = schema?.$defs?.streamEvent;
    assert.ok(eventDef, "schema needs $defs.streamEvent");
    assert.deepEqual([...(eventDef.properties.type.enum as unknown as string[])].sort(), [...STREAM_EVENT_TYPES].sort());
    const http = schema?.["x-http-contract"]?.["GET /v1/stream"];
    assert.ok(http, "schema needs x-http-contract for GET /v1/stream");
    assert.deepEqual([...(http.eventTypes as unknown as string[])].sort(), [...STREAM_EVENT_TYPES].sort());
    assert.match(http.response as unknown as string, /event name is type/i);
    assert.match(http.response as unknown as string, /JSON-encoded streamEvent/);
    assert.equal(schema?.["x-lit-rule"]?.heartbeatMaximumAgeSeconds, 300);
  });

  it("validates every event shape against the schema", () => {
    const { schema } = loadSchema();
    const required = schema.$defs.streamEvent.required as unknown as string[];
    assert.ok(required.includes("type") && required.includes("occurred_at") && required.includes("data"));

    const now = new Date().toISOString();
    const events: StreamEvent[] = [
      officeUpdatedEvent(sampleOffice(), now),
      mailDeliveredEvent("alex", 2, now, "mail-1"),
      roomUpdatedEvent(sampleRoom(), now),
    ];
    assert.equal(events.length, 3);
    for (const event of events) {
      assert.doesNotThrow(() => validateStreamEvent(event));
      assert.ok(isValidDateTimeLoose(event.occurred_at));
    }
  });

  it("rejects bad types, timestamps and data", () => {
    const now = new Date().toISOString();
    assert.throws(() => validateStreamEvent({ type: "nope", occurred_at: now, data: {} }), /type/);
    assert.throws(
      () => validateStreamEvent({ type: "office.updated", occurred_at: "not-a-date", data: {} }),
      /occurred_at/,
    );
    assert.throws(
      () => validateStreamEvent({ type: "office.updated", occurred_at: now, data: {} }),
      /data\.office/,
    );
    assert.throws(
      () => validateStreamEvent({ type: "mail.delivered", occurred_at: now, data: { agent_id: "", unread_mail: 0 } }),
      /agent_id/,
    );
    assert.throws(
      () => validateStreamEvent({ type: "room.updated", occurred_at: now, data: { room: { id: "", name: "", kind: "lounge" } } }),
      /id/,
    );
  });
});

describe("SSE framing", () => {
  it("uses the event name as type and JSON data", () => {
    const office = sampleOffice();
    for (const event of [
      officeUpdatedEvent(office),
      mailDeliveredEvent("alex", 1, new Date().toISOString(), "mail-2"),
      roomUpdatedEvent(sampleRoom()),
    ]) {
      const frame = formatSseEvent(event);
      assert.match(frame, new RegExp(`^event: ${event.type}\\n`));
      const dataLine = frame
        .split("\n")
        .find((line) => line.startsWith("data: "));
      assert.ok(dataLine);
      const parsed = JSON.parse(dataLine.slice("data: ".length));
      assert.deepEqual(parsed, JSON.parse(JSON.stringify(event)));
      assert.equal(parsed.type, event.type);
    }
  });

  it("includes id lines when an event id is provided", () => {
    const event = mailDeliveredEvent("alex", 1, new Date().toISOString(), "mail-9");
    const frame = formatSseEvent(event, 42);
    assert.match(frame, /^id: 42\nevent: mail\.delivered\n/);
  });
});

describe("OfficeStreamHub", () => {
  it("publishes to subscribers and unsubscribes", () => {
    const hub = createOfficeStreamHub();
    const seen: StreamEvent[] = [];
    const off = hub.subscribe((stored) => {
      seen.push(stored.event);
    });
    assert.equal(hub.subscriberCount(), 1);
    const event = mailDeliveredEvent("alex", 1);
    hub.publish(event);
    assert.equal(seen.length, 1);
    assert.equal(seen[0]?.type, "mail.delivered");
    off();
    assert.equal(hub.subscriberCount(), 0);
    hub.publish(mailDeliveredEvent("alex", 2));
    assert.equal(seen.length, 1);
  });

  it("refuses invalid publishes so failures are loud", () => {
    const hub = createOfficeStreamHub();
    assert.throws(() => hub.publish({ type: "nope" } as unknown as StreamEvent), /type/);
  });

  it("streams frames to an SSE connection", () => {
    const hub = createOfficeStreamHub();
    const writes: string[] = [];
    let status = 0;
    const headers: Record<string, string> = {};
    const closeHandlers: Array<() => void> = [];
    const req = { on: (name: "close", fn: () => void): void => {
      if (name === "close") closeHandlers.push(fn);
    } };
    const res = {
      writeHead: (code: number, h: Record<string, string>): void => {
        status = code;
        Object.assign(headers, h);
      },
      write: (chunk: string): void => {
        writes.push(chunk);
      },
      on: (name: "close", fn: () => void): void => {
        if (name === "close") closeHandlers.push(fn);
      },
    };
    const cleanup = hub.handleConnection(req, res);
    assert.equal(status, 200);
    assert.equal(headers["content-type"], "text/event-stream");
    hub.publish(roomUpdatedEvent(sampleRoom()));
    assert.ok(writes.some((chunk) => chunk.includes("event: room.updated")));
    cleanup();
    assert.equal(hub.subscriberCount(), 0);
  });

  it("persists events and replays after Last-Event-ID on connect", () => {
    const hub = createOfficeStreamHub();
    hub.publish(officeUpdatedEvent(sampleOffice({ agent_id: "kori" })));
    hub.publish(mailDeliveredEvent("kori", 1, new Date().toISOString(), "mail-a"));
    assert.equal(hub.persistedEventCount(), 2);

    const writes: string[] = [];
    const req = {
      headers: { "last-event-id": "0" },
      on: (): void => {},
    };
    const res = {
      writeHead: (): void => {},
      write: (chunk: string): void => {
        writes.push(chunk);
      },
      on: (): void => {},
    };
    hub.handleConnection(req, res);
    const body = writes.join("");
    const ids = body.split("\n").filter((line) => line.startsWith("id: ")).map((line) => Number(line.slice(4)));
    assert.deepEqual(ids, [1, 2]);
    assert.ok(body.includes("office.updated"));
    assert.ok(body.includes("mail.delivered"));
    assert.ok(body.includes('"mail_id":"mail-a"'));
  });

  it("replays only events newer than Last-Event-ID", () => {
    const hub = createOfficeStreamHub();
    hub.publish(mailDeliveredEvent("kori", 1, new Date().toISOString(), "first"));
    hub.publish(mailDeliveredEvent("kori", 2, new Date().toISOString(), "second"));

    const writes: string[] = [];
    const req = {
      headers: { "last-event-id": "1" },
      on: (): void => {},
    };
    const res = {
      writeHead: (): void => {},
      write: (chunk: string): void => {
        writes.push(chunk);
      },
      on: (): void => {},
    };
    hub.handleConnection(req, res);
    const body = writes.join("");
    assert.ok(!body.includes('"mail_id":"first"'));
    assert.ok(body.includes('"mail_id":"second"'));
    assert.equal(body.match(/^id: /gm)?.length, 1);
  });
});

function isValidDateTimeLoose(value: string): boolean {
  return !Number.isNaN(Date.parse(value));
}
