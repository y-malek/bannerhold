## Core tests: random generator, data loading, determinism, replays.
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
	check(d.banner_win == 100, "defs: Banner wins at 100 points")
	check(d.content["skills"]["skills"].size() == 116, "defs: 116 skills loaded")


func test_conclave_patch() -> void:
	var d := Defs.new(["heavy_gates", "short_banner"])
	check(d.gate_tpl["hp"] == 3750000, "conclave: Heavy Gates sets Gate HP 3750", str(d.gate_tpl["hp"]))
	check(d.banner_win == 80, "conclave: Short Banner sets the win at 80 points", str(d.banner_win))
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
	check(m.result != null and m.t <= 600000, "tick rate: a 10 Hz match finishes", str(m.t))
	m.dispose()


func test_commands() -> void:
	var m := Match.new({"seed": 1, "factions": ["sunmarch", "marrowkin"], "ai": [false, false]})
	check(not m.command(0, "mint"), "command: no Mint before 2:30")
	check(m.command(0, "barracks", 0), "command: build a barracks with starting gold")
	check(m.sides[0].gold == 250000, "command: barracks cost 150 gold", str(m.sides[0].gold))
	check(not m.command(0, "wrathfall", 30000), "command: no Wrathfall before 3:00")
	check(not m.command(0, "shrine"), "command: no Shrine without 100 Favor")
	m.dispose()
