"""park_bayx_east_towers: parking fix on bayx_east_towers.py, the Neon District (job 306 of the office swarm).
Base: main.

SWARM.md job table, row 306, word for word:
"| 306 | `park_bayx_east_towers` | Parking fix on bayx_east_towers.py (base: main): hide the garage; see Parking
| `bxet_` | `Bay/East/Towers` | | open |"

SWARM.md, "Parking, beaches and channel mansions (300-324, Dec 13)", word for word (the parts that bind
this job): "**Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs
301-316 each change one script's standalone garage, same prefix and folder, base: main, nothing else changed:"
"- **306 `park_bayx_east_towers`** (`bayx_east_towers.py`): **Keep it, hidden:** The Neon District is a
nightlife hub: keep its garage, hidden (wrapped with club fronts, rooftop lounge)."

What changed from bayx_east_towers.py on main (everything else is that script, unchanged): the NW block's
north-face district garage keeps its decks, columns, barrier entry lane and P sign, but its open-deck faces
are hidden behind a club-front liner: the ground floor reads as two neon clubs flanking a discreet 12 m
entry portal (barrier, lane paint, P sign kept), and the two upper levels read as the podium's normal lit
club facade (white bands, teal light lines, lit glass between fins) with the deck floors, soffits and columns
kept behind the glass. On the catwalk terrace above the garage section, a rooftop lounge (bar with stools,
lounge sofas, pergola, planters, festoon lights) sits behind the glass parapet. Same bxet_ prefix, same
Bay/East/Towers folder; run this instead of bayx_east_towers.py, never alongside it. On merge, move this
file over bayx_east_towers.py (the fix-job precedent, SWARM.md jobs 119-131).

Original job (bayx_east_towers: job 43 of the office swarm). The Neon District on the east pad across the bay: sculpted
neon-edged sail towers, a spiral landmark tower, apartment towers with curved balconies on both banks of the canal,
clubs at the foot of the towers, a hotel with a rooftop pool club, a late-night spa and lounges.

SWARM.md job 43, word for word:
    "**Picture to match:** blacksite-comms `references/city/neon-district.png`. Falling short of it gets the hand-in
    sent back.
    **Dec 12: the east pad is the Neon District now** (Ryan: "a city across the bay ... a little bit sci-fi, but also
    still realistic"; see the theme under "The city direction"). On the blocks in `bayx_east_blocks.json`, minus the
    globe block (job 69) and the canal (job 71), with the uses in `district_plan.THEMES["neon"]`: sculpted towers that
    curve and taper like sails (white panels and glass, 15-45 storeys, teal and pink light strips running up the edges
    and round each floor plate), one spiral landmark tower wrapped in a pink-lit ribbon, apartment towers with curved
    balconies on both banks of the canal, clubs at the foot of the towers (each a different look, glowing invented
    signs), a hotel with a rooftop pool club, a late-night spa, lounges. Leave a podium terrace on each tower at catwalk
    height (`district_plan.NEON_SLAB_Z` + 1500) for job 70 to land on, and log where. Real floor-to-floor heights
    (3.6-4 m, 3.1 m residential). Exteriors only, plus lit lobbies. Keep 3 m inside each block line."
SWARM.md, the Neon District theme, word for word:
    "The Neon District (Dec 12: moved across the bay to the east pad, jobs 42-44 and 69-71): Ryan: "a little bit
    sci-fi, but also still realistic ... neon lights everywhere ... the badass catwalk that runs over the city ... globe
    in the middle with multiple layers of like clubs where you hang out and hear different kinds of music ... the
    little river that runs through it ... apartments on the left ... and on the right." Picture:
    `references/city/neon-district.png`. Clubs (each a different look, glowing signs and light strips on the facades),
    a hotel with a rooftop pool club, a late-night spa, lounges. It should glow the most of any district after the
    Strip. Upscale, never seedy: no strip clubs, no red light. Reached across the bay by boat for now."
"The Neon District: where the night ends. Clubs, rooftop pool club, late spa, signs glowing. Not a red light district,
no strip clubs. The city across the bay, on the east pad (42-44, 69-71)."

Where (read at run time from job 42's bayx_east_blocks.json, never copied): the east pad, x 24000..40000,
y -10000..12000. Job 42 lays four blocks round Lumen Avenue (north-south) and the canal corridor (y -2000..2000, job
71's water and banks): SW and SE on the south bank, NW and NE on the north bank. NE is the globe block (job 69,
json "globe_block"), so this job builds on SW, SE and NW. Nothing is built in the canal corridor, on the streets,
sidewalks or promenades (job 44's), or on the globe block.

What each block gets (label prefix bxet_, folder Bay/East/Towers, new assets only in /Game/Bay/East/Towers):
- A podium 3 m inside the block line whose roof is the catwalk terrace, its paved top exactly at
  NEON_SLAB_Z + 1500 (z -2240): a 6.5 m ground floor of clubs, lounges, the spa and lit lobbies behind white piers
  and glass, then two levels of about 4 m (they take up whatever the measured lot top leaves) of lit glass between
  white slab bands, each band with a teal light strip. Every club has its own look and its own invented sign (a lit
  name on a dark panel framed in neon): black glass with pink neon fins (VELVET ORBIT), a white portal with receding
  teal frames (KALEIDOSCOPE HALL), graphite transoms with violet light lines (NOCTAVIA), glowing frosted cyan glass
  (CRYSTALLINE), mirror-steel louvres with pink backlight (MOONWAKE), a white arched portal with gold light
  (PARHELION), a teal light lattice on dark glass (GLOWTIDE), a violet light ring over the door (ECHO CHAMBER), a
  white marquee with rows of small lamps (THE LAMPWICK), glass glowing in bands from teal to violet (CHROMAWAVE).
  Lounges are graphite with warm light, banquettes and pendant glows; the spa (NOCTILUCA) is frosted glass glowing
  soft violet between pale grey porcelain fins; lobbies are double height, lit, with a reception desk and a light
  wall. The north face of NW holds the district garage, hidden (job 306): its decks, columns and barrier
  entry are kept, but the ground floor reads as two neon clubs flanking a discreet entry portal (the barrier
  lane still lies over job 42's kerb crossover, read from the json's "driveways"; with none listed, the
  barrier arm turns west, clear of the lamps), the upper levels read as the podium's normal lit club facade,
  and a rooftop lounge stands on the terrace above. Between the block line and the glass: pavers, and low grey fibre-cement planters with shrubs beside
  each lobby canopy. Only canopies (2 m at most), the marquee (1.6 m), signs and facade fins reach into that 3 m
  forecourt; nothing crosses the block line.
  The terrace: pale pavers with teal light lines (stopping short of the towers, planters and benches), grey
  fibre-cement planters with palms and shrubs, benches, a frameless glass balustrade round the edge, and one 6 m
  landing gap per tower (bollards, a glowing threshold) where job 70's catwalk lands, logged with its x, y, z and the
  side it faces. Each gap sits as near its tower as keeps an 8 m x 8 m landing zone behind it clear of every tower
  (grown 1 m), every other landing and every planter.
- Towers on the terrace:
  * Sail towers (the ORVANE hotel on SW, 38 floors of 3.6 m; the VERANTH office sail on NW, 28 floors of 3.8 m):
    a pointed lens plan that tapers, leans and twists as it rises, white curved shells over part of each flank, glass
    elsewhere, a white blade fin up both leading edges, each fin edge a continuous teal light line (each storey's
    piece is pitched and rolled to follow the edge, so taper, lean and twist never break it), a pink light strip
    round every floor plate and a white slab edge. The hotel stops in a flat roof: the rooftop pool club (lit pool
    with white coping, loungers, cabanas, a DJ booth under a canopy, palms, a glass parapet with a pink ring, its name
    in neon). The office sail's fins rise past the roof into a blade spire with a mast and an aviation light.
  * HELIX ONE, the spiral landmark on SE: a round glass tower (45 floors of 3.8 m, tapering) wrapped in two white
    ribbons that spiral round it, each edged top and bottom in pink neon, on steel struts; a glowing crown and a
    stepped spire.
  * Apartment towers on both canal banks (TIDELINE on SW, AZURE CREST on SE, KELPWATER TERRACES on NW; 26, 24 and 30
    floors of 3.1 m): a glass body with a curved balcony round every floor whose outline swells and recedes floor by
    floor, a white slab edge with a teal or pink light line, a frameless glass balustrade with a steel cap, warm
    downlights in the balcony soffits, lit flats behind; the top two floors step back as terraces; a roof terrace with
    a plant room and a crown ring.
  Windows: floor-to-ceiling glass panels no wider than 1.65 m between mullions; each panel is dark coated glass or a
  lit room (warm, cool or dim), floor by floor brighter or darker, picked by a seeded random per tower, so a re-run
  gives the same night. Any two towers on a block stay at least 5 m apart at every height (checked every 2 m).
Real proportions: 3.6-3.8 m floor to floor for the hotel, office and landmark, 3.1 m residential, about 4 m for the
podium levels and 6.5 m for the clubs, 1.07 m balustrades, 1.5-2.6 m balconies. Whites, greys, glass, brushed and
dark metal, neon teal, pink, violet, ice and gold; no browns, no red light, no real names or brands. The log ends
with the ground-floor frontage shares by use beside district_plan.THEMES["neon"], for the reviewer to weigh.

Rules kept:
- Additions only: destroys only its own bxet_* actors at the start and touches nothing else.
- Every podium and tower is checked with one city_clear.Clearance (own prefix bxet_) before it is built and claimed
  after. The pad stands in the bay, so the Clearance is made with allow_water=True, as job 42's is; every piece also
  stands on the traced lot top, so nothing lands on open water.
- Ground-following: each block's lot top is traced 3 x 3 under the podium; a block with no ground, ground at the water
  or a spread over 6 cm is skipped and logged. Everything stands on the measured top; only the terrace top is a fixed
  height (the catwalk's), and the podium's upper floors take up the difference.
- Needs job 42 in the level and bayx_east_blocks.json next to this script; stops with an error if it is missing.
  Job 71 (the canal) cuts only the corridor between the block rows, so this job never builds there.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after jobs 42 and 71:
    py "Scripts/bayx_east_towers.py"
Log: bayx_east_towers.txt next to this script.
Dev aid: BXET_PLAN_ONLY=1 python3 bayx_east_towers.py [blocks.json] lays everything out without Unreal and prints
the counts, the tower spacing and the landing spots (checks only; builds nothing).
"""
import json
import math
import os
import random
import sys
import traceback

try:
    import unreal
except ImportError:          # only for BXET_PLAN_ONLY outside the editor
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
PLAN_ONLY = unreal is None or os.environ.get("BXET_PLAN_ONLY") == "1"
if not PLAN_ONLY:
    import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "bxet_"
FOLDER = "Bay/East/Towers"
ASSETS = "/Game/Bay/East/Towers"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"          # ~9.5 m palm, pivot at the base (tower_exterior_props.py)
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"        # ~1 m strap-leaf shrub, pivot at the soil

# existing materials only (all on main); the rest are made in ASSETS (see make_materials)
EXISTING = {
    "white": "/Game/Materials/CEO/M_Break_White",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "lightmetal": "/Game/City/RealBuildings/M_RB_LightMetal",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
    "ceiling": "/Game/Materials/Exterior/M_Ext_WarmDownlight",
    "warm": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "deck": "/Game/Materials/Tower/M_Roof_Pavers",
    "membrane": "/Game/Materials/Tower/M_Roof_Membrane",
    "grille": "/Game/Materials/Tower/M_Roof_Grille",
    "aviation": "/Game/Materials/Tower/M_Roof_AviationRed",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "pavers": "/Game/City/Grid/MI_Grid_Pavers",
}
# made here: (rgb, roughness, metallic, emissive strength)
FLATS = {
    "glass_dark": ((0.020, 0.028, 0.036), 0.05, 0.85, 0.0),      # coated tower glass, reflective, unlit room behind
    "win_warm": ((1.00, 0.80, 0.58), 0.35, 0.0, 3.2),            # a lit flat or hotel room seen through the glass
    "win_cool": ((0.80, 0.90, 1.00), 0.35, 0.0, 2.6),            # a lit office floor
    "win_dim": ((0.30, 0.34, 0.42), 0.30, 0.0, 0.35),            # blinds down, a lamp on somewhere
    "neon_teal": ((0.00, 0.95, 0.85), 0.40, 0.0, 26.0),
    "neon_pink": ((1.00, 0.24, 0.66), 0.40, 0.0, 26.0),
    "neon_violet": ((0.56, 0.30, 1.00), 0.40, 0.0, 24.0),
    "neon_ice": ((0.78, 0.94, 1.00), 0.40, 0.0, 18.0),
    "neon_gold": ((1.00, 0.84, 0.55), 0.40, 0.0, 16.0),           # warm white-gold, never red
    "glow_teal": ((0.00, 0.75, 0.70), 0.50, 0.0, 2.2),            # a club's back wall, seen through its glass
    "glow_pink": ((0.95, 0.30, 0.66), 0.50, 0.0, 2.2),
    "glow_violet": ((0.50, 0.32, 0.95), 0.50, 0.0, 2.2),
    "glow_cyan": ((0.55, 0.92, 1.00), 0.30, 0.0, 3.0),           # frosted glass lit from inside (CRYSTALLINE)
    "glow_lilac": ((0.82, 0.70, 1.00), 0.30, 0.0, 2.4),          # the spa's frosted glass
    "pool": ((0.03, 0.40, 0.48), 0.04, 0.0, 0.8),                # lit pool water
    "graphite": ((0.090, 0.095, 0.105), 0.45, 0.30, 0.0),        # lounge and club cladding, dark grey metal panel
    "mirror": ((0.85, 0.87, 0.90), 0.06, 1.0, 0.0),              # mirror steel louvres
    "signpanel": ((0.025, 0.026, 0.030), 0.30, 0.20, 0.0),       # the dark panel behind a sign's letters
    # neutral greys and white in place of the shared limestone, planter stone and cream canvas, which read beige to
    # brown under the warm downlights (no browns)
    "porcelain": ((0.62, 0.63, 0.64), 0.55, 0.0, 0.0),           # honed pale grey porcelain: risers, spa surround
    "planter_grey": ((0.20, 0.21, 0.22), 0.80, 0.0, 0.0),        # dark grey fibre-cement planters
    "canvas": ((0.80, 0.81, 0.82), 0.85, 0.0, 0.0),              # white outdoor canvas: cushions, cabana roofs
}

SIGN_RGB = {"teal": (60, 255, 236), "pink": (255, 92, 190), "violet": (176, 120, 255), "ice": (214, 244, 255),
            "gold": (255, 222, 160)}

# ------------------------------------------------------------------ sizes (cm)
INSET = 300.0          # block line to the podium glass (job text: 3 m)
H1 = 650.0             # ground floor: clubs, lounges, spa, lobbies (double height)
ROOM_D = 650.0         # depth of the lit rooms behind the ground-floor glass
PIER = 60.0            # white pier between bays
FASCIA = 110.0         # sign fascia over the ground-floor glass
DECK_T = 35.0          # terrace deck: structure and pavers
SLAB = 32.0            # tower slab edge height
SLAB_D = 36.0          # tower slab edge depth (the band straddles the plate line)
RAIL_H = 107.0         # balustrade height
GROUND_SPREAD = 6.0    # max spread of the traced lot top over a podium
LAND_W = 600.0         # catwalk landing gap in the terrace balustrade
LAND_D = 800.0         # kept-clear depth of the landing zone behind the gap
ZT = DP.NEON_SLAB_Z + 1500.0     # the catwalk terrace top, job 70's landing height (-2240)
WATER_Z = DP.WATER_Z

