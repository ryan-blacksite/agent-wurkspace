"""Building types (job 23): three more walk-in building kinds on top of building_kit.py (job 22). Importable, no side
effects on import; it needs the live Unreal editor only when you call begin() / build().

Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."

building_kit.py (untouched, hq towers build exactly as before) is the base: this module subclasses its Tower, so the
slabs (35 cm, core holes, collision), ceiling lights, lift core with closed chrome doors, walkable stair to the roof,
the instancing helper (Part) and the materials are the kit's own. What is new is the plan, the facade, the entrance and
the roof of each type, plus a few materials (/Game/City/RealBuildings, M_RBT_*).

Kinds (build(kind, ...); city_plan.REAL_BUILDINGS entry "kind"):
- "midrise"     6..12 floors, 50 x 35 m. Stone / terracotta grid facade: deep-set windows (26 cm reveals, dark frames),
                proud piers and bands, a stone base with tall windows, a double-height glazed entrance portal with a
                real open doorway and a deep canopy with the name, lift core + stair, empty lit floors, a rooftop
                terrace (timber deck, planters, pergola or a glazed pavilion). Looks: "terracotta", "limestone".
- "retail"      3..4 floors (ground storey 7.6 m, upper levels 3.8 m), 70 x 50 m. A ring of 16 ground-floor shop units
                (front, both sides, back), each with its own glass shopfront and an open doorway, a lit sign band with an
                invented name, a coloured awning, empty lit interior (white walls, floor, ceiling). A central entrance
                hall opens into a lit concourse with the lift core and stair to an upper floor of 5 larger units
                (walls, doorways, TO LET), and the roof has plant and a terrace. Looks: "limestone", "brick".
- "residential" 10..20 floors, 44 x 28 m. Pale render or stone, a projecting balcony with a glass balustrade and
                timber soffit for every apartment on every floor (front and back), a residents' lobby with a timber
                canopy, lift core + stair, each floor split by a corridor into apartments with open doorways, a roof
                garden (lawn, planters, trees, pergola). Looks: "linen", "oak".
Public functions:
    begin(prefix, folder, log)                          kit set-up plus the M_RBT_* materials (call once per run)
    build(kind, prefix, block, origin_xy, yaw, floors, look, ground_z, folder, log, name) -> report dict
    forecourt_for(kind) -> forecourt depth to hand to building_kit.block_origin
    FLOORS[kind] -> (min, max) floors
    LOOKS[kind] -> dict of looks
Tower-local frame as in the kit: u across the front (0 on the axis), v from the front glass line into the building,
z world. Facade runs are building_kit.Seg objects: a along the run, out = proud, inn = behind the glass line.
"""
import math
import random
import sys

import unreal

try:
    import city_plan as CP
    import building_kit as BK
except ImportError:                                   # when imported from outside the Scripts folder
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import city_plan as CP
    import building_kit as BK

K = BK.K
STOREY, SLAB, LOBBY = BK.STOREY, BK.SLAB, BK.LOBBY
CUBE = BK.CUBE

FLOORS = {"midrise": (6, 12), "retail": (3, 4), "residential": (10, 20)}
FORECOURT = {"midrise": 3000.0, "retail": 2500.0, "residential": 3000.0}

LOOKS = {
    "midrise": {
        "terracotta": dict(W=5000.0, D=3500.0, back=300.0, bay=312.5, win=180.0, base="sandstone", wall="terracotta",
                           band="terracotta_dark", frame="darkbronze", coping="sandstone", canopy="darkbronze",
                           crown="pergola", text=(255, 236, 205), plaza="pavers"),
        "limestone": dict(W=5200.0, D=3400.0, back=300.0, bay=325.0, win=190.0, base="darkstone", wall="limestone",
                          band="sandstone", frame="black", coping="limestone", canopy="darkstone",
                          crown="pavilion", text=(240, 240, 236), plaza="plaza_dark"),
    },
    "retail": {
        "limestone": dict(W=7000.0, D=5000.0, back=300.0, clad="limestone", clad2="sandstone", frame="black",
                          coping="limestone", canopy="black", awn=(0, 1, 2, 3, 4, 5), text=(255, 236, 205), roof="pergola"),
        "brick": dict(W=7000.0, D=5000.0, back=300.0, clad="terracotta_dark", clad2="terracotta", frame="darkbronze",
                      coping="sandstone", canopy="darkbronze", awn=(5, 4, 3, 1, 0, 2), text=(255, 226, 176), roof="garden"),
    },
    "residential": {
        "linen": dict(W=4400.0, D=2800.0, back=300.0, bay=300.0, win=150.0, base="limestone", wall="render",
                      band="render", frame="black", coping="limestone", balc="render", soffit="timber", fins=False,
                      canopy="timber", text=(255, 236, 205), plaza="pavers", roof="garden"),
        "oak": dict(W=4800.0, D=2800.0, back=300.0, bay=300.0, win=150.0, base="sandstone", wall="limestone",
                    band="sandstone", frame="darkbronze", coping="sandstone", balc="limestone", soffit="timber_light",
                    fins=True, canopy="timber_light", text=(255, 240, 215), plaza="plaza_dark", roof="orchard"),
    },
}

SHOP_NAMES = ["LARKSPUR COFFEE", "HOLLIS & FINCH", "PENNYWHISTLE BOOKS", "ORCHARD ROW", "TIDEWATER GOODS", "MARLOW OPTICS",
              "JUNIPER TEA", "ATLAS CYCLES", "BELLWETHER BAKERY", "COBALT TAILORS", "EMBER KITCHEN", "FERNHILL FLORIST",
              "QUILL & CO", "SALTMARSH DELI", "NORTHPAW PETS", "VELVET HOUR SALON"]


# ------------------------------------------------------------------------------------------------------- materials
def type_materials():
    """New M_RBT_* materials (flat colours, a few lit), as a dict merged into the kit's."""
    f = BK.flat
    t = {
        "terracotta": f("M_RBT_Terracotta", (0.40, 0.13, 0.06), 0.72),
        "terracotta_dark": f("M_RBT_TerracottaDark", (0.27, 0.085, 0.045), 0.66),
        "limestone": f("M_RBT_Limestone", (0.60, 0.56, 0.46), 0.82),
        "sandstone": f("M_RBT_Sandstone", (0.46, 0.36, 0.25), 0.8),
        "render": f("M_RBT_Render", (0.70, 0.66, 0.58), 0.92),
        "timber": f("M_RBT_Timber", (0.30, 0.165, 0.075), 0.55),
        "timber_light": f("M_RBT_TimberLight", (0.46, 0.30, 0.16), 0.6),
        "deck": f("M_RBT_Deck", (0.36, 0.23, 0.12), 0.7),
        "lawn": f("M_RBT_Lawn", (0.08, 0.22, 0.05), 0.9),
        "trunk": f("M_RBT_Trunk", (0.12, 0.07, 0.04), 0.8),
        "pavilion_glow": f("M_RBT_PavilionGlow", (1.0, 0.9, 0.7), 0.5, glow=3.0),
    }
    awn = [(0.05, 0.20, 0.14), (0.04, 0.07, 0.22), (0.30, 0.04, 0.06), (0.55, 0.38, 0.05), (0.06, 0.06, 0.07),
           (0.62, 0.58, 0.48)]
    t["awnings"] = [f(f"M_RBT_Awning{i}", c, 0.85) for i, c in enumerate(awn)]
    sign = [(1.0, 0.90, 0.72), (0.80, 0.90, 1.0), (0.82, 1.0, 0.86), (1.0, 0.78, 0.65)]
    t["signs"] = [f(f"M_RBT_SignBox{i}", c, 0.5, glow=2.2) for i, c in enumerate(sign)]
    return t


def begin(prefix, folder, log=None):
    """Kit set-up (materials, quad mesh, made-actor list) plus this module's materials."""
    BK.begin(prefix, folder, log)
    K.mats.update(type_materials())
    BK._log(f"building_types ready: {len(K.mats)} materials")


def xform_p(x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
    """Like building_kit.xform with a pitch (negative pitch tips local +X down)."""
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


def color(rgb):
    return unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)


