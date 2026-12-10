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
InstancedStaticMeshComponent per mesh+material), a few dozen actors in all, plus ~70 small shadowless warm lights.

Label prefix shopx_, folder City/Storefronts, assets /Game/City/Storefronts (materials, Textures/). PNGs are written
to <project>/SourceArt/Storefronts and cached (SHOPX_REGEN=1 remakes them). Sign names are TextRenderActors on
lit plates. Dev aid: SHOPX_ONLY="A-N2,A-S1" builds only those blocks.
"""
import importlib
import math
import os
import random
import struct
import sys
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
             ("heritage", "HALCYON COFFEE", 3200, 3, dict(wall="plaster_sage", awning="awning_green"))],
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


def flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False, spec=None, opacity=None):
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


def tex_mat(name, tex, tiles=(1.0, 1.0), rough=0.5, glow=0.0, glow_pow=None, masked=False, metal=0.0):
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


def text_material():
    """The engine's default text material, duplicated once with an emissive term (vertex colour x 6)."""
    m = asset(f"{GAME}/M_SF_Text")
    if m is None:
        src = asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque")
        m = tools.duplicate_asset("M_SF_Text", GAME, src)
        vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 500)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500)
        mel.connect_material_expressions(vc, "", mul, "A")
        mel.connect_material_expressions(const(m, 6.0, -600, 600), "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
        mel.recompile_material(m)
    return m


def world_stone(name, tex, tint, rough=0.62):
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
    LIGHTS.append((x, y, z, cd, radius, color))


def spawn_lights():
    for i, (x, y, z, cd, radius, color) in enumerate(LIGHTS):
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity", cd)
        c.set_editor_property("attenuation_radius", radius)
        c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(f"{P}light_{i:03d}")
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
CUR = {"f": None, "n": 0}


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
    B.face(f"plate_{kind}{v}", xb, yc, zc, w, h)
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
        B.box(F - d + 8, F - d + 40, ya + 0.1 * w, yb - 0.1 * w, fl + 150, fl + 156, "int_wood")
        B.box(F - d + 8, F - d + 40, ya + 0.1 * w, yb - 0.1 * w, fl + 215, fl + 221, "int_wood")
    elif kind == "rack":
        for xr, mats in ((F - 330, ("cloth_a", "cloth_b", "cloth_c", "cloth_d")), (F - 440, ("cloth_d", "cloth_a", "cloth_c"))):
            B.box(xr, xr + 3, ya_, yb_, fl + 172, fl + 176, "black_metal")
            n = int((yb_ - ya_) // 20)
            for i in range(n):
                y = ya_ + 10 + i * 20
                zt = fl + 170
                B.box(xr - 18, xr + 18, y - 4, y + 4, zt - RND.randint(75, 115), zt, RND.choice(mats))
        for y in (ya_, yb_):
            B.box(xr - 2, xr + 2, y - 2, y + 2, fl, fl + 176, "black_metal")
        B.box(F - d + 8, F - d + 60, ya_, yb_, fl + 100, fl + 106, "int_wood")
        B.box(F - d + 8, F - d + 60, ya_, yb_, fl + 170, fl + 176, "int_wood")
    elif kind == "gallery":
        n = max(2, int(w // 170))
        for i in range(n):
            y = ya + w * (i + 0.5) / n
            zc_ = fl + 175 + RND.randint(-15, 25)
            aw, ah = RND.randint(70, 110), RND.randint(80, 130)
            B.box(xb + 4, xb + 14, y - aw / 2 - 5, y + aw / 2 + 5, zc_ - ah / 2 - 5, zc_ + ah / 2 + 5, "black")
            B.box(xb + 14, xb + 16, y - aw / 2, y + aw / 2, zc_ - ah / 2, zc_ + ah / 2, RND.choice(("art_a", "art_b", "art_c")))
            B.cyl(xb + 40, y, z1 - 24, z1 - 12, 6.0, "warm_disc")
        B.box(F - 330, F - 250, yc - 40, yc + 40, fl, fl + 80, "stone_light")
        B.sph(F - 290, yc, fl + 125, 28, 28, 40, "brass_gold")
    elif kind == "bar":
        for zs in (fl + 110, fl + 170, fl + 230):
            B.box(F - d + 10, F - d + 52, ya_, yb_, zs, zs + 5, "int_wood")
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
        B.box(F - d + 8, F - d + 50, ya_, yb_, fl + 60, fl + 66, "int_wood")
        B.box(F - d + 8, F - d + 50, ya_, yb_, fl + 140, fl + 146, "int_wood")


RND = random.Random(11)
DIM = {"upper": "dim_curtain", "upper_dining": "dim_blinds"}


def bay(ya, yb, z0, z1, panel, frame="black_metal", mull=1, ft=8.0, upper=False):
    """One window. Ground floor: glass over a glowing back panel (a lit shop). Upper floor (upper=True): the glass
    sits only 45 cm back so it reads from the street; about 30% have a dim interior panel (curtains or blinds, glow
    0.5), the rest are dark reflective glass; a sill and a thicker frame."""
    yc, zc = (ya + yb) / 2, (z0 + z1) / 2
    if upper:
        gx = F - 42.0
        if RND.random() < 0.3:
            B.face("glass", gx, yc, zc, yb - ya, z1 - z0)
            B.face(DIM.get(panel, "dim_curtain"), gx - 14, yc, zc, yb - ya, z1 - z0)
        else:
            B.face("glass_up", gx, yc, zc, yb - ya, z1 - z0)
        B.box(F - 62, F + 8, ya - 4, yb + 4, z0 - 9, z0 + 1, "stone_light")
        x0, x1, ft = F - 56, F - 24, 12.0
    else:
        B.face("glass", GLASSX, yc, zc, yb - ya, z1 - z0)
        interior(ya, yb, z0, z1)
        x0, x1 = F - 22, F - 4
    B.box(x0, x1, ya, yb, z1 - ft, z1, frame)
    B.box(x0, x1, ya, yb, z0, z0 + ft, frame)
    B.box(x0, x1, ya, ya + ft, z0, z1, frame)
    B.box(x0, x1, yb - ft, yb, z0, z1, frame)
    for i in range(1, mull + 1):
        y = ya + (yb - ya) * i / (mull + 1)
        B.box(x0, x1, y - 4, y + 4, z0, z1, frame)


def bays(ya, yb, bw, pw, z0, z1, panel, frame="black_metal", pier="stone", mull=1, lights=True, upper=False):
    n = max(1, round((yb - ya) / bw))
    w = (yb - ya - pw * (n - 1)) / n
    out = []
    for i in range(n):
        a = ya + i * (w + pw)
        bay(a, a + w, z0, z1, panel, frame, mull, upper=upper)
        out.append((a, a + w))
        if i < n - 1:
            solid(a + w, a + w + pw, z0 - 30, z1 + 30, pier)
        if lights and i % 2 == 0 and z0 < G + 100:
            light(F - 330, a + w / 2, G + 270, 55.0, 700.0)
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
    TEXTS.append((f["name"], x + 3.5, yc, zc, w, h, SIGNS[f["name"]][1], normal))


def sign_box(f, yc, zc, w, depth=26.0, mk=None):
    """An illuminated sign: black box body, bronze edge, lit text face."""
    h = w / 4.0
    B.box(F, F + depth, yc - w / 2 - 6, yc + w / 2 + 6, zc - h / 2 - 6, zc + h / 2 + 6, "black")
    B.box(F + depth, F + depth + 3, yc - w / 2 - 6, yc + w / 2 + 6, zc + h / 2 + 3, zc + h / 2 + 6, "bronze")
    B.box(F + depth, F + depth + 3, yc - w / 2 - 6, yc + w / 2 + 6, zc - h / 2 - 6, zc - h / 2 - 3, "bronze")
    sign_face(f, F + depth, yc, zc, w, h)
    light(F + 120, yc, zc - h / 2 - 60, 18.0, 450.0, (255, 215, 170))


def canopy(ya, yb, zt, depth=210.0, mk="black", lights=True):
    """A deep flat canopy over the shop windows, with downlight discs under it."""
    B.box(F - 10, F + depth, ya, yb, zt - 26, zt, mk)
    B.box(F + depth - 8, F + depth, ya, yb, zt - 40, zt, mk)
    n = max(1, int((yb - ya) // 260))
    for i in range(n):
        y = ya + (yb - ya) * (i + 0.5) / n
        B.cyl(F + depth - 70, y, zt - 28, zt - 26, 7.0, "warm_disc")
        B.cyl(F + 70, y, zt - 28, zt - 26, 7.0, "warm_disc")


def cornice(y0, y1, zt, mk="stone_light", over=45.0):
    B.box(F - 40, F + over, y0, y1, zt - 40, zt + 60, mk)
    B.box(F - 40, F + over + 12, y0, y1, zt - 52, zt - 40, "bronze")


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
    for i in range(nr + 1):
        y = y0 + 30 + (y1 - y0 - 60) * i / nr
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
    B.box(BACK, F - 40, y0, y1, z0 - 20, z0, "roof")


def core(f, y0=None, y1=None):
    y0 = f["y0"] if y0 is None else y0
    y1 = f["y1"] if y1 is None else y1
    B.box(BACK, CORE_FRONT, y0, y1, G - 100, G + f["H"] - 20, "concrete")
    B.box(CORE_FRONT, F - 20, y0, y1, G, G + 14, "interior_floor")


def ends(f, ep, wall, pil=True):
    for yc in (f["y0"] + ep / 2, f["y1"] - ep / 2):
        solid(yc - ep / 2, yc + ep / 2, G - 50, G + f["H"] - 40, wall)
        if pil:
            pilaster(yc, ep - 24, G, G + f["H"] - 40)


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
    ends(f, ep, wall)
    spandrel(ya, yb, G - 50, G + 25, wall)
    bays(ya, yb, 420, 70, G + 25, G + 420, "restaurant" if f["name"] != "VELLUM" else "library", "bronze", wall, mull=1)
    solid(ya, yb, G + 420, G + 450, wall)
    canopy(ya, yb, G + 445)
    upper_levels(f, ya, yb, wall, wave=True, frame="bronze")
    cornice(y0, y1, G + H)
    if f.get("sign_mk") and not wing:
        sign_box(f, (y0 + y1) / 2, floor_z(1) + 75, min(640.0, (yb - ya) * 0.8))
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
    for i in range(n):
        a = ya + i * (w + 40)
        bay(a, a + w, G + 25, top, "restaurant" if i % 2 == 0 else "cafe", "black_metal", mull=2)
        B.box(F - 22, F - 4, a, a + w, floor_z(1) - 5, floor_z(1) + 5, "black_metal")
        if i < n - 1:
            solid(a + w, a + w + 40, G, top, "stone")
        if i % 2 == 0:
            light(F - 330, a + w / 2, G + 300, 70.0, 800.0)
            light(F - 330, a + w / 2, floor_z(1) + 260, 50.0, 700.0)
    solid(ya, yb, top, top + 35, wall)
    # timber slat pergola over the entrance, hanging planters
    yc = (ya + yb) / 2
    pw = min(1100.0, yb - ya - 200)
    for i in range(int(pw // 55) + 1):
        y = yc - pw / 2 + i * 55
        B.box(F, F + 320, y - 4, y + 4, G + 440, G + 458, "timber")
    B.box(F + 300, F + 316, yc - pw / 2, yc + pw / 2, G + 420, G + 460, "timber")
    for y in (yc - pw / 2 + 80, yc + pw / 2 - 80, yc):
        B.box(F + 150, F + 152, y - 0.8, y + 0.8, G + 345, G + 440, "black_metal")
        B.box(F + 125, F + 175, y - 25, y + 25, G + 318, G + 345, "planter")
        B.sph(F + 150, y, G + 306, 42, 42, 36, "foliage")
    # menu board
    B.box(F, F + 8, yb - 330, yb - 150, G + 140, G + 260, "black")
    B.face("warm_disc", F + 9, yb - 240, G + 200, 150, 100)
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
    spandrel(ya, yb, G - 50, G + 25, wall)
    bays(ya, yb, 600, 90, G + 25, G + 420, "boutique", "bronze", "stone", mull=2)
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
    sign_box(f, (y0 + y1) / 2, G + H - 115, min(760.0, (yb - ya) * 0.75), mk=f["sign_mk"])
    cornice(y0, y1, G + H, over=70.0)


def style_lattice(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    ep = 110.0
    ya, yb = y0 + ep, y1 - ep
    core(f)
    roof(f)
    ends(f, ep, wall)
    spandrel(ya, yb, G - 50, G + 25, wall)
    bays(ya, yb, 450, 60, G + 25, G + 420, "jewel", "brass_gold", "brass_gold", mull=1)
    solid(ya, yb, G + 420, G + 450, wall)
    canopy(ya, yb, G + 445, depth=150.0, mk="bronze")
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
    spandrel(ya, yb, G - 50, G + 25, wall)
    outs = bays(ya, yb, 500, 50, G + 25, G + 420, "boutique", "brass_gold", "brass_gold", mull=1)
    for a_, b_ in outs:
        light(F - 280, (a_ + b_) / 2, G + 290, 70.0, 850.0, (255, 205, 140))
        light(F + 90, (a_ + b_) / 2, G + 120, 25.0, 500.0, (255, 205, 140))
    solid(ya, yb, G + 420, G + 450, wall)
    canopy(ya, yb, G + 445, depth=130.0)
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
    ends(f, ep, wall)
    spandrel(ya, yb, G - 50, G + 25, wall)
    bays(ya, yb, 400, 80, G + 25, G + 420, "cafe", "black_metal", wall, mull=1)
    solid(ya, yb, G + 420, G + 450, wall)
    canopy(ya, yb, G + 445, depth=230.0, mk="awning_red")
    solid(ya, yb, floor_z(1) - 20, G + H - 40, wall)
    n = max(2, round((yb - ya) / 520))
    for k in range(1, f["nst"]):
        z = floor_z(k)
        for i in range(n):
            y = ya + (yb - ya) * (i + 0.5) / n
            B.face("arch0" if (i + k) % 2 else "arch1", F + 3, y, z + 220, 200, 300)
        if k == 2:
            balcony(ya, yb, z + 10)
    B.box(F, F + 40, y0, y1, G + H - 95, G + H + 60, "stone_light")
    for i, mk in enumerate(("neon_pink", "neon_cyan", "neon_amber")):
        B.box(F + 40, F + 46, y0 + 20, y1 - 20, G + H - 80 + i * 18, G + H - 72 + i * 18, mk)
    light(F + 120, (y0 + y1) / 2, G + H - 60, 40.0, 900.0, (255, 120, 170))
    sign_box(f, (y0 + y1) / 2, floor_z(1) + 75, min(640.0, (yb - ya) * 0.8))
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
        solid(yc - ep / 2, yc + ep / 2, G - 50, G + H - 40, "stone")
        pilaster(yc, ep - 24, G, G + H - 40, "stone")
    spandrel(ya, yb, G - 50, G + 25, wall)
    outs = bays(ya, yb, 330, 60, G + 25, G + 335, "cafe", "timber", wall, mull=2)
    solid(ya, yb, G + 335, G + 450, wall)
    for a, b in outs:      # transom light above each window, pitched awnings
        B.slab(F + 100, (a + b) / 2, G + 372, 200, b - a + 20, 6, f["awning"], pitch=-18.0)
        B.box(F + 188, F + 196, a - 10, b + 10, G + 332, G + 352, f["awning"])
    yc = (ya + yb) / 2
    B.box(F, F + 12, yc - 280, yc + 280, G + 345, G + 440, "plaster_navy" if f["awning"] == "awning_terra" else "black")
    sign_face(f, F + 12, yc, G + 392, 520, 100)
    light(F + 100, yc, G + 360, 14.0, 400.0, (255, 215, 170))
    y = ya + 90
    B.box(F, F + 40, y - 3, y + 3, G + 285, G + 289, "black_metal")
    B.cyl(F + 40, y, G + 255, G + 285, 12.0, "warm_disc")
    light(F + 60, y, G + 270, 22.0, 450.0)
    for k in range(1, f["nst"]):
        z = floor_z(k)
        spandrel(ya, yb, z - 40 if k > 1 else z - 20, z + 60, wall)
        bays(ya, yb, 320, 90, z + 60, z + UH - 40, "upper_dining" if k % 2 else "upper", "timber", wall, mull=1, lights=False, upper=True)
        solid(ya, yb, z + UH - 40, z + UH, wall)
        if k == 1:
            balcony(ya, yb, z + 60)
    n = int((y1 - y0) // 45)
    for i in range(n + 1):
        y = y0 + 12 + (y1 - y0 - 24) * i / n
        B.box(F + 20, F + 38, y - 8, y + 8, G + H - 75, G + H - 55, "stone_light")
    cornice(y0, y1, G + H, "stone")


def style_arcade(f):
    y0, y1, H = f["y0"], f["y1"], f["H"]
    wall = f["wall"]
    yc = (y0 + y1) / 2
    pw = 500.0                        # half width of the passage
    ep = 150.0
    # core in two parts, leaving the passage through the full depth
    B.box(BACK, CORE_FRONT, y0, yc - pw, G - 100, G + H - 20, "concrete")
    B.box(BACK, CORE_FRONT, yc + pw, y1, G - 100, G + H - 20, "concrete")
    arch_top = G + 450 + 30
    B.box(BACK, F - 20, yc - pw, yc + pw, arch_top + 280, G + H - 20, "concrete")
    B.box(BACK, F - 20, yc - pw, yc + pw, G, G + 6, "interior_floor")
    B.box(BACK, F - 40, y0, y1, G + H - 20, G + H, "roof")
    for sgn in (-1, 1):
        solid(yc + sgn * pw - (0 if sgn > 0 else 140), yc + sgn * pw + (140 if sgn > 0 else 0), G - 50, G + H - 40, wall)
        pilaster(yc + sgn * (pw + 70), 130, G, G + H - 40, wall)
        ya, yb = (y0 + ep, yc - pw - 140) if sgn < 0 else (yc + pw + 140, y1 - ep)
        spandrel(ya, yb, G - 50, G + 25, wall)
        bays(ya, yb, 600, 70, G + 25, G + 420, "restaurant" if sgn < 0 else "cafe", "bronze", wall, mull=1)
        solid(ya, yb, G + 420, G + 450, wall)
        canopy(ya, yb, G + 445, depth=170.0)
        for k in range(1, f["nst"]):
            z = floor_z(k)
            spandrel(ya, yb, z - 40 if k > 1 else z - 20, z + 150, wall, True)
            bays(ya, yb, 600, 70, z + 150, z + UH - 35, "upper", "bronze", wall, mull=1, lights=False, upper=True)
            solid(ya, yb, z + UH - 35, z + UH, wall)
        solid(y0 if sgn < 0 else y1 - ep, y0 + ep if sgn < 0 else y1, G - 50, G + H - 40, wall)
        pilaster(y0 + ep / 2 if sgn < 0 else y1 - ep / 2, ep - 24, G, G + H - 40, wall)
    # the bridge over the passage and a lit lintel
    solid(yc - pw, yc + pw, arch_top + 250, G + H - 40, wall)
    B.box(F - 40, F + 40, yc - pw - 20, yc + pw + 20, arch_top + 200, arch_top + 260, "stone_light")
    B.box(F, F + 20, yc - pw, yc + pw, arch_top + 180, arch_top + 200, "warm_strip")
    for i in range(7):                # festoon of lantern bulbs along the passage
        x = F - 300 - i * 320
        for sgn in (-1, 1):
            B.cyl(x, yc + sgn * (pw - 25), G + 380, G + 400, 9.0, "warm_disc")
        B.sph(x, yc, G + 340 + (i % 2) * 20, 12, 12, 12, "warm_disc")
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
    wing = (y1 - y0) - 2 * R - 100.0
    core(f)
    roof(f)
    if wing > 200:
        w0, w1 = (y0 + 2 * R + 100.0, y1) if lo else (y0, y1 - 2 * R - 100.0)
        wf = dict(f, y0=w0, y1=w1, sign_mk=None, terrace=False)
        style_wave(wf, wing=True)
    top = G + H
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
        if c < -0.5 or (lo and s > 0.82) or (not lo and s < -0.82):
            continue
        px, py = xc + (R + 4) * c, yc + (R + 4) * s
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
        if c < -0.2 or (lo and s > 0.9) or (not lo and s < -0.9):
            continue
        B.slab(xc + rc * c, yc + rc * s, G + 433, 300, seg, 26, "black", yaw=th)
        B.slab(xc + (R + 295) * c, yc + (R + 295) * s, G + 424, 10, seg, 44, "black", yaw=th)
        B.cyl(xc + (R + 200) * c, yc + (R + 200) * s, G + 419, G + 421, 7.0, "warm_disc")
    for th in (-50, 0, 50):
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        light(xc + (R + 150) * c, yc + (R + 150) * s, G + 360, 55.0, 750.0)
    light(xc + R - 300, yc, G + 250, 60.0, 800.0)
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

    M["glass"] = flat("M_SF_Glass", (0.03, 0.045, 0.06), 0.02, spec=1.0, opacity=0.2)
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
    M["interior_floor"] = flat("M_SF_InteriorFloor", (0.2, 0.1, 0.05), 0.2, glow=0.35)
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


def spawn_texts():
    """Every sign name as a TextRenderActor on its plate: crisp at any distance, emissive text material."""
    try:
        tm = text_material()
    except Exception as e:  # noqa: BLE001
        tm = None
        LOG.append(f"emissive text material failed ({e}); using the default text material")
    n = 0
    for name, x, y, z, w, h, fg, nrm in TEXTS:
        yaw = math.degrees(math.atan2(nrm[1], nrm[0])) + TEXT_YAW_OFFSET
        LOG.append(f"sign {name}: outward normal ({nrm[0]:.0f}, {nrm[1]:.0f}), text yaw {yaw:.0f}")
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        ws = min(h * 0.5, w * 0.86 / (len(name) * 0.68))
        for prop, val in (("text", name), ("world_size", ws),
                          ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                          ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER),
                          ("text_render_color", unreal.Color(r=fg[0], g=fg[1], b=fg[2], a=255))):
            try:
                c.set_editor_property(prop, val)
            except Exception as e:  # noqa: BLE001
                LOG.append(f"text {name}: {prop} not set ({e})")
        if tm is not None:
            c.set_editor_property("text_material", tm)
        a.set_actor_label(f"{P}text_{slug(name)}")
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
    LOG.append(f"removed {destroy_old()} old {P}* actors")
    RND.seed(11)
    tex = build_assets()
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
    k, n = B.flush()
    LOG.append(f"{count} frontages, {len(names)} invented names: {', '.join(names)}")
    LOG.append(f"{n} instances in {k} instanced actors")
    LOG.append(f"{spawn_lights()} point lights")
    LOG.append(f"{spawn_texts()} sign text actors")
    LOG.append(f"{len(touched)} actors made")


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
