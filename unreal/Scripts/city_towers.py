"""Job 16, city_towers: real-scale towers for the new downtown (label prefix towx_, folder City/Towers).

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the
world."  The old city's buildings were "tiny little buildings", so the city is rebuilt at real downtown scale; this job
is the skyline.

What it builds (one generated mesh and ONE actor per block, plus one instanced actor for the aircraft lights):
- core / midrise blocks: a podium (3-6 storeys, terraces, canopy) carrying one or two towers (30-60 m footprints,
  heights from city_plan.HEIGHTS), a sky bridge between a pair.
- paseo blocks (column A): one tower set back 25 m from x -7330 (the storefront podium is job 18's, not built here).
- landmark block C-N1: a 600 m supertall: a rounded-triangle plan that tapers and twists in stacked yawed steps, three
  setbacks with sky gardens, a lit crown, a spire and glowing corner lines for the night.
Forms: setbacks, chamfered / rounded corners, tapers, twists (stacks of yawed boxes), cylinders, crystals, art-deco
stepped towers, shard triangles, split tops, cantilevered stacks; crowns with plant, lanterns, fins, halos and masts.
Curtain walls come from job 12's library in /Game/Bay/SkylineDetail (MI_Sky_<Style>_Flat on flat faces, _Round on
curved faces, a spandrel instance for bands); if a name is missing it falls back (see the log). Walls are one slot per
material on a single generated mesh, so there are no spheres or cones on glass.

Blocks marked needs_grading in unreal/Scripts/city_grid_terrain.json are skipped; if that file is missing every block
is built (logged). Each block draws from random.Random(city_plan.seed(block)), so a re-run gives the same towers.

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
G = city_plan.G
ST = city_plan.STOREY
FLIP = True            # winding of generated meshes, same convention as tower_city_bay.py
L = []
INFO = []              # one line per tower for the log
BEACONS = []           # world (x, y, z) of aircraft warning lights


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


class Mesh:
    """Triangles collected per material slot, shared vertices along curved runs (smooth), duplicated on hard edges."""

    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def _add(self, p, uv):
        self.v.append(p)
        self.uv.append(uv)
        return len(self.v) - 1

    def prism(self, outline, z0, z1, s0=1.0, s1=1.0, dx=0.0, dy=0.0, yaw=0.0, flat_slot="Concrete", round_slot=None,
              cap=None, cap_slot=None, bottom=None):
        """Extrude an outline from scale s0 at z0 to scale s1 at z1 (scaled about its own centre, then yawed and moved
        by dx, dy). cap: slot for the top face (None = no top)."""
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
        if bottom:   # underside (canopies are seen from below)
            under = [tf(j, s0, z0) for j in range(n)]
            cx = sum(p[0] for p in under) / n
            cy = sum(p[1] for p in under) / n
            ci = self._add((cx, cy, z0), (cx / 100.0, cy / 100.0))
            ri = [self._add(p, (p[0] / 100.0, p[1] / 100.0)) for p in under]
            t = self.g.setdefault(bottom, [])
            for j in range(n):
                t.append((ci, ri[(j + 1) % n], ri[j]))

    def box(self, slot, x, y, z0, z1, w, d, yaw=0.0, cap=None, bottom=None):
        self.prism(flat(rect_pts(w / 2.0, d / 2.0)), z0, z1, 1.0, 1.0, x, y, yaw, slot, slot, cap=cap or slot, bottom=bottom)

    def quad(self, slot, a, b, c, d):
        i = [self._add(p, uv) for p, uv in zip((a, b, c, d), ((0, 0), (1, 0), (1, 1), (0, 1)))]
        self.g.setdefault(slot, []).extend([(i[0], i[1], i[2]), (i[0], i[2], i[3])])


def rot(x, y, yaw):
    co, si = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x * co - y * si, x * si + y * co


class Tower:
    """Drawing context for one tower inside a block mesh. All x, y are block-local; z is above ground."""

    def __init__(self, M, rng, bx, by, lx, ly, W, D, H, zb, P_, Q_, parts=None, acc=None):
        self.M, self.rng, self.bx, self.by, self.lx, self.ly = M, rng, bx, by, lx, ly
        self.main, self.wx, self.wy = M, lx, ly     # the block mesh, and where this tower's centre is in the block
        self.parts = parts if parts is not None else []
        self.W, self.D, self.zb, self.P, self.Q = W, D, zb, P_, Q_
        self.acc = acc or Q_      # accent glass (Silver): lobbies and crowns only
        self.round = False
        self.H = H - zb            # body height above its own base
        self.top = None

    # The curtain wall maps by the ACTOR's own axes and size, so a tower that needs its own frame (a true cylinder, or
    # a group of yawed twist steps) gets its own mesh/actor: part() starts one centred on this tower.
    def part(self, yaw=0.0, diam=0.0):
        m = Mesh()
        self.parts.append(dict(mesh=m, ox=self.bx + self.wx, oy=self.by + self.wy, yaw=yaw, diam=diam))
        self.M, self.lx, self.ly, self.round = m, 0.0, 0.0, diam > 0
        return m

    def back(self):
        self.M, self.lx, self.ly, self.round = self.main, self.wx, self.wy, False

    # materials by style: "<Style>_F" flat faces; "<Style>_R" only inside a round part (else flat as well)
    def f(self, st):
        return st + "_F"

    def r(self, st):
        return st + "_R" if self.round else st + "_F"

    def q(self, z):
        """Snap a height to whole storeys."""
        return max(ST * 2, round(z / ST) * ST)

    def pr(self, outline, z0, z1, s0=1.0, s1=1.0, dx=0.0, dy=0.0, yaw=0.0, style=None, slot=None, cap=None, cap_slot=None,
           bottom=None):
        if slot:
            if slot == "Spandrel" and self.round:
                slot = "Spandrel_R"
            fs = rs = slot
        else:
            st = style or self.P
            fs, rs = self.f(st), self.r(st)
        self.M.prism(outline, z0 + self.zb, z1 + self.zb, s0, s1, self.lx + dx, self.ly + dy, yaw, fs, rs, cap, cap_slot, bottom)
        self.top = (outline, z1, s1, dx, dy, yaw)

    def bx_(self, slot, x, y, z0, z1, w, d, yaw=0.0, cap=None):
        self.M.box(slot, self.lx + x, self.ly + y, z0 + self.zb, z1 + self.zb, w, d, yaw, cap)

    def beacon(self, x, y, z):
        BEACONS.append((self.bx + self.wx + x, self.by + self.wy + y, G + z + self.zb))

    # ---- parts -----------------------------------------------------------------------------------------------
    def outline_rect(self, kind=None):
        hx, hy = self.W / 2.0, self.D / 2.0
        kind = kind or self.rng.choice(["round", "round", "chamfer", "chamfer", "sharp"])
        c = min(hx, hy) * self.rng.uniform(0.16, 0.3)
        if kind == "sharp":
            return flat(rect_pts(hx, hy))
        return bevel(rect_pts(hx, hy), c, 5 if kind == "round" else 0)

    def lobby(self, outline, s=1.0):
        """Double-height glass base under a slab canopy; returns the z where the body starts (0 on a podium)."""
        if self.zb > 0:
            return 0.0
        self.pr(outline, -60, 2 * ST, s * 0.975, s * 0.975, style=self.acc)
        self.pr(outline, 2 * ST - 90, 2 * ST, s * 1.045, s * 1.045, slot="Concrete", cap="Concrete", bottom="Concrete")
        return 2 * ST        # the body starts on a floor line, so the wall's transoms meet the slabs

    def band(self, outline, z0, z1, s, dx=0.0, dy=0.0, yaw=0.0, s1=None, cap="Concrete"):
        """A mechanical / refuge floor: spandrel louvres, a touch proud of the glass."""
        s1 = s if s1 is None else s1
        self.pr(outline, z0, z1, s * 1.012, s1 * 1.012, dx, dy, yaw, slot="Spandrel", cap=cap)

    def garden(self, outline, z, s_lo, s_hi, dx=0.0, dy=0.0, yaw=0.0):
        """A planted terrace where a tier steps in (z = the floor line it sits on): a slab just under it, green top and a
        few blocks of foliage. The tier below must not have its own cap."""
        self.pr(outline, z - 70, z, s_lo * 1.012, s_lo * 1.012, dx, dy, yaw, slot="Concrete", cap="Garden")
        r_in = inscribed(outline)
        r1, r0 = r_in * s_hi * 1.08 + 120, r_in * s_lo * 0.9
        if r0 - r1 < 450:
            return
        for _ in range(self.rng.randint(5, 10)):
            a = self.rng.uniform(0, 2 * math.pi)
            rr = self.rng.uniform(r1 + 150, r0 - 150)
            w = self.rng.uniform(350, 800)
            h = self.rng.uniform(300, 700)
            x, y = rot(rr * math.cos(a), rr * math.sin(a), yaw)
            self.bx_("Garden", dx + x, dy + y, z, z + h, w, w * self.rng.uniform(0.7, 1.2), self.rng.uniform(0, 90))

    def light_ring(self, outline, z, s, dx=0.0, dy=0.0, yaw=0.0, h=45):
        self.pr(outline, z, z + h, s * 1.014, s * 1.014, dx, dy, yaw, slot="Light")

    def spire(self, x, y, z0, height, r=140.0):
        """Octagonal mast narrowing to a needle, with a beacon on the tip."""
        o = flat(ngon_pts(r, 8, math.pi / 8))
        self.pr(o, z0, z0 + height * 0.55, 1.0, 0.38, x, y, 0.0, slot="Metal", cap="Metal")
        self.pr(o, z0 + height * 0.55, z0 + height, 0.38, 0.07, x, y, 0.0, slot="Metal", cap="Metal")
        self.pr(o, z0 + height * 0.30, z0 + height * 0.30 + 60, 0.75, 0.75, x, y, 0.0, slot="Light")
        self.beacon(x, y, z0 + height + 40)

    def crown(self, kind, lit=True):
        """Roof treatment on whatever the last section was: parapet, then plant / lantern / fins / spire."""
        outline, z, s, dx, dy, yaw = self.top
        self.pr(outline, z, z + 110, s, s, dx, dy, yaw, slot="Concrete", cap="Concrete")
        zp = z + 110
        r_in = inscribed(outline) * s
        if lit:
            self.light_ring(outline, z - 330, s, dx, dy, yaw)
        # plant boxes on every roof
        for _ in range(self.rng.randint(3, 6)):
            a = self.rng.uniform(0, 2 * math.pi)
            rr = self.rng.uniform(0, r_in * 0.5)
            w = self.rng.uniform(300, min(900, max(320, r_in * 0.35)))
            h = self.rng.uniform(250, 650)
            x, y = rot(rr * math.cos(a), rr * math.sin(a), yaw)
            self.bx_(self.rng.choice(["Concrete", "Metal", "Spandrel"]), dx + x, dy + y, zp, zp + h, w,
                     w * self.rng.uniform(0.6, 1.3), yaw)
        for k in range(4):   # roof corner beacons / lightning masts
            a = math.pi / 4 + k * math.pi / 2
            x, y = rot(r_in * 0.72 * math.cos(a), r_in * 0.72 * math.sin(a), yaw)
            self.bx_("Metal", dx + x, dy + y, zp, zp + 600, 45, 45)
            if self.H > 8000:
                self.beacon(dx + x, dy + y, zp + 650)
        if kind == "lantern":
            h = self.rng.uniform(1100, 2000)
            self.pr(outline, zp, zp + h, s * 0.8, s * 0.7, dx, dy, yaw, style=self.acc, cap="Metal")
            self.light_ring(outline, zp + h - 190, s * 0.72, dx, dy, yaw, 100)   # a 1 m glowing band under the roof
            self.pr(outline, zp + h * 0.55, zp + h * 0.55 + 80, s * 0.76, s * 0.76, dx, dy, yaw, slot="Metal")
            self.spire(dx, dy, zp + h, self.rng.uniform(1800, 3200), 80.0)
        elif kind == "fins":
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                x, y = rot(r_in * 0.9 * math.cos(a), r_in * 0.9 * math.sin(a), yaw)
                h = self.rng.uniform(2200, 4200)
                self.bx_("Metal", dx + x, dy + y, zp, zp + h, 160, 160, yaw + 45)
                self.bx_("Light", dx + x, dy + y, zp + h, zp + h + 40, 130, 130, yaw + 45)
        elif kind == "mast":
            self.spire(dx, dy, zp + 300, self.rng.uniform(2500, 5000), 110.0)
        elif kind == "halo":
            self.light_ring(outline, zp, s, dx, dy, yaw, 70)
            self.pr(outline, zp + 70, zp + 700, s * 0.82, s * 0.82, dx, dy, yaw, slot="Metal", cap="Concrete")
            self.spire(dx, dy, zp + 700, self.rng.uniform(1500, 2800), 90.0)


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


def twist_stack(T, o, z0, z1, s0, s1, yaw0, yaw1, floors=5, slab=True, strips=None, style=None):
    """Stacked yawed prisms: each step is a few floors, turned a little further and a little smaller than the one
    below, with a slim spandrel slab between steps. Returns the last yaw and scale."""
    n = max(1, int(round((z1 - z0) / (floors * ST))))
    cur = None
    for i in range(n):
        a, b = i / n, (i + 1) / n
        za, zb_ = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b
        sa, sb = s0 + (s1 - s0) * a, s0 + (s1 - s0) * b
        yw = yaw0 + (yaw1 - yaw0) * a
        g = round(yw / 6.0) * 6.0          # steps within 3 degrees share one actor, turned to the group's angle
        if g != cur:
            T.part(yaw=g)
            cur = g
        yl = yw - g
        T.pr(o, za, zb_, sa, sb, 0.0, 0.0, yl, style=style)
        if slab and i < n - 1:
            T.pr(o, zb_, zb_ + 70, sb * 1.012, sb * 1.012, 0.0, 0.0, yl, slot="Spandrel")
        if strips:
            for k in strips:
                px, py, _ = o[k]
                ln = math.hypot(px, py) or 1.0
                ux, uy = px / ln, py / ln
                tx, ty = -uy, ux
                p0 = (px * sa + ux * 35, py * sa + uy * 35)
                p1 = (px * sb + ux * 35, py * sb + uy * 35)
                A, B = rot(*p0, yl), rot(*p1, yl)
                tA, tB = rot(tx, ty, yl)
                zz0, zz1 = za + T.zb, zb_ + T.zb
                wd = 28.0
                T.M.quad("Light", (A[0] - tA * wd, A[1] - tB * wd, zz0), (A[0] + tA * wd, A[1] + tB * wd, zz0),
                         (B[0] + tA * wd, B[1] + tB * wd, zz1), (B[0] - tA * wd, B[1] - tB * wd, zz1))
    T.back()
    return yaw1, s1


def fam_twist(T):
    o = T.outline_rect(T.rng.choice(["round", "chamfer"]))
    z = T.lobby(o)
    zt = T.q(T.H)
    sgn = T.rng.choice([-1, 1])
    total = sgn * T.rng.uniform(55, 110)
    s_top = T.rng.uniform(0.62, 0.82)
    yw, sc = twist_stack(T, o, z, zt, 1.0, s_top, 0.0, total, floors=T.rng.choice([4, 5, 6]))
    T.top = (o, zt, s_top, 0.0, 0.0, yw)
    T.crown(T.rng.choice(["halo", "lantern", "fins"]))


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
    T.pr(o, z_k, zt, 1.0, T.rng.uniform(0.2, 0.34), style=T.P, cap="Metal")   # faceted crystal crown
    T.light_ring(o, zt - 260, 0.45, h=100)
    T.light_ring(o, z_k - 40, 1.0)
    T.spire(0.0, 0.0, zt, T.rng.uniform(2800, 5200), 100.0)
    T.top = (o, zt, 0.28, 0.0, 0.0, 0.0)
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
        sb = s * (0.97 if i < tiers - 1 else 0.9)
        T.pr(o, a, b, s, sb, style=T.P if i % 2 == 0 else T.Q)
        if i < tiers - 1:
            T.light_ring(o, b - 330, sb * 0.99)
            T.pr(o, b - 70, b, sb * 1.012, sb * 1.012, slot="Concrete", cap="Concrete")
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
    T.light_ring(o, zt - 260, 0.42, h=100)
    T.light_ring(o, zk - 80, 0.82)
    T.spire(0.0, 0.0, zt, T.rng.uniform(3000, 6000), 100.0)
    T.top = (o, zt, 0.3, 0.0, 0.0, 0.0)


def fam_split(T):
    """A solid base, then two prongs of different height with a lit sky garden between."""
    o = T.outline_rect()
    z = T.lobby(o)
    zt = T.q(T.H)
    zb_ = z + T.q((zt - z) * 0.62)
    T.pr(o, z, zb_, 1.0, 1.0)
    T.pr(o, zb_ - 70, zb_, 1.012, 1.012, slot="Concrete", cap="Garden")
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
    """MVRDV-style cantilevered stack: boxes of changing size, shifted and yawed against each other."""
    z = T.lobby(T.outline_rect("chamfer"))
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
        T.pr(o, edges[i], edges[i + 1], 1.0, 1.0, dx, dy, yw, style=style, cap=None if gard else "Concrete")
        if gard:
            T.garden(o, edges[i + 1], 1.0, 0.7, dx, dy, yw)
        else:
            T.pr(o, edges[i + 1] - 60, edges[i + 1], 1.012, 1.012, dx, dy, yw, slot="Spandrel")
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


def podium(M, rng, bx, by, pw, pd, floors, style, accent):
    """Podium for a core / midrise block, built to read as a street of shops: stone piers carrying a deep canopy, a
    dark metal frame with warm glowing glazing in every bay (M_Towx_Shop), a stone plinth, an entrance bay with a portal
    canopy on each face, and clad / glazed storeys above. Its roof is on a floor line (floors * 380) so the tower's wall
    transoms meet it. Returns the roof z."""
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
        _face(M, "Stone", face, px, py, 0.0, ln, 0.0, 100.0, 40.0)        # plinth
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
    for _ in range(rng.randint(3, 6)):   # roof terraces and planting on the podium
        w, d = rng.uniform(800, 1800), rng.uniform(600, 1400)
        x = rng.uniform(-pw / 2.0 + w / 2.0 + 300, pw / 2.0 - w / 2.0 - 300)
        y = rng.uniform(-pd / 2.0 + d / 2.0 + 300, pd / 2.0 - d / 2.0 - 300)
        M.box("Garden", x, y, top + 2.0, top + rng.uniform(60, 110), w, d)
    return top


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
        T = Tower(M, rng, bx, by, lx, ly, tw, td, H, 0.0, p_, q_, parts, acc)
        FAMILIES[fam](T)
        info.append((fam, tw, td, H, p_, q_))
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
    ztop = podium(M, rng, bx, by, pw, pd, pfloors, ps, accent)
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
        FAMILIES[fam](Tower(M, rng, bx, by, lx, ly, W, D, H, ztop, p_, q_, parts, acc))
        info.append((fam, W, D, H, p_, q_))
        return parts, info
    span = pw if axis == "x" else pd
    cross = pd if axis == "x" else pw
    Hs = [max(height(), hmin), max(height(rng.uniform(0.5, 0.85)), hmin)]
    rng.shuffle(Hs)
    used = []
    for i in range(2):
        w_ = rng.uniform(3000, 3250)                 # along the split axis (gap stays 9 m or more)
        o_ = rng.uniform(3000, wmax)                 # across it
        c_along = (-span / 2.0 + 200 + w_ / 2.0) if i == 0 else (span / 2.0 - 200 - w_ / 2.0)
        off = rng.uniform(-1, 1) * max(0.0, cross / 2.0 - o_ / 2.0 - 500) * 0.7
        W, D = (w_, o_) if axis == "x" else (o_, w_)
        lx, ly = (c_along, off) if axis == "x" else (off, c_along)
        p_, q_ = pick_styles(rng, styles)
        fam = rng.choice(fams)
        FAMILIES[fam](Tower(M, rng, bx, by, lx, ly, W, D, Hs[i], ztop, p_, q_, parts, acc))
        used.append((lx, ly, W, D, Hs[i]))
        info.append((fam, W, D, Hs[i], p_, q_))
    # sky bridge across the gap between the pair (only where their faces overlap by 15 m or more across the gap)
    a, b = used
    k_al, k_cr = (0, 1) if axis == "x" else (1, 0)
    lo_c = max(a[k_cr] - a[2 + k_cr] / 2.0, b[k_cr] - b[2 + k_cr] / 2.0)
    hi_c = min(a[k_cr] + a[2 + k_cr] / 2.0, b[k_cr] + b[2 + k_cr] / 2.0)
    if min(a[4], b[4]) >= 11000 and hi_c - lo_c >= 1500:
        zb_ = max(ST * 8, round(min(a[4], b[4]) * rng.uniform(0.5, 0.68) / ST) * ST)
        g0 = a[k_al] + a[2 + k_al] / 2.0 - 150
        g1 = b[k_al] - b[2 + k_al] / 2.0 + 150
        along_c, along_w = (g0 + g1) / 2.0, abs(g1 - g0)
        cross_c = (lo_c + hi_c) / 2.0
        cross_w = min(rng.uniform(900, 1300), hi_c - lo_c - 300)
        bxp, byp, ww, dd = ((along_c, cross_c, along_w, cross_w) if axis == "x" else (cross_c, along_c, cross_w, along_w))
        M.box("Spandrel", bxp, byp, zb_, zb_ + 3 * ST, ww, dd, 0.0, cap="Concrete")
        M.box("Light", bxp, byp, zb_ + 3 * ST, zb_ + 3 * ST + 25, ww * 0.9, dd * 0.9, 0.0, cap="Concrete")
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
    T = Tower(M, rng, bx, by, 0.0, 0.0, 7000.0, 7000.0, 60000.0, 0.0, p_, q_, parts, acc)
    R = 3600.0
    base_pts = ngon_pts(R, 3, math.pi / 2)
    o = bevel(base_pts, R * 0.55, 6)
    # corner strip indices: the middle point of each corner arc (6 arc pts + 1 exit point per corner = 7)
    strips = [3, 10, 17]
    # podium / base: three storeys of a wider hexagonal plinth, with the lobby glass and canopy
    pod = bevel(ngon_pts(R * 1.1, 6, 0.0), R * 0.2, 3)
    M.prism(pod, -60, 3 * ST, 1.0, 1.0, 0, 0, 0, acc + "_F", acc + "_F", cap=None)
    M.prism(pod, 3 * ST - 120, 3 * ST, 1.04, 1.04, 0, 0, 0, "Concrete", "Concrete", cap="Concrete", bottom="Concrete")
    z0 = 3 * ST
    # tiers (heights above ground, m): (top m, scale at the top, setback after)
    tiers = [(170.0, 0.88, 0.76), (300.0, 0.70, 0.58), (420.0, 0.52, 0.42), (505.0, 0.34, None)]
    s = 1.0
    yaw = 0.0
    z = z0
    for k, (top_m, s_top, s_next) in enumerate(tiers):
        zt = T.q(top_m * 100.0)
        yaw0 = yaw
        yaw1 = yaw0 + 6.0 * (zt - z) / 3800.0
        twist_stack(T, o, z, zt, s, s_top, yaw0, yaw1, floors=5, strips=strips, style=(p_ if k % 2 == 0 else q_))
        yaw = yaw1
        T.band(o, zt, zt + 2 * ST, s_top, yaw=yaw, cap=None if s_next else "Concrete")
        zt += 2 * ST
        T.light_ring(o, zt - 330, s_top, yaw=yaw)
        if s_next:
            T.garden(o, zt, s_top, s_next, yaw=yaw)
            z = zt
            s = s_next
        else:
            z = zt
            s = s_top
        T.top = (o, zt, s_top, 0.0, 0.0, yaw)
        # beacons on each setback (the three corner masts)
        if s_next:
            for pt in (o[3], o[10], o[17]):
                x, yv = rot(pt[0] * s_top, pt[1] * s_top, yaw)
                T.beacon(x, yv, zt + 80)
    # crown: a lit glass lantern, then the spire
    zc = z
    crown_o = bevel(ngon_pts(R, 3, math.pi / 2), R * 0.5, 4)
    T.pr(crown_o, zc, zc + 3000, 0.34, 0.26, 0.0, 0.0, yaw, style=acc, cap="Metal")
    T.pr(crown_o, zc + 3000, zc + 3000 + 80, 0.30, 0.30, 0.0, 0.0, yaw, slot="Metal")
    T.light_ring(crown_o, zc + 700, 0.33, yaw=yaw, h=60)
    T.light_ring(crown_o, zc + 1700, 0.30, yaw=yaw, h=60)
    T.light_ring(crown_o, zc + 2800, 0.27, yaw=yaw, h=100)
    zs = zc + 3000
    T.spire(0.0, 0.0, zs, 60000.0 - zs - T.zb, 170.0)
    info = [("supertall twist-setback", 2 * R * math.sqrt(3) / 2 * 1.0, 1.5 * R, 60000.0, p_, q_)]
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
    }
    if not sp_key:
        own["Spandrel"] = own_material(tools, mel, "M_Towx_Spandrel", (0.035, 0.032, 0.03), 0.35, 0.6)
        log("no spandrel instance in job 12's library: using M_Towx_Spandrel")
    cache = {}

    def child(name, parent, size_xy, rnd):
        """An instance of a job 12 instance that carries this actor's size: the wall maps by the actor's own axes and
        size (SizeX / SizeY / SizeZ, cm), and floors count from the plaza (SizeZ 200 puts the piece bottom under -3850)."""
        if name not in cache:
            mi = unreal.load_asset(f"{MATD}/{name}") or tools.create_asset(
                name, MATD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            mi.set_editor_property("parent", parent)
            for k, v in (("SizeX", size_xy), ("SizeY", size_xy), ("SizeZ", 200.0), ("Round", 1.0 if rnd else 0.0)):
                mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
            mel.update_material_instance(mi)
            cache[name] = mi
            log(f"  instance {name}: parent {parent.get_name()}, SizeX/Y {size_xy:.0f}, SizeZ 200, Round {int(rnd)}")
        return cache[name]

    def mat_for(nm, diam):
        if nm in own:
            return own[nm]
        if no_sky:
            return mats.get(nm) or mats.get(nm[:-2] + "_F")
        rnd = nm.endswith("_R")
        st = nm[:-2] if nm.endswith(("_F", "_R")) else nm
        if st == "Spandrel":
            st = sp_key
        if st not in flat_:
            return None
        if rnd:
            parent = unreal.load_asset(round_.get(st, flat_[st]))
            return child(f"MI_Towx_{st}_R{int(round(diam / 10.0))}", parent, diam, True)
        return child(f"MI_Towx_{st}_F", unreal.load_asset(flat_[st]), BLOCKSPAN, False)

    # 4. blocks
    made = 0
    for name in city_plan.blocks():
        zone = city_plan.ZONE.get(name)
        if zone not in ("paseo", "core", "midrise", "landmark"):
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
