#!/usr/bin/env python3
"""Crop one figure per asset from the owner's concept sheets into the asset's source/concept_owner.png.

build_pixellab_plan.py lists source/concept_*.png first as an asset's style reference (ART_BIBLE.md 21.7), so every
brief points at the owner's picture of that asset. A crop is a reference only: never shipped, traced or used as an
init image (21.5). The boxes are measured on the sheets (2026-11-05); see concepts/README.md for what each sheet
may and may not be used for. Existing files are kept unless --force.

Usage (from the repository root):
    python docs/art/proposals/owner-brief-2026-11-01/crop_concepts.py [--force] [--sheet OUT.png]
"""
import argparse
import os
import sys

from PIL import Image

C = "docs/art/proposals/owner-brief-2026-11-01/concepts/"
ROSTER = C + "Gemini_Generated_Image_51pn9751pn9751pn (3).jpg"     # index #12: every faction troop

# (faction, row y0, y1, [(id, x0, x1[, own y0]), ...]) on the 2752x1536 roster sheet; the name labels and the
# faction titles (over the first cell of each row) are left out
ROWS = [
    ("sunmarch", 105, 440, [("sun_knight", 150, 360, 182), ("bowman", 440, 680), ("lightbow", 760, 980),
                            ("acolyte", 1060, 1320), ("dawn_priest", 1390, 1580), ("dawn_lancer", 1660, 2040),
                            ("sun_seraph", 2060, 2280), ("trebuchet", 2350, 2700)]),
    ("marrowkin", 480, 790, [("rotbelly", 150, 360, 528), ("bone_archer", 480, 720), ("ghost_archer", 840, 1080),
                             ("grave_witch", 1220, 1430), ("lich", 1570, 1820), ("stitch_giant", 1960, 2350),
                             ("banshee", 2420, 2620)]),
    ("goldbanner", 840, 1130, [("sellsword", 160, 400, 888), ("pikeman", 460, 850), ("crossbow", 900, 1130),
                               ("hedge_mage", 1270, 1460), ("ram", 1570, 1940), ("knight_errant", 2080, 2290),
                               ("longbow_captain", 2380, 2650)]),
    ("brimhorn", 1190, 1480, [("ironjaw", 140, 370, 1230), ("harpooner", 480, 800), ("storm_harpooner", 860, 1200),
                              ("ash_shaman", 1260, 1490), ("flame_seer", 1600, 1840), ("lava_golem", 1920, 2240),
                              ("wyvern_rider", 2280, 2690)]),
]


HEROES = C + "Gemini_Generated_Image_51pn9751pn9751pn (2).jpg"     # #11: the 8 guild hero classes
HERO_ROW = (172, 490, [("ironwall", 58, 352), ("brightshield", 395, 688), ("nightfang", 730, 1023),
                       ("galeblade", 1064, 1357), ("lightmender", 1397, 1690), ("runebinder", 1732, 2025),
                       ("gravecutter", 2064, 2357), ("stormwright", 2399, 2692)])
BUILDINGS = C + "Gemini_Generated_Image_gjgj0ugjgj0ugjgj (2).jpg"  # #18: each House's architecture
STATES = C + "Gemini_Generated_Image_gjgj0ugjgj0ugjgj (1).jpg"     # #17: building states
BATCH0 = C + "Gemini_Generated_Image_gjgj0ugjgj0ugjgj (3).jpg"     # #19: the golden sample and the builder
SIGNATURES = C + "Gemini_Generated_Image_gjgj0ugjgj0ugjgj.jpg"     # #21: hero signature moments
REF = "docs/art/proposals/owner-brief-2026-11-01/crops/"           # references not tied to one asset

