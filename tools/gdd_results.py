#!/usr/bin/env python3
"""Print GDD section 15 tables from the result files, so the GDD copies measured numbers.

    python3 tools/gdd_results.py > /tmp/sec15.md
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACS = ["sunmarch", "marrowkin", "goldbanner", "brimhorn"]
NAMES = {"sunmarch": "Sunmarch", "marrowkin": "Marrowkin", "goldbanner": "Goldbanner Company", "brimhorn": "Brimhorn Clans"}


def load(rel):
    p = os.path.join(ROOT, rel)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def pc(x):
    return f"{x * 100:.1f}%"


def mmss(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def main():
    py, g2 = load("sim/results.json"), load("results/godot_base_2hz.json")
    g10, g20 = load("results/godot_base_10hz.json"), load("results/godot_base_20hz.json")
    pre = load("results/godot_full_10hz_pre.json")
    base = load("results/experiments/baseline_50.json")["summary"]
    el = load("results/godot_full_elites_10hz.json")
    tl = load("results/timeline.json")
    out = []
    out += ["### 15.0 From the Python model to the Godot core", "",
            "| Measure | Python (2 Hz) | Godot (2 Hz) | Godot (10 Hz) | Godot (20 Hz) | Godot, full heroes (10 Hz, before tuning) |",
            "|---|---|---|---|---|---|"]
    for name, k in (("Keep destroyed", "keep"), ("Banner", "banner"), ("Verdict", "verdict")):
        out.append(f"| {name} | " + " | ".join(pc(x["end_reasons"].get(k, 0)) for x in (py, g2, g10, g20, pre)) + " |")
    for f in FACS:
        out.append(f"| {NAMES[f]} wins | " + " | ".join(pc(x["overall"][f]) for x in (py, g2, g10, g20, pre)) + " |")
    out.append("| Median length | " + " | ".join(mmss(x["duration_median_s"]) for x in (py, g2, g10, g20, pre)) + " |")
    out.append("| 90th percentile | " + " | ".join(mmss(x["duration_p90_s"]) for x in (py, g2, g10, g20, pre)) + " |")
    out += ["", "### 15.1 Match length and endings", "",
            "| Measure | Base (20 Hz) | With Elites (10 Hz) |", "|---|---|---|"]
    def col(x, f):
        return f(x) if x else "–"
    out.append(f"| Median length | {mmss(base['duration_median_s'])} | {col(el, lambda x: mmss(x['duration_median_s']))} |")
    out.append(f"| 10th / 90th percentile | {mmss(base['duration_p10_s'])} / {mmss(base['duration_p90_s'])} | "
               f"{col(el, lambda x: mmss(x['duration_p10_s']) + ' / ' + mmss(x['duration_p90_s']))} |")
    # v2.12: the Keep is the only win; "stopped" is the simulation's safety stop (balance.json match.sim_stop_s)
    for name, k in (("**Keep destroyed**", "keep"), ("Stopped (30:00, no Keep fell)", "stopped")):
        out.append(f"| {name} | {pc(base['end_reasons'].get(k, 0))} | {col(el, lambda x: pc(x['end_reasons'].get(k, 0)))} |")
    out.append(f"| Reached overtime (10:00) | {pc(base.get('overtime_share', 0))} | {col(el, lambda x: pc(x.get('overtime_share', 0)))} |")
    out.append(f"| Buildings lost per match (loser) | {base.get('buildings_lost_loser', '–')} | {col(el, lambda x: x.get('buildings_lost_loser', '–'))} |")
    out += ["", "### 15.2 Faction win rates", "", "| Faction | Base (20 Hz) | With Elites (10 Hz) |", "|---|---|---|"]
    for f in FACS:
        out.append(f"| {NAMES[f]} | {pc(base['overall'][f])} | {col(el, lambda x: pc(x['overall'][f]))} |")
    out += ["", "| Pairing (first faction wins) | Base (20 Hz) | With Elites (10 Hz) |", "|---|---|---|"]
    for p, v in base["pairs"].items():
        a, b = p.split(" vs ")
        out.append(f"| {NAMES[a].split()[0]} vs {NAMES[b].split()[0]} | {pc(v['winrate_first'])} | {col(el, lambda x: pc(x['pairs'][p]['winrate_first']))} |")
    out += ["", f"**Side bias:** mirror matches give side 0 {pc(base['mirror_side0_winrate'])} (400 matches).",
            "", "| AI style | Win rate |", "|---|---|"]
    for k, v in base["style_winrate"].items():
        out.append(f"| {k} | {pc(v)} |")
    if tl:
        out += ["", "### 15.3 Typical match rhythm (medians, first time either side does it, 10 Hz)", "", "| Event | Time |", "|---|---|"]
        for k, v in tl.items():
            share = "" if v["share"] > 0.995 else f" ({v['share'] * 100:.0f}% of matches)"
            out.append(f"| {v['label']} | {mmss(v['median_s'])}{share} |")
    print("\n".join(out))


if __name__ == "__main__":
    main()
