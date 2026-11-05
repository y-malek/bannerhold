extends SceneTree
# Gate 4 camera probe: builds one variant's scene from res://cam/<variant>/layout.json and captures it at 960x540.
# Ground image, then shadows (ground layer, not Y-sorted, Bible 16.6), then structures and units in one Y-sorted
# layer sorted by their anchor (Bible 18.4). Enemies are mirrored by a parent Node2D with scale.x = -1. Nothing is
# rotated, skewed or scaled except that mirror. Args: <variant> <out.png> [grid]
var n := 0
var sh: Shader
var lut: Texture2D

func mat(team: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("team_lut", lut)
	m.set_shader_parameter("team", team)
	return m

func _initialize() -> void:
	pass

# Built on frame 2. That was a workaround for sprites vanishing in the environment test; the real cause was a node
# name clash with a saved scene (environment/name_clash_repro.gd). This probe loads no saved scene, so it was never
# affected: its frame-0 and frame-2 captures are byte-identical.
func build() -> void:
	var args := OS.get_cmdline_user_args()
	var variant: String = args[0]
	var base := "res://cam/%s/" % variant
	var layout: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + "layout.json"))
	sh = load("res://team_slot.gdshader")
	lut = load("res://palette_lut.png")
	var g := Sprite2D.new()
	g.texture = load(base + "ground.png")
	g.centered = false
	root.add_child(g)
	if args.size() > 2 and args[2] == "grid":
		var gr := Sprite2D.new()
		gr.texture = load(base + "grid.png")
		gr.centered = false
		gr.z_index = 1
		root.add_child(gr)
	var shadows := Node2D.new()
	root.add_child(shadows)
	var ysort := Node2D.new()
	ysort.y_sort_enabled = true
	root.add_child(ysort)
	var sprites: Dictionary = layout["sprites"]
	for it in layout["items"]:
		var s := Sprite2D.new()
		var key: String = it["sprite"]
		var team: int = int(it["team"])
		if it["strip"] != null:
			s.texture = load("res://bench/%s/%s.png" % [key, it["strip"]])
			s.region_enabled = true
			var fr: int = int(it["frame"]) % int(s.texture.get_width() / 48)
			s.region_rect = Rect2(fr * 48, 0, 48, 48)
			s.centered = false
			s.offset = Vector2(-24, -45)
		else:
			var sp: Dictionary = sprites[key]
			s.texture = load(base + sp["file"])
			s.centered = false
			s.offset = Vector2(-sp["anchor"][0], -sp["anchor"][1])
		s.material = mat(team)
		var holder := Node2D.new()
		holder.position = Vector2(it["x"], it["y"])
		if it["mirror"]:
			holder.scale.x = -1
		holder.add_child(s)
		if it["kind"] == "shadow":
			shadows.add_child(holder)
		else:
			ysort.add_child(holder)

func _process(_d: float) -> bool:
	n += 1
	if n == 2:
		build()
	if n == 8:
		var img := root.get_texture().get_image()
		img.save_png(OS.get_cmdline_user_args()[1])
		print("captured ", img.get_width(), "x", img.get_height())
		quit()
	return false
