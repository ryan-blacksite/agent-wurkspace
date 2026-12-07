import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { startOfficeServer } from "./start.ts";

test("start entry point serves floor 1 offices from the layout on a random port", async () => {
  const directory = mkdtempSync(join(tmpdir(), "office-start-"));
  const server = await startOfficeServer(0, join(directory, "office.db"));
  const address = server.address();
  assert.ok(address && typeof address === "object");
  try {
    const response = await fetch(`http://127.0.0.1:${address.port}/v1/floor?floor=1`);
    assert.equal(response.status, 200);
    const floor = await response.json() as { floor: number; offices: { agent_id: string; name: string }[] };
    const layout = JSON.parse(readFileSync(new URL("../layout/floor1.json", import.meta.url), "utf8")) as {
      rooms: { kind: string; agent_id?: string; name: string }[];
    };
    const expected = layout.rooms.filter((room) => room.kind === "office" && room.agent_id)
      .map((room) => ({ agent_id: room.agent_id, name: room.name.replace(/'s office$/, "") }))
      .sort((left, right) => left.agent_id!.localeCompare(right.agent_id!));
    assert.equal(floor.floor, 1);
    assert.deepEqual(floor.offices.map(({ agent_id, name }) => ({ agent_id, name })), expected);
  } finally {
    await new Promise<void>((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
    rmSync(directory, { recursive: true, force: true });
  }
});
