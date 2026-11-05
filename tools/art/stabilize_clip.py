#!/usr/bin/env python3
"""Stop texture "boil" in a generated clip by putting the master's own pixels back where the figure has not moved.

Generators redraw the whole figure on every frame. On a big furry body (the War Mammoth) that changes about half of
the interior pixels each frame while the silhouette barely moves, so the clip shimmers ("electrocuted") instead of
walking. This keeps what moves (legs, trunk, tail: where the silhouette changed) and replaces the rest with the master,
moved by the frame's body offset:

1. For each frame, find the whole-pixel offset (dx, dy) that best lines up the master's upper body (rows above
   --leg-line) with the frame's silhouette.
2. A frame pixel takes the master pixel at (x - dx, y - dy) when the alpha in a (2r+1)^2 window around it is the
   same in the frame and the shifted master (the shape there has not changed) and, below the leg line, the window's
   colours are also close (a moved leg overlapping the master's leg keeps its own pixels).
3. Everything else stays as generated. The clip's floor row and canvas are unchanged, and nothing is drawn new.

The input strip is never overwritten in place unless --out names it; the caller keeps the original (2.1).

Usage:
    python tools/art/stabilize_clip.py STRIP.png --master MASTER.png --leg-line Y [--radius 2] [--out OUT.png] [--report]
"""
import argparse
import json
import sys

from PIL import Image


def frames_of(im, cw):
    return [im.crop((k * cw, 0, (k + 1) * cw, im.height)) for k in range(im.width // cw)]


def body_offset(f, m, leg_line, search):
    fa, ma = f.load(), m.load()
    w, h = f.size
    best = None
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            bad = 0
            for y in range(0, min(leg_line, h)):
                sy = y - dy
                for x in range(w):
                    sx = x - dx
                    a = fa[x, y][3] > 0
                    b = 0 <= sx < w and 0 <= sy < h and ma[sx, sy][3] > 0
                    bad += a != b
            key = (bad, abs(dx) + abs(dy))
            if best is None or key < best[0]:
                best = (key, (dx, dy))
    return best[1], best[0][0]


def luma(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def shift_x(f, dx):
    """Move a frame dx px sideways on its canvas (cancels a generator's sideways drift; the floor row stays)."""
    out = Image.new("RGBA", f.size)
    out.paste(f, (dx, 0))
    return out


def stabilize(f, m, leg_line, radius=2, search=4, colour_tol=28.0, bob=None):
    """bob=None: the master follows the frame's own body offset. bob=dy: the frame is moved sideways onto the
    master's x (no drift) and the body takes the master moved down by dy (a designed bob instead of the
    generator's jitter)."""
    (dx, dy), mismatch = body_offset(f, m, leg_line, search)
    if bob is not None:
        f = shift_x(f, -dx)
        dx, dy = 0, bob
    w, h = f.size
    fp, mp = f.load(), m.load()
    out = f.copy()
    op = out.load()

    def mpx(x, y):
        sx, sy = x - dx, y - dy
        return mp[sx, sy] if 0 <= sx < w and 0 <= sy < h else (0, 0, 0, 0)

    replaced = 0
    for y in range(h):
        for x in range(w):
            if not fp[x, y][3]:
                continue
            here = mpx(x, y)
            if not here[3]:
                continue
            same, diff, n = True, 0.0, 0
            for yy in range(y - radius, y + radius + 1):
                for xx in range(x - radius, x + radius + 1):
                    a = fp[xx, yy] if 0 <= xx < w and 0 <= yy < h else (0, 0, 0, 0)
                    b = mpx(xx, yy)
                    if (a[3] > 0) != (b[3] > 0):
                        same = False
                        break
                    if a[3]:
                        diff += abs(luma(a) - luma(b))
                        n += 1
                if not same:
                    break
            if not same:
                continue
            if y >= leg_line and n and diff / n > colour_tol:
                continue
            if op[x, y] != here:
                op[x, y] = here
                replaced += 1
    return out, {"offset": [dx, dy], "upper_silhouette_mismatch_px": mismatch, "replaced_px": replaced}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("strip")
    ap.add_argument("--master", required=True)
    ap.add_argument("--leg-line", type=int, required=True, help="first canvas row of the legs")
    ap.add_argument("--radius", type=int, default=2)
    ap.add_argument("--search", type=int, default=4)
    ap.add_argument("--colour-tol", type=float, default=28.0)
    ap.add_argument("--bob", help="comma list, one body dy per frame (e.g. 0,1,1,0,1,1); also cancels sideways drift")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    bob = [int(v) for v in a.bob.split(",")] if a.bob else None
    m = Image.open(a.master).convert("RGBA")
    im = Image.open(a.strip).convert("RGBA")
    cw = m.width
    if im.height != m.height or im.width % cw:
        sys.exit("strip and master canvases differ")
    outs, rep = [], []
    frames = frames_of(im, cw)
    if bob is not None and len(bob) != len(frames):
        sys.exit(f"--bob has {len(bob)} values for {len(frames)} frames")
    for k, f in enumerate(frames):
        o, r = stabilize(f, m, a.leg_line, a.radius, a.search, a.colour_tol, None if bob is None else bob[k])
        outs.append(o)
        rep.append(r)
    sheet = Image.new("RGBA", im.size)
    for k, o in enumerate(outs):
        sheet.paste(o, (k * cw, 0))
    sheet.save(a.out or a.strip)
    print(json.dumps({"frames": len(outs), "per_frame": rep}))


if __name__ == "__main__":
    main()
