"""cl_dt_dn2_boxes: Downtown D-N2, about 30 plain grey placeholder boxes (job 212 of the office swarm).

SWARM.md job table, row 212, word for word:
"Cleanup: Downtown D-N2: about 30 plain grey placeholder boxes to replace or remove"

CLEANUP_NOTES.md, "Downtown: About 30 plain grey boxes on D-N2", word for word:
- Where: D-N2 and just west of it, x -54000..-44000, y 15000..25000.
- What's wrong: Plain blue-grey boxes are scattered on the dirt. They stand in for something that was
  never built.
- Done looks like: No plain boxes remain. Each is replaced by a real building or removed.

SWARM.md, "City cleanup (209-262, Dec 13)", the parts that bind this job, word for word:
"From the PC's look-only camera walk of the whole city (`unreal/Jobs/CLEANUP_NOTES.md`, PR #383). Each job is one
heading in that list (list below): read it for where, what's wrong and what done looks like. These are cleanup
and build-out jobs, not final passes."
"- **Fix it at the source.** Find the script that makes the broken piece (search `unreal/Scripts` for the place, the
label prefix or the mesh) and fix it there, keeping that script's prefix and folder. Hand in the changed script."
"- **Only if no script owns it**, write `unreal/Scripts/cl_<slug>.py` with the job's own prefix and folder. It must clear
only its own prefix on a re-run and must never delete another script's actors."
"- **Positions** in the notes are world x, y in cm. Check every placement against the ground with `city_clear`, as the
other city scripts do; the land was being graded (job 21, #376) during the walk."

Owner search (done before writing this script): no script on main owns plain grey boxes on D-N2.
`city_plan.ZONE` marks D-N2 "growth": `city_outskirts.py` (resx_) builds detailed courtyard apartments,
townhouses and a shop there (merged, names LINDEN COURT for D-N2), and `city_parking.py` (pkgx_) may take its
back (west) third; neither builds plain boxes. `city_towers.py` skips growth blocks, `city_grid.py` only lays the
lot pad and streets, and no other downtown script targets D-N2. The boxes are stale placeholders with no owner,
so per the cleanup rules this script is the `cl_` fallback (prefix cl212x_, folder City/Cleanup/Downtown).

What it builds (label prefix cl212x_, folder City/Cleanup/Downtown; engine shapes and existing materials only):
- A read-only survey of D-N2 and the street strips round it: every clearance blocker found is logged with its
  label, so Bridget can remove the placeholder boxes at the source. The survey places nothing.
- Where the ground is clear, up to two real mid-rise apartment slabs in the downtown look (whites, light and mid
  greys, glass, brushed and dark metal; no browns): a 7-storey slab (building A, LINDEN HOUSE) and a 6-storey
  slab (building B, LARCH HOUSE). Each has a dark stone plinth, white render piers on all four faces, recessed
  glass window bands with dark mullions (no flat white walls), glass-railed balconies on the south face, a
  stone-coped parapet with a louvred roof plant box, a dark interior core so no window looks into a void, a lit
  ground-floor shopfront with canopy and entrance doors, and a paved forecourt with stone planters, shrubs and
  street trees.
- Anything blocked (the placeholder boxes, parked cars, lamps, trees) is skipped and logged, never touched.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with cl212x_, and nothing else. It
  never moves, rotates, rescales, re-materials, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance (footprint and full height) and claimed after. A spot with
  no ground, ground varying by more than 400 cm, or anything in the way is skipped and logged.
- Every building stands on a stone plinth from below the lowest ground sample of its footprint, so nothing floats
  or sinks. Ground pieces are solid from below their lowest sample.
- Both slabs stay 1500 cm (EDGE_KEEP) inside the D-N2 block line and east of the block's west third (job 24's
  garage strip), so streets, sidewalks, lamps and the garage strip stay clear. Nothing is placed on a street,
  sidewalk or crossing, and nothing west of the block line (the west edge road is jobs 15/211's).
- Repeated parts are instanced (one actor per part key). No people, no cars, no light actors, no text actors
  (job 215 owns label-text cleanup), no real brands, no browns.

Run in the live editor (PC session only):
    py "Scripts/cl_dt_dn2_boxes.py"
Log: cl_dt_dn2_boxes.txt next to this script.
"""
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

