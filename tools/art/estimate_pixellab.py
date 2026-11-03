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
- the builder (GDD 3.7) and a destroyed state on every structure (GDD v2.12) come from art_specs.json
- an animation with fewer than 4 or an odd number of frames is generated at the next allowed count and cut down
- each structure: one image, one edit per further state, one animation per loop
- effects are made in vfx_workbench (free); small, exact pieces can be drawn in code with claude-pxl instead (free)
- unit and building icons are cut from their sprites by script (free)
- the shared assets (tiles, props, effects, icons, portraits, UI) and their tools are art_specs.json shared_assets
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


def drawn_icons():
    """Icons drawn one by one, counted from data/: skills, relics, Edicts, temperaments, contracts, Conclave rules,
    plus the Armory tracks (3), Crowd Boons (3), Wrathfall, the guild facilities (4) and career node types (10)."""
    skills = len(A.load_json(A.DATA, "skills.json")["skills"])
    return (skills + count("relics.json", "relics") + count("edicts.json", "edicts")
            + count("temperaments.json", "temperaments") + count("contracts.json", "contracts")
            + count("conclave_rules.json", "rules") + 3 + 3 + 1 + 4 + 10)


def shared_count(item, sprites):
    """How many of a shared_assets item (art_specs.json): a number, or counted from the data or the sprites."""
    return {"drawn_icons": drawn_icons, "sprite_icons": lambda: sprites}[item["count_from"]]()         if "count_from" in item else item["count"]


def shared_cost(item, scale=1.0):
    """Generations for one of a shared_assets item; size_px is at the spec's density."""
    size = round(item.get("size_px", 0) * scale)
    return {"tileset": lambda: 15, "ui_asset": lambda: 10, "image_pro": lambda: 25, "free": lambda: 0,
            "image": lambda: image_cost(size), "anim": lambda: anim_cost(size, size, item["frames"])}[item["cost"]]()


def estimate(d):
    """Rows of (group, item, how many, tool, generations); generations are before retries.
    d: pixel density as a multiple of 16 px per tile; the shared assets come from art_specs.json shared_assets."""
    scale = d * A.PLAN_PX_PER_WU / A.PX_PER_WU     # spec canvases -> canvases at density d
    specs, bal, _heroes, _skills, _vfx = R.load()
    ents = list(R.expand_entities(specs).values())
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
        gens += image_cost(max(w, h)) * len(st["states"])
        n_states += len(st["states"])
        for n in frame_counts(st["anims"]):
            gens += anim_cost(w, h, n)
            n_loops += 1
    rows.append(("Buildings", "Every structure, its states (destroyed on all) and loops",
                 f"{len(structs)} ({n_states} states, {n_loops} loops)", "Pro Flash image and edits, animate_object", gens))

    for item in specs["shared_assets"]:
        n = shared_count(item, len(ents) + len(structs))
        rows.append((item["group"], item["what"], str(n), item["tool"], n * shared_cost(item, scale)))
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
