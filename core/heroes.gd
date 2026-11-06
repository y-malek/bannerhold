## Heroes, Edicts and every data-driven modifier on top of the base match.
##
## Stand-in mode uses the 3 simulation heroes from balance.json (as in
## sim/lane_sim.py). Full mode builds heroes from heroes.json and skills.json
## (core/hero_state.gd) and runs their skills, temperaments and relics here.
extends RefCounted

const Defs = preload("res://core/defs.gd")
const Unit = preload("res://core/unit.gd")
const HeroState = preload("res://core/hero_state.gd")

const COUNT_STATS := {"tower_slots": true, "mint_max": true, "build_tiles": true}
const KIND_NAMES := ["troop", "siege", "hero", "tower", "gate", "keep", "building"]
const HERO := Defs.Kind.HERO
const TOWER := Defs.Kind.TOWER
const MELEE := 2000
# Hero retreat [DESIGN]: below 25% HP, fall back for up to 10 s; regain 3% max HP per
# second when not hit for 2 s; return at 50% HP.
const RETREAT_BELOW := 250
const RETREAT_UNTIL := 500
const RETREAT_MS := 10000
const RETREAT_REGEN := 30
const RETREAT_CALM_MS := 2000
const MIN_CD_MS := 500


## Per-life runtime state of a deployed full-mode hero (unit.hero).
class Live:
	var hs
	var slot: Dictionary
	var timers := {}           # cooldown record id -> ms left
	var counts := {}           # record id -> counter (every_n_hits / every_n_heals)
	var cycles := {}           # record id -> [step index, cycles done]
	var last_targets := {}     # record id -> Array[Unit]
	var used_life := {}
	var cur_target = null
	var mark_target = null
	var last_healed = null
	var last_source := ""
	var hit_ids := {}          # unit id -> hits (first hit / same target)
	var channel = null         # {rec, pulses, every, next, effects}
	var retreating := false
	var retreat_until := 0
	var last_hurt := -100000
	var next_decision := 0
	var hesitate_until := 0
	var hold_until := 0
	var duel_until := 0
	var chase_until := 0
	var no_retreat_until := 0
	var overchase_left := 0     # milli-tiles still to advance (Bloodthirsty)
	var dealt := 0
	var healed := 0
	var kills := 0
	var hero_kills := 0
	var blunders := 0
	var retreats := 0


var m                         # the match
var d                         # Defs
var side_mods := [{}, {}]     # stat -> {add, mult}
var troop_mods := [[], []]    # [{stat, add, mult, filter, when}]
var hero_mods := [[], []]
var banner_extra := [null, null]  # High Banner: {every, favor}
var banner_held_ticks := [0, 0]
var block_big := [0, 0]       # per-mille of max HP, 0 = off
var full := false
var _aura_units: Array[Unit] = []
var _dot_units: Array[Unit] = []
var _buff_units: Array[Unit] = []
var _event_depth := 0         # effects started by an event trigger do not start more event triggers
var retreat_on := [true, true]
var _first_chain := false     # true while a channel pulse hits its first target


func _init(p_match) -> void:
	m = p_match
	d = p_match.d
	full = m.hero_mode == "full"
	var rt: Array = m.setup.get("hero_retreat", [true, true])
	retreat_on = [bool(rt[0]), bool(rt[1])]


func dispose() -> void:
	m = null
	_aura_units.clear()
	_dot_units.clear()
	_buff_units.clear()


# ------------------------------------------------------------------ setup
## spec: null (faction stand-ins) or an Array of hero specs (full mode).
func setup_side(s, spec) -> void:
	var classes: Dictionary = d.content["heroes"]["classes"]
	if not full or spec == null:
		for key in s.f["heroes"]:
			var tpl: Dictionary = d.hero_types[key]
			s.heroes.append({"key": key, "state": "unsummoned", "deaths": 0, "ready": 0, "ent": null,
					"tpl": tpl, "buyout_min": tpl["buyout_min"], "role": classes[key]["role"]})
		return
	for sp in spec:
		var hs = HeroState.build(d, sp, s.fk)
		for e in hs.errors:
			push_error(e)
		s.heroes.append({"key": hs.key, "state": "unsummoned", "deaths": 0, "ready": 0, "ent": null,
				"tpl": hs.tpl, "buyout_min": hs.tpl["buyout_min"], "role": hs.role, "hs": hs,
				"used_match": {}, "dealt": 0, "healed": 0, "kills": 0, "hero_kills": 0, "blunders": 0,
				"retreats": 0, "alive_ms": 0, "deployed_at": 0})


func apply_edicts() -> void:
	for s in m.sides:
		if s.edict == "":
			continue
		var ed: Dictionary = d.content["edicts"]["edicts"][s.edict]
		for e in ed["upside"] + ed["downside"]:
			_add_edict_effect(s.idx, e)
		var gm = side_mods[s.idx].get("gate_hp")
		if gm != null:
			s.gate.maxhp = s.gate.maxhp * gm["mult"] / 1000 + gm["add"]
			s.gate.hp = s.gate.maxhp


func _add_edict_effect(si: int, e: Dictionary) -> void:
	match String(e["type"]):
		"banner_favor":
			banner_extra[si] = {"every": int(e["every_n_ticks"]), "favor": Defs.fx(e["favor"])}
		"block_big_hit":
			block_big[si] = Defs.fx(e["threshold_pct_max_hp"])
		"modifier":
			var stat := String(e["stat"])
			var scope := String(e.get("scope", "self"))
			var add := 0
			if e.has("add"):
				add = int(e["add"]) if COUNT_STATS.has(stat) else Defs.fx(e["add"])
			var mult := Defs.fx(e["mult"]) if e.has("mult") else 1000
			var mod := {"stat": stat, "add": add, "mult": mult, "filter": e.get("filter", {}), "when": e.get("when", {})}
			if scope == "troops":
				troop_mods[si].append(mod)
			elif scope == "heroes":
				hero_mods[si].append(mod)
			else:
				var cur: Dictionary = side_mods[si].get(stat, {"add": 0, "mult": 1000})
				cur["add"] += add
				cur["mult"] = cur["mult"] * mult / 1000
				side_mods[si][stat] = cur
		_:
			push_error("unsupported edict effect %s" % e["type"])


