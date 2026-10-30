#!/usr/bin/env python3
"""Median time of key match events on the Godot core (first time either side does it).

    python3 tools/timeline.py --runs 60 --tick 100 [--json results/timeline.json]
"""
import argparse
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch  # noqa: E402

EVENTS = [("upgrade", "First Tier 2 upgrade"), ("shrine", "First Shrine"), ("wrathfall", "First Wrathfall"),
          ("grid_full", "Build grid full"), ("workshop", "First Siege Workshop"), ("armory", "First Armory level"),
          ("tower", "First tower"), ("enemy_gate_down", "First Gate destroyed"), ("breach", "First Breach")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=60)
    ap.add_argument("--tick", type=int, default=100)
    ap.add_argument("--mode", default="full")
    ap.add_argument("--json")
    a = ap.parse_args()
    res = batch.run(batch.table_jobs(a.runs, tick_ms=a.tick, seed0=95000, mode=a.mode), "timeline")
    out = {}
    for key, label in EVENTS:
        ts = []
        for r in res:
            have = [r[s][key] for s in ("events_a", "events_b") if key in r[s]]
            if have:
                ts.append(min(have) / 1000)
        if ts:
            med = statistics.median(ts)
            out[key] = {"label": label, "median_s": med, "share": len(ts) / len(res)}
            print(f"{label:24} {int(med // 60)}:{int(med % 60):02d}  ({len(ts) / len(res):.0%} of matches)")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)


if __name__ == "__main__":
    main()
