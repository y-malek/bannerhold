## The opponent Architect AI (GDD section 10). A port of the sim/lane_sim.py AI.
##
## It reads the match state and issues commands through match.command(), so
## its actions are logged and replays need no AI. It has its own random
## generator, separate from the gameplay generator.
extends RefCounted

#                     barracks  up    up_t    siege siege_t sanct sanct_t eco
const STYLES := {
	"balanced": [1000, 900, 150000, 800, 180000, 900, 100000, 600],
	"rush": [1000, 1100, 100000, 1000, 140000, 500, 160000, 0],
	# economy-first: Mints first from 2:30, but upgrades as early as rush (v2.7, GDD 15.4 #5)
	"greed": [900, 1100, 100000, 700, 220000, 500, 160000, 1300],
	# tests only (not in STYLE_ORDER): balanced timings with greed's Mint weight; the v2.6 greed
	"eco": [1000, 900, 150000, 800, 180000, 900, 100000, 1300],
	"greed_v26": [900, 800, 200000, 700, 220000, 700, 120000, 1300],
}
const STYLE_ORDER := ["balanced", "rush", "greed"]

var m                       # the match
var idx := 0
var rng
var style_name := ""
var style: Array
var w_line: Array = []
var wait := 0
var use_all_boons := false


## p_style: a STYLES key, "" for a random style, or a style array (tests only).
func _init(p_match, p_idx: int, p_rng, p_style = "") -> void:
	m = p_match
	idx = p_idx
	rng = p_rng
	if p_style is Array:
		style_name = "custom"
		style = []
		for v in p_style:
			style.append(int(v))
	else:
		style_name = p_style if p_style != "" else String(rng.pick(STYLE_ORDER))
		style = STYLES[style_name]
	for _i in m.sides[idx].f["lines"].size():
		w_line.append(rng.range_int(700, 1300))
	var ab = m.setup.get("ai_all_boons", [false, false])
	use_all_boons = bool(ab[idx]) if ab is Array else bool(ab)


func decide() -> void:
	var d = m.d
	var t: int = m.t
	var s = m.sides[idx]
	var enemy = m.sides[1 - idx]
	# 1. Hero buyouts
	if t >= d.hero_unlock and not s.barracks.is_empty():
		for hi in s.heroes.size():
			var h: Dictionary = s.heroes[hi]
			var req = s.f["hero_requires"].get(str(hi))
			if req == "sanctum" and s.sanctum == null:
				continue
			if h["state"] == "dead" and h["ready"] - t > d.buyout_min_wait and s.gold >= m.hero_cost(s, h):
				m.command(idx, "buyout", hi)
	# 2. Shrine
	if not s.shrine and s.favor >= d.favor["shrine_cost"]:
		m.command(idx, "shrine")
	# 2b. Crowd Boons
	if s.shrine:
		_boons(s, enemy)
	# 3. Wrathfall at the densest enemy cluster
	if not s.wrath_used and t >= m.heroes.side_int(s, "wrathfall_unlock_s", d.wrath["unlock"]):
		var xs := PackedInt64Array()
		var foes := []
		for u in enemy.units:
			if u.alive:
				xs.append(u.x)
				foes.append(u)
		var sorted_xs := xs.duplicate()
		sorted_xs.sort()
		var r: int = d.wrath["radius"]
		var best := 0
		var best_x := 0
		for u in foes:
			var n := sorted_xs.bsearch(u.x + r, false) - sorted_xs.bsearch(u.x - r, true)
			if n > best:
				best = n
				best_x = u.x
		if best >= d.wrath["min_targets"]:
			m.command(idx, "wrathfall", best_x)
	# 4. Hold the Gate under pressure, release as one wave
	var gx: int = d.gate_x
	var pressure := 0
	var intruders := 0
	for u in enemy.units:
		if u.alive:
			var lx: int = s.local(u.x)
			if lx < gx + 8000:
				pressure += 1
			if lx < gx + 4000:
				intruders += 1
	var outside := 0
	var inside := 0
	for u in s.units:
		if u.alive:
			if s.local(u.x) > gx:
				outside += 1
			else:
				inside += 1
	if not s.hold and s.gate.alive and pressure >= 6 and outside * 10 < pressure * 8:
		m.command(idx, "hold", 1)
	elif s.hold and (inside * 10 >= pressure * 13 or t - s.hold_since >= 30000 or not s.gate.alive):
		m.command(idx, "hold", 0)
	# 5. Reactive towers
	var tw_alive := 0
	for x in s.towers:
		if x.alive:
			tw_alive += 1
	var tw_cost: int = m.heroes.side_cost(s, "tower_cost", s.f["tower"]["cost"])
	if intruders >= 3 and tw_alive < m.heroes.side_int(s, "tower_slots", d.tower_slots) and s.gold >= tw_cost:
		m.command(idx, "tower")
		return
	# 6. Planned action
	_planned(s, enemy, t)