# ------------------------------------------------------------------ side values
## A side-scoped value after Edicts: costs, income, counts, rule numbers.
func side_cost(s, stat: String, base: int) -> int:
	var sm = side_mods[s.idx].get(stat)
	if sm == null:
		return base
	return base * sm["mult"] / 1000 + sm["add"]


func side_int(s, stat: String, base: int) -> int:
	return side_cost(s, stat, base)


func side_rate(s, stat: String, base: int) -> int:
	return side_cost(s, stat, base)


func side_heal(s, amount: int) -> int:
	return side_cost(s, "healing_done", amount)


func breach_need(attacker, need: int) -> int:
	return side_cost(attacker, "breach_supply", need)


## Extra Favor for holding the Banner this check (High Banner, v2.12; it gave Banner Points before).
func banner_bonus_favor(s) -> int:
	var bx = banner_extra[s.idx]
	if bx == null:
		return 0
	banner_held_ticks[s.idx] += 1
	return bx["favor"] if banner_held_ticks[s.idx] % bx["every"] == 0 else 0


func banner_supply(u) -> int:
	if u.hero != null and u.hero.hs.flags.has("supply_banner"):
		return u.hero.hs.flags["supply_banner"]
	return u.supply


# ------------------------------------------------------------------ unit modifiers (Edicts)
func _filter_ok(filt: Dictionary, u) -> bool:
	if filt.has("ranged") and bool(filt["ranged"]) != (u.rng >= MELEE):
		return false
	if filt.has("kind") and not (KIND_NAMES[u.kind] in filt["kind"]):
		return false
	if filt.has("armor") and not (d.armor_names[u.arm] in filt["armor"]):
		return false
	if filt.has("hp_below") and u.hp * 1000 >= Defs.fx(filt["hp_below"]) * u.maxhp:
		return false
	return true


func _apply_unit_mod(mod: Dictionary, u) -> void:
	var mult: int = mod["mult"]
	var add: int = mod["add"]
	match String(mod["stat"]):
		"range":
			u.rng = u.rng * mult / 1000 + add
		"max_hp":
			u.maxhp = u.maxhp * mult / 1000 + add
			u.hp = u.maxhp
		"move_speed":
			u.spd = u.spd * mult / 1000 + add
		"attack_speed":
			u.cd_mult = u.cd_mult * mult / 1000
		"ward":
			u.ward = u.ward * mult / 1000 + add
		"damage":
			if mod["when"].is_empty():
				u.dmg_mult = u.dmg_mult * mult / 1000
			else:
				u.out_mods.append([mod["when"], mult])
		_:
			push_error("unsupported unit stat %s" % mod["stat"])


func apply_troop_mods(s, e) -> void:
	for mod in troop_mods[s.idx]:
		if _filter_ok(mod["filter"], e):
			_apply_unit_mod(mod, e)


func apply_structure_mods(_s, _e) -> void:
	pass


## Conditional damage on troops (Edicts such as Gate Crusher).
func troop_outgoing(att, tgt, dmg: int) -> int:
	for om in att.out_mods:
		if cond_ok(om[0], att, tgt):
			dmg = dmg * om[1] / 1000
	return dmg


## Evaluate a "when" condition. att = the unit that owns the effect, tgt = the other unit.
func cond_ok(when: Dictionary, att, tgt, ctx := {}) -> bool:
	for k in when:
		var v = when[k]
		match String(k):
			"target_kind":
				if tgt == null or not _kind_in(tgt, v):
					return false
			"target_armor":
				if tgt == null or not (d.armor_names[tgt.arm] in v):
					return false
			"target_faction":
				if tgt == null or not (m.sides[tgt.side].fk in v):
					return false
			"target_hp_below":
				if tgt == null or tgt.hp * 1000 >= Defs.fx(v) * tgt.maxhp:
					return false
			"target_hp_above":
				if tgt == null or tgt.hp * 1000 <= Defs.fx(v) * tgt.maxhp:
					return false
			"self_hp_below":
				if att.hp * 1000 >= Defs.fx(v) * att.maxhp:
					return false
			"self_hp_above":
				if att.hp * 1000 <= Defs.fx(v) * att.maxhp:
					return false
			"attacker_range_min":
				if tgt == null or tgt.rng < Defs.fx(v):
					return false
			"attacker_range_max":
				if tgt == null or tgt.rng > Defs.fx(v):
					return false
			"target_died":
				if tgt == null or tgt.alive == bool(v):
					return false
			"first_hit_on_target":
				if tgt == null or att.hero == null or att.hero.hit_ids.has(tgt.id) == bool(v):
					return false
			"first_chain_target":
				if bool(ctx.get("first_chain", _first_chain)) != bool(v):
					return false
			"self_channeling":
				if (att.hero != null and att.hero.channel != null) != bool(v):
					return false
			"self_ranged":
				if (att.rng >= MELEE) != bool(v):
					return false
			"target_slowed":
				if tgt == null or (m.t < tgt.slow_until) != bool(v):
					return false
			"target_not_attacking_self":
				if tgt == null or (tgt.cur_target != att) != bool(v):
					return false
			"target_is_taunted_by_self":
				if tgt == null or (tgt.taunted_by == att and m.t < tgt.taunt_until) != bool(v):
					return false
			"target_is_grudge_rival":
				return false
			_:
				return false
	return true


func _kind_in(u, kinds) -> bool:
	if KIND_NAMES[u.kind] in kinds:
		return true
	if u.kind >= TOWER and "structure" in kinds:
		return true
	return u.is_elite and "elite" in kinds


