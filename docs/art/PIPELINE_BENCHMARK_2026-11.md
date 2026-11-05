# Bannerhold character pipeline benchmark, November 2026 (Gate 3)

**Date:** 2026-11-05. **Status:** for the owner's Gate 3 review. Nothing here is approved art: the output lives in [`proposals/pipeline-eval-2026-11/benchmark/`](proposals/pipeline-eval-2026-11/benchmark/), not in `assets/`, and the Asset Register, the Art Bible and `art_specs.json` are unchanged.

**What was tested:** six units at their exact `art_specs.json` specs, through PixelLab from master still to animation strip to Godot 4.7.2. The units are squire, sellsword, ironjaw, ash_shaman, the builder and the Marrowkin boneling. Every result below was inspected by eye on contact sheets and in a Godot capture, not only measured.

## 1. Scope and what could not run

| Brief item | Done? | Why or why not |
|---|---|---|
| Masters, idle, walk, attack, death (builder: build; boneling: rise) on each unit's real spec | Yes | 6 masters, 27 clips |
| One master as the common input to Agent Sprite Forge and sprite-gen | **No** | Both need an OpenAI, xAI or similar API key, or the Codex or Grok CLI (Gate 1). None exists here, and paying for one is the owner's decision |
| A second generator for comparison | Yes, inside PixelLab | Route A (`animate_image` on the loose master) against Route B (a saved character with `animate_character` v3 and the master as start frame), on the same master |
| Pixel Snapper | **No** | No Rust toolchain. It was also not needed: every PixelLab frame was already on the 1 px grid and on the palette (section 4) |
| Hit | By the rule | A shader (2-frame white flash and 1 px recoil, GDD v2.9), so no frames |
| Godot import | Yes | 4.7.2, Compatibility renderer, the project's display settings and `team_slot.gdshader` |

## 2. Pixel density and canvas

- **24 px per tile, H = 30 px, unchanged.** Every master was generated at the spec's visible height (body + outline, ÷ 0.96) and padded to the 48×48 spec canvas with the anchor at (24, 45).
- **48×48 was enough for every clip.** The widest frames are the deaths (x 3-43) and Route B's attack, which left 0 pixels outside the 48×48 window. Nothing clipped, so no unit needed a larger canvas. Per the owner's note (48 px is a minimum), a larger canvas stays available for any later clip that needs the room, such as a long cleave or a pike. It would not change the density.
- **Where more detail would have to come from:** at H = 30 px, a figure's detail is set by the density, not the canvas. The ironjaw at 39 px already shows the risk of more detail: busier, not clearer (section 5). If the owner wants more pixels per figure, the lever is pixels per tile; 32 px per tile, for example, gives H = 40 and a 1280×720 logical view. That is a camera and scale decision for Gate 4, not a benchmark setting.

## 3. Cost

| | Generations |
|---|---:|
| 10 masters (6 first round, 4 re-rolls), Pro Flash 5 each | 50 |
| 24 Route A clips, `animate_image` 1 each | 24 |
| 2 Route B characters (rotations only) and 2 Route B clips | 4 |
| **Gate 3 total** | **78** |
| Balance after | 1,697 of 2,000 (resets 2026-12-05) |

**Per troop at this rate:** a master at 5, plus about one re-roll in two (2.5 on average), plus four clips at 1 each, plus about one re-roll per clip (4). That is about **15 generations per troop**, below the plan's 25 (×2.5). The plan's ceiling holds, and Route A is the cheaper route.

Tier 1 runs **8 jobs at a time**. Jobs over that are refused and nothing is charged.

## 4. What the tooling did (observed)

