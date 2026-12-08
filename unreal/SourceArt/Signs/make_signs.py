"""Draw the door signs as PNGs (run with any Python that has Pillow):  python make_signs.py
Writes next to this file:
- rooftop_access.png: the usual safety-sign layout, a red plate with white lettering and a white inner border,
  1000 x 700 px for a 50 x 35 cm plate.
- ceo_nameplate.png: an executive door plate, satin black with brass lettering and a thin brass rule,
  1200 x 300 px for a 32 x 8 cm plate.
- floor1.png .. floor9.png: the stair door plates for the tower's floors (the CEO floor is 10, the top), charcoal with a
  white numeral and caption, 1000 x 700 px.
- elevator_panel.png: the floor selector beside each elevator door, 400 x 900 px for an 18 x 40.5 cm plate. Buttons 1, 9
  and 10 are lit (the floors in use); 2 to 8 are dark and do nothing yet.
- restroom.png: floor 9's restroom door plate, satin black with white figures and RESTROOM, 600 x 600 px (15 x 15 cm).
- coffee_menu.png: floor 9's black menu board, COFFEE / ESPRESSO / PASTRY, 600 x 800 px (60 x 80 cm).
- floor9_coffee.png: floor 9's grey wall plate by the espresso bar, FLOOR / COFFEE & COLLAB / 9, 500 x 1000 px.
- wurkspace.png: the canopy sign on Kori's exterior, warm white WURKSPACE on black, 3000 x 240 px (15 x 1.2 m).
- canopy_slats.png, city_windows.png, plaza_pavers.png: the canopy's wood slats, the background towers' window grid and the plaza paving.
- floor9_mosaic.png: floor 9's coffee-shop floor tile, 20 cm squares in four greys, 1024 px for 3.2 m."""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = r"C:\Windows\Fonts\arialbd.ttf"
RED, WHITE = (178, 24, 30), (250, 250, 248)


def fit(draw, text, width, start):
    size = start
    while size > 10:
        f = ImageFont.truetype(FONT, size)
        if draw.textlength(text, font=f) <= width:
            return f
        size -= 2
    return ImageFont.truetype(FONT, size)