# ------------------------------------------------------------------ combat hooks
func buff_sum(u, stat: String) -> int:
	var sum := 0
	var keep := []
	for b in u.buffs:
		if m.t < b[2]:
			keep.append(b)
			if b[0] == stat:
				sum += b[1]
	if keep.size() != u.buffs.size():
		u.buffs = keep
	return sum


func outgoing(att, tgt, dmg: int, source: String) -> int:
	var live = att.hero
	var hs = live.hs
	var add: int = hs.base.get("damage", 0)
	for c in hs.cond.get("damage", []):
		if (c["source"] == "" or c["source"] == source) and cond_ok(c["when"], att, tgt):
			add += c["add"]
	dmg = dmg * maxi(0, 1000 + add) / 1000
	if hs.base_mult.has("damage"):
		dmg = dmg * hs.base_mult["damage"] / 1000
	live.last_source = source
	return dmg


## Attack type of a weapon hit (Siege Breaker: Siege against structures).
func weapon_atk(att, tgt, a: int) -> int:
	var at = att.hero.hs.flags.get("attack_type")
	if at != null and cond_ok(at["when"], att, tgt):
		return d.atk_index[at["atk"]]
	return a


func incoming(att, tgt, dmg: int) -> int:
	var live = tgt.hero
	var hs = live.hs
	var add: int = hs.base.get("damage_taken", 0)
	for c in hs.cond.get("damage_taken", []):
		if cond_ok(c["when"], tgt, att):
			add += c["add"]
	dmg = dmg * maxi(0, 1000 + add) / 1000
	if hs.base_mult.has("damage_taken"):
		dmg = dmg * hs.base_mult["damage_taken"] / 1000
	var rf = hs.flags.get("reflect")
	if rf != null and att.alive and att.kind <= HERO and cond_ok(rf["when"], tgt, att):
		var back: int = dmg * rf["ratio"] / 1000
		if back > 0:
			m.deal(tgt, att, back, -1, true, "reflect")
	return dmg


## Rebuke: units taunted by a hero with the enemy_taken flag take more damage.
func taunt_bonus(tgt, dmg: int) -> int:
	var src = tgt.taunted_by
	if src == null or m.t >= tgt.taunt_until or src.hero == null:
		return dmg
	var et = src.hero.hs.flags.get("enemy_taken")
	if et == null:
		return dmg
	return dmg * (1000 + et["add"]) / 1000


func apply_marks(att, tgt, dmg: int) -> int:
	var add := 0
	var keep := []
	for mk in tgt.marks:
		if m.t < mk[2]:
			keep.append(mk)
			if mk[0] == null or mk[0] == att:
				add += mk[1]
	if keep.size() != tgt.marks.size():
		tgt.marks = keep
	return dmg * (1000 + add) / 1000


func ward_of(tgt, ward: int) -> int:
	var hs = tgt.hero.hs
	for c in hs.cond.get("ward", []):
		if cond_ok(c["when"], tgt, null):
			ward += c["add"]
	if not tgt.buffs.is_empty():
		ward += buff_sum(tgt, "ward")
	return ward


func dodged(tgt) -> bool:
	var hs = tgt.hero.hs
	var ch: int = hs.base.get("dodge", 0)
	if not tgt.buffs.is_empty():
		ch += buff_sum(tgt, "dodge")
	if ch <= 0:
		return false
	if not m.rng.chance(mini(ch, d.dodge_cap)):
		return false
	_fire_events(tgt, "on_dodge", null)
	return true


func try_survive(tgt) -> bool:
	var live = tgt.hero
	for rec in live.hs.events.get("on_lethal_damage", []):
		if _per_ok(live, rec):
			_mark_used(live, rec)
			tgt.hp = 0
			_run(tgt, rec, [tgt], null)
			if tgt.hp <= 0:
				tgt.hp = 1000
			return true
	return false


func on_damaged(tgt, _att, _dmg: int) -> void:
	var live = tgt.hero
	live.last_hurt = m.t
	for rec in live.hs.events.get("on_hp_below", []):
		if _per_ok(live, rec) and tgt.hp * 1000 < Defs.fx(rec["trigger"]["below"]) * tgt.maxhp:
			_mark_used(live, rec)
			_fire(tgt, rec, null)


func on_kill(att, ent) -> void:
	var live = att.hero
	if ent.kind <= HERO:
		live.kills += 1
		live.slot["kills"] += 1
	if ent.kind == HERO:
		live.hero_kills += 1
		live.slot["hero_kills"] += 1
	for rec in live.hs.events.get("on_kill", []):
		var trig: Dictionary = rec["trigger"]
		if trig.has("source_skill") and trig["source_skill"] != live.last_source:
			continue
		if trig.has("when") and not cond_ok(trig["when"], att, ent):
			continue
		_fire(att, rec, ent)


func on_hero_death(owner, h: Dictionary, ent) -> void:
	if ent.hero != null:
		var live = ent.hero
		live.channel = null
		h["alive_ms"] += m.t - int(h["deployed_at"])
		h["dealt"] += live.dealt
		live.dealt = 0
	for slot in owner.heroes:
		var e = slot["ent"]
		if e == null or not e.alive or e.hero == null:
			continue
		for rec in e.hero.hs.events.get("on_ally_hero_death", []):
			if _per_ok(e.hero, rec):
				_mark_used(e.hero, rec)
				_fire(e, rec, null)


func return_delay(_owner, h: Dictionary, delay: int) -> int:
	if not h.has("hs"):
		return delay
	for rec in h["hs"].events.get("on_death", []):
		if not h["used_match"].has(rec["id"]):
			for e in rec["effects"]:
				if e["type"] == "free_return":
					h["used_match"][rec["id"]] = true
					return mini(delay, Defs.fx(e["delay_s"]))
	return delay


func kill_bounty_bonus(enemy, _att) -> int:
	for slot in enemy.heroes:
		if slot.has("hs") and slot["hs"].flags.has("bounty_mult"):
			return d.hero_bounty * (slot["hs"].flags["bounty_mult"] - 1000) / 1000
	return 0


