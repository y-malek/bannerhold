## One Bannerhold match: the deterministic simulation.
##
## Rules (GDD section 11): fixed tick, integer fixed-point math, one seeded
## generator, every player or AI action is a logged command, checksums.
## The match logic is a port of sim/lane_sim.py, at 20 ticks per second, with
## Castle Fight's rules from GDD v2.12: a builder per side, buildings that can be
## destroyed, the Keep as the only win, overtime from 10:00.
extends RefCounted

const Defs = preload("res://core/defs.gd")
const Rng = preload("res://core/rng.gd")
const Unit = preload("res://core/unit.gd")
const SideState = preload("res://core/side.gd")
const ArchitectAI = preload("res://core/architect_ai.gd")
const Heroes = preload("res://core/heroes.gd")

const TROOP := Defs.Kind.TROOP
const SIEGE := Defs.Kind.SIEGE
const HERO := Defs.Kind.HERO
const TOWER := Defs.Kind.TOWER
const GATE := Defs.Kind.GATE
const KEEP := Defs.Kind.KEEP
const BUILDING := Defs.Kind.BUILDING
const P_SHIELDWALL := SideState.Passive.SHIELDWALL
const P_BONE := SideState.Passive.BONE_HARVEST
const P_FREE := SideState.Passive.FREE_COMPANIES
const P_RAGE := SideState.Passive.BLOODRAGE
const OFF := 1 << 20          # keeps sort keys positive
const BIG := 1 << 40
const MELEE_RANGE := 2000
const HEAL_RANGE := 5000
const DIAG := 1414            # octile distance: a diagonal step costs 1.414
const PLOT_Y := 8000          # the builder's |y| limit (the plots end 7.25 tiles from the path)


## Alive units of one side sorted by x (start-of-tick positions), with sort keys.
class View:
	var keys := PackedInt64Array()
	var units: Array[Unit] = []

	func lo(x: int) -> int:
		return keys.bsearch((x + OFF) << 12, true)

	func hi(x: int) -> int:
		return keys.bsearch(((x + OFF) << 12) | 4095, false)


var d: Defs
var rng: Rng                  # gameplay randomness only
var tick_ms := 50
var t := 0
var tick := 0
var sides: Array[SideState] = []
var bell := 1000
var fc_dmg := 0               # Final Charge damage multiplier now (0 = not started)
var result = null
var next_econ := 0
var next_ai := 0
var next_aura := 0
var ais: Array = [null, null]
var heroes: Heroes
var hero_mode := "standin"
var log: Array = []           # [tick, side, type, arg]
var _queue := {}              # tick -> [[side, type, arg], ...]
var _next_id := 1
var checksums: Array = []     # one per simulated second
var setup: Dictionary
var _light := -1
var _unarmored := -1
var _views: Array[View] = [View.new(), View.new()]
var _tmp: Array[Unit] = []
var _order: Array[Unit] = []
var _sh := 1                  # xorshift32 state for the per-tick action order (seeded from rng)
var diag := false             # record damage and spawns per unit type
var dmg_by := {}
var spawned := {}
var died := {}
var hero_dmg := {}            # diag: "side:hero" -> damage breakdown (_diag_hero)
var _hit_by := {}             # diag: unit id -> {"side:hero": damage not yet credited to "killed"}
var arena = null              # skirmish test mode (see _arena_setup)
var events := [{}, {}]        # first time (ms) of key events per side
var trace := false            # record every build and a 10 s snapshot of each side (tools/econ_diag.py)
var builds: Array = []        # trace: [t, side, type, arg] of each command that succeeded
var snaps: Array = []         # trace: see _snap()
var _arena_total := [0, 0]
var _arena_waves := 0
var _structs: Array = [[], []]  # per side: standing Keep, Gate and towers (on the path), refreshed each tick
var last_sd := 0                # distance to the structure nearest_structure() returned


## setup keys: seed, factions [a, b], elites [id or ""], ai [bool, bool], ai_seed, ai_styles,
## hero_mode ("standin" | "full"), heroes [specs or null], edicts ["" | id],
## conclave [rule ids], balance_patches [tuning only], tick_ms, replay [log rows], defs (optional shared Defs),
## diag, trace [tests only]. An ai_styles entry may be a style array (architect_ai.gd STYLES) [tests only].
func _init(p_setup: Dictionary) -> void:
	setup = p_setup
	var rules: Array = p_setup.get("conclave", [])
	d = p_setup["defs"] if p_setup.has("defs") else Defs.new(rules, p_setup.get("balance_patches", []))
	tick_ms = int(p_setup.get("tick_ms", 50))
	rng = Rng.new(int(p_setup["seed"]))
	hero_mode = String(p_setup.get("hero_mode", "standin"))
	diag = bool(p_setup.get("diag", false))
	trace = bool(p_setup.get("trace", false))
	_light = d.armor_index["light"]
	_unarmored = d.armor_index["unarmored"]
	_sh = rng.next_u32() | 1
	heroes = Heroes.new(self)
	var facs: Array = p_setup["factions"]
	var elites: Array = p_setup.get("elites", ["", ""])
	var edicts: Array = p_setup.get("edicts", ["", ""])
	var hero_specs: Array = p_setup.get("heroes", [null, null])
	for i in 2:
		var s := SideState.new(i, facs[i], d.factions[facs[i]], d.lane)
		s.gold = d.start_gold
		s.last_net = d.base_income
		s.mints_use_tiles = d.mint_uses_tile
		for k in d.armory_tracks:
			s.armory[k] = 0
		for b in ["roaring_cheer", "healing_hymn", "iron_chant"]:
			s.boon_ready[b] = 0
		s.edict = String(edicts[i])
		if String(elites[i]) != "":
			for el in s.f["elites"]:
				if el["id"] == elites[i]:
					s.elite = el
		s.keep = _make(d.keep_tpl, i, s.pos(d.keep_x))
		s.gate = _make(d.gate_tpl, i, s.pos(d.gate_x))
		s.sockets.resize(d.sockets.size())
		s.mint_slots.resize(d.mint_sockets.size())
		s.bx = s.pos(d.builder_start)
		sides.append(s)
		heroes.setup_side(s, hero_specs[i])
	var ai_on: Array = p_setup.get("ai", [true, true])
	var styles: Array = p_setup.get("ai_styles", ["", ""])
	var ai_rng := Rng.new(int(p_setup.get("ai_seed", int(p_setup["seed"]) * 7919 + 17)))
	for i in 2:
		if ai_on[i]:
			ais[i] = ArchitectAI.new(self, i, ai_rng, styles[i] if styles[i] is Array else String(styles[i]))
	for row in p_setup.get("replay", []):
		queue(int(row[0]), int(row[1]), String(row[2]), row[3])
	next_econ = d.econ_tick_ms
	next_ai = 1000
	next_aura = 1000
	heroes.apply_edicts()
	if p_setup.has("arena"):
		_arena_setup(p_setup["arena"])


## Break reference cycles so the match can be freed.
func dispose() -> void:
	for s in sides:
		for h in s.heroes:
			h["ent"] = null
		for u in s.units:
			u.slot = null
			u.hero = null
			u.taunted_by = null
			u.marks.clear()
			u.dots.clear()
		s.units.clear()
		for arr in [s.sockets, s.mint_slots, s.tower_slots.values(), [s.shrine_slot, s.elite_slot]]:
			for r in arr:
				if r != null and r["ent"] != null:
					r["ent"].slot = null
					r["ent"] = null
		for tw in s.towers:
			tw.slot = null
		s.blds.clear()
		s.job = null
		s.jobs.clear()
	heroes.dispose()
	ais = [null, null]


func _make(tpl: Dictionary, side_i: int, x: int) -> Unit:
	var u := Unit.new()
	u.setup(tpl, side_i, x, _next_id)
	_next_id += 1
	return u


# ------------------------------------------------------------------ flow
func run() -> Dictionary:
	while result == null:
		step()
	return result


func step() -> void:
	t += tick_ms
	tick += 1
	if arena != null:
		_arena_step()
		return
	for st in d.siege_bell:
		if t >= st[0]:
			bell = st[1]
	if t >= d.overtime_ms:
		bell = d.overtime_mult + d.overtime_step * ((t - d.overtime_ms) / 60000)
	fc_dmg = 0
	for st in d.final_charge:
		if t >= st["start"]:
			fc_dmg = st["dmg"]
	if t >= next_econ:
		next_econ += d.econ_tick_ms
		_econ_tick()
	_deploy_heroes()
	_apply_queued()
	if t >= next_ai:
		next_ai += 1000
		var order := [0, 1]
		if ais[0] != null and ais[1] != null:
			ais[0].rng.shuffle(order)
		for i in order:
			if ais[i] != null:
				ais[i].decide()
	_builders()
	if t >= next_aura:
		next_aura += 1000
		_auras()
		heroes.second_tick()
		if trace and t % 10000 == 0:
			_snap()
	_spawns()
	_flags()
	heroes.pre_act()
	_act()
	if result == null:
		_checks()
	if result == null and t >= d.stop_ms:
		finish(-1, "stopped")
	if tick % (1000 / tick_ms) == 0:
		checksums.append(checksum())


