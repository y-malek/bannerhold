## Golden-sample review: plays every animation of the seven golden-sample assets (ART_BIBLE.md v1.5, Appendix C)
## the way the view will draw them: a node at the anchor, the sprite offset by -anchor, the team shader, the enemy
## mirrored by a parent scale.x = -1, nearest filtering at the 960x540 logical view (x2 on a 1080p screen).
## Team A plays on the left half, team B mirrored on the right; a 0.71 ground shadow under each unit (hybrid45, 16.6).
## Every node gets an explicit name (18.4). Needs a window (not --headless):
##   godot --path . --script res://tests/art_lab/golden_review.gd                 (watch; close the window to quit)
##   godot --path . --script res://tests/art_lab/golden_review.gd -- --capture    (saves out/art_lab/golden_review_*.png)
##   ... -- --set sunmarch [--capture]   (Sunmarch batch 1a instead of the golden sample)
extends SceneTree

const ASSETS := {
	"squire": "res://assets/units/sunmarch/squire",
	"boneling": "res://assets/units/marrowkin/boneling",
	"skullsplitter": "res://assets/units/brimhorn/skullsplitter",
	"bone_colossus": "res://assets/units/marrowkin/bone_colossus",
	"war_mammoth": "res://assets/units/brimhorn/war_mammoth",
	"captain_rook": "res://assets/legends/captain_rook",
	"squire_hall": "res://assets/buildings/sunmarch/squire_hall",
}
const ROWS := [["squire", "boneling", "skullsplitter"], ["captain_rook"], ["bone_colossus"], ["war_mammoth"], ["squire_hall"]]
const ROW_Y := [62, 150, 262, 400, 532]
# --set sunmarch: Sunmarch batch 1a (NEXT_STEPS_2026-11.md 5), the golden Squire beside its faction
const SUNMARCH := {
	"squire": "res://assets/units/sunmarch/squire",
	"bowman": "res://assets/units/sunmarch/bowman",
	"lightbow": "res://assets/units/sunmarch/lightbow",
	"acolyte": "res://assets/units/sunmarch/acolyte",
	"dawn_priest": "res://assets/units/sunmarch/dawn_priest",
	"sun_knight": "res://assets/units/sunmarch/sun_knight",
	"dawn_lancer": "res://assets/units/sunmarch/dawn_lancer",
	"sun_seraph": "res://assets/units/sunmarch/sun_seraph",
	"trebuchet": "res://assets/units/sunmarch/trebuchet",
	"valen_the_bright": "res://assets/legends/valen_the_bright",
}
const SUNMARCH_ROWS := [["squire", "bowman", "lightbow"], ["acolyte", "dawn_priest", "sun_knight"], ["dawn_lancer", "sun_seraph"], ["valen_the_bright"], ["trebuchet"]]
const SUNMARCH_Y := [60, 125, 212, 318, 532]
var _assets: Dictionary = ASSETS
var _rows: Array = ROWS
var _row_y: Array = ROW_Y
var _set := "golden"
const OUT := "res://out/art_lab"
const HOLD_S := 1.0  # seconds a one-shot clip rests on its last frame before the review plays it again
var _frame := 0
var _capture := false
var _sh: Shader
var _lut: Texture2D