func structure_retarget(st, best, fv):
	if not best.hero.hs.flags.has("structures_target_last"):
		return best
	var alt = null
	var ad := 1 << 40
	for k in range(fv.lo(st.x - st.rng), fv.hi(st.x + st.rng)):
		var v = fv.units[k]
		if v.alive and v != best and not (v.hero != null and v.hero.hs.flags.has("structures_target_last")):
			var dd: int = absi(v.x - st.x)
			if dd < ad:
				alt = v
				ad = dd
	return alt if alt != null else best


func stun_ms(u, ms: int) -> int:
	if not full:
		return ms
	ms = ms * u.cc_taken / 1000
	if m.t < u.cc_seen_until:
		ms = ms * d.stun_repeat_mult / 1000
	u.cc_seen_until = m.t + d.stun_repeat_window
	return ms


# ------------------------------------------------------------------ deploy
func on_deploy(s, h: Dictionary, e) -> void:
	if full and h.has("hs"):
		var hs = h["hs"]
		var live := Live.new()
		live.hs = hs
		live.slot = h
		live.next_decision = m.t + 1000 + (e.id % 20) * 50
		for rec in hs.cd_skills:
			live.timers[rec["id"]] = 0
		e.hero = live
		e.dmg_mult = hs.dmg_mult
		var b: Dictionary = hs.base
		var bm: Dictionary = hs.base_mult
		e.maxhp = e.maxhp * (1000 + b.get("max_hp", 0)) / 1000 * bm.get("max_hp", 1000) / 1000
		e.hp = e.maxhp
		e.cd_mult = (1000 + b.get("attack_speed", 0)) * bm.get("attack_speed", 1000) / 1000
		e.spd = e.spd * (1000 + b.get("move_speed", 0)) / 1000
		e.rng += b.get("range", 0)
		e.ward += b.get("ward", 0)
		e.cc_taken = maxi(0, 1000 + b.get("cc_duration_taken", 0))
		h["deployed_at"] = m.t
	for mod in hero_mods[s.idx]:
		_apply_unit_mod(mod, e)
	e.block_big = block_big[s.idx]
	e.block_used = false


# ------------------------------------------------------------------ per second
func second_tick() -> void:
	if not full:
		return
	for u in _aura_units:
		u.aura_taken = 1000
		u.aura_dmg = 1000
		u.aura_regen = 0
	_aura_units.clear()
	for s in m.sides:
		for slot in s.heroes:
			var e = slot["ent"]
			if e == null or not e.alive or e.hero == null:
				continue
			var live = e.hero
			if not live.hs.auras.is_empty():
				_apply_auras(s, e, live.hs.auras)
			# Retreat regen
			if live.retreating and m.t - live.last_hurt >= RETREAT_CALM_MS:
				e.hp = mini(e.maxhp, e.hp + e.maxhp * RETREAT_REGEN / 1000 * m.d.unit_dmg_mult / 1000)
			var rg: int = live.hs.base.get("regen_hp_per_s", 0)
			if rg > 0:
				e.hp = mini(e.maxhp, e.hp + m.heal_amount(e, rg))
	for u in _aura_units:
		if u.aura_regen > 0 and u.alive:
			u.hp = mini(u.maxhp, u.hp + m.heal_amount(u, u.aura_regen))
	# Damage over time
	var keep: Array[Unit] = []
	for u in _dot_units:
		if not u.alive:
			u.dots.clear()
			continue
		var still := []
		for dt in u.dots:
			if m.t <= dt[1]:
				m.deal(dt[3], u, dt[0], dt[2], false, "dot")
				if m.t + 1000 <= dt[1]:
					still.append(dt)
			if not u.alive:
				break
		u.dots = still
		if not still.is_empty() and u.alive:
			keep.append(u)
	_dot_units = keep


func _apply_auras(s, e, auras: Array) -> void:
	for a in auras:
		var r: int = a["radius"]
		var group: Array = s.units if a["applies_to"] == "allies" else m.sides[1 - s.idx].units
		for u in group:
			if not u.alive or u == e or absi(u.x - e.x) > r:
				continue
			match String(a["stat"]):
				"damage_taken":
					u.aura_taken += a["add"]
				"damage":
					u.aura_dmg += a["add"]
				"regen_hp_per_s":
					u.aura_regen += a["add"]
			if not _aura_units.has(u):
				_aura_units.append(u)


func pre_act() -> void:
	pass


# ------------------------------------------------------------------ hero action
func act_hero(u, views: Array) -> void:
	var live = u.hero
	var hs = live.hs
	var s = m.sides[u.side]
	var fv = views[1 - u.side]
	var tick: int = m.tick_ms
	var t: int = m.t
	for rid in live.timers:
		live.timers[rid] -= tick
	if u.t_raise > 0:
		u.t_raise -= tick
	if live.channel != null:
		_channel_tick(u, live)
		return
	if t >= live.next_decision:
		live.next_decision += 1000
		_decide(u, live)
	if t < live.hesitate_until:
		return
	# Cooldown skills
	for rec in hs.cd_skills:
		if live.timers[rec["id"]] <= 0:
			if _fire(u, rec, null):
				var cd: int = Defs.fx(rec["trigger"]["cd_s"])
				cd = cd * (1000 - hs.cdr) / 1000 * maxi(0, 1000 + hs.base.get("cooldown", 0)) / 1000
				live.timers[rec["id"]] = maxi(MIN_CD_MS, cd)
				if live.channel != null:
					return
	if live.retreating:
		_retreat_move(u, s, views[u.side])
		return
	if live.overchase_left > 0:
		var step: int = u.spd * tick / 1000
		live.overchase_left -= step
		u.x += s.dir * step
		return
	var target = _pick_target(u, live, fv)
	u.t_atk -= tick
	# A healer engages only within its heal reach, so the front line stays in heal range.
	var reach: int = u.rng
	if hs.heal_reach > 0:
		reach = mini(u.rng, hs.heal_reach + hs.base.get("heal_range", 0))
	if target != null and m.reach_of(u, target) <= reach:
		u.cur_target = target
		live.cur_target = target
		if u.t_atk <= 0:
			u.t_atk += _attack_interval(u, target)
			if u.t_atk < 0:
				u.t_atk = 0
			_basic_attack(u, live, target)
		return
	if u.t_atk < 0:
		u.t_atk = 0
	if t < live.hold_until:
		return
	# target is a unit out of reach, or null. Chasing a unit in the field, structures do not stop the hero.
	var near = target if target != null else m.nearest(fv, u.x)
	var nd: int = 1 << 40 if near == null else absi(near.x - u.x)
	var snear = m.nearest_structure(u)
	var snd: int = m.last_sd
	if target != null and d.lane - s.local(u.x) > d.gate_x:
		snd = 1 << 40
	m.move_free(u, s, near, nd, snear, snd, reach)


