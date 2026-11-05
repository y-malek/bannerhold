#!/usr/bin/env python3
"""Sun Seraph: keep the halo gold in every clip (owner, 2026-11-05: the halo "should be golden or yellow from the
color palette").

The halo is a ring 1 px wide, so the import outlines all of it (an edge pixel becomes #101E39, ART_BIBLE.md 2.2) and it
comes back navy in every frame. A real outline pixel always touches the fill it outlines; a halo pixel touches only
other outline pixels and transparency. So: every outline-navy pixel with no other colour among its 8 neighbours is
the halo, and becomes #FAC053 on the ring's top row (lit from the upper left, 2.5) and #EFA323 below. With --clear-above,
anything drawn on top of the ring (the generator added a shell shape above it in two idle frames) is removed.

Usage (from the repository root):
    python docs/art/proposals/golden-sample-2026-11/seraph_halo.py STRIP.png --frame-width 72 [--clear-above] [--out OUT.png]
"""
import argparse
import json

from PIL import Image

NAVY, BRIGHT, GOLD = (0x10, 0x1E, 0x39), (0xFA, 0xC0, 0x53), (0xEF, 0xA3, 0x23)
N8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def fix(fr, clear_above):
    p = fr.load()
    w, h = fr.size
    op = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3]
    ring = [(x, y) for y in range(h) for x in range(w)
            if op(x, y) and p[x, y][:3] == NAVY
            and not any(op(x + dx, y + dy) and p[x + dx, y + dy][:3] != NAVY for dx, dy in N8)]
    if len(ring) < 4:
        return 0, 0
    top = min(y for _, y in ring)
    for x, y in ring:
        p[x, y] = (BRIGHT if y == top else GOLD) + (255,)
    cleared = 0
    if clear_above:
        x0, x1 = min(x for x, _ in ring) - 3, max(x for x, _ in ring) + 3
        for y in range(0, top):
            for x in range(max(0, x0), min(w, x1 + 1)):
                if p[x, y][3]:
                    p[x, y] = (0, 0, 0, 0)
                    cleared += 1
    return len(ring), cleared


def paste_master_halo(fr, master, search=10):
    """For clips where the head stays upright (idle, walk): find the head's offset from the master (best colour match
    over the head below the halo), clear whatever the generator drew where the halo goes (a navy ring, a stray shape,
    or nothing), and put the master's gold halo there."""
    mp, p = master.load(), fr.load()
    w, h = fr.size
    halo = [(x, y) for y in range(h) for x in range(w) if mp[x, y][3] and mp[x, y][:3] in (BRIGHT, GOLD)
            and y <= master.getbbox()[1] + 2]
    hx0, hx1 = min(x for x, _ in halo), max(x for x, _ in halo)
    top = min(y for _, y in halo)
    win = [(x, y) for y in range(top + 3, top + 13) for x in range(hx0 - 2, hx1 + 3) if mp[x, y][3]]
    best = None
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            score = sum(1 for x, y in win if 0 <= x + dx < w and 0 <= y + dy < h and p[x + dx, y + dy][:3] == mp[x, y][:3]
                        and p[x + dx, y + dy][3])
            if best is None or score > best[0]:
                best = (score, dx, dy)
    _, dx, dy = best
    cleared = 0
    for y in range(0, top + 3 + dy):
        for x in range(max(0, hx0 - 3 + dx), min(w, hx1 + 4 + dx)):
            if p[x, y][3]:
                p[x, y] = (0, 0, 0, 0)
                cleared += 1
    for x, y in halo:
        if 0 <= x + dx < w and 0 <= y + dy < h:
            p[x + dx, y + dy] = mp[x, y]
    return (dx, dy), cleared, round(best[0] / max(1, len(win)), 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("strip")
    ap.add_argument("--frame-width", type=int, required=True)
    ap.add_argument("--clear-above", action="store_true")
    ap.add_argument("--master", help="paste this master's gold halo at the head's offset instead (idle, walk)")
    ap.add_argument("--out")
    a = ap.parse_args()
    im = Image.open(a.strip).convert("RGBA")
    master = Image.open(a.master).convert("RGBA") if a.master else None
    rep = []
    for k in range(im.width // a.frame_width):
        fr = im.crop((k * a.frame_width, 0, (k + 1) * a.frame_width, im.height))
        rep.append(paste_master_halo(fr, master) if master else fix(fr, a.clear_above))
        im.paste(fr, (k * a.frame_width, 0))
    im.save(a.out or a.strip)
    print(json.dumps({"ring_px_and_cleared_per_frame": rep}))


if __name__ == "__main__":
    main()
