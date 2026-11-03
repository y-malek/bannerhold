#!/usr/bin/env python3
"""Where each AI style's gold goes and when its army pulls ahead (GDD 15.4 #5).

Mirror matches with fixed AI styles (as `experiments.py economy`), with the match trace on:
every build, and a 10 s snapshot of each side's gold and troops (core/match.gd _snap).

    python tools/econ_diag.py --pair rush,balanced --n 100 [--seed0 92000] [--patches JSON]
    python tools/econ_diag.py --pair "[1000,900,100000,800,180000,900,100000,600]",balanced
A style is a name from core/architect_ai.gd STYLES or a JSON style array (tests only).
"""
import argparse
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch  # noqa: E402

BAL = batch.load("balance")
SNAP = ["t", "side", "gold", "earned", "supply", "hp", "dps", "front", "barracks", "upgraded", "workshops",
        "mints", "sanctum", "towers", "armory", "gate", "keep"]
EVENTS = ["upgrade", "sanctum", "mint", "workshop", "grid_full", "elite", "armory", "tower", "enemy_gate_down", "breach"]
TIMES = [60, 90, 120, 150, 180, 240, 300, 360]
GROUPS = {"barracks": "barracks", "upgrade": "upgrade", "workshop": "siege", "sanctum": "sanctum", "mint": "mint",
          "armory": "armory", "tower": "tower", "elite": "elite", "buyout": "buyout", "shrine": "", "boon": "",
          "wrathfall": "", "repair": "", "move": ""}


def parse_style(s):
    return json.loads(s) if s.startswith("[") else s


