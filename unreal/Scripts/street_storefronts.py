"""Job 18 street_storefronts: the Paseo storefront podium, x -7330, facing +x onto the promenade.

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the
world." Ground-level look: his street photos (an upscale downtown promenade at dusk): art-deco cream stone and bronze,
tall glowing shop glass, illuminated signs and a little neon, canopies, balconies, rooftop terraces with wood pergolas
and hanging rattan lanterns, a curved corner tower with a canopy.

Run in the live editor (it never saves; whoever reviews the result saves, new assets included):
    py "Scripts/street_storefronts.py"
Safe to run again: it destroys every shopx_* actor first, then rebuilds. It touches nothing else.

What it builds (cm, z up; ground G -3800; front line x -7330; depth 25 m to x -9830, so job 16's towers keep their
25 m behind it). Along every `paseo` block of city_plan.py (A-N2 .. A-S3), three frontages per block, with the cross
streets left open between blocks. 3-4 storeys (ground 450 + 380 per upper storey: 1210 or 1590 cm, inside
PODIUM_STOREFRONT_H). Every frontage is its own design:
  tower     curved corner tower: fluted drum, curved black canopy, lantern + pergola crown, then a deco wing
  wave      art-deco: cream stone, wave relief spandrels, bronze framed windows, fluted pilasters, rooftop terrace
  glass     double-height shop glass, timber slat pergola over the door, hanging planters, rooftop terrace
  louvre    stone piers, bronze louvres over glowing upper floors, sconces, letters on the stone band
  lattice   back-lit gold lattice screen with a plaque, brass framed jewel-case windows
  gold      vertical gold fins in front of a warm wash, big lit name plate
  neon      cream plaster, arched glowing windows, a balcony, neon bands on the parapet, rooftop terrace
  heritage  painted plaster, tall timber windows, a balcony, pitched awnings, a hanging lantern, dentil cornice
  arcade    a lit through-passage with shop windows either side and a bridge over it (no name)
Shop windows are real: translucent glass in front of an emissive back panel (generated PNG with shelf, bottle, book,
pendant-light and counter silhouettes) so they read as lit rooms; the last 25 m is not opened. Signs are generated
text PNGs on lit sign boxes. All names are invented.

Look is generated, not copied: no photo is used; the textures are made here. Repeated parts are instanced (one
InstancedStaticMeshComponent per mesh+material), plus small shadowless warm lights (interior points, soffit spots).

Round 3 (photoreal pass): every shopfront has a real entrance (glazed door pair with stiles, a deep bottom rail with a
brushed kick plate, ladder pulls on standoffs, bronze threshold, stone step onto the promenade) and a transom line at
door-head height; glazing has pressure caps on the mullions; shops have a ceiling, lined side walls and a back wall
that runs to the floor; the stall riser is a real shallow riser, so the shop floor reads through the glass. Canopies
have a timber soffit lining with recessed downlights (trim ring + lens) and real spot lights; fabric awnings have
thickness, a sagging profile, folding arms and a scalloped valance; sign names are channel letters (a lit face on a
stack of dark returns). Each shop has its own door/frame paint and interior colour from a small coherent palette.

Speed: materials are instances of five parent materials. The parents compile once and are tagged with MAT_VER, so a
re-run reuses them and only sets instance parameters (no shader compiles). SHOPX_REMAT=1 rebuilds the parents.
Each run logs its phase timings.

Label prefix shopx_, folder City/Storefronts, assets /Game/City/Storefronts (parents, MI/ instances, Textures/). PNGs
are written to <project>/SourceArt/Storefronts and cached (SHOPX_REGEN=1 remakes them). Sign names are
TextRenderActors on lit plates. Dev aid: SHOPX_ONLY="A-N2,A-S1" builds only those blocks.
"""
import importlib
import math
import os
import random
import struct
import sys
import time
import traceback
import zlib

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
for _p in (os.path.join(PROJECT, "Scripts"), HERE):
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)
import city_plan as CP  # noqa: E402
importlib.reload(CP)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
LOG = []
P = "shopx_"
FOLDER = "City/Storefronts"
GAME = "/Game/City/Storefronts"
TEXD = GAME + "/Textures"
SRC = os.path.join(PROJECT, "SourceArt", "Storefronts")
CUBE, CYL, PLANE, SPHERE = ("/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane",
                            "/Engine/BasicShapes/Sphere")

G = CP.G
F = CP.PASEO_FRONT_X            # -7330: the building line
BACK = F - 2500.0               # 25 m deep; the towers (job 16) own everything behind
CORE_FRONT = F - 630.0          # front face of the solid core; shop interiors are the 6 m in front of it
PANEL = CORE_FRONT + 10.0       # emissive back panels
GLASSX = F - 15.0
GH, UH = 450.0, 380.0           # ground storey, upper storey


def floor_z(k):
    return G + (0.0 if k == 0 else GH + UH * (k - 1))


def height(nst):
    return GH + UH * (nst - 1)


# ------------------------------------------------------------------ the frontages (low y first within each block)
# (style, name, width, storeys, options)
LAYOUT = {
    "A-S3": [("tower", "MERIDIAN HALL", 1600, 4, dict(end="lo", wall="stone")),
             ("glass", "LANTERN HOUSE", 3400, 3, dict(wall="sand", terrace=True)),
             ("louvre", "KESTREL & CO", 4000, 4, dict(wall="stone"))],
    "A-S2": [("neon", "VELVET HOUR", 3000, 3, dict(wall="pale", terrace=True)),
             ("gold", "SOLENNE", 2800, 4, dict(wall="black_stone")),
             ("heritage", "HALCYON COFFEE", 3200, 3, dict(wall="plaster_sage", awning="awning_green", stripe="awning_cream"))],
    "A-S1": [("wave", "BRASA & VINO", 3400, 3, dict(wall="stone", terrace=True)),
             ("lattice", "ORO ATELIER", 2400, 4, dict(wall="sand")),
             ("tower", "MARISOL", 3200, 4, dict(end="hi", wall="sand"))],
    "A-N1": [("tower", "NORDEN GOODS", 3000, 4, dict(end="lo", wall="pale")),
             ("glass", "CASA MARIPOSA", 3200, 3, dict(wall="stone", terrace=True)),
             ("wave", "VELLUM", 2800, 4, dict(wall="sand", terrace=True))],
    "A-N2": [("heritage", "ARBOR BAKEHOUSE", 3000, 3, dict(wall="plaster_navy", awning="awning_terra")),
             ("louvre", "SAFFRON ROW", 3600, 4, dict(wall="pale")),
             ("arcade", None, 2400, 3, dict(wall="stone"))],
}
# sign: (texture style, letter rgb, plate rgb)
SIGNS = {
    "MERIDIAN HALL": ("plate", (255, 240, 215), (14, 14, 16)),
    "LANTERN HOUSE": ("plate", (236, 192, 112), (10, 24, 20)),
    "KESTREL & CO": ("plate", (250, 246, 238), (16, 16, 18)),
    "VELVET HOUR": ("neon", (255, 70, 140), (8, 5, 10)),
    "SOLENNE": ("plate", (232, 190, 110), (8, 8, 9)),
    "HALCYON COFFEE": ("plate", (236, 192, 112), (30, 44, 38)),
    "BRASA & VINO": ("neon", (255, 150, 60), (12, 6, 5)),
    "ORO ATELIER": ("plate", (240, 200, 120), (10, 8, 6)),
    "MARISOL": ("neon", (90, 220, 255), (5, 8, 14)),
    "NORDEN GOODS": ("plate", (250, 246, 238), (18, 18, 20)),
    "CASA MARIPOSA": ("neon", (255, 110, 90), (14, 6, 8)),
    "VELLUM": ("plate", (236, 192, 112), (22, 14, 10)),
    "ARBOR BAKEHOUSE": ("plate", (246, 236, 210), (22, 34, 44)),
    "SAFFRON ROW": ("plate", (232, 190, 110), (14, 10, 8)),
}


def slug(s):
    return "".join(c.lower() if c.isalnum() else "_" for c in s).strip("_").replace("__", "_")


# ------------------------------------------------------------------ tiny PNG toolkit (no PIL needed)
class Img:
    def __init__(self, w, h, rgba=(0, 0, 0, 255)):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(rgba) * (w * h))

    def row(self, y, rgba):
        self.buf[y * self.w * 4:(y + 1) * self.w * 4] = bytes(rgba) * self.w

    def vgrad(self, y0, y1, c0, c1):
        for y in range(max(0, y0), min(self.h, y1)):
            t = (y - y0) / max(1, y1 - y0 - 1)
            self.row(y, tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(4)))

    def rect(self, x0, y0, x1, y1, col):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        if x1 <= x0:
            return
        cb = bytes(col)
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            self.buf[(y * self.w + x0) * 4:(y * self.w + x1) * 4] = cb * (x1 - x0)

    def disc(self, cx, cy, r, col):
        for y in range(max(0, int(cy - r)), min(self.h, int(cy + r) + 1)):
            dx = math.sqrt(max(0.0, r * r - (y - cy) ** 2))
            self.rect(cx - dx, y, cx + dx + 1, y + 1, col)

    def px(self, x, y, col, a=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            for k in range(3):
                self.buf[i + k] = int(self.buf[i + k] * (1 - a) + col[k] * a)
            self.buf[i + 3] = max(self.buf[i + 3], int(255 * a)) if a < 1 else 255

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.buf[y * self.w * 4:(y + 1) * self.w * 4]) for y in range(self.h))

        def chunk(t, d):
            c = struct.pack(">I", len(d)) + t + d
            return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0))
                    + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def make_stone(path):
    """1024 px tile = 240 cm: four 60 x 30 cm ashlar blocks across, eight courses, 1 cm joints, pale limestone,
    +-5% tone per block, fine grain (no blotches)."""
    rnd = random.Random(7)
    img = Img(1024, 1024, (172, 166, 152, 255))
    for r in range(8):
        off = 128 if r % 2 else 0
        for c in range(5):
            k = 1.0 + rnd.uniform(-0.05, 0.05)
            col = (min(255, int(206 * k)), min(255, int(200 * k)), min(255, int(185 * k)), 255)
            x0, y0 = c * 256 - off, r * 128
            for sh in (0, -1024):
                img.rect(x0 + 4 + sh, y0 + 4, x0 + 256 + sh, y0 + 128, col)
    buf = img.buf
    for _ in range(90000):
        i = (rnd.randrange(1024) * 1024 + rnd.randrange(1024)) * 4
        d = rnd.randint(-7, 7)
        for q in range(3):
            buf[i + q] = max(0, min(255, buf[i + q] + d))
    img.save(path)


def make_lattice(path):
    """Tiling diamond-lattice mask: gold bars and node discs opaque, the diamond openings transparent. One tile =
    one 40 cm diamond."""
    P, W = 512, 512
    rows = []
    for y in range(W):
        row = bytearray(P * 4)
        for x in range(P):
            d1, d2 = (x + y) % P, (x - y) % P
            bar = d1 < 22 or d1 > P - 22 or d2 < 22 or d2 > P - 22
            node = min((x - 0) ** 2 + (y - 0) ** 2, (x - P) ** 2 + (y - 0) ** 2, (x - 0) ** 2 + (y - P) ** 2,
                       (x - P) ** 2 + (y - P) ** 2, (x - 256) ** 2 + (y - 256) ** 2) < 34 * 34
            if bar or node:
                i = x * 4
                row[i:i + 4] = bytes((228, 182, 98, 255))
        rows.append(bytes(row))
    img = Img(P, W)
    img.buf = bytearray(b"".join(rows))
    img.save(path)


DARK = (38, 17, 8, 255)


def make_panel(path, kind):
    """Warm lit interior seen through shop glass: a glowing back wall with dark silhouettes."""
    if kind.startswith("upper") or kind == "blinds":
        img = Img(512, 256)
        img.vgrad(0, 256, (255, 200, 120, 255), (230, 140, 70, 255))
        img.rect(0, 0, 512, 22, (90, 50, 24, 255))
        for i in range(8):
            img.disc(32 + i * 64, 30, 9, (255, 245, 210, 255))
        if kind == "blinds":
            for y in range(46, 170, 11):
                img.rect(0, y, 512, y + 4, (120, 70, 36, 255))
            img.rect(0, 170, 512, 256, (160, 96, 50, 255))
        elif kind == "upper_dining":
            for i in range(5):
                x = 50 + i * 100
                img.rect(x - 1, 22, x + 1, 90, DARK)
                img.disc(x, 100, 20, (255, 235, 180, 255))
                img.rect(x - 34, 190, x + 34, 202, DARK)
                img.rect(x - 4, 202, x + 4, 256, DARK)
        else:
            img.rect(0, 40, 56, 256, (200, 120, 60, 255))      # curtain
            img.rect(456, 40, 512, 256, (200, 120, 60, 255))
            img.rect(150, 170, 360, 190, DARK)                  # sofa / table
            img.rect(160, 190, 172, 256, DARK)
            img.rect(338, 190, 350, 256, DARK)
            img.disc(420, 200, 26, (60, 40, 16, 255))           # plant
        img.save(path)
        return
    img = Img(512, 512)
    top, bot = {"restaurant": ((255, 170, 80, 255), (205, 105, 40, 255)), "boutique": ((255, 225, 170, 255), (240, 175, 110, 255)),
                "cafe": ((255, 190, 100, 255), (220, 130, 60, 255)), "library": ((250, 175, 90, 255), (190, 100, 40, 255)),
                "jewel": ((255, 238, 190, 255), (235, 185, 120, 255))}[kind]
    img.vgrad(0, 512, top, bot)
    img.rect(0, 0, 512, 40, (70, 38, 20, 255))
    rnd = random.Random(sum(ord(c) for c in kind))
    if kind == "restaurant":
        for i in range(6):
            x = 50 + i * 84
            img.rect(x - 1, 40, x + 1, 120 + (i % 2) * 30, DARK)
            img.disc(x, 135 + (i % 2) * 30, 16, (255, 238, 190, 255))
        for y in (240, 310, 380):
            img.rect(40, y, 470, y + 8, DARK)
            x = 52
            while x < 450:
                bw = rnd.randint(10, 18)
                img.rect(x, y - rnd.randint(30, 56), x + bw, y, DARK)
                x += bw + rnd.randint(4, 12)
        img.rect(0, 430, 512, 512, DARK)
        for i in range(5):
            img.disc(60 + i * 100, 420, 20, DARK)
    elif kind == "boutique":
        for x in range(30, 500, 110):
            img.rect(x, 80, x + 6, 420, DARK)
            for y in range(110, 330, 70):
                img.rect(x + 6, y, x + 80, y + 4, DARK)
                for k in range(4):
                    img.rect(x + 14 + k * 16, y + 4, x + 24 + k * 16, y + 4 + rnd.randint(40, 62), DARK)
        for x in (110, 260, 400):
            img.rect(x, 420, x + 70, 512, DARK)
        for i in range(4):
            img.disc(80 + i * 120, 70, 12, (255, 250, 230, 255))
    elif kind == "cafe":
        for i in range(4):
            x = 70 + i * 120
            img.rect(x - 1, 40, x + 1, 110, DARK)
            img.disc(x, 150, 38, (150, 80, 30, 255))
            img.disc(x, 150, 24, (255, 220, 150, 255))
        img.rect(0, 340, 512, 512, DARK)
        img.rect(60, 270, 200, 340, DARK)
        img.rect(260, 200, 470, 220, (255, 240, 200, 255))
        for k in range(5):
            img.rect(270 + k * 40, 225, 295 + k * 40, 330, DARK)
    elif kind == "library":
        for y in range(70, 480, 68):
            img.rect(10, y + 56, 502, y + 64, DARK)
            x = 14
            while x < 495:
                bw = rnd.randint(10, 22)
                img.rect(x, y + rnd.randint(0, 14), x + bw, y + 56, rnd.choice([DARK, (90, 36, 14, 255), (60, 26, 12, 255)]))
                x += bw + 2
        for i in range(3):
            img.disc(100 + i * 160, 50, 12, (255, 238, 190, 255))
    else:  # jewel
        for i in range(3):
            x = 30 + i * 160
            img.rect(x, 280, x + 130, 440, (255, 248, 225, 255))
            img.rect(x, 440, x + 130, 512, DARK)
            for k in range(6):
                img.disc(x + 15 + k * 20, 270 - rnd.randint(0, 20), 6, DARK)
        for i in range(5):
            img.disc(50 + i * 100, 70, 14, (255, 252, 235, 255))
    img.save(path)