# ------------------------------------------------------------------ arena
## Skirmish test mode: no economy, AI, structures or returns. Both sides get the
## same units and their heroes at t = 0, plus optional waves; the fight ends when
## one side has no units left or at the time limit.
## spec: {units: [[faction, unit, count, local_x], ...], hero_x, waves, wave_ms, time_ms}
## A row may give a raw unit template instead of a faction: [template, name, count, local_x].
func _arena_setup(spec: Dictionary) -> void:
	arena = spec
	for s in sides:
		s.keep.alive = false
		s.gate.alive = false
		for h in s.heroes:
			_deploy(s, h)
			var e: Unit = h["ent"]
			e.x = s.pos(d.fx(spec.get("hero_x", 24)))
			_arena_total[s.idx] += e.maxhp
	_arena_wave()


func _arena_wave() -> void:
	for s in sides:
		for row in arena["units"]:
			var tpl: Dictionary
			if row[0] is Dictionary:
				tpl = d.unit_template(row[0], String(row[1]))
			else:
				tpl = d.factions[row[0]]["units"][row[1]]
			var before := s.units.size()
			spawn_tpl(s, tpl, int(row[2]), d.fx(row[3]))
			for k in range(before, s.units.size()):
				_arena_total[s.idx] += s.units[k].maxhp
	_arena_waves += 1


func _arena_step() -> void:
	if int(arena.get("waves", 1)) > _arena_waves and t >= _arena_waves * int(arena.get("wave_ms", 20000)):
		_arena_wave()
	if t >= next_aura:
		next_aura += 1000
		heroes.second_tick()
	_flags()
	heroes.pre_act()
	_act()
	var left := [0, 0]
	for s in sides:
		for u in s.units:
			if u.alive:
				left[s.idx] += maxi(0, u.hp)
	var waves_done: bool = _arena_waves >= int(arena.get("waves", 1))
	var a_frac: int = left[0] * 1000 / maxi(1, _arena_total[0])
	var b_frac: int = left[1] * 1000 / maxi(1, _arena_total[1])
	if waves_done and (left[0] == 0 or left[1] == 0):
		finish(0 if left[1] == 0 and left[0] > 0 else (1 if left[0] == 0 and left[1] > 0 else -1), "arena")
	elif t >= int(arena.get("time_ms", 100000)):
		finish(0 if a_frac > b_frac else (1 if b_frac > a_frac else -1), "arena_time")
	if result != null:
		result["margin"] = a_frac - b_frac


# ------------------------------------------------------------------ commands
func queue(at_tick: int, side_i: int, type: String, arg) -> void:
	if not _queue.has(at_tick):
		_queue[at_tick] = []
	_queue[at_tick].append([side_i, type, arg])


func _apply_queued() -> void:
	if not _queue.has(tick):
		return
	for c in _queue[tick]:
		command(c[0], c[1], c[2])
	_queue.erase(tick)


## Apply one command now and log it. Returns false if the command is not legal now.
## A build command pays at once and reserves its socket; the builder walks there and builds (GDD 3.7).
func command(side_i: int, type: String, arg = null) -> bool:
	log.append([tick, side_i, type, arg])
	var ok := _command(side_i, type, arg)
	if ok:
		_event(side_i, type)
		if trace:
			builds.append([t, side_i, type, arg])
		var s: SideState = sides[side_i]
		var takes_tile: bool = type in ["barracks", "workshop", "sanctum"] or (type == "mint" and d.mint_uses_tile)
		if takes_tile and s.tiles_used() >= build_tiles(s):
			_event(side_i, "grid_full")
	return ok


func _event(side_i: int, name: String) -> void:
	if not events[side_i].has(name):
		events[side_i][name] = t


## Build tiles this side may use (an Edict can add one; the layout has spare cells).
func build_tiles(s: SideState) -> int:
	return mini(heroes.side_int(s, "build_tiles", d.build_tiles), s.sockets.size())


## First free build tile, or `want` if it is free; -1 if none.
func free_socket(s: SideState, want := -1) -> int:
	var n := build_tiles(s)
	if want >= 0:
		return want if want < n and s.sockets[want] == null else -1
	for i in n:
		if s.sockets[i] == null:
			return i
	return -1


func _free_mint_slot(s: SideState, want := -1) -> int:
	if want >= 0:
		return want if want < s.mint_slots.size() and s.mint_slots[want] == null else -1
	for i in s.mint_slots.size():
		if s.mint_slots[i] == null:
			return i
	return -1


## The optional socket in a command argument: [line, socket] for barracks, a bare socket for the others.
static func _arg_at(arg, i: int) -> int:
	if arg is Array:
		return int(arg[i]) if arg.size() > i else -1
	return -1 if arg == null or i > 0 else int(arg)


func _command(side_i: int, type: String, arg) -> bool:
	var s: SideState = sides[side_i]
	var f: Dictionary = s.f
	match type:
		"barracks":
			var line_i: int = int(arg[0]) if arg is Array else int(arg)
			var line: Dictionary = f["lines"][line_i]
			var cost: int = heroes.side_cost(s, "t1_barracks_cost", line["cost"])
			var si := free_socket(s, _arg_at(arg, 1))
			if si < 0 or not _pay(s, cost):
				return false
			_place_order(s, {"type": "barracks", "line": line_i, "up": false, "timer": 0, "invested": cost, "spawns": 0}, "socket", si)
		"upgrade":
			var si := int(arg)
			var b = s.sockets[si] if si >= 0 and si < s.sockets.size() else null
			if b == null or b["type"] != "barracks" or not b["done"]:
				return false
			var cost: int = heroes.side_cost(s, "upgrade_cost", f["lines"][b["line"]]["up_cost"])
			if b["up"] or t < d.upgrade_unlock or not _pay(s, cost):
				return false
			b["up"] = true
			b["invested"] += cost
			var e: Unit = b["ent"]
			e.maxhp += cost * d.bld_hp_per_gold
			e.hp += cost * d.bld_hp_per_gold
		"workshop":
			var cost: int = heroes.side_cost(s, "workshop_cost", f["workshop"]["cost"])
			var si := free_socket(s, _arg_at(arg, 0))
			if si < 0 or s.count_type("workshop") >= 2 or not _pay(s, cost):
				return false
			_place_order(s, {"type": "workshop", "timer": 0, "invested": cost}, "socket", si)
		"sanctum":
			var si := free_socket(s, _arg_at(arg, 0))
			if si < 0 or s.count_type("sanctum") > 0 or not _pay(s, f["sanctum"]["cost"]):
				return false
			_place_order(s, {"type": "sanctum", "timer": f["sanctum"].get("every_s", 1000), "invested": f["sanctum"]["cost"]}, "socket", si)
		"mint":
			if t < d.mint_unlock or s.count_type("mint") >= heroes.side_int(s, "mint_max", d.mint_max):
				return false
			var si := free_socket(s, _arg_at(arg, 0)) if d.mint_uses_tile else _free_mint_slot(s, _arg_at(arg, 0))
			if si < 0 or not _pay(s, d.mint_cost):
				return false
			_place_order(s, {"type": "mint", "invested": d.mint_cost}, "socket" if d.mint_uses_tile else "mint", si)
		"armory":
			var lvl: int = s.armory[arg]
			if t < d.armory_unlock or lvl >= d.armory_costs.size() or not _pay(s, d.armory_costs[lvl]):
				return false
			s.armory[arg] = lvl + 1
			s.stats["armory_levels"] += 1
		"elite":
			if s.elite == null or s.elite_slot != null or t < d.elite_unlock or not _pay(s, s.elite["cost"]):
				return false
			_place_order(s, {"type": "elite", "timer": 0, "invested": s.elite["cost"]}, "elite", 0)
		"tower":
			var cost: int = heroes.side_cost(s, "tower_cost", f["tower"]["cost"])
			var want := _arg_at(arg, 0)
			var slot := -1
			for i in heroes.side_int(s, "tower_slots", d.tower_slots):
				if not s.tower_slots.has(i) and (want < 0 or want == i):
					slot = i
					break
			if slot < 0 or not _pay(s, cost):
				return false
			_place_order(s, {"type": "tower", "invested": cost}, "tower", slot)
		"buyout":
			var h: Dictionary = s.heroes[int(arg)]
			if h["state"] != "dead" or h["ready"] - t <= d.buyout_min_wait:
				return false
			var cost := hero_cost(s, h)
			if not _pay(s, cost):
				return false
			if s.free_respawns > 0:
				s.free_respawns -= 1
			s.stats["buyouts"] += 1
			_deploy(s, h)
		"shrine":
			if s.shrine_slot != null or s.favor < d.favor["shrine_cost"]:
				return false
			s.favor -= d.favor["shrine_cost"]
			_place_order(s, {"type": "shrine", "invested": 0}, "shrine", 0)
		"boon":
			return _boon(s, String(arg))
		"wrathfall":
			if s.wrath_used or t < heroes.side_int(s, "wrathfall_unlock_s", d.wrath["unlock"]):
				return false
			s.wrath_used = true
			s.stats["wrathfall_used"] = 1
			_wrathfall(s, int(arg))
		"repair":
			var e: Unit = structure_by_key(s, String(arg))
			if e == null or not e.alive or e.hp >= e.maxhp:
				return false
			s.jobs.append({"do": "repair", "key": String(arg)})
		"move":
			s.jobs.append({"do": "move", "x": clampi(int(arg[0]), d.premises_lo, d.premises_hi),
					"y": clampi(int(arg[1]), -PLOT_Y, PLOT_Y)})
		_:
			push_error("unknown command %s" % type)
			return false
	return true


