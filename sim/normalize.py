"""Rescale unit HP and damage so every line sits on one gold budget.

Targets (combat value per 100 gold, see budget.py):
  Tier 1 line: 3.0    Tier 2 line (total investment): 2.7    Siege: 2.2
Scaling HP and damage by the same factor k scales value by k and keeps
time-to-kill ratios. Writes the result back to data/balance.json.
"""
import json, os
import budget as B

TARGET_T1, TARGET_T2, TARGET_SIEGE = 3.0, 2.7, 2.2
path = os.path.join(B.HERE, "..", "data", "balance.json")
D = json.load(open(path))

def scale(u, k):
    u["hp"] = int(round(u["hp"] * k / 5.0) * 5)
    u["dmg"] = round(u["dmg"] * k, 1)
    if u.get("heal"):
        u["heal"] = round(u["heal"] * k, 1)

for fk, f in D["factions"].items():
    U = f["units"]
    for ln in f["lines"]:
        u1 = U[ln["unit"]]
        v1 = ln["count"] * B.value(u1) / ln["spawn_s"]
        scale(u1, TARGET_T1 * ln["cost"] / 100 / v1)
        if "up" in ln:
            up = ln["up"]
            total = ln["cost"] + up["cost"]
            want = TARGET_T2 * total / 100 * ln["spawn_s"]
            extra = up["extra"]["count"] * B.value(U[up["extra"]["unit"]]) if "extra" in up else 0
            u2 = U[up["unit"]]
            have = up["count"] * B.value(u2)
            scale(u2, (want - extra) / have)
    w = f["workshop"]
    us = U[w["unit"]]
    scale(us, TARGET_SIEGE * w["cost"] / 100 * w["spawn_s"] / B.value(us))

D["factions"]["goldbanner"]["lines"] = [dict(ln, oath={"cost": 90, "hp_mult": 1.4, "dmg_mult": 1.3})
                                       for ln in D["factions"]["goldbanner"]["lines"]]
json.dump(D, open(path, "w"), indent=2)
print("normalized")
