## One structure on the lane (ART_BIBLE.md 18.4): a building, tower, Keep, or one piece of the Gate. The node sits at
## its Y-sort point; the sprite is offset so the canvas anchor (or a Gate piece's sort row) lands there. View only.
extends Node2D

var sprite: AnimatedSprite2D
var entry                    # catalog entry, or null for a placeholder
var mat: ShaderMaterial
var state := ""
var _size := Vector2(48, 48)


## sort_row: for a Gate piece, the canvas row it sorts on; -1 sorts on the anchor.
func setup(p_entry, team_mat: ShaderMaterial, sort_row := -1, frames: SpriteFrames = null) -> void:
	entry = p_entry
	mat = team_mat
	sprite = AnimatedSprite2D.new()
	sprite.name = "Sprite"
	sprite.centered = false
	sprite.material = mat
	if entry != null:
		sprite.sprite_frames = frames if frames != null else entry["frames"]
		var a: Vector2 = entry["anchor"]
		sprite.offset = Vector2(-a.x, -(a.y if sort_row < 0 else float(sort_row)))
		_size = Vector2(entry["canvas"])
	add_child(sprite, true)


## Show a state or loop by name; falls back to the master when the asset lacks it.
func show_state(name: String, alpha := 1.0) -> void:
	modulate.a = alpha
	if entry == null:
		state = name
		queue_redraw()
		return
	var sf: SpriteFrames = sprite.sprite_frames
	var n := name if sf.has_animation(name) else ("full" if sf.has_animation("full") else "master")
	if not sf.has_animation(n):
		visible = false
		return
	visible = true
	if n != state:
		state = n
		sprite.play(n)


## Play a one-shot clip (the Keep's attack), then return to `back`.
func play_once(name: String, back: String) -> void:
	if entry == null or not sprite.sprite_frames.has_animation(name):
		return
	state = name
	sprite.play(name)
	if not sprite.animation_finished.is_connected(_back):
		sprite.animation_finished.connect(_back)
	set_meta("back", back)


func _back() -> void:
	if has_meta("back"):
		var b: String = get_meta("back")
		remove_meta("back")
		state = ""
		show_state(b, modulate.a)


func _draw() -> void:
	if entry == null:
		draw_rect(Rect2(-_size.x / 2, -_size.y, _size.x, _size.y), Color(0.5, 0.5, 0.5, 0.8))
