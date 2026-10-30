## Loads the data files and compiles balance.json into fixed-point tables.
##
## Fixed point: distances, HP, damage, gold, Favor and Supply are ints × 1000
## ("milli"). Times are milliseconds. Multipliers and fractions are per-mille
## (1000 = ×1.0). A Defs object is read-only during a match.
extends RefCounted

const FX := 1000
const DATA_DIR := "res://data/"
const CONTENT_FILES := ["skills", "heroes", "temperaments", "relics", "edicts", "contracts", "conclave_rules", "career"]

enum Kind { TROOP, SIEGE, HERO, TOWER, GATE, KEEP }
const KIND_BY_NAME := {"troop": Kind.TROOP, "siege": Kind.SIEGE, "hero": Kind.HERO,
		"tower": Kind.TOWER, "gate": Kind.GATE, "keep": Kind.KEEP}

static var _file_cache := {}

var raw: Dictionary            # balance.json after Conclave patches
var content := {}              # file name -> parsed JSON
var conclave_rules: Array = []
var armor_names: Array = []
var atk_names: Array = []
var armor_index := {}
var atk_index := {}
var matrix: Array = []         # [atk][armor] per-mille
var ward_k := 0

# match
var length_ms := 0
var muster_ms := 0
var lane := 0
var mid := 0
var keep_x := 0
var gate_x := 0
var spawn_x := 0
var tower_x: Array = []
var siege_bell: Array = []     # [[ms, per-mille]]
var keep_tpl: Dictionary
var gate_tpl: Dictionary
var home_reach := 0
var home_reduction := 0
var home_until := 0
var gate_breakers := {}        # Kind -> true
var gate_troop_mult := 0
var frontage := 0
var muster_min := 0
var muster_mult := 0
var muster_until := 0
var unit_cap := 0
var final_charge: Array = []   # [{start, dmg, spawn, cap}]
var banner_radius := 0
var banner_points := 0
var banner_win := 0
var banner_structure_points := 0
var banner_keep_margin := 0
var banner_holder_bonus := 0
var death_burst_max := 0
var breach_supply := 0
var breach_late: Array = []    # [[ms, milli supply]]
var breach_keep_mult := 0
var rot_heal_cut := 0
var wrath := {}
var favor := {}
var boons := {}
var horns := {}
var stun_repeat_window := 0
var stun_repeat_mult := 0
var dodge_cap := 0
var miss_cap := 0

# economy
var start_gold := 0
var econ_tick_ms := 0
var base_income := 0
var income_rate := {}
var tax_brackets: Array = []   # [[hi milli, tax per-mille]]
var build_tiles := 0
var tower_slots := 0
var armory_unlock := 0
var armory_costs: Array = []
var armory_tracks := {}        # name -> per_level (milli)
var mint_cost := 0
var mint_max := 0
var mint_unlock := 0
var mint_uses_tile := true
var mint_taxed := true
var elite_unlock := 0
var upgrade_unlock := 0         # Tier 2 upgrades and Contracts

# heroes (match rules)
var hero_unlock := 0
var hero_bounty := 0
var hero_types := {}           # stand-in templates
var free_return := 0
var free_return_per_death := 0
var buyout_ticks := 0
var buyout_step := 0
var buyout_min_wait := 0

# factions
var factions := {}             # key -> compiled faction


static func fx(v) -> int:
	return roundi(float(v) * FX)


static func load_json(name: String) -> Dictionary:
	if _file_cache.has(name):
		return _file_cache[name]
	var text := FileAccess.get_file_as_string(DATA_DIR + name + ".json")
	var parsed = JSON.parse_string(text)
	assert(parsed is Dictionary, "cannot parse data/%s.json" % name)
	_file_cache[name] = parsed
	return parsed


## rules: Conclave rule ids to apply to balance.json for this match.
## patches: tuning runs only (tools/experiments.py), same format as Conclave rule patches,
## applied to balance.json after the rules.
func _init(rules: Array = [], patches: Array = []) -> void:
	conclave_rules = rules.duplicate()
	raw = load_json("balance").duplicate(true)
	for name in CONTENT_FILES:
		content[name] = load_json(name)
	for rid in rules:
		_apply_rule(rid)
	for p in patches:
		_apply_patch(p)
	_compile()


