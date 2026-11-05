# Bannerhold art production recommendation, November 2026 (Gate 5)

**Date:** 2026-11-05. **Status:** for the owner's Gate 5 approval. It gathers Gates 1-4 into one production pipeline. **Nothing in the Art Bible, `art_specs.json` or the Asset Register changes until Gate 6.**

Sources:

| Gate | Report |
|---|---|
| 1 | [ART_PIPELINE_TOOL_EVALUATION.md](ART_PIPELINE_TOOL_EVALUATION.md), [ART_TOOL_LICENSE_AND_PROVENANCE.md](ART_TOOL_LICENSE_AND_PROVENANCE.md) |
| 2 | [CONCEPT_DIRECTION_2026-11.md](CONCEPT_DIRECTION_2026-11.md) |
| 3 | [PIPELINE_BENCHMARK_2026-11.md](PIPELINE_BENCHMARK_2026-11.md) |
| 4 | [ENGINE_CAMERA_ENVIRONMENT_2026-11.md](ENGINE_CAMERA_ENVIRONMENT_2026-11.md) |

## 1. The recommendation in one paragraph

Keep the pipeline Bannerhold already has, and fix the gaps the benchmark found. Nothing new is added to the build.
- **Generation:** PixelLab is the only generator. Masters come from palette-locked Pro Flash at the spec size; animations come from `animate_image` on the imported master.
- **Import:** `import_pixellab.py`, with its new strip mode, puts every frame on the spec canvas and the faction palette.
- **Checking:** `check_sprites.py`, now with the master-height and team-leak checks, is the gate no other tool can bypass. The hand pass in Aseprite finishes what generation leaves.
- **Godot:** native scenes and TileMapLayers, the team shader, and the **hybrid45** camera: square ground and layout, with 45° shadows, rings and building tops.

Every other tool evaluated is either occasional or rejected (section 2).

## 2. Tools: retain, occasional, reject

### Retain (the production pipeline)

