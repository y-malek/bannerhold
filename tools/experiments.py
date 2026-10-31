#!/usr/bin/env python3
"""Tests for the systems the lane simulation never covered, on the Godot core.

Arena tier (short skirmish, low noise): skills, relics, temperaments.
    The treated side's hero gets one item; the other side's hero (same class) does not.
    The mean HP margin is converted to "equivalent hero power" with a calibration
    curve built from plain stat boosts (power = HP x damage).
Match tier (full matches, win rate): classes, levels, retreat rule, Edicts,
    Conclave rules, Crowd Boons, Legends, match-only items, contracts, Renown pace.

    python3 tools/experiments.py pilot
    python3 tools/experiments.py calib --n 160
    python3 tools/experiments.py arena --n 160
    python3 tools/experiments.py classes --n 400
    ... (see main())
Results go to results/experiments/<name>.json.
"""
import argparse
import json
import math
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import batch  # noqa: E402

RES = os.path.join(batch.ROOT, "results", "experiments")
TICK = 100
FACS = batch.FACTIONS
H = batch.load("heroes")
SK = {s["id"]: s for s in batch.load("skills")["skills"]}
TEMPS = batch.load("temperaments")["temperaments"]
RELICS = batch.load("relics")["relics"]
EDICTS = batch.load("edicts")["edicts"]
RULES = batch.load("conclave_rules")["rules"]
CONTRACTS = batch.load("contracts")["contracts"]
CAREER = batch.load("career")

# One small skirmish per side: hero + Heavy, Medium, Unarmored and Light troops and a siege unit,
# twice (at 0 s and 25 s). Small enough that the hero decides a large part of the result.
# The troops are frozen copies (tools/arena_units.json), so faction tuning does not move the benchmark.
with open(os.path.join(batch.ROOT, "tools", "arena_units.json"), encoding="utf-8") as _fh:
    ARENA_UNITS = json.load(_fh)["units"]
ARENA = {
    "units": [[ARENA_UNITS[u], u, n, x] for u, n, x in
              (("squire", 2, 27.0), ("sellsword", 2, 27.0), ("boneling", 2, 27.5), ("bowman", 2, 24.0), ("trebuchet", 1, 21.0))],
    "hero_x": 25.0, "waves": 2, "wave_ms": 25000, "time_ms": 80000,
}
ARENA_FACTION = "brimhorn"     # its passive affects troops only, the same on both sides
POWER_POINTS = [0.9, 1.1, 1.2, 1.4]
# Items that act on structures, economy, the Banner or hero returns: arena cannot show them.
MATCH_ONLY = {"siege_breaker", "soul_toll", "banner_sash", "kings_purse", "lucky_coin", "unseen"}


def save(name, obj):
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, name + ".json"), "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2)


