# Bannerhold concept direction, November 2026 (Gate 2)

**Date:** 2026-11-05. **Status:** for the owner's Gate 2 review. Nothing here changes the Art Bible, the specs, the palettes or the Asset Register. The images are concepts (ART_BIBLE 21.5): they set direction, they never ship, and no sprite is traced from them.

Images, exact prompts and provenance: [`concepts/2026-11/`](concepts/2026-11/) (`PROMPTS.md`, `provenance.json`).

## 1. How the images were made

| | |
|---|---|
| Route | PixelLab `create_image_pro`, the project's Tier 1 subscription (no paid API, no new account) |
| Cost | **225 generations** of the 2,000 in this cycle (9 calls at 25 each; one over-long prompt was refused before queueing and cost nothing). 1,775 remain for Gate 3, refilling 2026-12-05 |
| Canvas | 688×384, PixelLab's largest 16:9 canvas, which is 0.72× of the 960×540 logical view |
| Palette | The guildhall-256 master without its 4 tint and 6 UI-signal entries (246 colours). **Every pixel of all nine images is on the palette** (checked: 0 off-palette colours; 29-46 colours per image) |
| Pixel grid | Native 1 px grid. The colour-change rate is the same on even and odd columns, so there are no doubled pixels |
| Inputs | Text only. No Eslabong, LPC, owner concept or outside image was given to the generator. No game name appears in any prompt |
| Not used | The creative-media connector (a general image model) is attached to this session, but its cost and terms are unchecked, so nothing was sent to it |

**Why pixel art and not paintings:** the brief asks for high-resolution concepts. PixelLab's ceiling is 688×384. I chose it anyway: it is already paid for, it draws on the real palette, and the result sits much closer to the finished game than a painting. A painting is easy to mistake for a target the pixel art can't reach. If you want painted keyframes as well, that is a separate, costed step (section 6).

**These are still not game-ready.** Every sprite in them is the wrong size for its spec canvas: concept figures in images 2 and 3 are roughly twice H. Most break at least one rule from section 4. Production art is generated again at the spec canvas and checked by `check_sprites.py`.

## 2. The direction

The brief names six sources. These are the qualities taken from each, written into the prompts as descriptions rather than names:

| Source | What Bannerhold takes | What it does not take |
|---|---|---|
| Eslabong | Compact, expressive figures; a flat three-quarter view with upright sprites | Its art, characters, layouts. Not opened, not used as input |
| LPC | One human base with swappable layers (head, torso, weapon, shield, insignia) | Its 64 px sheets, its proportions, its pixels (Gate 1: wrong scale, mixed licences) |
| Castle Fight | One horizontal road; fenced build plots at each end; a neutral centre landmark | Warcraft III's models and look |
| The Last Spell | Material detail placed on purpose: mortar lines, slate, timber grain, rubble with character | Its darkness and its isometric view |
| Tooth and Tail | Readability first: a quiet ground, bright outlined units, effects the brightest thing | Its faction animals |
| Guildhall-256 | Every colour; faction subsets and value keys (Bible 5) | |

**In one line:** a bright, theatrical tournament siege. Chunky outlined figures with oversized weapons on a quiet earth arena, Houses told apart by shape before colour, and effects that use the palette's saturated ramps.

## 3. Image by image

Each image lists what to keep, where it departs from the Bible, and what that means for production.

### Image 1: gameplay vision, 35° and 45° (`01a_gameplay_35deg.png`, `01b_gameplay_45deg.png`)

**Keep:**
- The overall hierarchy works: quiet earth and turf, bright units, gold and orange effects the brightest marks.
- Two Keeps at the lane ends, fenced plots, a centre banner on a stone circle, and stands with crowd silhouettes top and bottom.
- Heroes carry a team ring that reads at 1× (blue on the left, red on the right; zoom check).
- Units are about 19 px tall in the 688 px view (measured on a 4× zoom), which would be about 26 px at 960×540. That is close to the game's 30 px H, so this scene shows roughly the real crowd density.

**Departs:**
- A north-south road crosses the lane at the centre. The game's lane has no crossing (Bible 10.2).
- The timers show 11:38 and 11:29. The match cap is 10:00.
- The red side's brutes, with bull-horned helms and bare torsos, read as horned beastmen. Brimhorn are human clans (Bible 6.4), so the horns must sit clearly on a helm over a human face.
- Neither view is to scale for the lane: two Keeps 60 tiles apart can't both fit a 40-tile view. This is a poster composition, not a camera.

**The camera finding (important for Gate 4):** the two prompts differ only in the camera sentence and share a seed. The results differ in **layout**: 45° has larger Keeps and more tents. Neither changes the **viewing angle** in a measurable way: front walls, roofs and figures are drawn the same way in both. Text prompts don't control the camera angle precisely enough to decide 35° against 45°. That decision needs the authored test planned for Gate 4: the same assets drawn as two variants (ground ellipse 2:1 against about 1.4:1, roof depth, wall height) and viewed in Godot at 960×540. **The Bible's 35° stays the baseline.**

