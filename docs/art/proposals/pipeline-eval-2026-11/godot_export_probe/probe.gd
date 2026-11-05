extends SceneTree
# Loads an exported SpriteFrames scene, places it at a known anchor for team A and team B (mirrored), captures the frame.
var n := 0
var out := {}
func _initialize() -> void:
	RenderingServer.set_default_clear_color(Color(0.2, 0.2, 0.2))
	var scn: PackedScene = load(OS.get_cmdline_user_args()[0])
	var lut: Texture2D = load("res://palette_lut.png")
	var sh: Shader = load("res://team_slot.gdshader")
	for team in [1, 2]:
		var holder := Node2D.new()
		holder.position = Vector2(100 if team == 1 else 200, 100)
		if team == 2:
			holder.scale.x = -1
		var spr: AnimatedSprite2D = scn.instantiate()
		var mat := ShaderMaterial.new()
		mat.shader = sh
		mat.set_shader_parameter("team_lut", lut)
		mat.set_shader_parameter("team", team)
		spr.material = mat
		holder.add_child(spr)
		root.add_child(holder)
		out["anim_%d" % team] = [spr.animation, spr.sprite_frames.get_frame_count(spr.animation), spr.sprite_frames.get_animation_speed(spr.animation), spr.sprite_frames.get_animation_loop(spr.animation), spr.offset, spr.centered]
func _process(_d: float) -> bool:
	n += 1
	if n == 6:
		var img := root.get_texture().get_image()
		img.save_png(OS.get_cmdline_user_args()[1])
		print(JSON.stringify(out))
		quit()
	return false
