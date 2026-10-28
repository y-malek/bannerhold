"""Per-elite win rate and Elite Hall build rate (elite mode)."""
import sys, collections
import lane_sim as L
from multiprocessing import Pool

def run(args):
    fa, fb, seed = args
    m = L.Match(fa, fb, seed, elites=True)
    r = m.run()
    return (m.sides[0].fk, m.sides[0].elite["unit"], m.sides[0].elite_hall is not None,
            m.sides[1].fk, m.sides[1].elite["unit"], m.sides[1].elite_hall is not None, r["winner"])

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1600
    facs = list(L.D["factions"])
    jobs = [(facs[i % 4], facs[(i // 4) % 4], 800000 + i) for i in range(n)]
    with Pool(4) as p:
        res = p.map(run, jobs)
    stat = collections.defaultdict(lambda: [0, 0, 0])
    for fa, ea, ba, fb, eb, bb, w in res:
        if fa == fb or w == -1:
            continue
        for side, (f, e, b) in enumerate(((fa, ea, ba), (fb, eb, bb))):
            stat[(f, e)][0] += (w == side); stat[(f, e)][1] += 1; stat[(f, e)][2] += b
    for k in sorted(stat):
        w, t, b = stat[k]
        print(f"{k[0]:10s} {k[1]:16s} winrate {w / t:.3f}  hall built {b / t:.0%}  n={t}")
