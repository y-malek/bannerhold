#!/usr/bin/env python3
"""Compare a candidate palette with the master palette (ART_BIBLE.md 4.1).

It chose guildhall-256 over BLK-NX64 (Appendix B #14; the result is docs/art/proposals/guildhall-256/review.png).

Reads a .hex palette (one RRGGBB per line, the PixelLab and Lospec format) and prints, next to the
master palette's figures: near-neutral colours, the closest pair, the ramps (runs of rising OKLab
lightness in file order) and where the outline and team colours would land. Then it snaps the raw
PixelLab v3 output kept in assets/**/source/style_reference.png (those not already drawn in the master
palette) to both palettes and reports the mean and 95th-percentile OKLab error.

Writes review.png next to the .hex file: both palettes as swatches, and each raw sprite with its two
snapped copies at 5x on the lane path colour.

Usage:
    python tools/art/compare_palettes.py path/to/candidate.hex
"""
import glob
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw  # noqa: E402

import artlib as A  # noqa: E402
from check_sprites import oklab  # noqa: E402

NEUTRAL_C = 0.02     # OKLab chroma below which a colour reads as grey
S = 5
SW = 20              # swatch size
PATH = A.hex_rgb("#755C5D")
INK = A.hex_rgb("#FFFFFF")


def load_hex(path):
    with open(path, encoding="utf-8") as f:
        return [A.hex_rgb(line.strip()) for line in f if line.strip()]


def hexs(c):
    return "#%02X%02X%02X" % c


def ramps(lab):
    """Runs of rising lightness in file order: how .hex palettes list their ramps."""
    runs, cur = [], [0]
    for i in range(1, len(lab)):
        if lab[i][0] < lab[i - 1][0]:
            runs.append(cur)
            cur = [i]
        else:
            cur.append(i)
    return runs + [cur]


def nearest(o, lab):
    k = min(range(len(lab)), key=lambda i: math.dist(o, lab[i]))
    return k, math.dist(o, lab[k])


def describe(name, pal):
    lab = [oklab(c) for c in pal]
    pair = min(math.dist(lab[i], lab[j]) for i in range(len(lab)) for j in range(i + 1, len(lab)))
    grey = sum(math.hypot(o[1], o[2]) < NEUTRAL_C for o in lab)
    long_ramps = sum(len(r) >= 5 for r in ramps(lab))
    print(f"{name}: {len(pal)} colours ({len(set(pal))} unique), {grey} near-neutral, closest pair dE {pair:.3f}, "
          f"{long_ramps} ramps of 5+ steps")
    return lab


def snap(im, pal, lab):
    """im snapped to pal by OKLab distance, and its per-pixel errors sorted."""
    cache, out, err = {}, [], []
    for p in im.getdata():
        if p[3] < 128:
            out.append((0, 0, 0, 0))
            continue
        if p[:3] not in cache:
            cache[p[:3]] = nearest(oklab(p[:3]), lab)
        k, e = cache[p[:3]]
        out.append(pal[k] + (255,))
        err.append(e)
    s = Image.new("RGBA", im.size)
    s.putdata(out)
    return s, sorted(err)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    name = os.path.splitext(os.path.basename(path))[0]
    cand = load_hex(path)
    colors, allowed, _ = A.master()
    blk = [A.hex_rgb(c["hex"]) for c in colors]
    lb = describe("master", blk)
    lc = describe(name, cand)

    print(f"Where today's outline and team colours land in {name}:")
    teams = A.load_json(A.PALETTES, "palette_factions.json")["teams"]
    marks = [("outline", A.P("night_navy"))]
    marks += [(f"team {t} {step}", h) for t, v in teams.items() for step, h in zip(("dark", "mid", "light"), v["ramp"])]
    for label, h in marks:
        k, e = nearest(oklab(A.hex_rgb(h)), lc)
        print(f"  {label:16s} {h.upper()} -> {hexs(cand[k])}  dE {e:.3f}")

    print("Raw PixelLab v3 output snapped (mean / 95th percentile OKLab error, colours after):")
    rows = []
    for p in sorted(glob.glob(os.path.join(A.ROOT, "assets", "**", "source", "style_reference.png"), recursive=True)):
        im = Image.open(p).convert("RGBA")
        if all(hexs(q[:3]) in allowed for q in im.getdata() if q[3] >= 128):
            continue  # already drawn in the master palette: nothing to compare
        asset = os.path.basename(os.path.dirname(os.path.dirname(p)))
        line = f"  {asset:14s}"
        snapped = [im]
        for label, pal, lab in (("master", blk, lb), (name, cand, lc)):
            s, e = snap(im, pal, lab)
            n = len({q for q in s.getdata() if q[3]})
            line += f" | {label} {sum(e) / len(e):.3f} / {e[int(len(e) * 0.95)]:.3f}, {n} colours"
            snapped.append(s)
        print(line)
        rows.append((asset, snapped))

    cols = 64
    cw = max([im.width for _, ims in rows for im in ims] + [1]) * S + 16
    width = max(16 + cols * SW, 16 + 3 * (cw + 12))
    swatch_h = sum(math.ceil(len(p) / cols) * SW + 36 for p in (blk, cand))
    rows_h = sum(max(im.height for im in ims) * S + 30 for _, ims in rows)
    sheet = Image.new("RGBA", (width, 60 + swatch_h + rows_h + 40), A.rgb("night_navy") + (255,))
    d = ImageDraw.Draw(sheet)
    d.text((16, 12), f"master palette vs {name}", fill=INK, font=A.font(18))
    y = 48
    for label, pal in (("master", blk), (name, cand)):
        d.text((16, y), f"{label}: {len(pal)} colours, file order", fill=INK, font=A.font(13))
        y += 22
        for i, c in enumerate(pal):
            x, yy = 16 + (i % cols) * SW, y + (i // cols) * SW
            d.rectangle([x, yy, x + SW - 2, yy + SW - 2], fill=c + (255,))
        y += math.ceil(len(pal) / cols) * SW + 14
    labels = ["raw PixelLab v3", "snapped to the master", f"snapped to {name}"]
    for asset, ims in rows:
        h = max(im.height for im in ims) * S
        for k, im in enumerate(ims):
            x = 16 + k * (cw + 12)
            d.text((x, y), f"{asset}: {labels[k]}", fill=INK, font=A.font(12))
            box = Image.new("RGBA", (cw, h + 8), PATH + (255,))
            box.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (8, 4))
            sheet.alpha_composite(box, (x, y + 16))
        y += h + 30
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "review.png")
    sheet.save(out)
    print(f"Wrote {os.path.relpath(out, A.ROOT)}")


if __name__ == "__main__":
    main()