# ------------------------------------------------------------------ what goes where
# Per block (job 42's names). Towers: kind, centre as fractions of the podium (0..1 across x, 0..1 across y), and
# shape. land = the podium side the catwalk landing faces. Faces: the ground-floor bays of each podium side, in order
# along it (west to east on N and S, south to north on E and W): (use, name, weight, style).
BLOCKS = {
    "SW": {
        "towers": [
            {"kind": "apart", "name": "TIDELINE RESIDENCES", "fx": 0.56, "fy": 0.78, "a": 1150.0, "b": 700.0,
             "bal": 200.0, "wave": 55.0, "floors": 26, "neon": "neon_teal", "rot": 0.0, "seed": 11, "land": "N"},
            {"kind": "sail", "name": "ORVANE", "fx": 0.47, "fy": 0.25, "L": 3900.0, "W": 1800.0, "floors": 38,
             "fh": 360.0, "taper_l": 0.28, "taper_w": 0.18, "lean": 700.0, "twist": 6.0, "rot": 4.0,
             "edge": "neon_teal", "plate": "neon_pink", "top": "pool", "lit": 0.56, "warm": 0.85, "seed": 12,
             "land": "E"},
        ],
        "faces": {
            "N": [("lounge", "VITRINE BAR", 1.0, "lounge"), ("lobby", "TIDELINE", 1.0, "res"),
                  ("club", "KALEIDOSCOPE HALL", 1.3, "rings")],
            "E": [("hotel", "ORVANE", 1.6, "hotel"), ("lounge", "BLUE HOUR", 1.0, "lounge"),
                  ("club", "GLOWTIDE", 1.2, "lattice")],
            "S": [("lounge", "MOTH & MOON", 1.0, "lounge"), ("hotel", "ORVANE BALLROOM", 2.0, "hotel_side")],
            "W": [("spa", "NOCTILUCA SPA", 2.2, "spa"), ("lounge", "TIDEWATCH", 1.0, "lounge")],
        },
    },
    "SE": {
        "towers": [
            {"kind": "spiral", "name": "HELIX ONE", "fx": 0.62, "fy": 0.36, "r": 1400.0, "taper": 0.20,
             "floors": 45, "fh": 380.0, "ribbon_off": 320.0, "turn_h": 4600.0, "seed": 21, "land": "W"},
            {"kind": "apart", "name": "AZURE CREST", "fx": 0.23, "fy": 0.80, "a": 900.0, "b": 640.0, "bal": 190.0,
             "wave": 50.0, "floors": 24, "neon": "neon_pink", "rot": 0.0, "seed": 22, "land": "N"},
        ],
        "faces": {
            "N": [("lobby", "AZURE CREST", 1.0, "res"), ("lounge", "LOWLIGHT BAR", 1.0, "lounge"),
                  ("club", "CRYSTALLINE", 1.3, "frosted")],
            "E": [("club", "MOONWAKE", 1.3, "louvres"), ("lounge", "SALT AND NEON", 1.0, "lounge")],
            "S": [("club", "NOCTAVIA", 1.3, "lines"), ("lounge", "THE ANTHRACITE", 1.0, "lounge")],
            "W": [("club", "VELVET ORBIT", 1.2, "fins"), ("lobby", "HELIX ONE", 1.5, "landmark"),
                  ("club", "PARHELION", 1.2, "arch")],
        },
    },
    "NW": {
        "towers": [
            {"kind": "apart", "name": "KELPWATER TERRACES", "fx": 0.33, "fy": 0.20, "a": 1100.0, "b": 720.0,
             "bal": 210.0, "wave": 60.0, "floors": 30, "neon": "neon_teal", "rot": 0.0, "seed": 31, "land": "S"},
            {"kind": "sail", "name": "VERANTH", "fx": 0.69, "fy": 0.64, "L": 4100.0, "W": 1700.0, "floors": 28,
             "fh": 380.0, "taper_l": 0.55, "taper_w": 0.40, "lean": 450.0, "twist": -8.0, "rot": 76.0,
             "edge": "neon_teal", "plate": "neon_pink", "top": "spire", "lit": 0.40, "warm": 0.25, "seed": 32,
             "land": "E"},
        ],
        "faces": {
            "S": [("club", "ECHO CHAMBER", 1.2, "halo"), ("lobby", "KELPWATER", 1.0, "res"),
                  ("lounge", "VELOUR ROOM", 1.0, "lounge")],
            "E": [("lounge", "WISTERIA ROOM", 1.0, "lounge"), ("lobby", "VERANTH", 1.3, "office"),
                  ("club", "THE LAMPWICK", 1.2, "marquee")],
            "N": [("lounge", "HARBOUR GLOW", 1.0, "lounge"), ("parking", "PARKING", 3.0, "garage"),
                  ("lounge", "LATE LIGHT", 1.0, "lounge")],
            "W": [("club", "CHROMAWAVE", 1.2, "spectrum"), ("lounge", "DUSK LOUNGE", 1.0, "lounge")],
        },
        "garage_face": "N",
    },
}
# each club's look: (fascia, lit back wall, neon, sign colour)
CLUB_LOOKS = {
    "fins": ("signpanel", "glow_pink", "neon_pink", "pink"),          # black glass, pink neon fins (VELVET ORBIT)
    "rings": ("white", "glow_teal", "neon_teal", "teal"),             # white portal, teal frames (KALEIDOSCOPE HALL)
    "lines": ("graphite", "glow_violet", "neon_violet", "violet"),    # graphite transoms with violet lines (NOCTAVIA)
    "frosted": ("white", "glow_cyan", "neon_ice", "ice"),             # glowing frosted cyan glass (CRYSTALLINE)
    "louvres": ("graphite", "glow_pink", "neon_pink", "pink"),        # mirror louvres, pink backlight (MOONWAKE)
    "arch": ("white", "glow_teal", "neon_gold", "gold"),              # white arched portal, gold light (PARHELION)
    "lattice": ("signpanel", "glow_teal", "neon_teal", "teal"),       # teal diamond lattice on dark glass (GLOWTIDE)
    "halo": ("white", "glow_violet", "neon_violet", "violet"),        # a violet ring over the door (ECHO CHAMBER)
    "marquee": ("white", "glow_teal", "neon_ice", "ice"),             # white marquee with ice lamps (THE LAMPWICK)
    "spectrum": ("graphite", "glow_violet", "neon_teal", "teal"),     # glass glowing teal to violet (CHROMAWAVE)
}
USE_OF = {"club": "club", "lounge": "lounge_row", "spa": "late_spa", "hotel": "hotel", "lobby": "lobby",
          "parking": "parking"}
MIN_GAP = 500.0       # closest any two towers on a block may come, at any height (cm)

L = []
STATS = {}
MADE = {"texts": 0}
LANDINGS = []
DRIVEWAYS = []        # job 42's kerb crossovers, from bayx_east_blocks.json ("driveways")


def log(msg):
    L.append(str(msg))
    print("BXET", msg)


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ small helpers
def grow(r, d):
    """Rectangle (x0, x1, y0, y1) grown by d on every side (shrunk when d < 0)."""
    return (r[0] - d, r[1] + d, r[2] - d, r[3] + d)


def _unit(v):
    ln = math.sqrt(sum(c * c for c in v))
    return tuple(c / ln for c in v) if ln > 1e-9 else None


def up_axis(ax, out=None):
    """A unit vector square to the segment direction ax: `out` (or world up) with its part along ax taken away;
    falls back to world up, then to a horizontal square to ax, when that leaves nothing."""
    a = _unit(ax)
    for want in ((out[0], out[1], 0.0) if out is not None else None, (0.0, 0.0, 1.0), (-a[1], a[0], 0.0)):
        if want is None:
            continue
        d = want[0] * a[0] + want[1] * a[1] + want[2] * a[2]
        u = _unit((want[0] - d * a[0], want[1] - d * a[1], want[2] - d * a[2]))
        if u is not None:
            return u
    return (0.0, 0.0, 1.0)


def basis_rotator(ax, up):
    """(roll, pitch, yaw) in degrees of the rotation that takes the box's X axis to ax and its Z axis to up (up
    square to ax). Unreal's rotation matrix: X = (cP cY, cP sY, sP); at roll 0, Z0 = (-sP cY, -sP sY, cP) and
    Y0 = (-sY, cY, 0); a roll R gives Z = cR Z0 + sR Y0."""
    a = _unit(ax)
    yaw = math.atan2(a[1], a[0])
    pitch = math.atan2(a[2], math.hypot(a[0], a[1]))
    sp, cp, sy, cy = math.sin(pitch), math.cos(pitch), math.sin(yaw), math.cos(yaw)
    z0 = (-sp * cy, -sp * sy, cp)
    y0 = (-sy, cy, 0.0)
    roll = math.atan2(sum(u * v for u, v in zip(up, y0)), sum(u * v for u, v in zip(up, z0)))
    return math.degrees(roll), math.degrees(pitch), math.degrees(yaw)


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material. mat None keeps the mesh's own materials."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    # the root must match the static ISM, or PIE aborts the attach
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    mel = unreal.MaterialEditingLibrary
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def mat_name(mat):
    """A material's short name for queue keys and labels: the asset name without its M_/MI_ and Bxet_ prefixes (in plan
    mode the material is already its key in M)."""
    if mat is None:
        return "own"
    if isinstance(mat, str):
        return mat
    n = mat.get_name()
    for pre in ("MI_", "M_", "Bxet_"):
        if n.startswith(pre):
            n = n[len(pre):]
    return n


