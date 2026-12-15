"""Shared helpers for the cleanup3_fix_<n> scripts. Import it, don't run it. No side effects on import.

Ryan (Dec 15): remove junk level actors that cannot be snapped onto ground or connected to a road; log every removal
(label, class, location) so it can be put back. Builds on cleanup2_lib (same guards, same way of measuring).

What the helpers guarantee:
- A piece is found by where the survey saw it (x, y within 30 cm, bottom height within 60 cm), never by its instance
  number, so a second run finds nothing left to do and removing one piece never makes a script pick the wrong next one.
- Removals are collected first and carried out at the end, highest instance number first.
- Never touched: DIST2_ and TWIN_ actors, office and tower meshes, the plateau pad, the tower plaza, and the
  elevated-walkway loop blocks downtown (x -42400..-17300, y -12600..12600: the twin-tower job's ground). A script that
  must work there says so when it makes its Fix (allow_loop / allow_plaza).
- Every removal is written to the script's log, to <script>_removed.json next to it, and added to
  C:/Projects/wurkit/_runner/cleanup2_removed.json (label, class, mesh, material, full transform), so it can be put
  back. Those files only ever grow: a re-run adds nothing and drops nothing.
- No saving, no shell calls, no file deletes.
"""
import json
import math
import os
import time

import unreal

import cleanup2_lib as L2

LOOP = (-42400.0, -17300.0, -12600.0, 12600.0)      # walkway loop blocks: B-N1, B-S1, C-N1, C-S1 and their streets
UNDO_JSON = os.environ.get("CLEANUP3_UNDO", "C:/Projects/wurkit/_runner/cleanup2_removed.json")   # env: dry tests only


def in_rect(x, y, r):
    return r[0] <= x <= r[1] and r[2] <= y <= r[3]


def _xf(t):
    if isinstance(t, (tuple, list)):
        t = t[-1]
    return t


def tf_list(t):
    tr = t.translation
    ro = t.rotation.rotator()
    sc = t.scale3d
    return [round(tr.x, 2), round(tr.y, 2), round(tr.z, 2), round(ro.pitch, 3), round(ro.yaw, 3), round(ro.roll, 3),
            round(sc.x, 4), round(sc.y, 4), round(sc.z, 4)]


