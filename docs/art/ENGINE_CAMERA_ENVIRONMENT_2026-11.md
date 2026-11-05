# Bannerhold engine validation, camera and environment, November 2026 (Gate 4)

**Date:** 2026-11-05. **Status:** Gate 4 approved by the owner on 2026-11-05: **hybrid45** is the camera decision (section 1.5). The Art Bible still reads 35° until Gate 6 makes the edit; nothing here edits the Bible, `art_specs.json` or the Asset Register. Evidence is in [`proposals/pipeline-eval-2026-11/camera/`](proposals/pipeline-eval-2026-11/camera/) and [`proposals/pipeline-eval-2026-11/environment/`](proposals/pipeline-eval-2026-11/environment/).

Everything was rendered in Godot 4.7.2 (Compatibility renderer, OpenGL 3.3) at the project's 960×540 logical view, with integer scaling, nearest-neighbour filtering, `team_slot.gdshader` and Lossless imports.

## 0. The Gate 3 tooling changes (approved, done)

| Change | Where | Check that it works |
|---|---|---|
| Strip mode: an animation from PixelLab to a strip on the spec canvas. Snaps to the master's colours, removes islands ≤ 24 px, sets the outline, team codes and floor row; no re-centring; `--offset` for v3 frames; `--reverse`, `--skip`, `--no-floor` | `tools/art/import_pixellab.py --strip --master` | Re-made 12 of the Gate 3 strips (including the reversed rise) byte for byte; the Route B attack crops with 0 px clipped; normal master import unchanged; `--strip` without `--master` refuses |
| Master height is an **error** (it was a note); idle stays a note | `tools/art/check_sprites.py` | The 24 px first-round squire now fails ("visible height 24 … max 2 px off"); the on-spec masters pass; 16 px masters are still skipped as before |
| **Team-leak check:** a frame with more than twice the master's team-slot pixels plus 12 fails; under a quarter is a note | `tools/art/check_sprites.py` | Fails the boneling's attack frames 2 and 3 (62 and 52 against 7) and nothing else; notes the sellsword's attack frame 4 (4 against 18) |
| Pro Flash sizes rounded up to multiples of 4, capped at the canvas | `tools/art/build_pixellab_plan.py` | Plan regenerated: 0 sizes left that aren't multiples of 4; 4,298 generations before retries (unchanged); 7 golden `prompt.md` files changed only in their size lines |

## 1. Camera: 35° against 45°

### 1.1 What "the camera angle" changes

The lane stays horizontal at 24 px per tile in every variant; that's the owner's requirement, and the horizontal scale never changes. A camera tilted *t* degrees down, orthographic and with no yaw, changes only two things:
- a tile of **depth** (towards and away from the camera) becomes 24 × sin *t* px tall on screen;
- a **height** becomes cos *t* of its size.

So the camera decides:
- how deep the path and plots look;
- how flat ground circles are (shadows, team rings, area effects);
- how much roof and top plane a building shows compared with its front wall.

It barely touches the characters: at 30 px tall, the difference between 35° and 45° is 1–2 px of head and shoulder top. That's below what PixelLab holds steady, and PixelLab offers only "low top-down" and "high top-down" views, so there's no per-degree character variant to generate. The units are therefore the **same Gate 3 sprites in every variant**, and the authored variants differ where the camera really shows.

### 1.2 The variants

All variants were authored by `camera/author_variants.py` from one geometric model and rendered by `camera/cam_probe.gd`. Nothing is rotated, skewed or scaled at runtime; enemies are mirrored by a parent `scale.x = -1`, as in the game.

| Variant | Meaning |
|---|---|
| **bible** | The Bible as drawn today: square 24×24 ground tiles, 2:1 ellipses, buildings on the 35° model. It's the reference: square tiles and 2:1 ellipses don't match any single camera (Gate 1 evaluation, section 9) |
| **35** | A geometric 35° camera |
| **45** | A geometric 45° camera |
| **hybrid45** | The Bible's square ground and layout, with every drawn element (buildings, shadows, rings) at 45° |

The scene is the HOME view (tiles −6 to 34): the Keep, 14 barracks in their fenced grids, three towers, the Gate, a trebuchet and a war mammoth (Bible blockouts at 24 px per tile), 18 troops in the 9 depth slots, a hero ring and the builder.

### 1.3 Measurements (observed, from the authored sprites and the Godot captures)