class Batch:
    """Instances queued by (part key, mesh, material); each triple becomes one ISM actor, labelled bxet_<key>, or
    bxet_<key>_<material> when one part key carries more than one material on the same mesh. In plan mode it also
    records the boxes (for the layout checks) and keeps the queue, so the harness can read which material each
    piece got."""

    def __init__(self):
        self.q = {}
        self.boxes = []          # plan mode: (key, x0, x1, y0, y1, z0, z1) of every piece, rotation ignored
        self.done = {}           # plan mode: (key, material) -> instances, kept after flush for the checks

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh, mat_name(mat)), (mat, [], shadow))[1].append(t)

    def _put(self, key, mesh, mat, x, y, z, yaw, sx, sy, sz, shadow, bounds=None):
        if PLAN_ONLY:
            r = 50.0 * math.hypot(sx, sy)            # any yaw stays inside this square
            self.boxes.append((key,) + (bounds or (x - r, x + r, y - r, y + r, z - 50.0 * sz, z + 50.0 * sz)))
            self.add(key, mesh, mat, None, shadow)
            return
        self.add(key, mesh, mat, xform(x, y, z, yaw, sx, sy, sz), shadow)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self._put(key, CUBE, mat, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                  (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0, shadow, (x0, x1, y0, y1, z0, z1))

    def rbox(self, key, mat, r, z0, z1, shadow=True):
        self.box(key, mat, r[0], r[1], r[2], r[3], z0, z1, shadow)

    def ybox(self, key, mat, cx, cy, z0, z1, length, thick, yaw, shadow=True):
        """A box `length` long along yaw and `thick` across, centred on (cx, cy)."""
        if length < 0.05 or thick < 0.05 or z1 - z0 < 0.05:
            return
        self._put(key, CUBE, mat, cx, cy, (z0 + z1) / 2, yaw, length / 100.0, thick / 100.0, (z1 - z0) / 100.0,
                  shadow)

    def seg(self, key, mat, ax, ay, bx, by, z0, z1, thick, ext=0.0, shadow=True):
        """A box along the segment a-b (extended by ext at each end), `thick` across."""
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy)
        if ln < 0.05:
            return
        self.ybox(key, mat, (ax + bx) / 2, (ay + by) / 2, z0, z1, ln + 2 * ext, thick,
                  math.degrees(math.atan2(dy, dx)), shadow)

    def strut(self, key, mat, p0, p1, thick, width, out=None, ext=0.0, shadow=True):
        """A box along the 3D segment p0-p1, `width` along its own up axis and `thick` across. The up axis is
        world up made square to the segment, or, with `out` (a horizontal direction), `out` made square to it, and
        then the width is laid off from the segment toward `out` instead of centred on it: a fin standing out from
        a leading edge, whatever way the edge leans or twists."""
        ax = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        ln = math.sqrt(ax[0] ** 2 + ax[1] ** 2 + ax[2] ** 2)
        if ln < 0.05 or thick < 0.05 or width < 0.05:
            return
        up = up_axis(ax, out)
        roll, pitch, yaw = basis_rotator(ax, up)
        cx, cy, cz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2
        if out is not None:
            cx, cy, cz = cx + up[0] * width / 2, cy + up[1] * width / 2, cz + up[2] * width / 2
        if PLAN_ONLY:
            a = _unit(ax)
            yv = (up[1] * a[2] - up[2] * a[1], up[2] * a[0] - up[0] * a[2], up[0] * a[1] - up[1] * a[0])
            h = [abs(a[i]) * (ln / 2 + ext) + abs(yv[i]) * thick / 2 + abs(up[i]) * width / 2 for i in range(3)]
            self._put(key, CUBE, mat, cx, cy, cz, yaw, (ln + 2 * ext) / 100.0, thick / 100.0, width / 100.0, shadow,
                      (cx - h[0], cx + h[0], cy - h[1], cy + h[1], cz - h[2], cz + h[2]))
            return
        t = unreal.Transform(unreal.Vector(cx, cy, cz), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                             unreal.Vector((ln + 2 * ext) / 100.0, thick / 100.0, width / 100.0))
        self.add(key, CUBE, mat, t, shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self._put(key, CYL, mat, x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0, shadow,
                  (x - r, x + r, y - r, y + r, z0, z1))

    def sphere(self, key, mat, x, y, z, r, shadow=True):
        self._put(key, SPHERE, mat, x, y, z, 0.0, r / 50.0, r / 50.0, r / 50.0, shadow)

    def mesh(self, key, mesh, x, y, z, yaw, s, shadow=True):
        self._put(key, mesh, None, x, y, z, yaw, s, s, s, shadow)

    def flush(self):
        n = sum(len(v[1]) for v in self.q.values())
        mats_of = {}
        for key, mesh, mn in self.q:
            mats_of.setdefault((key, mesh), []).append(mn)
        for (key, mesh, mn), (mat, ts, shadow) in self.q.items():
            label = key if len(mats_of[(key, mesh)]) == 1 else "%s_%s" % (key, mn.lower())
            if PLAN_ONLY:
                self.done[(label, mn)] = self.done.get((label, mn), 0) + len(ts)
            else:
                ism_actor(label, mesh, mat, ts, shadow)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


def text(label, words, x, y, z, yaw, size, color):
    """A lit invented name; yaw is the outward normal of the face it is on."""
    MADE["texts"] += 1
    if PLAN_ONLY:
        return None
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    c = a.text_render
    rgb = SIGN_RGB[color]
    for prop, val in (("text", words), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            if prop == "text":
                c.set_text(words)
            else:
                log("text %s: %s not set (%s)" % (label, prop, e))
    if TEXT_MAT[0] is not None:
        c.set_editor_property("text_material", TEXT_MAT[0])
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    return a


# ------------------------------------------------------------------ materials
TEXT_MAT = [None]


def make_text_material(name="M_Bxet_SignText", mult=14.0):
    """The engine's default text material, duplicated once with an emissive term (vertex colour x mult), so the sign
    letters glow in their own colour (street_storefronts.text_material's recipe)."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        mel = unreal.MaterialEditingLibrary
        src = unreal.load_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque")
        m = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name, ASSETS, src)
        vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 500)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 600)
        k.set_editor_property("r", float(mult))
        mel.connect_material_expressions(vc, "", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(m)
    return m


def _asset(name, cls, factory):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, cls, factory)
    if m is None:
        raise RuntimeError("could not create %s" % path)
    return m


def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    mel = unreal.MaterialEditingLibrary
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 400),
                         (metal, unreal.MaterialProperty.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_glass(name, rgb, lo, hi, rough=0.03, spec=0.9):
    """Two-sided translucent glass, Fresnel-weighted opacity (lo face-on, hi at grazing angles): the house recipe
    (bayx_north_towers.make_glass)."""
    mel = unreal.MaterialEditingLibrary
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log("%s: property %s not set (%s)" % (name, prop, e))
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", unreal.MaterialProperty.MP_OPACITY)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 200),
                         (0.0, unreal.MaterialProperty.MP_METALLIC, 300),
                         (spec, unreal.MaterialProperty.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_materials():
    if PLAN_ONLY:
        return {k: k for k in list(EXISTING) + list(FLATS) + ["railglass", "shopglass"]}
    m, missing = {}, []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        m[key] = a
    for path in (PALM, SHRUB):
        if unreal.load_asset(path) is None:
            missing.append(path)
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    for key, (rgb, rough, metal, glow) in FLATS.items():
        m[key] = make_flat("M_Bxet_" + "".join(w.capitalize() for w in key.split("_")), rgb, rough, metal, glow)
    try:
        TEXT_MAT[0] = make_text_material()
    except Exception as e:  # noqa: BLE001
        log("emissive sign-text material failed (%s); the signs use the default text material" % e)
    m["railglass"] = make_glass("M_Bxet_RailGlass", (0.52, 0.64, 0.64), 0.12, 0.78)     # low-iron balustrade glass
    m["shopglass"] = make_glass("M_Bxet_ShopGlass", (0.18, 0.22, 0.24), 0.07, 0.80)     # clear club and lobby glass
    log("materials: %d existing loaded; made %d flat/emissive and 2 glass materials in %s"
        % (len(EXISTING), len(FLATS), ASSETS))
    return m


# ------------------------------------------------------------------ plan geometry
def rot_pts(pts, cx, cy, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(cx + c * x - s * y, cy + s * x + c * y) for x, y in pts]


def lens(cx, cy, length, width, deg, n=36, p=1.45):
    """A pointed lens (a sail in plan), anticlockwise, n points (even): tips at +-length/2 on its axis. p > 1 sharpens
    the tips; the points crowd toward the tips, where the outline turns fastest."""
    pts = []
    for k in range(n):
        t = 2.0 * math.pi * k / n
        s = math.sin(t)
        pts.append((length / 2.0 * math.cos(t), math.copysign(width / 2.0 * abs(s) ** p, s)))
    return rot_pts(pts, cx, cy, deg)


def ellipse(cx, cy, a, b, deg=0.0, n=40, wave=0.0, phase=0.0, lobes=3):
    """An ellipse (half axes a, b), anticlockwise; wave swells and recedes the outline by +-wave in `lobes` lobes."""
    pts = []
    for k in range(n):
        t = 2.0 * math.pi * k / n
        w = 1.0 + (wave / max(a, b)) * math.sin(lobes * t + phase) if wave else 1.0
        pts.append((a * w * math.cos(t), b * w * math.sin(t)))
    return rot_pts(pts, cx, cy, deg)


def offset_poly(pts, d, miter=2.5):
    """The closed anticlockwise polygon moved outward by d (inward when d < 0), mitred, the mitre capped at miter*|d|
    so the lens tips stay finite."""
    n = len(pts)
    out = []
    for i in range(n):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        cx, cy = pts[(i + 1) % n]
        n1 = (by - ay, -(bx - ax))
        n2 = (cy - by, -(cx - bx))
        l1, l2 = math.hypot(*n1) or 1.0, math.hypot(*n2) or 1.0
        n1 = (n1[0] / l1, n1[1] / l1)
        n2 = (n2[0] / l2, n2[1] / l2)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, my)
        if ml < 1e-6:
            mx, my, ml = n1[0], n1[1], 1.0
        mx, my = mx / ml, my / ml
        cosh = max(1e-3, mx * n1[0] + my * n1[1])
        k = min(abs(d) / cosh, miter * abs(d))
        out.append((bx + math.copysign(k, d) * mx, by + math.copysign(k, d) * my))
    return out


def poly_bounds(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def centroid(pts):
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def poly_y_range(pts, x):
    """Where the vertical line at x crosses the convex polygon: (y0, y1) or None."""
    ys = []
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        if (ax - x) * (bx - x) <= 0.0 and ax != bx:
            ys.append(ay + (by - ay) * (x - ax) / (bx - ax))
    if len(ys) < 2:
        return None
    return min(ys), max(ys)


def fill_poly(B, key, mat, pts, z0, z1, strip=150.0, tol=8.0, shadow=True):
    """Fill a convex polygon with strips along x, each cut to the narrower of its two edges, so no strip pokes out
    of the outline. A strip is at most `strip` wide and narrow enough that its two edges' y ranges differ by no more
    than `tol` (down to 1 cm), so near the ends of an ellipse or the tips of a lens, where the outline turns across
    x, the strips get narrow and the fill still reaches within `tol` of the outline all round (a band laid on the
    outline covers that edge); wide strips cut to the narrow edge would leave a large hole at each end. Every strip
    has the same top and bottom: the strips butt side to side in one material, so nothing flickers at a joint, and
    whatever stands on the fill sits on all of it."""
    x0, x1, _, _ = poly_bounds(pts)
    eps = 0.05
    xa = x0
    while xa < x1 - 0.5:
        ra = poly_y_range(pts, xa + eps)
        xb = min(x1, xa + strip)
        while True:
            rb = poly_y_range(pts, xb - eps)
            if xb - xa <= 1.0 or (ra is not None and rb is not None and abs(ra[0] - rb[0]) <= tol
                                  and abs(ra[1] - rb[1]) <= tol):
                break
            xb = xa + max(1.0, (xb - xa) / 2.0)
        if ra is not None and rb is not None:
            ya, yb = max(ra[0], rb[0]), min(ra[1], rb[1])
            if yb - ya > 1.0:
                B.box(key, mat, xa, xb, ya, yb, z0, z1, shadow)
        xa = xb


def band(B, key, mat, pts, z0, z1, thick, ext=2.0, shadow=True):
    """A thin band along a closed polygon (slab edge, glass, light strip, rail). Every chord has the same top and
    bottom: the wedges where two chords overlap are one material, so they cannot flicker, and a rail meets its cap
    and a slab edge meets the deck along the whole band, with no slot on every second chord."""
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        B.seg(key, mat, ax, ay, bx, by, z0, z1, thick, ext, shadow)


def ring(B, key, mat, pts, z0, z1, thick, shadow=True):
    """A deep band along a closed polygon (a floor slab ring): like band, but each chord runs on past its ends by
    half its depth times the tangent of half the turn there, so at a sharp corner the outer wedge between two
    chords is closed out to the full depth and no chord pokes past the ring's outer edge."""
    n = len(pts)

    def turn(i):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        a1, a2 = math.atan2(by - ay, bx - ax), math.atan2(cy - by, cx - bx)
        return abs((a2 - a1 + math.pi) % (2.0 * math.pi) - math.pi)

    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        phi = min(max(turn(i), turn((i + 1) % n)), math.radians(120.0))
        B.seg(key, mat, ax, ay, bx, by, z0, z1, thick, 2.0 + thick / 2.0 * math.tan(phi / 2.0), shadow)


def min_gap(pa, pb):
    """Smallest distance between two polygons' vertices and edges (good enough for the spacing check)."""
    def pd(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ll = dx * dx + dy * dy
        t = 0.0 if ll == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ll))
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
    best = 1e18
    for poly, other in ((pa, pb), (pb, pa)):
        for p in poly:
            for i in range(len(other)):
                best = min(best, pd(p, other[i], other[(i + 1) % len(other)]))
    return best


def outline_at(outer, z):
    """The outline of the floor that z stands in (outer: [(z, outline)] from the bottom up)."""
    best = outer[0][1]
    for zf, o in outer:
        if zf > z:
            break
        best = o
    return best


def tower_gap(oa, ob):
    """The closest two towers come, compared at the same height every 2 m up to the lower one's roof."""
    z, z_end = oa[0][0], min(oa[-1][0], ob[-1][0])
    best = 1e18
    while z <= z_end:
        best = min(best, min_gap(outline_at(oa, z), outline_at(ob, z)))
        z += 200.0
    return best


# ------------------------------------------------------------------ tower outlines, per floor
def sail_floors(cx, cy, cfg, z0):
    """(zf, plate, glass, tips, axis_deg, t) for each floor of a sail tower, plus the outline of the roof."""
    out = []
    n = cfg["floors"]
    for i in range(n + 1):                      # floor n is the roof plate
        t = i / float(n)
        ln = cfg["L"] * (1.0 - cfg["taper_l"] * t ** 1.15)
        wd = cfg["W"] * (1.0 - cfg["taper_w"] * t ** 1.3)
        deg = cfg["rot"] + cfg["twist"] * t
        lean = cfg["lean"] * t * t
        ax_x, ax_y = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        ccx, ccy = cx + ax_x * lean, cy + ax_y * lean
        plate = lens(ccx, ccy, ln, wd, deg)
        glass = lens(ccx, ccy, ln - 2 * 70.0, wd - 2 * 45.0, deg)
        tips = ((ccx + ax_x * ln / 2, ccy + ax_y * ln / 2), (ccx - ax_x * ln / 2, ccy - ax_y * ln / 2))
        out.append((z0 + i * cfg["fh"], plate, glass, tips, deg, t))
    return out


def apart_floors(cx, cy, cfg, z0):
    """(zf, balcony outline, glass body) per floor, the top two floors stepped back as terraces."""
    out = []
    n = cfg["floors"]
    for i in range(n + 1):
        step = 0.0 if i < n - 2 else (220.0 if i == n - 2 else 440.0)
        if i == n:
            step = 440.0
        a, b = cfg["a"] - step, cfg["b"] - step * 0.6
        bal = cfg["bal"]
        glass = ellipse(cx, cy, a, b, cfg["rot"], 40)
        outl = ellipse(cx, cy, a + bal, b + bal, cfg["rot"], 40, cfg["wave"], 0.42 * i, 3)
        out.append((z0 + i * 310.0, outl, glass))
    return out


def spiral_floors(cx, cy, cfg, z0):
    out = []
    n = cfg["floors"]
    for i in range(n + 1):
        t = i / float(n)
        r = cfg["r"] * (1.0 - cfg["taper"] * t)
        out.append((z0 + i * cfg["fh"], ellipse(cx, cy, r + 30.0, r + 30.0, 0.0, 40),
                    ellipse(cx, cy, r, r, 0.0, 40), r))
    return out


def tower_outer(kind, cx, cy, cfg, z0):
    """Per floor (z, outermost outline) for the spacing and clearance checks."""
    if kind == "sail":
        res = []
        for zf, plate, _g, tips, deg, _t in sail_floors(cx, cy, cfg, z0):
            res.append((zf, offset_poly(plate, 230.0)))      # fins stand 2.2 m past the tips
        return res
    if kind == "apart":
        return [(zf, offset_poly(o, 25.0)) for zf, o, _g in apart_floors(cx, cy, cfg, z0)]
    res = []
    for zf, _p, _g, r in spiral_floors(cx, cy, cfg, z0):
        ro = r + cfg["ribbon_off"] + 60.0
        res.append((zf, ellipse(cx, cy, ro, ro, 0.0, 40)))
    return res


def tower_top(kind, cfg, z0):
    if kind == "sail":
        return z0 + cfg["floors"] * cfg["fh"] + (2600.0 if cfg["top"] == "spire" else 900.0)
    if kind == "apart":
        return z0 + cfg["floors"] * 310.0 + 800.0
    return z0 + cfg["floors"] * cfg["fh"] + 3400.0


# ------------------------------------------------------------------ facades shared by the towers
PANEL_W = 165.0       # widest curtain-wall panel between mullions (cm)


def floor_lit(rng, lit):
    """This floor's share of lit rooms: whole floors run brighter or darker than the tower's average, as at night."""
    return max(0.05, min(0.95, lit + rng.gauss(0.0, 0.18)))


def panel_chord(B, M, a, b, z0, z1, rng, lit, warm, k, ext=1.0):
    """One chord of a curtain wall from a to b, split into panels no wider than PANEL_W, each dark coated glass, a
    lit room (warm or cool) or a dim one, with a mullion at every joint. Panels in one chord butt end to end (no
    overlap, so no two materials share a face). Every panel runs the full z0..z1, so the glass meets the floor above
    and below with no slit; the 1 cm where two chords' end panels overlap at a corner lies inside that corner's
    mullion, and their level faces there are buried between the floors (k is kept for the callers)."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(math.ceil(ln / PANEL_W)))
    for j in range(n):
        f0, f1 = j / float(n), (j + 1) / float(n)
        pa = (a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0)
        pb = (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)
        r = rng.random()
        if r < lit:
            key = "win_warm" if rng.random() < warm else "win_cool"
        elif r < lit + 0.10:
            key = "win_dim"
        else:
            key = "glass_dark"
        e0 = ext if j == 0 else 0.0
        e1 = ext if j == n - 1 else 0.0
        ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        B.seg("twr_" + key, M[key], pa[0] - ux * e0, pa[1] - uy * e0, pb[0] + ux * e1, pb[1] + uy * e1,
              z0, z1, 6.0, 0.0, shadow=False)
        B.box("twr_mullion", M["lightmetal"], pa[0] - 5.0, pa[0] + 5.0, pa[1] - 5.0, pa[1] + 5.0, z0, z1,
              shadow=False)


def window_panels(B, M, glass, z0, z1, rng, lit, warm):
    """Floor-to-ceiling glass all round one floor's glass outline (see panel_chord)."""
    fl = floor_lit(rng, lit)
    n = len(glass)
    for i in range(n):
        panel_chord(B, M, glass[i], glass[(i + 1) % n], z0, z1, rng, fl, warm, i)


def roof_parapet(B, M, pts, z, neon):
    """A glass parapet with a steel cap round a roof outline, and a light ring on the roof edge under it."""
    inner = offset_poly(pts, -25.0)
    band(B, "twr_parapet", M["railglass"], inner, z, z + RAIL_H, 2.0, shadow=False)
    band(B, "twr_parapet_cap", M["steel"], inner, z + RAIL_H, z + RAIL_H + 5.0, 6.0)
    band(B, "twr_" + neon, M[neon], offset_poly(pts, 19.0), z - 22.0, z - 12.0, 5.0, shadow=False)


# ------------------------------------------------------------------ sail tower
def fin_up(B, M, a, b, u, width, edge, ext=2.0):
    """One storey of a white blade fin from the edge point a up to b, standing `width` out toward u, and the light
    line along its outer edge."""
    B.strut("twr_fin", M["white"], a, b, 50.0, width, out=u, ext=ext)
    up = up_axis((b[0] - a[0], b[1] - a[1], b[2] - a[2]), u)
    w = width + 2.0
    B.strut("twr_" + edge, M[edge], (a[0] + up[0] * w, a[1] + up[1] * w, a[2] + up[2] * w),
            (b[0] + up[0] * w, b[1] + up[1] * w, b[2] + up[2] * w), 14.0, 14.0, ext=1.0, shadow=False)


def build_sail(B, M, cx, cy, cfg, z0):
    rng = random.Random(cfg["seed"])
    fl = sail_floors(cx, cy, cfg, z0)
    edge, plate_neon = cfg["edge"], cfg["plate"]
    n = cfg["floors"]
    m = len(fl[0][2])
    # chords clad in white shells, one run on each flank, clear of the tips (chords 0 and m/2 meet the tips)
    shells = ((int(m * 0.11), int(m * 0.33)), (int(m * 0.61), int(m * 0.78)))
    in_shell = set(k for s0, s1 in shells for k in range(s0, s1))
    for i in range(n):
        zf, plate, glass, tips, _deg, _t = fl[i]
        zn, plate_n, tips_n = fl[i + 1][0], fl[i + 1][1], fl[i + 1][3]
        # slab edge (white) straddling the plate line, and the light strip round the plate on its face
        band(B, "twr_slab", M["white"], plate, zf, zf + SLAB, SLAB_D)
        # the floor slab between the slab edge and the glass (the glass stands 45-66 cm in from the plate line), so
        # the edge is carried by a slab and no slot opens between it and the glass: a ring on this floor's glass line
        # from 60 cm inside it to 50 cm outside (into the slab edge), so it also takes the top of the floor below's
        # glass, which the taper and lean set up to 40 cm either side of this one's
        ring(B, "twr_floorslab", M["white"], offset_poly(glass, -5.0), zf, zf + SLAB, 110.0)
        band(B, "twr_" + plate_neon, M[plate_neon], offset_poly(plate, SLAB_D / 2 + 1.5), zf + 11.0, zf + 19.0, 4.0,
             shadow=False)
        lit = floor_lit(rng, cfg["lit"])
        # the glass and its mullions run from mid-slab to mid-slab (zf + 16 to zn + 16), so both ends are buried in
        # a floor slab (the top floor's in the roof) and no level face of glass meets a slab face; the top floor's
        # shells also run on into the roof
        zg0, zg1 = zf + SLAB / 2, zn + SLAB / 2
        zt = zn + SLAB / 2 if i == n - 1 else zn
        for k in range(m):
            a, b = glass[k], glass[(k + 1) % m]
            if k in in_shell:
                # the shell panel stands proud of the glass line, white, floor to floor (behind the slab edge too)
                (oax, oay), (obx, oby) = plate[k], plate[(k + 1) % m]
                B.seg("twr_shell", M["white"], (a[0] + oax) / 2, (a[1] + oay) / 2, (b[0] + obx) / 2, (b[1] + oby) / 2,
                      zf, zt, 42.0, 4.0)
                continue
            panel_chord(B, M, a, b, zg0, zg1, rng, lit, cfg["warm"], k)
        # the two blade fins up the leading edges, each storey pitched from this floor's tip to the next one's, so
        # fin and light line read as one continuous curve whatever the taper, lean and twist
        pc = centroid(plate)
        for j in (0, 1):
            u = _unit((tips[j][0] - pc[0], tips[j][1] - pc[1], 0.0))
            fin_up(B, M, (tips[j][0], tips[j][1], zf), (tips_n[j][0], tips_n[j][1], zn), u, 220.0, edge)
        # a light line up each seam where a shell meets the glass
        for k in (shells[0][0], shells[0][1], shells[1][0], shells[1][1]):
            pa, pb = plate[k % m], plate_n[k % m]
            B.strut("twr_" + edge, M[edge], (pa[0], pa[1], zf), (pb[0], pb[1], zn), 10.0, 10.0, ext=1.0, shadow=False)
    zr, roof = fl[n][0], fl[n][1]
    band(B, "twr_slab", M["white"], roof, zr, zr + SLAB + 20.0, SLAB_D)
    fill_poly(B, "twr_roof", M["membrane"], offset_poly(roof, -10.0), zr + 2.0, zr + SLAB + 12.0)
    if cfg["top"] == "pool":
        top = build_pool_club(B, M, roof, zr + SLAB + 20.0, cfg)
    else:
        top = build_spire(B, M, fl, zr + SLAB + 20.0, cfg)
    stat("sail_towers")
    return top


def build_pool_club(B, M, roof, z, cfg):
    """The hotel's rooftop pool club: decking, a lit pool with white coping, loungers, cabanas, a DJ booth under a
    canopy, palms in planters, a glass parapet with a pink ring, and its name in neon on a blade at the west end."""
    cx, cy = centroid(roof)
    deg = cfg["rot"] + cfg["twist"]
    fill_poly(B, "pool_deck", M["deck"], offset_poly(roof, -30.0), z, z + 4.0)
    roof_parapet(B, M, roof, z + 4.0, "neon_pink")
    zd = z + 4.0                                       # deck top
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    # the roof lens in its own axes: half length along the axis, half width across it
    half_l = max(c * (p[0] - cx) + s * (p[1] - cy) for p in roof)
    half_w = max(-s * (p[0] - cx) + c * (p[1] - cy) for p in roof)
    length = half_l * 0.84                             # pool, along the axis
    width = half_w * 0.62                              # pool, across it

    def lp(lx, ly):
        return cx + c * lx - s * ly, cy + s * lx + c * ly

    def room_at(lx):
        """Half width of the deck inside the parapet at lx along the axis."""
        k = max(0.0, 1.0 - (abs(lx) / half_l) ** 2)
        return half_w * k ** (1.45 / 2.0) - 45.0
    # pool: a coping ring, the water 8 cm under it, a teal light strip along each long side at the water line
    for (lx, ly, ll, tt) in ((0.0, width / 2 + 25.0, length + 100.0, 50.0),
                             (0.0, -width / 2 - 25.0, length + 100.0, 50.0),
                             (length / 2 + 25.0, 0.0, 50.0, width), (-length / 2 - 25.0, 0.0, 50.0, width)):
        px, py = lp(lx, ly)
        B.ybox("pool_coping", M["white"], px, py, zd, zd + 46.0, ll, tt, deg)
    px, py = lp(0.0, 0.0)
    B.ybox("pool_water", M["pool"], px, py, zd, zd + 38.0, length, width, deg, shadow=False)
    # (on the coping's inner face just above the water line, where it shows: under the water, which is opaque,
    # it would be hidden)
    for sgn in (-1.0, 1.0):
        qx, qy = lp(0.0, sgn * (width / 2 - 0.75))
        B.ybox("pool_neon_teal", M["neon_teal"], qx, qy, zd + 38.0, zd + 41.0, length - 20.0, 1.5, deg, shadow=False)
    # loungers in a row along the north-side coping, white canvas cushions on white frames
    nl = max(2, int(length / 160.0))
    ly_l = width / 2 + 160.0
    for k in range(nl):
        lx = -length / 2 + (k + 0.5) * length / nl
        if room_at(lx) < ly_l + 100.0:
            continue
        qx, qy = lp(lx, ly_l)
        B.ybox("pool_lounger", M["white"], qx, qy, zd, zd + 30.0, 70.0, 190.0, deg)
        B.ybox("pool_cushion", M["canvas"], qx, qy, zd + 30.0, zd + 38.0, 64.0, 184.0, deg)
    # the DJ booth under a white canopy along the south-side coping
    ly_dj = -(width / 2 + 150.0)
    qx, qy = lp(0.0, ly_dj)
    B.ybox("pool_dj_booth", M["graphite"], qx, qy, zd, zd + 110.0, 260.0, 90.0, deg)
    B.ybox("pool_dj_neon", M["neon_pink"], qx, qy, zd + 104.0, zd + 110.6, 262.0, 92.0, deg, shadow=False)
    for dx in (-240.0, 240.0):
        vx, vy = lp(dx, ly_dj)
        B.cyl("pool_canopy_post", M["steel"], vx, vy, zd, zd + 330.0, 6.0)
    B.ybox("pool_canopy", M["white"], qx, qy, zd + 330.0, zd + 342.0, 560.0, 200.0, deg)
    B.ybox("pool_canopy_neon", M["neon_teal"], qx, qy, zd + 326.6, zd + 330.0, 540.0, 180.0, deg, shadow=False)
    # cabanas at both ends of the pool: white posts, a canvas roof with a lit soffit, a daybed
    for sgn in (-1.0, 1.0):
        lx = sgn * (length / 2 + 200.0)
        for ly in (-150.0, 150.0):
            if room_at(abs(lx) + 120.0) < abs(ly) + 120.0:
                continue
            qx, qy = lp(lx, ly)
            for dx in (-110.0, 110.0):
                for dy in (-110.0, 110.0):
                    vx, vy = lp(lx + dx, ly + dy)
                    B.cyl("pool_cabana_post", M["white"], vx, vy, zd, zd + 250.0, 5.0)
            B.ybox("pool_cabana_roof", M["canvas"], qx, qy, zd + 250.0, zd + 262.0, 240.0, 240.0, deg)
            B.ybox("pool_cabana_glow", M["neon_gold"], qx, qy, zd + 248.4, zd + 250.0, 200.0, 200.0, deg, shadow=False)
            B.ybox("pool_daybed", M["canvas"], qx, qy, zd, zd + 48.0, 190.0, 190.0, deg)
    # palms in square planters beyond the cabanas, where the deck is still wide enough
    for sgn in (-1.0, 1.0):
        lx = sgn * (length / 2 + 470.0)
        if room_at(abs(lx) + 80.0) < 160.0:
            continue
        qx, qy = lp(lx, 0.0)
        soil = planter(B, M, "pool_planter", (qx - 70.0, qx + 70.0, qy - 70.0, qy + 70.0), zd, 70.0)
        B.mesh("pool_palm", PALM, qx, qy, soil, (lx * 7.0) % 360.0, 0.6)
    # the club's name in pink neon on a white blade across the axis at the west end, facing west (downtown)
    lx_s = -(length / 2 + 62.0)                         # between the coping (to +50) and the cabana posts (+85)
    blade = min(700.0, 2.0 * room_at(abs(lx_s) + 20.0))
    qx, qy = lp(lx_s, 0.0)
    if c < 0.0:                                         # keep the sign facing the west end whichever way the axis runs
        qx, qy = lp(-lx_s, 0.0)
    face = deg + (180.0 if c >= 0.0 else 0.0)
    B.ybox("pool_signblade", M["white"], qx, qy, zd, zd + 170.0, 30.0, blade, deg)
    fx, fy = math.cos(math.radians(face)), math.sin(math.radians(face))
    text("pool_sign", "%s POOL CLUB" % cfg["name"], qx + fx * 18.0, qy + fy * 18.0, zd + 110.0, face,
         min(50.0, blade / 11.0), "pink")
    stat("pool_club")
    return zd + 400.0


def build_spire(B, M, fl, z, cfg):
    """The office sail's top: the two fins carry on past the roof as a blade spire, leaning in and narrowing to a
    point, with the light line on their edges, a plant room with louvres, a mast and an aviation light."""
    n = cfg["floors"]
    zr, roof, _g, tips, _deg, _t = fl[n]
    cx, cy = centroid(roof)
    roof_parapet(B, M, roof, z, "neon_pink")
    B.box("twr_plant", M["white"], cx - 300.0, cx + 300.0, cy - 220.0, cy + 220.0, z, z + 380.0)
    B.box("twr_plant_louvre", M["grille"], cx - 302.0, cx + 302.0, cy - 222.0, cy + 222.0, z + 60.0, z + 320.0)
    steps = 6
    for j in (0, 1):
        ux, uy = tips[j][0] - cx, tips[j][1] - cy
        ul = math.hypot(ux, uy) or 1.0
        u = (ux / ul, uy / ul, 0.0)
        for k in range(steps):
            f0, f1 = k / float(steps), (k + 1) / float(steps)
            a = (tips[j][0] - u[0] * ul * 0.9 * f0, tips[j][1] - u[1] * ul * 0.9 * f0, zr + 2500.0 * f0)
            b = (tips[j][0] - u[0] * ul * 0.9 * f1, tips[j][1] - u[1] * ul * 0.9 * f1, zr + 2500.0 * f1)
            fin_up(B, M, a, b, u, 220.0 * (1.0 - 0.8 * (f0 + f1) / 2.0), cfg["edge"])
    B.cyl("twr_mast", M["steel"], cx, cy, z, zr + 2540.0, 9.0)
    B.sphere("twr_aviation", M["aviation"], cx, cy, zr + 2560.0, 22.0, shadow=False)
    return zr + 2600.0


# ------------------------------------------------------------------ apartment tower
def build_apart(B, M, cx, cy, cfg, z0):
    rng = random.Random(cfg["seed"])
    fl = apart_floors(cx, cy, cfg, z0)
    neon = cfg["neon"]
    n = cfg["floors"]
    for i in range(n):
        zf, outl, glass = fl[i]
        zn = fl[i + 1][0]
        m = len(outl)
        # balcony floor: one box per chord from the glass line to the balcony edge, as long as the outer chord, so
        # the edge has no notches (the overlaps near the glass are all white, so they cannot flicker)
        for k in range(m):
            ga, gb = glass[k], glass[(k + 1) % m]
            oa, ob = outl[k], outl[(k + 1) % m]
            ix, iy = (ga[0] + gb[0]) / 2, (ga[1] + gb[1]) / 2
            ox, oy = (oa[0] + ob[0]) / 2, (oa[1] + ob[1]) / 2
            depth = math.hypot(ox - ix, oy - iy)
            ln = math.hypot(ob[0] - oa[0], ob[1] - oa[1]) + 6.0
            yaw = math.degrees(math.atan2(ob[1] - oa[1], ob[0] - oa[0]))
            # (the ground floor's stands on the terrace pavers)
            B.ybox("apt_balcony", M["white"], (ix + ox) / 2, (iy + oy) / 2, zf + (0.0 if i == 0 else 2.0), zf + 28.0,
                   ln, depth + 4.0, yaw)
        if i > 0 and fl[i - 1][2] != glass:
            # a step back: the floor below's roof shows between its glass and this floor's balcony edge
            # (out to 12 cm past the lower floor's glass line, so it caps that glass, whose top runs 15 cm into it)
            fill_poly(B, "apt_plate", M["white"], offset_poly(fl[i - 1][2], 12.0), zf + 1.0, zf + 27.0)
        band(B, "apt_slab", M["white"], outl, zf, zf + SLAB, SLAB_D)
        # the slab's light line; on a step back it sits on that roof (top zf + 27), which reaches past the slab face
        # where the balcony edge waves in, so the line is not buried there
        stepped = i > 0 and fl[i - 1][2] != glass
        lz = (zf + 27.0, zf + 31.0) if stepped else (zf + 10.0, zf + 18.0)
        band(B, "apt_" + neon, M[neon], offset_poly(outl, SLAB_D / 2 + 1.5), lz[0], lz[1], 4.0, shadow=False)
        rail = offset_poly(outl, -22.0)
        band(B, "apt_rail", M["railglass"], rail, zf + SLAB, zf + SLAB + RAIL_H, 2.0, shadow=False)
        band(B, "apt_railcap", M["steel"], rail, zf + SLAB + RAIL_H, zf + SLAB + RAIL_H + 5.0, 6.0)
        if i > 0:
            # a warm downlight strip on the soffit of this balcony (its top on the slab's underside, 1.2 cm proud),
            # over the flat below's balcony
            band(B, "apt_soffit", M["warm"], offset_poly(glass, 30.0), zf + 0.8, zf + 2.0, 8.0, shadow=False)
        # the glass runs from inside this balcony slab into the next one (the top floor's into the roof deck), so no
        # slot opens at either edge and no level face of glass meets a slab face
        window_panels(B, M, glass, zf + 15.0, zn + 15.0, rng, 0.52, 0.9)
    zr, outl, glass = fl[n]
    band(B, "apt_slab", M["white"], outl, zr, zr + SLAB + 10.0, SLAB_D)
    fill_poly(B, "apt_roofdeck", M["deck"], offset_poly(outl, -10.0), zr + 2.0, zr + SLAB + 6.0)
    roof_parapet(B, M, outl, zr + SLAB + 10.0, neon)
    gx, gy = centroid(glass)
    B.box("apt_plant", M["white"], gx - 380.0, gx + 380.0, gy - 260.0, gy + 260.0, zr + SLAB + 6.0, zr + 420.0)
    B.box("apt_plant_louvre", M["grille"], gx - 382.0, gx + 382.0, gy - 262.0, gy + 262.0, zr + 80.0, zr + 360.0)
    # crown ring on four white blades
    ring = ellipse(gx, gy, cfg["a"] * 0.62, cfg["b"] * 0.62, cfg["rot"], 32)
    band(B, "apt_crown", M["white"], ring, zr + 560.0, zr + 640.0, 30.0)
    band(B, "apt_" + neon, M[neon], offset_poly(ring, 16.0), zr + 590.0, zr + 600.0, 3.0, shadow=False)
    for k in range(4):
        p = ring[k * 8]
        B.seg("apt_crown_blade", M["white"], gx, gy, p[0], p[1], zr + 420.0, zr + 640.0, 30.0)
    stat("apartment_towers")
    return zr + 640.0


# ------------------------------------------------------------------ spiral landmark
def build_spiral(B, M, cx, cy, cfg, z0):
    rng = random.Random(cfg["seed"])
    fl = spiral_floors(cx, cy, cfg, z0)
    n = cfg["floors"]
    for i in range(n):
        zf, plate, glass, _r = fl[i]
        zn = fl[i + 1][0]
        band(B, "hx_slab", M["white"], plate, zf, zf + SLAB, SLAB_D)
        # the floor slab between the slab edge and the glass (30 cm in from the plate line)
        ring(B, "hx_floorslab", M["white"], offset_poly(plate, -24.0), zf, zf + SLAB, 30.0)
        if i % 2 == 0:
            band(B, "hx_neon_ice", M["neon_ice"], offset_poly(plate, SLAB_D / 2 + 1.5), zf + 12.0, zf + 18.0, 3.0,
                 shadow=False)
        # glass from mid-slab to mid-slab, both ends buried in a slab (the top floor's in the roof)
        window_panels(B, M, glass, zf + SLAB / 2, zn + SLAB / 2, rng, 0.48, 0.55)
    z_top = fl[n][0]
    # two white ribbons spiralling round the tower, half a turn apart, pink neon along both edges, on steel struts
    turns = (z_top - z0) / cfg["turn_h"]
    steps = int(turns * 48)
    rib_h, rib_t = 210.0, 46.0
    for rib in (0, 1):
        ph = math.pi * rib
        prev = None
        for k in range(steps + 1):
            f = k / float(steps)
            z = z0 + 300.0 + f * (z_top - z0 - 600.0)
            r = cfg["r"] * (1.0 - cfg["taper"] * (z - z0) / (z_top - z0)) + cfg["ribbon_off"]
            th = ph + 2.0 * math.pi * turns * f
            p = (cx + r * math.cos(th), cy + r * math.sin(th), z)
            if prev is not None:
                B.strut("hx_ribbon", M["white"], prev, p, rib_t, rib_h, ext=3.0)
                up = up_axis((p[0] - prev[0], p[1] - prev[1], p[2] - prev[2]))
                for sg in (1.0, -1.0):
                    o = sg * (rib_h / 2 + 4.0)
                    B.strut("hx_neon_pink", M["neon_pink"],
                            (prev[0] + up[0] * o, prev[1] + up[1] * o, prev[2] + up[2] * o),
                            (p[0] + up[0] * o, p[1] + up[1] * o, p[2] + up[2] * o), rib_t + 8.0, 8.0, ext=3.0,
                            shadow=False)
                if k % 6 == 0:
                    rin = r - cfg["ribbon_off"]
                    B.seg("hx_strut", M["steel"], cx + (rin + 5.0) * math.cos(th), cy + (rin + 5.0) * math.sin(th),
                          cx + (r - rib_t / 2) * math.cos(th), cy + (r - rib_t / 2) * math.sin(th),
                          z - 20.0, z + 20.0, 24.0)
            prev = p
    # crown: a white roof ring on posts with a pink light line, a stepped steel spire, its aviation light
    r_top = fl[n][3]
    zc = z_top + SLAB + 20.0
    band(B, "hx_slab", M["white"], fl[n][1], z_top, zc, SLAB_D)
    # the membrane runs out to 20 cm in from the plate line, under the roof's slab edge, so it closes over the glass
    fill_poly(B, "hx_roof", M["membrane"], offset_poly(fl[n][1], -10.0), z_top + 2.0, z_top + SLAB + 10.0)
    crown = ellipse(cx, cy, r_top * 0.8, r_top * 0.8, 0.0, 32)
    band(B, "hx_crown", M["white"], crown, z_top + 400.0, z_top + 520.0, 40.0)
    band(B, "hx_neon_pink", M["neon_pink"], offset_poly(crown, 21.0), z_top + 450.0, z_top + 462.0, 4.0, shadow=False)
    for k in range(8):
        p = crown[k * 4]
        B.box("hx_crown_post", M["white"], p[0] - 15.0, p[0] + 15.0, p[1] - 15.0, p[1] + 15.0, zc, z_top + 400.0)
    zb = zc
    for rr, h in ((90.0, 900.0), (60.0, 1000.0), (30.0, 900.0)):
        B.cyl("hx_spire", M["steel"], cx, cy, zb, zb + h, rr)
        B.cyl("hx_spire_neon", M["neon_pink"], cx, cy, zb + h - 12.0, zb + h - 4.0, rr + 3.0, shadow=False)
        zb += h
    B.sphere("hx_aviation", M["aviation"], cx, cy, zb + 25.0, 22.0, shadow=False)
    stat("spiral_landmark")
    return zb + 50.0


# ------------------------------------------------------------------ podium
class Face:
    """One side of an axis-aligned rectangle r. `along` runs a0..a1 on the face (west->east on N and S,
    south->north on E and W); `out` is the distance outward from the face line. yaw = the outward normal."""

    def __init__(self, name, r):
        self.name = name
        if name == "E":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (1, 0), r[1], r[2], r[3], 0.0
        elif name == "W":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "y", (-1, 0), r[0], r[2], r[3], 180.0
        elif name == "N":
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, 1), r[3], r[0], r[1], 90.0
        else:
            self.ax, self.n, self.F, self.a0, self.a1, self.yaw = "x", (0, -1), r[2], r[0], r[1], 270.0

    def pt(self, a, o):
        if self.ax == "x":
            return a, self.F + o * self.n[1]
        return self.F + o * self.n[0], a

    def rect(self, s0, s1, o0, o1):
        (xa, ya), (xb, yb) = self.pt(s0, o0), self.pt(s1, o1)
        return (min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb))