func _pay(s: SideState, cost: int) -> bool:
	if s.gold < cost:
		return false
	s.gold -= cost
	return true


# ------------------------------------------------------------------ buildings and the builder
## Reserve a socket for a paid building and queue the builder's job.
func _place_order(s: SideState, rec: Dictionary, place: String, idx: int) -> void:
	rec["place"] = place
	rec["idx"] = idx
	rec["ent"] = null
	rec["done"] = false
	match place:
		"socket":
			s.sockets[idx] = rec
		"mint":
			s.mint_slots[idx] = rec
		"tower":
			s.tower_slots[idx] = rec
		"shrine":
			s.shrine_slot = rec
		"elite":
			s.elite_slot = rec
	s.jobs.append({"do": "build", "rec": rec})


## World x, y and half footprint of a record's socket.
func rec_pos(s: SideState, rec: Dictionary) -> Vector3i:
	var i: int = rec["idx"]
	match String(rec["place"]):
		"socket":
			return Vector3i(s.pos(d.sockets[i][0]), d.sockets[i][1], d.socket_half)
		"mint":
			return Vector3i(s.pos(d.mint_sockets[i][0]), d.mint_sockets[i][1], d.socket_half)
		"tower":
			return Vector3i(s.pos(d.tower_x[i % d.tower_x.size()]), 0, 0)
		"shrine":
			return Vector3i(s.pos(d.shrine_pos[0]), d.shrine_pos[1], d.large_half)
	return Vector3i(s.pos(d.elite_pos[0]), d.elite_pos[1], d.large_half)


## The builder has finished a building: it stands, can be attacked, pays income and spawns.
func _complete(s: SideState, rec: Dictionary) -> void:
	rec["done"] = true
	var type: String = rec["type"]
	var p := rec_pos(s, rec)
	if type == "tower":
		var tw := _make(s.f["tower"], s.idx, p.x)
		heroes.apply_structure_mods(s, tw)
		tw.slot = rec
		rec["ent"] = tw
		s.towers.append(tw)
		s.stats["towers_built"] += 1
		return
	var e := _make(d.bld_tpl, s.idx, p.x)
	e.y = p.y
	e.half = p.z
	e.name = type
	e.maxhp = d.shrine_hp if type == "shrine" else rec["invested"] * d.bld_hp_per_gold
	e.hp = e.maxhp
	e.slot = rec
	rec["ent"] = e
	s.blds.append(e)
	match type:
		"barracks":
			rec["timer"] = s.f["lines"][rec["line"]]["spawn"] / 2
			s.barracks.append(rec)
		"workshop":
			rec["timer"] = s.f["workshop"]["spawn"] / 2
			s.workshops.append(rec)
		"sanctum":
			s.sanctum = rec
		"mint":
			s.mints += 1
			s.stats["mints_built"] += 1
			if s.mints == 2 and s.stats["second_mint_s"] < 0:
				s.stats["second_mint_s"] = t / 1000
		"elite":
			rec["timer"] = s.elite["spawn"] / 2
			s.elite_hall = rec
			s.stats["elite_hall_built"] = 1
		"shrine":
			_raise_shrine(s)


## A building was destroyed: it stops spawning and paying, and its socket is free again (GDD 3.8).
func _lost(s: SideState, rec: Dictionary) -> void:
	var e: Unit = rec["ent"]
	_drop(s.blds, e)
	e.slot = null
	rec["ent"] = null
	match String(rec["place"]):
		"socket":
			s.sockets[rec["idx"]] = null
		"mint":
			s.mint_slots[rec["idx"]] = null
		"shrine":
			s.shrine_slot = null
		"elite":
			s.elite_slot = null
	match String(rec["type"]):
		"barracks":
			_drop(s.barracks, rec)
		"workshop":
			_drop(s.workshops, rec)
		"sanctum":
			s.sanctum = null
		"mint":
			s.mints -= 1
		"elite":
			s.elite_hall = null
		"shrine":
			s.shrine = false
	s.stats["buildings_lost"] += 1


## Remove x itself (not an equal value) from arr.
static func _drop(arr: Array, x) -> void:
	for i in arr.size():
		if is_same(arr[i], x):
			arr.remove_at(i)
			return


## A structure by key: keep, gate, tower:<slot>, socket:<i>, mint:<i>, shrine, elite. Null if nothing stands there.
func structure_by_key(s: SideState, key: String) -> Unit:
	if key == "keep":
		return s.keep
	if key == "gate":
		return s.gate
	var parts := key.split(":")
	var i := int(parts[1]) if parts.size() > 1 else 0
	var rec = null
	match parts[0]:
		"tower":
			rec = s.tower_slots.get(i)
		"socket":
			rec = s.sockets[i] if i >= 0 and i < s.sockets.size() else null
		"mint":
			rec = s.mint_slots[i] if i >= 0 and i < s.mint_slots.size() else null
		"shrine":
			rec = s.shrine_slot
		"elite":
			rec = s.elite_slot
	return null if rec == null else rec["ent"]


## The key of a standing structure (the inverse of structure_by_key).
func key_of(s: SideState, e: Unit) -> String:
	if e == s.keep:
		return "keep"
	if e == s.gate:
		return "gate"
	var rec: Dictionary = e.slot
	if rec["place"] == "shrine" or rec["place"] == "elite":
		return rec["place"]
	return "%s:%d" % [rec["place"], rec["idx"]]


## The builders (GDD 3.7): one job at a time, oldest first. Jobs come only from logged
## commands, so replays move the builder the same way.
func _builders() -> void:
	for s in sides:
		if s.job == null:
			if s.jobs.is_empty():
				continue
			s.job = s.jobs.pop_front()
		var j: Dictionary = s.job
		var step: int = d.builder_speed * tick_ms / 1000
		match String(j["do"]):
			"build":
				if j.has("left"):
					j["left"] -= tick_ms
					if j["left"] <= 0:
						_complete(s, j["rec"])
						s.job = null
				else:
					var p := rec_pos(s, j["rec"])
					if _walk_builder(s, p.x, p.y, p.z, step):
						j["left"] = d.build_ms
			"repair":
				var e: Unit = structure_by_key(s, j["key"])
				if e == null or not e.alive or e.hp >= e.maxhp or s.gold <= 0:
					s.job = null
				elif _walk_builder(s, e.x, e.y, e.half, step):
					var amt := mini(d.repair_rate * tick_ms / 1000, e.maxhp - e.hp)
					var cost := amt * d.repair_gold / 1000
					if cost > s.gold:
						cost = s.gold
						amt = cost * 1000 / d.repair_gold
					s.gold -= cost
					e.hp += amt
					s.repaired += amt
			"move":
				if _walk_builder(s, s.pos(j["x"]), j["y"], 0, step):
					s.job = null


## Walk the builder toward a footprint until it is within reach. Returns true once it is there.
func _walk_builder(s: SideState, gx: int, gy: int, half: int, step: int) -> bool:
	var tx := clampi(s.bx, gx - half, gx + half)
	var ty := clampi(s.by, gy - half, gy + half)
	var dist := oct(absi(tx - s.bx), absi(ty - s.by))
	if dist <= d.builder_reach:
		return true
	var p := oct_toward(s.bx, s.by, tx, ty, mini(step, dist - d.builder_reach))
	# It never leaves its Keep premises (GDD 3.1).
	s.bx = s.pos(clampi(s.local(p.x), d.premises_lo, d.premises_hi))
	s.by = clampi(p.y, -PLOT_Y, PLOT_Y)
	return false