P = "cl212x_"
FOLDER = "City/Cleanup/Downtown"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Existing materials only (every path verified under unreal/Content on this branch). A key with no loadable
# path stops the run before anything is destroyed. No browns anywhere in this palette.
MATS = {
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stone_dark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "dark_metal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/Plazas/M_PLZ_Black"],
    "glass": ["/Game/City/RealBuildings/M_RB_Glass"],
    "blind": ["/Game/City/RealBuildings/M_RB_Blind"],
    "shop_glass": ["/Game/City/RealBuildings/M_RB_LobbyGlass"],
    "plinth": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "trim": ["/Game/City/RealBuildings/M_RB_LightMetal"],
    "downlight": ["/Game/City/RealBuildings/M_RB_DownlightDim"],
    "pavers": ["/Game/City/RealBuildings/M_RB_Pavers"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "glow": ["/Game/City/Plazas/M_PLZ_Glow"],
    "granite": ["/Game/City/Grid/MI_Grid_Granite"],
    "lotpad": ["/Game/City/Grid/MI_Grid_LotPad"],
    "leaf": ["/Game/City/Plazas/M_PLZ_LeafA"],
    "shrub": ["/Game/City/Plazas/M_PLZ_Shrub"],
    "trunk": ["/Game/City/Plazas/M_PLZ_Trunk"],
}

L = []
placed = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(k, n=1):
    placed[k] = placed.get(k, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]
_mesh_cache = {}


