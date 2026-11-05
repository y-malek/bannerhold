# Compare recovered sprites to the truth after snapping colours to the truth's own colours (oracle palette).
import sys, glob, os
from PIL import Image
g = sys.argv[1]
t = Image.open(g + "/truth.png").convert("RGBA")
pal = sorted({p[:3] for p in t.getdata() if p[3]})
def near(c): return min(pal, key=lambda q: sum((a - b) ** 2 for a, b in zip(c, q)))
def score(path):
    a = Image.open(path).convert("RGBA")
    if a.size != t.size: return f"{os.path.relpath(path, g)}: size {a.size} (truth {t.size})"
    pa, pt = a.load(), t.load(); vis = alpha_ok = col_ok = 0
    for y in range(t.height):
        for x in range(t.width):
            u, v = pa[x, y], pt[x, y]
            if u[3] or v[3]:
                vis += 1; ao = (u[3] > 0) == (v[3] > 0); alpha_ok += ao
                col_ok += ao and (v[3] == 0 or near(u[:3]) == v[:3])
    alphas = sorted({p[3] for p in a.getdata()})
    return f"{os.path.relpath(path, g)}: alpha match {alpha_ok}/{vis}, exact after palette snap {col_ok}/{vis}, alpha values {alphas[:6]}"
for p in sorted(glob.glob(g + "/*.sg*.png") + glob.glob(g + "/asf_*/*.png")):
    if "swatch" in p: continue
    print(score(p))
