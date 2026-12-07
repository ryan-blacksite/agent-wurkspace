"""Floor 1: bookcases stand upright and flush to their wall, with real scanned books on the shelves.

Ryan, 2026-12-07: the bookcases looked tilted and off the wall, and the grey toy book blocks should be real-looking
books in natural colours. The books are scanned objects from the free Quixel Megascans collection on Fab
(installed into /Game/Fab/Megascans/3D): Blue, Red, Green, White, and White and Blue Book.

Run in the Unreal editor on the PC, after floor1_modern.py:
    py "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts/floor1_books.py"

What it does, and it is safe to run again (it clears its own "book_" actors first):
- Squares every bookcase up (no pitch or roll, yaw on a right angle) and slides it back until it stands 0.5 cm off
  whatever is behind it. The ones in front of the window walls stood 11.5 cm off the glass.
- Replaces each toy "kt.decor.shelf.books" block with a row of scanned books standing on the same shelf, spines out,
  in mixed colours and sizes, some rows finished with a small flat stack. The row positions are kept as tags on
  the bookcase, so a second run puts the books back in the same places.
"""
import random
import unreal

LEVEL = "/Game/Maps/Floor1"
FOLDER = "Floor1/Books"
LABEL = "book_"
SHELF = "kt.furn.shelf.builtin"
TOY_BOOKS = "kt.decor.shelf.books"
TAG = "books:"
_MS = "/Game/Fab/Megascans/3D/"
BOOKS = [
    _MS + "Blue_Book_vecsfd2qx/Medium/vecsfd2qx_tier_2/StaticMeshes/vecsfd2qx_tier_2",
    _MS + "Red_Book_vebrbcmqx/Medium/vebrbcmqx_tier_2/StaticMeshes/vebrbcmqx_tier_2",
    _MS + "Green_Book_vdkvbb2/Medium/vdkvbb2_tier_2/StaticMeshes/vdkvbb2_tier_2",
    _MS + "White_Book_vf0pbfyoa/Medium/vf0pbfyoa_tier_2/StaticMeshes/vf0pbfyoa_tier_2",
    _MS + "White_and_Blue_Book_vdkvbea/Medium/vdkvbea_tier_2/StaticMeshes/vdkvbea_tier_2",
]
ROW = 44.0          # cm of shelf each row fills
FRONT = 14.0        # shelf-local y the book fronts line up near (the bookcase front edge is at +17)
GAP = 0.5           # cm left between a bookcase and its wall
SPINE = 1.0         # which way the scanned spines face (+1 or -1 along the shelf), checked in the editor

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ml = unreal.MathLibrary


def open_level():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != LEVEL:
        levels.load_level(LEVEL)
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def save_all():
    # Floor1 keeps one file per actor, so save every dirty package, not just the level.
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