func _attack_interval(u, target) -> int:
	var hs = u.hero.hs
	var add := 0
	for c in hs.cond.get("attack_speed", []):
		if cond_ok(c["when"], u, target):
			add += c["add"]
	if not u.buffs.is_empty():
		add += buff_sum(u, "attack_speed")
	var iv: int = u.cd * 1000 / maxi(1, u.cd_mult * (1000 + add) / 1000)
	if u.slow_atk > 0 and m.t < u.slow_until:
		iv = iv * 1000 / (1000 - u.slow_atk)
	return iv


func _basic_attack(u, live, target) -> void:
	m.deal(u, target)
	live.hit_ids[target.id] = live.hit_ids.get(target.id, 0) + 1
	_fire_events(u, "on_hit", target)
	for rec in live.hs.events.get("every_n_hits", []):
		var trig: Dictionary = rec["trigger"]
		var n := int(trig["n"])
		var hit_n: int
		if trig.get("same_target", false):
			hit_n = live.hit_ids[target.id]
		else:
			live.counts[rec["id"]] = live.counts.get(rec["id"], 0) + 1
			hit_n = live.counts[rec["id"]]
		if hit_n % n == 0 and target.alive:
			_fire(u, rec, target)


func _pick_target(u, live, fv):
	var t: int = m.t
	if u.taunted_by != null:
		if t < u.taunt_until and u.taunted_by.alive:
			return u.taunted_by
		u.taunted_by = null
	if t < live.duel_until or t < live.chase_until:
		var reach: int = u.rng + (2000 if t < live.duel_until else 3000)
		var pick = null
		for k in range(fv.lo(u.x - reach), fv.hi(u.x + reach)):
			var v = fv.units[k]
			if not v.alive:
				continue
			if pick == null or (t < live.duel_until and v.hp > pick.hp) or (t >= live.duel_until and v.hp < pick.hp):
				pick = v
		if pick != null:
			return pick
	var mt = live.mark_target
	if mt != null and mt.alive and absi(mt.x - u.x) <= u.rng:
		return mt
	var near = m.nearest(fv, u.x)
	if near != null and absi(near.x - u.x) <= u.rng:
		return near
	var snear = m.nearest_structure(u)
	if snear != null and m.last_sd <= u.rng:
		return snear
	return near


func _decide(u, live) -> void:
	var t: int = m.t
	if live.retreating:
		if u.hp * 1000 >= RETREAT_UNTIL * u.maxhp or t >= live.retreat_until:
			live.retreating = false
	elif retreat_on[u.side] and u.hp * 1000 < RETREAT_BELOW * u.maxhp and t >= live.no_retreat_until:
		live.retreating = true
		live.retreat_until = t + RETREAT_MS
		live.retreats += 1
		live.slot["retreats"] += 1
	var hs = live.hs
	var p: int = hs.blunder
	if p <= 0 or not m.rng.chance(p):
		return
	live.blunders += 1
	live.slot["blunders"] += 1
	var bh: Dictionary = hs.behavior
	var dur := Defs.fx(bh.get("duration_s", 3))
	match String(bh["type"]):
		"hesitate", "drift_edge":
			live.hesitate_until = t + dur
		"waste_skill":
			if not hs.cd_skills.is_empty():
				var rec: Dictionary = hs.cd_skills[0]
				live.timers[rec["id"]] = Defs.fx(rec["trigger"]["cd_s"])
		"hold_position":
			live.hold_until = t + dur
		"duel_strongest":
			live.duel_until = t + dur
		"chase_low":
			live.chase_until = t + 3000
		"no_retreat":
			live.no_retreat_until = t + 5000
			live.retreating = false
		"overchase":
			live.overchase_left = Defs.fx(bh.get("distance_tiles", 3))


func _retreat_move(u, s, own) -> void:
	# Fall back to 4 tiles behind the own front line, but not behind the own Gate.
	var front: int = d.gate_x
	for a in own.units:
		if a.alive and a.kind < HERO:
			front = maxi(front, s.local(a.x))
	var goal := maxi(d.gate_x, front - 4000)
	var here: int = s.local(u.x)
	var step: int = u.spd * m.tick_ms / 1000
	if here > goal:
		u.x -= s.dir * mini(step, here - goal)
	if u.y != 0:
		u.y -= signi(u.y) * mini(step, absi(u.y))


func _channel_tick(u, live) -> void:
	var ch: Dictionary = live.channel
	if m.t < ch["next"]:
		return
	ch["next"] += ch["every"]
	ch["pulses"] -= 1
	var targets := _targets(u, live, ch["rec"]["target"], ch["rec"], null)
	var first := true
	for v in targets:
		_first_chain = first
		for e in ch["effects"]:
			_effect(u, live, ch["rec"], e, [v], {"first_chain": first})
		first = false
	_first_chain = false
	if ch["pulses"] <= 0:
		live.channel = null
		_fire_events(u, "on_skill_end", null, ch["rec"]["id"])


