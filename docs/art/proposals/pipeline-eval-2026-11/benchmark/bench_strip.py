#!/usr/bin/env python3
"""Gate 3 benchmark: turn PixelLab animation frames into a checked strip (evaluation tool, not production).

For one unit and one animation:
- downloads the job's frames (index 0 is the input master, 1..N the generated frames) unless they are cached,
- snaps every generated frame to the colours of the unit's own master (ART_BIBLE 21.1: "frame by frame to the
  master frame's own colours"), so the strip keeps the master's palette and budget,
- 1-bit alpha, outline #101E39 on every edge pixel, team codes 252-254 on the team A ramp,
- optionally (--orphans) recolours lone pixels as import_pixellab.py --fix-orphans does,
- keeps each frame where PixelLab drew it horizontally (no re-centring, so steps and falls stay put) and, for
  grounded animations, moves it vertically so the lowest pixel sits on the floor row (anchor y - 1),
- writes <unit>/<anim>.png (frames left to right), <unit>/source/<route>_<anim>_raw.png and a 4x preview.

Usage (from the repository root):
    python docs/art/proposals/pipeline-eval-2026-11/benchmark/bench_strip.py squire idle <job_id> [--route a] [--reverse]
"""
import argparse
import os
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
from PIL import Image  # noqa: E402

import artlib as A  # noqa: E402
import check_sprites as C  # noqa: E402
import import_pixellab as I  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GROUNDED_SKIP = {"rise"}


def drop_islands(px, max_size):
    """Remove small detached pieces (generator debris such as a floating dot over the head). Returns pixels removed."""
    if not max_size:
        return 0
    seen, parts = set(), []
    for start in px:
        if start in seen:
            continue
        stack, part = [start], []
        seen.add(start)
        while stack:
            x, y = stack.pop()
            part.append((x, y))
            for dx, dy in I.N8:
                q = (x + dx, y + dy)
                if q in px and q not in seen:
                    seen.add(q)
                    stack.append(q)
        parts.append(part)
    parts.sort(key=len, reverse=True)
    removed = 0
    for part in parts[1:]:
        if len(part) <= max_size:
            for q in part:
                del px[q]
            removed += len(part)
    return removed


def fetch(job, n, cache):
    frames = []
    for i in range(n + 1):
        path = os.path.join(cache, f"{i}.png")
        if not os.path.exists(path):
            url = f"https://api.pixellab.ai/mcp/images/{job}/download?index={i}"
            req = urllib.request.Request(url, headers={"User-Agent": "bannerhold-art-bench"})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
        frames.append(Image.open(path).convert("RGBA"))
    return frames


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("unit")
    ap.add_argument("anim")
    ap.add_argument("job")
    ap.add_argument("--frames", type=int, help="generated frames to use (default: the spec's count)")
    ap.add_argument("--route", default="a")
    ap.add_argument("--reverse", action="store_true", help="play the generated frames backwards (rise from a sink)")
    ap.add_argument("--orphans", action="store_true")
    ap.add_argument("--keep-first", action="store_true", help="use index 0 (the input master) as frame 1")
    ap.add_argument("--islands", type=int, default=24,
                    help="remove 8-connected pieces of at most this many pixels that are not the largest piece (0 = off)")
    a = ap.parse_args()

    spec = C.spec_for(a.unit)
    prof = A.load_json(A.MANIFESTS, "art_specs.json")["profiles"][spec["profile"]]
    n = a.frames or prof["anims"][a.anim][0]
    cw, ch = spec["canvas"]
    ax, ay = spec.get("anchor", [cw // 2, ch - 3])
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    team_ramp = [h.upper() for h in fac["teams"]["a"]["ramp"]]

    udir = os.path.join(HERE, a.unit)
    master = Image.open(os.path.join(udir, "master.png")).convert("RGBA")
    allowed = {I.hexof(p) for p in master.getdata() if p[3] > 0}

    cache = os.path.join(udir, "source", f"{a.route}_{a.anim}_frames")
    os.makedirs(cache, exist_ok=True)
    got = fetch(a.job, n, cache)
    gen = got[0:n] if a.keep_first else got[1:n + 1]
    if a.reverse:
        gen = gen[::-1]

    raw = Image.new("RGBA", (cw * len(gen), ch))
    out = Image.new("RGBA", (cw * len(gen), ch))
    report = []
    for k, fr in enumerate(gen):
        raw.paste(fr.crop((0, 0, cw, ch)), (k * cw, 0))
        px = I.snap(fr.crop((0, 0, cw, ch)), allowed)
        if not px:
            report.append((k, "empty"))
            continue
        if a.anim not in GROUNDED_SKIP:
            dy = (ay - 1) - max(y for _, y in px)
            px = {(x, y + dy): c for (x, y), c in px.items()}
        px = {k2: c for k2, c in px.items() if 0 <= k2[0] < cw and 0 <= k2[1] < ch}
        dropped = drop_islands(px, a.islands)
        I.outline(px)
        if a.orphans:
            I.clean_orphans(px)
        out.paste(I.render(px, (cw, ch), team_ramp), (k * cw, 0))
        xs, ys = [x for x, _ in px], [y for _, y in px]
        report.append((k, f"bounds x{min(xs)}-{max(xs)} y{min(ys)}-{max(ys)} colours {len(set(px.values()))} "
                          f"orphans {len(I.orphans(px))} islands dropped {dropped} px"))

    suffix = "" if a.route == "a" else f"_{a.route}"
    out.save(os.path.join(udir, f"{a.anim}{suffix}.png"))
    raw.save(os.path.join(udir, "source", f"{a.route}_{a.anim}_raw.png"))
    prev = Image.new("RGBA", (out.width * 4, ch * 8 + 4), A.hex_rgb("#755C5D") + (255,))
    vis = out.copy()
    vis.putalpha(vis.split()[3].point(lambda v: 255 if v else 0))
    prev.alpha_composite(raw.resize((raw.width * 4, ch * 4), Image.NEAREST), (0, 0))
    prev.alpha_composite(vis.resize((vis.width * 4, ch * 4), Image.NEAREST), (0, ch * 4 + 4))
    prev.save(os.path.join(udir, "source", f"{a.route}_{a.anim}_preview4x.png"))
    for k, r in report:
        print(f"{a.unit} {a.anim} frame {k}: {r}")


if __name__ == "__main__":
    main()
