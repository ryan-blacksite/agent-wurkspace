"""final_arts: Final run (paid only) on The Arts District (job 992 of the office swarm).

SWARM.md job table, row 992, word for word:
"**Paid only.** Final run on The Arts District (district_plan key `arts`): walk every piece in the district and
bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials,
dark spots and bare blocks by editing the district's existing scripts in place, and add `final_arts.py` for any
extra detail. Stay inside the district; never delete a file; never touch the tower or the office"

This script is the `final_arts.py` extra-detail half of that job: it adds nothing the district rows already build,
only a forecourt detail kit that brings bare forecourts up to the photoreal bar. (It edits no existing script and
hides nothing: the district scripts stay exactly as the PC runs them.)

What it builds (label prefix finartsx_, folder City/Final/Arts; engine shapes instanced at run time the way
out_west.py does it, existing materials only, no new assets). On the Arts District blocks
(district_plan.theme_blocks("arts"): outskirts_plan "west", cols E/F/G x rows N2/N1/S1/S2/S3), one kit per block,
each piece clearance-checked and claimed, skipped and logged when the spot is taken:
- two gallery banner masts: a 9 m black mast on a stone base with a brass collar, a linen banner in a district
  colour, an uplight lens at its foot; one mast carries the block's invented show title in lit text 2 cm off
  the banner face, so no lettering runs through a bar or a hem.
- a planter trio: three round stone drums with soil and layered leafy shrubs (flattened overlapping clusters in
  two greens, never balls), one uplight lens between them.
- a stone bench with a litter bin beside it and one warm point light above it (no shadows).
- three bollard lights with warm lens caps along the forecourt edge.
One point light per block at most. No people, no real brands; whites, greys, glass, black metal and brass, colour
only in fabric, planting and the lit titles.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with finartsx_, and nothing else. It never
  moves, rotates, rescales, re-materials, hides or edits any existing actor. Its "Removes" is nothing, and its hide
  list is empty: it hides nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint and full height) and
  claimed after. A spot with no ground, with ground varying more than outskirts_plan.SLOPE_BUILD under a pad, or in
  the way is skipped and logged. Every pad top sits Z_STEP above the highest ground under it; every piece stands on
  its pad or on the ground traced under it; no two surfaces share a height over the same ground.
- Stays inside the Arts District blocks, inset INSET (300 cm) inside every block line, so job 34's streets,
  sidewalks, kerbs and lamps and the tram line on the outer edge road stay clear.
- A block whose kit fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after jobs 37 out_west, 82 arts_infill, 89 arts_life, 273 hang_arts):
    py "Scripts/final_arts.py"
Log: final_arts.txt next to this script.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "finartsx_"
FOLDER = "City/Final/Arts"
THEME = "arts"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "pad": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "lit_panel": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "lens": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_sage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "linen_blush": ["/Game/Art/Gallery/Materials/MI_Linen_blush", "/Game/Art/Gallery/Materials/MI_Linen_chalk"],
}

# Invented show titles only (never a real gallery, brand or artist).
TITLES = ["LIGHT / MATTER", "WHITE ROOM 9", "FORM & FIELD", "THE LINEN HOURS", "GLASS HARVEST",
          "QUIET MONUMENTS", "NINE PALE STUDIES", "THE PAPER GARDEN", "SALT & CEDAR", "ROOMS OF AIR",
          "THE LONG VITRINE", "COLOUR AT DUSK", "VESSELS & VEILS", "THE NORTH ATRIUM", "FOLD AFTER FOLD"]
BANNERS = ["linen_chalk", "linen_sage", "linen_teal", "linen_navy", "linen_blush"]

INSET = 300.0        # kits stay this far inside every block line (streets, sidewalks and the tram stay clear)
RIM = 60.0           # a pad runs this far past its footprint on every side (cm)
Z_STEP = 20.0        # a pad top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0  # a pad starts this far under the lowest ground, so nothing floats (cm)

LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "lens")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground, lots, pads
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_pad(clear, cx, cy, w, d, h, yaw, what):
    """A w x d pad site turned yaw at (cx, cy): ground varying by no more than OP.SLOPE_BUILD and nothing in the
    way from under the lowest ground to h above the pad top. None (logged) if the spot fails."""
    gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
    if gs is None:
        log(f"skip {what}: no ground")
        return None
    mn, mx = gs
    if mx - mn > OP.SLOPE_BUILD:
        log(f"skip {what}: ground varies more than {OP.SLOPE_BUILD:.0f} cm")
        return None
    base = mx + Z_STEP
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
    if why is not None:
        log(f"skip {what}: blocked by {why}")
        return None
    return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h, "yaw": yaw}


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def pad(f, s):
    """A low stone pad from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("pad", "pad", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("pad_edge", "plinth", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


# ------------------------------------------------------------------ the kit
def build_mast(b, clear, rng, f, lx, ly, banner_mk, title=None):
    """A 9 m gallery banner mast: stone base, black pole, brass collar, linen banner, uplight lens; optionally the
    block's invented show title in lit text 2 cm off the banner face."""
    s = find_pad(clear, *f.world(lx, ly), 260.0, 260.0, 980.0, f.yaw, f"banner mast {lx:.0f},{ly:.0f}")
    if s is None:
        return False
    mf = site_frame(b, s)
    pad(mf, s)
    mf.box("mast_base", "stone", 0.0, 0.0, 0.0, 90.0, 120.0, 120.0)
    mf.box("mast_base_cap", "plinth", 0.0, 0.0, 88.0, 98.0, 132.0, 132.0)
    mf.cyl("mast_pole", "black", 0.0, 0.0, 98.0, 900.0, 9.0)
    mf.cyl("mast_collar", "brass", 0.0, 0.0, 640.0, 668.0, 12.0)
    mf.cyl("mast_finial", "brass", 0.0, 0.0, 896.0, 928.0, 6.0)
    arm = mf.sub(0.0, 0.0, 90.0)
    arm.box("mast_arm", "black", 0.0, 104.0, 846.0, 860.0, 8.0, 208.0)
    ban = arm.sub(0.0, 104.0)
    ban.box("mast_banner", banner_mk, 0.0, 0.0, 480.0, 840.0, 6.0, 190.0)
    ban.box("mast_banner_hem", "black", 0.0, 0.0, 470.0, 482.0, 8.0, 198.0)
    ban.box("mast_banner_head", "black", 0.0, 0.0, 838.0, 850.0, 8.0, 198.0)
    mf.box("mast_lens", "lens", 90.0, 0.0, 96.0, 106.0, 22.0, 22.0)
    if title:
        # 2 cm off the banner face, well clear of the hem and head bars, so no lettering runs through a bar.
        ban.box("mast_title_back", "lit_panel", 4.5, 0.0, 560.0, 760.0, 1.5, 150.0)
        tx, ty = ban.world(6.5, 0.0)
        b.text("mast_title", title, tx, ty, ban.oz + 660.0, ban.yaw, 44.0, (250, 248, 240))
        bump("titles")
    claim_site(clear, s, 20.0)
    bump("masts")
    return True


def shrub(f, rng, lx, ly, z0, size, leaf="leaf"):
    """A leafy shrub: layered flattened clusters with gaps, never a ball."""
    f.cyl("shrub_stem", "bark", lx, ly, z0 - 20.0, z0 + size * 0.5, 5.0 + size * 0.02)
    crown = size * 0.42
    for i in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.1, 0.5) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + size * rng.uniform(0.55, 0.95)
        s = crown * rng.uniform(0.45, 0.7)
        mk = leaf if i % 2 == 0 else "leaf2"
        f.ell("shrub_leaf", mk, lx + dx, ly + dy, zc, s, s * rng.uniform(0.8, 1.1), s * 0.62, yaw=a)
    f.ell("shrub_leaf", leaf, lx, ly, z0 + size, crown * 0.6, crown * 0.6, crown * 0.4)


def build_planters(b, clear, rng, f, lx, ly):
    """Three round stone drums with soil and leafy shrubs, one uplight lens between them."""
    s = find_pad(clear, *f.world(lx, ly), 560.0, 300.0, 320.0, f.yaw, f"planters {lx:.0f},{ly:.0f}")
    if s is None:
        return False
    pf = site_frame(b, s)
    pad(pf, s)
    for i, dx in enumerate((-190.0, 0.0, 190.0)):
        pf.cyl("planter_drum", "planter", dx, 0.0, 0.0, 62.0, 95.0)
        pf.cyl("planter_rim", "stone", dx, 0.0, 60.0, 70.0, 99.0)
        pf.cyl("planter_soil", "soil", dx, 0.0, 58.0, 64.0, 88.0)
        shrub(pf, rng, dx, 0.0, 64.0, 150.0 + (i % 2) * 30.0)
    pf.box("planter_lens", "lens", 0.0, 150.0, 0.0, 8.0, 22.0, 22.0)
    claim_site(clear, s, 20.0)
    bump("planter trios")
    return True


def build_bench(b, clear, rng, f, lx, ly):
    """A stone bench with a litter bin beside it and one warm point light above (no shadows)."""
    s = find_pad(clear, *f.world(lx, ly), 420.0, 220.0, 420.0, f.yaw, f"bench {lx:.0f},{ly:.0f}")
    if s is None:
        return False
    bf = site_frame(b, s)
    pad(bf, s)
    for dy in (-70.0, 70.0):
        bf.box("bench_leg", "stone", 0.0, dy, 0.0, 46.0, 150.0, 24.0)
    bf.box("bench_seat", "stone", 0.0, 0.0, 44.0, 56.0, 170.0, 190.0)
    bf.box("bench_back", "stone", -80.0, 0.0, 54.0, 130.0, 14.0, 190.0)
    bf.cyl("bench_bin", "black", 150.0, 0.0, 0.0, 95.0, 32.0)
    bf.cyl("bench_bin_rim", "brass", 150.0, 0.0, 93.0, 101.0, 34.0)
    b.light("bench_light", *bf.world(0.0, 0.0), bf.oz + 380.0, 600.0, 900.0)
    claim_site(clear, s, 20.0)
    bump("benches")
    return True


def build_bollards(b, clear, rng, f, lx, ly):
    """Three bollard lights with warm lens caps along the forecourt edge."""
    s = find_pad(clear, *f.world(lx, ly), 560.0, 160.0, 130.0, f.yaw, f"bollards {lx:.0f},{ly:.0f}")
    if s is None:
        return False
    bf = site_frame(b, s)
    pad(bf, s)
    for dx in (-190.0, 0.0, 190.0):
        bf.cyl("bollard_post", "black", dx, 0.0, 0.0, 92.0, 11.0)
        bf.cyl("bollard_cap", "lens", dx, 0.0, 90.0, 102.0, 12.0)
        bf.box("bollard_foot", "plinth", dx, 0.0, -2.0, 6.0, 30.0, 30.0)
    claim_site(clear, s, 20.0)
    bump("bollard rows")
    return True


# ------------------------------------------------------------------ blocks
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """Every block faces the district's middle along the longer of the two axes (as out_west does)."""
    cx, cy = block_centre(block)
    mx, my = DP.DISTRICTS[THEME]["centre"]
    dx, dy = mx - cx, my - cy
    if abs(dx) < 1000.0 and abs(dy) < 1000.0:
        return 0.0
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def kit_spots(block):
    """Candidate forecourt spots: the front band of the block, inset INSET inside every block line."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    yaw = front_yaw(block)
    half = 4500.0 - INSET
    # local (forward, left) candidates in the front half; tried in order, first clear one wins per piece.
    return Frame(None, cx, cy, 0.0, yaw), half


def build_block(b, clear, rng, block, title, banner_mk):
    f0, half = kit_spots(block)
    got = 0
    # banner masts: a pair flanking the forecourt, the east one carrying the block's show title.
    for i, (lx, ly) in enumerate([(half - 300.0, -900.0), (half - 300.0, 900.0)]):
        f = Frame(None, *f0.world(0.0, 0.0), 0.0, f0.yaw)
        ok = build_mast(b, clear, rng, f, lx, ly, banner_mk, title if i == 0 else None)
        got += ok
    # planter trio, bench and bollards step back from the masts toward the block middle.
    for builder, spots in (
        (lambda bb, cc, rr, ff, lx, ly: build_planters(bb, cc, rr, ff, lx, ly),
         [(half - 1400.0, -1400.0), (half - 1400.0, 1400.0), (half - 1400.0, 0.0)]),
        (lambda bb, cc, rr, ff, lx, ly: build_bench(bb, cc, rr, ff, lx, ly),
         [(half - 2400.0, 700.0), (half - 2400.0, -700.0), (half - 2400.0, 0.0)]),
        (lambda bb, cc, rr, ff, lx, ly: build_bollards(bb, cc, rr, ff, lx, ly),
         [(half - 800.0, 0.0), (half - 800.0, -1800.0), (half - 800.0, 1800.0)]),
    ):
        for lx, ly in spots:
            f = Frame(None, *f0.world(0.0, 0.0), 0.0, f0.yaw)
            if builder(b, clear, rng, f, lx, ly):
                got += 1
                break
    return got


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    titles = list(TITLES)
    random.Random(OP.seed(THEME + "-final-titles")).shuffle(titles)
    banners = list(BANNERS)
    random.Random(OP.seed(THEME + "-final-banners")).shuffle(banners)
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for n, block in enumerate(blocks):
        rng = random.Random(OP.seed(block + "-final"))
        local = Batch()
        try:
            got = build_block(local, clear, rng, block, titles[n % len(titles)], banners[n % len(banners)])
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if got:
            batch.merge(local)
            bump("blocks built")
            log(f"kit on {block}: {got} pieces placed")
        else:
            SKIPPED.append(block)
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
