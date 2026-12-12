"""Job 16, city_towers: real-scale towers for the new downtown (label prefix towx_, folder City/Towers).

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the
world."  The old city's buildings were "tiny little buildings", so the city is rebuilt at real downtown scale; this job
is the skyline.

What it builds (one generated mesh and ONE actor per block, plus one instanced actor for the aircraft lights):
- core / midrise blocks: a podium (3-6 storeys, storefronts, a parapet, planters) carrying one or two towers (30-60 m
  footprints, heights from city_plan.HEIGHTS), a glazed sky bridge between a pair.
- paseo blocks (column A): one tower set back 25 m from x -7330 (the storefront podium is job 18's, not built here).
- landmark block C-N1: a 600 m supertall: a rounded-triangle plan that tapers and twists in stacked yawed steps, three
  setbacks with sky gardens, a lit crown, a spire and glowing corner lines for the night.
Forms: setbacks, chamfered / rounded corners, tapers, twists (stacks of yawed boxes), cylinders, crystals, art-deco
stepped towers, shard triangles, split tops, cantilevered stacks.
Finish (quality pass):
- Every piece is a closed solid where it can be seen: proud bands, slabs and cantilevers have undersides, so no sky shows
  through as a bright sliver. Twist steps are joined by a thin dark metal fin plate (real depth) instead of a pale slab.
- Bases: towers on the ground stand on a colonnade with a recessed double-height lobby under a dark metal canopy slab,
  plus an entrance canopy toward the street; towers on a podium get a dark metal base trim. Podiums have a stone base
  course with depth, a parapet and planters that stay clear of the towers.
- Roofs: a parapet with depth (glass screen or metal-clad, dark inner face, metal coping), a louvred mechanical
  penthouse, rooftop plant, a window-cleaning crane; lanterns, blade fins, screens and masts sized from tower height.
- Every tower gets its own child instances of its glass styles (tint, panel width, mullion / transom width, spandrel
  height, blinds), and mechanical floors use a dark louvre version of the tower's own wall.
Curtain walls come from job 12's library in /Game/Bay/SkylineDetail (MI_Sky_<Style>_Flat on flat faces, _Round on
curved faces); that material maps from the actor frame and Size params, and paints any up / down face as roof, so caps
never use a glass slot. If a name is missing it falls back (see the log).

Blocks listed in city_plan.REAL_BUILDINGS are skipped: one of our own enterable buildings (job 22, city_hq_kit.py) stands
there instead. To swap a skyscraper for a real building add one line to REAL_BUILDINGS in city_plan.py and re-run this
script and city_hq_kit.py; remove the line and re-run both to get the generated tower back.
Blocks marked needs_grading in unreal/Scripts/city_grid_terrain.json are skipped; if that file is missing every block
is built (logged). Each block draws from random.Random(city_plan.seed(block)), so a re-run gives the same towers; finish
details draw from a separate per-tower generator so they never change which tower a block gets.

Removes: only actors labelled towx_*. Re-running is safe. Never saves.
Run in the live editor:   py "Scripts/city_towers.py"
Log: city_towers.txt next to this script.
"""
import json
import math
import os
import random
import re
import sys
import traceback

import unreal

try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:   # noqa: E722
    _HERE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts")
for _p in (_HERE, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import city_plan  # noqa: E402

P = "towx_"
FOLDER = "City/Towers"
GAME = "/Game/City/Towers"
MESHD = GAME
MATD = GAME
SKYD = "/Game/Bay/SkylineDetail"
CUBE, SPHERE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Sphere"
BLOCKSPAN = 9000.0     # SizeX / SizeY of flat-mapped parts: covers the whole 90 m block, so panels run on ~150 cm everywhere
HALF_BLOCK = 4500.0
G = city_plan.G
ST = city_plan.STOREY
FLIP = True            # winding of generated meshes, same convention as tower_city_bay.py
L = []
INFO = []              # one line per tower for the log
BEACONS = []           # world (x, y, z) of aircraft warning lights
VARIANTS = {}          # style token ("Bronze#7", "Bronze#7L") -> child instance parameters
VAR_N = [0]


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


# =====================================================================================================================
# pure geometry (no Unreal calls below until "Unreal side")
# =====================================================================================================================
def rect_pts(hx, hy):
    return [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]


def ngon_pts(r, k, rot=0.0):
    return [(r * math.cos(rot + 2 * math.pi * i / k), r * math.sin(rot + 2 * math.pi * i / k)) for i in range(k)]


def bevel(pts, t, n):
    """Closed CCW polygon -> outline [(x, y, round)]; round marks the edge from this point to the next as curved.
    Each corner is cut back by distance t: n == 0 a straight chamfer, n > 0 a quadratic arc of n segments."""
    out = []
    m = len(pts)
    for k in range(m):
        c, a_, b_ = pts[k], pts[k - 1], pts[(k + 1) % m]

        def toward(q):
            dx, dy = q[0] - c[0], q[1] - c[1]
            ln = math.hypot(dx, dy)
            tt = min(t, ln * 0.45)
            return (c[0] + dx / ln * tt, c[1] + dy / ln * tt)
        if t <= 1.0:
            out.append((c[0], c[1], False))
            continue
        a, b = toward(a_), toward(b_)
        if n <= 0:
            out += [(a[0], a[1], False), (b[0], b[1], False)]
        else:
            for i in range(n):
                u = i / n
                out.append(((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
                            (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1], True))
            out.append((b[0], b[1], False))
    return out


def ellipse(rx, ry, n=28):
    return [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n), True) for i in range(n)]


def flat(pts):
    return [(x, y, False) for x, y in pts]


def scale_ol(ol, s):
    return [(x * s, y * s, r) for x, y, r in ol]


def grow(ol, d):
    """Offset a convex CCW outline outward by d cm (negative d = inset), keeping its round flags."""
    n = len(ol)
    out = []
    for k in range(n):
        px, py, rf = ol[k]
        j = (k - 1) % n
        while j != k and math.hypot(ol[j][0] - px, ol[j][1] - py) < 1e-3:
            j = (j - 1) % n
        m = (k + 1) % n
        while m != k and math.hypot(ol[m][0] - px, ol[m][1] - py) < 1e-3:
            m = (m + 1) % n
        e1 = (px - ol[j][0], py - ol[j][1])
        e2 = (ol[m][0] - px, ol[m][1] - py)
        l1, l2 = math.hypot(*e1) or 1.0, math.hypot(*e2) or 1.0
        n1 = (e1[1] / l1, -e1[0] / l1)
        n2 = (e2[1] / l2, -e2[0] / l2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        lb = math.hypot(bx, by) or 1.0
        bx, by = bx / lb, by / lb
        off = d / max(bx * n1[0] + by * n1[1], 0.3)
        out.append((px + bx * off, py + by * off, rf))
    return out


def ray(ol, ang):
    """Distance from the origin to the outline along direction ang (convex outline around the origin)."""
    ux, uy = math.cos(ang), math.sin(ang)
    best = 1e9
    n = len(ol)
    for j in range(n):
        ax, ay = ol[j][0], ol[j][1]
        ex, ey = ol[(j + 1) % n][0] - ax, ol[(j + 1) % n][1] - ay
        den = ux * ey - uy * ex
        if abs(den) < 1e-9:
            continue
        r = (ax * ey - ay * ex) / den
        t = (ax * uy - ay * ux) / den
        if -1e-6 <= t <= 1 + 1e-6 and r > 0:
            best = min(best, r)
    return best if best < 1e9 else 0.0


def extreme(ol, vx, vy):
    return max(ol, key=lambda p: p[0] * vx + p[1] * vy)


def walk(ol, spacing, phase=0.5):
    """Points evenly spaced round an outline: [((x, y), (tx, ty))] with the unit tangent (CCW)."""
    segs, total = [], 0.0
    n = len(ol)
    for j in range(n):
        a, b = ol[j], ol[(j + 1) % n]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        if ln < 1e-6:
            continue
        segs.append((a, b, ln, total))
        total += ln
    k = max(4, int(round(total / spacing)))
    out = []
    for i in range(k):
        s = (i + phase) * total / k
        for a, b, ln, st in segs:
            if st <= s < st + ln or (a, b, ln, st) == segs[-1]:
                u = clamp((s - st) / ln, 0.0, 1.0)
                tx, ty = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
                out.append(((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), (tx, ty)))
                break
    return out


def inscribed(outline):
    """Distance from the origin to the nearest edge (a safe radius for roof clutter)."""
    best = 1e9
    n = len(outline)
    for j in range(n):
        ax, ay, _ = outline[j]
        bx, by, _ = outline[(j + 1) % n]
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        if ln < 1e-6:
            continue
        best = min(best, abs(ax * dy - ay * dx) / ln)
    return best


def lerp_s(z, za, zb, sa, sb):
    """Scale of a tapering section at height z."""
    return sa + (sb - sa) * (z - za) / ((zb - za) or 1.0)


class Mesh:
    """Triangles collected per material slot, shared vertices along curved runs (smooth), duplicated on hard edges."""

    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def _add(self, p, uv):
        self.v.append(p)
        self.uv.append(uv)
        return len(self.v) - 1

    def prism(self, outline, z0, z1, s0=1.0, s1=1.0, dx=0.0, dy=0.0, yaw=0.0, flat_slot="Concrete", round_slot=None,
              cap=None, cap_slot=None, bottom=None, inward=False):
        """Extrude an outline from scale s0 at z0 to scale s1 at z1 (scaled about its own centre, then yawed and moved
        by dx, dy). cap: slot for the top face (None = no top); bottom: slot for the underside; inward: walls face in."""
        round_slot = round_slot or flat_slot
        n = len(outline)
        co, si = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

        def tf(j, sc, z):
            x, y = outline[j % n][0] * sc, outline[j % n][1] * sc
            return (dx + x * co - y * si, dy + x * si + y * co, z)
        cum = [0.0]
        for j in range(n):
            a, b = outline[j], outline[(j + 1) % n]
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]) * s0)
        cache = {}

        def vid(e, k, lvl):
            smooth = outline[(k - 1) % n][2] and outline[k % n][2]
            key = (("s", k % n) if smooth else ("e", e, k), lvl)
            if key not in cache:
                sc, z = (s0, z0) if lvl == 0 else (s1, z1)
                cache[key] = self._add(tf(k, sc, z), (cum[k] / 100.0, z / 100.0))
            return cache[key]
        for e in range(n):
            a, b = outline[e], outline[(e + 1) % n]
            if math.hypot(b[0] - a[0], b[1] - a[1]) * max(s0, s1) < 1.0:
                continue
            slot = round_slot if a[2] else flat_slot
            b0, b1, t1, t0 = vid(e, e, 0), vid(e, e + 1, 0), vid(e, e + 1, 1), vid(e, e, 1)
            if inward:
                self.g.setdefault(slot, []).extend([(b0, t1, b1), (b0, t0, t1)])
            else:
                self.g.setdefault(slot, []).extend([(b0, b1, t1), (b0, t1, t0)])
        if cap:
            top = [tf(j, s1, z1) for j in range(n)]
            cx = sum(p[0] for p in top) / n
            cy = sum(p[1] for p in top) / n
            ci = self._add((cx, cy, z1), (cx / 100.0, cy / 100.0))
            ri = [self._add(p, (p[0] / 100.0, p[1] / 100.0)) for p in top]
            t = self.g.setdefault(cap_slot or cap, [])
            for j in range(n):
                t.append((ci, ri[j], ri[(j + 1) % n]))
        if bottom:   # underside (canopies, cantilevers and proud bands are seen from below)
            under = [tf(j, s0, z0) for j in range(n)]
            cx = sum(p[0] for p in under) / n
            cy = sum(p[1] for p in under) / n
            ci = self._add((cx, cy, z0), (cx / 100.0, cy / 100.0))
            ri = [self._add(p, (p[0] / 100.0, p[1] / 100.0)) for p in under]
            t = self.g.setdefault(bottom, [])
            for j in range(n):
                t.append((ci, ri[(j + 1) % n], ri[j]))

    def ring(self, outer, inner, z0, z1, dx=0.0, dy=0.0, yaw=0.0, out_flat="Concrete", out_round=None, in_slot="Fin",
             top="Metal"):
        """A hollow upstand (parapet / screen): outer walls, inner walls facing in, and a coping on top. outer and inner
        are already-scaled outlines with the same point count (inner = grow(outer, -t))."""
        self.prism(outer, z0, z1, 1.0, 1.0, dx, dy, yaw, out_flat, out_round or out_flat)
        self.prism(inner, z0, z1, 1.0, 1.0, dx, dy, yaw, in_slot, in_slot, inward=True)
        co, si = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

        def tf(p):
            return (dx + p[0] * co - p[1] * si, dy + p[0] * si + p[1] * co, z1)
        n = len(outer)
        t = self.g.setdefault(top, [])
        for j in range(n):
            k = (j + 1) % n
            q = [tf(outer[j]), tf(outer[k]), tf(inner[k]), tf(inner[j])]
            i = [self._add(p, (p[0] / 100.0, p[1] / 100.0)) for p in q]
            t.extend([(i[0], i[1], i[2]), (i[0], i[2], i[3])])

    def box(self, slot, x, y, z0, z1, w, d, yaw=0.0, cap=None, bottom=None):
        self.prism(flat(rect_pts(w / 2.0, d / 2.0)), z0, z1, 1.0, 1.0, x, y, yaw, slot, slot, cap=cap or slot, bottom=bottom)

    def quad(self, slot, a, b, c, d):
        i = [self._add(p, uv) for p, uv in zip((a, b, c, d), ((0, 0), (1, 0), (1, 1), (0, 1)))]
        self.g.setdefault(slot, []).extend([(i[0], i[1], i[2]), (i[0], i[2], i[3])])


