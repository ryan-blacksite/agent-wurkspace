"""wonder_light_art (SWARM.md job 331): light-art pieces in the big plazas and parks.

SWARM.md job table, row 331, word for word:
"Light-art pieces in the big plazas and parks (glowing sculptures, light tunnels, lit water mirrors), 8 to 12 across the city"

SWARM.md, "Wonders and night lights (327-338, Dec 13)", word for word (the part that binds this job):
"in plazas and parks with at least 30 x 30 m of clear paving or grass. Pieces glow from emissive materials
(at most one shadowless light per piece)."
Plus the section rules: add-only (never tear out, move or re-material a built piece), every spot checked with
`Scripts/city_clear.py`, real-looking pieces only, no real brands, the self-review passes. No final pass.

What it builds (label prefix wlax_, folder City/Wonders/LightArt, engine shapes and existing materials only):
- 8 to 12 light-art pieces, one (two on the two big bayfront lawns) per surveyed civic open space: the bayfront
  park lawns and plaza, downtown block plazas, the Uptown block, the Old Town square, the Neon pad plaza, the
  marina walk, the campus quad, the garden district park and the River Walk island plaza.
- Each site is surveyed at run time: a grid of ground traces finds level ground, and a 32 x 32 m box check
  (Clearance.is_clear, claimed afterwards) proves at least 30 x 30 m of clear paving or grass. No clear
  patch: the piece is skipped and logged.
- Six piece types, round-robin: a walk-through torii-gate light tunnel, an interlocking ring sculpture on a
  granite plinth, a trio of light pillars, a lit water mirror basin, a globe cluster, and a fin wall. Glow
  comes from emissive project materials (M_PLZ_Glow, M_Ext_FinGlow, M_Ext_WarmStrip); each piece carries at
  most one real PointLight, cast_shadows off.
- Safe to re-run: destroys only wlax_ actors first, then rebuilds. Removes: nothing. Hides nothing.

Run in the live editor (PC session only):
    py "Scripts/wonder_light_art.py"
Log: wonder_light_art.txt next to this script.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "wlax_"
FOLDER = "City/Wonders/LightArt"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

MAT_PATHS = {
    "glow": "/Game/City/Plazas/M_PLZ_Glow",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "finglow": "/Game/Materials/Exterior/M_Ext_FinGlow",
    "warmstrip": "/Game/Materials/Exterior/M_Ext_WarmStrip",
}

# (name, x0, x1, y0, y1, max pieces, gz band or None): surveyed civic opens, plaza/park ground.
# Every rect fits the 32 m survey box. The gz band keeps pieces off water and roofs: park lawns and
# paving sit near -3799..-3792 while the bay water is at -3750; downtown paving near street level.
SITES = [
    ("park_east_lawn", 1400.0, 5600.0, -12100.0, -8300.0, 2, (-3900.0, -3760.0)),
    ("park_west_lawn", -2900.0, 600.0, -12100.0, -8300.0, 2, (-3900.0, -3760.0)),
    ("park_north_lawn", -2900.0, 5600.0, -7200.0, -4100.0, 2, (-3900.0, -3760.0)),
    ("downtown_BS2", -26730.0, -20930.0, -20900.0, -15100.0, 1, (-3900.0, -3700.0)),
    ("downtown_BS3", -26730.0, -20930.0, -32900.0, -27100.0, 1, (-3900.0, -3700.0)),
    ("uptown_AN3", -14730.0, -8930.0, 27100.0, 32900.0, 1, None),
    ("oldtown_square", -31800.0, -28200.0, -87300.0, -83700.0, 1, None),
    ("neon_plaza", 30200.0, 33800.0, -600.0, 2600.0, 1, (-3800.0, -3700.0)),
    ("marina_walk", 700.0, 4300.0, 30200.0, 33800.0, 1, (-3850.0, -3650.0)),
    ("campus_quad", -73800.0, -70200.0, 94200.0, 97800.0, 1, None),
    ("gardens_park", -105130.0, -101530.0, -37800.0, -34200.0, 1, None),
    ("riverwalk_island", 6500.0, 10100.0, -28500.0, -24900.0, 1, (-3950.0, -3650.0)),
]

FOOT = 3200.0          # 32 m survey box: proves 30 x 30 m of clear ground
BOX_H = 1600.0         # clear height over a patch (tallest piece is 14 m)
STEP = 1000.0          # survey grid step (10 m)
FLAT_TOL = 150.0       # ground under one patch must be this level
SEPARATION = 4500.0    # two pieces on one site stay 45 m apart
MAX_PIECES = 12

L = []
counts = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


# ------------------------------------------------------------------ batching
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)  # labelled first: a failure below still leaves a wlax_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Instances queued by part key: one mesh and one material per key, one ISM actor per key at flush."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] != mesh or e[1] is not mat:
            raise ValueError("part %s mixes meshes or materials" % key)
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll), shadow)

    def slab(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
        if sx < 0.01 or sy < 0.01 or sz < 0.01:
            return
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, sx, sy, sz, shadow=shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.01 or r < 0.01:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if rx < 0.01 or ry < 0.01 or rz < 0.01:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def seg(self, key, p0, p1, r, mesh, mat):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.01:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._add(key, mesh, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw, pitch,
                                        r / 50.0, r / 50.0, ln / 100.0))

    def flush(self):
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            ism_actor(key, mesh, [mat], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log("instanced %d pieces in %d actors" % (n, k))
        return n


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (along yaw), ly left, lz up from oz."""

    def __init__(self, b, cx, cy, oz, yaw, rng):
        self.b = b
        self.cx = cx
        self.cy = cy
        self.oz = oz
        self.yaw = yaw
        self.rng = rng

    def at(self, lx, ly):
        return local(self.cx, self.cy, self.yaw, lx, ly)

    def put(self, key, kind, mat, lx, ly, lz, **kw):
        x, y = self.at(lx, ly)
        z = self.oz + lz
        dyaw = kw.pop("dyaw", 0.0)
        yaw = (self.yaw + dyaw) % 360.0
        if kind == "box":
            self.b.box(key, mat, x, y, z, kw["sx"], kw["sy"], kw["sz"], yaw=yaw,
                       pitch=kw.get("pitch", 0.0), roll=kw.get("roll", 0.0),
                       shadow=kw.get("shadow", True))
        elif kind == "cyl":
            self.b.cyl(key, mat, x, y, self.oz + kw["z0"], self.oz + kw["z1"], kw["r"],
                       shadow=kw.get("shadow", True))
        elif kind == "ell":
            self.b.ell(key, mat, x, y, z, kw["rx"], kw["ry"], kw["rz"], yaw=yaw,
                       shadow=kw.get("shadow", True))
        else:
            raise ValueError("unknown kind %s" % kind)
        bump("instances")


