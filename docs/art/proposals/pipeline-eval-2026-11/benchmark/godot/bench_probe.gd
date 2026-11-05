extends SceneTree
# Gate 3 benchmark probe: imported strips -> SpriteFrames -> AnimatedSprite2D with the team shader, at 960x540.
# Top: every frame of every animation (team A), one row per unit. Bottom: a lane crowd, team A walking east,
# team B mirrored by a parent scale.x = -1, on the path colour. Writes the capture and a JSON report.
const UNITS := ["squire", "sellsword", "ironjaw", "ash_shaman", "builder", "boneling"]
const ORDER := ["rise", "idle", "walk", "attack", "build", "death"]
const FPS := {"rise": 12, "idle": 6, "walk": 10, "attack": 12, "build": 10, "death": 10}
const CELL := 48
var n := 0
var report := {}
var lut: Texture2D
var sh: Shader

func frames_for(u: String) -> SpriteFrames:
	var sf := SpriteFrames.new()
	sf.remove_animation("default")
	for a in ORDER:
		var p := "res://bench/%s/%s.png" % [u, a]
		if not ResourceLoader.exists(p):
			continue
		var tex: Texture2D = load(p)
		var count := tex.get_width() / CELL
		sf.add_animation(a)
		sf.set_animation_speed(a, FPS[a])
		sf.set_animation_loop(a, a in ["idle", "walk", "build"])
		for k in count:
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(k * CELL, 0, CELL, CELL)
			sf.add_frame(a, at)
		report["%s/%s" % [u, a]] = {"frames": count, "size": [tex.get_width(), tex.get_height()], "class": tex.get_class()}
	return sf

func sprite(sf: SpriteFrames, anim: String, frame: int, team: int, playing: bool) -> AnimatedSprite2D:
	var s := AnimatedSprite2D.new()
	s.sprite_frames = sf
	s.centered = false
	s.offset = Vector2(-24, -45)  # anchor (24, 45) on the node position
	s.animation = anim
	s.frame = frame
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("team_lut", lut)
	m.set_shader_parameter("team", team)
	s.material = m
	if playing:
		s.play(anim)
	return s

func _initialize() -> void:
	RenderingServer.set_default_clear_color(Color8(0x25, 0x2B, 0x34))
	lut = load("res://palette_lut.png")
	sh = load("res://team_slot.gdshader")
	var path := ColorRect.new()
	path.color = Color8(0x75, 0x5C, 0x5D)
	path.position = Vector2(0, 444)
	path.size = Vector2(960, 96)
	root.add_child(path)
	var verge := ColorRect.new()
	verge.color = Color8(0x71, 0x68, 0x54)
	verge.position = Vector2(0, 300)
	verge.size = Vector2(960, 144)
	root.add_child(verge)
	var sfs := {}
	for r in UNITS.size():
		var u: String = UNITS[r]
		sfs[u] = frames_for(u)
		var col := 0
		for a in ORDER:
			if not sfs[u].has_animation(a):
				continue
			for k in sfs[u].get_frame_count(a):
				var s := sprite(sfs[u], a, k, 1, false)
				s.position = Vector2(4 + col * 28 + 24, 4 + r * 49 + 45)
				root.add_child(s)
				col += 1
			col += 1
	# Lane crowd: 6 ally units walking east, 6 enemy units mirrored, two depth rows on the path (10 px slots).
	for i in 12:
		var u: String = UNITS[i % 6]
		var a := "walk" if sfs[u].has_animation("walk") else "idle"
		var ally := sprite(sfs[u], a, i % 4, 1, true)
		ally.position = Vector2(40 + (i % 6) * 34 + (i / 6) * 17, 480 + (i / 6) * 20)
		root.add_child(ally)
		var holder := Node2D.new()
		holder.position = Vector2(920 - (i % 6) * 34 - (i / 6) * 17, 480 + (i / 6) * 20)
		holder.scale.x = -1
		holder.add_child(sprite(sfs[u], a, (i + 2) % 4, 2, true))
		root.add_child(holder)
	# The clash: squire vs mirrored ironjaw attacking, 19 px apart (0.8 tiles), on the verge band.
	var sq := sprite(sfs["squire"], "attack", 0, 1, true)
	sq.position = Vector2(470, 420)
	root.add_child(sq)
	var h2 := Node2D.new()
	h2.position = Vector2(489, 420)
	h2.scale.x = -1
	h2.add_child(sprite(sfs["ironjaw"], "attack", 0, 2, true))
	root.add_child(h2)

func _process(_d: float) -> bool:
	n += 1
	if n == 8:
		var img := root.get_texture().get_image()
		img.save_png(OS.get_cmdline_user_args()[0])
		report["viewport"] = [img.get_width(), img.get_height()]
		print(JSON.stringify(report))
		quit()
	return false