def planter(B, M, key, r, z, h, rim=6.0):
    """A grey fibre-cement planter on z with a 6 cm rim; returns the soil top (3 cm under the rim)."""
    B.rbox(key, M["planter_grey"], r, z, z + h - 6.0)
    x0, x1, y0, y1 = r
    zr0, zr1 = z + h - 6.0, z + h
    B.box(key + "_rim", M["planter_grey"], x0, x1, y0, y0 + rim, zr0, zr1)
    B.box(key + "_rim", M["planter_grey"], x0, x1, y1 - rim, y1, zr0, zr1)
    B.box(key + "_rim", M["planter_grey"], x0, x0 + rim, y0 + rim, y1 - rim, zr0, zr1)
    B.box(key + "_rim", M["planter_grey"], x1 - rim, x1, y0 + rim, y1 - rim, zr0, zr1)
    B.box(key + "_soil", M["soil"], x0 + rim, x1 - rim, y0 + rim, y1 - rim, zr0, z + h - 3.0)
    return z + h - 3.0


def sign(B, M, f, s0, s1, gz, words, color, neon, label):
    """A lit sign on the fascia: dark panel, neon frame, the invented name in front."""
    sc = (s0 + s1) / 2
    w = min(s1 - s0 - 80.0, max(260.0, 34.0 * len(words) + 120.0))
    if w < 120.0:
        return
    z0, z1 = gz + H1 - FASCIA + 14.0, gz + H1 - 16.0
    B.rbox("pod_signpanel", M["signpanel"], f.rect(sc - w / 2, sc + w / 2, 0.0, 9.0), z0, z1)
    for zz in (z0 - 5.0, z1 + 1.0):
        B.rbox("pod_" + neon, M[neon], f.rect(sc - w / 2 - 4.0, sc + w / 2 + 4.0, 9.0, 13.0), zz, zz + 4.0,
               shadow=False)
    for ss in (sc - w / 2 - 4.0, sc + w / 2):
        B.rbox("pod_" + neon, M[neon], f.rect(ss, ss + 4.0, 9.0, 13.0), z0 - 1.0, z1 + 1.0, shadow=False)
    x, y = f.pt(sc, 16.0)
    text(label, words, x, y, (z0 + z1) / 2, f.yaw, min(62.0, (z1 - z0) * 0.62), color)