| | bible | 35 | 45 | hybrid45 |
|---|---:|---:|---:|---:|
| Depth tile on screen | 24.0 px | 13.8 px | 17.0 px | 24.0 px |
| Path (4 tiles deep) | 96 px | 55 px | 68 px | 96 px |
| Field (22.5 tiles deep) | 540 px | 310 px | 382 px | 540 px |
| Depth-slot spacing (Bible 10.5) | 9.6 px | 5.5 px | 6.8 px | 9.6 px |
| Troop shadow (0.9 tile) | 22×11 | 22×13 | 22×16 | 22×16 |
| Hero ring (Bible 7.4: 21×8) | 21×8 | 21×12 | 21×15 | 21×15 |
| War mammoth shadow (2.4 tiles) | 58×29 | 58×33 | 58×41 | 58×41 |
| Barracks (spec 66×63) | 67×66 | 67×66 | 67×61 | 67×61 |
| Tower | 43×100 | 43×100 | 43×93 | 43×93 |
| Keep (spec 6 H = 180) | 151×177 | 151×177 | 151×162 | 151×162 |
| **Unit pixels hidden by units in front** (20 units) | **17.8 %** | **30.9 %** | **26.3 %** | **17.8 %** |
| Units more than half hidden | 1 | 5 | 5 | 1 |
| Colours in the capture / off the palette | 47 / 0 | 47 / 0 | 47 / 0 | 47 / 0 |

### 1.4 What the captures show (inspected by eye at 1× and 2×)

| Test | Finding |
|---|---|
| Character proportions | Identical by design. The PixelLab "low top-down" sprites sit naturally on all four grounds; nothing about them says 35° rather than 45° |
| Roof and front wall | At 45° front walls are 7–10 % shorter and top planes deeper. Roofs' front slopes are nearly the same height in both, because the drop in wall height and the extra depth cancel out. **At this scale the building difference between 35° and 45° is small** |
| Weapon readability | Unchanged on the sprites. Weapons get hidden more on the geometric grounds because units stand closer in depth (the overlap row) |
| Unit overlap | **The largest effect.** A true 35° or 45° camera squeezes the path's 4 tiles into 55 or 68 px, so the 9 depth slots are 5.5–6.8 px apart. 26–31 % of unit pixels end up hidden, and 5 of 20 units are more than half hidden. The square-tile ground keeps 9.6 px slots and 17.8 % |
| Large-unit scale | The mammoth and trebuchet read the same; their shadows grow from 58×29 to 58×41 at 45°, which grounds them better |
| Ground-plane clarity | On the geometric grounds the tile grid and cobbles foreshorten correctly and the Banner ring reads as a circle on the ground. On the square ground the ring is a 2:1 ellipse on a grid of squares, the one inconsistent element |
| Building silhouettes | On the geometric grounds the 2.25-tile socket rows are only 31 px (35°) or 38 px (45°) apart, so each 66 px barracks hides most of the one behind it. The grids turn into a wall of roofs. On the square ground (54 px apart) each barracks still shows its front |
| Battlefield readability | The square ground, bible or hybrid45, reads best: a crowd you can follow unit by unit. The geometric grounds also leave 160–230 px of the 540 rows to the stands, unless the arena gets more depth tiles, which would move the sockets' simulation positions (GDD 3.1, 17 #9) |
| Cohesion with Eslabong's three-quarter view | Eslabong (by eye, from the owner's references; nothing opened or copied) uses square floor tiles with upright figures, which is the bible and hybrid45 approach. The geometric variants look more "correct" but less like that reference |

### 1.5 Recommendation (Gate 4 decision)

**Keep the square-tile ground and layout, and choose the angle only for what is drawn on it.** Since the owner describes the camera as 45° with a horizontal lane, **hybrid45** is the closest match that loses no readability. It would change:
- shadows, team rings and area-effect ellipses: from 2:1 to about 1.41:1, so the hero ring becomes 21×15;
- building top planes: drawn at the 45° depth, which makes walls about 8 % shorter.

It keeps units, path depth, socket spacing and the simulation layout exactly as they are.

A true geometric 45° (or 35°) is **not recommended**: it hides 48–74 % more unit pixels (26.3 % and 30.9 % against 17.8 %), turns the build grids into rows of roofs, and either shrinks the field or forces a new arena layout.

If the owner approves hybrid45, Gate 6 updates Bible sections 3 (the camera wording), 7.4 (ring 21×15), 10.3 and 16.6 (ellipse ratio 0.71) and 14.4 (building heights), and `art_specs.json` footprints. **Until then the Bible's 35° wording stands unchanged.**

## 2. Environment: native Godot against LDtk

### 2.1 The test

One arena (the FRONT view, tiles 14 to 54) is defined once in `environment/arena.json` by `arena_def.py` and built two ways:

