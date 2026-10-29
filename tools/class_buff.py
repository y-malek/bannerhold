"""Class stat buffs from the class sweep (tools/experiments.py class_sweep).

For each class, find the power multiplier p* where the second-slot win rate is 50%
(linear in log p between the measured points), then scale the level 10 VIT and MGT
targets by sqrt(p*). Level 1 stats and growth follow the builder ratios:
l1 = round(target * 0.815, 1), growth = round(l1 * 0.0252, 2).

    python3 tools/class_buff.py            # show the proposal
    python3 tools/class_buff.py --apply    # write data/heroes.json
    python3 tools/class_buff.py --apply --only galeblade,stormwright
    python3 tools/class_buff.py --apply --only gravecutter --set gravecutter=1.75
"""
import argparse
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "experiments", "class_sweep.json")
HEROES = os.path.join(ROOT, "data", "heroes.json")
L1_RATIO = 0.815
GROWTH_RATIO = 0.0252
P_MAX = 2.0


def p_star(points):
    """points: [(p, win)] sorted by p. Linear in log p; extrapolate from the last two points."""
    for (p0, w0), (p1, w1) in zip(points, points[1:]):
        if (w0 - 0.5) * (w1 - 0.5) <= 0 and w1 != w0:
            t = (0.5 - w0) / (w1 - w0)
            return math.exp(math.log(p0) + t * (math.log(p1) - math.log(p0)))
    (p0, w0), (p1, w1) = points[-2], points[-1]
    if w1 <= w0:
        return None
    t = (0.5 - w0) / (w1 - w0)
    return min(P_MAX, math.exp(math.log(p0) + t * (math.log(p1) - math.log(p0))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated classes")
    ap.add_argument("--set", default="", help="class=p pairs that override the fit (from kit_sweep), e.g. gravecutter=1.75")
    a = ap.parse_args()
    res = json.load(open(RES, encoding="utf-8"))
    heroes = json.load(open(HEROES, encoding="utf-8"))
    by_class = {}
    for k, v in res.items():
        c, p = k.split(":p")
        by_class.setdefault(c, []).append((float(p), v["win"]))
    for c in sorted(by_class):
        if a.only and c not in a.only.split(","):
            continue
        pts = sorted(by_class[c])
        fixed = dict(x.split("=") for x in a.set.split(",") if x)
        ps = float(fixed[c]) if c in fixed else p_star(pts)
        line = "  ".join(f"p{p:g} {w:.3f}" for p, w in pts)
        if ps is None:
            print(f"{c:13} {line}  -> no fit")
            continue
        k = math.sqrt(ps)
        cls = heroes["classes"][c]
        new = {}
        for st in ("vit", "mgt"):
            t = round(cls["level10_target"][st] * k)
            l1 = round(t * L1_RATIO, 1)
            new[st] = (t, l1, round(l1 * GROWTH_RATIO, 2))
        print(f"{c:13} {line}  -> p* {ps:.3f} (x{k:.3f} VIT, MGT)  "
              + "  ".join(f"{st} L10 {cls['level10_target'][st]} -> {t} (L1 {l1}, +{g}/level)" for st, (t, l1, g) in new.items()))
        if a.apply:
            for st, (t, l1, g) in new.items():
                cls["level10_target"][st] = t
                cls["stats_l1"][st] = l1
                cls["growth_per_level"][st] = g
    if a.apply:
        with open(HEROES, "w", encoding="utf-8") as f:
            json.dump(heroes, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print("written", HEROES)


if __name__ == "__main__":
    main()