def soft_rect(img, x0, y0, x1, y1, col, feather=10, strength=1.0):
    for y in range(max(0, int(y0 - feather)), min(img.h, int(y1 + feather) + 1)):
        for x in range(max(0, int(x0 - feather)), min(img.w, int(x1 + feather) + 1)):
            d = max(x0 - x, x - x1, y0 - y, y - y1, 0)
            a = (1.0 - min(1.0, d / feather)) * strength
            if a > 0:
                img.px(x, y, col, a)


def glow_blob(img, cx, cy, r, col, strength=1.0):
    for y in range(max(0, int(cy - r)), min(img.h, int(cy + r) + 1)):
        for x in range(max(0, int(cx - r)), min(img.w, int(cx + r) + 1)):
            d = math.hypot(x - cx, y - cy) / r
            if d < 1:
                img.px(x, y, col, ((1 - d) ** 2) * strength)


def make_plate(path, kind, v):
    """A soft, out-of-focus back wall of a shop (256 px, stretched, so it stays blurry): warm wall, glows, vague
    dark and bright shapes. The shelves, racks, counters and pendants in front of it are real boxes."""
    rnd = random.Random(sum(ord(c) for c in kind) * 31 + v)
    img = Img(256, 256)
    base = {"cafe": ((150, 80, 38), (205, 120, 58)), "rack": ((232, 176, 118), (205, 140, 84)), "gallery": ((236, 212, 170), (200, 160, 112)),
            "bar": ((92, 46, 22), (150, 78, 34)), "display": ((238, 204, 150), (214, 160, 100))}[kind]
    img.vgrad(0, 256, base[0] + (255,), base[1] + (255,))
    if kind == "cafe":
        for i in range(3):
            glow_blob(img, 40 + i * 80 + rnd.randint(-14, 14), 60 + rnd.randint(-10, 20), 38, (255, 215, 150), 0.9)
        soft_rect(img, 20, 118, 236, 128, (60, 30, 14), 8, 0.8)
        for i in range(rnd.randint(2, 4)):
            x = rnd.randint(25, 190)
            soft_rect(img, x, 80, x + rnd.randint(20, 40), 112, (255, 235, 190), 8, 0.7)
    elif kind == "rack":
        for i in range(rnd.randint(5, 8)):
            x = rnd.randint(10, 230)
            soft_rect(img, x, 60 + rnd.randint(0, 40), x + rnd.randint(10, 22), 190, rnd.choice([(70, 40, 24), (150, 110, 80), (40, 50, 70)]), 9, 0.75)
        glow_blob(img, rnd.randint(60, 200), 30, 60, (255, 240, 215), 0.6)
    elif kind == "gallery":
        for i in range(3):
            x = 24 + i * 78 + rnd.randint(-6, 6)
            y = 52 + rnd.randint(-10, 20)
            soft_rect(img, x, y, x + 52, y + rnd.randint(60, 92), rnd.choice([(150, 70, 50), (60, 100, 130), (200, 170, 90)]), 7, 0.85)
            glow_blob(img, x + 26, 20, 40, (255, 240, 200), 0.5)
    elif kind == "bar":
        for row in range(3):
            y = 70 + row * 52
            soft_rect(img, 18, y + 24, 238, y + 28, (30, 14, 6), 5, 0.9)
            for k in range(14):
                glow_blob(img, 26 + k * 15 + rnd.randint(-3, 3), y + 8, 11, rnd.choice([(255, 190, 80), (170, 230, 150), (255, 150, 60)]), 0.8)
        glow_blob(img, 128, 24, 70, (255, 190, 110), 0.5)
    else:
        for i in range(3):
            glow_blob(img, 50 + i * 78, 70 + rnd.randint(-10, 30), 46, (255, 245, 220), 0.7)
        soft_rect(img, 20, 150, 236, 200, (130, 80, 44), 12, 0.55)
    img.save(path)


def make_arch(path, variant):
    W, H = 256, 384
    img = Img(W, H, (0, 0, 0, 0))
    cx, rad = W / 2, W / 2 - 10
    for y in range(H):
        for x in range(W):
            dx = x - cx
            if y < rad + 10:
                dist = math.hypot(dx, y - (rad + 10))
                inside = dist <= rad
                rim = rad - 12 <= dist <= rad
            else:
                inside = abs(dx) <= rad
                rim = abs(dx) >= rad - 12 and inside
            if not inside:
                continue
            if rim:
                img.px(x, y, (190, 140, 70))
                continue
            t = y / H
            base = (int(255 - 40 * t), int(190 - 60 * t), int(100 - 40 * t)) if variant == 0 else (int(255 - 30 * t), int(215 - 70 * t), int(150 - 60 * t))
            img.px(x, y, base)
    img.rect(40, 250, 216, 262, DARK)
    for x in (70, 128, 186):
        img.rect(x - 3, 262, x + 3, 340, DARK)
        img.disc(x, 236, 22, DARK)
    img.rect(0, 340, 256, 384, DARK)
    img.disc(128, 120, 14, (255, 245, 210, 255))
    img.save(path)


# ------------------------------------------------------------------ assets
def asset(path):
    return unreal.load_asset(path)


REGEN = os.environ.get("SHOPX_REGEN") == "1"


def need(path):
    """PNGs are cached: only (re)make one if it is missing or SHOPX_REGEN=1."""
    return REGEN or not os.path.exists(path)


def import_png(path, name):
    old = asset(f"{TEXD}/{name}")
    if old is not None and not REGEN:
        return old
    t = unreal.AssetImportTask()
    t.filename = path
    t.destination_path, t.destination_name = TEXD, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = asset(f"{TEXD}/{name}")
    if tex is None:
        raise RuntimeError(f"texture import failed: {name}")
    tex.set_editor_property("srgb", True)
    return tex


def new_mat(name):
    m = asset(f"{GAME}/{name}") or tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def const(m, v, x, y):
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, x, y)
    k.set_editor_property("r", v)
    return k


# ---- parent materials + instances (the speed fix: one compile per parent, ever; instances never compile)
MAT_VER = "shopx-mat-3"
REMAT = os.environ.get("SHOPX_REMAT") == "1"
MI_DIR = GAME + "/MI"
_PARENTS = {}
_USE_MI = [True]


def _ver_ok(a):
    try:
        return unreal.EditorAssetLibrary.get_metadata_tag(a, "shopx_ver") == MAT_VER
    except Exception:  # noqa: BLE001
        return False


def _set_ver(a):
    try:
        unreal.EditorAssetLibrary.set_metadata_tag(a, "shopx_ver", MAT_VER)
    except Exception:  # noqa: BLE001
        pass


def _scalar(m, name, v, x, y):
    k = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    k.set_editor_property("parameter_name", name)
    k.set_editor_property("default_value", float(v))
    return k


def _mask(m, src, pin, r, g, b, x, y):
    k = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, x, y)
    for c, v in (("r", r), ("g", g), ("b", b), ("a", False)):
        k.set_editor_property(c, v)
    mel.connect_material_expressions(src, pin, k, "")
    return k


def _vector(m, name, rgb, x, y, rg_only=False):
    """A vector parameter masked to RGB (or RG), so it never meets a float4 in arithmetic."""
    k = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
    k.set_editor_property("parameter_name", name)
    k.set_editor_property("default_value", unreal.LinearColor(rgb[0], rgb[1], rgb[2] if len(rgb) > 2 else 0.0, 1.0))
    return _mask(m, k, "", True, True, not rg_only, x + 220, y)


def _tex_param(m, tex, uvs, x, y):
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    s.set_editor_property("parameter_name", "Tex")
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(uvs, "", s, "UVs")
    return s


def parent_mat(kind, default_tex=None):
    """The five parents: opaque (colour, glow), glass (translucent, fresnel opacity, surface-lit), tex, texmask
    (masked, two-sided) and stone (world-projected triplanar). Rebuilt only when MAT_VER changes or SHOPX_REMAT=1."""
    if kind in _PARENTS:
        return _PARENTS[kind]
    name = {"opaque": "M_SF_P_Opaque", "glass": "M_SF_P_Glass", "tex": "M_SF_P_Tex", "texmask": "M_SF_P_TexMasked",
            "stone": "M_SF_P_Stone"}[kind]
    m = asset(f"{GAME}/{name}")
    if m is not None and not REMAT and _ver_ok(m):
        _PARENTS[kind] = m
        return m
    m = new_mat(name)
    if kind == "glass":
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        try:    # specular + reflections on the glass, not the flat volumetric default
            m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        except Exception as e:  # noqa: BLE001
            LOG.append(f"glass lighting mode not set: {e}")
        col = _vector(m, "Color", (0.03, 0.045, 0.06), -900, 0)
        mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
        fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 600)
        lp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -400, 600)
        mel.connect_material_expressions(_scalar(m, "OpacityFacing", 0.12, -700, 450), "", lp, "A")
        mel.connect_material_expressions(_scalar(m, "OpacityEdge", 0.7, -700, 520), "", lp, "B")
        mel.connect_material_expressions(fr, "", lp, "Alpha")
        mel.connect_material_property(lp, "", MP.MP_OPACITY)
        mel.connect_material_property(_scalar(m, "Rough", 0.02, -400, 200), "", MP.MP_ROUGHNESS)
        mel.connect_material_property(_scalar(m, "Spec", 1.0, -400, 300), "", MP.MP_SPECULAR)
    elif kind == "opaque":
        col = _vector(m, "Color", (0.5, 0.5, 0.5), -900, 0)
        mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, 150)
        mel.connect_material_expressions(col, "", g, "A")
        mel.connect_material_expressions(_scalar(m, "Glow", 0.0, -700, 200), "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
        mel.connect_material_property(_scalar(m, "Rough", 0.5, -400, 300), "", MP.MP_ROUGHNESS)
        mel.connect_material_property(_scalar(m, "Metal", 0.0, -400, 380), "", MP.MP_METALLIC)
        mel.connect_material_property(_scalar(m, "Spec", 0.5, -400, 460), "", MP.MP_SPECULAR)
    elif kind in ("tex", "texmask"):
        if kind == "texmask":
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
            m.set_editor_property("two_sided", True)
        uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1300, 0)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -900, 0)
        mel.connect_material_expressions(uv, "", mul, "A")
        mel.connect_material_expressions(_vector(m, "Tiling", (1.0, 1.0), -1300, 120, rg_only=True), "", mul, "B")
        s = _tex_param(m, default_tex, mul, -700, 0)
        mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
        if kind == "texmask":
            mel.connect_material_property(s, "A", MP.MP_OPACITY_MASK)
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 250)
        mel.connect_material_expressions(s, "RGB", g, "A")
        mel.connect_material_expressions(_scalar(m, "Glow", 0.0, -500, 320), "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
        mel.connect_material_property(_scalar(m, "Rough", 0.5, -300, 450), "", MP.MP_ROUGHNESS)
        mel.connect_material_property(_scalar(m, "Metal", 0.0, -300, 530), "", MP.MP_METALLIC)
    else:   # stone: triplanar from world position, 240 cm per tile; tops (sills, cornices, steps) use XY
        wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1700, 0)
        nrm = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1700, 600)

        def sample(r, g, b, y):
            mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -1100, y)
            mel.connect_material_expressions(_mask(m, wp, "", r, g, b, -1400, y), "", mul, "A")
            mel.connect_material_expressions(const(m, 1.0 / 240.0, -1400, y + 80), "", mul, "B")
            return _tex_param(m, default_tex, mul, -850, y)

        def weight(r, b, y):
            ab = mel.create_material_expression(m, unreal.MaterialExpressionAbs, -1200, y)
            mel.connect_material_expressions(_mask(m, nrm, "", r, False, b, -1400, y), "", ab, "")
            pw = mel.create_material_expression(m, unreal.MaterialExpressionPower, -1000, y)
            mel.connect_material_expressions(ab, "", pw, "Base")
            mel.connect_material_expressions(const(m, 6.0, -1200, y + 80), "", pw, "Exp")
            return pw
        s_yz, s_xz, s_xy = sample(False, True, True, -300), sample(True, False, True, 0), sample(True, True, False, 300)
        l1 = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -500, 0)
        mel.connect_material_expressions(s_xz, "RGB", l1, "A")
        mel.connect_material_expressions(s_yz, "RGB", l1, "B")
        mel.connect_material_expressions(weight(True, False, 600), "", l1, "Alpha")
        l2 = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -350, 100)
        mel.connect_material_expressions(l1, "", l2, "A")
        mel.connect_material_expressions(s_xy, "RGB", l2, "B")
        mel.connect_material_expressions(weight(False, True, 750), "", l2, "Alpha")
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 150)
        mel.connect_material_expressions(l2, "", mul, "A")
        mel.connect_material_expressions(_vector(m, "Tint", (1.0, 1.0, 1.0), -500, 300), "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_BASE_COLOR)
        mel.connect_material_property(_scalar(m, "Rough", 0.62, -200, 450), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    _set_ver(m)
    LOG.append(f"parent material {name} compiled")
    _PARENTS[kind] = m
    return m


def instance(name, kind, scalars=(), vectors=(), tex=None):
    """A MaterialInstanceConstant of a parent; made once, then only its parameters are set (cheap)."""
    par = parent_mat(kind, tex)
    mi = asset(f"{MI_DIR}/{name}")
    if mi is None:
        mi = tools.create_asset(name, MI_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if mi.get_editor_property("parent") != par:
        mel.set_material_instance_parent(mi, par)
    for k, v in scalars:
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors:
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2] if len(v) > 2 else 0.0, 1.0))
    if tex is not None:
        mel.set_material_instance_texture_parameter_value(mi, "Tex", tex)
    mel.update_material_instance(mi)
    return mi


