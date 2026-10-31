## Art lab: renders the golden-sample stand-ins as the game's view will, and saves the frames.
## Needs a window (not --headless):
##   godot --path . --script res://tests/art_lab/art_lab.gd
## Then: python tools/art/verify_art_lab.py
## Captures (out/art_lab/): imported textures at 640x360, raw PNG textures at 640x360,
## imported textures at the Deck's 640x400.
## With -- --screen it also captures the scaled window from the screen, as a player sees it:
## exclusive fullscreen 1920x1080 (x3) and a borderless 1280x800 window (x2, the Deck). Exclusive,
## because Windows' borderless fullscreen shows the frame 2 px low and cuts its last 2 rows; borderless,
## because Windows 11 rounds a framed window's corners. Needs a 1920x1080 monitor and the window
## unobstructed:
##   godot --path . --script res://tests/art_lab/art_lab.gd -- --screen
extends SceneTree

const LAYOUT := "res://tests/art_lab/lab_layout.json"
const SHADER_PATH := "res://view/shaders/team_slot.gdshader"
const LUT_PATH := "res://assets/palettes/palette_lut.png"
const OUT := "res://out/art_lab"
# Frames to let a window-mode change settle before reading the screen.
const SETTLE := 45

var _layout: Dictionary
var _scene: Node2D
var _frame := 0
var _screen := false


func _initialize() -> void:
	_layout = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	_screen = "--screen" in OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	RenderingServer.set_default_clear_color(Color.html(_layout["clear"]))
	_build(false, _layout["ground"])


func _process(_delta: float) -> bool:
	_frame += 1
	if _frame == 6:
		_capture("lab_imported_640x360")
		_build(true, _layout["ground"])
	elif _frame == 12:
		_capture("lab_raw_640x360")
		root.content_scale_size = Vector2i(640, 400)
		DisplayServer.window_set_size(Vector2i(1280, 800))
		_build(false, _layout["ground_deck"])
	elif _frame == 20:
		_capture("lab_imported_640x400")
		if not _screen:
			return true
		root.content_scale_size = Vector2i(640, 360)
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN)
		_build(false, _layout["ground"])
	elif _frame == 20 + SETTLE:
		_capture_screen("screen_pc")
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
		root.content_scale_size = Vector2i(640, 400)
		DisplayServer.window_set_size(Vector2i(1280, 800))
		DisplayServer.window_set_position(Vector2i(80, 80))
		_build(false, _layout["ground_deck"])
	elif _frame == 20 + 2 * SETTLE:
		_capture_screen("screen_deck")
		return true
	return false


func _texture(path: String, raw: bool) -> Texture2D:
	if not raw:
		return load(path)
	var img := Image.load_from_file(ProjectSettings.globalize_path(path))
	return ImageTexture.create_from_image(img)


func _build(raw: bool, ground: Array) -> void:
	if _scene:
		_scene.queue_free()
	_scene = Node2D.new()
	root.add_child(_scene)
	for g in ground:
		var r := ColorRect.new()
		r.position = Vector2(g[0], g[1])
		r.size = Vector2(g[2] - g[0], g[3] - g[1])
		r.color = Color.html(g[4])
		_scene.add_child(r)
	var lane := Node2D.new()
	lane.y_sort_enabled = true
	_scene.add_child(lane)
	var shader: Shader = load(SHADER_PATH)
	var lut := _texture(LUT_PATH, raw)
	for p in _layout["placements"]:
		var s: Dictionary = _layout["sprites"][p["id"]]
		# The view node sits on the sim position; the enemy side mirrors around it (ART_BIBLE.md 11.6).
		var view := Node2D.new()
		view.position = Vector2(p["x"], p["y"])
		if p["team"] == "b":
			view.scale = Vector2(-1, 1)
		var spr := Sprite2D.new()
		spr.centered = false
		spr.offset = Vector2(-s["anchor"][0], -s["anchor"][1])
		spr.texture = _texture(s["file"], raw)
		var mat := ShaderMaterial.new()
		mat.shader = shader
		mat.set_shader_parameter("team_lut", lut)
		mat.set_shader_parameter("team", 1 if p["team"] == "a" else 2)
		spr.material = mat
		view.add_child(spr)
		lane.add_child(view)


func _capture(name: String) -> void:
	var img := root.get_texture().get_image()
	var path := ProjectSettings.globalize_path(OUT + "/" + name + ".png")
	img.save_png(path)
	print("captured ", name, " ", img.get_width(), "x", img.get_height())


# The window's client area as the monitor shows it, after the integer stretch (not the 640-wide viewport).
func _capture_screen(name: String) -> void:
	var screen := DisplayServer.window_get_current_screen()
	var shot := DisplayServer.screen_get_image(screen)
	var rect := Rect2i(DisplayServer.window_get_position() - DisplayServer.screen_get_position(screen),
			DisplayServer.window_get_size())
	var img := shot.get_region(rect)
	var path := ProjectSettings.globalize_path(OUT + "/" + name + ".png")
	img.save_png(path)
	print("captured ", name, " ", img.get_width(), "x", img.get_height(), " from screen ", screen, " window ", rect,
			" mode ", DisplayServer.window_get_mode())
