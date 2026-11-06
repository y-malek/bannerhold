## The match viewer: the deterministic simulation (core/match.gd) drawn with the faction art (ART_BIBLE.md 18.4).
## A Sunmarch mirror, team A (blue) on the left, team B (red) on the right. You play blue's Architect against the
## Architect AI (view/player_controls.gd); with `autoplay` the AI plays both sides and you watch.
##
## The view reads the match and never writes to it, and has no random source of its own (18.7): depth slots come from
## unit ids. The simulation runs at its fixed 20 ticks a second; the view interpolates positions between ticks.
##
## Controls: A/D or arrows pan (or drag with the right or middle mouse button), Home/End jump to each base, Space
## pause, 1-4 speed (x1, x2, x4, x8), F5 a new match with the next seed. Building and selecting: player_controls.gd.
extends Node2D

const Match := preload("res://core/match.gd")
const Catalog := preload("res://view/catalog.gd")
const L := preload("res://view/lane_layout.gd")
const UnitView := preload("res://view/unit_view.gd")
const StructureView := preload("res://view/structure_view.gd")
const PlayerControls := preload("res://view/player_controls.gd")
const Ground := preload("res://view/lane_ground.gd")
const SHADER := preload("res://view/shaders/team_slot.gdshader")
const LUT := preload("res://assets/palettes/palette_lut.png")

const TEAM_COLOR := [Color8(0x37, 0x74, 0xD4), Color8(0xD6, 0x46, 0x42)]
const SPEEDS := [1.0, 2.0, 4.0, 8.0]
const PAN_PX_S := 640.0
const T2_HALL := {"squire_hall": "knight_hall", "archer_lodge": "lightbow_gallery", "chapel": "dawn_chapel"}
const GATE_PIECES := ["north_tower", "portcullis", "south_tower"]
const MELEE_RANGE := 2000

@export var seed := 1
@export var factions := PackedStringArray(["sunmarch", "sunmarch"])
@export var elites := PackedStringArray(["lancer_stable", "seraph_spire"])
@export var player_side := 0
@export var autoplay := false      # the AI plays both sides: watch only

var m                        # the match
var cat := Catalog.new()
var lane: Node2D
var ground: Node2D
var fx: Node2D
var cam: Camera2D
var hud: Label
var speed_i := 0
var paused := false
var acc := 0.0
var _units := {}             # unit id -> {view, prev, cur, t_atk, hp}
var _builders: Array = []    # per side: {view, prev, cur}
var _keeps: Array = []
var _gates: Array = []       # per side: [piece views]
var _passes: Array = []      # per side: [Gate x milli, world y of its tunnel floor] (funnel), or empty
var _sites := {}             # "side:place:idx" -> {view, id, built}
var _towers := {}            # "side:slot" -> {view, t_atk}
var _shots: Array = []       # [Line2D, from, to, t]
var _team_mats: Array = []
var _drag := false
var controls


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color8(0x2B, 0x33, 0x22))
	for team in [1, 2]:
		_team_mats.append(_make_mat(team))
	cam = Camera2D.new()
	cam.name = "Camera"
	cam.limit_left = 0
	cam.limit_top = 0
	cam.limit_bottom = int(L.WORLD_H)
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	add_child(cam, true)
	var layer := CanvasLayer.new()
	layer.name = "Hud"
	add_child(layer, true)
	hud = Label.new()
	hud.name = "Status"
	hud.position = Vector2(6, 4)
	hud.add_theme_font_size_override("font_size", 8)
	hud.add_theme_color_override("font_outline_color", Color8(0x10, 0x1E, 0x39))
	hud.add_theme_constant_override("outline_size", 3)
	layer.add_child(hud, true)
	controls = PlayerControls.new()
	controls.name = "PlayerControls"
	controls.side = player_side
	add_child(controls, true)
	controls.setup(self, layer)
	start(seed)


func _make_mat(team: int) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("team_lut", LUT)
	mat.set_shader_parameter("team", team)
	mat.set_shader_parameter("flash", 0.0)
	return mat


