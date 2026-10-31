#!/usr/bin/env python3
"""Check the art lab captures (out/art_lab/) against an independent composite.

It rebuilds each frame from tests/art_lab/lab_layout.json with the Art Bible's rules, without
Godot: ground rectangles, sprites placed by their anchor, the enemy side mirrored around the
anchor, team-slot pixels (alpha 252-254) replaced by the team ramp, Y-sort by y then by order.
A pixel-identical match proves the anchors, mirroring, team shader, Y-sort and nearest-filter
integer rendering. It also checks that every captured pixel is a master palette colour, that the
imported and the raw-PNG captures are identical (the alpha code survives import), and writes
nearest-neighbour previews at 2x and 3x (1280x720, 1920x1080, 1280x800).

Usage:
    python tools/art/verify_art_lab.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageChops  # noqa: E402

import artlib as A  # noqa: E402

LAB = os.path.join(A.ROOT, "tests", "art_lab")
OUT = os.path.join(A.ROOT, "out", "art_lab")


def composite(layout, ground, size):
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    teams = {t: [A.hex_rgb(h) for h in fac["teams"][t]["ramp"]] for t in ("a", "b")}
    im = Image.new("RGB", size, A.hex_rgb(layout["clear"]))
    for x0, y0, x1, y1, h in ground:
        im.paste(A.hex_rgb(h), (x0, y0, x1, y1))
    order = sorted(enumerate(layout["placements"]), key=lambda kv: (kv[1]["y"], kv[0]))
    for _, p in order:
        s = layout["sprites"][p["id"]]
        src = Image.open(os.path.join(A.ROOT, s["file"].replace("res://", ""))).convert("RGBA")
        px = src.load()
        out = Image.new("RGBA", src.size)
        o = out.load()
        for y in range(src.height):
            for x in range(src.width):
                r, g, b, a = px[x, y]
                if a in (252, 253, 254):
                    o[x, y] = teams[p["team"]][a - 252] + (255,)
                elif a:
                    o[x, y] = (r, g, b, 255)
        ax, ay = s["anchor"]
        if p["team"] == "b":
            out = out.transpose(Image.FLIP_LEFT_RIGHT)
            left = p["x"] - (src.width - ax)
        else:
            left = p["x"] - ax
        im.paste(out, (left, p["y"] - ay), out)
    return im


def main():
    layout = A.load_json(LAB, "lab_layout.json")
    _, hexset, _ = A.master()
    fails = 0
    caps = {}
    for name, ground, size in (("lab_imported_640x360", layout["ground"], (640, 360)),
                               ("lab_raw_640x360", layout["ground"], (640, 360)),
                               ("lab_imported_640x400", layout["ground_deck"], (640, 400))):
        path = os.path.join(OUT, name + ".png")
        if not os.path.isfile(path):
            print(f"  ERROR {name}: missing (run the art lab in Godot first)")
            fails += 1
            continue
        cap = Image.open(path).convert("RGB")
        caps[name] = cap
        if cap.size != size:
            print(f"  ERROR {name}: {cap.size[0]}x{cap.size[1]}, expected {size[0]}x{size[1]}")
            fails += 1
            continue
        off = {c for _, c in cap.getcolors(1 << 16) if "#%02X%02X%02X" % c not in hexset}
        exp = composite(layout, ground, size)
        diff = ImageChops.difference(cap, exp)
        bad = diff.convert("L").point(lambda v: 255 if v else 0).histogram()[255]
        if off:
            print(f"  ERROR {name}: {len(off)} colours outside the master palette")
            fails += 1
        if bad:
            exp.save(os.path.join(OUT, name + ".expected.png"))
            diff.point(lambda v: 255 if v else 0).save(os.path.join(OUT, name + ".diff.png"))
            print(f"  ERROR {name}: {bad} pixels differ from the composite (see {name}.diff.png)")
            fails += 1
        if not off and not bad:
            print(f"  OK    {name}: pixel-identical to the composite; all colours in the master palette")
        for k, label in ((2, "x2"), (3, "x3")):
            cap.resize((size[0] * k, size[1] * k), Image.NEAREST).save(os.path.join(OUT, f"{name}_{label}.png"))
    if "lab_imported_640x360" in caps and "lab_raw_640x360" in caps:
        same = ImageChops.difference(caps["lab_imported_640x360"], caps["lab_raw_640x360"]).getbbox() is None
        print(("  OK    " if same else "  ERROR ") + "imported and raw-PNG textures render " + ("identically: the team alpha code survives import" if same else "differently: check the import settings"))
        fails += 0 if same else 1
    fails += check_screens(caps)
    sys.exit(1 if fails else 0)


def check_screens(caps):
    """Screen captures (art_lab.gd -- --screen): the window as the monitor shows it must be the logical
    frame scaled by a whole number with nearest filtering, every art pixel a k x k block."""
    fails = 0
    for name, logical, size, k in (("screen_pc", "lab_imported_640x360", (1920, 1080), 3),
                                   ("screen_deck", "lab_imported_640x400", (1280, 800), 2)):
        path = os.path.join(OUT, name + ".png")
        if not os.path.isfile(path) or logical not in caps:
            print(f"  SKIP  {name}: no screen capture (run the art lab with -- --screen)")
            continue
        cap = Image.open(path).convert("RGB")
        if cap.size != size:
            print(f"  ERROR {name}: {cap.size[0]}x{cap.size[1]}, expected {size[0]}x{size[1]}")
            fails += 1
            continue
        exp = caps[logical].resize(size, Image.NEAREST)
        bad = ImageChops.difference(cap, exp).convert("L").point(lambda v: 255 if v else 0).histogram()[255]
        if bad:
            exp.save(os.path.join(OUT, name + ".expected.png"))
            print(f"  ERROR {name}: {bad} pixels differ from {logical} at x{k} (see {name}.expected.png)")
            fails += 1
        else:
            print(f"  OK    {name}: the {size[0]}x{size[1]} screen is {logical} at exactly x{k}, nearest filtering")
    return fails


if __name__ == "__main__":
    main()