## Octile distance: an integer stand-in for the straight line (within 8%).
static func oct(ax: int, ay: int) -> int:
	return maxi(ax, ay) + mini(ax, ay) * (DIAG - 1000) / 1000


## One move from (px, py) toward (tx, ty) along an octile path, diagonal first; never past the target.
static func oct_toward(px: int, py: int, tx: int, ty: int, step: int) -> Vector2i:
	var dx := tx - px
	var dy := ty - py
	var ax := absi(dx)
	var ay := absi(dy)
	var diag := mini(ax, ay)
	var dcost := diag * DIAG / 1000
	if step <= dcost:
		var k := step * 1000 / DIAG
		return Vector2i(px + signi(dx) * k, py + signi(dy) * k)
	step -= dcost
	return Vector2i(px + signi(dx) * (diag + mini(ax - diag, step)), py + signi(dy) * (diag + mini(ay - diag, step)))


# ------------------------------------------------------------------ heroes
func hero_cost(s: SideState, h: Dictionary) -> int:
	var cost: int = maxi(h["buyout_min"], d.buyout_ticks * s.last_net)
	cost = cost * (1000 + d.buyout_step * (int(h["deaths"]) - 1)) / 1000
	if s.ptype == P_FREE:
		cost = cost * s.f["passive"]["respawn_cost_mult"] / 1000
	cost = heroes.side_cost(s, "buyout_cost", cost)
	if s.free_respawns > 0:
		cost = 0
	return cost


func _deploy_heroes() -> void:
	for s in sides:
		for hi in s.heroes.size():
			var h: Dictionary = s.heroes[hi]
			var state: String = h["state"]
			if state == "alive":
				continue
			var req = s.f["hero_requires"].get(str(hi))
			if req == "sanctum" and s.sanctum == null:
				continue
			if state == "unsummoned":
				if t >= d.hero_unlock and not s.barracks.is_empty():
					_deploy(s, h)
			elif state == "dead" and t >= h["ready"]:
				_deploy(s, h)


func _deploy(s: SideState, h: Dictionary) -> void:
	var e := _make(h["tpl"], s.idx, s.pos(d.spawn_x))
	e.kind = HERO
	e.slot = h
	h["ent"] = e
	h["state"] = "alive"
	heroes.on_deploy(s, h, e)
	if s.shrine and s.f["shrine"]["type"] == "hero_oath":
		var m: int = s.f["shrine"]["hero_mult"]
		e.dmg_mult = e.dmg_mult * m / 1000
		e.maxhp = e.maxhp * m / 1000
		e.hp = e.maxhp
	s.units.append(e)


## Bring a fallen hero back now at x with a fraction of max HP (Rebirth, Sunrise).
func revive(s: SideState, h: Dictionary, x: int, hp_pct: int) -> void:
	_deploy(s, h)
	var e: Unit = h["ent"]
	e.x = x
	e.hp = maxi(1000, e.maxhp * hp_pct / 1000)


func view_of(side_i: int) -> View:
	return _views[side_i]


func _raise_shrine(s: SideState) -> void:
	s.shrine = true
	var sh: Dictionary = s.f["shrine"]
	if sh["type"] == "hero_oath":
		s.free_respawns += int(sh["free_respawn"])
		for h in s.heroes:
			if h["ent"] != null:
				var e: Unit = h["ent"]
				e.dmg_mult = e.dmg_mult * sh["hero_mult"] / 1000
				e.maxhp = e.maxhp * sh["hero_mult"] / 1000
				e.hp = e.hp * sh["hero_mult"] / 1000
	elif sh["type"] == "war_frenzy":
		for u in s.units:
			if u.kind == TROOP or u.kind == SIEGE:
				u.cd_mult = u.cd_mult * sh["atk_speed_mult"] / 1000
				u.spd = u.spd * sh["move_mult"] / 1000


func _boon(s: SideState, name: String) -> bool:
	var spec: Dictionary = d.boons[name]
	if (spec.get("requires_shrine", false) and not s.shrine) or s.favor < spec["cost"] or t < s.boon_ready[name]:
		return false
	s.favor -= spec["cost"]
	s.boon_ready[name] = t + spec["cooldown_s"]
	s.stats["boons_used"] += 1
	match name:
		"roaring_cheer":
			s.rally_until = t + spec["duration_s"]
		"healing_hymn":
			for u in s.units:
				if u.alive:
					u.hp = mini(u.maxhp, u.hp + heal_amount(u, heroes.side_heal(s, u.maxhp * spec["heal_pct"] / 1000)))
		"iron_chant":
			s.chant_until = t + spec["duration_s"]
	return true


func _wrathfall(s: SideState, at_x: int) -> void:
	var enemy: SideState = sides[1 - s.idx]
	var w := d.wrath
	for v in enemy.units.duplicate():
		if v.alive and absi(v.x - at_x) <= w["radius"]:
			var dmg: int
			if v.kind == HERO:
				dmg = w["hero_pct"] * v.maxhp / 1000
			else:
				dmg = w["troop_dmg"] + w["troop_pct"] * v.maxhp / 1000
			v.hp -= dmg
			if v.hp <= 0:
				kill(v, null, false)


# ------------------------------------------------------------------ spawning
func spawn(s: SideState, unit_key: String, count: int, local_x := -1, mods := {}, raised := false) -> void:
	spawn_tpl(s, s.f["units"][unit_key], count, local_x, mods, raised)


func spawn_tpl(s: SideState, tpl: Dictionary, count: int, local_x := -1, mods := {}, raised := false) -> void:
	var base := d.spawn_x if local_x < 0 else local_x
	var frenzy: bool = s.shrine and s.f["shrine"]["type"] == "war_frenzy"
	for i in count:
		var e := _make(tpl, s.idx, s.pos(base) + rng.range_int(-600, 600))
		e.t_atk = rng.range_int(0, maxi(0, e.cd - 1))
		e.raised = raised
		e.is_elite = mods.has("elite")
		if diag:
			var sk := "%d:%s" % [s.idx, e.name]
			spawned[sk] = spawned.get(sk, 0) + 1
		if mods.has("hp"):
			e.hp = e.hp * mods["hp"] / 1000
			e.maxhp = e.hp
			e.dmg_mult = e.dmg_mult * mods["dmg"] / 1000
		if e.kind == TROOP or e.kind == SIEGE:
			e.dmg_mult = e.dmg_mult * (1000 + d.armory_tracks["keen_edges"] * s.armory["keen_edges"]) / 1000
			e.ward += d.armory_tracks["stout_plate"] * s.armory["stout_plate"]
			if frenzy:
				e.cd_mult = e.cd_mult * s.f["shrine"]["atk_speed_mult"] / 1000
				e.spd = e.spd * s.f["shrine"]["move_mult"] / 1000
			heroes.apply_troop_mods(s, e)
		s.units.append(e)


