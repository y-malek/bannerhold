## Placeholder ground for the match view, until the environment art exists (ART_BIBLE.md 16): the field, the 4-tile
## path (cobbles through each Keep premises to Home Ground, packed earth between), the build sockets and their kerbs, and the
## Banner ring (10.1, 10.2). Flat colours, drawn once.
extends Node2D

const L := preload("res://view/lane_layout.gd")
const FIELD := Color8(0x5E, 0x6B, 0x45)
const EARTH := Color8(0x8C, 0x7A, 0x5A)
const COBBLE := Color8(0x9A, 0x93, 0x86)
const COBBLE_DARK := Color8(0x7B, 0x7E, 0x85)
const KERB := Color8(0xAA, 0xAD, 0xB2)
const PLOT := Color8(0x6E, 0x7A, 0x50)
const SOCKET := Color8(0x52, 0x5E, 0x3C)

var m                     # the match (read only)


func _draw() -> void:
	var d = m.d
	draw_rect(Rect2(0, 0, L.world_w(), L.WORLD_H), FIELD)
	var top := L.PATH_Y - L.PATH_HALF * L.TILE
	var h := 2.0 * L.PATH_HALF * L.TILE
	draw_rect(Rect2(0, top, L.world_w(), h), EARTH)
	var home := 12000            # Home Ground ends 12 tiles from each end (10.1)
	for s in m.sides:
		var a := L.x_px(s.pos(d.premises_lo))
		var b := L.x_px(s.pos(home))
		var x0 := minf(a, b)
		var w := absf(b - a)
		draw_rect(Rect2(x0, top, w, h), COBBLE)
		var cx := x0
		while cx < x0 + w:
			draw_line(Vector2(cx, top), Vector2(cx, top + h), COBBLE_DARK, 1.0)
			cx += L.TILE
		# the build plots: one kerbed field above and one below the path, holding the sockets
		for sign in [-1, 1]:
			var rect := Rect2()
			var first := true
			for p in d.sockets + d.mint_sockets:
				if signi(p[1]) != sign:
					continue
				var r := _socket_rect(s, p[0], p[1], d.socket_half)
				rect = r if first else rect.merge(r)
				first = false
			rect = rect.grow(6)
			draw_rect(rect, PLOT)
			draw_rect(rect, KERB, false, 2.0)
		for p in d.sockets + d.mint_sockets:
			draw_rect(_socket_rect(s, p[0], p[1], d.socket_half).grow(-2), SOCKET, false, 1.0)
		for p in [d.shrine_pos, d.elite_pos]:
			var r := _socket_rect(s, p[0], p[1], d.large_half).grow(4)
			draw_rect(r, PLOT)
			draw_rect(r, KERB, false, 2.0)
	# the Banner ring at the middle of the lane (26-34 tiles from each end)
	var c := Vector2(L.x_px(30000), L.PATH_Y)
	draw_arc(c, 4.0 * L.TILE, 0.0, TAU, 64, KERB, 3.0)


func _socket_rect(s, lx: int, y: int, half: int) -> Rect2:
	var c := Vector2(L.x_px(s.pos(lx)), L.PATH_Y + L.off_tiles(y) * L.TILE)
	var hp := half / 1000.0 * L.TILE
	return Rect2(c.x - hp, c.y - hp, 2.0 * hp, 2.0 * hp)