| Tool | Role | Evidence |
|---|---|---|
| **PixelLab** (subscription, MCP) | Every sprite, building, prop, tile and icon. Pro Flash masters; `animate_image` clips; `animate_character` v3 (master as the east start frame) for attacks that drift; `create_image_pro` candidate sheets for props and concepts; `edit_image_pro_flash` for building states | Gate 3: six units on spec at about 15 generations a troop; every frame on the grid and the palette. Gate 4: 10 generations gives 36-64 prop variants. Gate 2: nine concepts in one palette and style |
| `tools/art/import_pixellab.py` | Master import, and `--strip` for animations (snap to the master's colours, islands, outline, team codes, floor row) | Gate 4: rebuilt 12 benchmark strips byte for byte; 7 unit tests |
| `tools/art/check_sprites.py` | The final automated gate: palette, budget, 1-bit alpha, team codes, outline, orphans, floor row, drift, **master height (error)**, **team leak (error)** | Gate 4: caught the 24 px squire and the boneling's blade; 5 unit tests; every deliberate break caught |
| `tools/art/build_pixellab_plan.py`, `estimate_pixellab.py`, `build_register.py` | Prompts, sizes (now multiples of 4) and costs from the specs; the Register from the manifests | Gate 4: 0 bad sizes, 4,298 total unchanged |
| Art lab (`tests/art_lab/art_lab.gd`, `verify_art_lab.py`) | Proves anchors, mirroring, the team shader, Y-sort and integer scaling against an independent composite | Gate 4: all 4 checks OK, including the 1920×1080 screen at exactly ×2 |
| Godot native scenes and TileMapLayer | Arena, bases, props, structures | Gate 4: pixel-identical to the LDtk route, with none of its dependencies |
| pixelfx (already approved, Bible 21.1) and PixelLab `vfx_workbench` | Effect families on the effects layer | Bible 13; not re-tested here |
| Aseprite hand pass (Bible 21.2) | Orphans, faces, weapon tips, walk fixes | Gate 3: every generated troop frame has 9-89 lone pixels; that's the manual step's job |

### Occasional

| Tool | When | Never |
|---|---|---|
| PixelLab `animate_character` v3 (Route B) | Attacks or turns where `animate_image` swings the figure towards the camera | As the default: its frames come back on a larger canvas that has to be re-aligned |
| PixelLab `create_image_pro` scenes | Mood and direction concepts (Gate 2) | As game art |
| Sprite Fusion Pixel Snapper | Before `import_pixellab.py`, only for an **outside** image drawn as "fake" pixel art | On PixelLab output (already on the grid), or instead of `check_sprites.py` |
| LPC Generator | Pose and layer-order reference, CC0 or OGA-BY files only, credits saved (provenance doc, section 3) | Pixels in the build; image-to-image input |
| Agent Sprite Forge's Godot SpriteFrames export | As a model for an AnimatedSprite2D export from the strips (Gate 1 verified it in Godot) | Its generators |
| The creative-media connector (general image model) | Painted marketing or store art, if ever wanted, priced first | Game art |

### Reject

| Tool | Why |
|---|---|
| Agent Sprite Forge (as a generator) | Needs a paid OpenAI or xAI key (none here). Its pixel-reduce step works only on whole-number grids (Gate 1). PixelLab already covers the route |
| sprite-gen | Needs Codex or Grok, or a paid key. In Gate 1 it found the exact pixel grid unaided in one of three tests; told the true pixel size, it fixed one more, and the third still came out 49×49 for 48×48 |
| LDtk and its importer | Pixel-identical output, but it adds an editor, a 1,715-line plugin and post-import code, with no advantage for a fixed lane (Gate 4) |
| Upscaling, runtime skew, rotation or scaling of art | Bible 2.1; the camera test proved none is needed |
| The 16 px golden masters as size references | They shrink the regenerated figure (Gate 3); keep them for identity only, described in words |

## 3. The production pipeline, step by step

### 3.1 A unit (troop, Elite, hero, Legend, the builder)

1. **Brief:** the unit's entry in `PIXELLAB_PLAN.md`, at its spec size rounded up to a multiple of 4, with the faction palette and `max_colors` set to the tier budget.
2. **Master:** Pro Flash. No style reference smaller than the target; after the golden sample, use the faction's approved master. Re-roll until `check_sprites.py` passes the height (±2 px).
3. **Import:** `import_pixellab.py` gives the 48×48 (or larger spec) canvas, the anchor, the outline and the team codes.
4. **Animations:** `animate_image` on the master, 1 generation a clip, with the frame counts from `art_specs.json`. Death is reliable. Re-roll walks as needed. For attacks that turn, use Route B.
5. **Strips:** `import_pixellab.py --strip --master master.png --skip 1` for each clip.
6. **Check:** `check_sprites.py` on the folder. A team-leak error means a blue glow or blue steel was drawn: re-roll the clip or recolour that part off the team ramp.
7. **Hand pass:** orphans, faces, weapon tips, walk contacts.
8. **Review:** the contact sheet (team A and B, 1× and 4×), then the art lab or a lane scene in Godot at 1080p (Bible 21.6).

**Canvas:** 48 px is the minimum, not a cap. If a clip needs more room (a long cleave, a pike, a fall), use a larger spec canvas at the same 24 px per tile. Every Gate 3 clip fitted in 48.

### 3.2 A building

Master with Pro Flash, with its roof and **front wall square to the camera** (Gate 2: corner-on views read as isometric). The states (construct, 50 %, 25 %, destroyed) are `edit_image_pro_flash` edits of the master; Gate 2's image 4b is the reference for faction damage. Under hybrid45, building tops are drawn at the 45° depth.

### 3.3 Environment

- **Ground:** 24×24 tiles in a TileSet atlas on a native TileMapLayer.
- **Props:** picked from `create_image_pro` candidate sheets.
- **Decals and structures:** placed in Godot scenes, or from a JSON layout like Gate 4's `arena.json`.
- **Depth and names:** Y-sort for depth. **Every saved node gets an explicit name**, because of Gate 4's name-clash finding.

### 3.4 Effects and UI

Effects follow Bible 13 (pixelfx or `vfx_workbench`, on the effects layer). UI follows Bible 17, with Gate 2's HUD and guild screens as layout references (fix the timer, keep the panel kit).

## 4. Changes to make at Gate 6 (approved or found)

| # | Change | Where | Status |
|---|---|---|---|
| 1 | **hybrid45** camera: square ground and layout kept; shadows, rings and area ellipses at about 1.41:1 (hero ring 21×15); building tops at the 45° depth | Bible 3, 7.4, 10.3, 14.4, 16.6; `art_specs.json` footprints | Approved 2026-11-05 |
| 2 | Prompt standard: "a clear bright blue team patch"; "no blue glows or blue steel except the team patch"; Brimhorn "a human face under the helm"; buildings "front wall square to the camera" | Bible 21.7; `build_pixellab_plan.py` | Found in Gates 2-3 |
| 3 | The default animation route is `animate_image` on the master, with Route B for drifting attacks and the strip-mode import | Bible 21.1, 21.2; `PIXELLAB_PLAN.md` | Gate 3, approved |
| 4 | No style reference smaller than the target size | Bible 21.7 | Gate 3 |
| 5 | The new `check_sprites.py` checks | Bible 22.1 | Done in tools; Bible text at Gate 6 |
| 6 | Explicit node names in saved scenes; `add_child(node, true)` for runtime spawns | Bible 18.4 | Gate 4 |
| 7 | 48 px is the minimum canvas; a larger one is allowed when a clip needs room, at the same density | Bible 2.1, 9 | Owner, 2026-11-05 |
| 8 | Oxblood #70001E is both a Goldbanner and Marrowkin body colour and team B's dark; keep it, or move those body shadows one step off the team ramp | Bible 5.1; `palette_factions.json` | **Owner decision** |

## 5. Quality gates (every batch)

**Automated** (must pass):
- `check_sprites.py`: palette, budget, alpha, team codes, outline, floor row, drift, master height, team leak.
- `build_register.py`: specs and coverage.
- `tests/art_tools/test_art_tools.py`.
- The art lab, whenever the scene or shader changes.

**Manual:**
- The contact sheet at 1× and 4× in both teams.
- The readability tests in Bible 2.7: silhouette, squint, team, crowd, ground.
- A Godot lane check at 1080p.
- The owner's review.

A batch with one failed rule goes back as a batch (Bible 21.6).

## 6. Cost and schedule

| | Generations |
|---|---:|
| Launch set before retries (`docs/BUDGET.md`, `estimate_pixellab.py`) | about 4,300 |
| With the GDD's ×2.5 retries (the budget's ceiling) | about 10,750 |
| Characters at the Gate 3 rate (about ×1.5 retries, measured on 6 units: 15 a troop against the plan's 25) | about 975 instead of 1,625 |
| Props at the Gate 4 rate (one 10-generation candidate sheet per prop family) | well under the budget's per-prop estimate |
| Buildings and states (the budget's largest group: 4,138 with retries) | Not yet measured; the golden sample's Squire Hall measures it first |
| Spent in this evaluation (Gates 2-4) | 333 of this cycle's 2,000 |

**Plan:** stay on Apprentice ($12 a month) while the golden sample and the first faction show where the hand pass sets the pace (BUDGET.md section 1). Move to Artisan ($24) only if generation, not cleanup, becomes the bottleneck. The yearly Apprentice ($99, 24,000 generations) still covers the full ceiling 2.2 times.

## 7. Risks still open

| Risk | Mitigation |
|---|---|
| Walk cycles are the weak animation (1 good of 6 in Gate 3) | Budget re-rolls; Route B or a PixelLab template walk; hand-key the worst |
| The hand pass is the real cost (9-89 orphans a frame) | `--fix-orphans` as a first pass, then the hand pass; estimate its time on the golden sample before booking the schedule |
| Team-colour leaks from generated blue | The prompt rule (section 4 #2) plus the team-leak check |
| Building states untested at 24 px per tile | The golden sample's Squire Hall first |
| PixelLab terms for a commercial game | The owner reads the current Terms of Service before release; Steam AI-content disclosure (Bible Appendix B #24) |
| `arena.ldtk` was not opened in the LDtk editor | Moot now that LDtk is rejected; its format passed LDtk's schema |

## 8. Gate 6: what happens after approval

1. Edit the Art Bible (section 4, #1-#7, plus #8 once decided) and `art_specs.json`. Regenerate `PIXELLAB_PLAN.md` and the Register from the specs.
2. **The golden sample first**, regenerated at 24 px per tile under hybrid45: the Squire, Boneling, Skullsplitter, Bone Colossus, War Mammoth, Captain Rook and Squire Hall, with their animations and the Squire Hall's states. Then the owner reviews it at 1080p (Bible 8.8, 21.6).
3. Then one faction at a time: its troops, its buildings, then shared assets, each batch through section 5. Only reviewed assets enter `assets/` and the Register.
