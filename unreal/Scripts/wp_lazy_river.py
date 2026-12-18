"""wp_lazy_river: Water park plot `river` (SWARM.md job 1178, row 1178).

SWARM.md row 1178, word for word:
"| 1178 | `wp_lazy_river` | Water park plot `river`: a 1 km lazy river loop with a current
(WurkSwim and WurkCurrent), caves, waterfalls and a swim-up bar; a kids' splash fort with a
tipping bucket and small slides (rides); hammock groves and hangout decks. | `wplx_`
| `City/Attractions/WaterPark/River` | 1162 | open |"

Governing text, SWARM.md "Everything works" (rows 1162-1196), word for word (the part
that binds this job): "The contract (tags on actors). Rides: every actor of one ride carries
`ride:<id>` (id starts with your prefix). One WurkRideStation box where you press E and get
off, tagged `type:track`, `type:wheel`, `type:tower`, `type:cable` or `type:balloon` (add
`slide` on water slides). Path: point actors labelled `<prefix>trk_<ride>_<0000>`, tagged
WurkRidePoint and `i:<n>`, every 2-5 m (closer on curves; the point's roll is the track's
bank), with `lift`, `launch:<km/h>` or `brake` on the point where that segment starts. Cars,
cabins and baskets: tagged WurkRideCar and `car:<n>`, `seat:<cm>` for seat height. Water:
hidden, no-collision box actors tagged WurkSwim from the surface down to the floor; WurkCurrent
point chains (`i:<n>`) on rivers; WurkWaves on wave pools; WurkSurf on surf waves."

What it builds (label prefix wplx_, folder City/Attractions/WaterPark/River, own new
materials in /Game/City/Attractions/WaterPark/River, engine shapes and kit palms only):
on the `river` plot of the water_park site (job 1162: the east full-depth strip of the
400 x 350 m ocean platform, x -203333..-190000, y 85000..120000; read from
attractions_sites.json when the PC has run it, else the row's candidate rect), a deck
platform 300 cm over the water carrying:
  1. COCO DRIFT, a ~1 km lazy river loop: a meandered rounded-rectangle channel (bed,
     open water, inner/outer walls, coping) with WurkSwim volumes and a WurkCurrent
     point chain round the whole loop;
  2. two rock caves the river floats through and two waterfall cascades spilling in;
  3. a swim-up bar on the east straight (counter, stools standing in the water, back
     bar, canopy, lit sign);
  4. TIKI TOT FORT, a kids' splash fort on the infield: splash pad, two towers with a
     bridge, a tipping bucket, spray jets, a mushroom fountain, and two small slides,
     each a `track`+`slide` ride (WurkRideStation, WurkRidePoint chain, WurkRideCar);
  5. two hammock groves (sand, palms, hammocks, lanterns) and two hangout decks
     (loungers, umbrellas, daybeds, bar kiosks, festoons);
  6. two footbridges over the channel, entry steps and climb-out ladders, floating
     tubes plus a tube rack, a rim rail with lamps and lit name signs.

Run in the live editor (PC session only, after job 1162 sys_attraction_sites):
    py "Scripts/wp_lazy_river.py"
Log: wp_lazy_river.txt next to this script. Safe to re-run (destroys only wplx_* first).
Model: Muse Spark 1.3
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "wplx_"
FOLDER = "City/Attractions/WaterPark/River"
GAME = "/Game/City/Attractions/WaterPark/River"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
WATER_Z = -3750.0
DECK = -3450.0          # platform top: 300 cm over the water
SURF = DECK + 70.0      # river water surface (60 cm over the bed top)
WARM = (255, 205, 150)

# The river plot: east full-depth strip of the 400 x 350 m water_park site.
SITE_FALLBACK = {"x0": -230000.0, "x1": -190000.0, "y0": 85000.0,
                 "y1": 120000.0, "z": WATER_Z}

L = []
CNT = {}
TEXTS = []
LIGHTS = []
M = {}
SKIPPED = []
RIVER_ID = "ride:wplx_river"

def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list or []):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material()
            if base is not None:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (material key, mesh, shadow) in world space and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=False):
        if min(rx, ry, rz) < 0.3:
            return
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, mk, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.5 or r < 0.3:
            return
        self.add(mk, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def mesh(self, path, x, y, z, yaw=0.0, s=1.0, shadow=True):
        self.add(None, path, tf(x, y, z, yaw, 0.0, 0.0, s, s, s), shadow)

    def bar(self, mk, x0, y0, z0, x1, y1, z1, thick, shadow=True):
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        horiz = math.hypot(dx, dy)
        ln = math.hypot(horiz, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx)) if horiz > 0.01 else 0.0
        pitch = -math.degrees(math.atan2(dz, horiz)) if horiz > 0.01 else (90.0 if dz < 0 else -90.0)
        self.box(mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 ln, thick, thick, yaw=yaw, pitch=pitch, shadow=shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow) in sorted(self.q, key=lambda k: (str(k[0]), k[1], k[2])):
            ts = self.q[(mk, mesh, shadow)]
            if not ts:
                continue
            short = mesh.split("/")[-1].replace("SM_", "")
            label = f"{mk or 'own'}_{short}" + ("" if shadow else "_ns")
            ism_actor(P + label, mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        k = len([1 for v in self.q.values() if v])
        self.q = {}
        return k, n


B = Batch()

REUSE = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_light": "/Game/City/Storefronts/MI/MI_SF_StoneLight",
    "stone_white": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "paver": "/Game/City/RealBuildings/M_RB_Pavers",
    "sand": "/Game/Bay/M_Bay_Sand",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "pool_floor": "/Game/City/Plazas/M_PLZ_White",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "table_top": "/Game/City/StreetLife/M_Lifex_TableTop",
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
}
NEW_MATS = {             # key: (asset name, rgb linear, rough, metal, emissive gain)
    "fabric_teal": ("M_Wplx_FabricTeal", (0.02, 0.25, 0.27), 0.90, 0.0, 0.0),
    "fabric_coral": ("M_Wplx_FabricCoral", (0.58, 0.16, 0.10), 0.90, 0.0, 0.0),
    "fabric_sun": ("M_Wplx_FabricSun", (0.72, 0.45, 0.03), 0.90, 0.0, 0.0),
    "cushion_white": ("M_Wplx_CushionWhite", (0.83, 0.82, 0.79), 0.92, 0.0, 0.0),
    "slide_aqua": ("M_Wplx_SlideAqua", (0.0, 0.38, 0.45), 0.35, 0.0, 0.15),
    "slide_coral": ("M_Wplx_SlideCoral", (0.55, 0.06, 0.04), 0.35, 0.0, 0.15),
    "foam": ("M_Wplx_Foam", (0.88, 0.90, 0.90), 0.95, 0.0, 0.0),
    "rock_dark": ("M_Wplx_RockDark", (0.16, 0.15, 0.14), 0.95, 0.0, 0.0),
    "wood": ("M_Wplx_Wood", (0.23, 0.14, 0.07), 0.85, 0.0, 0.0),
    "led_warm": ("M_Wplx_LedWarm", (1.0, 0.62, 0.30), 0.40, 0.0, 6.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: material {name}: ISM flag not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def load_materials():
    for key, path in REUSE.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"missing existing material (should be on main): {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"existing material would not load: {path}")
        M[key] = mat
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    for path, what in ((PALM, "palm mesh"), (SHRUB, "shrub mesh")):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing {what} (should be on main): {path}")
    log(f"materials: {len(REUSE)} reused from main, {len(NEW_MATS)} made in {GAME}")


def set_tags(a, tags):
    names = [unreal.Name(t) for t in tags]
    try:
        a.set_editor_property("tags", names)
        return
    except Exception:  # noqa: BLE001
        pass
    try:
        a.tags = names
        return
    except Exception:  # noqa: BLE001
        pass
    for n in names:
        try:
            a.add_tag(n)
        except Exception:  # noqa: BLE001
            pass


_used = set()


def uniq(base):
    i = 0
    while f"{base}_{i}" in _used:
        i += 1
    _used.add(f"{base}_{i}")
    return f"{base}_{i}"


def spawn_tagged(label, folder_suffix, tags, x, y, z, yaw=0.0):
    """A bare tagged actor: a ride route point, station or car marker."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(float(x), float(y), float(z)),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
    a.set_actor_label(P + uniq(label))
    try:
        a.set_folder_path(FOLDER + folder_suffix)
    except Exception:  # noqa: BLE001
        pass
    set_tags(a, tags)
    bump("tagged actors")
    return a


