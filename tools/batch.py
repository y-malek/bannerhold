#!/usr/bin/env python3
"""Run match batches in headless Godot, in parallel, and summarize them.

Python writes a list of match setups (jobs); each Godot process runs one shard
(tools/sim_batch.gd) and writes one JSON line per match.

Usage:
    python3 tools/batch.py table --runs 100 [--elites] [--tick 50] [--json results/godot_base.json]
    python3 tools/batch.py compare results/godot_base.json sim/results.json
"""
import argparse
import json
import os
import random
import re
import statistics
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
GODOT = os.environ.get("GODOT", "godot")
_engine = re.sub(r"[._]console\.exe$", ".exe", GODOT, flags=re.I)
if os.name == "nt" and os.path.isfile(_engine):
    # The _console.exe wrapper runs the engine as a child process, which full_speed() cannot reach.
    GODOT = _engine
FACTIONS = ["sunmarch", "marrowkin", "goldbanner", "brimhorn"]


def load(name):
    with open(os.path.join(ROOT, "data", name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def full_speed(proc):
    """Opt a Godot worker out of Windows power throttling (EcoQoS). Returns False if that failed.

    Windows throttles windowless background processes and parks them on efficiency cores, where a
    worker gets about a third of a core. This changes wall time only, never results."""
    if os.name != "nt":
        return True
    import ctypes
    from ctypes import wintypes

    class State(ctypes.Structure):  # PROCESS_POWER_THROTTLING_STATE
        _fields_ = [("Version", wintypes.ULONG), ("ControlMask", wintypes.ULONG), ("StateMask", wintypes.ULONG)]

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.SetProcessInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k32.SetProcessInformation.restype = wintypes.BOOL
    # ProcessPowerThrottling (4), version 1: take control of EXECUTION_SPEED (0x1) and switch it off.
    s = State(1, 0x1, 0)
    return bool(k32.SetProcessInformation(int(proc._handle), 4, ctypes.byref(s), ctypes.sizeof(s)))


def run(jobs, tag, workers=None):
    """Run setups in Godot. Returns results in job order (each has 'id')."""
    workers = workers or os.cpu_count() or 2
    d = os.path.join(OUT, tag)
    os.makedirs(d, exist_ok=True)
    for i, j in enumerate(jobs):
        j.setdefault("id", i)
    jpath = os.path.join(d, "jobs.json")
    # Shuffle so every shard gets a mix of slow and fast matches; results are re-sorted by id.
    order = list(jobs)
    random.Random(len(jobs)).shuffle(order)
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(order, fh)
    procs = []
    slow = 0
    t0 = time.time()
    for k in range(workers):
        outp = os.path.join(d, f"shard_{k}.jsonl")
        cmd = [GODOT, "--headless", "--path", ROOT, "--script", "res://tools/sim_batch.gd", "--",
               "--jobs", jpath, "--out", outp, "--shard", f"{k}/{workers}"]
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
                             encoding="utf-8", errors="replace")
        slow += not full_speed(p)
        procs.append((p, outp))
    if slow:
        sys.stderr.write(f"{tag}: could not opt {slow} Godot workers out of Windows power throttling; they may run slow\n")
    rows = []
    for p, outp in procs:
        _, err = p.communicate()
        if p.returncode != 0:
            sys.stderr.write(err[-3000:])
            raise SystemExit(f"godot shard failed ({p.returncode})")
        for line in err.splitlines():
            if "SCRIPT ERROR" in line or line.startswith("ERROR: ") and "resources still in use" not in line:
                sys.stderr.write(line + "\n")
        with open(outp, encoding="utf-8") as fh:
            rows += [json.loads(x) for x in fh if x.strip()]
    rows.sort(key=lambda r: r["id"])
    if len(rows) != len(jobs):
        raise SystemExit(f"expected {len(jobs)} results, got {len(rows)}")
    sys.stderr.write(f"{tag}: {len(rows)} matches in {time.time() - t0:.0f} s\n")
    return [r["result"] | {"id": r["id"]} for r in rows]


def default_heroes(faction, level=10):
    """Reference heroes: the faction's hero list at one level, no pool picks, Steady, no relics."""
    return [{"class": k, "level": level, "temperament": "steady"} for k in load("balance")["factions"][faction]["heroes"]]


def table_jobs(runs, elites=False, tick_ms=50, extra=None, seed0=1000, mode="standin", mirrors=True):
    """Same job list as sim/lane_sim.py table(): every pair, alternating sides."""
    jobs = []
    seed = seed0
    for i, fa in enumerate(FACTIONS):
        for fb in FACTIONS[i if mirrors else i + 1:]:
            for r in range(runs):
                seed += 1
                a, b = (fa, fb) if r % 2 == 0 else (fb, fa)
                job = {"seed": seed, "factions": [a, b], "tick_ms": tick_ms}
                if mode == "full":
                    job["hero_mode"] = "full"
                    job["heroes"] = [default_heroes(a), default_heroes(b)]
                if elites:
                    bal = load("balance")
                    rr = random.Random(seed)
                    job["elites"] = [rr.choice(bal["factions"][a]["elites"])["id"],
                                     rr.choice(bal["factions"][b]["elites"])["id"]]
                if extra:
                    job.update(extra)
                jobs.append(job)
    return jobs


def summarize(res):
    """Same summary format as sim/lane_sim.py (times in seconds)."""
    durs = [r["t"] / 1000 for r in res]
    reasons = {}
    for r in res:
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    side0 = [r for r in res if r["fa"] == r["fb"]]
    s0w = sum(1 for r in side0 if r["winner"] == 0) / max(1, len(side0))
    q = statistics.quantiles(durs, n=10)
    out = {"matches": len(res), "duration_median_s": statistics.median(durs), "duration_p10_s": q[0],
           "duration_p90_s": q[8], "end_reasons": {k: round(v / len(res), 3) for k, v in sorted(reasons.items())},
           "mirror_side0_winrate": round(s0w, 3), "pairs": {}, "overall": {}}
    if "buildings_lost" in res[0].get("stats_a", {}):
        # v2.12 rules: overtime from 10:00 (balance.json match.overtime), buildings that can be destroyed
        ot = load("balance")["match"]["overtime"]["start_s"]
        lost = [r[k]["buildings_lost"] for r in res for k in ("stats_a", "stats_b")]
        loser = [r["stats_b" if r["winner"] == 0 else "stats_a"]["buildings_lost"] for r in res if r["winner"] >= 0]
        out["overtime_share"] = round(sum(d >= ot for d in durs) / len(res), 3)
        out["buildings_lost_mean"] = round(statistics.mean(lost), 2)
        out["buildings_lost_loser"] = round(statistics.mean(loser), 2) if loser else 0
    facs = sorted({r["fa"] for r in res} | {r["fb"] for r in res}, key=FACTIONS.index)
    wins = {f: [0, 0] for f in facs}
    for i, fa in enumerate(facs):
        for fb in facs[i + 1:]:
            rs = [r for r in res if {r["fa"], r["fb"]} == {fa, fb}]
            if not rs:
                continue
            w = 0.0
            for r in rs:
                if r["winner"] == -1:
                    w += 0.5
                elif (r["fa"] if r["winner"] == 0 else r["fb"]) == fa:
                    w += 1
            out["pairs"][f"{fa} vs {fb}"] = {"winrate_first": round(w / len(rs), 3),
                                              "median_s": statistics.median(r["t"] / 1000 for r in rs)}
            wins[fa][0] += w
            wins[fa][1] += len(rs)
            wins[fb][0] += len(rs) - w
            wins[fb][1] += len(rs)
    for f in facs:
        if wins[f][1]:
            out["overall"][f] = round(wins[f][0] / wins[f][1], 3)
    styles = {}
    for r in res:
        if r["fa"] == r["fb"] or r["winner"] == -1:
            continue
        for side, key in ((0, "style_a"), (1, "style_b")):
            st = r[key]
            styles.setdefault(st, [0, 0])
            styles[st][1] += 1
            if r["winner"] == side:
                styles[st][0] += 1
    out["style_winrate"] = {k: round(v[0] / v[1], 3) for k, v in styles.items()}
    return out


def compare(a, b, tol=0.05):
    """Print differences between two summaries; return the number of checks outside tol."""
    bad = 0
    rows = []
    for k in sorted(set(a["end_reasons"]) | set(b["end_reasons"])):
        rows.append((f"end {k}", a["end_reasons"].get(k, 0), b["end_reasons"].get(k, 0), tol))
    for f in a["overall"]:
        rows.append((f"overall {f}", a["overall"][f], b["overall"][f], tol))
    for p in a["pairs"]:
        rows.append((f"pair {p}", a["pairs"][p]["winrate_first"], b["pairs"][p]["winrate_first"], 0.10))
    for st in a.get("style_winrate", {}):
        rows.append((f"style {st}", a["style_winrate"][st], b["style_winrate"].get(st, 0), tol))
    print(f"{'check':34} {'A':>7} {'B':>7} {'diff':>7}")
    for name, x, y, t in rows:
        flag = "" if abs(x - y) <= t else "  <-- outside ±%d" % round(t * 100)
        bad += bool(flag)
        print(f"{name:34} {x:7.3f} {y:7.3f} {x - y:+7.3f}{flag}")
    print(f"{'median duration s':34} {a['duration_median_s']:7.1f} {b['duration_median_s']:7.1f}")
    print(f"{'p90 duration s':34} {a['duration_p90_s']:7.1f} {b['duration_p90_s']:7.1f}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("table")
    t.add_argument("--runs", type=int, default=100)
    t.add_argument("--elites", action="store_true")
    t.add_argument("--tick", type=int, default=50)
    t.add_argument("--json")
    t.add_argument("--workers", type=int)
    t.add_argument("--mode", default="standin", choices=["standin", "full"])
    c = sub.add_parser("compare")
    c.add_argument("a")
    c.add_argument("b")
    a = ap.parse_args()
    if a.cmd == "table":
        tag = f"table_{a.mode}_{'elites' if a.elites else 'base'}_{a.tick}"
        res = run(table_jobs(a.runs, a.elites, a.tick, mode=a.mode), tag, a.workers)
        out = summarize(res)
        print(json.dumps(out, indent=2))
        if a.json:
            os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
            with open(a.json, "w", encoding="utf-8") as fh:
                json.dump(out, fh, indent=2)
    else:
        with open(a.a, encoding="utf-8") as fa, open(a.b, encoding="utf-8") as fb:
            sys.exit(1 if compare(json.load(fa), json.load(fb)) else 0)


if __name__ == "__main__":
    main()