## A new match with this seed; the old one's nodes are freed.
func start(p_seed: int) -> void:
	seed = p_seed
	for n in [ground, lane, fx]:
		if n != null:
			n.queue_free()
	if m != null:
		m.dispose()
	_units.clear()
	_builders.clear()
	_keeps.clear()
	_gates.clear()
	_passes.clear()
	_sites.clear()
	_towers.clear()
	_shots.clear()
	acc = 0.0
	var ai := [true, true]
	if not autoplay:
		ai[player_side] = false
	m = Match.new({"seed": seed, "factions": Array(factions), "elites": Array(elites), "ai": ai})
	L.configure(m)
	cam.limit_right = int(L.world_w())
	ground = Ground.new()
	ground.name = "Ground"
	ground.m = m
	ground.z_index = -10
	add_child(ground, true)
	lane = Node2D.new()
	lane.name = "Lane"
	lane.y_sort_enabled = true
	add_child(lane, true)
	fx = Node2D.new()
	fx.name = "Effects"
	fx.z_index = 10
	add_child(fx, true)
	for s in m.sides:
		_add_keep_and_gate(s)
		var b := UnitView.new()
		b.name = "Builder%d" % s.idx
		lane.add_child(b, true)
		b.setup(null, null, s.dir, "builder", TEAM_COLOR[s.idx])
		var p := L.unit_pos(s.bx, s.by, 0)
		_builders.append({"view": b, "prev": p, "cur": p})
	cam.position = Vector2(0, 0)
	_sync_structures()
	_sync_units(true)
	if controls != null:
		controls.reset()


func _add_keep_and_gate(s) -> void:
	var fk: String = s.fk
	var kv := StructureView.new()
	kv.name = "Keep%d" % s.idx
	kv.position = L.across_path(s.keep.x)
	lane.add_child(kv, true)
	kv.setup(cat.building(fk, "keep_" + fk), _team_mats[s.idx])
	kv.show_state("idle_loop")
	_keeps.append({"view": kv, "t_atk": s.keep.t_atk})
	var ge = cat.building(fk, "gate_" + fk)
	var pieces: Array = []
	var anchor := L.across_path(s.gate.x)
	for k in GATE_PIECES:
		var pv := StructureView.new()
		pv.name = "Gate%d_%s" % [s.idx, k]
		if ge == null:
			pv.position = anchor
			lane.add_child(pv, true)
			pv.setup(null, _team_mats[s.idx])
			pieces.append(pv)
			break
		var info: Dictionary = ge["man"]["pieces"][k]
		var row: int = int(info["sort_row"])
		# the piece sorts on its own row: the node sits where that row lands in the world
		pv.position = anchor + Vector2(0, row - ge["anchor"].y)
		lane.add_child(pv, true)
		pv.setup(ge, _team_mats[s.idx], row, _piece_frames(ge, k, info["files"]))
		pv.show_state("full")
		pieces.append(pv)
	_gates.append(pieces)
	if ge != null and ge["man"].has("passage_row"):
		_passes.append([s.gate.x, anchor.y - (ge["anchor"].y - float(ge["man"]["passage_row"]))])


## SpriteFrames for one Gate piece: one frame per state; a piece that fell (no file) gets an empty animation.
func _piece_frames(ge: Dictionary, piece: String, files: Dictionary) -> SpriteFrames:
	var sf := SpriteFrames.new()
	sf.remove_animation("default")
	for st in ["full", "d50", "d25", "destroyed"]:
		sf.add_animation(st)
		sf.set_animation_loop(st, false)
		if files.get(st) != null:
			var tex: Texture2D = cat.texture(ge["folder"], String(files[st]))
			if tex != null:
				sf.add_frame(st, tex)
	return sf


static func _hp_state(e) -> String:
	if not e.alive or e.hp <= 0:
		return "destroyed"
	var f: float = float(e.hp) / float(maxi(e.maxhp, 1))
	return "full" if f > 0.5 else ("d50" if f > 0.25 else "d25")