# ------------------------------------------------------------------ pieces
def plinth(f, MAT, hw, top):
    """A granite plinth hw cm half-size, top `top` cm over the frame origin; sides dark, top paved."""
    f.b.slab("plinth_side", MAT["stonedark"], f.cx - hw, f.cx + hw, f.cy - hw, f.cy + hw, f.oz, f.oz + top - 6.0)
    f.b.slab("plinth_top", MAT["stone"], f.cx - hw, f.cx + hw, f.cy - hw, f.cy + hw, f.oz + top - 6.0, f.oz + top)
    bump("plinths")


def build_tunnel(f, MAT, tag):
    """Walk-through light tunnel: five torii gates, glow lintels and post strips, 24 m long."""
    plinth(f, MAT, 700.0, 30.0)
    z = 30.0
    for i in range(5):
        lx = -1200.0 + i * 600.0
        for sgn in (-1.0, 1.0):
            f.put("gate_post_%s" % tag, "box", MAT["dark"], lx, sgn * 350.0, z + 325.0,
                  sx=120.0, sy=120.0, sz=650.0)
            f.put("gate_strip_%s" % tag, "box", MAT["glow"], lx + 62.0, sgn * 350.0, z + 325.0,
                  sx=8.0, sy=60.0, sz=560.0, shadow=False)
        f.put("gate_beam_%s" % tag, "box", MAT["dark"], lx, 0.0, z + 700.0, sx=140.0, sy=940.0, sz=90.0)
        f.put("gate_glow_%s" % tag, "box", MAT["glow"], lx, 0.0, z + 648.0, sx=60.0, sy=820.0, sz=16.0,
              shadow=False)
    log("tunnel: 5 gates over 24 m")