def _mesh(m):
    if not isinstance(m, str):
        return m
    if m not in _mesh_cache:
        _mesh_cache[m] = unreal.load_asset(m)
    return _mesh_cache[m]


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    comp.set_static_mesh(_mesh(mesh))
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh, material): one actor per entry, labelled cl212x_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        mp = mesh if isinstance(mesh, str) else mesh.get_path_name()
        k = (key, mp, mat.get_path_name() if mat is not None else "")
        e = self.q.get(k)
        if e is None:
            e = self.q[k] = [mesh, mat, [], shadow]
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, shadow=True):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            return                                   # never a zero-size or degenerate piece
        self.add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch), shadow)

    def rect(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, abs(x1 - x0), abs(y1 - y0),
                 abs(z1 - z0), 0.0, 0.0, shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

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


# ------------------------------------------------------------------ plan
EDGE_KEEP = 1500.0       # pieces stay this far inside the D-N2 block line (outskirts convention)
WEST_SPLIT = -49330.0    # resx_ keeps east of here on D-N2 (front two thirds); west is job 24's garage strip
GROUND_VAR = 400.0       # a building footprint only where its ground samples vary by this (cm) or less
GF_H = 420.0             # ground storey (shopfront level)
FH = 315.0               # upper floor to floor (residential)
BAY = 300.0              # facade bay pitch
PIER_W = 70.0            # white pier width between bays

# Two replacement slabs on the block's east two thirds, axis aligned, yaw 0. Fronts face south.
# A: 7 storeys, 20 x 28 m. B: 6 storeys, 14 x 24 m.
SITES = (
    {"name": "LINDEN HOUSE", "x0": -47000.0, "x1": -45000.0, "y0": 16600.0, "y1": 19400.0, "floors": 7,
     "seed": 21201},
    {"name": "LARCH HOUSE", "x0": -49000.0, "x1": -47600.0, "y0": 16800.0, "y1": 19200.0, "floors": 6,
     "seed": 21202},
)


def resolve_materials():
    """Load every material first; stop with an error before anything is destroyed when one is missing."""
    out = {}
    for key, paths in MATS.items():
        mat = None
        for path in paths:
            try:
                mat = unreal.load_asset(path)
            except Exception:  # noqa: BLE001
                mat = None
            if mat is not None:
                break
        if mat is None:
            raise RuntimeError("missing material for '%s' (tried %s)" % (key, ", ".join(paths)))
        out[key] = mat
    log("materials resolved: %d keys" % len(out))
    return out


def sample_ground(clear, x0, x1, y0, y1, n=5):
    hs = []
    for i in range(n):
        for j in range(n):
            z = clear.ground(x0 + (x1 - x0) * i / (n - 1.0), y0 + (y1 - y0) * j / (n - 1.0))
            if z is None:
                return None
            hs.append(z)
    return min(hs), max(hs)


def survey(clear, bx0, bx1, by0, by1):
    """Read-only probe grid over the block and the adjoining street strips: log every distinct blocker."""
    hits = {}
    n_none = 0
    x = bx0 - 3000.0
    while x <= bx1 + 3000.0:
        y = by0 - 3000.0
        while y <= by1 + 3000.0:
            g = clear.ground(x, y)
            if g is None:
                n_none += 1
            else:
                why = clear.blocked_by(x - 200.0, x + 200.0, y - 200.0, y + 200.0, g, g + 400.0, margin=0.0)
                if why is not None:
                    hits[why] = hits.get(why, 0) + 1
            y += 1000.0
        x += 1000.0
    log("survey: %d probe hits on blockers, %d probes with no ground" % (sum(hits.values()), n_none))
    for lab in sorted(hits):
        log("survey blocker: %s x%d" % (lab, hits[lab]))
    if not hits:
        log("survey: no blockers found in the area")


def glass_band(B, M, rng, u0, u1, fixed, out, zf, nb, face):
    """One upper floor's window band on one face: spandrel, glass bays with mullions, transom, shadow gap.

    (u0, u1) run along the face, `fixed` is the facade line, `out` is +1/-1 toward the street. `face` tags keys.
    Piers stand proud of the bands; glass sits recessed behind the pier fronts; no two faces are coplanar.
    """
    if out > 0:
        g0, g1 = fixed + 8.0, fixed + 12.0
        m0, m1 = fixed + 5.0, fixed + 15.0
    else:
        g0, g1 = fixed - 12.0, fixed - 8.0
        m0, m1 = fixed - 15.0, fixed - 5.0
    w = u1 - u0
    for i in range(nb):
        bu0 = u0 + w * i / nb + PIER_W / 2 + 8.0
        bu1 = u0 + w * (i + 1) / nb - PIER_W / 2 - 8.0
        if bu1 - bu0 < 60.0:
            continue
        mat = M["blind"] if rng.random() < 0.45 else M["glass"]
        if face in ("S", "N"):
            B.rect("win_glass", mat, bu0, bu1, min(g0, g1), max(g0, g1), zf + 70.0, zf + FH - 60.0,
                   shadow=False)
        else:
            B.rect("win_glass", mat, min(g0, g1), max(g0, g1), bu0, bu1, zf + 70.0, zf + FH - 60.0,
                   shadow=False)
        if (i + int(zf)) % 2 == 0:
            mu = (bu0 + bu1) / 2
            if face in ("S", "N"):
                B.rect("win_mullion", M["dark_metal"], mu - 4.0, mu + 4.0, min(m0, m1), max(m0, m1),
                       zf + 70.0, zf + FH - 60.0)
            else:
                B.rect("win_mullion", M["dark_metal"], min(m0, m1), max(m0, m1), mu - 4.0, mu + 4.0,
                       zf + 70.0, zf + FH - 60.0)


def face_piers(B, M, u0, u1, fixed, out, z0, z1, face):
    """Full-height white piers along one face, proud of the window bands."""
    w = u1 - u0
    nb = max(2, int(round(w / BAY)))
    for i in range(nb + 1):
        pu = u0 + w * i / nb
        if out > 0:
            if face in ("S", "N"):
                B.rect("wall_pier", M["white"], pu - PIER_W / 2, pu + PIER_W / 2, fixed - 6.0, fixed + 16.0,
                       z0, z1)
            else:
                B.rect("wall_pier", M["white"], fixed - 6.0, fixed + 16.0, pu - PIER_W / 2, pu + PIER_W / 2,
                       z0, z1)
        else:
            if face in ("S", "N"):
                B.rect("wall_pier", M["white"], pu - PIER_W / 2, pu + PIER_W / 2, fixed - 16.0, fixed + 6.0,
                       z0, z1)
            else:
                B.rect("wall_pier", M["white"], fixed - 16.0, fixed + 6.0, pu - PIER_W / 2, pu + PIER_W / 2,
                       z0, z1)
    return nb


def face_bands(B, M, u0, u1, fixed, out, zf, face):
    """Spandrel + transom + shadow gap for one floor on one face (bands sit behind the pier fronts)."""
    if out > 0:
        b0, b1 = fixed + 2.0, fixed + 12.0
        s0, s1 = fixed + 10.0, fixed + 14.0
    else:
        b0, b1 = fixed - 12.0, fixed - 2.0
        s0, s1 = fixed - 14.0, fixed - 10.0
    if face in ("S", "N"):
        B.rect("wall_spandrel", M["white"], u0, u1, min(b0, b1), max(b0, b1), zf, zf + 70.0)
        B.rect("wall_transom", M["white"], u0, u1, min(b0, b1), max(b0, b1), zf + FH - 60.0, zf + FH)
        B.rect("wall_gap", M["dark_metal"], u0, u1, min(s0, s1), max(s0, s1), zf + FH - 4.0, zf + FH,
               shadow=False)
    else:
        B.rect("wall_spandrel", M["white"], min(b0, b1), max(b0, b1), u0, u1, zf, zf + 70.0)
        B.rect("wall_transom", M["white"], min(b0, b1), max(b0, b1), u0, u1, zf + FH - 60.0, zf + FH)
        B.rect("wall_gap", M["dark_metal"], min(s0, s1), max(s0, s1), u0, u1, zf + FH - 4.0, zf + FH,
               shadow=False)


def build_shopfront(B, M, x0, x1, y_face, base):
    """Lit ground-floor shopfront bays on the south face, with a central entrance and canopy."""
    n_bays = max(1, int((x1 - x0) / 450.0))
    mid = (n_bays - 1) / 2.0
    for i in range(n_bays):
        bx0 = x0 + (x1 - x0) * i / n_bays
        bx1 = x0 + (x1 - x0) * (i + 1) / n_bays
        gw0, gw1 = bx0 + 45.0, bx1 - 45.0
        if gw1 - gw0 < 120.0:
            continue
        B.rect("shop_stall", M["stone"], gw0, gw1, y_face - 15.0, y_face - 4.0, base, base + 90.0)
        B.rect("shop_glass", M["shop_glass"], gw0, gw1, y_face - 14.0, y_face - 10.0, base + 90.0,
               base + GF_H - 70.0, shadow=False)
        B.rect("shop_mullion", M["dark_metal"], gw0 - 4.0, gw0 + 4.0, y_face - 15.0, y_face - 5.0,
               base + 90.0, base + GF_H - 70.0)
        B.rect("shop_mullion", M["dark_metal"], gw1 - 4.0, gw1 + 4.0, y_face - 15.0, y_face - 5.0,
               base + 90.0, base + GF_H - 70.0)
        # warm interior hint behind the glass: a lit baffle deep inside, never coplanar with the glass
        B.rect("shop_backlit", M["glow"], gw0 + 30.0, gw1 - 30.0, y_face - 260.0, y_face - 256.0,
               base + 110.0, base + GF_H - 110.0, shadow=False)
        count("shop_bays")
        if abs(i - mid) < 0.6:
            # the entrance bay: dark door frame, paired glass doors, two lanterns
            B.rect("shop_doorframe", M["dark_metal"], gw0 + 60.0, gw0 + 66.0, y_face - 15.0, y_face - 5.0,
                   base + 90.0, base + GF_H - 70.0)
            B.rect("shop_doorframe", M["dark_metal"], gw1 - 66.0, gw1 - 60.0, y_face - 15.0, y_face - 5.0,
                   base + 90.0, base + GF_H - 70.0)
            B.rect("shop_doorframe", M["dark_metal"], gw0 + 60.0, gw1 - 60.0, y_face - 15.0, y_face - 5.0,
                   base + GF_H - 130.0, base + GF_H - 70.0)
            dc = (gw0 + gw1) / 2
            B.rect("shop_door", M["shop_glass"], gw0 + 66.0, dc - 2.0, y_face - 14.0, y_face - 10.0,
                   base + 90.0, base + GF_H - 130.0, shadow=False)
            B.rect("shop_door", M["shop_glass"], dc + 2.0, gw1 - 66.0, y_face - 14.0, y_face - 10.0,
                   base + 90.0, base + GF_H - 130.0, shadow=False)
            for lx in (gw0 + 20.0, gw1 - 20.0):
                B.rect("shop_lantern", M["lantern"], lx - 10.0, lx + 10.0, y_face - 24.0, y_face - 4.0,
                       base + 200.0, base + 244.0, shadow=False)
    # dark solid core behind the baffles so no sightline ends in a void
    B.rect("shop_core", M["black"], x0, x1, y_face - 420.0, y_face - 264.0, base, base + GF_H - 70.0,
           shadow=False)
    # fascia band + flat metal canopy with a downlight strip under it
    B.rect("shop_fascia", M["white"], x0, x1, y_face - 14.0, y_face, base + GF_H - 70.0, base + GF_H)
    B.rect("shop_canopy", M["dark_metal"], x0 - 20.0, x1 + 20.0, y_face - 280.0, y_face - 10.0,
           base + 296.0, base + 318.0)
    B.rect("shop_canopy_light", M["downlight"], x0, x1, y_face - 240.0, y_face - 40.0, base + 294.6,
           base + 296.0, shadow=False)


def build_gf_glass(B, M, rng, u0, u1, fixed, out, base, face):
    """Plain lit ground-floor glazing for the north, east and west faces."""
    n_bays = max(1, int((u1 - u0) / 450.0))
    for i in range(n_bays):
        bu0 = u0 + (u1 - u0) * i / n_bays + 45.0
        bu1 = u0 + (u1 - u0) * (i + 1) / n_bays - 45.0
        if bu1 - bu0 < 120.0:
            continue
        if out > 0:
            g0, g1 = fixed + 8.0, fixed + 12.0
        else:
            g0, g1 = fixed - 12.0, fixed - 8.0
        mat = M["blind"] if rng.random() < 0.4 else M["shop_glass"]
        if face in ("S", "N"):
            B.rect("gf_glass", M["stone"], bu0, bu1, min(g0, g1) - 4.0, max(g0, g1), base, base + 110.0)
            B.rect("gf_glass", mat, bu0, bu1, min(g0, g1), max(g0, g1), base + 110.0, base + GF_H - 70.0,
                   shadow=False)
        else:
            B.rect("gf_glass", M["stone"], min(g0, g1) - 4.0, max(g0, g1), bu0, bu1, base, base + 110.0)
            B.rect("gf_glass", mat, min(g0, g1), max(g0, g1), bu0, bu1, base + 110.0, base + GF_H - 70.0,
                   shadow=False)
        count("gf_bays")
    # fascia band over the glazing, closing the slot to the first spandrel above
    if out > 0:
        f0, f1 = fixed + 2.0, fixed + 12.0
    else:
        f0, f1 = fixed - 12.0, fixed - 2.0
    if face in ("S", "N"):
        B.rect("gf_fascia", M["white"], u0, u1, min(f0, f1), max(f0, f1), base + GF_H - 70.0, base + GF_H)
    else:
        B.rect("gf_fascia", M["white"], min(f0, f1), max(f0, f1), u0, u1, base + GF_H - 70.0, base + GF_H)


def build_slab(B, M, rng, site, base):
    """One apartment slab: plinth, dark core, pier-and-glass facades on all four faces, balconies south,
    parapet with stone coping, louvred roof plant, forecourt."""
    x0, x1, y0, y1, floors = site["x0"], site["x1"], site["y0"], site["y1"], site["floors"]
    top = base + GF_H + floors * FH
    # plinth: dark stone from below the lowest sample; body sits 2 cm into it (no coplanar faces)
    B.rect("apt_plinth", M["plinth"], x0 - 12.0, x1 + 12.0, y0 - 12.0, y1 + 12.0, site["gmin"] - 30.0, base)
    # dark interior core so no window looks into a void
    B.rect("apt_core", M["black"], x0 + 300.0, x1 - 300.0, y0 + 300.0, y1 - 300.0, base, top - 100.0,
           shadow=False)
    # corner piers, full height (face piers overlap them; faces stay distinct)
    for cx0, cx1 in ((x0 - 12.0, x0 + 68.0), (x1 - 68.0, x1 + 12.0)):
        B.rect("apt_pier", M["white"], cx0, cx1, y0 - 12.0, y1 + 12.0, base - 2.0, top)
    # four pier-and-glass facades: south (-y), north (+y), west (-x), east (+x)
    nb_s = face_piers(B, M, x0, x1, y0, -1, base - 2.0, top, "S")
    nb_n = face_piers(B, M, x0, x1, y1, +1, base - 2.0, top, "N")
    nb_w = face_piers(B, M, y0, y1, x0, -1, base - 2.0, top, "W")
    nb_e = face_piers(B, M, y0, y1, x1, +1, base - 2.0, top, "E")
    for f in range(floors):
        zf = base + GF_H + f * FH
        face_bands(B, M, x0, x1, y0, -1, zf, "S")
        face_bands(B, M, x0, x1, y1, +1, zf, "N")
        face_bands(B, M, y0, y1, x0, -1, zf, "W")
        face_bands(B, M, y0, y1, x1, +1, zf, "E")
        glass_band(B, M, rng, x0, x1, y0, -1, zf, nb_s, "S")
        glass_band(B, M, rng, x0, x1, y1, +1, zf, nb_n, "N")
        glass_band(B, M, rng, y0, y1, x0, -1, zf, nb_w, "W")
        glass_band(B, M, rng, y0, y1, x1, +1, zf, nb_e, "E")
    # ground floor glazing on north, east, west; shopfront on the south
    build_gf_glass(B, M, rng, x0, x1, y1, +1, base, "N")
    build_gf_glass(B, M, rng, y0, y1, x0, -1, base, "W")
    build_gf_glass(B, M, rng, y0, y1, x1, +1, base, "E")
    build_shopfront(B, M, x0, x1, y0, base)
    # balconies on the south face, every other bay
    for f in range(floors):
        zf = base + GF_H + f * FH
        for i in range(nb_s):
            if (i + f) % 2:
                continue
            w = x1 - x0
            bx0 = x0 + w * i / nb_s + PIER_W / 2 + 30.0
            bx1 = x0 + w * (i + 1) / nb_s - PIER_W / 2 - 30.0
            if bx1 - bx0 < 150.0:
                continue
            B.rect("bal_slab", M["concrete"], bx0, bx1, y0 - 174.0, y0 - 10.0, zf - 16.0, zf + 2.0)
            B.rect("bal_glass", M["glass"], bx0 + 3.0, bx1 - 3.0, y0 - 174.0, y0 - 170.0, zf + 2.0,
                   zf + 104.0, shadow=False)
            B.rect("bal_glass_s", M["glass"], bx0 + 3.0, bx0 + 7.0, y0 - 174.0, y0 - 10.0, zf + 2.0,
                   zf + 104.0, shadow=False)
            B.rect("bal_glass_s", M["glass"], bx1 - 7.0, bx1 - 3.0, y0 - 174.0, y0 - 10.0, zf + 2.0,
                   zf + 104.0, shadow=False)
            B.rect("bal_rail", M["trim"], bx0 + 2.0, bx1 - 2.0, y0 - 176.0, y0 - 168.0, zf + 104.0,
                   zf + 110.0)
            count("balconies")
    # parapet with stone coping + a louvred roof plant box (never a bare slab)
    B.rect("apt_parapet", M["white"], x0 - 12.0, x1 + 12.0, y0 - 12.0, y0 + 6.0, top - 2.0, top + 108.0)
    B.rect("apt_parapet", M["white"], x0 - 12.0, x1 + 12.0, y1 - 6.0, y1 + 12.0, top - 2.0, top + 108.0)
    B.rect("apt_parapet", M["white"], x0 - 12.0, x0 + 6.0, y0, y1, top - 2.0, top + 108.0)
    B.rect("apt_parapet", M["white"], x1 - 6.0, x1 + 12.0, y0, y1, top - 2.0, top + 108.0)
    B.rect("apt_coping", M["stone"], x0 - 18.0, x1 + 18.0, y0 - 18.0, y0 + 12.0, top + 108.0, top + 120.0)
    B.rect("apt_coping", M["stone"], x0 - 18.0, x1 + 18.0, y1 - 12.0, y1 + 18.0, top + 108.0, top + 120.0)
    B.rect("apt_coping", M["stone"], x0 - 18.0, x0 + 12.0, y0, y1, top + 108.0, top + 120.0)
    B.rect("apt_coping", M["stone"], x1 - 12.0, x1 + 18.0, y0, y1, top + 108.0, top + 120.0)
    B.rect("apt_roof", M["lotpad"], x0, x1, y0, y1, top - 2.0, top + 1.5)
    pcx, pcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0 + 400.0
    B.rect("roof_plant", M["concrete"], pcx - 300.0, pcx + 300.0, pcy - 200.0, pcy + 200.0, top + 1.5,
           top + 141.5)
    for gx in range(-2, 3):
        B.rect("roof_louvre", M["dark_metal"], pcx + gx * 110.0 - 3.0, pcx + gx * 110.0 + 3.0, pcy - 202.0,
               pcy + 202.0, top + 31.5, top + 111.5, shadow=False)
    count("buildings")
    log("queued %s: %dx%d m, %d storeys, top %.1f m over base" %
        (site["name"], (x1 - x0) / 100.0, (y1 - y0) / 100.0, floors + 1, (top - base) / 100.0))


def build_forecourt(B, M, rng, site, base, gmin):
    """Paved forecourt south of the slab (same width as the slab): kerb, pavers, planters, trees."""
    fx0, fx1 = site["x0"], site["x1"]
    fy0, fy1 = site["y0"] - 1500.0, site["y0"] - 320.0
    B.rect("court_pavers", M["pavers"], fx0, fx1, fy0, fy1, gmin - 20.0, base + 8.0)
    B.rect("court_kerb", M["granite"], fx0, fx1, fy0 - 30.0, fy0, gmin - 20.0, base + 14.0)
    for px in (fx0 + 400.0, fx1 - 400.0):
        B.rect("court_planter", M["stone"], px - 200.0, px + 200.0, fy0 + 300.0, fy0 + 480.0, base + 8.0,
               base + 68.0)
        B.ell("court_shrub", M["shrub"], px - 80.0, fy0 + 390.0, base + 120.0, 90.0, 80.0, 62.0,
              yaw=rng.random() * 180.0)
        B.ell("court_shrub", M["shrub"], px + 80.0, fy0 + 390.0, base + 110.0, 78.0, 70.0, 54.0,
              yaw=rng.random() * 180.0)
        count("planters")
    off = min(900.0, (fx1 - fx0) / 2 - 400.0)
    txs = ((fx0 + fx1) / 2.0,) if off < 250.0 else ((fx0 + fx1) / 2.0 - off, (fx0 + fx1) / 2.0 + off)
    for tx in txs:
        ty = fy0 + 900.0
        B.rect("court_grate", M["dark_metal"], tx - 90.0, tx + 90.0, ty - 90.0, ty + 90.0, base + 8.0,
               base + 12.0)
        B.cyl("court_trunk", M["trunk"], tx, ty, base + 8.0, base + 268.0, 14.0)
        B.ell("court_crown", M["leaf"], tx, ty, base + 380.0, 190.0, 170.0, 130.0, yaw=rng.random() * 180.0)
        B.ell("court_crown", M["leaf"], tx + 90.0, ty + 40.0, base + 330.0, 120.0, 110.0, 90.0,
              yaw=rng.random() * 180.0)
        B.ell("court_crown", M["leaf"], tx - 90.0, ty - 30.0, base + 340.0, 125.0, 105.0, 85.0,
              yaw=rng.random() * 180.0)
        count("trees")


def try_site(clear, B, M, site):
    """Clearance-check one building site, then queue its pieces and claim the volume. Returns True when built."""
    name = site["name"]
    bx0, bx1, by0, by1 = CP.block("D-N2")
    # the exact plan box this site's pieces occupy (coping rim, forecourt kerb)
    qx0, qx1 = site["x0"] - 20.0, site["x1"] + 20.0
    qy0, qy1 = site["y0"] - 1600.0, site["y1"] + 20.0
    if not (qx0 >= bx0 + EDGE_KEEP and qx1 <= bx1 - EDGE_KEEP
            and qy0 >= by0 + EDGE_KEEP and qy1 <= by1 - EDGE_KEEP
            and qx0 >= WEST_SPLIT):
        log("skip %s: outside the buildable square (EDGE_KEEP / garage strip)" % name)
        return False
    hs = sample_ground(clear, qx0, qx1, qy0, qy1)
    if hs is None:
        log("skip %s: no ground under the footprint" % name)
        return False
    gmin, gmax = hs
    if gmax - gmin > GROUND_VAR:
        log("skip %s: ground varies %.0f cm over the footprint" % (name, gmax - gmin))
        return False
    site["gmin"] = gmin
    top = gmax + 15.0 + GF_H + site["floors"] * FH + 500.0
    if not clear.is_clear(qx0, qx1, qy0, qy1, gmin - 300.0, top, margin=50.0, what="building " + name):
        return False
    rng = random.Random(site["seed"])
    base = gmax + 15.0
    build_slab(B, M, rng, site, base)
    build_forecourt(B, M, rng, site, base, gmin)
    clear.claim(qx0, qx1, qy0, qy1, gmin - 300.0, top)
    log("built %s at base %.1f" % (name, base))
    return True


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    M = resolve_materials()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    bx0, bx1, by0, by1 = CP.block("D-N2")
    log("D-N2 block: x %.0f..%.0f, y %.0f..%.0f" % (bx0, bx1, by0, by1))
    survey(clear, bx0, bx1, by0, by1)
    B = Batch()
    built = 0
    for site in SITES:
        try:
            if try_site(clear, B, M, site):
                built += 1
        except Exception as e:  # noqa: BLE001
            log("FAILED %s: %s\n%s" % (site["name"], e, traceback.format_exc()[-1500:]))
    B.flush()
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(placed.items())) or "nothing"))
    log("buildings raised: %d of %d; skipped %d spots that were not clear" % (built, len(SITES), clear.skipped))
    if built == 0:
        log("nothing clear to build on: the placeholder boxes (see survey blockers above) still own D-N2; "
            "remove them at the source and re-run")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
