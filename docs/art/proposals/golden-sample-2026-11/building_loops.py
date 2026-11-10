#!/usr/bin/env python3
"""Sunmarch building idle loops made from each master (ART_BIBLE.md 14.8, 21.4): only small parts move, nothing is redrawn.

The owner rejected generated building loops ("feels off", 2026-11-05) because they redrew the building; the Squire
Hall (hall_loops.py) and the Keep (keep_loops.py) move only parts. This does the same for every other Sunmarch building,
finding the parts in the master:
- pennants: team cloth that flies (at most 9 px tall and 120 px, with most of its edge open sky; team shields on racks
  and walls stay still). They wave: each column past the mast moves 1 px up or down along a travelling wave;
- banners: tall team cloth (over 12 px), counted with the gold sun drawn on it so a banner is one piece. Its bottom 4
  rows ripple 1 px sideways, the wall closing behind;
- window light: gold clusters of 8-80 px. On alternate frames their gold flickers to the bright gold, in a checker.

Idle loop only (art_specs.json 1.3.1: 4 frames at 6 fps; the Shrine 6). When a building acts (a spawn, a shot, an
ability, income, a raise) it keeps its idle loop and the effects layer shows the action (owner, 2026-11-06: the drawn
action clips were "clunky", and the Lancer Stable's stone gate had no door to open; Bible 14.8, Appendix B #31). The
first version also drew those clips (a door crack, a gold charge); they are kept in each building's source/ as
<clip>_retired.png.

Usage (from the repository root): python docs/art/proposals/golden-sample-2026-11/building_loops.py [--faction marrowkin] [id ...]
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "tools/art")
import check_sprites as CS  # noqa: E402

TEAM = (252, 253, 254)
GOLD, BRIGHT = (0xEF, 0xA3, 0x23), (0xFA, 0xC0, 0x53)
DARK_GOLD = (0x8A, 0x56, 0x1C)
# Per faction: the folder, the default ids, the colours drawn on a banner (counted with its team cloth so a banner is one
# piece), and the window light (its base colour flickers to the bright one). Marrowkin (batch 2b, 2026-11-10): bone
# emblems on the banners, spectral teal slit windows (Bible 14.1).
FACTIONS = {
    "sunmarch": {"dir": "assets/buildings/sunmarch/",
                 "ids": ["knight_hall", "archer_lodge", "lightbow_gallery", "chapel", "dawn_chapel", "sunforge",
                         "lantern_tower", "sun_altar", "dawn_cathedral", "lancer_stable", "seraph_spire", "mint_sunmarch"],
                 "emblem": (GOLD, BRIGHT, DARK_GOLD), "window": (GOLD, BRIGHT)},
    "marrowkin": {"dir": "assets/buildings/marrowkin/",
                  "ids": ["bone_pit", "rot_pit", "archer_crypt", "ghost_crypt", "witch_crypt", "lich_tomb", "stitchery",
                          "skull_tower", "wither_stone", "necropolis", "colossus_pit", "wailing_tomb", "mint_marrowkin"],
                  "emblem": ((0xCC, 0xC7, 0xAA), (0xA7, 0xA0, 0x84), (0xFF, 0xFF, 0xFF)),
                  "window": ((0x00, 0x85, 0x89), (0x00, 0xA8, 0xA5)), "window_min": 4},  # narrow slits
}
F = FACTIONS["sunmarch"]
B = F["dir"]
IDS = F["ids"]
N8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def components(px, keep):
    seen, out = set(), []
    for s in sorted(px):
        if s in seen or not keep(s):
            continue
        stack, part = [s], []
        seen.add(s)
        while stack:
            x, y = stack.pop()
            part.append((x, y))
            for dx, dy in N8:
                q = (x + dx, y + dy)
                if q in px and q not in seen and keep(q):
                    seen.add(q)
                    stack.append(q)
        out.append(part)
    return out


def box(c):
    xs, ys = [x for x, _ in c], [y for _, y in c]
    return min(xs), min(ys), max(xs), max(ys)


def parts(m):
    p = m.load()
    px = {(x, y) for y in range(m.height) for x in range(m.width) if p[x, y][3]}
    teamset = {q for q in px if p[q][3] in TEAM}
    cloth = teamset | {q for q in px if p[q][:3] in F["emblem"]
                       and any((q[0] + dx, q[1] + dy) in teamset for dx, dy in N8)}
    pennants, banners = [], []
    for c in components(px, lambda q: q in cloth):
        if not any(q in teamset for q in c):
            continue
        x0, y0, x1, y1 = box(c)
        h = y1 - y0 + 1
        cs = set(c)
        edge = [(x + dx, y + dy) for x, y in c for dx, dy in N8[:4] if (x + dx, y + dy) not in cs]
        air = sum(1 for q in edge if q not in px) / max(1, len(edge))
        # the cloth's outline ring, then what lies beyond it: a pennant's outline is mostly against the sky
        ring = {q for q in edge if q in px}
        ring_edge = [(x + dx, y + dy) for x, y in ring for dx, dy in N8[:4] if (x + dx, y + dy) not in cs | ring]
        air_out = sum(1 for q in ring_edge if q not in px) / max(1, len(ring_edge))
        if h <= 9 and len(c) <= 120 and max(air, air_out) >= 0.5:
            pennants.append(c)
        elif h > 12:
            banners.append(c)
    golds = components(px, lambda q: p[q][:3] in F["window"])
    windows = [c for c in golds if F.get("window_min", 8) <= len(c) <= 80]
    return pennants, banners, windows


def wave_pennant(src, dst, c, phase):
    sp, dp = src.load(), dst.load()
    x0, y0, x1, y1 = box(c)
    x0, y0, x1, y1 = x0 - 1, y0 - 1, x1 + 1, y1 + 1
    L = max(1, x1 - x0)
    region = {(x, y) for x in range(x0 + 2, x1 + 1) for y in range(y0, y1 + 1)
              if 0 <= x < src.width and 0 <= y < src.height and sp[x, y][3]}
    # only the cloth and its outline move, never the wall or roof behind it; pennants fly in the air, so a cell the
    # cloth leaves becomes empty
    cs = set(c)
    cloth = {q for q in region if sp[q][3] in TEAM or any((q[0] + dx, q[1] + dy) in cs for dx, dy in N8)}
    for q in cloth:
        dp[q] = (0, 0, 0, 0)
    for (x, y) in sorted(cloth):
        dy = round(math.sin(2 * math.pi * (x - x0) / L - phase))
        if 0 <= y + dy < src.height:
            dp[x, y + dy] = sp[x, y]


def ripple_banner(src, dst, c, dx, rows=4):
    """The bottom rows of the banner and its outline shift dx px; the wall behind closes the gap."""
    if not dx:
        return
    sp, dp = src.load(), dst.load()
    x0, y0, x1, y1 = box(c)
    for y in range(max(y0, y1 - rows + 1), y1 + 2):
        if y >= src.height:
            continue
        for x in range(x0 - 1, x1 + 2):
            sx = x - dx
            if 0 <= x < src.width and 0 <= sx < src.width:
                dp[x, y] = sp[sx, y]


def flicker(dst, windows, parity):
    p = dst.load()
    base, bright = F["window"]
    for c in windows:
        for x, y in c:
            if p[x, y][:3] == base and (x + y) % 2 == parity:
                p[x, y] = bright + (255,)


def strip(frames):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * len(frames), h))
    for k, f in enumerate(frames):
        out.paste(f, (k * w, 0))
    return out


def build(eid):
    spec = CS.spec_for(eid)
    m = Image.open(B + eid + "/master.png").convert("RGBA")
    pennants, banners, windows = parts(m)
    n = spec["anims"]["idle_loop"][0]
    hem = (0, 1, 0, -1) if n == 4 else (0, 1, 1, 0, -1, -1)
    idle = []
    for k in range(n):
        f = m.copy()
        for c in pennants:
            wave_pennant(m, f, c, 2 * math.pi * k / n)
        for c in banners:
            ripple_banner(m, f, c, hem[k])
        if k % 2:
            flicker(f, windows, (k // 2) % 2)
        idle.append(f)
    strip(idle).save(B + eid + "/idle_loop.png")
    report = {"id": eid, "kind": spec["kind"], "pennants": len(pennants), "banners": len(banners), "windows": len(windows),
              "changed": [sum(1 for a, b in zip(f.getdata(), m.getdata()) if a != b) for f in idle]}
    return report, (m, pennants, banners, windows)


def overlay(m, pennants, banners, windows, z=4):
    """Debug view: the parts found, outlined on the master (pennants cyan, banners blue, windows yellow)."""
    im = Image.new("RGB", m.size, (0x5E, 0x6B, 0x45))
    im.paste(m, (0, 0), m)
    im = im.resize((m.width * z, m.height * z), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for cs, col in ((pennants, (0, 255, 255)), (banners, (40, 80, 255)), (windows, (255, 255, 0))):
        for c in cs:
            x0, y0, x1, y1 = box(c)
            d.rectangle((x0 * z - 1, y0 * z - 1, (x1 + 1) * z, (y1 + 1) * z), outline=col)
    return im


def main():
    global F, B
    args = sys.argv[1:]
    if args[:1] == ["--faction"]:
        F = FACTIONS[args[1]]
        B = F["dir"]
        args = args[2:]
    for eid in args or F["ids"]:
        rep, dbg = build(eid)
        print(json.dumps(rep))
        if os.environ.get("LOOPS_DEBUG"):
            overlay(*dbg).save(os.path.join(os.environ["LOOPS_DEBUG"], f"{eid}_parts.png"))


if __name__ == "__main__":
    main()
