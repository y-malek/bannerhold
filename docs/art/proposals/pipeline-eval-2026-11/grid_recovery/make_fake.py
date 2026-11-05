# Make "fake pixel art" inputs from a true 1x sprite: non-integer scale, soft edges, noise (like image-model output).
import sys, random
from PIL import Image, ImageFilter
g = sys.argv[1]
t = Image.open(g + "/truth.png").convert("RGBA")
random.seed(7)
for name, s, blur, noise in [("int8_clean", 8.0, 0, 0), ("f17_24_soft", 17.24, 1.2, 6), ("f21_3_soft", 21.3, 1.6, 8)]:
    w = round(t.width * s); h = round(t.height * s)
    im = t.resize((w, h), Image.NEAREST)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if noise:
        px = im.load()
        for y in range(h):
            for x in range(w):
                r, gg, b, a = px[x, y]
                n = random.randint(-noise, noise)
                px[x, y] = (max(0, min(255, r + n)), max(0, min(255, gg + n)), max(0, min(255, b + n)), a)
    im.save(f"{g}/{name}.png")
    print(name, im.size)