| Element | How |
|---|---|
| Background terrain, main path, ground details | A 24×24 tileset drawn by script: 3 verge, 3 path, 2 cobble, 2 path-edge and 2 tufted-verge tiles; 920 cells; the grid shifted 6 px so the path's 9.25-tile edge falls on a tile row |
| Faction banners | 5, from a PixelLab candidate sheet. Team-coded, so the enemy's turn red |
| Rocks, rubble and static props | 2 rocks, 2 rubble piles, 4 braziers, crates, a barrel and a rack, each picked from a PixelLab `create_image_pro` sheet of 36–64 candidates |
| Structures | The enemy Gate (two towers across the path), a tower and a barracks |
| Decals | The Banner ring and the stands |
| Foreground occlusion | Y-sort. An enemy ironjaw walks behind the Gate's south tower and is correctly hidden by it (`captures/occlusion_gate_x3.png`) |

**Routes compared:**
1. **Native:** `build_native.gd` places a TileMapLayer, a decal node and a Y-sorted node, then saves `native/arena.tscn`. It's the same node tree a designer would place by hand in the editor.
2. **LDtk:** `make_ldtk.py` writes `arena.ldtk` in LDtk 1.5.3's own format, cloned from its `Typical_TopDown_example.ldtk`, since the editor isn't installed. The heygleeson importer (MIT, commit `0ecab8d`) imports it as an editor plugin in a scratch project, and two post-import scripts turn the entities into sprites.

### 2.2 Results (observed)

| | Native | LDtk |
|---|---|---|
| **Godot output** | — | **Pixel-identical to native: 0 of 518,400 pixels differ** |
| Colours / off the palette | 45 / 0 | 45 / 0 |
| Nodes | 58 | 60 (adds a World and a Level wrapper) |
| Files | `arena.tscn`, 31 KB text | `arena.ldtk` 272 KB JSON → `levels/Arena.scn` 50 KB binary, `tilesets/tileset_24px.res`, and the world scene in `.godot/imported/` |
| Build or import time | 21 ms build | 194 ms import (3.4 s including editor start-up) |
| Load time | 13.5 ms | 17.5 ms |
| Code Bannerhold has to own | 0 (the editor), or the 65-line builder used here | 42 lines of post-import scripts (`ldtk_entity_post.gd` 33, `ldtk_level_post.gd` 9) |
| Dependencies | None | The LDtk editor (not installed), plus an editor plugin of 38 files and 1,715 GDScript lines. Its author tested it against LDtk 1.4.1; 1.5.3 passed its version check here |
| Problems met | None | (1) Entity nodes vanish from the saved level unless a level post-import re-owns them; found and fixed. (2) Invalid-UID warnings on the first import. (3) Import options live in `arena.ldtk.import` and have to be set per file |
| What it adds | — | A visual editor for tile painting and entity placement. Neither is needed by a fixed 60-tile lane whose structures sit on simulation sockets |

### 2.3 Verdict

**LDtk stays optional and isn't adopted.** It reproduces the native result exactly, so it costs nothing in quality, but it gives no measurable advantage for this game:
- the lane is one fixed strip;
- structures sit on fixed simulation sockets;
- the decoration is a few dozen props.

In return it adds an external editor, an editor plugin and post-import code to maintain. Gate 1 expected this; it's now measured.

**Recommended environment route:** a native TileMapLayer for ground tiles, plus props, decals and structures placed in Godot scenes or from a JSON layout like `arena.json`. Use PixelLab `create_image_pro` candidate sheets for props: 10 generations buys 36–64 variants of one kind of prop.

## 3. An engine finding (Godot 4.7.2): auto-generated node names clash

**What happened:** in the environment capture, adding units to the arena's Y-sorted node made banners disappear, one more per unit beyond the third, so three of five went missing.

**Cause, proven:**
- The native builder saved its holder nodes with Godot's auto-generated names (`@Node2D@9`, `@Node2D@11`, …).
- In a later run, nodes created by code take names from a fresh counter, and a holder plus its sprite moves that counter on by two (`@Node2D@3`, `@5`, `@7`, `@9`, `@11`, `@13`).
- Godot doesn't make names beginning with `@` unique when they're added, so the new nodes became **siblings with the same names** as `@Node2D@9`, `@11` and `@13`. Those were exactly the three banners that stopped drawing.
- `environment/name_clash_repro.gd` lists the duplicates. With `add_child(node, true)` there are none.

**Ruled out along the way:** mirroring, materials, textures, the TileMapLayer, the decals and the number of nodes. My earlier "first frame" reading was a coincidence of the counter.

**Fix, applied and verified:**
- The native builder and the LDtk post-import now give every node an explicit name. The saved scene contains no `@` names.
- The capture script adds its units during `_initialize` again, the case that failed. All five banners draw, native and LDtk still match pixel for pixel, and the result is identical to the earlier frame-2 workaround capture.
- The camera probe never loaded a saved scene, so it was never affected.

