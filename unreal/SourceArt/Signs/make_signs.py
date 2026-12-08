"""Draw the door signs as PNGs (run with any Python that has Pillow):  python make_signs.py
Writes next to this file:
- rooftop_access.png: the usual safety-sign layout, a red plate with white lettering and a white inner border,
  1000 x 700 px for a 50 x 35 cm plate.
- ceo_nameplate.png: an executive door plate, satin black with brass lettering and a thin brass rule,
  1200 x 300 px for a 32 x 8 cm plate.
- floor9.png: the stair door plate for floor 9 (the floor below; the CEO floor is 10), charcoal with a white "9" and caption, 1000 x 700 px."""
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


level_sign("floor9.png", "9", "FLOOR")
