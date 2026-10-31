## One side's state in a match: economy, buildings, units, heroes, and match stats.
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
var barracks: Array = []     # {line, up, timer, invested, spawns}
var workshops: Array = []    # {timer, invested}
var sanctum = null           # {timer}
var mints := 0
var mints_use_tiles := true  # economy.mint.uses_build_tile
var towers: Array[Unit] = []
var shrine := false
var units: Array[Unit] = []
var bones := 0
var last_net := 0
var wrath_used := false
var free_respawns := 0
var hold := false
var hold_since := 0
var armory := {}
var breached := false
var banner_held := false
var elite = null             # chosen Elite line (compiled), or null
var elite_hall = null        # {timer, invested}
var rally_until := -1
var boon_ready := {}         # boon name -> ms when usable again
var chant_until := -1
var points := 0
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
			"mints_built": 0, "second_mint_s": -1, "boons_used": 0, "hero_deaths": 0}  # second_mint_s: -1 = never


func pos(local_x: int) -> int:
	return local_x if idx == 0 else lane - local_x


func local(x: int) -> int:
	return x if idx == 0 else lane - x


func tiles_used() -> int:
	return barracks.size() + workshops.size() + (1 if sanctum != null else 0) + (mints if mints_use_tiles else 0)
