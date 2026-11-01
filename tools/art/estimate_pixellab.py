#!/usr/bin/env python3
"""Estimate the PixelLab generations for every asset the launch game needs, and what each plan covers.

It reads the same specs and data as build_register.py (characters, structures, skills, relics, Edicts, ...)
and applies PixelLab's cost rules (from PixelLab's help agent, 2026-11-01; check them again before buying):
- Pro Flash image, edit or inpaint: 5 generations up to 96 px on the longest side, 6 up to 208 px, 9 up to 256 px
- making a Pro Flash image an animatable character bills only its rotations: 1 up to 64 px, 2 up to 128, 5 up to 192, 8 up to 256
- animation (custom v3 or animate_object), per direction: max(1, ceil(width x height x frames / 65,536)),
  4-16 frames, even; width x height x frames at most 524,288
- top-down tileset (pro) 15 up to 32 px tiles; create_ui_asset 10 up to 256x256; create_image_pro 25 at 688x384
- vfx_workbench and pixelart_workbench are free for subscribers; create_map is free

Assumptions (ART_BIBLE.md 11, 13, 14, 16, 17, 21; GDD 13, v2.12):
- the spec's pixel density (art_specs.json: 24 px per tile, 1.5 times the old 16) unless --density says otherwise, as a
  multiple of 16 px per tile; one direction (east), mirrored
- humanoids become characters (rotations billed); machines and the War Mammoth stay one-direction objects
- the builder (GDD 3.7) is added; every structure gets a destroyed state (GDD v2.12)
- an animation with fewer than 4 or an odd number of frames is generated at the next allowed count and cut down
- each structure: one image, one edit per further state, one animation per loop
- effects are made in vfx_workbench (free); small, exact pieces can be drawn in code with claude-pxl instead (free)
- unit and building icons are cut from their sprites by script (free)
- retries x2.5 on every generated asset, as GDD 14.1

Usage:
    python tools/art/estimate_pixellab.py                # the v2.12 spec (24 px per tile)
    python tools/art/estimate_pixellab.py --density 1    # the old 16 px per tile spec, for comparison
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artlib as A  # noqa: E402
import build_register as R  # noqa: E402

RETRIES = 2.5
OBJECTS = {"trebuchet", "ram", "war_mammoth"}
MAX_AREA_FRAMES = 524_288
PLANS = [("Apprentice", 12, 99, 2_000), ("Artisan", 24, 220, 5_000), ("Architect", 50, 500, 10_000)]
BUILDER = {"id": "builder", "profile": "builder", "canvas": [32, 32],
           "anims": {"idle": [4, 5], "walk": [6, 10], "build": [6, 10]}}


def image_cost(longest):
    if longest <= 96:
        return 5
    if longest <= 208:
        return 6
    if longest <= 256:
        return 9
    raise ValueError(f"{longest} px is above Pro Flash's 256 px limit")


def rotation_cost(longest):
    for limit, cost in ((64, 1), (128, 2), (192, 5), (256, 8)):
        if longest <= limit:
            return cost
    raise ValueError(f"{longest} px is above the 256 px character limit")


def anim_cost(w, h, frames):
    n = max(4, frames + frames % 2)
    if w * h * n > MAX_AREA_FRAMES:
        raise ValueError(f"{w}x{h} x {n} frames is above PixelLab's {MAX_AREA_FRAMES} limit")
    return max(1, math.ceil(w * h * n / 65_536))


def frame_counts(anims):
    return [v[0] for v in anims.values() if isinstance(v, list) and v and v[0] > 1]


def scaled(canvas, d):
    return [round(canvas[0] * d), round(canvas[1] * d)]


def count(name, key):
    return len(A.load_json(A.DATA, name)[key])


def estimate(d):
    """Rows of (group, item, how many, tool, generations); generations are before retries.
    d: pixel density as a multiple of 16 px per tile; the fixed sizes below are at 16 px per tile."""
    scale = d * A.PLAN_PX_PER_WU / A.PX_PER_WU     # spec canvases -> canvases at density d
    specs, bal, _heroes, skills, _vfx = R.load()
    ents = list(R.expand_entities(specs).values()) + [BUILDER]
    structs = R.expand_structures(specs, bal)
    rows = []

    groups = {}
    for e in ents:
        w, h = scaled(e["canvas"], scale)
        g = groups.setdefault({"hero": "Hero classes", "legend": "Legends", "builder": "The builder"}.get(
            e["profile"], "Troops, siege, Elites"), [0, 0, 0])
        g[0] += 1
        g[1] += image_cost(max(w, h)) + (0 if e["id"] in OBJECTS else rotation_cost(max(w, h)))
        for n in frame_counts(e["anims"]):
            g[1] += anim_cost(w, h, n)
            g[2] += 1
    for name, (n, gens, anims) in groups.items():
        rows.append(("Characters and animations", name, f"{n} ({anims} animations)", "Pro Flash master, v3 animation", gens))

    n_states = n_loops = gens = 0
    for st in structs:
        w, h = scaled(st["canvas"], scale)
        if st["kind"] == "overlay":
            gens += image_cost(max(w, h))
            continue
        states = set(st["states"]) | ({"destroyed"} if st["kind"] != "banner" else set())
        gens += image_cost(max(w, h)) * len(states)
        n_states += len(states)
        for n in frame_counts(st["anims"]):
            gens += anim_cost(w, h, n)
            n_loops += 1
    rows.append(("Buildings", "Every structure, its states (destroyed on all) and loops",
                 f"{len(structs)} ({n_states} states, {n_loops} loops)", "Pro Flash image and edits, animate_object", gens))

    prop = image_cost(round(64 * d))
    rows += [
        ("Environment", "Ground tilesets (path, verge, cobbles, Banner ring, 4 base grounds and their edges)", "11", "Top-down tileset (pro)", 11 * 15),
        ("Environment", "Props: braziers, banners, racks, rubble, carts, markers, plot fences, fountain, statues, stands", "35", "Pro Flash image", 35 * prop),
        ("Environment", "Animated props: braziers, banners, fountain, crowd", "8", "animate_object", 8 * anim_cost(round(48 * d), round(48 * d), 6)),
        ("Environment", "Decals: scorch, cracks, frost, blood, briar, debris", "6", "Pro Flash image (or claude-pxl, free)", 6 * 5),
        ("Environment", "Backgrounds: main menu, season map, victory, defeat, loading, codex", "6", "create_image_pro 688×384", 6 * 25),
        ("Effects", "33 VFX families, 5 hit sparks, 8 match-wide effects, damage fire and smoke", "46", "vfx_workbench (free for subscribers) or pixelfx", 0),
        ("Effects", "Projectiles: arrows, bolts, harpoons, arcane bolts, boulder, Keep and tower shots", "17", "claude-pxl (free) or Pro Flash", 0),
        ("Effects", "Shared damage overlays per faction (cracks, scorch, breaches)", "12", "claude-pxl (free)", 0),
    ]
    items = (len(skills), count("relics.json", "relics"), count("edicts.json", "edicts"),
             count("temperaments.json", "temperaments"), count("contracts.json", "contracts"),
             count("conclave_rules.json", "rules"))
    drawn = sum(items) + 3 + 3 + 1 + 4 + 10   # + Armory tracks, Crowd Boons, Wrathfall, facilities, career node types
    rows += [
        ("Icons and items", f"Skills {items[0]}, relics {items[1]}, Edicts {items[2]}, temperaments {items[3]}, contracts {items[4]}, "
         f"Conclave rules {items[5]}, Armory 3, Boons 3, Wrathfall, facilities 4, career nodes 10", str(drawn), "Pro Flash image, 48 px", drawn * 5),
        ("Icons and items", "Status 12, blunders 8, resources 3, commands 5 (build, repair, sell, upgrade, sync)", "28", "claude-pxl (free)", 0),
        ("Icons and items", "Unit and building icons, cut from their sprites", f"{len(ents) + len(structs)}", "script (free)", 0),
        ("Portraits and UI", "Portraits and crests: 8 classes × 3 looks, 4 Legends × 2 sizes, 5 rivals, 4 sponsors, 6 crests", "47",
         "Pro Flash image", 47 * image_cost(round(96 * d))),
        ("Portraits and UI", "UI kit: frames, buttons (5 states), bars, panels, radial menu, minimap strip, cursors", "20 sheets", "create_ui_asset", 20 * 10),
    ]
    return rows


def report(d):
    rows = estimate(d)
    tile = round(A.PLAN_PX_PER_WU * d)
    troop = A.load_json(A.MANIFESTS, "art_specs.json")["profiles"]["troop"]["canvas"][0]
    print(f"\n## Every launch asset at {tile} px per tile (troop canvas {round(troop * tile / A.PX_PER_WU)} px)\n")
    print("| Group | Asset | How many | Tool | Generations |")
    print("|---|---|---|---|---:|")
    totals = {}
    for group, item, n, tool, gens in rows:
        print(f"| {group} | {item} | {n} | {tool} | {gens:,} |")
        totals[group] = totals.get(group, 0) + gens
    base = sum(totals.values())
    total = math.ceil(base * RETRIES)
    print(f"| **Total** | | | | **{base:,}** before retries, **{total:,}** with ×{RETRIES:g} |")
    print("\n| Group | With retries | Share |")
    print("|---|---:|---:|")
    for group, gens in totals.items():
        print(f"| {group} | {math.ceil(gens * RETRIES):,} | {gens / base:.0%} |")
    print("\n| Plan | Generations a month | Months to cover it | Monthly price | Yearly plan covers |")
    print("|---|---:|---:|---:|---|")
    for name, monthly, yearly, gens in PLANS:
        months = math.ceil(total / gens)
        print(f"| {name} | {gens:,} | {months} (${months * monthly}) | ${monthly} | {12 * gens:,} a year for ${yearly}: "
              f"{12 * gens / total:.1f}× the need |")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    d = float(sys.argv[sys.argv.index("--density") + 1]) if "--density" in sys.argv else A.PX_PER_WU / A.PLAN_PX_PER_WU
    report(d)


if __name__ == "__main__":
    main()
