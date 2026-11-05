# Bannerhold art pipeline: tool evaluation (Gate 1)

**Date:** 2026-11-04. **Status:** Gate 1 (audit) for the owner's review. Nothing here changes the Art Bible, `art_specs.json`, the GDD, `data/` or any asset. **Covers:** Art Bible v1.4, `art_specs.json` 1.2.0, the tools in `tools/art/`, and five outside tools at the upstream commits in section 2.

Every finding is marked by where it comes from:

| Mark | Meaning |
|---|---|
| **Observed** | Run on this machine (Windows 11, Python 3.13.2, Godot 4.7.2 Compatibility renderer, ffmpeg 8.1.1) and checked by eye or by pixel count |
| **Code** | Read in the tool's source at the pinned commit, not run |
| **Claimed** | The tool's own README or documentation says so; not checked here |
| **Not tested** | Waits for a later gate, with the reason |

Evidence files are in `docs/art/proposals/pipeline-eval-2026-11/`. Licences and provenance are in [ART_TOOL_LICENSE_AND_PROVENANCE.md](ART_TOOL_LICENSE_AND_PROVENANCE.md).

---

## 1. What Bannerhold already has

The project already has a working pipeline, and any new tool has to beat it on a measured point, not add to it.

| Step | Existing tool | State |
|---|---|---|
| Spec for every entity (canvas, body, anchor, frames, fps) | `assets/manifests/art_specs.json` 1.2.0 | At 24 px per tile, H 30 px, view 960×540 |
| Brief and prompt per asset | `build_pixellab_plan.py` → `PIXELLAB_PLAN.md` | Done for every asset |
| Generation | PixelLab (MCP connected) | Trial: 0 plan generations left; **20 daily bonus generations available today** (checked 2026-11-04 with `get_balance`, refills +5 a night up to 20) |
| Raw → spec canvas | `import_pixellab.py`: 1-bit alpha, OKLab snap to the faction subset, colour budget, outline #101E39, team codes 252-254, feet on the anchor | Works on the seven masters |
| Checks | `check_sprites.py`: canvas, master palette, alpha values, budget, orphans, floor row, drift, bounds; refuses art at another pixel density | Works |
| Register and status | `build_register.py` from per-asset manifests | Works |
| Engine proof | `tests/art_lab/art_lab.gd` + `verify_art_lab.py`: pixel-exact frame, team shader, mirroring, ×2 screen capture | Proven (Bible C.3) |
| Effects | pixelfx (approved, Appendix B #18) | Pinned at `a841596` |

What is missing is not a tool: it is **animations** (they wait on a paid PixelLab plan, Bible Appendix B #13), the seven masters **at 24 px per tile**, and an **owner-approved visual direction**. That decides the evaluation: a new tool earns a place only if it makes animations or masters better or cheaper than PixelLab plus the existing import and checks.

### 1.1 Constraints every tool is held to

From the Bible and `art_specs.json`, the ones that most tools break:

1. **Native resolution.** Art is drawn at 1× on the integer grid. No upscaling, and no art made at another density and scaled (Bible 2.1). A fractional downscale of a large image (LANCZOS, area, premultiplied) is the same failure in the other direction: it gives soft edges and new colours that are then quantized. A troop is 30 px tall on a 48×48 canvas.
2. **Palette and budget.** guildhall-256, then the faction subset (27-29 colours), then the sprite budget: **troop 14**, Tier 2 16, Elite 18, siege 16, hero 20, Legend 22, structure 20, Keep 24 colours, outline and team slot included (Bible 2.6). A 32-colour "pixel finish" is more than twice a troop's budget.
3. **Alpha.** 0 or 255, plus the team codes 252-254 (Bible 2.1, 4.4). Any tool that rewrites alpha after the team pass destroys the team colour.
4. **Outline.** 1 px #101E39 outside; inner lines from the local ramp (2.2).
5. **Frames.** Troops: idle 4, walk 6, attack 6, death 6; hit is a shader (11.1, 11.7 A). Feet on the floor row; at most 1 px drift between loop frames (11.5).
6. **Camera.** Flat low top-down three-quarter view, horizontal lane, units face east, the enemy side mirrored by a parent node (3, 11.6).

---

## 2. The tools at their current upstream versions

Cloned with `git clone --filter=blob:none` into the session scratchpad on 2026-11-04, never into the Bannerhold tree. Python tools ran in their own virtual environments (`venv` per tool, run with `python -I`).

| Tool | Upstream commit (HEAD, 2026-11-04) | Release | Code licence | Runtime |
|---|---|---|---|---|
| Universal LPC Spritesheet Character Generator | `86160e7507d6841259cff624a51a63c1d4847ee3` (2026-10-28) | none (`0.0.0`, web app) | GPL-3.0 (code); art per file, see 3.1 | Node 22+, Vite, browser |
| Agent Sprite Forge | `5324342fdfab72430f4e9604f3fe427009f8596d` (2026-10-06) | v0.4.0 | MIT | Python 3.10+, numpy, Pillow, scipy (resvg-py for SVG code art); ffmpeg 5.1+ for video |
| sprite-gen | `4f5ccd55c7cf06685a41f954acc1e476b7772ece` (2026-11-02) | v3.15.0 | Apache-2.0 (+ MIT ports, see NOTICE) | Python 3.11+, Pillow 12.3, numpy 2.2+; ffmpeg, img2webp, node, rife-ncnn-vulkan (830 MB download) for video loops |
| LDtk | `2b7b5512f2f88fa281cb6492debbb26ead7838d4` (2026-10-06) | v1.5.3 (2024-01-15) | MIT | Electron desktop app (167 MB installer) |
| LDtk importer for Godot 4 (heygleeson) | `0ecab8d1cc6531801b487157848059c3b8971aa0` | 2.0.1 (2024-09-19) | MIT | Godot 4.1+ editor plugin; tested by its author against LDtk 1.4.1 |
| Sprite Fusion Pixel Snapper | `02f9315d73d3219274d17767b36d9a231a6b1f4b` (2026-10-20) | v1.0.0 (crates.io, 2026-07-16; no GitHub binary) | MIT | Rust CLI (`cargo install`), or WASM; no Rust toolchain on this machine |

---

## 3. Tool by tool

### 3.1 Universal LPC Spritesheet Character Generator

**What it is.** A web app that stacks layered PNG sheets (body, head, hair, torso, legs, feet, headwear, weapons, shields, tools; 768 sheet definitions) into one character sheet, and exports PNGs, split animations, individual frames, a `character.json` and a credits file (CSV or text). (Code: `sources/state/zip.ts`, `credits.ts`.)

**Construction (Code, `sheet_definitions/`, `sources/state/constants.ts`):**

- Body bases: male, muscular, female, pregnant, teen, child, plus non-human metas (lizard and others). Skin colours by palette recolour (`palette_definitions`, `PALETTE_RECOLOR_GUIDE.md`), so one base serves every tone.
- Layers: 14 arms, 41 body, 22 feet, 137 hair, 109 head (faces, ears, facial hair under `facial`, `beards`), 179 headwear, 27 legs, 120 torso, 110 weapons, 9 tools definitions. Each has a z-position per animation.
- Frames: **64×64 cells**, 4 directions (up, left, down, right). Walk 9 frames, slash 6, thrust 8, shoot 13, spellcast 7, idle 2-3, hurt 6 (one direction), run 8, combat idle, 1-hand slash variants.
- A licence filter in the UI (CC0, CC-BY, CC-BY-SA, OGA-BY, GPL) hides assets you cannot use.

**Fit with Bannerhold:**

| Point | Finding |
|---|---|
| Scale | **Incompatible as pixels.** An LPC adult stands about 46-48 px in its 64 px cell; Bannerhold's H is 30 px on a 48 px canvas. Using LPC frames means scaling by about 0.64, which 2.1 forbids, and which breaks LPC's own pixel clusters. (Code: frame size; LPC height from the bases. Not measured on a rendered sheet yet: Gate 3) |
| Proportions | Bannerhold is chunky (head 7-8 px of 30, a quarter, 7.1) with weapons drawn 1.2-1.5× real size (7.2). LPC's head-to-body ratio and weapon size are to be measured on an exported sheet at Gate 3; whatever they are, they come at the wrong pixel size. |
| Camera | LPC's right-facing row is a flat three-quarter side view. It is the closest of the five tools to Bannerhold's camera, but its top-down lean is RPG-standard, not the Bible's angle. Not checked against 35° or 45° yet (Gate 4). |
| Frame counts | LPC walk 9 vs Bannerhold 6, slash 6 = attack 6, hurt 6 ≈ death 6. Would need retiming even if the scale fitted. |
| Palette | LPC art uses its own ramps; snapping to a faction subset at 14 colours would need a full hand pass. |
| What it is good for here | **The construction system, not the pixels:** the layer list and z-order per animation, the slot names (body → legs → feet → torso → arms → head → hair → headwear → weapon/shield), and the idea that equipment is a layer over a shared skeleton. That maps onto Bannerhold's own rules: Tier 2 = Tier 1 skeleton + overlay (7.3), Veteran Contract = overlay (6.3), heroes sharing walk bases (11.7 C). |

**Licence (Code, `CREDITS.csv`, 13,915 files):** 1,011 files offer CC0; 10,617 offer OGA-BY (most also list CC-BY-SA and GPL); **2,287 offer only CC-BY-SA, CC-BY or GPL**. CC-BY-SA forbids "technological measures" (DRM), and Steam is a DRM platform; the README itself recommends CC0 or OGA-BY only for Steam. GPL-3.0 art in a closed game is a share-alike risk. See the provenance document.

**Verdict:** *Reference only.* Use it to design Bannerhold's own modular human base (section 6), study layer order, and export a credits file if any LPC sheet is ever traced as a pose reference. Do not import LPC pixels into the build.

### 3.2 Agent Sprite Forge (ASF)

**What it is.** A Claude Code plugin (`.claude-plugin/plugin.json`, v0.4.0) with five skills: `generate2dsprite` (masters, sheets, palette tools, engine export), `video2dsprite` (one image-to-video clip per action, matte, registration, loop pick, retime, finish, package), `generate2dmap` (maps, layered scenes, Godot, Tiled and LDtk export), `generate2dmedia` (the provider router and price ledger) and `codeart2d` (code-drawn sprites, last resort). The processors are deterministic Python.

**Provider check (Observed, `forge_doctor.py --host-tools none`, saved as `asf_doctor.json`):** no route. No OpenAI, Gemini, xAI, BytePlus or fal key; no Codex CLI; no Grok CLI. Image, image edit and video are all `none`; only `codeart2d` and supplied clips (ffmpeg) work. Claude Code has no built-in image generator (its own SKILL.md says so). **Nothing was generated and no credit was spent.**

| Capability | Finding |
|---|---|
| Master still | Claimed: one approved still per character, chosen from 3 takes, fixed by edits. **Code:** `master_still.py approve` LANCZOS-scales the still to a 1024×1024 framing (hero 788 px tall). Every later step works from that HD master. |
| Image-to-video animation | Claimed, needs xAI, BytePlus or fal. Gates for area, feet, identity, zoom, turning, extra objects; up to 3 takes. Evidence upstream is one clip (Ryo, magenta key) and one fox (`known-limitations.md`). |
| Soft matte, registration, loop pick, retime | Claimed and unit-tested upstream (3,063 tests, Windows only); "numeric QA is not visual approval" (its own words). |
| Pixel finish | Code: `finish_frames.py pixel`, `palette_tool.py`, `pixel_reduce.py`. The default pixel target height is **80 px** (Bannerhold: 30) and the palette is learned (k-means, 16-32 colours) unless one is given. A fixed palette can be given (`palette_tool apply --palette`), so guildhall subsets are possible. The video route reaches 30 px by downscaling 720p frames, a fractional resample (1.1.1). |
| `pixel_reduce.py` grid recovery | **Observed (section 5.2):** exact on an integer grid; correctly **refuses** fractional fake-pixel images ("no clean grid"). Honest, but it cannot rescue typical image-model "pixel art". |
| Godot SpriteFrames export | **Observed in Godot 4.7.2 (section 5.1): works.** Imported Lossless (`compress/mode=0`, no mipmaps), loads, plays, anchor offset exact, mirroring exact, team alpha codes 252-254 survive and Bannerhold's team shader swaps them. Its own docs say editor import was never verified; it now is, for this case. |
| Aseprite JSON | Code: written and read back at parse level. Not opened in Aseprite (not installed). |
| Map and LDtk export | Code: `export_ldtk.py` writes LDtk JSON from a "hand-transcribed snapshot" of required fields (known-limitations); not opened in LDtk. Not useful for the lane (3.4). |
| Colour lock | Code: frames locked to the master's colours (`colour_lock.py`, `palette_tool lock`). Same idea as Bible Appendix B #14 (b). |
| Quality gates | Code: QA envelopes with `notProven` lists. Good practice; overlaps `check_sprites.py`, which stays the gate. |

**Verdict:** *Do not adopt as the generator. Keep its Godot exporter as a reference.* ASF is built around an HD master and video motion; at Bannerhold's 30 px troop the motion a video gives is reduced to 4-6 frames and a fractional downscale, which is exactly the soft "AI pixel" look the Bible rejects. It needs a paid video provider the owner does not have. Its useful parts (colour lock, OKLab palette tools, SpriteFrames layout) already exist in Bannerhold or take a few dozen lines. A narrow use stays open: **video reference for heroes' signature motions** (12 frames, 96 px canvas) to guide hand or PixelLab keyframes. That needs an xAI or fal key and a cost cap (section 7).

### 3.3 sprite-gen

**What it is.** A Python package and agent skill (v3.15.0, 55 CLI verbs) for a "component-row" pipeline: generate a base, then one image per animation row, extract and register frames, compose an atlas with a manifest, and curate in a local web view (re-order, re-roll, edit pixels, toggle the pixel snap per row). Video verbs make i2v clips and loops (RIFE in-betweens).

**Provider check (Observed, `sprite-gen capabilities` and `workflow --kind sprite`):** codex `login: unavailable` (no CLI), grok `credential missing`. Paid verbs: `gen`, `gen-set`, `logo`, `video*`, `curation` (re-rolls) through OpenAI or xAI, and `pixel-draw` through the **Anthropic API** (separate from Claude Pro: an API key and per-token billing). With codex unavailable the tool stops with exit 75 and asks; it never switches provider by itself (good). **Nothing was generated.**

| Capability | Finding |
|---|---|
| Component-row generation, identity | Claimed. The style source of truth is the attached base image; prompts must not re-describe the body (`docs/pixel-unfake.md`). |
| `pixel_unfake` | **Code and Observed.** Detects a fractional pitch per frame with a row-wide consensus, snaps to an integer grid, keeps the snapped native size, then a run-wide **median-cut** palette (`palette_size`, learned, not fixed) and binary alpha (always 255, so team codes must be added after). `logical_height` must divide the cell height and is a target, not a guarantee: the output size follows the detected grid. |
| Exact grid without fractional resampling | **Observed, mixed (section 5.2).** On a 21.3× soft, noisy upscale it recovered the 48×48 truth exactly (591 of 591 visible pixels after a palette snap). On a 17.24× upscale it locked onto half the pitch (96×96); on a clean 8× integer upscale it came out 49×48. With the true pitch given, the 8× case was exact and the 17.24× case was one cell off (49×49, a phase error). In its real pipeline the row consensus and `pitch_hint` reduce this; the result still has to be checked against the spec, which `check_sprites.py` does. |
| Palette mapping, colourways | Code: `recolor` bakes palette swaps from a palette map; colours are learned from the base. No guildhall subset input in the snap itself; Bannerhold's `import_pixellab.py` would do that step. |
| Curation UI | Claimed; a real strength for choosing frames by eye. Not run (needs a run directory, so a generation). |
| Motion inspection, cyclic QA | Claimed: `inspect-motion`, `video-loop`, `video-cycle-align`, contact and foot checks. A loop that closes is not a good walk: Bible 11.3's walk rule (playback rate = sim speed × 24 / stride) needs a declared stride, which sprite-gen does not know. Not tested. |
| Atlas and manifest | Code: `compose-atlas` writes `sprite-sheet-alpha.png` + `manifest.json` (rows, durations, loop). **No Godot export**: Aseprite JSON only (`docs/engine-export.md`). A Godot importer would be about 60 lines, and the Bible already says SpriteFrames are built by script from manifests (18.4). |
| Scene composition | Claimed (`scene-render`); not relevant: the lane is a Godot scene. |

**Verdict:** *Do not adopt now; retest at Gate 3 only if the owner buys ChatGPT Plus for concepts anyway.* Its row-generation-and-curation loop is the most interesting idea of the five for keeping identity across a sheet, but it depends on Codex (ChatGPT Plus, 999 EGP a month) or Grok, and its pixel snap needs our own palette, budget, alpha and size checks after it. It overlaps PixelLab (generation), ASF (video) and Pixel Snapper (grid snap).

### 3.4 LDtk

**What it is.** A 2D level editor (Haxe, Electron): tile layers, auto-layers by rules, IntGrid layers, entity layers with typed fields, worlds of levels, JSON project files with a published schema.

**For Bannerhold's arena:**

| Need (brief, Part 8) | LDtk | A Godot scene + `tools/art` placement JSON |
|---|---|---|
| Background terrain, path, verge | Auto-layer rules on IntGrid paint terrain transitions well | `TileMapLayer` with Godot's terrain sets, or one baked ground image per arena; the lane is one fixed 66-tile strip (−6 to 60) |
| Decorative layers, banners, rubble, props | Entity layer | `Node2D` children; or a 40-line placement JSON like `make_lane_map.py` already writes |
| Static Keep and base compositions | Entity positions | The socket grid is fixed by Bible 10.2 and will become sim positions (GDD 17 #9); it belongs in data, not an editor |
| Battle variations | Levels in a world | Arena variants are few (one Conclave, faction-dressed ends) |
| Godot import | Needs the heygleeson importer (2.0.1, Godot 4.1+, tested by its author on LDtk 1.4.1; 1.5.3 not stated) | Native |

Rules from the brief: LDtk must never hold combat positions (the sim owns `x`), and the lane is not a navigable level. With those rules, LDtk would author one image-like strip and a few dozen prop positions; the importer and the editor are more machinery than the job. **Not tested in Godot yet** (the 167 MB installer is a GUI; Gate 4 does the side-by-side test the brief asks for).

**Verdict:** *Conditional, expected rejection.* Do the Part 8 benchmark in a plain Godot scene first; install LDtk only if that scene shows a measurable cost (for example, hand-placing more than about 100 decorations per arena variant).

### 3.5 Sprite Fusion Pixel Snapper

**What it is.** A Rust CLI and WASM module (1,460 lines, `src/lib.rs`) that quantizes an image (k-means, default 16 colours, seed 42), finds the grid from colour-edge profiles, walks cut lines, and fills each cell with its most common colour. `--palette` maps to fixed colours; batch mode takes folders.

**From the code (not run; no Rust toolchain here, no GitHub binary):**

| Point | Finding |
|---|---|
| Output size | The number of detected cells. There is no target size: it cannot be told "30 px tall on 48×48". |
| Palette | k-means first, then `--palette` maps each colour to the **RGB-nearest** palette colour. Two quantizations in a row; RGB distance, where `import_pixellab.py` uses OKLab. |
| Alpha | Cells take the most common RGBA value, so soft alpha values pass through; there is no 1-bit step. Transparent pixels are skipped in the quantizer. |
| Small detail | Majority vote per cell drops a minority colour inside a cell: a 1 px eye or the outline pixel can lose to the face or the background. sprite-gen's `detail_bias` exists for exactly this. |
| Outline | Not handled. |
| Batch, CLI, WASM | Yes (claimed and in code). |

**Verdict:** *Optional, occasional.* It is a grid snap only, so it can be tried on a raw image that sprite-gen or `pixel_reduce.py` cannot read, as a step **before** `import_pixellab.py`, never after it and never instead of `check_sprites.py`. Its job overlaps sprite-gen's `pixel_unfake` and ASF's `pixel_reduce`. Test at Gate 3 with an isolated Rust toolchain (rustup into a scratch folder; needs the MSVC linker) or the web version on a copy.

---

## 4. Comparison matrix

Scores: **A** good, **B** usable with Bannerhold's own steps around it, **C** poor, **–** not applicable. Brackets give the evidence: (O) observed, (C) code, (Cl) claimed, (NT) not tested.

| # | Criterion | PixelLab + `tools/art` (today) | LPC | Agent Sprite Forge | sprite-gen | Pixel Snapper | LDtk |
|---|---|---|---|---|---|---|---|
| 1 | Visual fidelity at 30 px | B: native-size output, needs a hand pass (O, Bible C.6) | C: RPG style at another scale (C) | C: HD master downscaled (C) | B: pixel snap of a 1024 px image (O, synthetic) | – (post-process) | – |
| 2 | Bannerhold camera | A: `low top-down` view (O) | B: closest stock pose set (C) | B: prompt-driven (Cl) | B: prompt-driven (Cl) | – | B: any (C) |
| 3 | Exact pixel grid | A: drawn at size (O) | C: needs a fractional scale (C) | B: exact on integer grids, refuses others (O) | B: exact on 1 of 3 synthetic cases unaided (O) | NT (C: no target size) | – |
| 4 | guildhall-256 palette | A: palette-locked Pro Flash, or snap (O) | C (C) | B: fixed palette possible (C) | C: learned palette, our snap after (C) | B: fixed palette, RGB distance (C) | – |
| 5 | Alpha (1-bit + team codes) | A: `import_pixellab.py` (O) | B: hard edges (C) | A: kept 252-254 through export (O) | B: binary 255, codes added after (C) | C: soft alpha passes through (C) | – |
| 6 | Identity across frames | B: animate from saved character (Cl, Bible 21.2) | A: same layers (C) | B: one master, gates (Cl) | B: base as identity source (Cl) | – | – |
| 7 | Animation consistency | NT (needs paid plan) | B: fixed rigs, wrong counts (C) | B: video, numeric gates (Cl) | B: rows + curation (Cl) | – | – |
| 8 | Human modularity | C: none built in | A: its core (C) | C | C | – | – |
| 9 | Godot 4.7.2 | A: art lab proven (O) | B: plugins for 4.2 (Cl) | A: SpriteFrames opened and played (O) | B: needs a small importer (C) | – | B: importer 2.0.1, 4.1+ (Cl) |
| 10 | Repeatability | A: saved character and skeleton IDs | A | B: per-build determinism (Cl) | B: deterministic snap, generative rows (C) | A: seeded (C) | A |
| 11 | Production speed | B: hand pass sets the pace | C: hand redraw | C: video takes + gates | B: row per call + curation | A | B |
| 12 | Generation cost | A: $99 a year covers the game twice (BUDGET.md) | A: free | C: ~$0.84 per 6 s 720p clip (xAI list) + images | B: subscription (ChatGPT Plus) or API | A: free | A: free |
| 13 | Licence, commercial | A: commercial use allowed (Bible 21.1) | C: per-file, 16 % CC-BY-SA/GPL only (C) | A: MIT; output follows provider ToS | A: Apache-2.0; output follows provider ToS | A: MIT | A: MIT |
| 14 | Maintenance burden | A: in-repo, already maintained | B | C: 5 skills, 3,000 tests, one maintainer | C: 55 verbs, fast release cadence (v3.15, 1,238 commits) | A: one file | B: GUI + plugin |

### 4.1 Overlaps

The same operation in several tools, and the one place it should live:

| Operation | Offered by | Keep in |
|---|---|---|
| Generation of a master | PixelLab, ASF, sprite-gen | **PixelLab** (native size) |
| Animation from a master | PixelLab, ASF (video), sprite-gen (rows, video) | **PixelLab**; video only as a reference for heroes, if ever |
| Grid snap of fake pixel art | ASF `pixel_reduce`, sprite-gen `pixel_unfake`, Pixel Snapper | **None by default** (PixelLab output is on the grid). One optional pre-step when a non-PixelLab image is used: choose at Gate 3 |
| Palette snap, budget, outline, team codes, anchor | `import_pixellab.py`, ASF palette tools, sprite-gen recolor | **`import_pixellab.py`** |
| Checks | `check_sprites.py`, ASF QA envelopes, sprite-gen score/inspect | **`check_sprites.py`** (extend, section 8) |
| Godot SpriteFrames | ASF exporter, sprite-gen (none) | **A Bannerhold builder from manifests** (Bible 18.4), using ASF's proven layout as the model |
| Level and prop layout | LDtk, ASF map export, Godot scene | **Godot scene** |

---

## 5. Tests run at Gate 1 (no generation, no cost)

### 5.1 ASF's Godot SpriteFrames export in Godot 4.7.2

**Input:** the art lab's Squire stand-in (`tests/art_lab/fixtures/squire.png`, 48×48, team codes 252-254), four idle frames with a 1 px bob, anchor (24, 45), 200 ms a frame. **Route:** `build_animation_clips.py` → `export_engine.py --target godot-spriteframes`. **Engine:** a scratch Godot project with Bannerhold's display and render settings (960×540, `viewport`, integer, Compatibility, nearest), `team_slot.gdshader` and `palette_lut.png` copied in; `probe.gd` placed team A at (100, 100) and team B at (200, 100) under a parent with `scale.x = −1`, windowed, and captured the frame.

| Check | Result |
|---|---|
| Export QA | `pass`; identical frames share one atlas cell (4 frames → 2 cells) |
| Import settings Godot chose | `compress/mode=0` (Lossless), `mipmaps/generate=false` |
| Animation | `idle`, 4 frames, speed 5, loop on, `centered=false`, `offset=(−24, −45)` |
| Placement | Visible box x 93-113, y 64-99: exactly the source box moved to the anchor |
| Mirroring | Team B box x 186-206: exact mirror around its anchor |
| Team codes | 70 team A pixels on the ally, 70 team B pixels on the enemy, 0 of the other |
| Palette | 0 of 591 visible pixels off guildhall-256 |
| By eye | `godot_export_probe/capture_crop5x.png`: crisp blocks, the tabard stripe blue on the ally and red on the enemy |

Not covered: atlas pages above one, Godot's `load_steps` header (deprecated in recent Godot, accepted here without a warning), playback timing against the sim.

### 5.2 Grid recovery from synthetic "fake pixel art"

**Input:** the same 48×48 Squire, enlarged three ways: ×8 nearest (a clean integer grid), ×17.24 nearest + Gaussian blur 1.2 + noise ±6, ×21.3 nearest + blur 1.6 + noise ±8 (the blur and noise imitate image-model output). Scored by visible pixels that match the truth after snapping to the truth's own colours. Scripts and outputs: `grid_recovery/`.

| Input | ASF `pixel_reduce.py` | sprite-gen `detect_pixel_grid` + `grid_snap_downscale` | sprite-gen with the true pitch given |
|---|---|---|---|
| ×8 clean | 48×48, **591/591** exact | 49×48 (pitch 7.92): wrong size | 48×48, **591/591** |
| ×17.24 soft | Refused: no clean grid | 96×96 (half pitch, harmonic error) | 49×49 (phase off by one cell) |
| ×21.3 soft | Refused: no clean grid | 48×48, **591/591** | – |

**Reading:** this is an easy case (uniform blocks, no drawing errors). Real image-model art has uneven blocks and redrawn details, so these are upper bounds. Neither tool can be trusted to return the spec size unaided; whatever runs, `check_sprites.py` must fail any size other than the spec's. Pixel Snapper was not run (5.3).

### 5.3 Not tested at Gate 1, and why

| Test | Why not | Gate |
|---|---|---|
| Any generation through ASF or sprite-gen | No provider route; paid routes need the owner's approval (section 7) | 3 |
| Pixel Snapper on real output | Needs a Rust toolchain (isolated rustup + MSVC linker) or the web version | 3 |
| LPC sheet export and measurement | Needs the web app (local `npm ci` + Vite, or the hosted page) | 3 |
| LDtk + importer in Godot | 167 MB GUI install; the brief wants it only if a Godot scene is not enough | 4 |
| Animation quality of any route | Needs generated frames | 3 |

---

## 6. LPC-inspired modular humans in Bannerhold's own pixels

The brief's goal (reusable human bases with faction equipment) is reachable without LPC pixels:

1. **One base per body type** at Bannerhold scale: human (30 px), human heavy (Ironjaw 1.12 H, wider shoulders), human tall (heroes). Made once in PixelLab as a neutral east-facing figure, cleaned, then saved as a PixelLab character so its skeleton drives every animation.
2. **Equipment as layers in the source file:** `body`, `legs`, `torso`, `arms`, `head`, `hair`, `headwear`, `weapon`, `shield`, `team` (Bible 19.2 already names `body`, `team`, `fx`). LPC's z-order per animation is the model; for an east-facing unit the near arm and shield sit above the torso, the far arm below.
3. **Where generation fits:** PixelLab's `transfer_outfit` and `create_character_state` (both in its MCP tool list) apply a costume to a saved character; whether they keep the skeleton exactly is a Gate 3 test on Squire and Sellsword.
4. **Non-humans are not forced into it:** Marrowkin skeletons (Boneling 0.75 H, Bone Archer) get their own base; the brief's sixth benchmark unit checks this.

---

## 7. Cost and provider report

No paid call was made. Provider state on 2026-11-04:

| Route | Available now | Cost | Commercial terms (to re-read before use) |
|---|---|---|---|
| PixelLab | Partly: 20 daily bonus generations (trial otherwise spent); on 2026-10-31 the bonus did not cover Pro Flash | Apprentice $12 a month (about 625 EGP) for 2,000; yearly $99 (about 5,150 EGP) | Commercial use allowed; outputs may not train a competing model (Bible 21.1) |
| ASF / sprite-gen through OpenAI API | No key | gpt-image-2 1024², medium $0.053, high $0.211 per image (ASF price table, 2026-10-06) | OpenAI's terms assign output to the user; re-check |
| Through Codex CLI (ChatGPT Plus) | Not installed | 999 EGP a month, subscription quota | As above |
| ASF / sprite-gen video through xAI | No key | grok-imagine-video-1.5 at 720p $0.14 a second: a 6 s clip $0.84; four actions with two takes each about $6.70 a character, about $315 for the 47 launch characters before masters | xAI's terms; re-check |
| sprite-gen `pixel-draw` through Anthropic API | No API key (Claude Pro does not include API credit) | Per-token API billing | Anthropic commercial terms |
| LPC, Pixel Snapper, LDtk, Godot importer | Free | $0 | Per-file art licences for LPC (provenance doc) |
| Concept images for Gate 2 | A creative-media connector with `creative_generate_image` is attached to this session; its cost and terms are not read yet | Unknown until checked | Must be checked before Gate 2 |

---

## 8. Validation gaps to close in `tools/art` (proposal, not done)

`check_sprites.py` covers canvas, palette, alpha, budget, orphans, floor row, drift and bounds. For outside tools it should also check, at Gate 3:

| Gap | Why | Size of change |
|---|---|---|
| One-pixel outline: every edge pixel against transparency is #101E39, and no #101E39 pixel inside (2.2) | Outside tools redraw edges | Small |
| Visible height per frame against the spec body ±1 px (body-height stability) | Video and row generation drift in scale | Small |
| Off-canvas clipping: no opaque pixel on the canvas edge | Weapons cut by an extractor | Small |
| Mirrored-pair check (asymmetric emblem) | 7.2 | Medium; can stay manual |
| A provenance field in `manifest_schema.json` (`tool`, `tool_commit`, `route`, `provider`, `licence`) | ART_TOOL_LICENSE_AND_PROVENANCE.md | Small |

Identity and weapon visibility stay manual reviews (2.7); no tool measures them reliably.

---

## 9. Camera: 35° against 45° (for Gate 4, Bible unchanged)

The Bible says "about 35°" (3). The owner's brief says the camera is 45°, looking at the lane horizontally (the lane runs left to right on screen, not tilted), and asks to keep 35° until the comparison is approved. Facts to carry into the Gate 4 test:

- In a flat three-quarter view an angle is an authoring rule, not a projection. It sets how much of a top plane shows against a front plane: at 35° a top plane is drawn at about 0.70 of the front's height (sin 35° / cos 35°), at 45° at 1.0.
- **The Bible is not consistent with either angle today:** ground tiles are square (24×24, like a straight-down view), and area effects and the hero ring are 2:1 ellipses (10.3, 7.4), which match about 30°. A 45° camera would make ground ellipses about 1.4:1 (a 72×36 cleave becomes about 72×51), team rings 21×15 instead of 21×8, and every roof deeper.
- What changes with 45°: roofs, Keep and tower tops, plot fences and the path's depth read larger; unit faces show less and the tops of heads more; overlap in the 9 depth slots grows. What does not change: the lane stays horizontal, units still face east, no sprite is rotated or skewed.
- The test needs two authored variants of the same small scene (Bible 2.1 forbids faking it with a runtime skew), at 960×540 and 24 px per tile.

This is written up here only. If the owner chooses 45°, the change goes to Bible Appendix B as a new numbered decision before 3, 7.4, 10.3 and 16.6 are edited.

---

## 10. Recommendation at Gate 1

The simplest pipeline that meets the specs is the one the project has, with three additions:

| Tool | Recommendation | Why |
|---|---|---|
| PixelLab + `import_pixellab.py` + `check_sprites.py` | **Keep as the production pipeline** | Only route that draws at the native size with a palette lock; already proven in Godot |
| LPC generator | **Reference only** (construction and layer order) | Wrong scale and proportions; mixed licences |
| Agent Sprite Forge | **Reject as a generator; borrow its SpriteFrames layout** | HD and video centred; needs paid video; exporter verified and simple to reproduce |
| sprite-gen | **Not now; revisit only if ChatGPT Plus is bought for concepts** | Depends on Codex or Grok; overlaps PixelLab and ASF; no Godot export |
| Pixel Snapper | **Occasional pre-step, Gate 3 test** | Only for non-PixelLab images; no size, alpha or outline control |
| LDtk | **Conditional; expected to be rejected after the Godot-scene benchmark** | The lane is one fixed strip; positions belong to the sim and data |

**Technical risks**

1. **Fractional resampling sneaking in.** ASF and sprite-gen both scale from a large image; a soft 30 px troop is the likeliest quality failure. Mitigation: `check_sprites.py` stays the gate; manifests record the route; no `lanczos` or `area` step in the production path.
2. **Learned palettes over budget.** Both generators default to 16-48 learned colours; a troop has 14 including outline and team. Mitigation: palette snap and budget in `import_pixellab.py` only.
3. **Team codes destroyed.** Any tool that touches alpha after `import_pixellab.py` erases them (sprite-gen writes alpha 255). Mitigation: outside tools run only before the import.
4. **Licence contamination from LPC.** A CC-BY-SA or GPL sheet used as an image-model reference could make a derivative. Mitigation: no LPC art as generation input; CC0 or OGA-BY only, with the credit export, even for pose references.
5. **Unbudgeted paid calls.** ASF treats a configured key as consent for every call; sprite-gen has no default caps either. Mitigation: no keys in the environment of a Bannerhold session; any paid run uses `--budget-usd` / `--max-calls` and the owner's approval first.
6. **The camera decision touches many rules** (section 9). Mitigation: decide it at Gate 4 before the seven masters are regenerated, so they are drawn once.
7. **Single-maintainer outside tools** (ASF v0.4.0 one month old; sprite-gen releasing several times a month). Mitigation: pin commits; never vendor them into the game.

**What Gate 2 needs from the owner:** approval to generate the six concept images, and the route to use (section 7). **What Gate 3 needs:** a paid PixelLab plan (the 20 daily bonus generations covered 1-generation tools such as `create_image_pixflux` on 2026-10-31 but not Pro Flash, so they buy a few pixflux tests, not the masters), and a yes or no on a paid API key for the ASF or sprite-gen comparison.
