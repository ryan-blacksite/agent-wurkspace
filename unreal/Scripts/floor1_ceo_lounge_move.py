"""Floor 10 (level Floor1): CEO office lounge closer to the fireplace (2026-12-09).

Ryan: "Move the couch and the coffee table in the CEO office closer to the fireplace to give room around the door.
Move the couch and coffee table slightly to the right to center it with the fireplace."

The fireplace opening is centred at y 805 in the west built-in (hearth front at x ~660). The sofa (back to the east,
facing the fire) and the glass coffee table move 80 cm west and onto the y 805 line; the vase and armillary on the
table and the lounge downlight move with them. The sofa's east end now stops at x ~972, well clear of the CEO door
(x 1034..1125). Absolute targets, so it is safe to run again. Saves only these actors.
"""
import unreal

FIRE_Y = 805.0
SOFA = (925.0, FIRE_Y)                # was (1005, 840)
TABLE = (780.0, FIRE_Y)               # was (860, 830)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
touched = []


def one(acts, label):
    got = acts.get(label, [])
    if len(got) != 1:
        raise RuntimeError(f"ceo lounge move: expected one {label}, found {len(got)}")
    return got[0]


def move_to(a, x, y):
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(x, y, p.z), False, False)
    touched.append(a)


def run():
    acts = {}
    for a in ea.get_all_level_actors():
        acts.setdefault(a.get_actor_label(), []).append(a)
    table = one(acts, "ceoo_coffee_table")
    tp = table.get_actor_location()
    dx, dy = TABLE[0] - tp.x, TABLE[1] - tp.y
    for lab in ("ceoo_table_vase", "ceoo_table_sphere", "ceoo_spot_lounge"):     # ride along with the table
        a = one(acts, lab)
        p = a.get_actor_location()
        move_to(a, p.x + dx, p.y + dy)
    move_to(table, *TABLE)
    move_to(one(acts, "ceoo_sofa"), *SOFA)
    L.append(f"table moved by ({dx:.0f}, {dy:.0f})")
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in touched], False)
    L.append(f"saved {len(touched)} ok={ok}")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOLOUNGE " + " | ".join(L))
open(unreal.Paths.project_saved_dir() + "ceo_lounge_move.txt", "w").write(" | ".join(L) + "\nDONE\n")