def rot(x, y, yaw):
    co, si = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x * co - y * si, x * si + y * co


def variant(base, d):
    """A per-tower child of a glass style: tint, panel width, mullion / transom width, spandrel height, blinds, all
    within the ranges of real unitised curtain walls. Also registers base#nL, the same wall as a dark louvred
    mechanical floor (spandrel nearly the full storey, no lit windows)."""
    VAR_N[0] += 1
    tok = f"{base}#{VAR_N[0]}"
    b = d.uniform(0.82, 1.18)
    tint = (b * d.uniform(0.94, 1.06), b * d.uniform(0.94, 1.06), b * d.uniform(0.94, 1.06))
    sc = dict(PanelW=d.choice([125.0, 140.0, 150.0, 150.0, 165.0, 180.0]), MullW=d.uniform(4.0, 7.0),
              TransW=d.uniform(5.0, 8.0), SpandH=d.uniform(55.0, 95.0), BlindFrac=d.uniform(0.04, 0.18))
    VARIANTS[tok] = dict(scalars=sc, tint=tint)
    VARIANTS[tok + "L"] = dict(scalars=dict(sc, SpandH=345.0, BlindFrac=0.0, LitWindows=0.0), tint=tint)
    return tok


class Tower:
    """Drawing context for one tower inside a block mesh. All x, y are block-local; z is above ground."""

    def __init__(self, M, rng, bx, by, lx, ly, W, D, H, zb, P_, Q_, parts=None, acc=None, street=None):
        self.M, self.rng, self.bx, self.by, self.lx, self.ly = M, rng, bx, by, lx, ly
        self.main, self.wx, self.wy = M, lx, ly     # the block mesh, and where this tower's centre is in the block
        self.parts = parts if parts is not None else []
        self.W, self.D, self.zb = W, D, zb
        # finish details draw from their own stream, so they never shift the block's layout draws
        self.d = random.Random(int(abs(bx) * 3 + abs(by) * 7 + abs(lx) * 11 + abs(ly) * 13 + H * 5 + W))
        self.P = variant(P_, self.d)
        self.Q = variant(Q_, self.d)
        self.louvre = self.P + "L"
        self.acc = acc or Q_      # accent glass (Silver): lobbies and crowns only
        self.round = False
        self.pyaw = 0.0           # yaw of the actor currently drawn into
        self.H = H - zb            # body height above its own base
        self.top = None
        self.last_style = None
        self.street = street      # unit (x, y) toward the street the entrance faces, or None

    # The curtain wall maps by the ACTOR's own axes and size, so a tower that needs its own frame (a true cylinder, or
    # a group of yawed twist steps) gets its own mesh/actor: part() starts one centred on this tower.
    def part(self, yaw=0.0, diam=0.0):
        m = Mesh()
        self.parts.append(dict(mesh=m, ox=self.bx + self.wx, oy=self.by + self.wy, yaw=yaw, diam=diam))
        self.M, self.lx, self.ly, self.round, self.pyaw = m, 0.0, 0.0, diam > 0, yaw
        return m

    def back(self):
        self.M, self.lx, self.ly, self.round, self.pyaw = self.main, self.wx, self.wy, False, 0.0

    # materials by style: "<Style>_F" flat faces; "<Style>_R" only inside a round part (else flat as well)
    def f(self, st):
        return st + "_F"

    def r(self, st):
        return st + "_R" if self.round else st + "_F"

    def q(self, z):
        """Snap a height to whole storeys."""
        return max(ST * 2, round(z / ST) * ST)

    def habs(self):
        return self.H + self.zb

    def pr(self, outline, z0, z1, s0=1.0, s1=1.0, dx=0.0, dy=0.0, yaw=0.0, style=None, slot=None, cap=None, cap_slot=None,
           bottom=None):
        if slot:
            if slot == "Spandrel" and self.round:
                slot = "Spandrel_R"
            fs = rs = slot
        else:
            st = style or self.P
            fs, rs = self.f(st), self.r(st)
            self.last_style = st
        self.M.prism(outline, z0 + self.zb, z1 + self.zb, s0, s1, self.lx + dx, self.ly + dy, yaw, fs, rs, cap, cap_slot, bottom)
        self.top = (outline, z1, s1, dx, dy, yaw)

    def ring(self, outer, inner, z0, z1, dx=0.0, dy=0.0, yaw=0.0, style=None, slot=None, in_slot="Fin", top="Metal"):
        if slot:
            fs = rs = slot
        else:
            st = style or self.P
            fs, rs = self.f(st), self.r(st)
        self.M.ring(outer, inner, z0 + self.zb, z1 + self.zb, self.lx + dx, self.ly + dy, yaw, fs, rs, in_slot, top)

    def bx_(self, slot, x, y, z0, z1, w, d, yaw=0.0, cap=None, bottom=None):
        self.M.box(slot, self.lx + x, self.ly + y, z0 + self.zb, z1 + self.zb, w, d, yaw, cap, bottom)

    def beacon(self, x, y, z):
        rx, ry = rot(x, y, self.pyaw)      # x, y are in the current actor's frame
        BEACONS.append((self.bx + self.wx + rx, self.by + self.wy + ry, G + z + self.zb))

    # ---- parts -----------------------------------------------------------------------------------------------
    def outline_rect(self, kind=None):
        hx, hy = self.W / 2.0, self.D / 2.0
        kind = kind or self.rng.choice(["round", "round", "chamfer", "chamfer", "sharp"])
        c = min(hx, hy) * self.rng.uniform(0.16, 0.3)
        if kind == "sharp":
            return flat(rect_pts(hx, hy))
        return bevel(rect_pts(hx, hy), c, 5 if kind == "round" else 0)

    def fin(self, outline, z, s, dx=0.0, dy=0.0, yaw=0.0, proj=45.0, th=34.0, top="Fin"):
        """A thin dark metal fin plate (slab edge) at z, standing proud of a wall of scale s by proj cm: closed top and
        bottom, so a step or ledge reads as a deliberate shadow line, never a gap."""
        self.pr(grow(scale_ol(outline, s), proj), z - th / 2.0, z + th / 2.0, 1.0, 1.0, dx, dy, yaw, slot="Fin", cap=top,
                bottom="Fin")

    def base(self, so, hl, proj=300.0, top="Fin"):
        """Where a tower meets the pavement (so = its face outline, already scaled): a colonnade on the face line, a
        recessed double-height lobby behind it, a dark metal transfer slab that oversails as a canopy, and an entrance
        canopy on slim posts toward the street."""
        d = self.d
        inset = d.uniform(200, 300)
        self.pr(grow(so, -inset), -60, hl - 120, style=self.acc)
        self.pr(grow(so, proj), hl - 120, hl, slot="Fin", cap=top, bottom="Metal")
        col, cw = d.choice((("Stone", 90.0), ("Metal", 70.0), ("Fin", 70.0)))
        for (px, py), (tx, ty) in walk(so, d.uniform(800, 1100)):
            nx, ny = ty, -tx
            self.bx_(col, px - nx * cw / 2.0, py - ny * cw / 2.0, 0.0, hl - 120, cw, cw, math.degrees(math.atan2(ty, tx)))
        if self.street:
            ux, uy = self.street
            f = max(x * ux + y * uy for x, y, _ in so)
            avail = HALF_BLOCK - (self.wx * ux + self.wy * uy) - f - 150.0
            dep = min(d.uniform(650, 1000), avail)
            if dep > 250:
                wdt = d.uniform(1400, 2200)
                zc = d.choice((460.0, 500.0, 540.0))
                c = f - inset + (dep + inset) / 2.0
                yc = math.degrees(math.atan2(uy, ux))
                self.bx_("Fin", ux * c, uy * c, zc, zc + 35, dep + inset, wdt, yc, bottom="Metal")
                q = f + dep - 45
                for sg in (-1, 1):
                    o = sg * (wdt / 2.0 - 60)
                    self.bx_("Metal", ux * q - uy * o, uy * q + ux * o, 0.0, zc, 22, 22, yc)

    def lobby(self, outline, s=1.0, trim=True):
        """Base of the tower; returns the z where the body starts (0 on a podium)."""
        if self.zb > 0:
            if trim:   # dark metal base trim where the glass meets the podium roof
                self.pr(outline, -10, 40, s * 1.012, s * 1.012, slot="Fin", cap="Fin")
            return 0.0
        self.base(scale_ol(outline, s), 2 * ST, self.d.uniform(250, 400))
        return 2 * ST        # the body starts on a floor line, so the wall's transoms meet the slabs

    def band(self, outline, z0, z1, s, dx=0.0, dy=0.0, yaw=0.0, s1=None, cap="Concrete"):
        """A mechanical / refuge floor: the tower's own wall as dark louvres, a touch proud of the glass, closed below."""
        s1 = s if s1 is None else s1
        self.pr(outline, z0, z1, s * 1.012, s1 * 1.012, dx, dy, yaw, style=self.louvre, cap=cap, bottom="Fin")

    def planters(self, inner, outer, z, dx, dy, yaw, picks):
        """Stone planters with planted tops on a terrace between two outlines (already scaled, outline frame)."""
        for a, f, w, h, rr in picks:
            m = 120 + w * 0.75
            di, do = ray(inner, a) + m, ray(outer, a) - m
            if do <= di:
                continue
            r = di + (do - di) * f
            x, y = rot(r * math.cos(a), r * math.sin(a), yaw)
            self.bx_("Stone", dx + x, dy + y, z, z + h, w, w * rr, yaw + math.degrees(a), cap="Garden")

    def garden(self, outline, z, s_lo, s_hi, dx=0.0, dy=0.0, yaw=0.0):
        """A terrace where a tier steps in (z = the floor line it sits on): a paved slab with a dark edge just under it
        and planters. The tier below must not have its own cap."""
        self.pr(outline, z - 70, z, s_lo * 1.022, s_lo * 1.022, dx, dy, yaw, slot="Concrete", cap="Stone", bottom="Fin")
        r_in = inscribed(outline)
        r1, r0 = r_in * s_hi * 1.08 + 120, r_in * s_lo * 0.9
        picks = []
        if r0 - r1 >= 450:     # the layout stream drew these before; keep its draws identical
            for _ in range(self.rng.randint(5, 10)):
                a = self.rng.uniform(0, 2 * math.pi)
                f = self.rng.uniform(0, 1)
                w = self.rng.uniform(350, 800)
                h = self.rng.uniform(300, 700)
                rr = self.rng.uniform(0.7, 1.2)
                self.rng.uniform(0, 90)
                picks.append((a, f, w * 0.8, 60 + (h - 300) * 0.12, rr))
        else:
            for _ in range(self.d.randint(4, 8)):
                picks.append((self.d.uniform(0, 2 * math.pi), self.d.uniform(0, 1), self.d.uniform(250, 550),
                              self.d.uniform(60, 100), self.d.uniform(0.5, 1.0)))
        self.planters(scale_ol(outline, s_hi), scale_ol(outline, s_lo), z, dx, dy, yaw, picks)

    def light_ring(self, outline, z, s, dx=0.0, dy=0.0, yaw=0.0, h=45):
        """A lit reveal on a wall whose scale at z is s: a warm band just proud of the wall between two thin dark metal
        lips, all closed solids."""
        self.pr(outline, z, z + h, s * 1.006, s * 1.006, dx, dy, yaw, slot="Light", cap="Fin", bottom="Fin")
        for z0 in (z - 14, z + h):
            self.pr(outline, z0, z0 + 14, s * 1.02, s * 1.02, dx, dy, yaw, slot="Fin", cap="Fin", bottom="Fin")

    def spire(self, x, y, z0, height, r=140.0):
        """Octagonal mast on a collar, narrowing to a needle, with a beacon on the tip."""
        o = flat(ngon_pts(r, 8, math.pi / 8))
        self.pr(o, z0, z0 + 120, 1.6, 1.6, x, y, 0.0, slot="Fin", cap="Fin")
        self.pr(o, z0, z0 + height * 0.55, 1.0, 0.38, x, y, 0.0, slot="Metal", cap="Metal")
        self.pr(o, z0 + height * 0.55, z0 + height, 0.38, 0.07, x, y, 0.0, slot="Metal", cap="Metal")
        sr = 1.0 - 0.62 * 0.30 / 0.55
        self.pr(o, z0 + height * 0.30, z0 + height * 0.30 + 60, sr * 1.15, sr * 1.15, x, y, 0.0, slot="Light", cap="Fin",
                bottom="Fin")
        self.beacon(x, y, z0 + height + 40)

    def crown(self, kind, lit=True):
        """Roof on whatever the last section was: a parapet with depth, a louvred plant penthouse with rooftop plant
        and a window-cleaning crane, then lantern / blade fins / screen / mast, sized from the tower's height."""
        outline, z, s, dx, dy, yaw = self.top
        d = self.d
        so = scale_ol(outline, s)
        r_in = inscribed(outline) * s
        Hh = self.habs()
        # the old roof clutter's draws, kept so the block's later layout draws do not move; reused to place rooftop plant
        units = []
        for _ in range(self.rng.randint(3, 6)):
            a = self.rng.uniform(0, 2 * math.pi)
            f = self.rng.uniform(0, 1)
            w = self.rng.uniform(0, 1)
            self.rng.uniform(0, 1)
            self.rng.choice(("Concrete", "Metal", "Spandrel"))
            self.rng.uniform(0.6, 1.3)
            units.append((a, f, w))
        tall = kind == "halo"
        wall = self.last_style or self.P
        inner = grow(so, -35.0)
        if tall:     # crown screen: the curtain wall runs on past the roof and hides the plant
            ph = d.uniform(1.6, 2.4) * ST
            self.ring(so, inner, z, z + ph, dx, dy, yaw, style=wall)
        else:
            ph = d.uniform(110, 160)
            if d.random() < 0.5:
                self.ring(so, inner, z, z + ph, dx, dy, yaw, style=wall)
            else:
                self.ring(so, inner, z, z + ph, dx, dy, yaw, slot="Fin")
        hp = 0.0
        obst = scale_ol(outline, s * 0.8)
        if kind != "lantern":
            ps = d.uniform(0.48, 0.62)
            hp = d.uniform(1.5, 2.1) * ST
            if tall:
                hp = min(hp, ph - 60)
            self.pr(outline, z, z + hp, s * ps, s * ps, dx, dy, yaw, style=self.louvre, cap="Concrete")
            obst = scale_ol(outline, s * ps)
            if kind != "mast":     # window-cleaning crane on the penthouse roof
                ab = d.uniform(0, 360)
                bl = clamp(r_in * 0.7, 500, 1600)
                self.bx_("Metal", dx, dy, z + hp, z + hp + 260, 160, 160, yaw + ab)
                cx, cy = rot(bl / 2.0 - 80, 0.0, yaw + ab)
                self.bx_("Metal", dx + cx, dy + cy, z + hp + 260, z + hp + 320, bl, 55, yaw + ab, bottom="Metal")
        for a, f, w in units:      # rooftop plant between the penthouse and the parapet
            size = 160 + 160 * w
            m = 100 + size * 0.75
            di, do = ray(obst, a) + m, ray(inner, a) - m
            if do <= di:
                continue
            r = di + (do - di) * f
            x, y = rot(r * math.cos(a), r * math.sin(a), yaw)
            self.bx_("Metal", dx + x, dy + y, z, z + 140 + 110 * w, size, size * 0.7, yaw + math.degrees(a))
        if self.H > 8000:          # aircraft warning lights on the parapet corners
            hx = max(abs(p[0]) for p in so)
            hy = max(abs(p[1]) for p in so)
            for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                p = extreme(so, sx * hx, sy * hy)
                x, y = rot(p[0] * 0.98, p[1] * 0.98, yaw)
                self.beacon(dx + x, dy + y, z + ph + 40)
        if kind == "lantern":
            f = (self.rng.uniform(1100, 2000) - 1100) / 900.0
            h = clamp(Hh * (0.035 + 0.03 * f), 900, 2400)
            self.pr(outline, z, z + h, s * 0.8, s * 0.7, dx, dy, yaw, style=self.acc, cap="Fin")
            zr = z + h - 220
            self.light_ring(outline, zr, s * lerp_s(zr, z, z + h, 0.8, 0.7), dx, dy, yaw, 90)
            zm = z + h * 0.55
            sm = s * lerp_s(zm, z, z + h, 0.8, 0.7) * 1.02
            self.pr(outline, zm, zm + 60, sm, sm, dx, dy, yaw, slot="Fin", cap="Fin", bottom="Fin")
            f2 = (self.rng.uniform(1800, 3200) - 1800) / 1400.0
            hs = clamp(Hh * (0.06 + 0.05 * f2), 1200, 4500)
            self.spire(dx, dy, z + h, hs, clamp(hs * 0.03, 50, 140))
        elif kind == "fins":
            hx = max(abs(p[0]) for p in so)
            hy = max(abs(p[1]) for p in so)
            bl = clamp(r_in * 0.45, 500, 1100)
            for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                f = (self.rng.uniform(2200, 4200) - 2200) / 2000.0
                hb = clamp(Hh * (0.035 + 0.035 * f), 900, 3200)
                p = extreme(so, sx * hx, sy * hy)
                ang = math.atan2(p[1], p[0])
                cx, cy = rot(p[0] - math.cos(ang) * (bl / 2.0 + 30), p[1] - math.sin(ang) * (bl / 2.0 + 30), yaw)
                self.pr(flat(rect_pts(bl / 2.0, 35.0)), z, z + ph + hb, 1.0, 0.5, dx + cx, dy + cy, yaw + math.degrees(ang),
                        slot="Metal", cap="Metal")
                if self.H > 8000:
                    self.beacon(dx + cx, dy + cy, z + ph + hb + 30)
        elif kind == "mast":
            f = (self.rng.uniform(2500, 5000) - 2500) / 2500.0
            hs = clamp(Hh * (0.09 + 0.07 * f), 1500, 6000)
            self.spire(dx, dy, z + hp, hs, clamp(hs * 0.03, 60, 170))
        elif kind == "halo":
            f = (self.rng.uniform(1500, 2800) - 1500) / 1300.0
            if lit:
                self.light_ring(outline, z + ph - 160, s, dx, dy, yaw, 60)
            if Hh > 15000:
                hs = clamp(Hh * (0.04 + 0.04 * f), 900, 2500)
                self.spire(dx, dy, z + hp, hs, clamp(hs * 0.03, 50, 120))


