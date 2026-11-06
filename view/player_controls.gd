## Player controls for the match viewer (Castle Fight style): you are one side's Architect.
## - Click a plot to select it; Shift-click adds; drag a box to select several buildings; double-click selects every
##   building of that type.
## - An empty plot opens its build menu (the three halls, the workshop, the sanctum on a build plot; a Mint, a tower,
##   the Elite Hall or the Shrine on their own plots). Every order goes through Match.command(), so the match stays
##   replayable; the builder walks there and builds it (GDD 3.7).
## - With buildings selected: U upgrades every selected barracks that can be upgraded, R repairs them.
## - F hands your side to the Architect AI (Autoplay) or takes it back; Esc clears the selection.
## Pan with the right or middle mouse button (the left button selects).
extends Node2D

const L := preload("res://view/lane_layout.gd")
const ArchitectAI := preload("res://core/architect_ai.gd")
const Rng := preload("res://core/rng.gd")
const SEL := Color8(0xFA, 0xC0, 0x53)
const HOVER := Color(1, 1, 1, 0.45)
const DRAG_PX := 4.0
const DOUBLE_MS := 350

var view                      # the match view (owner)
var side := 0
var plots: Array = []         # {key, place, idx, rect, kind}
var selected := {}            # plot key -> true
var hover := ""
var _press = null             # mouse press position (world), or null
var _box := Rect2()
var _boxing := false
var _last_click := {"key": "", "ms": -100000}
var panel: PanelContainer
var info: Label
var buttons: HBoxContainer


func setup(p_view, layer: CanvasLayer) -> void:
	view = p_view
	z_index = 20
	panel = PanelContainer.new()
	panel.name = "CommandBar"
	panel.anchor_top = 1.0
	panel.anchor_bottom = 1.0
	panel.anchor_right = 1.0
	panel.offset_top = -46
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 2)
	panel.add_child(box)
	info = Label.new()
	info.add_theme_font_size_override("font_size", 8)
	box.add_child(info)
	buttons = HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 4)
	box.add_child(buttons)
	layer.add_child(panel, true)


## Rebuild the plot list for a new match: every place the player can build, with the art cell it covers.
func reset() -> void:
	plots.clear()
	selected.clear()
	var m = view.m
	var d = m.d
	var s = m.sides[side]
	for i in d.sockets.size():
		plots.append(_plot("socket", i, d.sockets[i], d.socket_half, Vector2(3, 3)))
	for i in d.mint_sockets.size():
		plots.append(_plot("mint", i, d.mint_sockets[i], d.socket_half, Vector2(3, 3)))
	plots.append(_plot("shrine", 0, d.shrine_pos, d.large_half, Vector2(4, 5)))
	plots.append(_plot("elite", 0, d.elite_pos, d.large_half, Vector2(4, 4)))
	for i in d.tower_x.size():
		var a := L.tower_anchor(s.pos(d.tower_x[i]), i)
		plots.append({"key": "tower:%d" % i, "place": "tower", "idx": i,
				"rect": Rect2(a.x - L.TILE, a.y - 4 * L.TILE, 2 * L.TILE, 4 * L.TILE)})
	# the Keep: its global upgrades (armory), boons, Wrathfall and hero buy-backs, as research at Castle Fight's castle
	var k := L.across_path(s.keep.x)
	plots.append({"key": "keep:0", "place": "keep", "idx": 0, "rect": Rect2(k.x - 3.5 * L.TILE, k.y - 7.5 * L.TILE, 7 * L.TILE, 7.5 * L.TILE)})
	_refresh()


func _plot(place: String, idx: int, p: Array, half: int, cell: Vector2) -> Dictionary:
	var s = view.m.sides[side]
	var a := L.socket_anchor(s.pos(p[0]), p[1], half)
	var w := cell.x * L.TILE
	var h := cell.y * L.TILE
	return {"key": "%s:%d" % [place, idx], "place": place, "idx": idx, "rect": Rect2(a.x - w / 2, a.y - h, w, h)}


