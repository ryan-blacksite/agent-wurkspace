import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const L = JSON.parse(readFileSync("layout/floor1.json", "utf8"));
const room = (id) => L.rooms.find((r) => r.id === id);
const overlaps = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];

test("floor 1 stairs sit enclosed in the break room's left corner (AWK-12)", () => {
  const stairs = room("stairs");
  const kitchen = room("kitchen");
  assert.ok(stairs, "layout/floor1.json has no stairs room; run make_layout.py");
  assert.equal(stairs.actor_name, "stairs");
  const [, sy0, sx1, sy1] = stairs.rect;
  const [kx0, ky0, , ky1] = kitchen.rect;
  assert.equal(sx1, kx0, "the stairwell sits on the kitchen's left side");
  assert.deepEqual([sy0, sy1], [ky0, ky1], "same depth as the kitchen, street wall to the hall");
});

test("the space in front of the lift stays open", () => {
  const stairs = room("stairs");
  const lift = room("elevators");
  // the strip of front hall right in front of the lift doors
  const front = [lift.rect[2], lift.rect[1], lift.rect[2] + 3, lift.rect[3]];
  assert.ok(!overlaps(stairs.rect, front));
  for (const b of stairs.boxes) {
    const [x, y] = b.center;
    assert.ok(x >= stairs.rect[0] && x <= stairs.rect[2] && y >= stairs.rect[1] && y <= stairs.rect[3], `${b.name} is outside the stairwell`);
  }
});

test("the switchback climbs one storey and the doorway is clear of the treads", () => {
  const stairs = room("stairs");
  const tops = stairs.boxes.filter((b) => b.kind === "tread").map((b) => b.center[2] + b.size[2] / 2);
  assert.equal(Math.max(...tops).toFixed(3), L.wall_height.toFixed(3));
  const wall = L.walls.find((w) => w.kind === "solid" && w.door && w.a[0] === stairs.rect[2] && w.b[0] === stairs.rect[2]);
  assert.ok(wall, "the stairwell partition needs a doorway");
  const lo = Math.min(wall.a[1], wall.b[1]);
  const [d0, dw] = wall.door;
  const door = [stairs.rect[2] - 1.0, lo + d0, stairs.rect[2], lo + d0 + dw];   // a metre inside the doorway
  for (const b of stairs.boxes.filter((x) => x.kind === "tread")) {
    const r = [b.center[0] - b.size[0] / 2, b.center[1] - b.size[1] / 2, b.center[0] + b.size[0] / 2, b.center[1] + b.size[1] / 2];
    assert.ok(!overlaps(r, door), `${b.name} blocks the doorway`);
  }
});