**For the game:** the repository has no saved `.tscn` or `.scn` files and no view code yet, so nothing is affected today. Two rules for the view code to come:
1. Any scene saved by a tool gets explicit node names.
2. Units spawned at runtime use explicit names or `add_child(node, true)`.

Gate 6 should add these to the Bible's Godot section (18.4).

## 3a. Verification (Gate 4 follow-up, 2026-11-05)

| Item | Run | Result |
|---|---|---|
| Data and core tests | `tools/validate_data.py`, `tests/run_tests.gd` | 0 errors; **52 passed, 0 failed** |
| Full `run_all_tests.sh` | Not run | About 3.5 hours of balance simulations, none of which touch `tools/art`; the quick steps above are the ones that do |
| Art lab in Godot | `tests/art_lab/art_lab.gd` (and `--screen`), then `tools/art/verify_art_lab.py` | All 4 checks OK: imported and raw captures pixel-identical to the composite, all colours in the palette, the team code survives import, the 1920×1080 screen is the 960×540 frame at exactly ×2. The first run failed because Godot's import cache dated from 31 October, older than the fixtures; one `--import` fixed it |
| New tests for the tooling changes | `tests/art_tools/test_art_tools.py` (unittest, synthetic sprites; now a step in `tools/run_all_tests.sh`) | **18 passed.** Five deliberate breaks (master height back to a note, leak threshold off, floor row off, island removal off, sizes back to even) were each caught by their test |
| The asset folders | `check_sprites.py` on every manifest folder; `build_register.py` | Exit 0; the 16 px masters are skipped as "regenerate". The Register was rewritten with only line-ending changes and restored |
| The vanishing sprites | Section 3 | Cause found and fixed; no saved scenes in the game repository |
| LDtk file validity | `environment/ldtk_validate.py` against LDtk's `docs/JSON_SCHEMA.json` (1.5.3, pinned clone; jsonschema 4.23.0 in the evaluation venv) | `arena.ldtk` **0 errors**; LDtk's own sample 0 errors; two broken copies 1 error each, so the check works (`environment/ldtk_schema_validation.txt`) |
| Opening `arena.ldtk` in the LDtk editor | Not run | The editor isn't installed: it's a download of the LDtk 1.5.3 app from the official releases and needs the owner's go-ahead. The schema check covers the file's format |

## 4. PixelLab spend

| | Generations |
|---|---:|
| Environment props: 3 `create_image_pro` calls (164 candidates) | 30 |
| Camera test | 0 (authored by script) |
| **Gate 4 total** | **30** |
| Balance | 1,667 of 2,000 (333 used this cycle; resets 2026-12-05) |

## 5. Decisions for the owner (Gate 4)

1. Camera: **approved, hybrid45** (owner, 2026-11-05). The Bible changes only at Gate 6.
2. LDtk: confirm "optional, not adopted"; the native TileMapLayer plus a JSON or scene layout is the route.
3. Move on to Gate 5: the written production recommendation, gathering Gates 1-4 into one plan with costs.

## 6. Files

| Path | What |
|---|---|
| `camera/author_variants.py` | Authors the four variants (ground, grid overlay, buildings, fences, shadows, rings, layout) |
| `camera/cam_probe.gd` | Renders a variant's layout in Godot |
| `camera/out/<variant>/` | The authored sprites and `layout.json` per variant |
| `camera/captures/scene_<variant>.png`, `_grid.png` | 960×540 Godot captures, without and with the tile-corner grid |
| `camera/captures/crowd_<variant>_x2.png`, `base_<variant>_x2.png` | Crops at 2× for the crowd and the base |
| `camera/captures/overlap.json` | The overlap measurement |
| `environment/arena_def.py`, `arena.json` | The shared arena definition and the tileset, decals and prop picks |
| `environment/src/` | PixelLab candidate sheets as delivered, `picks.json`, README with job IDs |
| `environment/art/` | Tileset, decals, props and structures used by both routes |
| `environment/build_native.gd`, `captures/native_arena.tscn` | Route 1 and its saved scene |
| `environment/make_ldtk.py`, `arena.ldtk`, `ldtk_entity_post.gd`, `ldtk_level_post.gd` | Route 2 |
| `environment/env_capture.gd` | Renders either route with the same units |
| `environment/name_clash_repro.gd` | The node-name clash repro (section 3) |
| `environment/ldtk_validate.py`, `ldtk_schema_validation.txt` | The LDtk schema check and its output |
| `environment/captures/arena_native.png`, `arena_ldtk.png`, `arena_ldtk_x2.png`, `occlusion_gate_x3.png` | The captures |