## The record standing or ordered on a plot, or null.
func rec_of(pl: Dictionary) -> Variant:
	var s = view.m.sides[side]
	match String(pl["place"]):
		"socket":
			return s.sockets[pl["idx"]]
		"mint":
			return s.mint_slots[pl["idx"]]
		"shrine":
			return s.shrine_slot
		"elite":
			return s.elite_slot
		"tower":
			return s.tower_slots.get(pl["idx"])
	return null


func plot_at(p: Vector2) -> Variant:
	for pl in plots:
		if (pl["rect"] as Rect2).has_point(p):
			return pl
	return null


func _by_key(k: String) -> Variant:
	for pl in plots:
		if pl["key"] == k:
			return pl
	return null


# ------------------------------------------------------------------ input
func _unhandled_input(ev: InputEvent) -> void:
	if view == null or view.m == null:
		return
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		var p := get_global_mouse_position()
		if ev.pressed:
			_press = p
			_boxing = false
		elif _press != null:
			if _boxing:
				_select_box(Rect2(_press, p - _press).abs(), ev.shift_pressed)
			else:
				_click(p, ev.shift_pressed)
			_press = null
			_boxing = false
			queue_redraw()
		get_viewport().set_input_as_handled()
	elif ev is InputEventMouseMotion:
		var p := get_global_mouse_position()
		var pl = plot_at(p)
		var hk: String = "" if pl == null else pl["key"]
		if hk != hover:
			hover = hk
			queue_redraw()
		if _press != null and (_boxing or (p - _press).length() > DRAG_PX):
			_boxing = true
			_box = Rect2(_press, p - _press).abs()
			queue_redraw()
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_U:
				upgrade_selected()
			KEY_R:
				repair_selected()
			KEY_F:
				toggle_autoplay()
			KEY_ESCAPE:
				selected.clear()
				_refresh()
			_:
				return
		get_viewport().set_input_as_handled()


func _click(p: Vector2, add: bool) -> void:
	var pl = plot_at(p)
	if pl == null:
		if not add:
			selected.clear()
		_refresh()
		return
	var now := Time.get_ticks_msec()
	var double: bool = _last_click["key"] == pl["key"] and now - int(_last_click["ms"]) < DOUBLE_MS
	_last_click = {"key": pl["key"], "ms": now}
	if double and rec_of(pl) != null:
		# every building of this type
		var id: String = _asset_id(pl)
		selected.clear()
		for q in plots:
			if rec_of(q) != null and _asset_id(q) == id:
				selected[q["key"]] = true
	elif add:
		if selected.has(pl["key"]):
			selected.erase(pl["key"])
		else:
			selected[pl["key"]] = true
	else:
		selected = {pl["key"]: true}
	_refresh()


func _select_box(r: Rect2, add: bool) -> void:
	if not add:
		selected.clear()
	for pl in plots:
		if rec_of(pl) != null and r.intersects(pl["rect"]):
			selected[pl["key"]] = true
	_refresh()


func _asset_id(pl: Dictionary) -> String:
	var rec = rec_of(pl)
	if rec == null:
		return ""
	if String(rec["type"]) == "tower":
		return "tower"
	return view._building_id(view.m.sides[side], rec)


# ------------------------------------------------------------------ orders
func _cmd(type: String, arg = null) -> bool:
	var ok: bool = view.m.command(side, type, arg)
	_refresh()
	return ok


func build(pl: Dictionary, what: String) -> bool:
	var i: int = pl["idx"]
	match what:
		"line0", "line1", "line2":
			return _cmd("barracks", [int(what.right(1)), i])
		"workshop", "sanctum":
			return _cmd(what, [i])
		"mint":
			return _cmd("mint", [i])
		"tower":
			return _cmd("tower", [i])
		"elite":
			return _cmd("elite")
		"shrine":
			return _cmd("shrine")
	return false


