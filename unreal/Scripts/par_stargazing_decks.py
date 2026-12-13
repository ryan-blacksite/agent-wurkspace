"""par_stargazing_decks: stargazing decks on the high hills (job 566).

SWARM.md job table, row 566, word for word:
"| 566 | `par_stargazing_decks` | Stargazing decks on the high hills: a wide timber deck, reclining loungers, telescopes on stands, low path lights, a small bar | `psgx_` | `City/Paradise/StargazingDecks` |  | open |"

SWARM.md, "### Utopia nights out (550-569, Dec 13): add-only", word for word (the part
that governs this job): "Still Ryan's utopia rule, in new places only. Additions only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, never inside
another job's footprint, and keep clear of every earlier paradise and hangout job's
pieces (read their prefixes at run time). 551, 562 and 569 sit on sand only and never
cut a beach from 318-323. 553 joins the apartment pool decks and never moves them. 554
stays on the canal banks and promenades. 555 keeps the boulevard's road and kerbs;
pieces go on pavements and the median only. Every RULES.md pass holds (bug pass,
cleanup pass, photoreal bar, cross-check by another AI family). No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)..."

What it builds (label prefix psgx_, folder City/Paradise/StargazingDecks; engine shapes
and existing materials only, no new assets): up to 3 stargazing decks on high hill
slopes, each a wide timber-look deck on a stone plinth with a glass view rail, five
reclining loungers angled at the sky, three brass telescopes on stands aimed upward, a
small bar with a canopy, stools and a lit back bar, low bollard path lights round the
deck and the entry gate, festoon lights over the back half, low shrub planters, gate
piers, a lit invented-name sign, and two warm night lights. Every deck faces the water
below and the city beyond, so the sky above the view is fully open (no pergola over
the loungers, no palms on the deck).
Where (found at run time, nothing guessed in advance):
- Ship-channel slopes: both sides of the north-east sea channel city_ocean.py cut
  (heading HC 40 deg), at angular offsets 62 and 68 deg off the centreline -- outside
  the mansion band (14/18/22), the beach coves (15-22), the cliff bars (16/20/24),
  the hilltop lookouts (27/33), the olive terraces (38/44), the hot springs (39/45)
  and the sunset swings (50/56) -- at radii 48000..66000 cm, tried first.
- Bay far-coast hills: radial spokes every 20 deg starting at -10 deg (outside 32 deg
  of the channel heading, the shipping lane) at radii 68000 and 76000 cm, tried next,
  up to 3 decks in total. Built centres keep 12 km apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four
  deck corners (rw_keepout.py), outside the port search box (district_plan.PORT_SEARCH,
  3 km margin), dry traced ground at every deck sample, ground spread at most 600 cm,
  the deck at least 400 cm over the water (high-hill guard), a real outlook (ground
  15 m past the front rail at least 150 cm below the deck at two of three sample
  lines, so the deck looks out over open air, not into a hill), and a real clear
  footprint (city_clear.Clearance, which is also what keeps every earlier paradise
  and hangout job's pieces untouched: the scan covers all actors whatever their
  prefix, and anything in the way fails the check). Anything failing a test is skipped
  and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance
  is made with allow_water=True (the par_hilltop_lookouts / par_sunset_swings
  precedent: the shore hills are dry land inside that rectangle). The dry-ground and
  outlook sampling above is the real water guard.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with
  psgx_, and nothing else. It never moves, hides, re-materials or deletes anything
  it did not make. Its "Removes" is nothing; it hides nothing.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is
  placed for that site and claimed afterwards. Repeated parts are instanced (one ISM
  actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only
  (`clear.ground`), never a guessed height. No people, no real brands, invented names
  only, no browns on furniture. Point lights cast no shadows (at most 150 lights per
  job; this script places 2 per deck).

Run in the live editor (PC session only):
    py "Scripts/par_stargazing_decks.py"
Log: par_stargazing_decks.txt next to this script.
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "psgx_"
FOLDER = "City/Paradise/StargazingDecks"

WATER_Z = -3750.0
HC = 40.0                       # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (62.0, 68.0)     # deg off the centreline, each side: outside 373/383/395/413/421 bands
CHANNEL_RADII = (48000.0, 54000.0, 60000.0, 66000.0)
BAY_HEADINGS = tuple(float(h) for h in range(-10, 171, 20) if abs(h - HC) > 32.0)
BAY_RADII = (68000.0, 76000.0)
PORT_PAD = 3000.0                # margin round district_plan.PORT_SEARCH
MAXB = 3                        # at most three stargazing decks; the brief is plural decks, not a hillside of them
MIN_SEP = 12000.0               # built centres keep 12 km apart

TLX = 900.0                     # deck half-depth (lx, +lx faces the water view)
TLY = 700.0                     # deck half-width (ly)
MAX_RANGE = 600.0               # max traced-ground spread under a deck the plinth can step into
FOUND_BELOW = 100.0            # foundation walls start this far under the lowest traced ground
MIN_OVER_WATER = 400.0          # high-hill guard: the deck must stand this far over the water
DROP_PAST_RAIL = 150.0          # outlook guard: ground 15 m past the front rail this far under the deck

NAMES = ["LYRA DECK", "VEGA VIEW", "ORION REST", "NOVA HILL", "ASTRA SKY"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). All paths below were checked under unreal/Content on this branch.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
    "deckwood": ["/Game/City/RealBuildings/M_RBT_Deck"],
}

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
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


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
    comp.add_instances(transforms, False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "water", "bulb", "sign", "warm")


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

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ sites
def candidates():
    """(x, y, yaw, desc) for every deck site: channel slopes first (radii out), then bay spokes.
    yaw faces the water (the city centre for channel sites, the bay for bay sites)."""
    out = []
    for r in CHANNEL_RADII:
        for s in (-1.0, 1.0):
            for d in CHANNEL_OFFS:
                a = math.radians(HC + s * d)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(-y, -x))
                out.append((x, y, yaw, f"channel r {r:.0f} off {s * d:+.0f}"))
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head {h:.0f} r {r:.0f}"))
    return out


def sample_grid(clear, ox, oy, yaw, lx0, lx1, ly0, ly1, nx=5, ny=5):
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


def outlook_ok(clear, ox, oy, yaw, deck):
    """True when the ground 15 m past the front rail drops at least DROP_PAST_RAIL under the deck
    on at least two of three sample lines, so the deck looks out over open air, not into a hill."""
    good = 0
    for ly in (-350.0, 0.0, 350.0):
        x, y = rel(ox, oy, yaw, TLX + 1500.0, ly)
        z = clear.ground(x, y)
        if z is not None and deck - z >= DROP_PAST_RAIL:
            good += 1
    return good >= 2


# ------------------------------------------------------------------ builders
def parapet(f, tag, lx0, lx1, ly, ztop, h=55.0):
    """A low stone parapet wall with a limestone cap along local x at (ly)."""
    f.box(f"{tag}_par", "stone", (lx0 + lx1) / 2.0, ly, ztop, ztop + h, abs(lx1 - lx0), 24.0)
    f.box(f"{tag}_cap", "limestone", (lx0 + lx1) / 2.0, ly, ztop + h, ztop + h + 8.0, abs(lx1 - lx0), 32.0)


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low stone parapet wall with a limestone cap along local y at (lx)."""
    f.box(f"{tag}_par", "stone", lx, (ly0 + ly1) / 2.0, ztop, ztop + h, 24.0, abs(ly1 - ly0))
    f.box(f"{tag}_cap", "limestone", lx, (ly0 + ly1) / 2.0, ztop + h, ztop + h + 8.0, 32.0, abs(ly1 - ly0))


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0,
          abs(ly1 - ly0))


