## Lane geometry for the view (ART_BIBLE.md 10): simulation milli-tiles to world pixels. View only.
##
## - x: 24 px a tile. Behind each Keep the view shows the whole Keep premises plus a tile (`configure()` reads them from
##   the match: 22 tiles since balance.json v0.5.1's base grid, 10.2).
## - y: the path is a line in the simulation and 4 tiles deep in the view (10.1). A unit on the path (y = 0) stands in
##   one of 9 depth slots, 10 px apart, picked by a hash of its id (10.5). Off the path, y counts from the path's edge,
##   blending in over the first tile so a unit walking to a building never jumps.
extends RefCounted

const TILE := 24.0
const WORLD_H := 540.0
const MARGIN := 1.0             # tiles shown beyond the premises

static var behind := 7.0        # tiles behind each Keep's end of the lane (set by configure)
static var lane := 60.0


## Size the world to a match: its lane and its Keep premises.
static func configure(m) -> void:
	lane = m.d.lane / 1000.0
	behind = -m.d.premises_lo / 1000.0 + MARGIN


static func world_w() -> float:
	return (lane + 2.0 * behind) * TILE
const PATH_Y := 270.0           # the path's centre line
const PATH_HALF := 2.0          # tiles: the path is 4 tiles deep
const SLOTS := 9
const SLOT_PX := 10.0


static func x_px(x_milli: int) -> float:
	return (x_milli / 1000.0 + behind) * TILE


## Tiles from the path's centre for a simulation y (milli-tiles off the path).
static func off_tiles(y_milli: int) -> float:
	var y := y_milli / 1000.0
	return y + signf(y) * minf(absf(y), 1.0) * PATH_HALF


## A unit's feet in world pixels.
static func unit_pos(x_milli: int, y_milli: int, id: int) -> Vector2:
	var slot := float(posmod(id * 2654435761, SLOTS)) - (SLOTS - 1) / 2.0
	var on_path := 1.0 - minf(absf(y_milli / 1000.0), 1.0)
	return Vector2(x_px(x_milli), PATH_Y + off_tiles(y_milli) * TILE + slot * SLOT_PX * on_path)


## A building's anchor: the front (bottom) edge of its socket, centred (14.3: Y-sort by the socket's bottom edge).
static func socket_anchor(x_milli: int, y_milli: int, half_milli: int) -> Vector2:
	return Vector2(x_px(x_milli), PATH_Y + off_tiles(y_milli) * TILE + half_milli / 1000.0 * TILE)


## The Keep and the Gate stand across the path: their anchor is the path's lower edge.
static func across_path(x_milli: int) -> Vector2:
	return Vector2(x_px(x_milli), PATH_Y + PATH_HALF * TILE)


## Towers stand on the path's edges at their simulation x (10.2): 8.0 upper edge, 8.6 lower edge, 9.2 upper, one row
## back. Slot i counts up from 0.
static func tower_anchor(x_milli: int, slot: int) -> Vector2:
	var y := PATH_Y - PATH_HALF * TILE
	if slot % 3 == 1:
		y = PATH_Y + PATH_HALF * TILE + 2.0 * TILE
	elif slot % 3 == 2:
		y -= TILE
	return Vector2(x_px(x_milli), y)
