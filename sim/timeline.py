"""Average timing of key match events across many simulated matches."""
import statistics, sys, collections
import lane_sim as L

def run(fa, fb, seed):
    m = L.Match(fa, fb, seed)
    ev = {}
    income = {}
    while m.result is None:
        m.t += L.DT
        for t0, mult in L.M["siege_bell"]:
            if m.t >= t0:
                m.bell = mult
        if m.t >= m.next_tick:
            m.next_tick += L.E["tick_s"]; m.econ_tick()
            for mark in (60, 120, 180, 300, 420, 540):
                if abs(m.t - mark) < 0.01:
                    income[mark] = statistics.mean(s.last_net for s in m.sides)
        if m.t >= m.next_ai:
            m.next_ai += 1
            order = list(m.sides); m.rng.shuffle(order)
            for s in order: m.ai(s)
        if m.t >= m.next_aura:
            m.next_aura += 1; m.auras()
        m.spawns(); m.flags(); m.act()
        if m.result is None: m.checks()
        if m.result is None and m.t >= L.M["length_s"]: m.verdict()
        for s in m.sides:
            if any(b["up"] for b in s.barracks): ev.setdefault("first_upgrade", m.t)
            if s.workshops: ev.setdefault("first_siege_workshop", m.t)
            if s.shrine: ev.setdefault("first_shrine", m.t)
            if s.breached: ev.setdefault("first_breach", m.t)
            if s.sky_used: ev.setdefault("first_wrathfall", m.t)
            if not s.gate.alive: ev.setdefault("first_gate_down", m.t)
            if s.tiles_used() >= L.E["build_tiles"]: ev.setdefault("first_grid_full", m.t)
            if any(v > 0 for v in s.armory.values()): ev.setdefault("first_armory", m.t)
    return ev, income, m.result

facs = list(L.D["factions"])
EV = collections.defaultdict(list); INC = collections.defaultdict(list)
n = 0
for i in range(200):
    ev, inc, r = run(facs[i % 4], facs[(i // 4) % 4], 300000 + i)
    n += 1
    for k, v in ev.items(): EV[k].append(v)
    for k, v in inc.items(): INC[k].append(v)
print("event: median time (share of matches where it happened)")
for k, v in sorted(EV.items(), key=lambda kv: statistics.median(kv[1])):
    t = statistics.median(v)
    print(f"  {k:22s} {int(t // 60)}:{int(t % 60):02d}  ({len(v) / n:.0%})")
print("net income per 5 s tick (mean of both sides):")
for k in sorted(INC):
    print(f"  {k // 60}:{k % 60:02d}  {statistics.mean(INC[k]):5.1f}")
