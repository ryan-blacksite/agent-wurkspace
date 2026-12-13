"""amen_uptown: Uptown luxury tower amenities (job 297 of the office swarm).

SWARM.md row 297, word for word:
"Apartment amenities (add-only): Uptown luxury towers: rooftop infinity pools with glass edges, sky lounges,
a rooftop helipad club."

SWARM.md, "Apartment amenities (290-299, Dec 13)", word for word (the parts that bind this job):
- "Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything
  beautiful. Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix,
  Clearance, no people, no real brands, logs, self-review passes, no final pass."
- "Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can
  see under the surface, sand beaches that slope into the water ... Never water hidden inside a solid deck."
- "The amenities of the richest places in the world: lagoons and wave pools with beaches, slide towers ...
  rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire
  pits, palms, lifeguard stands, beach club lounges."
- "Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way city_rooftops finds roofs, 4 m
  from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."
- "For every slide or lazy river, write its centreline to unreal/Content/Rides/<prefix><n>.json ... and put an
  actor labelled <prefix>ride_<n> with the tag WurkRide at the top of the slide."

What it builds (label prefix amupx_, folder City/Amenities/Uptown, existing materials only, nothing created):
- Uptown is job 35's district (outskirts_plan "north": blocks A/B/C/D x N3/N4/N5) plus job 80's infill. Its lux
  tower roofs carry a lit glass crown and mast over nearly the whole slab (out_north.build_tower), so like
  hang_uptown this job finds they hold no 15 m x 15 m free roof and never builds on them. The roofs that do
  qualify are the hidden parking-garage roof slabs (25 m x 25 m, top deck car-free with edge screens and rails)
  and the long street-wall roof strips: a runtime scan over every Uptown block finds flat free roof expanses
  with downward traces that look past HLOD stand-ins and hidden actors, the way city_rooftops.roof_at does.
- On the qualifying roofs, placed largest-first with Clearance checks and claims:
  1. Rooftop infinity pools (one per garage roof): a pale-stone deck, a 12 m x 6 m basin with white submerged
     steps and a bench ledge visible under the city's water material, a dark wet-edge band at the waterline, a
     full glass infinity edge facing the Marina/bay view, a raised spa pool beside it, loungers, umbrellas, a
     pergola with string lights, topiary, lanterns and a lit invented-name sign.
  2. Sky lounges (garage roofs, then street-wall strips): a deck with a pergola bar and back-bar with lit
     bottles, a lounge set, a gas fire pit with armchairs, planters, lanterns, glass rails and a lit name sign.
  3. One rooftop helipad club on the largest free roof: a dark pad with a white ring, touchdown mark and green
     edge lights, a canopy pavilion with a bar and lounge, a windsock, glass windscreens and a lit AERIUM sign.
- No slides or lazy rivers are built (rooftop pools only), so no Rides JSONs and no WurkRide actors are needed.

Rules this script keeps:
- Additions only. Destroys only amupx_* actors at the start; never moves, hides or edits anything else.
- Every footprint is checked with city_clear.Clearance(own_prefix="amupx_") before anything is placed and
  claimed after; blocked or unroofed spots are skipped and logged. Pool modules additionally keep 4 m from
  rooftop plant, cores, ramps, masts and hatches (low edge screens and rails are allowed closer).
- Every module stands on the traced roof height under it and stays inside the discovered roof rectangle (1 m
  inset), inside Uptown's blocks, off job 34's sidewalks and asphalt.
- No people, no real brands, no browns. Invented names only.
- Repeated parts are instanced (one ISM actor per part mesh and material); lights cast no shadows.

Run in the live editor (PC session only, after jobs 35, 80 and 87):
    py "Scripts/amen_uptown.py"
Log: amen_uptown.txt next to this script.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "amupx_"
FOLDER = "City/Amenities/Uptown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "paving": [SF + "MI_SF_Paving", "/Game/City/Plazas/M_PLZ_Stone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "basin_pale": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "waterline": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Plazas/M_PLZ_Concrete"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "deck_dark": ["/Game/City/Plazas/M_PLZ_Black", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_TableTop"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "pad_green": ["/Game/City/Signage/M_SGN_GlowGreen", LX + "M_Lifex_BulbWarm"],
    "blade": ["/Game/City/Signage/M_SGN_Black", LX + "M_Lifex_Black"],
    "bottle": [SF + "MI_SF_Bottle", "/Game/City/Signage/M_SGN_GlowWarm"],
    "backbar": [SF + "MI_SF_DrumGlow", SF + "MI_SF_Panel_restaurant"],
    "interior": [SF + "MI_SF_Panel_restaurant"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

POOL_NAMES = ["CIEL", "AZURA", "LUMEN", "SERENE"]
LOUNGE_NAMES = ["NUAGE", "VELOURS", "HALO", "AERIE"]
HELI_NAME = "AERIUM"

POOL_W, POOL_D, POOL_H = 2000.0, 1400.0, 600.0
LOUNGE_W, LOUNGE_D, LOUNGE_H = 1000.0, 800.0, 600.0
HELI_W, HELI_D, HELI_H = 2000.0, 1600.0, 600.0
ROOF_STEP = 1000.0        # roof seed lattice (10 m)
INSET = 100.0             # module inset from the discovered roof edge
PLANT_KEEP = 400.0        # keep-out around rooftop plant, cores, ramps, masts, hatches
ALLOW_NEAR = ("gar_rail", "gar_screen", "parapet", "balustrade", "cornice")  # low edge rails, may sit closer
MIN_STREET_UP = 900.0     # a roof must stand this far above its block's street


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if unreal.EditorAssetLibrary.does_asset_exist(path):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "water", "jet", "glass", "bottle", "backbar", "pad_green")


class Batch:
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

    def boxc(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        self.box(label, mk, x, y, zc, sx, sy, sz, yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CYL, mk, xform(lx, ly, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                        r / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(lx, ly, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(lx, ly, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, size, rgb, yaw=0.0):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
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
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.rod(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, size, rgb, self.yaw + yaw)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ shared part builders (all in a Frame, z from the module deck)
def lounge_set(f, lx, ly, yaw):
    """Two cream loveseats facing each other over a stone coffee table (frame at deck top)."""
    sf = f.sub(lx, ly, yaw)
    for sy in (-150.0, 150.0):
        sf.box("sofa_base", "cream", 0.0, sy, 0.0, 40.0, 200.0, 90.0)
        sf.box("sofa_back", "cream", -98.0, sy, 40.0, 100.0, 12.0, 90.0)
        for ex in (-80.0, 80.0):
            sf.box("sofa_arm", "cream", ex, sy, 40.0, 70.0, 14.0, 90.0)
        for cx in (-45.0, 45.0):
            sf.box("sofa_cushion", "rattan", cx, sy, 40.0, 52.0, 80.0, 84.0)
    sf.box("coffee_top", "table_top", 0.0, 0.0, 0.0, 36.0, 120.0, 60.0)
    sf.box("coffee_base", "black", 0.0, 0.0, 0.0, 32.0, 100.0, 8.0)
    for ex in (-40.0, 40.0):
        for ey in (-20.0, 20.0):
            sf.box("coffee_leg", "black", ex, ey, 0.0, 32.0, 4.0, 4.0)
    bump("lounge sets")


def armchair(f, lx, ly, yaw, z0=0.0):
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "cream", 0.0, 0.0, 36.0, 44.0, 52.0, 52.0)
    cf.box("chair_back", "cream", -25.0, 0.0, 44.0, 92.0, 6.0, 50.0)
    for sy in (-24.0, 24.0):
        cf.box("chair_arm", "black", 0.0, sy, 44.0, 62.0, 48.0, 4.0)
    for dx, dy in ((-20.0, -20.0), (-20.0, 20.0), (20.0, -20.0), (20.0, 20.0)):
        cf.box("chair_leg", "black", dx, dy, 0.0, 36.0, 3.0, 3.0)
    bump("armchairs")


def lounger(f, lx, ly, yaw):
    """A pool lounger: dark frame, cream pad, tilted backrest (frame at deck top)."""
    lf = f.sub(lx, ly, yaw)
    lf.box("lounger_frame", "black", 0.0, 0.0, 0.0, 22.0, 170.0, 70.0)
    lf.box("lounger_pad", "cream", 0.0, 0.0, 22.0, 40.0, 170.0, 70.0)
    lf.box("lounger_back", "cream", 70.0, 0.0, 40.0, 102.0, 60.0, 70.0, pitch=-28.0)
    bump("loungers")


def umbrella(f, lx, ly):
    """A cream shade umbrella: pole, four tilted panels, brass finial."""
    uf = f.sub(lx, ly, 0.0)
    uf.cyl("umb_pole", "black", 0.0, 0.0, 0.0, 250.0, 2.5)
    for k in range(4):
        a = k * 90.0 + 45.0
        cx, cy = rel(0.0, 0.0, a, 105.0, 0.0)
        uf.boxc("umb_panel", "cream", cx, cy, 232.0, 150.0, 220.0, 2.5, yaw=a, pitch=-13.0)
    uf.cyl("umb_finial", "brass", 0.0, 0.0, 246.0, 262.0, 4.0)
    bump("umbrellas")


def bar_counter(f, lx, ly, yaw, length):
    """A back-lit bar counter with a stone top, brass foot rail and stools."""
    bf = f.sub(lx, ly, yaw)
    bf.box("bar_body", "black", 0.0, 0.0, 0.0, 108.0, length, 60.0)
    bf.box("bar_glow", "glow", 0.0, 31.0, 8.0, 100.0, 2.0, length - 20.0)
    bf.box("bar_top", "table_top", 0.0, 0.0, 108.0, 114.0, length + 20.0, 80.0)
    bf.rod("bar_rail", "brass", 0.0, 44.0, 24.0, length - 40.0, 1.8, pitch=90.0)
    n = max(2, int(length / 130.0))
    for i in range(n):
        x = -length / 2.0 + 65.0 + (length - 130.0) * i / max(1, n - 1)
        bf.cyl("stool_seat", "cream", x, 110.0, 74.0, 80.0, 22.0)
        bf.cyl("stool_stem", "black", x, 110.0, 8.0, 74.0, 2.5)
        bf.cyl("stool_foot", "brass", x, 110.0, 8.0, 12.0, 18.0)
    bump("bars")


def back_bar(f, lx, ly, yaw, length):
    """A back-bar: dark panel, two glass shelves of lit bottles, glow strip on top."""
    bf = f.sub(lx, ly, yaw)
    bf.box("back_panel", "backbar", 0.0, 0.0, 0.0, 250.0, length, 24.0)
    bf.box("back_top", "glow", 0.0, 0.0, 250.0, 258.0, length, 26.0)
    for z in (90.0, 170.0):
        bf.box("back_shelf", "glass", 0.0, 16.0, z, z + 3.0, length - 30.0, 30.0)
        n = max(3, int((length - 60.0) / 22.0))
        for i in range(n):
            x = -(n - 1) * 11.0 + i * 22.0
            h = 22.0 + ((i * 37) % 14)
            bf.box("back_bottle", "bottle", x, 16.0, z + 3.0, z + 3.0 + h, 7.0, 7.0)
    bump("back-bars")


def fire_pit(f, lx, ly):
    """A round stone fire pit with dark coals and a warm ember bed, four armchairs round it."""
    ff = f.sub(lx, ly, 0.0)
    ff.cyl("fire_ring", "stone", 0.0, 0.0, 0.0, 46.0, 70.0)
    ff.cyl("fire_inner", "black", 0.0, 0.0, 40.0, 46.0, 56.0)
    ff.cyl("fire_ember", "glow", 0.0, 0.0, 42.0, 48.0, 48.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        armchair(ff, *rel(0.0, 0.0, a, 170.0, 0.0), yaw=a + 180.0)
    bump("fire pits")


def planter_topiary(f, lx, ly, kind=0, size=1.0):
    """A carved stone planter with a clipped shrub ball, cone or two-ball stack."""
    pf = f.sub(lx, ly, 0.0)
    s = 80.0 * size
    pf.box("planter_base", "planter", 0.0, 0.0, -2.0, 12.0, s + 16.0, s + 16.0)
    pf.box("planter_body", "planter", 0.0, 0.0, 12.0, 72.0 * size, s, s)
    pf.box("planter_lip", "planter", 0.0, 0.0, 72.0 * size, 82.0 * size, s + 12.0, s + 12.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 76.0 * size, 80.0 * size, s - 4.0, s - 4.0)
    top = 80.0 * size
    if kind == 0:
        pf.ell("topiary", "leaf", 0.0, 0.0, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        pf.box("topiary_cone", "leaf", 0.0, 0.0, top - 5.0, top + 150.0 * size, 84.0 * size, 84.0 * size)
    else:
        pf.cyl("topiary_stem", "black", 0.0, 0.0, top - 5.0, top + 70.0 * size, 3.0)
        pf.ell("topiary", "leaf", 0.0, 0.0, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        pf.ell("topiary", "leaf", 0.0, 0.0, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("planters")


def lantern_post(f, lx, ly, h=420.0, lit=True):
    """A black lantern post: stepped base, pole, warm glass lantern, cap."""
    lf = f.sub(lx, ly, 0.0)
    lf.cyl("lamp_base", "black", 0.0, 0.0, -2.0, 40.0, 16.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 38.0, h - 50.0, 6.0)
    lf.cyl("lamp_collar", "brass", 0.0, 0.0, h - 52.0, h - 44.0, 8.0)
    lf.box("lamp_glass", "lantern", 0.0, 0.0, h - 44.0, h + 16.0, 30.0, 30.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 14.0, h + 44.0, 52.0, 52.0)
    if lit:
        lf.light("lamp", 0.0, 0.0, h - 10.0, 700.0, 800.0)
    bump("lanterns")


def pergola(f, lx, ly, yaw, w, d, lights=True):
    """A black pergola: four posts, slatted top, warm string bulbs between posts."""
    pf = f.sub(lx, ly, yaw)
    h = 320.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_post", "black", sx * (w / 2.0 - 15.0), sy * (d / 2.0 - 15.0), 0.0, h, 14.0, 14.0)
            pf.box("perg_foot", "stone", sx * (w / 2.0 - 15.0), sy * (d / 2.0 - 15.0), -2.0, 10.0, 40.0, 40.0)
    pf.box("perg_beam", "black", 0.0, d / 2.0 - 15.0, h, h + 16.0, w, 12.0)
    pf.box("perg_beam", "black", 0.0, -d / 2.0 + 15.0, h, h + 16.0, w, 12.0)
    n = max(3, int(w / 90.0))
    for i in range(n):
        x = -w / 2.0 + w * i / (n - 1)
        pf.box("perg_slat", "black", x, 0.0, h + 16.0, h + 22.0, 8.0, d)
    if lights:
        for sy in (-1.0, 1.0):
            y = sy * (d / 2.0 - 15.0)
            m = max(4, int(w / 40.0))
            for i in range(m + 1):
                x = -w / 2.0 + 15.0 + (w - 30.0) * i / m
                sag = 26.0 * math.sin(math.pi * i / m)
                pf.ell("festoon", "bulb", x, y, h - 22.0 - sag, 3.2, 3.2, 4.2)
            pf.rod("festoon_wire", "black", 0.0, y, h - 30.0, w - 30.0, 0.8, pitch=90.0)
        pf.light("pergola", 0.0, 0.0, h - 60.0, 900.0, 1100.0)
    bump("pergolas")


def name_sign(f, name, lx, ly, yaw=0.0):
    """A lit sign board: brass posts, black blade, warm glow cap, invented name in warm letters."""
    sf = f.sub(lx, ly, yaw)
    for sy in (-1.0, 1.0):
        sf.cyl("sign_post", "brass", 0.0, sy * 90.0, 0.0, 300.0, 3.5)
    sf.box("sign_blade", "blade", 0.0, 0.0, 170.0, 290.0, 8.0, 220.0)
    sf.box("sign_cap", "glow", 0.0, 0.0, 290.0, 296.0, 10.0, 224.0)
    key = name.lower().replace(" ", "_")[:24]
    sf.text("sign_" + key, name, 6.0, 0.0, 230.0, 44.0, (255, 214, 170))
    bump("name signs")


def glass_rail(f, cx, cy, w, d, h=102.0):
    """A glass safety rail round a deck rectangle (frame at deck top): glass panels, steel posts, brass rail."""
    for i in range(int(w / 150.0) + 1):
        x = -w / 2.0 + w * i / max(1, int(w / 150.0))
        for sy in (-1.0, 1.0):
            f.box("rail_post", "steel", cx + x, cy + sy * d / 2.0, 0.0, h, 5.0, 5.0)
    for j in range(int(d / 150.0) + 1):
        y = -d / 2.0 + d * j / max(1, int(d / 150.0))
        for sx in (-1.0, 1.0):
            f.box("rail_post", "steel", cx + sx * w / 2.0, cy + y, 0.0, h, 5.0, 5.0)
    for sy in (-1.0, 1.0):
        f.box("rail_glass", "glass", cx, cy + sy * d / 2.0, 0.0, h, w, 2.5)
        f.box("rail_top", "brass", cx, cy + sy * d / 2.0, h, h + 5.0, w, 6.0)
    for sx in (-1.0, 1.0):
        f.box("rail_glass", "glass", cx + sx * w / 2.0, cy, 0.0, h, 2.5, d)
        f.box("rail_top", "brass", cx + sx * w / 2.0, cy, h, h + 5.0, 6.0, d)
    bump("glass rails")


# ------------------------------------------------------------------ the three modules (f: Frame at module centre, oz = roof top)
def build_pool(f, name):
    """A rooftop infinity pool: stone deck, 12 m x 6 m basin with submerged steps and bench under the city's
    water, a dark wet-edge frame, a full glass infinity edge on the +x (view) side, a raised spa, loungers
    facing the view, umbrellas, a pergola lounge corner, topiary, lanterns and a lit name sign."""
    f.box("deck", "paving", 0.0, 0.0, 0.0, 8.0, POOL_W, POOL_D)
    f.box("deck_border", "granite", 0.0, 0.0, 8.0, 9.5, POOL_W - 60.0, POOL_D - 60.0)
    f = f.sub(0.0, 0.0, 0.0, z=8.0)
    bx, bw, bd = -300.0, 1200.0, 600.0
    f.box("basin_floor", "basin_pale", bx, 0.0, 0.0, 6.0, bw, bd)
    for sy in (-1.0, 1.0):
        f.box("basin_wall", "stone", bx, sy * (bd / 2.0 - 10.0), 0.0, 90.0, bw, 20.0)
    f.box("basin_wall_w", "stone", bx - bw / 2.0 + 10.0, 0.0, 0.0, 90.0, 20.0, bd)
    f.box("pool_water", "water", bx, 0.0, 41.0, 47.0, bw - 24.0, bd - 44.0)
    for sy in (-1.0, 1.0):
        f.box("wet_edge", "waterline", bx, sy * (bd / 2.0 - 34.0), 47.0, 48.5, bw - 24.0, 12.0)
    for ex in (-1.0, 1.0):
        f.box("wet_edge", "waterline", bx + ex * (bw / 2.0 - 18.0), 0.0, 47.0, 48.5, 12.0, 518.0)
    for sy in (-1.0, 1.0):
        f.box("pool_coping", "white", bx, sy * (bd / 2.0 - 10.0), 90.0, 98.0, bw + 40.0, 40.0)
    f.box("pool_coping_w", "white", bx - bw / 2.0 + 10.0, 0.0, 90.0, 98.0, 40.0, bd - 40.0)
    for k in range(3):
        f.box("pool_step", "basin_pale", bx - bw / 2.0 + 80.0 + k * 90.0, 0.0, 0.0, 52.0 - k * 15.0, 90.0,
              bd - 120.0)
    f.box("pool_bench", "basin_pale", bx, -210.0, 6.0, 32.0, bw - 200.0, 90.0)
    f.box("infinity_glass", "glass", bx + bw / 2.0 - 10.0, 0.0, 0.0, 50.0, 3.0, bd - 20.0)
    for i in range(9):
        y = -bd / 2.0 + 20.0 + (bd - 40.0) * i / 8
        f.box("infinity_post", "steel", bx + bw / 2.0 - 10.0, y, 0.0, 50.0, 5.0, 5.0)
    f.box("infinity_rail", "brass", bx + bw / 2.0 - 10.0, 0.0, 50.0, 55.0, 6.0, bd - 20.0)
    sx, sy = 520.0, -420.0
    f.box("spa_floor", "basin_pale", sx, sy, 0.0, 6.0, 380.0, 280.0)
    for dyy in (-1.0, 1.0):
        f.box("spa_wall", "stone", sx, sy + dyy * 130.0, 0.0, 100.0, 380.0, 20.0)
    for exx in (-1.0, 1.0):
        f.box("spa_wall", "stone", sx + exx * 180.0, sy, 0.0, 100.0, 20.0, 280.0)
    f.box("spa_water", "water", sx, sy, 80.0, 90.0, 336.0, 236.0)
    f.box("spa_bench", "basin_pale", sx, sy - 60.0, 6.0, 62.0, 300.0, 70.0)
    for dy in (-60.0, 60.0):
        f.cyl("spa_jet", "jet", sx + 60.0, sy + dy, 90.0, 104.0, 4.0)
    for dyy in (-1.0, 1.0):
        f.box("spa_coping", "white", sx, sy + dyy * 135.0, 100.0, 108.0, 440.0, 30.0)
    for exx in (-1.0, 1.0):
        f.box("spa_coping", "white", sx + exx * 185.0, sy, 100.0, 108.0, 30.0, 280.0)
    for i, y in enumerate((-420.0, -140.0, 140.0, 420.0)):
        lounger(f.sub(870.0, y, 180.0), 0.0, 0.0, 0.0)
        if i in (0, 3):
            umbrella(f, 870.0, y - 140.0 if y < 0.0 else y + 140.0)
    pergola(f, -550.0, -420.0, 0.0, 560.0, 420.0)
    lounge_set(f.sub(-550.0, -420.0, 0.0), 0.0, 0.0, 0.0)
    planter_topiary(f, -880.0, 620.0, 1)
    planter_topiary(f, 880.0, 620.0, 0)
    planter_topiary(f, 880.0, -620.0, 2)
    lantern_post(f, -880.0, -620.0, lit=False)
    lantern_post(f, 300.0, 620.0)
    name_sign(f, name, 880.0, 0.0)
    f.light("pool", bx, 150.0, 200.0, 800.0, 1100.0)
    glass_rail(f, 0.0, 0.0, POOL_W - 40.0, POOL_D - 40.0)
    bump("pools")


def build_lounge(f, name):
    """A sky lounge: pergola bar with back-bar and lit bottles, lounge set, gas fire pit with armchairs,
    planters, a lantern, glass rails and a lit name sign."""
    f.box("deck", "paving", 0.0, 0.0, 0.0, 8.0, LOUNGE_W, LOUNGE_D)
    f.box("deck_border", "granite", 0.0, 0.0, 8.0, 9.5, LOUNGE_W - 60.0, LOUNGE_D - 60.0)
    f = f.sub(0.0, 0.0, 0.0, z=8.0)
    pergola(f, -60.0, 40.0, 0.0, 560.0, 440.0)
    bar_counter(f, -60.0, -100.0, 0.0, 420.0)
    back_bar(f, -60.0, -260.0, 0.0, 420.0)
    lounge_set(f.sub(210.0, 200.0, -90.0), 0.0, 0.0, 0.0)
    fire_pit(f, 330.0, -160.0)
    planter_topiary(f, -430.0, 320.0, 2)
    planter_topiary(f, -430.0, -320.0, 0)
    lantern_post(f, 440.0, 330.0)
    name_sign(f, name, -430.0, 60.0)
    f.light("lounge", -60.0, 40.0, 280.0, 800.0, 1000.0)
    glass_rail(f, 0.0, 0.0, LOUNGE_W - 40.0, LOUNGE_D - 40.0)
    bump("sky lounges")


def build_helipad(f, name):
    """A rooftop helipad club: dark pad with white ring, touchdown mark and green edge lights, a canopy pavilion
    with bar and lounge, a windsock, a windscreen and the lit club sign. No open flame beside the pad."""
    f.box("deck", "paving", 0.0, 0.0, 0.0, 8.0, HELI_W, HELI_D)
    f.box("deck_border", "granite", 0.0, 0.0, 8.0, 9.5, HELI_W - 60.0, HELI_D - 60.0)
    f = f.sub(0.0, 0.0, 0.0, z=8.0)
    px = -380.0
    f.cyl("pad_ring", "white", px, 0.0, 0.0, 2.0, 540.0)
    f.cyl("pad_deck", "deck_dark", px, 0.0, 0.0, 6.0, 500.0)
    f.cyl("pad_circle", "white", px, 0.0, 6.0, 7.5, 180.0)
    f.box("pad_h_bar", "white", px, 0.0, 6.0, 7.5, 60.0, 200.0)
    f.box("pad_h_left", "white", px - 70.0, 0.0, 6.0, 7.5, 2.0, 200.0)
    f.box("pad_h_right", "white", px + 70.0, 0.0, 6.0, 7.5, 2.0, 200.0)
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        ex, ey = px + 560.0 * math.cos(a), 560.0 * math.sin(a)
        f.cyl("pad_light_base", "black", ex, ey, 0.0, 10.0, 8.0)
        f.cyl("pad_light", "pad_green", ex, ey, 10.0, 24.0, 6.0)
    f.box("screen_glass", "glass", 200.0, 0.0, 0.0, 110.0, 3.0, 900.0)
    f.box("screen_rail", "brass", 200.0, 0.0, 110.0, 116.0, 6.0, 900.0)
    for i in range(7):
        y = -450.0 + i * 150.0
        f.box("screen_post", "steel", 200.0, y, 0.0, 110.0, 5.0, 5.0)
    vx = 620.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("pav_post", "black", vx + sx * 320.0, sy * 230.0, 0.0, 320.0, 14.0, 14.0)
    f.box("pav_canopy", "black", vx, 0.0, 320.0, 342.0, 700.0, 520.0)
    f.box("pav_soffit", "glow", vx, 0.0, 318.0, 320.0, 640.0, 460.0)
    bar_counter(f, vx - 220.0, -80.0, 0.0, 380.0)
    back_bar(f, vx - 220.0, -260.0, 0.0, 380.0)
    lounge_set(f.sub(vx + 140.0, 80.0, 90.0), 0.0, 0.0, 0.0)
    planter_topiary(f, 140.0, 330.0, 0)
    lantern_post(f, 950.0, -300.0)
    f.cyl("sock_pole", "brass", 240.0, -320.0, 0.0, 412.0, 4.0)
    f.cyl("sock", "cream", 240.0, -280.0, 372.0, 404.0, 14.0)
    f.cyl("sock_tip", "brass", 240.0, -258.0, 380.0, 396.0, 5.0)
    name_sign(f, name, 970.0, 100.0)
    f.light("heli_bar", vx - 220.0, -80.0, 280.0, 800.0, 1000.0)
    f.light("heli_pad", px, 0.0, 120.0, 600.0, 1400.0, (210, 235, 255))
    glass_rail(f, 0.0, 0.0, HELI_W - 40.0, HELI_D - 40.0)
    bump("helipad clubs")


# ------------------------------------------------------------------ roof finding (the way city_rooftops finds roofs)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every mesh they own is hidden."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_class(label):
    """The roof-slab part behind an Uptown actor label, or None. Batch actors are labelled
    <prefix><part>_<material>_<mesh>, so garage slabs read onorx_gar_slab_... and tower slabs tw_roof."""
    for prefix in ("onorx_", "upix_"):
        if label.startswith(prefix):
            rest = label[len(prefix):]
            if rest.startswith("gar_slab"):
                return "slab"
            if rest.startswith("tw_roof") or rest.startswith("club_roof") or rest.startswith("roof_roof"):
                return "roof"
    return None


def trace_top(x, y, world):
    """Highest hit under x, y, looking past HLOD stand-ins, hidden actors and our own pieces."""
    ignore = list(_IGN)
    for _ in range(10):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        cls = actor.get_class().get_name()
        if "HLOD" in label or "HLOD" in cls or label.startswith(P):
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)
            continue
        return t[5].z, label
    return None, ""


def block_rect(name):
    col, row = name.split("-")
    x0, x1 = OP.ALL_COLS[col]
    y0, y1 = OP.ALL_ROWS[row]
    return x0, x1, y0, y1


def street_level(clear, x0, x1, y0, y1):
    """Median traced ground just outside the block line (sidewalks and streets); fallback is grid level.
    Uses the HLOD-skipping trace: clear.ground can sit on the World Partition HLOD proxy at z 0."""
    zs = []
    pts = []
    for i in range(3):
        t = (i + 0.5) / 3.0
        x = x0 + (x1 - x0) * t
        pts += [(x, y0 - 400.0), (x, y1 + 400.0)]
    for i in range(3):
        t = (i + 0.5) / 3.0
        y = y0 + (y1 - y0) * t
        pts += [(x0 - 400.0, y), (x1 + 400.0, y)]
    for x, y in pts:
        z, _lb = trace_top(x, y, clear.world)
        if z is not None:
            zs.append(z)
    if not zs:
        return -3800.0
    zs.sort()
    return zs[len(zs) // 2]


def agree(clear_world, cls, z, x, y):
    zz, lb = trace_top(x, y, clear_world)
    return zz is not None and abs(zz - z) <= 60.0 and roof_class(lb) == cls


def expand_rect(clear_world, cls, z, sx, sy):
    """Grow a roof rectangle from a seed while the traces agree; shrink 1 m off the edge furniture."""
    x0 = x1 = sx
    y0 = y1 = sy
    for _ in range(12):
        nx = x1 + 200.0
        if agree(clear_world, cls, z, nx, (y0 + y1) / 2.0):
            x1 = nx
        else:
            break
    for _ in range(12):
        nx = x0 - 200.0
        if agree(clear_world, cls, z, nx, (y0 + y1) / 2.0):
            x0 = nx
        else:
            break
    for _ in range(12):
        ny = y1 + 200.0
        if agree(clear_world, cls, z, (x0 + x1) / 2.0, ny):
            y1 = ny
        else:
            break
    for _ in range(12):
        ny = y0 - 200.0
        if agree(clear_world, cls, z, (x0 + x1) / 2.0, ny):
            y0 = ny
        else:
            break
    good = total = 0
    x = x0 + 250.0
    while x <= x1 - 250.0 + 1.0:
        y = y0 + 250.0
        while y <= y1 - 250.0 + 1.0:
            total += 1
            if agree(clear_world, cls, z, x, y):
                good += 1
            y += 500.0
        x += 500.0
    if total and good / total < 0.66:
        return None
    return (x0 + INSET, x1 - INSET, y0 + INSET, y1 - INSET)


def find_roofs(clear):
    """Every flat free Uptown roof expanse: (class, z, rect). Towers self-exclude (their crowns break the
    flatness check); terraces never seed (too small for the lattice to trust)."""
    roofs = []
    blocks = DP.theme_blocks("uptown")
    log(f"{len(blocks)} Uptown blocks: {', '.join(blocks)}")
    for block in blocks:
        x0, x1, y0, y1 = block_rect(block)
        street = street_level(clear, x0, x1, y0, y1)
        y = y0 + 1500.0 + ROOF_STEP / 2.0
        while y < y1 - 1500.0:
            x = x0 + 1500.0 + ROOF_STEP / 2.0
            while x < x1 - 1500.0:
                z, lb = trace_top(x, y, clear.world)
                cls = roof_class(lb) if z is not None else None
                if cls is not None and z >= street + MIN_STREET_UP:
                    rect = expand_rect(clear.world, cls, z, x, y)
                    if rect is not None and rect[1] - rect[0] >= 800.0 and rect[3] - rect[2] >= 800.0:
                        if not any(r[0] == cls and abs(r[1] - z) <= 100.0 and
                                   r[2][0] < rect[1] and rect[0] < r[2][1] and
                                   r[2][2] < rect[3] and rect[2] < r[2][3] for r in roofs):
                            roofs.append((cls, z, rect, block))
                            log(f"roof on {block}: {cls} at z {z:.0f}, "
                                f"{rect[1] - rect[0]:.0f} x {rect[3] - rect[2]:.0f} cm")
                        else:
                            log(f"roof on {block}: {cls} at z {z:.0f} merges with a known roof")
                    elif rect is None:
                        log(f"skip ragged roof seed on {block} ({cls} at {x:.0f},{y:.0f},{z:.0f})")
                x += ROOF_STEP
            y += ROOF_STEP
    roofs.sort(key=lambda r: (-(r[2][1] - r[2][0]) * (r[2][3] - r[2][2])), )
    return roofs


# ------------------------------------------------------------------ placement
def plant_blocked(clear, x0, x1, y0, y1, z, h):
    """Any rooftop plant, core, ramp, mast or hatch within PLANT_KEEP of the box (low edge screens and rails
    are allowed closer). Own claims are skipped."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z + 1.0, z + h), max(z + 1.0, z + h))
    for i in clear._hits(q, PLANT_KEEP):
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if any(k in lb for k in ALLOW_NEAR):
            continue
        return lb
    return None


