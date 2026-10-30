## One hero for one match: stats, skills and modifiers built from the data files.
##
## spec keys: class (or legend), level, skills [pool ids in pick order],
## ascended (id, from level 20), temperament, relics [ids], affinities {stat: name},
## blunder_mult (birth variance, default 1.0), home (faction key the guild flies).
## Tuning only: hp_mult, dmg_mult, legend_birth, legend_home, legend_affinities, legend_temperament, patches [modify_skill-style edits].
extends RefCounted

const Defs = preload("res://core/defs.gd")

const PERCENT_STATS := {"damage": true, "damage_taken": true, "attack_speed": true, "move_speed": true,
		"max_hp": true, "healing_done": true, "cooldown": true, "cc_duration_taken": true}
const FLAT_STATS := {"ward": true, "range": true, "heal_range": true, "dodge": true, "regen_hp_per_s": true, "blunder_chance": true}
const EVENT_TRIGGERS := ["on_hit", "every_n_hits", "on_kill", "on_skill", "on_skill_end", "on_heal",
		"every_n_heals", "on_dodge", "on_hp_below", "on_lethal_damage", "on_death", "on_ally_hero_death"]

var key := ""                # class id
var legend := ""
var level := 1
var role := ""
var temperament := "steady"
var relic_ids: Array = []
var stats := {}              # vit, mgt, wrd, hst (floats)
var tpl: Dictionary          # unit template (defs.unit_template format)
var dmg_mult := 1000         # MGT
var heal_mult := 1000        # 0.5 + MGT / 200, or a heal_scaling passive
var cdr := 0                 # cooldown reduction from HST (per-mille)
var move_mult := 1000
var blunder := 0             # per-mille per decision
var behavior: Dictionary     # blunder behavior
var base := {}               # unconditional adds per stat (per-mille, or fixed point for flat stats)
var base_mult := {}          # unconditional multipliers per stat
var cond := {}               # stat -> [{add, when, source}]
var auras: Array = []        # {radius, applies_to, stat, add}
var cd_skills: Array = []    # runtime records with cooldown triggers
var events := {}             # trigger type -> [records]
var hooks := {}              # skill id -> [repeat_skill effects]
var flags := {}              # structures_target_last, supply_banner, overheal, reflect, bounty_mult, enemy_taken, attack_type
var heal_reach := 0           # longest range of a cooldown heal on the most injured ally (0 = not a healer)
var errors: Array = []


static func build(d: Defs, spec: Dictionary, faction: String):
	var hs = new()
	hs._build(d, spec, faction)
	return hs