def build_rings(f, MAT, tag):
    """Two interlocking glowing rings on a granite plinth."""
    plinth(f, MAT, 600.0, 30.0)
    z = 30.0
    f.put("ring_base_%s" % tag, "box", MAT["stonedark"], 0.0, 0.0, z + 60.0, sx=700.0, sy=700.0, sz=120.0)

    def ring(cx, cy, cz, r, tube, yaw, tilt, key, mat):
        n = 28
        pts = []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            u, v = r * math.cos(t), r * math.sin(t) * math.cos(tilt)
            w = r * math.sin(t) * math.sin(tilt)
            x, y = local(cx, cy, yaw, u, v)
            pts.append((x, y, cz + w))
        for i in range(n):
            # stretch each chord past both ends so neighbouring tube joints stay closed
            ax, ay, az = pts[i]
            bx, by, bz = pts[i + 1]
            dx, dy, dz = bx - ax, by - ay, bz - az
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            ux, uy, uz = (dx / ln, dy / ln, dz / ln) if ln > 1e-6 else (0.0, 0.0, 1.0)
            ext = tube * 1.5
            f.b.seg(key, (ax - ux * ext, ay - uy * ext, az - uz * ext),
                    (bx + ux * ext, by + uy * ext, bz + uz * ext), tube, CYL, mat)
            bump("instances")

    ring(f.cx, f.cy, f.oz + z + 560.0, 430.0, 34.0, f.yaw, math.radians(90.0), "ring_big_%s" % tag, MAT["steel"])
    ring(f.cx, f.cy, f.oz + z + 560.0, 430.0, 20.0, f.yaw, math.radians(90.0), "ring_glow_%s" % tag, MAT["glow"])
    ring(f.cx, f.cy, f.oz + z + 470.0, 290.0, 30.0, (f.yaw + 90.0) % 360.0, math.radians(90.0),
         "ring_small_%s" % tag, MAT["finglow"])
    log("rings: two interlocking rings on a plinth")


def build_pillars(f, MAT, tag):
    """Three light pillars: white shafts with glow bands and caps, 8/11/14 m."""
    plinth(f, MAT, 650.0, 30.0)
    z = 30.0
    for (lx, h) in ((-380.0, 800.0), (0.0, 1100.0), (380.0, 1400.0)):
        f.put("pillar_%s" % tag, "box", MAT["white"], lx, 0.0, z + h / 2.0, sx=200.0, sy=200.0, sz=h)
        f.put("pillar_collar_%s" % tag, "box", MAT["dark"], lx, 0.0, z + 40.0, sx=280.0, sy=280.0, sz=80.0)
        band = 220.0
        while band < h - 120.0:
            f.put("pillar_band_%s" % tag, "box", MAT["warmstrip"], lx, 0.0, z + band,
                  sx=212.0, sy=212.0, sz=36.0, shadow=False)
            band += 300.0
        f.put("pillar_cap_%s" % tag, "box", MAT["glow"], lx, 0.0, z + h + 30.0,
              sx=220.0, sy=220.0, sz=60.0, shadow=False)
    log("pillars: 8/11/14 m trio")


def build_mirror(f, MAT, tag):
    """Lit water mirror: a dark stone basin, still water, a glow island in the middle."""
    plinth(f, MAT, 1100.0, 30.0)
    z = 30.0
    x0, x1, y0, y1 = -900.0, 900.0, -550.0, 550.0
    rim, rim_h = 70.0, 70.0
    f.b.slab("mirror_floor_%s" % tag, MAT["dark"], f.cx + x0, f.cx + x1, f.cy + y0, f.cy + y1,
             f.oz + z, f.oz + z + 6.0)
    for (ax0, ax1, ay0, ay1) in ((x0 - rim, x1 + rim, y1, y1 + rim), (x0 - rim, x1 + rim, y0 - rim, y0),
                                 (x0 - rim, x0, y0, y1), (x1, x1 + rim, y0, y1)):
        (wx0, wy0), (wx1, wy1) = f.at(ax0, ay0), f.at(ax1, ay1)
        f.b.slab("mirror_rim_%s" % tag, MAT["stonedark"], min(wx0, wx1), max(wx0, wx1), min(wy0, wy1),
                 max(wy0, wy1), f.oz + z, f.oz + z + rim_h)
        bump("instances")
    (wx0, wy0), (wx1, wy1) = f.at(x0, y0), f.at(x1, y1)
    f.b.slab("mirror_water_%s" % tag, MAT["water"], min(wx0, wx1), max(wx0, wx1), min(wy0, wy1),
             max(wy0, wy1), f.oz + z + 6.0, f.oz + z + 46.0, shadow=False)
    bump("instances")
    f.put("mirror_isle_%s" % tag, "box", MAT["stonedark"], 0.0, 0.0, z + 56.0, sx=420.0, sy=420.0, sz=40.0)
    f.put("mirror_isle_glow_%s" % tag, "box", MAT["glow"], 0.0, 0.0, z + 79.0, sx=380.0, sy=380.0, sz=6.0,
          shadow=False)
    f.put("mirror_jet_%s" % tag, "cyl", MAT["steel"], 0.0, 0.0, 0.0, z0=z + 82.0, z1=z + 220.0, r=26.0)
    f.put("mirror_jet_glow_%s" % tag, "ell", MAT["finglow"], 0.0, 0.0, z + 250.0,
          rx=60.0, ry=60.0, rz=60.0, shadow=False)
    log("mirror: 18 x 11 m lit basin")