def load_res(name):
    with open(os.path.join(RES, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def hero(cls, level=10, **kw):
    h = {"class": cls, "level": level, "temperament": "steady"}
    h.update(kw)
    return h


def se(p, n):
    return math.sqrt(max(p * (1 - p), 1e-9) / n)


# ------------------------------------------------------------------ arena tier
def arena_job(seed, treated_side, a_spec, b_spec):
    specs = [a_spec, b_spec] if treated_side == 0 else [b_spec, a_spec]
    return {"seed": seed, "factions": [ARENA_FACTION, ARENA_FACTION], "tick_ms": TICK, "hero_mode": "full",
            "ai": [False, False], "heroes": [[specs[0]], [specs[1]]], "arena": ARENA, "_treated": treated_side}


def run_arena(items, n, tag, seed0=70000):
    """items: {name: (treated_spec, control_spec)}. Every item runs on the same seeds and sides.
    The effect is paired: margin(item) - margin(control) per seed, where the control is the
    same fight with two identical heroes (control_spec on both sides).
    Returns {name: {effect, se, win}}."""
    controls = {}
    for name, (a, b) in items.items():
        ck = json.dumps(b, sort_keys=True)
        controls.setdefault(ck, b)
    jobs = []
    for name, (a, b) in items.items():
        for i in range(n):
            j = arena_job(seed0 + i, i % 2, a, b)
            j["_item"] = name
            jobs.append(j)
    for ck, b in controls.items():
        for i in range(n):
            j = arena_job(seed0 + i, i % 2, b, b)
            j["_item"] = "ctrl:" + ck
            jobs.append(j)
    res = batch.run(jobs, tag)
    margins = {}
    wins = {}
    for j, r in zip(jobs, res):
        sign = 1 if j["_treated"] == 0 else -1
        margins.setdefault(j["_item"], []).append(sign * r["margin"] / 1000)
        w = 0.5 if r["winner"] == -1 else float(r["winner"] == j["_treated"])
        wins.setdefault(j["_item"], []).append(w)
    out = {}
    for name, (a, b) in items.items():
        ctrl = margins["ctrl:" + json.dumps(b, sort_keys=True)]
        dif = [x - y for x, y in zip(margins[name], ctrl)]
        out[name] = {"effect": statistics.mean(dif), "se": statistics.stdev(dif) / math.sqrt(len(dif)),
                     "win": statistics.mean(wins[name])}
    return out


def calib_items(cls, level):
    items = {}
    for p in POWER_POINTS:
        k = math.sqrt(p)
        items[f"{cls}@{level}:p{p}"] = (hero(cls, level, hp_mult=k, dmg_mult=k), hero(cls, level))
    return items


def power_equiv(margin, curve):
    """Interpolate a paired effect to a power multiplier on a calibration curve [(p, effect)]."""
    pts = sorted(curve + [(1.0, 0.0)], key=lambda x: x[0])
    for (p0, m0), (p1, m1) in zip(pts, pts[1:]):
        if m0 <= margin <= m1 and m1 > m0:
            return p0 + (p1 - p0) * (margin - m0) / (m1 - m0)
    # extrapolate from the nearest segment
    (p0, m0), (p1, m1) = (pts[0], pts[1]) if margin < pts[0][1] else (pts[-2], pts[-1])
    return p0 + (p1 - p0) * (margin - m0) / (m1 - m0) if m1 != m0 else 1.0


def cmd_pilot(a):
    items = calib_items("ironwall", 10)
    r = run_arena({k: items[k] for k in list(items)[-3:]}, a.n, "pilot")
    print(json.dumps(r, indent=2))


def _curve(cal, cls, level):
    pts = []
    for k, v in cal.items():
        c, rest = k.split("@")
        lv, p = rest.split(":p")
        if c == cls and int(lv) == level:
            pts.append((float(p), v["effect"]))
    return pts


def cmd_arena(a):
    """Calibration and items in one run, on the same seeds."""
    items = {}
    for cls in H["classes"]:
        for lvl in (10, 20):
            items.update(calib_items(cls, lvl))
    budget = {"common": 5, "rare": 10, "mythic": 18}
    meta = {}
    for cls, c in H["classes"].items():
        for sid in c["pool"]:
            items[f"skill:{sid}"] = (hero(cls, 10, skills=[sid]), hero(cls, 10))
            meta[f"skill:{sid}"] = {"class": cls, "level": 10, "budget": budget[SK[sid]["rarity"]], "rarity": SK[sid]["rarity"]}
        for sid in c["ascended"]:
            items[f"ascended:{sid}"] = (hero(cls, 20, ascended=sid), hero(cls, 20))
            meta[f"ascended:{sid}"] = {"class": cls, "level": 20, "budget": None, "rarity": "ascended"}
    for rid, rel in RELICS.items():
        for cls in ("ironwall", "nightfang", "lightmender"):
            items[f"relic:{rid}@{cls}"] = (hero(cls, 10, relics=[rid]), hero(cls, 10))
            meta[f"relic:{rid}@{cls}"] = {"class": cls, "level": 10, "budget": budget[rel["rarity"]], "rarity": rel["rarity"]}
    for tid in TEMPS:
        for cls in ("ironwall", "nightfang", "lightmender"):
            items[f"temperament:{tid}@{cls}"] = (hero(cls, 10, temperament=tid), hero(cls, 10))
            meta[f"temperament:{tid}@{cls}"] = {"class": cls, "level": 10, "budget": None, "rarity": "temperament"}
    if a.only:
        items = {k: v for k, v in items.items() if ":p" in k or any(x in k for x in a.only.split(","))}
    r = run_arena(items, a.n, "arena_items")
    cal = {k: v for k, v in r.items() if ":p" in k}
    save("calibration", cal)
    for k, v in sorted(cal.items()):
        print(f"{k:28} effect {v['effect']:+.3f} ±{v['se']:.3f}")
    out = {}
    for k, v in r.items():
        if k not in meta:
            continue
        mt = meta[k]
        p = power_equiv(v["effect"], _curve(cal, mt["class"], mt["level"]))
        lo = power_equiv(v["effect"] - 2 * v["se"], _curve(cal, mt["class"], mt["level"]))
        hi = power_equiv(v["effect"] + 2 * v["se"], _curve(cal, mt["class"], mt["level"]))
        out[k] = v | mt | {"power_pct": round((p - 1) * 100, 1), "power_lo": round((lo - 1) * 100, 1),
                           "power_hi": round((hi - 1) * 100, 1)}
    if a.only:
        old = load_res("arena_items")
        old.update(out)
        out = old
    save("arena_items", out)
    for k, v in sorted(out.items()):
        print(f"{k:40} power {v['power_pct']:+6.1f}% [{v['power_lo']:+.1f}, {v['power_hi']:+.1f}] budget {v['budget']}  win {v['win']:.2f}")


# ------------------------------------------------------------------ match tier
def mirror_jobs(name, n, treat, seed0, extra=None):
    """Mirror matches; the treated side alternates. treat(job, side, faction) edits the job for that side."""
    jobs = []
    for i in range(n):
        fac = FACS[i % 4]
        side = (i // 4) % 2
        job = {"seed": seed0 + i, "factions": [fac, fac], "tick_ms": TICK, "hero_mode": "full",
               "heroes": [batch.default_heroes(fac), batch.default_heroes(fac)], "_item": name, "_treated": side}
        if extra:
            job.update(extra)
        treat(job, side, fac)
        jobs.append(job)
    return jobs


def summarize_mirror(jobs, res):
    out = {}
    for j, r in zip(jobs, res):
        o = out.setdefault(j["_item"], {"n": 0, "w": 0.0, "t": [], "ends": {}})
        o["n"] += 1
        o["t"].append(r["t"] / 1000)
        o["ends"][r["reason"]] = o["ends"].get(r["reason"], 0) + 1
        if r["winner"] == -1:
            o["w"] += 0.5
        elif r["winner"] == j["_treated"]:
            o["w"] += 1
    for k, o in out.items():
        p = o["w"] / o["n"]
        o.update({"win": round(p, 3), "se": round(se(p, o["n"]), 3), "median_s": statistics.median(o["t"])})
        del o["t"], o["w"]
    return out


def run_mirror(spec, n, tag, seed0, extra=None):
    jobs = []
    for name, treat in spec.items():
        jobs += mirror_jobs(name, n, treat, seed0, extra)
    res = batch.run(jobs, tag)
    out = summarize_mirror(jobs, res)
    for k, v in out.items():
        print(f"{k:34} win {v['win']:.3f} ±{v['se']:.3f}  median {v['median_s']:.0f}s  ends {v['ends']}")
    return out, jobs, res


def _set_slot(slot, cls):
    def f(job, side, fac):
        hs = [dict(h) for h in job["heroes"][side]]
        hs[slot] = hero(cls, 10)
        job["heroes"][side] = hs
    return f


def cmd_classes(a):
    spec = {f"second:{c}": _set_slot(1, c) for c in H["classes"]}
    spec.update({f"first:{c}": _set_slot(0, c) for c in ("brightshield", "gravecutter", "galeblade")})
    out, _, _ = run_mirror(spec, a.n, "classes", a.seed0 or 81000)
    save("classes", out)


def _levels(level, built):
    def f(job, side, fac):
        rnd = random.Random(job["seed"] * 31 + level)
        for sd in (0, 1):
            lv = level if sd == side else 10
            hs = []
            for h in batch.default_heroes(fac):
                spec = hero(h["class"], lv)
                if built:
                    c = H["classes"][h["class"]]
                    spec["skills"] = rnd.sample(c["pool"], lv // 4)
                    if lv >= 20:
                        spec["ascended"] = rnd.choice(c["ascended"])
                hs.append(spec)
            job["heroes"][sd] = hs
    return f


def cmd_class_sweep(a):
    """Second-slot class test with stat boosts: find the power multiplier that brings each class to 50%."""
    classes = a.only.split(",") if a.only else ["brightshield", "galeblade", "lightmender", "runebinder", "gravecutter", "stormwright"]
    points = [float(x) for x in a.points.split(",")]
    spec = {}
    for c in classes:
        for p in points:
            k = math.sqrt(p)
            def f(job, side, fac, c=c, k=k):
                hs = [dict(h) for h in job["heroes"][side]]
                hs[1] = hero(c, 10, hp_mult=k, dmg_mult=k) if k != 1.0 else hero(c, 10)
                job["heroes"][side] = hs
            spec[f"{c}:p{p}"] = f
    out, _, _ = run_mirror(spec, a.n, "class_sweep", 81000)
    old = load_res("class_sweep") if os.path.exists(os.path.join(RES, "class_sweep.json")) else {}
    old.update(out)
    save("class_sweep", old)


STAR_LOW = {"skill": "rune_chain", "path": "effects.0.steps.2.target", "set": {"type": "lowest_hp_enemy", "count": 1}}
STAR_LIGHT = {"skill": "rune_chain", "path": "effects.0.steps.2.target",
              "set": {"type": "lowest_hp_enemy", "count": 1, "range_bonus": 2, "filter": {"armor": ["light", "unarmored"]}}}
# The v2.5 Runic Focus (+10% damage to Heavy), for ablations of the 15.4 #3 kit
OLD_FOCUS = [{"skill": "runic_focus", "path": "trigger", "set": {"type": "passive"}},
             {"skill": "runic_focus", "path": "effects", "set": [{"type": "modifier", "stat": "damage", "add": 0.1,
                                                                  "when": {"target_armor": ["heavy"]}}]}]
# v2.5 candidates for classes that stat boosts do not fix (second slot, like class_sweep).
# Gravecutter rows are relative to the data at hand: v2.8 dropped the v2.5-v2.7 x1.75 raise and changed
# Final Cut, so the older rows restore both explicitly (_RAISE, _V27_CUT) to mean what they meant when run.
_RAISE = {"hp_mult": 1.75 ** 0.5, "dmg_mult": 1.75 ** 0.5}
_V27_CUT = [{"skill": "final_cut", "path": "trigger.cd_s", "set": 12},
            {"skill": "final_cut", "path": "target", "set": {"type": "lowest_hp_enemy", "count": 1, "range_bonus": 0,
                                                             "filter": {"hp_below": 0.15}}},
            {"skill": "final_cut", "path": "effects", "set": [
                {"type": "execute", "below_hp": 0.15},
                {"type": "reset_cooldown", "skill": "final_cut", "when": {"target_died": True}}]}]


def _cut_leap(reach, cd=None, mark=None, seek=None):
    """Final Cut leaps to its execute target within range + reach tiles (v2.6 candidates).
    mark: the target takes +mark damage from Gravecutter for 4 s (its attacks follow the mark).
    seek: search for targets below this HP fraction; the execute still needs 15%."""
    effects = [{"type": "leap"}, {"type": "execute", "below_hp": 0.15},
               {"type": "reset_cooldown", "skill": "final_cut", "when": {"target_died": True}}]
    if mark:
        effects.insert(1, {"type": "mark", "damage_taken_add": mark, "from": "self", "duration_s": 4})
    p = [{"skill": "final_cut", "path": "target.range_bonus", "set": reach},
         {"skill": "final_cut", "path": "effects", "set": effects}]
    if cd:
        p.append({"skill": "final_cut", "path": "trigger.cd_s", "set": cd})
    if seek:
        p.append({"skill": "final_cut", "path": "target.filter.hp_below", "set": seek})
    return p


_P15 = {"hp_mult": 1.5 ** 0.5, "dmg_mult": 1.5 ** 0.5}  # x1.5 instead of x1.75


def _reap(reach=4, cd=8, strike=None, light=False, mark=0.2, current=False):
    """v2.8 redesign candidates (15.4 #3): Final Cut hunts instead of waiting for a target below 15% HP.
    It leaps to the lowest-HP enemy within range + reach tiles and marks it (+mark damage from Gravecutter
    for 4 s; its attacks follow the mark), strikes it for strike x weapon damage, then executes it below 15%.
    light: only Light and Unarmored targets, like Shadow Leap. current: the current target instead (no hunt)."""
    tgt = {"type": "lowest_hp_enemy", "count": 1, "range_bonus": reach, "filter": {}}
    if light:
        tgt["filter"]["armor"] = ["light", "unarmored"]
    if current:
        tgt = {"type": "current_target"}
    effects = [{"type": "leap"}]
    if mark is not None:
        effects.append({"type": "mark", "damage_taken_add": mark, "from": "self", "duration_s": 4})
    if strike:
        effects.append({"type": "damage", "atk": "weapon", "mult": strike})
    effects += [{"type": "execute", "below_hp": 0.15},
                {"type": "reset_cooldown", "skill": "final_cut", "when": {"target_died": True}}]
    return [{"skill": "final_cut", "path": "target", "set": tgt},
            {"skill": "final_cut", "path": "effects", "set": effects},
            {"skill": "final_cut", "path": "trigger.cd_s", "set": cd}]


# Grim Focus as an on-hit retarget (like Runic Focus): after each hit Gravecutter fixes on the lowest-HP
# enemy in reach, which takes +20% damage from it for 3 s.
_FOCUS = [{"skill": "grim_focus", "path": "trigger", "set": {"type": "on_hit"}},
          {"skill": "grim_focus", "path": "effects", "set": [
              {"type": "mark", "damage_taken_add": 0.2, "from": "self", "duration_s": 3,
               "target": {"type": "lowest_hp_enemy", "count": 1}}]}]


def _reach(add):
    """+add tiles of weapon reach, through a pool pick turned into a range modifier (tests only)."""
    return {"skills": ["grim_edge"],
            "patches": [{"skill": "grim_edge", "path": "effects", "set": [{"type": "modifier", "stat": "range", "add": add}]}]}


def _kit(*parts):
    """Merge spec parts: stat multipliers are taken from the first part that has them, patches and skills add up."""
    out = {}
    for p in parts:
        for k, v in p.items():
            if isinstance(v, list):
                out[k] = out.get(k, []) + v
            else:
                out.setdefault(k, v)
    return out


KIT_VARIANTS = {
    # v2.8: a Final Cut that hunts, an on-hit retarget, more reach; no stat raise (15.4 #3). Run on new seeds
    # (300000+) on the v2.7 data with the raise undone, which the v2.8 stats now are (rounded).
    "gravecutter:v28_reap4": _kit({"patches": _reap(4)}),
    "gravecutter:v28_reap4_light": _kit({"patches": _reap(4, light=True)}),
    "gravecutter:v28_reap4_strike2": _kit({"patches": _reap(4, strike=2.0)}),
    "gravecutter:v28_reap4_cd6": _kit({"patches": _reap(4, cd=6)}),
    "gravecutter:v28_reap5_cd6_strike2": _kit({"patches": _reap(5, cd=6, strike=2.0)}),
    "gravecutter:v28_focus": _kit({"patches": _FOCUS}),
    "gravecutter:v28_focus_reach06": _kit({"patches": _FOCUS}, _reach(0.6)),
    "gravecutter:v28_reap4_focus": _kit({"patches": _reap(4) + _FOCUS}),
    # round 2: what the strike is worth without the hunt, and smaller versions of the strike
    "gravecutter:v28_strike2_noleap": _kit({"patches": _reap(0, strike=2.0)}),
    "gravecutter:v28_swing2_current": _kit({"patches": _reap(0, strike=2.0, current=True)}),
    "gravecutter:v28_reap4_strike2_nomark": _kit({"patches": _reap(4, strike=2.0, mark=0.0)}),
    "gravecutter:v28_reap4_strike15": _kit({"patches": _reap(4, strike=1.5)}),
    "gravecutter:v28_reap4_cd10_strike2": _kit({"patches": _reap(4, cd=10, strike=2.0)}),
    "gravecutter:v28_reap3_strike2": _kit({"patches": _reap(3, strike=2.0)}),
    # round 3: the plainest text (no mark at all), on a second seed set with the round 2 picks
    "gravecutter:v28_reap4_strike2_plain": _kit({"patches": _reap(4, strike=2.0, mark=None)}),
    # the chosen kit as it is in the data files (heroes.json v0.2.4, skills.json v0.2.3)
    "gravecutter:v28_kit": {},
    # v2.6: replace Gravecutter's raise with mobility (15.4 #3). raised = the v2.5-v2.7 Gravecutter
    "gravecutter:raised": _kit(_RAISE, {"patches": _V27_CUT}),
    "gravecutter:noraise": {"patches": _V27_CUT},
    "gravecutter:noraise_leap3": {"patches": _V27_CUT + _cut_leap(3)},
    "gravecutter:noraise_leap5": {"patches": _V27_CUT + _cut_leap(5)},
    "gravecutter:noraise_leap3_cd8": {"patches": _V27_CUT + _cut_leap(3, cd=8)},
    "gravecutter:raised_leap3": _kit(_RAISE, {"patches": _V27_CUT + _cut_leap(3)}),
    # round 2: a smaller raise (x1.5) with the leap, a mark, and a wider search
    "gravecutter:p1.5": _kit(_P15, {"patches": _V27_CUT}),
    "gravecutter:p1.5_leap3": _kit(_P15, {"patches": _V27_CUT + _cut_leap(3)}),
    "gravecutter:p1.5_leap3_mark": _kit(_P15, {"patches": _V27_CUT + _cut_leap(3, mark=0.2)}),
    "gravecutter:p1.5_leap3_seek25_mark": _kit(_P15, {"patches": _V27_CUT + _cut_leap(3, mark=0.2, seek=0.25)}),
    "gravecutter:noraise_leap3_seek25_mark": {"patches": _V27_CUT + _cut_leap(3, mark=0.2, seek=0.25)},
    # v2.5 screens, run on the v2.4 stats (the v2.8 stats) and the v2.7 Final Cut
    "gravecutter:p2.0": {"hp_mult": 2 ** 0.5, "dmg_mult": 2 ** 0.5, "patches": _V27_CUT},
    "gravecutter:hp1.5": {"hp_mult": 1.5, "patches": _V27_CUT},
    "gravecutter:grim40": {"patches": _V27_CUT + [{"skill": "grim_focus", "path": "effects.0.add", "set": 0.4},
                                                  {"skill": "grim_focus", "path": "effects.0.when.target_hp_below", "set": 0.5}]},
    "gravecutter:cut6": {"patches": _V27_CUT + [{"skill": "final_cut", "path": "trigger.cd_s", "set": 6}]},
    "runebinder:p2.0": {"hp_mult": 2 ** 0.5, "dmg_mult": 2 ** 0.5},
    "runebinder:hp1.5": {"hp_mult": 1.5},
    "runebinder:cd4": {"patches": [{"skill": "rune_chain", "path": "trigger.cd_s", "set": 4}]},
    "runebinder:fire80": {"patches": [{"skill": "rune_chain", "path": "effects.0.steps.0.effects.0.amount", "set": 80},
                                      {"skill": "rune_chain", "path": "effects.0.steps.0.target.radius", "set": 2}]},
    "nightfang:no_unseen": {"patches": [{"skill": "unseen", "path": "effects", "set": []}]},
    # round 2: bracket the stat fit; Star rune aimed at the weakest enemy in range
    "gravecutter:p1.75": {"hp_mult": 1.75 ** 0.5, "dmg_mult": 1.75 ** 0.5, "patches": _V27_CUT},
    "runebinder:p2.5": {"hp_mult": 2.5 ** 0.5, "dmg_mult": 2.5 ** 0.5},
    "runebinder:star_low": {"patches": [STAR_LOW]},
    "runebinder:star_low_p1.5": {"patches": [STAR_LOW], "hp_mult": 1.5 ** 0.5, "dmg_mult": 1.5 ** 0.5},
    "runebinder:star_low_p2.0": {"patches": [STAR_LOW], "hp_mult": 2 ** 0.5, "dmg_mult": 2 ** 0.5},
    # round 3: Star rune hunts the backline like Shadow Leap (Light and Unarmored, range + 2)
    "runebinder:star_light": {"patches": [STAR_LIGHT]},
    "runebinder:star_light_p1.5": {"patches": [STAR_LIGHT], "hp_mult": 1.5 ** 0.5, "dmg_mult": 1.5 ** 0.5},
    "runebinder:star_light_p2.0": {"patches": [STAR_LIGHT], "hp_mult": 2 ** 0.5, "dmg_mult": 2 ** 0.5},
    # 15.4 #3 kit (Runic Focus targets Light enemies, Rune Chain every 4 s, v2.4 stats): each part taken back
    "runebinder:kit": {},
    "runebinder:kit_old_focus": {"patches": OLD_FOCUS},
    "runebinder:kit_cd6": {"patches": [{"skill": "rune_chain", "path": "trigger.cd_s", "set": 6}]},
    "runebinder:kit_old_focus_cd6": {"patches": OLD_FOCUS + [{"skill": "rune_chain", "path": "trigger.cd_s", "set": 6}]},
    "runebinder:kit_p1.25": {"hp_mult": 1.25 ** 0.5, "dmg_mult": 1.25 ** 0.5},
}


def cmd_kit_sweep(a):
    """Second-slot test of kit and stat variants (KIT_VARIANTS); merged into kit_sweep.json."""
    spec = {}
    for name, extra in KIT_VARIANTS.items():
        if a.only and name not in a.only.split(","):
            continue
        c = name.split(":")[0]
        def f(job, side, fac, c=c, extra=extra):
            hs = [dict(h) for h in job["heroes"][side]]
            hs[1] = dict(hero(c, 10), **extra)
            job["heroes"][side] = hs
        spec[name] = f
    out, _, _ = run_mirror(spec, a.n, "kit_sweep", a.seed0 or 81000)
    old = load_res("kit_sweep") if os.path.exists(os.path.join(RES, "kit_sweep.json")) else {}
    if a.seed0:
        out = {f"{k}@seed{a.seed0}": v for k, v in out.items()}
    old.update(out)
    save("kit_sweep", old)


def cmd_levels(a):
    spec = {}
    for lv in (1, 5, 20, 30):
        spec[f"stats:L{lv}_vs_L10"] = _levels(lv, False)
        spec[f"built:L{lv}_vs_L10"] = _levels(lv, True)
    out, _, _ = run_mirror(spec, a.n, "levels", 82000)
    save("levels", out)


def cmd_retreat(a):
    def off(job, side, fac):
        rt = [True, True]
        rt[side] = False
        job["hero_retreat"] = rt
    out, _, _ = run_mirror({"retreat_off": off}, a.n, "retreat", 83000)
    save("retreat", out)


def cmd_edicts(a):
    def ed(eid):
        def f(job, side, fac):
            e = ["", ""]
            e[side] = eid
            job["edicts"] = e
        return f
    spec = {f"edict:{e}": ed(e) for e in EDICTS if not a.only or e in a.only.split(",")}
    spec["edict:none"] = lambda job, side, fac: None
    out, _, _ = run_mirror(spec, a.n, "edicts", 84000)
    if a.only:
        old = load_res("edicts")
        old.update(out)
        out = old
    save("edicts", out)


def cmd_boons(a):
    def allb(job, side, fac):
        b = [False, False]
        b[side] = True
        job["ai_all_boons"] = b
    out, jobs, res = run_mirror({"all_boons": allb}, a.n, "boons", 85000)
    used = {"treated": [], "control": []}
    for j, r in zip(jobs, res):
        st = r["stats_a"] if j["_treated"] == 0 else r["stats_b"]
        sc = r["stats_b"] if j["_treated"] == 0 else r["stats_a"]
        used["treated"].append(st["boons_used"])
        used["control"].append(sc["boons_used"])
    out["all_boons"]["boons_used_treated"] = statistics.mean(used["treated"])
    out["all_boons"]["boons_used_control"] = statistics.mean(used["control"])
    save("boons", out)
    print(out["all_boons"])


def cmd_legends(a):
    """--seed0 N adds "@seedN" rows and --only picks Legends; either merges into legends.json."""
    spec = {}
    for lid, lg in H["legends"].items():
        if a.only and lid not in a.only.split(","):
            continue
        def f(job, side, fac, lid=lid, lg=lg):
            hs = [dict(h) for h in job["heroes"][side]]
            other = [dict(h) for h in job["heroes"][1 - side]]
            slot = 0 if H["classes"][lg["class"]]["role"] == "vanguard" else 1
            hs[slot] = {"legend": lid, "level": 20}
            other[slot] = hero(lg["class"], 20)
            hs = [dict(h, level=20) for h in hs]
            other = [dict(h, level=20) for h in other]
            job["heroes"][side] = hs
            job["heroes"][1 - side] = other
            job["factions"] = [lg["home"], lg["home"]]
        spec[f"legend:{lid}"] = f
    out, _, _ = run_mirror(spec, a.n, "legends", a.seed0 or 86000)
    if a.seed0:
        out = {f"{k}@seed{a.seed0}": v for k, v in out.items()}
    if a.seed0 or a.only:
        old = load_res("legends")
        old.update(out)
        out = old
    save("legends", out)


GRAVE_1PER = {cd: [{"skill": "grave_call", "path": "trigger.cd_s", "set": int(cd)},
                    {"skill": "grave_call", "path": "effects.0.count", "set": 1}] for cd in ("30", "45")}
# v2.5 Legend kit candidates, run at birth 0 / home +5% (legend_kit)
LEGEND_VARIANTS = {
    "valen_the_bright:base": {},
    "captain_rook:base": {},
    "sable_pale_queen:1per30": {"patches": [{"skill": "grave_call", "path": "trigger.cd_s", "set": 30},
                                            {"skill": "grave_call", "path": "effects.0.count", "set": 1}]},
    "sable_pale_queen:1per20": {"patches": [{"skill": "grave_call", "path": "effects.0.count", "set": 1}]},
    "sable_pale_queen:2per40": {"patches": [{"skill": "grave_call", "path": "trigger.cd_s", "set": 40}]},
    "borr_ashfist:vit_strong": {"legend_affinities": {"vit": "strong"}},
    "borr_ashfist:vit_strong_nova100": {"legend_affinities": {"vit": "strong"},
                                        "patches": [{"skill": "mountains_wrath", "path": "effects.0.amount", "set": 100}]},
    "borr_ashfist:vit_normal": {"legend_affinities": {}},
    # round 2: take Sable and Borr apart (skill, affinity, temperament)
    "sable_pale_queen:no_skill": {"patches": [{"skill": "grave_call", "path": "effects", "set": []}]},
    "sable_pale_queen:mgt_normal": {"legend_affinities": {}},
    "sable_pale_queen:steady": {"legend_temperament": "steady"},
    "sable_pale_queen:mgt_normal_steady": {"legend_affinities": {}, "legend_temperament": "steady"},
    "borr_ashfist:steady": {"legend_temperament": "steady"},
    "borr_ashfist:no_nova": {"patches": [{"skill": "mountains_wrath", "path": "effects", "set": []}]},
    "borr_ashfist:vit_normal_steady": {"legend_affinities": {}, "legend_temperament": "steady"},
    # round 3: Strong instead of Peerless (like Valen and Rook), plus a signature cut
    "sable_pale_queen:mgt_strong_1per30": {"legend_affinities": {"mgt": "strong"}, "patches": GRAVE_1PER["30"]},
    "sable_pale_queen:mgt_strong_1per45": {"legend_affinities": {"mgt": "strong"}, "patches": GRAVE_1PER["45"]},
    "sable_pale_queen:mgt_normal_1per30": {"legend_affinities": {}, "patches": GRAVE_1PER["30"]},
    "borr_ashfist:vit_strong_nova75": {"legend_affinities": {"vit": "strong"},
                                       "patches": [{"skill": "mountains_wrath", "path": "effects.0.amount", "set": 75}]},
    # round 4 (data already has Sable Normal + 1 per 30 s, Borr Strong + nova 75)
    "sable_pale_queen:normal_1per45": {"patches": GRAVE_1PER["45"]},
    "borr_ashfist:vit_normal_nova75": {"legend_affinities": {}},
    "borr_ashfist:vit_normal_nova100": {"legend_affinities": {},
                                        "patches": [{"skill": "mountains_wrath", "path": "effects.0.amount", "set": 100}]},
    # round 5 (v2.6, run at --bonus 0:0): trim Rook and Borr about 3 points
    "captain_rook:base": {},
    "captain_rook:hst_normal": {"legend_affinities": {"mgt": "strong"}},
    "captain_rook:mgt_normal": {"legend_affinities": {"hst": "strong"}},
    "captain_rook:payday125": {"patches": [{"skill": "pay_day", "path": "effects.0.mult", "set": 1.25}]},
    "borr_ashfist:base": {},
    "borr_ashfist:nova50": {"patches": [{"skill": "mountains_wrath", "path": "effects.0.amount", "set": 50}]},
    "borr_ashfist:nova0": {"patches": [{"skill": "mountains_wrath", "path": "effects", "set": []}]},
    "borr_ashfist:steady": {"legend_temperament": "steady"},
    "sable_pale_queen:base": {},
    "borr_ashfist:nova60": {"patches": [{"skill": "mountains_wrath", "path": "effects.0.amount", "set": 60}]},
    # round 6 (v2.7, GDD 15.4 #11): Rook +14.4 on v0.4.2. "rules" fixes both AI styles from the seed (the same draw
    # in every row) and plays the current rules ("v27") or the v2.6 ones ("v26": V26 data, greed_v26 AI)
    "captain_rook:v27": {"rules": "v27"},
    "captain_rook:v27_nopay": {"rules": "v27", "patches": [{"skill": "pay_day", "path": "effects", "set": []}]},
    "captain_rook:v26": {"rules": "v26"},
    "captain_rook:v26_nopay": {"rules": "v26", "patches": [{"skill": "pay_day", "path": "effects", "set": []}]},
    # fix candidates: Pay Day is worth 1-2 points, MGT Strong about 6; move the second Strong affinity instead
    "captain_rook:nopay": {"patches": [{"skill": "pay_day", "path": "effects", "set": []}]},
    "captain_rook:vit_for_mgt": {"legend_affinities": {"hst": "strong", "vit": "strong"}},
    "captain_rook:wrd_for_mgt": {"legend_affinities": {"hst": "strong", "wrd": "strong"}},
    "captain_rook:steady": {"legend_temperament": "steady"},
}


def _legend_rules(job, rules):
    r = random.Random(job["seed"])
    styles = [r.choice(["balanced", "rush", "greed"]) for _ in range(2)]
    if rules == "v26":
        styles = ["greed_v26" if s == "greed" else s for s in styles]
        job["balance_patches"] = V26
    job["ai_styles"] = styles


def cmd_legend_kit(a):
    """Legend kit variants (LEGEND_VARIANTS) at --bonus birth:home (one pair); merged into legend_kit.json.
    --seed0 N adds "@seedN" to the row names."""
    b, h = (float(x) for x in a.bonus.split(",")[0].split(":"))
    spec = {}
    for name, extra in LEGEND_VARIANTS.items():
        if a.only and name not in a.only.split(","):
            continue
        lid = name.split(":")[0]
        lg = H["legends"][lid]
        def f(job, side, fac, lid=lid, lg=lg, extra=extra):
            slot = 0 if H["classes"][lg["class"]]["role"] == "vanguard" else 1
            hs = [dict(x, level=20) for x in job["heroes"][side]]
            other = [dict(x, level=20) for x in job["heroes"][1 - side]]
            spec_extra = {k: v for k, v in extra.items() if k != "rules"}
            hs[slot] = dict({"legend": lid, "level": 20, "legend_birth": b, "legend_home": h}, **spec_extra)
            other[slot] = hero(lg["class"], 20)
            job["heroes"][side] = hs
            job["heroes"][1 - side] = other
            job["factions"] = [lg["home"], lg["home"]]
            if "rules" in extra:
                _legend_rules(job, extra["rules"])
        spec[f"{name}@{b}:{h}" + (f"@seed{a.seed0}" if a.seed0 else "")] = f
    out, _, _ = run_mirror(spec, a.n, "legend_kit", a.seed0 or 87000)
    old = load_res("legend_kit") if os.path.exists(os.path.join(RES, "legend_kit.json")) else {}
    old.update(out)
    save("legend_kit", old)


def cmd_legend_sweep(a):
    """Legends with other (birth, home) stat bonuses. --bonus "0:0,0.05:0.05" (birth:home pairs)."""
    spec = {}
    for pair in a.bonus.split(","):
        b, h = (float(x) for x in pair.split(":"))
        for lid, lg in H["legends"].items():
            if a.only and lid not in a.only.split(","):
                continue
            def f(job, side, fac, lid=lid, lg=lg, b=b, h=h):
                slot = 0 if H["classes"][lg["class"]]["role"] == "vanguard" else 1
                hs = [dict(x, level=20) for x in job["heroes"][side]]
                other = [dict(x, level=20) for x in job["heroes"][1 - side]]
                hs[slot] = {"legend": lid, "level": 20, "legend_birth": b, "legend_home": h}
                other[slot] = hero(lg["class"], 20)
                job["heroes"][side] = hs
                job["heroes"][1 - side] = other
                job["factions"] = [lg["home"], lg["home"]]
            spec[f"legend:{lid}@{b}:{h}"] = f
    out, _, _ = run_mirror(spec, a.n, "legend_sweep", 86000)
    old = load_res("legend_sweep") if os.path.exists(os.path.join(RES, "legend_sweep.json")) else {}
    old.update(out)
    save("legend_sweep", old)


def cmd_match_items(a):
    def add_skill(cls, slot, **kw):
        def f(job, side, fac):
            for sd in (0, 1):
                hs = [dict(h) for h in job["heroes"][sd]]
                base = hero(cls, kw.get("level", 10))
                hs[slot] = dict(base, **({k: v for k, v in kw.items() if k != "level"} if sd == side else {}))
                job["heroes"][sd] = hs
        return f
    spec = {
        "skill:siege_breaker": add_skill("galeblade", 1, skills=["siege_breaker"]),
        "ascended:soul_toll": add_skill("gravecutter", 1, level=20, ascended="soul_toll"),
        "relic:banner_sash": add_skill("ironwall", 0, relics=["banner_sash"]),
        "relic:kings_purse": add_skill("nightfang", 1, relics=["kings_purse"]),
        "relic:lucky_coin": add_skill("ironwall", 0, relics=["lucky_coin"]),
        "relic:wardstone": add_skill("ironwall", 0, relics=["wardstone"]),
        "skill:rebirth": add_skill("lightmender", 1, skills=["rebirth"]),
        "skill:taunting_roar": add_skill("ironwall", 0, skills=["taunting_roar"]),
    }
    if a.only:
        spec = {k: v for k, v in spec.items() if k.split(":", 1)[1].split("@")[0] in a.only.split(",")}
    out, _, _ = run_mirror(spec, a.n, "match_items", a.seed0 or 87000)
    if a.seed0:
        out = {f"{k}@seed{a.seed0}": v for k, v in out.items()}
    if a.only:
        old = load_res("match_items")
        old.update(out)
        out = old
    save("match_items", out)


def cmd_match_items2(a):
    """Effects the arena cannot show (structures, CC, deaths, ally revives, siege)."""
    def treat(cls, slot, level=10, treated=None, control=None):
        def f(job, side, fac):
            for sd in (0, 1):
                hs = [dict(h) for h in job["heroes"][sd]]
                extra = treated if sd == side else (control or {})
                hs[slot] = dict(hero(cls, level), **extra)
                job["heroes"][sd] = hs
        return f
    spec = {
        "skill:unbroken": treat("ironwall", 0, treated={"skills": ["unbroken"]}),
        "skill:stand_firm": treat("ironwall", 0, treated={"skills": ["stand_firm"]}),
        "skill:riposte+light_feet": treat("galeblade", 1, treated={"skills": ["light_feet", "riposte"]}, control={"skills": ["light_feet"]}),
        "ascended:reaping_arc": treat("gravecutter", 1, 20, treated={"ascended": "reaping_arc"}),
        "ascended:cutting_wind": treat("galeblade", 1, 20, treated={"ascended": "cutting_wind"}),
        "ascended:whirlwind": treat("galeblade", 1, 20, treated={"ascended": "whirlwind"}),
        "skill:lightning_rod": treat("stormwright", 1, treated={"skills": ["lightning_rod"]}),
        "ascended:sun_duel": treat("brightshield", 0, 20, treated={"ascended": "sun_duel"}),
        "ascended:wide_call": treat("brightshield", 0, 20, treated={"ascended": "wide_call"}),
        "relic:dawnstar_locket@ironwall": treat("ironwall", 0, treated={"relics": ["dawnstar_locket"]}),
        "relic:owl_feather@lightmender": treat("lightmender", 1, treated={"relics": ["owl_feather"]}),
    }
    if a.only:
        spec = {k: v for k, v in spec.items() if k.split(":", 1)[1].split("@")[0].split("+")[0] in a.only.split(",")}
    out, _, _ = run_mirror(spec, a.n, "match_items2", a.seed0 or 89000)
    if a.seed0:
        out = {f"{k}@seed{a.seed0}": v for k, v in out.items()}
    if a.only:
        old = load_res("match_items2")
        old.update(out)
        out = old
    save("match_items2", out)


def cmd_conclave(a):
    rows = {}
    base = batch.run(batch.table_jobs(a.runs, tick_ms=TICK, seed0=88000, mode="full"), "conclave_base")
    rows["none"] = batch.summarize(base)
    for rid in RULES:
        res = batch.run(batch.table_jobs(a.runs, tick_ms=TICK, seed0=88000, mode="full", extra={"conclave": [rid]}), f"conclave_{rid}")
        rows[rid] = batch.summarize(res)
    out = {}
    for rid, s in rows.items():
        ov = s["overall"]
        widest = max(s["pairs"].items(), key=lambda kv: abs(kv[1]["winrate_first"] - 0.5))
        out[rid] = {"median_s": s["duration_median_s"], "p90_s": s["duration_p90_s"], "ends": s["end_reasons"],
                    "overall": ov, "spread": round(max(ov.values()) - min(ov.values()), 3),
                    "widest": [widest[0], widest[1]["winrate_first"]]}
        print(f"{rid:18} median {s['duration_median_s']:5.0f}s p90 {s['duration_p90_s']:5.0f}s ends {s['end_reasons']} "
              f"spread {out[rid]['spread']:.3f} widest {widest[0]} {widest[1]['winrate_first']}")
    save("conclave", out)


def cmd_baseline(a):
    """Full-mode table at the reference settings; feeds contracts and the Renown pace."""
    res = batch.run(batch.table_jobs(a.runs, tick_ms=a.tick, seed0=90000, mode="full"), f"baseline_{a.tick}")
    s = batch.summarize(res)
    save(f"baseline_{a.tick}", {"summary": s})
    with open(os.path.join(RES, f"baseline_{a.tick}_rows.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh)
    print(json.dumps(s, indent=2))


def _mse(xs):
    m = statistics.mean(xs)
    return {"d": round(m, 3), "se": round(statistics.stdev(xs) / math.sqrt(len(xs)), 3), "n": len(xs)}


def summarize_elites(el, base):
    """Elites table vs the same seeds without Elites. Rows carry "seed" and "elites" from their job.

    A faction's paired effect (d) is its win with Elites minus without, per match; mirrors excluded.
    Each side fields an Elite, so d measures its Elites against its opponents' Elites."""
    by_seed = {r["seed"]: r for r in base}
    pairs = [(x, by_seed[x["seed"]]) for x in el]
    win = lambda r, s: 0.5 if r["winner"] == -1 else float(r["winner"] == s)  # noqa: E731
    sides = lambda x: [(s, (x["fa"], x["fb"])[s]) for s in (0, 1)]  # noqa: E731
    out = {"matches": len(pairs), "winner_changed": round(sum(x["winner"] != y["winner"] for x, y in pairs) / len(pairs), 3),
           "with_elites": batch.summarize(el)["overall"], "no_elites": batch.summarize(base)["overall"],
           "paired": {}, "pairs": {}, "elites": {}, "mirrors": {}}
    for f in FACS:
        out["paired"][f] = _mse([win(x, s) - win(y, s) for x, y in pairs if x["fa"] != x["fb"] for s, g in sides(x) if g == f])
    for i, fa in enumerate(FACS):
        for fb in FACS[i + 1:]:
            rs = [(x, y, 0 if x["fa"] == fa else 1) for x, y in pairs if {x["fa"], x["fb"]} == {fa, fb}]
            out["pairs"][f"{fa} vs {fb}"] = {"with": round(statistics.mean(win(x, s) for x, _, s in rs), 3),
                                             "without": round(statistics.mean(win(y, s) for _, y, s in rs), 3),
                                             **_mse([win(x, s) - win(y, s) for x, y, s in rs])}
    for f in FACS:
        for e in batch.load("balance")["factions"][f]["elites"]:
            rs = [(x, y, s) for x, y in pairs if x["fa"] != x["fb"] for s in (0, 1) if x["elites"][s] == e["id"]]
            built = [x["events_a" if s == 0 else "events_b"].get("elite") for x, _, s in rs]
            out["elites"][e["id"]] = {"faction": f, "cost": e["cost"], **_mse([win(x, s) - win(y, s) for x, y, s in rs]),
                                      "win": round(statistics.mean(win(x, s) for x, _, s in rs), 3),
                                      "hall_built": round(sum(b is not None for b in built) / len(rs), 3),
                                      "hall_median_s": statistics.median(b / 1000 for b in built if b is not None)}
        e1, e2 = [e["id"] for e in batch.load("balance")["factions"][f]["elites"]]
        xs = [win(x, s) for x, _ in pairs if x["fa"] == x["fb"] == f for s in (0, 1)
              if x["elites"][s] == e1 and x["elites"][1 - s] == e2]
        out["mirrors"][f"{e1} vs {e2}"] = {"win": round(statistics.mean(xs), 3), "se": round(se(statistics.mean(xs), len(xs)), 3),
                                           "n": len(xs)}
    return out


def cmd_elites(a):
    """The Elites table and the same seeds without Elites, paired by seed (GDD 15.4 #15).

    Adds a "v<balance version>@seedN" row to elites.json. Reference: --tick 50 --runs 300."""
    seed0 = a.seed0 or 500000
    rows = {}
    for el in (True, False):
        jobs = batch.table_jobs(a.runs, el, a.tick, seed0=seed0, mode="full")
        res = batch.run(jobs, f"elites_{'el' if el else 'base'}_{a.tick}")
        rows[el] = [r | {"seed": j["seed"], "elites": j.get("elites", ["", ""])} for j, r in zip(jobs, res)]
    s = summarize_elites(rows[True], rows[False])
    s.update({"tick_ms": a.tick, "runs_per_pairing": a.runs})
    path = os.path.join(RES, "elites.json")
    out = load_res("elites") if os.path.exists(path) else {}
    out[f"v{batch.load('balance')['version']}@seed{seed0}"] = s
    save("elites", out)
    print(json.dumps({k: s[k] for k in ("with_elites", "no_elites", "paired")}, indent=2))
    for eid, v in s["elites"].items():
        print(f"{eid:14} d {v['d']:+.3f} ±{v['se']:.3f}  win {v['win']:.3f}  Hall {v['hall_built']:.0%} at {v['hall_median_s']:.0f} s")


def _contract_ok(c, r, side):
    st = r["stats_a" if side == 0 else "stats_b"]
    win = r["winner"] == side
    if c["requires_win"] and not win:
        return False
    for cond in c["conditions"]:
        stat, op, val = cond["stat"], cond["op"], cond["value"]
        if stat == "win_reason":
            have = r["reason"] if win else "loss"
        elif stat == "match_time_s":
            have = r["t"] / 1000
        elif stat == "banner_points":
            have = r["points_a" if side == 0 else "points_b"]
        elif stat == "keep_hp_pct_end":
            have = r["keep_a" if side == 0 else "keep_b"] / 1000
        elif stat == "faction":
            return None
        else:
            have = st[stat]
        ok = {"<": have < val, "<=": have <= val, "==": have == val, ">=": have >= val, ">": have > val}[op]
        if not ok:
            return False
    return True


def cmd_contracts(a):
    with open(os.path.join(RES, f"baseline_{a.tick}_rows.json"), encoding="utf-8") as fh:
        rows = json.load(fh)
    out = {}
    for cid, c in CONTRACTS.items():
        hit, wins, n = 0, 0, 0
        for r in rows:
            for side in (0, 1):
                ok = _contract_ok(c, r, side)
                if ok is None:
                    continue
                n += 1
                hit += ok
                wins += r["winner"] == side
        if n == 0:
            out[cid] = {"rate": None, "note": "depends on the sponsor"}
            continue
        out[cid] = {"rate_all": round(hit / n, 3), "rate_given_win": round(hit / max(1, wins), 3) if c["requires_win"] else None}
        print(f"{cid:20} met in {hit / n:6.1%} of matches" + (f", {hit / max(1, wins):6.1%} of wins" if c["requires_win"] else ""))
    save("contracts", out)
    # Renown pace from measured Favor
    fav = [r["favor_a"] / 1000 for r in rows] + [r["favor_b"] / 1000 for r in rows]
    won = [r["favor_a" if r["winner"] == 0 else "favor_b"] / 1000 for r in rows if r["winner"] >= 0]
    lost = [r["favor_b" if r["winner"] == 0 else "favor_a"] / 1000 for r in rows if r["winner"] >= 0]
    rn = CAREER["renown"]
    per = 0.5 * CAREER["divisions"][0]["renown_win"] + statistics.mean(fav) / rn["favor_per_renown"] + rn["pace_model"]["other_renown_per_match"]
    pace = {"favor_mean": round(statistics.mean(fav), 1), "favor_winner": round(statistics.mean(won), 1),
            "favor_loser": round(statistics.mean(lost), 1), "renown_per_match_div4": round(per, 1)}
    save("favor", pace)
    print(pace)


def cmd_career(a):
    """Player hero levels vs division rival levels, with the measured level-gap curve (levels.json)."""
    lv = load_res("levels")
    pts = sorted([(int(k.split(":L")[1].split("_")[0]) - 10, v["win"]) for k, v in lv.items() if k.startswith("built:")] + [(0, 0.5)])
    xp = H["progression"]["xp_per_match"]
    per = xp["played"] + 0.5 * xp["win_bonus"] + 1.5 * xp["per_hero_takedown"]
    def level_at(total):
        L, need = 1, 0
        while L < H["progression"]["level_cap"]:
            step = 60 + 15 * L
            if total < need + step:
                break
            need += step
            L += 1
        return L
    def win(dl):
        if dl <= pts[0][0]:
            return pts[0][1]
        for (x0, w0), (x1, w1) in zip(pts, pts[1:]):
            if x0 <= dl <= x1:
                return w0 + (w1 - w0) * (dl - x0) / (x1 - x0)
        return pts[-1][1]
    m = CAREER["season_map"]["matches_target"]
    out = {"assumes": {"share_played": 2 / 3, "xp_per_match_played": per}, "divisions": {}}
    for si, dv in enumerate(CAREER["divisions"]):
        player = level_at(per * (si * m + m / 2) * 2 / 3)
        gap = player - dv["rival_avg_level"]
        out["divisions"][dv["id"]] = {"rival": dv["rival_avg_level"], "player_mid": player, "gap": gap, "win_from_levels": round(win(gap), 3)}
        print(f"{dv['name']:22} rival L{dv['rival_avg_level']:2} player L{player:2} gap {gap:+d} win {win(gap):.0%}")
    save("career_levels", out)


# ------------------------------------------------------------------ economy and Breach (GDD 15.4 #5, #6)
STYLE_PAIRS = [("greed", "balanced"), ("greed", "rush"), ("rush", "balanced")]
# balance_patches for each variant (same format as Conclave rule patches)
# (v2.7: Mints no longer use a build tile; results from v2.6 rules are kept in economy.json as "v2.6 <name>")
ECON_VARIANTS = {
    "base": [],
    "mint_tile": [{"path": "economy.mint.uses_build_tile", "set": True}],
    "mint_no_tile": [{"path": "economy.mint.uses_build_tile", "set": False}],
    "mint_untaxed": [{"path": "economy.mint.taxed", "set": False}],
    "mint_90s": [{"path": "economy.mint.unlock_s", "set": 90}],
    "mint_max3": [{"path": "economy.mint.max", "set": 3}],
    "mint_all": [{"path": "economy.mint.uses_build_tile", "set": False}, {"path": "economy.mint.taxed", "set": False},
                 {"path": "economy.mint.unlock_s", "set": 90}],
    "home35": [{"path": "match.home_ground.reduction", "set": 0.35}],
    "mint_free": [{"path": "economy.mint.uses_build_tile", "set": False}, {"path": "economy.mint.taxed", "set": False}],
}
# --pairs eco: the "eco" AI style (balanced timings, greed's Mint weight) against the others
PAIR_SETS = {"styles": STYLE_PAIRS, "eco": [("eco", "balanced"), ("eco", "rush"), ("eco", "greed")]}
BREACH_VARIANTS = {f"x{m}": [{"path": "match.breach.keep_damage_mult", "set": m}] for m in (2.5, 2.0, 1.6)}
BREACH_VARIANTS["supply9"] = [{"path": "match.breach.supply", "set": 9}, {"path": "match.breach.late", "set": [[480, 7]]}]
BREACH_VARIANTS["gate80"] = [{"path": "match.gate.hp", "mult": 0.8}]   # Brittle Gates candidate


def style_jobs(n, seed0, patches, pairs=STYLE_PAIRS):
    """Mirror matches (same faction, default heroes) with fixed AI styles, sides alternating."""
    jobs, seed = [], seed0
    for f in batch.FACTIONS:
        for pa, pb in pairs:
            for r in range(n):
                seed += 1
                first = r % 2
                jobs.append({"seed": seed, "factions": [f, f], "tick_ms": TICK, "hero_mode": "full",
                             "heroes": [batch.default_heroes(f), batch.default_heroes(f)],
                             "ai_styles": [pa, pb] if first == 0 else [pb, pa], "balance_patches": patches,
                             "_pair": f"{pa} vs {pb}", "_first": first})
    return jobs


def cmd_economy(a):
    """AI style win rates with fixed styles, for each Mint variant (--only base,mint_no_tile)."""
    names = a.only.split(",") if a.only else list(ECON_VARIANTS)
    old = load_res("economy") if os.path.exists(os.path.join(RES, "economy.json")) else {}
    pairs_used = PAIR_SETS[a.pairs]
    for name in names:
        jobs = style_jobs(a.n, a.seed0 or 92000, ECON_VARIANTS[name], pairs_used)
        if a.pairs != "styles":
            name = f"{name}/{a.pairs}"
        res = batch.run(jobs, f"economy_{name.replace('/', '_')}")
        pairs, styles = {}, {}
        for j, r in zip(jobs, res):
            w = 0.5 if r["winner"] == -1 else float(r["winner"] == j["_first"])
            pairs.setdefault(j["_pair"], []).append(w)
            pa, pb = j["_pair"].split(" vs ")
            styles.setdefault(pa, []).append(w)
            styles.setdefault(pb, []).append(1 - w)
        mints = [r["stats_a" if sd == 0 else "stats_b"]["mints_built"] for j, r in zip(jobs, res)
                 for sd in (0, 1) if j["ai_styles"][sd] == pairs_used[0][0]]
        old[name] = {"pairs": {k: {"win": round(statistics.mean(v), 3), "se": round(se(statistics.mean(v), len(v)), 3)}
                               for k, v in pairs.items()},
                     "styles": {k: round(statistics.mean(v), 3) for k, v in styles.items()},
                     "mints": round(statistics.mean(mints), 2),
                     "median_s": statistics.median(r["t"] / 1000 for r in res), "n": len(res)}
        print(f"{name:14} styles {old[name]['styles']}  mints {old[name]['mints']}  median {old[name]['median_s']:.0f}s")
        for k, v in old[name]["pairs"].items():
            print(f"    {k:22} {v['win']:.3f} ±{v['se']:.3f}")
    save("economy", old)


# Style arrays in the core/architect_ai.gd STYLES layout, for the 15.4 #5 diagnosis (a setup may pass an array).
STYLE_KEYS = ["barracks", "up", "up_t", "siege", "siege_t", "sanctum", "sanctum_t", "mint"]
S_BAL = [1000, 900, 150000, 800, 180000, 900, 100000, 600]
S_RUSH = [1000, 1100, 100000, 1000, 140000, 500, 160000, 0]
S_GREED26 = [900, 800, 200000, 700, 220000, 700, 120000, 1300]    # economy-first before v2.7 ("greed_v26")


def style(base, **kw):
    s = list(base)
    for k, v in kw.items():
        s[STYLE_KEYS.index(k)] = v
    return s


S_G100 = style(S_GREED26, up=1100, up_t=100000)


def _gb_contract(cost):
    return [{"path": f"factions.goldbanner.lines.{i}.oath.cost", "set": cost} for i in range(4)]


def _p(key, val):
    return [{"path": key, "set": val}]


# The v2.6 rules and data that v2.7 changed (Mints on a build tile, Goldbanner Contracts 90 g, Storm Harpooner 37),
# on top of the current data
V26 = (_p("economy.mint.uses_build_tile", True) + _gb_contract(90)
       + _p("factions.brimhorn.units.storm_harpooner.dmg", 37.0))
NO_TILE = _p("economy.mint.uses_build_tile", False)
ECON_VARIANTS["v26_rules"] = V26     # the current AI styles on the v2.6 economy rules
# name: (style A, style B, balance_patches, first seed). A's win rate; mirror matches as in `economy`.
ECON_ABLATIONS = {
    # v2.6 rules: what rush gains from each part of its style (seeds 140000)
    "rush vs balanced": (S_RUSH, S_BAL, V26, 140000),
    "rush (upgrades at 2:30) vs balanced": (style(S_RUSH, up=900, up_t=150000), S_BAL, V26, 140000),
    "balanced (upgrades at 1:40) vs balanced": (style(S_BAL, up_t=100000), S_BAL, V26, 140000),
    "rush (siege at 3:00) vs balanced": (style(S_RUSH, siege=800, siege_t=180000), S_BAL, V26, 140000),
    "balanced (siege at 2:20) vs balanced": (style(S_BAL, siege=1000, siege_t=140000), S_BAL, V26, 140000),
    "rush (balanced's Sanctum) vs balanced": (style(S_RUSH, sanctum=900, sanctum_t=100000), S_BAL, V26, 140000),
    "rush (builds Mints) vs balanced": (style(S_RUSH, mint=600), S_BAL, V26, 140000),
    "balanced (no Mints) vs balanced": (style(S_BAL, mint=0), S_BAL, V26, 140000),
    "rush vs balanced: Tier 2 from 2:30": (S_RUSH, S_BAL, V26 + _p("economy.upgrade_unlock_s", 150), 140000),
    # v2.6 rules: economy-first
    "greed vs rush": (S_GREED26, S_RUSH, V26, 140000),
    "greed vs balanced: Tier 2 from 2:30": (S_GREED26, S_BAL, V26 + _p("economy.upgrade_unlock_s", 150), 140000),
    "greed vs rush: Mint 9%": (S_GREED26, S_RUSH, V26 + _p("economy.income_rate.mint", 0.09), 140000),
    "greed (upgrades at 1:40) vs rush": (S_G100, S_RUSH, V26, 140000),
    "greed (upgrades at 1:40) vs balanced": (S_G100, S_BAL, V26, 140000),
    "balanced (upgrades at 1:40) vs rush": (style(S_BAL, up=1100, up_t=100000), S_RUSH, V26, 140000),
    # greed upgrading at 1:40, one Mint rule changed at a time
    "greed (1:40) vs rush: Mint without a tile": (S_G100, S_RUSH, V26 + NO_TILE, 140000),
    "greed (1:40) vs balanced: Mint without a tile": (S_G100, S_BAL, V26 + NO_TILE, 140000),
    "rush vs balanced: Mint without a tile": (S_RUSH, S_BAL, V26 + NO_TILE, 140000),
    "greed (1:40) vs rush: Mint untaxed": (S_G100, S_RUSH, V26 + _p("economy.mint.taxed", False), 140000),
    "greed (1:40) vs rush: Mint 120 g": (S_G100, S_RUSH, V26 + _p("economy.mint.cost", 120), 140000),
    # v2.7 data and styles: 170000-190000 were used to choose the greed Sanctum timing and the Mint rate, 200000 is new
}
for _s in (170000, 180000, 190000, 200000):
    ECON_ABLATIONS[f"greed vs rush @{_s}"] = ("greed", "rush", [], _s)
    ECON_ABLATIONS[f"greed vs balanced @{_s}"] = ("greed", "balanced", [], _s)
    ECON_ABLATIONS[f"rush vs balanced @{_s}"] = ("rush", "balanced", [], _s)


def cmd_econ_ablate(a):
    """Fixed-style mirror matches for the rows of ECON_ABLATIONS (--only name1,name2), GDD 15.4 #5."""
    names = a.only.split(",") if a.only else list(ECON_ABLATIONS)
    old = load_res("economy_ablations") if os.path.exists(os.path.join(RES, "economy_ablations.json")) else {}
    jobs = []
    for k, name in enumerate(names):
        sa, sb, patches, seed0 = ECON_ABLATIONS[name]
        for j in style_jobs(a.n, seed0, patches, [(sa, sb)]):
            j["_k"] = k
            jobs.append(j)
    res = batch.run(jobs, "econ_ablate")
    for k, name in enumerate(names):
        rows = [(j, r) for j, r in zip(jobs, res) if j["_k"] == k]
        w = [0.5 if r["winner"] == -1 else float(r["winner"] == j["_first"]) for j, r in rows]
        byf = {f: round(statistics.mean(0.5 if r["winner"] == -1 else float(r["winner"] == j["_first"])
                                        for j, r in rows if j["factions"][0] == f), 3) for f in batch.FACTIONS}
        m = statistics.mean(w)
        old[name] = {"win": round(m, 3), "se": round(se(m, len(w)), 3), "by_faction": byf,
                     "median_s": statistics.median(r["t"] / 1000 for _, r in rows), "seed0": ECON_ABLATIONS[name][3],
                     "n": len(w)}
        print(f"{name:48} {m:.3f} ±{se(m, len(w)):.3f}  " + " ".join(f"{f[:4]} {v:.2f}" for f, v in byf.items()))
    save("economy_ablations", old)


def cmd_breach(a):
    """Breach Keep-damage variants, each with normal and brittle Keeps (-15% HP, the v2.5 Brittle Keeps rule) on the same seeds.
    flips: share of matches whose winner changes with the weaker Keep; comeback: the side that
    breached first loses."""
    names = a.only.split(",") if a.only else list(BREACH_VARIANTS)
    old = load_res("breach") if os.path.exists(os.path.join(RES, "breach.json")) else {}
    for name in names:
        rows = {}
        for keep in ("normal", "brittle"):
            extra = {"balance_patches": BREACH_VARIANTS[name] + ([{"path": "match.keep.hp", "mult": 0.85}] if keep == "brittle" else [])}
            rows[keep] = batch.run(batch.table_jobs(a.runs, tick_ms=TICK, seed0=a.seed0 or 93000, mode="full", extra=extra),
                                   f"breach_{name}_{keep}")
        flips = sum(1 for x, y in zip(rows["normal"], rows["brittle"]) if x["winner"] != y["winner"]) / len(rows["normal"])
        first, comeback, after = 0, 0, []
        for r in rows["normal"]:
            tb = [r["events_a"].get("breach"), r["events_b"].get("breach")]
            if tb[0] is None and tb[1] is None:
                continue
            fb = 0 if tb[1] is None or (tb[0] is not None and tb[0] <= tb[1]) else 1
            first += 1
            comeback += r["winner"] == 1 - fb
            after.append((r["t"] - tb[fb]) / 1000)
        s = batch.summarize(rows["normal"])
        ov = s["overall"]
        old[name] = {"flips": round(flips, 3), "comeback": round(comeback / max(1, first), 3),
                     "breach_share": round(first / len(rows["normal"]), 3),
                     "first_breach_to_end_s": statistics.median(after) if after else None,
                     "median_s": s["duration_median_s"], "p90_s": s["duration_p90_s"], "ends": s["end_reasons"],
                     "faction_spread": round(max(ov.values()) - min(ov.values()), 3), "overall": ov,
                     "n": len(rows["normal"])}
        o = old[name]
        print(f"{name:6} flips {o['flips']:.3f} comeback {o['comeback']:.3f} breach-to-end {o['first_breach_to_end_s']}s "
              f"median {o['median_s']:.0f}s p90 {o['p90_s']:.0f}s ends {o['ends']} spread {o['faction_spread']:.3f}")
    save("breach", old)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--n", type=int, default=160)
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--tick", type=int, default=TICK)
    ap.add_argument("--only", default="")
    ap.add_argument("--points", default="1.25,1.5")
    ap.add_argument("--bonus", default="0:0,0.05:0.05")
    ap.add_argument("--seed0", type=int, default=0, help="first seed (classes, kit_sweep, legends, match items); 0 = the command's default")
    ap.add_argument("--pairs", default="styles", choices=list(PAIR_SETS), help="economy: AI style pairs")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
