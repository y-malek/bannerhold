extends SceneTree
# Gate 4 environment test, route 1: native Godot authoring.
# Reads arena.json and saves res://native/arena.tscn: a TileMapLayer for the ground (one TileSet atlas from
# tiles.png, 24 x 24), decals above it, and one Y-sorted node holding props and structures. This is what a level
# designer would place by hand in the editor; the script places the same nodes so both routes get identical content.
# Run: godot --headless --path <env_proj> --script res://build_native.gd

func mat(team: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://team_slot.gdshader")
	m.set_shader_parameter("team_lut", load("res://palette_lut.png"))
	m.set_shader_parameter("team", team)
	return m

func _initialize() -> void:
	var t0 := Time.get_ticks_usec()
	var a: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://arena.json"))
	var T: int = int(a["tile"])
	var arena := Node2D.new()
	arena.name = "Arena"
	# ground
	var ts := TileSet.new()
	ts.tile_size = Vector2i(T, T)
	var src := TileSetAtlasSource.new()
	src.texture = load("res://art/" + a["tileset"])
	src.texture_region_size = Vector2i(T, T)
	var cols: int = int(a["tileset_cols"])
	for k in 12:
		src.create_tile(Vector2i(k % cols, k / cols))
	ts.add_source(src, 0)
	var ground := TileMapLayer.new()
	ground.name = "Ground"
	ground.tile_set = ts
	ground.position = Vector2(a["grid_offset"][0], a["grid_offset"][1])
	var rows: Array = a["ground"]
	for r in rows.size():
		var row: Array = rows[r]
		for c in row.size():
			var k: int = int(row[c])
			ground.set_cell(Vector2i(c, r), 0, Vector2i(k % cols, k / cols))
	arena.add_child(ground)
	ground.owner = arena
	var decals := Node2D.new()
	decals.name = "Decals"
	arena.add_child(decals)
	decals.owner = arena
	var ysort := Node2D.new()
	ysort.name = "YSort"
	ysort.y_sort_enabled = true
	arena.add_child(ysort)
	ysort.owner = arena
	var sprites: Dictionary = a["sprites"]
	var k := 0
	for o in a["objects"]:
		var sp: Dictionary = sprites[o["sprite"]]
		var holder := Node2D.new()
		# Explicit names: a scene saved with auto names ("@Node2D@9") collides with nodes created later in another
		# run, which Godot 4.7.2 does not rename, and a sibling with a clashing name stopped drawing (Gate 4).
		holder.name = "%s_%02d" % [o["sprite"], k]
		k += 1
		holder.position = Vector2(o["x"], o["y"])
		if o["mirror"]:
			holder.scale.x = -1
		var s := Sprite2D.new()
		s.name = "Sprite"
		s.texture = load("res://art/" + sp["file"])
		s.centered = false
		s.offset = Vector2(-sp["anchor"][0], -sp["anchor"][1])
		s.material = mat(int(o["team"]))
		holder.add_child(s)
		(decals if o["kind"] == "decal" else ysort).add_child(holder)
		holder.owner = arena
		s.owner = arena
	var ps := PackedScene.new()
	ps.pack(arena)
	var err := ResourceSaver.save(ps, "res://native/arena.tscn")
	print(JSON.stringify({"saved": err == OK, "build_ms": (Time.get_ticks_usec() - t0) / 1000.0,
		"cells": ground.get_used_cells().size(), "objects": a["objects"].size()}))
	quit()