def roof_holds(world, cls, z, cx, cy, w, d):
    """The module footprint stands wholly on one flat roof: rim (inset 60) and interior all agree."""
    pts = []
    for ix in (-1.0, 0.0, 1.0):
        for iy in (-1.0, 0.0, 1.0):
            pts.append((cx + ix * (w / 2.0 - 60.0), cy + iy * (d / 2.0 - 60.0)))
    for lx, ly in pts:
        if not agree(world, cls, z, lx, ly):
            return False
    return True


def try_place(clear, b, world, roof, w, d, h, builder, name):
    """First-fit a module on its side inside the roof rect: clearance, 4 m plant rule, flat-roof check, claim."""
    cls, z, rect, block = roof
    x0, x1, y0, y1 = rect
    best = None
    cy = y0 + d / 2.0 + INSET
    while cy <= y1 - d / 2.0 - INSET + 1.0:
        cx = x0 + w / 2.0 + INSET
        while cx <= x1 - w / 2.0 - INSET + 1.0:
            if roof_holds(world, cls, z, cx, cy, w, d):
                if best is None:
                    best = (cx, cy)
                break
            cx += 200.0
        if best is not None:
            break
        cy += 200.0
    if best is None:
        log(f"skip '{name}': no flat {w:.0f}x{d:.0f} field on the {block} {cls} roof")
        SKIPPED.append(name)
        return False
    cx, cy = best
    bx0, bx1, by0, by1 = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
    if not clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + h, margin=50.0, what=f"{name} on {block}"):
        SKIPPED.append(name)
        return False
    blocker = plant_blocked(clear, bx0, bx1, by0, by1, z, h)
    if blocker is not None:
        log(f"skip '{name}': roof plant within 4 m ({blocker})")
        SKIPPED.append(name)
        return False
    f = Frame(b, cx, cy, z)
    builder(f, name)
    clear.claim(bx0, bx1, by0, by1, z + 1.0, z + h)
    log(f"place '{name}' on the {block} {cls} roof at ({cx:.0f},{cy:.0f},{z:.0f})")
    bump("places")
    return True


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")

    roofs = find_roofs(clear)
    if not roofs:
        log("no flat Uptown roofs in the level (jobs 35/80 may not be run yet): nothing built")
        return
    slabs = [r for r in roofs if r[0] == "slab"]
    strips = [r for r in roofs if r[0] == "roof"]
    log(f"candidate roofs: {len(slabs)} garage slabs, {len(strips)} roof strips")

    b = Batch()
    pools = 0
    for i, name in enumerate(POOL_NAMES):
        if i >= len(slabs):
            break
        if try_place(clear, b, clear.world, slabs[i], POOL_W, POOL_D, POOL_H, build_pool, name + " Pool"):
            pools += 1
    if not slabs:
        log("no 15 m x 15 m garage roof free: no infinity pools (tower crowns cover the tower slabs)")
        SKIPPED.append("infinity pools (no qualifying roof)")
    lounges = 0
    targets = (slabs + strips) or roofs
    for i, name in enumerate(LOUNGE_NAMES):
        if i >= len(targets):
            break
        if try_place(clear, b, clear.world, targets[i], LOUNGE_W, LOUNGE_D, LOUNGE_H,
                     build_lounge, name + " Lounge"):
            lounges += 1
    heli = False
    if slabs:
        heli = try_place(clear, b, clear.world, slabs[0], HELI_W, HELI_D, HELI_H,
                         build_helipad, HELI_NAME + " Helipad Club")
    else:
        SKIPPED.append("helipad club (no qualifying roof)")
    if not heli and slabs:
        log("helipad club skipped: no room left beside the pools and lounges")

    b.flush()
    log(f"pools: {pools}, sky lounges: {lounges}, helipad clubs: {1 if heli else 0}")
    log("no slides or lazy rivers built: no Rides JSONs and no WurkRide actors needed")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped: {SKIPPED}")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
