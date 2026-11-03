#!/usr/bin/env python3
"""Turn a raw PixelLab sprite into a first-pass frame on its spec canvas (ART_BIBLE.md 21.2 step 4).

It does the mechanical part of the cleanup. The hand pass in Aseprite still follows.
- mirror (--mirror): use the west view, mirrored, when it shows the silhouette hook better (11.6 accepts the hand swap)
- 1-bit alpha: alpha below 128 becomes transparent, the rest opaque
- palette: every pixel snaps to the faction palette (OKLab nearest, as check_sprites.py --fix), then the least-used
  colours merge into their nearest neighbour until the tier colour budget fits (2.6)
- outline: every opaque pixel that touches transparency becomes #101E39 (2.2)
- orphans (--fix-orphans): lone pixels take their most common neighbour's colour, least distinct first, until at most
  6 remain (2.4). Off by default: on generated art most lone pixels are highlights and faces, which only the hand pass
  can tell from noise
- team slot: pixels on the team A ramp get alpha 252/253/254 (4.4)
- placement: the lowest pixel on the floor row (anchor y - 1); the feet centred on draw_cx, or on the anchor x (10.4)

Usage:
    python tools/art/import_pixellab.py raw.png --id squire --out assets/units/sunmarch/squire/master.png
    python tools/art/import_pixellab.py west.png --id squire --out master.png --mirror --preview review.png
"""
import argparse
import json
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402

import artlib as A  # noqa: E402
import check_sprites as C  # noqa: E402

OUTLINE = "#101E39"
N8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def hexof(p):
    return "#%02X%02X%02X" % p[:3]


def snap(im, allowed):
    """Map every opaque pixel to the nearest allowed colour; returns {(x, y): hex}."""
    pal = [(h, C.oklab(A.hex_rgb(h))) for h in sorted(allowed)]
    cache, px = {}, {}
    src = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = src[x, y]
            if a < 128:
                continue
            if (r, g, b) not in cache:
                L = C.oklab((r, g, b))
                cache[(r, g, b)] = min(pal, key=lambda pc: math.dist(L, pc[1]))[0]
            px[(x, y)] = cache[(r, g, b)]
    return px


def fit_budget(px, budget, keep):
    """Merge the least-used colours into their nearest remaining colour until the budget fits."""
    merged = []
    while budget and len(set(px.values())) > budget:
        use = Counter(px.values())
        victims = [c for c, _ in sorted(use.items(), key=lambda kv: kv[1]) if c not in keep]
        if not victims:
            break
        v = victims[0]
        Lv = C.oklab(A.hex_rgb(v))
        to = min((c for c in use if c != v), key=lambda c: math.dist(Lv, C.oklab(A.hex_rgb(c))))
        for k, c in px.items():
            if c == v:
                px[k] = to
        merged.append(f"{v}->{to} ({use[v]} px)")
    return merged


def outline(px):
    edge = [k for k in px if any((k[0] + dx, k[1] + dy) not in px for dx, dy in N4)]
    changed = sum(1 for k in edge if px[k] != OUTLINE)
    for k in edge:
        px[k] = OUTLINE
    return changed


def orphans(px):
    """Lone pixels: no same-colour neighbour, diagonals included. Outline pixels are never touched."""
    return [k for k, c in px.items() if c != OUTLINE and not any(px.get((k[0] + dx, k[1] + dy)) == c for dx, dy in N8)]


def clean_orphans(px, keep_max=6):
    fixed = 0
    for _ in range(4):
        found = orphans(px)
        if len(found) <= keep_max:
            break
        scored = []
        for k in found:
            nb = Counter(px[(k[0] + dx, k[1] + dy)] for dx, dy in N8 if (k[0] + dx, k[1] + dy) in px)
            to = nb.most_common(1)[0][0]
            scored.append((math.dist(C.oklab(A.hex_rgb(px[k])), C.oklab(A.hex_rgb(to))), k, to))
        scored.sort()
        for _, k, to in scored[:len(found) - keep_max]:
            px[k] = to
            fixed += 1
    return fixed


def feet_cx(px):
    bottom = max(y for _, y in px)
    xs = [x for x, y in px if y >= bottom - 2]
    return sum(xs) / len(xs)


def place(px, spec, front_x=None):
    """Feet on the anchor (or the front pixel on front_x). A sprite wider than the room on one side is shifted just
    enough to fit, and the feet's distance from the anchor is reported: a review finding, never a silent change."""
    cw, ch = spec["canvas"]
    ax, ay = spec["anchor"]
    cx = spec.get("draw_cx", ax)
    x0, x1 = min(x for x, _ in px), max(x for x, _ in px)
    dx = front_x - (x1 + 1) if front_x is not None else round(cx - feet_cx(px) - 0.5)
    if x1 - x0 < cw:
        dx = min(max(dx, -x0), cw - 1 - x1)
    dy = (ay - 1) - max(y for _, y in px)
    out = {(x + dx, y + dy): c for (x, y), c in px.items()}
    clipped = sum(1 for x, y in out if not (0 <= x < cw and 0 <= y < ch))
    feet_offset = round(feet_cx(out) + 0.5 - cx, 1) if front_x is None else None
    return {k: c for k, c in out.items() if 0 <= k[0] < cw and 0 <= k[1] < ch}, clipped, feet_offset


