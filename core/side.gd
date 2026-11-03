## One side's state in a match: economy, buildings, the builder, units, heroes, and match stats.
extends RefCounted

const Unit = preload("res://core/unit.gd")

enum Passive { NONE, SHIELDWALL, BONE_HARVEST, FREE_COMPANIES, BLOODRAGE }
const PASSIVE_BY_NAME := {"shieldwall": Passive.SHIELDWALL, "bone_harvest": Passive.BONE_HARVEST,
		"free_companies": Passive.FREE_COMPANIES, "bloodrage": Passive.BLOODRAGE}

var idx := 0
var dir := 1
var fk := ""
var f: Dictionary            # compiled faction (defs.gd)
var lane := 0
var gold := 0
var gold_earned := 0
var favor := 0
var favor_earned := 0
# Built buildings (v2.12: a record joins these when the builder finishes it and leaves when it is destroyed).
# A record: {type, place, idx, ent, done, cost} plus barracks {line, up, timer, invested, spawns},
# workshop and Elite Hall {timer, invested}, Sanctum {timer}.
var barracks: Array = []
var workshops: Array = []
var sanctum = null
var mints := 0               # Mints standing
var mints_use_tiles := true  # economy.mint.uses_build_tile
var towers: Array[Unit] = [] # every tower built, standing or not
var shrine := false          # the Shrine stands
# Sockets: null, or the record of the building ordered there (a site until it is built) until it is destroyed.
var sockets: Array = []      # build tiles (balance.json match.buildings.sockets)
var mint_slots: Array = []
var tower_slots := {}        # slot index -> record
var shrine_slot = null
var elite_slot = null
var blds: Array[Unit] = []   # standing buildings (not towers), the targets in the base
# The builder (v2.12): untargetable, cannot attack, never leaves its Keep premises.
var bx := 0                  # world x, milli-tiles
var by := 0                  # tiles off the path, milli
var job = null               # job in progress: {do: build | repair | move, ...}
var jobs: Array = []         # queued jobs, oldest first
var repaired := 0            # milli-HP the builder repaired
var units: Array[Unit] = []
var bones := 0
var last_net := 0
var wrath_used := false
var free_respawns := 0
var armory := {}
var breached := false
var banner_held := false
var elite = null             # chosen Elite line (compiled), or null
var elite_hall = null        # {timer, invested}
var rally_until := -1
var boon_ready := {}         # boon name -> ms when usable again
var chant_until := -1
var heroes: Array = []       # slots: {key, state, deaths, ready, ent, tpl, ...}
var keep: Unit
var gate: Unit
var edict := ""
var stats := {}              # post-match stats for contracts
# Faction passive, cached as ints for the hot paths
var ptype := Passive.NONE
var p_reduction := 0         # Dawn Wall
var p_banner_bonus := 0      # Hired Heroes
var p_rage_max := 0          # Ember Blood
var p_rage_per := 0


func _init(p_idx: int, p_fk: String, p_f: Dictionary, p_lane: int) -> void:
	idx = p_idx
	dir = 1 if p_idx == 0 else -1
	fk = p_fk
	f = p_f
	lane = p_lane
	var p: Dictionary = f["passive"]
	ptype = PASSIVE_BY_NAME.get(p["type"], Passive.NONE)
	p_reduction = p.get("reduction", 0)
	p_banner_bonus = p.get("banner_bonus", 0)
	p_rage_max = p.get("max_bonus", 0)
	p_rage_per = p.get("per_missing", 0)
	stats = {"towers_built": 0, "vanguard_deaths": 0, "buyouts": 0, "wrathfall_used": 0,
			"gate_lost": 0, "hero_kills": 0, "armory_levels": 0, "elite_hall_built": 0,
			"mints_built": 0, "second_mint_s": -1, "boons_used": 0, "hero_deaths": 0,
			"banner_checks": 0, "buildings_lost": 0, "repaired_hp": 0}  # second_mint_s: -1 = never


func pos(local_x: int) -> int:
	return local_x if idx == 0 else lane - local_x


func local(x: int) -> int:
	return x if idx == 0 else lane - x


## Build tiles taken by buildings and by sites the builder has not finished.
func tiles_used() -> int:
	var n := 0
	for r in sockets:
		if r != null:
			n += 1
	return n


## Buildings of one type, built or ordered (barracks: of one line, or any line with -1).
func count_type(type: String, line := -1) -> int:
	var n := 0
	for r in sockets:
		if r != null and r["type"] == type and (line < 0 or r["line"] == line):
			n += 1
	if type == "mint":
		for r in mint_slots:
			if r != null:
				n += 1
	return n


## Towers standing or ordered.
func towers_taken() -> int:
	return tower_slots.size()
