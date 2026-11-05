import sys
from PIL import Image
from sprite_gen.frames import extract as X
g = sys.argv[1]
t = Image.open(g + "/truth.png").convert("RGBA")
def cmp(a, b):
    if a.size != b.size: return f"size {a.size} vs truth {b.size}"
    pa, pb = a.load(), b.load(); same = op = 0
    for y in range(b.height):
        for x in range(b.width):
            ta, tb = pa[x, y], pb[x, y]
            vis = ta[3] > 0 or tb[3] > 0
            if vis:
                op += 1; same += (ta[3] > 0) == (tb[3] > 0) and (tb[3] == 0 or ta[:3] == tb[:3])
    return f"exact visible px {same}/{op}"
for name in ["int8_clean", "f17_24_soft", "f21_3_soft"]:
    im = Image.open(f"{g}/{name}.png").convert("RGBA")
    pitch, phase = X.detect_pixel_grid(im, max_pitch=48)
    out = X.grid_snap_downscale(im, pitch, detail_bias=True, phase=phase)
    out.save(f"{g}/{name}.sg.png")
    print("sprite-gen", name, "pitch", tuple(round(p, 2) for p in pitch), "->", out.size, cmp(out, t))