def room(B, M, f, s0, s1, gz, back, ceiling="ceiling"):
    """The lit room behind a bay: floor, back wall (lit in the club's colour, or the given material), side walls,
    a lit ceiling."""
    top = gz + H1 - FASCIA
    B.rbox("pod_roomfloor", M["marble"], f.rect(s0, s1, -ROOM_D, -2.0), gz, gz + 8.0)
    B.rbox("pod_roomback", M[back], f.rect(s0, s1, -ROOM_D - 12.0, -ROOM_D), gz + 8.0, top)
    for s in (s0, s1 - 12.0):
        B.rbox("pod_roomside", M["graphite"], f.rect(s, s + 12.0, -ROOM_D, -2.0), gz + 8.0, top)
    B.rbox("pod_roomceil", M[ceiling], f.rect(s0 + 12.0, s1 - 12.0, -ROOM_D, -2.0), top - 10.0, top)


def glazing(B, M, f, g0, g1, gz, top, pane=150.0, mull="black"):
    """Shop glass from g0 to g1 with mullions every ~pane cm and a riser; a pull handle at the middle pane."""
    if g1 - g0 < 40.0:
        return
    B.rbox("pod_riser", M["porcelain"], f.rect(g0, g1, -10.0, 4.0), gz, gz + 12.0)
    B.rbox("pod_glass", M["shopglass"], f.rect(g0, g1, -2.0, 0.0), gz + 12.0, top, shadow=False)
    n = max(1, int(round((g1 - g0) / pane)))
    for i in range(1, n):
        s = g0 + (g1 - g0) * i / n
        B.rbox("pod_mullion", M[mull], f.rect(s - 3.0, s + 3.0, 0.0, 6.0), gz + 12.0, top)
    dc = g0 + (g1 - g0) * (n // 2) / n
    B.rbox("pod_handle", M["steel"], f.rect(dc + 20.0, dc + 23.0, 6.0, 10.0), gz + 90.0, gz + 210.0)


def canopy(B, M, f, s0, s1, gz, neon, depth=180.0):
    """A white entrance canopy with a light line along its front and a lit soffit."""
    z = gz + H1 - FASCIA - 30.0
    B.rbox("pod_canopy", M["white"], f.rect(s0, s1, 0.0, depth), z, z + 22.0)
    B.rbox("pod_canopy_soffit", M["ceiling"], f.rect(s0 + 10.0, s1 - 10.0, 2.0, depth - 10.0), z - 1.4, z)
    B.rbox("pod_" + neon, M[neon], f.rect(s0, s1, depth, depth + 4.0), z + 6.0, z + 14.0, shadow=False)


def bay_club(B, M, f, s0, s1, gz, name, style):
    """A club front: each style its own look, its sign and its lit room."""
    top = gz + H1 - FASCIA
    g0, g1 = s0 + PIER / 2, s1 - PIER / 2
    clad, back, neon, color = CLUB_LOOKS[style]
    B.rbox("pod_fascia", M[clad], f.rect(s0, s1, -4.0, 8.0), top, gz + H1)
    if style in ("frosted", "spectrum"):
        # glowing frosted glass from inside, a clear door in the middle
        mid = (g0 + g1) / 2
        if style == "frosted":
            B.rbox("pod_frost", M["glow_cyan"], f.rect(g0, mid - 120.0, -3.0, 0.0), gz + 12.0, top, shadow=False)
            B.rbox("pod_frost", M["glow_cyan"], f.rect(mid + 120.0, g1, -3.0, 0.0), gz + 12.0, top, shadow=False)
        glazing(B, M, f, mid - 120.0, mid + 120.0, gz, top)
        room(B, M, f, mid - 140.0, mid + 140.0, gz, back)
    else:
        glazing(B, M, f, g0, g1, gz, top, pane=120.0 if style == "fins" else 150.0)
        room(B, M, f, g0, g1, gz, back)
        # a bar along the back wall with a light line on its front edge
        B.rbox("pod_bar", M["white" if clad == "graphite" else "graphite"], f.rect(g0 + 80.0, g1 - 80.0, -ROOM_D + 20.0,
                                                                              -ROOM_D + 90.0), gz + 8.0, gz + 115.0)
        B.rbox("pod_" + neon, M[neon], f.rect(g0 + 80.0, g1 - 80.0, -ROOM_D + 90.0, -ROOM_D + 92.0), gz + 100.0,
               gz + 106.0, shadow=False)
    if style == "fins":
        # vertical neon fins every 60 cm across the black glass front
        s = g0 + 30.0
        while s < g1 - 20.0:
            B.rbox("pod_fin", M["signpanel"], f.rect(s - 4.0, s + 4.0, 0.0, 30.0), gz + 12.0, top)
            B.rbox("pod_" + neon, M[neon], f.rect(s - 2.0, s + 2.0, 30.0, 34.0), gz + 40.0, top - 10.0, shadow=False)
            s += 60.0
    elif style == "rings":
        # a white portal round the entrance with receding neon frames inside it
        mid = (g0 + g1) / 2
        for k, (hw, ht, o) in enumerate(((260.0, 430.0, 50.0), (220.0, 390.0, 35.0), (180.0, 350.0, 20.0))):
            for ss in (mid - hw, mid + hw - 12.0):
                B.rbox("pod_portal", M["white"], f.rect(ss, ss + 12.0, 0.0, o), gz, gz + ht)
                B.rbox("pod_" + neon, M[neon], f.rect(ss + 3.0, ss + 9.0, o, o + 3.0), gz + 10.0, gz + ht - 6.0,
                       shadow=False)
            B.rbox("pod_portal", M["white"], f.rect(mid - hw, mid + hw, 0.0, o), gz + ht - 12.0, gz + ht)
            B.rbox("pod_" + neon, M[neon], f.rect(mid - hw + 6.0, mid + hw - 6.0, o, o + 3.0), gz + ht - 9.0,
                   gz + ht - 3.0, shadow=False)
    elif style == "lines":
        # graphite transoms across the glass, each with a violet light line along its front face
        for zz in (gz + 130.0, gz + 260.0, gz + 390.0):
            B.rbox("pod_transom", M["graphite"], f.rect(g0, g1, 0.0, 12.0), zz, zz + 14.0)
            B.rbox("pod_" + neon, M[neon], f.rect(g0 + 4.0, g1 - 4.0, 12.0, 14.0), zz + 5.0, zz + 9.0, shadow=False)
    elif style == "louvres":
        # mirror-steel louvres, 30 cm apart, standing out from the glass, backlit pink
        s = g0 + 15.0
        while s < g1 - 10.0:
            B.rbox("pod_louvre", M["mirror"], f.rect(s - 2.0, s + 2.0, 4.0, 44.0), gz + 30.0, top - 10.0)
            s += 30.0
        # (the low line stands on the glass riser, whose top is gz + 12)
        B.rbox("pod_" + neon, M[neon], f.rect(g0, g1, 2.0, 4.0), gz + 12.0, gz + 18.0, shadow=False)
        B.rbox("pod_" + neon, M[neon], f.rect(g0, g1, 2.0, 4.0), top - 16.0, top - 10.0, shadow=False)
    elif style == "arch":
        # a tall white arched portal (the arch in short chords), gold light on its inner edge
        mid = (g0 + g1) / 2
        rad, zc = 170.0, gz + 300.0
        for ss in (mid - rad - 30.0, mid + rad):
            B.rbox("pod_portal", M["white"], f.rect(ss, ss + 30.0, 0.0, 45.0), gz, zc)
        for k in range(10):
            t0, t1 = math.pi * k / 10.0, math.pi * (k + 1) / 10.0
            sa, sb = mid + (rad + 15.0) * math.cos(t0), mid + (rad + 15.0) * math.cos(t1)
            za, zb = zc + (rad + 15.0) * math.sin(t0), zc + (rad + 15.0) * math.sin(t1)
            pa, pb = f.pt(sa, 22.0), f.pt(sb, 22.0)
            B.strut("pod_portal_arch", M["white"], (pa[0], pa[1], za), (pb[0], pb[1], zb), 45.0, 30.0, ext=2.0)
            ia, ib = f.pt(mid + rad * math.cos(t0), 46.0), f.pt(mid + rad * math.cos(t1), 46.0)
            B.strut("pod_" + neon, M[neon], (ia[0], ia[1], zc + rad * math.sin(t0)),
                    (ib[0], ib[1], zc + rad * math.sin(t1)), 3.0, 5.0, ext=1.0, shadow=False)
    elif style == "lattice":
        # a diamond lattice of teal light lines across the dark glass, 1.5 m apart, clipped to the glass
        z0, z1 = gz + 12.0, top
        for sl in (1.0, -1.0):
            c = g0 - (z1 - z0) - 150.0
            while c < g1 + (z1 - z0) + 150.0:
                pts = []
                for zz in (z0, z1):                    # where the line s = c + sl * (z - z0) crosses each edge
                    ss = c + sl * (zz - z0)
                    if g0 <= ss <= g1:
                        pts.append((ss, zz))
                for ss in (g0, g1):
                    zz = z0 + (ss - c) * sl
                    if z0 < zz < z1:
                        pts.append((ss, zz))
                if len(pts) >= 2:
                    (sa, za), (sb, zb) = pts[0], pts[1]
                    pa, pb = f.pt(sa, 6.0 + (1.0 if sl > 0 else 0.0)), f.pt(sb, 6.0 + (1.0 if sl > 0 else 0.0))
                    B.strut("pod_" + neon, M[neon], (pa[0], pa[1], za), (pb[0], pb[1], zb), 3.0, 4.0, shadow=False)
                c += 150.0
    elif style == "halo":
        # a violet light ring over the door, its white frame fixed to the glass
        mid = (g0 + g1) / 2
        zc, rad = gz + 395.0, 135.0
        for k in range(28):
            t0, t1 = 2.0 * math.pi * k / 28.0, 2.0 * math.pi * (k + 1) / 28.0
            pa, pb = f.pt(mid + rad * math.cos(t0), 25.0), f.pt(mid + rad * math.cos(t1), 25.0)
            B.strut("pod_portal_arch", M["white"], (pa[0], pa[1], zc + rad * math.sin(t0)),
                    (pb[0], pb[1], zc + rad * math.sin(t1)), 50.0, 24.0, ext=2.0)
            qa, qb = f.pt(mid + (rad - 13.0) * math.cos(t0), 51.0), f.pt(mid + (rad - 13.0) * math.cos(t1), 51.0)
            B.strut("pod_" + neon, M[neon], (qa[0], qa[1], zc + (rad - 13.0) * math.sin(t0)),
                    (qb[0], qb[1], zc + (rad - 13.0) * math.sin(t1)), 3.0, 6.0, ext=1.0, shadow=False)
    elif style == "marquee":
        # a deep white marquee canopy over the door with rows of small ice-white lamps on its face and soffit
        mid = (g0 + g1) / 2
        hw = min(400.0, (g1 - g0) / 2 - 40.0)
        zm = gz + 380.0
        B.rbox("pod_marquee", M["white"], f.rect(mid - hw, mid + hw, 0.0, 160.0), zm, zm + 70.0)
        n = int(2 * hw / 25.0)
        for i in range(n + 1):
            ss = mid - hw + 2 * hw * i / n
            for zz in (zm + 18.0, zm + 52.0):
                x, y = f.pt(ss, 162.0)
                B.sphere("pod_marquee_lamp", M[neon], x, y, zz, 3.2, shadow=False)
            if i % 2 == 0:
                x, y = f.pt(ss, 140.0)
                B.sphere("pod_marquee_lamp", M[neon], x, y, zm - 2.0, 3.2, shadow=False)
    elif style == "spectrum":
        # the glass glows in three bands, teal at the foot through cyan to violet, behind slim white transoms
        bands = ((gz + 12.0, gz + 180.0, "glow_teal"), (gz + 180.0, gz + 360.0, "glow_cyan"),
                 (gz + 360.0, top, "glow_violet"))
        mid = (g0 + g1) / 2
        for za, zb, key in bands:
            for a, b in ((g0, mid - 120.0), (mid + 120.0, g1)):
                B.rbox("pod_frost", M[key], f.rect(a, b, -3.0, 0.0), za, zb, shadow=False)
                B.rbox("pod_transom", M["white"], f.rect(a, b, 0.0, 10.0), zb - 6.0, zb)
    sign(B, M, f, s0, s1, gz, name, color, neon, "sign_%s" % name.replace(" ", "_").lower())
    stat("clubs")


def bay_lounge(B, M, f, s0, s1, gz, name):
    """A lounge: graphite frame, warm-lit room with banquettes, a slim gold light line, its sign."""
    top = gz + H1 - FASCIA
    g0, g1 = s0 + PIER / 2, s1 - PIER / 2
    B.rbox("pod_fascia", M["graphite"], f.rect(s0, s1, -4.0, 8.0), top, gz + H1)
    glazing(B, M, f, g0, g1, gz, top, pane=180.0, mull="graphite")
    room(B, M, f, g0, g1, gz, "win_warm")
    # banquettes along the back wall, low tables, pendant glows
    B.rbox("pod_banquette", M["graphite"], f.rect(g0 + 30.0, g1 - 30.0, -ROOM_D + 12.0, -ROOM_D + 82.0), gz + 8.0,
           gz + 55.0)
    B.rbox("pod_banquette_back", M["graphite"], f.rect(g0 + 30.0, g1 - 30.0, -ROOM_D + 12.0, -ROOM_D + 30.0),
           gz + 55.0, gz + 120.0)
    s = g0 + 140.0
    while s < g1 - 100.0:
        B.cyl("pod_table", M["marble"], *f.pt(s, -ROOM_D + 170.0), gz + 8.0, gz + 62.0, 32.0)
        B.sphere("pod_pendant", M["neon_gold"], *f.pt(s, -ROOM_D + 170.0), top - 90.0, 14.0, shadow=False)
        s += 220.0
    B.rbox("pod_neon_gold", M["neon_gold"], f.rect(s0 + 10.0, s1 - 10.0, 8.0, 10.0), top + 6.0, top + 9.0, shadow=False)
    sign(B, M, f, s0, s1, gz, name, "gold", "neon_gold", "sign_%s" % name.replace(" ", "_").lower())
    stat("lounges")


def bay_spa(B, M, f, s0, s1, gz, name):
    """The late-night spa: pale grey porcelain surround, frosted glass glowing soft violet, a clear entrance, a quiet
    sign."""
    top = gz + H1 - FASCIA
    g0, g1 = s0 + PIER / 2, s1 - PIER / 2
    # (8 cm proud like the other bays' fascias, so the 9 cm sign panel stands in front of it, not inside it)
    B.rbox("pod_fascia", M["porcelain"], f.rect(s0, s1, -4.0, 8.0), top, gz + H1)
    mid = (g0 + g1) / 2
    for a, b in ((g0, mid - 140.0), (mid + 140.0, g1)):
        B.rbox("pod_spa_frost", M["glow_lilac"], f.rect(a, b, -3.0, 0.0), gz + 12.0, top, shadow=False)
        n = max(1, int((b - a) / 120.0))
        for i in range(1, n):
            s = a + (b - a) * i / n
            B.rbox("pod_spa_fin", M["porcelain"], f.rect(s - 8.0, s + 8.0, 0.0, 40.0), gz, top)
    glazing(B, M, f, mid - 140.0, mid + 140.0, gz, top)
    room(B, M, f, mid - 160.0, mid + 160.0, gz, "glow_violet")
    canopy(B, M, f, mid - 260.0, mid + 260.0, gz, "neon_violet")
    sign(B, M, f, s0, s1, gz, name, "violet", "neon_violet", "sign_spa")
    stat("spa")


def bay_lobby(B, M, f, s0, s1, gz, name, style):
    """A lit double-height lobby: tall glass, marble floor, a reception desk with a light line, a light wall at the
    back, a canopy with a neon edge."""
    g0, g1 = s0 + PIER / 2, s1 - PIER / 2
    top = gz + H1 - 20.0
    neon = {"hotel": "neon_gold", "hotel_side": "neon_gold", "landmark": "neon_pink", "res": "neon_teal",
            "office": "neon_ice"}[style]
    B.rbox("pod_fascia", M["white"], f.rect(s0, s1, -4.0, 8.0), top, gz + H1)
    glazing(B, M, f, g0, g1, gz, top, pane=200.0, mull="lightmetal")
    B.rbox("pod_roomfloor", M["marble"], f.rect(g0, g1, -ROOM_D, -2.0), gz, gz + 8.0)
    B.rbox("pod_roomback", M["white"], f.rect(g0, g1, -ROOM_D - 12.0, -ROOM_D), gz + 8.0, top)
    for s in (g0, g1 - 12.0):
        B.rbox("pod_roomside", M["white"], f.rect(s, s + 12.0, -ROOM_D, -2.0), gz + 8.0, top)
    B.rbox("pod_roomceil", M["ceiling"], f.rect(g0 + 12.0, g1 - 12.0, -ROOM_D, -2.0), top - 10.0, top)
    # light wall: vertical light lines on the back wall
    s = g0 + 60.0
    while s < g1 - 50.0:
        B.rbox("pod_" + neon, M[neon], f.rect(s - 2.0, s + 2.0, -ROOM_D + 0.5, -ROOM_D + 3.0), gz + 40.0, top - 40.0,
               shadow=False)
        s += 45.0
    mid = (g0 + g1) / 2
    B.rbox("pod_desk", M["white"], f.rect(mid - 220.0, mid + 220.0, -ROOM_D + 180.0, -ROOM_D + 250.0), gz + 8.0,
           gz + 112.0)
    B.rbox("pod_" + neon, M[neon], f.rect(mid - 220.0, mid + 220.0, -ROOM_D + 250.0, -ROOM_D + 252.0), gz + 14.0,
           gz + 18.0, shadow=False)
    if style in ("hotel", "landmark"):
        # a ring chandelier
        cx, cy = f.pt(mid, -ROOM_D / 2)
        band(B, "pod_chandelier", M[neon], ellipse(cx, cy, 160.0, 160.0, 0.0, 24), top - 140.0, top - 132.0, 4.0,
             shadow=False)
    half = min(320.0, (g1 - g0) / 2)
    canopy(B, M, f, mid - half, mid + half, gz, neon, 200.0)
    sign(B, M, f, s0, s1, gz, name, {"neon_gold": "gold", "neon_pink": "pink", "neon_teal": "teal",
                                      "neon_ice": "ice"}[neon], neon, "sign_lobby_%s" % name.replace(" ", "_").lower())
    stat("lobbies")
    return mid - half, mid + half


def bay_garage(B, M, f, s0, s1, gz, name, lane=None):
    """The garage entry, hidden (job 306): the decks, barrier and P sign are kept, but the street reads two neon
    clubs flanking a discreet entry portal. With `lane` (a0, a1 along the face: job 42's kerb crossover) the
    barrier stands on that lane: an island post at its middle, the entry arm over its west half and the exit
    arm over its east half, with painted lane edges on the garage floor. Without one, a single arm turns west
    from a post at the middle of the portal. The portal is 12 m wide at the middle of the bay; each flank is a
    full club front (lit room, bar, its own invented sign), so the whole bay reads as nightlife, never as an
    open garage mouth."""
    top = gz + H1 - FASCIA
    g0, g1 = s0 + PIER / 2, s1 - PIER / 2
    B.rbox("pod_fascia", M["white"], f.rect(s0, s1, -4.0, 8.0), top, gz + H1)
    pw = min(1200.0, max(600.0, (g1 - g0 - 2 * 900.0) if (g1 - g0) > 3000.0 else (g1 - g0) * 0.4))
    mid = (g0 + g1) / 2
    p0, p1 = mid - pw / 2, mid + pw / 2
    B.rbox("pod_roomfloor", M["membrane"], f.rect(p0, p1, -ROOM_D, -2.0), gz, gz + 6.0)
    B.rbox("pod_roomback", M["black"], f.rect(p0, p1, -ROOM_D - 12.0, -ROOM_D), gz + 6.0, top)
    for s in (p0, p1 - 12.0):
        B.rbox("pod_roomside", M["white"], f.rect(s, s + 12.0, -ROOM_D, -2.0), gz + 6.0, top)
    n = max(1, int(pw / 250.0))
    for i in range(n):
        s = p0 + pw * (i + 0.5) / n
        B.rbox("pod_garage_light", M["neon_ice"], f.rect(s - 60.0, s + 60.0, -ROOM_D + 20.0, -20.0), top - 6.0,
               top - 2.0, shadow=False)
    if lane is not None:
        l0, l1 = max(p0 + 20.0, lane[0]), min(p1 - 20.0, lane[1])
        lc, reach = (l0 + l1) / 2, min(360.0, (l1 - l0) / 2 - 40.0)
        B.rbox("pod_barrier_post", M["white"], f.rect(lc - 20.0, lc + 20.0, -140.0, -100.0), gz + 6.0, gz + 110.0)
        B.rbox("pod_barrier_arm", M["white"], f.rect(lc - 20.0 - reach, lc - 20.0, -125.0, -115.0), gz + 95.0,
               gz + 105.0)
        B.rbox("pod_barrier_arm", M["white"], f.rect(lc + 20.0, lc + 20.0 + reach, -125.0, -115.0), gz + 95.0,
               gz + 105.0)
        for a in (l0, l1 - 12.0):
            B.rbox("pod_lane_paint", M["white"], f.rect(a, a + 12.0, -ROOM_D + 40.0, -20.0), gz + 6.0, gz + 6.4,
                   shadow=False)
        log("  hidden garage portal on job 42's crossover lane, %.0f..%.0f along the %s face (post at %.0f)" % (
            l0, l1, f.name, lc))
    else:
        B.rbox("pod_barrier_post", M["white"], f.rect(mid - 20.0, mid + 20.0, -140.0, -100.0), gz + 6.0, gz + 110.0)
        B.rbox("pod_barrier_arm", M["white"], f.rect(mid - 320.0, mid - 20.0, -125.0, -115.0), gz + 95.0, gz + 105.0)
        log("  hidden garage portal: no crossover in the json for this face; the arm turns west from %.0f" % mid)
    sign(B, M, f, p0, p1, gz, "P  " + name, "ice", "neon_ice", "sign_parking")
    n_clubs = 0
    for a, b, club, style in ((g0, p0, "STATIC BLOOM", "lattice"), (p1, g1, "AFTERGLOW", "halo")):
        if b - a > 500.0:
            bay_club(B, M, f, a, b, gz, club, style)
            B.rbox("pod_pier", M["white"], f.rect(b - PIER / 2, b + PIER / 2, -6.0, 14.0), gz, gz + H1)
            n_clubs += 1
    stat("garage_entry")
    stat("garage_hidden_clubs", n_clubs)


def build_podium(B, M, r1, gz, name, faces, garage_face, lane=None):
    """The ground floor (bays per face) and the two upper levels. Returns the frontage by use (cm) and the lobby
    canopies as (face, start, end)."""
    frontage, lobbies = {}, []
    z2 = gz + H1
    # the solid core behind the rooms and the upper floors (white render where it shows at the corners)
    core = grow(r1, -(ROOM_D + 14.0))
    B.rbox("pod_core", M["white"], core, gz, ZT - DECK_T)
    for fname in ("N", "E", "S", "W"):
        f = Face(fname, r1)
        segs = faces.get(fname) or [("lounge", "LOUNGE", 1.0, "lounge")]
        # the N and S faces' corner piers run ROOM_D deep, so on the E and W faces they are 6.6 m white returns
        # (their rooms reach that far in): the E and W bays start past them, so no E or W bay is buried in a return
        # and no two faces' rooms cross at a corner
        end = 120.0 if fname in ("N", "S") else ROOM_D + 14.0
        a0, a1 = f.a0 + end, f.a1 - end
        tot = sum(s[2] for s in segs)
        s = a0
        for use, label, wgt, style in segs:
            e = s + (a1 - a0) * wgt / tot
            if use == "club":
                bay_club(B, M, f, s, e, gz, label, style)
            elif use == "lounge":
                bay_lounge(B, M, f, s, e, gz, label)
            elif use == "spa":
                bay_spa(B, M, f, s, e, gz, label)
            elif use in ("hotel", "lobby"):
                lobbies.append((fname,) + bay_lobby(B, M, f, s, e, gz, label, style))
            elif use == "parking":
                bay_garage(B, M, f, s, e, gz, label, lane if fname == garage_face else None)
            B.rbox("pod_pier", M["white"], f.rect(s - PIER / 2, s + PIER / 2, -6.0, 14.0), gz, z2)
            frontage[USE_OF[use]] = frontage.get(USE_OF[use], 0.0) + (e - s)
            s = e
        B.rbox("pod_pier", M["white"], f.rect(a1 - PIER / 2, a1 + PIER / 2, -6.0, 14.0), gz, z2)
        # corner piers (N and S faces): 1.2 m white piers, 14 cm past the corner, ROOM_D deep, so each also closes
        # the first 6.6 m of the E or W face round the corner
        if fname in ("N", "S"):
            for ss in (f.a0 - 14.0, f.a1 - 120.0):
                B.rbox("pod_corner", M["white"], f.rect(ss, ss + 134.0, -ROOM_D, 14.0), gz, z2)
        build_upper(B, M, f, gz, garage=(fname == garage_face))
    log("%s podium: %.0f x %.0f m, ground floor %.1f m, upper floors %.2f + %.2f m, terrace top z %.1f" % (
        name, (r1[1] - r1[0]) / 100, (r1[3] - r1[2]) / 100, H1 / 100, upper_heights(gz)[0] / 100,
        upper_heights(gz)[1] / 100, ZT))
    return frontage, lobbies


def upper_heights(gz):
    """The two upper podium floors share what is left between the ground floor and the terrace deck."""
    h = (ZT - DECK_T) - (gz + H1)
    return h / 2.0, h / 2.0


def build_upper(B, M, f, gz, garage=False):
    """Levels 2 and 3 of one podium face: white slab bands with a teal light line, lit glass between white fins and
    white corner piers. On the garage face (job 306, hidden) the street reads the same lit club facade; the deck
    floors, soffits and columns are kept behind the glass, set back so the glass face never touches them, and the
    dark open void is gone."""
    h2, h3 = upper_heights(gz)
    za = gz + H1
    for h in (h2, h3):
        zb = za + h
        # bands and strips run 2 cm past both corners, so the two faces' pieces close the corner between them
        B.rbox("pod_band", M["white"], f.rect(f.a0 - 20.0, f.a1 + 20.0, -20.0, 20.0), za, za + 60.0)
        B.rbox("pod_neon_teal", M["neon_teal"], f.rect(f.a0 - 23.0, f.a1 + 23.0, 20.0, 23.0), za + 26.0, za + 32.0,
               shadow=False)
        for ss in (f.a0 - 6.0, f.a1 - 120.0):
            B.rbox("pod_corner", M["white"], f.rect(ss, ss + 126.0, -60.0, 6.0), za + 60.0, zb)
        if garage:
            # hidden decks: the parking floors, soffits and columns stay, recessed behind a lit club facade
            g0, g1 = f.a0 + 120.0, f.a1 - 120.0
            B.rbox("pod_garage_floor", M["graphite"], f.rect(g0, g1, -ROOM_D, -44.0), za + 30.0, za + 58.0)
            B.rbox("pod_garage_soffit", M["graphite"], f.rect(g0, g1, -ROOM_D, -60.0), zb - 30.0, zb)
            B.rbox("pod_garage_void", M["black"], f.rect(g0, g1, -ROOM_D - 12.0, -ROOM_D), za + 30.0, zb)
            n = max(1, int((f.a1 - f.a0) / 300.0))
            for i in range(n):
                s = f.a0 + (f.a1 - f.a0) * (i + 0.5) / n
                B.rbox("pod_garage_light", M["neon_ice"], f.rect(s - 50.0, s + 50.0, -300.0, -100.0), zb - 34.0,
                       zb - 30.0, shadow=False)
            s = f.a0 + 920.0
            while s < f.a1 - 900.0:
                B.rbox("pod_garage_column", M["white"], f.rect(s - 20.0, s + 20.0, -100.0, -60.0), za + 60.0,
                       zb - 30.0)
                s += 800.0
            B.rbox("pod_band", M["white"], f.rect(g0, g1, -60.0, -40.0), za, za + 60.0)
            n = max(1, int((g1 - g0) / 150.0))
            rng = random.Random(int(za) * 7 + int(f.F))
            for i in range(n):
                s_a = g0 + (g1 - g0) * i / n
                s_b = g0 + (g1 - g0) * (i + 1) / n
                r = rng.random()
                key = "win_cool" if r < 0.35 else ("win_warm" if r < 0.55 else "glass_dark")
                B.rbox("pod_" + key, M[key], f.rect(s_a, s_b, -40.0, -34.0), za + 60.0, zb, shadow=False)
                if i:
                    B.rbox("pod_fin", M["white"], f.rect(s_a - 4.0, s_a + 4.0, -34.0, 6.0), za + 60.0, zb)
            stat("garage_hidden_decks", 2)
        else:
            g0, g1 = f.a0 + 120.0, f.a1 - 120.0
            # the band's back half, from the band to the glass line, so the glass (34-40 cm in) stands on it and the
            # glass below runs up into it: no slot opens behind the band
            B.rbox("pod_band", M["white"], f.rect(g0, g1, -40.0, -20.0), za, za + 60.0)
            n = max(1, int((g1 - g0) / 150.0))
            rng = random.Random(int(za) * 7 + int(f.F))
            for i in range(n):
                s_a = g0 + (g1 - g0) * i / n
                s_b = g0 + (g1 - g0) * (i + 1) / n
                r = rng.random()
                key = "win_cool" if r < 0.35 else ("win_warm" if r < 0.55 else "glass_dark")
                B.rbox("pod_" + key, M[key], f.rect(s_a, s_b, -40.0, -34.0), za + 60.0, zb, shadow=False)
                if i:
                    B.rbox("pod_fin", M["white"], f.rect(s_a - 4.0, s_a + 4.0, -34.0, 6.0), za + 60.0, zb)
        za = zb
    # terrace deck edge: white fascia with a teal line
    B.rbox("pod_deckedge", M["white"], f.rect(f.a0 - 20.0, f.a1 + 20.0, -20.0, 20.0), ZT - DECK_T - 60.0, ZT - 1.0)
    B.rbox("pod_neon_teal", M["neon_teal"], f.rect(f.a0 - 23.0, f.a1 + 23.0, 20.0, 23.0), ZT - 40.0, ZT - 34.0,
           shadow=False)


def inside_poly(x, y, poly):
    """Even-odd test: is (x, y) inside the closed polygon?"""
    hit = False
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            hit = not hit
    return hit


def rect_hits(rect, polys, step=50.0):
    """Does the rectangle touch any of the polygons? (Their vertices inside it, or a 50 cm grid of it inside one.)"""
    x0, x1, y0, y1 = rect
    for poly in polys:
        bx0, bx1, by0, by1 = poly_bounds(poly)
        if x1 < bx0 or bx1 < x0 or y1 < by0 or by1 < y0:
            continue
        if any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in poly):
            return True
        nx, ny = max(1, int((x1 - x0) / step)), max(1, int((y1 - y0) / step))
        for i in range(nx + 1):
            for j in range(ny + 1):
                if inside_poly(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, poly):
                    return True
    return False