def render(px, size, team_ramp, team=None):
    """team None: write alpha codes; 'a' or 'b': paint that team's ramp (for previews)."""
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    p = im.load()
    for (x, y), c in px.items():
        if c in team_ramp:
            t = team_ramp.index(c)
            p[x, y] = A.hex_rgb(c) + (252 + t,) if team is None else A.hex_rgb(team[t]) + (255,)
        else:
            p[x, y] = A.hex_rgb(c) + (255,)
    return im


def preview(px, size, ramps, path):
    """1x and 4x, team A and team B, and the silhouette test (2.7) on the lane path colour."""
    a, b = (render(px, size, ramps["a"], ramps[t]) for t in ("a", "b"))
    sil = Image.new("RGBA", size, (0, 0, 0, 0))
    for k in px:
        sil.putpixel(k, (0, 0, 0, 255))
    w, h = size
    S = 4
    sheet = Image.new("RGBA", (w * 3 + 16 + (w * S + 8) * 3, max(h * S, h) + 8), A.hex_rgb("#755C5D") + (255,))
    for i, im in enumerate((a, b, sil)):
        sheet.alpha_composite(im, (4 + i * w, 4))
        sheet.alpha_composite(im.resize((w * S, h * S), Image.NEAREST), (w * 3 + 16 + i * (w * S + 8), 4))
    sheet.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raw")
    ap.add_argument("--id", required=True, help="entity id in art_specs.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mirror", action="store_true")
    ap.add_argument("--palette", choices=["faction", "master"], default="faction",
                    help="snap to the faction palette (default) or the whole master palette; off-faction colours are then "
                         "listed by check_sprites.py as exceptions to review")
    ap.add_argument("--fix-orphans", action="store_true", help="recolour lone pixels until at most 6 remain")
    ap.add_argument("--front-x", type=int, help="front anchor without draw_cx: the canvas x (pixel edge) of the frontmost "
                                                "pixel, e.g. the War Mammoth's anchor x plus its tusk length (10.4, art_specs.json notes)")
    ap.add_argument("--preview", help="write a review image (team A, team B, silhouette at 1x and 4x)")
    a = ap.parse_args()

    spec = C.spec_for(a.id)
    if not spec:
        sys.exit(f"no spec for '{a.id}' in art_specs.json")
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    budget = fac["colour_budget"].get(C.TIER_BUDGET.get(spec.get("cat"), ""))
    if spec.get("kind") == "keep":
        budget = fac["colour_budget"]["keep"]
    team_ramp = [h.upper() for h in fac["teams"]["a"]["ramp"]]
    ramps = {t: [h.upper() for h in fac["teams"][t]["ramp"]] for t in ("a", "b")}

    im = Image.open(a.raw).convert("RGBA")
    if a.mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    allowed = C.faction_allowed(spec.get("faction"), a.id) if a.palette == "faction" else A.master()[1] - {"#000000"}
    px = snap(im, allowed)
    if not px:
        sys.exit(f"{a.raw}: no opaque pixels")
    merged = fit_budget(px, budget, keep={OUTLINE, *team_ramp})
    px, clipped, feet_offset = place(px, spec, a.front_x)
    n_outline = outline(px)
    n_orphans = clean_orphans(px) if a.fix_orphans else 0

    out = render(px, tuple(spec["canvas"]), team_ramp)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out.save(a.out)
    if a.preview:
        preview(px, tuple(spec["canvas"]), ramps, a.preview)

    xs, ys = [x for x, _ in px], [y for _, y in px]
    team_px = sum(1 for c in px.values() if c in team_ramp)
    interior_outline = sum(1 for k, c in px.items() if c == OUTLINE and all((k[0] + dx, k[1] + dy) in px for dx, dy in N4))
    report = {
        "id": a.id, "out": a.out, "mirrored": a.mirror, "px_per_wu": A.PX_PER_WU, "canvas": spec["canvas"],
        "visible_bounds": [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1],
        "spec_visible": [spec["body"][0] + 2, spec["body"][1] + 2] if spec.get("body") else None,
        "unique_colors": len(set(px.values())), "budget": budget,
        "team_slot_pct": round(100 * team_px / len(px), 1),
        "merged_colours": merged, "edge_pixels_set_to_outline": n_outline, "orphans_fixed": n_orphans,
        "orphans_left": len(orphans(px)), "interior_outline_pixels": interior_outline, "clipped_px": clipped,
        "feet_offset_px": feet_offset,
    }
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