# ------------------------------------------------------------------ the loop
func _process(delta: float) -> void:
	_camera(delta)
	if not paused and m.result == null:
		acc += delta * SPEEDS[speed_i]
		var dt: float = m.tick_ms / 1000.0
		var steps := 0
		while acc >= dt and m.result == null and steps < 64:
			acc -= dt
			_step()
			steps += 1
	var alpha: float = clampf(acc / (m.tick_ms / 1000.0), 0.0, 1.0)
	for id in _units:
		var r: Dictionary = _units[id]
		r["view"].position = (r["prev"] as Vector2).lerp(r["cur"], alpha).round()
	for r in _builders:
		r["view"].position = (r["prev"] as Vector2).lerp(r["cur"], alpha).round()
	_update_shots(delta)
	_update_hud()


func _step() -> void:
	for id in _units:
		_units[id]["prev"] = _units[id]["cur"]
	for r in _builders:
		r["prev"] = r["cur"]
	m.step()
	_sync_units(false)
	_sync_structures()
	if controls != null and m.tick % (1000 / m.tick_ms) == 0:
		controls.tick_second()


## Match the unit views to the simulation's units: new ones appear, gone ones die.
func _sync_units(first: bool) -> void:
	var seen := {}
	for s in m.sides:
		for u in s.units:
			if not u.alive:
				continue
			seen[u.id] = true
			var p := _funnel(L.unit_pos(u.x, u.y, u.id), u.x, u.y)
			if not _units.has(u.id):
				var v := UnitView.new()
				v.name = "Unit%d" % u.id
				lane.add_child(v, true)
				var e = cat.unit(s.fk, u.name) if u.kind != 2 else null    # 2 = HERO: no guild art yet
				v.setup(e, _make_mat(s.idx + 1), s.dir, u.name, TEAM_COLOR[s.idx])
				v.position = p
				_units[u.id] = {"view": v, "prev": p, "cur": p, "t_atk": u.t_atk, "hp": u.hp, "u": u}
				continue
			var r: Dictionary = _units[u.id]
			var moved: bool = (r["cur"] as Vector2).distance_squared_to(p) > 0.01
			r["cur"] = p
			var attacked: bool = u.t_atk > r["t_atk"]
			var hurt: bool = u.hp < r["hp"]
			r["t_atk"] = u.t_atk
			r["hp"] = u.hp
			r["view"].tick(moved and not attacked, attacked, hurt)
			if attacked and u.rng >= MELEE_RANGE and u.cur_target != null and u.cur_target.alive:
				_shot(p + Vector2(0, -14), _target_px(u.cur_target), TEAM_COLOR[s.idx])
	for id in _units.keys():
		if not seen.has(id):
			var r: Dictionary = _units[id]
			r["view"].position = r["cur"]
			r["view"].die()
			_units.erase(id)
	for s in m.sides:
		var b: Dictionary = _builders[s.idx]
		b["cur"] = L.unit_pos(s.bx, s.by, 0)


## Near a Gate, units on the path converge on its tunnel and spread out again after it (view only: the simulation's
## path is a line). Within FUNNEL tiles of the Gate the depth slot blends toward the tunnel's floor row.
const FUNNEL := 3.0


func _funnel(p: Vector2, x_milli: int, y_milli: int) -> Vector2:
	if y_milli != 0:
		return p
	for g in _passes:
		var dx: float = absf(x_milli - int(g[0])) / 1000.0
		if dx < FUNNEL:
			var w: float = 1.0 - dx / FUNNEL
			var spread: float = (p.y - L.PATH_Y) * 0.2
			p.y = lerpf(p.y, float(g[1]) + spread, w * w * (3.0 - 2.0 * w))
	return p


func _target_px(t) -> Vector2:
	if _units.has(t.id):
		return (_units[t.id]["cur"] as Vector2) + Vector2(0, -10)
	if t.kind == 5 or t.kind == 4:            # KEEP, GATE
		return L.across_path(t.x) + Vector2(0, -60)
	if t.slot != null and t.slot is Dictionary and t.slot.has("place"):
		return L.socket_anchor(t.x, t.y, t.half) + Vector2(0, -24)
	return Vector2(L.x_px(t.x), L.PATH_Y)


