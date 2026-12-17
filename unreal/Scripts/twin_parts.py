"""twin_parts: Ryan's twin towers rebuilt in small pieces (import it, don't run it).

Ryan (Dec 15, after twin_a_podium crashed the GPU twice building a whole podium in one script): "Rebuild towers
in pieces."

The design, the geometry and the look are the ones of the earlier scripts: this module calls THEIR builders
(twin_a_podium.build_lot, twin_tower.build, twin_a_skybridges, twin_a_rooftops, twin_a_parking, twin_a_life)
with the same random seeds, and keeps only the slice one small script is asked for:
- a height band (a few storeys): a piece that lies inside the band is kept whole, a tall piece that runs through
  it (a column, a core wall, a fin, a corner post) is cut at the band's edges, so the bands butt edge to edge
  and every band stands on the one below;
- or one stage of a builder (the podium roof deck, the lounge, one basement level, the plaza ...).
Because every script replays the same builder with the same seed, the slices add up to exactly the building the
big scripts made (the lit rooms, the parked cars and the crowds fall in the same places).

Each small script is three lines: it calls run_part(__file__), which looks its own name up in PARTS below.
A part destroys only the actors with its own label prefix (TWIN_PN01_, TWIN_TN18_ ...), loads the twin
materials (twin_m_materials makes them; nothing is created or recompiled here), builds, and logs its piece
count. One instanced actor per mesh and material, so a part is 10-35 actors however many pieces it has.
Nothing is saved; the PC saves after each script. The run order is ORDER (written to twin_order2.txt).
"""
import importlib
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import twin_kit as K  # noqa: E402
importlib.reload(K)

ENV = "TWIN_PARTS_IMPORT"          # while this is "1" the big twin_a_* scripts only define their builders
GUARD = 'os.environ.get("TWIN_PARTS_IMPORT")'
INF = float("inf")
# the label prefixes of the big one-script builds this rebuild replaces (twin_m_materials sweeps them away)
OLD_PREFIXES = tuple(K.ROOT + p for p in ("POD_", "TWN_", "TWS_", "BRG_", "ROOF_", "PARK_", "LIFE_"))


def _lib(name):
    """Import one of the big twin_a_* scripts for its builder functions, without letting it build anything."""
    path = os.path.join(HERE, name + ".py")
    with open(path, "r", encoding="utf-8") as f:
        if GUARD not in f.read():
            raise RuntimeError(f"{name}.py has no import guard: importing it would run the whole big build")
    os.environ[ENV] = "1"
    try:
        if name in sys.modules:
            return importlib.reload(sys.modules[name])
        return importlib.import_module(name)
    finally:
        os.environ.pop(ENV, None)


# (each of these reloads twin_kit, so they are loaded before anything is logged or any material is looked up)
POD = _lib("twin_a_podium")
BRG = _lib("twin_a_skybridges")
ROOF = _lib("twin_a_rooftops")
PARK = _lib("twin_a_parking")
LIFE = _lib("twin_a_life")
import twin_tower as T  # noqa: E402
importlib.reload(T)

F = K.F


def load_materials():
    """Load the twin materials twin_m_materials made. Never creates, edits or recompiles one."""
    eal = unreal.EditorAssetLibrary
    missing = []
    for key in list(K.FLAT) + list(K.GLASS):
        for name in ("MI_Twin_" + key, "M_Twin_" + key):
            path = f"{K.ASSETS}/{name}"
            if eal.does_asset_exist(path):
                m = unreal.load_asset(path)
                if m is not None:
                    K.M[key] = m
                    break
        else:
            missing.append(key)
    if missing:
        raise RuntimeError(f"{len(missing)} twin materials are missing in {K.ASSETS} (run twin_m_materials first): "
                           + ", ".join(missing[:8]))
    K.log(f"materials: {len(K.M)} loaded from {K.ASSETS} (none made or recompiled)")


