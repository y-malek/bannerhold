#!/usr/bin/env python3
"""Draw the whole lane as a Castle Fight style map at Bannerhold's real dimensions (a schematic, GDD v2.12).

Positions come from data/balance.json (Keep, spawn, towers, Gate, lane length) and ART_BIBLE.md 10 (sockets,
6 tiles behind each Keep, 4-tile path, the Keep premises). The fenced plots, the road surface, the centre landmark
and the stands are ART_BIBLE.md 10.2 and 16.1 (Appendix B #23). It is a layout in tiles, not art.

Usage:
    python tools/art/make_lane_map.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artlib as A  # noqa: E402

OUT = os.path.join(A.DOCS_ART, "proposals", "owner-brief-2026-11-01", "lane_map.png")
T = A.PX_PER_WU                  # px per tile in the schematic: the spec's density
VIEW_H = A.VIEW[1] / T           # tiles in the view's height (22.5)
BEHIND = 6        # view-only tiles behind each Keep
PATH_TOP = 9.25


def main():
    m = A.load_json(A.DATA, "balance.json")["match"]
    lane = m["lane_tiles"]
    x0, y0 = 40, 70
    total = lane + 2 * BEHIND
    s = A.Sheet(x0 * 2 + total * T, y0 + int(VIEW_H * T) + 150)
    s.title("Castle Fight style lane at Bannerhold's real size (GDD v2.12; schematic, in tiles)",
            "Fenced build plots beside one road at each end, a neutral middle with a landmark, a framed field. "
            "Sim positions from data/balance.json; sockets from ART_BIBLE 10.2; the enemy side is the mirror.")

    def X(tx):
        return x0 + int((tx + BEHIND) * T)

    def Y(ty):
        return y0 + int(ty * T)

    def box(tx, ty, w, h, fill, label="", outline="night_navy", mirror=False, size=10):
        if mirror:
            tx = lane - tx - w
        s.rect((X(tx), Y(ty), X(tx + w) - 1, Y(ty + h) - 1), fill=fill, outline=outline)
        if label:
            s.text((X(tx) + 3, Y(ty) + 2), label, size, "pure_white")

    # field, stands, road
    box(-BEHIND, 0, total, VIEW_H, "olive_3", outline=None)
    box(-BEHIND, 0, total, 1.5, "rose_grey_2", "Conclave stands (crowd = Favor), under the minimap strip", None)
    box(-BEHIND, 20.5, total, 2.0, "rose_grey_2", "Conclave stands, under the hero and build bar", None)
    box(-BEHIND, PATH_TOP, total, 4, "umber", outline=None)
    for mirror in (False, True):
        box(-BEHIND, PATH_TOP, BEHIND + 12, 4, "grey_5", outline=None, mirror=mirror)

    # Banner ring and the off-path landmark (Castle Fight's central pond and grove)
    box(26, PATH_TOP, 8, 4, "grey_7", "BANNER RING 26-34", outline="pale_steel")
    box(27, 3.5, 6, 4.5, "harbor_blue", "fountain / grove", outline="deep_harbor")
    box(27, 14.5, 6, 4.5, "moss", "garden / statues", outline="forest_shadow")

    for mirror, team, plot in ((False, "royal_blue", "Sunmarch base ground"), (True, "brick_red", "enemy base ground")):
        # fenced plots: the build grids plus the Mints
        for ty in (1.75, 13.75):
            box(-0.75, ty, 7.0, 7.0, "khaki_2", outline="amber_brown_2", mirror=mirror)
        box(-BEHIND + 0.25, 2.5, 4.0, 4.0, "khaki_2", outline="amber_brown_2", mirror=mirror)
        box(-BEHIND + 0.25, 15.0, 4.0, 4.0, "khaki_2", outline="amber_brown_2", mirror=mirror)
        n = 0
        for ty in (2.0, 4.25, 6.5, 14.0, 16.25, 18.5):
            for tx in (-0.5, 1.75, 4.0):
                if n in (8, 17):
                    box(tx, ty, 2, 2, "amber", "MINT", mirror=mirror, size=9)
                elif n < 7 or 9 <= n < 16:
                    box(tx, ty, 2, 2, "pine_teal", mirror=mirror)
                n += 1
        box(-BEHIND + 0.75, 3.0, 3, 3, "sun_gold", "SHRINE", mirror=mirror, size=9)
        box(-BEHIND + 0.75, 15.5, 3, 3, "amethyst", "ELITE", mirror=mirror, size=9)
        box(m["keep_x"] - 2, PATH_TOP, 4, 4, team, "KEEP", mirror=mirror)
        for tx, ty in zip(m["tower_x"], (7.25, 13.25, 5.0)):
            box(tx - 1, ty, 2, 2, "pale_steel", "T", mirror=mirror, size=9)
        box(m["gate_x"] - 0.5, PATH_TOP - 1, 1, 6, "brick_red", mirror=mirror)
        box(m["gate_x"], PATH_TOP, 2, 4, "deep_pine", "HOME", mirror=mirror, size=9)
        sx = lane - m["spawn_x"] if mirror else m["spawn_x"]
        s.line([(X(sx), Y(PATH_TOP)), (X(sx), Y(PATH_TOP + 4))], "sun_gold", 2)
        tx = 0.0 if not mirror else lane - 6.0
        s.text((X(tx), Y(8.75) + 2), plot + " inside the fences", 9, "frost_white")

    s.text((X(12.5), Y(PATH_TOP + 1.5)), "cobbles near the bases, packed earth in the field (units walk only here)", 10, "frost_white")

    # Keep premises: the builder never leaves them (GDD 3.1, 3.7)
    for left in (-BEHIND, lane - 10):
        s.rect((X(left) + 2, Y(1.5) + 2, X(left + BEHIND + 10) - 2, Y(21.0)), outline="pure_white", width=1)
    s.text((X(-BEHIND) + 6, Y(21.0) + 3), "KEEP PREMISES: the builder stays inside (tiles -6 to 10)", 9, "pure_white")

    # camera windows: 40 tiles wide (GDD 12.3)
    for left, label, col in ((-BEHIND, "HOME view: 40 tiles", "sky_blue"), (18, "FRONT view: 40 tiles", "sun_gold")):
        s.rect((X(left), Y(0) + (2 if col == "sky_blue" else 6), X(left + 40) - 1, Y(VIEW_H) - (2 if col == "sky_blue" else 6)),
               outline=col, width=2)
        s.text((X(left) + 6, Y(VIEW_H) - 22), label, 10, col)

    # ruler
    for k in range(-BEHIND, lane + BEHIND + 1, 2):
        s.line([(X(k), Y(VIEW_H)), (X(k), Y(VIEW_H) + 5)], "lavender_grey")
        s.text((X(k), Y(VIEW_H) + 7), str(k), 9, "lavender_grey", "ma")
    for k, label in ((m["keep_x"], "Keep 1.5"), (m["spawn_x"], "spawn 8"), (m["gate_x"], "Gate 10"), (30, "centre 30")):
        s.text((X(k), Y(VIEW_H) + 20), label, 9, "sun_gold", "ma")

    notes = [
        "From Castle Fight (layout only, no Warcraft III art): one horizontal road; fenced build plots on both sides of it at each end; "
        "the castle at the end of the road; a neutral middle with a landmark; a framed field.",
        "Kept from Bannerhold: the Conclave stands frame the field instead of forest, because the crowd is a mechanic (Favor, Crowd Boons). "
        "The Banner ring is the centre landmark; the fountain and garden sit off the path.",
        "Castle Fight rules (GDD v2.12): the builder is the only unit you control and stays in its premises; every unit can destroy every building in a base; "
        "the Keep is the only win. So the sockets get simulation positions (GDD 3.1, 17 #9).",
        "Two plots per side (above and below the road) also fit a later 2v2 (GDD 16.2): one plot per player. "
        f"1 tile = {T} px (48 px minimum detail, GDD v2.12); the layout in tiles did not change.",
    ]
    y = Y(VIEW_H) + 50
    for line in notes:
        s.text((x0, y), line, 12, "frost_white")
        y += 22
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    s.im.save(OUT, optimize=True)
    print("Wrote", os.path.relpath(OUT, A.ROOT))


if __name__ == "__main__":
    main()