def costs(fk, builds, side, until_s):
    """Gold spent by category up to until_s, from the build log (buyouts are not priced: their cost varies)."""
    f = BAL["factions"][fk]
    lines, out = {}, {}   # socket -> line (v2.12: barracks are [line, socket], upgrades name the socket)
    for t, sd, typ, arg in builds:
        if sd != side or t > until_s * 1000:
            continue
        g = GROUPS.get(typ, typ)
        if not g:
            continue
        if typ == "barracks":
            line = int(arg[0]) if isinstance(arg, list) else int(arg)
            if isinstance(arg, list):
                lines[int(arg[1])] = line
            c = f["lines"][line]["cost"]
        elif typ == "upgrade":
            ln = f["lines"][lines[int(arg)]]
            c = (ln.get("up") or ln.get("oath"))["cost"]
        elif typ == "workshop":
            c = f["workshop"]["cost"]
        elif typ == "sanctum":
            c = f["sanctum"]["cost"]
        elif typ == "tower":
            c = f["tower"]["cost"]
        elif typ == "mint":
            c = BAL["economy"]["mint"]["cost"]
        elif typ == "armory":
            c = None   # level is not in the log; counted below
        else:
            c = 0
        out[g] = out.get(g, 0) + (c or 0)
        if typ == "armory":
            out["armory_n"] = out.get("armory_n", 0) + 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", default="rush,balanced", help="two styles: names or JSON arrays")
    ap.add_argument("--n", type=int, default=100, help="matches per faction")
    ap.add_argument("--seed0", type=int, default=92000)
    ap.add_argument("--tick", type=int, default=100)
    ap.add_argument("--patches", default="[]", help="balance_patches (JSON)")
    ap.add_argument("--json", help="write the summary here")
    a = ap.parse_args()
    # a JSON array holds commas: the first style ends at its "]" or at the first comma
    k = a.pair.index("]") + 1 if a.pair.startswith("[") else a.pair.index(",")
    raw = [a.pair[:k], a.pair[k + 1:]]
    styles = [parse_style(x) for x in raw]
    names = [f"A({raw[0][:24]})", f"B({raw[1][:24]})"]
    patches = json.loads(a.patches)
    jobs, seed = [], a.seed0
    for f in batch.FACTIONS:
        for r in range(a.n):
            seed += 1
            first = r % 2   # side of style A
            jobs.append({"seed": seed, "factions": [f, f], "tick_ms": a.tick, "hero_mode": "full",
                         "heroes": [batch.default_heroes(f), batch.default_heroes(f)],
                         "ai_styles": [styles[0], styles[1]] if first == 0 else [styles[1], styles[0]],
                         "balance_patches": patches, "trace": True, "_a": first})
    res = batch.run(jobs, "econ_diag")
    wins = [0.5 if r["winner"] == -1 else float(r["winner"] == j["_a"]) for j, r in zip(jobs, res)]
    out = {"pair": raw, "n": len(res), "win_a": round(statistics.mean(wins), 3),
           "se": round((statistics.mean(wins) * (1 - statistics.mean(wins)) / len(wins)) ** 0.5, 3),
           "median_s": statistics.median(r["t"] / 1000 for r in res), "events": {}, "snaps": {}, "spend": {},
           "lead": {}}
    print(f"{names[0]} vs {names[1]}: A wins {out['win_a']:.3f} ±{out['se']:.3f}  median {out['median_s']:.0f}s  n {len(res)}")
    # first time each side does each event (median over matches where it happens; share in brackets)
    print("\nEvent (median s, share)      " + "  ".join(f"{n:>18}" for n in names))
    for ev in EVENTS:
        cells = []
        out["events"][ev] = {}
        for k in (0, 1):
            ts = [r["events_a" if (j["_a"] if k == 0 else 1 - j["_a"]) == 0 else "events_b"].get(ev)
                  for j, r in zip(jobs, res)]
            have = [x / 1000 for x in ts if x is not None]
            med = statistics.median(have) if have else None
            out["events"][ev][names[k]] = {"median_s": med, "share": round(len(have) / len(ts), 3)}
            cells.append(f"{med:7.0f}s ({len(have) / len(ts):4.0%})" if have else f"{'-':>18}")
        print(f"  {ev:26} " + "  ".join(f"{c:>18}" for c in cells))
    # snapshots: median per style at each time (only matches still running)
    print("\nSnapshot medians (A / B)  " + "  ".join(f"{t:>11}s" for t in TIMES))
    by = {}
    for j, r in zip(jobs, res):
        for row in r["snaps"]:
            k = 0 if row[1] == j["_a"] else 1
            by.setdefault((row[0], k), []).append(dict(zip(SNAP, row)))
    for field in ["gold", "earned", "supply", "hp", "dps", "front", "barracks", "upgraded", "workshops", "mints",
                  "sanctum", "towers", "armory", "gate", "keep"]:
        cells = []
        out["snaps"][field] = {}
        for t in TIMES:
            v = [statistics.median(x[field] for x in by.get((t, k), [])) if by.get((t, k)) else 0 for k in (0, 1)]
            out["snaps"][field][t] = v
            cells.append(f"{v[0]:>5g}/{v[1]:<5g}")
        print(f"  {field:24}" + "  ".join(f"{c:>12}" for c in cells))
    # gold spent by category (mean over matches, up to each time)
    print("\nMean gold spent by category, A / B")
    cats = ["barracks", "upgrade", "siege", "sanctum", "mint", "tower", "elite", "armory_n"]
    for t in (120, 180, 240, 300):
        sp = [{c: [] for c in cats} for _ in (0, 1)]
        for j, r in zip(jobs, res):
            if r["t"] < t * 1000:
                continue
            for k in (0, 1):
                side = j["_a"] if k == 0 else 1 - j["_a"]
                cs = costs(r["fa"], r["builds"], side, t)
                for c in cats:
                    sp[k][c].append(cs.get(c, 0))
        out["spend"][t] = {names[k]: {c: round(statistics.mean(sp[k][c]), 1) if sp[k][c] else 0 for c in cats}
                           for k in (0, 1)}
        print(f"  by {t:3}s  " + "  ".join(f"{c} {out['spend'][t][names[0]][c]:.0f}/{out['spend'][t][names[1]][c]:.0f}"
                                         for c in cats))
    # who leads in troop HP x DPS at each time, and how often the leader wins
    print("\nTroop power lead (HP x DPS): share of matches A leads, and the leader's win rate")
    for t in TIMES:
        lead, lw, n = 0, 0, 0
        for j, r, w in zip(jobs, res, wins):
            rows = {row[1]: dict(zip(SNAP, row)) for row in r["snaps"] if row[0] == t}
            if len(rows) < 2:
                continue
            pa = rows[j["_a"]]["hp"] * rows[j["_a"]]["dps"]
            pb = rows[1 - j["_a"]]["hp"] * rows[1 - j["_a"]]["dps"]
            if pa == pb:
                continue
            n += 1
            lead += pa > pb
            lw += w if pa > pb else 1 - w
        if n:
            out["lead"][t] = {"a_leads": round(lead / n, 3), "leader_wins": round(lw / n, 3), "n": n}
            print(f"  {t:3}s  A leads {lead / n:5.1%}  leader wins {lw / n:5.1%}  (n {n})")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
