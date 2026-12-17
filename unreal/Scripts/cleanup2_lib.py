"""Shared helpers for the cleanup2_fix_<n> scripts. Import it, don't run it. No side effects on import.

Ryan (Dec 15): "the city looks like a normal city but with random mistakes: floating pads in the water or in the
sky." The fix scripts put listed pieces back on real ground. Every piece a script may move is written out in that
script (actor label, component name, instance number, where the survey saw it); nothing else is touched.

What the helpers guarantee:
- A piece is moved only when it is still where the survey saw it (same x, y within 30 cm). Height may differ: that is
  how a re-run knows the piece was already put down.
- The move is measured in the editor at run time (a trace straight down from the piece's bottom), never guessed, so a
  second run finds the piece resting and moves nothing.
- Never touched: DIST2_ actors, the tower and office, the tower plaza, the plateau pad north of town.
- Nothing is deleted except the script's own cl2f<n>_ pieces, which it rebuilds each run. No saving.
"""
import math
import re
import time
import traceback

import unreal

PLAZA = (-3330.0, 2500.0, -2400.0, 2400.0)                 # Ryan's tower and its plaza
PLATEAU = (-160000.0, -112000.0, 124000.0, 160000.0)       # the plateau pad north of town
OFFICE_DIRS = ("/Game/Tower", "/Game/Lobby", "/Game/Reception", "/Game/Floors89", "/Game/FurnitureHQ",
               "/Game/Furniture/", "/Game/Branding", "/Game/Interact", "/Game/Kitchen", "/Game/Art/",
               "/Game/MetaHumans", "/Game/Minimap")
# ground, from the survey of Dec 15: the Landscape plus these big ground meshes
TERRAIN_LABELS = ("bay_coast_terrain", "promx_ground_surfaces", "promx_ground_banks", "bay_ground_west",
                  "rwr_ground_south")
VEG_WORDS = re.compile(r"(?<!s)tree|palm|shrub|bush|hedge|scrub|olive|frond|fern|grass|flower|foliage|leaf|leaves")
NOT_VEG_WORDS = re.compile(r"planter|(?<![a-z])pot|grate|glass|frame|door|sign|canopy|wall|tower")
WATER_WORDS = re.compile(r"(?<![a-z])(water|ocean|sea|lake|river|pond|lagoon)(?![a-z])")
FOLDER = "City/Cleanup2"


def hit_of(r):
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = hit_of(x)
            if h is not None:
                return h
    return None