## Upgrade every selected barracks that can be upgraded. Returns how many orders the match took.
func upgrade_selected() -> int:
	var n := 0
	for k in selected:
		var pl = _by_key(k)
		var rec = null if pl == null else rec_of(pl)
		if rec != null and String(rec["type"]) == "barracks" and rec["done"] and not rec["up"]:
			if view.m.command(side, "upgrade", pl["idx"]):
				n += 1
	_refresh()
	return n


func repair_selected() -> int:
	var n := 0
	var s = view.m.sides[side]
	for k in selected:
		var pl = _by_key(k)
		var rec = null if pl == null else rec_of(pl)
		if rec != null and rec["done"] and rec["ent"] != null and rec["ent"].hp < rec["ent"].maxhp:
			if view.m.command(side, "repair", view.m.key_of(s, rec["ent"])):
				n += 1
	_refresh()
	return n


func toggle_autoplay() -> void:
	var m = view.m
	if m.ais[side] == null:
		m.ais[side] = ArchitectAI.new(m, side, Rng.new(view.seed * 31 + 7 + side), "")
	else:
		m.ais[side] = null
	_refresh()


# ------------------------------------------------------------------ the command bar
func _refresh() -> void:
	if buttons == null:
		return
	for c in buttons.get_children():
		c.queue_free()
	var m = view.m
	var s = m.sides[side]
	var f: Dictionary = s.f
	var auto: bool = m.ais[side] != null
	var head := "%s  gold %d  favor %d%s" % ["Blue" if side == 0 else "Red", s.gold / 1000, s.favor / 1000,
			"   AUTOPLAY (F to take over)" if auto else ""]
	var keys := selected.keys()
	if keys.size() == 1 and _by_key(keys[0])["place"] == "keep":
		_keep_menu(head)
	elif keys.size() == 1 and rec_of(_by_key(keys[0])) == null:
		var pl: Dictionary = _by_key(keys[0])
		info.text = head + "   Build on this plot:"
		match String(pl["place"]):
			"socket":
				for li in f["lines"].size():
					_button(_title(f["lines"][li]["id"]), f["lines"][li]["cost"], build.bind(pl, "line%d" % li))
				_button(_title(f["workshop"]["id"]), f["workshop"]["cost"], build.bind(pl, "workshop"))
				if s.count_type("sanctum") == 0:
					_button(_title(f["sanctum"]["id"]), f["sanctum"]["cost"], build.bind(pl, "sanctum"))
			"mint":
				_button("Mint", m.d.mint_cost, build.bind(pl, "mint"), m.t < m.d.mint_unlock, "from %s" % _mmss(m.d.mint_unlock))
			"tower":
				_button(_title(f["tower"]["name"]), f["tower"]["cost"], build.bind(pl, "tower"))
			"elite":
				if s.elite != null:
					_button(String(s.elite["name"]), s.elite["cost"], build.bind(pl, "elite"), m.t < m.d.elite_unlock,
							"from %s" % _mmss(m.d.elite_unlock))
			"shrine":
				_button(_title(f["shrine"]["id"]) + " (favor)", m.d.favor["shrine_cost"], build.bind(pl, "shrine"),
						s.favor < m.d.favor["shrine_cost"], "needs favor")
	elif not keys.is_empty():
		var counts := {}
		var can_up := 0
		var up_cost := 0
		var hurt := 0
		for k in keys:
			var pl = _by_key(k)
			var rec = rec_of(pl)
			if rec == null:
				continue
			var id := _asset_id(pl)
			counts[id] = counts.get(id, 0) + 1
			if String(rec["type"]) == "barracks" and rec["done"] and not rec["up"]:
				can_up += 1
				up_cost += f["lines"][rec["line"]]["up_cost"]
			if rec["done"] and rec["ent"] != null and rec["ent"].hp < rec["ent"].maxhp:
				hurt += 1
		var parts := []
		for id in counts:
			parts.append("%s ×%d" % [_title(id), counts[id]])
		info.text = head + "   Selected: " + ", ".join(parts)
		if can_up > 0:
			_button("Upgrade %d (U)" % can_up, up_cost, upgrade_selected, m.t < m.d.upgrade_unlock,
					"from %s" % _mmss(m.d.upgrade_unlock))
		if hurt > 0:
			_button("Repair %d (R)" % hurt, -1, repair_selected)
	else:
		info.text = head + "   Click a plot to build. Drag or double-click to select buildings. F: Autoplay"
	queue_redraw()