## Buildings, sites, rubble, towers, the Keep and the Gate follow the simulation's records and HP.
func _sync_structures() -> void:
	for s in m.sides:
		var fk: String = s.fk
		var kr: Dictionary = _keeps[s.idx]
		var kst := _hp_state(s.keep)
		var shoot: bool = s.keep.t_atk > kr["t_atk"]
		kr["t_atk"] = s.keep.t_atk
		if kst == "full":
			var loop := "breach_loop" if s.breached else "idle_loop"
			if shoot:
				kr["view"].play_once("attack", loop)
				_struct_shot(s, L.across_path(s.keep.x) + Vector2(0, -136))
			elif kr["view"].state != "attack":
				kr["view"].show_state(loop)
		else:
			kr["view"].show_state(kst)
			if shoot:
				_struct_shot(s, L.across_path(s.keep.x) + Vector2(0, -136))
		var gst := _hp_state(s.gate)
		for pv in _gates[s.idx]:
			pv.show_state(gst)
		# towers: every one ordered or built, standing or fallen
		for slot in s.tower_slots:
			var rec: Dictionary = s.tower_slots[slot]
			var key := "%d:%d" % [s.idx, slot]
			var p := L.tower_anchor(m.rec_pos(s, rec).x, int(slot))
			if not _towers.has(key):
				var tv := StructureView.new()
				tv.name = "Tower%d_%d" % [s.idx, slot]
				tv.position = p
				lane.add_child(tv, true)
				tv.setup(cat.building(fk, String(s.f["tower"]["name"])), _team_mats[s.idx])
				_towers[key] = {"view": tv, "t_atk": 0}
			var tr: Dictionary = _towers[key]
			var tw = rec["ent"]
			if tw == null:
				tr["view"].show_state("construct", _site_alpha(s, rec))
				continue
			var st := _hp_state(tw)
			tr["view"].show_state("idle_loop" if st == "full" else st)
			if tw.alive and tw.t_atk > tr["t_atk"]:
				_struct_shot(s, p + Vector2(0, -70))
			tr["t_atk"] = tw.t_atk
		# buildings in their sockets; a destroyed one leaves rubble until the socket is built again (14.5)
		var live := {}
		for i in s.sockets.size():
			if s.sockets[i] != null:
				live["%d:socket:%d" % [s.idx, i]] = s.sockets[i]
		for i in s.mint_slots.size():
			if s.mint_slots[i] != null:
				live["%d:mint:%d" % [s.idx, i]] = s.mint_slots[i]
		if s.shrine_slot != null:
			live["%d:shrine:0" % s.idx] = s.shrine_slot
		if s.elite_slot != null:
			live["%d:elite:0" % s.idx] = s.elite_slot
		for key in live:
			_sync_site(s, key, live[key])
		for key in _sites.keys():
			if key.begins_with("%d:" % s.idx) and not live.has(key):
				var site: Dictionary = _sites[key]
				if site["built"]:
					site["view"].show_state("destroyed")
				else:
					site["view"].queue_free()
					_sites.erase(key)


func _sync_site(s, key: String, rec: Dictionary) -> void:
	var id := _building_id(s, rec)
	var site = _sites.get(key)
	if site != null and (site["id"] != id or not is_same(site["rec"], rec)):
		site["view"].queue_free()
		_sites.erase(key)
		site = null
	if site == null:
		var p: Vector3i = m.rec_pos(s, rec)
		var v := StructureView.new()
		v.name = "Site%s" % key.replace(":", "_")
		v.position = L.socket_anchor(p.x, p.y, p.z)
		lane.add_child(v, true)
		v.setup(cat.building(s.fk, id), _team_mats[s.idx])
		site = {"view": v, "id": id, "built": false, "rec": rec}
		_sites[key] = site
	if not rec["done"]:
		site["view"].show_state("construct", _site_alpha(s, rec))
		return
	site["built"] = true
	var st := _hp_state(rec["ent"])
	site["view"].show_state("idle_loop" if st == "full" else st)


## A site is faint until the builder starts on it, then solid.
func _site_alpha(s, rec: Dictionary) -> float:
	var j = s.job
	if j != null and String(j["do"]) == "build" and is_same(j["rec"], rec) and j.has("left"):
		return 1.0
	return 0.55


