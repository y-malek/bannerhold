"""Sensitivity check: how much does a faction's win rate move per 10% power?"""
import json, os, sys, shutil, importlib
import lane_sim
fk = sys.argv[1]; k = float(sys.argv[2]); runs = int(sys.argv[3]) if len(sys.argv) > 3 else 30
path = lane_sim.DATA_PATH
backup = path + ".bak"
shutil.copy(path, backup)
try:
    D = json.load(open(path))
    for u in D["factions"][fk]["units"].values():
        u["hp"] = int(u["hp"] * k); u["dmg"] = round(u["dmg"] * k, 1)
    json.dump(D, open(path, "w"))
    importlib.reload(lane_sim)
    facs, res = lane_sim.table(runs, os.cpu_count())
    out = lane_sim.summarize(facs, res)
    print(fk, "x", k, out["overall"], "median", out["duration_median_s"])
finally:
    shutil.move(backup, path)
