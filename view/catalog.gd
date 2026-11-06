## Asset catalogue: SpriteFrames and anchors built from each asset's manifest.json (ART_BIBLE.md 18.4: built by a
## script from the manifests, never by hand). Read-only; the view never changes the simulation.
extends RefCounted

const UNITS := "res://assets/units/%s/%s"
const BUILDINGS := "res://assets/buildings/%s/%s"
const STATES := ["construct", "full", "d50", "d25", "destroyed"]

var _cache := {}      # folder -> entry


## The entry for an asset folder: {man, anchor (Vector2), canvas (Vector2i), frames (SpriteFrames)}, or null when the
## folder has no manifest (the view then draws a placeholder).
func entry(folder: String):
	if _cache.has(folder):
		return _cache[folder]
	var path := folder + "/manifest.json"
	if not FileAccess.file_exists(path):
		_cache[folder] = null
		return null
	var man: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var canvas := Vector2i(int(man["canvas"][0]), int(man["canvas"][1]))
	var sf := SpriteFrames.new()
	sf.remove_animation("default")
	var files: Dictionary = man.get("sheet_files", {})
	var anims: Dictionary = man.get("animations", {})
	for name in anims:
		if not files.has(name):
			continue
		var tex: Texture2D = load(folder + "/" + String(files[name]))
		if tex == null:
			continue
		var a: Dictionary = anims[name]
		var n: int = int(a.get("frames", tex.get_width() / canvas.x))
		sf.add_animation(name)
		sf.set_animation_speed(name, float(a.get("fps", 8)))
		sf.set_animation_loop(name, bool(a.get("loop", false)))
		for k in n:
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(k * canvas.x, 0, canvas.x, canvas.y)
			sf.add_frame(name, at)
	# States and the master are one-frame animations, so one AnimatedSprite2D shows any of them.
	for name in STATES + ["master"]:
		if files.has(name) and not sf.has_animation(name):
			var tex: Texture2D = load(folder + "/" + String(files[name]))
			if tex != null:
				sf.add_animation(name)
				sf.set_animation_loop(name, false)
				sf.add_frame(name, tex)
	var e := {"man": man, "anchor": Vector2(float(man["anchor"][0]), float(man["anchor"][1])), "canvas": canvas,
			"frames": sf, "folder": folder}
	_cache[folder] = e
	return e


func unit(faction: String, name: String):
	return entry(UNITS % [faction, name])


func building(faction: String, id: String):
	return entry(BUILDINGS % [faction, id])


## A texture of one file in an asset folder (the Gate's pieces), or null.
func texture(folder: String, file: String) -> Texture2D:
	var p := folder + "/" + file
	return load(p) if ResourceLoader.exists(p) else null