def spawn_swim(label, cx, cy, w, d, z0, z1):
    """A hidden no-collision WurkSwim volume from the floor up to just under the surface."""
    cube = unreal.load_asset(CUBE)
    h = max(z1 - z0, 60.0)
    a = ea.spawn_actor_from_object(cube, unreal.Vector(cx, cy, z0 + h / 2.0),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Swim")
    comp = a.static_mesh_component
    try:
        comp.set_material(0, M["water"])
    except Exception:  # noqa: BLE001
        pass
    for fn in (lambda: comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION),
               lambda: comp.set_editor_property("cast_shadow", False),
               lambda: a.set_actor_hidden_in_game(True),
               lambda: a.set_actor_enable_collision(False)):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            log(f"  swim flag not set on {label} ({e})")
    set_tags(a, ["WurkSwim", "depth:%d" % round(h)])
    bump("swim volumes")
    return a


def text(label, txt, x, y, z, yaw, size):
    TEXTS.append((label, txt, x, y, z, yaw, size))


def light(label, x, y, z, cd, radius, color=WARM):
    LIGHTS.append((label, x, y, z, cd, radius, color))


def spawn_texts():
    mat = unreal.load_asset(TEXT_MAT)
    if mat is None:
        log(f"  note: text material {TEXT_MAT} missing: signs use the default text material")
    for (label, txt, x, y, z, yaw, size) in TEXTS:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", txt)
        except Exception:  # noqa: BLE001
            c.set_text(txt)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=226, b=180, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        if mat is not None:
            try:
                c.set_editor_property("text_material", mat)
            except Exception as e:  # noqa: BLE001
                log(f"  text material not set for {label}: {e}")
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + uniq(label))
        a.set_folder_path(FOLDER + "/Signs")
        bump("signs")


def spawn_lights():
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + uniq(label))
        a.set_folder_path(FOLDER + "/Lights")
        bump("lights")


