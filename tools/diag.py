#!/usr/bin/env python3
"""Damage dealt and units spawned per unit type for one matchup (Godot core).

    python3 tools/diag.py marrowkin goldbanner --runs 40 --tick 50 [--mode standin] [--seed0 5000]

Full hero mode (the reference, GDD 15) is the default: each side fields its default heroes.

Hero damage breakdown for a class in the second hero slot (the mirror matches of
`experiments.py classes`): target kind and armor, source, overkill, damage to units
that die vs units that survive, kills, damage taken.

    python3 tools/diag.py --second runebinder --runs 400
    python3 tools/diag.py --second runebinder --spec '{"hp_mult": 1.2}' --seed0 91000
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fa", nargs="?")
    ap.add_argument("fb", nargs="?")
    ap.add_argument("--runs", type=int, default=40)
    ap.add_argument("--tick", type=int, default=50)
    ap.add_argument("--mode", default="full", choices=["standin", "full"])
    ap.add_argument("--second", help="class in the second hero slot of the treated side (full mode, mirrors)")
    ap.add_argument("--spec", default="{}", help="JSON merged into the treated hero spec (hp_mult, patches, ...)")
    ap.add_argument("--seed0", type=int, help="first seed (default 5000; 81000 with --second, the class test's tuning seeds)")
    a = ap.parse_args()
    if a.second:
        a.seed0 = 81000 if a.seed0 is None else a.seed0
        heroes(a)
        return
    a.seed0 = 5000 if a.seed0 is None else a.seed0
    jobs = []
    for r in range(a.runs):
        f = [a.fa, a.fb] if r % 2 == 0 else [a.fb, a.fa]
        job = {"seed": a.seed0 + r, "factions": f, "tick_ms": a.tick, "diag": True, "hero_mode": a.mode}
        if a.mode == "full":
            # Without specs the core falls back to stand-in heroes even in full mode.
            job["heroes"] = [batch.default_heroes(f[0]), batch.default_heroes(f[1])]
        jobs.append(job)
    res = batch.run(jobs, f"diag_{a.fa}_{a.fb}_{a.tick}")
    wins = {a.fa: 0, a.fb: 0}
    dmg, spawned, died = {}, {}, {}
    reasons = {}
    for r in res:
        fac = [r["fa"], r["fb"]]
        if r["winner"] >= 0:
            wins[fac[r["winner"]]] += 1
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
        for src, out in (("dmg_by", dmg), ("spawned", spawned), ("died", died)):
            for k, v in r[src].items():
                side, name = k.split(":", 1)
                key = (fac[int(side)], name)
                out[key] = out.get(key, 0) + v
    n = len(res)
    print(f"{a.fa} {wins[a.fa]}/{n}  {a.fb} {wins[a.fb]}/{n}  ends {reasons}  median t {sorted(r['t'] for r in res)[n // 2] / 1000:.0f} s")
    for fac in (a.fa, a.fb):
        tot = sum(v for (f, _), v in dmg.items() if f == fac)
        print(f"\n{fac}: total damage per match {tot / n:,.0f}")
        rows = sorted(((v, k[1]) for k, v in dmg.items() if k[0] == fac), reverse=True)
        for v, name in rows:
            sp = spawned.get((fac, name), 0) / n
            dd = died.get((fac, name), 0) / n
            print(f"  {name:18} dmg {v / n:9,.0f} ({v / tot:5.1%})  spawned {sp:5.1f}  died {dd:5.1f}")


def heroes(a):
    import experiments  # noqa: E402  (loads every data file)
    extra = json.loads(a.spec)

    def treat(job, side, fac):
        hs = [dict(h) for h in job["heroes"][side]]
        hs[1] = dict(experiments.hero(a.second, 10), **extra)
        job["heroes"][side] = hs

    jobs = experiments.mirror_jobs(a.second, a.runs, treat, a.seed0, {"diag": True, "tick_ms": a.tick})
    res = batch.run(jobs, f"diag_second_{a.second}_{a.tick}")
    agg = {}        # (group, hero) -> summed counters
    wins = {"win": 0, "loss": 0}
    for j, r in zip(jobs, res):
        t = j["_treated"]
        won = r["winner"] == t
        wins["win" if won else "loss"] += 1
        for side, rep in ((0, r["heroes_a"]), (1, r["heroes_b"])):
            grp = "treated" if side == t else "control"
            for h in rep:
                o = agg.setdefault((grp, h["key"]), {"n": 0})
                for k in ("deaths", "kills", "hero_kills", "retreats", "alive_s", "dealt"):
                    o["r:" + k] = o.get("r:" + k, 0) + h.get(k, 0)
        for hk, d in r["hero_dmg"].items():
            side, name = hk.split(":", 1)
            grp = "treated" if int(side) == t else "control"
            o = agg.setdefault((grp, name), {"n": 0})
            for k, v in d.items():
                o[k] = o.get(k, 0) + v
    n = len(res)
    for o in agg.values():
        o["n"] = n
    print(f"{a.second} as second hero ({extra or 'no changes'}): win {wins['win'] / n:.3f} over {n} matches, seeds {a.seed0}+")
    for (grp, name), o in sorted(agg.items(), key=lambda kv: (kv[0][0] != "treated", kv[0][1])):
        _print_hero(grp, name, o, n)


def _print_hero(grp, name, o, n):
    eff = sum(v for k, v in o.items() if k.startswith("to:"))
    if eff == 0 and not any(k.startswith("taken:") for k in o):
        return
    over = o.get("overkill", 0)
    print(f"\n{grp} {name}: damage per match {eff / n:,.0f} (+ overkill {over / n:,.0f} = {over / max(1, eff + over):.1%} of hits)")
    print(f"  to units that died {o.get('killed', 0) / max(1, eff):.1%}, to units that survived the match {o.get('survived', 0) / max(1, eff):.1%}")
    nk = sum(v for k, v in o.items() if k.startswith("kills:"))
    print(f"  damage per kill {eff / max(1, nk):,.0f}  weapon DPS of targets hit {o.get('threat', 0) / max(1, eff):.1f}"
          f" (damage-weighted), of units killed {o.get('kill_dps', 0) / max(1, nk):.1f}")
    print(f"  deaths {o.get('r:deaths', 0) / n:.2f}  retreats {o.get('r:retreats', 0) / n:.2f}  alive {o.get('r:alive_s', 0) / n:.0f} s"
          f"  kills {o.get('r:kills', 0) / n:.1f} (heroes {o.get('r:hero_kills', 0) / n:.2f})  damage per alive s {eff / max(1, o.get('r:alive_s', 0)):.1f}")
    for prefix, label in (("to:", "target"), ("src:", "source"), ("kills:", "kills"), ("taken:", "taken from")):
        rows = sorted(((v, k[len(prefix):]) for k, v in o.items() if k.startswith(prefix)), reverse=True)
        if not rows:
            continue
        tot = sum(v for v, _ in rows)
        if prefix == "kills:":
            cells = [f"{k} {v / n:.1f}" for v, k in rows]
        else:
            cells = [f"{k} {v / n:,.0f} ({v / max(1, tot):.0%})" for v, k in rows]
        print(f"  {label:10} " + ", ".join(cells))


if __name__ == "__main__":
    main()
