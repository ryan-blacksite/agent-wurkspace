// Heartbeat: sets last_seen and drives lit.
// Contract rule (contract/office-state.schema.json, x-lit-rule): an office
// is lit only when last_seen is not null and the heartbeat age is at most
// 300 seconds. Otherwise lit is false regardless of status.
// Kori owns storage; this module is storage-agnostic so her service can
// mount it: call recordHeartbeat() from the heartbeat endpoint and
// refreshLit() before serving an office.

export const HEARTBEAT_MAX_AGE_SECONDS = 300;
export const HEARTBEAT_MAX_AGE_MS = HEARTBEAT_MAX_AGE_SECONDS * 1000;

export interface HeartbeatOffice {
  last_seen: string | null;
  lit: boolean;
  [key: string]: unknown;
}

export interface HeartbeatStore<T extends HeartbeatOffice = HeartbeatOffice> {
  getOffice(agentId: string): T | undefined;
  saveOffice(office: T): void;
}

function nowMs(now?: Date | number | string): number {
  if (now === undefined) return Date.now();
  if (typeof now === "number") return now;
  if (typeof now === "string") {
    const ms = Date.parse(now);
    if (Number.isNaN(ms)) throw new Error("now must be a date-time string when passed as a string");
    return ms;
  }
  return now.getTime();
}

/**
 * True only when last_seen is a valid date-time no more than 300 seconds
 * before now. A future timestamp counts as fresh (clock skew), an absent
 * or unparsable timestamp never lights the office.
 */
export function isLit(lastSeen: string | null | undefined, now?: Date | number | string): boolean {
  if (typeof lastSeen !== "string" || lastSeen.length === 0) return false;
  const seenMs = Date.parse(lastSeen);
  if (Number.isNaN(seenMs)) return false;
  return nowMs(now) - seenMs <= HEARTBEAT_MAX_AGE_MS;
}

/** Set last_seen to now and light the office. Mutates and returns office. */
export function applyHeartbeat<T extends HeartbeatOffice>(
  office: T,
  now?: Date | number | string,
): T {
  if (!office || typeof office !== "object") throw new Error("heartbeat needs an office object");
  const at = now === undefined ? new Date() : new Date(nowMs(now));
  if (Number.isNaN(at.getTime())) throw new Error("heartbeat needs a valid now");
  office.last_seen = at.toISOString();
  office.lit = true;
  return office;
}

/**
 * Recompute lit from the stored last_seen (for reads like GET /v1/floor).
 * Mutates office.lit and returns it.
 */
export function refreshLit<T extends HeartbeatOffice>(
  office: T,
  now?: Date | number | string,
): boolean {
  if (!office || typeof office !== "object") throw new Error("refreshLit needs an office object");
  office.lit = isLit(office.last_seen, now);
  return office.lit;
}

/**
 * Record one heartbeat against Kori's store. Throws for an empty agent id
 * or an unknown office so a missed heartbeat is loud, never silent.
 */
export function recordHeartbeat<T extends HeartbeatOffice>(
  store: HeartbeatStore<T>,
  agentId: string,
  now?: Date | number | string,
): T {
  if (!store || typeof store.getOffice !== "function" || typeof store.saveOffice !== "function") {
    throw new Error("heartbeat needs a store with getOffice/saveOffice");
  }
  if (typeof agentId !== "string" || agentId.length === 0) {
    throw new Error("heartbeat needs a non-empty agent id");
  }
  const office = store.getOffice(agentId);
  if (!office) throw new Error(`unknown office: ${agentId}`);
  applyHeartbeat(office, now);
  store.saveOffice(office);
  return office;
}
