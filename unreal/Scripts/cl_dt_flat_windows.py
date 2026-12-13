"""cl_dt_flat_windows: Downtown flat glowing windows (cleanup job 220 of the office swarm).

SWARM.md table row 220, word for word:
"Cleanup: Downtown A-N3 tower and D-S3: real glass windows with varied rooms | cl220x_ | City/Cleanup/Windows"

CLEANUP_NOTES.md heading "Downtown: Flat glowing windows", word for word:
- Where: the tower on A-N3 (about x -13000, y 27000) and the building on D-S3.
- What's wrong: Each lit window on A-N3 shows the same flat picture of a desk. The D-S3 windows are
  plain white glowing squares.
- Done looks like: Windows show glass with reflections and varied rooms behind, and no two neighbours look the same.

What it builds (label prefix cl220x_, folder City/Cleanup/Windows, existing materials only, no new assets):
- An overlay retrofit on the existing upper-floor window panes of those two blocks: a slim dark-metal frame
  round each old pane, a reflective glass face, a varied room behind it (warm office, cafe, boutique, jewel,
  library, curtained or blinded daylight, dark night glass), slim mullions and transom, and a projecting
  stone sill. Every overlay sits 1 to 8 cm proud of the old facade, so no surface shares a plane with the old
  pane (no flicker) and no existing actor is moved, re-materialled or edited.
- Which panes: at run time it reads the window-pane instances the source jobs placed (onorx_ curtain-wall
  and punched panes on A-N3, resx_ apartment panes on D-S3), keeps the ones whose centre falls inside the
  block, and builds one overlay per pane at the pane's own position and yaw. Ground-floor shopfront glass
  (sf_glass, shop_glass) is left alone: those fronts already have real rooms behind them.
- No two neighbours look the same: the room material is drawn from a seeded shuffle and re-rolled whenever
  it would repeat the previous pane on the same run, plus random blinds (none / lower blind / upper blind /
  full curtain) per pane.

Safety (Ryan: "Be careful they don't destroy any of the city that's already built that we like"):
- Additions only. The only actors destroyed are cl220x_* at the start. Nothing else is destroyed, moved,
  re-materialled or hidden.
- Every overlay is checked with city_clear.Clearance (margin 0, the pieces hug the facade) and claimed after;
  blocked panes are skipped and logged. Everything stays inside the A-N3 and D-S3 block rects.
- No lights are added (emissive materials only), no text, no people, no brands.

Run in the live editor (PC session only):
    py "Scripts/cl_dt_flat_windows.py"
Log: cl_dt_flat_windows.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

P = "cl220x_"
FOLDER = "City/Cleanup/Windows"

CUBE = "/Engine/BasicShapes/Cube"

# Existing materials only (first loadable path per key wins; the run stops before destroying
# anything when a key has nothing loadable).
MATS = {
    "glass_clear": ["/Game/City/Storefronts/M_SF_Glass"],
    "glass_dark": ["/Game/City/Rooftops/M_Roof_Glass", "/Game/City/Storefronts/M_SF_GlassUpper"],
    "frame": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "sill": ["/Game/City/Storefronts/M_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "room_warm": ["/Game/City/Storefronts/M_SF_Panel_upper",
                  "/Game/City/Storefronts/M_SF_Panel_upper_dining"],
    "room_cafe": ["/Game/City/Storefronts/M_SF_Panel_cafe"],
    "room_boutique": ["/Game/City/Storefronts/M_SF_Panel_boutique"],
    "room_jewel": ["/Game/City/Storefronts/M_SF_Panel_jewel"],
    "room_library": ["/Game/City/Storefronts/M_SF_Panel_library"],
    "room_dine": ["/Game/City/Storefronts/M_SF_Panel_upper_dining",
                  "/Game/City/Storefronts/M_SF_Panel_restaurant"],
    "blind": ["/Game/City/Storefronts/M_SF_DimBlinds"],
    "curtain": ["/Game/City/Storefronts/M_SF_DimCurtain"],
    "dark": ["/Game/City/Storefronts/M_SF_GlassUpper"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
}

# Instance labels that are upper-floor window panes (never shopfront glass, trim, sills or rails).
PANE_LABELS = ("win_pane", "win_plain", "win_glass", "cw_pane", "drum_window", "lantern_window")
SKIP_LABELS = ("sf_", "shop_", "rail_", "bal_", "frame", "mull", "sill", "surround", "riser",
               "reveal", "spandrel", "transom", "cornice", "dentil", "quoin", "pilaster")

# Retrofit size per pane kind (width along the facade, height): generous enough to cover the old pane.
SIZES = {
    "cw_pane": (160.0, 250.0),
    "win_pane": (165.0, 225.0),
    "win_plain": (145.0, 210.0),
    "win_glass": (230.0, 200.0),
    "drum_window": (80.0, 175.0),
    "lantern_window": (50.0, 85.0),
}

BLOCKS = ("A-N3", "D-S3")
MAX_PANES = 4000  # safety cap; the rest are logged and skipped

L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_mesh_cache = {}


def _mesh(m):
    if not isinstance(m, str):
        return m
    if m not in _mesh_cache:
        _mesh_cache[m] = unreal.load_asset(m)
    return _mesh_cache[m]


def ism_actor(label, mesh, mat, transforms, shadow=True):
    a = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(_mesh(mesh))
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh, material): one actor per entry."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        mp = mesh if isinstance(mesh, str) else mesh.get_path_name()
        k = (key, mp, mat.get_path_name() if mat is not None else "")
        e = self.q.get(k)
        if e is None:
            e = self.q[k] = [mesh, mat, [], shadow]
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return  # never a zero-size piece
        self.add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def flush(self):
        seen = {}
        n = 0
        for k in sorted(self.q):
            mesh, mat, ts, shadow = self.q[k]
            i = seen.get(k[0], 0) + 1
            seen[k[0]] = i
            ism_actor(k[0] if i == 1 else "%s_%d" % (k[0], i), mesh, mat, ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


def load_materials():
    out = {}
    for key, paths in MATS.items():
        for path in paths:
            m = unreal.load_asset(path)
            if m is not None:
                out[key] = m
                break
        if key not in out:
            raise RuntimeError("material missing for %s (tried %s): stop, nothing destroyed" % (key, paths))
    return out


def rect_of(block):
    return OP.block(block)


def inside(x, y, rect, inset=100.0):
    x0, x1, y0, y1 = rect
    return (x0 + inset) <= x <= (x1 - inset) and (y0 + inset) <= y <= (y1 - inset)


def is_pane_label(label):
    low = label.lower()
    if label.startswith(P):
        return None
    for s in SKIP_LABELS:
        if s in low:
            return None
    for pane in PANE_LABELS:
        if pane in low:
            return pane
    return None


def collect_panes(eas, rects):
    """(pane_kind, actor_label, x, y, z, yaw) for every window-pane instance whose centre is inside rects."""
    panes = []
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            continue
        if not (label.startswith("onorx_") or label.startswith("resx_")):
            continue
        kind = is_pane_label(label)
        if kind is None:
            continue
        try:
            comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        for c in comps:
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    t = c.get_instance_transform(i, True)
                except Exception:  # noqa: BLE001
                    continue
                try:
                    p = t.translation
                    yaw = float(t.rotation.rotator().yaw)
                except Exception:  # noqa: BLE001
                    continue
                for r in rects:
                    if inside(p.x, p.y, r):
                        panes.append((kind, label, float(p.x), float(p.y), float(p.z), yaw))
                        break
    return panes


def overlay(b, M, rng, cx, cy, zc, yaw, w, h, room_keys, last):
    """One retrofit window centred at (cx, cy, zc), facing yaw (local +x out of the wall).

    Stack along x (cm out from the old pane centre at x=-3): backplate -0.5..+0.5, blind layer
    +1.1..+1.7, glass +2.3..+3.3, mullions +3.8..+5.0, frame bars -2..+6, sill to +9 and below the
    bottom bar. Nothing is coplanar with the old pane or with its neighbours in the stack.
    """
    rad = math.radians(yaw)
    nx, ny = math.cos(rad), math.sin(rad)

    def at(ox, oy, oz):
        return (cx + nx * ox - ny * oy, cy + ny * ox + nx * oy, zc + oz)

    # varied room: never repeat the previous pane's room on the same run
    room = rng.choice(room_keys)
    if room == last[0]:
        room = room_keys[(room_keys.index(room) + 1) % len(room_keys)]
    last[0] = room
    rm = M[room]

    x, y, z = at(0.0, 0.0, 0.0)
    # backplate: the varied room seen through the glass (2.5 cm proud of the old pane)
    b.box("glass_room", rm, x, y, z, 1.0, w, h, yaw, shadow=False)
    # blind / curtain layer between room and glass
    blind_roll = rng.random()
    if blind_roll < 0.22:
        # lower blind drawn up part way
        bh = h * rng.uniform(0.30, 0.55)
        x2, y2, z2 = at(1.4, 0.0, -h / 2.0 + bh / 2.0)
        b.box("glass_blind", M["blind"], x2, y2, z2, 0.6, w - 4.0, bh, yaw, shadow=False)
    elif blind_roll < 0.38:
        # upper blind drawn down part way
        bh = h * rng.uniform(0.25, 0.50)
        x2, y2, z2 = at(1.4, 0.0, h / 2.0 - bh / 2.0)
        b.box("glass_blind", M["curtain"], x2, y2, z2, 0.6, w - 4.0, bh, yaw, shadow=False)
    elif blind_roll < 0.48:
        # full sheer curtain
        x2, y2, z2 = at(1.4, 0.0, 0.0)
        b.box("glass_blind", M["curtain"], x2, y2, z2, 0.6, w - 4.0, h - 4.0, yaw, shadow=False)
    # reflective glass face: clear glass over lit rooms so the interior shows, dark
    # reflective glass over dark rooms
    x3, y3, z3 = at(2.8, 0.0, 0.0)
    pane_mat = M["glass_dark"] if room == "dark" else M["glass_clear"]
    b.box("glass_pane", pane_mat, x3, y3, z3, 1.0, w, h, yaw, shadow=False)
    # slim centre mullion and transom in front of the glass
    x4, y4, z4 = at(4.4, 0.0, 0.0)
    b.box("glass_mullion", M["frame"], x4, y4, z4, 1.2, 4.0, h + 2.0, yaw)
    zt = rng.choice((0.35, 0.55, 0.68)) * h - h / 2.0
    x5, y5, z5 = at(4.4, 0.0, zt)
    b.box("glass_mullion", M["frame"], x5, y5, z5, 1.2, w + 2.0, 4.0, yaw)
    # dark frame bars round the opening (top, bottom, left, right), 1 cm clear of the old pane edges
    for ox, oy, oz, sx, sy, sz in (
            (2.0, 0.0, h / 2.0 + 4.0, 8.0, w + 14.0, 6.0),
            (2.0, 0.0, -h / 2.0 - 4.0, 8.0, w + 14.0, 6.0),
            (2.0, w / 2.0 + 4.0, 0.0, 8.0, 6.0, h + 14.0),
            (2.0, -w / 2.0 - 4.0, 0.0, 8.0, 6.0, h + 14.0)):
        xf, yf, zf = at(ox, oy, oz)
        b.box("glass_frame", M["frame"], xf, yf, zf, sx, sy, sz, yaw)
    # projecting stone sill under the window, clear of the bottom frame bar
    xs, ys, zs = at(4.5, 0.0, -h / 2.0 - 11.0)
    b.box("glass_sill", M["sill"], xs, ys, zs, 9.0, w + 16.0, 5.0, yaw)


def main():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    M = load_materials()

    # idempotent cleanup: only our own prefix, nothing else
    removed = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log("removed %d %s actors" % (removed, P))

    clear = CC.Clearance(own_prefix=P, log=log)
    rects = [rect_of(blk) for blk in BLOCKS]
    for blk, r in zip(BLOCKS, rects):
        log("block %s rect x %.0f..%.0f y %.0f..%.0f" % (blk, r[0], r[1], r[2], r[3]))

    panes = collect_panes(eas, rects)
    log("found %d window-pane instances inside A-N3/D-S3 (onorx_/resx_)" % len(panes))
    if not panes:
        log("no panes found: nothing to retrofit, ending cleanly")

    rng = random.Random(220)
    # weight the list so lit varied rooms dominate but curtained and dark panes still appear
    room_keys = (["room_warm", "room_cafe", "room_boutique", "room_jewel", "room_library",
                  "room_dine", "room_warm", "room_cafe", "warm", "room_dine", "blind",
                  "curtain", "dark", "room_boutique"])
    b = Batch()
    last = [None]
    done = 0
    skipped = 0
    for idx, (kind, label, px, py, pz, yaw) in enumerate(panes):
        if done >= MAX_PANES:
            skipped += len(panes) - idx
            log("pane cap %d reached, skipping %d more" % (MAX_PANES, len(panes) - idx))
            break
        w, h = SIZES.get(kind, (160.0, 220.0))
        rad = math.radians(yaw)
        nx, ny = math.cos(rad), math.sin(rad)
        tx, ty = -ny, nx  # facade tangent in plan
        cx, cy = px + nx * 3.0, py + ny * 3.0
        # box round the whole retrofit unit: half width plus frame along the tangent,
        # frame back to sill front along the normal, frame top to sill bottom in z
        hw = w / 2.0 + 8.0
        xs = [cx + tx * s + nx * d for s in (-hw, hw) for d in (-5.0, 10.0)]
        ys = [cy + ty * s + ny * d for s in (-hw, hw) for d in (-5.0, 10.0)]
        qx0, qx1 = min(xs), max(xs)
        qy0, qy1 = min(ys), max(ys)
        z0, z1 = pz - h / 2.0 - 14.0, pz + h / 2.0 + 7.0
        what = "retrofit %s pane %d (%s)" % (kind, idx, label)
        if not clear.is_clear(qx0, qx1, qy0, qy1, z0, z1, margin=0.0, what=what):
            skipped += 1
            continue
        overlay(b, M, rng, cx, cy, pz, yaw, w, h, room_keys, last)
        clear.claim(qx0, qx1, qy0, qy1, z0, z1)
        done += 1

    n = b.flush()
    log("retrofitted %d panes, skipped %d (blocked or over cap), instanced %d pieces" % (done, skipped, n))
    if done == 0 and panes:
        log("WARNING: every pane was blocked; the old flat windows are untouched")


try:
    main()
except Exception:
    log(traceback.format_exc())

with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