func _apply_rule(rid: String) -> void:
	var rule: Dictionary = content["conclave_rules"]["rules"][rid]
	for p in rule["patches"]:
		_apply_patch(p)


## A path part that names an array element is its index ("factions.goldbanner.lines.0.oath.cost").
func _apply_patch(p: Dictionary) -> void:
	var parts: PackedStringArray = String(p["path"]).split(".")
	var obj = raw
	for i in parts.size() - 1:
		obj = obj[int(parts[i])] if obj is Array else obj[parts[i]]
	var key = int(parts[parts.size() - 1]) if obj is Array else parts[parts.size() - 1]
	if p.has("set"):
		obj[key] = p["set"]
	elif p.has("add"):
		obj[key] = obj[key] + p["add"]
	else:
		obj[key] = obj[key] * p["mult"]


func _compile() -> void:
	var dm: Dictionary = raw["damage_matrix"]
	armor_names = dm["armor_types"]
	for i in armor_names.size():
		armor_index[armor_names[i]] = i
	for k in dm:
		if k == "armor_types":
			continue
		atk_index[k] = atk_names.size()
		atk_names.append(k)
		var row := []
		for v in dm[k]:
			row.append(fx(v))
		matrix.append(row)
	ward_k = fx(raw["ward_constant"])

	var m: Dictionary = raw["match"]
	length_ms = fx(m["length_s"])
	muster_ms = fx(m["muster_s"])
	lane = fx(m["lane_tiles"])
	mid = lane / 2
	keep_x = fx(m["keep_x"])
	gate_x = fx(m["gate_x"])
	spawn_x = fx(m["spawn_x"])
	for v in m["tower_x"]:
		tower_x.append(fx(v))
	for step in m["siege_bell"]:
		siege_bell.append([fx(step[0]), fx(step[1])])
	keep_tpl = unit_template(m["keep"], "keep", "keep")
	gate_tpl = unit_template(m["gate"], "gate", "gate")
	home_reach = fx(m["home_ground"]["reach"])
	home_reduction = fx(m["home_ground"]["reduction"])
	home_until = fx(m["home_ground"]["until_s"])
	for k in m["gate_breakers"]:
		gate_breakers[KIND_BY_NAME[k]] = true
	gate_troop_mult = fx(m["gate_troop_mult"])
	frontage = int(m["frontage"])
	muster_min = int(m["muster_bell"]["min_enemies"])
	muster_mult = fx(m["muster_bell"]["spawn_mult"])
	muster_until = fx(m["muster_bell"]["until_s"])
	unit_cap = fx(m["unit_cap"])
	for st in m["final_charge"]:
		final_charge.append({"start": fx(st["start_s"]), "dmg": fx(st["dmg_mult"]),
				"spawn": fx(st["spawn_mult"]), "cap": fx(st["cap_bonus"])})
	var bn: Dictionary = m["banner"]
	banner_radius = fx(bn["radius"])
	banner_points = int(bn["points_per_tick"])
	banner_win = int(bn["win_points"])
	banner_structure_points = int(bn["structure_points"])
	banner_keep_margin = fx(bn["keep_margin"])
	banner_holder_bonus = fx(bn["holder_dmg_bonus"])
	death_burst_max = int(m["death_burst_max_targets"])
	breach_supply = fx(m["breach"]["supply"])
	for step in m["breach"].get("late", []):
		breach_late.append([fx(step[0]), fx(step[1])])
	breach_keep_mult = fx(m["breach"]["keep_damage_mult"])
	rot_heal_cut = fx(m["rot_heal_cut"])
	var w: Dictionary = m["wrathfall"]
	wrath = {"unlock": fx(w["unlock_s"]), "troop_dmg": fx(w["troop_dmg"]), "troop_pct": fx(w["troop_pct"]),
			"hero_pct": fx(w["hero_pct"]), "radius": fx(w["radius"]), "min_targets": int(w["min_targets"])}
	var fv: Dictionary = m["favor"]
	favor = {"troop_kill": fx(fv["troop_kill"]), "hero_kill": fx(fv["hero_kill"]),
			"structure_kill": fx(fv["structure_kill"]), "control": fx(fv["control_per_tick"]),
			"shrine_cost": fx(fv["shrine_cost"])}
	for b in ["roaring_cheer", "healing_hymn", "iron_chant"]:
		var spec: Dictionary = fv[b]
		var c := {}
		for k in spec:
			c[k] = spec[k] if spec[k] is bool else fx(spec[k])
		boons[b] = c
	var hn: Dictionary = m["captains_horns"]
	horns = {"count": int(hn["count"]), "unlock": fx(hn["unlock_s"]), "cooldown": fx(hn["shared_cooldown_s"]),
			"retreat": {"move": fx(hn["horns"]["retreat_horn"]["move_speed_add"]), "duration": fx(hn["horns"]["retreat_horn"]["duration_s"])},
			"charge": {"atk_speed": fx(hn["horns"]["charge_horn"]["attack_speed_add"]), "duration": fx(hn["horns"]["charge_horn"]["duration_s"])},
			"focus": {"duration": fx(hn["horns"]["focus_horn"]["duration_s"])}}
	stun_repeat_window = fx(m["stun_repeat"]["window_s"])
	stun_repeat_mult = fx(m["stun_repeat"]["duration_mult"])
	dodge_cap = fx(m["dodge_cap"])
	miss_cap = fx(m["miss_chance_cap"])

	var e: Dictionary = raw["economy"]
	start_gold = fx(e["start_gold"])
	econ_tick_ms = fx(e["tick_s"])
	base_income = fx(e["base_income"])
	for k in e["income_rate"]:
		income_rate[k] = fx(e["income_rate"][k])
	for b in e["tax_brackets"]:
		tax_brackets.append([fx(b[0]), fx(b[1])])
	build_tiles = int(e["build_tiles"])
	tower_slots = int(e["tower_slots"])
	armory_unlock = fx(e["armory"]["unlock_s"])
	for c in e["armory"]["costs"]:
		armory_costs.append(fx(c))
	for k in e["armory"]["tracks"]:
		armory_tracks[k] = fx(e["armory"]["tracks"][k]["per_level"])
	mint_cost = fx(e["mint"]["cost"])
	mint_max = int(e["mint"]["max"])
	mint_unlock = fx(e["mint"]["unlock_s"])
	mint_uses_tile = bool(e["mint"].get("uses_build_tile", true))
	mint_taxed = bool(e["mint"].get("taxed", true))
	elite_unlock = fx(e["elite_hall"]["unlock_s"])
	upgrade_unlock = fx(e.get("upgrade_unlock_s", 0))

	var h: Dictionary = raw["heroes"]
	hero_unlock = fx(h["unlock_s"])
	hero_bounty = fx(h["kill_bounty"])
	for k in h["types"]:
		var tpl := unit_template(h["types"][k], k, "hero")
		tpl["buyout_min"] = fx(h["types"][k]["buyout_min"])
		tpl["sim_skill"] = _compile_sim_skill(h["types"][k]["skill"])
		hero_types[k] = tpl
	free_return = fx(h["free_return_s"])
	free_return_per_death = fx(h["free_return_per_death_s"])
	buyout_ticks = int(h["buyout_income_ticks"])
	buyout_step = fx(h["buyout_death_step"])
	buyout_min_wait = fx(h["buyout_min_wait_s"])

	for fk in raw["factions"]:
		factions[fk] = _compile_faction(fk, raw["factions"][fk])