func _build(d: Defs, spec: Dictionary, faction: String) -> void:
	var H: Dictionary = d.content["heroes"]
	var by_id := {}
	for s in d.content["skills"]["skills"]:
		by_id[s["id"]] = s
	legend = String(spec.get("legend", ""))
	var lg: Dictionary = H["legends"].get(legend, {})
	key = String(lg.get("class", spec.get("class", "")))
	var cls: Dictionary = H["classes"][key]
	level = int(spec.get("level", 10))
	role = cls["role"]
	temperament = String(spec.get("legend_temperament", lg.get("temperament", spec.get("temperament", "steady"))))
	relic_ids = spec.get("relics", [])
	var affs: Dictionary = spec.get("legend_affinities", lg.get("affinities", spec.get("affinities", {})))
	var amult: Dictionary = H["affinities"]["multipliers"]
	for st in ["vit", "mgt", "wrd", "hst"]:
		var a := float(amult[String(affs.get(st, "normal"))])
		var v := float(cls["stats_l1"][st]) + (level - 1) * float(cls["growth_per_level"][st]) * a
		if legend != "":
			# spec can override the bonuses for tuning runs (tools/experiments.py)
			v *= 1.0 + float(spec.get("legend_birth", H["legend_rules"]["birth_stat_bonus"]))
			if faction == lg["home"]:
				v *= 1.0 + float(spec.get("legend_home", H["legend_rules"]["home_house_bonus"]))
		stats[st] = v
	# Calibration: scale HP and damage (power = HP × damage).
	stats["vit"] *= float(spec.get("hp_mult", 1.0))
	stats["mgt"] *= float(spec.get("dmg_mult", 1.0))
	var vit: float = stats["vit"]
	var mgt: float = stats["mgt"]
	var hst: float = stats["hst"]
	dmg_mult = roundi(mgt / 100.0 * 1000)
	heal_mult = roundi((0.5 + mgt / 200.0) * 1000)
	cdr = roundi(clampf((hst - 100.0) / (hst + 200.0), 0.0, 0.40) * 1000)
	move_mult = roundi((1.0 + clampf((hst - 100.0) / 1000.0, 0.0, 0.25)) * 1000)
	var atk: Dictionary = cls["attack"]
	tpl = d.unit_template({"hp": 10.0 * vit, "armor": cls["armor"], "ward": stats["wrd"], "atk": atk["atk"],
			"dmg": atk["dmg"], "cd": atk["cd"], "range": atk["range"], "speed": float(cls["speed"]) * move_mult / 1000.0},
			key, "hero")
	tpl["buyout_min"] = Defs.fx(H["roles"][role]["buyout_min"])
	var temp: Dictionary = d.content["temperaments"]["temperaments"][temperament]
	blunder = roundi(float(temp["blunder"]) * float(spec.get("blunder_mult", 1.0)) * 1000)
	behavior = temp["behavior"]

	# Skills: signature (+ rank, + Ascended), passive, pool picks in order, Legend skill.
	var prog: Dictionary = H["progression"]
	var sig: Dictionary = by_id[cls["signature"]].duplicate(true)
	var records := {}
	var asc_id := String(spec.get("ascended", ""))
	var picks: Array = spec.get("skills", [])
	if picks.size() > level / int(prog["skill_pick_every_levels"]):
		errors.append("%s: %d picks at level %d" % [key, picks.size(), level])
	var rank_mult := 1.0
	for r in prog["signature_ranks"]:
		if level >= int(r["level"]) and r.has("effect_mult"):
			rank_mult = float(r["effect_mult"])
	_scale_rank(sig["effects"], rank_mult)
	records[sig["id"]] = sig
	var passive: Dictionary = by_id[cls["passive"]].duplicate(true)
	records[passive["id"]] = passive
	var order := []
	if asc_id != "" and level >= 20:
		if not (asc_id in cls["ascended"]):
			errors.append("%s is not an Ascended skill of %s" % [asc_id, key])
		else:
			order.append(by_id[asc_id].duplicate(true))
	for pid in picks:
		if not (pid in cls["pool"]):
			errors.append("%s is not in the %s pool" % [pid, key])
			continue
		order.append(by_id[pid].duplicate(true))
	if legend != "":
		order.append(by_id[lg["skill"]].duplicate(true))
	for sk in order:
		var rest := []
		for e in sk["effects"]:
			if e["type"] == "modify_skill":
				if records.has(e["skill"]):
					_patch(records[e["skill"]], e)
			else:
				rest.append(e)
		sk["effects"] = rest
		if not rest.is_empty():
			records[sk["id"]] = sk
	# Tuning runs (tools/experiments.py) can patch skills like modify_skill does.
	for e in spec.get("patches", []):
		if records.has(e["skill"]):
			_patch(records[e["skill"]], e)
	for rid in records:
		_add_record(records[rid])
	for b in temp["bonus"]:
		_add_modifier(b, "")
	for rid in relic_ids:
		var rel: Dictionary = d.content["relics"]["relics"][rid].duplicate(true)
		rel["id"] = rid
		if not rel.has("trigger"):
			rel["trigger"] = {"type": "passive"}
		_add_record(rel)


## Signature Rank 2: scale damage, heal, mark and taunt numbers.
func _scale_rank(effects: Array, mult: float) -> void:
	if mult == 1.0:
		return
	for e in effects:
		match String(e["type"]):
			"damage", "heal":
				for k in ["amount", "pct_max_hp"]:
					if e.has(k):
						e[k] = float(e[k]) * mult
			"mark":
				e["damage_taken_add"] = float(e["damage_taken_add"]) * mult
			"taunt":
				e["duration_s"] = float(e["duration_s"]) * mult
			"channel", "repeat":
				_scale_rank(e["effects"], mult)
			"cycle":
				for st in e["steps"]:
					_scale_rank(st["effects"], mult)