# ------------------------------------------------------------------ skills
## Fire a skill record. Returns false if it found no valid target.
func _fire(u, rec: Dictionary, ev_target) -> bool:
	var tt: String = rec["trigger"]["type"]
	var is_event := tt != "cooldown"
	if is_event and _event_depth > 0 and tt != "on_lethal_damage":
		return false
	var live = u.hero
	var tspec = rec["target"]
	var targets: Array
	if tspec is Dictionary and tspec.is_empty():
		targets = [ev_target] if ev_target != null else [u]
	else:
		targets = _targets(u, live, tspec, rec, ev_target)
	if targets.is_empty():
		return false
	live.last_targets[rec["id"]] = targets
	if tspec is Dictionary and tspec.get("type", "") == "current_target" and not (targets[0] is Dictionary):
		live.cur_target = targets[0]
	if is_event:
		_event_depth += 1
	_run(u, rec, targets, ev_target)
	# Hooks: Echo Rune, Tempest Dance
	for hk in live.hs.hooks.get(rec["id"], []):
		var again := true
		if hk.has("chance"):
			again = m.rng.chance(Defs.fx(hk["chance"]))
		if hk.has("when") and hk["when"].get("target_died", false):
			again = not targets[0].alive
		if again:
			var t2 := _targets(u, live, tspec, rec, null)
			if not t2.is_empty():
				_run(u, rec, t2, null, true)
	if is_event:
		_event_depth -= 1
	else:
		_fire_events(u, "on_skill", null, rec["id"])
	return true


func _run(u, rec: Dictionary, targets: Array, ev_target, repeat := false) -> void:
	var live = u.hero
	for e in rec["effects"]:
		if e["type"] == "cycle":
			_cycle(u, live, rec, e, repeat)
		else:
			_effect(u, live, rec, e, targets, {"ev": ev_target})


func _cycle(u, live, rec: Dictionary, e: Dictionary, repeat: bool) -> void:
	var st: Array = live.cycles.get(rec["id"], [0, 0])
	var order: Array = e["order"]
	var steps := {}
	for sp in e["steps"]:
		steps[sp["rune"]] = sp
	var names := []
	var every := int(e.get("all_runes_every_nth_cycle", 0))
	var idx: int = st[0]
	if repeat:
		idx = (idx - 1 + order.size()) % order.size()
		names = [order[idx]]
	elif idx == 0 and every > 0 and (st[1] + 1) % every == 0:
		names = order.duplicate()
		st[1] += 1
	else:
		names = [order[idx]]
		idx += 1
		if idx >= order.size():
			idx = 0
			st[1] += 1
	if not repeat:
		st[0] = idx
	live.cycles[rec["id"]] = st
	for nm in names:
		var sp: Dictionary = steps[nm]
		var tg := _targets(u, live, sp["target"], rec, null)
		for ef in sp["effects"]:
			_effect(u, live, rec, ef, tg, {})


func _fire_events(u, kind: String, ev_target, skill_id := "") -> void:
	var live = u.hero
	if live == null:
		return
	for rec in live.hs.events.get(kind, []):
		var trig: Dictionary = rec["trigger"]
		if trig.has("skill") and trig["skill"] != "any" and trig["skill"] != skill_id:
			continue
		if kind == "on_skill" and trig.get("skill", "") == "any" and skill_id == "":
			continue
		if trig.has("per") and not _per_ok(live, rec):
			continue
		if trig.has("per"):
			_mark_used(live, rec)
		_fire(u, rec, ev_target)


func _per_ok(live, rec: Dictionary) -> bool:
	var per: String = rec["trigger"].get("per", "")
	if per == "life":
		return not live.used_life.has(rec["id"])
	if per == "match":
		return not live.slot["used_match"].has(rec["id"])
	return true


func _mark_used(live, rec: Dictionary) -> void:
	var per: String = rec["trigger"].get("per", "")
	if per == "life":
		live.used_life[rec["id"]] = true
	elif per == "match":
		live.slot["used_match"][rec["id"]] = true


