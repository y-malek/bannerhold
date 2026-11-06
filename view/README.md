# Bannerhold view

Draws the deterministic simulation (`core/`) with the faction art. The view reads the match and never writes to it. It has no random source of its own: depth slots come from unit ids (`docs/art/ART_BIBLE.md` 10.5, 18.7).

## The match viewer

`match_view.tscn` is the project's main scene: a Sunmarch mirror. You play blue's Architect (`player_controls.gd`), and the Architect AI plays red. Press F to hand blue to the AI and watch.

| Input | Action |
|---|---|
| Click a plot | Select it. An empty plot shows its build menu: the three halls, the Sunforge and the Sun Altar on a build plot; a Mint, a tower, the Elite Hall or the Shrine on their own plots |
| Shift-click, drag a box, double-click | Add to the selection; select every building in the box; select every building of that type |
| U / R | Upgrade every selected barracks that can be upgraded (to its T2 hall) / repair the selected buildings |
| Click the Keep | Its armory upgrades (gold), boons (favor), Wrathfall (once a match, on the largest enemy group) and fallen heroes to buy back |
| F | Autoplay: the AI plays your side, or gives it back |
| Esc | Clear the selection |
| A / D, arrows, right- or middle-drag | Pan the lane |
| Home / End | Your base / the enemy base |
| Space, 1-4, F5 | Pause; speed ×1, ×2, ×4, ×8; a new match with the next seed |

Every order goes through `Match.command()`, as the AI's do, so a match stays replayable.

## Files

| File | Contents |
|---|---|
| `player_controls.gd` | Selection, the command bar (build, upgrade, repair, the Keep's menu), Autoplay |
| `match_view.gd` | The scene root: runs the match at its fixed 20 ticks a second, interpolates positions between ticks, and keeps a view for every unit, site, tower, Keep and Gate piece |
| `catalog.gd` | SpriteFrames and anchors built from each asset's `manifest.json` (18.4: built by script, never by hand) |
| `lane_layout.gd` | Simulation milli-tiles to world pixels: 24 px a tile, the whole Keep premises behind each Keep (read from the data), the 4-tile path, 9 depth slots (10) |
| `unit_view.gd` | A unit: sprite offset by its anchor, its own team-shader material (hit flash), enemies mirrored; walk, attack on the tick it strikes, idle, death |
| `structure_view.gd` | A building, tower, Keep or Gate piece: construct, full (its idle loop), d50, d25, destroyed |
| `lane_ground.gd` | Placeholder ground until the environment art exists (16): field, path, cobbled bases, socket plots, the Banner ring |
| `shaders/team_slot.gdshader` | The team recolour (4.4, 18.3) |

## How it reads the simulation

- **Units:** a view for each living unit, named by its data name (`squire`, `sun_knight`, ...), so its art is `assets/units/<faction>/<name>`. It attacks on the tick its attack timer resets, and is hurt when its HP drops. When it leaves the simulation it plays its death and fades.
- **Buildings:** each socket's record. While unfinished it shows the construct state, faint until the builder starts. Built, it shows its idle loop above half HP, then d50 and d25. A barracks shows its T2 hall once its line is upgraded. A destroyed building leaves rubble until the socket is built again (14.5).
- **The Gate:** its three pieces, each sorting on its own row (`pieces` in its manifest; 14.6). **The Keep:** its idle loop, its attack when it fires, and its Breach loop while its wards are down.
- **Not drawn yet:** guild heroes and the builder (no art yet: labelled markers), building action effects and projectiles (13.6, 14.8: shot streaks stand in), and the HUD's art (the command bar is plain Godot controls).

## Tests

- `tests/view_smoke.gd` (headless, in CI after a texture import) builds the viewer on Autoplay and follows 5 simulated minutes. It checks that units, buildings, both Gates and both Keeps are drawn with art, and that the match's checksums equal a plain run of the same seed. Then, through the controls, it builds a Squire Hall, selects it, upgrades it to a Knight Hall, opens the Keep's menu and buys an armory level.
- `tests/view_capture.gd` (needs a window) saves 960×540 frames at three times and three camera positions to `out/view/`.
