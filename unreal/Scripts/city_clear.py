"""Shared clear-spot check for the city build-out jobs (24-33). Import it, don't run it. No side effects on import.

Ryan (Dec 11): "It doesn't replace the good stuff we recently did, right? I want it to start building out empty areas."

Every build-out job is additions only: it never moves, replaces or deletes an actor it didn't make. Before it places
anything, it asks this module whether the spot is clear, and skips the spot (and logs it) when it isn't.

The one exception (Dec 12, after the first landmark run): a landmark job may clear its own spot of trees and shrubs.
The PC's run of jobs 60-66 skipped 112 tram pieces for shrubs and lost the conference hall to one street tree. Pass
clear_vegetation=True and is_clear() says a spot is clear when trees, palms, shrubs, hedges or scrub are the only
thing in the way, and notes them as pending. Nothing is removed until the job builds there: claim() (or commit())
removes everything pending and logs it; rollback() forgets it when a later check for the same structure fails, so a
rejected spot keeps its trees. Buildings, towers, protected areas and the bay still block.

    import city_clear as CC
    clear = CC.Clearance(own_prefix="pkgx_", log=log)        # one scan of the level, at the start of the run
    z = clear.ground(x, y)                                   # top of whatever you'd stand on at x, y (or None)
    if clear.is_clear(x0, x1, y0, y1, z, z + 1800):          # an axis-aligned box, cm
        ... build ...
        clear.claim(x0, x1, y0, y1, z, z + 1800)             # so your own later pieces don't land on it

How it decides:
- It collects a box for every static mesh in the level: one per instance for instanced meshes (lamps, trees, cars,
  windows), and the component bounds for everything else. Your own prefix is left out (you rebuild those anyway).
- Terrain doesn't block: Landscape actors, and any single mesh or mesh instance more than TERRAIN_SPAN (200 m) across
  both ways, such as tower_city_bay's `bay_coast_terrain` ring, whose bounding box covers the whole empty downtown.
- Flat things you stand on don't block: any box less than SURFACE_H (40 cm) tall counts as a surface (roads,
  sidewalks, kerbs, paint, water, plaza slabs, pads). Landscape doesn't block either.
- A box blocks when it overlaps yours in plan, grown by `margin` (default 50 cm), and in height.
- PROTECTED areas (Ryan's tower and plaza, the reception, the bay water) are never clear, whatever is or isn't there.
  Job 29 (marina) is the only job that may build over the water; it passes allow_water=True.
- Vegetation is any mesh whose actor label, mesh name or component name names a plant (VEG_WORDS: tree, palm,
  shrub, bush, hedge, scrub, olive, frond, fern, grass, flower, foliage, leaf), unless it also names a man-made
  thing (NOT_VEG_WORDS: planter, pot, grate, glass, frame, door, sign, canopy, wall, tower). "street" is not a tree.
"""
import math
import re

import unreal

SURFACE_H = 40.0          # boxes thinner than this are ground, not obstacles
TERRAIN_SPAN = 20000.0    # a single non-instanced mesh wider than this (200 m) both ways is terrain (coast, hills,
                          # ground), not a building: its bounding box spans empty land, so it isn't an obstacle
CELL = 2000.0             # spatial hash cell (20 m)

# Plan rectangles (x0, x1, y0, y1) no build-out job may touch, whatever the trace says.
PROTECTED = {
    "tower_and_plaza": (-3330.0, 2500.0, -2400.0, 2400.0),   # Ryan's tower (x -1544..1544, y -1394..1394) and its plaza
}
WATER = (
    (6500.0, 60000.0, -60000.0, 60000.0),     # bay water A (east of x 6500)
    (-2500.0, 6500.0, 6500.0, 60000.0),       # bay water B (north-east)
)

VEG_WORDS = re.compile(r"(?<!s)tree|palm|shrub|bush|hedge|scrub|olive|frond|fern|grass|flower|foliage|leaf|leaves")
NOT_VEG_WORDS = re.compile(r"planter|(?<![a-z])pot|grate|glass|frame|door|sign|canopy|wall|tower")

