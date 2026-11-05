@tool
# Gate 4 environment test: the LDtk importer's entity post-import script (the integration code LDtk needs).
# The importer gives entities as dictionaries; this turns each into the same Sprite2D the native route places:
# decals in a plain node, props and structures in a Y-sorted node, team material, mirror by a parent scale.x = -1.

func mat(team: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://team_slot.gdshader")
	m.set_shader_parameter("team_lut", load("res://palette_lut.png"))
	m.set_shader_parameter("team", team)
	return m

func post_import(entity_layer: LDTKEntityLayer) -> LDTKEntityLayer:
	var decals := Node2D.new()
	decals.name = "Decals"
	var ysort := Node2D.new()
	ysort.name = "YSort"
	ysort.y_sort_enabled = true
	entity_layer.add_child(decals)
	entity_layer.add_child(ysort)
	decals.owner = entity_layer
	ysort.owner = entity_layer
	var k := 0
	for e in entity_layer.entities:
		var f: Dictionary = e["fields"]
		var holder := Node2D.new()
		holder.name = "%s_%02d" % [f["sprite"], k]   # explicit names (see build_native.gd)
		k += 1
		holder.position = Vector2(e["position"])
		if f["mirror"]:
			holder.scale.x = -1
		var s := Sprite2D.new()
		s.name = "Sprite"
		s.texture = load("res://art/%s.png" % f["sprite"])
		s.centered = false
		s.offset = Vector2(-f["ax"], -f["ay"])
		s.material = mat(int(f["team"]))
		holder.add_child(s)
		(decals if f["kind"] == "decal" else ysort).add_child(holder)
		holder.owner = entity_layer
		s.owner = entity_layer
	return entity_layer