| Check | Result |
|---|---|
| Palette | Every generated frame snapped to the unit's own master colours (Bible 21.1). 0 colours off the master palette in the Godot capture |
| Pixel grid | PixelLab's output is native 1 px; there was nothing for Pixel Snapper to recover |
| Alpha | 1-bit after import; team codes 252-254 survive Godot's Lossless import (`compress/mode=0`, mipmaps off) |
| Outline | #101E39 on every edge pixel, set by the import |
| Anchor and floor | Route A keeps PixelLab's 48×48 canvas and position, so feet stay on the floor row in every grounded frame. 0 floor-row errors in `check_sprites.py` |
| Godot | All 24 strips imported. The 1,732 pixels compared between capture and source match exactly. Team A on the left, team B mirrored by `scale.x = -1` on the right: 0 team-A pixels remain on the enemy side |
| `check_sprites.py` | **Every troop frame fails on orphans** (lone pixels): 9-89 per frame against a maximum of 6. `--fix-orphans` gets masters to 5-8. Loops also fail bounds drift (debris, walk sway). No palette, alpha, budget or floor errors. The builder passes everything: its category has no orphan cap |

## 5. Unit by unit (inspected visually)

Each clip is marked **good** (usable after the hand pass), **fix** (usable after a specific repair) or **redo** (re-roll it).

| Unit | Master | Idle | Walk | Attack | Death | Extra |
|---|---|---|---|---|---|---|
| Squire | Good (34 px). A re-roll; see note 1 | Fix: a 19 px blob floats over the head in 2 frames | Redo: a shuffle, the legs barely move | Good: raise, swing, thrust | Good: falls back and lies flat | |
| Sellsword | Good (33 px): hat, sword, buckler, blue sash | Redo: the hat plume flies off as debris | Fix: weak steps | Fix: turns to face the camera in frames 4-5 | Good | |
| Ironjaw | Fix (39 px): readable shape, but noisy brown on brown; weak against the path (Bible 16.3) | Good | Redo: lurches, the legs hardly change | Redo: turns frontal, the cleaver vanishes mid-swing | Good | |
| Ash Shaman | Fix (42 px): the skull headdress reads as an animal head | Fix: the blue sash flaps out like a flag | Redo: nearly static | Good: gathers fire, thrusts, a fireball | Good | |
| Builder | Good (32 px): cap, apron, mallet; clearly a worker | Good | **Good** (the best walk) | | | Build: fix. Good strikes, but motion-smear arcs in frame 3 belong on the effects layer (13.6) |
| Boneling | Good (23 px) on the re-roll: warm bone, big skull, cyan eyes | Good | Fix: the sword trails like a stick | **Redo: the blade turns into a glowing pale-blue weapon, which is team-A blue (note 3)** | Good: collapses into a heap | Rise: fix. Made as a sink played backwards; it reads as lying down then standing, not as clawing out of the ground |

**Tally** (the builder has no attack or death): deaths 5 of 5 good; attacks 2 of 5 good, plus 1 to fix; walks 1 of 6 good; idles 3 of 6 good. Gates 1-2 predicted that walks would be the weak point, and they are. **Route B on the squire** improved the attack, which keeps facing right with the shield forward, and gave the walk more leg motion. But it added a large white swoosh on two walk frames, and its frames come back on a 48×64 canvas that has to be re-aligned to the anchor.

## 6. Findings that change the pipeline

1. **The plan's sizes can't be used as written.** `build_pixellab_plan.py` writes heights of 34 and 42; Pro Flash accepts only multiples of 4. Every size was rounded up to the next multiple of 4.
2. **A small style reference shrinks the figure.** With the 16 px squire master as its style reference, Pro Flash drew a 24 px squire where the spec asks for 34. The same reference turned the boneling into a white-blue blob. Without references both came out on spec. The plan's rule "style reference = the asset's earlier still" should not apply to the 16 px stills.
3. **Team-slot leak (critical).** Any team-A ramp colour a generator draws is coded as team colour, including a glowing pale-blue blade (boneling attack), cold steel highlights and ice effects, so the enemy's version turns red. `check_sprites.py` can't see this. A new check is needed: compare each frame's team-pixel count and position with the master, and flag big changes.
4. **#70001E is both a body colour and team B's dark.** Goldbanner and Marrowkin use oxblood #70001E (Bible 5.1), which is also the darkest step of team B's ramp. In the Godot crowd, the ally side shows about 39 pixels of team-B red, all from that body colour. It's small, but it works against the "team read in under a second" test (2.7). This is a palette decision for the owner, not a pipeline fix.
5. **Validation gaps:**
   - Masters aren't height-checked. Visible height is checked only on idle, and only as a note, so the 24 px squire passed silently.
   - `import_pixellab.py` and `check_sprites.py` count orphans differently: the import reports 6 left, the check finds 7-8.
   - The orphan rule fails every generated frame, so it's in effect a manual-pass rule.
