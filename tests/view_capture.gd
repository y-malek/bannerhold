## Captures of the match viewer at the logical 960x540, for review. Needs a window (not --headless):
##   godot --path . --script res://tests/view_capture.gd [-- --seed N]
## Writes out/view/match_<seed>_<time>s_<where>.png: the simulation stepped to each time, the camera on the blue base,
## the middle of the lane and the red base.
extends SceneTree

const OUT := "res://out/view"
const TIMES := [75, 180, 330]
const WHERE := {"blue": 0.0, "middle": 384.0, "red": 99999.0}

var _view
var _plan: Array = []        # [time s, where, camera x]
var _wait := 0
var _seed := 5


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var i := args.find("--seed")
	if i >= 0 and i + 1 < args.size():
		_seed = int(args[i + 1])
	root.content_scale_size = Vector2i(960, 540)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	_view = load("res://view/match_view.tscn").instantiate()
	_view.seed = _seed
	_view.autoplay = true          # both sides built up, for the review frames
	root.add_child(_view)
	for t in TIMES:
		for w in WHERE:
			_plan.append([t, w, WHERE[w]])


func _process(_delta: float) -> bool:
	if _view.m == null:
		return false
	_view.paused = true
	if _wait > 0:
		_wait -= 1
		if _wait == 0:
			var p: Array = _plan.pop_front()
			var img := root.get_texture().get_image()
			var f := "%s/match_%d_%03ds_%s.png" % [OUT, _seed, p[0], p[1]]
			img.save_png(ProjectSettings.globalize_path(f))
			print("saved ", f)
		return false
	if _plan.is_empty():
		quit(0)
		return true
	var p: Array = _plan[0]
	while _view.m.t < p[0] * 1000 and _view.m.result == null:
		_view._step()
	_view.acc = 0.0
	_view.cam.position.x = 0.0
	_view._pan(p[2])
	_wait = 12                   # let one-shot clips and the camera settle for a few frames
	return false