func _compile_sim_skill(s: Dictionary) -> Dictionary:
	var out := {"type": s["type"]}
	for k in s:
		if k != "type":
			out[k] = fx(s[k])
	return out


## One unit, tower, gate, keep or hero stand-in in fixed point.
func unit_template(st: Dictionary, name: String, kind_name := "") -> Dictionary:
	var kind_s: String = kind_name if kind_name != "" else String(st.get("kind", "troop"))
	var kind: int = KIND_BY_NAME[kind_s]
	var default_supply := 2.0 if kind_s in ["siege", "hero"] else 1.0
	return {
		"name": name, "kind": kind,
		"hp": fx(st["hp"]), "arm": armor_index[st["armor"]], "ward": fx(st.get("ward", 0)),
		"atk": atk_index[st["atk"]], "dmg": fx(st["dmg"]), "cd": fx(st["cd"]), "range": fx(st["range"]),
		"speed": fx(st.get("speed", 0.0)), "bounty": fx(st.get("bounty", 0)),
		"splash_r": fx(st.get("splash_r", 0.0)), "splash_n": int(st.get("splash_n", 1)),
		"heal": fx(st.get("heal", 0)), "heal_cd": fx(st.get("heal_cd", 0)),
		"death_aoe": fx(st.get("death_aoe", 0)), "death_r": fx(st.get("death_radius", 0)),
		"raise_unit": String(st.get("raise_on_kill", "")), "raise_cd": fx(st.get("raise_cd", 0)),
		"rot": float(st.get("rot", 0.0)) > 0.0, "rot_s": fx(st.get("rot_s", 0.0)),
		"supply": fx(st.get("supply", default_supply)),
		"heavy": st["armor"] == "heavy",
	}