def build_globes(f, MAT, tag):
    """Three glowing globes on steel stems, rising 4/6/8 m over a paved court."""
    plinth(f, MAT, 800.0, 30.0)
    z = 30.0
    for i, (lx, ly, stem, r, mat) in enumerate(((-320.0, -160.0, 380.0, 150.0, MAT["glow"]),
                                                (80.0, 120.0, 560.0, 200.0, MAT["warmstrip"]),
                                                (420.0, -200.0, 280.0, 120.0, MAT["finglow"]))):
        f.put("globe_stem_%s" % tag, "cyl", MAT["steel"], lx, ly, 0.0, z0=z, z1=z + stem, r=44.0)
        f.put("globe_cup_%s" % tag, "cyl", MAT["dark"], lx, ly, 0.0, z0=z + stem - 60.0, z1=z + stem, r=64.0)
        f.put("globe_%d_%s" % (i, tag), "ell", mat, lx, ly, z + stem + r, rx=r, ry=r, rz=r, shadow=False)
    log("globes: three lit spheres on stems")


def build_fins(f, MAT, tag):
    """A slightly fanned wall of seven fins, every other one glow-tipped."""
    plinth(f, MAT, 900.0, 30.0)
    z = 30.0
    for i in range(7):
        ly = -540.0 + i * 180.0
        h = 560.0 + (140.0 if i % 2 == 0 else 260.0)
        f.put("fin_%s" % tag, "box", MAT["white"], 0.0, ly, z + h / 2.0, sx=70.0, sy=130.0, sz=h,
              dyaw=(-7.0 if i % 2 else 7.0))
        if i % 2 == 0:
            f.put("fin_tip_%s" % tag, "box", MAT["glow"], 0.0, ly, z + h + 60.0, sx=74.0, sy=134.0, sz=120.0,
                  dyaw=(-7.0 if i % 2 else 7.0), shadow=False)
    log("fins: seven-strong glow-tipped wall")


BUILDERS = [build_tunnel, build_rings, build_pillars, build_mirror, build_globes, build_fins]
LIGHT_RGB = [(255, 214, 160), (255, 214, 160), (255, 200, 140), (200, 225, 255), (255, 214, 160), (255, 214, 160)]
LIGHT_H = [760.0, 620.0, 1460.0, 320.0, 700.0, 820.0]


# ------------------------------------------------------------------ survey
def survey_spot(clear, x0, x1, y0, y1, exclude=(), gzband=None):
    """Nearest-to-centre 32 m patch of level ground with nothing in the way, clear of `exclude` points.
    When gzband is given, the ground must sit inside it (keeps pieces off water and roofs).
    Returns (x, y, gz) or None."""
    hw = FOOT / 2.0
    cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    cands = []
    y = y0 + hw
    while y <= y1 - hw + 1.0:
        x = x0 + hw
        while x <= x1 - hw + 1.0:
            cands.append((x, y))
            x += STEP
        y += STEP
    cands.sort(key=lambda c: (c[0] - cx0) ** 2 + (c[1] - cy0) ** 2)
    for (x, y) in cands:
        if any(math.hypot(x - px, y - py) < SEPARATION for (px, py) in exclude):
            continue
        zs = []
        for (sx, sy) in ((x, y), (x - hw, y - hw), (x + hw, y - hw), (x - hw, y + hw), (x + hw, y + hw)):
            gz = clear.ground(sx, sy)
            if gz is None:
                break
            zs.append(gz)
        else:
            if max(zs) - min(zs) > FLAT_TOL:
                continue
            gz = sum(zs) / len(zs)
            if gzband is not None and not (gzband[0] <= gz <= gzband[1]):
                continue
            if clear.is_clear(x - hw, x + hw, y - hw, y + hw, gz, gz + BOX_H,
                              what="light-art patch at %.0f,%.0f" % (x, y)):
                return (x, y, gz)
    return None