### Image 2: launch faction lineup (`02_faction_lineup.png`)

**Keep:**
- The strongest character image. Each row reads as one civilisation by shape alone:
  - Sunmarch: upright, rectangular steel and ivory.
  - Marrowkin: thin jagged bone with cyan spectral light.
  - Goldbanner: mixed practical gear in crimson and cream.
  - Brimhorn: wide, horned, ember-lit.
- Body types are clearly different: a tiny skeleton, human infantry, a mounted lancer, the stitched giant and the lava golem.
- Weapons are oversized and readable, as the Bible asks (7.2).
- Brimhorn reads as human here. Use this row, not image 1, as the Brimhorn reference.

**Departs:**
- The blue team tabard barely shows: the panels came out navy or violet. The team slot has to be a clear blue patch (Bible 4.4, Appendix B #21).
- The Sunmarch squire is noticeably smaller than the other humans; the spec has squire 1.05 H, sellsword 1.0 H.
- Brimhorn has six figures, one more than asked (an axe-and-shield warrior).
- Figures are about twice H, which is concept size.

### Image 3: human modularity (`03_human_modularity.png`)

**Keep:**
- It shows the LPC-style idea without LPC's art. One plain base comes first. Next come separate layers: five heads, four torsos, five weapons and tools, two shields and three badges (sun, coin, ram horn). The six finished figures are built on the same base: squire, sellsword, ironjaw, ash shaman, builder and a caped hero.
- The builder reads as a worker: apron, cap, mallet, rolled plans, no weapon (Bible 7.8).
- Head sizes and the ground line match across the six.

**Departs:**
- The figures face the camera in a front three-quarter turn. Game units face right in profile three-quarter (Bible 3, 21.7).
- The base body is heavier than the finished figures. A real shared base must be the slimmest figure the gear goes onto.
- The hero's ground ring is multicoloured. It should be the team colour.

**What it means for production:** this is a design aid, not a pipeline. PixelLab draws each unit whole. The modular idea becomes a rule for prompts and review: the same base proportions, and a fixed head, torso, weapon and badge description for each unit. It doesn't become a layered sprite system. That rule can be tested in Gate 3 by regenerating squire, sellsword, ironjaw, ash shaman and builder from one shared base description.

### Image 4a: faction architecture (`04a_architecture_sets.png`)

**Keep:**
- Four distinct architectural grammars, close to the Bible's table (14.1):

  | | Roofs | Walls and windows | Banners and trim |
  |---|---|---|---|
  | Sunmarch | Navy slate spires | Pale stone, arched warm windows | Gold trim |
  | Marrowkin | Flat cornices | Violet crypt stone, ribbed arches, cyan slit windows | Burgundy shrouds |
  | Goldbanner | Striped canvas roofs, copper domes | Timber and brick | |
  | Brimhorn | Horned gables | Black basalt, magma-lit foundations, iron spikes | |

- Keep, barracks, tower and a small supporting building are shown for each faction.

**Departs:**
- Most buildings stand corner-on, with two walls visible, which pulls towards the isometric look the Bible forbids. The Bible wants the roof and **front wall facing the camera** (3, 14, 21.7). Image 4b gets this right.
- The pennants came out teal instead of team blue. Teal is close to Marrowkin's spectral cyan, so it would blur the team read.

### Image 4b: damage states (`04b_damage_states.png`)

**Keep:**
- Front-facing gables: the right camera for buildings.
- Damage is physical and faction-specific, exactly as Bible 14.1 and 14.5 ask:
  - Sunmarch breaks clean.
  - Marrowkin crumbles and spills skulls.
  - Goldbanner tears canvas and splinters beams.
  - Brimhorn cracks glow and leak magma.
- The rubble keeps the foundation's footprint, so a rebuilt socket reads (14.5).
- **Recommended as the reference for the building states.**

**Departs:**
- Only three states are shown. The Bible has five: construct, 100 %, 50 %, 25 %, destroyed.

### Image 5: VFX direction (`05_vfx_direction.png`)

**Keep:**
- Every family has its own shape, with no generic explosion (Bible 13.3):
  - Holy: an eight-ray sun star, mint healing plus-motes, a shield barrier ring, a light arrow and a revive column.
  - Marrowkin: cyan soul wisps, violet necrotic cloud, a rising skeleton hand, a bone-shard fan and rot drips.
  - Goldbanner: a violet arcane splash, coin glints, a contract seal and rally chevrons.
  - Brimhorn: fire, a magma crack decal, a quake ring, embers and a lightning arc.
  - Physical: a blade slash, a pierce spark, a cleave crescent, a boulder impact and wall rubble.
- Bright cores with darker edges from the same ramp, as the Bible's colour sheets need (13.6).

**Departs:**
- The cleave crescent is crimson and orange. Crimson #D64642 is reserved for damage numbers and the enemy health bar (5.4); the Ironwall cleave should be amber.
- Wrathfall and Breach are missing.

### Image 6a: battle HUD (`06a_battle_hud.png`)

**Keep:**
- The layout matches Bible 17.3 almost region for region:
  - a full-lane minimap strip with both Keep bars;
  - a centre timer plaque with a banner icon;
  - gold, favor and supply top left;
  - two hero portraits bottom left;
  - a build bar of square buttons bottom centre, including a repair hammer and an ability, with a gold focus frame;
  - the builder's selection panel bottom right;
  - a collapsible combat log on the right.
- The panel kit is right: dark navy, thin gold frames, corner rivets, no gloss.
- The icons read as silhouettes.

**Departs:**
- The timer shows 14:32 (the cap is 10:00).
- The combat log text is glyph noise.
- The playfield is green turf, where the Conclave path should be earth (16.1).
- The units carry no visible team colour.
- All text and numbers are generated pixels. The game renders text with a licensed font (17.2).

### Image 6b: guild management (`06b_guild_management.png`)

**Keep:**
- The same panel kit as the HUD, so the two screens read as one game.
- The screen has:
  - tabs for roster, recruit, market and relics;
  - gold and renown counters (renown is a real GDD currency);
  - a roster list with class icons and levels, and a gold focus row;
  - the hero on a pedestal with an XP bar and three relic slots;
  - a skill tree with locked and unlocked nodes;
  - contract cards in the three rarity frames (frost white, sky blue, magenta; Bible 17.4).

**Departs:**
- A dragon looms behind the hero. Nothing in Bannerhold is a dragon, so it should go.
- The buttons say NORMAL and ACTION, copied from the prompt's wording.

## 4. What the set says about production

1. **PixelLab can hold the style across very different subjects.** Nine images, one palette, one outline and one light direction read as one game. Gate 1 recommended keeping PixelLab, and this supports it.
2. **Prompts don't control the camera or exact scale.** Camera angle, unit height and the team slot need the spec canvas, the `look` text, the style reference, `import_pixellab.py` and `check_sprites.py`, exactly as the current pipeline does. Concepts can't settle them.
3. **Team colour is the weakest point.** Across the set, the requested blue came out navy, violet or teal. The team slot must be checked on every master (alpha 252-254 codes, Bible 4.4), and the prompt standard's "team colour on the body as well as on forward gear" (21.7) stays necessary.
4. **Brimhorn needs a human-face guard in its prompts.** Two of the images drift towards horned beastmen.

## 5. Decisions for the owner (Gate 2)

| # | Decision | My recommendation |
|---|---|---|
| 1 | Accept this direction (section 2) as the Bannerhold look | Yes |
| 2 | Which images become references for production prompts (described in text; never image-to-image inputs while Appendix B #24 is open) | 2 (faction shapes), 4b (building camera and damage), 5 (VFX families), 6a and 6b (UI layout and kit). Not 1, 3 or 4a, for the departures above |
| 3 | 35° against 45° | Undecided until Gate 4's authored test. 35° stays the baseline |
| 4 | Painted high-resolution keyframes as well | Not needed for production. If wanted for a store page or pitch, I'll price the creative-media connector first |
| 5 | Fixes in the prompt standard (21.7) once Gate 3 confirms them: "a clear blue team patch"; Brimhorn "human face under the helm"; buildings "front wall square to the camera" | Try them in Gate 3; write them into the Bible only at Gate 6 |
| 6 | Move on to Gate 3: the benchmark on squire, sellsword, ironjaw, ash_shaman, builder and boneling at the 24 px specs | Yes, on PixelLab. Agent Sprite Forge and sprite-gen still need a paid API key (Gate 1), so the comparison runs only if you choose to pay for one |

## 6. Files

| File | What |
|---|---|
| `concepts/2026-11/01a_gameplay_35deg.png`, `01b_gameplay_45deg.png` | Image 1 |
| `concepts/2026-11/02_faction_lineup.png` | Image 2 |
| `concepts/2026-11/03_human_modularity.png` | Image 3 |
| `concepts/2026-11/04a_architecture_sets.png`, `04b_damage_states.png` | Image 4, split into sets and states so each fits the canvas |
| `concepts/2026-11/05_vfx_direction.png` | Image 5 |
| `concepts/2026-11/06a_battle_hud.png`, `06b_guild_management.png` | Image 6 |
| `concepts/2026-11/PROMPTS.md` | Route, settings and the exact prompt text |
| `concepts/2026-11/provenance.json` | Job and asset IDs, file hashes, colour counts, cost |
| `concepts/2026-11/concept_palette.json` | The 246 colours given to PixelLab |

`docs/.gdignore` keeps Godot from importing any of this.
