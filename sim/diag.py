"""Damage dealt and units spawned per unit type, summed over N matches."""
import sys, collections
import lane_sim as L
fa, fb, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
dmg = collections.Counter(); spw = collections.Counter(); wins = collections.Counter()
for seed in range(n):
    m = L.Match(fa, fb, 500 + seed)
    r = m.run()
    wins[r["winner"]] += 1
    for (side, name), v in m.dmg_by.items():
        dmg[(m.sides[side].fk, name)] += v / n
    for (side, name), v in m.spawned.items():
        spw[(m.sides[side].fk, name)] += v / n
print("wins", dict(wins))
for k, v in sorted(dmg.items(), key=lambda kv: (kv[0][0], -kv[1])):
    print(f"{k[0]:9s} {k[1]:15s} dmg/match {v:8.0f}  spawned {spw.get(k, 0):5.1f}  dmg/unit {v / max(1, spw.get(k, 1)):6.0f}")