def festoon(p0, p1, sag=60.0, step=260.0):
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        B.box("black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.2, 1.2, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0, False)
    for p in pts[1:-1]:
        B.cyl("black", p[0], p[1], p[2] - 8.0, p[2] - 3.0, 1.5, False)
        B.sph("bulb", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def load_site():
    """The river plot: east full-depth strip of the water_park site (job 1162)."""
    rect = dict(SITE_FALLBACK)
    src = os.path.join(HERE, "attractions_sites.json")
    try:
        with open(src, "r", encoding="utf-8") as fh:
            sites = json.load(fh)
        wp = sites.get("water_park")
        if wp and all(k in wp for k in ("x0", "x1", "y0", "y1")):
            rect = {"x0": float(wp["x0"]), "x1": float(wp["x1"]), "y0": float(wp["y0"]),
                    "y1": float(wp["y1"]), "z": float(wp.get("z", WATER_Z))}
            log(f"site: water_park from attractions_sites.json x {rect['x0']:.0f}..{rect['x1']:.0f} "
                f"y {rect['y0']:.0f}..{rect['y1']:.0f}")
        else:
            log("site: attractions_sites.json has no water_park rect: using the row's candidate rect")
    except Exception as e:  # noqa: BLE001
        log(f"site: no attractions_sites.json ({e}): using the row's candidate rect")
    w = (rect["x1"] - rect["x0"]) / 3.0
    plot = {"x0": rect["x0"] + 2.0 * w, "x1": rect["x1"], "y0": rect["y0"], "y1": rect["y1"]}
    log(f"river plot: x {plot['x0']:.0f}..{plot['x1']:.0f} y {plot['y0']:.0f}..{plot['y1']:.0f}")
    return plot


CHAN = 600.0            # river channel width
WALL = 60.0             # channel wall thickness
LOOP_R = 4400.0         # loop end radius (x half-width of the centreline)
LOOP_HL = 12000.0       # straight half-length (straights run along y)
MEAND_A = 1200.0        # meander amplitude on the straights
MEAND_L = 4800.0        # meander wavelength (ends meet the curves at zero phase)


def loop_points(cx, cy, step=400.0):
    """Centreline of the meandered rounded-rectangle loop, evenly resampled."""
    raw = []
    n_s = 120
    for i in range(n_s + 1):                       # east straight, south to north
        y = cy - LOOP_HL + 2.0 * LOOP_HL * i / n_s
        raw.append((cx + LOOP_R + MEAND_A * math.sin(2.0 * math.pi * (y - cy) / MEAND_L), y))
    n_c = 60
    for i in range(1, n_c + 1):                    # north end curve
        a = math.pi / 2.0 - math.pi * i / n_c
        raw.append((cx + LOOP_R * math.cos(a), cy + LOOP_HL + LOOP_R * math.sin(a)))
    for i in range(n_s + 1):                       # west straight, north to south
        y = cy + LOOP_HL - 2.0 * LOOP_HL * i / n_s
        raw.append((cx - LOOP_R - MEAND_A * math.sin(2.0 * math.pi * (y - cy) / MEAND_L), y))
    for i in range(1, n_c + 1):                    # south end curve
        a = -math.pi / 2.0 - math.pi * i / n_c
        raw.append((cx + LOOP_R * math.cos(a), cy - LOOP_HL + LOOP_R * math.sin(a)))
    seq = raw + [raw[0]]
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(seq, seq[1:]))
    n = max(8, int(round(total / step)))
    out = []
    acc = 0.0
    lengths = [0.0]
    for a, b in zip(seq, seq[1:]):
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        lengths.append(acc)
    for k in range(n):
        target = total * k / n
        j = 0
        while j < len(seq) - 1 and lengths[j + 1] < target:
            j += 1
        a, b = seq[j], seq[j + 1]
        d = lengths[j + 1] - lengths[j]
        f = 0.0 if d < 1e-6 else (target - lengths[j]) / d
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out, total


def centre_x_at(cx, cy, y):
    """Centreline x of the east straight at world y (west straight mirrors it)."""
    return cx + LOOP_R + MEAND_A * math.sin(2.0 * math.pi * (y - cy) / MEAND_L)


def build_platform(px0, px1, py0, py1):
    """The deck slab over the water on piles, with a stone rim."""
    B.box("stone", (px0 + px1) / 2.0, (py0 + py1) / 2.0, DECK - 60.0,
          px1 - px0, py1 - py0, 120.0)
    B.box("paver", (px0 + px1) / 2.0, (py0 + py1) / 2.0, DECK - 2.0,
          px1 - px0 - 60.0, py1 - py0 - 60.0, 8.0)
    bump("platform slab")
    nx = max(2, int((px1 - px0) / 2000.0))
    ny = max(2, int((py1 - py0) / 2000.0))
    for i in range(nx):
        for j in range(ny):
            x = px0 + 500.0 + (px1 - px0 - 1000.0) * (i / (nx - 1) if nx > 1 else 0.5)
            y = py0 + 500.0 + (py1 - py0 - 1000.0) * (j / (ny - 1) if ny > 1 else 0.5)
            B.cyl("stone", x, y, WATER_Z - 800.0, DECK - 120.0, 60.0)
    bump("piles")
    log(f"platform: slab x {px0:.0f}..{px1:.0f} y {py0:.0f}..{py1:.0f}, top z {DECK:.0f}, "
        f"{nx * ny} piles down into the water")


def build_rim(px0, px1, py0, py1):
    """Posts and a top rail round the slab edge, lamps every ~15 m."""
    inset = 150.0
    corners = [(px0 + inset, py0 + inset), (px1 - inset, py0 + inset),
               (px1 - inset, py1 - inset), (px0 + inset, py1 - inset)]
    per = []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        per.append((a, b, ln))
    for a, b, ln in per:
        n = max(2, int(ln / 400.0) + 1)
        for i in range(n):
            t = i / (n - 1)
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            B.cyl("steel", x, y, DECK, DECK + 100.0, 5.0)
        B.bar("wood", a[0], a[1], DECK + 100.0, b[0], b[1], DECK + 100.0, 8.0)
    bump("rim rail")
    total = sum(ln for _, _, ln in per)
    n_lamp = max(4, int(total / 1500.0))
    for k in range(n_lamp):
        s = total * k / n_lamp
        acc = 0.0
        for a, b, ln in per:
            if acc + ln >= s:
                f = (s - acc) / ln
                x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                B.cyl("black", x, y, DECK, DECK + 420.0, 7.0)
                B.box("led_warm", x, y, DECK + 430.0, 26.0, 26.0, 26.0, shadow=False)
                B.sph("bulb", x, y, DECK + 430.0, 14.0, 14.0, 14.0)
                bump("rim lamps")
                break
            acc += ln
    log(f"rim: rail round the slab, {n_lamp} lamps")

def build_channel(pts):
    """Bed, open water, walls and coping along every centreline segment."""
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0) + CHAN
        nx, ny = math.cos(math.radians(yaw + 90.0)), math.sin(math.radians(yaw + 90.0))
        ox, oy = nx * (CHAN / 2.0 + WALL / 2.0), ny * (CHAN / 2.0 + WALL / 2.0)
        B.box("pool_floor", mx, my, DECK + 3.0, seg, CHAN + 2.0 * WALL, 14.0, yaw=yaw)
        B.box("water", mx, my, DECK + 38.0, seg, CHAN, 64.0, yaw=yaw, shadow=False)
        B.box("stone_white", mx + ox, my + oy, DECK + 55.0, seg, WALL, 90.0, yaw=yaw)
        B.box("stone_white", mx - ox, my - oy, DECK + 55.0, seg, WALL, 90.0, yaw=yaw)
        B.box("stone_light", mx + ox, my + oy, DECK + 106.0, seg, WALL + 30.0, 12.0, yaw=yaw)
        B.box("stone_light", mx - ox, my - oy, DECK + 106.0, seg, WALL + 30.0, 12.0, yaw=yaw)
    bump("channel segments", n)
    log(f"river channel: {n} segments, bed top z {DECK + 10.0:.0f}, water surface z {SURF:.0f}")