# ---------------------------------------------------------------------------------------------------------------------
# tower forms; each draws into T and finishes by calling T.crown(...)
# ---------------------------------------------------------------------------------------------------------------------
def fam_setback(T):
    o = T.outline_rect()
    z = T.lobby(o)
    tiers = T.rng.choice([2, 3, 3])
    fr = {2: [0.62], 3: [0.46, 0.76]}[tiers]
    sc = {2: [1.0, 0.74], 3: [1.0, 0.82, 0.62]}[tiers]
    ends = [T.q(f * T.H) for f in fr] + [T.q(T.H)]
    for i in range(tiers):
        z1 = max(z + 4 * ST, ends[i])
        s = sc[i]
        last = i == tiers - 1
        if z1 - z > 14 * ST and T.rng.random() < 0.8:
            zm = z + T.q((z1 - z) * T.rng.uniform(0.4, 0.6))
            T.pr(o, z, zm, s, s)
            T.band(o, zm, zm + 2 * ST, s)
            T.pr(o, zm + 2 * ST, z1, s, s, style=T.P if T.rng.random() < 0.7 else T.Q, cap="Concrete" if last else None)
        else:
            T.pr(o, z, z1, s, s, cap="Concrete" if last else None)
        if i < tiers - 1:
            T.garden(o, z1, s, sc[i + 1])
            z = z1
        else:
            T.top = (o, z1, s, 0.0, 0.0, 0.0)
    T.crown(T.rng.choice(["lantern", "fins", "halo", "mast"]))