func _mat(team: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _sh
	m.set_shader_parameter("team_lut", _lut)
	m.set_shader_parameter("team", team)
	return m


func _frames(dir: String, man: Dictionary) -> SpriteFrames:
	var sf := SpriteFrames.new()
	sf.remove_animation("default")
	var cw: int = int(man["canvas"][0])
	var ch: int = int(man["canvas"][1])
	var anims: Dictionary = man["animations"]
	var sheets: Dictionary = man["sheet_files"]
	for name in sheets:
		if name == "master":
			continue
		var tex: Texture2D = load("%s/%s" % [dir, sheets[name]])
		sf.add_animation(name)
		var a: Dictionary = anims.get(name, {"fps": 2, "loop": true})
		sf.set_animation_speed(name, float(a.get("fps", 6)))
		sf.set_animation_loop(name, true)  # review: every clip loops so it can be watched
		# A one-shot clip (hit, attack, death, spawn pulse) holds its last frame for HOLD_S before it repeats, as it
		# plays once in the game; looped back to back, a 2-frame hit reads as a buzz.
		var one_shot := not bool(a.get("loop", true))
		var n: int = tex.get_width() / cw
		for k in n:
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(k * cw, 0, cw, ch)
			var dur := 1.0
			if one_shot and k == n - 1:
				dur += HOLD_S * float(a.get("fps", 6))
			sf.add_frame(name, at, dur)
	return sf


func _unit(parent: Node, id: String, team: int, pos: Vector2, anim: String, sf: SpriteFrames, man: Dictionary) -> void:
	var holder := Node2D.new()
	holder.name = "%s_%s_t%d" % [id, anim, team]
	holder.position = pos
	if team == 2:
		holder.scale.x = -1
	if man["category"] != "structure":
		var shadow := Sprite2D.new()
		shadow.name = "shadow"
		var w := int(round(float(man["footprint"][0]) * 24.0))
		var h := maxi(3, int(round(float(man["footprint"][1]) * 24.0)))
		var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
		for y in h:
			for x in w:
				var dx := (x + 0.5 - w / 2.0) / (w / 2.0)
				var dy := (y + 0.5 - h / 2.0) / (h / 2.0)
				if dx * dx + dy * dy <= 1.0:
					img.set_pixel(x, y, Color8(0x58, 0x3A, 0x2F))
		shadow.texture = ImageTexture.create_from_image(img)
		# centred on the body, not on a front anchor (ART_BIBLE.md 10.4, 16.6): the visible bounds' centre
		var vb: Array = man["visible_bounds"]
		shadow.position = Vector2(float(vb[0]) + float(vb[2]) / 2.0 - float(man["anchor"][0]), -1)
		holder.add_child(shadow)
	var s := AnimatedSprite2D.new()
	s.name = "sprite"
	s.sprite_frames = sf
	s.centered = false
	s.offset = Vector2(-float(man["anchor"][0]), -float(man["anchor"][1]))
	s.material = _mat(team)
	s.play(anim)
	holder.add_child(s)
	parent.add_child(holder)


func _initialize() -> void:
	_capture = "--capture" in OS.get_cmdline_user_args()
	if "sunmarch" in OS.get_cmdline_user_args():
		_set = "sunmarch"
		_assets = SUNMARCH
		_rows = SUNMARCH_ROWS
		_row_y = SUNMARCH_Y
	# The game's scaling (project.godot, ART_BIBLE.md 18.1): the 960x540 view at a whole-number scale, nearest filter.
	root.content_scale_size = Vector2i(960, 540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_KEEP
	root.content_scale_stretch = Window.CONTENT_SCALE_STRETCH_INTEGER
	# Exclusive fullscreen, as the art lab's --screen check: x2 on a 1920x1080 monitor (18.6, Appendix B #20)
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN)
	RenderingServer.set_default_clear_color(Color8(0x75, 0x5C, 0x5D))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_sh = load("res://view/shaders/team_slot.gdshader")
	_lut = load("res://assets/palettes/palette_lut.png")
	var lane := Node2D.new()
	lane.name = "Lane"
	lane.y_sort_enabled = true
	root.add_child(lane)
	for r in _rows.size():
		var x := 16.0
		var total := 0
		var widest := 0.0
		for id in _rows[r]:
			var mm: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_assets[id] + "/manifest.json"))
			total += mm["sheet_files"].size() - 1
			widest = maxf(widest, float(mm["canvas"][0]))
		var fit := (448.0 - widest * 0.5) / float(total)
		for id in _rows[r]:
			var dir: String = _assets[id]
			var man: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "/manifest.json"))
			var sf := _frames(dir, man)
			var names := sf.get_animation_names()
			var cw: float = float(man["canvas"][0])
			var step: float = minf(maxf(cw * 0.55, 26.0), fit)
			for i in names.size():
				_unit(lane, id, 1, Vector2(x + i * step + float(man["anchor"][0]) * 0.5, _row_y[r]), names[i], sf, man)
				_unit(lane, id, 2, Vector2(936.0 - (x + i * step) - float(man["anchor"][0]) * 0.5, _row_y[r]), names[i], sf, man)
			x += names.size() * step + 10.0


func _process(_delta: float) -> bool:
	_frame += 1
	if _capture and _frame in [50, 57, 64]:
		root.get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s_review_%d.png" % [OUT, _set, _frame]))
	if _capture and _frame == 66:
		# the screen as a player sees it, to prove the x2 scale (not only the logical frame)
		var shot := DisplayServer.screen_get_image(DisplayServer.window_get_current_screen())
		if shot:
			shot.save_png(ProjectSettings.globalize_path("%s/%s_review_screen.png" % [OUT, _set]))
		print("golden_review: saved captures to out/art_lab/ (window %s, scale %s)" % [DisplayServer.window_get_size(), root.get_final_transform().get_scale()])
		quit()
	return false
