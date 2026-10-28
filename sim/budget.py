"""Combat value per gold for every barracks line (Lanchester-style estimate).

value(unit) = sqrt(effective DPS x effective HP)
line value rate = units per spawn x value / spawn interval
Report: value rate per 100 gold invested. Use it to keep lines on one budget
before the lane simulation tunes the details.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "..", "data", "balance.json")))
A = D["damage_matrix"]["armor_types"]; MX = D["damage_matrix"]; K = D["ward_constant"]
UNIT_ARM = ["unarmored", "light", "medium", "heavy"]          # what a troop meets
ATKS = ["blade", "pierce", "arcane"]                           # what hits a troop
RANGED_EHP = 1.7

def value(u):
    out = sum(MX[u["atk"]][A.index(a)] for a in UNIT_ARM) / len(UNIT_ARM)
    dps = u["dmg"] / u["cd"] * out
    if u.get("splash_n", 1) > 1:
        dps *= 1 + 0.6 * (u["splash_n"] - 1) * 0.5
    if u.get("heal"):
        dps += u["heal"] / u["heal_cd"] * 0.8
    inc = sum(MX[t][A.index(u["armor"])] for t in ATKS) / len(ATKS)
    ehp = u["hp"] / (1 - u["ward"] / (u["ward"] + K)) / inc
    if u.get("death_aoe"):
        ehp *= 1.1
    if u["range"] >= 3:
        ehp *= RANGED_EHP    # ranged units take less focus fire
    return math.sqrt(dps * ehp)

def report():
    rows = []
    for fk, f in D["factions"].items():
        for ln in f["lines"]:
            u = f["units"][ln["unit"]]
            v1 = ln["count"] * value(u) / ln["spawn_s"]
            rows.append((fk, ln["id"], "T1", ln["cost"], v1, v1 / ln["cost"] * 100))
            if "up" in ln:
                up = ln["up"]
                v2 = up["count"] * value(f["units"][up["unit"]])
                if "extra" in up:
                    v2 += up["extra"]["count"] * value(f["units"][up["extra"]["unit"]])
                v2 /= ln["spawn_s"]
                tot = ln["cost"] + up["cost"]
                rows.append((fk, ln["id"], "T2", tot, v2, v2 / tot * 100))
            if "oath" in ln:
                o = ln["oath"]
                v2 = v1 * math.sqrt(o["hp_mult"] * o["dmg_mult"])
                tot = ln["cost"] + o["cost"]
                rows.append((fk, ln["id"], "Oath", tot, v2, v2 / tot * 100))
        w = f["workshop"]; u = f["units"][w["unit"]]
        rows.append((fk, w["id"], "siege", w["cost"], value(u) / w["spawn_s"], value(u) / w["spawn_s"] / w["cost"] * 100))
    print(f"{'faction':10s} {'line':20s} {'tier':5s} {'gold':>5s} {'value/s':>8s} {'per100g':>8s}")
    for r in rows:
        print(f"{r[0]:10s} {r[1]:20s} {r[2]:5s} {r[3]:5d} {r[4]:8.2f} {r[5]:8.2f}")


if __name__ == "__main__":
    report()
