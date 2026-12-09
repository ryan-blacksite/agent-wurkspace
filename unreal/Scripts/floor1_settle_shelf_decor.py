"""Floor 10: settle the floating shelf decor in the CEO, Eli and Taylor offices.

Ryan: "Are we ever going to fix the floaters?" and "A lot of the articles in my office are floating as well."
After the ceiling-height change the built-in shelves moved but the books, vases, bowls, orbs, armillaries,
plant and horse on them did not, so they hung 3-70 cm above the boards.

For each target item the support under it is the higher of
  - a complex line trace straight down from 6 cm above the item's bottom (so a counter the item is sunk into
    still counts, and a board above a tall item does not), and
  - the top of any other mesh whose footprint holds the item's centre and whose top is at or below its bottom.
Items drop straight down by the gap (x, y and rotation stay). Lowest first, repeated until nothing moves, so
items standing on other items follow them down. Only the moved actors' packages are saved.

Targets: shelf decor in Floor1/Rooms/{CEO,Eli,Taylor} (labels with "shelf", and Eli's elib_* pieces), the two
props on those shelves (prop_13_desk, prop_25_table), and Floor1/Books items standing in those rooms' shelves.
The other offices' bookcases were checked and their books already sit on the boards.

Run in the editor: py "Scripts/floor1_settle_shelf_decor.py"
"""
import unreal, os, json

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ROOM_SUPPORTS = ("ceoo_", "elib_", "tayo_")
L = []


def bounds_list():
    out = []
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor) and not a.get_editor_property("hidden"):
            o, e = a.get_actor_bounds(False)
            out.append((a, o, e))
    return out


def support(a, o, e, all_b):
    bot = o.z - e.z
    # start 6 cm above the item's bottom (or at its top if shorter): an item sunk a little into a counter
    # must still find that counter, not fall through into the cabinet; a tall item whose top pokes past
    # the board above must not land on that board
    hit = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(o.x, o.y, min(o.z + e.z - 0.1, bot + 6.0)), unreal.Vector(o.x, o.y, bot - 300.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [a], unreal.DrawDebugTrace.NONE, True)
    sup, under = bot - 300.0, ""
    if hit:
        t = hit.to_tuple()
        sup, under = t[5].z, (t[9].get_actor_label() if t[9] else "")
    for b, bo, be in all_b:
        if b == a:
            continue
        top = bo.z + be.z
        if top > bot + 0.5 or top <= sup:
            continue
        if abs(o.x - bo.x) <= be.x and abs(o.y - bo.y) <= be.y:
            sup, under = top, b.get_actor_label()
    return bot - sup, under


# Standing on the CEO fireplace hearth or Taylor's cabinet counter. Neither surface has collision or a
# bounds top the check can see, so the trace drops these through into the hearth / cabinet. Left alone.
SKIP = {"tayo_shelf_vase_bronze_0", "tayo_shelf_armillary_1", "ceoo_shelf_vase_black_10", "ceoo_shelf_vase_black_4",
        "ceoo_shelf_vase_bronze_0", "prop_13_desk", "book_13_00", "book_13_01", "book_13_02", "book_13_03", "book_13_04"}


def is_target(a, under):
    lab, folder = a.get_actor_label(), str(a.get_folder_path())
    if lab in SKIP and (folder != "Floor1/Books" or 600 < a.get_actor_location().x < 660):
        return False
    if folder in ("Floor1/Rooms/CEO", "Floor1/Rooms/Taylor") and "_shelf_" in lab:
        return True
    if folder == "Floor1/Rooms/Eli" and lab.startswith("elib_") and lab != "elib_builtin":
        return True
    if lab in ("prop_13_desk", "prop_25_table"):
        return True
    if folder == "Floor1/Books" and under.startswith(ROOM_SUPPORTS):
        return True
    return False


moved = {}      # package -> {"label", "drop", "on"}  (labels repeat: book_00_00 is on several shelves)
actors = {}     # package -> actor
targets = set()
all_b = bounds_list()
for a, o, e in all_b:
    if e.x > 70 or e.y > 70 or e.z > 90:
        continue
    if is_target(a, support(a, o, e, all_b)[1]):
        targets.add(a)
for rnd in range(4):
    n = 0
    order = sorted(targets, key=lambda a: a.get_actor_bounds(False)[0].z - a.get_actor_bounds(False)[1].z)
    for a in order:
        o, e = a.get_actor_bounds(False)
        gap, under = support(a, o, e, all_b)
        if not (0.5 < gap < 80):
            continue
        a.modify()
        p = a.get_actor_location()
        a.set_actor_location(unreal.Vector(p.x, p.y, p.z - gap), False, False)
        # refresh this actor's bounds for the items that stand on it
        all_b = [(b, *(b.get_actor_bounds(False))) if b == a else (b, bo, be) for b, bo, be in all_b]
        key = a.get_package().get_name()
        rec = moved.setdefault(key, {"label": a.get_actor_label(), "drop": 0.0, "on": ""})
        rec["drop"] = round(rec["drop"] + gap, 2)
        rec["on"] = under
        actors[key] = a
        n += 1
    L.append("round %d moved %d" % (rnd, n))
    if n == 0:
        break

pkgs = [a.get_package() for a in actors.values()]
ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False) if pkgs else True
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Saved", "settle_shelf_decor.json"), "w") as f:
    json.dump(moved, f, indent=1)
unreal.log("MCPSETTLE %s | %d actors, %d packages saved=%s" % (" | ".join(L), len(moved), len(pkgs), ok))