# ------------------------------------------------------------------ targets
func _targets(u, live, tspec, rec: Dictionary, ev_target) -> Array:
	if tspec is String:
		return _string_target(u, live, tspec)
	if not (tspec is Dictionary) or tspec.is_empty():
		return [u]
	var s = m.sides[u.side]
	var fv = m.view_of(1 - u.side)
	var av = m.view_of(u.side)
	match String(tspec["type"]):
		"self":
			return [u]
		"healed":
			return [live.last_healed] if live.last_healed != null and live.last_healed.alive else []
		"current_target":
			var ct = ev_target if ev_target != null else live.cur_target
			if ct == null or not ct.alive or absi(ct.x - u.x) > u.rng + 500:
				var near = m.nearest(fv, u.x)
				ct = near if near != null and absi(near.x - u.x) <= u.rng else null
			if ct == null:
				return []
			var out := [ct]
			var extra := int(tspec.get("extra_targets", 0))
			if extra > 0:
				out.append_array(_nearest_n(fv, ct.x, u.rng, extra, [ct]))
			return out
		"skill_target":
			var lt: Array = live.last_targets.get(tspec["skill"], [])
			var out := []
			for v in lt:
				if v.alive:
					out.append(v)
			return out
		"enemies_in_radius", "allies_in_radius":
			var enemies: bool = tspec["type"] == "enemies_in_radius"
			var center: int = u.x
			if String(tspec.get("center", "self")) == "target":
				var ct = ev_target if ev_target != null else live.cur_target
				if ct == null or not ct.alive:
					return []
				center = ct.x
			var r := Defs.fx(tspec["radius"])
			var excl := []
			if tspec.get("exclude_target", false) and ev_target != null:
				excl = [ev_target]
			var v = fv if enemies else av
			var out := _nearest_n(v, center, r, int(tspec.get("max", 99)), excl)
			if not enemies and not tspec.get("include_self", false):
				out.erase(u)
			if enemies and out.is_empty():
				return []
			return out
		"lowest_hp_enemy":
			var r: int = u.rng + Defs.fx(tspec.get("range_bonus", 0))
			var filt: Dictionary = tspec.get("filter", {})
			var cands := []
			for k in range(fv.lo(u.x - r), fv.hi(u.x + r)):
				var v = fv.units[k]
				if v.alive and absi(v.x - u.x) <= r and _filter_ok(filt, v):
					cands.append(v)
			cands.sort_custom(func(a, b): return a.hp < b.hp or (a.hp == b.hp and a.id < b.id))
			return cands.slice(0, int(tspec.get("count", 1)))
		"lowest_hp_pct_ally":
			var r: int = Defs.fx(tspec["range"]) + live.hs.base.get("heal_range", 0)
			var cands := []
			for k in range(av.lo(u.x - r), av.hi(u.x + r)):
				var v = av.units[k]
				if v.alive and v.hp < v.maxhp and absi(v.x - u.x) <= r:
					cands.append(v)
			cands.sort_custom(func(a, b): return a.hp * b.maxhp < b.hp * a.maxhp or (a.hp * b.maxhp == b.hp * a.maxhp and a.id < b.id))
			return cands.slice(0, int(tspec.get("count", 1)))
		"nearest_enemy_hero":
			var r := Defs.fx(tspec["range"])
			var best = null
			for k in range(fv.lo(u.x - r), fv.hi(u.x + r)):
				var v = fv.units[k]
				if v.alive and v.kind == HERO and (best == null or absi(v.x - u.x) < absi(best.x - u.x)):
					best = v
			return [best] if best != null else []
		"chain":
			var first = live.cur_target
			if first == null or not first.alive or absi(first.x - u.x) > u.rng:
				first = m.nearest(fv, u.x)
				if first == null or absi(first.x - u.x) > u.rng:
					return []
			var out := [first]
			var jr := Defs.fx(tspec["jump_range"])
			while out.size() < int(tspec["count"]):
				var last = out[out.size() - 1]
				var nxt := _nearest_n(fv, last.x, jr, 1, out)
				if nxt.is_empty():
					break
				out.append(nxt[0])
			return out
		"fallen_ally_hero":
			var out := []
			for slot in s.heroes:
				if slot["state"] == "dead" and out.size() < int(tspec.get("count", 1)):
					out.append(slot)
			return out
	return []


func _string_target(u, live, name: String) -> Array:
	if name == "self":
		return [u]
	if name == "healed":
		return [live.last_healed] if live.last_healed != null and live.last_healed.alive else []
	return []


## Up to n alive units of a view within r of x, nearest first, excluding some.
func _nearest_n(v, x: int, r: int, n: int, excl: Array) -> Array:
	var cands := []
	for k in range(v.lo(x - r), v.hi(x + r)):
		var c = v.units[k]
		if c.alive and absi(c.x - x) <= r and not excl.has(c):
			cands.append(c)
	cands.sort_custom(func(a, b): return absi(a.x - x) < absi(b.x - x) or (absi(a.x - x) == absi(b.x - x) and a.id < b.id))
	return cands.slice(0, n)