def recliner(f, tag, lx, ly, ztop, yaw=0.0):
    """A reclining stargazing lounger: dark frame, cream pad in two sections with a shallow
    head raise, and a navy bolster. Faces local +x turned yaw (up at the sky over the view)."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop, ztop + 14.0, 190.0, 64.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 22.0, 6.0, 6.0)
    g.box(f"{tag}_pad", "cream", 10.0, 0.0, ztop + 22.0, ztop + 36.0, 130.0, 60.0)
    g.box(f"{tag}_rest", "cream", -68.0, 0.0, ztop + 30.0, ztop + 58.0, 62.0, 60.0, pitch=-14.0)
    g.rod(f"{tag}_bolster", "navy", -82.0, 0.0, ztop + 60.0, 60.0, 9.0, roll=90.0)


def telescope(f, tag, lx, ly, ztop):
    """A brass telescope on a black stand, aimed up at the sky (positive pitch raises local +x)."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 26.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 118.0, 4.5)
    f.box(f"{tag}_fork_l", "blackmetal", lx - 14.0, ly, ztop + 118.0, ztop + 162.0, 5.0, 30.0)
    f.box(f"{tag}_fork_r", "blackmetal", lx + 14.0, ly, ztop + 118.0, ztop + 162.0, 5.0, 30.0)
    # main tube: brass, 76 cm long, tilted 52 deg up toward the view; the sky end sits higher.
    # Positive pitch raises local +x, so the +x end is the sky end: the axis through (lx, ztop+152)
    # has slope tan(52 deg) = 1.28, and the bell/eyepiece sit on that axis, not beside it.
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 152.0, 76.0, 9.5, pitch=52.0)
    # wider sky-end bell and the eyepiece at the low end, both centred on the tube axis
    f.rod(f"{tag}_bell", "brass", lx + 15.0, ly, ztop + 171.0, 16.0, 12.5, pitch=52.0)
    f.rod(f"{tag}_eye", "blackmetal", lx - 20.0, ly, ztop + 126.0, 10.0, 4.0, pitch=52.0)
    # a small finder scope riding above the tube, parallel to it
    f.rod(f"{tag}_finder", "blackmetal", lx, ly + 12.0, ztop + 162.0, 24.0, 3.0, pitch=52.0)
    # a lit star-chart plaque on the post, facing back toward the loungers (touching the post)
    f.box(f"{tag}_chart", "sign", lx - 5.5, ly, ztop + 60.0, ztop + 96.0, 2.0, 44.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A low stone planter with soil and a leafy shrub (kept low so the sky stays open)."""
    r = 72.0 if big else 48.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 48.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 43.0, ztop + 49.0, r - 8.0)
    f.ell(f"{tag}_bush", "leaf", lx, ly, ztop + 88.0, r * 0.8, r * 0.8, 42.0)
    f.ell(f"{tag}_bush2", "leafb", lx + r * 0.3, ly - r * 0.2, ztop + 74.0, r * 0.45, r * 0.45, 28.0)


def bollard(f, tag, lx, ly, ztop):
    """A low path light: a dark bollard with a warm glowing cap."""
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 58.0, 5.5)
    f.cyl(f"{tag}_collar", "steel", lx, ly, ztop + 58.0, ztop + 64.0, 7.0)
    f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 64.0, ztop + 72.0, 13.0, 13.0)


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (an open run)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 300.0, ztop + 308.0, 10.0, 10.0)
    for k in range(len(corners) - 1):
        p0, p1 = corners[k], corners[k + 1]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def build_shell(b, f, tag, zlo, f0):
    """The stone plinth: foundation ring walls down past the lowest ground, slab, timber-look
    deck boards, dark border strips, parapets on the back and sides, a glass view rail on the
    city side (+lx). Returns the deck top."""
    w, d = TLX * 2.0, TLY * 2.0
    f.box(f"{tag}_found_f", "stone", TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "stone", -TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "stone", 0.0, TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_x1", "stone", 0.0, 0.0, zlo, f0, 100.0, d)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    deck = f0 + 7.0
    # timber-look deck boards over the slab, inset inside the border strips: 90 cm module with
    # 2 cm joints, sunk into the slab so no faces are coplanar
    bw = 26.0
    bx0, bx1, by0, by1 = -TLX + bw, TLX - bw, -TLY + bw, TLY - bw
    nx = max(1, int(round((bx1 - bx0) / 90.0)))
    ny = max(1, int(round((by1 - by0) / 90.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_board", "deckwood", bx0 + (i + 0.5) * (bx1 - bx0) / nx,
                   by0 + (j + 0.5) * (by1 - by0) / ny,
                   f0 + 4.5, (bx1 - bx0) / nx - 2.0, (by1 - by0) / ny - 2.0, 5.0)
    # dark border strips butted edge to edge round the field
    f.box(f"{tag}_bord_n", "darkstone", 0.0, TLY - bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_s", "darkstone", 0.0, -TLY + bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_e", "darkstone", TLX - bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "darkstone", -TLX + bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    # a brass trim line along the front lip so the view edge reads finished at night
    f.box(f"{tag}_trim", "brass", TLX - bw / 2.0, 0.0, deck, deck + 3.0, 6.0, d - 2 * bw)
    # parapets on the two side edges; the back edge gets two runs leaving a gate gap at ly +-310;
    # the back runs start past the side walls' inner faces so no two tops are coplanar over one spot
    parapet(f, f"{tag}_side_n", -TLX + 12.0, TLX - 12.0, TLY - 12.0, deck)
    parapet(f, f"{tag}_side_s", -TLX + 12.0, TLX - 12.0, -TLY + 12.0, deck)
    parapet_y(f, f"{tag}_back_n", -TLX + 12.0, 310.0, TLY - 24.0, deck)
    parapet_y(f, f"{tag}_back_s", -TLX + 12.0, -TLY + 24.0, -310.0, deck)
    # glass view rail on the city edge (+lx), stopping short of the side walls at both ends
    glass_rail_y(f, f"{tag}_view", TLX - 12.0, -TLY + 40.0, TLY - 40.0, deck)
    return deck


def build_loungers(b, f, tag, deck):
    """Five reclining loungers in a row across the view half, all facing the sky over the view."""
    for k, ly in enumerate((-420.0, -210.0, 0.0, 210.0, 420.0)):
        recliner(f, f"{tag}_lg{k}", 180.0, ly, deck)


def build_scopes(b, f, tag, deck):
    """Three brass telescopes on stands along the view rail, aimed up, with a bench behind."""
    for k, ly in enumerate((-430.0, 0.0, 430.0)):
        telescope(f, f"{tag}_scope{k}", TLX - 220.0, ly, deck)
    # a low bench behind the scopes for waiting eyes
    f.box(f"{tag}_bench_top", "stonelight", TLX - 480.0, 0.0, deck + 42.0, deck + 50.0, 120.0, 320.0)
    for sx in (-50.0, 50.0):
        for sy in (-140.0, 140.0):
            f.box(f"{tag}_bench_leg", "blackmetal", TLX - 480.0 + sx, sy, deck, deck + 42.0, 8.0, 8.0)


def build_bar(b, f, tag, deck):
    """A small bar at the back of the deck: dark-stone counter (no browns), light top, three
    stools, a lit back bar with bottles, and a flat canopy roof on dark posts."""
    cx, cy = -480.0, -380.0
    # four canopy posts and a flat roof panel with a warm strip under its front edge
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * 210.0, cy + sy * 170.0,
                  deck, deck + 260.0, 14.0, 14.0)
    f.box(f"{tag}_roof", "darkmetal", cx, cy, deck + 260.0, deck + 272.0, 460.0, 380.0)
    f.box(f"{tag}_rooftrim", "steel", cx, cy + 190.0, deck + 260.0, deck + 272.0, 460.0, 8.0)
    f.box(f"{tag}_strip", "bulb", cx, cy + 150.0, deck + 252.0, deck + 259.0, 380.0, 6.0)
    # counter and light stone top with a glowing inlay line on the serving face
    f.box(f"{tag}_counter", "darkstone", cx + 80.0, cy, deck, deck + 104.0, 70.0, 300.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 80.0, cy, deck + 104.0, deck + 112.0, 86.0, 316.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 119.0, cy, deck + 20.0, deck + 26.0, 4.0, 260.0)
    # three stools in a row along the counter, on its serving side
    for j in (-100.0, 0.0, 100.0):
        f.cyl(f"{tag}_stool_seat", "cream", cx + 180.0, cy + j, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 180.0, cy + j, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 180.0, cy + j, deck, deck + 8.0, 20.0)
    # back bar: two posts, a dark back panel, two lit shelves with bottles, a glow strip on top
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 160.0, cy + 140.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 160.0, cy - 140.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 166.0, cy, deck, deck + 230.0, 8.0, 304.0)
    for z in (deck + 70.0, deck + 120.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 148.0, cy, z, z + 5.0, 40.0, 260.0)
        for j in range(5):
            ly = cy - 100.0 + j * 50.0
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, cx - 148.0, ly, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", cx - 146.0, cy, deck + 218.0, deck + 224.0, 6.0, 260.0)


def build_lights_paths(b, f, tag, deck):
    """Low bollard path lights along both side edges and flanking the entry gate."""
    lx = -TLX + 130.0
    while lx <= TLX - 130.0:
        bollard(f, f"{tag}_path_n", lx, TLY - 90.0, deck)
        bollard(f, f"{tag}_path_s", lx, -TLY + 90.0, deck)
        lx += 290.0
    for s in (1.0, -1.0):
        bollard(f, f"{tag}_gate", -TLX + 70.0, s * 250.0, deck - 7.0)


def build_dressing(b, f, tag, deck, name):
    """Festoon lights over the back half (clear of the telescopes), planters, gate piers,
    the lit name sign and warm night lights."""
    festoon(f, tag, [(-820.0, -560.0), (-820.0, 560.0), (-120.0, 560.0), (-120.0, -560.0)], deck)
    # low shrub planters at the four deck corners, clear of the loungers and the scopes
    planter_shrub(f, tag + "_p_nw", -TLX + 130.0, TLY - 200.0, deck, big=True)
    planter_shrub(f, tag + "_p_sw", -TLX + 130.0, -TLY + 200.0, deck, big=True)
    planter_shrub(f, tag + "_p_ne", TLX - 230.0, TLY - 200.0, deck)
    planter_shrub(f, tag + "_p_se", TLX - 230.0, -TLY + 200.0, deck)
    # gate piers at the back edge where the hill path ties in (based below deck level so
    # nothing floats past the deck edge)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -TLX + 12.0, s * 250.0, deck - 7.0, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 250.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    # sign: a stone blade wall near the back with the lit name facing the deck and the view.
    # The wall top (deck+220) stays below the lowest festoon sag (deck+240), so wires pass over.
    # The wall stands at x -620, clear of the corner planters and the bar canopy.
    f.box(f"{tag}_signwall", "stone", -620.0, 420.0, deck, deck + 220.0, 16.0, 420.0)
    f.text(f"{tag}_sign", name, -608.0, 420.0, deck + 130.0, 40.0, (255, 214, 160))
    f.light(f"{tag}_bar_light", -480.0, -380.0, deck + 300.0, 1800.0, 2600.0)
    f.light(f"{tag}_deck_light", 180.0, 0.0, deck + 300.0, 1500.0, 2400.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole coast reach sits inside city_clear's bay water rectangle, so allow_water=True (the
    # par_hilltop_lookouts / par_hot_springs / par_sunset_swings precedent). Deck sites still need
    # dry traced ground at every sample; any water under a deck skips the site.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    done_xy = []
    x0p, x1p, y0p, y1p = DP.PORT_SEARCH
    for (x, y, yaw, desc) in candidates():
        if built >= MAXB:
            break
        if any(math.hypot(x - px, y - py) < MIN_SEP for (px, py) in done_xy):
            log(f"skip site {desc}: within {MIN_SEP / 1000.0:.0f} km of a built deck")
            continue  # built decks keep 12 km apart
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        f = Frame(b, x, y, yaw)
        # River Walk keep-out at the centre and all four deck corners
        corners = [rel(x, y, yaw, lx, ly)
                   for (lx, ly) in ((TLX, TLY), (TLX, -TLY), (-TLX, TLY), (-TLX, -TLY))]
        if RWK.rw_keepout(x, y) or any(RWK.rw_keepout(cx, cy) for (cx, cy) in corners):
            log(f"skip site {desc} ({name}): inside the River Walk keep-out")
            continue
        # outside the port search box, 3 km margin
        if x0p - PORT_PAD <= x <= x1p + PORT_PAD and y0p - PORT_PAD <= y <= y1p + PORT_PAD:
            log(f"skip site {desc} ({name}): inside the port search box")
            continue
        # sample the deck footprint: corners, edge midpoints and centre
        zs, misses = sample_grid(clear, x, y, yaw, -TLX, TLX, -TLY, TLY)
        if misses:
            log(f"skip site {desc} ({name}): {misses}/25 samples water or no ground")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmax - zmin > MAX_RANGE:
            log(f"skip site {desc} ({name}): too steep "
                f"(range {zmax - zmin:.0f} cm over the deck)")
            continue
        f0 = zmax + 20.0
        deck = f0 + 7.0
        if deck < WATER_Z + MIN_OVER_WATER:
            log(f"skip site {desc} ({name}): deck less than {MIN_OVER_WATER:.0f} cm over the water")
            continue
        if not outlook_ok(clear, x, y, yaw, deck):
            log(f"skip site {desc} ({name}): no outlook past the front rail")
            continue
        zlo = zmin - FOUND_BELOW
        ztop = deck + 600.0
        xs = [cx for (cx, _cy) in corners]
        ys = [cy for (_cx, cy) in corners]
        x0, x1 = min(xs) - 400.0, max(xs) + 400.0
        y0, y1 = min(ys) - 400.0, max(ys) + 400.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} deck"):
            continue
        build_shell(b, f, tag, zlo, f0)
        build_loungers(b, f, tag, deck)
        build_scopes(b, f, tag, deck)
        build_bar(b, f, tag, deck)
        build_lights_paths(b, f, tag, deck)
        build_dressing(b, f, tag, deck, name)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        done_xy.append((x, y))
        built += 1
        bump("decks")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"({desc}, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} decks, {COUNT}")
    if not built:
        log("WARNING: no stargazing deck found a clear hill site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_STARGAZING_DECKS DONE")
