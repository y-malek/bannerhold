## One unit, hero, tower, Gate, Keep or building. Plain data; the match owns all logic.
## Units are ints in fixed point (see defs.gd).
extends RefCounted

var id := 0
var side := 0
var x := 0
var y := 0                   # tiles off the path (- above, + below); units leave the path only to reach buildings
var half := 0                # structures: half the footprint size (0 for the Keep, Gate and towers)
var hp := 0
var maxhp := 0
var arm := 0
var ward := 0
var atk := 0
var dmg := 0
var cd := 0
var rng := 0
var spd := 0
var bounty := 0
var splash_r := 0
var splash_n := 1
var heal := 0
var heal_cd := 0
var kind := 0
var death_aoe := 0
var death_r := 0
var raise_unit := ""
var raise_cd := 0
var t_atk := 0
var t_heal := 0
var t_raise := 0
var t_skill := 0
var stun := 0
var heavy := false
var shield := false
var banner := false
var alive := true
var dmg_mult := 1000
var cd_mult := 1000          # attack interval divisor (per-mille); >1000 = faster
var name := ""
var slot = null              # hero slot (Dictionary) for heroes; the building record for buildings
var sim_skill := {}          # stand-in hero skill (balance.json heroes.types)
var raised := false
var supply := 1000
var rot := false
var rot_s := 0
var rot_until := -1
var hero = null              # HeroState in full hero mode
var cc_seen_until := -1      # stun repeat window
# Timed and aura modifiers, refreshed by the match (per-mille).
var aura_taken := 1000       # damage taken
var aura_dmg := 1000         # damage dealt
var aura_regen := 0          # milli-HP per second
var taunted_by = null        # unit this unit must attack
var taunt_until := -1
var slow_move := 0           # per-mille slow
var slow_atk := 0
var slow_until := -1
var dots: Array = []         # [dps milli, until ms, atk index, source unit]
var marks: Array = []        # [source unit or null, add per-mille, until ms, hero, skill id]
var out_mods: Array = []     # [when, per-mille]: conditional damage (Edicts)
var block_big := 0           # per-mille of max HP; blocks the first larger hit per life
var block_used := false
var front_tick := -1         # tick in which this melee unit may strike (frontage)
var shield_hp := 0           # absorbs damage until shield_until
var shield_until := -1
var buffs: Array = []        # timed stat changes: [stat, add per-mille or flat, until ms, key]
var cur_target = null        # unit attacked last (for "not attacking self")
var is_elite := false
var cc_taken := 1000         # stun and slow length multiplier (per-mille)
# Stand-in hero skill, cached as ints: type 0 none, 1 heal, 2 flank, 3 cleave
var sk_type := 0
var sk_a := 0                # heal amount | flank bonus  | cleave damage
var sk_b := 0                # heal every  | extra range  | cleave every
var sk_c := 0                #             |              | cleave radius
var sk_d := 0                #             |              | cleave max targets


func setup(tpl: Dictionary, p_side: int, p_x: int, p_id: int) -> void:
	id = p_id
	side = p_side
	x = p_x
	hp = tpl["hp"]
	maxhp = hp
	arm = tpl["arm"]
	ward = tpl["ward"]
	atk = tpl["atk"]
	dmg = tpl["dmg"]
	cd = tpl["cd"]
	rng = tpl["range"]
	spd = tpl["speed"]
	bounty = tpl["bounty"]
	splash_r = tpl["splash_r"]
	splash_n = tpl["splash_n"]
	heal = tpl["heal"]
	heal_cd = tpl["heal_cd"]
	t_heal = heal_cd
	kind = tpl["kind"]
	death_aoe = tpl["death_aoe"]
	death_r = tpl["death_r"]
	raise_unit = tpl["raise_unit"]
	raise_cd = tpl["raise_cd"]
	rot = tpl["rot"]
	rot_s = tpl["rot_s"]
	supply = tpl["supply"]
	heavy = tpl["heavy"]
	name = tpl["name"]
	if tpl.has("sim_skill"):
		sim_skill = tpl["sim_skill"]
		match String(sim_skill["type"]):
			"heal":
				sk_type = 1
				sk_a = sim_skill["amount"]
				sk_b = sim_skill["every_s"]
			"flank":
				sk_type = 2
				sk_a = sim_skill["bonus"]
				sk_b = sim_skill["extra_range"]
			"cleave":
				sk_type = 3
				sk_a = sim_skill["dmg"]
				sk_b = sim_skill["every_s"]
				sk_c = sim_skill["radius"]
				sk_d = sim_skill["max"] / 1000
