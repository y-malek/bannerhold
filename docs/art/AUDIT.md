# Bannerhold Art Audit (Phase 1)

**Date:** 2026-10-31. **Repository:** `main` at `3de16a2` (GDD v2.8). **Scope:** everything the art plan depends on: the GDD, `data/`, `core/`, `project.godot`, the files in the repository root, and the Artist Reference Pack in `Downloads/Bannerhold_Artist_Reference_Pack`.

This is a snapshot. The standard is [ART_BIBLE.md](ART_BIBLE.md); the live asset status is [ASSET_REGISTER.md](ASSET_REGISTER.md).

## 1. What exists

| Area | Found | Art consequence |
|---|---|---|
| Godot project | Godot 4.7.2, GL Compatibility; viewport 640×360, stretch `viewport`, scale `integer`, nearest filter, window 1920×1080 (`project.godot`) | Correct for pixel art; keep it |
| Simulation | `core/` (8 GDScript files, about 3,400 lines): deterministic, 20 Hz, fixed point, own RNG; 30 tests | The view must read it and never write to it |
| Data | `data/`: 4 factions, 34 unit types, 63 structures (counted by the register), 8 classes, 4 Legends, 116 skills, 12 relics, 12 Edicts, 8 temperaments | The register is generated from it |
| Rendering, UI, scenes | **None.** No `view/`, no scenes, no main scene; the README says "no graphics yet" | Nothing can be validated in-game until a view layer exists |
| Art assets | **None.** No `assets/` folder before this work; no sprites, sheets, animations, VFX, particles, tilesets, icons, portraits or UI art | Every launch asset is Not started |
| Manifests, generation scripts | None | Created now: `assets/manifests/`, `tools/art/` |
| PixelLab MCP | Not connected in this session (no tool found) | No generation possible; schemas not inspected |
| Godot MCP | `godot-ai` server available | Usable for the Phase 3 art lab scene |
| Repository root | Four untracked PNGs: three AI concept images and a screenshot of the BLK-NX64 palette | Mood references only (section 4, D14) |
| Reference pack | Brief and visual board, canvas templates (16, 16×32, 32, 48, 64) with 8× guides, 5 faction palettes (`.gpl`/`.hex`) and swatches, a golden-sprite scale chart, 4 resolution wireframes, a curated link list, and `blk-nx64-32x.png` | Templates are useful; the palettes, the hero rule and the wireframe proportions are superseded (D1, D8, D13) |

## 2. Inventory from the data

| Faction | Units (T1 / T2 / siege / Elite) | Barracks lines | Structures |
|---|---|---|---|
| Sunmarch | Squire, Bowman, Acolyte / Sun Knight, Lightbow, Dawn Priest / Trebuchet / Dawn Lancer, Sun Seraph | 3 | 15 |
| Marrowkin | Boneling, Bone Archer, Grave Witch / Rotbelly, Ghost Archer, Lich / Stitch Giant / Bone Colossus, Banshee | 3 | 15 |
| Goldbanner | Sellsword, Pikeman, Crossbow, Hedge Mage / (Veteran Contracts) / Ram / Knight Errant, Longbow Captain | 4 | 17 (incl. 4 Contract overlays) |
| Brimhorn | Ironjaw, Harpooner, Ash Shaman / Skullsplitter, Storm Harpooner, Flame Seer / War Mammoth / Lava Golem, Wyvern Rider | 3 | 15 |
| Shared | Conclave Banner | | 1 |

Heroes: Ironwall, Brightshield, Nightfang, Galeblade, Lightmender, Runebinder, Gravecutter, Stormwright. Legends: Valen the Bright (Brightshield, Sunmarch), Sable the Pale Queen (Runebinder, Marrowkin), Captain Rook (Galeblade, Goldbanner), Borr Ashfist (Ironwall, Brimhorn). Each class: a signature, 2 Ascended, a passive, a pool of 10; plus 4 Legend skills = 116.

## 3. Sim facts that constrain the art

- Units have a lane position `x` and nothing else (`core/unit.gd`): no width, no depth, no body size. The view must invent depth (ART_BIBLE 10.5) and handle melee overlap (10.4).
- Damage is instant at the attack time (`t_atk`); there are no projectiles in the simulation. Projectiles are cosmetic and must be timed to the hit (11.3).
- Only the Keep (1.5), towers (8.0, 8.6, 9.2), spawn point (8.0) and Gate (10.0) have positions. Barracks, Mints, the Shrine and the Elite Hall have none, so the base layout is free (10.2).
- One gameplay RNG (`core/rng.gd`). The view must never call it.