def build_swim_and_current(pts):
    """Hidden WurkSwim volumes and the WurkCurrent point chain round the loop."""
    n = len(pts)
    for i in range(0, n, 5):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        w = 5 * 400.0 + CHAN
        cx = sum(p[0] for p in [pts[(i + k) % n] for k in range(5)]) / 5.0
        cy = sum(p[1] for p in [pts[(i + k) % n] for k in range(5)]) / 5.0
        a = ea.spawn_actor_from_object(
            unreal.load_asset(CUBE), unreal.Vector(cx, cy, (DECK + 8.0 + SURF - 1.0) / 2.0),
            unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.set_actor_label(P + uniq("swim"))
        a.set_folder_path(FOLDER + "/Swim")
        a.set_actor_scale3d(unreal.Vector(w / 100.0, (CHAN + 40.0) / 100.0,
                                          (SURF - 1.0 - DECK - 8.0) / 100.0))
        comp = a.static_mesh_component
        try:
            comp.set_material(0, M["water"])
        except Exception:  # noqa: BLE001
            pass
        for fn in (lambda: comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION),
                   lambda: comp.set_editor_property("cast_shadow", False),
                   lambda: a.set_actor_hidden_in_game(True),
                   lambda: a.set_actor_enable_collision(False)):
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                log(f"  swim flag not set ({e})")
        set_tags(a, ["WurkSwim", "depth:62"])
        bump("swim volumes")
    for i, (x, y) in enumerate(pts):
        spawn_tagged("cur", "/Current", ["WurkCurrent", f"i:{i}", RIVER_ID], x, y, SURF - 30.0)
    log(f"water contract: WurkSwim volumes along the loop, {n} WurkCurrent points ({RIVER_ID})")


def nearest_idx(pts, x, y):
    return min(range(len(pts)), key=lambda i: (pts[i][0] - x) ** 2 + (pts[i][1] - y) ** 2)


def seg_yaw(pts, i):
    x0, y0 = pts[i]
    x1, y1 = pts[(i + 1) % len(pts)]
    return math.degrees(math.atan2(y1 - y0, x1 - x0))


def build_cave(pts, tx, ty, name):
    """A rock tunnel over the channel: side piles and a roof slab, open at both ends."""
    i = nearest_idx(pts, tx, ty)
    cx, cy = pts[i]
    yaw = seg_yaw(pts, i)
    rad = math.radians(yaw)
    nx, ny = math.cos(rad + math.pi / 2.0), math.sin(rad + math.pi / 2.0)
    dx, dy = math.cos(rad), math.sin(rad)
    half = CHAN / 2.0 + WALL + 150.0
    for s in (-1.0, 1.0):
        wx, wy = cx + nx * half * s, cy + ny * half * s
        B.box("rock_dark", wx, wy, DECK + 175.0, 1300.0, 320.0, 350.0, yaw=yaw)
        B.sph("rock_dark", wx + dx * 620.0, wy + dy * 620.0, DECK + 120.0, 260.0, 260.0, 200.0, yaw=yaw)
        B.sph("rock_dark", wx - dx * 620.0, wy - dy * 620.0, DECK + 140.0, 300.0, 280.0, 220.0, yaw=yaw)
    B.box("rock_dark", cx, cy, DECK + 350.0, 1300.0, 2.0 * half + 320.0, 90.0, yaw=yaw)
    B.box("stone", cx, cy, DECK + 405.0, 1360.0, 2.0 * half + 380.0, 24.0, yaw=yaw)
    light(f"cave_{name}", cx, cy, DECK + 300.0, 900.0, 1400.0)
    bump("caves")
    log(f"cave {name}: rock tunnel over the channel at ({cx:.0f},{cy:.0f}), yaw {yaw:.0f}")


def build_falls(pts, tx, ty, side, name):
    """A rock cascade beside the channel spilling over the wall into the water."""
    i = nearest_idx(pts, tx, ty)
    cx, cy = pts[i]
    yaw = seg_yaw(pts, i)
    rad = math.radians(yaw)
    nx, ny = math.cos(rad + math.pi / 2.0), math.sin(rad + math.pi / 2.0)
    bx = cx + nx * (CHAN / 2.0 + WALL + 420.0) * side
    by = cy + ny * (CHAN / 2.0 + WALL + 420.0) * side
    for k in range(4):
        B.box("rock_dark", bx, by, DECK + 40.0 + k * 80.0, 900.0 - k * 140.0, 700.0 - k * 90.0,
              90.0, yaw=yaw + 8.0 * k)
    lip_x = cx + nx * (CHAN / 2.0 + WALL + 60.0) * side
    lip_y = cy + ny * (CHAN / 2.0 + WALL + 60.0) * side
    B.box("water", lip_x, lip_y, (DECK + 360.0 + SURF) / 2.0, 480.0, 26.0,
          DECK + 360.0 - SURF, yaw=yaw, pitch=12.0 * side, shadow=False)
    B.box("foam", lip_x - nx * 120.0 * side, lip_y - ny * 120.0 * side, SURF + 8.0,
          560.0, CHAN * 0.7, 22.0, yaw=yaw, shadow=False)
    for k, f in enumerate((-0.25, 0.0, 0.25)):
        B.sph("foam", lip_x + math.cos(rad) * f * 480.0 - nx * 60.0 * side,
              lip_y + math.sin(rad) * f * 480.0 - ny * 60.0 * side,
              SURF + 40.0, 60.0, 60.0, 55.0)
    light(f"falls_{name}", bx, by, DECK + 420.0, 1200.0, 1600.0)
    bump("waterfalls")
    log(f"waterfall {name}: cascade into the channel at ({cx:.0f},{cy:.0f})")

