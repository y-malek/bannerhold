#!/usr/bin/env python3
"""The mechanical part of the hand pass (ART_BIBLE.md 21.2 step 4) on a master or a strip, by the Bible's own rules.

1. Inner lines (2.2): an outline-colour pixel (#101E39) with no transparent pixel beside it (4-neighbours) is an inner
   line. It takes the darkest allowed colour of the ramp its neighbours belong to ("inner lines use the darkest colour
   of the local material ramp, never the outline colour").
2. Lone pixels (2.4): a pixel with no same-colour neighbour (diagonals count) is merged into its commonest neighbour,
   the least distinct first, until at most --keep remain. What survives is the most distinct: eyes, glints, accents,
   which the Bible keeps on purpose.
3. Team slot (4.4): team-coded pixels keep their codes; a merge never moves a pixel onto or off the team ramp.
   --widen-team N widens a thin stripe by N columns on its shadow side (light cloth beside it only).
Lone pixels merge into the neighbour nearest in tone, so a speckled highlight isn't pulled into the dark around it.
Inner lines sit --inner-steps ramp steps below their material (default 2; "darkest" is the Bible's literal wording,
which made steel heavier than the golden sample on the Sun Knight).

The outer outline, the silhouette and the canvas never change. The input is not overwritten unless --out names it.

Usage:
    python tools/art/hand_pass.py MASTER.png --id bowman [--keep 6] [--frame-width 48] [--out OUT.png] [--preview P.png]
"""
import argparse
import json
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image  # noqa: E402

import artlib as A  # noqa: E402
import check_sprites as C  # noqa: E402

OUTLINE = "#101E39"
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def load(fr):
    """{(x, y): (hex, alpha)} for opaque pixels; alpha keeps the team codes."""
    p = fr.load()
    return {(x, y): ("#%02X%02X%02X" % p[x, y][:3], p[x, y][3])
            for y in range(fr.height) for x in range(fr.width) if p[x, y][3]}


def save(px, size):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    p = im.load()
    for (x, y), (h, a) in px.items():
        p[x, y] = A.hex_rgb(h) + (a,)
    return im


def ramp_index(allowed):
    """colour -> every allowed ramp it belongs to (dark to light, palette_master.json); a colour such as white sits in
    several ramps, so the caller picks the one its neighbours agree on."""
    _, _, ramps = A.master()
    idx = {}
    for name, r in ramps.items():
        r = [h.upper() for h in r if h.upper() in allowed]
        if len(r) < 2:
            continue
        for h in r:
            idx.setdefault(h, []).append(r)
    return idx


def inner_lines(px, ramps, steps):
    """steps: how far below the material colour the inner line sits (None: the ramp's darkest, the Bible's wording)."""
    changed = 0
    used = {v[0] for v in px.values()}        # stay inside the sprite's own colours: the tier budget (2.6) holds
    for k, (h, a) in list(px.items()):
        if h != OUTLINE or any((k[0] + dx, k[1] + dy) not in px for dx, dy in N4):
            continue
        nb = Counter(px[q] for q in ((k[0] + dx, k[1] + dy) for dx, dy in N8) if q in px and px[q][0] != OUTLINE)
        if not nb:
            continue
        (c, ca), _ = nb.most_common(1)[0]
        cands = ramps.get(c)
        if not cands:
            continue
        cols = {v[0] for v in nb}
        r = max(cands, key=lambda r: (len(cols & set(r)), -len(r)))   # the ramp most neighbours share
        i = r.index(c)
        want = 0 if steps is None else max(0, i - steps)
        # the wanted step if the sprite already uses it, else the nearest darker step it does use
        darker = [j for j in range(i - 1, -1, -1) if r[j] in used]
        if not darker:
            continue
        to = r[min(darker, key=lambda j: abs(j - want))]
        # team cloth keeps its code: alpha 252-254 is the team ramp's index
        px[k] = (to, 252 + r.index(to) if ca in C.TEAM_ALPHA and len(r) == 3 else (252 if ca in C.TEAM_ALPHA else 255))
        changed += 1
    return changed


def lone(px, mergeable=True):
    """Pixels with no same-colour neighbour (RGB, diagonals count), as check_sprites.py counts them. mergeable: leave
    out edge outline pixels, which must stay outline (an interior navy pixel, such as an eye, can merge)."""
    rgb = {k: v[0] for k, v in px.items()}
    out = []
    for k, h in rgb.items():
        if any(rgb.get((k[0] + dx, k[1] + dy)) == h for dx, dy in N8):
            continue
        edge = any((k[0] + dx, k[1] + dy) not in px for dx, dy in N4)
        if mergeable and h == OUTLINE and edge:
            continue
        out.append(k)
    return out


def merge_lone(px, keep):
    """Phase 1: each lone pixel joins the neighbour nearest in tone, once (a pixel never merges twice, so two lone
    neighbours can't swap colours forever). Phase 2: what is still lone joins its commonest neighbour, which always
    makes a cluster. Least distinct first in both, until `keep` remain."""
    done = set()
    merged = _merge(px, keep, done, nearest=True)
    return merged + _merge(px, keep, done, nearest=False)


