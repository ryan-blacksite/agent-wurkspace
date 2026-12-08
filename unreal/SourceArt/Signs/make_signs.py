"""Draw the stairwell door signs as PNGs (run with any Python that has Pillow):  python make_signs.py
Writes rooftop_access.png next to this file. The sign follows the usual safety-sign layout: a red plate with white
lettering and a white inner border, 1000 x 700 px for a 50 x 35 cm plate."""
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
