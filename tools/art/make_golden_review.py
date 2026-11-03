#!/usr/bin/env python3
"""Write the golden-sample review sheet (docs/art/golden_sample/review_masters.png).

One row per golden asset (tools/art/make_art_lab.py GOLDEN and BUILDING): the scale blockout, the master
still for team A and team B, and its silhouette, all at 1x and 4x on the lane path colour; the blockout
comparison of ART_BIBLE.md 21.6. An asset without a master.png shows its blockout and "not generated"; a master
drawn at another pixel density than the spec's is labelled with its density and "to regenerate".
When the art lab has run, its capture at the logical view is copied next to the sheet.

Usage:
    python tools/art/make_golden_review.py
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw  # noqa: E402

import artlib as A  # noqa: E402
import build_register as R  # noqa: E402
import make_art_lab as L  # noqa: E402
import make_reference_sheets as M  # noqa: E402

OUT = os.path.join(A.DOCS_ART, "golden_sample")
S = 4
PATH = A.hex_rgb("#755C5D")
INK = A.hex_rgb("#FFFFFF")


def teams(im):
    """The master with its team codes painted in team A and team B, and its silhouette."""
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    out = []
    for t in ("a", "b"):
        ramp = [A.hex_rgb(h) for h in fac["teams"][t]["ramp"]]
        c = im.copy()
        p = c.load()
        for y in range(c.height):
            for x in range(c.width):
                r, g, b, a = p[x, y]
                if 252 <= a <= 254:
                    p[x, y] = ramp[a - 252] + (255,)
        out.append(c)
    sil = Image.new("RGBA", im.size)
    sil.putdata([(0, 0, 0, 255) if px[3] else (0, 0, 0, 0) for px in im.getdata()])
    return out + [sil]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [M.ENTS[i] for i in L.GOLDEN] + [next(x for x in M.STRUCTS if x["id"] == L.BUILDING)]
    cells = []
    for e in rows:
        blk = (M.render_structure(e) if e["cat"] == "structure" else M.render(e)).convert("RGBA")
        mp = os.path.join(A.ROOT, R.asset_dir(e), "master.png")
        ims = [blk] + (teams(Image.open(mp).convert("RGBA")) if os.path.isfile(mp) else [])
        cells.append((e, ims))
    cw = max(im.width for _, ims in cells for im in ims)
    rh = [max(im.height for im in ims) * S + 28 for _, ims in cells]
    width = 8 + 4 * (cw * S + cw + 12)
    sheet = Image.new("RGBA", (width, sum(rh) + 8), A.hex_rgb("#101E39") + (255,))
    d = ImageDraw.Draw(sheet)
    y = 8
    for (e, ims), h in zip(cells, rh):
        name = e.get("name") or e["id"]
        m = R.manifest(e)
        stale = (f"; master at {m.get('px_per_wu')} px per tile on {m['canvas'][0]}x{m['canvas'][1]}: to regenerate"
                 if len(ims) > 1 and R.to_regenerate(m) else "")
        d.text((8, y), f"{name}  ({e['cat']}, canvas {e['canvas'][0]}x{e['canvas'][1]} at {A.PX_PER_WU} px per tile{stale})",
               fill=INK, font=A.font(12))
        labels = ["blockout", "team A", "team B", "silhouette"]
        for k, im in enumerate(ims):
            x = 8 + k * (cw * S + cw + 12)
            box = Image.new("RGBA", (cw * S + cw + 4, h - 20), PATH + (255,))
            box.alpha_composite(im, (2, h - 22 - im.height))
            box.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (cw + 4, h - 22 - im.height * S))
            sheet.alpha_composite(box, (x, y + 16))
            d.text((x + cw + 6, y + 18), labels[k], fill=INK, font=A.font(10))
        if len(ims) == 1:
            d.text((8 + cw * S + cw + 20, y + h // 2), "not generated", fill=INK, font=A.font(12))
        y += h
    sheet.save(os.path.join(OUT, "review_masters.png"))
    tag = "%dx%d" % A.VIEW
    cap = os.path.join(A.ROOT, "out", "art_lab", f"lab_imported_{tag}.png")
    if os.path.isfile(cap):
        shutil.copyfile(cap, os.path.join(OUT, f"art_lab_{tag}.png"))
    print(f"Wrote {os.path.relpath(OUT, A.ROOT)}/review_masters.png" + (f" and art_lab_{tag}.png" if os.path.isfile(cap) else ""))


if __name__ == "__main__":
    main()