def poly_x_spans(poly, y):
    """The x intervals where the horizontal line at y runs inside the closed polygon (even-odd)."""
    xs = []
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        if (ay > y) != (by > y):
            xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def open_runs(x0, x1, y0, y1, polys, rects, gap):
    """The parts of the strip x0..x1, y0..y1 that stay at least `gap` clear of every polygon and rectangle (the
    polygons are sampled along both long edges and the centre line of the strip)."""
    cut = []
    for poly in polys:
        for y in (y0 - gap, (y0 + y1) / 2, y1 + gap):
            cut += [(a - gap, b + gap) for a, b in poly_x_spans(poly, y)]
    for r in rects:
        if r[2] < y1 + gap and y0 - gap < r[3]:
            cut.append((r[0] - gap, r[1] + gap))
    runs, s = [], x0
    for a, b in sorted(cut):
        if b <= s:
            continue
        if a > s:
            runs.append((s, min(a, x1)))
        s = max(s, b)
        if s >= x1:
            break
    if s < x1:
        runs.append((s, x1))
    return [(a, b) for a, b in runs if b - a > 40.0]


def find_landing(r1, side, s_pref, keep, taken):
    """Where along the podium side to leave the catwalk gap: the spot nearest s_pref (the tower's own position along
    that side) whose landing zone (the gap plus 1 m each side, LAND_D deep) stays clear of every tower and of the
    other landings, at least 3 m from each corner. Returns (s, zone) or (None, None)."""
    f = Face(side, r1)
    lo, hi = f.a0 + 300.0 + LAND_W / 2, f.a1 - 300.0 - LAND_W / 2
    s0 = max(lo, min(hi, s_pref))
    boxes = [[(t[0], t[2]), (t[1], t[2]), (t[1], t[3]), (t[0], t[3])] for t in taken]
    for s in sorted([s0] + [lo + 50.0 * i for i in range(int((hi - lo) // 50.0) + 1)], key=lambda v: abs(v - s0)):
        zone = f.rect(s - LAND_W / 2 - 100.0, s + LAND_W / 2 + 100.0, -LAND_D, 0.0)
        if not rect_hits(zone, keep) and not rect_hits(zone, boxes):
            return s, zone
    return None, None


def rects_hit(a, b):
    """Do the plan rectangles a and b overlap (edges touching is clear)?"""
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def build_rooftop_lounge(B, M, r1, towers, furniture, landings):
    """The rooftop lounge above the hidden garage (job 306, NW block only): a bar with stools, lounge sofas,
    a pergola with festoon lights and planters, on the N strip of the catwalk terrace behind the glass parapet.
    The strip is picked as the longest clear run along the N face, 3 m inside the balustrade, kept 3 m clear
    of every tower, planter, bench and catwalk landing zone; when no 20 m run is free the lounge is skipped."""
    y1 = r1[3] - 300.0
    y0 = y1 - 1100.0
    zones = [z for _sd, _s, z in landings]
    runs = open_runs(r1[0] + 400.0, r1[1] - 400.0, y0, y1, towers, furniture + zones, 300.0)
    runs = [run for run in runs if run[1] - run[0] >= 2000.0]
    if not runs:
        log("NW rooftop lounge: no 20 m clear run on the N terrace strip; skipped")
        return
    a, b = max(runs, key=lambda run: run[1] - run[0])
    cx = (a + b) / 2
    cy = (y0 + y1) / 2
    # bar counter along the strip with a teal light line, six stools in front of it
    B.box("ter_lounge_bar", M["white"], cx - 450.0, cx + 450.0, cy - 60.0, cy + 60.0, ZT, ZT + 108.0)
    B.box("ter_lounge_bartop", M["graphite"], cx - 460.0, cx + 460.0, cy - 70.0, cy + 70.0, ZT + 108.0,
          ZT + 114.0)
    B.box("ter_lounge_barneon", M["neon_teal"], cx - 450.0, cx + 450.0, cy + 60.0, cy + 63.0, ZT + 40.0,
          ZT + 46.0, shadow=False)
    for i in range(6):
        sx = cx - 375.0 + 150.0 * i
        B.cyl("ter_lounge_stool", M["steel"], sx, cy + 150.0, ZT, ZT + 62.0, 22.0)
        B.cyl("ter_lounge_stoolseat", M["graphite"], sx, cy + 150.0, ZT + 62.0, ZT + 72.0, 26.0)
    # two lounge sofas with low marble tables facing the view (north, over the parapet)
    for ox in (-650.0, 650.0):
        B.box("ter_lounge_sofa", M["graphite"], cx + ox - 160.0, cx + ox + 160.0, cy - 320.0, cy - 200.0, ZT,
              ZT + 45.0)
        B.box("ter_lounge_sofaback", M["graphite"], cx + ox - 160.0, cx + ox + 160.0, cy - 340.0, cy - 320.0,
              ZT, ZT + 85.0)
        B.box("ter_lounge_cushion", M["canvas"], cx + ox - 150.0, cx + ox + 150.0, cy - 315.0, cy - 205.0,
              ZT + 45.0, ZT + 55.0)
        B.cyl("ter_lounge_table", M["marble"], cx + ox, cy - 110.0, ZT, ZT + 40.0, 45.0)
    # pergola over the bar: four posts, five slats, festoon lamps strung between the posts
    for px in (cx - 450.0, cx + 450.0):
        for py in (cy - 250.0, cy + 250.0):
            B.box("ter_lounge_post", M["white"], px - 12.0, px + 12.0, py - 12.0, py + 12.0, ZT, ZT + 280.0)
    for i in range(5):
        py = cy - 250.0 + 125.0 * i
        B.box("ter_lounge_slat", M["white"], cx - 470.0, cx + 470.0, py - 10.0, py + 10.0, ZT + 280.0,
              ZT + 296.0)
    for i in range(9):
        sx = cx - 450.0 + 112.5 * i
        B.sphere("ter_lounge_festoon", M["neon_gold"], sx, cy, ZT + 262.0, 5.0, shadow=False)
    # a planter with a palm at each end of the lounge
    for px in (a + 150.0, b - 150.0):
        soil = planter(B, M, "ter_lounge_planter", (px - 90.0, px + 90.0, cy - 90.0, cy + 90.0), ZT, 75.0)
        B.mesh("ter_lounge_palm", PALM, px, cy, soil, (px * 0.37 + cy * 0.11) % 360.0, 0.55)
        B.mesh("ter_lounge_shrub", SHRUB, px + 45.0, cy + 35.0, soil, (px * 3.0 + cy) % 360.0, 0.8)
    furniture += [(cx - 470.0, cx + 470.0, cy - 350.0, cy + 250.0), (a, a + 300.0, cy - 90.0, cy + 90.0),
                  (b - 300.0, b, cy - 90.0, cy + 90.0)]
    stat("rooftop_lounge")
    log("NW rooftop lounge above the hidden garage: bar, 6 stools, 2 sofas, pergola, x %.0f..%.0f" % (a, b))


def build_terrace(B, M, r1, name, towers, landings):
    """The catwalk terrace on the podium roof: pavers (top exactly ZT), teal light lines, a glass balustrade with a
    6 m landing gap per tower, planters with palms, shrubs and benches, all kept off the towers and out of each
    landing zone. On NW (job 306) a rooftop lounge stands on the N strip above the hidden garage."""
    B.rbox("ter_deck", M["white"], grow(r1, -20.0), ZT - DECK_T, ZT - 3.0)
    B.rbox("ter_pavers", M["pavers"], grow(r1, -20.0), ZT - 3.0, ZT)
    # balustrade round the edge, with the landing gaps left open
    for side in ("N", "E", "S", "W"):
        f = Face(side, grow(r1, -40.0))
        cuts = sorted((s - LAND_W / 2, s + LAND_W / 2) for sd, s, _z in landings if sd == side)
        s = f.a0
        for a, b in cuts + [(f.a1, f.a1)]:
            if a - s > 10.0:
                B.rbox("ter_rail", M["railglass"], f.rect(s, a, -1.0, 1.0), ZT, ZT + RAIL_H, shadow=False)
                B.rbox("ter_railcap", M["steel"], f.rect(s, a, -3.0, 3.0), ZT + RAIL_H, ZT + RAIL_H + 5.0)
            if b > a:
                # the landing: two white bollards with a light ring and a glowing threshold
                for ss in (a + 15.0, b - 15.0):
                    x, y = f.pt(ss, 0.0)
                    B.cyl("ter_bollard", M["white"], x, y, ZT, ZT + 100.0, 12.0)
                    B.cyl("ter_bollard_neon", M["neon_teal"], x, y, ZT + 80.0, ZT + 86.0, 12.6, shadow=False)
                B.rbox("ter_threshold", M["neon_teal"], f.rect(a + 30.0, b - 30.0, -24.0, -16.0), ZT, ZT + 0.5,
                       shadow=False)
            s = b
    # planters with palms and a bench on a 11 m grid, kept 2.5 m off the towers and out of the landing zones
    keep = [offset_poly(o, 250.0) for o in towers]
    zones = [[(z[0], z[2]), (z[1], z[2]), (z[1], z[3]), (z[0], z[3])] for _sd, _s, z in landings]
    inner = grow(r1, -150.0)
    n_pl = 0
    furniture = []                       # planters and benches, which the light lines stop short of
    if name == "NW":
        # job 306's rooftop lounge goes first, so the planter grid keeps clear of it (the spot check below
        # tests furniture); its footprint joins furniture so the light lines stop short of it too
        build_rooftop_lounge(B, M, r1, towers, furniture, landings)
    gx = r1[0] + 300.0
    while gx < r1[1] - 300.0:
        gy = r1[2] + 300.0
        while gy < r1[3] - 300.0:
            spot = (gx - 210.0, gx + 310.0, gy - 210.0, gy + 210.0)       # planter, its fronds' reach and the bench
            if spot[1] < inner[1] and not rect_hits(spot, keep) and not rect_hits(spot, zones) \
                    and not any(rects_hit(spot, r) for r in furniture):
                soil = planter(B, M, "ter_planter", (gx - 90.0, gx + 90.0, gy - 90.0, gy + 90.0), ZT, 75.0)
                B.mesh("ter_palm", PALM, gx, gy, soil, (gx * 0.37 + gy * 0.11) % 360.0,
                       0.55 + ((gx + gy) % 7.0) * 0.025)
                for dx, dy in ((-45.0, -45.0), (45.0, 35.0), (-35.0, 50.0)):
                    B.mesh("ter_shrub", SHRUB, gx + dx, gy + dy, soil, (dx * 3.0 + gy) % 360.0, 0.8)
                B.cyl("ter_uplight", M["neon_gold"], gx + 55.0, gy - 55.0, soil, soil + 4.0, 5.0, shadow=False)
                B.box("ter_bench", M["white"], gx + 120.0, gx + 300.0, gy - 25.0, gy + 25.0, ZT, ZT + 42.0)
                B.box("ter_bench_seat", M["graphite"], gx + 124.0, gx + 296.0, gy - 22.0, gy + 22.0, ZT + 42.0,
                      ZT + 46.0)
                furniture += [(gx - 90.0, gx + 90.0, gy - 90.0, gy + 90.0),
                              (gx + 120.0, gx + 300.0, gy - 25.0, gy + 25.0)]
                n_pl += 1
            gy += 1100.0
        gx += 1100.0
    # light lines across the paving, 0.5 cm proud of it, stopping 30 cm short of each tower (its outermost outline:
    # balconies, fins or ribbons) and of the planters and benches, as a set-in light line would
    n_ln = 0
    for k in range(1, 6):
        y = r1[2] + (r1[3] - r1[2]) * k / 6.0
        for xa, xb in open_runs(r1[0] + 80.0, r1[1] - 80.0, y - 2.0, y + 2.0, towers, furniture, 30.0):
            B.box("ter_neon_teal", M["neon_teal"], xa, xb, y - 2.0, y + 2.0, ZT, ZT + 0.5, shadow=False)
            n_ln += 1
    log("%s terrace: %d planters with palms and benches, %d landing gaps, %d light-line runs" % (
        name, n_pl, len(landings), n_ln))


def build_forecourt(B, M, block, r1, gz, lobbies):
    """Pavers between the block line and the glass, and low grey planters with shrubs either side of each lobby
    canopy (no palms: the forecourt is 3 m deep and fronds would reach the glass). The pavers run right to the block
    line, where job 42's sidewalk, base course or promenade ends, and their top is flush with that paving (job 42's
    sidewalk top is its lot top + 0.5), so no groove or lip shows along the seam."""
    bx = block
    z0, z1 = gz, gz + 0.5
    B.box("court_pavers", M["pavers"], bx[0], bx[1], bx[2], r1[2], z0, z1)                 # S strip
    B.box("court_pavers", M["pavers"], bx[0], bx[1], r1[3], bx[3], z0, z1)                 # N strip
    B.box("court_pavers", M["pavers"], bx[0], r1[0], r1[2], r1[3], z0, z1)                 # W strip
    B.box("court_pavers", M["pavers"], r1[1], bx[1], r1[2], r1[3], z0, z1)                 # E strip
    for fname, c0, c1 in lobbies:
        f = Face(fname, r1)
        for s in (c0 - 200.0, c1 + 200.0):
            soil = planter(B, M, "court_planter", f.rect(s - 120.0, s + 120.0, 90.0, 190.0), z1, 55.0)
            for k in range(3):
                x, y = f.pt(s - 70.0 + 70.0 * k, 140.0)
                B.mesh("court_shrub", SHRUB, x, y, soil, 120.0 * k + s * 0.1, 0.7)


# ------------------------------------------------------------------ the blocks
def _num(v):
    """v as a finite float, or None (for null, text, booleans, NaN and the like)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    v = float(v)
    return v if math.isfinite(v) else None


def read_blocks(path):
    """Read and check job 42's blocks json. Everything that could be wrong with it is found here, before run()
    destroys the old bxet_ actors: a missing file, bad JSON, a block or the canal corridor without four numbers
    stops the run with the old district still standing; a bad driveway entry is logged as it stands and dropped."""
    if not os.path.exists(path):
        raise RuntimeError("bayx_east_blocks.json not found next to this script: job 42 (bayx_east_streets) must "
                           "run first and write it")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise RuntimeError("bayx_east_blocks.json is not a JSON object")
    raw = data.get("blocks")
    if not isinstance(raw, list) or not raw:
        raise RuntimeError("bayx_east_blocks.json holds no blocks")
    blocks = []
    for b in raw:
        if not isinstance(b, dict) or not isinstance(b.get("name"), str) \
                or any(_num(b.get(k)) is None for k in ("x0", "x1", "y0", "y1")):
            raise RuntimeError("bayx_east_blocks.json has a block without a name and four numbers: %r" % (b,))
        if b.get("z") is not None and _num(b.get("z")) is None:
            raise RuntimeError("bayx_east_blocks.json block %s has a lot top that is not a number: %r"
                               % (b["name"], b.get("z")))
        blocks.append(b)
    blocks.sort(key=lambda b: b["name"])
    globe = data.get("globe_block")
    canal = data.get("canal")
    canal = canal.get("corridor") if isinstance(canal, dict) else None
    if canal is not None:
        if not isinstance(canal, list) or len(canal) != 4 or any(_num(v) is None for v in canal):
            raise RuntimeError("bayx_east_blocks.json canal corridor is not four numbers: %r" % (canal,))
        canal = [float(v) for v in canal]
    DRIVEWAYS[:] = []
    drives = data.get("driveways")
    if drives is not None and not isinstance(drives, list):
        log("the json's driveways is not a list and is ignored: %r" % (drives,))
        drives = None
    for d in drives or []:
        ok = isinstance(d, dict) and isinstance(d.get("block"), str)
        vals = [_num(d.get(k)) for k in ("x0", "x1", "kerb_y")] if ok else [None]
        if ok and None not in vals and vals[1] > vals[0]:
            DRIVEWAYS.append({"block": d["block"], "street": d.get("street"), "x0": vals[0], "x1": vals[1],
                              "kerb_y": vals[2]})
        else:
            log("a driveway entry in the json is malformed and is ignored: %r" % (d,))
    log("blocks json: %d blocks %s; globe block %s (job 69); canal corridor %s (job 71); driveways %s" % (
        len(blocks), [b["name"] for b in blocks], globe, canal,
        ["%s %s x %.0f..%.0f" % (d["block"], d["street"], d["x0"], d["x1"]) for d in DRIVEWAYS] or "none"))
    return blocks, globe, canal


_IGNORE = []


def hidden_actors():
    """Our own actors, and every actor whose meshes are all hidden (job 42 hides the old pad towers)."""
    out = []
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            out.append(a)
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_ground(x, y, z_from, z_to):
    """Top of the visible ground at x, y between z_from and z_to (skips own, hidden, HLOD and landscape proxies)."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(_IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("Landscape")):
            ignore.append(a)
            continue
        return t[5].z
    return None


def measure_ground(r, json_z):
    """The lot top under the podium: 3 x 3 traces from 30 m above job 42's lot top; None (and why) when the ground
    is missing, wet or uneven."""
    ref = float(json_z) if json_z is not None else -3720.0
    if PLAN_ONLY:
        return ref, "plan: lot top z %.1f from the json" % ref
    zs = []
    for i in range(3):
        for j in range(3):
            x = r[0] + (r[1] - r[0]) * (0.1 + 0.4 * i)
            y = r[2] + (r[3] - r[2]) * (0.1 + 0.4 * j)
            zs.append(trace_ground(x, y, ref + 3000.0, ref - 600.0))
    if any(z is None for z in zs):
        return None, "no ground under %d of 9 traces" % sum(1 for z in zs if z is None)
    lo, hi = min(zs), max(zs)
    if lo < WATER_Z + 5.0:
        return None, "ground at z %.1f is at the water" % lo
    if hi - lo > GROUND_SPREAD:
        return None, "ground spread %.1f cm (z %.1f..%.1f): something stands on the lot" % (hi - lo, lo, hi)
    if abs(hi - ref) > 20.0:
        log("  note: traced lot top z %.1f differs from the json's %.1f by %.1f cm; building on the trace"
            % (hi, ref, hi - ref))
    return hi, "lot top z %.1f (9 traces, spread %.1f cm)" % (hi, hi - lo)


class PlanClear:
    """Plan-mode stand-in for city_clear.Clearance: everything is clear, claims are recorded."""
    skipped = 0

    def __init__(self):
        self.claims = []

    def is_clear(self, *a, **k):
        return True

    def claim(self, *a):
        self.claims.append(a)


def garage_lane(name, block, face):
    """Job 42's kerb crossover for this block's garage face, as (x0, x1) along it, or None. A crossover belongs to
    the N face when its kerb lies north of the block, to the S face when south (job 42's driveways are on the
    east-west streets)."""
    for d in DRIVEWAYS:                                  # checked in read_blocks: block, x0 < x1, kerb_y all valid
        if d["block"] != name:
            continue
        side = "N" if d["kerb_y"] >= block[3] else ("S" if d["kerb_y"] <= block[2] else None)
        if side == face:
            return d["x0"], d["x1"]
    return None


def place_tower(t, r1):
    cx = r1[0] + (r1[1] - r1[0]) * t["fx"]
    cy = r1[2] + (r1[3] - r1[2]) * t["fy"]
    return cx, cy


def build_block(B, clear, M, blk, globe, canal):
    name = str(blk.get("name"))
    block = (float(blk["x0"]), float(blk["x1"]), float(blk["y0"]), float(blk["y1"]))
    if name == globe:
        log("%s: skipped, it is the globe block (job 69)" % name)
        return
    if canal and block[2] < canal[3] and canal[2] < block[3]:
        log("%s: skipped, it overlaps the canal corridor (job 71)" % name)
        return
    cfg = BLOCKS.get(name)
    if cfg is None:
        log("%s: no plan for a block of that name (job 42 changed its layout?); skipped" % name)
        return
    r1 = grow(block, -INSET)
    gz, why = measure_ground(r1, blk.get("z"))
    if gz is None:
        log("%s: skipped, %s" % (name, why))
        return
    if ZT - DECK_T - (gz + H1) < 2 * 380.0:
        log("%s: skipped, the lot top z %.1f leaves %.0f cm for the podium's upper floors (needs 760)" % (
            name, gz, ZT - DECK_T - (gz + H1)))
        return
    log("%s: block %.0f..%.0f x %.0f..%.0f (%.0f x %.0f m), %s; podium 3 m inside the block line" % (
        name, block[0], block[1], block[2], block[3], (block[1] - block[0]) / 100, (block[3] - block[2]) / 100, why))
    # towers: outlines at every floor, inside the podium (1.5 m margin) and clear of each other
    plans = []
    for t in cfg["towers"]:
        cx, cy = place_tower(t, r1)
        outer = tower_outer(t["kind"], cx, cy, t, ZT)
        bx = [poly_bounds(o) for _z, o in outer]
        bb = (min(b[0] for b in bx), max(b[1] for b in bx), min(b[2] for b in bx), max(b[3] for b in bx))
        inside = bb[0] >= r1[0] + 150.0 and bb[1] <= r1[1] - 150.0 and bb[2] >= r1[2] + 150.0 and bb[3] <= r1[3] - 150.0
        plans.append((t, cx, cy, outer, bb, inside))
        if not inside:
            log("%s: tower %s overhangs the podium (outline %.0f..%.0f x %.0f..%.0f, podium %.0f..%.0f x %.0f..%.0f);"
                " skipped" % (name, t["name"], bb[0], bb[1], bb[2], bb[3], r1[0], r1[1], r1[2], r1[3]))
    for i in range(len(plans)):
        for j in range(i + 1, len(plans)):
            if not (plans[i][5] and plans[j][5]):
                continue
            gap = tower_gap(plans[i][3], plans[j][3])
            if gap < MIN_GAP:
                log("%s: towers %s and %s come within %.0f cm; the second is skipped" % (
                    name, plans[i][0]["name"], plans[j][0]["name"], gap))
                plans[j] = plans[j][:5] + (False,)
            else:
                log("%s: towers %s and %s at least %.1f m apart at every height" % (
                    name, plans[i][0]["name"], plans[j][0]["name"], gap / 100))
    # the podium must be clear (job 42's lot pad is a surface; its lamps and trees stand on the sidewalks outside)
    lot = grow(r1, INSET - 20.0)                        # podium and forecourt, 20 cm inside the block line
    if not clear.is_clear(lot[0], lot[1], lot[2], lot[3], gz + 3.0, ZT + 300.0, margin=10.0, what="%s podium" % name):
        log("%s: skipped, the podium footprint is not clear" % name)
        return
    built = []
    for t, cx, cy, outer, bb, inside in plans:
        if not inside:
            continue
        top = tower_top(t["kind"], t, ZT)
        if not clear.is_clear(bb[0] - 30.0, bb[1] + 30.0, bb[2] - 30.0, bb[3] + 30.0, ZT + 300.0, top,
                              what="%s tower %s" % (name, t["name"])):
            continue
        built.append((t, cx, cy, outer, bb, top))
    frontage, lobbies = build_podium(B, M, r1, gz, name, cfg["faces"], cfg.get("garage_face"),
                                     garage_lane(name, block, cfg.get("garage_face")))
    build_forecourt(B, M, block, r1, gz, lobbies)
    clear.claim(lot[0], lot[1], lot[2], lot[3], gz, ZT + 300.0)
    stat("podiums")
    # catwalk landing gaps: on each tower's landing side, as near the tower's own position along it as keeps the
    # landing zone clear of every tower (grown 1 m) and of the other landings
    keep = [offset_poly(outer[0][1], 100.0) for _t, _cx, _cy, outer, _bb, _top in built]
    landings = []
    for t, cx, cy, outer, bb, top in built:
        side = t["land"]
        s_c, zone = find_landing(r1, side, cx if side in ("N", "S") else cy, keep, [z for _sd, _s, z in landings])
        if s_c is None:
            log("%s: no clear spot for %s's catwalk landing on the %s side; none left" % (name, t["name"], side))
            continue
        landings.append((side, s_c, zone))
        x, y = Face(side, r1).pt(s_c, -40.0)
        LANDINGS.append((name, t["name"], side, x, y, ZT))
        log("%s: catwalk landing for %s: terrace gap on the %s side, centre x %.0f y %.0f, deck top z %.1f "
            "(NEON_SLAB_Z + 1500), %.0f m wide, a %.0f x %.0f m zone kept clear behind it" % (
                name, t["name"], side, x, y, ZT, LAND_W / 100, (LAND_W + 200.0) / 100, LAND_D / 100))
    base_outlines = [outer[0][1] for _t, _cx, _cy, outer, _bb, _top in built]
    build_terrace(B, M, r1, name, base_outlines, landings)
    for t, cx, cy, outer, bb, top in built:
        if t["kind"] == "sail":
            z_top = build_sail(B, M, cx, cy, t, ZT)
        elif t["kind"] == "apart":
            z_top = build_apart(B, M, cx, cy, t, ZT)
        else:
            z_top = build_spiral(B, M, cx, cy, t, ZT)
        clear.claim(bb[0] - 30.0, bb[1] + 30.0, bb[2] - 30.0, bb[3] + 30.0, ZT, z_top)
        stat("towers")
        floors = t["floors"]
        fh = t.get("fh", 310.0)
        log("%s: %s (%s), %d floors of %.2f m, centre %.0f,%.0f, %.0f m from the lot to the top" % (
            name, t["name"], {"sail": "sail tower", "apart": "apartment tower", "spiral": "spiral landmark"}[t["kind"]],
            floors, fh / 100, cx, cy, (z_top - gz) / 100))
    log("%s: ground-floor frontage by use (m): %s" % (
        name, ", ".join("%s %.0f" % (k, v / 100) for k, v in sorted(frontage.items()))))
    for k, v in frontage.items():
        stat("frontage_" + k, int(v))


# ------------------------------------------------------------------ run
def run():
    blocks_path = BLOCKS_JSON
    if PLAN_ONLY and len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
        blocks_path = sys.argv[1]
    # read and check the json, and load or make the materials, before anything is destroyed: if either fails, the
    # run stops here with the old district still standing
    blocks, globe, canal = read_blocks(blocks_path)
    M = make_materials()
    if not PLAN_ONLY:
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
        gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
        for a in gone:
            eas.destroy_actor(a)
        log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    if PLAN_ONLY:
        clear = PlanClear()
    else:
        clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
        _IGNORE[:] = hidden_actors()
        log("ground traces skip %d actors (own and hidden)" % len(_IGNORE))
    log("terrace (catwalk) height: z %.1f = NEON_SLAB_Z %.1f + 1500" % (ZT, DP.NEON_SLAB_Z))
    B = Batch()
    for blk in blocks:
        try:
            build_block(B, clear, M, blk, globe, canal)
        except Exception as e:  # noqa: BLE001
            log("FAILED on block %s: %s\n%s" % (blk.get("name"), e, traceback.format_exc()[-1500:]))
    B.flush()
    log("built: %s; %d sign texts" % (", ".join("%s %d" % kv for kv in sorted(STATS.items())
                                                if not kv[0].startswith("frontage_")) or "nothing", MADE["texts"]))
    log("catwalk landings for job 70 (block, tower, side, x, y, z): %s" % "; ".join(
        "%s %s %s %.0f %.0f %.0f" % q for q in LANDINGS))
    log("skipped %d spots that were not clear" % clear.skipped)
    if PLAN_ONLY:
        lots = [(float(b["x0"]), float(b["x1"]), float(b["y0"]), float(b["y1"])) for b in blocks
                if str(b.get("name")) in BLOCKS and b.get("name") != globe]
        out = [bx for bx in B.boxes if not any(bx[1] >= r[0] - 0.5 and bx[2] <= r[1] + 0.5 and bx[3] >= r[2] - 0.5
                                              and bx[4] <= r[3] + 0.5 for r in lots)]
        low = [bx for bx in B.boxes if bx[5] < -3720.0 - 0.5]
        log("plan check: %d of %d pieces reach past a block line %s; %d reach under the lot top %s" % (
            len(out), len(B.boxes), sorted(set(b[0] for b in out))[:12], len(low), sorted(set(b[0] for b in low))[:12]))
    uses = {k[len("frontage_"):]: v for k, v in STATS.items() if k.startswith("frontage_")}
    tot = float(sum(uses.values())) or 1.0
    log("ground-floor frontage shares: %s, plus %d rooftop pool club; district_plan.THEMES['neon'] asks %s" % (
        ", ".join("%s %.0f%%" % (k, 100 * v / tot) for k, v in sorted(uses.items())), STATS.get("pool_club", 0),
        ", ".join("%s %.0f%%" % (k, 100 * v) for k, v in sorted(DP.THEMES["neon"].items()))))
    return B


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
if not PLAN_ONLY:
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L))
    except Exception:  # noqa: BLE001
        pass
