"""Side-by-side preview: picture crop | render. usage: python3 sidebyside.py picture.png x0,y0,x1,y1 render.png out.png [height]"""
import sys
from PIL import Image, ImageDraw

pic, box, ren, out = sys.argv[1:5]
h = int(sys.argv[5]) if len(sys.argv) > 5 else 640
a = Image.open(pic).convert("RGB").crop(tuple(int(v) for v in box.split(",")))
b = Image.open(ren).convert("RGB")
a = a.resize((max(1, round(a.width * h / a.height)), h), Image.LANCZOS)
b = b.resize((max(1, round(b.width * h / b.height)), h), Image.LANCZOS)
im = Image.new("RGB", (a.width + b.width + 12, h + 28), (24, 24, 24))
im.paste(a, (0, 28)); im.paste(b, (a.width + 12, 28))
d = ImageDraw.Draw(im)
d.text((8, 8), "picture", fill=(230, 230, 230)); d.text((a.width + 20, 8), "kit render", fill=(230, 230, 230))
im.save(out, optimize=True)
print(out, im.size)