_SKIP_CLASSES = ("Landscape", "LandscapeProxy", "LandscapeStreamingProxy", "WorldPartitionHLOD")
_HLOD_CLASSES = ("WorldPartitionHLOD",)


def _boxes_overlap(a, b, m=0.0):
    return (a[0] - m < b[1] and b[0] - m < a[1] and a[2] - m < b[3] and b[2] - m < a[3]
            and a[4] < b[5] and b[4] < a[5])


def is_vegetation(*names):
    """True when the names (actor label, mesh name, component name) say plant and not a man-made thing."""
    t = " ".join(n.lower() for n in names if n)
    return bool(VEG_WORDS.search(t)) and not NOT_VEG_WORDS.search(t)


def hit_of(r):
    """The HitResult inside a line_trace_single result (a HitResult, or a tuple holding one)."""
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = hit_of(x)
            if h is not None:
                return h
    return None


class Clearance:
    def __init__(self, own_prefix, log=print, allow_water=False, clear_vegetation=False):
        self.own = own_prefix
        self.log = log
        self.allow_water = allow_water
        self.clear_vegetation = clear_vegetation
        self.boxes = []           # (box, who); box is None once the thing was removed
        self.refs = []            # per box: (actor, component, instance index or None, is vegetation), or None
        self.by_comp = {}         # component path -> box indices, to renumber instances after a removal
        self.grid = {}
        self.cleared = 0          # vegetation pieces removed by this run
        self.pending = []         # (box, what) cleared by is_clear but not yet removed: claim()/commit() removes them
        self.eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        self.skipped = 0
        self._ignore = None       # own actors, for traces (filled on the first ground() call)
        self._scan()

    # ------------------------------------------------------------------ scan
    def _add(self, box, who, ref=None):
        if box[5] - box[4] < SURFACE_H:
            return
        i = len(self.boxes)
        self.boxes.append((box, who))
        self.refs.append(ref)
        if ref is not None:
            self.by_comp.setdefault(ref[1].get_path_name(), []).append(i)
        for cx in range(int(math.floor(box[0] / CELL)), int(math.floor(box[1] / CELL)) + 1):
            for cy in range(int(math.floor(box[2] / CELL)), int(math.floor(box[3] / CELL)) + 1):
                self.grid.setdefault((cx, cy), []).append(i)

    def _scan(self):
        n_act = n_inst = 0
        terrain = []
        for a in self.eas.get_all_level_actors():
            label = a.get_actor_label()
            if label.startswith(self.own):
                continue
            cls = a.get_class().get_name()
            if cls.startswith(_SKIP_CLASSES) or "HLOD" in label:
                continue
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
            if not comps:
                continue
            n_act += 1
            for c in comps:
                if not c.is_visible():
                    continue
                sm = c.static_mesh
                # foliage-tool instances live in the foliage actor's own records; editing them directly corrupts it,
                # so painted foliage keeps blocking (none of the city jobs paint foliage)
                veg = not cls.startswith("InstancedFoliageActor") and \
                    is_vegetation(label, sm.get_name() if sm else "", c.get_name())
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    if sm is None:
                        continue
                    bb = sm.get_bounding_box()
                    lo, hi = bb.min, bb.max
                    corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                        box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                               max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                        n_inst += 1
                        # one instance 200 m+ across both ways is terrain too (e.g. promx_ground_banks, ~1 km
                        # wide, z -3604..-1101): as an obstacle it would block every spot in the city
                        if box[1] - box[0] > TERRAIN_SPAN and box[3] - box[2] > TERRAIN_SPAN:
                            terrain.append(label)
                            continue
                        self._add(box, label, (a, c, i, veg))
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    if 2 * e.x > TERRAIN_SPAN and 2 * e.y > TERRAIN_SPAN:
                        terrain.append(label)
                        continue
                    self._add((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z), label,
                              (a, c, None, veg))
        self.log(f"city_clear: scanned {n_act} actors, {n_inst} instances; {len(self.boxes)} obstacle boxes "
                 f"(own prefix {self.own} left out); treated as terrain, not obstacles: {sorted(set(terrain)) or 'none'}")

    # ------------------------------------------------------------------ queries
    def _hits(self, q, margin):
        """Indices of the live boxes overlapping q (grown by margin in plan)."""
        seen = set()
        for cx in range(int(math.floor((q[0] - margin) / CELL)), int(math.floor((q[1] + margin) / CELL)) + 1):
            for cy in range(int(math.floor((q[2] - margin) / CELL)), int(math.floor((q[3] + margin) / CELL)) + 1):
                for i in self.grid.get((cx, cy), ()):
                    if i in seen:
                        continue
                    seen.add(i)
                    b = self.boxes[i][0]
                    if b is not None and _boxes_overlap(q, b, margin):
                        yield i

    def _is_veg(self, i):
        r = self.refs[i]
        return r is not None and r[3]

    def blocked_by(self, x0, x1, y0, y1, z0, z1, margin=50.0, veg_ok=False):
        """None if the box is clear, else a short reason (what's in the way). With veg_ok, trees and shrubs don't
        count (is_clear removes them when clear_vegetation is on)."""
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        for name, r in PROTECTED.items():
            if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
                return f"protected: {name}"
        if not self.allow_water:
            for r in WATER:
                if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
                    return "protected: bay water"
        for i in self._hits(q, margin):
            if veg_ok and self._is_veg(i):
                continue
            return self.boxes[i][1]
        return None

    def is_clear(self, x0, x1, y0, y1, z0, z1, margin=50.0, what=""):
        why = self.blocked_by(x0, x1, y0, y1, z0, z1, margin, veg_ok=self.clear_vegetation)
        if why is None and self.clear_vegetation:
            self.pending.append(((x0, x1, y0, y1, z0, z1, margin), what))
        if why is not None:
            self.skipped += 1
            if what:
                self.log(f"skip {what}: blocked by {why}")
            return False
        return True

    def commit(self):
        """Remove the trees and shrubs in every spot is_clear passed since the last commit/rollback (call it once
        the structure is being built). Returns True, or False when some couldn't be removed (logged): don't build."""
        fails = []
        for (x0, x1, y0, y1, z0, z1, margin), what in self.pending:
            why = self.clear_vegetation_in(x0, x1, y0, y1, z0, z1, margin, what)
            if why:
                fails.append(why)
                self.log(f"could not clear {what or 'a spot'}: {why}")
        self.pending = []
        if fails:
            self.skipped += 1
        return not fails

    def rollback(self):
        """Forget the pending spots (a later check for the same structure failed, so nothing is built there)."""
        self.pending = []

    def clear_vegetation_in(self, x0, x1, y0, y1, z0, z1, margin=50.0, what=""):
        """Remove the trees and shrubs overlapping the box. Returns None when it worked, else why it couldn't.
        Call it only once blocked_by(..., veg_ok=True) has said nothing else is in the way."""
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        hits = [i for i in self._hits(q, margin) if self._is_veg(i)]
        if not hits:
            return None
        per_comp = {}
        whole = {}
        for i in hits:
            a, c, idx, _ = self.refs[i]
            if idx is None:
                whole.setdefault(a.get_path_name(), (a, []))[1].append(i)
            else:
                per_comp.setdefault(c.get_path_name(), (a, c, set()))[2].add(idx)
        labels = sorted({self.boxes[i][1] for i in hits})
        try:
            for path, (a, c, idxs) in per_comp.items():
                a.modify()
                c.modify()
                for idx in sorted(idxs, reverse=True):
                    c.remove_instance(idx)
                self._renumber(path, idxs)
            for path, (a, ids) in whole.items():
                mesh_comps = a.get_components_by_class(unreal.StaticMeshComponent)
                all_veg = all(is_vegetation(a.get_actor_label(), m.static_mesh.get_name() if m.static_mesh else "",
                                            m.get_name()) for m in mesh_comps)
                if all_veg:
                    self.eas.destroy_actor(a)
                    for j in self.by_comp_of_actor(path):
                        self.boxes[j] = (None, self.boxes[j][1])
                else:
                    a.modify()
                    for i in ids:
                        c = self.refs[i][1]
                        c.modify()
                        c.set_visibility(False, True)
                        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                for i in ids:
                    self.boxes[i] = (None, self.boxes[i][1])
        except Exception as ex:
            return f"vegetation that couldn't be removed ({', '.join(labels)}: {ex})"
        self.cleared += len(hits)
        self.log(f"cleared {len(hits)} tree/shrub pieces{' for ' + what if what else ''}: {', '.join(labels)}")
        return None

    def by_comp_of_actor(self, actor_path):
        """Box indices of every component of the actor (after the actor is deleted, they are all gone)."""
        out = []
        for path, ids in self.by_comp.items():
            if path.startswith(actor_path + "."):
                out.extend(ids)
        return out

    def _renumber(self, comp_path, removed):
        """After removing instances from a component, drop their boxes and shift the later instance numbers down."""
        removed = sorted(removed)
        keep = []
        for i in self.by_comp.get(comp_path, ()):
            a, c, idx, veg = self.refs[i]
            if idx in removed:
                self.boxes[i] = (None, self.boxes[i][1])
                self.refs[i] = None
                continue
            shift = sum(1 for r in removed if r < idx)
            self.refs[i] = (a, c, idx - shift, veg)
            keep.append(i)
        self.by_comp[comp_path] = keep

    def claim(self, x0, x1, y0, y1, z0, z1):
        """Mark a box as taken by this run (so the job's own later pieces don't overlap it). Building here means the
        pending trees and shrubs go now. Returns False when they couldn't be removed (don't build there)."""
        ok = self.commit() if self.pending else True
        self._add((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)), self.own + "(this run)")
        return ok

    def ground(self, x, y, z_top=60000.0):
        """Top z of what you'd stand on at x, y (landscape, road, slab or roof): a downward complex trace that
        ignores your own prefix. Returns None on no hit."""
        if self._ignore is None:
            self._ignore = [a for a in self.eas.get_all_level_actors() if a.get_actor_label().startswith(self.own)]
        # Dec 11: the first hit over the city was World Partition's HLOD landscape proxy at z 0, 38 m above the
        # streets (z -3800), so jobs 27 and 32 floated; under trees it was the leaf canopy. Trace again past:
        #   - HLOD actors (render stand-ins, not ground), and
        #   - a hit partway up an obstacle box (taller than SURFACE_H), such as a tree's leaves; top faces (decks, pads, roofs) count.
        # Thin things (roads, pavers, slabs, roof slabs) still count as ground, as before.
        ignore = list(self._ignore)
        for _ in range(12):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, z_top), unreal.Vector(x, y, -20000.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            z = t[5].z
            a = t[9] if len(t) > 9 else None
            if a is None:
                return z
            # Dec 13: LandscapeStreamingProxy actors ARE the landscape here (with collision); skipping them made every
            # lot on bare landscape read "no ground" (the Strip, Arts, the outskirts). Only HLOD stand-ins are skipped.
            if a.get_class().get_name().startswith(_HLOD_CLASSES) or "HLOD" in a.get_actor_label() \
                    or self._obstacle_top(x, y, z):
                ignore.append(a)
                continue
            return z
        return None

    def _obstacle_top(self, x, y, z, tol=5.0):
        """True when x, y, z is partway up an obstacle: inside its box, more than SURFACE_H above its bottom and
        below its top, as on a tree's leaves. A hit on the top face of a box (a deck, a lot pad, a roof) is ground."""
        for i in self.grid.get((int(math.floor(x / CELL)), int(math.floor(y / CELL))), ()):
            b, _ = self.boxes[i]
            if b is not None and b[0] <= x <= b[1] and b[2] <= y <= b[3] and b[4] + SURFACE_H < z < b[5] - tol:
                return True
        return False
