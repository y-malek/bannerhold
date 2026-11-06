#!/usr/bin/env python3
"""Squire Hall idle_loop and spawn_pulse, made from the master itself (owner review 2026-11-05).

Since 2026-11-06 only the idle loop is game art: the spawn pulse is retired to source/spawn_pulse_retired.png, as the
building's action is an effect (ART_BIBLE.md 14.8, Appendix B #31).

The PixelLab loops redrew the hall (the idle loop's 4 frames were identical, and 188 px off the master, so the
building popped; the spawn pulse redrew the roof and spire). A building is an image with small animated parts
(ART_BIBLE.md 21.4), so here only the parts move and every other pixel stays the master's:
- idle_loop (4 frames, 6 fps): the right banner's lower hem ripples by 1 px; the two windows' light flickers
  between gold #EFA323 and the brighter #FAC053 (both in the Sunmarch palette).
- spawn_pulse (4 frames, 12 fps): the door opens a crack (a 3 px gap in the lighter navy) for two frames and
  shuts; the banner snaps out 1 px. (The first version opened both leaves to a dark interior; the owner found
  it "too much", 2026-11-05.)
Regions are this master's (measured 2026-11-05); a new master needs them measured again.

Usage (from the repository root): python docs/art/proposals/golden-sample-2026-11/hall_loops.py
"""
from PIL import Image

D = "assets/buildings/sunmarch/squire_hall/"
BANNER = (58, 39, 65, 58)      # x0, y0, x1, y1 inclusive: the right banner (team-coded cloth)
WINDOWS = [(5, 42, 10, 55), (47, 42, 52, 55)]
DOOR = (24, 49, 33, 61)
GOLD, BRIGHT = (0xEF, 0xA3, 0x23), (0xFA, 0xC0, 0x53)
DARK, DARKER = (0x25, 0x2B, 0x34), (0x20, 0x34, 0x53)   # both in the Sunmarch palette


def ripple(src, dst, shift_rows):
    """Shift each banner row y by shift_rows(y) px; the gap takes the wall colour beside the banner."""
    s, p = src.load(), dst.load()
    x0, y0, x1, y1 = BANNER
    for y in range(y0, y1 + 1):
        dx = shift_rows(y)
        if not dx:
            continue
        wall = s[x0 - 1, y]
        for x in range(x0, x1 + 1):
            sx = x - dx
            p[x, y] = s[sx, y] if x0 <= sx <= x1 else wall


def flicker(dst, bright):
    p = dst.load()
    for x0, y0, x1, y1 in WINDOWS:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                r, g, b, a = p[x, y]
                if a and (r, g, b) == GOLD and (x + y) % 2 == (0 if bright else 1):
                    p[x, y] = BRIGHT + (a,)


def door(dst, amount, soft=False):
    """amount 0 shut, 1 half open (the right leaf swung in), 2 open. soft: the interior is the lighter navy only."""
    if not amount:
        return
    p = dst.load()
    x0, y0, x1, y1 = DOOR
    mid = (x0 + x1) // 2
    for y in range(y0 + 1, y1 + 1):
        for x in range(x0 + 1, x1):
            if amount == 2 or (x > mid and (not soft or x <= mid + 3)):
                r, g, b, a = p[x, y]
                if a:
                    p[x, y] = (DARKER if soft or y < y0 + 4 else DARK) + (a,)


def strip(frames):
    out = Image.new("RGBA", (72 * len(frames), 72))
    for k, f in enumerate(frames):
        out.paste(f, (72 * k, 0))
    return out


def main():
    m = Image.open(D + "master.png").convert("RGBA")
    hem = 52
    idle = []
    for k, (off, bright) in enumerate(((0, None), (1, True), (0, None), (-1, False))):
        f = m.copy()
        ripple(m, f, lambda y, off=off: off if y >= hem else 0)
        if bright is not None:
            flicker(f, bright)
        idle.append(f)
    # Owner, 2026-11-05: the door opening and closing "seems too much". Softer: the door opens a crack for two
    # frames, in the lighter navy; the banner snaps 1 px.
    spawn = []
    for amount, snap in ((1, 1), (1, 1), (0, 0), (0, 0)):
        f = m.copy()
        ripple(m, f, lambda y, snap=snap: snap if y >= hem - 4 else 0)
        door(f, amount, soft=True)
        spawn.append(f)
    strip(idle).save(D + "idle_loop.png")
    # Retired 2026-11-06 (owner: building actions are "clunky"; the action is an effect, ART_BIBLE.md 14.8): the pulse
    # is still made, for the record, into source/ only.
    strip(spawn).save(D + "source/spawn_pulse_retired.png")
    for name, fr in (("idle_loop", idle), ("spawn_pulse", spawn)):
        diffs = [sum(1 for a, b in zip(f.getdata(), m.getdata()) if a != b) for f in fr]
        print(name, "pixels changed per frame vs the master:", diffs)


if __name__ == "__main__":
    main()