6. **PixelLab's character route assumes the first frame faces south.** Our masters face east, so the saved character's own "east" view is a redrawn profile with the shield on its back, which is a different identity. Route B therefore always needs the master as `custom_start_frame` for the east direction.

## 7. Recommendation for production (input to Gate 5)

| Step | Recommendation |
|---|---|
| Master | Pro Flash, palette-locked to the faction subset, `max_colors` = the tier budget, the size rounded up to a multiple of 4. No style reference smaller than the target. Re-roll until the height is within ±2 px of spec |
| Animation, default | Route A, `animate_image` on the imported 48×48 master: fixed canvas, fixed anchor, 1 generation a clip |
| Animation, attacks that drift | Route B, the character with the master as the east start frame, re-aligned to the anchor. Use it when Route A turns the figure towards the camera |
| Walks | Budget a re-roll for every walk. If two re-rolls fail, try PixelLab's template walk (`walking-6-frames`) on Route B, or a hand-keyed walk |
| Frame cleanup | Promote what `bench_strip.py` does into `import_pixellab.py` (a strip mode, Part 9): snap to the master's colours, remove islands of 24 px or less, outline, team codes, floor row, no re-centring. Then the hand pass for orphans |
| New checks | Master height (an error, not a note); team-pixel change per frame against the master (the leak in finding 3); the size rounding in `build_pixellab_plan.py` |
| Not adopted | Agent Sprite Forge and sprite-gen (no route without a paid key), Pixel Snapper (nothing to fix on PixelLab output). Gate 1's verdicts stand |

## 8. Decisions for the owner (Gate 3)

1. Accept Route A as the default animation route, with Route B for attacks.
2. Allow the tooling changes in section 7 (strip mode, the two new checks, the size rounding). They touch `tools/art/` only, no game code.
3. Decide whether to pay for an API key to run Agent Sprite Forge or sprite-gen on the same six masters. My recommendation is no: PixelLab already covers the route, and the gap that's left is walk quality, which a video model may not fix at 30 px.
4. Decide on #70001E (finding 4): keep it as a faction body colour, or move Goldbanner and Marrowkin body shadows one step off the team ramp.
5. Move on to Gate 4: the camera comparison (35° against 45°) and the environment test, using these six units.

## 9. Files

| File | What |
|---|---|
| `benchmark/<unit>/master.png` | The imported master on its 48×48 canvas (team codes in alpha) |
| `benchmark/<unit>/<anim>.png` | Route A strips, frames left to right, east-facing |
| `benchmark/squire/walk_b.png`, `attack_b.png` | Route B strips |
| `benchmark/<unit>/contact_sheet.png` (squire also `contact_sheet_b.png`) | Every strip at 1× and 4×, team A and team B |
| `benchmark/<unit>/master_orphanfix.png` | The master through `import_pixellab.py --fix-orphans` |
| `benchmark/<unit>/source/` | Raw PixelLab output: the masters (r1 and r2), every clip's frames, raw strips and 4× previews |
| `benchmark/godot/capture_960x540.png` (plus `_x2` and `crowd_crop_x3.png`) | The Godot 4.7.2 capture: every frame, a lane crowd, a squire-ironjaw clash |
| `benchmark/godot/bench_probe.gd` | The probe that made it (run in a scratch project with the repo's shader and LUT) |
| `benchmark/bench_strip.py`, `contact_sheet.py` | The evaluation scripts |
| `benchmark/provenance.json` | Every job ID, character ID, seed, size and the cost |