## The asset id of a building record (the T2 hall once its line is upgraded).
func _building_id(s, rec: Dictionary) -> String:
	var raw: Dictionary = m.d.raw["factions"][s.fk]
	match String(rec["type"]):
		"barracks":
			var t1: String = raw["lines"][int(rec["line"])]["id"]
			if rec["up"]:
				return T2_HALL.get(t1, String(raw["lines"][int(rec["line"])]["up"]["name"]).to_snake_case())
			return t1
		"workshop":
			return raw["workshop"]["id"]
		"sanctum":
			return raw["sanctum"]["id"]
		"shrine":
			return raw["shrine"]["id"]
		"mint":
			return "mint_" + s.fk
		"elite":
			return s.elite["id"] if s.elite != null else "elite_hall"
	return String(rec["type"])


# ------------------------------------------------------------------ shot markers (placeholder effects)
## A short streak from the shooter to its target; the real projectiles are effects work (13.6).
func _shot(from: Vector2, to: Vector2, color: Color) -> void:
	var ln := Line2D.new()
	ln.width = 1.0
	ln.default_color = color.lightened(0.4)
	ln.points = PackedVector2Array([from, from])
	fx.add_child(ln)
	_shots.append([ln, from, to, 0.0])


## A tower or Keep shot: at the nearest enemy unit the view knows (structures keep no target in the simulation).
func _struct_shot(s, from: Vector2) -> void:
	var best = null
	var bd := INF
	for id in _units:
		var r: Dictionary = _units[id]
		if r["u"].side == s.idx:
			continue
		var dd: float = from.distance_squared_to(r["cur"])
		if dd < bd:
			bd = dd
			best = r["cur"]
	if best != null and bd < pow(8.0 * L.TILE, 2.0):
		_shot(from, (best as Vector2) + Vector2(0, -10), Color8(0xFA, 0xC0, 0x53))


func _update_shots(delta: float) -> void:
	for sh in _shots.duplicate():
		sh[3] += delta * SPEEDS[speed_i] * 4.0
		var ln: Line2D = sh[0]
		var a: Vector2 = sh[1]
		var b: Vector2 = sh[2]
		var head := a.lerp(b, minf(sh[3], 1.0))
		var tail := a.lerp(b, clampf(sh[3] - 0.35, 0.0, 1.0))
		ln.points = PackedVector2Array([tail.round(), head.round()])
		if sh[3] >= 1.35:
			ln.queue_free()
			_shots.erase(sh)


# ------------------------------------------------------------------ camera, input, status
func _camera(delta: float) -> void:
	var dx := 0.0
	if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		dx -= 1.0
	if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		dx += 1.0
	if dx != 0.0:
		_pan(dx * PAN_PX_S * delta)


func _pan(dx: float) -> void:
	var vw := get_viewport_rect().size.x
	cam.position.x = roundf(clampf(cam.position.x + dx, 0.0, maxf(0.0, L.world_w() - vw)))


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_SPACE:
				paused = not paused
			KEY_1, KEY_2, KEY_3, KEY_4:
				speed_i = ev.keycode - KEY_1
			KEY_F5:
				start(seed + 1)
			KEY_HOME:
				cam.position.x = 0.0
			KEY_END:
				_pan(L.world_w())
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_RIGHT or ev.button_index == MOUSE_BUTTON_MIDDLE:
			_drag = ev.pressed
	elif ev is InputEventMouseMotion and _drag:
		_pan(-ev.relative.x)


func _update_hud() -> void:
	var t: int = m.t / 1000
	var line := "Sunmarch mirror  seed %d  %02d:%02d  x%d%s" % [seed, t / 60, t % 60, int(SPEEDS[speed_i]),
			"  PAUSED" if paused else ""]
	for s in m.sides:
		line += "\n%s  gold %d  gate %d%%  keep %d%%  units %d%s" % ["Blue" if s.idx == 0 else "Red",
				s.gold / 1000, 100 * s.gate.hp / maxi(s.gate.maxhp, 1), 100 * s.keep.hp / maxi(s.keep.maxhp, 1),
				s.units.size(), "  BREACHED" if s.breached else ""]
	if m.result != null:
		var w: int = m.result["winner"]
		line += "\n%s  (F5: next match)" % ("Draw" if w < 0 else ("Blue wins" if w == 0 else "Red wins"))
	line += "\nA/D or right-drag pan  Home/End bases  Space pause  1-4 speed  F5 new match"
	hud.text = line