def trace(world, start, end, ignore):
    hit = unreal.SystemLibrary.line_trace_single(world, start, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True,
                                                 ignore, unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    t = hit.to_tuple()
    return t[3], t[4], t[9]     # distance (cm), impact point, actor


def remember_rows(shelves, toys):
    """Keep each toy block's spot (shelf-local x and z) as a tag on its bookcase, then delete the block."""
    for toy in toys:
        loc = toy.get_actor_location()
        shelf = min(shelves, key=lambda s: (s.get_actor_location() - loc).length())
        local = ml.inverse_transform_location(shelf.get_actor_transform(), loc)
        tags = list(shelf.get_editor_property("tags"))
        tag = f"{TAG}{local.x:.1f}:{local.z:.1f}"
        if tag not in [str(t) for t in tags]:
            tags.append(unreal.Name(tag))
            shelf.set_editor_property("tags", tags)
        actors.destroy_actor(toy)


def rows_of(shelf):
    out = []
    for t in shelf.get_editor_property("tags"):
        s = str(t)
        if s.startswith(TAG):
            x, z = s[len(TAG):].split(":")
            out.append((float(x), float(z)))
    return out


def square_and_flush(world, shelf):
    shelf.modify()      # mark the actor's file dirty, or save_dirty_packages skips the move
    r = shelf.get_actor_rotation()
    shelf.set_actor_rotation(unreal.Rotator(0.0, 0.0, round(r.yaw / 90.0) * 90.0), False)
    tf = shelf.get_actor_transform()
    gaps = []
    for z in (30.0, 100.0, 180.0):
        for lx in (-55.0, 0.0, 55.0):
            h = trace(world, ml.transform_location(tf, unreal.Vector(lx, 0.0, z)),
                      ml.transform_location(tf, unreal.Vector(lx, -150.0, z)), [shelf])
            if h:
                gaps.append(h[0] - 17.5)     # the back panel is 17.5 cm behind the pivot
    if not gaps:
        return 0.0
    move = min(gaps) - GAP
    if 0.2 < move < 30.0:
        back = ml.transform_direction(tf, unreal.Vector(0.0, -1.0, 0.0))
        shelf.set_actor_location(shelf.get_actor_location() + back * move, False, False)
        return move
    return 0.0


def surface(world, shelf, lx, z):
    """Top of the shelf board under a toy block's spot."""
    tf = shelf.get_actor_transform()
    for ly in (5.0, 0.0, 10.0):
        h = trace(world, ml.transform_location(tf, unreal.Vector(lx, ly, z + 12.0)),
                  ml.transform_location(tf, unreal.Vector(lx, ly, z - 30.0)), [])
        if h and h[2] == shelf:
            return ml.inverse_transform_location(tf, h[1]).z
    return z


def place(mesh, tf, local, x_axis, z_axis, label):
    rot = ml.make_rot_from_xz(ml.transform_direction(tf, x_axis), ml.transform_direction(tf, z_axis))
    a = actors.spawn_actor_from_object(mesh, ml.transform_location(tf, local), rot)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def fill_row(shelf, idx, lx, z, books, rng):
    tf = shelf.get_actor_transform()
    up, along = unreal.Vector(0.0, 0.0, 1.0), unreal.Vector(SPINE, 0.0, 0.0)
    stack = rng.random() < 0.5
    start, end = lx - ROW / 2.0, lx + ROW / 2.0
    upright_end = end - (26.0 if stack else 0.0)
    x, n = start, 0
    while True:
        mesh, ext = rng.choice(books)
        s = rng.uniform(0.95, 1.1)
        thick = 2.0 * ext.z * s
        if x + thick > upright_end:
            break
        depth = ext.y * s
        local = unreal.Vector(x + thick / 2.0, FRONT - depth - rng.uniform(0.0, 1.5), z + ext.x * s + 0.05)
        a = place(mesh, tf, local, up, along, f"{LABEL}{idx:02d}_{n:02d}")
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        x += thick + rng.uniform(0.05, 0.4)
        n += 1
    if stack:
        h = z
        cx = upright_end + 13.5
        for k in range(rng.randint(2, 3)):
            mesh, ext = rng.choice(books)
            a = place(mesh, tf, unreal.Vector(cx + rng.uniform(-1.0, 1.0), FRONT - 9.0, h + ext.z),
                      unreal.Vector(1.0, rng.uniform(-0.06, 0.06), 0.0), up, f"{LABEL}{idx:02d}_{n:02d}")
            h += 2.0 * ext.z
            n += 1
    return n


def main():
    world = open_level()
    for a in actors.get_all_level_actors():
        if a.get_actor_label().startswith(LABEL):
            actors.destroy_actor(a)
    shelves, toys = [], []
    for a in actors.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.endswith(SHELF):
            shelves.append(a)
        elif lab.endswith(TOY_BOOKS):
            toys.append(a)
    shelves.sort(key=lambda a: a.get_actor_label())
    remember_rows(shelves, toys)
    books = []
    for p in BOOKS:
        m = unreal.load_asset(p)
        b = m.get_bounding_box()
        books.append((m, b.max))      # the scans are centred: max is the half size (x height, y depth, z thickness)
    moved, placed = [], 0
    for i, shelf in enumerate(shelves):
        d = square_and_flush(world, shelf)
        if d:
            moved.append(f"{shelf.get_actor_label()} {d:.1f} cm")
        rng = random.Random(shelf.get_actor_label())
        for lx, z in rows_of(shelf):
            placed += fill_row(shelf, i, lx, surface(world, shelf, lx, z), books, rng)
    save_all()
    unreal.log(f"floor1_books: {len(shelves)} bookcases, moved back to the wall: {moved}; {placed} books placed")


main()