## The Keep's commands: armory tracks (gold), boons (favor), Wrathfall (once a match) and buying back fallen heroes.
func _keep_menu(head: String) -> void:
	var m = view.m
	var d = m.d
	var s = m.sides[side]
	info.text = head + "   Keep: armory, boons, Wrathfall, heroes"
	for track in d.armory_tracks:
		var lvl: int = s.armory[track]
		if lvl < d.armory_costs.size():
			_button("%s %d" % [_title(track), lvl + 1], d.armory_costs[lvl], _cmd.bind("armory", track),
					m.t < d.armory_unlock, "from %s" % _mmss(d.armory_unlock))
	for b in d.boons:
		var spec: Dictionary = d.boons[b]
		var wait: int = s.boon_ready[b] - m.t
		var need_shrine: bool = spec.get("requires_shrine", false) and not s.shrine
		var why := "needs the Shrine" if need_shrine else ("ready in %ds" % (wait / 1000) if wait > 0 else "needs favor")
		_button(_title(b) + " (favor)", spec["cost"], _cmd.bind("boon", b),
				need_shrine or wait > 0 or s.favor < spec["cost"], why)
	var unlock: int = m.heroes.side_int(s, "wrathfall_unlock_s", d.wrath["unlock"])
	if not s.wrath_used:
		_button("Wrathfall", -1, wrathfall, m.t < unlock, "from %s" % _mmss(unlock))
	for i in s.heroes.size():
		var h: Dictionary = s.heroes[i]
		if h["state"] == "dead":
			_button("Buy back %s" % _title(h["key"]), m.hero_cost(s, h), _cmd.bind("buyout", i),
					h["ready"] - m.t <= d.buyout_min_wait, "back in %ds" % ((h["ready"] - m.t) / 1000))


## Wrathfall on the largest enemy group, as the AI aims it (core/architect_ai.gd).
func wrathfall() -> bool:
	var m = view.m
	var enemy = m.sides[1 - side]
	var best := 0
	var best_x := -1
	for u in enemy.units:
		if not u.alive:
			continue
		var n := 0
		for v in enemy.units:
			if v.alive and absi(v.x - u.x) <= m.d.wrath["radius"]:
				n += 1
		if n > best:
			best = n
			best_x = u.x
	return best_x >= 0 and _cmd("wrathfall", best_x)


func _button(text: String, cost: int, cb: Callable, locked := false, why := "") -> void:
	var b := Button.new()
	b.text = text + ("" if cost < 0 else "  %dg" % (cost / 1000)) + ("  (%s)" % why if locked else "")
	b.add_theme_font_size_override("font_size", 8)
	b.disabled = locked
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(func(): cb.call())
	buttons.add_child(b)


static func _title(id: String) -> String:
	return id.replace("_sunmarch", "").replace("_", " ").capitalize()


static func _mmss(ms: int) -> String:
	return "%d:%02d" % [ms / 60000, (ms / 1000) % 60]


## Called by the view every simulation second: gold and states change the buttons.
func tick_second() -> void:
	_refresh()


func _draw() -> void:
	if view == null or view.m == null:
		return
	for pl in plots:
		var r: Rect2 = pl["rect"]
		if selected.has(pl["key"]):
			draw_rect(r.grow(-1), SEL, false, 2.0)
		elif pl["key"] == hover:
			draw_rect(r.grow(-1), HOVER, false, 1.0)
	if _boxing:
		draw_rect(_box, Color(SEL, 0.15))
		draw_rect(_box, SEL, false, 1.0)