def build_swim_bar(cx, cy):
    """Swim-up bar on the infield side of the east straight: stools in the water, counter,
    back bar, canopy."""
    ccx = centre_x_at(cx, cy, cy)
    in_x = ccx - CHAN / 2.0 + 110.0
    for k in range(6):
        sx = in_x
        sy = cy - 1250.0 + k * 500.0
        B.cyl("stone_white", sx, sy, DECK + 10.0, SURF + 50.0, 35.0)
        B.cyl("fabric_coral" if k % 2 else "fabric_teal", sx, sy, SURF + 50.0, SURF + 62.0, 42.0)
    wall_x = ccx - CHAN / 2.0 - WALL
    B.box("stone", wall_x - 90.0, cy, DECK + 55.0, 180.0, 3000.0, 110.0)
    B.box("table_top", wall_x - 60.0, cy, DECK + 112.0, 260.0, 3100.0, 10.0)
    B.box("brass", wall_x + 15.0, cy, DECK + 45.0, 8.0, 2800.0, 8.0)
    for k in range(5):
        bx = wall_x + 40.0
        by = cy - 1120.0 + k * 560.0
        B.cyl("fabric_coral", bx, by, DECK + 115.0, DECK + 150.0, 9.0, shadow=False)
        B.cyl("fabric_sun", bx, by, DECK + 150.0, DECK + 175.0, 7.0, shadow=False)
    back_x = wall_x - 1250.0
    B.box("wood", back_x, cy, DECK + 60.0, 120.0, 2600.0, 120.0)
    B.box("table_top", back_x, cy, DECK + 122.0, 160.0, 2700.0, 8.0)
    for k in range(8):
        by = cy - 1050.0 + k * 300.0
        B.cyl("fabric_sun" if k % 3 == 0 else "fabric_teal", back_x, by,
              DECK + 126.0, DECK + 170.0, 11.0, shadow=False)
    for px in (back_x - 1100.0, back_x + 1100.0):
        for py in (cy - 1300.0, cy + 1300.0):
            B.cyl("black", px, py, DECK, DECK + 420.0, 9.0)
    B.box("fabric_teal", back_x, cy, DECK + 430.0, 2600.0, 3000.0, 18.0)
    for k in range(4):
        B.cyl("black", back_x - 750.0 + k * 500.0, cy, DECK + 412.0, DECK + 428.0, 2.0, shadow=False)
        B.sph("bulb", back_x - 750.0 + k * 500.0, cy, DECK + 404.0, 7.0, 7.0, 9.0)
    text("bar_sign", "COCO DRIFT BAR", wall_x - 90.0, cy, DECK + 260.0, 90.0, 90.0)
    light("bar", back_x, cy, DECK + 380.0, 1500.0, 1800.0)
    light("bar_w", wall_x - 400.0, cy - 1200.0, DECK + 300.0, 800.0, 1200.0)
    light("bar_e", wall_x - 400.0, cy + 1200.0, DECK + 300.0, 800.0, 1200.0)
    bump("swim-up bar")
    log(f"swim-up bar: counter and 6 stools on the east straight at ({wall_x:.0f},{cy:.0f})")


def build_entry(cx, cy):
    """Entry steps over the inner wall on the east straight, tube rack, welcome arch."""
    ey = cy - 8000.0
    ccx = centre_x_at(cx, cy, ey)
    wall_x = ccx - CHAN / 2.0 - WALL
    for k in range(5):
        B.box("stone_light", wall_x - 120.0 - k * 90.0, ey, DECK + 100.0 - (k + 1) * 22.0,
              90.0, 500.0, 22.0)
    for k in range(4):
        B.box("stone_light", wall_x + 60.0 + k * 70.0, ey, (SURF - 10.0) - (3 - k) * 18.0,
              70.0, 440.0, 18.0)
    for s in (-1.0, 1.0):
        B.cyl("steel", wall_x - 200.0, ey + s * 260.0, DECK, DECK + 130.0, 5.0)
        B.bar("steel", wall_x - 200.0, ey + s * 260.0, DECK + 130.0,
              wall_x + 200.0, ey + s * 260.0, SURF + 60.0, 6.0)
    for s in (-1.0, 1.0):
        B.cyl("black", wall_x - 900.0, ey + s * 700.0, DECK, DECK + 420.0, 9.0)
    B.box("wood", wall_x - 900.0, ey, DECK + 420.0, 60.0, 1500.0, 120.0)
    B.box("fabric_sun", wall_x - 900.0, ey, DECK + 490.0, 80.0, 1560.0, 16.0)
    text("entry_sign", "COCO DRIFT", wall_x - 900.0, ey, DECK + 430.0, 90.0, 110.0)
    for k in range(6):
        B.cyl("fabric_teal" if k % 2 else "fabric_coral", wall_x - 1500.0, ey - 600.0 + k * 130.0,
              DECK, DECK + 60.0, 95.0)
    B.box("wood", wall_x - 1500.0, ey, DECK + 30.0, 200.0, 1400.0, 60.0)
    light("entry", wall_x - 900.0, ey, DECK + 560.0, 1200.0, 1700.0)
    bump("entry")
    log(f"entry: steps into the river at ({wall_x:.0f},{ey:.0f}), arch sign, tube rack")


