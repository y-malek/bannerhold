#!/usr/bin/env python3
"""Sunmarch Keep loops made from the master (ART_BIBLE.md 14.7, 21.4): only small parts move, so nothing is redrawn.

The owner rejected generated building loops ("feels off", 2026-11-05) because they redrew the whole building; the
Squire Hall's loops (hall_loops.py) move only parts. The Keep does the same, finding its parts from the master:
- pennants: the small team-coded pieces high on the spires. They wave: each column beyond the mast moves up or down
  1 px along a travelling wave;
- banners: the tall team-coded pieces. Their bottom 4 rows ripple 1 px sideways;
- window light: the gold pixels inside the arched windows flicker to the bright gold, in a checker, on alternate frames.

Loops (art_specs: idle_loop 6 at 6 fps, attack 6 at 12 fps, breach_loop 8 at 8 fps):
- idle_loop: waving pennants, rippling banner hems, flickering windows;
- attack: the gable's gold sun charges (gold to bright gold to white at its core) and releases while the pennants snap;
  the Astral shot itself is the effects layer's, leaving from the attack origin (96, 53);
- breach_loop: the wards shatter: the outline pulses dark gold, gold, bright gold and back, once a second (the shatter
  is an effect).

Usage (from the repository root): python docs/art/proposals/golden-sample-2026-11/keep_loops.py [--faction marrowkin]
"""
import math
import sys

from PIL import Image

D = "assets/buildings/sunmarch/keep_sunmarch/"
TEAM = (252, 253, 254)
NAVY = (0x10, 0x1E, 0x39)
GOLD, BRIGHT, WHITE = (0xEF, 0xA3, 0x23), (0xFA, 0xC0, 0x53), (0xFF, 0xFF, 0xFF)
DARK = (0x8A, 0x56, 0x1C)
WIN_MIN = 8
RIBCAGE = None                      # Marrowkin: the gable box whose bone charges for the attack
BONE, BONE_SHADE = (0xCC, 0xC7, 0xAA), (0xA7, 0xA0, 0x84)
# Per faction: the light that flickers and charges (GOLD -> BRIGHT, WHITE at the charge's core) and the Breach pulse's
# dark tone. Marrowkin (batch 2b, 2026-11-10): spectral teal; its narrow slit windows are smaller than Sunmarch's.
FACTIONS = {
    "sunmarch": ("assets/buildings/sunmarch/keep_sunmarch/", GOLD, BRIGHT, WHITE, DARK, 8),
    "marrowkin": ("assets/buildings/marrowkin/keep_marrowkin/", (0x00, 0x85, 0x89), (0x00, 0xA8, 0xA5),
                  (0x68, 0xEA, 0xD8), (0x00, 0x85, 0x89), 4),
}
N8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def components(px, keep):
    seen, out = set(), []
    for s in px:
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


def parts(m):
    p = m.load()
    px = {(x, y) for y in range(m.height) for x in range(m.width) if p[x, y][3]}
    team = components(px, lambda q: p[q][3] in TEAM)
    pennants, banners = [], []
    for c in team:
        xs, ys = [x for x, _ in c], [y for _, y in c]
        h = max(ys) - min(ys) + 1
        (pennants if h <= 9 and len(c) <= 120 else banners if h > 12 else []).append(c)
    windows = [c for c in components(px, lambda q: p[q][:3] in (GOLD, BRIGHT)) if WIN_MIN <= len(c) <= 80]
    return p, px, pennants, banners, windows


def box(c, pad=1):
    xs, ys = [x for x, _ in c], [y for _, y in c]
    return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad


def wave_pennant(src, dst, c, phase):
    """Columns beyond the mast (the pennant's left edge) move up or down 1 px along a travelling wave."""
    sp, dp = src.load(), dst.load()
    x0, y0, x1, y1 = box(c)
    L = max(1, x1 - x0)
    region = {(x, y) for x in range(x0 + 2, x1 + 1) for y in range(y0, y1 + 1) if sp[x, y][3]}
    for q in region:
        dp[q] = (0, 0, 0, 0)
    for (x, y) in sorted(region):
        # the full 1 px from the third column on: scaling by the distance from the mast rounded most of it to nothing
        dy = round(math.sin(2 * math.pi * (x - x0) / L - phase))
        dp[x, y + dy] = sp[x, y]


def ripple_banner(src, dst, c, dx):
    if not dx:
        return
    sp, dp = src.load(), dst.load()
    x0, y0, x1, y1 = box(c)
    for y in range(y1 - 4, y1 + 1):
        row = [sp[x, y] for x in range(x0, x1 + 1)]
        for i, x in enumerate(range(x0, x1 + 1)):
            j = i - dx
            dp[x, y] = row[j] if 0 <= j < len(row) else (0, 0, 0, 0)


