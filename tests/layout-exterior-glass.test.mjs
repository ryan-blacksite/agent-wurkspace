import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const L = JSON.parse(readFileSync("layout/floor1.json", "utf8"));
const { x0, x1, y0, y1 } = L.bounds;
const near = (a, b) => Math.abs(a - b) < 0.3;

// Ryan, Dec 7: every office on an outside wall gets glass on that wall.
test("every office on an outside wall has window glass along it (AWK-12)", () => {
  const offices = L.rooms.filter((r) => r.kind === "office");
  let checked = 0;
  for (const r of offices) {
    const [rx0, ry0, rx1, ry1] = r.rect;
    const sides = [];
    if (near(rx0, x0)) sides.push({ fixed: 0, at: rx0, from: ry0, to: ry1 });
    if (near(rx1, x1)) sides.push({ fixed: 0, at: rx1, from: ry0, to: ry1 });
    if (near(ry0, y0)) sides.push({ fixed: 1, at: ry0, from: rx0, to: rx1 });
    if (near(ry1, y1)) sides.push({ fixed: 1, at: ry1, from: rx0, to: rx1 });
    for (const s of sides) {
      const free = 1 - s.fixed;
      const solid = L.walls.filter(
        (w) => w.kind !== "window" && w.kind !== "glass" && near(w.a[s.fixed], s.at) && near(w.b[s.fixed], s.at),
      );
      for (const w of solid) {
        const lo = Math.min(w.a[free], w.b[free]);
        const hi = Math.max(w.a[free], w.b[free]);
        assert.ok(hi <= s.from + 0.01 || lo >= s.to - 0.01, `${r.id} has a solid outside wall`);
      }
      checked++;
    }
  }
  assert.ok(checked >= 8, `only ${checked} outside office walls found`);
});
