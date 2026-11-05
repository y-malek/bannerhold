#!/usr/bin/env python3
"""Gate 4 environment test: one arena, defined once, built two ways (native Godot and LDtk).

This script draws the 24 x 24 ground tileset and the decals, picks the props from the PixelLab candidate sheets,
and writes arena.json: the single definition that build_native.gd (native Godot) and make_ldtk.py (LDtk) both read.
So any difference between the two outputs is the pipeline's, not the content's.

The arena is the FRONT view (tiles 14 to 54, the Bible's current square-tile layout): the Banner ring, the centre
landmarks, the enemy Gate and a tower, banners, rocks, rubble, props and a few units.

Usage (from the repository root):
    python docs/art/proposals/pipeline-eval-2026-11/environment/arena_def.py
"""
import json
import math
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
from PIL import Image, ImageDraw  # noqa: E402

import artlib as A  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CAM = os.path.join(HERE, "..", "camera", "out", "bible")
T = 24
X0 = 14                   # the view's first tile
COLS, ROWS = 40, 23       # 960 x 552: the grid is shifted up 6 px so the path (rows 9.25-13.25) fills whole rows
GRID_OY = -6              # tile grid y offset in px (9.25 tiles = 222 px = 9 rows + 6 px)
PATH_ROW0, PATH_ROWS = 9, 4
TEAM_A = {"#1E2E77": 252, "#3774D4": 253, "#7ECFF6": 254}


def rgb(h):
    return A.hex_rgb(h) + (255,)