def build_tubes(pts):
    """Floating tubes spaced round the water plus climb-out ladders."""
    for k in range(0, len(pts), 16):
        x, y = pts[k]
        B.cyl("fabric_teal" if (k // 16) % 3 == 0 else ("fabric_coral" if (k // 16) % 3 == 1
                                                       else "fabric_sun"),
              x, y, SURF - 30.0, SURF + 30.0, 95.0, shadow=False)
    bump("tubes")
    for li, (lx, ly) in enumerate([(pts[0][0], pts[0][1]), (pts[len(pts) // 2][0], pts[len(pts) // 2][1])]):
        B.cyl("steel", lx + 200.0, ly, SURF - 40.0, DECK + 160.0, 6.0)
        B.cyl("steel", lx + 260.0, ly, SURF - 40.0, DECK + 160.0, 6.0)
        for k in range(4):
            B.box("steel", lx + 230.0, ly, SURF - 20.0 + k * 45.0, 70.0, 8.0, 6.0)
        bump("ladders")
    log("tubes: floating tubes round the loop, 2 climb-out ladders")


def build_bridge(bx, y, name):
    """A footbridge over one straight: deck, glass rails with brass tops, steps both ends."""
    ccx = bx
    span = CHAN + 2.0 * WALL + 1400.0
    B.box("paver", ccx, y, DECK + 200.0, span, 400.0, 24.0)
    for s in (-1.0, 1.0):
        B.box("glass", ccx, y + s * 195.0, DECK + 262.0, span, 8.0, 100.0, shadow=False)
        B.box("brass", ccx, y + s * 195.0, DECK + 316.0, span, 14.0, 10.0)
    for s in (-1.0, 1.0):
        for k in range(6):
            st = (span / 2.0 - 200.0) + k * 120.0
            B.box("paver", ccx + s * st, y, DECK + 188.0 - (k + 1) * 30.0, 110.0, 380.0, 14.0)
    for s in (-1.0, 1.0):
        B.cyl("stone", ccx + s * (CHAN / 2.0 + WALL + 350.0), y, DECK, DECK + 200.0, 40.0)
    for s in (-1.0, 1.0):
        B.cyl("black", ccx + s * 200.0, y + 260.0, DECK + 212.0, DECK + 500.0, 6.0)
        B.sph("bulb", ccx + s * 200.0, y + 260.0, DECK + 510.0, 12.0, 12.0, 14.0)
    light(f"bridge_{name}", ccx, y, DECK + 520.0, 900.0, 1300.0)
    bump("bridges")
    log(f"bridge {name}: footbridge over the channel at ({ccx:.0f},{y:.0f})")

def build_slide_ride(top, pts_list, width, ride, name):
    """A kids' slide as a `track`+`slide` ride: station, point chain, car."""
    ride_tag = "ride:" + ride
    sx, sy, sz = top
    B.box("wood", sx, sy, sz - 60.0, 300.0, 300.0, 120.0)
    B.box("fabric_sun", sx, sy, sz + 6.0, 340.0, 340.0, 12.0)
    spawn_tagged("station_" + name, "/Rides/" + name,
                 ["WurkRideStation", "type:track", "slide", ride_tag], sx, sy, sz + 60.0)
    for i, (x, y, z) in enumerate(pts_list):
        spawn_tagged(f"trk_{ride}_{i:04d}", "/Rides/" + name,
                     ["WurkRidePoint", f"i:{i}", ride_tag], x, y, z)
    spawn_tagged("car_" + name, "/Rides/" + name,
                 ["WurkRideCar", "car:0", "seat:45", ride_tag], sx, sy, sz + 90.0)
    log(f"slide ride {ride}: station + {len(pts_list)} WurkRidePoint actors + car ({ride_tag})")


def flume(x0, y0, z0, x1, y1, z1, mk):
    """An open slide flume between two points: floor, side walls, water strip."""
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ln = math.hypot(x1 - x0, y1 - y0)
    mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
    pitch = -math.degrees(math.atan2(z1 - z0, ln))
    B.box(mk, mx, my, mz - 40.0, ln, 140.0, 20.0, yaw=yaw, pitch=pitch)
    rad = math.radians(yaw + 90.0)
    for s in (-1.0, 1.0):
        ox, oy = math.cos(rad) * 78.0 * s, math.sin(rad) * 78.0 * s
        B.box(mk, mx + ox, my + oy, mz + 30.0, ln, 16.0, 80.0, yaw=yaw, pitch=pitch)
    B.box("water", mx, my, mz - 22.0, ln, 108.0, 14.0, yaw=yaw, pitch=pitch, shadow=False)
    bump("flume")


def build_fort(cx, cy):
    """TIKI TOT FORT: splash pad, two towers with a bridge, tipping bucket, two slide rides."""
    fx, fy = cx, cy + 7000.0
    B.box("pool_floor", fx, fy, DECK + 4.0, 3600.0, 2600.0, 16.0)
    B.box("water", fx, fy, DECK + 24.0, 3500.0, 2500.0, 32.0, shadow=False)
    B.box("stone_light", fx, fy - 1330.0, DECK + 40.0, 3700.0, 90.0, 80.0)
    B.box("stone_light", fx, fy + 1330.0, DECK + 40.0, 3700.0, 90.0, 80.0)
    B.box("stone_light", fx - 1830.0, fy, DECK + 40.0, 90.0, 2600.0, 80.0)
    B.box("stone_light", fx + 1830.0, fy, DECK + 40.0, 90.0, 2600.0, 80.0)
    spawn_swim("fort_pad", fx, fy, 3500.0, 2500.0, DECK + 12.0, DECK + 40.0)
    towers = [("a", fx - 900.0, fy + 600.0, 520.0), ("b", fx + 900.0, fy - 600.0, 420.0)]
    for key, tx, ty, top in towers:
        for px, py in ((tx - 70.0, ty - 70.0), (tx + 70.0, ty - 70.0),
                       (tx - 70.0, ty + 70.0), (tx + 70.0, ty + 70.0)):
            B.cyl("wood", px, py, DECK, DECK + top, 12.0)
        B.box("wood", tx, ty, DECK + top, 260.0, 260.0, 24.0)
        B.box("fabric_coral" if key == "a" else "fabric_teal", tx, ty, DECK + top + 130.0,
              340.0, 340.0, 16.0)
        B.cone("fabric_sun", tx, ty, DECK + top + 260.0, 260.0, 220.0)
        for k in range(6):
            B.box("wood", tx - 130.0, ty - 110.0 + k * 8.0, DECK + 40.0 + k * 70.0, 60.0, 220.0, 18.0)
    ax, ay, atop = towers[0][1], towers[0][2], towers[0][3]
    bx, by, btop = towers[1][1], towers[1][2], towers[1][3]
    B.bar("wood", ax + 130.0, ay, DECK + atop, bx - 130.0, by, DECK + btop, 40.0)
    B.bar("steel", ax + 130.0, ay - 90.0, DECK + atop + 90.0, bx - 130.0, by - 90.0, DECK + btop + 90.0, 6.0)
    B.bar("steel", ax + 130.0, ay + 90.0, DECK + atop + 90.0, bx - 130.0, by + 90.0, DECK + btop + 90.0, 6.0)
    kx, ky = fx + 1400.0, fy + 600.0
    for s in (-1.0, 1.0):
        B.cyl("wood", kx, ky + s * 130.0, DECK, DECK + 560.0, 14.0)
    B.cyl("steel", kx, ky - 130.0, DECK + 540.0, DECK + 540.0, 8.0)
    B.bar("steel", kx, ky - 130.0, DECK + 540.0, kx, ky + 130.0, DECK + 540.0, 8.0)
    B.cyl("fabric_coral", kx, ky, DECK + 400.0, DECK + 540.0, 95.0)
    B.cone("water", kx, ky, DECK + 200.0, 150.0, 380.0, shadow=False)
    B.box("foam", kx, ky, DECK + 45.0, 420.0, 420.0, 20.0, shadow=False)
    for k in range(6):
        jx, jy = fx - 1200.0 + (k % 3) * 700.0, fy - 800.0 + (k // 3) * 900.0
        B.cyl("steel", jx, jy, DECK + 12.0, DECK + 120.0, 6.0)
        B.sph("foam", jx, jy, DECK + 150.0, 45.0, 45.0, 50.0)
    B.cyl("stone_white", fx - 1400.0, fy - 700.0, DECK + 12.0, DECK + 90.0, 30.0)
    B.sph("fabric_teal", fx - 1400.0, fy - 700.0, DECK + 220.0, 190.0, 190.0, 90.0)
    B.box("foam", fx - 1400.0, fy - 700.0, DECK + 45.0, 380.0, 380.0, 18.0, shadow=False)
    text("fort_sign", "TIKI TOT FORT", fx, fy - 1330.0, DECK + 320.0, 0.0, 100.0)
    light("fort_a", ax, ay, DECK + atop + 200.0, 1000.0, 1400.0)
    light("fort_b", bx, by, DECK + btop + 200.0, 1000.0, 1400.0)
    light("fort_pad", fx, fy, DECK + 400.0, 1000.0, 1600.0)
    top_a = (ax, ay - 150.0, DECK + atop + 60.0)
    exit_a = (ax, fy - 1300.0, DECK + 60.0)
    pts_a = [(ax + (exit_a[0] - ax) * t, top_a[1] + (exit_a[1] - top_a[1]) * t,
              top_a[2] + (exit_a[2] - top_a[2]) * t) for t in [i / 6.0 for i in range(7)]]
    flume(top_a[0], top_a[1], top_a[2] - 60.0, exit_a[0], exit_a[1], exit_a[2] - 20.0, "slide_aqua")
    build_slide_ride(top_a, pts_a, 120.0, P + "slide_a", "slide_a")
    mid_b = (bx + 700.0, by + 300.0, DECK + btop - 140.0)
    exit_b = (bx + 500.0, fy - 1300.0, DECK + 60.0)
    top_b = (bx + 150.0, by, DECK + btop + 60.0)
    flume(top_b[0], top_b[1], top_b[2] - 60.0, mid_b[0], mid_b[1], mid_b[2] - 20.0, "slide_coral")
    flume(mid_b[0], mid_b[1], mid_b[2] - 20.0, exit_b[0], exit_b[1], exit_b[2] - 20.0, "slide_coral")
    pts_b = []
    for seg in ((top_b, mid_b, 3), (mid_b, exit_b, 4)):
        for t in [i / seg[2] for i in range(seg[2] + 1)]:
            if pts_b and t == 0.0:
                continue
            pts_b.append((seg[0][0] + (seg[1][0] - seg[0][0]) * t,
                          seg[0][1] + (seg[1][1] - seg[0][1]) * t,
                          seg[0][2] + (seg[1][2] - seg[0][2]) * t))
    build_slide_ride(top_b, pts_b, 120.0, P + "slide_b", "slide_b")
    bump("splash fort")
    log("splash fort: pad, 2 towers, bridge, tipping bucket, jets, mushroom, 2 slide rides")


def build_grove(cx, cy, gx, gy, name):
    """A hammock grove: sand patch, palms, hammocks, lantern posts."""
    B.cyl("sand", gx, gy, DECK, DECK + 10.0, 1500.0)
    for k in range(6):
        a = math.pi * k / 3.0 + 0.3
        B.mesh(PALM, gx + math.cos(a) * 1100.0, gy + math.sin(a) * 1100.0, DECK + 10.0,
               yaw=math.degrees(a) * 37.0 % 360.0, s=0.85)
        bump("palms")
    pairs = [((gx - 700.0, gy - 400.0), (gx - 200.0, gy - 500.0)),
             ((gx + 200.0, gy + 600.0), (gx + 700.0, gy + 500.0)),
             ((gx - 700.0, gy + 500.0), (gx - 250.0, gy + 650.0))]
    for (x0, y0), (x1, y1) in pairs:
        B.cyl("wood", x0, y0, DECK, DECK + 130.0, 10.0)
        B.cyl("wood", x1, y1, DECK, DECK + 130.0, 10.0)
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        B.box("fabric_teal", (x0 + mx) / 2.0, (y0 + my) / 2.0, DECK + 88.0,
              math.hypot(mx - x0, my - y0), 90.0, 8.0,
              yaw=math.degrees(math.atan2(my - y0, mx - x0)))
        B.box("fabric_teal", (x1 + mx) / 2.0, (y1 + my) / 2.0, DECK + 88.0,
              math.hypot(mx - x1, my - y1), 90.0, 8.0,
              yaw=math.degrees(math.atan2(my - y1, mx - x1)))
        B.box("cushion_white", mx, my, DECK + 72.0, 130.0, 80.0, 10.0, shadow=False,
              yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)))
    for k in range(4):
        a = math.pi * k / 2.0 + 0.6
        lx, ly = gx + math.cos(a) * 1450.0, gy + math.sin(a) * 1450.0
        B.cyl("black", lx, ly, DECK, DECK + 260.0, 5.0)
        B.sph("bulb", lx, ly, DECK + 270.0, 10.0, 10.0, 12.0)
    light(f"grove_{name}", gx, gy, DECK + 420.0, 900.0, 1400.0)
    bump("hammock groves")
    log(f"hammock grove {name}: sand, 6 palms, 3 hammocks at ({gx:.0f},{gy:.0f})")

def lounger(x, y, yaw, mk):
    B.box("wood", x, y, DECK + 30.0, 200.0, 70.0, 25.0, yaw=yaw)
    B.box(mk, x, y, DECK + 48.0, 190.0, 64.0, 14.0, yaw=yaw, shadow=False)
    rad = math.radians(yaw)
    B.box("cushion_white", x - math.cos(rad) * 70.0, y - math.sin(rad) * 70.0, DECK + 62.0,
          40.0, 56.0, 12.0, yaw=yaw + 12.0, shadow=False)
    bump("loungers")


def umbrella(x, y, mk):
    B.cyl("wood", x, y, DECK, DECK + 230.0, 6.0)
    B.cone(mk, x, y, DECK + 300.0, 170.0, 90.0)
    bump("umbrellas")


def build_deck(dx, dy, name, kiosk_name):
    """A hangout deck: loungers, umbrellas, daybed, bar kiosk, festoons, planters."""
    B.box("paver", dx, dy, DECK + 3.0, 2400.0, 1800.0, 12.0)
    lounger(dx - 700.0, dy - 400.0, 90.0, "fabric_teal")
    lounger(dx - 350.0, dy - 400.0, 90.0, "fabric_coral")
    lounger(dx + 350.0, dy - 400.0, 90.0, "fabric_teal")
    lounger(dx + 700.0, dy - 400.0, 90.0, "fabric_sun")
    umbrella(dx - 550.0, dy - 100.0, "fabric_coral")
    umbrella(dx + 550.0, dy - 100.0, "fabric_teal")
    B.box("wood", dx, dy + 450.0, DECK + 30.0, 230.0, 190.0, 40.0)
    B.box("cushion_white", dx, dy + 450.0, DECK + 56.0, 220.0, 180.0, 14.0, shadow=False)
    for px, py in ((dx - 110.0, dy + 360.0), (dx + 110.0, dy + 360.0),
                   (dx - 110.0, dy + 540.0), (dx + 110.0, dy + 540.0)):
        B.cyl("wood", px, py, DECK + 60.0, DECK + 300.0, 6.0)
    B.box("fabric_sun", dx, dy + 450.0, DECK + 308.0, 280.0, 240.0, 14.0)
    kx, ky = dx, dy - 700.0
    B.box("wood", kx, ky, DECK + 55.0, 300.0, 90.0, 110.0)
    B.box("table_top", kx, ky, DECK + 114.0, 330.0, 110.0, 8.0)
    for s in (-90.0, 0.0, 90.0):
        B.cyl("black", kx + s, ky - 120.0, DECK, DECK + 55.0, 16.0)
    B.box("fabric_teal", kx, ky - 120.0, DECK + 300.0, 420.0, 200.0, 14.0)
    for s in (-180.0, 180.0):
        B.cyl("black", kx + s, ky - 200.0, DECK, DECK + 300.0, 6.0)
        B.cyl("black", kx + s, ky - 40.0, DECK, DECK + 300.0, 6.0)
    text(f"kiosk_{name}", kiosk_name, kx, ky, DECK + 240.0, 0.0, 60.0)
    for px, py in ((dx - 1100.0, dy - 800.0), (dx + 1100.0, dy - 800.0),
                   (dx - 1100.0, dy + 800.0), (dx + 1100.0, dy + 800.0)):
        B.cyl("black", px, py, DECK, DECK + 340.0, 5.0)
        B.box("planter", px, py, DECK + 20.0, 60.0, 60.0, 40.0)
        B.box("soil", px, py, DECK + 42.0, 52.0, 52.0, 8.0)
    festoon((dx - 1100.0, dy - 800.0, DECK + 334.0), (dx + 1100.0, dy + 800.0, DECK + 334.0))
    festoon((dx + 1100.0, dy - 800.0, DECK + 334.0), (dx - 1100.0, dy + 800.0, DECK + 334.0))
    B.mesh(SHRUB, dx - 1100.0, dy + 800.0, DECK + 46.0, yaw=20.0, s=1.2)
    B.mesh(SHRUB, dx + 1100.0, dy - 800.0, DECK + 46.0, yaw=140.0, s=1.2)
    bump("shrubs", 2)
    light(f"deck_{name}", dx, dy, DECK + 380.0, 1100.0, 1600.0)
    bump("hangout decks")
    log(f"hangout deck {name}: loungers, daybed, kiosk {kiosk_name} at ({dx:.0f},{dy:.0f})")


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own wplx_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    plot = load_site()
    cx, cy = (plot["x0"] + plot["x1"]) / 2.0, (plot["y0"] + plot["y1"]) / 2.0
    px0, px1, py0, py1 = plot["x0"] + 400.0, plot["x1"] - 400.0, plot["y0"] + 400.0, plot["y1"] - 400.0

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    if not clear.is_clear(px0, px1, py0, py1, DECK - 500.0, DECK + 1500.0, margin=100.0,
                          what="river platform"):
        log("SKIP: river platform not clear: " + str(clear.blocked_by(
            px0, px1, py0, py1, DECK - 500.0, DECK + 1500.0)))
        SKIPPED.append("platform")
        return

    pts, total = loop_points(cx, cy)
    log(f"loop: {len(pts)} centreline points, {total / 100.0:.0f} m long (about 1 km)")

    build_platform(px0, px1, py0, py1)
    build_rim(px0, px1, py0, py1)
    build_channel(pts)
    build_swim_and_current(pts)
    build_cave(pts, cx, cy + LOOP_HL + LOOP_R, "north")
    build_cave(pts, cx - LOOP_R, cy - 6000.0, "west")
    build_falls(pts, centre_x_at(cx, cy, cy + 6000.0), cy + 6000.0, 1.0, "east")
    build_falls(pts, cx - LOOP_R, cy - 3000.0, -1.0, "west")
    build_swim_bar(cx, cy)
    build_entry(cx, cy)
    build_tubes(pts)
    build_bridge(centre_x_at(cx, cy, cy + 6000.0), cy + 6000.0, "north")
    build_bridge(2.0 * cx - centre_x_at(cx, cy, cy - 6000.0), cy - 6000.0, "south")
    build_fort(cx, cy)
    build_grove(cx, cy, cx - 500.0, cy - 7000.0, "south")
    build_grove(cx, cy, cx + 2500.0, cy - 6800.0, "palm")
    build_deck(cx - 2200.0, cy + 1000.0, "west_a", "PALM BAR")
    build_deck(cx + 2200.0, cy - 3500.0, "west_b", "CORAL BAR")
    clear.claim(px0, px1, py0, py1, DECK - 500.0, DECK + 1500.0)

    actors, pieces = B.flush()
    log(f"instanced {pieces} pieces in {actors} actors")
    spawn_texts()
    spawn_lights()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log("skipped pieces: " + (", ".join(SKIPPED) or "none")
        + f"; clearance-rejected final checks: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass

