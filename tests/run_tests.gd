## Core tests: random generator, data loading, determinism, replays, the v2.12 match rules.
##
##   godot --headless --path . --script res://tests/run_tests.gd
##
## Exit code 1 if any test fails.
extends SceneTree

const Match = preload("res://core/match.gd")
const Defs = preload("res://core/defs.gd")
const Rng = preload("res://core/rng.gd")

var failed := 0
var passed := 0


func check(cond: bool, name: String, detail := "") -> void:
	if cond:
		passed += 1
		print("PASS  ", name)
	else:
		failed += 1
		print("FAIL  ", name, "  ", detail)


func _init() -> void:
	test_rng()
	test_defs()
	test_conclave_patch()
	test_same_seed()
	test_replay()
	test_full_mode_replay()
	test_arena()
	test_tick_rates()
	test_commands()
	test_builder()
	test_repair()
	test_building_lost()
	test_units_raze()
	test_overtime()
	test_keep_only()
	print("\n%d passed, %d failed" % [passed, failed])
	quit(1 if failed > 0 else 0)


func test_rng() -> void:
	var a := Rng.new(12345)
	var b := Rng.new(12345)
	var same := true
	var in_range := true
	for i in 1000:
		var x := a.next_u32()
		same = same and x == b.next_u32()
		in_range = in_range and x >= 0 and x <= 0xFFFFFFFF
	check(same, "rng: same seed gives the same sequence")
	check(in_range, "rng: values stay in 32 bits")
	# Golden values: a change here breaks every saved replay.
	var g := Rng.new(1)
	var first := [g.next_u32(), g.next_u32(), g.next_u32()]
	print("      rng(1) first values: ", first)
	check(first == [2365030630, 1608050221, 2049801621], "rng: golden values for seed 1", str(first))
	var r := Rng.new(9)
	var ok := true
	for i in 1000:
		var v := r.range_int(-600, 600)
		ok = ok and v >= -600 and v <= 600
	check(ok, "rng: range_int stays inside bounds")


func test_defs() -> void:
	var d := Defs.new()
	check(d.factions.size() == 4, "defs: 4 factions")
	check(d.keep_tpl["hp"] == 4500000, "defs: Keep HP 4500 in fixed point", str(d.keep_tpl["hp"]))
	check(d.ward_k == 100000, "defs: Ward constant 100")
	check(d.matrix[d.atk_index["siege"]][d.armor_index["fortified"]] == 2000, "defs: Siege vs Fortified = 2.0")
	check(d.overtime_ms == 600000 and d.overtime_mult == 2500, "defs: overtime x2.5 from 10:00")
	check(d.sockets.size() == 16 and d.build_tiles == 14, "defs: 14 build tiles and 2 spare cells")
	check(d.content["skills"]["skills"].size() == 116, "defs: 116 skills loaded")


func test_conclave_patch() -> void:
	var d := Defs.new(["heavy_gates", "early_overtime"])
	check(d.gate_tpl["hp"] == 3750000, "conclave: Heavy Gates sets Gate HP 3750", str(d.gate_tpl["hp"]))
	check(d.overtime_ms == 540000, "conclave: Early Overtime starts overtime at 9:00", str(d.overtime_ms))
	var base := Defs.new()
	check(base.gate_tpl["hp"] == 3000000, "conclave: a patch does not leak into other matches")


func _run(setup: Dictionary) -> Match:
	var m := Match.new(setup)
	m.run()
	return m


func test_same_seed() -> void:
	var a := _run({"seed": 77, "factions": ["marrowkin", "brimhorn"]})
	var b := _run({"seed": 77, "factions": ["marrowkin", "brimhorn"]})
	check(a.result["checksum"] == b.result["checksum"], "determinism: same seed, same final checksum")
	check(a.checksums == b.checksums, "determinism: same checksum every second (%d)" % a.checksums.size())
	var c := _run({"seed": 78, "factions": ["marrowkin", "brimhorn"]})
	check(a.result["checksum"] != c.result["checksum"], "determinism: another seed gives another match")
	a.dispose()
	b.dispose()
	c.dispose()


func test_replay() -> void:
	for pair in [["sunmarch", "goldbanner", 5], ["goldbanner", "marrowkin", 11]]:
		var orig := _run({"seed": pair[2], "factions": [pair[0], pair[1]], "elites": ["", ""]})
		var log := orig.log.duplicate(true)
		var rep := _run({"seed": pair[2], "factions": [pair[0], pair[1]], "ai": [false, false], "replay": log})
		var name := "%s vs %s" % [pair[0], pair[1]]
		check(rep.result["checksum"] == orig.result["checksum"], "replay %s: same final checksum (%d commands)" % [name, log.size()])
		var first_diff := -1
		for i in mini(orig.checksums.size(), rep.checksums.size()):
			if orig.checksums[i] != rep.checksums[i]:
				first_diff = i
				break
		check(first_diff == -1 and orig.checksums.size() == rep.checksums.size(), "replay %s: same checksum every second" % name,
				"first difference at second %d" % first_diff)
		check(rep.result["winner"] == orig.result["winner"] and rep.result["t"] == orig.result["t"], "replay %s: same winner and time" % name)
		orig.dispose()
		rep.dispose()


## Full hero mode draws from the generator (dodge, blunders, Echo Rune); replays must still match.
func test_full_mode_replay() -> void:
	var heroes := [[{"class": "galeblade", "level": 20, "ascended": "whirlwind", "skills": ["wind_step", "riposte", "light_feet"], "temperament": "bloodthirsty", "relics": ["thorn_mail"]},
			{"class": "runebinder", "level": 20, "ascended": "rune_storm", "skills": ["echo_rune", "frost_lock"], "temperament": "strategist"}],
			[{"class": "lightmender", "level": 20, "ascended": "deep_mend", "skills": ["dawn_pulse", "rebirth"], "temperament": "frenzied"},
			{"legend": "borr_ashfist", "level": 20, "skills": ["unbroken", "last_bastion"]}]]
	var setup := {"seed": 21, "factions": ["sunmarch", "brimhorn"], "hero_mode": "full", "heroes": heroes}
	var orig := _run(setup.duplicate(true))
	var rs := setup.duplicate(true)
	rs["ai"] = [false, false]
	rs["replay"] = orig.log.duplicate(true)
	var rep := _run(rs)
	check(rep.checksums == orig.checksums and rep.result["checksum"] == orig.result["checksum"],
			"replay full hero mode: same checksum every second (%d commands)" % orig.log.size())
	orig.dispose()
	rep.dispose()


func test_arena() -> void:
	var spec := {"units": [["sunmarch", "squire", 2, 27.0], ["sunmarch", "bowman", 2, 24.0]], "hero_x": 25.0, "waves": 2, "wave_ms": 20000, "time_ms": 60000}
	var setup := {"seed": 4, "factions": ["brimhorn", "brimhorn"], "hero_mode": "full", "ai": [false, false],
			"heroes": [[{"class": "ironwall", "level": 10}], [{"class": "ironwall", "level": 10}]], "arena": spec}
	var a := _run(setup.duplicate(true))
	var b := _run(setup.duplicate(true))
	check(a.result["reason"].begins_with("arena") and a.result["margin"] == b.result["margin"], "arena: finishes and repeats exactly",
			"%s %s" % [a.result["reason"], a.result.get("margin")])
	a.dispose()
	b.dispose()


func test_tick_rates() -> void:
	var m := _run({"seed": 3, "factions": ["sunmarch", "brimhorn"], "tick_ms": 100})
	check(m.result != null and m.result["reason"] == "keep", "tick rate: a 10 Hz match ends with a Keep destroyed", str(m.result))
	m.dispose()


func test_commands() -> void:
	var m := Match.new({"seed": 1, "factions": ["sunmarch", "marrowkin"], "ai": [false, false]})
	check(not m.command(0, "mint"), "command: no Mint before 2:30")
	check(m.command(0, "barracks", 0), "command: build a barracks with starting gold")
	check(m.sides[0].gold == 250000, "command: barracks cost 150 gold", str(m.sides[0].gold))
	check(not m.command(0, "wrathfall", 30000), "command: no Wrathfall before 3:00")
	check(not m.command(0, "shrine"), "command: no Shrine without 100 Favor")
	m.dispose()


## Steps a match until cond(m) or max_ms of simulated time; returns the time it took (ms), -1 if never.
func _until(m: Match, cond: Callable, max_ms: int) -> int:
	var t0 := m.t
	while m.t - t0 < max_ms:
		if cond.call(m):
			return m.t - t0
		m.step()
	return -1


func test_builder() -> void:
	var m := Match.new({"seed": 1, "factions": ["sunmarch", "marrowkin"], "ai": [false, false]})
	var s = m.sides[0]
	check(s.local(s.bx) == 3500 and s.by == 0, "builder: starts on the path beside its Keep")
	check(m.command(0, "barracks", 0) and m.command(0, "barracks", 1), "builder: two barracks ordered")
	check(s.sockets[0] != null and s.barracks.is_empty() and s.blds.is_empty(), "builder: an order reserves the socket; nothing stands yet")
	var first := _until(m, func(x): return x.sides[0].barracks.size() >= 1, 20000)
	check(first >= 5000 and first <= 6500, "builder: walk plus 5 s to the first barracks", str(first))
	var b: Dictionary = s.barracks[0]
	check(b["ent"].hp == 1500000 and b["ent"].kind == Defs.Kind.BUILDING, "builder: a 150-gold barracks has 1500 HP", str(b["ent"].hp))
	var second := _until(m, func(x): return x.sides[0].barracks.size() >= 2, 20000)
	check(second >= 5000, "builder: one job at a time (second barracks %d ms later)" % second)
	m.command(0, "move", [30000, 0])
	_until(m, func(x): return x.sides[0].job == null and x.sides[0].jobs.is_empty(), 20000)
	var bl: int = s.local(s.bx)
	check(bl <= 10000 and bl >= 10000 - m.d.builder_reach, "builder: a move order stops at its Gate line (premises)", str(bl))
	for u in m.sides[1].units:
		check(false, "builder: not a unit")
	m.dispose()


func test_repair() -> void:
	var m := Match.new({"seed": 2, "factions": ["sunmarch", "marrowkin"], "ai": [false, false]})
	var s = m.sides[0]
	s.gate.hp -= 1000000
	check(not m.command(0, "repair", "keep"), "repair: a structure at full HP cannot be repaired")
	check(m.command(0, "repair", "gate"), "repair: order the builder to the damaged Gate")
	var walk := _until(m, func(x): return x.sides[0].repaired > 0, 10000)
	var gold0: int = s.gold
	var hp0: int = s.gate.hp
	for i in 20:
		m.step()
	var healed: int = s.gate.hp - hp0
	check(healed == 50000, "repair: 50 HP per second", str(healed))
	check(gold0 - s.gold == healed / 20, "repair: 1 gold per 20 HP", "%d gold for %d" % [gold0 - s.gold, healed])
	_until(m, func(x): return x.sides[0].job == null, 30000)
	check(s.gate.hp == s.gate.maxhp, "repair: stops at full HP (walk %d ms)" % walk)
	m.dispose()