def flicker(dst, windows, parity):
    p = dst.load()
    for c in windows:
        for x, y in c:
            if p[x, y][:3] == GOLD and (x + y) % 2 == parity:
                p[x, y] = BRIGHT + (255,)


def strip(frames):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * len(frames), h))
    for k, f in enumerate(frames):
        out.paste(f, (k * w, 0))
    return out


def main():
    global D, GOLD, BRIGHT, WHITE, DARK, WIN_MIN, RIBCAGE
    if sys.argv[1:2] == ["--faction"]:
        D, GOLD, BRIGHT, WHITE, DARK, WIN_MIN = FACTIONS[sys.argv[2]]
        RIBCAGE = {"marrowkin": (66, 40, 126, 124)}.get(sys.argv[2])
    m = Image.open(D + "master.png").convert("RGBA")
    p, px, pennants, banners, windows = parts(m)
    print(f"parts: {len(pennants)} pennants, {len(banners)} banners, {len(windows)} window lights")
    idle = []
    for k in range(6):
        f = m.copy()
        for c in pennants:
            wave_pennant(m, f, c, 2 * math.pi * k / 6)
        for c in banners:
            ripple_banner(m, f, c, (0, 1, 1, 0, -1, -1)[k])
        if k % 2:
            flicker(f, windows, (k // 2) % 2)
        idle.append(f)
    # the gable sun: the largest gold cluster above the gate's height, nearest the attack origin (96, 53)
    golds = [c for c in parts(m)[4]] + [c for c in components(px, lambda q: p[q][:3] in (GOLD, BRIGHT)) if len(c) > 80]
    sun = min(golds, key=lambda c: abs(sum(x for x, _ in c) / len(c) - 96) + abs(sum(y for _, y in c) / len(c) - 60))
    if RIBCAGE:
        # Marrowkin: no light sits at the attack origin, so the gable's giant ribcage charges instead: its bone fills
        # with spectral light (light bone to pale teal on a checker, then all of it with the bone shade to bright teal),
        # white at the core under the origin. Every colour is already in the faction palette; nothing is redrawn.
        x0, y0, x1, y1 = RIBCAGE
        sun = [(x, y) for (x, y) in px if x0 <= x <= x1 and y0 <= y <= y1 and p[x, y][:3] in (BONE, BONE_SHADE)]
    attack = []
    for k, level in enumerate((0, 1, 2, 2, 1, 0)):
        f = m.copy()
        fp = f.load()
        cx = sum(x for x, _ in sun) / len(sun)
        cy = sum(y for _, y in sun) / len(sun)
        if RIBCAGE:
            cx, cy = 96, RIBCAGE[1] + 8
        for x, y in sun:
            r = math.hypot(x - cx, y - cy)
            if RIBCAGE:
                if level == 1 and fp[x, y][:3] == BONE and (x + y) % 2 == 0:
                    fp[x, y] = WHITE + (255,)
                if level == 2:
                    fp[x, y] = ((0xFF, 0xFF, 0xFF) if r <= 3.5 else WHITE if fp[x, y][:3] == BONE else BRIGHT) + (255,)
                continue
            if level >= 1 and fp[x, y][:3] == GOLD:
                fp[x, y] = BRIGHT + (255,)
            if level == 2 and r <= 2.5:
                fp[x, y] = WHITE + (255,)
        for c in pennants:
            wave_pennant(m, f, c, (0, 0, math.pi / 2, math.pi, math.pi, 0)[k])
        attack.append(f)
    # Owner, 2026-11-05: the 4-frame blink at 8 fps (four flashes a second) "is quite fast". Now one slow pulse a
    # second: the outline warms dark gold, gold, bright gold, then cools back and rests (8 frames at 8 fps).
    DARK_GOLD = DARK
    breach = []
    for tone in (None, DARK_GOLD, GOLD, BRIGHT, GOLD, DARK_GOLD, None, None):
        f = m.copy()
        if tone:
            fp = f.load()
            for (x, y) in px:
                if fp[x, y][:3] == NAVY and any((x + dx, y + dy) not in px for dx, dy in N8[:4]):
                    fp[x, y] = tone + (255,)
        breach.append(f)
    strip(idle).save(D + "idle_loop.png")
    strip(attack).save(D + "attack.png")
    strip(breach).save(D + "breach_loop.png")
    for name, fr in (("idle_loop", idle), ("attack", attack), ("breach_loop", breach)):
        diffs = [sum(1 for a, b in zip(f.getdata(), m.getdata()) if a != b) for f in fr]
        print(name, "pixels changed per frame vs the master:", diffs)


if __name__ == "__main__":
    main()
