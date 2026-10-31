## Headless batch runner.
##
##   godot --headless --path . --script res://tools/sim_batch.gd -- --jobs jobs.json --out out.jsonl [--shard 0/4]
##   godot --headless --path . --script res://tools/sim_batch.gd -- --one sunmarch marrowkin 3
##
## jobs.json is a list of match setups (see core/match.gd). Each result line is
## {"id": job id, "result": {...}}. tools/batch.py writes jobs and reads results.
extends SceneTree

const Match = preload("res://core/match.gd")
const Defs = preload("res://core/defs.gd")


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var opts := {}
	var i := 0
	while i < args.size():
		var a: String = args[i]
		if a == "--one":
			opts["one"] = [args[i + 1], args[i + 2], int(args[i + 3])]
			i += 4
			continue
		if a.begins_with("--") and i + 1 < args.size():
			opts[a.substr(2)] = args[i + 1]
			i += 2
		else:
			i += 1
	if opts.has("one"):
		_one(opts["one"])
	else:
		_batch(opts)
	quit()


func _one(o: Array) -> void:
	var t0 := Time.get_ticks_msec()
	var mt := Match.new({"seed": o[2], "factions": [o[0], o[1]]})
	var r: Dictionary = mt.run()
	print(JSON.stringify(r, "  "))
	print("ticks %d, %.2f s" % [mt.tick, (Time.get_ticks_msec() - t0) / 1000.0])


func _batch(opts: Dictionary) -> void:
	var jobs = JSON.parse_string(FileAccess.get_file_as_string(opts["jobs"]))
	var shard := [0, 1]
	if opts.has("shard"):
		var p: PackedStringArray = String(opts["shard"]).split("/")
		shard = [int(p[0]), int(p[1])]
	var out := FileAccess.open(opts["out"], FileAccess.WRITE)
	var defs_cache := {}
	var t0 := Time.get_ticks_msec()
	var n := 0
	for ji in jobs.size():
		if ji % shard[1] != shard[0]:
			continue
		var setup: Dictionary = jobs[ji]
		var rules: Array = setup.get("conclave", [])
		var patches: Array = setup.get("balance_patches", [])
		var key := ",".join(PackedStringArray(rules)) + "|" + JSON.stringify(patches)
		if not defs_cache.has(key):
			defs_cache[key] = Defs.new(rules, patches)
		setup["defs"] = defs_cache[key]
		var mt := Match.new(setup)
		var r: Dictionary = mt.run()
		mt.dispose()
		setup.erase("defs")
		out.store_line(JSON.stringify({"id": setup.get("id", ji), "result": r}))
		n += 1
	out.close()
	printerr("shard %d/%d: %d matches in %.1f s" % [shard[0], shard[1], n, (Time.get_ticks_msec() - t0) / 1000.0])