# ------------------------------------------------------------------ lights
LIGHTS = []


def add_light(label, x, y, z, rgb):
    LIGHTS.append((label, x, y, z, rgb))


def spawn_lights():
    n = 0
    for (label, x, y, z, rgb) in LIGHTS:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            c = a.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", 120.0)
            c.set_editor_property("attenuation_radius", 2200.0)
            c.set_editor_property("light_color",
                                  unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
            c.set_editor_property("cast_shadows", False)
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("light %s not made: %s" % (label, ex))
    log("lights: %d shadowless point lights (at most one per piece)" % n)


# ------------------------------------------------------------------ run
def run():
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log("destroyed %d old %s actors (only %s actors are ever destroyed; nothing hidden)" % (len(prior), P, P))

    for key, path in sorted(MAT_PATHS.items()):
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError("missing material: %s" % path)
    MAT = {k: unreal.load_asset(v) for k, v in MAT_PATHS.items()}
    for mesh in (CUBE, CYL, SPHERE):
        unreal.load_asset(mesh)
    log("materials and meshes checked")

    clear = CC.Clearance(own_prefix=P, log=log)
    bt = Batch()
    built = 0
    for si, (name, x0, x1, y0, y1, limit, gzband) in enumerate(SITES):
        if built >= MAX_PIECES:
            break
        rng = random.Random(33100 + si)
        order = list(range(len(BUILDERS)))
        rng.shuffle(order)
        placed_here = []
        for bi in order:
            if built >= MAX_PIECES or len(placed_here) >= limit:
                break
            spot = survey_spot(clear, x0, x1, y0, y1, exclude=placed_here, gzband=gzband)
            if spot is None:
                log("skip %s piece %s: no 30 x 30 m clear patch in this run" % (name, BUILDERS[bi].__name__))
                continue
            x, y, gz = spot
            # the basin slabs are axis-aligned boxes: keep the water mirror on a cardinal yaw
            yaw = rng.choice([0.0, 90.0]) if BUILDERS[bi] is build_mirror else \
                rng.choice([0.0, 15.0, 30.0, 45.0, 90.0, 135.0])
            if not clear.is_clear(x - FOOT / 2.0, x + FOOT / 2.0, y - FOOT / 2.0, y + FOOT / 2.0, gz,
                                  gz + BOX_H, what="%s %s" % (name, BUILDERS[bi].__name__)):
                continue
            tag = "%s_%d" % (name, len(placed_here))
            f = Frame(bt, x, y, gz, yaw, rng)
            try:
                BUILDERS[bi](f, MAT, tag)
            except Exception:  # noqa: BLE001
                log("skip %s %s: builder failed, its pieces were dropped:\n%s"
                    % (name, BUILDERS[bi].__name__, traceback.format_exc()[-1200:]))
                continue
            clear.claim(x - FOOT / 2.0, x + FOOT / 2.0, y - FOOT / 2.0, y + FOOT / 2.0, gz, gz + BOX_H)
            add_light("light_%s" % tag, x, y, gz + LIGHT_H[bi], LIGHT_RGB[bi])
            placed_here.append((x, y))
            built += 1
            bump("pieces")
            log("built %s at %.0f, %.0f (ground %.1f, yaw %.0f)" % (tag, x, y, gz, yaw))
        if not placed_here:
            log("no clear patch for any piece on %s; that site is skipped this run" % name)
    if built < 8:
        log("WARNING: only %d of 8-12 pieces found clear ground; the rest are skipped, not forced" % built)
    n = bt.flush()
    spawn_lights()
    log("pieces: %d; instances: %d" % (built, n))
    log("counts: %s" % dict(sorted(counts.items())))
    log("nothing hidden, nothing moved, nothing removed except %s actors from the previous run" % P)


try:
    run()
except Exception:
    log("FATAL:\n" + traceback.format_exc())
    raise
finally:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
        fh.write("\n".join(L) + "\n")
