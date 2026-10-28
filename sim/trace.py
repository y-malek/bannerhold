"""Print a match timeline every N seconds (debug helper for lane_sim)."""
import sys
import lane_sim as L

fa, fb, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
every = float(sys.argv[4]) if len(sys.argv) > 4 else 20
m = L.Match(fa, fb, seed)
nxt = every
while m.result is None:
    m.t += L.DT
    for t0, mult in L.M["siege_bell"]:
        if m.t >= t0:
            m.bell = mult
    if m.t >= m.next_tick:
        m.next_tick += L.E["tick_s"]; m.econ_tick()
    if m.t >= m.next_ai:
        m.next_ai += 1
        for s in m.sides: m.ai(s)
    if m.t >= m.next_aura:
        m.next_aura += 1; m.auras()
    m.spawns(); m.flags(); m.act()
    if m.result is None: m.checks()
    if m.result is None and m.t >= L.M["length_s"]: m.verdict()
    if m.t >= nxt:
        nxt += every
        row = []
        for s in m.sides:
            fr = max((s.local(u.x) for u in s.units), default=0)
            ups = sum(1 for b in s.barracks if b["up"])
            row.append(f"{s.fk[:4]}({s.style_name[:3]}) g{s.gold:4.0f} n{s.last_net:4.1f} B{len(s.barracks)}/U{ups}/W{len(s.workshops)}/T{len([t for t in s.towers if t.alive])} u{len(s.units):2d} fr{fr:4.1f} gate{max(0,s.gate.hp):4.0f} keep{max(0,s.keep.hp):4.0f} H{''.join(h['state'][0] for h in s.heroes)} fav{s.favor:3.0f}")
        print(f"{m.t:4.0f}s | " + " | ".join(row))
print(m.result)
