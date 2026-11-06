#!/usr/bin/env python3
"""Check sprite strips against the Art Bible (ART_BIBLE.md 22.1).

Give it asset folders or PNG strips. A folder's manifest.json supplies the canvas, anchor,
faction and category; without one, the spec in assets/manifests/art_specs.json is used
(the folder name is the entity id). A strip holds one animation, frames left to right.

It checks, per strip:
- the strip is a whole number of frames of the canvas size
- every opaque pixel is a master palette colour (alpha codes 252-254 are team-slot pixels)
- alpha is only 0, 255 or a team code (1-bit transparency)
- unique colours within the tier budget (palette_factions.json colour_budget)
- colours outside the faction palette (reported, not failed: they need a listed exception)
- orphan pixels per frame (no same-colour neighbour, diagonals included); more than 6 fails on troops
- the lowest pixel (the outline under the feet) on the floor row, anchor y - 1, in grounded animations; hovering units are skipped
- visible bounds drift of at most 1 px between consecutive frames of loops
- visible bounds (outline included) within 2 px of the spec body + 2: an error on the master, a note on idle
- team-slot pixels per frame against the folder's master.png: more than twice the master's plus 12 fails (a new
  team-ramp colour was drawn, such as a pale blue blade, and would turn red on the enemy); under a quarter is a note

A folder whose manifest was drawn at another pixel density than the spec's (px_per_wu) is not checked: it is
reported as to regenerate when the manifest says so ("regenerate"), and fails otherwise (ART_BIBLE.md 2.1).

Usage:
    python tools/art/check_sprites.py assets/units/sunmarch/squire
    python tools/art/check_sprites.py path/to/attack.png --id squire
    python tools/art/check_sprites.py path/to/raw.png --id squire --fix   # writes raw.quantized.png
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402

import artlib as A  # noqa: E402
import build_register as R  # noqa: E402

TEAM_ALPHA = {252, 253, 254}
LOOPS = {"idle", "walk", "idle_loop"}
UNGROUNDED = {"death", "rise", "signature", "legend_signature", "cast", "deploy"}
HOVER = {"ghost_archer", "lich", "banshee", "sun_seraph", "wyvern_rider", "sable_pale_queen"}
TIER_BUDGET = {"troop_t1": "troop", "troop_t2": "tier2", "elite": "elite", "siege": "siege", "hero": "hero", "legend": "legend",
               "builder": "troop", "structure": "structure"}


def oklab(rgb):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def faction_allowed(fid, eid):
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    _, _, master = A.master()
    out = {"#101E39"} | set(fac["teams"]["a"]["ramp"])
    if fid in fac["factions"]:
        f = fac["factions"][fid]
        out |= {p["hex"] for p in f["principal"]}
        ramps = f["ramps"].values()
    else:
        hc = fac["hero_classes"]
        ramps = hc["guild_materials"].values()
        out |= set(hc["classes"].get(eid, {}).get("signature", []))
    for r in ramps:
        out |= set(master[r] if isinstance(r, str) else r)
    return {h.upper() for h in out}


def spec_for(eid):
    specs = A.load_json(A.MANIFESTS, "art_specs.json")
    ents = R.expand_entities(specs)
    if eid in ents:
        return ents[eid]
    for s in R.expand_structures(specs, A.load_json(A.DATA, "balance.json")):
        if s["id"] == eid:
            s.setdefault("anchor", [s["canvas"][0] // 2, s["canvas"][1] - 3])
            return s
    return None


def bounds(fr):
    bb = fr.getchannel("A").point(lambda a: 255 if a else 0).getbbox()
    return bb


def check_strip(path, spec, allowed, budget, fix=False):
    errs, notes = [], []
    im = Image.open(path).convert("RGBA")
    cw, ch = spec["canvas"]
    anim = os.path.splitext(os.path.basename(path))[0]
    if im.height != ch or im.width % cw:
        return [f"{path}: size {im.width}x{im.height} is not a strip of {cw}x{ch} frames"], notes
    _, hexset, _ = A.master()
    px = im.load()
    colours, off, bad_alpha = set(), {}, 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255 and a not in TEAM_ALPHA:
                bad_alpha += 1
            h = "#%02X%02X%02X" % (r, g, b)
            colours.add(h)
            if h not in hexset:
                off[h] = off.get(h, 0) + 1
    if bad_alpha:
        errs.append(f"{anim}: {bad_alpha} semi-transparent pixels (alpha must be 0, 255 or 252-254)")
    if off:
        top = ", ".join(f"{h} x{n}" for h, n in sorted(off.items(), key=lambda kv: -kv[1])[:6])
        errs.append(f"{anim}: {len(off)} colours outside the master palette ({top})")
    if budget and len(colours) > budget:
        errs.append(f"{anim}: {len(colours)} unique colours, budget {budget}")
    extra = sorted(c for c in colours if c in hexset and c not in allowed)
    if extra:
        notes.append(f"{anim}: outside the faction palette (list as exceptions or fix): {', '.join(extra)}")
    n = im.width // cw
    ax, ay = spec["anchor"]
    prev = None
    master_team = None
    sibling = os.path.join(os.path.dirname(path), "master.png")
    if anim != "master" and os.path.exists(sibling):
        mi = Image.open(sibling).convert("RGBA")
        master_team = sum(1 for p in mi.getdata() if p[3] in TEAM_ALPHA)
    for k in range(n):
        fr = im.crop((k * cw, 0, (k + 1) * cw, ch))
        bb = bounds(fr)
        if not bb:
            errs.append(f"{anim} frame {k}: empty")
            continue
        p = fr.load()
        orphans = 0
        for y in range(ch):
            for x in range(cw):
                if p[x, y][3] == 0:
                    continue
                c = p[x, y][:3]
                if not any(0 <= x + dx < cw and 0 <= y + dy < ch and p[x + dx, y + dy][3] and p[x + dx, y + dy][:3] == c
                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))):
                    orphans += 1
        if spec.get("cat") in ("troop_t1", "troop_t2") and orphans > 6:
            errs.append(f"{anim} frame {k}: {orphans} orphan pixels (max 6)")
        grounded = anim not in UNGROUNDED and spec.get("id") not in HOVER and spec.get("cat") != "structure"
        if grounded and bb[3] != ay:
            errs.append(f"{anim} frame {k}: lowest pixel on row {bb[3] - 1}, floor row is {ay - 1}")
        if anim in LOOPS and prev and max(abs(a - b) for a, b in zip(bb, prev)) > 1:
            errs.append(f"{anim} frame {k}: bounds drift {prev} -> {bb} (max 1 px)")
        prev = bb
        if spec.get("body") and anim in ("master", "idle", "full"):
            bw, bh = bb[2] - bb[0], bb[3] - bb[1]
            off = bh - 2 - spec["body"][1]
            if abs(off) > 2:
                msg = f"{anim} frame {k}: visible height {bh} px with outline, spec body {spec['body'][1]} px + 2"
                # The master sets the unit's scale for every animation, so a wrong height there is an error (8.2), unless
                # the owner approved that exact offset (manifest "height_exception"): then it is a note, and any other
                # height is still an error.
                if anim == "master" and spec.get("height_exception") == off:
                    notes.append(msg + f" ({off:+d} px, approved exception)")
                else:
                    (errs if anim == "master" else notes).append(msg + (" (max 2 px off)" if anim == "master" else ""))
        if master_team is not None:
            team = sum(1 for p in fr.getdata() if p[3] in TEAM_ALPHA)
            # A generator that draws a new team-ramp colour (a pale blue blade, ice, cold steel) gets it coded as team
            # colour, so the enemy copy turns it red (4.4). Flag frames far above the master's team area.
            if team > 2 * master_team + 12:
                errs.append(f"{anim} frame {k}: {team} team-slot pixels, master has {master_team} "
                            f"(new team-ramp colour drawn? check the enemy copy)")
            elif master_team >= 8 and team < master_team / 4:
                notes.append(f"{anim} frame {k}: {team} team-slot pixels, master has {master_team} (team read may be lost)")
    if fix and off:
        pal = [(h, oklab(A.hex_rgb(h))) for h in sorted(allowed or hexset)]
        out = im.copy()
        q = out.load()
        for y in range(out.height):
            for x in range(out.width):
                r, g, b, a = q[x, y]
                if a == 0:
                    continue
                h = "#%02X%02X%02X" % (r, g, b)
                if h in hexset:
                    q[x, y] = (r, g, b, 255 if a not in TEAM_ALPHA else a)
                    continue
                L = oklab((r, g, b))
                best = min(pal, key=lambda pc: math.dist(L, pc[1]))[0]
                q[x, y] = A.hex_rgb(best) + (255 if a >= 128 else 0,)
        dst = os.path.splitext(path)[0] + ".quantized.png"
        out.save(dst)
        notes.append(f"{anim}: wrote {dst} (nearest faction colour, OKLab); review it by hand")
    return errs, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--id", help="entity id when the path is not an asset folder")
    ap.add_argument("--fix", action="store_true", help="write a quantized copy of strips with off-palette colours")
    a = ap.parse_args()
    budgets = A.load_json(A.PALETTES, "palette_factions.json")["colour_budget"]
    total = 0
    for p in a.paths:
        strips = [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.endswith(".png") and ".quantized" not in f] if os.path.isdir(p) else [p]
        eid = a.id or (os.path.basename(os.path.normpath(p)) if os.path.isdir(p) else None)
        spec = spec_for(eid) if eid else None
        man = os.path.join(p, "manifest.json") if os.path.isdir(p) else None
        if man and os.path.isfile(man):
            m = A.load_json(man)
            if R.to_regenerate(m):
                if m.get("regenerate"):
                    print(f"  REGEN {p}: made at {m.get('px_per_wu')} px per tile, the spec is {A.PX_PER_WU}; not checked "
                          f"(regenerate {m['regenerate']})")
                else:
                    print(f"  ERROR {p}: manifest at {m.get('px_per_wu', '?')} px per tile, the spec at {A.PX_PER_WU}, and no 'regenerate'")
                    total += 1
                continue
            spec = dict(spec or {}, canvas=m["canvas"], anchor=m["anchor"], faction=m.get("faction"), cat=m.get("category"), id=eid)
            exc = m.get("height_exception") or {}
            if exc.get("approved_by") and "off_px" in exc:
                spec["height_exception"] = exc["off_px"]
        if not spec:
            print(f"{p}: no manifest and no spec for id '{eid}' (use --id)")
            total += 1
            continue
        allowed = faction_allowed(spec.get("faction"), eid)
        budget = budgets.get(TIER_BUDGET.get(spec.get("cat"), ""), None)
        if spec.get("kind") == "keep":
            budget = budgets["keep"]
        for s in strips:
            errs, notes = check_strip(s, spec, allowed, budget, a.fix)
            for e in errs:
                print("  ERROR " + e)
            for n in notes:
                print("  NOTE  " + n)
            total += len(errs)
            if not errs:
                print(f"  OK    {s}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