func _spawns() -> void:
	if t < d.muster_ms:
		return
	# One pass: troop Supply per side, and enemy units pressing each Gate.
	var troops := [0, 0]
	var press := [0, 0]
	var gx8 := d.gate_x + 8000
	for s in sides:
		var other: SideState = sides[1 - s.idx]
		for u in s.units:
			if not u.alive:
				continue
			if u.kind <= SIEGE:
				troops[s.idx] += u.supply
			if other.local(u.x) < gx8:
				press[other.idx] += 1
	for s in sides:
		var f: Dictionary = s.f
		var rate := d.muster_mult if press[s.idx] >= d.muster_min and t < d.muster_until else 1000
		rate = rate * (1000 + d.armory_tracks["swift_drills"] * s.armory["swift_drills"]) / 1000
		var cap := d.unit_cap
		var fc = null
		for st in d.final_charge:
			if t >= st["start"]:
				fc = st
		if fc != null:
			rate = rate * fc["spawn"] / 1000
			cap += fc["cap"]
		if troops[s.idx] >= cap:
			rate = 0
		var dt := tick_ms * rate / 1000
		for bk in s.barracks:
			bk["timer"] -= dt
			if bk["timer"] > 0:
				continue
			var line: Dictionary = f["lines"][bk["line"]]
			bk["timer"] += line["spawn"]
			bk["spawns"] += 1
			var extra := 0
			if s.shrine and f["shrine"]["type"] == "duplicate_spawn" and bk["spawns"] % int(f["shrine"]["every_n"]) == 0:
				extra = 1
			if bk["up"] and line.has("up"):
				var up: Dictionary = line["up"]
				spawn(s, up["unit"], up["count"] + extra)
				if up.has("extra"):
					spawn(s, up["extra"]["unit"], up["extra"]["count"])
			else:
				var mods := {}
				if bk["up"] and line.has("oath"):
					mods = {"hp": line["oath"]["hp"], "dmg": line["oath"]["dmg"]}
				spawn(s, line["unit"], line["count"] + extra, -1, mods)
		if s.elite_hall != null:
			s.elite_hall["timer"] -= dt
			if s.elite_hall["timer"] <= 0:
				s.elite_hall["timer"] += s.elite["spawn"]
				spawn(s, s.elite["unit"], s.elite["count"], -1, {"elite": true})
		for w in s.workshops:
			w["timer"] -= tick_ms
			if w["timer"] <= 0:
				w["timer"] += f["workshop"]["spawn"]
				spawn(s, f["workshop"]["unit"], f["workshop"]["count"])
		if s.ptype == P_BONE:
			var p: Dictionary = f["passive"]
			var thr: int = int(f["shrine"]["threshold"]) if s.shrine else int(p["threshold"])
			while s.bones >= thr and _non_hero_supply(s) < d.unit_cap:
				s.bones -= thr
				spawn(s, p["raise_unit"], int(p["raise_count"]), d.gate_x, {}, true)
				if s.shrine:
					spawn(s, f["shrine"]["extra_unit"], 1, d.gate_x, {}, true)


func _non_hero_supply(s: SideState) -> int:
	var n := 0
	for u in s.units:
		if u.alive and u.kind != HERO:
			n += u.supply
	return n


# ------------------------------------------------------------------ economy
func _econ_tick() -> void:
	var rates := d.income_rate
	for s in sides:
		var untaxed := 0
		for bk in s.barracks:
			untaxed += bk["invested"] * rates["barracks"] / 1000
		for w in s.workshops:
			untaxed += w["invested"] * rates["workshop"] / 1000
		if s.elite_hall != null:
			untaxed += s.elite_hall["invested"] * rates["barracks"] / 1000
		if s.sanctum != null:
			untaxed += s.f["sanctum"]["cost"] * rates["sanctum"] / 1000
		for tw in s.towers:
			if tw.alive:
				untaxed += s.f["tower"]["cost"] * rates["tower"] / 1000
		var mint_income: int = s.mints * d.mint_cost * rates["mint"] / 1000
		var net := 0
		if d.mint_taxed:
			untaxed += mint_income
		else:
			net += mint_income
		var lo := 0
		for br in d.tax_brackets:
			var hi: int = br[0]
			var part := maxi(0, mini(untaxed, hi) - lo)
			net += part * (1000 - br[1]) / 1000
			lo = hi
			if untaxed <= hi:
				break
		net += heroes.side_cost(s, "base_income", d.base_income)
		if s.sanctum != null and s.f["sanctum"]["type"] == "hero_pay":
			var alive := 0
			for h in s.heroes:
				if h["state"] == "alive":
					alive += 1
			net += alive * s.f["sanctum"]["gold_per_hero_tick"]
		s.gold += net
		s.gold_earned += net
		s.last_net = net
	# The Banner: the side with more Supply near midfield holds it (Favor and damage; no points since v2.12).
	var near := [0, 0]
	for s in sides:
		for u in s.units:
			if u.alive and absi(u.x - d.mid) <= d.banner_radius:
				near[s.idx] += heroes.banner_supply(u)
	var holder := -1
	if near[0] > near[1]:
		holder = 0
	elif near[1] > near[0]:
		holder = 1
	for s in sides:
		s.banner_held = holder == s.idx
	if holder >= 0:
		var hs: SideState = sides[holder]
		hs.stats["banner_checks"] += 1
		gain_favor(hs, d.favor["control"] + heroes.banner_bonus_favor(hs))


func gain_favor(s: SideState, amount: int) -> void:
	var a: int = heroes.side_cost(s, "favor_gain", amount)
	s.favor += a
	s.favor_earned += a


# ------------------------------------------------------------------ combat
func deal(att: Unit, tgt: Unit, amount := -1, atk := -1, true_dmg := false, source := "") -> void:
	if not tgt.alive:
		return
	var a := att.atk if atk < 0 else atk
	if atk < 0 and att.hero != null:
		a = heroes.weapon_atk(att, tgt, a)
	var dmg := (att.dmg if amount < 0 else amount) * att.dmg_mult / 1000
	var s: SideState = sides[att.side]
	var akind := att.kind
	if akind <= HERO:
		if s.ptype == P_RAGE and akind != HERO:
			var missing := 1000 - att.hp * 1000 / att.maxhp
			dmg = dmg * (1000 + mini(s.p_rage_max, missing * s.p_rage_per / 1000)) / 1000
		if att.banner:
			dmg = dmg * (1000 + s.p_banner_bonus) / 1000
		if fc_dmg > 0:
			dmg = dmg * fc_dmg / 1000
		if s.banner_held:
			dmg = dmg * (1000 + d.banner_holder_bonus) / 1000
		if t < s.rally_until:
			dmg = dmg * (1000 + d.boons["roaring_cheer"]["dmg_bonus"]) / 1000
		if att.aura_dmg != 1000:
			dmg = dmg * att.aura_dmg / 1000
		if not att.out_mods.is_empty():
			dmg = heroes.troop_outgoing(att, tgt, dmg)
		if not att.buffs.is_empty():
			dmg = dmg * (1000 + heroes.buff_sum(att, "damage")) / 1000
		if att.hero != null:
			dmg = heroes.outgoing(att, tgt, dmg, source)
	var tkind := tgt.kind
	var exposed: bool = tkind == KEEP and sides[tgt.side].breached
	if tgt.hero != null and not true_dmg and source == "" and akind <= HERO and heroes.dodged(tgt):
		return
	if not true_dmg:
		var ward := 0 if exposed else tgt.ward
		if tgt.hero != null:
			ward = heroes.ward_of(tgt, ward)
		ward = maxi(0, ward)
		dmg = dmg * d.matrix[a][tgt.arm] / 1000
		dmg = dmg * d.ward_k / (ward + d.ward_k)
	if exposed:
		dmg = dmg * d.breach_keep_mult / 1000
	if tkind >= TOWER:
		dmg = dmg * bell / 1000
		if tkind == GATE and not d.gate_breakers.has(akind):
			dmg = dmg * d.gate_troop_mult / 1000
	if tgt.shield:
		dmg = dmg * (1000 - sides[tgt.side].p_reduction) / 1000
	if tkind <= HERO:
		# Units die k times faster against everything; heals and shields scale with it (heal_amount), so every matchup
		# and healer keeps its strength relative to the others (match.unit_damage_mult; GDD 15.4 #18).
		dmg = dmg * d.unit_dmg_mult / 1000
		var own: SideState = sides[tgt.side]
		if t < d.home_until and own.local(tgt.x) < d.gate_x + d.home_reach:
			dmg = dmg * (1000 - d.home_reduction) / 1000
		if tgt.aura_taken != 1000:
			dmg = dmg * tgt.aura_taken / 1000
		if t < own.chant_until:
			dmg = dmg * (1000 + d.boons["iron_chant"]["damage_taken_add"]) / 1000
		if not tgt.marks.is_empty():
			dmg = heroes.apply_marks(att, tgt, dmg)
		if tgt.taunted_by != null:
			dmg = heroes.taunt_bonus(tgt, dmg)
		if not tgt.buffs.is_empty():
			dmg = dmg * maxi(0, 1000 + heroes.buff_sum(tgt, "damage_taken")) / 1000
		if tgt.hero != null:
			dmg = heroes.incoming(att, tgt, dmg)
		if tgt.shield_hp > 0:
			if t < tgt.shield_until:
				var absorbed := mini(tgt.shield_hp, dmg)
				tgt.shield_hp -= absorbed
				dmg -= absorbed
			else:
				tgt.shield_hp = 0
	if dmg <= 0:
		return
	if tgt.block_big > 0 and not tgt.block_used and dmg * 1000 > tgt.maxhp * tgt.block_big:
		tgt.block_used = true
		return
	tgt.hp -= dmg
	if diag:
		var dk := "%d:%s" % [att.side, att.name]
		dmg_by[dk] = dmg_by.get(dk, 0) + dmg / 1000
		if akind == HERO or tkind == HERO:
			_diag_hero(att, tgt, dmg, a, source)
	if att.rot and tkind <= HERO:
		tgt.rot_until = t + att.rot_s
	if att.hero != null:
		att.hero.dealt += dmg
	if tgt.hp <= 0:
		if tgt.hero != null and heroes.try_survive(tgt):
			return
		kill(tgt, att)
	elif tgt.hero != null:
		heroes.on_damaged(tgt, att, dmg)