# A master's style image is source/concept_owner.png (one figure, its design). Signature poses and state strips are
# saved as signature_concept_owner.png and states_concept_owner.png: build_pixellab_plan.py's concept_*.png glob does
# not pick them, since effects and sheets of figures make poor style images (21.5); they are for the clip briefs.
OTHERS = [
    (BUILDINGS, (90, 230, 710, 773), "assets/buildings/sunmarch/keep_sunmarch/source/concept_owner.png"),
    (BUILDINGS, (773, 230, 1382, 773), "assets/buildings/marrowkin/keep_marrowkin/source/concept_owner.png"),
    (BUILDINGS, (1455, 230, 2036, 773), "assets/buildings/goldbanner/keep_goldbanner/source/concept_owner.png"),
    (BUILDINGS, (2090, 230, 2709, 773), "assets/buildings/brimhorn/keep_brimhorn/source/concept_owner.png"),
    (BUILDINGS, (64, 830, 718, 1455), "assets/buildings/sunmarch/dawn_cathedral/source/concept_owner.png"),
    (BUILDINGS, (745, 830, 1382, 1455), "assets/buildings/marrowkin/necropolis/source/concept_owner.png"),
    # "Hall" and "Forge" could each be more than one building (Sellsword Hall or Hall of Gold; War or Lava Forge)
    (BUILDINGS, (1455, 830, 2036, 1455), REF + "goldbanner_hall_architecture.png"),
    (BUILDINGS, (2090, 830, 2709, 1455), REF + "brimhorn_forge_architecture.png"),
    (STATES, (730, 880, 1230, 1480), "assets/buildings/brimhorn/ironjaw_den/source/concept_owner.png"),
    (STATES, (230, 880, 2720, 1480), "assets/buildings/brimhorn/ironjaw_den/source/states_concept_owner.png"),
    (BATCH0, (1450, 830, 2050, 1440), "assets/units/guild/builder/source/concept_owner.png"),
    (SIGNATURES, (0, 112, 920, 740), "assets/heroes/ironwall/source/signature_concept_owner.png"),
    (SIGNATURES, (920, 112, 1830, 740), "assets/heroes/lightmender/source/signature_concept_owner.png"),
    (SIGNATURES, (1830, 112, 2752, 740), "assets/heroes/gravecutter/source/signature_concept_owner.png"),
    (SIGNATURES, (0, 780, 920, 1470), "assets/heroes/runebinder/source/signature_concept_owner.png"),
    (SIGNATURES, (920, 780, 1830, 1470), "assets/legends/valen_the_bright/source/signature_concept_owner.png"),
    (SIGNATURES, (1830, 780, 2752, 1470), "assets/legends/borr_ashfist/source/signature_concept_owner.png"),
]


def jobs():
    for faction, y0, y1, cells in ROWS:
        for eid, x0, x1, *top in cells:
            yield ROSTER, (x0, top[0] if top else y0, x1, y1), os.path.join("assets", "units", faction, eid, "source", "concept_owner.png")
    y0, y1, cells = HERO_ROW
    for eid, x0, x1 in cells:
        yield HEROES, (x0, y0, x1, y1), os.path.join("assets", "heroes", eid, "source", "concept_owner.png")
    yield from OTHERS


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--sheet", help="also write a contact sheet of every crop here")
    a = ap.parse_args(argv)
    cache, made, kept, crops = {}, 0, 0, []
    for src, box, out in jobs():
        im = cache.setdefault(src, Image.open(src).convert("RGB"))
        crop = im.crop(box)
        crops.append((out, crop))
        if os.path.exists(out) and not a.force:
            kept += 1
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        crop.save(out)
        made += 1
    if a.sheet:
        th = 200
        tiles = []
        for out, c in crops:
            c = c.copy()
            c.thumbnail((th, th))
            tiles.append(c)
        cols = 8
        sh = Image.new("RGB", (cols * th, -(-len(tiles) // cols) * th), (20, 20, 20))
        for k, t in enumerate(tiles):
            sh.paste(t, ((k % cols) * th, (k // cols) * th))
        sh.save(a.sheet)
    print(f"{made} written, {kept} kept (use --force to replace)")


if __name__ == "__main__":
    sys.exit(main())