def _merge(px, keep, done, nearest):
    merged = 0
    for _ in range(24):
        found = [k for k in lone(px) if not (nearest and k in done)]
        if len(lone(px, False)) <= keep or not found:
            break
        scored = []
        for k in found:
            v = px[k]
            team = v[1] in C.TEAM_ALPHA
            nb = Counter(px[q] for q in ((k[0] + dx, k[1] + dy) for dx, dy in N8)
                         if q in px and px[q][0] != OUTLINE and (px[q][1] in C.TEAM_ALPHA) == team)
            if not nb:
                continue
            # the neighbour nearest in tone (ties: the commoner), so light and shadow stay where they were; the
            # commonest neighbour would pull a speckled highlight into the dark around it
            Lv = C.oklab(A.hex_rgb(v[0]))
            if nearest:
                d, _, to = min((math.dist(Lv, C.oklab(A.hex_rgb(c[0]))), -n, c) for c, n in nb.items())
            else:
                to = nb.most_common(1)[0][0]
                d = math.dist(Lv, C.oklab(A.hex_rgb(to[0])))
            scored.append((d, k, to))
        if not scored:
            break
        scored.sort()
        # a pass merges at most half of what is left, so a new neighbourhood is re-read before the next merges
        for _, k, to in scored[:max(1, min(len(lone(px, False)) - keep, len(scored) // 2 + 1))]:
            px[k] = to
            done.add(k)
            merged += 1
    return merged


def widen_team(px, team_ramp, cols=1, min_run=4):
    """Widen a thin team stripe (4.4) by `cols` columns on its shadow side (the light comes from the upper left, 2.5,
    so the right). Only a vertical run of at least `min_run` team pixels counts as a stripe, and only light cloth
    beside it (lighter than the team mid) is recoloured, to the team colour of the same rank, so steel and skin are
    never touched."""
    L = lambda h: C.oklab(A.hex_rgb(h))[0]
    mid = L(team_ramp[1])
    added = 0
    for _ in range(cols):
        team = {k for k, v in px.items() if v[1] in C.TEAM_ALPHA}
        stripe = {k for k in team if all((k[0], k[1] + d) in team for d in range(-(min_run // 2), min_run - min_run // 2))}
        for (x, y) in sorted(stripe):
            q = (x + 1, y)
            if q in px and q not in team and px[q][0] != OUTLINE and L(px[q][0]) > mid:
                code = px[(x, y)][1]
                rank = max(0, code - 252 - 1)          # one step darker than its neighbour: the shadow side
                px[q] = (team_ramp[rank], 252 + rank)
                added += 1
    return added


def hand_pass(fr, allowed, keep, steps=2, widen=0, run=4):
    px = load(fr)
    before = {"lone": len(lone(px, False)), "inner_lines": sum(1 for k, v in px.items() if v[0] == OUTLINE and all((k[0] + dx, k[1] + dy) in px for dx, dy in N4))}
    team0 = sum(1 for v in px.values() if v[1] in C.TEAM_ALPHA)
    n_inner = inner_lines(px, ramp_index(allowed), steps) if steps != 0 else 0
    team_ramp = [h.upper() for h in A.load_json(A.PALETTES, "palette_factions.json")["teams"]["a"]["ramp"]]
    n_widen = widen_team(px, team_ramp, widen, run) if widen else 0
    n_merged = merge_lone(px, keep)
    out = save(px, fr.size)
    rep = {"lone_before": before["lone"], "lone_after": len(lone(px, False)), "inner_lines_before": before["inner_lines"],
           "inner_lines_recoloured": n_inner, "lone_merged": n_merged, "team_px_added": n_widen,
           "team_px_before": team0, "team_px_after": sum(1 for v in px.values() if v[1] in C.TEAM_ALPHA)}
    return out, rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("image")
    ap.add_argument("--id", required=True)
    ap.add_argument("--keep", type=int, default=6, help="lone pixels left as accents (2.4: at most 6 on a troop)")
    ap.add_argument("--frame-width", type=int, help="strip frame width (default: the image is one frame)")
    ap.add_argument("--inner-steps", dest="steps", type=lambda v: None if v == "darkest" else int(v), default=2,
                    help="inner lines: this many ramp steps below the material (0 leaves them; \"darkest\": the ramp's darkest)")
    ap.add_argument("--widen-team", dest="widen", type=int, default=0,
                    help="widen a thin team stripe by this many columns on its shadow side (4.4)")
    ap.add_argument("--stripe-run", dest="run", type=int, default=4, help="shortest vertical team run that counts as a stripe")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    spec = C.spec_for(a.id)
    if not spec:
        sys.exit(f"unknown id {a.id}")
    allowed = C.faction_allowed(spec.get("faction"), a.id)
    im = Image.open(a.image).convert("RGBA")
    fw = a.frame_width or im.width
    out, reps = Image.new("RGBA", im.size), []
    for k in range(im.width // fw):
        o, r = hand_pass(im.crop((k * fw, 0, (k + 1) * fw, im.height)), allowed, a.keep, a.steps, a.widen, a.run)
        out.paste(o, (k * fw, 0))
        reps.append(r)
    out.save(a.out or a.image)
    print(json.dumps({"id": a.id, "frames": reps}))


if __name__ == "__main__":
    main()