func kill(ent: Unit, att: Unit = null, bounty := true) -> void:
	if not ent.alive:
		return
	ent.alive = false
	if diag:
		var kk := "%d:%s" % [ent.side, ent.name]
		died[kk] = died.get(kk, 0) + 1
		_diag_credit(ent.id, "killed")
		if att != null and att.kind == HERO:
			var h: Dictionary = hero_dmg.get_or_add("%d:%s" % [att.side, att.name], {})
			var ck: String = "kills:%s/%s" % [Heroes.KIND_NAMES[ent.kind], d.armor_names[ent.arm]]
			h[ck] = h.get(ck, 0) + 1
			h["kill_dps"] = h.get("kill_dps", 0) + _diag_dps(ent)
	var owner: SideState = sides[ent.side]
	var enemy: SideState = sides[1 - ent.side]
	if ent.kind == TROOP or ent.kind == SIEGE:
		if bounty:
			enemy.gold += ent.bounty
			enemy.gold_earned += ent.bounty
		gain_favor(enemy, d.favor["troop_kill"])
		if not ent.raised:
			for s in sides:
				if s.ptype == P_BONE and s.local(ent.x) < d.mid:
					s.bones += 1
		if ent.death_aoe > 0:
			var hit: Array[Unit] = []
			for v in enemy.units:
				if v.alive and absi(v.x - ent.x) <= ent.death_r:
					hit.append(v)
			hit.sort_custom(func(p, q): return absi(p.x - ent.x) < absi(q.x - ent.x) or (absi(p.x - ent.x) == absi(q.x - ent.x) and p.id < q.id))
			for i in mini(d.death_burst_max, hit.size()):
				deal(ent, hit[i], ent.death_aoe, -1, true)
		if att != null and att.raise_unit != "" and att.t_raise <= 0 and att.alive and ent.side != att.side:
			var aside: SideState = sides[att.side]
			spawn(aside, att.raise_unit, 1, aside.local(ent.x), {}, true)
			att.t_raise = att.raise_cd
	elif ent.kind == HERO:
		if bounty:
			var bb: int = d.hero_bounty + heroes.kill_bounty_bonus(enemy, att)
			enemy.gold += bb
			enemy.gold_earned += bb
		gain_favor(enemy, d.favor["hero_kill"])
		enemy.stats["hero_kills"] += 1
		owner.stats["hero_deaths"] += 1
		var h: Dictionary = ent.slot
		h["state"] = "dead"
		h["deaths"] += 1
		if h.get("role", "") == "vanguard":
			owner.stats["vanguard_deaths"] += 1
		var delay: int = d.free_return + d.free_return_per_death * (int(h["deaths"]) - 1)
		if owner.ptype == P_FREE:
			delay = delay * owner.f["passive"]["respawn_delay_mult"] / 1000
		if owner.sanctum != null and owner.f["sanctum"]["type"] == "hero_pay":
			delay = delay * owner.f["sanctum"]["respawn_delay_mult"] / 1000
		h["ready"] = t + heroes.return_delay(owner, h, delay)
		if arena != null:
			h["ready"] = BIG
		h["ent"] = null
		heroes.on_hero_death(owner, h, ent)
	elif ent.kind == TOWER or ent.kind == GATE:
		gain_favor(enemy, d.favor["structure_kill"])
		if ent.kind == GATE:
			owner.stats["gate_lost"] = 1
			_event(enemy.idx, "enemy_gate_down")
		elif ent.slot != null:
			owner.tower_slots.erase(ent.slot["idx"])
			ent.slot["ent"] = null
			ent.slot = null
	elif ent.kind == BUILDING:
		_lost(owner, ent.slot)
		_event(enemy.idx, "enemy_building_down")
	elif ent.kind == KEEP:
		finish(1 - ent.side, "keep")
	if att != null and att.hero != null:
		heroes.on_kill(att, ent)


## Diag: a hero's damage by target ("to:kind/armor") and by source ("src:skill/attack"),
## without overkill; overkill apart; damage taken by a hero per attacker kind.
## Damage to a unit is credited to "killed" when it dies (by any hand), else to "survived".
## "threat" weights damage by the target's weapon damage per second (average = threat / damage).
## trace: [t_s, side, gold, gold_earned, troop supply, troop HP, troop DPS, front (tiles from own Keep),
## barracks, upgraded, workshops, mints, sanctum, towers alive, armory levels, gate HP ‰, keep HP ‰].
## Troops leave out heroes; HP and DPS are whole units, without Armory or aura bonuses.
func _snap() -> void:
	for s in sides:
		var sup := 0
		var hp := 0
		var dps := 0
		var front := 0
		for u in s.units:
			if u.alive and u.kind != HERO:
				sup += u.supply
				hp += u.hp
				dps += u.dmg * u.dmg_mult / maxi(1, u.cd)
				front = maxi(front, s.local(u.x))
		var up := 0
		for b in s.barracks:
			up += int(b["up"])
		var tw := 0
		for x in s.towers:
			tw += int(x.alive)
		var arm := 0
		for k in s.armory:
			arm += s.armory[k]
		snaps.append([t / 1000, s.idx, s.gold / 1000, s.gold_earned / 1000, sup / 1000, hp / 1000, dps / 1000, front / 1000,
				s.barracks.size(), up, s.workshops.size(), s.mints, int(s.sanctum != null), tw, arm,
				maxi(0, s.gate.hp) * 1000 / s.gate.maxhp, maxi(0, s.keep.hp) * 1000 / s.keep.maxhp])


func _diag_hero(att: Unit, tgt: Unit, dmg: int, a: int, source: String) -> void:
	if tgt.kind == HERO:
		var th: Dictionary = hero_dmg.get_or_add("%d:%s" % [tgt.side, tgt.name], {})
		var tk: String = "taken:" + Heroes.KIND_NAMES[att.kind]
		th[tk] = th.get(tk, 0) + dmg
	if att.kind != HERO:
		return
	var hk := "%d:%s" % [att.side, att.name]
	var h: Dictionary = hero_dmg.get_or_add(hk, {})
	var over := maxi(0, -tgt.hp)
	var eff := dmg - over
	var to: String = "to:%s/%s" % [Heroes.KIND_NAMES[tgt.kind], d.armor_names[tgt.arm]]
	h[to] = h.get(to, 0) + eff
	var src: String = "src:%s/%s" % ["weapon" if source == "" else source, d.atk_names[a]]
	h[src] = h.get(src, 0) + eff
	h["overkill"] = h.get("overkill", 0) + over
	h["threat"] = h.get("threat", 0) + eff * _diag_dps(tgt) / 1000
	var pend: Dictionary = _hit_by.get_or_add(tgt.id, {})
	pend[hk] = pend.get(hk, 0) + eff


## Weapon damage per second of a unit (milli), before armor.
func _diag_dps(u: Unit) -> int:
	return u.dmg * u.dmg_mult / maxi(1, u.cd)


func _diag_credit(uid: int, bucket: String) -> void:
	var pend = _hit_by.get(uid)
	if pend == null:
		return
	for hk in pend:
		hero_dmg[hk][bucket] = hero_dmg[hk].get(bucket, 0) + pend[hk]
	_hit_by.erase(uid)


func heal_amount(tgt: Unit, amount: int) -> int:
	amount = amount * d.unit_dmg_mult / 1000        # heals keep pace with the damage units take (deal)
	if t < tgt.rot_until:
		return amount * (1000 - d.rot_heal_cut) / 1000
	return amount


## Standing structures on the path: towers, the Gate, the Keep. Buildings are in SideState.blds.
func structures(side_i: int) -> Array[Unit]:
	var s: SideState = sides[side_i]
	var out: Array[Unit] = []
	for tw in s.towers:
		if tw.alive:
			out.append(tw)
	if s.gate.alive:
		out.append(s.gate)
	if s.keep.alive:
		out.append(s.keep)
	return out


