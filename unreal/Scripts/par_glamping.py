"""par_glamping: luxury glamping on the far coast (job 401).

SWARM.md job table, row 401, word for word:
"| 401 | `par_glamping` | Luxury glamping on the far coast: safari tents on decks, fire pits, hammocks, a lantern-lit bar tent, a path down to the beach | `pglx_` | `City/Paradise/Glamping` |  | open |"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

SWARM.md, "### Water and Vegas touches (396-405, Dec 13): add-only", word for word (the part that
governs this job): "Still Ryan's utopia rule, in new places only. Additions only, your own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)` (on the
water's surface for 397's platforms), and where that finds nothing usable, skip the spot and log
it. Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower
or inside another job's footprint; skip and log instead. 396, 397, 398 and 401 stay off the River
Walk keep-out (`rw_keepout.py`), shipping lanes, the port piers and the marina berths, and never
cut a beach built by 318-323 or a pier from 392. ... Every RULES.md pass holds (bug pass, cleanup
pass, photoreal bar, cross-check by another AI family)."

What it builds (label prefix pglx_, folder City/Paradise/Glamping; engine shapes and existing
materials only, no new assets): up to 2 luxury glamping camps on the far-coast hills. Each camp is
a complete place to hang out: five safari tents on wooden post decks (A-frame canvas roofs, half
walls, verandas with railings, a dressed bed and a hanging lantern inside), a big lantern-lit bar
tent (counter, stools, lit back bar with bottles, pendants, a BAR sign), a fire-pit lounge (stone
ring, embers, log benches, a sofa, festoon lights), three hammocks, a lit entrance sign with an
invented name, palms and planters, a lantern-lit stone path down toward the water ending in a small
view deck with loungers and an umbrella, and warm shadowless night lights.

Where (found at run time, nothing guessed in advance): the far-coast terrain ring (the polar grid
tower_city_bay.py coast() builds, 41 km out and beyond). Each heading from -40 to 180 deg, except
within 26 deg of the ship-channel heading (city_ocean.py HC 40 deg: the shipping lane and job
322's coves), is marched outward from 38 km until traced ground comes out of the bay water; the
camp centre sits 55 m inland of that waterline, facing the water (toward the tower). A candidate
passes only with: River Walk keep-out clear at its centre and corners (rw_keepout.py), outside the
port box, dry traced ground at every footprint sample, ground range under 9 m, every sample at
least 1.5 m over the water, a beach reachable by a short path from its front edge, and clear
city_clear.Clearance boxes over the camp and its beach path (which also keeps it off the 318-323
beaches, the 392 pier, the coast villages and every other job's footprint). Built camps keep 12 km
apart; failures are logged and skipped.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pglx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. All materials and assets are checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that
  site and claimed afterwards (allow_water=True, the beach_far_coast.py precedent: far-coast dry
  land sits inside city_clear's coarse bay-water plan rectangles; the dry-ground sampling above is
  the real water guard). Every deck top comes from traced ground only, never a guessed height, and
  every structure stands on its own sampled patch so nothing floats or sinks.
- No people, no real brands, invented names only, no browns on furniture (teak decks are structure;
  cushions and cloth are cream, navy, sage and grey). Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_glamping.py"
Log: par_glamping.txt next to this script. Safe to re-run (destroys only pglx_ first).
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pglx_"
FOLDER = "City/Paradise/Glamping"

WATER_Z = -3750.0
HC = 40.0                      # ship-channel heading, degrees (city_ocean.py)
CHANNEL_EXCL = 26.0            # deg around HC excluded on the spokes (12 cut + 10 falloff + margin)
HEADINGS = [float(h) for h in range(-40, 181, 10)
            if abs((h - HC + 180.0) % 360.0 - 180.0) >= CHANNEL_EXCL]
R_MARCH0, R_MARCH1, R_STEP = 38000.0, 72000.0, 1000.0
CAMP_INLAND = 5500.0           # camp centre this far inland of the marched waterline
LX0, LX1 = -2600.0, 2600.0     # camp footprint along the view (+lx faces the water)
LYH = 3600.0                   # camp footprint half-width along the shore
MAX_RANGE = 900.0              # max traced-ground range under a camp the post decks can step into
MIN_ABOVE = 150.0              # every sample must stand this far over the water
MAXB = 2                       # at most two camps; the brief is one glamping place, two if the coast allows
MIN_SPACING = 12000.0          # cm between built camp centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km
PATH_REACH = 6000.0            # beach path samples this far past the front edge

NAMES = ["DUNE & CANVAS", "FAR COAST CAMP", "SABLE TENT CLUB",
         "MOONBAY GLAMP", "KAI HALA CAMP", "PALM SHADE CAMP"]

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). All paths below were checked under
# unreal/Content on this branch.
MATS = {
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "sage": ["/Game/City/StreetLife/M_Lifex_UmbSage"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teak": ["/Game/City/StreetLife/M_Lifex_Teak"],
    "wooddark": ["/Game/City/StreetLife/M_Lifex_WoodDark"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black"],
    "rattan": ["/Game/City/StreetLife/M_Lifex_Rattan"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "glass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only; a key with nothing loadable stops the run before any destroy."""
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
    for path in (PALM, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm and text material present")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pglx_ actor to clean up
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "sign", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def rodw(self, label, mk, ax, ay, az, bx, by, bz, r):
        """A thin cylinder from world point a to world point b (guy ropes, cords)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, ln, r, yaw, pitch, 0.0)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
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
    """A local frame: lx forward (toward the water view), ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def palm(self, label, lx, ly, z, s=0.9):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None,
                    xform(x, y, z, self.yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ sites
def find_shore(clear, heading):
    """March outward along heading from inside the bay; return the first dry radius after water."""
    r = math.radians(heading)
    seen_wet = False
    rr = R_MARCH0
    while rr <= R_MARCH1:
        z = clear.ground(rr * math.cos(r), rr * math.sin(r))
        wet = z is None or z <= WATER_Z + 60.0
        if wet:
            seen_wet = True
        elif seen_wet:
            return rr
        rr += R_STEP
    return None


def sample_grid(clear, ox, oy, yaw, lx0, lx1, ly0, ly1, nx=7, ny=7):
    """Ground z at an nx by ny grid over a local rect; returns (zs, misses). Water counts as a miss."""
    zs, misses = [], 0
    for i in range(nx):
        lx = lx0 + (lx1 - lx0) * i / max(1, nx - 1)
        for j in range(ny):
            ly = ly0 + (ly1 - ly0) * j / max(1, ny - 1)
            x, y = rel(ox, oy, yaw, lx, ly)
            z = clear.ground(x, y)
            if z is None or z <= WATER_Z + 60.0:
                misses += 1
            else:
                zs.append(z)
    return zs, misses


def patch_top(clear, f, cx, cy, hx, hy, lift=45.0, sink=80.0, what=""):
    """A level deck top over a structure patch: (top, zlo) from traced ground, or None on water/gaps."""
    zs, misses = sample_grid(clear, f.ox, f.oy, f.yaw, cx - hx, cx + hx, cy - hy, cy + hy, 3, 3)
    if misses:
        log(f"skip {what}: {misses}/9 patch samples water or no ground")
        return None
    return max(zs) + lift, min(zs) - sink


def ground_at(clear, f, lx, ly):
    """Traced ground under a camp-local point, or None on water/gaps."""
    x, y = f.world(lx, ly)
    z = clear.ground(x, y)
    if z is None or z <= WATER_Z + 60.0:
        return None
    return z


def world_aabb(ox, oy, yaw, lx0, lx1, ly0, ly1):
    """World axis-aligned bounds of a rotated rect (for the clearance box)."""
    xs, ys = [], []
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            x, y = rel(ox, oy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


# ------------------------------------------------------------------ builders
def railing_run(g, tag, x0, y0, x1, y1, top):
    """Posts and two rails along a straight run in a sub-frame (top = deck top)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 10.0:
        return
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    n = max(1, int(math.ceil(ln / 150.0)))
    for i in range(n + 1):
        t = i / float(n)
        g.cyl(f"{tag}_post", "blackmetal", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
              top, top + 95.0, 5.0)
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    g.box(f"{tag}_rail_hi", "wooddark", mx, my, top + 92.0, top + 100.0, ln + 8.0, 7.0, yaw=ang)
    g.box(f"{tag}_rail_mid", "wooddark", mx, my, top + 50.0, top + 56.0, ln + 8.0, 6.0, yaw=ang)


def deck_platform(f, tag, cx, cy, w, d, top, zlo, yaw=0.0, rails=True):
    """A teak post deck: posts to the ground, a wood skirt, a plank-grooved slab, front steps."""
    g = f.sub(cx, cy, yaw)
    for px in (-(w / 2 - 50.0), 0.0, w / 2 - 50.0):
        for py in (-(d / 2 - 50.0), d / 2 - 50.0):
            g.cyl(f"{tag}_post", "wooddark", px, py, zlo, top - 18.0, 12.0)
    g.box(f"{tag}_skirt_f", "wooddark", w / 2 - 7.0, 0.0, zlo, top - 18.0, 14.0, d)
    g.box(f"{tag}_skirt_b", "wooddark", -(w / 2 - 7.0), 0.0, zlo, top - 18.0, 14.0, d)
    g.box(f"{tag}_skirt_l", "wooddark", 0.0, d / 2 - 7.0, zlo, top - 18.0, w - 28.0, 14.0)
    g.box(f"{tag}_skirt_r", "wooddark", 0.0, -(d / 2 - 7.0), zlo, top - 18.0, w - 28.0, 14.0)
    g.box(f"{tag}_deck", "teak", 0.0, 0.0, top - 18.0, top, w, d)
    n = max(1, int(w / 95.0))
    for i in range(n):
        g.box(f"{tag}_groove", "wooddark", -w / 2 + 47.0 + i * 95.0, 0.0,
              top - 1.0, top + 2.0, 4.0, d - 30.0)
    g.box(f"{tag}_step1", "wooddark", w / 2 + 35.0, 0.0, top - 48.0, top - 23.0, 70.0, 240.0)
    g.box(f"{tag}_step2", "wooddark", w / 2 + 100.0, 0.0, top - 73.0, top - 48.0, 70.0, 240.0)
    if rails:
        railing_run(g, tag, -w / 2 + 8.0, d / 2 - 8.0, w / 2 - 8.0, d / 2 - 8.0, top)
        railing_run(g, tag, -w / 2 + 8.0, -(d / 2 - 8.0), w / 2 - 8.0, -(d / 2 - 8.0), top)
        railing_run(g, tag, -w / 2 + 8.0, -(d / 2 - 8.0), -w / 2 + 8.0, d / 2 - 8.0, top)
    bump("decks")


def safari_tent(f, tag, cx, cy, top, zlo, yaw=0.0, w=600.0, l=700.0, e_h=170.0, r_h=390.0):
    """A safari tent on its own deck: A-frame canvas roof, half walls, veranda, dressed bed, lantern."""
    dw, dd = l + 420.0, w + 220.0
    deck_platform(f, tag, cx, cy, dw, dd, top, zlo, yaw, rails=True)
    g = f.sub(cx, cy, yaw)
    eave, ridge = top + e_h, top + r_h
    half = w / 2
    run = half - 6.0
    rise = r_h - e_h
    plen = math.sqrt(run * run + rise * rise)
    ang = math.degrees(math.atan2(rise, run))
    for sx in (-1.0, 1.0):
        for px in (-(l / 2 - 30.0), l / 2 - 30.0):
            g.cyl(f"{tag}_pole", "blackmetal", px, sx * (half - 6.0), top, eave + 6.0, 7.0)
    for sgn, rl in ((1.0, -ang), (-1.0, ang)):
        g.box(f"{tag}_roof", "cream", 0.0, sgn * run / 2.0, eave + rise / 2.0 - 4.0,
              eave + rise / 2.0 + 4.0, l + 90.0, plen + 26.0, roll=rl)
    g.box(f"{tag}_ridge", "navy", 0.0, 0.0, ridge - 2.0, ridge + 10.0, l + 110.0, 26.0)
    g.box(f"{tag}_beam", "wooddark", 0.0, 0.0, ridge - 26.0, ridge - 8.0, l + 170.0, 15.0)
    g.ell(f"{tag}_finial", "brass", l / 2 + 85.0, 0.0, ridge - 17.0, 12.0, 12.0, 12.0)
    g.box(f"{tag}_backwall", "cream", -(l / 2 + 4.0), 0.0, top - 3.0, eave, 14.0, w - 20.0)
    g.box(f"{tag}_backband", "navy", -(l / 2 + 4.0), 0.0, top - 3.0, top + 40.0, 16.0, w - 20.0)
    for gi in range(5):
        gz0 = eave - 3.0 + gi * (rise + 9.0) / 5.0
        gz1 = eave - 3.0 + (gi + 1) * (rise + 9.0) / 5.0
        g.box(f"{tag}_gable", "cream", -(l / 2 + 4.0), 0.0, gz0, gz1, 14.0, (w - 20.0) * (1.0 - gi * 0.19))
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_sidewall", "cream", 0.0, sgn * (half - 2.0), top - 3.0, top + 95.0, l - 20.0, 12.0)
        g.box(f"{tag}_sidecap", "wooddark", 0.0, sgn * (half - 2.0), top + 95.0, top + 103.0, l - 20.0, 20.0)
        g.rod(f"{tag}_flap", "sage", l / 2 - 30.0, sgn * (half - 130.0), eave - 32.0, 250.0, 15.0, roll=90.0)
    # ropes from the eave corners down to the deck corners (platform tents tie to the deck)
    for ex, sx in ((l / 2 - 30.0, 1.0), (-(l / 2 - 30.0), 1.0),
                   (l / 2 - 30.0, -1.0), (-(l / 2 - 30.0), -1.0)):
        ax, ay = g.world(ex, sx * (half - 6.0))
        bx, by = g.world(ex + (60.0 if ex > 0 else -60.0), sx * (dd / 2 - 20.0))
        f.b.rodw(f"{tag}_rope", "darkmetal", ax, ay, eave - 6.0, bx, by, top + 4.0, 2.0)
        bump("ropes")
    # dressed bed inside, head at the back wall
    g.box(f"{tag}_bedbase", "wooddark", -60.0, 0.0, top, top + 38.0, 340.0, 200.0)
    g.box(f"{tag}_mattress", "cream", -60.0, 0.0, top + 35.0, top + 57.0, 330.0, 190.0)
    g.box(f"{tag}_blanket", "navy", 55.0, 0.0, top + 54.0, top + 64.0, 170.0, 194.0)
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_pillow", "cream", -195.0, sgn * 48.0, top + 57.0, top + 75.0, 62.0, 82.0)
    g.box(f"{tag}_rug", "rattan", 60.0, 0.0, top + 0.6, top + 3.6, 420.0, 300.0)
    # hanging lantern under the ridge
    g.cyl(f"{tag}_cord", "black", 80.0, 0.0, ridge - 82.0, ridge - 12.0, 2.0)
    g.ell(f"{tag}_lantern", "bulb", 80.0, 0.0, ridge - 94.0, 10.0, 10.0, 10.0)
    g.box(f"{tag}_lantern_glow", "glow", 80.0, 0.0, ridge - 108.0, ridge - 80.0, 26.0, 26.0)
    bump("tents")


def bar_tent(f, tag, cx, cy, top, zlo, yaw=0.0):
    """The lantern-lit bar tent: big A-frame, counter, stools, lit back bar, pendants, BAR sign."""
    w, l, e_h, r_h = 900.0, 1000.0, 220.0, 460.0
    deck_platform(f, tag, cx, cy, l + 420.0, w + 240.0, top, zlo, yaw, rails=True)
    g = f.sub(cx, cy, yaw)
    eave, ridge = top + e_h, top + r_h
    half = w / 2
    run = half - 6.0
    rise = r_h - e_h
    plen = math.sqrt(run * run + rise * rise)
    ang = math.degrees(math.atan2(rise, run))
    for sx in (-1.0, 1.0):
        for px in (-(l / 2 - 30.0), 0.0, l / 2 - 30.0):
            g.cyl(f"{tag}_pole", "blackmetal", px, sx * (half - 6.0), top, eave + 6.0, 8.0)
    for sgn, rl in ((1.0, -ang), (-1.0, ang)):
        g.box(f"{tag}_roof", "cream", 0.0, sgn * run / 2.0, eave + rise / 2.0 - 5.0,
              eave + rise / 2.0 + 5.0, l + 120.0, plen + 30.0, roll=rl)
    g.box(f"{tag}_ridge", "navy", 0.0, 0.0, ridge - 2.0, ridge + 12.0, l + 140.0, 30.0)
    g.box(f"{tag}_backwall", "sage", -(l / 2 + 4.0), 0.0, top - 3.0, eave, 14.0, w - 20.0)
    for gi in range(5):
        gz0 = eave - 3.0 + gi * (rise + 9.0) / 5.0
        gz1 = eave - 3.0 + (gi + 1) * (rise + 9.0) / 5.0
        g.box(f"{tag}_gable", "sage", -(l / 2 + 4.0), 0.0, gz0, gz1, 14.0, (w - 20.0) * (1.0 - gi * 0.19))
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_sidewall", "cream", 0.0, sgn * (half - 2.0), top - 3.0, top + 110.0, l - 20.0, 12.0)
        g.box(f"{tag}_sidecap", "wooddark", 0.0, sgn * (half - 2.0), top + 110.0, top + 118.0, l - 20.0, 20.0)
    # counter near the front, stools facing it
    ccx = l / 2 - 200.0
    g.box(f"{tag}_counter", "blackmetal", ccx, 0.0, top - 3.0, top + 104.0, 90.0, 520.0)
    g.box(f"{tag}_ctop", "stonelight", ccx, 0.0, top + 101.0, top + 113.0, 106.0, 540.0)
    g.rod(f"{tag}_footrail", "brass", ccx + 48.0, 0.0, top + 26.0, 480.0, 3.0, roll=90.0)
    for i in range(4):
        ly = -195.0 + i * 130.0
        g.cyl(f"{tag}_stoolseat", "navy", ccx + 150.0, ly, top + 72.0, top + 80.0, 21.0)
        g.cyl(f"{tag}_stoolpost", "blackmetal", ccx + 150.0, ly, top + 8.0, top + 72.0, 3.5)
        g.cyl(f"{tag}_stoolfoot", "blackmetal", ccx + 150.0, ly, top, top + 8.0, 20.0)
    # back bar: cabinet, shelves with lit bottles, glow strip under the top shelf
    bbx = -(l / 2 - 130.0)
    g.box(f"{tag}_bb_cab", "wooddark", bbx, 0.0, top - 3.0, top + 92.0, 60.0, 480.0)
    g.box(f"{tag}_bb_top", "stonelight", bbx, 0.0, top + 89.0, top + 97.0, 70.0, 490.0)
    for zi in range(3):
        z = top + 150.0 + zi * 50.0
        g.box(f"{tag}_bb_shelf", "wooddark", bbx + 34.0, 0.0, z, z + 6.0, 44.0, 440.0)
        for j in range(8):
            mk = ("bulb", "warm", "glass")[(j + zi) % 3]
            g.cyl(f"{tag}_bottle", mk, bbx + 34.0, -192.0 + j * 55.0, z + 6.0, z + 34.0, 5.0)
    g.box(f"{tag}_bb_glow", "glow", bbx + 54.0, 0.0, top + 244.0, top + 250.0, 8.0, 440.0)
    # pendant bulbs under the ridge
    for px in (-(l / 2 - 200.0), 0.0, l / 2 - 200.0):
        g.cyl(f"{tag}_pendcord", "black", px, 0.0, ridge - 90.0, ridge - 14.0, 2.0)
        g.ell(f"{tag}_pendbulb", "bulb", px, 0.0, ridge - 102.0, 11.0, 11.0, 11.0)
        g.box(f"{tag}_pendshade", "blackmetal", px, 0.0, ridge - 96.0, ridge - 88.0, 64.0, 64.0)
    # BAR sign outside the front on its own posts, facing the beach (+lx)
    for sgn in (-1.0, 1.0):
        g.cyl(f"{tag}_signpost", "blackmetal", l / 2 + 95.0, sgn * 150.0, top, top + 264.0, 6.0)
    g.box(f"{tag}_signboard", "navy", l / 2 + 95.0, 0.0, top + 258.0, top + 330.0, 10.0, 360.0)
    g.text(f"{tag}_bar_sign", "BAR", l / 2 + 102.0, 0.0, top + 294.0, 40.0, (255, 214, 160))
    g.light(f"{tag}_bar_light", 0.0, 0.0, ridge - 40.0, 2200.0, 2800.0)
    bump("bars")


def fire_lounge(clear, f, tag, cx, cy):
    """A fire-pit lounge: stone pad, ringed fire with embers and logs, log benches, a sofa, festoons."""
    got = patch_top(clear, f, cx, cy, 750.0, 750.0, lift=30.0, sink=90.0, what=f"{tag} fire")
    if got is None:
        return None
    top, _zlo = got
    g = f.sub(cx, cy, 0.0)
    g.cyl(f"{tag}_pad", "stonedark", 0.0, 0.0, top - 90.0, top, 520.0)
    g.cyl(f"{tag}_padedge", "stone", 0.0, 0.0, top - 90.0, top - 28.0, 535.0)
    for i in range(10):
        a = math.radians(i * 36.0 + 8.0)
        g.boxc(f"{tag}_ringstone", "stone", 118.0 * math.cos(a), 118.0 * math.sin(a), top + 12.0,
               46.0, 30.0, 26.0, yaw=math.degrees(a) + 90.0)
    g.cyl(f"{tag}_coal", "soil", 0.0, 0.0, top - 2.0, top + 10.0, 95.0)
    for i in range(5):
        a = math.radians(i * 72.0 + 20.0)
        g.boxc(f"{tag}_ember", "bulb" if i % 2 else "warm", 45.0 * math.cos(a), 45.0 * math.sin(a),
               top + 12.0, 26.0, 18.0, 12.0, yaw=math.degrees(a))
    for a in (15.0, 75.0, 135.0):
        gg = g.sub(0.0, 0.0, a)
        gg.rod(f"{tag}_log", "wooddark", 0.0, 0.0, top + 22.0, 190.0, 11.0, pitch=90.0)
    g.box(f"{tag}_flame1", "glow", 0.0, 0.0, top + 7.0, top + 60.0, 30.0, 30.0)
    g.box(f"{tag}_flame2", "warm", 8.0, -6.0, top + 7.0, top + 44.0, 18.0, 18.0)
    for ba in (90.0, 210.0, 330.0):
        gg = g.sub(0.0, 0.0, ba)
        gg.rod(f"{tag}_bench", "wooddark", 300.0, 0.0, top + 32.0, 250.0, 26.0, yaw=90.0, pitch=90.0)
        for se in (-90.0, 90.0):
            gg.box(f"{tag}_benchleg", "wooddark", 300.0, se, top - 3.0, top + 21.0, 30.0, 30.0)
        bump("benches")
    # a small two-seat sofa facing the fire from the water side
    sg = g.sub(420.0, 0.0, 180.0)
    sg.box(f"{tag}_sofa_base", "blackmetal", 0.0, 0.0, top - 3.0, top + 38.0, 80.0, 210.0)
    sg.box(f"{tag}_sofa_back", "blackmetal", -37.0, 0.0, top + 38.0, top + 85.0, 14.0, 210.0)
    sg.box(f"{tag}_sofa_seat", "cream", 2.0, 0.0, top + 35.0, top + 54.0, 70.0, 196.0)
    sg.box(f"{tag}_sofa_cush", "sage", -26.0, 0.0, top + 51.0, top + 80.0, 12.0, 180.0, pitch=-10.0)
    bump("sofas")
    corners = [(cx - 700.0, cy - 700.0), (cx - 700.0, cy + 700.0),
               (cx + 700.0, cy + 700.0), (cx + 700.0, cy - 700.0)]
    festoon_run(clear, f, f"{tag}fest_", corners, closed=True)
    g.light(f"{tag}_fire_light", 0.0, 0.0, top + 190.0, 1500.0, 2200.0, rgb=(255, 150, 80))
    bump("firepits")
    return top


def festoon_run(clear, f, tag, corners, closed=True):
    """Dark poles on traced ground at corners, with sagging lit wires between consecutive pairs."""
    bases = []
    for (lx, ly) in corners:
        gz = ground_at(clear, f, lx, ly)
        if gz is None:
            log(f"skip {tag} festoon: corner ({lx:.0f}, {ly:.0f}) water or no ground")
            return False
        bases.append(gz)
    tops = []
    for ((lx, ly), gz) in zip(corners, bases):
        f.box(f"{tag}_pole_base", "blackmetal", lx, ly, gz, gz + 10.0, 30.0, 30.0)
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, gz, gz + 320.0, 5.0)
        f.box(f"{tag}_pole_cap", "bulb", lx, ly, gz + 320.0, gz + 328.0, 11.0, 11.0)
        tops.append((lx, ly, gz + 315.0))
        bump("string_poles")
    pairs = [(tops[i], tops[(i + 1) % len(tops)]) for i in range(len(tops))]
    if not closed:
        pairs = pairs[:-1]
    for pi, (p0, p1) in enumerate(pairs):
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        sag = min(42.0, span * 0.05)
        segs = 6
        pts = [(p0[0] + (p1[0] - p0[0]) * k / segs,
                p0[1] + (p1[1] - p0[1]) * k / segs,
                p0[2] + (p1[2] - p0[2]) * k / segs - sag * math.sin(math.pi * k / segs))
               for k in range(segs + 1)]
        for k in range(segs):
            a, b = pts[k], pts[k + 1]
            mx, my, mz = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0
            ln = math.hypot(b[0] - a[0], b[1] - a[1]) + 4.0
            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            f.box(f"{tag}_wire{pi}", "darkmetal", mx, my, mz - 1.5, mz + 1.5, ln, 2.5, yaw=ang)
        for t in (0.2, 0.4, 0.6, 0.8):
            wx = p0[0] + (p1[0] - p0[0]) * t
            wy = p0[1] + (p1[1] - p0[1]) * t
            wz = p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)
            f.box(f"{tag}_strand_bulb", "bulb", wx, wy, wz - 16.0, wz - 8.0, 8.0, 8.0)
            bump("string_bulbs")
    return True


def hammock_at(clear, f, tag, cx, cy, yaw):
    """Two posts and a sagging cloth sling between them, standing on its own sampled patch."""
    got = patch_top(clear, f, cx, cy, 260.0, 130.0, lift=40.0, sink=60.0, what=f"{tag} hammock")
    if got is None:
        return
    top, zlo = got
    g = f.sub(cx, cy, yaw)
    for sgn in (-1.0, 1.0):
        g.cyl(f"{tag}_post", "blackmetal", sgn * 175.0, 0.0, zlo, top + 135.0, 9.0)
        g.ell(f"{tag}_knob", "brass", sgn * 175.0, 0.0, top + 141.0, 11.0, 11.0, 11.0)
    segs = 7
    span = 350.0
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        x0, x1 = -span / 2 + span * t0, -span / 2 + span * t1
        z0 = top + 118.0 - 62.0 * math.sin(math.pi * t0)
        z1 = top + 118.0 - 62.0 * math.sin(math.pi * t1)
        ln = math.hypot(x1 - x0, z1 - z0) + 10.0
        pitch = -math.degrees(math.asin(max(-1.0, min(1.0, (z1 - z0) / ln))))
        g.box(f"{tag}_cloth", "sage", (x0 + x1) / 2.0, 0.0, (z0 + z1) / 2.0 - 3.0,
              (z0 + z1) / 2.0 + 3.0, ln, 74.0, pitch=pitch)
    bump("hammocks")


def lantern_post(f, tag, lx, ly, base, h=210.0):
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, base, base + h, 6.0)
    f.rod(f"{tag}_arm", "blackmetal", lx, ly, base + h - 6.0, 110.0, 4.0, pitch=90.0)
    x, y = rel(f.ox, f.oy, f.yaw, lx + 52.0, ly)
    f.b.cyl(f"{tag}_cord", "blackmetal", x, y, base + h - 20.0, 30.0, 2.0, f.yaw, 0.0, 0.0)
    f.b.ell(f"{tag}_lamp", "bulb", x, y, base + h - 44.0, 10.0, 10.0, 10.0, f.yaw)
    f.b.box(f"{tag}_cap", "blackmetal", x, y, base + h - 58.0, base + h - 52.0, 24.0, 24.0,
            f.yaw, 0.0, 0.0)
    bump("lanterns")


def planter_shrub(f, tag, lx, ly, top, big=False):
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, top, top + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, top + 50.0, top + 56.0, r - 8.0)
    f.ell(f"{tag}_bush", "leaf", lx, ly, top + 105.0, r * 0.85, r * 0.85, 52.0)
    f.ell(f"{tag}_bush2", "leafb", lx + r * 0.3, ly - r * 0.2, top + 88.0, r * 0.5, r * 0.5, 34.0)
    bump("planters")


def lounger(f, tag, lx, ly, top, yaw=0.0):
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_frame", "wooddark", 0.0, 0.0, top - 3.0, top + 12.0, 175.0, 60.0)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, top + 9.0, top + 32.0, 185.0, 70.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, top + 32.0, top + 68.0, 60.0, 70.0, pitch=-28.0)
    bump("loungers")


def umbrella_at(f, tag, lx, ly, top):
    f.cyl(f"{tag}_base", "stonedark", lx, ly, top - 3.0, top + 12.0, 42.0)
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, top, top + 250.0, 5.0)
    f.ell(f"{tag}_canopy", "cream", lx, ly, top + 262.0, 165.0, 165.0, 55.0)
    f.ell(f"{tag}_tip", "brass", lx, ly, top + 322.0, 8.0, 8.0, 8.0)
    bump("umbrellas")


def sign_blade(clear, f, tag, lx, ly, name):
    """The camp entrance sign: stone piers and a lit panel facing inland (-lx, where guests arrive)."""
    got = patch_top(clear, f, lx, ly, 250.0, 420.0, lift=20.0, sink=80.0, what=f"{tag} sign")
    if got is None:
        return
    top, _zlo = got
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}_pier", "stone", lx, ly + sgn * 280.0, top - 60.0, top + 250.0, 70.0, 70.0)
        f.box(f"{tag}_piercap", "bulb", lx, ly + sgn * 280.0, top + 250.0, top + 260.0, 76.0, 76.0)
    f.box(f"{tag}_panel", "stonelight", lx, ly, top + 90.0, top + 250.0, 22.0, 520.0)
    f.box(f"{tag}_panel_trim", "navy", lx, ly, top + 90.0, top + 104.0, 24.0, 522.0)
    f.text(f"{tag}_name", name, lx - 14.0, ly, top + 185.0, 44.0, (255, 214, 160), yaw=180.0)
    f.text(f"{tag}_sub", "G L A M P I N G", lx - 14.0, ly, top + 128.0, 24.0, (230, 225, 210), yaw=180.0)
    bump("entrance_signs")


def build_camp(b, clear, f, tag, name, path_lxs, path_zs):
    """The whole camp, each structure on its own sampled ground patch: tents, bar, fire, hammocks,
    sign, planting, festoons, and the path down to the beach."""
    tents = [(-1600.0, -2200.0), (-1600.0, 2200.0), (-200.0, -1500.0),
             (-200.0, 1500.0), (1300.0, -800.0)]
    for i, (cx, cy) in enumerate(tents):
        got = patch_top(clear, f, cx, cy, 660.0, 520.0, lift=45.0, sink=80.0, what=f"{tag} tent{i}")
        if got is None:
            log(f"camp {name}: tent {i} skipped, rest of the camp still builds")
            continue
        top, zlo = got
        safari_tent(f, f"{tag}t{i}_", cx, cy, top, zlo)
    got = patch_top(clear, f, 1500.0, -2300.0, 810.0, 670.0, lift=45.0, sink=80.0, what=f"{tag} bar")
    if got is None:
        log(f"camp {name}: bar tent skipped, rest of the camp still builds")
    else:
        bar_tent(f, f"{tag}bar_", 1500.0, -2300.0, got[0], got[1])
    fire_top = fire_lounge(clear, f, f"{tag}fire_", 1100.0, 1500.0)
    if fire_top is None:
        log(f"camp {name}: fire lounge skipped, rest of the camp still builds")
    for i, (hx, hy, hyaw) in enumerate(((-950.0, -850.0, 0.0), (-950.0, 850.0, 0.0),
                                       (2200.0, -600.0, 0.0))):
        hammock_at(clear, f, f"{tag}h{i}_", hx, hy, hyaw)
    sign_blade(clear, f, f"{tag}gate_", -2500.0, 0.0, name)
    # the walk up the middle: stone discs from the gate to the front edge, each on traced ground
    discs = 0
    for i in range(9):
        wx = -2200.0 + i * 550.0
        gz = ground_at(clear, f, wx, 0.0)
        if gz is None:
            continue
        f.cyl(f"{tag}_walk", "stone", wx, 0.0, gz - 2.0, gz + 18.0, 70.0)
        discs += 1
    bump("walk_discs", discs)
    # lantern posts along the walk, alternating sides, each on traced ground
    for i, wx in enumerate((-1500.0, -500.0, 500.0, 1500.0)):
        gz = ground_at(clear, f, wx, 250.0 if i % 2 else -250.0)
        if gz is None:
            log(f"camp {name}: walk lantern {i} skipped (no ground)")
            continue
        lantern_post(f, f"{tag}walk{i}_", wx, 250.0 if i % 2 else -250.0, gz)
    # palms and planters at the camp corners, each on traced ground
    for i, (px, py) in enumerate(((-2400.0, 3400.0), (-2400.0, -3400.0),
                                 (2400.0, 3400.0), (2400.0, -3400.0))):
        gz = ground_at(clear, f, px, py)
        if gz is None:
            log(f"camp {name}: corner palm {i} skipped (no ground)")
            continue
        f.palm(f"{tag}_cornerpalm{i}", px, py, gz, 0.85)
    for i, (px, py) in enumerate(((-2500.0, 900.0), (-2500.0, -900.0), (2500.0, 900.0))):
        gz = ground_at(clear, f, px, py)
        if gz is None:
            log(f"camp {name}: planter {i} skipped (no ground)")
            continue
        planter_shrub(f, f"{tag}plant{i}_", px, py, gz, big=(i == 0))
    # a warm light over the middle of the camp, hung in the air between the festoon poles
    midz = ground_at(clear, f, 0.0, 0.0)
    if midz is not None:
        f.light(f"{tag}mid_light", 0.0, 0.0, midz + 380.0, 1800.0, 2600.0)
    # the path down to the beach, from the front edge toward the water
    end = build_path(clear, f, tag, path_lxs, path_zs)
    log(f"built camp {name}: tents, bar tent, fire lounge, hammocks, gate sign, beach path"
        f"{' with view deck' if end else ''}")
    bump("camps")


def build_path(clear, f, tag, lxs, zss):
    """Stone steps from the camp front edge toward the water; a view deck where it levels out."""
    for i, (sx, sz) in enumerate(zip(lxs, zss)):
        f.box(f"{tag}_step", "stone", sx, 0.0, sz - 12.0, sz + 18.0, 200.0, 150.0)
        if i % 4 == 0:
            gz = ground_at(clear, f, sx, 170.0 if (i // 4) % 2 else -170.0)
            if gz is None:
                log(f"path lantern {i} skipped (no ground beside the step)")
                continue
            lantern_post(f, f"{tag}path{i}_", sx, 170.0 if (i // 4) % 2 else -170.0, gz, h=170.0)
    bump("path_steps", len(lxs))
    if not lxs:
        return False
    flat = max(zss[-3:]) - min(zss[-3:]) <= 150.0 and zss[-1] > WATER_Z + MIN_ABOVE
    if not flat:
        log("path ends on the slope: no view deck (ground too steep or too close to the water)")
        return False
    ex = lxs[-1] + 700.0
    # the deck stands past the last step on untested ground: sample its corners first
    ez = [ground_at(clear, f, ex + dx, dy) for dx in (-430.0, 430.0) for dy in (-430.0, 430.0)]
    if any(z is None for z in ez):
        log("path ends without a view deck (no ground under the deck site)")
        return False
    if max(ez) - min(ez) > 250.0 or min(ez) <= WATER_Z + MIN_ABOVE:
        log("path ends without a view deck (deck site too steep or too close to the water)")
        return False
    dtop = max(zss[-1], max(ez)) + 12.0
    dzlo = min(zss[-1], min(ez)) - 92.0
    g = f.sub(ex, 0.0, 0.0)
    g.cyl(f"{tag}_vpad", "stonedark", 0.0, 0.0, dzlo, dtop, 430.0)
    lounger(f, f"{tag}vl0_", ex - 120.0, -140.0, dtop, yaw=0.0)
    lounger(f, f"{tag}vl1_", ex - 120.0, 140.0, dtop, yaw=0.0)
    umbrella_at(f, f"{tag}vumb_", ex + 180.0, 0.0, dtop)
    lantern_post(f, f"{tag}vend_", ex + 330.0, -260.0, dtop)
    g.light(f"{tag}_view_light", 0.0, 0.0, dtop + 320.0, 1200.0, 2000.0)
    bump("view_decks")
    return True


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # Far-coast dry land sits inside city_clear's coarse bay-water plan rectangles (the
    # beach_far_coast.py precedent), so allow_water=True; the dry-ground sampling below is the
    # real water guard, and nothing is ever built over water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = []
    for h in HEADINGS:
        if len(built) >= MAXB:
            break
        shore_r = find_shore(clear, h)
        if shore_r is None:
            log(f"skip heading {h:.0f}: no waterline found marching {R_MARCH0:.0f}..{R_MARCH1:.0f}")
            continue
        r = math.radians(h)
        cx, cy = (shore_r + CAMP_INLAND) * math.cos(r), (shore_r + CAMP_INLAND) * math.sin(r)
        yaw = (h + 180.0) % 360.0
        tag = f"c{len(built):02d}_"
        name = NAMES[len(built) % len(NAMES)]
        if any(math.hypot(cx - bx, cy - by) < MIN_SPACING for (bx, by) in built):
            log(f"skip heading {h:.0f} ({name}): within {MIN_SPACING / 100:.0f} m of a built camp")
            continue
        if RWK.rw_keepout(cx, cy):
            log(f"skip heading {h:.0f} ({name}): camp centre inside the River Walk keep-out")
            continue
        corners = [rel(cx, cy, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
        if any(RWK.rw_keepout(px, py) for (px, py) in corners):
            log(f"skip heading {h:.0f} ({name}): a footprint corner inside the River Walk keep-out")
            continue
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip heading {h:.0f} ({name}): inside the port search box (piers and shipping)")
            continue
        zs, misses = sample_grid(clear, cx, cy, yaw, LX0, LX1, -LYH, LYH)
        if misses:
            log(f"skip heading {h:.0f} ({name}): {misses}/49 samples water or no ground")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmin <= WATER_Z + MIN_ABOVE:
            log(f"skip heading {h:.0f} ({name}): ground reaches the surf (min {zmin:.0f})")
            continue
        if zmax - zmin > MAX_RANGE:
            log(f"skip heading {h:.0f} ({name}): too steep (range {zmax - zmin:.0f} cm over the camp)")
            continue
        # the beach path: sample from the front edge toward the water; every step stands on
        # traced ground and the path stops where the ground meets the water
        path_lxs, path_zs = [], []
        d = LX1 + 300.0
        while d <= LX1 + PATH_REACH:
            px, py = rel(cx, cy, yaw, d, 0.0)
            z = clear.ground(px, py)
            if z is None or z <= WATER_Z + 60.0:
                break
            path_lxs.append(d)
            path_zs.append(z)
            d += 350.0
        if len(path_lxs) < 3:
            log(f"skip heading {h:.0f} ({name}): no beach within reach (path found {len(path_lxs)} steps)")
            continue
        zlo = zmin - 80.0
        ztop = zmax + 700.0
        x0, x1, y0, y1 = world_aabb(cx, cy, yaw, LX0 - 300.0, LX1 + 300.0, -LYH - 300.0, LYH + 300.0)
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} camp"):
            continue
        px0, px1, py0, py1 = world_aabb(cx, cy, yaw, LX1, LX1 + PATH_REACH + 1200.0, -500.0, 500.0)
        if not clear.is_clear(px0, px1, py0, py1, WATER_Z, zmax + 300.0, 50.0,
                              what=f"{tag} {name} beach path"):
            continue
        f = Frame(b, cx, cy, yaw)
        build_camp(b, clear, f, tag, name, path_lxs, path_zs)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        clear.claim(px0, px1, py0, py1, WATER_Z, zmax + 300.0)
        built.append((cx, cy))
        bump("camps_built")
        log(f"built {name} at ({cx:.0f}, {cy:.0f}) facing {yaw:.0f} deg "
            f"(heading {h:.0f}, waterline r {shore_r:.0f}, ground {zmin:.0f}..{zmax:.0f}, "
            f"{len(path_lxs)} path steps)")
    b.flush()
    log(f"done: {len(built)} camps, {COUNT}")
    if not built:
        log("WARNING: no glamping camp found a clear far-coast site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_GLAMPING DONE")
