"""Tune per-faction troop power until win rates converge near 50%.

Each round: run the matchup table, then scale every troop and siege unit of a
faction (HP and damage together) by (0.5 / winrate) ** ALPHA. Heroes, towers
and economy stay fixed. Writes the tuned stats back to data/balance.json and
records the applied factors under "tuning".
"""
import json, os, sys
import importlib
import lane_sim

ALPHA = float(os.environ.get("ALPHA", "0.35"))
ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 6
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 30
path = lane_sim.DATA_PATH

for rnd in range(ROUNDS):
    importlib.reload(lane_sim)
    facs, res = lane_sim.table(RUNS, os.cpu_count() or 2)
    out = lane_sim.summarize(facs, res)
    print(f"round {rnd}: overall {out['overall']} median {out['duration_median_s']:.0f}s p90 {out['duration_p90_s']:.0f}s reasons {out['end_reasons']}")
    D = json.load(open(path))
    tun = D.setdefault("tuning", {})
    for fk, wr in out["overall"].items():
        wr = min(max(wr, 0.05), 0.95)
        k = (0.5 / wr) ** ALPHA
        k = min(max(k, 0.90), 1.12)
        tun[fk] = round(tun.get(fk, 1.0) * k, 4)
        for u in D["factions"][fk]["units"].values():
            u["hp"] = int(round(u["hp"] * k))
            u["dmg"] = round(u["dmg"] * k, 1)
            if u.get("heal"):
                u["heal"] = round(u["heal"] * k, 1)
    json.dump(D, open(path, "w"), indent=2)
print("tuning factors:", json.load(open(path))["tuning"])