func _patch(target: Dictionary, e: Dictionary) -> void:
	var parts: PackedStringArray = String(e["path"]).split(".")
	var cur = target
	for i in parts.size() - 1:
		var p := parts[i]
		if cur is Array:
			if not p.is_valid_int() or int(p) >= cur.size():
				return
			cur = cur[int(p)]
		elif cur is Dictionary and cur.has(p):
			cur = cur[p]
		else:
			return
	var last := parts[parts.size() - 1]
	if cur is Array:
		if not last.is_valid_int() or int(last) >= cur.size():
			return
	elif not (cur is Dictionary and cur.has(last)):
		return
	var old = cur[int(last)] if cur is Array else cur[last]
	var nv
	if e.has("set"):
		nv = e["set"]
	elif e.has("add"):
		nv = old + e["add"] if not (old is Array) else old + e["add"]
	else:
		nv = old * e["mult"]
	if cur is Array:
		cur[int(last)] = nv
	else:
		cur[last] = nv


func _add_record(sk: Dictionary) -> void:
	var trig: Dictionary = sk["trigger"]
	var tt := String(trig["type"])
	var rec := {"id": sk["id"], "trigger": trig, "target": sk.get("target", {}), "effects": sk["effects"],
			"timer": 0, "count": 0, "used_life": false, "used_match": false, "last_targets": [], "cycle_idx": 0, "cycle_n": 0}
	if tt == "passive":
		for e in sk["effects"]:
			_add_passive(e, sk["id"])
	elif tt == "cooldown":
		cd_skills.append(rec)
		var tg = sk.get("target", {})
		if tg is Dictionary and tg.get("type", "") == "lowest_hp_pct_ally":
			heal_reach = maxi(heal_reach, Defs.fx(tg["range"]))
	elif tt in EVENT_TRIGGERS:
		if not events.has(tt):
			events[tt] = []
		events[tt].append(rec)
	else:
		errors.append("unknown trigger %s" % tt)


func _add_passive(e: Dictionary, sid: String) -> void:
	match String(e["type"]):
		"modifier":
			_add_modifier(e, sid)
		"aura":
			auras.append({"radius": Defs.fx(e["radius"]), "applies_to": e["applies_to"], "stat": e["stat"],
					"add": Defs.fx(e["add"])})
		"heal_scaling":
			heal_mult = roundi((float(e["base"]) + float(stats[e["stat"]]) / float(e["divisor"])) * 1000)
		"threat":
			flags["structures_target_last"] = true
		"repeat_skill":
			if not hooks.has(e["skill"]):
				hooks[e["skill"]] = []
			hooks[e["skill"]].append(e)
		"bounty_mult":
			flags["bounty_mult"] = Defs.fx(e["mult"])
		"supply_override":
			flags["supply_banner"] = Defs.fx(e["supply"])
		"overheal_shield":
			flags["overheal"] = {"ratio": Defs.fx(e["ratio"]), "duration": Defs.fx(e["duration_s"])}
		"reflect":
			flags["reflect"] = {"ratio": Defs.fx(e["ratio"]), "when": e.get("when", {})}
		"attack_type":
			flags["attack_type"] = {"atk": String(e["atk"]), "when": e.get("when", {})}
		_:
			errors.append("%s: passive effect %s is not supported" % [sid, e["type"]])


func _add_modifier(e: Dictionary, sid: String) -> void:
	var stat := String(e["stat"])
	var scope := String(e.get("scope", "self"))
	var when: Dictionary = e.get("when", {}).duplicate()
	var source := String(e.get("source_skill", ""))
	# A condition on the hero's own fixed traits is decided now (Owl Feather: ranged heroes only).
	if when.has("self_ranged"):
		if (tpl["range"] >= 2000) != bool(when["self_ranged"]):
			return
		when.erase("self_ranged")
	var add := Defs.fx(e.get("add", 0))
	if scope == "enemies":
		flags["enemy_taken"] = {"stat": stat, "add": add, "when": when}
		return
	if not when.is_empty() or source != "":
		if not cond.has(stat):
			cond[stat] = []
		cond[stat].append({"add": add, "when": when, "source": source})
		return
	if e.has("mult"):
		base_mult[stat] = base_mult.get(stat, 1000) * Defs.fx(e["mult"]) / 1000
	else:
		base[stat] = base.get(stat, 0) + add
	if not PERCENT_STATS.has(stat) and not FLAT_STATS.has(stat):
		errors.append("%s: stat %s is not supported" % [sid, stat])