class Part(K.Batch):
    """A Batch that keeps only its own slice of what a builder asks for.

    z0..z1 is the height band; `on` is switched by the stage recipes below. A piece wholly inside the band is
    kept; one that crosses a band edge is cut there when it is tall (1 m or more: columns, walls, fins) and
    goes whole to the band that holds its middle when it is short. Turned pieces, round pieces, meshes, signs
    and lights go by their centre. flush() makes one instanced actor per mesh and material."""

    def __init__(self, prefix, part, z0=-INF, z1=INF):
        K.Batch.__init__(self, prefix, part)
        self.z0, self.z1 = z0, z1
        self.on = True

    def _cut(self, a, b):
        if a > b:
            a, b = b, a
        if not self.on or b <= self.z0 or a >= self.z1:
            return None
        if a >= self.z0 and b <= self.z1:
            return a, b
        if b - a < 100.0:
            return (a, b) if self.z0 <= (a + b) / 2.0 < self.z1 else None
        lo, hi = max(a, self.z0), min(b, self.z1)
        return (lo, hi) if hi - lo >= 0.5 else None

    def _at(self, z):
        return self.on and self.z0 <= z < self.z1

    def bx(self, tag, mk, x0, x1, y0, y1, z0, z1):
        c = self._cut(z0, z1)
        if c:
            K.Batch.bx(self, tag, mk, x0, x1, y0, y1, c[0], c[1])

    def cyl(self, tag, mk, x, y, z0, z1, r, ry=None):
        c = self._cut(z0, z1)
        if c:
            K.Batch.cyl(self, tag, mk, x, y, c[0], c[1], r, ry)

    def rbox(self, tag, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if self._at(zc):
            K.Batch.rbox(self, tag, mk, x, y, zc, sx, sy, sz, yaw, pitch, roll)

    def rod(self, tag, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if self._at(zc):
            K.Batch.rod(self, tag, mk, x, y, zc, length, r, yaw, pitch, roll)

    def ell(self, tag, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if self._at(zc):
            K.Batch.ell(self, tag, mk, x, y, zc, rx, ry, rz, yaw)

    def mesh(self, tag, path, x, y, z_floor, yaw=0.0, s=1.0):
        if self._at(z_floor):
            K.Batch.mesh(self, tag, path, x, y, z_floor, yaw, s)

    def text(self, tag, text, x, y, z, yaw, size, rgb=(255, 255, 255)):
        if self._at(z):
            K.Batch.text(self, tag, text, x, y, z, yaw, size, rgb)

    def light(self, tag, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if self._at(z):
            K.Batch.light(self, tag, x, y, z, intensity, radius, rgb)

    def flush(self):
        groups = {}
        for (tag, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], str(kv[0][2]), kv[0][1])):
            groups.setdefault((mesh, mk, tag not in self.nocollide), []).extend(ts)
        n = 0
        for (mesh, mk, collide), ts in sorted(groups.items(), key=lambda kv: (str(kv[0][1]), kv[0][0], kv[0][2])):
            shadow = not any(w in (mk or "") for w in K.NO_SHADOW)
            label = f"{self.prefix}{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}{'' if collide else '_nc'}"
            K.ism_actor(label, self.folder, mesh, K.M[mk] if mk else None, ts, shadow, collide)
            n += len(ts)
        for t in self.texts:
            self._text_now(*t)
        for li in self.lights:
            self._light_now(*li)
        actors = len(groups) + len(self.texts) + len(self.lights)
        K.log(f"instanced {n} pieces in {len(groups)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        K.bump("pieces", n)
        K.bump("actors", actors)
        self.q, self.texts, self.lights = {}, [], []
        return n


# ------------------------------------------------------------------ recipes (one per kind of part)
def _seed(lot, base):
    return base + (1 if lot.s > 0 else 2)


def storeys(a, b):
    """The height band of storeys a..b: from under storey a's floor edge to under storey b+1's. None = open."""
    return (-INF if a is None else F(a) - 45.0, INF if b is None else F(b + 1) - 45.0)


def podium(b, lot):
    POD.build_lot(b, lot, random.Random(_seed(lot, 4100)))


def tower(b, lot):
    T.build(b, lot, random.Random(5101 if lot.s > 0 else 5202))


def mall_bridge(b):
    BRG.mall_bridge(b, random.Random(6100))


def tube_mid(b):
    BRG.tube(b, "mid", K.MID_BR_X[0], K.MID_BR_X[1], K.MID_BR_F, "glass_bridge", False, K.BALC)


def tube_top(b):
    BRG.tube(b, "top", K.TOP_BR_X[0], K.TOP_BR_X[1], K.TOP_BR_F, "glass_shop", True, 0.0)


def belt_link(b, lot):
    BRG.belt_link(b, lot)


def rooftops(b, lot, stage):
    """The four rooftop stages share one random stream: replay them all, keep one."""
    rng = random.Random(_seed(lot, 8100))
    for name, fn in (("podium", ROOF.podium_deck), ("shoulder", ROOF.shoulder_deck), ("lounge", ROOF.lounge),
                     ("roof", ROOF.roof)):
        b.on = (name == stage)
        fn(b, lot, rng)
    b.on = True
    b.no_collision("umbrella", "umbrella_pole", "cabana_drape", "cabana_glow", "lowtable_candle", "table_candle",
                   "bar_bottle", "sofa_cushion", "cabana_cushion")


ZB_SPLIT = PARK.ZB1 - 30.0           # under the B1 slab: below it is basement B2, above it B1


def parking(b, lot, stage):
    rng = random.Random(_seed(lot, 9100))
    PARK.CARS[0] = PARK.SIGNS[0] = 0
    b.on = (stage == "mouths")
    for key in ("W", "E"):
        PARK.mouth(b, lot, PARK.Side(key))
    b.on = (stage in ("b1", "b2"))
    PARK.basements(b, lot, rng)
    b.on = True
    b.no_collision("car_lamp", "car_wheel")
    if stage == "mouths":
        K.log(f"garage mouths: {PARK.SIGNS[0]} lit P faces; the lot pad (gridx_lot_pad) still covers the ramp "
              "wells until twin_b_padcut is run (needs Ryan's OK, not in the order)")


def life(b, lot, stage):
    """stage: "plaza", or the venues behind one side of the podium: "venues_axis", "venues_far", "venues_side"
    (east and west). The plaza and all the venues share one random stream: replay them all, keep one."""
    rng = random.Random(_seed(lot, 7100))
    LIFE.PEOPLE[0] = 0
    b.on = (stage == "plaza")
    LIFE.plaza(b, lot, rng)
    want = {"venues_axis": ("axis",), "venues_far": ("far",), "venues_side": ("E", "W")}.get(stage, ())
    faces = K.lot_faces(lot, K.PX0, K.PX1, K.PV0, K.PV1)
    real = LIFE.venue

    def one(bb, lot_, face, *a, **k):
        bb.on = any(faces[key] == face for key in want)
        real(bb, lot_, face, *a, **k)

    LIFE.venue = one
    try:
        LIFE.venues(b, lot, rng)
    finally:
        LIFE.venue = real
    b.on = True
    _life_tags(b)


def bridge_crowd(b):
    LIFE.PEOPLE[0] = 0
    LIFE.bridge_crowd(b, random.Random(7300))
    _life_tags(b)


def _life_tags(b):
    b.no_collision("person_leg", "person_torso", "person_arm", "person_neck", "person_head", "person_hair",
                   "festoon_bulb", "festoon_wire", "table_candle", "umbrella", "umbrella_pole")


# ------------------------------------------------------------------ the parts, in run order
# name -> (label prefix, folder under City/Twin, (z0, z1), recipe, recipe args, what it builds)
PARTS = {}
ORDER = ["twin_a_clear", "twin_m_materials"]


def _add(name, prefix, folder, zband, fn, args, what):
    prefix = K.ROOT + prefix + "_"
    if name in PARTS or any(p[0] == prefix for p in PARTS.values()):
        raise RuntimeError(f"duplicate part {name} / {prefix}")
    if any(prefix.startswith(o) for o in OLD_PREFIXES):
        raise RuntimeError(f"part prefix {prefix} collides with an old big-script prefix")
    PARTS[name] = (prefix, folder, zband, fn, args, what)
    ORDER.append(name)


POD_BANDS = ((1, 3, "storeys 1-3: the paved lot base, ground floor, shopfronts and doorways, shop unit walls, "
                    "entrance portal, court escalators"),
             (4, 6, "storeys 4-6: mall floors, the fin grid, atrium escalators, lit ceilings"),
             (7, 9, "storeys 7-9: the top two mall floors and the first apartment floor"),
             (10, 12, "storeys 10-12: apartments with recessed balconies"),
             (13, 15, "storeys 13-14 and the roof deck (the floor of storey 15) with its parapet and glass rail"))
TOW_BANDS = ((15, 17, "the shoulder, storeys 15-17 (apartments on the podium roof)"),
             (18, 23, "the shoulder's roof deck and tower storeys 18-23 (apartments)"),
             (24, 29, "tower storeys 24-29 (apartments; the mid bridge's doorway is at 25)"),
             (30, 35, "tower storeys 30-35 (apartments)"),
             (36, 40, "tower storeys 36-40 (apartments)"),
             (41, 46, "tower storeys 41-46 (offices)"),
             (47, 52, "tower storeys 47-52 (offices)"),
             (53, 58, "tower storeys 53-58 (offices)"),
             (59, 63, "tower storeys 59-63 (offices)"),
             (64, 68, "tower storeys 64-65 (offices), the lounge storeys 66-68, the flat roof, its rail, the "
                      "lift overrun"))


def _plan():
    lots = ((K.LOT_N, "n", "N", "north lot (B-N1)"), (K.LOT_S, "s", "S", "south lot (B-S1)"))
    for lot, c, u, where in lots:
        for i, (a, e, what) in enumerate(POD_BANDS):
            band = storeys(None if i == 0 else a, None if i == len(POD_BANDS) - 1 else e)
            _add(f"twin_p_{c}_f{a:02d}_{e:02d}", f"P{u}{a:02d}", f"Podium{u}/f{a:02d}_{e:02d}", band, podium, (lot,),
                 f"podium, {where}, {what}")
    for lot, c, u, where in lots:
        for i, (a, e, what) in enumerate(TOW_BANDS):
            band = storeys(None if i == 0 else a, None if i == len(TOW_BANDS) - 1 else e)
            _add(f"twin_t_{c}_f{a:02d}_{e:02d}", f"T{u}{a:02d}", f"Tower{u}/f{a:02d}_{e:02d}", band, tower, (lot,),
                 f"tower, {where}, {what}")
    whole = (-INF, INF)
    _add("twin_b_mall", "BMALL", "Bridges/Mall", whole, mall_bridge, (),
         "the mall bridge over the AXIS (two decks, storeys 4-5) between the two podiums")
    _add("twin_b_mid", "BMID", "Bridges/Mid", whole, tube_mid, (), "the mid skybridge at storey 25")
    _add("twin_b_top", "BTOP", "Bridges/Top", whole, tube_top, (),
         "the top skybridge at storey 66 between the rooftop lounges")
    for lot, c, u, where in lots:
        _add(f"twin_b_link_{c}", f"BL{u}", f"Bridges/Link{u}", whole, belt_link, (lot,),
             f"the link from mall storey 5 onto the Meridian Belt walkway, {where}")
    for lot, c, u, where in lots:
        for stage, code, what in (("podium", "POD", "the podium roof deck: pool, cabanas, pool bar, loungers, palms"),
                                  ("shoulder", "SH", "the shoulder roof deck: lap pool, cabanas, dining"),
                                  ("lounge", "LG", "the rooftop lounge fit-out, storeys 66-68"),
                                  ("roof", "RF", "the flat roof: " + ("rooftop pool" if lot.s > 0 else "pergola garden")
                                   + ", roof bar, sofas, palms")):
            _add(f"twin_r_{c}_{stage}", f"R{u}{code}", f"Rooftops{u}/{stage}", whole, rooftops, (lot, stage),
                 f"rooftops, {where}, {what}")
    for lot, c, u, where in lots:
        _add(f"twin_g_{c}_b2", f"G{u}B2", f"Parking{u}/B2", (-INF, ZB_SPLIT), parking, (lot, "b2"),
             f"parking, {where}, basement B2: slab, walls, columns, bays, parked cars, the ramp from B1")
        _add(f"twin_g_{c}_b1", f"G{u}B1", f"Parking{u}/B1", (ZB_SPLIT, INF), parking, (lot, "b1"),
             f"parking, {where}, basement B1 on top of B2: slab, walls, columns, bays, parked cars, ceiling")
        _add(f"twin_g_{c}_mouths", f"G{u}M", f"Parking{u}/Mouths", whole, parking, (lot, "mouths"),
             f"parking, {where}, the two garage mouths, their blue P signs and the ramps down to B1")
    for lot, c, u, where in lots:
        _add(f"twin_l_{c}_plaza", f"L{u}PL", f"Life{u}/Plaza", whole, life, (lot, "plaza"),
             f"ground life, {where}, the plaza: terraces, stairs, mirror pools, seating, the court crowd, lights")
        for stage, code, what in (("venues_axis", "VA", "the 8 venues behind the AXIS face, the club rope lines"),
                                  ("venues_far", "VF", "the 5 venues behind the far face"),
                                  ("venues_side", "VS", "the 6 venues behind the east and west faces")):
            _add(f"twin_l_{c}_{stage}", f"L{u}{code}", f"Life{u}/{stage}", whole, life, (lot, stage),
                 f"ground life, {where}, {what}: signs, fit-out, people")
    _add("twin_l_bridge", "LBR", "Life/Bridge", whole, bridge_crowd, (), "the crowd on the mall bridge's lower deck")


_plan()


def build_part(name):
    """Destroy this part's own actors and build it again. Returns (pieces, actors)."""
    prefix, folder, (z0, z1), fn, args, what = PARTS[name]
    K.log(f"{name}: {what}")
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    if not K.M:
        load_materials()
    K.destroy_own(prefix)
    b = Part(prefix, folder, z0, z1)
    fn(b, *args)
    before = K.COUNT.get("actors", 0)
    n = b.flush()
    actors = K.COUNT.get("actors", 0) - before
    K.log(f"{name}: {n} pieces in {actors} actors, labels {prefix}*, folder {b.folder}")
    if n > 3000:
        K.log(f"note: {name} is over 3000 pieces; split it further if it is heavy to run")
    return n, actors


def run_part(script_file):
    """What each small script calls: build the part named after the script and write its log next to it."""
    name = os.path.splitext(os.path.basename(script_file))[0]
    out = None
    try:
        if name not in PARTS:
            raise RuntimeError(f"{name} is not a part in twin_parts.PARTS")
        out = build_part(name)
    except Exception:  # noqa: BLE001
        K.log("ERROR\n" + traceback.format_exc())
    K.write_log(script_file)
    return out
