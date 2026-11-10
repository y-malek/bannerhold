#!/usr/bin/env python3
"""Recode a cloth drawn in a non-team colour into the team slot (ART_BIBLE.md 4.4).

PixelLab sometimes paints the team cloth (a sash, a belt, a loincloth) in a faction colour instead of the team ramp, so
it never turns red on the enemy side. This finds the connected pieces of the given colours that are at least --min
pixels (so small accents such as glowing eyes stay), and maps their colours, darkest to lightest, onto the team A ramp
with its alpha codes (252 dark, 253 mid, 254 light). Every other pixel is unchanged.

Usage:
    python tools/art/team_cloth.py IN.png --colors 008589,00A8A5,00CBC0 [--min 15] [--box X0,Y0,X1,Y1] [--out OUT.png]
Prints {"recoded": n, "pieces": [...]} as JSON.
"""
import argparse
import json

from PIL import Image

TEAM = [((0x1E, 0x2E, 0x77), 252), ((0x37, 0x74, 0xD4), 253), ((0x7E, 0xCF, 0xF6), 254)]
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def luma(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def recode(im, colors, min_px, box=None):
    """box (x0, y0, x1, y1), inclusive: only pieces lying wholly inside it are recoded (a banner, not a basin)."""
    im = im.convert("RGBA")
    p = im.load()
    want = set(colors)
    cells = {(x, y) for y in range(im.height) for x in range(im.width) if p[x, y][3] and p[x, y][:3] in want}
    seen, pieces = set(), []
    for c in sorted(cells):
        if c in seen:
            continue
        stack, part = [c], []
        seen.add(c)
        while stack:
            x, y = stack.pop()
            part.append((x, y))
            for dx, dy in N4:
                q = (x + dx, y + dy)
                if q in cells and q not in seen:
                    seen.add(q)
                    stack.append(q)
        inside = box is None or all(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in part)
        if len(part) >= min_px and inside:
            pieces.append(part)
    used = sorted({p[q][:3] for part in pieces for q in part}, key=luma)
    # darkest to the dark code, lightest to the light code, anything between to the mid
    to = {}
    for i, col in enumerate(used):
        k = 0 if i == 0 else (2 if i == len(used) - 1 and len(used) > 1 else 1)
        to[col] = TEAM[k]
    n = 0
    for part in pieces:
        for q in part:
            rgb, a = to[p[q][:3]]
            p[q] = rgb + (a,)
            n += 1
    return im, n, [len(part) for part in pieces]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--colors", required=True, help="comma-separated hex colours of the cloth")
    ap.add_argument("--min", type=int, default=15, help="smallest piece recoded (smaller pieces are accents)")
    ap.add_argument("--box", type=lambda s: tuple(int(v) for v in s.split(",")),
                    help="x0,y0,x1,y1 (inclusive): recode only pieces wholly inside this box")
    ap.add_argument("--out")
    a = ap.parse_args()
    cols = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in a.colors.replace("#", "").split(",")]
    im, n, pieces = recode(Image.open(a.image), cols, a.min, a.box)
    im.save(a.out or a.image)
    print(json.dumps({"recoded": n, "pieces": pieces}))


if __name__ == "__main__":
    main()