def sign(name, lines):
    W, H = 1000, 700
    img = Image.new("RGB", (W, H), RED)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((22, 22, W - 22, H - 22), radius=36, outline=WHITE, width=12)
    y = 0
    blocks = []
    for text, start, gap in lines:
        f = fit(d, text, W - 160, start)
        box = d.textbbox((0, 0), text, font=f)
        blocks.append((text, f, box, gap))
        y += box[3] - box[1] + gap
    y = (H - (y - blocks[-1][3])) // 2
    for text, f, box, gap in blocks:
        w = box[2] - box[0]
        d.text(((W - w) // 2 - box[0], y - box[1]), text, font=f, fill=WHITE)
        y += box[3] - box[1] + gap
    img.save(os.path.join(HERE, name))


sign("rooftop_access.png", [("ROOFTOP", 190, 26), ("ACCESS", 190, 70), ("AUTHORIZED PERSONNEL ONLY", 60, 22),
                            ("DOOR LOCKED - ALARM WILL SOUND", 46, 0)])

def nameplate(name, text):
    W, H = 1200, 300
    BLACK, BRASS = (22, 22, 24), (196, 160, 92)
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    d.rectangle((18, 18, W - 18, H - 18), outline=BRASS, width=4)
    f = fit(d, text, W - 170, 96)
    box = d.textbbox((0, 0), text, font=f)
    d.text(((W - (box[2] - box[0])) // 2 - box[0], (H - (box[3] - box[1])) // 2 - box[1]), text, font=f, fill=BRASS)
    img.save(os.path.join(HERE, name))


nameplate("ceo_nameplate.png", "CHIEF EXECUTIVE OFFICER")

def level_sign(name, big, small):
    """A floor-level plate for a stair door: charcoal with a white numeral and caption, 1000 x 700 px for 50 x 35 cm."""
    W, H = 1000, 700
    CHARCOAL = (34, 36, 38)
    img = Image.new("RGB", (W, H), CHARCOAL)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((22, 22, W - 22, H - 22), radius=36, outline=WHITE, width=10)
    fb = fit(d, big, W - 260, 340)
    fs = fit(d, small, W - 200, 84)
    bb, sb = d.textbbox((0, 0), big, font=fb), d.textbbox((0, 0), small, font=fs)
    gap = 40
    total = (bb[3] - bb[1]) + gap + (sb[3] - sb[1])
    y = (H - total) // 2
    d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y - bb[1]), big, font=fb, fill=WHITE)
    y += bb[3] - bb[1] + gap
    d.text(((W - (sb[2] - sb[0])) // 2 - sb[0], y - sb[1]), small, font=fs, fill=WHITE)
    img.save(os.path.join(HERE, name))


for n in range(1, 10):
    level_sign(f"floor{n}.png", str(n), "LOBBY" if n == 1 else "FLOOR")

LIT = {1, 9, 10}


def elevator_panel(name):
    W, H = 400, 900
    STEEL, DARK, DIM = (58, 60, 63), (30, 31, 33), (92, 94, 98)
    img = Image.new("RGB", (W, H), STEEL)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 3):          # brushed grain
        d.line((x, 0, x, H), fill=(60 + (x * 7) % 5, 62 + (x * 7) % 5, 65 + (x * 7) % 5))
    d.rounded_rectangle((10, 10, W - 10, H - 10), radius=18, outline=(120, 122, 126), width=4)
    rows = [(10, 9), (8, 7), (6, 5), (4, 3), (2, 1)]
    r = 62
    for i, pair in enumerate(rows):
        cy = 120 + i * 165
        for j, n in enumerate(pair):
            cx = 110 + j * 180
            lit = n in LIT
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=DARK, outline=WHITE if lit else DIM, width=10 if lit else 5)
            f = fit(d, str(n), 90, 70)
            b = d.textbbox((0, 0), str(n), font=f)
            d.text((cx - (b[2] - b[0]) // 2 - b[0], cy - (b[3] - b[1]) // 2 - b[1]), str(n), font=f, fill=WHITE if lit else DIM)
    img.save(os.path.join(HERE, name))


elevator_panel("elevator_panel.png")


def restroom(name):
    W = H = 600
    BLACK = (22, 23, 25)
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((14, 14, W - 14, H - 14), radius=30, outline=(90, 92, 96), width=4)
    for cx, skirt in ((205, False), (395, True)):       # two figures, the usual pictograms
        d.ellipse((cx - 34, 92, cx + 34, 160), fill=WHITE)
        if skirt:
            d.polygon([(cx - 40, 178), (cx + 40, 178), (cx + 74, 330), (cx - 74, 330)], fill=WHITE)
            d.rectangle((cx - 30, 330, cx - 10, 420), fill=WHITE)
            d.rectangle((cx + 10, 330, cx + 30, 420), fill=WHITE)
        else:
            d.rounded_rectangle((cx - 50, 178, cx + 50, 320), radius=18, fill=WHITE)
            d.rectangle((cx - 44, 300, cx - 6, 420), fill=WHITE)
            d.rectangle((cx + 6, 300, cx + 44, 420), fill=WHITE)
    d.line((300, 90, 300, 420), fill=(90, 92, 96), width=4)
    f = fit(d, "RESTROOM", W - 140, 80)
    b = d.textbbox((0, 0), "RESTROOM", font=f)
    d.text(((W - (b[2] - b[0])) // 2 - b[0], 470 - b[1]), "RESTROOM", font=f, fill=WHITE)
    img.save(os.path.join(HERE, name))


def coffee_menu(name):
    """The black menu board over floor 9's coffee counter (Taylor's concept): COFFEE / ESPRESSO / PASTRY."""
    W, H = 600, 800
    img = Image.new("RGB", (W, H), (16, 16, 17))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 78)
    y = 150
    for i, word in enumerate(("COFFEE", "ESPRESSO", "PASTRY")):
        if i:
            d.ellipse((W // 2 - 9, y + 24, W // 2 + 9, y + 42), fill=WHITE)
            y += 90
        b = d.textbbox((0, 0), word, font=f)
        d.text(((W - (b[2] - b[0])) // 2 - b[0], y - b[1]), word, font=f, fill=WHITE)
        y += 110
    img.save(os.path.join(HERE, name))


def floor9_coffee(name):
    """Floor 9's wall plate by the espresso bar (Taylor's concept): grey, FLOOR 9 / COFFEE & COLLAB, a big 9."""
    W, H = 500, 1000
    img = Image.new("RGB", (W, H), (88, 90, 94))
    d = ImageDraw.Draw(img)
    light = (236, 236, 234)
    f = ImageFont.truetype(FONT.replace("arialbd", "arial"), 70)
    d.text((50, 70), "FLOOR", font=f, fill=light)
    d.line((50, 190, W - 50, 190), fill=light, width=3)
    g = ImageFont.truetype(FONT, 48)
    d.text((50, 230), "COFFEE", font=g, fill=light)
    d.text((50, 300), "& COLLAB", font=g, fill=light)
    big = ImageFont.truetype(FONT, 380)
    d.text((40, 480), "9", font=big, fill=light)
    img.save(os.path.join(HERE, name))


def mosaic(name):
    """Floor 9's coffee-shop floor: 20 cm square tiles in four greys with light grout; 1024 px = 3.2 m."""
    import random
    random.seed(9)
    N, px = 16, 64
    img = Image.new("RGB", (N * px, N * px), (205, 206, 206))
    d = ImageDraw.Draw(img)
    greys = [(214, 215, 215), (178, 179, 180), (142, 143, 145), (112, 113, 115)]
    for i in range(N):
        for j in range(N):
            c = random.choices(greys, weights=(4, 3, 2, 1))[0]
            d.rectangle((i * px + 2, j * px + 2, i * px + px - 3, j * px + px - 3), fill=c)
    img.save(os.path.join(HERE, name))



def wurkspace(name):
    """The canopy fascia sign on Kori's exterior: warm white WURKSPACE, widely spaced, on black. 3000 x 240 px for
    a 15 m x 1.2 m fascia (the letters sit in the middle third)."""
    W, H = 3000, 240
    img = Image.new("RGB", (W, H), (10, 10, 11))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT.replace("arialbd", "arial"), 120)
    word, gap = "WURKSPACE", 26
    widths = [d.textbbox((0, 0), ch, font=f)[2] for ch in word]
    x = (W - (sum(widths) + gap * (len(word) - 1))) // 2
    b = d.textbbox((0, 0), "W", font=f)
    y = (H - (b[3] - b[1])) // 2 - b[1]
    for ch, w in zip(word, widths):
        d.text((x, y), ch, font=f, fill=(255, 238, 214))
        x += w + gap
    img.save(os.path.join(HERE, name))


def city_windows(name):
    """Window grid for the background towers: 8 bays x 16 floors, most lit warm or cool, mullions dark."""
    import random
    random.seed(21)
    bw, fh = 64, 64
    img = Image.new("RGB", (8 * bw, 16 * fh), (14, 18, 26))
    d = ImageDraw.Draw(img)
    for i in range(8):
        for j in range(16):
            r = random.random()
            c = (255, 214, 160) if r < 0.45 else ((200, 222, 255) if r < 0.65 else (34, 44, 62))
            k = random.uniform(0.55, 1.0) if r < 0.65 else 1.0
            c = tuple(int(v * k) for v in c)
            d.rectangle((i * bw + 4, j * fh + 6, i * bw + bw - 5, j * fh + fh - 10), fill=c)
    img.save(os.path.join(HERE, name))


def pavers(name):
    """The plaza's stone pavers: 60 x 120 cm slabs in close dark greys, thin joints; 1024 px = 4.8 m."""
    import random
    random.seed(5)
    px = 1024 / 480.0
    img = Image.new("RGB", (1024, 1024), (40, 41, 43))
    d = ImageDraw.Draw(img)
    for row in range(8):
        off = 60 if row % 2 else 0
        for col in range(-1, 5):
            x0 = (col * 120 + off) * px
            y0 = row * 60 * px
            g = random.randint(62, 84)
            d.rectangle((x0 + 2, y0 + 2, x0 + 120 * px - 2, y0 + 60 * px - 2), fill=(g, g, g + 2))
    img.save(os.path.join(HERE, name))


def slats(name):
    """The canopy's underside on Kori's exterior: warm wood slats with dark gaps, 8 slats in 256 px (one tile = 96 cm)."""
    img = Image.new("RGB", (256, 64), (18, 12, 8))
    d = ImageDraw.Draw(img)
    for k in range(8):
        x = k * 32
        d.rectangle((x + 4, 0, x + 27, 63), fill=(168, 104, 58))
        d.line((x + 4, 0, x + 4, 63), fill=(196, 128, 76), width=2)
    img.save(os.path.join(HERE, name))

restroom("restroom.png")
coffee_menu("coffee_menu.png")
floor9_coffee("floor9_coffee.png")
mosaic("floor9_mosaic.png")
wurkspace("wurkspace.png")
city_windows("city_windows.png")
pavers("plaza_pavers.png")
slats("canopy_slats.png")
