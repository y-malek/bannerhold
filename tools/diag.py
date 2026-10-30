#!/usr/bin/env python3
"""Damage dealt and units spawned per unit type for one matchup (Godot core).

    python3 tools/diag.py marrowkin goldbanner --runs 40 --tick 50 [--mode standin] [--seed0 5000]

Full hero mode (the reference, GDD 15) is the default: each side fields its default heroes.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fa")
    ap.add_argument("fb")
    ap.add_argument("--runs", type=int, default=40)
    ap.add_argument("--tick", type=int, default=50)
    ap.add_argument("--mode", default="full", choices=["standin", "full"])
    ap.add_argument("--seed0", type=int, default=5000)
    a = ap.parse_args()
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


if __name__ == "__main__":
    main()