def fam_taper(T):
    o = T.outline_rect(T.rng.choice(["chamfer", "round"]))
    z = T.lobby(o)
    s_top = T.rng.uniform(0.5, 0.72)
    zt = T.q(T.H)

    def sc(zz):
        return 1.0 + (s_top - 1.0) * (zz - z) / (zt - z)
    k = T.rng.choice([1, 2, 3]) if zt - z > 24 * ST else 1
    edges = [z] + [z + T.q((zt - z) * i / (k + 1)) for i in range(1, k + 1)] + [zt]
    for i in range(k + 1):
        a = edges[i] + (2 * ST if i > 0 else 0)
        b = edges[i + 1]
        if b - a > ST:
            T.pr(o, a, b, sc(a), sc(b), cap="Concrete", style=T.P if i % 2 == 0 else T.Q)
        if i < k:
            T.band(o, b, b + 2 * ST, sc(b), s1=sc(b + 2 * ST))
    T.top = (o, zt, sc(zt), 0.0, 0.0, 0.0)
    T.crown(T.rng.choice(["lantern", "halo", "mast"]))


def twist_stack(T, o, z0, z1, s0, s1, yaw0, yaw1, floors=5, strips=None, style=None, cap="Concrete", max_step=3.0):
    """Stacked yawed prisms: each step is a whole number of floors (at most `floors`, fewer if that keeps the turn per
    step under max_step degrees), turned a little further and a little smaller than the one below. Steps are closed
    solids with dark metal tops / undersides, and every joint carries a thin dark metal fin plate, so where a step turns
    past the one below the ledge or soffit reads as a deliberate shadow line. Steps within 3 degrees share one actor,
    turned to the group's angle. Leaves the last step's actor current (call T.back() when done) and returns
    (yaw of the top step, yaw of its actor)."""
    F = max(1, int(round((z1 - z0) / ST)))
    fps = max(1, min(floors, int(F * max_step / max(abs(yaw1 - yaw0), 1e-6))))
    n = max(1, int(round(F / fps)))
    zs = [z0 + round(F * i / n) * ST for i in range(n)] + [z1]
    cur = T.pyaw if T.M is not T.main else None
    yw = yaw0
    for i in range(n):
        za, zb_ = zs[i], zs[i + 1]
        a, b = (za - z0) / (z1 - z0), (zb_ - z0) / (z1 - z0)
        sa, sb = s0 + (s1 - s0) * a, s0 + (s1 - s0) * b
        yw = yaw0 + (yaw1 - yaw0) * a
        g = round(yw / 6.0) * 6.0
        if g != cur:
            T.part(yaw=g)
            cur = g
        yl = yw - g
        last = i == n - 1
        T.pr(o, za, zb_, sa, sb, 0.0, 0.0, yl, style=style, cap=(cap if last else "Fin"), bottom=("Fin" if i > 0 else None))
        if not last:
            T.fin(o, zb_, sb, yaw=yl)
        if strips:
            for k in strips:
                px, py, _ = o[k]
                ln = math.hypot(px, py) or 1.0
                ux, uy = px / ln, py / ln
                tx, ty = -uy, ux
                p0 = (px * sa + ux * 12, py * sa + uy * 12)
                p1 = (px * sb + ux * 12, py * sb + uy * 12)
                A, B = rot(*p0, yl), rot(*p1, yl)
                tA, tB = rot(tx, ty, yl)
                zz0, zz1 = za + T.zb, zb_ + T.zb
                wd = 28.0
                T.M.quad("Light", (A[0] - tA * wd, A[1] - tB * wd, zz0), (A[0] + tA * wd, A[1] + tB * wd, zz0),
                         (B[0] + tA * wd, B[1] + tB * wd, zz1), (B[0] - tA * wd, B[1] - tB * wd, zz1))
    return yw, cur


def fam_twist(T):
    o = T.outline_rect(T.rng.choice(["round", "chamfer"]))
    z = T.lobby(o)
    zt = T.q(T.H)
    sgn = T.rng.choice([-1, 1])
    total = sgn * T.rng.uniform(55, 110)
    s_top = T.rng.uniform(0.62, 0.82)
    yw, g = twist_stack(T, o, z, zt, 1.0, s_top, 0.0, total, floors=T.rng.choice([4, 5, 6]))
    T.top = (o, zt, s_top, 0.0, 0.0, yw - g)     # the crown goes on the top step, in its own actor's frame
    T.crown(T.rng.choice(["halo", "lantern", "fins"]))
    T.back()