def _via_instance(legacy, build):
    """Use the instance path; if it ever fails (old engine API), fall back to standalone materials for the rest."""
    if _USE_MI[0]:
        try:
            return build()
        except Exception as e:  # noqa: BLE001
            _USE_MI[0] = False
            LOG.append(f"material instances unavailable ({e}); falling back to standalone materials (slow)")
    return legacy()


def flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False, spec=None, opacity=None):
    mi_name = name.replace("M_SF_", "MI_SF_", 1)
    if opacity is not None:
        build = lambda: instance(mi_name, "glass", (("Rough", rough), ("Spec", 1.0 if spec is None else spec),  # noqa: E731
                                                    ("OpacityFacing", opacity), ("OpacityEdge", min(0.85, opacity + 0.55))),
                                 (("Color", rgb),))
    else:
        build = lambda: instance(mi_name, "opaque", (("Rough", rough), ("Metal", metal), ("Glow", glow),  # noqa: E731
                                                     ("Spec", 0.5 if spec is None else spec)), (("Color", rgb),))
    return _via_instance(lambda: _flat_legacy(name, rgb, rough, metal, glow, two_sided, spec, opacity), build)


def tex_mat(name, tex, tiles=(1.0, 1.0), rough=0.5, glow=0.0, glow_pow=None, masked=False, metal=0.0):
    mi_name = name.replace("M_SF_", "MI_SF_", 1)
    build = lambda: instance(mi_name, "texmask" if masked else "tex",  # noqa: E731
                             (("Rough", rough), ("Glow", glow), ("Metal", metal)), (("Tiling", tiles),), tex)
    return _via_instance(lambda: _tex_legacy(name, tex, tiles, rough, glow, glow_pow, masked, metal), build)


def world_stone(name, tex, tint, rough=0.62):
    mi_name = name.replace("M_SF_", "MI_SF_", 1)
    build = lambda: instance(mi_name, "stone", (("Rough", rough),), (("Tint", tint),), tex)  # noqa: E731
    return _via_instance(lambda: _stone_legacy(name, tex, tint, rough), build)


def _flat_legacy(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False, spec=None, opacity=None):
    m = new_mat(name)
    m.set_editor_property("two_sided", two_sided)
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(const(m, glow, -500, 250), "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(const(m, rough, -250, 400), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, metal, -250, 500), "", MP.MP_METALLIC)
    if spec is not None:
        mel.connect_material_property(const(m, spec, -250, 600), "", MP.MP_SPECULAR)
    if opacity is not None:
        mel.connect_material_property(const(m, opacity, -250, 700), "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def _tex_legacy(name, tex, tiles=(1.0, 1.0), rough=0.5, glow=0.0, glow_pow=None, masked=False, metal=0.0):
    m = new_mat(name)
    if masked:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
        m.set_editor_property("two_sided", True)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1000, 0)
    uv.set_editor_property("u_tiling", tiles[0])
    uv.set_editor_property("v_tiling", tiles[1])
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -700, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(uv, "", s, "UVs")
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    if masked:
        mel.connect_material_property(s, "A", MP.MP_OPACITY_MASK)
    if glow:
        src, pin = s, "RGB"
        if glow_pow:
            p = mel.create_material_expression(m, unreal.MaterialExpressionPower, -450, 250)
            mel.connect_material_expressions(s, "RGB", p, "Base")
            mel.connect_material_expressions(const(m, glow_pow, -700, 300), "", p, "Exp")
            src, pin = p, ""
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 300)
        mel.connect_material_expressions(src, pin, mul, "A")
        mel.connect_material_expressions(const(m, glow, -450, 400), "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(const(m, rough, -250, 550), "", MP.MP_ROUGHNESS)
    if metal:
        mel.connect_material_property(const(m, metal, -250, 650), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def text_material(name="M_SF_Text", mult=6.0):
    """The engine's default text material, duplicated once with an emissive term (vertex colour x mult)."""
    m = asset(f"{GAME}/{name}")
    if m is None:
        src = asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque")
        m = tools.duplicate_asset(name, GAME, src)
        vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 500)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500)
        mel.connect_material_expressions(vc, "", mul, "A")
        mel.connect_material_expressions(const(m, mult, -600, 600), "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
        mel.recompile_material(m)
    return m


def _stone_legacy(name, tex, tint, rough=0.62):
    """Stone texture projected from world position (YZ on the street faces, XZ on the side faces), so every facade
    shows the same block size whatever the box scale."""
    m = new_mat(name)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1400, 0)

    def mask(src, r, g, b, y):
        k = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1200, y)
        k.set_editor_property("r", r)
        k.set_editor_property("g", g)
        k.set_editor_property("b", b)
        k.set_editor_property("a", False)
        mel.connect_material_expressions(src, "", k, "")
        return k

    def sample(mk, y):
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -1000, y)
        mel.connect_material_expressions(mk, "", mul, "A")
        mel.connect_material_expressions(const(m, 1.0 / 240.0, -1200, y + 80), "", mul, "B")
        s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -750, y)
        s.set_editor_property("texture", tex)
        mel.connect_material_expressions(mul, "", s, "UVs")
        return s
    sa = sample(mask(wp, False, True, True, -200), -200)      # faces looking along x: y, z
    sb = sample(mask(wp, True, False, True, 100), 100)        # faces looking along y: x, z
    nrm = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1200, 400)
    nx = mask(nrm, True, False, False, 400)
    ab = mel.create_material_expression(m, unreal.MaterialExpressionAbs, -1000, 400)
    mel.connect_material_expressions(nx, "", ab, "")
    pw = mel.create_material_expression(m, unreal.MaterialExpressionPower, -800, 400)
    mel.connect_material_expressions(ab, "", pw, "Base")
    mel.connect_material_expressions(const(m, 6.0, -1000, 480), "", pw, "Exp")
    lp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -500, 100)
    mel.connect_material_expressions(sb, "RGB", lp, "A")
    mel.connect_material_expressions(sa, "RGB", lp, "B")
    mel.connect_material_expressions(pw, "", lp, "Alpha")
    tn = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 250)
    tn.set_editor_property("constant", unreal.LinearColor(*tint, 1.0))
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 150)
    mel.connect_material_expressions(lp, "", mul, "A")
    mel.connect_material_expressions(tn, "", mul, "B")
    mel.connect_material_property(mul, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, rough, -250, 400), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


# ------------------------------------------------------------------ instancing
_sds = [None]
touched = []