def tiles():
    """Atlas, 8 columns: 0-2 verge, 3-5 path, 6-7 cobbles, 8 path top edge, 9 path bottom edge, 10-11 verge tufts."""
    rnd = random.Random(11)
    im = Image.new("RGBA", (8 * T, 2 * T), (0, 0, 0, 0))

    def tile(k, base, specks, edge=None):
        x0, y0 = (k % 8) * T, (k // 8) * T
        d = ImageDraw.Draw(im)
        d.rectangle((x0, y0, x0 + T - 1, y0 + T - 1), fill=rgb(base))
        for _ in range(specks[0]):
            x, y = rnd.randrange(1, T - 2), rnd.randrange(1, T - 2)
            d.point((x0 + x, y0 + y), fill=rgb(specks[1]))
            d.point((x0 + x, y0 + y + 1), fill=rgb(specks[2]))
        if edge:
            ys = range(0, 3) if edge == "top" else range(T - 3, T)
            for x in range(T):
                for y in ys:
                    if (y == (0 if edge == "top" else T - 1)) or rnd.random() < 0.45:
                        d.point((x0 + x, y0 + y), fill=rgb("#716854" if rnd.random() < 0.7 else "#837A63"))

    for k in range(3):
        tile(k, "#716854", (10, "#837A63", "#54602B"))
    for k in range(3, 6):
        tile(k, "#755C5D", (8, "#A7A084", "#583A2F"))
    for k in (6, 7):
        x0, y0 = (k % 8) * T, 0
        d = ImageDraw.Draw(im)
        d.rectangle((x0, y0, x0 + T - 1, y0 + T - 1), fill=rgb("#646870"))
        for r in range(4):
            off = ((r + k) % 2) * 3
            for c in range(-1, 4):
                xx, yy = x0 + c * 7 + off, y0 + r * 6
                a, b = max(x0, xx), min(x0 + T - 1, xx + 5)
                if b < a:
                    continue
                d.rectangle((a, yy, b, yy + 4), fill=rgb("#7B7E85"))
                d.line((a, yy, min(b, xx + 4), yy), fill=rgb("#92959B"))
    tile(8, "#755C5D", (6, "#A7A084", "#583A2F"), edge="top")
    tile(9, "#755C5D", (6, "#A7A084", "#583A2F"), edge="bottom")
    for k in (10, 11):
        tile(k, "#716854", (26, "#837A63", "#54602B"))
    return im


def decals():
    out = {}
    # Banner ring: a stone circle 8 tiles across, foreshortened 2:1 as the Bible draws ground circles (10.3)
    rx, ry = 4 * T, 2 * T
    im = Image.new("RGBA", (2 * rx + 2, 2 * ry + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * rx, 2 * ry), fill=rgb("#7B7E85"), outline=rgb("#CCC7AA"))
    d.ellipse((10, 5, 2 * rx - 10, 2 * ry - 5), outline=rgb("#CCC7AA"))
    for k in range(16):
        a = k * math.pi / 8
        d.line((rx + (rx - 10) * math.cos(a), ry + (ry - 5) * math.sin(a), rx + rx * math.cos(a), ry + ry * math.sin(a)),
               fill=rgb("#CCC7AA"))
    out["banner_ring"] = im
    # the Conclave stands: a band of crowd silhouettes, top and bottom (never over the playfield, Bible 16.1)
    rnd = random.Random(5)
    for name, h in (("stands_top", 36), ("stands_bottom", 48)):
        im = Image.new("RGBA", (COLS * T, h), rgb("#311E22"))
        d = ImageDraw.Draw(im)
        for y in range(3, h - 6, 9):
            x = rnd.randint(0, 6)
            while x < COLS * T:
                c = "#5E4649" if rnd.random() < 0.7 else "#755C5D"
                d.rectangle((x, y + 2, x + 3, y + 6), fill=rgb(c))
                d.rectangle((x + 1, y, x + 2, y + 1), fill=rgb(c))
                x += rnd.randint(5, 8)
        out[name] = im
    return out


def pick_props():
    """Cut chosen candidates out of the PixelLab candidate sheets (src/*.png, kept as delivered)."""
    src = os.path.join(HERE, "src")
    picks = json.load(open(os.path.join(src, "picks.json")))
    out = {}
    for name, (sheet, idx) in picks.items():
        im = Image.open(os.path.join(src, sheet)).convert("RGBA")
        im = im.crop(im.getbbox())
        a = im.split()[3].point(lambda v: 255 if v >= 128 else 0)
        im.putalpha(a)
        im = im.crop(im.getbbox())
        px = im.load()
        for y in range(im.height):              # team codes on the team A ramp (Bible 4.4), so team 2 turns red
            for x in range(im.width):
                r, g, b, al = px[x, y]
                code = TEAM_A.get("#%02X%02X%02X" % (r, g, b))
                if al and code:
                    px[x, y] = (r, g, b, code)
        out[name] = im
    return out


def main():
    os.makedirs(os.path.join(HERE, "art"), exist_ok=True)
    tiles().save(os.path.join(HERE, "art", "tiles.png"))
    sprites = {}
    for name, im in decals().items():
        im.save(os.path.join(HERE, "art", name + ".png"))
        sprites[name] = {"file": name + ".png", "anchor": [im.width // 2, im.height // 2]}
    for name, im in pick_props().items():
        im.save(os.path.join(HERE, "art", name + ".png"))
        sprites[name] = {"file": name + ".png", "anchor": [im.width // 2, im.height - 1]}
    for name in ("gate_tower", "tower", "barracks"):
        im = Image.open(os.path.join(CAM, name + ".png"))
        im.save(os.path.join(HERE, "art", name + ".png"))
        lay = json.load(open(os.path.join(CAM, "layout.json")))
        sprites[name] = {"file": name + ".png", "anchor": lay["sprites"][name]["anchor"]}

    rnd = random.Random(3)
    ground = []
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            tx = X0 + c
            if PATH_ROW0 <= r < PATH_ROW0 + PATH_ROWS:
                if tx >= 48:
                    t = 6 + (c + r) % 2
                elif r == PATH_ROW0:
                    t = 8
                elif r == PATH_ROW0 + PATH_ROWS - 1:
                    t = 9
                else:
                    t = 3 + rnd.randrange(3)
            else:
                t = rnd.choice((0, 0, 1, 2, 10, 11))
            row.append(t)
        ground.append(row)

    def X(t):
        return round((t - X0) * T)

    def Y(row):
        return round(row * T)

    path_mid = 9.25 + 2
    objs = []

    def put(kind, sprite, tx, row, team=1, mirror=False):
        objs.append({"kind": kind, "sprite": sprite, "x": X(tx), "y": Y(row), "team": team, "mirror": mirror})

    put("decal", "stands_top", X0 + 20, 0.75)
    put("decal", "stands_bottom", X0 + 20, 21.5)
    put("decal", "banner_ring", 30, path_mid)
    # the neutral Banner at the ring's centre, faction banners near the enemy base and along the ally approach
    put("prop", "banner", 30, path_mid - 0.1)
    for tx, row, team in ((18.5, 8.6, 1), (18.5, 14.2, 1), (46.5, 8.6, 2), (46.5, 14.2, 2)):
        put("prop", "banner", tx, row, team=team)
    # the centre landmarks off the path: rock gardens and braziers above and below the ring
    for tx, row, key in ((27.0, 6.5, "rock_a"), (28.2, 7.0, "rubble_a"), (32.6, 6.8, "rock_b"), (33.4, 5.9, "rubble_b"),
                         (27.5, 16.2, "rock_b"), (32.2, 15.8, "rock_a"), (29.0, 17.4, "rubble_a"),
                         (26.2, 8.7, "brazier"), (33.8, 8.7, "brazier"), (26.2, 14.1, "brazier"), (33.8, 14.1, "brazier"),
                         (22.0, 5.0, "crates"), (38.5, 17.0, "barrel"), (40.0, 6.0, "rack"), (21.0, 16.5, "rubble_b")):
        put("prop", key, tx, row)
    # structures: the enemy Gate (two towers across the path at tile 50) and its tower at 60 - 8.6
    put("structure", "gate_tower", 50.0, 9.15, team=2, mirror=True)
    put("structure", "gate_tower", 50.0, 13.85, team=2, mirror=True)
    put("structure", "tower", 51.4, 15.25, team=2, mirror=True)
    put("structure", "barracks", 54.5, 7.5, team=2, mirror=True)
    # units on the path (Gate 3 strips): allies walking east, enemies mirrored; one enemy passes behind the south
    # Gate tower to test occlusion by Y-sort
    units = []
    for k, (u, an, tx, row, team) in enumerate((
            ("squire", "walk", 24.0, 10.2, 1), ("sellsword", "walk", 25.2, 11.4, 1), ("squire", "walk", 23.0, 12.6, 1),
            ("ironjaw", "walk", 36.0, 10.6, 2), ("ash_shaman", "walk", 37.5, 12.0, 2), ("boneling", "walk", 35.0, 12.9, 2),
            ("ironjaw", "walk", 49.6, 13.3, 2))):
        units.append({"unit": u, "strip": an, "frame": k % 4, "x": X(tx), "y": Y(row), "team": team, "mirror": team == 2})

    arena = {"tile": T, "cols": COLS, "rows": ROWS, "grid_offset": [0, GRID_OY], "tileset": "tiles.png",
             "tileset_cols": 8, "ground": ground, "sprites": sprites, "objects": objs, "units": units}
    with open(os.path.join(HERE, "arena.json"), "w") as f:
        json.dump(arena, f, indent=1)
    print(f"arena: {COLS}x{ROWS} tiles, {len(objs)} objects, {len(units)} units, {len(sprites)} sprites")


if __name__ == "__main__":
    main()
