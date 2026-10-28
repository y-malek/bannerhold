## Load every core script once and report parse errors.
##   godot --headless --path . --script res://tools/check_scripts.gd
extends SceneTree
func _init() -> void:
	for p in ["res://core/hero_state.gd", "res://core/heroes.gd", "res://core/match.gd"]:
		var s = load(p)
		print(p, " -> ", s != null)
	quit()