# ------------------------------------------------------------------ periodic
func _auras() -> void:
	for s in sides:
		if s.sanctum == null:
			continue
		var spec: Dictionary = s.f["sanctum"]
		var enemy: SideState = sides[1 - s.idx]
		var stype: String = spec["type"]
		if stype == "withering_aura":
			var reach: int = d.gate_x + spec["reach_from_gate"]
			var dps: int = spec["dps"]
			for u in enemy.units.duplicate():
				if u.alive and u.kind != HERO and s.local(u.x) <= reach:
					u.hp -= dps
					if u.hp <= 0:
						kill(u, null)
			continue
		if stype == "hero_pay":
			continue
		s.sanctum["timer"] -= 1000
		if s.sanctum["timer"] > 0:
			continue
		s.sanctum["timer"] = heroes.side_rate(s, "sanctum_cooldown", spec["every_s"])
		if stype == "mass_heal":
			var hurt: Array[Unit] = []
			for u in s.units:
				if u.alive and u.hp < u.maxhp:
					hurt.append(u)
			hurt.sort_custom(func(p, q): return (p.hp - p.maxhp) < (q.hp - q.maxhp) or ((p.hp - p.maxhp) == (q.hp - q.maxhp) and p.id < q.id))
			var amt: int = heroes.side_heal(s, spec["amount"])
			for i in mini(int(spec["targets"]), hurt.size()):
				var u: Unit = hurt[i]
				u.hp = mini(u.maxhp, u.hp + heal_amount(u, amt))
		elif stype == "stun_pulse":
			var foes: Array[Unit] = []
			for u in enemy.units:
				if u.alive and u.kind != HERO:
					foes.append(u)
			foes.sort_custom(func(p, q): return s.local(p.x) < s.local(q.x) or (p.x == q.x and p.id < q.id))
			for i in mini(int(spec["targets"]), foes.size()):
				var u: Unit = foes[i]
				u.stun = maxi(u.stun, heroes.stun_ms(u, spec["stun_s"]))
				if spec.get("dmg", 0) > 0:
					u.hp -= spec["dmg"]
					if u.hp <= 0:
						kill(u, null)


func _flags() -> void:
	for s in sides:
		if s.ptype == P_SHIELDWALL:
			var keys := PackedInt64Array()
			var hv: Array[Unit] = []
			for u in s.units:
				if u.alive and u.heavy:
					keys.append(((u.x + OFF) << 12) | hv.size())
					hv.append(u)
			if hv.is_empty():
				continue
			keys.sort()
			var r: int = s.f["passive"]["radius"]
			var need: int = int(s.f["passive"]["min_allies"])
			for k in keys.size():
				var u: Unit = hv[keys[k] & 4095]
				var lo := keys.bsearch((u.x - r + OFF) << 12, true)
				var hi := keys.bsearch(((u.x + r + OFF) << 12) | 4095, false)
				u.shield = (hi - lo - 1) >= need
		elif s.ptype == P_FREE:
			var xs := PackedInt64Array()
			for u in s.units:
				if u.alive and u.kind == TROOP:
					xs.append(u.x)
			xs.sort()
			var r: int = s.f["passive"]["banner_radius"]
			var need: int = int(s.f["passive"]["banner_min_troops"])
			for u in s.units:
				if u.kind == HERO and u.alive:
					u.banner = (xs.bsearch(u.x + r, false) - xs.bsearch(u.x - r, true)) >= need


## Rebuild the sorted view of one side in place (arrays are reused every tick).
func view(side_i: int) -> View:
	var v: View = _views[side_i]
	v.keys.clear()
	_tmp.clear()
	for u in sides[side_i].units:
		if u.alive:
			v.keys.append(((u.x + OFF) << 12) | _tmp.size())
			_tmp.append(u)
	v.keys.sort()
	var n := v.keys.size()
	v.units.resize(n)
	for k in n:
		v.units[k] = _tmp[v.keys[k] & 4095]
	return v


## Fisher–Yates with an inline xorshift32 (cheaper than rng.shuffle in the hot loop).
func _shuffle_order() -> void:
	var x := _sh
	for i in range(_order.size() - 1, 0, -1):
		x ^= (x << 13) & 0xFFFFFFFF
		x ^= x >> 17
		x ^= (x << 5) & 0xFFFFFFFF
		var j := x % (i + 1)
		var tmp := _order[i]
		_order[i] = _order[j]
		_order[j] = tmp
	_sh = x


## Nearest alive unit of a view to x. Walks out from x's sort position and skips
## units that died earlier in this tick.
func nearest(v: View, x: int) -> Unit:
	var i := v.lo(x)
	var best: Unit = null
	var bd := BIG
	var n := v.units.size()
	var j := i - 1
	while j >= 0:
		var c: Unit = v.units[j]
		if c.alive:
			best = c
			bd = absi(c.x - x)
			break
		j -= 1
	j = i
	while j < n:
		var c: Unit = v.units[j]
		if absi(c.x - x) >= bd:
			break
		if c.alive:
			best = c
			break
		j += 1
	return best


func _act() -> void:
	var views: Array[View] = [view(0), view(1)]
	for si in 2:
		var vu: Array[Unit] = views[si].units
		var n := 0
		var k0 := vu.size() - 1 if si == 0 else 0
		var step_k := -1 if si == 0 else 1
		var k := k0
		while k >= 0 and k < vu.size() and n < d.frontage:
			var u: Unit = vu[k]
			if u.rng < MELEE_RANGE and u.kind != HERO:
				u.front_tick = tick
				n += 1
			k += step_k
	_order.clear()
	_order.append_array(views[0].units)
	_order.append_array(views[1].units)
	_shuffle_order()
	_structs = [structures(0), structures(1)]
	var full := hero_mode == "full"
	for u in _order:
		if not u.alive:
			continue
		if u.stun > 0:
			u.stun -= tick_ms
			continue
		var s: SideState = sides[u.side]
		var fv: View = views[1 - u.side]
		if u.hero != null and full:
			heroes.act_hero(u, views)
			continue
		# Heal (support units and the Weaver stand-in)
		var sk := u.sk_type
		var heal_amt := u.heal
		var heal_cd := u.heal_cd
		if sk == 1:
			heal_amt = u.sk_a
			heal_cd = u.sk_b
		if heal_amt > 0:
			u.t_heal -= tick_ms
			if u.t_heal <= 0:
				var best: Unit = most_hurt(views[u.side], u.x, HEAL_RANGE)
				if best != null:
					best.hp = mini(best.maxhp, best.hp + heal_amount(best, heroes.side_heal(s, heal_amt)))
					u.t_heal = heal_cd
		if u.t_raise > 0:
			u.t_raise -= tick_ms
		var near: Unit = nearest(fv, u.x)
		var nd := BIG if near == null else absi(near.x - u.x)
		var snear: Unit = nearest_structure(u)
		var snd := last_sd
		var target: Unit = null
		if u.kind == SIEGE and snear != null and snd <= u.rng:
			target = snear
		elif near != null and nd <= u.rng:
			target = near
		elif snear != null and snd <= u.rng:
			target = snear
		if u.taunted_by != null:
			var tt: Unit = u.taunted_by
			if t < u.taunt_until and tt.alive:
				if absi(tt.x - u.x) <= u.rng:
					target = tt
			else:
				u.taunted_by = null
		var flank := false
		if sk == 2:
			# Skirmisher stand-in: lowest-HP Light or Unarmored target in extended range
			var r := u.rng + u.sk_b
			var soft: Unit = null
			for kk in range(fv.lo(u.x - r), fv.hi(u.x + r)):
				var v: Unit = fv.units[kk]
				if v.alive and (v.arm == _light or v.arm == _unarmored) and (soft == null or v.hp < soft.hp):
					soft = v
			if soft != null:
				target = soft
				flank = true
		elif sk == 3:
			# Vanguard stand-in: cleave
			u.t_skill -= tick_ms
			if u.t_skill <= 0 and near != null and nd <= u.sk_c:
				var hits := 0
				for kk in range(fv.lo(u.x - u.sk_c), fv.hi(u.x + u.sk_c)):
					if hits >= u.sk_d:
						break
					var v: Unit = fv.units[kk]
					if v.alive and absi(v.x - u.x) <= u.sk_c:
						deal(u, v, u.sk_a)
						hits += 1
				u.t_skill = u.sk_b
		u.t_atk -= tick_ms
		if target != null and u.rng < MELEE_RANGE and u.kind != HERO and u.front_tick != tick and target.kind < TOWER:
			u.t_atk = maxi(u.t_atk, 0)
			continue
		if target != null:
			u.cur_target = target
			if u.t_atk <= 0:
				var iv := u.cd * 1000 / u.cd_mult
				if u.slow_atk > 0 and t < u.slow_until:
					iv = iv * 1000 / (1000 - u.slow_atk)
				u.t_atk += iv
				if u.t_atk < 0:
					u.t_atk = 0
				var mult := 1000 + u.sk_a if flank else 1000
				deal(u, target, u.dmg * mult / 1000)
				if u.splash_n > 1 and target.kind < TOWER:
					splash(u, target, fv, u.dmg * 600 / 1000)
			continue
		if u.t_atk < 0:
			u.t_atk = 0
		move_free(u, s, near, nd, snear, snd, u.rng)
	_structures_act(views)
	for s in sides:
		var keep_list: Array[Unit] = []
		for u in s.units:
			if u.alive:
				keep_list.append(u)
		s.units = keep_list


