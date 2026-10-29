#!/usr/bin/env python3
"""Tune per-faction troop power on the Godot core until win rates converge near 50%.

Each round runs the matchup table, then scales every troop and siege unit of a
faction (HP, damage and healing together) by (0.5 / winrate) ** ALPHA, clamped
to ±max-step. Mirror matches are skipped. Heroes, towers and economy stay fixed. Writes the stats back
to data/balance.json and multiplies the factors into "tuning".

    python3 tools/autotune.py --rounds 8 --runs 60 --tick 100 --alpha 0.1 --max-step 0.03
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch  # noqa: E402

PATH = os.path.join(batch.ROOT, "data", "balance.json")


def scale_faction(D, fk, k):
    for u in D["factions"][fk]["units"].values():
        u["hp"] = int(round(u["hp"] * k))
        u["dmg"] = round(u["dmg"] * k, 1)
        if u.get("heal"):
            u["heal"] = round(u["heal"] * k, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--runs", type=int, default=60)
    ap.add_argument("--tick", type=int, default=100)
    ap.add_argument("--alpha", type=float, default=0.35)
    ap.add_argument("--seed0", type=int, default=20000)
    ap.add_argument("--mode", default="full", choices=["standin", "full"])
    ap.add_argument("--max-step", type=float, default=0.03, help="largest change per round (0.03 = ±3%%)")
    a = ap.parse_args()
    for rnd in range(a.rounds):
        res = batch.run(batch.table_jobs(a.runs, tick_ms=a.tick, seed0=a.seed0 + rnd * 10000, mode=a.mode, mirrors=False), f"autotune_{rnd}")
        out = batch.summarize(res)
        widest = max(out["pairs"].items(), key=lambda kv: abs(kv[1]["winrate_first"] - 0.5))
        print(f"round {rnd}: overall {out['overall']} median {out['duration_median_s']:.0f}s "
              f"p90 {out['duration_p90_s']:.0f}s ends {out['end_reasons']} widest {widest[0]} {widest[1]['winrate_first']}",
              flush=True)
        with open(PATH, encoding="utf-8") as fh:
            D = json.load(fh)
        tun = D.setdefault("tuning", {})
        for fk, wr in out["overall"].items():
            wr = min(max(wr, 0.05), 0.95)
            k = min(max((0.5 / wr) ** a.alpha, 1 - a.max_step), 1 + a.max_step)
            tun[fk] = round(tun.get(fk, 1.0) * k, 4)
            scale_faction(D, fk, k)
        with open(PATH, "w", encoding="utf-8") as fh:
            json.dump(D, fh, indent=2)
            fh.write("\n")
    print("tuning factors:", D["tuning"])


if __name__ == "__main__":
    main()