func _compile_faction(fk: String, f: Dictionary) -> Dictionary:
	var units := {}
	for k in f["units"]:
		units[k] = unit_template(f["units"][k], k)
	var lines := []
	for ln in f["lines"]:
		var c := {"id": ln["id"], "cost": fx(ln["cost"]), "spawn": fx(ln["spawn_s"]), "count": int(ln["count"]), "unit": ln["unit"]}
		if ln.has("up"):
			var up: Dictionary = ln["up"]
			c["up"] = {"cost": fx(up["cost"]), "unit": up["unit"], "count": int(up["count"])}
			if up.has("extra"):
				c["up"]["extra"] = {"unit": up["extra"]["unit"], "count": int(up["extra"]["count"])}
			c["up_cost"] = fx(up["cost"])
		else:
			var oath: Dictionary = ln["oath"]
			c["oath"] = {"cost": fx(oath["cost"]), "hp": fx(oath["hp_mult"]), "dmg": fx(oath["dmg_mult"])}
			c["up_cost"] = fx(oath["cost"])
		lines.append(c)
	var elites := []
	for el in f["elites"]:
		elites.append({"id": el["id"], "name": el["name"], "cost": fx(el["cost"]), "spawn": fx(el["spawn_s"]),
				"count": int(el["count"]), "unit": el["unit"]})
	var tw: Dictionary = unit_template(f["tower"], f["tower"]["id"], "tower")
	tw["cost"] = fx(f["tower"]["cost"])
	return {
		"key": fk, "name": f["name"], "heroes": f["heroes"], "units": units, "lines": lines, "elites": elites,
		"workshop": {"id": f["workshop"]["id"], "cost": fx(f["workshop"]["cost"]), "spawn": fx(f["workshop"]["spawn_s"]),
				"count": int(f["workshop"]["count"]), "unit": f["workshop"]["unit"]},
		"tower": tw,
		"sanctum": _fx_dict(f["sanctum"], ["id", "type", "targets"]),
		"shrine": _fx_dict(f["shrine"], ["id", "type", "extra_unit", "threshold", "every_n", "free_respawn"]),
		"passive": _fx_dict(f["passive"], ["type", "name", "raise_unit", "threshold", "raise_count", "min_allies", "banner_min_troops"]),
		"hero_requires": f.get("hero_requires", {}),
	}


## Copy a dict, converting numbers to fixed point except the keys in keep_raw (ints and strings).
func _fx_dict(d: Dictionary, keep_raw: Array) -> Dictionary:
	var out := {}
	for k in d:
		var v = d[k]
		if k in keep_raw:
			out[k] = int(v) if (v is float or v is int) else v
		elif v is float or v is int:
			out[k] = fx(v)
		else:
			out[k] = v
	return out
