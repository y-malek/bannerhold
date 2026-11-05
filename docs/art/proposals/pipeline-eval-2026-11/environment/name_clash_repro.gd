extends SceneTree
# Gate 4 finding, Godot 4.7.2: auto-generated node names clash between a saved scene and a later run.
#
# A scene built by code and saved without explicit names keeps names such as "@Node2D@9", "@Node2D@11".
# In a later run, nodes created by code take names from the same per-run counter ("@Node2D@3", "@Node2D@5"...,
# a holder plus its Sprite2D advancing it by 2). Godot does not make "@" names unique when they are added, so
# siblings end up sharing a name, and in the Gate 4 arena each clashing saved sibling stopped drawing.
#
# Run against the environment test project after building the OLD native/arena.tscn (auto-named holders):
#     godot --path <env_proj> --script res://name_clash_repro.gd            -> duplicates listed
#     godot --path <env_proj> --script res://name_clash_repro.gd -- readable -> none (add_child(node, true))
# Fixes: give saved nodes explicit names (build_native.gd, ldtk_entity_post.gd do now), or add runtime nodes with
# add_child(node, true) (force_readable_name), or give them explicit names.

func _initialize() -> void:
	var node: Node = (load("res://native/arena.tscn") as PackedScene).instantiate()
	root.add_child(node)
	var ys: Node = node.find_child("YSort", true, false)
	var readable := OS.get_cmdline_user_args().size() > 0 and OS.get_cmdline_user_args()[0] == "readable"
	for i in 6:
		var h := Node2D.new()
		var s := Sprite2D.new()
		h.add_child(s)
		ys.add_child(h, readable)
	var seen := {}
	var dup := []
	for c in ys.get_children():
		if seen.has(c.name):
			dup.append(String(c.name))
		seen[c.name] = true
	print("added names ", ys.get_children().slice(-6).map(func(c): return String(c.name)))
	print("duplicate sibling names ", dup)
	quit()
