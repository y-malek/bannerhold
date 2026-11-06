#!/usr/bin/env python3
"""Split a Gate into its three Y-sorted pieces (ART_BIBLE.md 14.6): north tower, portcullis (the gatehouse), south tower.

The Gate spans the 4-tile path. Its art (front-facing arch, owner 2026-11-06) stacks a north tower behind a wide
crenellated gatehouse, and a south tower in front of the gatehouse's arch. Units walk between the pieces, so each is
its own sprite on the same 72x168 canvas (same origin) and sorts on its own lowest row.

The regions are found on the master and applied to every state, so a piece covers the same ground in each:
- north_tower: the rows above the gatehouse (the first row wider than 70 % of the canvas), within the north tower's
  own columns on the master;
- south_tower: the 4-connected opaque region grown from the middle of the bottom row. Inside the arch, open passage
  separates it from the gatehouse; plus every row below the gatehouse's lowest row (rubble at its foot). When a
  wall-walk joins it to the gatehouse (the side-on Gate since 2026-11-06), it is every row below the gatehouse's last
  wide row instead;
- portcullis: everything else.
Each state's pixels go to the region they fall in; the three pieces add back up to the whole image exactly.

Writes <piece>_<state>.png for master, full, d50, d25 and destroyed (those that exist) and prints each piece's sort row.
A piece with no pixels in a state (it fell) gets no file and is null in the report.

Usage (from the repository root): python docs/art/proposals/golden-sample-2026-11/gate_pieces.py [asset folder]
"""
import json
import os
import sys

from PIL import Image

PIECES = ("north_tower", "portcullis", "south_tower")
STATES = ("master", "full", "d50", "d25", "destroyed")


def regions(m):
    p = m.load()
    W, H = m.size
    px = {(x, y) for y in range(H) for x in range(W) if p[x, y][3]}
    rows = {}
    for x, y in px:
        rows.setdefault(y, []).append(x)
    width = {y: max(rows[y]) - min(rows[y]) + 1 for y in rows}
    wide = [y for y in sorted(rows) if width[y] > 0.7 * W]
    bottom = wide[-1]                               # the gatehouse's last wide row
    # its first row: the first one clearly wider than the north tower (its median width over the top quarter), so the
    # whole gatehouse block is one piece and a unit in its tunnel never shows above its roof
    ys = sorted(rows)
    head = sorted(width[y] for y in ys[: max(4, len(ys) // 4)])
    tower_w = head[len(head) // 2]
    top = next(y for y in ys if width[y] > 1.6 * tower_w and y <= bottom)
    last = max(rows)
    xs = sorted(rows[last])
    seed = xs[len(xs) // 2], last
    south, stack = {seed}, [seed]
    while stack:
        x, y = stack.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in px and q not in south:
                south.add(q)
                stack.append(q)
    cut = "grown"
    if min(y for _, y in south) <= bottom:
        # a wall-walk joins the south tower to the gatehouse (the side-on Gate, facing the lane): cut by rows instead,
        # the south tower taking everything below the gatehouse's last wide row
        south = {(x, y) for (x, y) in px if y > bottom}
        cut = "rows"
    # the gatehouse's own lowest row: below it, everything is the south tower's (and its rubble)
    gate_rows = [y for (x, y) in px - south if y >= top]
    gate_low = max(gate_rows)
    # the north tower's columns on the master (plus 2 px): a damaged state's broken merlons that rise above the cut
    # elsewhere stay with the gatehouse
    nx = [x for (x, y) in px if y < top]
    n0, n1 = min(nx) - 2, max(nx) + 2

    def piece_of(x, y):
        if y < top and n0 <= x <= n1:
            return "north_tower"
        if y < top:
            return "portcullis"
        if (x, y) in south or y > gate_low:
            return "south_tower"
        return "portcullis"
    return piece_of, {"gatehouse_top": top, "gatehouse_wide_bottom": bottom, "gatehouse_low": gate_low,
                      "north_columns": [n0, n1], "south_cut": cut}


def split(im, piece_of):
    out = {k: Image.new("RGBA", im.size) for k in PIECES}
    sp = im.load()
    dps = {k: v.load() for k, v in out.items()}
    for y in range(im.height):
        for x in range(im.width):
            if sp[x, y][3]:
                dps[piece_of(x, y)][x, y] = sp[x, y]
    return out


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else "assets/buildings/sunmarch/gate_sunmarch"
    m = Image.open(os.path.join(d, "master.png")).convert("RGBA")
    piece_of, info = regions(m)
    report = {"cuts": info, "pieces": {}}
    for st in STATES:
        f = os.path.join(d, f"{st}.png")
        if not os.path.exists(f):
            continue
        im = Image.open(f).convert("RGBA")
        parts = split(im, piece_of)
        whole = Image.new("RGBA", im.size)
        for k in PIECES:
            whole.alpha_composite(parts[k])
        assert list(whole.getdata()) == list(im.getdata()), f"{st}: the pieces do not add up to the image"
        for k, im_k in parts.items():
            bb = im_k.getbbox()
            dst = os.path.join(d, f"{k}_{st}.png")
            if bb:
                im_k.save(dst)
            elif os.path.exists(dst):
                os.remove(dst)          # a piece that fell (the destroyed north tower) has no image
            if not bb:
                report["pieces"].setdefault(k, {})[st] = None
                continue
            report["pieces"].setdefault(k, {})[st] = {"bbox": list(bb) if bb else None, "sort_row": bb[3] if bb else None,
                                                     "pixels": sum(1 for q in im_k.getdata() if q[3])}
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