def xform(x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0, pitch=0.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


M = {}      # material key -> material asset


class Batch:
    """Queues instances by (shape, material key); flush makes one ISM actor per queue."""
    SHAPES = {"box": CUBE, "cyl": CYL, "sph": SPHERE, "face": PLANE}
    NOSHADOW = ("glass", "face")

    def __init__(self):
        self.q = {}

    def _add(self, shape, mk, t):
        self.q.setdefault((shape, mk), []).append(t)

    def box(self, x0, x1, y0, y1, z0, z1, mk, yaw=0.0):
        self._add("box", mk, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw, abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))

    def slab(self, x, y, z, lx, ly, lz, mk, yaw=0.0, pitch=0.0):
        self._add("box", mk, xform(x, y, z, yaw, lx / 100, ly / 100, lz / 100, pitch))

    def cyl(self, x, y, z0, z1, r, mk):
        self._add("cyl", mk, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def sph(self, x, y, z, rx, ry, rz, mk):
        self._add("sph", mk, xform(x, y, z, 0.0, rx / 50, ry / 50, rz / 50))

    def face(self, mk, x, y, z, w, h, yaw=0.0):
        """A vertical plane w wide, h tall, its front towards yaw (0 = +x, the promenade); texture upright."""
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        rot = unreal.MathLibrary.make_rot_from_zx(unreal.Vector(c, s, 0.0), unreal.Vector(s, -c, 0.0))
        self._add("face", mk, unreal.Transform(unreal.Vector(x, y, z), rot, unreal.Vector(w / 100, h / 100, 1.0)))

    def flush(self):
        n = 0
        for (shape, mk), ts in self.q.items():
            ism_actor(f"{shape}_{mk}", self.SHAPES[shape], M[mk], ts, shadow=not (shape == "face"))
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


B = Batch()
LIGHTS = []


def light(x, y, z, cd, radius, color=(255, 190, 120)):
    LIGHTS.append((x, y, z, cd, radius, color, None))


def spot(x, y, z, cd, radius, cone=(18.0, 42.0), color=(255, 200, 140)):
    """A shadowless downlight pointing straight down (soffit cans): pools of light on the pavement and the shop face."""
    LIGHTS.append((x, y, z, cd, radius, color, cone))


def spawn_lights():
    for i, (x, y, z, cd, radius, color, cone) in enumerate(LIGHTS):
        if cone is None:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
        else:
            a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
            c = a.spot_light_component
            c.set_editor_property("inner_cone_angle", cone[0])
            c.set_editor_property("outer_cone_angle", cone[1])
        c.set_editor_property("intensity", cd)
        c.set_editor_property("attenuation_radius", radius)
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(f"{P}{'light' if cone is None else 'spot'}_{i:03d}")
        a.set_folder_path(FOLDER + "/Lights")
        touched.append(a)
    return len(LIGHTS)


# ------------------------------------------------------------------ building blocks
def solid(y0, y1, z0, z1, mk, front=None):
    """A full-depth wall block from the core to the front line (or `front`)."""
    B.box(CORE_FRONT - 5, F if front is None else front, y0, y1, z0, z1, mk)


INT_KINDS = ("cafe", "rack", "gallery", "bar", "display")
INTERIORS = {"LANTERN HOUSE": ["bar", "cafe"], "CASA MARIPOSA": ["cafe", "bar"], "BRASA & VINO": ["bar", "cafe"],
             "VELLUM": ["gallery", "display"], "KESTREL & CO": ["rack", "display"], "SOLENNE": ["rack", "display", "gallery"],
             "ORO ATELIER": ["display", "gallery"], "HALCYON COFFEE": ["cafe"], "ARBOR BAKEHOUSE": ["cafe", "display"],
             "SAFFRON ROW": ["display", "rack", "gallery"], "VELVET HOUR": ["bar", "cafe"], "MARISOL": ["bar", "cafe"],
             "NORDEN GOODS": ["display", "gallery", "rack"], None: ["gallery", "cafe"]}
# Shop palette: (door + shopfront paint, door hardware, interior wall). Dark paints and metals on cream stone, one
# accent each, so the street varies without going carnival.
PALETTE = {
    "MERIDIAN HALL": ("bronze", "brass_gold", "int_cream"), "LANTERN HOUSE": ("paint_green", "brass_gold", "int_green"),
    "KESTREL & CO": ("bronze", "steel", "int_cream"), "VELVET HOUR": ("paint_oxblood", "brass_gold", "int_dark"),
    "SOLENNE": ("brass_gold", "brass_gold", "int_dark"), "HALCYON COFFEE": ("paint_green", "brass_gold", "int_cream"),
    "BRASA & VINO": ("bronze", "brass_gold", "int_terra"), "ORO ATELIER": ("brass_gold", "brass_gold", "int_cream"),
    "MARISOL": ("paint_navy", "steel", "int_cream"), "NORDEN GOODS": ("black_metal", "steel", "int_cream"),
    "CASA MARIPOSA": ("paint_oxblood", "brass_gold", "int_terra"), "VELLUM": ("paint_navy", "brass_gold", "int_green"),
    "ARBOR BAKEHOUSE": ("paint_cream", "brass_gold", "int_cream"), "SAFFRON ROW": ("bronze", "steel", "int_terra"),
    None: ("bronze", "brass_gold", "int_cream")}
CUR = {"f": None, "n": 0}


def pal():
    f = CUR["f"] or {}
    return PALETTE.get(f.get("name"), PALETTE[None])


def interior(ya, yb, z0, z1):
    """A real shop behind the glass: a soft back-wall plate a few metres in, then boxes for the fittings, differing
    by shop type and by bay (kind, plate variant, depth and fittings all vary), with warm pendants and a lit ceiling."""
    f = CUR["f"] or {}
    kinds = f.get("interiors") or ["cafe"]
    kind = kinds[CUR["n"] % len(kinds)]
    CUR["n"] += 1
    v = RND.randrange(3)
    d = 500.0 + RND.randint(-40, 90)
    yc, zc, w, h = (ya + yb) / 2, (z0 + z1) / 2, yb - ya, z1 - z0
    fl = G + 14.0
    xb = F - d
    # back wall runs down to the shop floor (no dark slot under it); ceiling and side walls are lined, so the room
    # reads as plaster and light, not as the stone of the piers and the slab
    B.face(f"plate_{kind}{v}", xb, yc, (fl + z1) / 2, w, z1 - fl)
    B.box(xb - 5, F - 22, ya, yb, z1 - 2, z1, "ceiling")
    for s0, s1 in ((ya, ya + 2), (yb - 2, yb)):
        B.box(xb - 5, F - 22, s0, s1, fl, z1 - 2, pal()[2])
    B.box(F - 520, F - 90, ya + 20, yb - 20, z1 - 8, z1 - 2, "warm_strip")      # lit ceiling strip
    ya_, yb_ = ya + 0.12 * w, yb - 0.12 * w
    pend = max(1, int(w // 170))
    for i in range(pend):
        y = ya + w * (i + 0.5) / pend
        zp = z1 - 70 - RND.randint(0, 30)
        B.box(F - 300 - 0.5, F - 299, y - 0.5, y + 0.5, zp, z1 - 2, "black_metal")
        B.sph(F - 300, y, zp, 13, 13, 11, "warm_disc")
    if kind == "cafe":
        B.box(F - 390, F - 300, ya_, yb_, fl, fl + 105, "int_wood")
        B.box(F - 394, F - 296, ya_, yb_, fl + 105, fl + 109, "brass_gold")
        for i in range(max(2, int((yb_ - ya_) // 70))):
            y = ya_ + 35 + i * 70
            B.cyl(F - 250, y, fl, fl + 62, 19.0, "int_dark")
            B.cyl(F - 250, y, fl + 62, fl + 68, 22.0, "int_wood")
        B.box(F - d + 0.5, F - d + 40, ya + 0.1 * w, yb - 0.1 * w, fl + 150, fl + 156, "int_wood")
        B.box(F - d + 0.5, F - d + 40, ya + 0.1 * w, yb - 0.1 * w, fl + 215, fl + 221, "int_wood")
    elif kind == "rack":
        # two rails, the back one kept clear of the wall shelving however shallow the shop is; posts on both
        for xr, mats in ((F - 260, ("cloth_a", "cloth_b", "cloth_c", "cloth_d")), (F - d + 125, ("cloth_d", "cloth_a", "cloth_c"))):
            B.box(xr - 1.5, xr + 1.5, ya_ + 1, yb_ - 1, fl + 171, fl + 175, "black_metal")
            n = int((yb_ - ya_) // 20)
            for i in range(n):
                y = ya_ + 10 + i * 20
                zt = fl + 170
                B.box(xr - 18, xr + 18, y - 4, y + 4, zt - RND.randint(75, 115), zt, RND.choice(mats))
            for y in (ya_, yb_):
                B.box(xr - 2, xr + 2, y - 2, y + 2, fl, fl + 175, "black_metal")
        B.box(F - d + 0.5, F - d + 45, ya_, yb_, fl + 100, fl + 106, "int_wood")
        B.box(F - d + 0.5, F - d + 45, ya_, yb_, fl + 170, fl + 176, "int_wood")
    elif kind == "gallery":
        n = max(2, int(w // 170))
        for i in range(n):
            y = ya + w * (i + 0.5) / n
            zc_ = fl + 175 + RND.randint(-15, 25)
            aw, ah = RND.randint(70, 110), RND.randint(80, 130)
            B.box(xb + 0.5, xb + 10, y - aw / 2 - 5, y + aw / 2 + 5, zc_ - ah / 2 - 5, zc_ + ah / 2 + 5, "black")
            B.box(xb + 10, xb + 12, y - aw / 2, y + aw / 2, zc_ - ah / 2, zc_ + ah / 2, RND.choice(("art_a", "art_b", "art_c")))
            B.cyl(xb + 40, y, z1 - 24, z1 - 12, 6.0, "warm_disc")
            B.cyl(xb + 40, y, z1 - 12, z1 - 2, 1.2, "black_metal")       # stem to the ceiling (it hung in the air)
        B.box(F - 330, F - 250, yc - 40, yc + 40, fl, fl + 80, "stone_light")
        B.sph(F - 290, yc, fl + 119, 28, 28, 40, "brass_gold")          # sits on the plinth (was 5 cm above)
    elif kind == "bar":
        for zs in (fl + 110, fl + 170, fl + 230):
            B.box(F - d + 0.5, F - d + 52, ya_, yb_, zs, zs + 5, "int_wood")
            for i in range(int((yb_ - ya_) // 15)):
                y = ya_ + 8 + i * 15
                B.cyl(F - d + 30, y, zs + 5, zs + 5 + RND.randint(22, 32), 4.5, RND.choice(("bottle", "amber", "bottle")))
        B.box(F - 340, F - 255, ya_, yb_, fl, fl + 108, "int_wood")
        B.box(F - 345, F - 250, ya_, yb_, fl + 108, fl + 113, "brass_gold")
        for i in range(max(2, int((yb_ - ya_) // 80))):
            B.cyl(F - 205, ya_ + 40 + i * 80, fl, fl + 70, 18.0, "int_dark")
    else:  # display
        for i in range(max(1, int(w // 220))):
            y = ya + w * (i + 0.5) / max(1, int(w // 220)) + RND.randint(-20, 20)
            B.box(F - 330, F - 240, y - 45, y + 45, fl, fl + 86, "int_wood")
            B.box(F - 332, F - 238, y - 47, y + 47, fl + 86, fl + 90, "brass_gold")
            B.sph(F - 285, y - 15, fl + 100, 11, 11, 11, "brass_gold")
            B.box(F - 300, F - 280, y + 10, y + 32, fl + 90, fl + 110, "cloth_c" if i % 2 else "cloth_b")
        B.box(F - d + 0.5, F - d + 50, ya_, yb_, fl + 60, fl + 66, "int_wood")
        B.box(F - d + 0.5, F - d + 50, ya_, yb_, fl + 140, fl + 146, "int_wood")


RND = random.Random(11)
DIM = {"upper": "dim_curtain", "upper_dining": "dim_blinds"}


FLOOR = G + 14.0            # shop floor (top of interior_floor); the door step comes up to it from the pavement
DOOR_H = 250.0              # door leaf height; the shopfront transom lines up with the door head
TRANSOM = FLOOR + 2.0 + DOOR_H


def frame_rect(ya, yb, z0, z1, frame, x0, x1, ft, sides=(True, True), bottom=True, top=True):
    if top:
        B.box(x0, x1, ya, yb, z1 - ft, z1, frame)
    if bottom:
        B.box(x0, x1, ya, yb, z0, z0 + ft, frame)
    if sides[0]:
        B.box(x0, x1, ya, ya + ft, z0, z1, frame)
    if sides[1]:
        B.box(x0, x1, yb - ft, yb, z0, z1, frame)


def glazing(ya, yb, z0, z1, frame, mull, ft=8.0, transom=True):
    """A ground-floor glazed panel: glass in the middle of an 18 cm deep frame, mullions with a 2.5 cm pressure cap
    proud of the frame (a shadow line, like real curtain-wall caps), and a transom bar at the door-head line."""
    x0, x1 = F - 22, F - 4
    B.face("glass", GLASSX, (ya + yb) / 2, (z0 + z1) / 2, yb - ya, z1 - z0)
    frame_rect(ya, yb, z0, z1, frame, x0, x1, ft)
    for i in range(1, mull + 1):
        y = ya + (yb - ya) * i / (mull + 1)
        B.box(x0, x1, y - 4, y + 4, z0 + ft, z1 - ft, frame)
        B.box(x1, x1 + 2.5, y - 2, y + 2, z0 + ft, z1 - ft, frame)
    if transom and z1 - z0 > 330 and z0 + ft < TRANSOM - 10 < z1 - ft:
        B.box(x0, x1, ya + ft, yb - ft, TRANSOM, TRANSOM + 10, frame)
        B.box(x1, x1 + 2.5, ya + ft, yb - ft, TRANSOM + 3, TRANSOM + 7, frame)


def door(yc, dw, z1, frame, fx=F):
    """Entrance: a pair of glazed doors set in the shopfront plane. Each leaf has 9 cm stiles, a top rail and a 26 cm
    bottom rail with a brushed kick plate on its face, and a ladder pull on two standoffs by the meeting stiles; jambs
    and a head carry a glazed transom up to the window head; a bronze threshold sits on the shop floor and a stone step
    comes out 38 cm onto the promenade."""
    door_mk, hw = pal()[0], pal()[1]
    jw = 12.0
    x0, x1, gx = fx - 22, fx - 4, fx - 15
    ya, yb = yc - dw / 2, yc + dw / 2
    B.box(fx - 20, fx + 38, ya - 30, yb + 30, G - 10, FLOOR, "stone_light")       # step (meets the shop floor at -20)
    B.box(fx - 22, fx - 4, ya, yb, FLOOR, FLOOR + 2, "bronze")                     # threshold over the seam
    B.box(x0, x1, ya - jw, ya, FLOOR, z1, door_mk)                                 # jambs
    B.box(x0, x1, yb, yb + jw, FLOOR, z1, door_mk)
    head = FLOOR + 2 + DOOR_H
    B.box(x0, x1, ya, yb, head, head + 10, door_mk)                                # door head / transom bar
    B.box(x0, x1, ya, yb, z1 - 8, z1, door_mk)
    if z1 - 8 - (head + 10) > 15:
        B.face("glass", gx, yc, (head + 10 + z1 - 8) / 2, dw, z1 - 8 - head - 10)
    fl, st, rt, rb = FLOOR + 2, 9.0, 9.0, 26.0
    xa, xb_ = fx - 19, fx - 11                                                     # leaf: 8 cm deep about the glass
    for k in (0, 1):
        la, lb = (ya + 0.3, yc) if k == 0 else (yc, yb - 0.3)        # leaves meet: no lit line between them
        B.box(xa, xb_, la, la + st, fl, fl + DOOR_H, door_mk)
        B.box(xa, xb_, lb - st, lb, fl, fl + DOOR_H, door_mk)
        B.box(xa, xb_, la + st, lb - st, fl + DOOR_H - rt, fl + DOOR_H, door_mk)
        B.box(xa, xb_, la + st, lb - st, fl, fl + rb, door_mk)
        B.face("glass", gx, (la + lb) / 2, fl + rb + (DOOR_H - rt - rb) / 2, lb - la - 2 * st, DOOR_H - rt - rb)
        B.box(xb_, xb_ + 0.4, la + 2, lb - 2, fl + 2, fl + rb - 2, "steel")          # kick plate, 4 mm proud
        yh = lb - 14 if k == 0 else la + 14                                         # pulls by the meeting stiles
        B.cyl(xb_ + 6.5, yh, fl + 80, fl + 190, 1.6, hw)
        for zz in (fl + 92, fl + 178):
            B.box(xb_, xb_ + 6.5, yh - 1.2, yh + 1.2, zz - 1.2, zz + 1.2, hw)
    return ya - jw, yb + jw


def bay(ya, yb, z0, z1, panel, frame="black_metal", mull=1, ft=8.0, upper=False, door_here=False):
    """One window. Ground floor: glass over a lit shop interior; with door_here, the entrance sits in the middle with
    glazed sidelights (or alone if the bay is narrow). Upper floor (upper=True): the glass sits 42 cm back so it reads
    from the street; about 30% have a dim interior panel (curtains or blinds, glow 0.5), the rest are dark reflective
    glass; a sill and a thicker frame. Returns the door gap (y0, y1) or None."""
    yc, zc = (ya + yb) / 2, (z0 + z1) / 2
    if upper:
        gx = F - 42.0
        if RND.random() < 0.3:
            B.face("glass", gx, yc, zc, yb - ya, z1 - z0)
            B.face(DIM.get(panel, "dim_curtain"), gx - 14, yc, zc, yb - ya, z1 - z0)
        else:
            B.face("glass_up", gx, yc, zc, yb - ya, z1 - z0)
        B.box(F - 62, F + 8, ya - 4, yb + 4, z0 - 9, z0 + 1, "stone_light")
        frame_rect(ya, yb, z0, z1, frame, F - 56, F - 24, 12.0)
        for i in range(1, mull + 1):
            y = ya + (yb - ya) * i / (mull + 1)
            B.box(F - 56, F - 24, y - 4, y + 4, z0 + 12, z1 - 12, frame)
        return None
    interior(ya, yb, z0, z1)
    if not door_here:
        glazing(ya, yb, z0, z1, frame, mull, ft)
        return None
    w = yb - ya
    dw = min(190.0, w - 24.0)
    side = (w - dw - 24.0) / 2
    if side < 45:                         # narrow bay: the door fills it
        dw, side = w - 24.0, 0.0
    gap = door(yc, dw, z1, frame)
    if side > 0:
        glazing(ya, gap[0], z0, z1, frame, 0, ft)
        glazing(gap[1], yb, z0, z1, frame, 0, ft)
    return gap


def riser(ya, yb, mk, gaps=(), z1=G + 25.0):
    """The stall riser under the shop glass: 30 cm deep, not full depth, so the shop floor shows through the glass.
    Split around door openings."""
    edges = [ya] + [v for g in sorted(gaps) for v in g] + [yb]
    for i in range(0, len(edges), 2):
        if edges[i + 1] - edges[i] > 0.5:
            B.box(F - 30, F, edges[i], edges[i + 1], G - 50, z1, mk)


def bays(ya, yb, bw, pw, z0, z1, panel, frame="black_metal", pier="stone", mull=1, lights=True, upper=False,
         riser_mk=None, door=True):
    """A run of bays with piers between. Ground runs (riser_mk given) get a stall riser and, if door, one entrance in
    the middle bay."""
    n = max(1, round((yb - ya) / bw))
    w = (yb - ya - pw * (n - 1)) / n
    out, gaps = [], []
    for i in range(n):
        a = ya + i * (w + pw)
        g = bay(a, a + w, z0, z1, panel, frame, mull, upper=upper, door_here=(riser_mk is not None and door and i == n // 2))
        if g:
            gaps.append(g)
        out.append((a, a + w))
        if i < n - 1:           # exactly z0..z1: overlapping the spandrels made coplanar faces of two materials
            solid(a + w, a + w + pw, z0, z1, pier)
        if lights and i % 2 == 0 and z0 < G + 100:
            light(F - 330, a + w / 2, G + 270, 55.0, 700.0)
    if riser_mk is not None:
        riser(ya, yb, riser_mk, gaps, z0)
    return out


def pilaster(yc, w, z0, z1, mk="stone", proud=40.0, ribs=5):
    B.box(CORE_FRONT - 5, F + proud, yc - w / 2, yc + w / 2, z0, z1, mk)
    for i in range(ribs):
        yy = yc - w / 2 + w * (i + 0.5) / ribs
        B.box(F + proud, F + proud + 6, yy - w / (ribs * 5), yy + w / (ribs * 5), z0 + 45, z1 - 45, "stone_light")
    B.box(F - 10, F + proud + 14, yc - w / 2 - 8, yc + w / 2 + 8, z1 - 40, z1, "bronze")
    B.box(F - 10, F + proud + 14, yc - w / 2 - 8, yc + w / 2 + 8, z0, z0 + 28, "bronze")


TEXTS = []


def sign_face(f, x, yc, zc, w, h, normal=(1.0, 0.0)):
    """The lit plate: a flat colour plate with a glowing border; the name itself is a TextRenderActor (TEXTS)."""
    s = slug(f["name"])
    B.box(x, x + 2, yc - w / 2, yc + w / 2, zc - h / 2, zc + h / 2, "sb_" + s)
    for z0, z1, y0_, y1_ in ((zc + h / 2 - 7, zc + h / 2 - 4, yc - w / 2 + 4, yc + w / 2 - 4),
                             (zc - h / 2 + 4, zc - h / 2 + 7, yc - w / 2 + 4, yc + w / 2 - 4),
                             (zc - h / 2 + 4, zc + h / 2 - 4, yc - w / 2 + 4, yc - w / 2 + 7),
                             (zc - h / 2 + 4, zc + h / 2 - 4, yc + w / 2 - 7, yc + w / 2 - 4)):
        B.box(x, x + 3, y0_, y1_, z0, z1, "sf_" + s)
    # channel letters stand off the plate: TEXTS holds the plate's front (x + 3); spawn_texts stacks the returns
    TEXTS.append((f["name"], x + 3.0, yc, zc, w, h, SIGNS[f["name"]][1], normal))


def sign_box(f, yc, zc, w, depth=26.0, mk=None, h=None):
    """An illuminated sign box with a real return: black body 26 cm deep with bronze top and bottom lips, a dark plate
    with a lit border, and channel letters on it."""
    h = w / 4.0 if h is None else h
    B.box(F, F + depth, yc - w / 2 - 6, yc + w / 2 + 6, zc - h / 2 - 6, zc + h / 2 + 6, "black")
    B.box(F + depth, F + depth + 3, yc - w / 2 - 6, yc + w / 2 + 6, zc + h / 2 + 3, zc + h / 2 + 6, "bronze")
    B.box(F + depth, F + depth + 3, yc - w / 2 - 6, yc + w / 2 + 6, zc - h / 2 - 6, zc - h / 2 - 3, "bronze")
    sign_face(f, F + depth, yc, zc, w, h)
    light(F + 120, yc, zc - h / 2 - 60, 18.0, 450.0, (255, 215, 170))


def downlight(x, y, zs):
    """A recessed can under a soffit at zs: black trim ring 1.5 cm, lens 5 mm below it (no shared faces)."""
    B.cyl(x, y, zs - 1.5, zs, 9.0, "black_metal")
    B.cyl(x, y, zs - 2.0, zs - 1.5, 6.0, "warm_disc")


def canopy(ya, yb, zt, depth=210.0, mk="black", lights=True, soffit="soffit_wood"):
    """A deep flat canopy over the shop windows: body, a 40 cm drip fascia, a timber soffit lining 1 cm under the body
    (inset so no faces are shared) and recessed downlights, every other one a real spot light."""
    B.box(F - 10, F + depth, ya + 1, yb - 1, zt - 26, zt, mk)
    B.box(F + depth - 8, F + depth, ya + 1, yb - 1, zt - 40, zt, mk)
    B.box(F + 2, F + depth - 8, ya + 3, yb - 3, zt - 27, zt - 26, soffit)
    rows = (F + depth / 2,) if depth < 200 else (F + 70, F + depth - 70)
    n = max(1, int((yb - ya) // 240))
    for i in range(n):
        y = ya + (yb - ya) * (i + 0.5) / n
        for xr in rows:
            downlight(xr, y, zt - 27)
        if lights and i % 2 == 0:
            spot(rows[-1], y, zt - 32, 30.0, 650.0)


def awning(ya, yb, zt, depth, drop, mk, mk2=None, sag=10.0, valance=22.0, stripe=28.0):
    """A fabric awning with body: 3 cm cloth on a sagging profile (five segments), a black roller box at the wall,
    folding arms, a front bar and a scalloped valance. mk2 makes it striped."""
    nseg = 5
    pts = [(F + depth * t, zt - drop * t - sag * math.sin(math.pi * t)) for t in (i / nseg for i in range(nseg + 1))]
    wy = yb - ya
    if mk2:
        ns = max(2, round(wy / stripe))
        bands = [(ya + wy * i / ns, ya + wy * (i + 1) / ns, mk if i % 2 == 0 else mk2) for i in range(ns)]
    else:
        bands = [(ya, yb, mk)]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, zb - za) + 1.0
        pitch = math.degrees(math.atan2(zb - za, xb - xa))
        for s0, s1, m in bands:
            B.slab((xa + xb) / 2, (s0 + s1) / 2, (za + zb) / 2, L, s1 - s0, 3.0, m, pitch=pitch)
    xe, ze = pts[-1]
    B.box(F, F + 14, ya - 4, yb + 4, zt - 2, zt + 14, "black_metal")                   # roller box
    B.box(xe - 2, xe + 2, ya - 2, yb + 2, ze - 4, ze + 1, "black_metal")               # front bar
    for s0, s1, m in bands:                                                            # valance, hung off the bar
        B.box(xe + 2, xe + 3.5, s0, s1, ze - valance, ze - 1, m)
    nsc = max(2, int(wy // 22))
    for i in range(nsc):                                                               # scallops: half-lenses
        y = ya + wy * (i + 0.5) / nsc
        m = bands[min(len(bands) - 1, int((y - ya) / wy * len(bands)))][2]
        B.sph(xe + 2.75, y, ze - valance, 0.6, wy / nsc * 0.42, 6.0, m)
    narm = max(2, int(wy // 320) + 1)
    za0 = zt - 70.0
    L = math.hypot(depth - 4, za0 - ze)
    pa = math.degrees(math.atan2(ze - za0, depth - 4))
    for i in range(narm):
        y = ya + 8 + (wy - 16) * i / (narm - 1)
        B.box(F, F + 6, y - 5, y + 5, za0 - 8, za0 + 8, "black_metal")                # wall bracket
        B.slab(F + 3 + (depth - 4) / 2, y, (za0 + ze) / 2, L, 3.0, 3.0, "black_metal", pitch=pa)


def a_board(x, y):
    """A sandwich board on the promenade: two black boards leaning together (tops meet), a cream menu panel on the
    street face, and a little hinge bar on top."""
    t = math.radians(12.0)
    for sgn in (-1, 1):                 # sgn +1: the street-side board, its top leaning back towards -x
        cx, cz = x + sgn * 10.0, G + 47.0
        B.slab(cx, y, cz, 2.0, 60.0, 95.0, "black", pitch=sgn * 12.0)
        if sgn > 0:
            nx, nz = math.cos(t), math.sin(t)
            B.slab(cx + 1.3 * nx, y, cz + 1.3 * nz + 4, 0.6, 48.0, 66.0, "paint_cream", pitch=12.0)
    B.box(x - 2, x + 2, y - 31, y + 31, G + 92, G + 96, "black_metal")


def cornice(y0, y1, zt, mk="stone_light", over=45.0):
    B.box(F - 40, F + over, y0, y1, zt - 40, zt + 60, mk)
    B.box(F - 40, F + over + 12, y0 - 1, y1 + 1, zt - 52, zt - 40, "bronze")   # 1 cm past the end faces


def terrace(f, depth=1050.0):
    """Roof terrace: wood deck, railing, wood pergola, hanging rattan lanterns, planters."""
    y0, y1, z0 = f["y0"] + 40, f["y1"] - 40, G + f["H"]
    B.box(F - depth, F - 45, y0, y1, z0, z0 + 6, "deck")
    n = max(2, int((y1 - y0) // 20))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        B.box(F - 30, F - 24, y - 1.5, y + 1.5, z0 + 60, z0 + 108, "black_metal")
    B.box(F - 34, F - 18, y0, y1, z0 + 106, z0 + 114, "black_metal")
    B.box(F - 34, F - 18, y0, y1, z0 + 60, z0 + 64, "black_metal")
    xa, xb = F - 110.0, F - depth + 120.0
    npost = max(2, int((y1 - y0) // 450) + 1)
    for i in range(npost):
        y = y0 + 60 + (y1 - y0 - 120) * i / (npost - 1)
        for x in (xa, xb):
            B.box(x - 8, x + 8, y - 8, y + 8, z0, z0 + 320, "timber")
    for x in (xa, xb):
        B.box(x - 8, x + 8, y0 + 52, y1 - 52, z0 + 318, z0 + 338, "timber")
    nr = int((y1 - y0) // 55)
    for i in range(nr + 1):             # rafters within the beams' length (the end ones overhung them in the air)
        y = y0 + 60 + (y1 - y0 - 120) * i / nr
        B.box(F - depth + 60, F + 40, y - 4, y + 4, z0 + 338, z0 + 352, "timber")
    for x in (F - depth * 0.3, F - depth * 0.62):
        nl = max(2, int((y1 - y0) // 340))
        for i in range(nl):
            y = y0 + (y1 - y0) * (i + 0.5) / nl + (60 if x < F - depth * 0.5 else -60)
            B.box(x - 0.8, x + 0.8, y - 0.8, y + 0.8, z0 + 262, z0 + 338, "black_metal")
            B.sph(x, y, z0 + 222, 34, 34, 44, "rattan")
    for i in range(max(1, int((y1 - y0) // 1100))):
        light(F - depth * 0.45, y0 + (y1 - y0) * (i + 0.5) / max(1, int((y1 - y0) // 1100)), z0 + 230, 45.0, 650.0)
    for y in (y0 + 90, y1 - 90):
        B.box(F - 130, F - 60, y - 45, y + 45, z0 + 6, z0 + 56, "planter")
        B.sph(F - 95, y, z0 + 95, 55, 50, 45, "foliage")


def roof(f, terrace_front=0.0):
    y0, y1, z0 = f["y0"], f["y1"], G + f["H"]
    B.box(BACK, F - 40, y0, y1, z0 - 20, z0 + 1, "roof")      # +1: its top was coplanar with the wall tops


def core(f, y0=None, y1=None, floor=True):
    """The solid core behind the shops. Clad in the frontage's wall material: its sides are the party walls and the
    cross-street returns you see above a lower neighbour or down a side street, so they must not be raw concrete."""
    y0 = f["y0"] if y0 is None else y0
    y1 = f["y1"] if y1 is None else y1
    B.box(BACK, CORE_FRONT - 5, y0, y1, G - 100, G + f["H"] - 20, f.get("wall", "concrete"))
    if floor:                   # inset 5 cm: its ends were coplanar with the end piers' side faces
        B.box(CORE_FRONT - 5, F - 20, y0 + 5, y1 - 5, G, FLOOR, "interior_floor")


def end_pier(a, b, H, mk):
    """A full-height end pier. The pier stops under the cornice (G+H-40); a filler behind the cornice carries it up to
    the roof, closing the 20 cm slot that showed from the cross streets, without sharing the cornice's side faces."""
    solid(a, b, G - 50, G + H - 40, mk)
    B.box(CORE_FRONT - 5, F - 40, a, b, G + H - 40, G + H - 20, mk)


def ends(f, ep, wall, pil=True):
    """End piers. f may carry ep0 / ep1 to widen one of them (the tower wing's shoulder against the drum); a wide pier
    keeps a normal-width pilaster on its shop side."""
    for k, ep_ in ((0, f.get("ep0", ep)), (1, f.get("ep1", ep))):
        a, b = (f["y0"], f["y0"] + ep_) if k == 0 else (f["y1"] - ep_, f["y1"])
        end_pier(a, b, f["H"], wall)
        if pil:
            pw_ = min(ep_, ep) - 24
            yc = (b - ep / 2) if k == 0 else (a + ep / 2)
            pilaster(yc, pw_, G, f.get("pil_top", G + f["H"] - 40))


def spandrel(ya, yb, z0, z1, wall, wave=False):
    solid(ya, yb, z0, z1, wall)
    if wave:
        n = max(2, int((yb - ya) // 34))
        for i in range(n):
            y = ya + (yb - ya) * (i + 0.5) / n
            t = 0.5 + 0.5 * math.sin(i * 0.9)
            B.box(F, F + 9, y - (yb - ya) / n / 2, y + (yb - ya) / n / 2, z0 + 30 + 28 * t, z0 + 62 + 30 * t, "stone_light")
        B.box(F, F + 12, ya, yb, z0 + 6, z0 + 18, "bronze")
        B.box(F, F + 12, ya, yb, z1 - 18, z1 - 6, "bronze")


# ------------------------------------------------------------------ the styles
def upper_levels(f, ya, yb, wall, wave=False, bw=380, frame="bronze", panel="upper", sill=150.0, pier=None, balc=None):
    """Spandrels and window rows for storeys 1..nst-1 between ya and yb."""
    pier = pier or wall
    for k in range(1, f["nst"]):
        z = floor_z(k)
        top = z + UH
        spandrel(ya, yb, z - 40 if k > 1 else z - 20, z + sill, wall, wave)
        pn = panel if k % 2 else ("upper_dining" if panel == "upper" else panel)
        bays(ya, yb, bw, 70, z + sill, top - 35, pn, frame, pier, mull=1, lights=False, upper=True)
        solid(ya, yb, top - 35, top + 10 if k < f["nst"] - 1 else top, wall)
        if balc and k == balc:
            balcony(ya, yb, z)


def balcony(ya, yb, z, depth=190.0):
    B.box(F, F + depth, ya + 40, yb - 40, z - 28, z, "stone_light")
    B.box(F + depth - 6, F + depth, ya + 40, yb - 40, z - 40, z, "stone_light")
    n = int((yb - ya - 80) // 16)
    for i in range(n + 1):
        y = ya + 40 + (yb - ya - 80) * i / max(1, n)
        B.box(F + depth - 14, F + depth - 10, y - 1.5, y + 1.5, z, z + 100, "black_metal")
    B.box(F + depth - 18, F + depth - 4, ya + 40, yb - 40, z + 98, z + 108, "black_metal")


def style_wave(f, wing=False):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 150.0
    ya, yb = y0 + ep, y1 - ep
    if not wing:
        core(f)
        roof(f)
    ya, yb = y0 + f.get("ep0", ep), y1 - f.get("ep1", ep)
    ends(f, ep, wall)
    if yb - ya > 120:
        bays(ya, yb, 420, 70, G + 25, G + 420, "restaurant" if f["name"] != "VELLUM" else "library", "bronze", wall,
             mull=1, riser_mk=wall)
        solid(ya, yb, G + 420, G + 450, wall)
        canopy(ya, yb, G + 445)
        upper_levels(f, ya, yb, wall, wave=True, frame="bronze")
    cornice(y0, y1, G + H)
    if f.get("sign_mk") and not wing:
        # between the canopy top (G+445) and the first-floor sill (floor_z(1)+141): a long, low box, so it neither
        # sits on the canopy nor covers the upper windows
        zc = (G + 445 + floor_z(1) + 141) / 2
        sign_box(f, (y0 + y1) / 2, zc, min(640.0, (yb - ya) * 0.8), h=min(116.0, min(640.0, (yb - ya) * 0.8) / 4))
    if f.get("terrace") and not wing:
        terrace(f)


def style_glass(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 110.0
    ya, yb = y0 + ep, y1 - ep
    core(f)
    roof(f)
    ends(f, ep, wall)
    top = floor_z(1) + UH - 35.0
    n = max(1, round((yb - ya) / 560))
    w = (yb - ya - 40.0 * (n - 1)) / n
    gaps = []
    for i in range(n):
        a = ya + i * (w + 40)
        g = bay(a, a + w, G + 25, top, "restaurant" if i % 2 == 0 else "cafe", "black_metal", mull=2, door_here=(i == n // 2))
        if g:
            gaps.append(g)
        B.box(F - 22, F - 4, a + 8, a + w - 8, floor_z(1) - 5, floor_z(1) + 5, "black_metal")
        if i < n - 1:
            solid(a + w, a + w + 40, G + 25, top, "stone")
        if i % 2 == 0:
            light(F - 330, a + w / 2, G + 300, 70.0, 800.0)
            light(F - 330, a + w / 2, floor_z(1) + 260, 50.0, 700.0)
    riser(ya, yb, wall, gaps)          # there was no stall riser here: an 11 cm slot showed the lit floor
    solid(ya, yb, top, top + 35, wall)
    # timber slat pergola over the entrance on a wall ledger and two black steel posts (it used to float), planters
    yc = (ya + yb) / 2
    pw = min(1100.0, yb - ya - 200)
    for i in range(int(pw // 55) + 1):
        y = yc - pw / 2 + i * 55
        B.box(F + 4, F + 320, y - 4, y + 4, G + 440, G + 458, "timber")
    B.box(F - 4, F + 6, yc - pw / 2, yc + pw / 2, G + 426, G + 460, "timber")          # ledger on the transom bar
    B.box(F + 300, F + 316, yc - pw / 2, yc + pw / 2, G + 420, G + 460, "timber")
    for y in (yc - pw / 2 + 10, yc + pw / 2 - 10):
        B.box(F + 302, F + 314, y - 6, y + 6, G, G + 420, "black_metal")
        B.box(F + 293, F + 323, y - 15, y + 15, G, G + 2, "black_metal")                 # base plate
    for y in (yc - pw / 2 + 80, yc + pw / 2 - 80, yc):
        B.box(F + 150, F + 152, y - 0.8, y + 0.8, G + 345, G + 440, "black_metal")
        B.box(F + 125, F + 175, y - 25, y + 25, G + 318, G + 345, "planter")
        B.sph(F + 150, y, G + 306, 42, 42, 36, "foliage")
    a_board(F + 150, yb - 240)          # (the old menu board floated 4 cm in front of the glass)
    # upper storeys: stone with punched windows
    for k in range(2, f["nst"]):
        z = floor_z(k)
        spandrel(ya, yb, z - 40 if k > 2 else z - 5, z + 150, wall)
        bays(ya, yb, 380, 110, z + 150, z + UH - 35, "upper_dining", "bronze", wall, mull=1, lights=False, upper=True)
        solid(ya, yb, z + UH - 35, z + UH if k < f["nst"] - 1 else z + UH, wall)
    cornice(y0, y1, G + H)
    sign_box(f, yc, floor_z(2) + 60 if f["nst"] > 2 else floor_z(1) + 75, min(620.0, (yb - ya) * 0.8))
    if f.get("terrace"):
        terrace(f)


def style_louvre(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 330.0
    ya, yb = y0 + ep, y1 - ep
    core(f)
    roof(f)
    ends(f, ep, wall, pil=False)
    for yc in (y0 + ep / 2, y1 - ep / 2):
        B.box(F, F + 25, yc - ep / 2 + 40, yc + ep / 2 - 40, G + 30, G + H - 260, "stone_light")
        for z in (G + 330, G + 820):
            B.box(F + 25, F + 45, yc - 7, yc + 7, z, z + 36, "black")
            B.box(F + 45, F + 46, yc - 4, yc + 4, z + 4, z + 8, "warm_disc")
            light(F + 90, yc, z + 20, 12.0, 350.0)
    bays(ya, yb, 600, 90, G + 25, G + 420, "boutique", "bronze", "stone", mull=2, riser_mk=wall)
    solid(ya, yb, G + 420, G + 450, wall)
    canopy(ya, yb, G + 445, depth=170.0)
    topband = G + H - 230.0
    for k in range(1, f["nst"]):
        z = floor_z(k)
        spandrel(ya, yb, z - 25, z + 70, wall)
        pn = "upper" if k % 2 else "upper_dining"
        top = min(z + UH - 10, topband)
        bays(ya, yb, 520, 60, z + 70, top, pn, "black_metal", "stone", mull=0, lights=False, upper=True)
        B.box(F - 5, F + 12, ya, yb, z + 70, z + 80, "bronze")
    solid(ya, yb, topband, G + H, wall)
    n = int((yb - ya) // 52)
    for i in range(n + 1):
        y = ya + 26 + (yb - ya - 52) * i / n
        B.box(F + 4, F + 38, y - 5, y + 5, floor_z(1) + 70, topband - 8, "bronze")
    B.box(F - 5, F + 42, ya, yb, topband - 14, topband + 2, "bronze")      # head rail: the fins hung free before
    # the sign fits the band between the head rail and the cornice (it used to run 26 cm up into the cornice)
    zt_, zb_ = G + H - 52 - 14, topband + 2 + 14
    hs = min(140.0, zt_ - zb_ - 12)
    sign_box(f, (y0 + y1) / 2, (zt_ + zb_) / 2, min(4 * hs, (yb - ya) * 0.75), mk=f["sign_mk"], h=hs)
    cornice(y0, y1, G + H, over=70.0)


def style_lattice(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 110.0
    ya, yb = y0 + ep, y1 - ep
    core(f)
    roof(f)
    ends(f, ep, wall)
    bays(ya, yb, 450, 60, G + 25, G + 420, "jewel", "brass_gold", "brass_gold", mull=1, riser_mk=wall)
    solid(ya, yb, G + 420, G + 450, wall)
    canopy(ya, yb, G + 445, depth=150.0, mk="bronze", soffit="bronze_dark")
    z0, z1 = floor_z(1) + 20, G + H - 60
    solid(ya, yb, z0 - 20, z1 + 30, "bronze_dark", front=F - 25)
    # a few small lit panels BEHIND the screen (each smaller than a shop window); the screen is a masked gold
    # diamond lattice with real openings, so the dark backing and these glows show through it
    zc0, hh = (z0 + z1) / 2, z1 - z0
    for fy, fz, pn in ((0.16, 0.30, "upper"), (0.84, 0.70, "upper_dining"), (0.84, 0.28, "upper"), (0.16, 0.72, "upper_dining")):
        B.face(pn, F - 24, ya + (yb - ya) * fy, z0 + hh * fz, 240.0, 300.0)
    B.face(f["lattice_mk"], F - 20, (ya + yb) / 2, zc0, yb - ya - 60, hh)
    for y in (ya + 20, yb - 20):
        B.box(F - 25, F + 6, y - 20, y + 20, z0 - 20, z1 + 30, "brass_gold")
    B.box(F - 25, F + 6, ya, yb, z1, z1 + 30, "brass_gold")
    B.box(F - 25, F + 6, ya, yb, z0 - 20, z0, "brass_gold")
    zc = (z0 + z1) / 2
    w = min(640.0, (yb - ya) * 0.7)
    B.box(F - 25, F + 4, (ya + yb) / 2 - w / 2 - 20, (ya + yb) / 2 + w / 2 + 20, zc - w / 8 - 20, zc + w / 8 + 20, "black")
    sign_face(f, F + 4, (ya + yb) / 2, zc, w, w / 4)
    light(F + 140, (ya + yb) / 2, zc - 120, 25.0, 500.0, (255, 215, 150))
    cornice(y0, y1, G + H, "brass_gold")


def style_gold(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 100.0
    ya, yb = y0 + ep, y1 - ep
    core(f)
    roof(f)
    ends(f, ep, wall, pil=False)
    outs = bays(ya, yb, 500, 50, G + 25, G + 420, "boutique", "brass_gold", "brass_gold", mull=1, riser_mk="black_stone")
    for a_, b_ in outs:
        light(F - 280, (a_ + b_) / 2, G + 290, 70.0, 850.0, (255, 205, 140))
        light(F + 90, (a_ + b_) / 2, G + 120, 25.0, 500.0, (255, 205, 140))
    solid(ya, yb, G + 420, G + 450, wall)
    canopy(ya, yb, G + 445, depth=130.0, soffit="bronze_dark")
    z0, z1 = floor_z(1) + 20, G + H - 30
    solid(ya, yb, z0 - 20, z1 + 30, "black_stone", front=F - 60)
    B.face("warm_strip", F - 58, (ya + yb) / 2, (z0 + z1) / 2, yb - ya, z1 - z0)
    n = int((yb - ya) // 40)
    for i in range(n + 1):
        y = ya + 20 + (yb - ya - 40) * i / n
        B.box(F - 54, F - 10, y - 6, y + 6, z0, z1, "brass_gold")
    B.box(F - 54, F + 6, ya, yb, z1, z1 + 40, "brass_gold")
    B.box(F - 54, F + 6, ya, yb, z0 - 20, z0, "brass_gold")
    zc = (z0 + z1) / 2 + 40
    w = min(700.0, (yb - ya) * 0.8)
    B.box(F - 12, F + 6, (ya + yb) / 2 - w / 2 - 10, (ya + yb) / 2 + w / 2 + 10, zc - w / 8 - 10, zc + w / 8 + 10, "black")
    sign_face(f, F + 6, (ya + yb) / 2, zc, w, w / 4)
    light(F + 110, (ya + yb) / 2, zc, 28.0, 650.0, (255, 200, 120))
    light(F + 110, (ya + yb) / 2, z0 + 120, 22.0, 600.0, (255, 200, 120))
    cornice(y0, y1, G + H, "brass_gold", over=30.0)


def style_neon(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 150.0
    ya, yb = y0 + ep, y1 - ep
    core(f)
    roof(f)
    f["pil_top"] = G + H - 95             # stop under the parapet band (the caps poked through it and the neon)
    ends(f, ep, wall)
    bays(ya, yb, 400, 80, G + 25, G + 420, "cafe", "black_metal", wall, mull=1, riser_mk=wall)
    solid(ya, yb, G + 420, G + 450, wall)
    awning(ya, yb, G + 446, 230.0, 75.0, "awning_red", sag=12.0)
    solid(ya, yb, floor_z(1) - 20, G + H - 40, wall)
    n = max(2, round((yb - ya) / 520))
    for k in range(1, f["nst"]):
        z = floor_z(k)
        for i in range(n):
            y = ya + (yb - ya) * (i + 0.5) / n
            if k == 1 and abs(y - (y0 + y1) / 2) < 340:
                continue                  # the sign sits here (it used to cover the bottom of this arch)
            B.face("arch0" if (i + k) % 2 else "arch1", F + 3, y, z + 220, 200, 300)
        if k == 2:
            balcony(ya, yb, z + 10)
    B.box(F, F + 43, y0, y1, G + H - 95, G + H + 60, "stone_light")      # 43: clear of the pilaster fronts (40)
    for i, mk in enumerate(("neon_pink", "neon_cyan", "neon_amber")):
        B.box(F + 43, F + 49, y0 + 20, y1 - 20, G + H - 80 + i * 18, G + H - 72 + i * 18, mk)
    light(F + 120, (y0 + y1) / 2, G + H - 60, 40.0, 900.0, (255, 120, 170))
    sign_box(f, (y0 + y1) / 2, floor_z(1) + 120, min(640.0, (yb - ya) * 0.8))
    if f.get("terrace"):
        terrace(f)


def style_heritage(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 140.0
    ya, yb = y0 + ep, y1 - ep
    core(f)
    roof(f)
    for yc in (y0 + ep / 2, y1 - ep / 2):
        end_pier(yc - ep / 2, yc + ep / 2, H, "stone")
        pilaster(yc, ep - 24, G, G + H - 40, "stone")
    paint = pal()[0]
    outs = bays(ya, yb, 330, 60, G + 25, G + 335, "cafe", paint, wall, mull=2, riser_mk=wall)
    solid(ya, yb, G + 335, G + 450, wall)
    stripe = f.get("stripe")
    for a, b in outs:      # a fabric awning per window, under the fascia sign
        awning(a - 8, b + 8, G + 352, 170.0, 62.0, f["awning"], stripe, sag=8.0)
    yc = (ya + yb) / 2
    # painted fascia board above the awnings (it used to be crossed by the awning cloth)
    B.box(F, F + 12, yc - 280, yc + 280, G + 372, G + 444, "plaster_navy" if f["awning"] == "awning_terra" else "black")
    B.box(F, F + 15, yc - 284, yc + 284, G + 444, G + 448, paint)
    B.box(F, F + 15, yc - 284, yc + 284, G + 368, G + 372, paint)
    sign_face(f, F + 12, yc, G + 408, 520, 66)
    light(F + 100, yc, G + 470, 14.0, 400.0, (255, 215, 170))
    y = y0 + ep / 2                       # bracket lantern on the end pilaster, clear of the awnings
    B.box(F + 46, F + 50, y - 8, y + 8, G + 290, G + 330, "black_metal")     # on the face of the centre rib
    B.box(F + 50, F + 92, y - 2, y + 2, G + 322, G + 326, "black_metal")
    B.box(F + 90, F + 92, y - 0.8, y + 0.8, G + 304, G + 322, "black_metal")
    B.cyl(F + 91, y, G + 300, G + 304, 13.0, "black_metal")
    B.cyl(F + 91, y, G + 268, G + 300, 11.0, "warm_disc")
    light(F + 110, y, G + 285, 22.0, 450.0)
    for k in range(1, f["nst"]):
        z = floor_z(k)
        spandrel(ya, yb, z - 40 if k > 1 else z - 20, z + 60, wall)
        bays(ya, yb, 320, 90, z + 60, z + UH - 40, "upper_dining" if k % 2 else "upper", paint, wall, mull=1, lights=False, upper=True)
        solid(ya, yb, z + UH - 40, z + UH, wall)
        if k == 1:
            balcony(ya, yb, z + 60)
    n = int((y1 - y0) // 45)
    for i in range(n + 1):             # dentils: on the wall and tight under the cornice (they floated 20 cm off it)
        y = y0 + 16 + (y1 - y0 - 32) * i / n
        B.box(F - 2, F + 36, y - 8, y + 8, G + H - 74, G + H - 52, "stone_light")
    cornice(y0, y1, G + H, "stone")


def style_arcade(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    yc = (y0 + y1) / 2
    pw = 500.0                        # half width of the passage
    ep = 150.0
    # core in two parts, leaving the passage through the full depth
    B.box(BACK, CORE_FRONT - 5, y0, yc - pw, G - 100, G + H - 20, wall)   # stone, not concrete: these are the
    B.box(BACK, CORE_FRONT - 5, yc + pw, y1, G - 100, G + H - 20, wall)   # passage walls for 19 m
    B.box(CORE_FRONT - 5, F - 20, y0 + 5, yc - pw - 5, G, FLOOR, "interior_floor")
    B.box(CORE_FRONT - 5, F - 20, yc + pw + 5, y1 - 5, G, FLOOR, "interior_floor")
    arch_top = G + 450 + 30
    B.box(BACK, F - 20, yc - pw, yc + pw, arch_top + 280, G + H - 20, "ceiling")
    B.box(BACK, F - 20, yc - pw, yc + pw, G - 10, G + 2, "paving")
    B.box(BACK, F - 40, y0, y1, G + H - 20, G + H + 1, "roof")
    for sgn in (-1, 1):
        end_pier(yc + sgn * pw - (0 if sgn > 0 else 140), yc + sgn * pw + (140 if sgn > 0 else 0), H, wall)
        pilaster(yc + sgn * (pw + 70), 130, G, G + H - 40, wall)
        ya, yb = (y0 + ep, yc - pw - 140) if sgn < 0 else (yc + pw + 140, y1 - ep)
        bays(ya, yb, 600, 70, G + 25, G + 420, "restaurant" if sgn < 0 else "cafe", "bronze", wall, mull=1, riser_mk=wall)
        solid(ya, yb, G + 420, G + 450, wall)
        canopy(ya, yb, G + 445, depth=170.0)
        for k in range(1, f["nst"]):
            z = floor_z(k)
            spandrel(ya, yb, z - 40 if k > 1 else z - 20, z + 150, wall, True)
            bays(ya, yb, 600, 70, z + 150, z + UH - 35, "upper", "bronze", wall, mull=1, lights=False, upper=True)
            solid(ya, yb, z + UH - 35, z + UH, wall)
        end_pier(y0 if sgn < 0 else y1 - ep, y0 + ep if sgn < 0 else y1, H, wall)
        pilaster(y0 + ep / 2 if sgn < 0 else y1 - ep / 2, ep - 24, G, G + H - 40, wall)
    # the bridge over the passage and a lit lintel
    solid(yc - pw, yc + pw, arch_top + 250, G + H - 40, wall)
    B.box(F - 40, F + 40, yc - pw - 20, yc + pw + 20, arch_top + 200, arch_top + 260, "stone_light")
    B.box(F, F + 20, yc - pw, yc + pw, arch_top + 180, arch_top + 200, "warm_strip")
    for i in range(7):                # festoon: wall lamps on brackets, a bulb on a sagging wire across the passage
        x = F - 300 - i * 320
        zm = G + 340 + (i % 2) * 20
        for sgn in (-1, 1):
            yl = yc + sgn * (pw - 25)
            B.box(x - 1.5, x + 1.5, min(yl, yc + sgn * pw), max(yl, yc + sgn * pw), G + 400, G + 403, "black_metal")
            B.cyl(x, yl, G + 380, G + 400, 9.0, "warm_disc")
            za_ = G + 401.0
            L = math.hypot(yc - yl, zm + 12 - za_)
            # the slab runs along +y (yaw 90); it must fall towards the bulb from either wall
            pitch = math.degrees(math.atan2(zm + 12 - za_, abs(yc - yl))) * (1 if sgn < 0 else -1)
            B.slab(x, (yl + yc) / 2, (za_ + zm + 12) / 2, L, 0.8, 0.8, "black_metal", yaw=90.0, pitch=pitch)
        B.sph(x, yc, zm, 12, 12, 12, "warm_disc")
    # shop windows along the passage walls (it was 19 m of blank wall): lit panel behind glass in a bronze frame
    for side, yaw_, ywall in ((-1, 90.0, yc - pw), (1, -90.0, yc + pw)):
        for j, xm in enumerate((F - 1000, F - 1640, F - 2160)):
            yy = ywall - side * 3.0
            B.face(("boutique", "cafe", "jewel")[(j + (side > 0)) % 3], xm, ywall - side * 1.0, G + 190, 280, 320, yaw=yaw_)
            B.face("glass", xm, yy, G + 190, 280, 320, yaw=yaw_)
            for (a_, b_, z0_, z1_) in ((xm - 150, xm + 150, G + 22, G + 30), (xm - 150, xm + 150, G + 350, G + 358),
                                       (xm - 150, xm - 140, G + 30, G + 350), (xm + 140, xm + 150, G + 30, G + 350)):
                B.box(a_, b_, min(ywall, ywall - side * 8), max(ywall, ywall - side * 8), z0_, z1_, "bronze")
            light(xm, ywall - side * 120, G + 260, 20.0, 450.0)
    B.face("warm_strip", BACK + 20, yc, G + 250, 2 * pw, 480, yaw=0.0)
    for i in range(3):
        light(F - 600 - i * 800, yc, G + 300, 45.0, 700.0)
    cornice(y0, y1, G + H)


def style_tower(f):
    """Curved corner tower at one end of the frontage plus a deco wing for the rest of the width."""
    y0, y1, H, nst = f["y0"], f["y1"], f["H"], f["nst"]
    R = min(800.0, (y1 - y0 - 100.0) / 2)
    lo = f["end"] == "lo"
    yc = y0 + R + 50.0 if lo else y1 - R - 50.0
    xc = F - R + 120.0
    top = G + H
    # The wing starts exactly where the drum meets the building line (hF), so there is no open pocket between them
    # (round 2 left a void there, with a roof slab floating over it and the shop floor glowing in it). Its end pier
    # next to the drum is widened to cover the drum's bulge behind the building line (hC), so the drum never shows
    # inside a shop.
    hF = math.sqrt(max(0.0, R * R - (F - xc) ** 2))
    hC = R if xc >= CORE_FRONT else math.sqrt(max(0.0, R * R - (CORE_FRONT - xc) ** 2))
    ep_in = max(150.0, hC - hF + 30.0)
    w0, w1 = (yc + hF, y1) if lo else (y0, yc - hF)
    core(f, floor=False)
    B.box(BACK, CORE_FRONT - 5, y0, y1, top - 20, top + 1, "roof")
    B.box(CORE_FRONT - 5, F - 40, w0, w1, top - 20, top + 1, "roof")
    B.box(CORE_FRONT - 5, F - 20, w0 + 5, w1 - 5, G, FLOOR, "interior_floor")
    if w1 - w0 > ep_in + 150.0 + 250.0:
        wf = dict(f, y0=w0, y1=w1, sign_mk=None, terrace=False, **({"ep0": ep_in} if lo else {"ep1": ep_in}))
        style_wave(wf, wing=True)
    else:                                 # too narrow for shops: a stone shoulder with one pilaster
        end_pier(w0, w1, H, f["wall"])
        pilaster((w1 - 75.0) if lo else (w0 + 75.0), 126.0, G, top - 40)
        cornice(w0, w1, top)
    wing_edge = w0 if lo else w1
    B.cyl(xc, yc, G - 100, top, R - 30, "concrete")
    # glazing rings per storey, stone slab rings between
    B.cyl(xc, yc, G + 25, G + 420, R, "drum_glass")
    for k in range(1, nst):
        z = floor_z(k)
        B.cyl(xc, yc, z + 140, z + UH - 40, R, "drum_glow")
    bands = [(G + 420, floor_z(1) + 140)]
    for k in range(1, nst - 1):
        bands.append((floor_z(k) + UH - 40, floor_z(k + 1) + 140))
    bands.append((floor_z(nst - 1) + UH - 40, top))
    for a_, b_ in bands:
        B.cyl(xc, yc, a_, b_, R + 22, "stone")
    B.cyl(xc, yc, G - 60, G + 25, R + 22, "stone")
    B.cyl(xc, yc, top - 10, top + 40, R + 45, "stone_light")
    nparts = 14
    for i in range(nparts):
        th = 360.0 * i / nparts
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        px, py = xc + (R + 4) * c, yc + (R + 4) * s
        if c < -0.5 or (lo and py > wing_edge - 50) or (not lo and py < wing_edge + 50) or (c > 0.9 and abs(py - yc) < 170):
            continue                      # (fins past the wing edge stood inside its shops; none across the door)
        B.slab(px, py, (G + top) / 2, 70, 90, top - G - 40, "stone", yaw=th)
        B.slab(px + 6 * c, py + 6 * s, (G + top) / 2, 50, 30, top - G - 140, "stone_light", yaw=th)
        B.slab(px, py, top - 25, 80, 110, 40, "bronze", yaw=th)
        B.slab(px, py, G + 14, 80, 110, 28, "bronze", yaw=th)
    # curved canopy: ring of tangent boxes, black with underlights
    nseg = 28
    rc = R + 150.0
    seg = 2 * math.pi * (R + 300.0) / nseg + 6
    for i in range(nseg):
        th = 360.0 * i / nseg
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        if c < -0.2 or (lo and yc + rc * s > wing_edge - 30) or (not lo and yc + rc * s < wing_edge + 30):
            continue
        B.slab(xc + rc * c, yc + rc * s, G + 433, 300, seg, 26, "black", yaw=th)
        B.slab(xc + (R + 295) * c, yc + (R + 295) * s, G + 424, 10, seg, 44, "black", yaw=th)
        B.slab(xc + (R + 145) * c, yc + (R + 145) * s, G + 419.5, 270, seg - 8, 1.0, "soffit_wood", yaw=th)
        downlight(xc + (R + 200) * c, yc + (R + 200) * s, G + 419)
        if i % 2 == 0:
            spot(xc + (R + 200) * c, yc + (R + 200) * s, G + 414, 30.0, 650.0)
    for th in (-50, 0, 50):
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        light(xc + (R + 150) * c, yc + (R + 150) * s, G + 360, 55.0, 750.0)
    light(xc + R - 300, yc, G + 250, 60.0, 800.0)
    # corner entrance: the door unit stands just proud of the drum's base ring, with stone cheeks back to the drum
    # and a floor behind the leaves, so no gap shows from the side
    fx = xc + R + 44.0
    dw = 200.0
    g0, g1 = door(yc, dw, G + 418, "bronze", fx=fx)
    for a_, b_ in ((g0 - 24, g0), (g1, g1 + 24)):
        B.box(xc + R - 20, fx - 4, a_, b_, G - 10, G + 418, "stone")
    B.box(xc + R - 20, fx - 20, g0, g1, G - 10, FLOOR, "interior_floor")
    # name plate standing on the canopy front
    w = min(R * 1.5, 760.0)
    px = xc + R + 130
    B.box(px - 14, px + 4, yc - w / 2 - 8, yc + w / 2 + 8, G + 446, G + 446 + w / 4 + 16, "black")
    sign_face(f, px + 4, yc, G + 454 + w / 8, w, w / 4)
    light(px + 90, yc, G + 440 + w / 4, 20.0, 450.0, (255, 215, 170))
    # lantern and pergola crown
    zl = top + 40
    B.cyl(xc, yc, zl, zl + 420, R * 0.62, "stone")
    B.cyl(xc, yc, zl + 60, zl + 360, R * 0.62 + 4, "drum_glow2")
    for i in range(8):
        th = 45.0 * i
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        B.slab(xc + (R * 0.62) * c, yc + (R * 0.62) * s, zl + 210, 40, 50, 420, "stone_light", yaw=th)
    B.cyl(xc, yc, zl + 420, zl + 450, R * 0.78, "stone_light")
    for i in range(6):
        B.slab(xc, yc, zl + 470, R * 1.9, 26, 22, "timber", yaw=30.0 * i)
    B.cyl(xc, yc, zl + 480, zl + 520, 28.0, "bronze")
    light(xc + 200, yc, zl + 220, 60.0, 900.0, (255, 200, 130))


STYLES = {"wave": style_wave, "glass": style_glass, "louvre": style_louvre, "lattice": style_lattice, "gold": style_gold,
          "neon": style_neon, "heritage": style_heritage, "arcade": style_arcade, "tower": style_tower}


# ------------------------------------------------------------------ materials
def build_assets():
    os.makedirs(SRC, exist_ok=True)
    tex = {}
    def png(maker, path, *args):
        if need(path):
            maker(path, *args)
    png(make_stone, os.path.join(SRC, "stone_v2.png"))
    tex["stone"] = import_png(os.path.join(SRC, "stone_v2.png"), "T_SF_Stone2")
    png(make_lattice, os.path.join(SRC, "lattice_v2.png"))
    tex["lattice"] = import_png(os.path.join(SRC, "lattice_v2.png"), "T_SF_Lattice2")
    for kind in ("restaurant", "boutique", "cafe", "library", "jewel", "upper", "upper_dining", "blinds"):
        png(make_panel, os.path.join(SRC, f"panel_{kind}.png"), kind)
        tex["p_" + kind] = import_png(os.path.join(SRC, f"panel_{kind}.png"), f"T_SF_Panel_{kind}")
    for kind in INT_KINDS:
        for v in range(3):
            png(make_plate, os.path.join(SRC, f"plate_{kind}{v}.png"), kind, v)
            tex[f"plate_{kind}{v}"] = import_png(os.path.join(SRC, f"plate_{kind}{v}.png"), f"T_SF_Plate_{kind}{v}")
    for v in (0, 1):
        png(make_arch, os.path.join(SRC, f"arch{v}.png"), v)
        tex[f"arch{v}"] = import_png(os.path.join(SRC, f"arch{v}.png"), f"T_SF_Arch{v}")
    LOG.append(f"textures: {len(tex)} PNGs in {SRC} (cached; SHOPX_REGEN=1 remakes them)")

    M["glass"] = flat("M_SF_Glass", (0.03, 0.045, 0.06), 0.02, spec=1.0, opacity=0.14)
    M["glass_up"] = flat("M_SF_GlassUpper", (0.02, 0.04, 0.07), 0.04, spec=0.8)
    M["concrete"] = flat("M_SF_Concrete", (0.1, 0.1, 0.1), 0.9)
    M["roof"] = flat("M_SF_Roof", (0.04, 0.04, 0.045), 0.85)
    M["black"] = flat("M_SF_Black", (0.012, 0.012, 0.013), 0.35)
    M["black_metal"] = flat("M_SF_BlackMetal", (0.02, 0.02, 0.022), 0.4, metal=0.85)
    M["black_stone"] = flat("M_SF_BlackStone", (0.025, 0.024, 0.026), 0.18)
    M["bronze"] = flat("M_SF_Bronze", (0.62, 0.42, 0.24), 0.3, metal=1.0)
    M["bronze_dark"] = flat("M_SF_BronzeDark", (0.17, 0.1, 0.05), 0.35, metal=0.9)
    M["brass_gold"] = flat("M_SF_BrassGold", (0.83, 0.62, 0.26), 0.25, metal=1.0)
    M["timber"] = flat("M_SF_Timber", (0.4, 0.22, 0.1), 0.55)
    M["deck"] = flat("M_SF_Deck", (0.26, 0.15, 0.08), 0.6)
    M["planter"] = flat("M_SF_Planter", (0.03, 0.03, 0.032), 0.5)
    M["foliage"] = flat("M_SF_Foliage", (0.035, 0.11, 0.03), 0.55, two_sided=True)
    M["interior_floor"] = flat("M_SF_InteriorFloor", (0.2, 0.1, 0.05), 0.2, glow=0.12)
    M["ceiling"] = flat("M_SF_Ceiling", (0.62, 0.57, 0.5), 0.9, glow=0.08)
    M["soffit_wood"] = flat("M_SF_SoffitWood", (0.24, 0.13, 0.06), 0.5)
    M["paving"] = flat("M_SF_Paving", (0.3, 0.28, 0.25), 0.7)
    M["steel"] = flat("M_SF_Steel", (0.56, 0.56, 0.57), 0.32, metal=1.0)
    M["paint_green"] = flat("M_SF_PaintGreen", (0.022, 0.07, 0.045), 0.35)
    M["paint_oxblood"] = flat("M_SF_PaintOxblood", (0.13, 0.022, 0.022), 0.35)
    M["paint_navy"] = flat("M_SF_PaintNavy", (0.018, 0.03, 0.065), 0.35)
    M["paint_cream"] = flat("M_SF_PaintCream", (0.66, 0.6, 0.48), 0.4)
    M["int_cream"] = flat("M_SF_IntCream", (0.62, 0.55, 0.44), 0.85, glow=0.06)
    M["int_green"] = flat("M_SF_IntGreen", (0.05, 0.12, 0.08), 0.8, glow=0.04)
    M["int_dark"] = flat("M_SF_IntDark2", (0.05, 0.04, 0.035), 0.6)
    M["int_terra"] = flat("M_SF_IntTerra", (0.34, 0.13, 0.07), 0.85, glow=0.05)
    M["awning_cream"] = flat("M_SF_AwningCream", (0.6, 0.55, 0.44), 0.85)
    M["plaster_sage"] = flat("M_SF_PlasterSage", (0.2, 0.26, 0.2), 0.8)
    M["plaster_navy"] = flat("M_SF_PlasterNavy", (0.07, 0.1, 0.16), 0.8)
    M["awning_green"] = flat("M_SF_AwningGreen", (0.04, 0.16, 0.09), 0.85)
    M["awning_terra"] = flat("M_SF_AwningTerra", (0.4, 0.13, 0.07), 0.85)
    M["awning_red"] = flat("M_SF_AwningRed", (0.32, 0.04, 0.05), 0.8)
    M["warm_strip"] = flat("M_SF_WarmStrip", (1.0, 0.6, 0.28), 0.5, glow=10.0)
    M["warm_disc"] = flat("M_SF_WarmDisc", (1.0, 0.85, 0.65), 0.5, glow=14.0)
    M["int_wood"] = flat("M_SF_IntWood", (0.2, 0.1, 0.045), 0.45)
    M["int_dark"] = flat("M_SF_IntDark", (0.035, 0.028, 0.024), 0.5)
    M["cloth_a"] = flat("M_SF_ClothA", (0.36, 0.3, 0.24), 0.8)
    M["cloth_b"] = flat("M_SF_ClothB", (0.07, 0.09, 0.15), 0.8)
    M["cloth_c"] = flat("M_SF_ClothC", (0.38, 0.1, 0.08), 0.8)
    M["cloth_d"] = flat("M_SF_ClothD", (0.1, 0.18, 0.12), 0.8)
    M["bottle"] = flat("M_SF_Bottle", (0.04, 0.12, 0.06), 0.15, glow=0.6)
    M["amber"] = flat("M_SF_Amber", (0.8, 0.4, 0.08), 0.15, glow=2.5)
    M["art_a"] = flat("M_SF_ArtA", (0.75, 0.25, 0.15), 0.6, glow=1.4)
    M["art_b"] = flat("M_SF_ArtB", (0.15, 0.4, 0.6), 0.6, glow=1.4)
    M["art_c"] = flat("M_SF_ArtC", (0.8, 0.62, 0.25), 0.6, glow=1.4)
    M["rattan"] = flat("M_SF_Rattan", (0.62, 0.38, 0.17), 0.8, glow=2.2)
    M["neon_pink"] = flat("M_SF_NeonPink", (1.0, 0.1, 0.35), 0.4, glow=22.0)
    M["neon_cyan"] = flat("M_SF_NeonCyan", (0.1, 0.75, 1.0), 0.4, glow=22.0)
    M["neon_amber"] = flat("M_SF_NeonAmber", (1.0, 0.55, 0.05), 0.4, glow=22.0)
    for key, name, tint in (("stone", "M_SF_Stone", (0.97, 0.97, 0.96)), ("sand", "M_SF_Sand", (1.0, 0.95, 0.86)),
                            ("pale", "M_SF_PaleStone", (1.03, 1.03, 1.02)), ("stone_light", "M_SF_StoneLight", (1.08, 1.07, 1.04))):
        try:
            M[key] = world_stone(name, tex["stone"], tint)
        except Exception as e:  # noqa: BLE001
            LOG.append(f"world-aligned stone failed ({key}): {e}; using a flat colour")
            M[key] = flat(name, tuple(0.6 * t for t in tint), 0.62)
    for kind in ("restaurant", "boutique", "cafe", "library", "jewel", "upper", "upper_dining"):
        M[kind] = tex_mat(f"M_SF_Panel_{kind}", tex["p_" + kind], rough=0.6, glow=3.4)
    for kind in INT_KINDS:
        for v in range(3):
            M[f"plate_{kind}{v}"] = tex_mat(f"M_SF_Plate_{kind}{v}", tex[f"plate_{kind}{v}"], rough=0.7, glow=2.6)
    M["dim_curtain"] = tex_mat("M_SF_DimCurtain", tex["p_upper"], rough=0.6, glow=0.5)
    M["dim_blinds"] = tex_mat("M_SF_DimBlinds", tex["p_blinds"], rough=0.6, glow=0.5)
    M["drum_glass"] = tex_mat("M_SF_DrumGlass", tex["p_restaurant"], (6.0, 1.0), rough=0.4, glow=2.4)
    M["drum_glow"] = tex_mat("M_SF_DrumGlow", tex["p_upper"], (8.0, 1.0), rough=0.4, glow=0.8)
    M["drum_glow2"] = tex_mat("M_SF_DrumGlow2", tex["p_upper_dining"], (6.0, 1.0), rough=0.4, glow=0.8)
    for v in (0, 1):
        M[f"arch{v}"] = tex_mat(f"M_SF_Arch{v}", tex[f"arch{v}"], rough=0.5, glow=3.2, masked=True)
    lin = lambda c: tuple((v / 255.0) ** 2.2 for v in c)  # noqa: E731
    for n, (style, fg, bg) in SIGNS.items():
        M["sb_" + slug(n)] = flat(f"M_SF_SignPlate_{slug(n)}", lin(bg), 0.4)
        M["sf_" + slug(n)] = flat(f"M_SF_SignEdge_{slug(n)}", lin(fg), 0.4, glow=16.0 if style == "neon" else 5.0)
    return tex


def lattice_mat(frontage_id, tex, w, h):
    key = "lattice_" + frontage_id
    M[key] = tex_mat(f"M_SF_Lattice_{frontage_id}", tex["lattice"], (w / 40.0, h / 40.0), rough=0.3, glow=0.8,
                     masked=True, metal=0.7)
    return key


# A TextRenderComponent's front faces +X at yaw 0 (the round-1 guess of 180 came out mirrored from the promenade), so
# the yaw is simply the direction of the sign's outward normal. Every plate here faces +x (the promenade).
TEXT_YAW_OFFSET = 0.0


LETTER_DEPTH = 5.0       # channel letters stand 5 cm off the plate
RETURN_LAYERS = 5        # dark return layers behind the lit face (1 cm apart: reads as a solid return at an angle)


def spawn_texts():
    """Every sign name as channel letters: a lit face (emissive text material) on a stack of dark returns, all
    TextRenderActors on the sign's outward normal. Crisp at any distance; the yaw is the outward normal (round 2)."""
    mats = {}
    for key, nm, mult in (("plate", "M_SF_Text", 6.0), ("neon", "M_SF_TextNeon", 14.0)):
        try:
            mats[key] = text_material(nm, mult)
        except Exception as e:  # noqa: BLE001
            mats[key] = None
            LOG.append(f"emissive text material {nm} failed ({e}); using the default text material")
    try:
        ret_mat = asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque")
    except Exception:  # noqa: BLE001
        ret_mat = None
    n = 0
    for name, x, y, z, w, h, fg, nrm in TEXTS:
        yaw = math.degrees(math.atan2(nrm[1], nrm[0])) + TEXT_YAW_OFFSET
        LOG.append(f"sign {name}: outward normal ({nrm[0]:.0f}, {nrm[1]:.0f}), text yaw {yaw:.0f}")
        neon = SIGNS[name][0] == "neon"
        ws = min(h * 0.5, w * 0.86 / (len(name) * 0.68))
        # returns: a darkened bronze of the letter colour (neon: just a dark tube backer)
        rc = (40, 30, 26) if neon else tuple(int(30 + 0.18 * c) for c in fg)
        layers = [(LETTER_DEPTH * (i + 1) / (RETURN_LAYERS + 1), rc, ret_mat, f"ret{i}") for i in range(RETURN_LAYERS)]
        layers.append((LETTER_DEPTH + 0.5, fg, mats["neon" if neon else "plate"], "face"))
        for d, col, mat, tag in layers:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x + d * nrm[0], y + d * nrm[1], z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            for prop, val in (("text", name), ("world_size", ws),
                              ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                              ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER),
                              ("text_render_color", unreal.Color(r=col[0], g=col[1], b=col[2], a=255))):
                try:
                    c.set_editor_property(prop, val)
                except Exception as e:  # noqa: BLE001
                    LOG.append(f"text {name}: {prop} not set ({e})")
            if mat is not None:
                c.set_editor_property("text_material", mat)
            try:
                c.set_editor_property("cast_shadow", tag != "face")
            except Exception:  # noqa: BLE001
                pass
            a.set_actor_label(f"{P}text_{slug(name)}" + ("" if tag == "face" else f"_{tag}"))
            a.set_folder_path(FOLDER + "/Text")
            touched.append(a)
            n += 1
    return n


# ------------------------------------------------------------------ run
def destroy_old():
    n = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    return n


def grading_skip():
    out = set()
    path = os.path.join(HERE, "city_grid_terrain.json") if HERE else ""
    try:
        import json
        if path and os.path.exists(path):
            txt = json.load(open(path))
            blob = json.dumps(txt.get("needs_grading", txt) if isinstance(txt, dict) else txt)
            for nme in CP.blocks():
                if nme.startswith("A-") and f'"{nme}"' in blob:
                    out.add(nme)
    except Exception as e:  # noqa: BLE001
        LOG.append(f"terrain json not read: {e}")
    return out


def main():
    t0 = time.time()
    tick = [t0]

    def lap(what):
        now = time.time()
        LOG.append(f"  [{what}: {now - tick[0]:.1f} s]")
        tick[0] = now
    LOG.append(f"removed {destroy_old()} old {P}* actors")
    lap("clear")
    RND.seed(11)
    tex = build_assets()
    lap("textures + materials")
    only = set(filter(None, os.environ.get("SHOPX_ONLY", "").split(",")))
    skip = grading_skip()
    paseo = sorted([n for n in CP.blocks() if CP.ZONE.get(n) == "paseo"], key=lambda n: CP.block(n)[2])
    names, count = [], 0
    for bname in paseo:
        if bname in skip or (only and bname not in only):
            LOG.append(f"block {bname}: skipped")
            continue
        x0, x1, by0, by1 = CP.block(bname)
        if abs(x1 - F) > 1:
            raise RuntimeError(f"{bname} does not touch the Paseo front line")
        plan = LAYOUT[bname]
        total = sum(p[2] for p in plan)
        if abs(total - (by1 - by0)) > 1:
            raise RuntimeError(f"{bname}: widths add up to {total}, block is {by1 - by0}")
        y = by0
        for i, (style, name, w, nst, opt) in enumerate(plan):
            fid = f"{bname}_{i}"
            f = dict(opt, style=style, name=name, y0=y, y1=y + w, nst=nst, H=height(nst), id=fid)
            lo, hi = CP.PODIUM_STOREFRONT_H
            assert lo <= f["H"] <= hi, f["H"]
            if name:
                f["sign_mk"] = slug(name)
                names.append(name)
            if style == "lattice":
                f["lattice_mk"] = lattice_mat(fid, tex, w - 280, f["H"] - 450)
            f["interiors"] = INTERIORS.get(name, INTERIORS[None])
            CUR.update(f=f, n=0)
            STYLES[style](f)
            count += 1
            y += w
        LOG.append(f"block {bname}: " + ", ".join(f"{p[0]}({p[1] or '-'})" for p in plan))
    lap("layout")
    k, n = B.flush()
    LOG.append(f"{count} frontages, {len(names)} invented names: {', '.join(names)}")
    LOG.append(f"{n} instances in {k} instanced actors")
    lap("instanced meshes")
    nspot = sum(1 for L_ in LIGHTS if L_[6] is not None)
    LOG.append(f"{spawn_lights()} lights ({nspot} soffit spots)")
    lap("lights")
    LOG.append(f"{spawn_texts()} sign text actors (channel letters)")
    lap("signs")
    LOG.append(f"{len(touched)} actors made in {time.time() - t0:.1f} s")


try:
    main()
except Exception:  # noqa: BLE001
    LOG.append("ERROR\n" + traceback.format_exc())
    unreal.log_error("street_storefronts failed, see street_storefronts.txt")
finally:
    out = (os.path.splitext(__file__)[0] if "__file__" in globals() else "street_storefronts") + ".txt"
    try:
        with open(out, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
    for line in LOG:
        unreal.log(line)