def fam_cylinder(T):
    r = min(T.W, T.D) / 2.0
    T.part(diam=2 * r)                     # own actor: the wall wraps round its axis
    o = ellipse(r, r, 36)
    z = T.lobby(o)
    zt = T.q(T.H)
    n = max(1, min(T.rng.choice([2, 3]), int((zt - z) // (9 * ST))))
    scs = [1.0, 0.9, 0.8][:n]
    edges = [z] + [z + T.q((zt - z) * i / n) for i in range(1, n)] + [zt]
    for i in range(n):
        a, b = edges[i], edges[i + 1]
        sc_ = scs[i]
        zm = a + T.q((b - a) * 0.5)
        T.pr(o, a, zm, sc_, sc_)
        T.band(o, zm, zm + 2 * ST, sc_)
        T.pr(o, zm + 2 * ST, b, sc_, sc_ * 0.985, cap="Concrete" if i == n - 1 else None)
        if i < n - 1:
            T.garden(o, b, sc_ * 0.985, scs[i + 1])
    T.top = (o, zt, scs[-1] * 0.985, 0.0, 0.0, 0.0)
    T.crown(T.rng.choice(["halo", "mast", "lantern"]))
    T.back()


def fam_crystal(T):
    k = T.rng.choice([6, 8])
    R = min(T.W, T.D) / 2.0 * 1.04
    o = bevel(ngon_pts(R, k, math.pi / k), R * 0.12, T.rng.choice([0, 3]))
    z = T.lobby(o)
    zt = T.q(T.H)
    z_k = z + T.q((zt - z) * T.rng.uniform(0.72, 0.86))
    zm = z + T.q((z_k - z) * 0.5)
    T.pr(o, z, zm, 1.0, 1.0)
    T.band(o, zm, zm + 2 * ST, 1.0)
    T.pr(o, zm + 2 * ST, z_k, 1.0, 1.0, style=T.Q)
    s_k = T.rng.uniform(0.2, 0.34)
    T.pr(o, z_k, zt, 1.0, s_k, style=T.P, cap="Metal")   # faceted crystal crown
    zr = zt - 260
    T.light_ring(o, zr, lerp_s(zr, z_k, zt, 1.0, s_k), h=100)
    T.light_ring(o, z_k - 60, 1.0)
    f = (T.rng.uniform(2800, 5200) - 2800) / 2400.0
    hs = clamp(T.habs() * (0.08 + 0.06 * f), 1500, 5200)
    T.spire(0.0, 0.0, zt, hs, clamp(hs * 0.03, 60, 150))
    T.top = (o, zt, s_k, 0.0, 0.0, 0.0)
    # no parapet / plant on a pyramid crown


def fam_deco(T):
    o = T.outline_rect("chamfer")
    z = T.lobby(o)
    zt = T.q(T.H)
    tiers = T.rng.choice([4, 5])
    scs = [1.0, 0.82, 0.66, 0.5, 0.36][:tiers]
    fr = [i / tiers for i in range(tiers + 1)]
    for i in range(tiers):
        a = z if i == 0 else z + T.q((zt - z) * fr[i])
        b = zt if i == tiers - 1 else z + T.q((zt - z) * fr[i + 1])
        s = scs[i]
        last = i == tiers - 1
        sb = s * (0.97 if not last else 0.9)
        T.pr(o, a, b, s, sb, style=T.P if i % 2 == 0 else T.Q, cap="Concrete" if last else None)
        if not last:
            zr = b - 330
            T.light_ring(o, zr, lerp_s(zr, a, b, s, sb))
            T.pr(o, b - 70, b, sb * 1.012, sb * 1.012, slot="Concrete", cap="Concrete", bottom="Fin")
        T.top = (o, b, sb, 0.0, 0.0, 0.0)
    T.crown(T.rng.choice(["mast", "mast", "lantern"]))


def fam_shard(T):
    R = min(T.W, T.D) * 0.58
    o = bevel(ngon_pts(R, 3, math.pi / 2), R * 0.5, 5)
    z = T.lobby(o)
    zt = T.q(T.H)
    zk = z + T.q((zt - z) * 0.62)
    T.pr(o, z, zk, 1.0, 0.82)
    T.band(o, zk, zk + 2 * ST, 0.82)
    zk += 2 * ST
    T.pr(o, zk, zt, 0.82, 0.3, style=T.Q, cap="Metal")
    zr = zt - 260
    T.light_ring(o, zr, lerp_s(zr, zk, zt, 0.82, 0.3), h=100)
    T.light_ring(o, zk - 80, 0.82 * 1.012)          # on the louvre band
    f = (T.rng.uniform(3000, 6000) - 3000) / 3000.0
    hs = clamp(T.habs() * (0.08 + 0.07 * f), 1500, 6000)
    T.spire(0.0, 0.0, zt, hs, clamp(hs * 0.03, 60, 160))
    T.top = (o, zt, 0.3, 0.0, 0.0, 0.0)


def fam_split(T):
    """A solid base, then two prongs of different height with a sky garden between."""
    o = T.outline_rect()
    z = T.lobby(o)
    zt = T.q(T.H)
    zb_ = z + T.q((zt - z) * 0.62)
    T.pr(o, z, zb_, 1.0, 1.0)
    T.pr(o, zb_ - 70, zb_, 1.012, 1.012, slot="Concrete", cap="Garden", bottom="Fin")
    zb2 = zb_
    along_x = T.W >= T.D
    half = (T.W if along_x else T.D) / 2.0
    pw = half * 0.9
    ho = bevel(rect_pts(pw / 2.0 if along_x else T.W / 2.0 * 0.97, T.D / 2.0 * 0.97 if along_x else pw / 2.0), 300, 4)
    z_a, z_b = zt, zb2 + T.q((zt - zb2) * T.rng.uniform(0.5, 0.75))
    for sgn, zz, sty in ((1, z_a, T.P), (-1, z_b, T.Q)):
        off = sgn * half * 0.5
        dx, dy = (off, 0.0) if along_x else (0.0, off)
        T.pr(ho, zb2, zz, 1.0, 1.0, dx, dy, style=sty, cap="Concrete")
        T.top = (ho, zz, 1.0, dx, dy, 0.0)
        T.crown(T.rng.choice(["lantern", "fins", "halo"]), lit=True)


def fam_stack(T):
    """MVRDV-style cantilevered stack: boxes of changing size, shifted and yawed against each other, each with a dark
    soffit underneath and a dark metal fin at its top edge."""
    z = T.lobby(T.outline_rect("chamfer"), trim=False)
    zt = T.q(T.H)
    n = T.rng.choice([4, 5, 6])
    edges = [z] + [z + T.q((zt - z) * i / n) for i in range(1, n)] + [zt]
    dx = dy = yw = 0.0
    last = None
    for i in range(n):
        w = T.W * T.rng.uniform(0.74, 1.0)
        d = T.D * T.rng.uniform(0.74, 1.0)
        dx = max(-T.W * 0.12, min(T.W * 0.12, dx + T.rng.uniform(-0.1, 0.1) * T.W))
        dy = max(-T.D * 0.12, min(T.D * 0.12, dy + T.rng.uniform(-0.1, 0.1) * T.D))
        yw = max(-6.0, min(6.0, yw + T.rng.uniform(-3.0, 3.0)))
        o = bevel(rect_pts(w / 2.0, d / 2.0), min(w, d) * 0.1, 0)
        style = T.P if i % 2 == 0 else T.Q
        gard = i < n - 1 and T.rng.random() < 0.5
        T.pr(o, edges[i], edges[i + 1], 1.0, 1.0, dx, dy, yw, style=style, bottom="Fin")
        if gard:
            T.garden(o, edges[i + 1], 1.0, 0.7, dx, dy, yw)
        else:   # fin plate at the top edge; its top is the roof (no second cap in the same plane)
            T.pr(o, edges[i + 1] - 60, edges[i + 1], 1.012, 1.012, dx, dy, yw, slot="Fin", cap="Concrete", bottom="Fin")
        last = (o, edges[i + 1], 1.0, dx, dy, yw)
    T.top = last
    T.crown(T.rng.choice(["fins", "halo", "mast"]))


FAMILIES = {
    "setback": fam_setback, "taper": fam_taper, "twist": fam_twist, "cylinder": fam_cylinder, "crystal": fam_crystal,
    "deco": fam_deco, "shard": fam_shard, "split": fam_split, "stack": fam_stack,
}
FAMILY_BY_ZONE = {
    "core": ["setback", "taper", "twist", "cylinder", "crystal", "deco", "shard", "split", "stack"],
    "paseo": ["setback", "twist", "cylinder", "split", "stack", "deco", "taper"],
    "midrise": ["setback", "stack", "cylinder", "taper", "split"],
}


def _bay_geo(face, px, py):
    """Origin, along-face direction and outward normal of one face of an axis-aligned rectangle (0 +x, 1 +y, 2 -x, 3 -y)."""
    return {0: ((px, -py), (0, 1), (1, 0)), 1: ((px, py), (-1, 0), (0, 1)),
            2: ((-px, py), (0, -1), (-1, 0)), 3: ((-px, -py), (1, 0), (0, -1))}[face]


def _face(M, slot, face, px, py, u0, u1, z0, z1, off=0.0):
    """A flat panel on one face of an axis-aligned rectangle podium, facing outward. u runs along the face."""
    o, t, n = _bay_geo(face, px, py)

    def p(u, z):
        return (o[0] + t[0] * u + n[0] * off, o[1] + t[1] * u + n[1] * off, z)
    M.quad(slot, p(u0, z0), p(u1, z0), p(u1, z1), p(u0, z1))


def _pier(M, slot, face, px, py, u, w, depth, z0, z1):
    """A stone pier standing proud of the face."""
    o, t, n = _bay_geo(face, px, py)
    cx, cy = o[0] + t[0] * u + n[0] * depth / 2.0, o[1] + t[1] * u + n[1] * depth / 2.0
    sx, sy = (depth, w) if face in (0, 2) else (w, depth)
    M.box(slot, cx, cy, z0, z1, sx, sy, 0.0, cap=slot)


def podium(M, rng, bx, by, pw, pd, floors, style, accent, gardens=None):
    """Podium for a core / midrise block, built to read as a street of shops: stone piers carrying a deep canopy, a
    dark metal frame with warm glowing glazing in every bay (M_Towx_Shop), a stone base course, an entrance bay with a
    portal canopy on each face, clad / glazed storeys above and a parapet. Its roof is on a floor line (floors * 380)
    so the tower's wall transoms meet it. Planter positions go to `gardens` (planted later, clear of the towers).
    Returns the roof z."""
    h = floors * ST - 110
    px, py = pw / 2.0, pd / 2.0
    h0 = rng.choice([480.0, 540.0, 600.0])            # storefront storey
    upper = rng.choice(["Spandrel", "Spandrel", style + "_F"])
    body = flat(rect_pts(px, py))
    M.prism(body, -60, h, 1.0, 1.0, 0.0, 0.0, 0.0, upper, upper, cap="Concrete")
    M.prism(body, h, h + 110, 1.0, 1.0, 0.0, 0.0, 0.0, "Concrete", "Concrete", cap="Concrete")
    for face in range(4):
        ln = pd if face in (0, 2) else pw
        _face(M, "Metal", face, px, py, 0.0, ln, 0.0, h0, 3.0)           # dark frame behind the glazing
        nb = max(4, int(round(ln / rng.uniform(650, 900))))
        bw = ln / nb
        for b in range(nb):
            if b == nb // 2:
                continue                                                  # the entrance bay stays dark and open
            _face(M, "Shop", face, px, py, b * bw + 40, (b + 1) * bw - 40, 100.0, h0 - 120.0, 6.0)
        # stone base course: a closed box 40 cm deep (the x faces run past the corners so the corners are solid)
        o, t, n = _bay_geo(face, px, py)
        ext = 40.0 if face in (0, 2) else 0.0
        cx, cy = o[0] + t[0] * ln / 2.0 + n[0] * 20.0, o[1] + t[1] * ln / 2.0 + n[1] * 20.0
        sx, sy = (40.0, ln + 2 * ext) if face in (0, 2) else (ln, 40.0)
        M.box("Stone", cx, cy, 0.0, 100.0, sx, sy, 0.0, cap="Stone")
        for b in range(nb + 1):                                           # stone piers between the bays
            _pier(M, "Stone", face, px, py, min(max(b * bw, 40.0), ln - 40.0), 80.0, 50.0, 0.0, h0 + 45)
    # deep canopy all round above the storefronts (with an underside), and a portal canopy over each entrance
    M.prism(flat(rect_pts(px + 450, py + 450)), h0 + 45, h0 + 100, 1.0, 1.0, 0.0, 0.0, 0.0, "Metal", "Metal",
            cap="Metal", bottom="Metal")
    for face in range(4):
        n = ((1, 0), (0, 1), (-1, 0), (0, -1))[face]
        c = ((px, 0), (0, py), (-px, 0), (0, -py))[face]
        ox, oy = c[0] + n[0] * 200, c[1] + n[1] * 200
        sx, sy = (800.0, 840.0) if face in (0, 2) else (840.0, 800.0)
        M.box("Concrete", ox, oy, h0 - 80, h0 - 20, sx, sy, 0.0, cap="Concrete", bottom="Concrete")
        for sgn in (-1, 1):
            tx, ty = (0, sgn * 380) if face in (0, 2) else (sgn * 380, 0)
            M.box("Metal", ox + n[0] * 340 + tx, oy + n[1] * 340 + ty, 0.0, h0 - 80, 45, 45)
    top = h + 110
    # parapet with depth round the podium roof, metal coping
    M.ring(body, grow(body, -35.0), top, top + 100, 0.0, 0.0, 0.0, "Concrete", "Concrete", "Concrete", "Metal")
    for _ in range(rng.randint(3, 6)):   # roof terraces and planting on the podium
        w, d = rng.uniform(800, 1800), rng.uniform(600, 1400)
        x = rng.uniform(-pw / 2.0 + w / 2.0 + 300, pw / 2.0 - w / 2.0 - 300)
        y = rng.uniform(-pd / 2.0 + d / 2.0 + 300, pd / 2.0 - d / 2.0 - 300)
        hh = rng.uniform(60, 110)
        if gardens is not None:
            gardens.append((x, y, w, d, hh))
    return top


def plant_podium(M, gardens, fps, top):
    """Stone planters with planted tops on the podium roof, skipping any that would run into a tower."""
    for x, y, w, d, h in gardens:
        if any(abs(x - tx) < (w + tw) / 2.0 + 400 and abs(y - ty) < (d + td) / 2.0 + 400 for tx, ty, tw, td in fps):
            continue
        M.box("Stone", x, y, top, top + h, w, d, cap="Garden")


def split_styles(styles):
    """(styles for large faces, accent glass). Silver is bright and blows out in the sun on big faces, so it is kept
    for lobbies and crowns."""
    main = [s for s in styles if s != "Silver"] or list(styles)
    acc = "Silver" if "Silver" in styles else main[-1]
    return main, acc


def pick_styles(rng, styles):
    main, _ = split_styles(styles)
    p = rng.choice(main)
    q = rng.choice([s for s in main if s != p] or main)
    return p, q


def design_block(name, zone, styles, spandrel_ok=True):
    """Pure geometry for one block. Returns ([part dicts: mesh, ox, oy, yaw, diam], [tower info])."""
    rng = random.Random(city_plan.seed(name))
    x0, x1, y0, y1 = city_plan.block(name)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    lo, hi = city_plan.HEIGHTS[zone]
    M = Mesh()
    parts = [dict(mesh=M, ox=bx, oy=by, yaw=0.0, diam=0.0)]
    acc = split_styles(styles)[1]
    info = []

    def height(frac=1.0):
        return max(ST * 8, round(rng.uniform(lo, hi) * frac / ST) * ST)

    if zone == "paseo":
        tw, td = rng.uniform(3000, 5000), rng.uniform(3500, 6000)
        xe = city_plan.PASEO_FRONT_X - 2500.0
        lx = xe - tw / 2.0 - bx
        ly = rng.uniform(-(4500 - td / 2.0 - 500), (4500 - td / 2.0 - 500))
        H = height()
        p_, q_ = pick_styles(rng, styles)
        fam = rng.choice(FAMILY_BY_ZONE["paseo"])
        # the entrance faces the nearer cross street (the Paseo side is job 18's storefront podium)
        T = Tower(M, rng, bx, by, lx, ly, tw, td, H, 0.0, p_, q_, parts, acc, street=(0.0, 1.0 if ly >= 0 else -1.0))
        FAMILIES[fam](T)
        info.append((fam, tw, td, H, T.P, T.Q))
        return parts, info

    # core / midrise: podium + one or two towers
    is_mid = zone == "midrise"
    two = rng.random() < (0.35 if is_mid else 0.5)
    axis = rng.choice(["x", "y"])
    pw, pd = rng.uniform(6200, 7400), rng.uniform(6200, 7400)
    if two:                                   # room for two 30+ m towers side by side with a gap
        if axis == "x":
            pw = 7800.0
        else:
            pd = 7800.0
    pfloors = rng.choice([3, 4]) if is_mid else rng.choice([4, 5, 6])
    ps, pq = pick_styles(rng, styles)
    accent = rng.choice(["Concrete", "Spandrel"])
    gardens = []
    ztop = podium(M, rng, bx, by, pw, pd, pfloors, ps, accent, gardens)
    fams = FAMILY_BY_ZONE[zone]
    wmax = 4500 if is_mid else 6000
    hmin = ztop + 12 * ST
    if not two:
        W, D = rng.uniform(3000, wmax), rng.uniform(3000, wmax)
        lx = rng.uniform(-(pw / 2.0 - W / 2.0 - 500), pw / 2.0 - W / 2.0 - 500) * 0.8
        ly = rng.uniform(-(pd / 2.0 - D / 2.0 - 500), pd / 2.0 - D / 2.0 - 500) * 0.8
        H = max(height(), hmin)
        p_, q_ = pick_styles(rng, styles)
        fam = rng.choice(fams)
        T = Tower(M, rng, bx, by, lx, ly, W, D, H, ztop, p_, q_, parts, acc)
        FAMILIES[fam](T)
        info.append((fam, W, D, H, T.P, T.Q))
        plant_podium(M, gardens, [(lx, ly, W, D)], ztop)
        return parts, info
    span = pw if axis == "x" else pd
    cross = pd if axis == "x" else pw
    Hs = [max(height(), hmin), max(height(rng.uniform(0.5, 0.85)), hmin)]
    rng.shuffle(Hs)
    used, Ts = [], []
    for i in range(2):
        w_ = rng.uniform(3000, 3250)                 # along the split axis (gap stays 9 m or more)
        o_ = rng.uniform(3000, wmax)                 # across it
        c_along = (-span / 2.0 + 200 + w_ / 2.0) if i == 0 else (span / 2.0 - 200 - w_ / 2.0)
        off = rng.uniform(-1, 1) * max(0.0, cross / 2.0 - o_ / 2.0 - 500) * 0.7
        W, D = (w_, o_) if axis == "x" else (o_, w_)
        lx, ly = (c_along, off) if axis == "x" else (off, c_along)
        p_, q_ = pick_styles(rng, styles)
        fam = rng.choice(fams)
        T = Tower(M, rng, bx, by, lx, ly, W, D, Hs[i], ztop, p_, q_, parts, acc)
        FAMILIES[fam](T)
        Ts.append(T)
        used.append((lx, ly, W, D, Hs[i]))
        info.append((fam, W, D, Hs[i], T.P, T.Q))
    plant_podium(M, gardens, [(u[0], u[1], u[2], u[3]) for u in used], ztop)
    # sky bridge across the gap between the pair (only where their faces overlap by 15 m or more across the gap)
    a, b = used
    k_al, k_cr = (0, 1) if axis == "x" else (1, 0)
    lo_c = max(a[k_cr] - a[2 + k_cr] / 2.0, b[k_cr] - b[2 + k_cr] / 2.0)
    hi_c = min(a[k_cr] + a[2 + k_cr] / 2.0, b[k_cr] + b[2 + k_cr] / 2.0)
    if min(a[4], b[4]) >= 11000 and hi_c - lo_c >= 1500:
        zb_ = max(ST * 8, round(min(a[4], b[4]) * rng.uniform(0.5, 0.68) / ST) * ST)
        # ends run 30 % into each tower, so a tapered or set-back face at this height still swallows them
        g0 = a[k_al] + a[2 + k_al] / 2.0 - max(150.0, a[2 + k_al] * 0.3)
        g1 = b[k_al] - b[2 + k_al] / 2.0 + max(150.0, b[2 + k_al] * 0.3)
        along_c, along_w = (g0 + g1) / 2.0, abs(g1 - g0)
        cross_c = (lo_c + hi_c) / 2.0
        cross_w = min(rng.uniform(900, 1300), hi_c - lo_c - 300)
        bxp, byp, ww, dd = ((along_c, cross_c, along_w, cross_w) if axis == "x" else (cross_c, along_c, cross_w, along_w))
        # glazed bridge in the first tower's wall, between dark metal floor and roof slabs that run 40 cm proud
        M.box(Ts[0].P + "_F", bxp, byp, zb_ + 60, zb_ + 3 * ST - 60, ww, dd, 0.0, cap="Fin", bottom="Fin")
        sw, sd = (ww, dd + 80) if axis == "x" else (ww + 80, dd)
        for z0 in (zb_, zb_ + 3 * ST - 60):
            M.box("Fin", bxp, byp, z0, z0 + 60, sw, sd, 0.0, cap="Fin", bottom="Fin")
    return parts, info


def design_landmark(name, styles):
    """C-N1: a 600 m supertall. Rounded-triangle plan, tapering and twisting in stacked yawed steps, three setbacks with
    sky gardens, a lit crown, a spire and glowing corner lines."""
    rng = random.Random(city_plan.seed(name))
    x0, x1, y0, y1 = city_plan.block(name)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    M = Mesh()
    parts = [dict(mesh=M, ox=bx, oy=by, yaw=0.0, diam=0.0)]
    main_styles, acc = split_styles(styles)
    p_, q_ = main_styles[0], main_styles[1 % len(main_styles)]
    T = Tower(M, rng, bx, by, 0.0, 0.0, 7000.0, 7000.0, 60000.0, 0.0, p_, q_, parts, acc, street=(0.0, -1.0))
    R = 3600.0
    base_pts = ngon_pts(R, 3, math.pi / 2)
    o = bevel(base_pts, R * 0.55, 6)
    # corner strip indices: the middle point of each corner arc (6 arc pts + 1 exit point per corner = 7)
    strips = [3, 10, 17]
    # base: three storeys of a wider hexagonal pavilion (colonnade, recessed lobby, oversailing slab), a paved roof
    # terrace with planters round the tower, and the entrance canopy toward the axis boulevard
    pod = bevel(ngon_pts(R * 1.1, 6, 0.0), R * 0.2, 3)
    z0 = 3 * ST
    T.base(pod, z0, 380.0, top="Stone")
    picks = [(T.d.uniform(0, 2 * math.pi), T.d.uniform(0, 1), T.d.uniform(300, 600), T.d.uniform(70, 110),
              T.d.uniform(0.5, 1.0)) for _ in range(14)]
    T.planters(o, grow(pod, -100.0), z0, 0.0, 0.0, 0.0, picks)
    # tiers (heights above ground, m): (top m, scale at the top, setback after)
    tiers = [(170.0, 0.88, 0.76), (300.0, 0.70, 0.58), (420.0, 0.52, 0.42), (505.0, 0.34, None)]
    s = 1.0
    yaw = 0.0
    z = z0
    yl = 0.0
    for k, (top_m, s_top, s_next) in enumerate(tiers):
        zt = T.q(top_m * 100.0)
        yaw0 = yaw
        yaw1 = yaw0 + 6.0 * (zt - z) / 3800.0
        yw, g = twist_stack(T, o, z, zt, s, s_top, yaw0, yaw1, floors=3, strips=strips,
                            style=(T.P if k % 2 == 0 else T.Q), cap=None)
        yl = yw - g                 # the top step's yaw in its actor's frame: band, terrace and beacons follow it
        yaw = yaw1
        T.band(o, zt, zt + 2 * ST, s_top, yaw=yl, cap=None if s_next else "Concrete")
        zt += 2 * ST
        T.light_ring(o, zt - 330, s_top * 1.012, yaw=yl)
        if s_next:
            T.garden(o, zt, s_top, s_next, yaw=yl)
            z = zt
            s = s_next
        else:
            z = zt
            s = s_top
        T.top = (o, zt, s_top, 0.0, 0.0, yl)
        # beacons on each setback (the three corner masts)
        if s_next:
            for pt in (o[3], o[10], o[17]):
                x, yv = rot(pt[0] * s_top, pt[1] * s_top, yl)
                T.beacon(x, yv, zt + 80)
    # crown: a lit glass lantern with a metal coping, then the spire (all in the top step's actor)
    zc = z
    crown_o = bevel(ngon_pts(R, 3, math.pi / 2), R * 0.5, 4)
    hc = 3000.0
    T.pr(crown_o, zc, zc + hc, 0.34, 0.26, 0.0, 0.0, yl, style=acc, cap="Fin")
    T.pr(crown_o, zc + hc - 40, zc + hc + 80, 0.285, 0.285, 0.0, 0.0, yl, slot="Metal", cap="Metal", bottom="Metal")
    for zr, hh in ((700.0, 60), (1700.0, 60), (2700.0, 100)):
        T.light_ring(crown_o, zc + zr, lerp_s(zr, 0.0, hc, 0.34, 0.26), yaw=yl, h=hh)
    zs = zc + hc + 80
    T.spire(0.0, 0.0, zs, 60000.0 - zs - T.zb, 170.0)
    T.back()
    info = [("supertall twist-setback", 2 * R * math.sqrt(3) / 2 * 1.0, 1.5 * R, 60000.0, T.P, T.Q)]
    return parts, info


# =====================================================================================================================
# Unreal side
# =====================================================================================================================
def log(s):
    L.append(s)


def build_mesh(tools, name, verts, uvs, groups):
    sm = unreal.load_asset(f"{MESHD}/{name}") or tools.create_asset(name, MESHD, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(sum(len(t) for _, t in groups))
    # per-vertex normals: sum of the face normals that use the vertex. Faces that share vertices (curved runs) shade
    # smooth; every hard edge has its own vertices, so boxes and tapers are flat-shaded per face.
    nrm = [[0.0, 0.0, 0.0] for _ in verts]
    for _, tris in groups:
        for a, b, c in tris:
            pa, pb, pc = verts[a], verts[b], verts[c]
            ux, uy, uz = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
            vx, vy, vz = pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2]
            n3 = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
            for k in (a, b, c):
                nrm[k][0] += n3[0]
                nrm[k][1] += n3[1]
                nrm[k][2] += n3[2]
    vi = []
    set_n = [True]
    for (x, y, z), (u, v), nn in zip(verts, uvs, nrm):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        if set_n[0]:
            ln = math.sqrt(nn[0] ** 2 + nn[1] ** 2 + nn[2] ** 2) or 1.0
            try:
                d.set_vertex_instance_normal(ins, unreal.Vector(nn[0] / ln, nn[1] / ln, nn[2] / ln))
            except Exception as e:   # noqa: BLE001
                set_n[0] = False
                log(f"set_vertex_instance_normal unavailable ({e}); the engine computes normals")
        vi.append(ins)
    for slot, tris in groups:
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, slot)
        for a, b, c in tris:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def own_material(tools, mel, name, base, rough=0.6, metal=0.0, emissive=None):
    """A plain material in /Game/City/Towers, made once (kept on re-runs)."""
    path = f"{MATD}/{name}"
    m = unreal.load_asset(path)
    if m is not None:
        return m
    MP = unreal.MaterialProperty
    m = tools.create_asset(name, MATD, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)

    def c3(rgb, x, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x, y)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        return e

    def c1(v, x, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, x, y)
        e.set_editor_property("r", float(v))
        return e
    mel.connect_material_property(c3(base, -400, 0), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(c1(rough, -400, 200), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(c1(metal, -400, 300), "", MP.MP_METALLIC)
    if emissive:
        mel.connect_material_property(c3(emissive, -400, 400), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def discover_styles():
    """Job 12's library: names like /Game/Bay/SkylineDetail/MI_Sky_<Style>_Flat and ..._Round."""
    flat_, round_ = {}, {}
    try:
        for p_ in unreal.EditorAssetLibrary.list_assets(SKYD, recursive=True, include_folder=False):
            nm = p_.split("/")[-1].split(".")[0]
            mt = re.match(r"^MI_Sky_(.+)_(Flat|Round)$", nm)
            if mt:
                (flat_ if mt.group(2) == "Flat" else round_)[mt.group(1)] = p_.split(".")[0]
    except Exception as e:   # noqa: BLE001
        log(f"could not list {SKYD}: {e}")
    return flat_, round_


def run():
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    mel = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    unreal.EditorAssetLibrary.make_directory(GAME)

    del BEACONS[:]
    VARIANTS.clear()
    VAR_N[0] = 0
    # 1. clear our own actors
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log(f"removed {gone} old {P}* actors")

    # 2. terrain verdicts from job 15
    skip = set()
    jp = os.path.join(_HERE, "city_grid_terrain.json")
    if os.path.exists(jp):
        try:
            with open(jp, "r", encoding="utf-8") as f:
                d = json.load(f)
            d = d.get("blocks", d) if isinstance(d, dict) else d
            if isinstance(d, dict):
                for k, v in d.items():
                    if k == "needs_grading" and isinstance(v, list):
                        skip.update(str(x) for x in v)
                    elif (isinstance(v, dict) and v.get("needs_grading")) or v == "needs_grading":
                        skip.add(k)
            elif isinstance(d, list):
                for it in d:
                    if isinstance(it, str):
                        skip.add(it)
                    elif isinstance(it, dict) and it.get("needs_grading"):
                        skip.add(str(it.get("block") or it.get("name") or it.get("id")))
            log(f"city_grid_terrain.json: needs_grading = {sorted(skip)}")
        except Exception as e:   # noqa: BLE001
            log(f"city_grid_terrain.json unreadable ({e}); building every block")
    else:
        log("city_grid_terrain.json not found (job 15 has not run); building every block")

    # 3. materials
    flat_, round_ = discover_styles()
    sp_key = next((k for k in flat_ if k.lower().startswith("spandrel")), None)
    styles = sorted(k for k in flat_ if k != sp_key)
    mats = {}
    no_sky = not styles
    if styles:
        log(f"job 12 glass styles found: {styles}; spandrel: {sp_key}")
    else:
        log(f"WARNING: no MI_Sky_*_Flat in {SKYD}; falling back to the old MI_Bay glass instances")
        for st, path in (("BlueGrey", "/Game/Bay/MI_Bay_GlassBlue"), ("Bronze", "/Game/Bay/MI_Bay_GlassBronze"),
                         ("Dark", "/Game/Bay/MI_Bay_DarkGlass"), ("Silver", "/Game/Bay/MI_Bay_GlassSilver")):
            a = unreal.load_asset(path) or unreal.load_asset("/Game/Materials/M_Glass_Exterior")
            mats[st + "_F"] = mats[st + "_R"] = a
        styles = ["BlueGrey", "Bronze", "Dark", "Silver"]
    own = {
        "Concrete": own_material(tools, mel, "M_Towx_Concrete", (0.40, 0.40, 0.39), 0.8),
        "Metal": own_material(tools, mel, "M_Towx_Metal", (0.30, 0.31, 0.33), 0.35, 1.0),
        "Light": own_material(tools, mel, "M_Towx_Light", (0.1, 0.09, 0.07), 0.5, 0.0, (9.0, 6.4, 3.4)),
        "Stone": own_material(tools, mel, "M_Towx_Stone", (0.34, 0.30, 0.25), 0.7),
        "Shop": own_material(tools, mel, "M_Towx_Shop", (0.10, 0.07, 0.04), 0.4, 0.0, (5.0, 2.9, 1.3)),
        "Garden": own_material(tools, mel, "M_Towx_Garden", (0.05, 0.16, 0.04), 0.92),
        "Beacon": own_material(tools, mel, "M_Towx_Beacon", (0.3, 0.0, 0.0), 0.4, 0.0, (60.0, 0.4, 0.25)),
        # dark graphite metal: twist-step fins, slab edges, soffits, parapet inner faces, light-reveal lips
        "Fin": own_material(tools, mel, "M_Towx_Fin", (0.045, 0.046, 0.05), 0.38, 1.0),
    }
    if not sp_key:
        own["Spandrel"] = own_material(tools, mel, "M_Towx_Spandrel", (0.035, 0.032, 0.03), 0.35, 0.6)
        log("no spandrel instance in job 12's library: using M_Towx_Spandrel")
    cache = {}
    warned = []

    def child(name, parent, size_xy, rnd, var=None):
        """An instance of a job 12 instance that carries this actor's size: the wall maps by the actor's own axes and
        size (SizeX / SizeY / SizeZ, cm), and floors count from the plaza (SizeZ 200 puts the piece bottom under -3850).
        var: this tower's own look (scalars, and a multiplier on the parent's GlassTint)."""
        if name not in cache:
            mi = unreal.load_asset(f"{MATD}/{name}") or tools.create_asset(
                name, MATD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            mi.set_editor_property("parent", parent)
            for k, v in (("SizeX", size_xy), ("SizeY", size_xy), ("SizeZ", 200.0), ("Round", 1.0 if rnd else 0.0)):
                mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
            extra = ""
            if var:
                for k, v in var["scalars"].items():
                    mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
                extra = ", " + ", ".join(f"{k} {v:.1f}" for k, v in var["scalars"].items())
                t = var.get("tint")
                if t:
                    try:
                        c = mel.get_material_instance_vector_parameter_value(parent, "GlassTint")
                        mel.set_material_instance_vector_parameter_value(
                            mi, "GlassTint", unreal.LinearColor(c.r * t[0], c.g * t[1], c.b * t[2], 1.0))
                        extra += f", tint x({t[0]:.2f},{t[1]:.2f},{t[2]:.2f})"
                    except Exception as e:   # noqa: BLE001
                        if not warned:
                            warned.append(1)
                            log(f"  GlassTint variation skipped ({e})")
            mel.update_material_instance(mi)
            cache[name] = mi
            log(f"  instance {name}: parent {parent.get_name()}, SizeX/Y {size_xy:.0f}, SizeZ 200, Round {int(rnd)}{extra}")
        return cache[name]

    def mat_for(nm, diam):
        if nm in own:
            return own[nm]
        rnd = nm.endswith("_R")
        tok = nm[:-2] if nm.endswith(("_F", "_R")) else nm
        st, _, var = tok.partition("#")
        if no_sky:
            return mats.get(st + ("_R" if rnd else "_F")) or mats.get(st + "_F")
        if st == "Spandrel":
            st = sp_key
        if st not in flat_:
            return None
        vp = VARIANTS.get(tok) if var else None
        tag = f"{st}_v{var}" if var else st
        if rnd:
            parent = unreal.load_asset(round_.get(st, flat_[st]))
            return child(f"MI_Towx_{tag}_R{int(round(diam / 10.0))}", parent, diam, True, vp)
        return child(f"MI_Towx_{tag}_F", unreal.load_asset(flat_[st]), BLOCKSPAN, False, vp)

    # 4. blocks
    made = 0
    try:   # job 22: pick up a REAL_BUILDINGS edit made since the last run in this editor session
        import importlib
        importlib.reload(city_plan)
    except Exception as e:   # noqa: BLE001
        log(f"city_plan reload failed ({e}); using the loaded copy")
    real = getattr(city_plan, "REAL_BUILDINGS", {})   # job 22: blocks given to one of our own buildings (city_hq_kit.py)
    for name in city_plan.blocks():
        zone = city_plan.ZONE.get(name)
        if zone not in ("paseo", "core", "midrise", "landmark"):
            continue
        if name in real:
            log(f"{name}: skipped (REAL_BUILDINGS: {real[name].get('name', real[name].get('kind'))})")
            continue
        if name in skip:
            log(f"{name}: skipped (needs_grading)")
            continue
        try:
            parts, info = design_landmark(name, styles) if zone == "landmark" else design_block(name, zone, styles)
            for k, part in enumerate(parts):
                M = part["mesh"]
                if not M.v:
                    continue
                groups = list(M.g.items())
                tag = name.replace("-", "_") + ("" if k == 0 else f"_p{k}")
                us = [u for u, _ in M.uv]
                vs = [v_ for _, v_ in M.uv]
                sm = build_mesh(tools, "SM_Towx_" + tag, M.v, M.uv, groups)
                a = ea.spawn_actor_from_object(sm, unreal.Vector(part["ox"], part["oy"], G),
                                               unreal.Rotator(roll=0.0, pitch=0.0, yaw=part["yaw"]))
                comp = a.static_mesh_component
                names = [str(n) for n in comp.get_material_slot_names()]
                if len(names) != len(groups):
                    log(f"  {tag}: WARNING mesh reports {len(names)} slots for {len(groups)} groups: {names}")
                if not names:
                    names = [g for g, _ in groups]    # last resort: group order
                desc = []
                for i, nm in enumerate(names):
                    m_ = mat_for(nm, part["diam"])
                    if m_ is None:
                        log(f"  {tag}: slot {i} '{nm}' has no material; left alone")
                        continue
                    comp.set_material(i, m_)
                    got = comp.get_material(i)
                    desc.append(f"{i}={nm}->{m_.get_name()}" + ("" if got == m_ else " (MISMATCH: read back " +
                                                                  (got.get_name() if got else "None") + ")"))
                log(f"  {tag} (origin {part['ox']:.0f},{part['oy']:.0f} yaw {part['yaw']:.0f} round {part['diam']:.0f}) slots: "
                    + ", ".join(desc))
                log(f"  {tag}: {len(M.v)} verts, {sum(len(t) for _, t in groups)} tris, UV u {min(us):.0f}..{max(us):.0f}, "
                    f"v {min(vs):.0f}..{max(vs):.0f} (the wall maps from the actor frame and Size params, not UV)")
                comp.set_editor_property("cast_shadow", True)
                comp.set_mobility(unreal.ComponentMobility.STATIC)
                a.set_actor_label(P + tag)
                a.set_folder_path(FOLDER)
                made += 1
            for fam, w, dd, h, p_, q_ in info:
                line = f"{name} [{zone}] {fam}: {w / 100:.0f} x {dd / 100:.0f} m, roof {h / 100:.0f} m, glass {p_}/{q_}"
                INFO.append(line)
                log(line)
        except Exception as e:   # noqa: BLE001
            log(f"{name}: FAILED {e} {traceback.format_exc()[-900:]}")

    # 5. aircraft warning lights: one instanced actor for the whole city
    if BEACONS:
        ism = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        root = sub.k2_gather_subobject_data_for_instance(ism)[0]
        res = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                                 blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(sub.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(unreal.load_asset(SPHERE))
        comp.set_material(0, own["Beacon"])
        comp.set_editor_property("cast_shadow", False)
        ism.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
        for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
            if _m is not None:
                unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        ts = [unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), unreal.Vector(0.9, 0.9, 0.9))
              for x, y, z in BEACONS]
        comp.add_instances(ts, False, True)
        ism.set_actor_label(P + "beacons")
        ism.set_folder_path(FOLDER)
        log(f"beacons: {len(ts)} aircraft warning lights in one actor")
    log(f"made {made} tower actors + 1 beacon actor")


def main():
    try:
        run()
    except Exception as e:   # noqa: BLE001
        log(f"FAILED: {e} {traceback.format_exc()[-1500:]}")
    unreal.log("CITYTOWERS " + " | ".join(L))
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
            f.write("\n".join(L))
    except Exception:   # noqa: BLE001
        pass


if __name__ == "__main__":
    main()