func _boons(s, enemy) -> void:
	var d = m.d
	var t: int = m.t
	var rl: Dictionary = d.boons["roaring_cheer"]
	var my_front := 0
	for u in s.units:
		if u.alive:
			my_front = maxi(my_front, s.local(u.x))
	var near := 0
	for u in enemy.units:
		if u.alive and absi(s.local(u.x) - my_front) < 8000:
			near += 1
	if s.favor >= rl["cost"] and t >= s.boon_ready["roaring_cheer"] and near >= 10:
		m.command(idx, "boon", "roaring_cheer")
		return
	if not use_all_boons:
		return
	# Iron Chant: a big fight while Roaring Cheer is on cooldown.
	var ic: Dictionary = d.boons["iron_chant"]
	if s.favor >= ic["cost"] and t >= s.boon_ready["iron_chant"] and near >= 12 and t >= s.rally_until:
		m.command(idx, "boon", "iron_chant")
		return
	# Healing Hymn: many hurt units.
	var hh: Dictionary = d.boons["healing_hymn"]
	if s.favor >= hh["cost"] and t >= s.boon_ready["healing_hymn"]:
		var missing := 0
		for u in s.units:
			if u.alive:
				missing += u.maxhp - u.hp
		if missing >= 3000000:
			m.command(idx, "boon", "healing_hymn")


func _planned(s, enemy, t: int) -> void:
	var d = m.d
	var f: Dictionary = s.f
	var b_w: int = style[0]
	var up_w: int = style[1]
	var up_t: int = style[2]
	var sg_w: int = style[3]
	var sg_t: int = style[4]
	var sc_w: int = style[5]
	var sc_t: int = style[6]
	var eco_w: int = style[7]
	var tiles_free: bool = s.tiles_used() < m.heroes.side_int(s, "build_tiles", d.build_tiles)
	var cands := []   # [score, cost, type, arg]
	var lines: Array = f["lines"]
	for i in lines.size():
		var line: Dictionary = lines[i]
		var n := 0
		var todo := -1
		for bi in s.barracks.size():
			var b: Dictionary = s.barracks[bi]
			if b["line"] == i:
				n += 1
				if not b["up"] and todo < 0:
					todo = bi
		if tiles_free:
			cands.append([b_w * w_line[i] / 1000 / (1 + n), m.heroes.side_cost(s, "t1_barracks_cost", line["cost"]), "barracks", i])
		if t >= up_t and t >= d.upgrade_unlock and todo >= 0:
			cands.append([up_w * w_line[i] / 1000 * 1100 / 1000, m.heroes.side_cost(s, "upgrade_cost", line["up_cost"]), "upgrade", todo])
	var stalled := false
	if enemy.gate.alive:
		for u in s.units:
			if u.alive and enemy.local(u.x) < d.gate_x + 3000:
				stalled = true
				break
	var nw: int = s.workshops.size()
	if tiles_free and nw < 2 and (t >= sg_t or (stalled and t >= 90000)):
		var w := sg_w * (2 if stalled and nw == 0 else 1)
		cands.append([w / (1 + nw), m.heroes.side_cost(s, "workshop_cost", f["workshop"]["cost"]), "workshop", null])
	if tiles_free and t >= sc_t and s.sanctum == null:
		cands.append([sc_w, f["sanctum"]["cost"], "sanctum", null])
	if (tiles_free or not d.mint_uses_tile) and eco_w > 0 and t >= d.mint_unlock and s.mints < m.heroes.side_int(s, "mint_max", d.mint_max):
		cands.append([eco_w / (1 + s.mints), d.mint_cost, "mint", null])
	if t >= d.armory_unlock:
		for k in d.armory_tracks:
			var lvl: int = s.armory[k]
			if lvl < d.armory_costs.size():
				var w := 900 if not tiles_free else 450
				cands.append([w / (1 + lvl), d.armory_costs[lvl], "armory", k])
	if s.elite != null and s.elite_hall == null and t >= d.elite_unlock:
		cands.append([b_w * 900 / 1000, s.elite["cost"], "elite", null])
	if cands.is_empty():
		return
	for c in cands:
		c[0] = c[0] * rng.range_int(850, 1150) / 1000
	cands.sort_custom(func(a, b): return a[0] > b[0])
	var pick: Array = cands[0]
	if s.gold < pick[1]:
		wait += 1
		if wait < 12:
			return
		pick = []
		for c in cands:
			if c[1] <= s.gold:
				pick = c
				break
		if pick.is_empty():
			return
	wait = 0
	m.command(idx, pick[2], pick[3])
