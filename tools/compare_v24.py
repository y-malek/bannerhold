#!/usr/bin/env python3
"""Print before/after tables (results/v2.4/ vs results/experiments/) for GDD section 15.6.

    python3 tools/compare_v24.py
"""
import collections
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, "results", "v2.4")
NEW = os.path.join(ROOT, "results", "experiments")
BUDGET_RULE = "too strong: low end of the 95% range above 2 × budget; too weak: high end below ½ budget; harmful: high end below 0"


def load(d, name):
    p = os.path.join(d, name + ".json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def verdict(v):
    b = v.get("budget")
    lo, hi = v["power_lo"], v["power_hi"]
    if hi < 0:
        return "harmful"
    if b is None:
        return ""
    if lo > 2 * b:
        return "too strong"
    if hi < 0.5 * b:
        return "too weak"
    return "in budget"


def pw(v):
    return f"{v['power_pct']:+.0f}%" if v else "–"


def pts(v):
    return f"{(v['win'] - 0.5) * 100:+.0f}" if v else "–"


def main():
    old, new = load(OLD, "arena_items"), load(NEW, "arena_items")
    print("| Arena verdict | v2.4 skills | v2.5 skills | v2.4 relics | v2.5 relics |\n|---|---|---|---|---|")
    cnt = {}
    for tag, d in (("old", old), ("new", new)):
        for kind in ("skill", "relic"):
            cnt[tag, kind] = collections.Counter(verdict(v) for k, v in d.items() if k.startswith(kind + ":"))
    for vd in ("in budget", "too strong", "too weak", "harmful"):
        print(f"| {vd} | {cnt['old', 'skill'][vd]} | {cnt['new', 'skill'][vd]} | {cnt['old', 'relic'][vd]} | {cnt['new', 'relic'][vd]} |")
    print(f"\n({BUDGET_RULE})\n")
    print("| Item | Class | Budget | v2.4 | v2.5 | v2.5 verdict |\n|---|---|---|---|---|---|")
    for k in sorted(new, key=lambda k: (new[k]["class"], k)):
        if not (k.startswith("skill:") or k.startswith("relic:")):
            continue
        o, n = old.get(k), new[k]
        moved = o is None or abs(o["power_pct"] - n["power_pct"]) >= 3 or verdict(o) != verdict(n)
        if moved or verdict(n) not in ("in budget",):
            nm = k.split(":", 1)[1].split("@")[0]
            print(f"| {nm} | {n['class']} | {n.get('budget')}% | {pw(o)} ({verdict(o) if o else ''}) | {pw(n)} | {verdict(n)} |")
    print("\n| Ascended | Class | v2.4 | v2.5 |\n|---|---|---|---|")
    for k in sorted((k for k in new if k.startswith("ascended:")), key=lambda k: (new[k]["class"], k)):
        print(f"| {k.split(':')[1]} | {new[k]['class']} | {pw(old.get(k))} | {pw(new[k])} |")
    print("\n| Temperament | v2.4 | v2.5 |\n|---|---|---|")
    for k in sorted(k for k in new if k.startswith("temperament:")):
        print(f"| {k.split(':')[1]} | {pw(old.get(k))} | {pw(new[k])} |")
    for name in ("classes", "edicts", "match_items", "match_items2", "legends", "retreat"):
        o, n = load(OLD, name), load(NEW, name)
        if not n:
            continue
        print(f"\n| {name} | v2.4 points | v2.5 points |\n|---|---|---|")
        for k in n:
            print(f"| {k} | {pts(o.get(k))} | {pts(n[k])} |")
    oc, nc = load(OLD, "contracts"), load(NEW, "contracts")
    print("\n| Contract | v2.4 met (all / of wins) | v2.5 met (all / of wins) |\n|---|---|---|")
    for k, v in nc.items():
        f = lambda x: "–" if x is None else f"{x * 100:.0f}%"
        o = oc.get(k, {})
        print(f"| {k} | {f(o.get('rate_all'))} / {f(o.get('rate_given_win'))} | {f(v.get('rate_all'))} / {f(v.get('rate_given_win'))} |")


if __name__ == "__main__":
    main()