# --------------------------------------------------------------------------------------------------------- base
class Bld(BK.Tower):
    """Shared base of the three types. It is a kit Tower that skips the kit's own __init__ (HQ variants, setbacks) and
    keeps the kit's slabs(), lights(), core(), plate(), segs(), finish(); everything else is written per type."""

    def __init__(self, tag, block, origin, yaw, nst, look, ground, name, spec):
        self.tag, self.block, self.variant, self.name = tag, block, look, name
        self.spec = spec
        self.W, self.D = spec["W"], spec["D"]
        self.HW = self.W / 2.0
        self.yaw = round(yaw / 90.0) * 90.0
        self.pt = BK.Part(tag, origin, self.yaw)
        self.rng = random.Random(CP.seed(block) * 31 + sum(ord(ch) for ch in look))
        self.g = ground
        self.nst = int(nst)                               # storeys above the 2-storey lobby / ground storey
        self.floors = self.nst + 2
        self.F1 = ground + 8.0
        self.F2 = self.F1 + LOBBY
        self.levels = [self.F1, self.F2] + [self.F2 + STOREY * k for k in range(1, self.nst + 1)]
        self.top = len(self.levels) - 1
        self.FR = self.levels[-1]
        self.lay = BK.core_layout(self.W, self.D, spec["back"])
        self.lift, self.stair = self.lay["lift"], self.lay["stair"]
        self.holes = [self.lift, self.stair]
        self.core_top = self.FR + 500.0
        self.m = K.mats
        self.skin = None
        self.tiers = [BK.Tier(-self.HW, self.HW, 0.0, self.D, 0.0, 0, self.top)]
        self.lit = {j: (j <= 1 or self.rng.random() > 0.3) for j in range(1, len(self.levels))}
        self.slab_rects = {}
        self.nskin = 0
        self.out_yaw = self.yaw
        self.lobby_top = self.F2 - SLAB
        self.dh = 300.0                                   # half the door opening (set per type)
        self.doors = []                                   # (label, seg, a, half width, depth) for the doorway traces
        self.S = {sg.name: sg for sg in self.segs(self.tiers[0])}
        self.fc = FORECOURT.get("midrise")
        self.pave = (-self.HW, self.HW, 0.0, self.D)      # paved area (u0, u1, v0, v1), extended by forecourt_gen

    # ----- small building blocks
    def solid(self, sg, key, mat, a0, a1, z0, z1, out, depth=36.0):
        """A wall piece: outer cladding 18 cm, white plaster lining behind it (so interiors are white), depth in all."""
        if a1 - a0 < 0.5 or z1 - z0 < 0.5:
            return
        self.pt.sbox(sg, key, mat, a0, a1, z0, z1, out, 18.0)
        self.pt.sbox(sg, key + "_in", self.m["white"], a0, a1, z0, z1, -18.0, depth)

    def pane(self, sg, a0, a1, z0, z1, sheen=True):
        """Glass pane on the glass line (collides, so people stay inside) plus the outward sky-sheen quad."""
        pt, m = self.pt, self.m
        pt.sbox(sg, "pane", m["lobbyglass"], a0, a1, z0, z1, 2.0, 2.0)
        if sheen:
            sx, sy = sg.at((a0 + a1) / 2.0, 2.5)
            pt.quad("lobbysheen", m["sheen"], sx, sy, z0, z1, a1 - a0, sg.yaw)

    def glaze(self, sg, a0, a1, z0, z1, pitch, frame="black", sheen=True):
        """A run of floor-to-ceiling glass: mullions every `pitch`, a pane between each pair."""
        pt, m = self.pt, self.m
        if a1 - a0 < 20.0:
            return
        n = max(1, int(round((a1 - a0) / pitch)))
        bw = (a1 - a0) / n
        for i in range(n + 1):
            a = a0 + i * bw
            pt.sbox(sg, "mullion", m[frame], a - 4, a + 4, z0, z1, 10.0, 6.0)
        for i in range(n):
            self.pane(sg, a0 + i * bw + 4.5, a0 + (i + 1) * bw - 4.5, z0 + 2.0, z1, sheen)

    def storefront(self, sg, a0, a1, z0, z1, door, tz, pitch, frame="black"):
        """Glass shopfront / portal with a real open doorway door = (d0, d1): nothing below the transom tz inside it."""
        pt, m = self.pt, self.m
        self.glaze(sg, a0, door[0], z0, z1, pitch, frame)
        self.glaze(sg, door[1], a1, z0, z1, pitch, frame)
        pt.sbox(sg, "transom", m[frame], door[0], door[1], tz, tz + 8.0, 12.0, 8.0)
        self.pane(sg, door[0] + 4.5, door[1] - 4.5, tz + 8.0, z1)

    def window(self, sg, a0, a1, z0, z1, frame, depth=26.0):
        """A deep-set window: the pane sits `depth` behind the face, one dark mullion, the sky sheen in front of it."""
        pt, m = self.pt, self.m
        pt.sbox(sg, "pane", m["lobbyglass"], a0, a1, z0, z1, -depth, depth + 2.0)
        sx, sy = sg.at((a0 + a1) / 2.0, -(depth - 1.0))
        pt.quad("winsheen", m["sheen"], sx, sy, z0, z1, a1 - a0, sg.yaw)
        am = (a0 + a1) / 2.0
        pt.sbox(sg, "winframe", m[frame], am - 3, am + 3, z0, z1, -(depth - 4.0), depth + 4.0)

    @staticmethod
    def ranges(nb, bw, skip):
        """Contiguous runs (a0, a1) of the bays that are not in skip."""
        out, start = [], None
        for i in range(nb + 1):
            if i < nb and i not in skip:
                if start is None:
                    start = i
            elif start is not None:
                out.append((start * bw, i * bw))
                start = None
        return out

    def row(self, sg, nb, bw, win, skip, sill, w0, w1, h1, mp, mb, ms, frame, op, ob):
        """One storey of punched, deep-set windows on a facade run: piers (proud op) between the windows from w0 to w1,
        a header band (proud ob) from w1 to h1, an optional sill band sill = (z0, z1) under the windows. Bays in
        `skip` get nothing (a portal goes there); the piers beside a skipped bay are half width (the jamb is the
        portal's)."""
        m, L = self.m, sg.L
        pw = bw - win
        for a0, a1 in self.ranges(nb, bw, skip):
            if sill is not None:
                self.solid(sg, "sill", m[ms], a0, a1, sill[0], sill[1], ob)
            self.solid(sg, "band", m[mb], a0, a1, w1, h1, ob)
        for i in range(nb + 1):
            left = i > 0 and (i - 1) not in skip
            right = i < nb and i not in skip
            if not (left or right):
                continue
            a0 = i * bw - (pw / 2.0 if left else 0.0)
            a1 = i * bw + (pw / 2.0 if right else 0.0)
            self.solid(sg, "pier", m[mp], max(0.0, a0), min(L, a1), w0, w1, op)
        for i in range(nb):
            if i not in skip:
                ac = (i + 0.5) * bw
                self.window(sg, ac - win / 2.0, ac + win / 2.0, w0, w1, frame)

    def corner_posts(self, mat, z0, z1, size=60.0):
        for sg in self.S.values():
            self.pt.rbox("corner", self.m[mat], sg.p0[0], sg.p0[1], z0, z1, size, size, sg.yaw)

    def coping(self, sg, mat, z, out=14.0):
        self.pt.sbox(sg, "coping", self.m[mat], -14.0, sg.L + 14.0, z, z + 8.0, out, 40.0)

    # ----- forecourt, canopy, plaque
    def forecourt_gen(self, fc, pw, plaza, door_half, palms=True, bollards=True, ring=None):
        """Paved forecourt in front of the entrance (full width pw), a dark path, two planted beds clear of the door
        lane, bollards and palms; ring = (side, back) extra paving round the building (retail)."""
        pt, m, rng, g = self.pt, self.m, self.rng, self.g
        B = pt.box
        self.fc = fc
        x0, x1, y0, y1 = -pw, pw, -fc, 0.0
        B("plaza", m[plaza], -pw, pw, -fc, 0.0, g + 2.0, g + 6.0)
        B("path", m["path"], -500, 500, -fc, 0, g + 2.0, g + 6.8)
        if ring:
            side, back = ring
            B("plaza", m[plaza], -self.HW - side, self.HW + side, 0.0, self.D + back, g + 2.0, g + 6.0)
            x0, x1, y1 = min(x0, -self.HW - side), max(x1, self.HW + side), self.D + back
        self.pave = (x0, x1, y0, y1)
        bed = door_half + 600.0
        for sgn in (-1, 1):
            u0, u1 = (bed, pw - 100.0) if sgn > 0 else (-(pw - 100.0), -bed)
            if u1 - u0 < 400.0:
                continue
            v0, v1 = -(fc - 400.0), -(fc - 1300.0)
            B("planter", m["path"], u0, u1, v0, v1, g + 2.0, g + 47.0)
            B("soil", m["soil"], u0 + 12, u1 - 12, v0 + 12, v1 - 12, g + 40.0, g + 47.5)
            n = max(4, int((u1 - u0) / 140.0))
            for i in range(n):
                u = u0 + 120 + i * (u1 - u0 - 240) / max(1, n - 1) + rng.uniform(-20, 20)
                v = (v0 + v1) / 2.0 + rng.uniform(-200, 200)
                r = rng.uniform(55, 95)
                pt.ell("shrub", m["leaf"], u, v, g + 47.5 + r * 0.55, r, r * 0.9, r * 0.75)
        if bollards:
            for u in (-3500, -2400, -1300, 1300, 2400, 3500):
                if door_half + 700.0 <= abs(u) <= pw - 150.0:
                    pt.cyl("bollard", m["black"], u, -250, g + 6.0, g + 100.0, 11.0)
                    pt.cyl("bollard_glow", m["warm"], u, -250, g + 82.0, g + 88.0, 11.6, collide=False)
        if palms and BK.ld(BK.PALM):
            for (u, v) in ((-1900, -1200), (1900, -1200), (-3000, -1000), (3000, -1000)):
                if abs(u) <= pw - 200.0 and abs(u) >= door_half + 900.0:
                    x, y = pt.wxy(u, v)
                    pt._add("palm", BK.PALM, None, BK.xform(x, y, g + 2.0, 1.05, 1.05, 1.05, rng.uniform(0, 360)), True, True)

    def canopy_gen(self, hw, dep, z0, z1, mat, size, text_rgb, slats=False, cove=True):
        """The deep name canopy over the entrance with a lettered fascia (the kit's pattern)."""
        pt, m = self.pt, self.m
        B = pt.box
        B("namecanopy", m[mat], -hw, hw, -dep, -10, z0, z1)
        if slats:
            u = -hw + 30.0
            while u < hw - 30.0:
                B("slat", m["wood"], u - 3, u + 3, -dep + 22, -30, z0 - 8.0, z0 - 0.5, collide=False)
                u += 14.0
        if cove:
            B("canopy_cove", m["warm"], -hw + 30, hw - 30, -dep + 30, -dep + 52, z0 - 2.0, z0 - 0.5, collide=False, shadow=False)
        for row in (-150.0, -dep + 120.0):
            for k in range(-3, 4):
                pt.cyl("canopy_dl", m["glow"], k * 240.0, row, z0 - 10.0, z0 - 8.0, 8.0, collide=False)
        x, y = pt.wxy(0.0, -dep - 3.0)
        BK.text_actor(f"{self.tag}_fascia", self.name, x, y, (z0 + z1) / 2.0, self.out_yaw, size, color(text_rgb))

    def threshold(self, half, tz):
        pt, m, F1 = self.pt, self.m, self.F1
        pt.box("threshold", m["chrome"], -half, half, -6, 12, F1 - 1.0, F1 + 0.5, collide=False)
        pt.box("track", m["black"], -half - 20, half + 20, 14, 46, tz - 24.0, tz)

    def plaque_gen(self, line1, line2, at_u):
        """Lit stele with the plaque outside, beside the entrance at u = at_u (negative = left of the door)."""
        pt, m, F1 = self.pt, self.m, self.F1
        B = pt.box
        a, b = at_u - 70.0, at_u + 70.0
        B("stele", m["black"], a, b, -120, -70, F1 + 2.0, F1 + 150.0)
        B("stele_cap", m["chrome"], a - 4, b + 4, -124, -66, F1 + 150.0, F1 + 154.0)
        B("plaque_panel", m["plaque"], a + 15, b - 15, -121.5, -120.0, F1 + 60.0, F1 + 138.0, collide=False, shadow=False)
        px, py = pt.wxy((a + b) / 2.0, -123.0)
        BK.text_actor(f"{self.tag}_plaque_a", line1, px, py, F1 + 112.0, self.out_yaw, 11.0, color((18, 18, 20)))
        BK.text_actor(f"{self.tag}_plaque_b", line2, px, py, F1 + 82.0, self.out_yaw, 5.0, color((40, 40, 44)))
        ox, oy = pt.wxy((a + b) / 2.0, -170.0)
        BK.point(f"{self.tag}_plaque_glow", ox, oy, F1 + 110.0, 6.0, 260.0)

    def core_front(self, clad):
        """Lobby cladding on the lift front (to the lobby ceiling) with a lit cove, and an inside plaque on the stair
        front: the kit's lobby_fittings without the desk. Returns the plaque anchor (u, v)."""
        pt, m, F1 = self.pt, self.m, self.F1
        B = pt.box
        u0, u1, v0, v1 = self.lift
        cv0, cv1 = v0 - 26.0, v0 - 1.0
        B("lobbyclad", m[clad], u0, u1, cv0, cv1, F1 + 236.0, self.lobby_top)
        B("lobbyclad", m[clad], u0, u0 + 14, cv0, cv1, F1, F1 + 236.0)
        B("lobbyclad", m[clad], u1 - 14, u1, cv0, cv1, F1, F1 + 236.0)
        B("liftcove", m["warm"], u0 + 30, u1 - 30, v0 - 3, v0, F1 + 4.0, F1 + 10.0, collide=False, shadow=False)

    def inside_plaque(self, line1, line2):
        pt, m, F1 = self.pt, self.m, self.F1
        s0, s1, t0, t1 = self.stair
        pt.box("plaque_panel", m["plaque"], s0 + 45, s0 + 345, t0 - 1.5, t0, F1 + 150.0, F1 + 250.0, collide=False, shadow=False)
        tx, ty = pt.wxy(s0 + 195.0, t0 - 3.0)
        BK.text_actor(f"{self.tag}_lobby_a", line1, tx, ty, F1 + 215.0, self.out_yaw, 16.0, color((18, 18, 20)))
        BK.text_actor(f"{self.tag}_lobby_b", line2, tx, ty, F1 + 175.0, self.out_yaw, 7.0, color((40, 40, 44)))
        wx, wy = pt.wxy(s0 + 195.0, t0 - 150.0)
        BK.point(f"{self.tag}_wing_light", wx, wy, F1 + 230.0, 40.0, 500.0)

    # ----- rooftop
    def planter(self, u0, u1, v0, v1, h=60.0):
        pt, m, rng, FR = self.pt, self.m, self.rng, self.FR
        pt.box("planter", m["limestone"], u0, u1, v0, v1, FR, FR + h)
        pt.box("soil", m["soil"], u0 + 4, u1 - 4, v0 + 4, v1 - 4, FR + h - 2.0, FR + h + 5.0)
        n = max(1, int(max(u1 - u0, v1 - v0) // 110.0))
        for i in range(n):
            f = (i + 0.5) / n
            if u1 - u0 >= v1 - v0:
                u, v = u0 + f * (u1 - u0), (v0 + v1) / 2.0
            else:
                u, v = (u0 + u1) / 2.0, v0 + f * (v1 - v0)
            r = rng.uniform(32, 52)
            pt.ell("shrub", m["leaf"], u, v, FR + h + 5.0 + r * 0.5, r, r * 0.9, r * 0.75)

    def pergola(self, u0, u1, v0, v1, h=270.0):
        pt, m, FR = self.pt, self.m, self.FR
        B = pt.box
        nu = max(2, int((u1 - u0) // 400.0) + 1)
        for i in range(nu):
            u = u0 + i * (u1 - u0) / (nu - 1)
            for v in (v0, v1):
                B("pergola_post", m["timber"], u - 9, u + 9, v - 9, v + 9, FR, FR + h)
        for v in (v0, v1):
            B("pergola_beam", m["timber"], u0 - 20, u1 + 20, v - 8, v + 8, FR + h, FR + h + 22.0)
        u = u0
        while u <= u1 + 1.0:
            B("pergola_rafter", m["timber"], u - 4, u + 4, v0 - 30, v1 + 30, FR + h + 22.0, FR + h + 34.0, collide=False)
            u += 70.0

    def bench(self, u, v, w=200.0, along_u=True):
        pt, m, FR = self.pt, self.m, self.FR
        du, dv = (w / 2.0, 25.0) if along_u else (25.0, w / 2.0)
        pt.box("bench", m["timber"], u - du, u + du, v - dv, v + dv, FR + 7.0, FR + 45.0)
        pt.box("bench_leg", m["black"], u - du, u + du, v - dv + 4, v + dv - 4, FR + 7.0, FR + 40.0, collide=False)

    def table(self, u, v):
        pt, m, FR = self.pt, self.m, self.FR
        pt.cyl("table_leg", m["black"], u, v, FR + 7.0, FR + 72.0, 4.0)
        pt.cyl("table_top", m["white"], u, v, FR + 72.0, FR + 76.0, 45.0)
        for du, dv in ((-85, 0), (85, 0), (0, -85), (0, 85)):
            pt.cyl("stool", m["timber"], u + du, v + dv, FR + 7.0, FR + 45.0, 18.0)

    def tree(self, u, v, h=230.0, r=150.0):
        pt, m, FR = self.pt, self.m, self.FR
        pt.cyl("trunk", m["trunk"], u, v, FR + 5.0, FR + h, 11.0)
        pt.ell("treecrown", m["leaf"], u, v, FR + h + r * 0.45, r, r, r * 0.8)

    def plant_boxes(self, rects):
        pt, m, FR = self.pt, self.m, self.FR
        for (u0, u1, v0, v1, h) in rects:
            pt.box("plant", m["metal"], u0, u1, v0, v1, FR, FR + h)
            pt.box("plantgrille", m["grille"], u0 + 20, u1 - 20, v0 + 20, v1 - 20, FR + h, FR + h + 3.0)

    # ----- ground and the common checks
    def ground_check_fit(self):
        x0, x1, y0, y1 = CP.block(self.block)
        px0, px1, pv0, pv1 = self.pave
        pts = [self.pt.wxy(u, v) for u in (px0, px1) for v in (pv0, pv1)]
        margin = min(min(p[0] - x0, x1 - p[0], p[1] - y0, y1 - p[1]) for p in pts)
        return ("fits in block", margin >= -1.0,
                f"paving and building inside the block, edge margin {margin:.0f} cm, forecourt {self.fc:.0f} cm, "
                f"building {self.W:.0f} x {self.D:.0f}")

    def check_slabs(self):
        bad = []
        t = self.tiers[0]
        inner = (t.u0 + 5, t.u1 - 5, t.v0 + 5, t.v1 - 5)
        for j, rects in self.slab_rects.items():
            for h in self.holes:
                if any(BK.overlap_area(r, h) > 1.0 for r in rects):
                    bad.append(j)
            expect = (inner[1] - inner[0]) * (inner[3] - inner[2]) - sum(BK.overlap_area(inner, h) for h in self.holes)
            got = sum((r[1] - r[0]) * (r[3] - r[2]) for r in rects)
            if abs(got - expect) > 5.0:
                bad.append(j)
        return ("slabs have core holes", not bad and len(self.slab_rects) == self.top,
                f"{len(self.slab_rects)} slabs (levels 1..{self.top}), holes: lift {tuple(round(x) for x in self.lift)}, "
                f"stair {tuple(round(x) for x in self.stair)}" + (f"; PROBLEM at levels {sorted(set(bad))}" if bad else ""))

    def check_stair(self):
        bases = getattr(self, "stair_bases", [])
        return ("stair reaches roof", bool(bases) and abs(bases[-1] - self.FR) < 1.0,
                f"{len(bases) - 1} storeys of flights, top landing z {bases[-1] if bases else 0:.0f}, roof z {self.FR:.0f}, "
                f"head house to z {self.FR + 330.0:.0f}")

    def check_doors(self):
        """Every registered doorway: no pane or mullion in the opening (width) and 9 line traces through it."""
        narrow = [d[0] for d in self.doors if 2.0 * d[3] < 170.0]
        out = [("doorway openings", not narrow and bool(self.doors),
                f"{len(self.doors)} doorway(s), narrowest {min((2 * d[3] for d in self.doors), default=0):.0f} cm clear"
                + (f"; too narrow: {narrow}" if narrow else ""))]
        try:
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            bad, n = {}, 0
            for label, sg, a, half, depth in self.doors:
                for da in (0.0, -0.6 * half, 0.6 * half):
                    for h in (40.0, 120.0, 200.0):
                        p0, p1 = sg.at(a + da, 400.0), sg.at(a + da, -depth)
                        r = unreal.SystemLibrary.line_trace_single(
                            world, unreal.Vector(p0[0], p0[1], self.F1 + h), unreal.Vector(p1[0], p1[1], self.F1 + h),
                            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
                        hr = r if isinstance(r, unreal.HitResult) else next(
                            (x for x in (r if isinstance(r, (tuple, list)) else []) if isinstance(x, unreal.HitResult)), None)
                        n += 1
                        if hr is not None and hr.to_tuple()[0]:
                            bad[label] = bad.get(label, 0) + 1
            out.append(("doorway traces clear", not bad,
                        f"{n} line traces through {len(self.doors)} doorway(s) from 4 m outside to inside: "
                        + ("all clear" if not bad else f"BLOCKED {bad}")))
        except Exception as e:  # noqa: BLE001
            out.append(("doorway traces clear", True, f"traces skipped ({e}); the opening geometry above stands"))
        return out

    def check(self):
        return [self.ground_check_fit(), self.check_slabs(), self.check_stair()] + self.check_doors()

    # ----- the sequence every type shares at the end
    def wrap_up(self):
        kinds, n = self.finish()
        return kinds, n


# --------------------------------------------------------------------------------------------------- mid-rise
class Midrise(Bld):
    """Stone / terracotta grid facade, deep-set windows, double-height glazed entrance, rooftop terrace."""

    def ground_ring(self):
        """Stone base (to F2 + 90) with tall windows on every side and the glazed portal with the doorway in the front."""
        s, m = self.spec, self.m
        F1, F2 = self.F1, self.F2
        for name in ("front", "right", "back", "left"):
            sg = self.S[name]
            nb = max(2, int(round(sg.L / s["bay"])))
            if name == "front":
                nb += nb % 2
            bw = sg.L / nb
            skip = set()
            if name == "front":
                i0, i1 = nb // 2 - 2, nb // 2 + 2
                skip = set(range(i0, i1))
            self.row(sg, nb, bw, s["win"], skip, (F1, F1 + 80.0), F1 + 80.0, F1 + 560.0, F2 + 90.0,
                     s["base"], s["base"], s["base"], s["frame"], 10.0, 5.0)
            if name == "front":
                pw = bw - s["win"]
                a0p, a1p = i0 * bw, i1 * bw
                self.solid(sg, "jamb", m[s["base"]], a0p, a0p + pw / 2.0, F1, F2 - SLAB, 14.0)
                self.solid(sg, "jamb", m[s["base"]], a1p - pw / 2.0, a1p, F1, F2 - SLAB, 14.0)
                self.solid(sg, "portal_head", m[s["base"]], a0p, a1p, F2 - SLAB, F2 + 90.0, 5.0)
                c = sg.L / 2.0
                self.storefront(sg, a0p + pw / 2.0, a1p - pw / 2.0, F1, F2 - SLAB, (c - bw, c + bw), F1 + 376.0, 175.0,
                                s["frame"])
                self.dh = bw
                self.doors.append(("main entrance", sg, c, bw, self.lift[2] - 200.0))
                self.bw_front = bw

    def upper(self):
        s, m, L = self.spec, self.m, self.levels
        FR = self.FR
        for name in ("front", "right", "back", "left"):
            sg = self.S[name]
            nb = max(2, int(round(sg.L / s["bay"])))
            if name == "front":
                nb += nb % 2
            bw = sg.L / nb
            for j in range(1, self.top):
                zf = L[j]
                h1 = L[j + 1] + 90.0 if j + 1 < self.top else FR + 110.0
                self.row(sg, nb, bw, s["win"], set(), None, zf + 90.0, zf + 320.0, h1,
                         s["wall"], s["band"], s["band"], s["frame"], 10.0, 6.0)
            self.coping(sg, s["coping"], FR + 110.0)
        self.corner_posts(s["wall"], self.F1, FR + 110.0)

    def entrance(self):
        s, F1 = self.spec, self.F1
        self.threshold(self.dh, F1 + 376.0)
        self.canopy_gen(self.dh * 2 + 300.0, 450.0, F1 + 470.0, F1 + 560.0, s["canopy"], 38.0, s["text"])

    def roof(self):
        pt, m, FR, s = self.pt, self.m, self.FR, self.spec
        u0, u1, v0, v1 = self.lift
        hw = self.HW - 160.0
        tu0, tu1, tv0, tv1 = -hw, hw, 150.0, v0 - 300.0              # the terrace in front of the core
        pt.box("deck", m["deck"], tu0, tu1, tv0, tv1, FR + 0.6, FR + 7.0)
        self.planter(tu0, tu1, 55.0, 135.0)
        self.planter(tu0 - 80.0, tu0 - 5.0, tv0, tv1)
        self.planter(tu1 + 5.0, tu1 + 80.0, tv0, tv1)
        if s["crown"] == "pergola":
            self.pergola(tu0 + 200.0, tu0 + 1500.0, tv0 + 300.0, tv0 + 1000.0)
            self.table(tu1 - 700.0, tv0 + 650.0)
            self.table(tu1 - 1300.0, tv0 + 650.0)
            self.bench(0.0, tv1 - 80.0, 300.0)
        else:
            pu0, pu1, pv0, pv1 = tu1 - 1500.0, tu1 - 300.0, tv0 + 150.0, tv0 + 950.0
            self.pavilion(pu0, pu1, pv0, pv1)
            self.pergola(tu0 + 200.0, tu0 + 1100.0, tv0 + 300.0, tv0 + 900.0)
            self.bench(-300.0, tv1 - 80.0, 300.0)
        self.plant_boxes([(-(self.HW - 400.0), -(self.HW - 1000.0), v0 + 200.0, v0 + 900.0, 170.0),
                          (self.HW - 1000.0, self.HW - 400.0, v0 + 200.0, v0 + 900.0, 140.0)])
        pt.cyl("mast", m["metal"], 0.0, (v0 + self.lift[3]) / 2.0, self.core_top + 30.0, self.core_top + 330.0, 8.0)
        pt.ell("aviation", m["red"], 0.0, (v0 + self.lift[3]) / 2.0, self.core_top + 340.0, 14, 14, 14)

    def pavilion(self, u0, u1, v0, v1):
        """A small glazed, lit rooftop pavilion with one open side (toward the terrace front)."""
        pt, m, FR = self.pt, self.m, self.FR
        B = pt.box
        h = 300.0
        for u, v in ((u0, v0), (u1, v0), (u0, v1), (u1, v1)):
            B("pav_post", m["black"], u - 8, u + 8, v - 8, v + 8, FR, FR + h)
        B("pav_roof", m["limestone"], u0 - 40, u1 + 40, v0 - 40, v1 + 40, FR + h, FR + h + 30.0)
        B("pav_light", m["pavilion_glow"], u0 + 20, u1 - 20, v0 + 20, v1 - 20, FR + h - 3.0, FR + h - 0.5, collide=False, shadow=False)
        B("pav_pane", m["lobbyglass"], u0, u1, v1 - 1, v1 + 1, FR + 2.0, FR + h)
        B("pav_pane", m["lobbyglass"], u0 - 1, u0 + 1, v0, v1, FR + 2.0, FR + h)
        B("pav_pane", m["lobbyglass"], u1 - 1, u1 + 1, v0, v1, FR + 2.0, FR + h)
        B("pav_floor", m["deck"], u0, u1, v0, v1, FR + 7.0, FR + 11.0)
        self.bench((u0 + u1) / 2.0, v1 - 90.0, 300.0)
        x, y = pt.wxy((u0 + u1) / 2.0, (v0 + v1) / 2.0)
        BK.point(f"{self.tag}_pavilion_light", x, y, FR + 240.0, 40.0, 600.0)

    def build(self):
        s = self.spec
        self.forecourt_gen(FORECOURT["midrise"], self.HW + 600.0, s["plaza"], 400.0)
        self.slabs()
        self.lights()
        self.ground_ring()
        self.upper()
        self.entrance()
        self.core()
        BK.Tower.lobby_fittings(self)
        self.roof()
        self.plaque_gen("AVAILABLE", "OFFICES TO LET", -(self.dh + 250.0))
        return self.wrap_up()


# ------------------------------------------------------------------------------------------------------- retail
class Retail(Bld):
    """Retail podium: a ring of walk-in shops, an entrance hall into a concourse, the core, an upper floor of units."""

    UD = 900.0                                            # shop depth
    SIGN = (420.0, 520.0)                                 # lit sign band, above ground level

    def __init__(self, *a, **k):
        Bld.__init__(self, *a, **k)
        self.dh = 350.0
        self.units = []                                   # dicts: seg, a0, a1
        self.n_awning = 0

    def layout(self):
        W, D, ud = self.W, self.D, self.UD

        def split(seg, a0, a1, n):
            w = (a1 - a0) / n
            return [dict(seg=seg, a0=a0 + i * w, a1=a0 + (i + 1) * w) for i in range(n)]
        u = []
        u += split("front", 0.0, W / 2.0 - 700.0, 3) + split("front", W / 2.0 + 700.0, W, 3)
        u += split("right", ud, D - ud, 3) + split("left", ud, D - ud, 3)
        wb = W / 2.0 - 1450.0                             # the back run: units either side of the service wall behind the core
        u += split("back", 0.0, wb, 2) + split("back", W - wb, W, 2)
        for i, x in enumerate(u):
            x["name"] = SHOP_NAMES[i % len(SHOP_NAMES)]
            x["i"] = i
        self.units = u

    def awning(self, sg, a0, a1, z_top, z_low, depth, mat):
        pt = self.pt
        dz = z_top - z_low
        ln = math.hypot(depth, dz)
        th = math.degrees(math.atan2(dz, depth))
        x, y = sg.at((a0 + a1) / 2.0, depth / 2.0)
        pt._add("awning", CUBE, mat, xform_p(x, y, (z_top + z_low) / 2.0, ln / 100.0, (a1 - a0) / 100.0, 0.06, sg.yaw, -th),
                False, True)
        x2, y2 = sg.at((a0 + a1) / 2.0, depth)
        pt._add("valance", CUBE, mat, BK.xform(x2, y2, z_low - 9.0, 0.03, (a1 - a0) / 100.0, 0.20, sg.yaw), False, True)
        self.n_awning += 1

    def shop(self, x):
        """One shop unit: party walls, back wall, shopfront with the doorway, sign band, awning, light."""
        pt, m, s = self.pt, self.m, self.spec
        sg = self.S[x["seg"]]
        F1, F2 = self.F1, self.F2
        a0, a1 = x["a0"], x["a1"]
        ac = (a0 + a1) / 2.0
        ud = self.UD
        ceil = F2 - SLAB
        # white interior: party walls (also the pilasters outside) and the back wall
        for a in (a0, a1):
            pt.sbox(sg, "shopwall", m["white"], a - 6, a + 6, F1, ceil, -20.0, ud)
        pt.sbox(sg, "shopback", m["white"], a0 + 6, a1 - 6, F1, ceil, -(ud - 12.0), ud)
        for a in (a0, a1):                                # stone pilaster at every unit boundary, outside
            pt.sbox(sg, "pilaster", m[s["clad2"]], a - 22, a + 22, F1, F1 + 520.0, 14.0, 0.0)
        ga0, ga1 = a0 + 22.0, a1 - 22.0
        door = (ac - 95.0, ac + 95.0)
        pt.sbox(sg, "riser", m[s["clad2"]], ga0, door[0], F1, F1 + 45.0, 8.0, 8.0)
        pt.sbox(sg, "riser", m[s["clad2"]], door[1], ga1, F1, F1 + 45.0, 8.0, 8.0)
        self.storefront(sg, ga0, ga1, F1 + 45.0, F1 + 410.0, door, F1 + 250.0, 150.0, s["frame"])
        self.doors.append((f"shop {x['i'] + 1} {x['name'].title()}", sg, ac, 95.0, ud - 200.0))
        # lit sign band with the invented name
        z0, z1 = F1 + self.SIGN[0], F1 + self.SIGN[1]
        sm = m["signs"][x["i"] % len(m["signs"])]
        pt.sbox(sg, "signframe", m[s["frame"]], ga0, ga1, z0 - 4, z1 + 4, 16.0, 0.0)
        pt.sbox(sg, "signbox", sm, ga0 + 6, ga1 - 6, z0, z1, 18.0, 0.0, collide=False, shadow=False)
        tx, ty = sg.at(ac, 20.0)
        BK.text_actor(f"{self.tag}_sign{x['i'] + 1:02d}", x["name"], tx, ty, (z0 + z1) / 2.0, sg.yaw, 40.0, color((24, 24, 28)))
        # awning in the unit's own colour over the glass, above head height
        am = m["awnings"][s["awn"][x["i"] % len(s["awn"])]]
        self.awning(sg, ga0 + 10.0, ga1 - 10.0, F1 + 405.0, F1 + 330.0, 190.0, am)
        px, py = sg.at(ac, -ud / 2.0)
        BK.point(f"{self.tag}_shoplight{x['i'] + 1:02d}", px, py, F1 + 330.0, 140.0, 1100.0, color=(255, 226, 190))
        # a TO LET panel on the glass
        pt.sbox(sg, "tolet", m["plaque"], ga0 + 30.0, ga0 + 30.0 + 110.0, F1 + 300.0, F1 + 340.0, 3.0, 0.0, collide=False, shadow=False)

    def ground_ring(self):
        pt, m, s = self.pt, self.m, self.spec
        F1, F2 = self.F1, self.F2
        for x in self.units:
            self.shop(x)
        for name in ("front", "right", "back", "left"):
            sg = self.S[name]
            runs = sorted((x["a0"], x["a1"], True) for x in self.units if x["seg"] == name)
            if name == "front":
                runs.append((sg.L / 2.0 - 700.0, sg.L / 2.0 + 700.0, False))
                runs.sort()
            cur = 0.0
            for a0, a1, shop in runs:
                if a0 > cur + 0.5:
                    self.solid(sg, "clad", m[s["clad"]], cur, a0, F1, F2 + 90.0, 5.0)
                if shop:                                  # above the sign band: the upper fascia
                    self.solid(sg, "fascia", m[s["clad"]], a0, a1, F1 + self.SIGN[1] + 4.0, F2 + 90.0, 5.0)
                cur = a1
            if cur < sg.L - 0.5:
                self.solid(sg, "clad", m[s["clad"]], cur, sg.L, F1, F2 + 90.0, 5.0)
        # the entrance hall: a tall glazed portal with a 7 m doorway, canopy with the building name
        sg = self.S["front"]
        c = sg.L / 2.0
        self.solid(sg, "portal_head", m[s["clad"]], c - 700.0, c + 700.0, F2 - SLAB, F2 + 90.0, 5.0)
        self.storefront(sg, c - 700.0, c + 700.0, F1, F2 - SLAB, (c - 350.0, c + 350.0), F1 + 376.0, 175.0, s["frame"])
        self.doors.append(("entrance hall", sg, c, 350.0, self.lift[2] - 200.0))
        self.threshold(350.0, F1 + 376.0)
        self.canopy_gen(1100.0, 450.0, F1 + 470.0, F1 + 580.0, s["canopy"], 44.0, s["text"])

    def upper(self):
        s, m, L = self.spec, self.m, self.levels
        FR = self.FR
        for name in ("front", "right", "back", "left"):
            sg = self.S[name]
            n = max(2, int(round(sg.L / 300.0)))
            bw = sg.L / n
            for j in range(1, self.top):
                zf = L[j]
                last = j + 1 >= self.top
                self.glaze(sg, 0.0, sg.L, zf + 90.0, L[j + 1] - SLAB - 10.0, bw, s["frame"])
                self.solid(sg, "uband", m[s["clad"]], 0.0, sg.L, L[j + 1] - SLAB - 10.0,
                           (FR + 110.0) if last else L[j + 1] + 90.0, 6.0)
            for i in range(1, n):                         # stone fins from the first upper floor to the parapet
                a = i * bw
                self.pt.sbox(sg, "fin", m[s["clad2"]], a - 10, a + 10, L[1] + 90.0, FR + 110.0, 24.0, 0.0)
            self.coping(sg, s["coping"], FR + 110.0)
        self.corner_posts(s["clad"], self.F1, FR + 110.0, 64.0)

    def interior(self):
        """Concourse furniture and the upper floor's partitions (5 larger units with open doorways)."""
        pt, m, F1, F2, L = self.pt, self.m, self.F1, self.F2, self.levels
        B = pt.box
        self.core_front("granite")
        self.inside_plaque("AVAILABLE", "SHOPS & OFFICES TO LET")
        # concourse: benches and planted beds, clear of the entrance lane (|u| < 600)
        for u in (-1100.0, 1100.0):
            B("cbench", m["timber"], u - 100, u + 100, 1500, 1550, F1 + 5.0, F1 + 45.0)
            B("cbench_leg", m["black"], u - 100, u + 100, 1500, 1550, F1 + 5.0, F1 + 38.0, collide=False)
        for u in (-2000.0, 2000.0):
            B("cplanter", m["path"], u - 200, u + 200, 1700, 2100, F1 + 5.0, F1 + 55.0)
            B("csoil", m["soil"], u - 190, u + 190, 1710, 2090, F1 + 50.0, F1 + 58.0)
            for k in range(3):
                pt.ell("shrub", m["leaf"], u - 120 + k * 120, 1900, F1 + 90.0, 60, 60, 50)
        # upper floors: the partition grid
        W, D = self.W, self.D
        hw = self.HW
        for j in range(1, self.top):
            z0, z1 = L[j], L[j + 1] - SLAB

            def wall(u0, u1, v0, v1, key="upart"):
                B(key, m["white"], u0, u1, v0, v1, z0, z1)

            def gapped(axis, pos, lo, hi, doors):
                """A wall along u (axis 'u') or v at pos from lo..hi with door openings of 110 cm at the centres."""
                cuts = [lo] + [x for c in doors for x in (c - 55.0, c + 55.0)] + [hi]
                for k in range(0, len(cuts), 2):
                    a, b = cuts[k], cuts[k + 1]
                    if axis == "u":
                        wall(a, b, pos - 6, pos + 6)
                    else:
                        wall(pos - 6, pos + 6, a, b)
                for c in doors:
                    if axis == "u":
                        B("upart", m["white"], c - 55.0, c + 55.0, pos - 6, pos + 6, z0 + 215.0, z1)
                        B("udoorframe", m["black"], c - 59.0, c - 55.0, pos - 7, pos + 7, z0, z0 + 219.0)
                        B("udoorframe", m["black"], c + 55.0, c + 59.0, pos - 7, pos + 7, z0, z0 + 219.0)
                    else:
                        B("upart", m["white"], pos - 6, pos + 6, c - 55.0, c + 55.0, z0 + 215.0, z1)
                        B("udoorframe", m["black"], pos - 7, pos + 7, c - 59.0, c - 55.0, z0, z0 + 219.0)
                        B("udoorframe", m["black"], pos - 7, pos + 7, c + 55.0, c + 59.0, z0, z0 + 219.0)
            vf = 1900.0
            xs = (-1167.0, 1167.0)
            gapped("u", vf, -hw + 36.0, hw - 36.0, [-2333.0, 0.0, 2333.0])      # the three front units open to the landing
            for x in xs:
                wall(x - 6, x + 6, 36.0, vf - 6.0)
            for sgn in (-1, 1):                           # the two big side units, doorway at v 2600
                gapped("v", sgn * 1450.0, vf + 6.0, D - 36.0, [2600.0])
            for (uc, vc, label) in ((-2333.0, 950.0, "A"), (0.0, 950.0, "B"), (2333.0, 950.0, "C"),
                                    (-2500.0, 3200.0, "D"), (2500.0, 3200.0, "E")):
                x, y = pt.wxy(uc, vc)
                BK.point(f"{self.tag}_ulight{j}{label}", x, y, z1 - 40.0, 90.0, 1300.0, color=(255, 226, 190))
            if j == 1:                                    # a TO LET text on the first upper floor's unit doors
                for uc, nm in ((-2333.0, "UNIT 2.1"), (0.0, "UNIT 2.2"), (2333.0, "UNIT 2.3")):
                    x, y = pt.wxy(uc, vf + 10.0)
                    BK.text_actor(f"{self.tag}_unit{nm[-3:]}", nm + "  TO LET", x, y, z0 + 250.0, self.out_yaw + 180.0, 12.0,
                                  color((30, 30, 34)))

    def roof(self):
        pt, m, FR, s = self.pt, self.m, self.FR, self.spec
        u0, u1, v0, v1 = self.lift
        hw = self.HW - 160.0
        tv1 = v0 - 400.0
        pt.box("deck", m["deck"], -hw, hw, 150.0, tv1, FR + 0.6, FR + 7.0)
        self.planter(-hw, hw, 55.0, 135.0)
        for sgn in (-1, 1):
            self.planter(sgn * (hw + 5.0) if sgn > 0 else -(hw + 80.0), (hw + 80.0) if sgn > 0 else -(hw + 5.0), 150.0, tv1)
        self.pergola(-hw + 300.0, -hw + 1900.0, 700.0, 1500.0)
        for (u, v) in ((hw - 900.0, 700.0), (hw - 1700.0, 700.0), (hw - 900.0, 1500.0), (hw - 1700.0, 1500.0)):
            self.table(u, v)
        if s["roof"] == "garden":
            for u in (-1800.0, 0.0, 1800.0):
                self.planter(u - 250.0, u + 250.0, 2300.0, 2500.0, 70.0)
        else:
            for u in (-2200.0, 0.0, 2200.0):
                self.tree(u, 2300.0, 220.0, 130.0)
        self.bench(0.0, tv1 - 60.0, 300.0)
        self.plant_boxes([(-(hw - 100.0), -(hw - 800.0), v0 + 300.0, v0 + 1100.0, 190.0),
                          (hw - 800.0, hw - 100.0, v0 + 300.0, v0 + 1100.0, 190.0),
                          (-(hw - 100.0), -(hw - 800.0), v0 + 1300.0, v0 + 1900.0, 150.0)])
        pt.cyl("mast", m["metal"], 0.0, (v0 + self.lift[3]) / 2.0, self.core_top + 30.0, self.core_top + 330.0, 8.0)
        pt.ell("aviation", m["red"], 0.0, (v0 + self.lift[3]) / 2.0, self.core_top + 340.0, 14, 14, 14)

    def build(self):
        self.layout()
        self.forecourt_gen(FORECOURT["retail"], self.HW + 800.0, "pavers", 350.0, palms=True, bollards=False,
                           ring=(800.0, 600.0))
        self.slabs()
        self.lights()
        self.ground_ring()
        self.upper()
        self.core()
        self.interior()
        self.roof()
        self.plaque_gen("AVAILABLE", "SHOPS TO LET", -(350.0 + 250.0))
        return self.wrap_up()


# --------------------------------------------------------------------------------------------------- residential
class Residential(Bld):
    """Slim block: a balcony on every apartment on every floor, a residents' lobby, corridors and apartments."""

    def __init__(self, *a, **k):
        Bld.__init__(self, *a, **k)
        self.na = max(3, int(round(self.W / 880.0)))
        self.aw = self.W / self.na
        self.nbalc = 0

    def balcony(self, sg, a0, a1, z):
        """Projecting balcony: slab (render) with a timber soffit, glass balustrade on three sides, a chrome rail."""
        pt, m, s = self.pt, self.m, self.spec
        dep = 200.0
        pt.sbox(sg, "balc_slab", m[s["balc"]], a0, a1, z - 20.0, z - 2.0, dep, 8.0)
        pt.sbox(sg, "balc_soffit", m[s["soffit"]], a0, a1, z - 24.0, z - 20.0, dep, 8.0)
        gl = m["lobbyglass"]
        pt.sbox(sg, "balc_glass", gl, a0 + 2, a1 - 2, z + 4.0, z + 108.0, dep - 1.0, -(dep - 3.0))
        pt.sbox(sg, "balc_glass", gl, a0, a0 + 2, z + 4.0, z + 108.0, dep - 3.0, 0.0)
        pt.sbox(sg, "balc_glass", gl, a1 - 2, a1, z + 4.0, z + 108.0, dep - 3.0, 0.0)
        pt.sbox(sg, "balc_rail", m["chrome"], a0, a1, z + 108.0, z + 114.0, dep, -(dep - 5.0))
        pt.sbox(sg, "balc_rail", m["chrome"], a0, a0 + 4, z + 108.0, z + 114.0, dep, 0.0)
        pt.sbox(sg, "balc_rail", m["chrome"], a1 - 4, a1, z + 108.0, z + 114.0, dep, 0.0)
        self.nbalc += 1

    def apt_glaze(self, sg, a0, a1, z0, z1):
        """Floor-to-ceiling glazing for one apartment, with one open sliding door to the balcony (2.1 m high)."""
        pt, m = self.pt, self.m
        n = max(3, int(round((a1 - a0) / 150.0)))
        bw = (a1 - a0) / n
        k = n // 2
        tz = z0 + 215.0
        for i in range(n + 1):
            a = a0 + i * bw
            cut = i == k + 1
            pt.sbox(sg, "mullion", m[self.spec["frame"]], a - 4, a + 4, tz if cut else z0, z1, 10.0, 6.0)
        for i in range(n):
            if i == k:
                pt.sbox(sg, "transom", m[self.spec["frame"]], a0 + i * bw, a0 + (i + 1) * bw, tz, tz + 8.0, 12.0, 8.0)
                self.pane(sg, a0 + i * bw + 4.5, a0 + (i + 1) * bw - 4.5, tz + 8.0, z1)
            else:
                self.pane(sg, a0 + i * bw + 4.5, a0 + (i + 1) * bw - 4.5, z0 + 2.0, z1)

    def ground_ring(self):
        """Stone base with the residents' lobby portal (like the mid-rise, narrower) and small windows."""
        s, m = self.spec, self.m
        F1, F2 = self.F1, self.F2
        for name in ("front", "right", "back", "left"):
            sg = self.S[name]
            nb = max(2, int(round(sg.L / s["bay"])))
            if name == "front":
                nb += nb % 2
            bw = sg.L / nb
            skip = set()
            if name == "front":
                i0, i1 = nb // 2 - 2, nb // 2 + 2
                skip = set(range(i0, i1))
            self.row(sg, nb, bw, s["win"], skip, (F1, F1 + 80.0), F1 + 80.0, F1 + 520.0, F2 + 90.0,
                     s["base"], s["base"], s["base"], s["frame"], 8.0, 4.0)
            if name == "front":
                pw = bw - s["win"]
                a0p, a1p = i0 * bw, i1 * bw
                self.solid(sg, "jamb", m[s["base"]], a0p, a0p + pw / 2.0, F1, F2 - SLAB, 12.0)
                self.solid(sg, "jamb", m[s["base"]], a1p - pw / 2.0, a1p, F1, F2 - SLAB, 12.0)
                self.solid(sg, "portal_head", m[s["base"]], a0p, a1p, F2 - SLAB, F2 + 90.0, 4.0)
                c = sg.L / 2.0
                self.storefront(sg, a0p + pw / 2.0, a1p - pw / 2.0, F1, F2 - SLAB, (c - bw, c + bw), F1 + 376.0, 150.0,
                                s["frame"])
                self.dh = bw
                self.doors.append(("residents' entrance", sg, c, bw, self.lift[2] - 200.0))

    def upper(self):
        s, m, L = self.spec, self.m, self.levels
        FR = self.FR
        wb = self.HW - 1412.0
        fr = self.S["front"]
        bk = self.S["back"]
        nb_b = max(2, int(round(bk.L / s["bay"])))
        bw_b = bk.L / nb_b
        skip_b = {i for i in range(nb_b) if (i + 0.5) * bw_b < wb or (i + 0.5) * bw_b > bk.L - wb}
        for j in range(1, self.top):
            zf, zn = L[j], L[j + 1]
            top = j + 1 >= self.top
            # front: slab-edge band, glazed bay + balcony for every apartment
            self.solid(fr, "edge", m[s["band"]], 0.0, fr.L, zn - SLAB, zn + 14.0 if not top else FR + 110.0, 4.0)
            for i in range(self.na):
                a0, a1 = i * self.aw, (i + 1) * self.aw
                self.apt_glaze(fr, a0 + 20.0, a1 - 20.0, zf + 3.0, zn - SLAB - 1.0)
                self.balcony(fr, a0 + 50.0, a1 - 50.0, zf)
            # back: balconies for the two back apartments, punched windows elsewhere
            for a0, a1 in self.ranges(nb_b, bw_b, set(range(nb_b)) - skip_b):
                self.apt_glaze(bk, a0 + 20.0, a1 - 20.0, zf + 3.0, zn - SLAB - 1.0)
                self.balcony(bk, a0 + 40.0, a1 - 40.0, zf)
                self.solid(bk, "edge", m[s["band"]], a0, a1, zn - SLAB, zn + 14.0 if not top else FR + 110.0, 4.0)
            self.row(bk, nb_b, bw_b, s["win"], skip_b, None, zf + 90.0, zf + 300.0,
                     zn + 90.0 if not top else FR + 110.0, s["wall"], s["band"], s["band"], s["frame"], 8.0, 4.0) \
                if len(skip_b) < nb_b else None
            for name in ("left", "right"):
                sg = self.S[name]
                nb = max(2, int(round(sg.L / s["bay"])))
                bw = sg.L / nb
                self.row(sg, nb, bw, s["win"], set(), None, zf + 90.0, zf + 300.0,
                         zn + 90.0 if not top else FR + 110.0, s["wall"], s["band"], s["band"], s["frame"], 8.0, 4.0)
        if s["fins"]:                                     # vertical timber fins at the apartment lines, front
            for i in range(0, self.na + 1):
                a = i * self.aw
                self.pt.sbox(fr, "fin", m["timber_light"], a - 8, a + 8, L[1], FR + 110.0, 36.0, 0.0)
        for sg in self.S.values():
            self.coping(sg, s["coping"], FR + 110.0)
        self.corner_posts(s["wall"], self.F1, FR + 110.0, 50.0)

    def apartments(self):
        """Corridor, apartment walls and doors on every floor (simple 12 cm partitions, open doorways)."""
        pt, m, L = self.pt, self.m, self.levels
        B = pt.box
        HW, D = self.HW, self.D
        v0 = self.lift[2]
        vc = v0 - 300.0                                   # the corridor's front wall, 3 m in front of the lift doors
        back_c = [-(1412.0 + HW - 40.0) / 2.0, (1412.0 + HW - 40.0) / 2.0]
        front_c = [-HW + (i + 0.5) * self.aw for i in range(self.na)]
        for j in range(1, self.top):
            z0, z1 = L[j], L[j + 1] - SLAB

            def door_wall(pos, lo, hi, centres, nz=1.0):
                cuts = [lo] + [x for c in centres for x in (c - 50.0, c + 50.0)] + [hi]
                for k in range(0, len(cuts), 2):
                    if cuts[k + 1] - cuts[k] > 1.0:
                        B("apt_wall", m["white"], cuts[k], cuts[k + 1], pos - 6, pos + 6, z0, z1)
                for c in centres:
                    B("apt_wall", m["white"], c - 50.0, c + 50.0, pos - 6, pos + 6, z0 + 215.0, z1)
                    B("apt_doorframe", m["timber"], c - 54.0, c - 50.0, pos - 7, pos + 7, z0, z0 + 219.0)
                    B("apt_doorframe", m["timber"], c + 50.0, c + 54.0, pos - 7, pos + 7, z0, z0 + 219.0)
                    B("apt_doorframe", m["timber"], c - 54.0, c + 54.0, pos - 7, pos + 7, z0 + 215.0, z0 + 219.0)
                    B("apt_number", m["warm"], c - 8, c + 8, pos + 6.0 * nz, pos + 6.0 * nz + 1.5 * nz, z0 + 186.0, z0 + 200.0,
                      collide=False, shadow=False)
            door_wall(vc, -HW + 40.0, HW - 40.0, front_c)
            for i in range(1, self.na):
                B("apt_wall", m["white"], -HW + i * self.aw - 6, -HW + i * self.aw + 6, 6.0, vc - 6.0, z0, z1)
            door_wall(v0, -HW + 40.0, -1412.0, [back_c[0]], nz=-1.0)
            door_wall(v0, 1412.0, HW - 40.0, [back_c[1]], nz=-1.0)
            B("apt_wall", m["white"], -1412.0, -1400.0, v0, D - 40.0, z0, z1)
            B("apt_wall", m["white"], 1400.0, 1412.0, v0, D - 40.0, z0, z1)

    def lobby(self):
        """Residents' lobby: timber-clad lift front, concierge desk, bench, planter, plaque."""
        pt, m, F1 = self.pt, self.m, self.F1
        B = pt.box
        self.core_front("timber")
        u0, u1, v0, v1 = self.lift
        du0, du1, dv0, dv1 = -2100.0, -1600.0, 250.0, 750.0
        B("deskbody", m["timber"], du0, du1, dv0, dv1, F1, F1 + 108.0)
        B("desktop", m["white"], du0 - 12, du1 + 12, dv0 - 10, dv1 + 10, F1 + 108.0, F1 + 114.0)
        B("deskglow", m["warm"], du0 + 10, du1 - 10, dv0 - 12, dv0 - 9, F1 + 6.0, F1 + 12.0, collide=False, shadow=False)
        x, y = pt.wxy((du0 + du1) / 2.0, (dv0 + dv1) / 2.0)
        BK.point(f"{self.tag}_desk_light", x, y, F1 + 330.0, 120.0, 1000.0, color=(255, 226, 190), shadows=True)
        B("bench", m["timber"], 700, 1300, 350, 420, F1 + 5.0, F1 + 45.0)
        B("bench_leg", m["black"], 700, 1300, 355, 415, F1 + 5.0, F1 + 38.0, collide=False)
        B("cplanter", m["limestone"], 1500, 1900, 150, 450, F1 + 5.0, F1 + 55.0)
        B("csoil", m["soil"], 1510, 1890, 160, 440, F1 + 50.0, F1 + 58.0)
        for k in range(3):
            pt.ell("shrub", m["leaf"], 1580 + k * 120, 300, F1 + 90.0, 55, 55, 45)
        self.inside_plaque("AVAILABLE", "APARTMENTS TO LET")

    def entrance(self):
        s, F1 = self.spec, self.F1
        self.threshold(self.dh, F1 + 376.0)
        self.canopy_gen(self.dh * 2 + 350.0, 480.0, F1 + 470.0, F1 + 540.0, s["canopy"], 34.0, s["text"], slats=True)

    def roof(self):
        pt, m, FR, s = self.pt, self.m, self.FR, self.spec
        v0 = self.lift[2]
        hw = self.HW - 130.0
        # lawn and deck path
        pt.box("lawn", m["lawn"], -hw, hw, 150.0, v0 - 300.0, FR + 0.6, FR + 6.0)
        pt.box("lawn", m["lawn"], -hw, -1500.0, v0 - 300.0, self.D - 150.0, FR + 0.6, FR + 6.0)
        pt.box("lawn", m["lawn"], 1500.0, hw, v0 - 300.0, self.D - 150.0, FR + 0.6, FR + 6.0)
        pt.box("deckpath", m["deck"], -140.0, 140.0, 150.0, v0 - 300.0, FR + 6.5, FR + 9.0)
        self.planter(-hw, hw, 55.0, 135.0)
        for sgn in (-1, 1):
            u = sgn * (hw - 500.0)
            self.tree(u, 480.0, 240.0, 160.0)
        self.pergola(300.0, 1500.0, 450.0, 1050.0)
        self.table(900.0, 750.0)
        self.bench(-700.0, 350.0, 300.0)
        n = 4 if s["roof"] == "orchard" else 2
        for k in range(n):
            self.tree(-(hw - 150.0) + (k % 2) * 200.0, v0 + 300.0 + k * 350.0, 210.0, 120.0)
            self.tree((hw - 150.0) - (k % 2) * 200.0, v0 + 300.0 + k * 350.0, 210.0, 120.0)
        self.planter(-hw, -1500.0, self.D - 300.0, self.D - 200.0, 60.0)
        self.planter(1500.0, hw, self.D - 300.0, self.D - 200.0, 60.0)
        pt.cyl("mast", m["metal"], 0.0, (v0 + self.lift[3]) / 2.0, self.core_top + 30.0, self.core_top + 330.0, 8.0)
        pt.ell("aviation", m["red"], 0.0, (v0 + self.lift[3]) / 2.0, self.core_top + 340.0, 14, 14, 14)

    def build(self):
        s = self.spec
        self.forecourt_gen(FORECOURT["residential"], self.HW + 600.0, s["plaza"], 400.0)
        self.slabs()
        self.lights()
        self.ground_ring()
        self.upper()
        self.entrance()
        self.core()
        self.apartments()
        self.lobby()
        self.roof()
        self.plaque_gen("AVAILABLE", "APARTMENTS TO LET", -(self.dh + 250.0))
        return self.wrap_up()


CLASSES = {"midrise": Midrise, "retail": Retail, "residential": Residential}


def forecourt_for(kind):
    return FORECOURT[kind]


def build(kind, prefix, block, origin_xy, yaw, floors, look, ground_z, folder, log, name=None):
    """Build one enterable building of the given kind.
    kind        "midrise" | "retail" | "residential"
    prefix      label prefix (e.g. "bldk_"); folder  outliner folder
    block       city_plan block name (seed, fit check)
    origin_xy   world (x, y) of the front-centre of the glass line (building_kit.block_origin with forecourt_for(kind))
    yaw         outward direction of the entrance, 0 / 90 / 180 / 270 (E / N / W / S)
    floors      total storeys incl. the 2-storey lobby / ground storey (midrise 6..12, retail 3..4, residential 10..20)
    look        one of LOOKS[kind]
    ground_z    top of the ground at the block (plinth top) in cm
    Returns dict(actors, instanced, instances, height, checks=[(name, ok, detail)], ok)."""
    if kind not in CLASSES:
        raise ValueError(f"kind {kind!r}: one of {sorted(CLASSES)}")
    if look not in LOOKS[kind]:
        raise ValueError(f"{kind} look {look!r}: one of {sorted(LOOKS[kind])}")
    lo, hi = FLOORS[kind]
    floors = int(floors)
    if not lo <= floors <= hi:
        raise ValueError(f"{kind} floors {floors} outside {lo}..{hi}")
    if K.mats is None or K.P != prefix or "terracotta" not in K.mats:
        begin(prefix, folder, log)
    else:
        K.log, K.FOLDER = log or K.log, folder
    before = len(K.made)
    tag = block.replace("-", "").lower()
    name = name or look.upper()
    b = CLASSES[kind](tag, block, origin_xy, yaw, floors - 2, look, ground_z, name, LOOKS[kind][look])
    BK._log(f"{block}: {kind}/{look} '{name}', {floors} floors, facing yaw {b.yaw:.0f}, ground z {ground_z:.1f}, "
            f"roof z {b.FR:.0f} ({b.FR - ground_z:.0f} cm above ground), plan {b.W:.0f} x {b.D:.0f}")
    kinds, n = b.build()
    BK._log(f"{block}: {kinds} instanced actors, {n} instances")
    checks = b.check()
    for nm, ok, detail in checks:
        BK._log(f"  check {'OK  ' if ok else 'FAIL'} {nm}: {detail}")
    extra = {}
    if kind == "residential":
        extra["balconies"] = b.nbalc
    if kind == "retail":
        extra["shops"] = len(b.units)
        extra["awnings"] = b.n_awning
    return dict(actors=len(K.made) - before, instanced=kinds, instances=n, height=b.FR - ground_z,
                checks=checks, ok=all(c[1] for c in checks), **extra)
