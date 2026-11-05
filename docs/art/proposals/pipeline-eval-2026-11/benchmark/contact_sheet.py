#!/usr/bin/env python3
"""Gate 3 benchmark: one contact sheet per unit (master, then each strip), at 1x and 4x, team A and team B.

Usage (from the repository root):
    python docs/art/proposals/pipeline-eval-2026-11/benchmark/contact_sheet.py squire [sellsword ...] [--suffix _b]
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
from PIL import Image, ImageDraw  # noqa: E402

import artlib as A  # noqa: E402
import check_sprites as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ["master", "rise", "idle", "walk", "attack", "build", "death"]
GROUND = A.hex_rgb("#755C5D") + (255,)
S = 4


def team(im, side):
    """Alpha 252-254 are team A codes; show them as team B for side b, then make the alpha 1-bit."""
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    ramp_b = [A.hex_rgb(h) for h in fac["teams"]["b"]["ramp"]]
    out = im.copy()
    p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = p[x, y]
            if a in (252, 253, 254):
                p[x, y] = (ramp_b[a - 252] + (255,)) if side == "b" else (r, g, b, 255)
            elif a:
                p[x, y] = (r, g, b, 255)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("units", nargs="+")
    ap.add_argument("--suffix", default="")
    a = ap.parse_args()
    for u in a.units:
        d = os.path.join(HERE, u)
        rows = []
        for name in ORDER:
            f = os.path.join(d, (name if name == "master" else name + a.suffix) + ".png")
            if os.path.exists(f):
                rows.append((name, Image.open(f).convert("RGBA")))
        ch = rows[0][1].height
        cw = (C.spec_for(u) or {}).get("canvas", [ch, ch])[0]
        width = max(im.width for _, im in rows) * (S + 1) + 24
        height = sum(ch * (S + 1) * 2 + 20 for _ in rows) + 8
        sheet = Image.new("RGBA", (width, height), GROUND)
        dr = ImageDraw.Draw(sheet)
        y = 4
        for name, im in rows:
            dr.text((4, y), name, fill=(255, 255, 255, 255))
            y += 12
            for side in ("a", "b"):
                t = team(im, side)
                sheet.alpha_composite(t, (4, y))
                big = t.resize((t.width * S, t.height * S), Image.NEAREST)
                sheet.alpha_composite(big, (t.width + 16, y))
                for k in range(1, t.width // cw):  # frame dividers on the 4x copy
                    x = t.width + 16 + k * cw * S
                    dr.line([(x, y), (x, y + ch * S - 1)], fill=(60, 45, 46, 255))
                y += ch * S + 4
        sheet = sheet.crop((0, 0, width, y + 4))
        out = os.path.join(d, f"contact_sheet{a.suffix}.png")
        sheet.save(out)
        print(out, sheet.size)


if __name__ == "__main__":
    main()