## 4. Discrepancies (documented before any change)

None of these were changed when the audit was written. On 2026-10-31 the owner approved ART_BIBLE Appendix B, and GDD v2.9 (section 0.9) took over D1-D7, D9, D10, D12-D14, D18, D20 and D21; the README was updated for D15. D8 is solved by the view-only base layout (GDD 3.1). D16, D17, D19 and D22 are rules in the Art Bible and need no GDD change. Later the same day the owner approved D24 (guildhall-256 replaces BLK-NX64), applied in GDD v2.10. `data/` is unchanged.

| # | Where | Discrepancy | Proposal |
|---|---|---|---|
| D1 | GDD 13.2; reference pack golden chart | Heroes "~38 px, 2× troop height" vs the brief's 1.00-1.15× | 21-23 px classes, up to 25 px Legends; keep the 64×64 canvas (ART_BIBLE 8.5) |
| D2 | GDD 13.2 | Bone Colossus and Lava Golem 48×48 cannot be 2.5-3.5× (50-70 px) | 64×64, 56 and 52 px |
| D3 | GDD 13.2 | Siege 32×32: a Trebuchet, Ram, Stitch Giant or War Mammoth cannot be believable at 20 px | Ram and Stitch Giant 64, Trebuchet and War Mammoth 96 |
| D4 | GDD 13.2 | Elites 32×32: the Dawn Lancer's horse alone is 27 px long | Humanoid Elites and cavalry 48, Wyvern 64 |
| D5 | GDD 13.2; data range 1.5 | The Pikeman's 1.5-tile reach (24 px) does not fit a 32 px canvas | 48×48 |
| D6 | GDD 13.2 | Barracks 32×32 and a 64×64 Keep (3.2 H): huts, not a fortress | Barracks 48, tower 32×64, Shrine 64×80, Elite Hall 64, Keep 128 |
| D7 | GDD 13.2 | Gate 16×32 cannot span the path | 48×112 in three Y-sorted pieces |
| D8 | Reference pack wireframes | The base is drawn about 25 tiles long; the sim's base is 10 tiles (160 px at 16 px per tile); the Banner ring is drawn at about tile 35, the sim's centre is 30 | Base layout v1 at true scale (sheet 09) |
| D9 | GDD 13.3 vs brief | Troops have no hit animation in the GDD; the brief requires 3 frames | Register counts it; a shader hit is offered as a saving (ART_BIBLE 11.7) |
| D10 | GDD 13.4 | 136 troop animations, 48 hero, 24 Legend, 56 structures × 3 states | Register: 173 / 64 / 36 animations, 63 structures with 4-5 states |
| D11 | GDD 16.1 vs 7.4 and `balance.json` | "3 barracks lines" per faction; Goldbanner has 4 | Art follows the data (4 lines) |
| D12 | GDD 13.3 | "Tier 2 = Tier 1 base plus overlays", but the Rotbelly (Bone Pit T2) is a different body | Exception: own body and canvas (ART_BIBLE 11.4) |
| D13 | Reference pack palettes | 81 swatch entries (80 unique), including outline #141013, none of them in BLK-NX64 (checked); the brief makes BLK-NX64 authoritative | Superseded; mapped to the master by `check_sprites.py --fix` |
| D14 | Concept PNGs in the repository root | Isometric open map with a river; wood and mana resources (the game has gold and Favor); a 12:34 timer (cap 10:00); Town Hall, Wall, Watchtower; 2-4 player modes (not at launch); 12 named faction heroes (the GDD has 8 factionless classes and 4 Legends) | Mood references only |
| D15 | README | "design document v2.5"; the GDD is v2.8 | README edit (not art; not changed) |
| D16 | GDD 12.2 vs `project.godot` | The Deck's 640×400 logical view is not configured (fixed 640×360) | View code at startup (ART_BIBLE 18.2) |
| D17 | Reference pack palettes | Healing, Rot and poison all green | Healing jade-mint, Rot and poison the toxic ramp with a dark edge |
| D18 | GDD 13.1 | A colour-keyed team swap would ban its key colours from 20 faction palettes | Alpha-coded team mask (ART_BIBLE 4.4), to prototype |
| D19 | Brief: "consistent light direction" + GDD mirroring | A side light flips when mirrored | Top-front light, no left/right bias (ART_BIBLE 2.5) |
| D20 | GDD 13.2 vs brief canvases | PixelLab Pro animation gives 4 frames above 64 px; the brief suggests 96-128 px for large units | Large Elites stay at 64; only the Trebuchet and War Mammoth use 96, with hand in-betweens |
| D21 | Brief scale table | "Orcs 1.10-1.35×" could read as Brimhorn | Brimhorn are human war-clans; orcs are the proposed Redmaw |
| D22 | Data | Wyvern Rider, Sun Seraph and others hover, but the sim has no flight | Hover is visual only, with a fixed ground shadow |
| D23 | GDD 13.2 vs PixelLab MCP (2026-10-31) | "4 frames above 64 px"; the current custom animation takes 4-16 frames up to about 180 px | Test on the War Mammoth before planning hand in-betweens (ART_BIBLE Appendix B #12) |
| D24 | GDD 0.9 #7, 13.1, 13.5 #2 vs the owner's new direction (2026-10-31) | "The master palette is BLK-NX64 (64 colours)", outline #12173D; the proposal is guildhall-256 with outline #101E39 | ART_BIBLE Appendix B #14. Approved and applied 2026-10-31: GDD v2.10 (0.10) |
| D25 | GDD 12.2 vs the owner's new direction (2026-10-31) | "The game renders the world at a small logical resolution and scales it by an integer"; the proposal draws the world at the screen's resolution and keeps only the art at an integer scale | ART_BIBLE Appendix B #15; GDD wording after the art-lab test |
| D26 | GDD 0.2 ("keep 32/64"), 12.2, 13.2; `art_specs.json` vs the owner's brief (2026-11-01) | Troop canvas 32, Keep 128, 16 px tiles, 640×360; the brief asks for a 48 px minimum and a 256 px maximum | ART_BIBLE Appendix B #22. **Approved and applied 2026-11-01** as detail per pixel (24 px per tile, 960×540): GDD v2.12, Bible v1.4. `art_specs.json`, the tools, the register, the sheets and the art lab migrated the same day (Bible 8.8); the seven masters are marked to regenerate |
| D27 | GDD 1.2, 13.1; ART_BIBLE 1.2, 1.4, 16.1 vs the brief | "The lane is the Conclave arena floor", not an open map; the brief asks for Castle Fight's map | Appendix B #23. **Approved 2026-11-01:** Castle Fight's layout dressed as the Conclave; the premise stays (GDD v2.12, Bible v1.4) |
| D28 | ART_BIBLE 21.5 vs the brief | General image models for mood and concept only; the brief proposes ChatGPT references fed to PixelLab | Appendix B #24 |
| D29 | GDD 0.11 #2, 17 #1 vs the brief | Price $9 with $5 at launch (a 44 % discount, above Steam's 40 % cap); the brief sets $9.50 with $5.70 at launch (exactly 40 %) | **Applied 2026-11-01:** GDD v2.12 (0.12 #7); 17 #1 closed |
| D30 | Three new GPT Image concept sheets (`docs/art/proposals/owner-brief-2026-11-01/concepts/`) vs the GDD | A diagonal, near-isometric lane; the fourth faction as Verdantia, Verdant Circle or Dracoth instead of the Brimhorn Clans; Goldbanner as a gryphon or a tree; a mana bar and three resources; a stone-golem "Giant" for Marrowkin; a mascot | Mood references only; the take and reject list is in the proposal, section 5 |
| D31 | GDD v2.11 match rules (3.3, 3.7, 3.10, 10) and `core/` vs the owner's Castle Fight rules (2026-11-01) | The Architect was a cursor; Gate Hold, Captain's Horns and priority rules commanded units; troops ignored barracks; the Banner and the Verdict could win | **Applied to the GDD (v2.12) and the Bible (v1.4):** the builder, no unit commands, every structure destructible, the Keep as the only win. `core/` and `data/` still play v2.11 (GDD 0.12, milestone 2b); art consequences in Appendix B #26 |
| D32 | The seven golden masters' `prompt.md` vs Art Bible v1.4 (found 2026-11-03) | Their prompts still asked for the 16 px per tile canvases (32×32 for the Squire and Skullsplitter), the BLK-NX64 palette and the #12173D outline; the register had no per-asset PixelLab brief, and its shared assets list was older than the budget's | **Fixed 2026-11-03:** `build_pixellab_plan.py` writes `PIXELLAB_PLAN.md`, `pixellab_plan.json` and a v1.4 block at the top of each `prompt.md` (the old prompt stays below as history); the shared assets live in `art_specs.json` `shared_assets` (ART_BIBLE.md 20, 21.7) |

## 5. Existing palette usage

The game has no art, so no palette is in use. The only palettes in the project's orbit are the reference pack's five faction palettes and the concept images (hundreds of thousands of colours each); neither uses BLK-NX64. `blk-nx64-32x.png` and the root screenshot show the same 64 colours as the brief, in the same order (checked pixel by pixel).

## 6. Technical risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | PixelLab MCP is not connected; current frame limits and terms are unverified | Connect and read the schemas before Phase 3 (ART_BIBLE 21.1). Connected and read on 2026-10-31; the terms are still unverified |
| R2 | Large canvases get few PixelLab frames | 64 px for large Elites; hand in-betweens for the two 96 px engines |
| R3 | No view layer: nothing is tested in Godot yet | Phase 3 builds a minimal art lab scene (golden sample, mirroring, team shader, resolutions) |
| R4 | The team alpha code may not survive import, atlasing or compression | Lossless import, no mipmaps; prove it in Phase 3, else fall back to a mask texture |
| R5 | Overdraw and VFX load at 360 units with giants | Priority caps and degradation (ART_BIBLE 23.3); profile on the Deck |
| R6 | Melee giants overlap their targets because the sim has no body size | Front anchors (ART_BIBLE 10.4) |
| R7 | `Sprite2D.flip_h` breaks off-centre anchors | Mirror with a parent `Node2D` scale (ART_BIBLE 11.6) |
| R8 | UI text at native resolution and pixel frames at integer scale may misalign on odd sizes | Lay out UI in logical pixels; text boxes snap to the scale factor |
| R9 | Hero readability at human size in big fights | Ground ring, nameplate, motion, class colour (ART_BIBLE 7.4); validate in the crowd test |
| R10 | Found in Phase 3: generated art snapped to BLK-NX64 afterwards loses its look (no neutral grey: steel turns teal, ivory peach) | Generate palette-locked (ART_BIBLE 21.1, Appendix B #10). Closed 2026-10-31: guildhall-256 has greys and is now the master palette (Appendix B #14) |
| R11 | Translucent and additive effects (Appendix B #16) add overdraw, and 23.2 assumes opaque art; pixelfx's torch lights most of its own canvas | Profile 360 units on the Deck before the caps are final; keep the 23.3 caps; light only where #16 allows. #16 approved 2026-10-31 (GDD v2.11) with this profile as its gate: still open |
| R12 | Snapping animation frames to a 256-colour palette can flip a colour from one frame to the next | Snap each frame to its master frame's own colours (Appendix B #14 b) |
| R13 | pixelfx is young (v0.3.0, last pushed 2026-10-31) and may change under us | Pin the commit; vendor only `src/core` and the effects in use, with its LICENSE and NOTICE. #18 approved 2026-10-31 (GDD v2.11; ART_BIBLE 21.1) |
| R14 | The master palette, Guildhall 256 by Eric Johnson (Lospec), states no licence | Decided 2026-10-31 (Youssef, GDD v2.11): the game uses it and credits him in its credits (ART_BIBLE 4.1) |
| R15 | Found in Phase 3: Godot's borderless fullscreen on Windows shows the frame 2 px low and cuts 2 rows | Exclusive fullscreen on Windows (ART_BIBLE 18.6, Appendix B #20); the art lab's screen captures check it |
| R16 | Found in Phase 3: at melee range a forward-held shield or a giant's tusks cover the opponent's team slot | Team slot on the body as well (ART_BIBLE C.7, Appendix B #21); validate in the crowd test |
| R17 | Steam requires pre-generated AI content (PixelLab sprites, GPT-made art) to be disclosed on the store page; some players avoid such games | Declare it in the Steamworks content survey and describe the hand pass honestly (`docs/BUDGET.md` section 4) |
| R18 | At 1.5× (Appendix B #22) the Deck has no whole-number scale | **Closed 2026-11-01:** the launch is desktop only; the Deck port chooses ×1 or ×4/3 sharp-bilinear (GDD 12.5) |
| R19 | Found 2026-11-03: SpriteCook ignored the requested size and colour count (48×48 and 32 colours asked; 74×74 and 1,358 colours returned, 23 of 3,098 pixels on the palette) | Its output is an owner concept reference only (`source/concept_*.png`, ART_BIBLE.md 21.5); PixelLab stays the art platform (GDD 14.1) |