func test_building_lost() -> void:
	var m := Match.new({"seed": 3, "factions": ["sunmarch", "marrowkin"], "ai": [false, false]})
	var s = m.sides[0]
	m.command(0, "barracks", [0, 5])
	_until(m, func(x): return x.sides[0].barracks.size() == 1, 20000)
	var e = s.barracks[0]["ent"]
	m.kill(e)
	check(s.barracks.is_empty() and s.sockets[5] == null and s.blds.is_empty(), "destroyed: the barracks stops spawning and frees its socket")
	check(s.stats["buildings_lost"] == 1, "destroyed: counted in buildings_lost")
	var before: int = s.gold
	_until(m, func(x): return x.t % 5000 == 0, 6000)
	m.step()
	_until(m, func(x): return x.t % 5000 == 0, 6000)
	check(s.gold - before <= 10000 * 2, "destroyed: no income from it (base income only)", str(s.gold - before))
	check(m.command(0, "barracks", [0, 5]), "destroyed: its socket can be built again")
	m.dispose()


func test_units_raze() -> void:
	var m := Match.new({"seed": 4, "factions": ["sunmarch", "marrowkin"], "ai": [false, false]})
	var b = m.sides[1]
	m.command(1, "barracks", [0, 2])    # local (6.0, +2.5): off the path, near the Gate (the v0.5.1 base grid)
	_until(m, func(x): return x.sides[1].barracks.size() == 1, 20000)
	var bld = b.barracks[0]["ent"]
	m.kill(b.gate)
	var a = m.sides[0]
	m.spawn(a, "sun_knight", 1, 60000 - 7000)   # inside the enemy premises, past its Gate line
	var knight = a.units[a.units.size() - 1]
	_until(m, func(x): return bld.hp < bld.maxhp, 15000)
	check(bld.hp < bld.maxhp, "raze: a troop attacks a building with no unit in reach")
	check(knight.y > 0, "raze: a melee troop leaves the path to reach it", str(knight.y))
	# siege targets structures first, even with an enemy unit in reach
	# targeting only: at the default unit damage (x3, 15.4 #18) the boneling can kill the trebuchet before its first shot
	var m2 := Match.new({"seed": 5, "factions": ["sunmarch", "marrowkin"], "ai": [false, false],
			"balance_patches": [{"path": "match.unit_damage_mult", "set": 1.0}]})
	m2.command(1, "barracks", [0, 7])   # local (6.0, +6.0), near the Gate
	_until(m2, func(x): return x.sides[1].barracks.size() == 1, 20000)
	var bld2 = m2.sides[1].barracks[0]["ent"]
	m2.kill(m2.sides[1].gate)
	m2.spawn(m2.sides[0], "trebuchet", 1, 60000 - 9000)
	m2.spawn(m2.sides[1], "boneling", 1, 9000)
	_until(m2, func(x): return bld2.hp < bld2.maxhp, 20000)
	check(bld2.hp < bld2.maxhp, "raze: siege hits the building before the unit next to it")
	m.dispose()
	m2.dispose()


func test_overtime() -> void:
	var m := Match.new({"seed": 6, "factions": ["sunmarch", "marrowkin"], "ai": [false, false]})
	var got := []
	for at in [599950, 659950, 719950]:
		m.t = at
		m.step()
		got.append(m.bell)
	check(got == [2500, 3000, 3500], "overtime: structures x2.5 at 10:00, x3.0 at 11:00, x3.5 at 12:00", str(got))
	m.dispose()


func test_keep_only() -> void:
	var ok := true
	var reasons := []
	for seed in [31, 32, 33]:
		var m := _run({"seed": seed, "factions": ["goldbanner", "brimhorn"], "tick_ms": 100, "hero_mode": "full",
				"heroes": [[{"class": "ironwall", "level": 10}, {"class": "nightfang", "level": 10}],
						[{"class": "ironwall", "level": 10}, {"class": "lightmender", "level": 10}]]})
		reasons.append(m.result["reason"])
		ok = ok and m.result["reason"] == "keep" and m.result["winner"] >= 0 and not m.result.has("points_a")
		m.dispose()
	check(ok, "victory: full-mode matches end only by a Keep kill", str(reasons))