class Fix(L2.Fix):
    def __init__(self, name, log_path, own_prefix, allow_loop=False, allow_plaza=False):
        L2.Fix.__init__(self, name, log_path, own_prefix)
        self.allow_loop = allow_loop
        self.allow_plaza = allow_plaza
        self.see_through = set()      # labels a downward trace looks past
        self.plan = {}                # component path -> [actor, component, {instance number: why}]
        self.plan_actors = {}         # actor path -> (actor, why)
        self.quiet = set()            # labels whose removals are logged as one line, not one per piece
        self.undo = []
        self.cache = {}
        self.gone_inst = 0
        self.gone_act = 0
        self.refused = 0
        self.when = time.strftime("%Y-%m-%d %H:%M:%S")

    # ------------------------------------------------------------------ guards
    def blocked(self, label, x, y):
        """Why this piece may not be touched, or ''."""
        if label.startswith("DIST2_") or label.startswith("TWIN_"):
            return "DIST2_ / TWIN_ actor"
        if in_rect(x, y, L2.PLATEAU):
            return "on the plateau pad"
        if in_rect(x, y, L2.PLAZA) and not self.allow_plaza:
            return "on the tower plaza"
        if in_rect(x, y, LOOP) and not self.allow_loop:
            return "inside the walkway loop blocks (twin-tower job)"
        return ""

    def ism_comps(self, actor):
        """The actor's instanced mesh components, or None when any of them is an office or tower mesh."""
        out = []
        for c in actor.get_components_by_class(unreal.InstancedStaticMeshComponent):
            sm = c.static_mesh
            if sm is None:
                continue
            if sm.get_path_name().startswith(L2.OFFICE_DIRS):
                return None
            out.append(c)
        return out

    # ------------------------------------------------------------------ traces
    def _hit(self, x, y, z_from, ign):
        r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, z_from),
                                                   unreal.Vector(x, y, -30000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = L2.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        return (t[5].z, t[9] if len(t) > 9 else None)

    def below(self, x, y, z_from, ignore):
        """Like cleanup2_lib's: first real thing straight down, also looking past the labels in self.see_through."""
        ign = list(ignore)
        for _ in range(16):
            h = self._hit(x, y, z_from, ign)
            if h is None:
                return None
            if h[1] is None:
                return (h[0], "other", "?")
            k = self.kind_of(h[1])
            lab = h[1].get_actor_label()
            if k in ("skip", "plant") or lab in self.see_through:
                ign.append(h[1])
                continue
            return (h[0], k, lab)
        return None

    def ground_z(self, x, y, z_from):
        """Height of the bare ground (Landscape or a ground mesh) at x, y, looking past everything else."""
        ign = []
        for _ in range(40):
            h = self._hit(x, y, z_from, ign)
            if h is None or h[1] is None:
                return None
            if self.kind_of(h[1]) == "terrain":
                return h[0]
            ign.append(h[1])
        return None

    # ------------------------------------------------------------------ finding pieces
    def boxes(self, comp):
        """[(centre x, centre y, bottom z, top z)] for every instance of the component (cached until it changes)."""
        k = comp.get_path_name()
        lst = self.cache.get(k)
        if lst is None:
            lst = []
            for i in range(comp.get_instance_count()):
                got = self.box_of(comp, i)
                if got is None:
                    lst.append(None)
                else:
                    b, fp, _t = got
                    lst.append((fp[0], fp[1], b[4], b[5]))
            self.cache[k] = lst
        return lst

    def find(self, comp, x, y, z0=None, tol=30.0, ztol=60.0):
        """Instance number of the piece at x, y (and bottom height z0), or -1."""
        best = -1
        bd = tol
        for i, e in enumerate(self.boxes(comp)):
            if e is None:
                continue
            if z0 is not None and abs(e[2] - z0) > ztol:
                continue
            dd = math.hypot(e[0] - x, e[1] - y)
            if dd <= bd:
                bd = dd
                best = i
        return best

    # ------------------------------------------------------------------ planning removals
    def plan_instance(self, actor, comp, idx, why):
        e = self.boxes(comp)[idx]
        label = actor.get_actor_label()
        if e is not None:
            no = self.blocked(label, e[0], e[1])
            if no:
                self.refused += 1
                self.log("  REFUSED %s piece at (%.0f, %.0f): %s" % (label, e[0], e[1], no))
                return False
        k = comp.get_path_name()
        if k not in self.plan:
            self.plan[k] = [actor, comp, {}]
        self.plan[k][2].setdefault(idx, why)
        return True

    def plan_actor(self, actor, why):
        label = actor.get_actor_label()
        loc = actor.get_actor_location()
        no = self.blocked(label, loc.x, loc.y) if self.ism_comps(actor) == [] else ""
        if label.startswith("DIST2_") or label.startswith("TWIN_"):
            no = "DIST2_ / TWIN_ actor"
        if no:
            self.refused += 1
            self.log("  REFUSED %s: %s" % (label, no))
            return False
        self.plan_actors.setdefault(actor.get_path_name(), (actor, why))
        return True

    def remove_pieces(self, uid, pieces, why):
        """pieces: [(actor label, component name, x, y, bottom z)]. Plans the removal of each one still there."""
        n = 0
        gone = 0
        for label, cname, x, y, z0 in pieces:
            a = self.actor(label)
            if a is None:
                gone += 1
                continue
            c = self.comp(a, cname)
            if c is None:
                gone += 1
                continue
            i = self.find(c, x, y, z0)
            if i < 0:
                gone += 1
                continue
            if self.plan_instance(a, c, i, "%s: %s" % (uid, why)):
                n += 1
        self.log("  %s: %d pieces to remove, %d not there (already removed or moved)" % (uid, n, gone))
        return n

    def remove_region(self, uid, prefixes, rect, why, pred=None):
        """Plans the removal of every piece of actors whose label starts with one of `prefixes` and whose centre is
        inside rect (x0, x1, y0, y1). pred(label, (x, y, z bottom, z top)) may narrow it. Actors with no instanced
        mesh (lights, single meshes) go whole when their own location is inside rect."""
        n = 0
        na = 0
        for label, lst in self.by_label.items():
            if not label.startswith(prefixes) or label.startswith(("DIST2_", "TWIN_")):
                continue
            for a in lst:
                try:
                    comps = self.ism_comps(a)
                except Exception:
                    continue                      # destroyed earlier in this run
                if comps is None:
                    self.log("  REFUSED %s: office or tower mesh" % label)
                    continue
                if not comps:
                    loc = a.get_actor_location()
                    if in_rect(loc.x, loc.y, rect) and (pred is None or pred(label, (loc.x, loc.y, loc.z, loc.z))):
                        if not self.blocked(label, loc.x, loc.y) and self.plan_actor(a, "%s: %s" % (uid, why)):
                            na += 1
                    continue
                for c in comps:
                    for i, e in enumerate(self.boxes(c)):
                        if e is None or not in_rect(e[0], e[1], rect):
                            continue
                        if pred is not None and not pred(label, e):
                            continue
                        if self.plan_instance(a, c, i, "%s: %s" % (uid, why)):
                            n += 1
        self.log("  %s: %d pieces and %d whole actors to remove" % (uid, n, na))
        return n + na

    # ------------------------------------------------------------------ carrying removals out
    def _mat(self, comp):
        try:
            m = comp.get_material(0)
            return m.get_path_name() if m is not None else ""
        except Exception:
            return ""

    def _actor_entry(self, a, why):
        label = a.get_actor_label()
        loc = a.get_actor_location()
        ent = {"script": self.name, "when": self.when, "kind": "actor", "label": label,
               "class": a.get_class().get_name(), "path": a.get_path_name(), "x": round(loc.x, 1),
               "y": round(loc.y, 1), "z": round(loc.z, 1), "why": why, "instances": []}
        try:
            ent["folder"] = str(a.get_folder_path())
        except Exception:
            pass
        try:
            ent["actor_tf"] = tf_list(a.get_actor_transform())
        except Exception:
            pass
        xs = []
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            if c.static_mesh is None:
                continue
            mesh = c.static_mesh.get_path_name()
            mat = self._mat(c)
            bx = self.boxes(c)
            for i in range(c.get_instance_count()):
                t = _xf(c.get_instance_transform(i, True))
                ent["instances"].append({"comp": c.get_name(), "mesh": mesh, "mat": mat, "tf": tf_list(t)})
                if i < len(bx) and bx[i] is not None:
                    xs.append(bx[i])
        if xs:                                # an instanced actor sits at 0, 0, 0: give where its pieces are
            ent["x"] = round(sum(e[0] for e in xs) / len(xs), 1)
            ent["y"] = round(sum(e[1] for e in xs) / len(xs), 1)
            ent["z"] = round(min(e[2] for e in xs), 1)
        return ent

    def commit(self):
        """Carry out everything planned: pieces first (highest instance number first), then whole actors."""
        touched = {}
        for k, (a, c, idxs) in self.plan.items():
            label = a.get_actor_label()
            cls = a.get_class().get_name()
            mesh = c.static_mesh.get_path_name()
            mat = self._mat(c)
            bx = self.boxes(c)
            order = sorted(idxs, reverse=True)
            a.modify()
            c.modify()
            ext = [1e18, -1e18, 1e18, -1e18]
            for i in order:
                e = bx[i]
                t = _xf(c.get_instance_transform(i, True))
                ent = {"script": self.name, "when": self.when, "kind": "instance", "label": label, "class": cls,
                       "comp": c.get_name(), "mesh": mesh, "mat": mat, "x": round(e[0], 1), "y": round(e[1], 1),
                       "z": round(e[2], 1), "tf": tf_list(t), "why": idxs[i]}
                self.undo.append(ent)
                ext = [min(ext[0], e[0]), max(ext[1], e[0]), min(ext[2], e[1]), max(ext[3], e[1])]
                if label not in self.quiet:
                    self.log("  removed %s (%s) piece at (%.0f, %.0f, %.0f): %s" % (label, cls, e[0], e[1], e[2],
                                                                                 idxs[i]))
            done = False
            if len(order) > 200 and hasattr(c, "remove_instances"):
                try:
                    c.remove_instances(order)
                    done = True
                except Exception:
                    done = False
            if not done:
                for i in order:
                    c.remove_instance(i)
            self.gone_inst += len(order)
            if label in self.quiet:
                self.log("  removed %d pieces of %s (%s), x %.0f..%.0f, y %.0f..%.0f: %s" % (
                    len(order), label, cls, ext[0], ext[1], ext[2], ext[3], idxs[order[0]]))
            self.cache.pop(k, None)
            touched[a.get_path_name()] = a
        self.plan = {}
        for p, a in touched.items():              # an actor with nothing left in it goes too
            if p in self.plan_actors:
                continue
            left = 0
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    left += c.get_instance_count()
                elif c.static_mesh is not None:
                    left += 1
            if left == 0:
                self.log("  %s: nothing left in it, empty actor removed" % a.get_actor_label())
                self.eas.destroy_actor(a)
                self.gone_act += 1
        for p, (a, why) in self.plan_actors.items():
            ent = self._actor_entry(a, why)
            self.undo.append(ent)
            self.log("  removed actor %s (%s) at (%.0f, %.0f, %.0f), %d pieces: %s" % (
                ent["label"], ent["class"], ent["x"], ent["y"], ent["z"], len(ent["instances"]), why))
            self.eas.destroy_actor(a)
            self.gone_act += 1
        self.plan_actors = {}

    # ------------------------------------------------------------------ whole groups of actors
    def group_actors(self, uid, labels, box, grow=150.0):
        """The listed actors that still exist, or None when one of them has pieces outside the box the survey saw
        (then nothing in the group is touched). box: (x0, x1, y0, y1, ...)."""
        acts = []
        for label in labels:
            lst = self.by_label.get(label) or []
            if not lst:
                continue
            if len(lst) != 1:
                self.log("  %s: %d actors are labelled %s: group left alone" % (uid, len(lst), label))
                return None
            a = lst[0]
            comps = self.ism_comps(a)
            if comps is None:
                self.log("  REFUSED %s: office or tower mesh" % label)
                return None
            for c in comps:
                for e in self.boxes(c):
                    if e is None:
                        continue
                    if not (box[0] - grow <= e[0] <= box[1] + grow and box[2] - grow <= e[1] <= box[3] + grow):
                        self.log("  %s: %s has a piece at (%.0f, %.0f), outside where the survey saw the group: "
                                 "group left alone" % (uid, label, e[0], e[1]))
                        return None
                    no = self.blocked(label, e[0], e[1])
                    if no:
                        self.refused += 1
                        self.log("  REFUSED %s: %s" % (uid, no))
                        return None
            acts.append(a)
        return acts

    def lower_or_remove_group(self, uid, labels, box, why, step=100.0, flat=15.0):
        """A whole thing made of whole actors hanging in the air. When everything under its footprint is one flat
        clear surface it is lowered onto it; when anything is in the way (or water, or nothing) it is removed."""
        acts = self.group_actors(uid, labels, box)
        if acts is None:
            self.skipped += 1
            return "skipped"
        if not acts:
            self.log("  %s: not in the level (already removed)" % uid)
            return "gone"
        bottom = 1e18
        for a in acts:
            for c in self.ism_comps(a) or []:
                if L2.VEG_WORDS.search(a.get_actor_label().lower()):
                    continue
                for e in self.boxes(c):
                    if e is not None and e[2] < bottom:
                        bottom = e[2]
        zs = []
        labs = set()
        clear = True
        nx = max(2, int((box[1] - box[0]) / step))
        ny = max(2, int((box[3] - box[2]) / step))
        for ix in range(nx + 1):
            for iy in range(ny + 1):
                x = box[0] + 10.0 + (box[1] - box[0] - 20.0) * ix / nx
                y = box[2] + 10.0 + (box[3] - box[2] - 20.0) * iy / ny
                h = self.below(x, y, bottom - 2.0, acts)
                if h is None or h[1] == "water":
                    clear = False
                    continue
                zs.append(h[0])
                labs.add(h[2])
        if zs and bottom - max(zs) < 20.0:
            self.resting += 1
            self.log("  %s: already resting on %s" % (uid, ", ".join(sorted(labs))[:120]))
            return "resting"
        if clear and zs and max(zs) - min(zs) <= flat:
            dz = bottom - max(zs) - 0.5
            for a in acts:
                a.modify()
                a.add_actor_world_offset(unreal.Vector(0.0, 0.0, -dz), False, False)
            for a in acts:
                for c in self.ism_comps(a) or []:
                    self.cache.pop(c.get_path_name(), None)
            self.moved += 1
            self.log("  %s: lowered %.0f cm onto %s (%d actors)" % (uid, dz, ", ".join(sorted(labs))[:120], len(acts)))
            return "moved"
        self.log("  %s: cannot be lowered (below it: %s; heights %.0f..%.0f%s): removed" % (
            uid, ", ".join(sorted(labs))[:160] or "nothing", min(zs) if zs else 0.0, max(zs) if zs else 0.0,
            "" if clear else "; water or nothing under part of it"))
        for a in acts:
            self.plan_actor(a, "%s: %s" % (uid, why))
        return "removed"

    # ------------------------------------------------------------------ log
    def _merge(self, path, entries):
        old = []
        try:
            if os.path.exists(path):
                with open(path) as f:
                    old = json.load(f).get("removed", [])
        except Exception:
            path = path[:-5] + time.strftime("_%Y%m%d_%H%M%S") + ".json"     # never overwrite one we cannot read
            old = []
        with open(path, "w") as f:
            json.dump({"note": "Level pieces removed by the cleanup3_fix scripts (Ryan, Dec 15). kind instance: "
                               "add an instance of mesh/mat to the component of the actor `label` with transform "
                               "tf = [x, y, z, pitch, yaw, roll, sx, sy, sz]. kind actor: respawn it with its "
                               "instances. x, y, z = piece centre and bottom height, cm.",
                       "removed": old + entries}, f)
        return path

    def finish(self):
        if self.plan or self.plan_actors:
            try:
                self.commit()
            except Exception:
                import traceback
                self.log("ERROR in commit " + traceback.format_exc())
        self.log("%s: removed %d pieces and %d whole actors, refused %d" % (
            self.name, self.gone_inst, self.gone_act, self.refused))
        if self.undo:
            for path in (os.path.splitext(self.log_path)[0] + "_removed.json", UNDO_JSON):
                try:
                    if os.path.isdir(os.path.dirname(path)):
                        self.log("undo list: %d entries added to %s" % (len(self.undo), self._merge(path, self.undo)))
                except Exception as e:
                    self.log("could not write %s: %s" % (path, e))
        L2.Fix.finish(self)


def run(fix, body):
    """Run body(fix), carry out the planned removals, always write the log and the undo list."""
    import traceback
    try:
        body(fix)
        fix.commit()
    except Exception:
        fix.log("ERROR " + traceback.format_exc())
        if fix.plan or fix.plan_actors:
            fix.log("because of the error, %d planned removals were NOT carried out" % (
                sum(len(v[2]) for v in fix.plan.values()) + len(fix.plan_actors)))
        fix.plan = {}
        fix.plan_actors = {}
    fix.finish()
