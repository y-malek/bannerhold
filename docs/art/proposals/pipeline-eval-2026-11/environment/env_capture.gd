extends SceneTree
# Gate 4 environment test: load one route's arena scene, add the same units into its Y-sorted node, capture 960x540.
# Args: <scene path> <out.png>
var n := 0
var report := {}
var ysort_node: Node

func mat(team: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://team_slot.gdshader")
	m.set_shader_parameter("team_lut", load("res://palette_lut.png"))
	m.set_shader_parameter("team", team)
	return m

func count(node: Node) -> int:
	var k := 1
	for c in node.get_children():
		k += count(c)
	return k

func _initialize() -> void:
	RenderingServer.set_default_clear_color(Color8(0x31, 0x1E, 0x22))
	var args := OS.get_cmdline_user_args()
	var t0 := Time.get_ticks_usec()
	var scn: PackedScene = load(args[0])
	var inst := scn.instantiate()
	report["load_ms"] = (Time.get_ticks_usec() - t0) / 1000.0
	root.add_child(inst)
	report["nodes"] = count(inst)
	var ysort: Node = inst.find_child("YSort", true, false)
	var tl := inst.find_children("*", "TileMapLayer", true, false)
	report["tilemap_layers"] = tl.size()
	report["cells"] = 0 if tl.is_empty() else tl[0].get_used_cells().size()
	report["ground_offset"] = [0, 0] if tl.is_empty() else [tl[0].global_position.x, tl[0].global_position.y]
	ysort_node = ysort
	add_units()

func add_units() -> void:
	var ysort: Node = ysort_node
	var a: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://arena.json"))
	var k := 0
	for u in a["units"]:
		var holder := Node2D.new()
		holder.name = "unit_%02d" % k   # explicit names: see build_native.gd
		k += 1
		holder.position = Vector2(u["x"], u["y"]) - (ysort as Node2D).global_position
		if u["mirror"]:
			holder.scale.x = -1
		var s := Sprite2D.new()
		s.texture = load("res://bench/%s/%s.png" % [u["unit"], u["strip"]])
		s.region_enabled = true
		s.region_rect = Rect2(int(u["frame"]) * 48, 0, 48, 48)
		s.centered = false
		s.offset = Vector2(-24, -45)
		s.material = mat(int(u["team"]))
		holder.add_child(s)
		ysort.add_child(holder)

func _process(_d: float) -> bool:
	n += 1
	if n == 6:
		var img := root.get_texture().get_image()
		img.save_png(OS.get_cmdline_user_args()[1])
		print(JSON.stringify(report))
		quit()
	return false
