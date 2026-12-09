"""The tower's heights, in one place (Unreal cm). Every tower_*.py script and floor9_build.py read these.

Ryan, Dec 9: "Raise the ceiling on every floor by about 2 feet" and "Make the ground floor lobby extra tall, about two
floors high". Storeys went from 320 to 380 cm. The main floor (floor 10) stays at z 0 and everything else hangs under it:
floors 2 to 9 one storey apart, and floor 1, the lobby, two storeys tall under floor 2, with a mezzanine one storey up.

Use from a script run with py "Scripts/x.py":
    import sys, os, importlib
    sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
    import tower_levels as TL; importlib.reload(TL)
"""
STOREY = 380.0                 # floor to floor (was 320)
SLAB = 35.0                    # slab depth; a floor's ceiling is under the slab above
CEIL = STOREY - SLAB           # 345: ceiling height above a floor on 1-9
RAISE = 60.0                   # how much every ceiling went up (floor 10's walls, 320 -> 380)
OLD_STOREY = 320.0
LOBBY = 2 * STOREY             # floor 1 is two storeys tall
ROOF = STOREY                  # top of floor 10's walls (the roof line)


def zf(n):
    """Floor level of floor n (10 is the main floor at 0)."""
    if n == 1:
        return zf(2) - LOBBY
    return -(10 - n) * STOREY


GROUND = zf(1)                 # -3800: the plaza and floor 1
MEZZ = zf(1) + STOREY          # the lobby mezzanine's floor level
LOBBY_CEIL = zf(2) - SLAB      # the lobby's ceiling


def ceiling(n):
    """Ceiling height of floor n, absolute z."""
    return LOBBY_CEIL if n == 1 else zf(n) + CEIL