## Splash: extra targets near the main target take the given damage.
func splash(u: Unit, target: Unit, fv: View, amount: int) -> void:
	var n := 0
	var r := u.splash_r
	for k in range(fv.lo(target.x - r), fv.hi(target.x + r)):
		if n >= u.splash_n - 1:
			break
		var v: Unit = fv.units[k]
		if v.alive and v != target and absi(v.x - target.x) <= r:
			deal(u, v, amount)
			n += 1


## Most injured ally (lowest HP fraction) within r of x.
func most_hurt(v: View, x: int, r: int) -> Unit:
	var best: Unit = null
	for k in range(v.lo(x - r), v.hi(x + r)):
		var a: Unit = v.units[k]
		if a.alive and a.hp < a.maxhp and absi(a.x - x) <= r:
			if best == null or a.hp * best.maxhp < best.hp * a.maxhp:
				best = a
	return best


## Nearest standing enemy structure by reach distance (octile, to the edge of its footprint); last_sd
## holds that distance. A unit off the path measures path structures from where it stands. Buildings
## are searched only where one could be nearer, or within a tile of reach, than the path structure found.
func nearest_structure(u: Unit) -> Unit:
	var best: Unit = null
	var bd := BIG
	var ux := u.x
	var uy := u.y
	var ay := absi(uy)
	for st in _structs[1 - u.side]:
		if st.alive:
			var dd: int = absi(st.x - ux)
			if ay != 0:
				dd = maxi(dd, ay) + mini(dd, ay) * (DIAG - 1000) / 1000
			if dd < bd:
				best = st
				bd = dd
	var enemy: SideState = sides[1 - u.side]
	var el := enemy.local(ux)
	var lim := bd if el <= d.gate_x else mini(bd, u.rng + 1000)
	if el - d.bld_reach_x < lim:
		for st in enemy.blds:
			var ex: int = absi(st.x - ux) - st.half
			var ey: int = absi(st.y - uy) - st.half
			if ex < 0:
				ex = 0
			if ey < 0:
				ey = 0
			var dd: int = maxi(ex, ey) + mini(ex, ey) * (DIAG - 1000) / 1000
			if dd < bd and st.alive:
				best = st
				bd = dd
	last_sd = bd
	return best


## Distance from u to a target: along the lane for units, to the footprint for structures.
func reach_of(u: Unit, tgt: Unit) -> int:
	if tgt.kind < TOWER:
		return absi(tgt.x - u.x)
	var ex := maxi(0, absi(tgt.x - u.x) - tgt.half)
	var ey := maxi(0, absi(tgt.y - u.y) - tgt.half)
	return oct(ex, ey)


func _speed(u: Unit) -> int:
	if u.slow_move > 0 and t < u.slow_until:
		return u.spd * (1000 - u.slow_move) / 1000
	return u.spd


## Movement with nothing in reach (GDD 3.1, v2.12). Inside the enemy premises a unit walks to the nearer of
## the nearest enemy unit and the nearest structure (siege: the structure), leaving the path for a building.
## Inside either premises, an enemy unit behind it turns it back. Elsewhere it marches along the path.
## stop: the reach it closes to (a healer hero's heal reach, else its range).
func move_free(u: Unit, s: SideState, near: Unit, nd: int, snear: Unit, snd: int, stop: int) -> void:
	var own_l := s.local(u.x)
	var el: int = d.lane - own_l
	if el <= d.gate_x and snear != null and (snd <= nd or u.kind == SIEGE):
		approach(u, snear, stop)
		return
	if near != null and s.local(near.x) < own_l and (el <= d.gate_x or own_l <= d.gate_x):
		u.x -= s.dir * mini(_speed(u) * tick_ms / 1000, maxi(0, nd - stop * 950 / 1000))
		return
	move_unit(u, s, mini(nd, snd) + (u.rng - stop))


## Walk toward a structure until it is within stop (octile path, off the path if need be).
func approach(u: Unit, st: Unit, stop: int) -> void:
	var tx := clampi(u.x, st.x - st.half, st.x + st.half)
	var ty := clampi(u.y, st.y - st.half, st.y + st.half)
	var dist := oct(absi(tx - u.x), absi(ty - u.y))
	var p := oct_toward(u.x, u.y, tx, ty, mini(_speed(u) * tick_ms / 1000, maxi(0, dist - stop * 950 / 1000)))
	u.x = p.x
	u.y = p.y


## March toward the enemy Keep along the path, stopping at the edge of range.
func move_unit(u: Unit, s: SideState, ahead: int) -> void:
	var step := mini(_speed(u) * tick_ms / 1000, maxi(0, ahead - u.rng * 950 / 1000))
	u.x += s.dir * step


func _structures_act(views: Array[View]) -> void:
	var full := hero_mode == "full"
	for s in sides:
		var fv: View = views[1 - s.idx]
		var shooters: Array[Unit] = []
		for tw in s.towers:
			if tw.alive:
				shooters.append(tw)
		if s.keep.alive:
			shooters.append(s.keep)
		for st in shooters:
			st.t_atk -= tick_ms
			if st.t_atk > 0:
				continue
			var best: Unit = nearest(fv, st.x)
			if best != null and full and best.hero != null:
				best = heroes.structure_retarget(st, best, fv)
			if best != null and absi(best.x - st.x) <= st.rng:
				deal(st, best)
				st.t_atk = st.cd
			else:
				st.t_atk = 0


func _checks() -> void:
	var need := d.breach_supply
	for st in d.breach_late:
		if t >= st[0]:
			need = st[1]
	for s in sides:
		var enemy: SideState = sides[1 - s.idx]
		var inside := 0
		for u in s.units:
			if enemy.local(u.x) < d.gate_x:
				inside += u.supply
		enemy.breached = inside >= heroes.breach_need(s, need)
		if enemy.breached:
			_event(s.idx, "breach")


func finish(winner: int, reason: String) -> void:
	if result != null:
		return
	var a: SideState = sides[0]
	var b: SideState = sides[1]
	for s in sides:
		s.stats["repaired_hp"] = s.repaired / 1000
	result = {
		"winner": winner, "reason": reason, "t": t, "fa": a.fk, "fb": b.fk,
		"style_a": ais[0].style_name if ais[0] != null else "", "style_b": ais[1].style_name if ais[1] != null else "",
		"keep_a": maxi(0, a.keep.hp) * 1000 / a.keep.maxhp, "keep_b": maxi(0, b.keep.hp) * 1000 / b.keep.maxhp,
		"gold_a": a.gold_earned, "gold_b": b.gold_earned, "favor_a": a.favor_earned, "favor_b": b.favor_earned,
		"stats_a": a.stats, "stats_b": b.stats,
		"heroes_a": heroes.report(a), "heroes_b": heroes.report(b),
		"events_a": events[0], "events_b": events[1],
		"checksum": checksum(),
	}
	if trace:
		result["builds"] = builds
		result["snaps"] = snaps
	if diag:
		result["dmg_by"] = dmg_by
		result["spawned"] = spawned
		result["died"] = died
		for uid in _hit_by.keys():
			_diag_credit(uid, "survived")
		var hd := {}
		for hk in hero_dmg:
			var o := {}
			for k in hero_dmg[hk]:
				o[k] = hero_dmg[hk][k] if String(k).begins_with("kills:") else hero_dmg[hk][k] / 1000
			hd[hk] = o
		result["hero_dmg"] = hd


# ------------------------------------------------------------------ checksum
## Two polynomial hashes mod 2^31 − 1 over the simulation state.
func checksum() -> int:
	var vals := PackedInt64Array([t, bell, _sh, rng.s0, rng.s1, rng.s2, rng.s3])
	for s in sides:
		vals.append_array([s.gold, s.favor, s.bones, s.keep.hp, s.gate.hp, s.bx, s.by, s.jobs.size()])
		if s.job != null:
			vals.append(int(s.job.get("left", -1)))
		for tw in s.towers:
			vals.append(tw.hp)
		for b in s.blds:
			vals.append_array([b.id, b.hp])
		for u in s.units:
			vals.append_array([u.id, u.x, u.y, u.hp, u.t_atk])
	const P := 2147483647
	var h1 := 7
	var h2 := 11
	for v in vals:
		var m := posmod(v, P)
		h1 = (h1 * 31 + m) % P
		h2 = (h2 * 131 + m) % P
	return (h1 << 31) | h2
