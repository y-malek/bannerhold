## Headless smoke test of the match viewer (view/match_view.tscn):
## - it builds a Sunmarch mirror and follows the simulation for SIM_S seconds, creating unit, site, tower and Gate
##   piece views from the reviewed art;
## - the view never changes the match (ART_BIBLE.md 18.7): its checksums equal a plain run of the same seed.
##   godot --headless --path . --script res://tests/view_smoke.gd
extends SceneTree

const Match := preload("res://core/match.gd")
const SIM_S := 300
const SEED := 3

var _fail := 0


func _check(ok: bool, what: String) -> void:
	print(("  ok    " if ok else "  FAIL  ") + what)
	if not ok:
		_fail += 1


var _view
var _frames := 0


func _initialize() -> void:
	_view = load("res://view/match_view.tscn").instantiate()
	if _view == null or not _view.has_method("_step"):
		print("view smoke: the viewer script did not load")
		quit(1)
		return
	_view.seed = SEED
	_view.autoplay = true          # the AI plays both sides, so the checksums can be compared with a plain run
	root.add_child(_view)


## The viewer's _ready runs before the first frame; the test runs in that frame. A frame that errors out never reaches
## quit(), so the next one fails the test instead of hanging.
func _process(_delta: float) -> bool:
	_frames += 1
	if _frames > 1:
		print("view smoke: FAILED (the test frame stopped on an error)")
		quit(1)
		return true
	_run(_view)
	return true


func _run(view) -> void:
	# step the simulation through the view, as its _process would, without waiting for real time
	var max_units := 0
	var art_units := 0
	var placeholders := 0
	var built := {}
	for i in SIM_S * 1000 / view.m.tick_ms:
		if view.m.result != null:
			break
		view._step()
		max_units = maxi(max_units, view._units.size())
		for id in view._units:
			var v = view._units[id]["view"]
			if v.entry != null:
				art_units += 1
			else:
				placeholders += 1
		for key in view._sites:
			var site: Dictionary = view._sites[key]
			if site["built"]:
				built[site["id"]] = true
	var m = view.m
	_check(max_units > 10, "units on the lane at once: %d" % max_units)
	_check(art_units > 0, "unit views drawn with art (frames summed): %d; placeholders (stand-in heroes): %d" % [art_units, placeholders])
	_check(built.size() >= 3, "buildings built and drawn: %s" % ", ".join(built.keys()))
	var missing := []
	for key in view._sites:
		if view._sites[key]["view"].entry == null:
			missing.append(view._sites[key]["id"])
	_check(missing.is_empty(), "every building has art (missing: %s)" % ", ".join(missing))
	var pieces := 0
	for g in view._gates:
		for pv in g:
			if pv.entry != null:
				pieces += 1
	_check(pieces == 6, "Gate pieces with art: %d of 6" % pieces)
	_check(view._keeps.size() == 2 and view._keeps[0]["view"].entry != null, "both Keeps drawn with art")
	# determinism: the same seed without the view gives the same checksums
	var plain := Match.new({"seed": SEED, "factions": ["sunmarch", "sunmarch"], "elites": ["lancer_stable", "seraph_spire"]})
	for i in m.tick:
		plain.step()
	_check(plain.checksums == m.checksums, "the view leaves the match unchanged: %d checksums equal" % m.checksums.size())
	plain.dispose()
	print("view smoke: simulated %d s" % (m.t / 1000))
	_controls()
	print("view smoke: %d failed" % _fail)
	quit(1 if _fail else 0)


## The player controls: build a hall through the command bar's path, select it, upgrade it.
func _controls() -> void:
	var v = load("res://view/match_view.tscn").instantiate()
	v.seed = SEED + 1
	v.name = "PlayView"
	root.add_child(v)              # inside a frame, so its _ready runs now
	var c = v.controls
	var m = v.m
	_check(m.ais[0] == null and m.ais[1] != null, "controls: you play blue, the AI plays red")
	var pl = null
	for q in c.plots:
		if q["place"] == "socket" and q["idx"] == 0:
			pl = q
	_check(c.build(pl, "line0"), "controls: a Squire Hall ordered on plot 0")
	var rec = c.rec_of(pl)
	while m.result == null and m.t < maxi(m.d.upgrade_unlock, 30000) + 1000:
		v._step()
	_check(rec != null and rec["done"], "controls: the builder built it")
	c._click(pl["rect"].get_center(), false)
	_check(c.selected.has(pl["key"]), "controls: clicking the plot selects the hall")
	var n: int = c.upgrade_selected()
	_check(n == 1 and rec["up"], "controls: Upgrade turns it into a Knight Hall (%d order)" % n)
	_check(v._building_id(m.sides[0], rec) == "knight_hall", "controls: the view now draws the Knight Hall")
	var keep = null
	for q in c.plots:
		if q["place"] == "keep":
			keep = q
	c._click(keep["rect"].get_center(), false)
	_check(c.selected.has("keep:0") and c.buttons.get_child_count() > 0,
			"controls: the Keep's menu (armory, boons, Wrathfall): %d buttons" % c.buttons.get_child_count())
	while m.t < m.d.armory_unlock + 1000 and m.result == null:
		v._step()
	m.sides[0].gold = maxi(m.sides[0].gold, 2000000)     # test only: enough gold for the first level
	var track: String = m.d.armory_tracks.keys()[0]
	_check(c._cmd("armory", track) and m.sides[0].armory[track] == 1, "controls: the Keep buys armory level 1 (%s)" % track)
	c.toggle_autoplay()
	_check(m.ais[0] != null, "controls: F hands blue to the AI")
	v.queue_free()
