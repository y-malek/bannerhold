## One unit on the lane (ART_BIBLE.md 18.4): a node at the unit's feet, the sprite offset by -anchor, its own team
## shader material (the hit flash is per unit), enemies mirrored (scale.x = -1). View only: it reads the simulation's
## unit and never changes it.
extends Node2D

var sprite: AnimatedSprite2D
var entry                    # catalog entry, or null: a placeholder marker (stand-in heroes, the builder)
var mat: ShaderMaterial
var label := ""
var team_color := Color.WHITE
var dying := false
var _busy := false           # a one-shot clip (attack) is playing
var _flash := 0
var _fade := 1.0


func setup(p_entry, p_mat: ShaderMaterial, facing: int, p_label: String, p_color: Color) -> void:
	entry = p_entry
	mat = p_mat
	label = p_label
	team_color = p_color
	scale.x = float(facing)
	if entry != null:
		sprite = AnimatedSprite2D.new()
		sprite.name = "Sprite"
		sprite.centered = false
		sprite.sprite_frames = entry["frames"]
		sprite.offset = -entry["anchor"]
		sprite.material = mat
		sprite.animation_finished.connect(_on_finished)
		add_child(sprite, true)
		_play("idle")
	queue_redraw()


func _play(name: String) -> void:
	if sprite == null:
		return
	var sf: SpriteFrames = sprite.sprite_frames
	if not sf.has_animation(name):
		name = "idle" if sf.has_animation("idle") else "master"
	if sprite.animation != name or not sprite.is_playing():
		sprite.play(name)


## Each simulation tick: moving or not, attacked this tick or not, took damage or not.
func tick(moving: bool, attacked: bool, hurt: bool) -> void:
	if dying:
		return
	if hurt:
		_flash = 2
	if attacked:
		_busy = true
		if sprite != null:
			sprite.play("attack" if sprite.sprite_frames.has_animation("attack") else "idle")
			sprite.frame = 0
		return
	if not _busy:
		_play("walk" if moving else "idle")


## The unit left the simulation: play its death once, then fade out.
func die() -> void:
	dying = true
	_busy = true
	if sprite != null and sprite.sprite_frames.has_animation("death"):
		sprite.play("death")
	else:
		_fade = 0.99


func _on_finished() -> void:
	if dying:
		_fade = 0.99
		return
	_busy = false
	_play("idle")


func _process(delta: float) -> void:
	if mat != null:
		mat.set_shader_parameter("flash", 1.0 if _flash > 0 else 0.0)
	if _flash > 0:
		_flash -= 1
	if _fade < 1.0:
		_fade -= delta * 1.5
		modulate.a = maxf(_fade, 0.0)
		if _fade <= 0.0:
			queue_free()


func _draw() -> void:
	if entry != null:
		return
	# placeholder: a team-coloured diamond with its name, upright whatever the facing
	var p := PackedVector2Array([Vector2(0, -26), Vector2(7, -15), Vector2(0, -4), Vector2(-7, -15)])
	draw_colored_polygon(p, team_color)
	draw_polyline(p + PackedVector2Array([p[0]]), Color8(0x10, 0x1E, 0x39), 1.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(scale.x, 1.0))
	draw_string(ThemeDB.fallback_font, Vector2(-20, -30), label, HORIZONTAL_ALIGNMENT_CENTER, 40, 8, Color.WHITE)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