class Fix:
    def __init__(self, name, log_path, own_prefix):
        self.name = name
        self.own = own_prefix
        self.log_path = log_path
        self.lines = []
        self.eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        self.by_label = {}
        self.kind_cache = {}
        self.moved = 0
        self.resting = 0
        self.skipped = 0
        self.made = 0
        self.removed = 0
        for a in self.eas.get_all_level_actors():
            try:
                self.by_label.setdefault(a.get_actor_label(), []).append(a)
            except Exception:
                pass
        self.log("%s: start %s, %d labels in the level" % (name, time.strftime("%Y-%m-%d %H:%M:%S"), len(self.by_label)))

    # ------------------------------------------------------------------ log
    def log(self, m):
        self.lines.append(str(m))

    def finish(self):
        self.log("%s: moved %d, already resting %d, skipped %d, own pieces removed %d and made %d" % (
            self.name, self.moved, self.resting, self.skipped, self.removed, self.made))
        try:
            with open(self.log_path, "w") as f:
                f.write("\n".join(self.lines) + "\n")
        except Exception:
            pass

    # ------------------------------------------------------------------ lookups and guards
    def actor(self, label):
        """The one actor with this label, or None (missing, or more than one: never guess)."""
        if label.startswith("DIST2_"):
            self.log("  REFUSED %s: DIST2_ actors are never touched" % label)
            return None
        lst = self.by_label.get(label) or []
        if len(lst) != 1:
            self.log("  cannot use %s: %d actors have this label" % (label, len(lst)))
            return None
        return lst[0]

    def comp(self, actor, name):
        for c in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
            if c.get_name() == name:
                sm = c.static_mesh
                if sm is not None and sm.get_path_name().startswith(OFFICE_DIRS):
                    self.log("  REFUSED %s: office or tower mesh" % actor.get_actor_label())
                    return None
                return c
        return None

    @staticmethod
    def protected_spot(x, y):
        return (PLAZA[0] <= x <= PLAZA[1] and PLAZA[2] <= y <= PLAZA[3]) or \
               (PLATEAU[0] <= x <= PLATEAU[1] and PLATEAU[2] <= y <= PLATEAU[3])

    def kind_of(self, a):
        """terrain / water / plant / skip / other, for whatever a trace hit."""
        p = a.get_path_name()
        k = self.kind_cache.get(p)
        if k is None:
            label = a.get_actor_label()
            cls = a.get_class().get_name()
            low = label.lower()
            hidden = False
            try:
                hidden = bool(a.is_temporarily_hidden_in_editor()) or bool(a.is_hidden_ed())
            except Exception:
                pass
            if cls.startswith("WorldPartitionHLOD") or "HLOD" in label or hidden:
                k = "skip"
            elif cls.startswith("Landscape") or label in TERRAIN_LABELS:
                k = "terrain"
            elif WATER_WORDS.search(low):
                k = "water"
            elif cls.startswith("InstancedFoliage") or (VEG_WORDS.search(low) and not NOT_VEG_WORDS.search(low)):
                k = "plant"
            else:
                k = "other"
            self.kind_cache[p] = k
        return k

    # ------------------------------------------------------------------ geometry
    @staticmethod
    def box_of(comp, idx):
        """(box, footprint, transform) of one instance; footprint is (cx, cy, hx, hy, cos, sin)."""
        t = comp.get_instance_transform(idx, True)
        if isinstance(t, (tuple, list)):
            t = t[-1]
        if t is None:
            return None
        bb = comp.static_mesh.get_bounding_box()
        lo = (bb.min.x, bb.min.y, bb.min.z)
        hi = (bb.max.x, bb.max.y, bb.max.z)
        ro = t.rotation.rotator()
        if abs(ro.pitch) > 1.0 or abs(ro.roll) > 1.0:
            pts = [t.transform_location(unreal.Vector(x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
                   for z in (lo[2], hi[2])]
            b = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
                 min(p.z for p in pts), max(p.z for p in pts))
            return b, ((b[0] + b[1]) * 0.5, (b[2] + b[3]) * 0.5, (b[1] - b[0]) * 0.5, (b[3] - b[2]) * 0.5, 1.0, 0.0), t
        tr = t.translation
        sc = t.scale3d
        cxl = (lo[0] + hi[0]) * 0.5 * sc.x
        cyl = (lo[1] + hi[1]) * 0.5 * sc.y
        czl = (lo[2] + hi[2]) * 0.5 * sc.z
        hx = (hi[0] - lo[0]) * 0.5 * abs(sc.x)
        hy = (hi[1] - lo[1]) * 0.5 * abs(sc.y)
        hz = (hi[2] - lo[2]) * 0.5 * abs(sc.z)
        yaw = math.radians(ro.yaw)
        c = math.cos(yaw)
        s = math.sin(yaw)
        wx = tr.x + c * cxl - s * cyl
        wy = tr.y + s * cxl + c * cyl
        wz = tr.z + czl
        ex = abs(c) * hx + abs(s) * hy
        ey = abs(s) * hx + abs(c) * hy
        return (wx - ex, wx + ex, wy - ey, wy + ey, wz - hz, wz + hz), (wx, wy, hx, hy, c, s), t

    @staticmethod
    def footprint_points(fp, inset=0.9, edges=True):
        cx, cy, hx, hy, c, s = fp
        uv = [(0.0, 0.0), (inset, inset), (-inset, inset), (inset, -inset), (-inset, -inset)]
        if edges:
            uv += [(inset, 0.0), (-inset, 0.0), (0.0, inset), (0.0, -inset)]
        return [(cx + c * u * hx - s * v * hy, cy + s * u * hx + c * v * hy) for u, v in uv]

    def below(self, x, y, z_from, ignore):
        """First real thing straight down from z_from: (z, kind, label), or None. Looks past plants, hidden actors,
        HLOD stand-ins and the actors in `ignore`."""
        ign = list(ignore)
        for _ in range(10):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, z_from),
                                                       unreal.Vector(x, y, -30000.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            a = t[9] if len(t) > 9 else None
            if a is None:
                return (t[5].z, "other", "?")
            k = self.kind_of(a)
            if k in ("skip", "plant"):
                ign.append(a)
                continue
            return (t[5].z, k, a.get_actor_label())
        return None

    # ------------------------------------------------------------------ resolve the listed pieces
    def resolve(self, uid, pieces):
        """pieces: [(actor label, component name, instance number, x, y)]. Returns [(actor, comp, idx, box, fp)] or
        None when any piece is missing, protected or no longer where the survey saw it."""
        out = []
        for label, cname, idx, x, y in pieces:
            a = self.actor(label)
            if a is None:
                return None
            c = self.comp(a, cname)
            if c is None:
                self.log("  %s: %s has no instanced component %s" % (uid, label, cname))
                return None
            if idx >= c.get_instance_count():
                self.log("  %s: %s has no instance %d" % (uid, label, idx))
                return None
            got = self.box_of(c, idx)
            if got is None:
                return None
            b, fp, _t = got
            if math.hypot(fp[0] - x, fp[1] - y) > 30.0:
                self.log("  %s: %s #%d is at %.0f, %.0f, not %.0f, %.0f where the survey saw it: left alone" % (
                    uid, label, idx, fp[0], fp[1], x, y))
                return None
            if self.protected_spot(fp[0], fp[1]):
                self.log("  REFUSED %s: %s #%d is in a protected area" % (uid, label, idx))
                return None
            out.append((a, c, idx, b, fp))
        return out

    def shift(self, parts, dz):
        """Move every listed instance by dz (straight up or down)."""
        done = set()
        for a, c, idx, _b, _fp in parts:
            k = (c.get_path_name() if hasattr(c, "get_path_name") else id(c))
            if k not in done:
                done.add(k)
                a.modify()
                c.modify()
            t = c.get_instance_transform(idx, True)
            if isinstance(t, (tuple, list)):
                t = t[-1]
            tr = t.translation
            t.translation = unreal.Vector(tr.x, tr.y, tr.z + dz)
            c.update_instance_transform(idx, t, True, True, True)

    # ------------------------------------------------------------------ the two fixes
    def drop_unit(self, uid, pieces, land_on=("terrain", "other"), min_drop=20.0, max_drop=20000.0, avoid=None):
        """Lower a whole thing (a car, a planter, a stool: all its listed pieces together) until its lowest piece
        touches what is below it. Skips, and says why, when what is below is water, nothing, or a thing whose
        label matches `avoid` (a regex: another car, a roof)."""
        parts = self.resolve(uid, pieces)
        if not parts:
            self.skipped += 1
            return "skipped"
        bottom = min(p[3][4] for p in parts)
        ignore = []
        for p in parts:
            if p[0] not in ignore:
                ignore.append(p[0])
        gaps = []
        for a, c, idx, b, fp in parts:
            if b[4] > bottom + 30.0:
                continue
            pts = self.footprint_points(fp, 0.8, False) if max(fp[2], fp[3]) > 150.0 else [(fp[0], fp[1])]
            for x, y in pts:
                h = self.below(x, y, b[4] + 5.0, ignore)
                if h is not None:
                    gaps.append((b[4] - h[0], h[1], h[2]))
        if not gaps:
            self.log("  %s: nothing below it at all: left alone" % uid)
            self.skipped += 1
            return "skipped"
        gaps.sort()
        gap, kind, lab = gaps[0]
        if kind not in land_on or (avoid is not None and kind != "terrain" and re.search(avoid, lab.lower())):
            self.log("  %s: would land on %s (%s): left alone, needs a decision" % (uid, lab, kind))
            self.skipped += 1
            return "skipped"
        if gap < min_drop:
            self.resting += 1
            return "resting"
        if gap > max_drop:
            self.log("  %s: %.0f cm above %s, more than this script may move: left alone" % (uid, gap, lab))
            self.skipped += 1
            return "skipped"
        self.shift(parts, -gap)
        self.moved += 1
        self.log("  %s: lowered %.0f cm onto %s (%d pieces)" % (uid, gap, lab, len(parts)))
        return "moved"

    def settle_on_terrain(self, uid, pieces, rest="low", plinth_material=None, max_drop=3000.0, roof_check=True):
        """Put a building or a pad (its lowest listed piece is the footprint) down on bare ground and close the gap
        on the downhill side with a plinth. rest="low": bury the uphill side a little (houses). rest="high": sit on
        the highest ground point, nothing buried (thin pads). Only when every point under it is bare terrain."""
        parts = self.resolve(uid, pieces)
        if not parts:
            self.skipped += 1
            return "skipped"
        parts.sort(key=lambda p: p[3][4])
        a0, c0, i0, b0, fp0 = parts[0]
        bottom = b0[4]
        top = max(p[3][5] for p in parts)
        ignore = []
        for p in parts:
            if p[0] not in ignore:
                ignore.append(p[0])
        if roof_check:
            h = self.below(fp0[0], fp0[1], top + 300.0, ignore)
            if h is not None and h[0] > top - 5.0:
                self.log("  %s: %s sits on top of it (dressed by another job): left alone" % (uid, h[2]))
                self.skipped += 1
                return "skipped"
        zs = []
        for x, y in self.footprint_points(fp0, 0.9, True):
            # from above the roof, not from the floor: once the uphill side is in the ground a trace that starts
            # at the floor would start under the surface and miss it
            h = self.below(x, y, top + 300.0, ignore)
            if h is None:
                self.log("  %s: no ground under part of it: left alone" % uid)
                self.skipped += 1
                return "skipped"
            if h[1] != "terrain":
                self.log("  %s: %s (%s) is under it, not bare ground: left alone, needs a decision" % (uid, h[2], h[1]))
                self.skipped += 1
                return "skipped"
            zs.append(h[0])
        lo = min(zs)
        hi = max(zs)
        base = hi - 3.0 if rest == "high" else lo + min(0.4 * (hi - lo), 150.0)
        dz = base - bottom
        if dz > 3.0:
            self.log("  %s: already at or below the ground (%.0f cm): left alone" % (uid, dz))
            self.resting += 1
            base = bottom
        elif dz < -max_drop:
            self.log("  %s: %.0f cm above the ground, more than this script may move: left alone" % (uid, -dz))
            self.skipped += 1
            return "skipped"
        elif dz < -3.0:
            self.shift(parts, dz)
            self.moved += 1
            self.log("  %s: lowered %.0f cm onto the ground (ground under it %.0f..%.0f)" % (uid, -dz, lo, hi))
        else:
            self.resting += 1
        if base - lo > 15.0 and plinth_material is not None:
            hgt = base - lo + 42.0
            yaw = math.degrees(math.atan2(fp0[5], fp0[4]))
            self.spawn_box("%s%s_plinth" % (self.own, uid), fp0[0], fp0[1], base + 2.0 - hgt * 0.5,
                           fp0[2] * 1.96, fp0[3] * 1.96, hgt, yaw, plinth_material)
        return "done"

    # ------------------------------------------------------------------ own pieces
    def clear_own(self):
        for a in list(self.eas.get_all_level_actors()):
            try:
                if a.get_actor_label().startswith(self.own):
                    self.eas.destroy_actor(a)
                    self.removed += 1
            except Exception:
                pass

    def spawn_box(self, label, x, y, z, sx, sy, sz, yaw, material_path):
        cube = unreal.load_asset("/Engine/BasicShapes/Cube")
        a = self.eas.spawn_actor_from_object(cube, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
        a.set_actor_label(label)
        a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
        a.set_folder_path(FOLDER)
        try:
            m = unreal.load_asset(material_path)
            if m is not None:
                a.static_mesh_component.set_material(0, m)
        except Exception:
            self.log("  material %s did not load; %s keeps the default" % (material_path, label))
        self.made += 1
        return a


def run(fix, body):
    """Run body(fix), always write the log."""
    try:
        body(fix)
    except Exception:
        fix.log("ERROR " + traceback.format_exc())
    fix.finish()