# ------------------------------------------------------------------ effects
func _effect(u, live, rec: Dictionary, e: Dictionary, targets: Array, ctx: Dictionary) -> void:
	var t: int = m.t
	var tg := targets
	if e.has("target"):
		var et = e["target"]
		tg = _string_target(u, live, et) if et is String else _targets(u, live, et, rec, ctx.get("ev"))
	var src: String = rec["id"]
	match String(e["type"]):
		"damage":
			var atk := -1
			if e["atk"] != "weapon":
				atk = d.atk_index[e["atk"]]
			for v in tg:
				if v is Dictionary or not v.alive:
					continue
				var amt: int
				if e.has("amount"):
					amt = Defs.fx(e["amount"])
				else:
					amt = u.dmg * Defs.fx(e["mult"]) / 1000
				if cond_ok(e.get("when", {}), u, v, ctx):
					m.deal(u, v, amt, atk, false, src)
		"dot":
			# The same source and kind refreshes the effect instead of stacking.
			for v in tg:
				if v.alive:
					var row := [Defs.fx(e["dps"]), t + Defs.fx(e["duration_s"]), d.atk_index[e["atk"]], u, String(e["kind"])]
					var found := false
					for k in v.dots.size():
						if v.dots[k][3] == u and v.dots[k][4] == row[4]:
							v.dots[k] = row
							found = true
							break
					if not found:
						v.dots.append(row)
					if not _dot_units.has(v):
						_dot_units.append(v)
		"heal":
			for v in tg:
				if v is Dictionary or not v.alive:
					continue
				var amt: int = Defs.fx(e["amount"]) if e.has("amount") else v.maxhp * Defs.fx(e["pct_max_hp"]) / 1000
				_heal(u, live, v, amt, src)
		"shield":
			for v in tg:
				if v.alive and cond_ok(e.get("when", {}), u, v, ctx):
					v.shield_hp = maxi(v.shield_hp, v.maxhp * Defs.fx(e["pct_max_hp"]) / 1000 * m.d.unit_dmg_mult / 1000)
					v.shield_until = maxi(v.shield_until, t + Defs.fx(e["duration_s"]))
		"stun":
			for v in tg:
				if v.alive and v.kind <= HERO and cond_ok(e.get("when", {}), u, v, ctx):
					v.stun = maxi(v.stun, stun_ms(v, Defs.fx(e["duration_s"])))
					if v.hero != null:
						v.hero.channel = null
		"slow":
			for v in tg:
				if v.alive and v.kind <= HERO:
					var dur: int = Defs.fx(e["duration_s"]) * v.cc_taken / 1000
					v.slow_move = maxi(v.slow_move if t < v.slow_until else 0, Defs.fx(e.get("move", 0)))
					v.slow_atk = maxi(v.slow_atk if t < v.slow_until else 0, Defs.fx(e.get("attack", 0)))
					v.slow_until = maxi(v.slow_until, t + dur)
		"taunt":
			for v in tg:
				if v.alive and v.kind <= HERO:
					v.taunted_by = u
					v.taunt_until = t + Defs.fx(e["duration_s"]) * v.cc_taken / 1000
		"interrupt":
			for v in tg:
				if v.alive and v.hero != null:
					v.hero.channel = null
		"leap":
			if not tg.is_empty() and tg[0].alive:
				var v = tg[0]
				var want: int = u.rng * 9 / 10
				var dist: int = absi(v.x - u.x)
				if dist > want:
					var dirn := 1 if v.x > u.x else -1
					u.x = v.x - dirn * want
		"mark":
			# A mark from the same hero and skill refreshes instead of stacking.
			for v in tg:
				if v.alive:
					var who = u if e["from"] == "self" else null
					var row := [who, Defs.fx(e["damage_taken_add"]), t + Defs.fx(e["duration_s"]), u, src]
					var found := false
					for k in v.marks.size():
						if v.marks[k][3] == u and v.marks[k][4] == src:
							v.marks[k] = row
							found = true
							break
					if not found:
						v.marks.append(row)
					if who != null:
						live.mark_target = v
		"execute":
			for v in tg:
				if v.alive and v.kind <= HERO and v.hp * 1000 < Defs.fx(e["below_hp"]) * v.maxhp:
					live.last_source = src
					m.kill(v, u)
		"reset_cooldown":
			var ok := true
			if e.has("when"):
				ok = not tg.is_empty() and cond_ok(e["when"], u, tg[0], ctx)
			if ok and live.timers.has(e["skill"]):
				live.timers[e["skill"]] = 0
		"repeat":
			for i in int(e["times"]):
				for ef in e["effects"]:
					_effect(u, live, rec, ef, tg, ctx)
		"channel":
			var pulses := int(e["pulses"])
			var every: int = Defs.fx(e["duration_s"]) / pulses
			live.channel = {"rec": rec, "pulses": pulses, "every": every, "next": t, "effects": e["effects"]}
		"revive":
			for slot in tg:
				if slot is Dictionary and slot["state"] == "dead":
					var s = m.sides[u.side]
					m.revive(s, slot, u.x, Defs.fx(e["hp_pct"]))
		"raise":
			var s = m.sides[u.side]
			var tpl: Dictionary = d.factions[e["faction"]]["units"][e["unit"]]
			m.spawn_tpl(s, tpl, int(e["count"]), s.local(u.x), {}, true)
		"survive_lethal":
			u.hp = maxi(u.hp, Defs.fx(e["hp"]))
		"gain":
			var s = m.sides[u.side]
			var amt := Defs.fx(e["amount"])
			if e["resource"] == "favor":
				m.gain_favor(s, amt)
			else:
				s.gold += amt
				s.gold_earned += amt
		"cleanse":
			for v in tg:
				if v.alive:
					if "rot" in e["removes"]:
						v.rot_until = -1
					if "slow" in e["removes"]:
						v.slow_until = -1
					if "stun" in e["removes"]:
						v.stun = 0
		"buff", "debuff":
			var dur := Defs.fx(e["duration_s"])
			var add := Defs.fx(e["add"])
			for v in tg:
				if not v.alive:
					continue
				var key: String = src + ":" + String(e["stat"])
				var stacks := int(e.get("max_stacks", 1))
				var same := []
				for b in v.buffs:
					if b[3] == key and t < b[2]:
						same.append(b)
				if same.size() >= stacks:
					v.buffs.erase(same[0])
				v.buffs.append([e["stat"], add, t + dur, key])
		"free_return", "modifier", "aura", "threat", "heal_scaling", "bounty_mult", "supply_override", "overheal_shield", "reflect", "repeat_skill", "attack_type":
			pass
		_:
			push_error("effect %s is not supported" % e["type"])


func _heal(u, live, v, amount: int, src: String) -> void:
	var hs = live.hs
	var amt: int = amount * hs.heal_mult / 1000
	var add: int = hs.base.get("healing_done", 0)
	for c in hs.cond.get("healing_done", []):
		if (c["source"] == "" or c["source"] == src) and cond_ok(c["when"], u, v):
			add += c["add"]
	amt = amt * maxi(0, 1000 + add) / 1000
	amt = side_heal(m.sides[u.side], amt)
	amt = m.heal_amount(v, amt)
	var before: int = v.hp
	v.hp = mini(v.maxhp, v.hp + amt)
	var done: int = v.hp - before
	var over := amt - done
	if over > 0 and v.hero != null and v.hero.hs.flags.has("overheal"):
		var oh: Dictionary = v.hero.hs.flags["overheal"]
		v.shield_hp = maxi(v.shield_hp, over * oh["ratio"] / 1000)
		v.shield_until = m.t + oh["duration"]
	live.healed += done
	live.slot["healed"] += done
	live.last_healed = v
	_fire_events(u, "on_heal", v)
	for rec in hs.events.get("every_n_heals", []):
		live.counts[rec["id"]] = live.counts.get(rec["id"], 0) + 1
		if live.counts[rec["id"]] % int(rec["trigger"]["n"]) == 0:
			_fire(u, rec, v)


# ------------------------------------------------------------------ report
func report(s) -> Array:
	var out := []
	for h in s.heroes:
		var r := {"key": h["key"], "deaths": h["deaths"]}
		if h.has("hs"):
			var alive: int = h["alive_ms"]
			if h["state"] == "alive":
				alive += m.t - int(h["deployed_at"])
				if h["ent"] != null and h["ent"].hero != null:
					h["dealt"] += h["ent"].hero.dealt
					h["ent"].hero.dealt = 0
			r.merge({"dealt": h["dealt"] / 1000, "healed": h["healed"] / 1000, "kills": h["kills"],
					"hero_kills": h["hero_kills"], "blunders": h["blunders"], "retreats": h["retreats"],
					"alive_s": alive / 1000, "level": h["hs"].level})
		out.append(r)
	return out
