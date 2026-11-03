# Bannerhold Art Bible

**Version:** 1.4
**Date:** 2026-11-01
**Covers:** GDD v2.12, `data/` as of commit `3de16a2` (no data changes)
**Status:** APPROVED 2026-10-31 (Youssef; GDD v2.9 section 0.9). Phases 1-2 are done (audit, standards, palette, specs, reference sheets). Phase 3 (golden sample) has started: see Appendix C. PixelLab MCP is connected; all seven golden master stills are generated, and Claude reviewed them at 1× on PC and Deck captures (C.7); the owner's review is still to come. All animations wait on a paid PixelLab plan: the trial is spent (Appendix B #13). On 2026-10-31 the owner chose a new direction for colour, rendering and effects (Appendix B #14-#19). #14 (the palette), #16 (the effects layer) and #18 (pixelfx) are approved (GDD v2.10, v2.11); #15 and #17 are still proposals. The owner's brief of 2026-11-01 (48-256 px sizes, a Castle Fight style map, ChatGPT references, claude-pxl) is written up as proposals #22-#25 (`docs/art/proposals/owner-brief-2026-11-01/`).

**v1.4 (2026-11-01, Youssef; GDD v2.12):** art detail is 48 px minimum and 256 px maximum, drawn at 24 px per tile (2.1, 8, 9); desktop only, the Steam Deck is a later port; Castle Fight's match rules bring the builder (7.8) and a destroyed state for every structure (14.5); the map takes Castle Fight's layout (10.2, 16.1). The spec migration (8.8) is done: `art_specs.json`, the art tools, the register, the reference sheets, the art lab and `project.godot` are at 24 px per tile; the seven masters stay at 16 px per tile, marked to regenerate.

This is the central visual-production reference for Bannerhold. The GDD stays the design reference; `data/` stays the source of truth for numbers. When this document and the GDD disagree, the disagreement is listed in [AUDIT.md](AUDIT.md) and in Appendix B until the owner decides.

| File | Role |
|---|---|
| `docs/art/ART_BIBLE.md` | This document: the standard |
| `docs/art/AUDIT.md` | Phase 1 audit: inventory, gaps, discrepancies, risks (a snapshot) |
| `docs/art/ASSET_REGISTER.md` | Every launch and expansion asset with its status (generated, never edited by hand) |
| `docs/art/reference_sheets/*.png` | The 15 reference sheets (Appendix A) |
| `docs/art/proposals/` | Evidence for open proposals (Appendix B): the candidate palette, the pixelfx probe |
| `assets/palettes/palette_master.json` | The 64 master colours, roles and ramps (source of truth for colour) |
| `assets/palettes/palette_factions.json`, `palette_vfx.json`, `palette_ui.json` | Faction, effect and UI subsets of the master |
| `assets/palettes/palette_reference.png`, `bannerhold_master.gpl`, `.hex`, `palette_lut.png` | Generated exports (Aseprite, PixelLab, shader LUT) |
| `assets/manifests/art_specs.json` | Scale, canvas, anchor and animation spec for every launch entity |
| `assets/manifests/manifest_schema.json` | The per-asset manifest format |
| `tools/art/*.py` | Checks and generators (need Pillow; not part of CI) |

```bash
python tools/art/build_palettes.py
```

```bash
python tools/art/build_register.py
```

```bash
python tools/art/make_reference_sheets.py
```

```bash
python tools/art/check_sprites.py assets/units/sunmarch/squire
```

---

## 1. Art direction and philosophy

### 1.1 The one-line rule

**Read the battle at a glance; reward a second look.** At 1080p on a 24-inch monitor (×2) the player must tell a swordsman from an archer, a giant from a hero, and ally from enemy in under a second. Up close, every unit, building and effect must still look hand-made.

### 1.2 The world on screen

The GDD's premise decides the setting (GDD 1.2): every match is a sanctioned siege in the **Grand Siege Conclave**, a single-lane coliseum in Valewyn. That gives the art three layers:

| Layer | What it is | Look |
|---|---|---|
| The Conclave | The neutral arena floor, the Banner ring, the stands at the screen edges, Conclave banners | Packed earth, worn stone, low saturation. It belongs to nobody. |
| The Houses | Each base is dressed by the House the guild flies: its ground, buildings, Keep, Gate, banners | Strong faction identity, concentrated at the two ends of the lane |
| The guild | Heroes are the guild's mercenaries, not the House's (GDD 8.1) | Neutral guild materials, the team colour, one class colour |

The concept images in the repository root show an open map with a river and forests. That is not this game: the lane is an arena floor (1.4). Its layout follows Castle Fight's map (GDD 3.1, v2.12): fenced build plots beside one road, the Banner as the centre landmark (10.2, 16.1).

### 1.3 Visual hierarchy

Attention is earned in this order. A lower level may never out-shout a higher one.

| Level | Entity | Earns attention with | Not allowed |
|---|---|---|---|
| 6 | Signature abilities, Wrathfall, Shrine raise, Breach | Large shapes, the brightest values, 1-2 px screen shake (Wrathfall only) | Lasting longer than 1.2 s on screen |
| 5 | Major structures (Keep, Gate, Shrine) | Size, silhouette, idle loops (flags, fire, lanterns) | Effects brighter than heroes' |
| 4 | Siege engines | Size, slow heavy motion, impact dust | Particle trails |
| 3 | Heroes and Legends | Unique silhouette, more animation frames, a team ground ring, nameplate, class colour | Being larger than 1.25 H (8) |
| 2 | Elites | Distinct silhouette, richer trim, an Elite pennant or plume | Hero markers |
| 1 | Standard troops | Clean silhouette, team colour slot, readable weapon | Glow, idle particles |

### 1.4 References and what to take from them

| Reference | Take | Reject |
|---|---|---|
| `Bannerhold_ Four Factions, One Realm.png` (repo root, untracked) | Each faction's colour mood, the idea of a faction "postcard" | Painterly rendering, hundreds of colours |
| `Bannerhold_ Four Factions, Twelve Heroes.png` | Character attitude, faction trim ideas | The 12 named faction heroes: the GDD has 8 factionless classes and 4 Legends |
| `Bannerhold Gameplay & UI Concept.png` | Dark-navy UI panels, gold framing, hero panel with ability icons | Isometric open map, river, wood and mana resources, a 12:34 timer (the cap is 10:00), Town Hall / Wall / Watchtower, 2-4 player modes |
| Artist Reference Pack (Downloads) | Canvas templates, pivot guides, arena wireframes, curated links | Its faction palettes (off the master palette, 4.7), its 2× hero rule (8.6), its base wireframe proportions (10.2) |
| Castle Fight (Warcraft III custom map) | The layout: one road, fenced build plots on both sides at each end, a neutral middle with a landmark; buildings that read from above (GDD v2.12) | Warcraft III's models, textures and doodads. Layout only |
| The three GPT Image sheets (`docs/art/proposals/owner-brief-2026-11-01/concepts/`) | The coliseum, Sunmarch and Marrowkin identity, building and HUD ideas, VFX families (that proposal, section 5) | The near-isometric lane, the wrong fourth faction, Goldbanner's gryphon or tree, mana and three resources |
| ESLABONG | Its flat three-quarter view (square floor grid, upright sprites; GDD v2.12) and a coverage benchmark: every unit has anticipation, impact and death; every skill has a cast and a visible result | Its art, characters, designs and identity. No ESLABONG asset was opened or copied. |

### 1.5 The identity in one paragraph

A cool navy-black outline around every unit and building; chunky 30 px figures with oversized, readable weapons; factions told apart first by shape (Sunmarch rectangles, Marrowkin jagged thin lines, Goldbanner mixed practical gear, Brimhorn wide horned masses), second by value key, third by hue; architecture as each House's signature; effects that use the master palette's saturated ramps so they pop against a deliberately quiet arena floor.

---

## 2. Pixel-art standards

### 2.1 Grid and scale

- **Detail (v1.4, GDD v2.12): 48 px minimum, 256 px maximum.** Every unit and building is drawn on a canvas of at least 48 px (the smallest troop) and at most 256 px (the largest asset, the Keep, is 192). This is detail per pixel, not a zoom: the camera, the lane and every entity's size in tiles and in H are unchanged; art is drawn at **24 px per tile** (16 before v1.4), so each sprite has 2.25× the pixels. Tiles (24), projectiles, hit sparks, status icons and decals are smaller by nature.
- All art is drawn at 1× on an integer grid. One art pixel is one logical pixel of the 960×540 view (640×360 before v1.4).
- No art is scaled, rotated or skewed at runtime. Rotations a sprite needs (a spinning axe, a trebuchet arm) are drawn as frames.
- No upscaled art. A 48×48 drawing doubled to 96×96 is rejected, and so is v1.3 art (16 px per tile) enlarged to 24 px per tile: it is generated again, never scaled.
- Transparency is 1-bit: a pixel is fully opaque or fully transparent. The only exception is the team mask code in alpha 252-254 (4.4).

### 2.2 Outline

- Every unit, building, projectile and prop has a 1 px outer outline in **#101E39** (night navy).
- Inner lines use the darkest colour of the local material ramp, never the outline colour.
- No outline on ground tiles, decals, and VFX cores (VFX keep a 1 px dark edge from their own ramp instead).
- #000000 is never a sprite outline. It is reserved for UI frame cores, letterboxing and Voidmaw void cores.

### 2.3 Shading

- 3-4 tones per material, taken from one ramp in `palette_master.json`. Five tones only on structures, giants and heroes.
- Hue shift is built into the ramps (cool shadows on steel, warm shadows on skin). Do not invent extra steps.
- No pillow shading (dark rim all round, light centre). Planes are lit by direction (2.5).
- No gradients longer than the ramp, no banding (two parallel stair-steps of different colours).

### 2.4 Anti-aliasing, dithering and clusters

- Manual anti-aliasing: at most 1 px, only inside the silhouette, only on curves. Never on the outer edge against transparency.
- Dithering: only two patterns (50 % checker, 25 % ordered), only on areas of 12×12 px or more (structures, giants, large effects, fades). Never on standard troops.
- No orphan pixels: every pixel touches at least one pixel of the same colour (diagonals count, so 1 px diagonal lines are fine), except deliberate accents (eyes, glints, sparks). `check_sprites.py` counts orphans; more than 6 per frame on a troop fails.
- No noise textures. Ground and stone detail is placed on purpose (pebbles with a lit pixel and a shadow pixel, mortar lines), as on sheet 14.

### 2.5 Light rule (mirror-safe)

The enemy side is a mirror image (GDD 13.1). A light from the left becomes a light from the right after mirroring, which breaks "consistent light direction". So:

- **Key light comes from the top and slightly toward the camera.** Top planes and the camera-facing front are lit; undersides and the far side are shaded.
- **No left/right bias.** A mirrored sprite keeps the same lighting.
- Cast shadows fall straight down as a ground ellipse (16.6), never to one side.

### 2.6 Colour count

Per-sprite budgets (outline and team slot included) live in `palette_factions.json` `colour_budget`: troop 14, Tier 2 16, Elite 18, siege 16, hero 20, Legend 22, structure 20, Keep 24. Three to five of those are the faction's principal colours (5).

### 2.7 Readability tests (every new sprite)

| Test | Pass |
|---|---|
| Silhouette | Filled solid black at 1×, the unit type is still identifiable |
| Squint | At 1× from arm's length the weapon and body type read |
| Team | Team A and team B versions side by side at 1× are told apart in under a second |
| Crowd | 12 of the unit and 12 enemies on the lane at 1×: the unit can be found and followed |
| Ground | On the path, the verge and its own base ground, the outline stays visible (16.3) |

---

## 3. Camera and perspective

- **View:** low top-down (three-quarter). The camera looks down at about 35°: top planes and front faces are visible; characters and buildings stand upright; the ground is drawn with square 24×24 tiles. This is Eslabong's flat three-quarter view, with buildings that show their roof and front wall as Castle Fight's do from above (GDD v2.12); there is no perspective.
- **Lane:** horizontal. Own base on the west (left), enemy base on the east. Units face east; the enemy side mirrors (11.6).
- **Depth:** the simulation lane has no width (core/unit.gd has `x` only). Screen y is depth inside the 4-tile path plus height. Y-sorting by the anchor's y resolves overlap (18.4).
- **Logical view:** 960×540 on desktop (GDD 12.2; wider screens widen it: 2560×1440 shows 1280×720). The view shows 40 of the 60 lane tiles: 960 px / 40 = **24 px per tile**, which matches the 24×24 tiles (640×360 and 16 px before v1.4).
- **PixelLab:** characters in the `low top-down` view; buildings prompted with their roof and front wall visible.
- **No camera zoom.** Integer scaling only (GDD 12.2). Snap views Home and Front (GDD 12.3).
- **Never mix:** no side-view sprites, no isometric diamonds, no straight-down top views.

---

## 4. Master colour palette

### 4.1 Source

The palette is **guildhall-256** (256 colours), supplied by the owner and approved as the master palette on 2026-10-31 (Appendix B #14; `docs/art/proposals/guildhall-256/guildhall-256.hex`). `palette_master.json` lists its colours in file order (index 0-255) with a name, family and roles.

**Source:** [Guildhall 256](https://lospec.com/palette-list/guildhall-256) by Eric Johnson, on the Lospec Palette List, made for his SNES-style MMO. Its 256 colours and their order match `guildhall-256.hex` exactly (checked 2026-10-31). **Licence:** none is stated on the palette's page, and Lospec has no site-wide licence; each author sets their own terms. The exported palette files carry the credit. **Decided (Youssef, 2026-10-31, GDD v2.11):** the game uses the palette and credits Eric Johnson in its credits (Appendix B #14 e, AUDIT R14).

It replaced BLK-NX64 (64 colours), the first master palette. Every BLK-NX64 colour moved to a guildhall-256 colour by its main role (steel to the grey ramp, bone to khaki, team colours to the new team ramps) and keeps its name, except `deep_indigo`, `slate_indigo` and `steel_blue`, now `iron`, `gunmetal` and `steel_grey`. The 36 named ramps were redrawn on the new palette, and `palette_migration.json` keeps the map for older art and documents. guildhall-256 replaces every earlier palette (4.7).

### 4.2 Structure

| Families (colours) | Main uses |
|---|---|
| `grey` (12, #000000 to #FFFFFF, faintly cool) | Steel, iron, silver, specular; #000000 is UI frame cores and letterboxing only (2.2) |
| `slate`, `teal_grey`, `sage`, `rose_grey`, `lavender`, `khaki` (8, 8, 8, 8, 5, 8) | Muted materials: pale and crypt stone, basalt, roofs, cloth, bone, parchment |
| `brown`, `amber_brown`, `terracotta`, `coral`, `ochre`, `orange_gold` (7, 8, 8, 10, 8, 5) | Wood, leather, skin, copper, brass, brick |
| `orange`, `yellow`, `olive_yellow` (9, 4, 7) | Fire, ember, lava, sunlight, gold |
| `crimson`, `pink`, `plum`, `mauve`, `magenta` (8, 8, 6, 6, 5) | Blood, team B, Goldbanner crimson and plumes, rose, cosmic magic |
| `olive`, `green`, `emerald`, `teal_green`, `lime` (8, 8, 8, 8, 5) | Grass, foliage, healing, poison and Rot |
| `cyan`, `sky`, `azure`, `blue`, `indigo`, `purple`, `periwinkle` (8 each, periwinkle 5) | Spectral, ice, water, team A, arcane, Favor |
| `tint` (4 near-blacks tinted red, brown, green and plum) | Deep shadow cores |
| `signal` (6: #FF2D2D #FFFF00 #22E040 #00E5FF #2060FF #FF30D0) | UI and gameplay signals only, never in sprites or effects (`build_palettes.py` checks the faction and VFX subsets) |

Every colour's name, family and roles are in `palette_master.json`; sheet 01 shows them.

### 4.3 Ramps

Artists shade with named ramps (dark → light), not free picks: `steel_cool`, `stone_pale`, `stone_crypt`, `stone_sand`, `basalt`, `arcane`, `foliage`, `grass`, `sea`, `teal_steel`, `ice`, `spectral`, `bone`, `gold_warm`, `brass_antique`, `copper`, `leather_wood`, `skin_light`, `skin_deep`, `skin_undead`, `skin_orc`, `fire`, `lava`, `blood`, `toxic`, `healing`, `holy`, `magenta`, `rose`, `olive_cloth`, `navy_cloth`, `violet_cloth`, `team_a`, `team_b`, `team_b_cvd`.

Three facts about this palette shape the whole look:
- **Metal is grey, stone is not.** Steel is the neutral grey ramp (`steel_cool`, #252B34 → #FFFFFF); pale stone is the blue-grey `stone_pale`, so plate and masonry read as different materials. Generated art can be snapped to the palette without its steel turning teal (21.1).
- **Water, blood and the teams no longer share colours.** `sea`, `blood` and the team ramps are separate ramps; BLK-NX64 had to reuse the team colours for water and blood.
- **Saturation is kept for light.** Most ramps are muted; the saturated ones (`fire`, `holy`, `toxic`, `spectral`, `magenta`) are for effects, glows and small accents. Bright gold is `gold_warm` (#8A561C → #EFA323 → #FAC053 → #FFFFFF); old gold and brass are `brass_antique`. Sunmarch gold still reads through placement (trim on top planes).

### 4.4 Team colours and the team slot

| Team | Ramp (dark, mid, light) | Health bar |
|---|---|---|
| A (ally, west) | #1E2E77 #3774D4 #7ECFF6 | #47A788 |
| B (enemy, east) | #70001E #D64642 #E97970 | #D64642 |
| B, colour-vision option | #8A561C #EFA323 #F7DAAA | #EFA323 |

The ramps are the guildhall-256 colours nearest to the BLK-NX64 ones (the colour-vision ramp moved to amber). They still need the team test at 1080p (2.7).

- **Where:** each sprite has a team slot of 8-15 % of its pixels on the upper body and back: tabard stripe, sash, plume, shield face, pennant, cape lining; on buildings, banners and roof pennants. The slot is always in the same places per body type, so the eye learns where to look.
- **How (proposed technique, to prototype in Phase 3):** artists paint the slot on a layer named `team`, in the team A ramp. The export script writes those pixels with alpha 252 (dark), 253 (mid) or 254 (light). A canvas shader (18.3) replaces them with the active team's ramp from `palette_lut.png`. Why not a colour-keyed swap (GDD 13.1's palette swap): with 20 faction palettes, any key colour would be banned from every faction; an alpha code reserves no colour.
- **Redundancy:** team is also shown by facing direction, health-bar colour and the hero ground ring. Colour is never the only team signal.
- **Faction colours stay off the team mids:** no faction uses #D64642 or #3774D4 for an area larger than 9 px on a unit (4 px before v1.4) (`avoid_dominant` in `palette_factions.json`).

### 4.5 Files

`palette_master.json` (source), `palette_factions.json`, `palette_vfx.json`, `palette_ui.json` (subsets), and the generated `palette_reference.png`, `bannerhold_master.gpl` (Aseprite, GIMP), `bannerhold_master.hex` (PixelLab, Lospec), `palette_lut.png` (256×3: master row, team A row, team B row), plus `palette_migration.json` (the BLK-NX64 → guildhall-256 map). `build_palettes.py` fails if any subset uses a colour outside the master, a faction or VFX subset uses a signal colour, or a UI text pair misses its contrast minimum.

### 4.6 Exceptions

No colour outside the master palette may ship. Allowed exceptions, all outside the world sprites:

| Exception | Why |
|---|---|
| UI text anti-aliasing at native resolution | Text renders at native resolution (GDD 12.2) |
| Screen-space overlays at 50 % alpha of a palette colour: pause dim, Breach edge tint, Final Charge vignette | Full-screen state signals |
| Team-mask alpha codes 252-254 | Replaced by palette colours in the shader before display |
| The effects layer (13.6): alpha fades, additive light and particles. Each effect's colour sheet stays on its family ramp; only its light and its fades leave the palette on screen | Light and soft fades make effects read; the sprites under them stay palette art. Approved 2026-10-31 (Appendix B #16, GDD v2.11) |

A new exception needs an entry here and the owner's approval.

### 4.7 Superseded palettes

The reference pack's five `.gpl`/`.hex` faction palettes (17 + 16 × 4 colours) use colours that are in neither BLK-NX64 nor guildhall-256, including its outline #141013. They are superseded. When an artist works from those swatch sheets, `check_sprites.py --fix` maps each colour to the nearest master colour (OKLab distance), which is a starting point, not a final palette.

---

## 5. Faction colour systems

### 5.1 Launch factions

| Faction | Principal colours | Value key | Glow / magic | Notes |
|---|---|---|---|---|
| Sunmarch | #FFFFFF ivory, #DDDEE1 ivory shade, #FAC053 sun gold, #AAADB2 plate, #203453 navy | High-key (light bodies, dark navy accents) | Holy gold, healing mint | The brief's "pale blue" is the plate and cloth shade; gold stays on trim and insignia |
| Marrowkin | #CCC7AA bone, #A7A084 bone shade, #311E22 charcoal, #70001E burgundy, #00CBC0 spectral cyan | Low-key bodies, light bone accents | Spectral cyan, necrotic violet, Rot olive | Bone is warm and dirty; it must never be confused with Sunmarch's cool ivory |
| Goldbanner | #CD8E68 copper, #CCC7AA cream, #AD0027 crimson, #9B1E80 magenta, #583A2F leather | Mid-key, warm | Coin gold, arcane splash violet | Company crimson is #AD0027 with magenta, so team red still reads on top of it |
| Brimhorn | #EFA323 ember, #9B443C volcanic red, #583A2F dark brown, #311E22 blackened iron, #CCC7AA horn | Low-mid warm with bright glow accents | Fire, lava, quake dust, storm arcs on harpoons | Reds lean orange to stay off team red |

Material ramps per faction are in `palette_factions.json`. Sheet 02 shows them with each faction's roster.

### 5.2 Roadmap and proposed factions

All 16 have a principal set, material ramps, VFX families and an architecture note in `palette_factions.json`; sheets 03-05 show them. Summary:

| Faction | Status | Principal direction |
|---|---|---|
| Thornwild | Roadmap | Living leaf, moss, bark, pollen gold |
| Moonspire | Roadmap | Indigo, moonlit silver, moon white, violet mana |
| Voidmaw | Roadmap | Deep teal, abyss black, dark purple, small sickly-green glows |
| Cogwrights | Roadmap | Olive plate, charcoal-olive iron, acid-green gauges, brass, steam |
| Silver Ledger | Roadmap | Silver, cream paper, ink teal, gold only on seals |
| Glass Court | Roadmap | Black lacquer, plum black, pale pink silk, reflective blue glass, violet |
| Frostwake | Roadmap | Ice blue, storm navy, snow, muted cyan |
| Starfallen | Roadmap | Cosmic purple, magenta, star pink, pale celestial blue |
| Jade Shogunate | Proposed | Indigo and crimson lacquer, ivory plaster, muted gold, jade accents |
| Aetherion | Proposed | Emerald, pale gold, ivory stone, violet, sky blue |
| Deepforge | Proposed | Warm bronze, earth brown, rune green, muted gold, charcoal |
| Redmaw | Proposed | Rust red, dark olive skin, bone, charcoal leather, muted orange |
| Tideborn | Proposed | Deep teal scales, turquoise, indigo, coral, pale aqua |
| Primal Conclave | Proposed | Shared violet stone body plus one element ramp per unit |
| Sandveil | Proposed | Sand, sandstone, sunlit sand, turquoise inlay, mirage lilac |
| Beastclans | Proposed | Fur browns, ochre, red-ochre paint, bone, forest shadow |

### 5.3 Overlaps found and how they are separated

The brief's starting directions put several pairs close together. Each is separated by value key, a reserved accent and silhouette:

| Pair | Risk | Separation |
|---|---|---|
| Sunmarch / Silver Ledger | Both silver, cream, gold, navy | Sunmarch: gold-dominant, navy roofs, sun motifs. Silver Ledger: silver-dominant, ink teal, gold only on seals, colonnades and vaults |
| Sunmarch / Aetherion | Ivory and gold | Aetherion adds emerald and violet and has no navy; long curved silhouettes vs Sunmarch's rectangles |
| Aetherion / Thornwild | Green | Aetherion is carved, gilded and built; Thornwild has no dressed stone, ivory or violet |
| Aetherion / Jade Shogunate | Jade and ivory | Shogunate is indigo and crimson lacquer; jade is an accent only |
| Deepforge / Cogwrights | Both bronze, charcoal, green | Deepforge: warm copper, carved stone, jade runes, forge orange, no steam. Cogwrights: cold olive plate, acid-green gauges, steam, hazard amber |
| Brimhorn / Redmaw | Red and orange | Redmaw: green orc skin, rust iron, no lava, no glowing magic. Brimhorn: human, basalt, magma glow |
| Tideborn / Voidmaw | Teal | Tideborn high-key and ordered; Voidmaw low-key, abyss black, corruption |
| Moonspire / Starfallen / Glass Court | Violet | Moonspire calm indigo and silver; Starfallen vivid magenta; Glass Court black and pink with hard glints |
| Goldbanner / Brimhorn | Warm browns (seen on sheet 13) | Goldbanner: striped canvas roofs, cream and crimson; Brimhorn: horned gables, basalt, magma cracks |

### 5.4 Colour roles every faction keeps

- Healing is always the `healing` ramp (jade, mint, white). No faction uses #8BCDAB on a unit body.
- Rot and poison are the `toxic` ramp with a dark edge pixel, so they separate from grass.
- Damage numbers and the enemy health bar are crimson #D64642 for every faction.

---

## 6. Faction design language

Each faction is told apart by **shape first**. A faction's buildings use the same roof, door and ornament grammar, so its whole base reads as one civilisation (14.2).

### 6.1 Sunmarch: the Sunlit Order

- **Shape:** rectangles and verticals. Kite and tower shields, flat-top great helms, upright spears and lances, tall narrow banners, square crenellations.
- **Materials:** polished cool plate (`steel_cool`), ivory surcoats, gold trim on top planes, navy cloth and roofs.
- **Motifs:** the sun disc with 8 rays; dawn half-sun on shields; lantern cages.
- **VFX:** holy gold rays, mint healing motes rising, shield-shaped barriers, light arrows.

| Unit | Silhouette hook at 1× |
|---|---|
| Squire | Kite shield on the front arm, open kettle helm |
| Sun Knight | Great helm with a sun crest; full plate; same skeleton as the Squire |
| Bowman | Hood, short bow held level, quiver |
| Lightbow | Tall white-and-gold longbow; arrows of light |
| Acolyte | Hooded ivory robe, censer chain |
| Dawn Priest | Sun mitre, sun-disc staff |
| Trebuchet | Wheeled counterweight trebuchet; arm rises above everything on the lane |
| Dawn Lancer | Barded horse, couched lance |
| Sun Seraph | Wings, halo ring, 6 px hover |

### 6.2 Marrowkin: the Bone Court

- **Shape:** thin, jagged, uneven lines; exposed ribs; hunched spines; tattered hems; asymmetric weapons. Giants are stitched lumps with small heads.
- **Materials:** warm dirty bone, charcoal and burgundy shrouds, rusted iron, cold violet crypt stone.
- **Motifs:** ribcages, skull keystones, cracked tombstones, spectral lanterns.
- **VFX:** spectral cyan wisps, necrotic violet smoke, Rot drips and flies, bone-shard bursts, raise-from-ground.

| Unit | Silhouette hook at 1× |
|---|---|
| Boneling | Tiny hunched skeleton with an oversized skull (0.75 H) |
| Rotbelly | Bloated corpse, distended gut, cleaver (new body, 11.4) |
| Bone Archer | Skeleton, sinew bow |
| Ghost Archer | Spectral hood, legs fading into a hovering hem |
| Grave Witch | Hunched crone, crooked hat, lantern staff |
| Lich | Floating crowned skeleton, burgundy shroud |
| Stitch Giant | Lumpy stitched giant dragging a tombstone maul |
| Bone Colossus | Towering ribcage giant built from many skeletons |
| Banshee | Floating woman, streaming hair, open-mouth wail |

### 6.3 Goldbanner Company: the Mercenary Companies

- **Shape:** mixed and practical. Broad hats, slashed puffed sleeves, mismatched pauldrons, pikes and crossbows, company pennants.
- **Materials:** boiled leather, cream padded jacks, crimson and magenta cloth, copper fittings, cool munitions steel.
- **Motifs:** the coin, contract seals, striped awnings, company numbers drawn as pips (never text: sprites are mirrored).
- **VFX:** coin glints, contract seal stamps, rally chevrons, weapon smears, the Hedge Mage's violet splash.
- **Veteran Contract:** the barracks gets a company banner overlay; its troops get gold trim and a brighter crimson (palette shift plus a 3-6 px badge). No new animation (GDD 13.3).

| Unit | Silhouette hook at 1× |
|---|---|
| Sellsword | Broad-brim hat, arming sword and buckler |
| Pikeman | Morion helm, 54 px pike upright on the walk, levelled to attack |
| Crossbow | Heavy crossbow, pavise on the back |
| Hedge Mage | Patched travelling robe, book |
| Ram | Roofed ram on six wheels, iron ram head |
| Knight Errant | Mismatched plate, long cape, plumed helm |
| Longbow Captain | Feathered hat, longbow taller than the archer |

### 6.4 Brimhorn Clans: the Fire Mountains

- **People:** human war-clans of the fire mountains, built heavier than lowlanders (1.05-1.25 H). Not orcs (reserved for the proposed Redmaw) and not dwarves (Deepforge).
- **Shape:** wide and heavy. Big shoulders, low centre of mass, curled horns on helms, two-handed cleavers, hooked harpoons.
- **Materials:** hides, blackened iron, horn, basalt, magma.
- **Motifs:** ram horns, iron bands with spikes, war paint in ember orange, totems.
- **VFX:** fire, magma cracks and drips, quake dust rings, embers (Ember Blood), crackling arcs on storm harpoons.

| Unit | Silhouette hook at 1× |
|---|---|
| Ironjaw | Horned half-helm, iron jaw guard, broad cleaver |
| Skullsplitter | Curled ram horns, two-handed cleaver, iron shoulder |
| Harpooner | Hooked harpoon with an ember head, rope coil |
| Storm Harpooner | Storm-iron harpoon crackling with arcs |
| Ash Shaman | Horned skull headdress, ember staff |
| Flame Seer | Burning headdress, magma brazier staff |
| War Mammoth | Woolly mammoth, iron-capped tusks, war howdah with two riders |
| Lava Golem | Basalt plates over a magma core |
| Wyvern Rider | Red-scaled wyvern hovering 12 px, rider with a harpoon lance |

### 6.5 Roadmap factions (GDD 7.8)

Mechanics are the GDD's and are not changed. Art direction:

| Faction | Rule it breaks | Silhouette key | Art the mechanic needs |
|---|---|---|---|
| Thornwild | Terrain | Antlers, root legs, thorned limbs; no metal | Briar slow-zone decals that read under units |
| Moonspire | Mana | Crescent staffs, pointed hoods, floating orbs | A shared mana bar; thin links between casters |
| Voidmaw | Sacrifice | Maws, tendrils, too many eyes | Dissolve-and-rise sacrifice effect |
| Cogwrights | Repair | Boxes, pistons, wheels, exhaust stacks | Overclocked and self-damaged building states |
| Silver Ledger | Economy | Tall collars, scale-balances, strongboxes | Debt UI, vault buildings |
| Glass Court | Information | Masks, faceted shards | A decoy version of every building |
| Frostwake | Time | Heavy furs, icicle crowns, glacial sleds | A lane-wide slow ripple (priority 2) |
| Starfallen | Campaign boss | Angular star-metal, halo rings, floating shards | A boss-scale Keep; Starfall at priority 1 |

### 6.6 Proposed factions (not approved content)

Each needs a design review, the budget check and a 45-55 % simulated win rate before it becomes content (GDD 7.8). Full cards: sheets 04-05.

| Faction | Proposed mechanic | Visual direction | Care points |
|---|---|---|---|
| **Jade Shogunate** | Formation Discipline: formations grant bonuses; breaking formation weakens them | Castle architecture with stone bases, white plaster and layered curved roofs; lamellar armour; Ashigaru Guard, Katana Vanguard, Yumi Archer, Onmyoji, Oni Crusher (2.2 H), Kitsune Adept, Shogun Champion | Build from historical construction (lamellar lacing, timber joinery, plaster walls), not from franchise imagery or stereotypes. Oni and kitsune are original designs. Name review with a cultural consultant before release |
| **Aetherion** | Ancient Attunement: bonuses grow with time on the battlefield | Pale carved stone grown around ancient trees, gold filigree, glaives and recurve bows; Elven Sentinel, Moon Archer, Arcane Dancer, Grove Oracle, Crystal Warden (2.6 H), Phoenix Knight | Built and ordered, never wild (Thornwild) |
| **Deepforge** | Masterwork: units and buildings bank upgrade potential | Mountain halls, carved blocks, bronze doors, runes; dwarves 0.80 H and very wide; Shieldthane, Forgeguard, Rune Gunner, Demolition Crew, Iron Behemoth (2.8 H), Siege Engineer | No steam or gauges (Cogwrights) |
| **Redmaw** | War Momentum: kills and pushes strengthen later waves | Hide yurts, bone fences, war drums, totem standards; orcs 1.20 H hunched forward; War Grunt, Cleaver, Beast Rider (boar), War Drummer, Bloodcaller, War Chief | No lava, no glowing magic (Brimhorn) |
| **Tideborn** | Tidal Cycle: high and low tide change movement, attack or defence | Coral and shell masonry, pearl domes, tridents; serpent tails; Tide Guard, Coil Spearman, Coral Archer, Siren, Abyssal Priest, Leviathan (3.6 H) | A slither cycle replaces walk: a new locomotion rig. Bright and ordered (not Voidmaw) |
| **Primal Conclave** | Elemental Resonance: compatible elements deployed together combine | Floating monoliths, cores in stone rings; Emberling (0.7 H), Stone Sentinel, Gale Wisp, Tide Elemental, Crystal Golem (2.8 H), Storm Titan (3.5 H) | Non-humanoid body plans (orb, shard cluster, vortex, fragments around a core); the highest VFX cost of any faction |
| **Sandveil** | Visibility and temporary mirages | Sandstone half-buried in dunes, turquoise inlay, djinn with smoke tails | Mirage units need a readable "not real" tell |
| **Beastclans** | Pack bonuses and hunting marks | Timber long-lodges with carved animal posts; four body plans (hyena, wolf, bear, great cat) with their own gaits | A civilisation with architecture and tools, not animal heads on humans |

### 6.7 Expansion priority

| Priority | Factions | Why |
|---|---|---|
| A | Tideborn, Deepforge, Primal Conclave, Jade Shogunate | The most visually distinct from the launch four, and each mechanic is new (tide state, banked upgrades, combinations, formations) |
| B | Aetherion, Redmaw | Strong, popular fantasies, but closer to existing factions; they need the separations in 5.3 |
| C | Sandveil, Beastclans | Long-term: their mechanics overlap Glass Court (information) and need new body plans |

The GDD's eight roadmap factions keep their own order; this table ranks only the proposals. For every proposed faction the eleven deliverables (concept sheet, palette, architecture, infantry, Elite, siege, hero concepts, signature VFX, gameplay identity, mechanic, estimate) are tracked in the register, section 7. **Production estimate per faction** (scaled from GDD 14.1's 7,100 PixelLab generations for the launch set, ×2.5 retries included): about 1,300-1,700 generations and 4-6 weeks of cleanup and animation for one person; Tideborn and Primal Conclave sit at the top of that range (new locomotion, heavy VFX).

---

## 7. Character design rules

### 7.1 Proportions by body type

| Body type | Height | Head height | Notes |
|---|---|---|---|
| Tiny (Boneling, Emberling) | 0.60-0.80 H | 1/3 of the body | Big heads read as small |
| Human infantry | 0.95-1.05 H (29-32 px) | 7-8 px (1/4) | Stylised, chunky |
| Human tall (heroes, Lich, Seraph) | 1.00-1.20 H | 7-9 px | Same head as infantry: height comes from the body |
| Human heavy | 1.10-1.30 H | 7-8 px | Wider shoulders (+20-40 %), not just taller |
| Mounted | 1.40-1.80 H | Rider's head 7-8 px | Horse about 1.7 wu long |
| Large beast, giant | 1.80-2.50 H | 1/6 of the body | |
| Golem | 2.50-3.50 H | 1/7 to 1/8 | A small head on a huge body is what reads as scale |

### 7.2 Weapons and gear

- Weapons are drawn 1.2-1.5× real size so they read at 1×. A sword is 11-14 px, a bow 15-18 px, a longbow taller than its archer.
- Reach weapons show their reach: the Pikeman's pike tip reaches 36 px (1.5 tiles, its sim range) in front of the anchor when levelled.
- No text, letters or asymmetric emblems on any sprite (they mirror). Faction emblems are symmetric.

### 7.3 Tier 2 and Veteran Contracts

- A Tier 2 unit keeps its Tier 1 skeleton and canvas, adds an armour overlay and a new palette, and gets its own attack (GDD 13.3). Exception: the **Rotbelly** is a new body (11.4).
- Goldbanner's Veteran Contract is an overlay only (6.3).

### 7.4 Heroes and Legends

- Heroes are human-sized (1.03-1.15 H; Legends up to 1.25 H). They stand out by:
  1. a unique silhouette element (tower shield, scythe, lantern staff, orbiting runes),
  2. more frames and a busier idle (6 frames, cloth and cape motion),
  3. a 1 px team-coloured ground ring under the feet (ellipse 21×8 px),
  4. a nameplate and health bar (UI layer),
  5. their class colour family (`palette_factions.json` hero_classes).
- Classes use neutral guild materials because heroes have no faction (GDD 8.1). Legends use their home faction's palette and regalia: Valen (Sunmarch, Brightshield), Sable (Marrowkin, Runebinder), Rook (Goldbanner, Galeblade), Borr (Brimhorn, Ironwall).
- A Legend shares its base class's VFX family and adds its own Legend signature (12.3).

### 7.5 Elites

Elites are sidegrades (GDD 7.6), so their tell is identity, not power: a distinct body plan or an Elite plume or pennant in the team slot, richer trim, and 8-frame attacks and deaths.

### 7.6 Raised and spawned units

- Raised units (Boneyard, Lich, Grave Call, Necropolis) play a 6-frame **rise** from the ground with the `raise` effect; their first 2 s show a faint cyan grave-light ring.
- Barracks spawns appear at the spawn point (8.0) with a 4-frame dust puff; the producing barracks plays its `spawn_pulse` loop once (flag snap).

### 7.7 Consistency across frames

Same proportions, face, gear, weapon, palette and outline in every frame of every animation. Feet stay on the floor row (11.5). A change of weapon or a missing limb between frames is a reject.

### 7.8 The builder (GDD v2.12)

The builder is the Architect on the field, the only unit the player controls (GDD 3.7). It cannot attack and cannot be targeted.

- **Body:** human, 1.0 H (30 px) on a 48×48 canvas. Neutral guild materials (leather apron, rolled plans, a mallet) with the team slot on its tabard and cap, like the heroes: one guild builder for every House (GDD 17 #6).
- **Tell:** it reads as a worker, never a fighter: no weapon, no armour, a tool in hand. A selection ring (UI layer) shows when it is selected.
- **Animations:** idle 4 (5 fps), walk 6 (10 fps), build 6 (10 fps, a loop of mallet strikes; repair uses the same loop with its own spark). No attack, hit or death.
- **Where:** only inside its own Keep premises (GDD 3.1, 10.2); Y-sorted with the units.

---

## 8. Realistic scale specification

### 8.1 Constants

- **1 world unit (wu) = 1 lane tile = 24 px at 1×** (v1.4; 16 px before). The simulation measures distance in tiles (milli-tiles internally), so art and sim share one unit: a 1.5-tile cleave radius is 36 px.
- **H = 30 px = 1.25 wu** (v1.4; 20 px before): the reference human infantry height, feet to crown, without helmet crests.
- If H is a 1.75 m person, 1 wu is about 1.4 m and the lane is about 84 m long. Buildings are compressed about 2× in height (14.4), as in most pixel strategy games; characters are not.

### 8.2 The five measurements

Every asset defines all five, in `art_specs.json` and later in its manifest:

| Measurement | Meaning | Example (Squire) |
|---|---|---|
| Canvas | The PNG frame size | 48×48 |
| Visible bounds | The artwork's box over all frames, outline included (spec body + 2 px) | 23×34 |
| World size | Body / 24, and height in H | 0.88×1.31 wu, 1.05 H |
| Footprint | Ground ellipse (units) or socket (structures), in wu or tiles. It is not collision: the sim has no unit size | 0.9×0.45 wu |
| Anchor | The canvas pixel that sits on the sim position, and the pixel density (always 1 px = 1/24 wu) | (24, 45) |

**The canvas never decides the size.** A hero on a 96×96 canvas is 34 px tall; a Bone Colossus on a 96×96 canvas is 84 px tall.

### 8.3 Height ranges

| Body type | Range (H) | Launch entities |
|---|---|---|
| Tiny | 0.60-0.80 | Boneling 0.75 |
| Human | 0.95-1.05 | Squire 1.05, Bowman, Lightbow, Acolyte 0.98, Dawn Priest 1.02, Bone Archer, Ghost Archer, Grave Witch 0.95, Sellsword, Crossbow, Hedge Mage, Ash Shaman 1.05, Longbow Captain 1.05, Banshee 1.05 |
| Human tall | 1.00-1.20 | Sun Seraph 1.10, Lich 1.20, Flame Seer 1.08, all 8 classes 1.03-1.12, Valen 1.15, Sable 1.10, Rook 1.05 |
| Human heavy | 1.10-1.30 | Sun Knight 1.15, Rotbelly 1.30, Pikeman 1.10, Ironjaw 1.12, Skullsplitter 1.20, Harpooner 1.10, Storm Harpooner 1.10, Borr 1.25 |
| Elite fighter | 1.15-1.45 | Knight Errant 1.20 |
| Mounted | 1.40-1.80 | Dawn Lancer 1.60 |
| Large beast | 1.80-2.50 | Stitch Giant 2.20, Wyvern Rider 1.90, War Mammoth 2.40 |
| Golem | 2.50-3.50 | Lava Golem 2.60, Bone Colossus 2.80 |
| Machine | sized by mechanism | Trebuchet 2.6 (arm 3.2 on the throw), Ram 1.4 high and 3 wu long |

`build_register.py` fails if an entity leaves its range.

### 8.4 Reviewed assets

| Asset | GDD 13.2 before v2.9 (16 px per tile) | This Bible (24 px per tile, v1.4) | Why |
|---|---|---|---|
| Boneling | 32×32 | 48×48, 23 px (0.75 H) | Small, hunched; the canvas leaves room for the rise |
| Squire | 32×32, ~20 px | 48×48, 32 px | The reference human |
| Sun Knight | 32×32 | 48×48, 38 px with crest (1.15 H) | Heavier plate on the Squire skeleton |
| Dawn Lancer | 32×32 | **72×72**, 60×48 px | A horse is 40 px long; a couched lance adds 20 px |
| Bone Colossus | 48×48 | **96×96**, 84 px (2.8 H) | Must tower; 72×72 caps it at 68 px |
| Stitch Giant | 32×32 | **96×96**, 66 px (2.2 H) | "Enormous undead creature" |
| Lava Golem | 48×48 | **96×96**, 78 px (2.6 H) | Must tower |
| War Mammoth | 32×32 | **144×144**, 90×72 px | Shoulder about 1.9 H, close to a real mammoth; 3.6 wu long |
| Wyvern Rider | 32×32 | **96×96**, 66×57 px | A wyvern with a rider cannot fit 48 px |
| Trebuchet | 32×32 | **144×144**, 84×78 px, arm to 96 px | A long mechanical siege structure |
| Ram | 32×32 | **96×96**, 72×42 px | A horizontal assault machine 3 wu long |

Sheets 06-09 show every launch entity against the same grid.

### 8.5 Heroes are not twice as tall

GDD 13.2 and the reference pack's golden chart say heroes are "about 38 px (2× troop height)". This Bible replaces that with **1.03-1.15 H (32-35 px; 21-23 px before v1.4) for classes, up to 1.25 H for Legends**, as the brief requires. The square hero canvas stays (64×64 in GDD v2.2, 96×96 at the v1.4 detail), now as room for weapons, capes and skill poses rather than for a bigger body. Approved 2026-10-31; GDD 13.2 updated (v2.9).

### 8.6 Why not keep 2× heroes

At 2× a hero is 60 px among 30 px troops: it reads as a giant, collides with the golem tier (78-84 px), and makes every Legend look like a boss. With human-sized heroes, the hierarchy in 1.3 is carried by motion, silhouette and markers, and the giants keep their meaning.

### 8.7 Sim facts that shape scale

- Units are points: `core/unit.gd` stores `x` only. Melee range is 0.8-1.2 tiles centre to centre. A body longer than twice its reach would overlap its target, so long bodies use a **front anchor** (10.4).
- Only the Keep, towers, spawn point and Gate have positions (`balance.json` match). Barracks, Mints, the Shrine and the Elite Hall do not, so the base layout is a view decision (10.2).
- Supply is not size: a Bone Colossus is 2 Supply and 2.8 H; a Rotbelly is 1 Supply and 1.3 H.

### 8.8 Approval gate

The scale spec on sheets 06-09 was approved on 2026-10-31 (Appendix B #1-#3). The check at 1080p on PC happens with the golden sample; no mass production starts before the golden sample passes review. Changes go into `art_specs.json`, and the sheets are rebuilt.

**v1.4 migration (done 2026-11-01):** `art_specs.json` 1.1.0 (`px_per_wu` 24, `human_h_px` 30, logical view 960×540; every canvas, body and anchor ×1.5; the builder; a destroyed state on every structure but the Banner; no Gate Hold or Release). `tools/art/artlib.py` reads the density from it, so no art tool hard-codes it; the register, the reference sheets and the art lab (960×540) are rebuilt, and `project.godot`'s viewport is 960×540. The seven golden masters are not upscaled (2.1): they stay at 16 px per tile with status `generated`, their manifests state `px_per_wu` 16 and `regenerate`, and `build_register.py` and `check_sprites.py` list them as to regenerate instead of failing. The art lab shows their blockouts until they are generated again at 24 px per tile.

---

## 9. Sprite canvas dimensions

At 24 px per tile (v1.4). Every unit and building canvas is at least 48 px and at most 256 px (2.1).

| Asset | Canvas | Visible size | Notes |
|---|---|---|---|
| Standard troops, Tier 2 | 48×48 | 23-41 px tall | Pikeman 72×72 (reach) |
| The builder (GDD v2.12) | 48×48 | 30 px | 7.8 |
| Rotbelly | 72×72 | 30×39 | New body, death burst |
| Humanoid Elites, cavalry | 72×72 | 33-51 px | Knight Errant, Longbow Captain, Banshee, Sun Seraph, Dawn Lancer |
| Large Elites, flyer | 96×96 | 57-84 px | Lava Golem, Bone Colossus, Wyvern Rider |
| Siege | 96×96 | Ram, Stitch Giant | |
| Large siege | 144×144 | Trebuchet, War Mammoth | Fits PixelLab's full frame count (21.4) |
| Heroes, Legends | 96×96 | 32-42 px | Room for weapons and skill poses |
| Barracks (T1, T2), workshop, Sanctum, Mint | 72×72 | 60-69 × 60-66 | 2×2-tile socket; art rises above it |
| Tower | 48×96 | 42×87 | 2×2 socket |
| Shrine | 96×120 | 90×114 | 3×3 socket |
| Elite Hall | 96×96 | 90×90 | 3×3 socket |
| Keep | 192×192 | 168×180 (6 H) | 4×4 footprint; the largest asset (the ceiling is 256) |
| Gate | 72×168 (3 pieces) | 60×162 | Spans the 4-tile path (14.6) |
| Banner | 48×96 | 30×90 | |
| Lane tiles | 24×24 | | |
| Icons | 24×24, 48×48 | | |
| Portraits | 96×96 (match HUD), 144×144 (roster, Legends) | | |
| Projectiles | 12×12 to 24×12 | | Boulder 12×12 plus its own shadow |
| Status icons | 11×11 | | Blunder icons 13×13 |

Rules: the smallest canvas that holds the artwork and every frame of its animation, with the 3-row floor margin; no stretching to fit; never upscale.

---

## 10. World-space measurements

### 10.1 The lane

| Element | Position (tiles from own end) | px at 1× (24 px per tile) |
|---|---|---|
| Lane length | 60 | 1,440 |
| Keep (sim) | 1.5 | 36 |
| Spawn point, tower 1 | 8.0 | 192 |
| Towers 2, 3 | 8.6, 9.2 | 206, 221 |
| Gate | 10.0 | 240 |
| Home Ground | 10-12 | 240-288 |
| Banner ring | 26-34 | 624-816 |
| Enemy mirror | 60 − x | |
| Path depth (view only) | 4 tiles | 96 px |
| Keep premises (the builder's area, GDD 3.1) | −6 to 10 | −144 to 240 |

### 10.2 Base layout (sheet 09; Castle Fight dressing, v1.4)

- The view adds 6 tiles of base behind the Keep (tiles −6 to 0, view only; the minimap shows them).
- 14 build sockets of 2×2 tiles in two 3-column grids above and below the path (rows at 2.0, 4.25, 6.5 and 14.0, 16.25, 18.5 tiles from the top of the view).
- 2 Mint sockets (2×2) in the last cells of those grids; Shrine (3×3) and Elite Hall (3×3) behind the Keep.
- Towers on the path edges at their sim x: 8.0 (upper edge), 8.6 (lower edge), 9.2 (upper, one row back).
- The reference pack's 640×360 wireframe draws the base about 25 tiles long; the sim's base is 10 tiles; this layout is the correction.
- **Castle Fight dressing** (Appendix B #23, approved): each build grid, and the Shrine and Elite Hall sockets, sit inside a low fence, hedge or kerb in the faction's material, with the faction ground inside. Cobbles on the path from tile −6 to Home Ground (12), packed earth in the field. The Banner ring is the centre landmark, with a fountain or grove above it and a garden or statues below, off the path. Whole lane: `docs/art/proposals/owner-brief-2026-11-01/lane_map.png`.
- **Keep premises:** tiles −6 to 10 with both plots. The builder never leaves them (GDD 3.1, 3.7).
- **Simulation positions (GDD v2.12):** every unit can now attack every building, so the sockets get simulation positions; this grid is the proposal for them (GDD 3.1, 17 #9).

### 10.3 Conversions

- px = tiles × 24; tiles = sim milli-tiles / 1000.
- Area effects are drawn as ellipses: horizontal radius = data radius × 24 px, vertical radius = half that (the path depth is foreshortened). Iron Sweep's 1.5-tile cleave is a 72×36 px ellipse.

### 10.4 Anchors and contact

- Default anchor: (canvas width / 2, canvas height − 3). The lowest pixel, the outline under the feet, is on row height − 4; the anchor is the bottom edge of that row. Rows height − 3 to height − 1 are the floor margin.
- **Front anchor:** when half a unit's visible length is more than its melee reach in px, the anchor moves to its front contact point, so the strike lands where the sim says. War Mammoth (anchor 87, 141: tusks 27 px ahead), Ram (60, 93: ram head 21 px ahead), Bone Colossus and Lava Golem (66, 93: fists 18-20 px ahead), Dawn Lancer (51, 69: lance tip 20 px ahead). The body trails behind, over its own allies. `draw_cx` in the spec is the body centre; the shadow and the selection box centre there, not on the anchor. `build_register.py` fails any melee unit that breaks this rule.
- **Melee overlap:** troops at 0.8 tiles (19 px between anchors) overlap by about 2-4 px when they share a depth slot (1-3 px measured at 16 px per tile in the art lab, Appendix C). Accepted: it reads as a clash, and in a match units spread over 9 depth slots.
- Ranged units and small units keep the centre anchor.

### 10.5 Depth slots (view only)

The view spreads units over the path depth: 9 slots, 10 px apart, chosen by a hash of the unit's id. The view never draws from the simulation's random generator (`core/rng.gd`), so rendering cannot change a match.

### 10.6 Footprints

Units: the ground ellipse in `art_specs.json` (shadow, Y-sort spread, selection). Structures: the socket in tiles. Neither is collision.

---

## 11. Animation standards

### 11.1 Baseline

| Group | Idle | Walk | Attack | Hit | Death | Other |
|---|---|---|---|---|---|---|
| Standard troops, Tier 2 | 4 | 6 | 6 | shader (11.7 A) | 6 | Rise 6 (raised units) |
| Elites | 4 | 6 | 8 | 3 | 8 | Signature 8 where the unit has one (Sun Seraph heal, Banshee wail) |
| Large Elites, siege | 4 | 6 | 8 | 2-3 | 8 | |
| Heroes | 6 | 8 | 8 | 4 | 8 | Cast 8, signature 12, deploy 6, retreat (walk, facing home) |
| Legends | 6 | 8 | 8 | 4 | 8 | Cast 8, signature 12, Legend signature 16, deploy 6 |
| The builder (GDD v2.12) | 4 | 6 | – | – | – | Build 6 (a loop; repair uses it) |
| Structures | idle loop 4-6 | | Tower and Keep attack 4-6 | | | Construct, 100 %, 50 %, 25 %, destroyed (14.5) |

Frame counts may differ where the action needs it; timing need not be uniform. Exact values per profile are in `art_specs.json`; sheet 10 shows the timing bars.

### 11.2 Frame rates

Idle 5-6 fps, walk 8-10, attack 10-12, hit 12-15, death 9-10, cast and signature 12. The render runs at 60 fps; the sim at 20 Hz.

### 11.3 Sync with the simulation

- **Attack:** the sim applies damage instantly at the attack time (`core/unit.gd` `t_atk`; there are no projectiles in the sim). The view reads the attack timer and starts the wind-up early, so the impact frame lands on the sim's hit. Ranged projectiles are cosmetic: they leave on the release frame and arrive on the hit.
- If the timer cannot be read ahead (a skill that triggers on an event), the view plays from the impact frame and shows the anticipation as a 2-frame smear; the visible lag stays under 100 ms.
- **Interval:** an attack animation fills at most 80 % of the current attack interval. Under attack-speed buffs (War Forge, Charged Air, Twin Fangs, Frenzied, Swift Hourglass) the view plays it up to 1.5× faster, then drops follow-through frames.
- **Walk:** playback rate = sim speed (tiles/s) × 24 / stride_px × frames, so feet never slide. `stride_px` is in the manifest.
- **Stuns and slows:** a stunned unit holds its hit frame 1 with the stun icon; a slowed unit's walk plays at the slowed speed.
- **Proposed (Appendix B #17):** a view-only hit-stop of 2-3 frames on contact, absorbed by the 20 % of the interval the attack leaves free; the sim never pauses.

### 11.4 Tier 2 derivation and the Rotbelly exception

Tier 2 animations are edits of the Tier 1 frames (overlay plus palette) with a new attack. The Rotbelly does not share the Boneling's body: the Bone Pit's upgrade produces a bloated heavy corpse (1.3 H) with its own skeleton, 48×48 canvas and an 8-frame death that sets up its death burst.

### 11.5 Quality rules

- The outline under the feet on the floor row (height − 4) in every grounded frame; body drift at most 1 px between consecutive frames of a loop (GDD 14.1 allowed 2 px off the pivot; this is stricter).
- Same face, gear, weapon, palette and outline in every frame.
- Loops loop: the last frame leads into the first.
- Hovering units (Ghost Archer, Lich, Banshee, Sun Seraph, Wyvern) bob 1-2 px on the idle and keep their ground shadow fixed.

### 11.6 Transitions and mirroring

- Idle ↔ walk on any frame; walk → attack at the next contact frame; any → death immediately; cast and signature lock movement for their frames; hit interrupts idle and walk only.
- The enemy side mirrors with a parent `Node2D` whose `scale.x = -1` sits at the anchor. `Sprite2D.flip_h` mirrors around the texture centre and would break front anchors.
- Check every mirrored animation for weapon hand swaps (accepted), asymmetric emblems (not allowed) and effects that must keep their direction (projectiles are spawned in world space, not mirrored sprites).

### 11.7 Cost-saving options (owner decision, Appendix B #4)

| Option | Saves | Cost |
|---|---|---|
| A. Troop hits as a shader (2-frame white flash and 1-2 px recoil) instead of 3 drawn frames | 22 animations (66 frames: 21 troops and Tier 2 units plus the Rotbelly) | Less expressive hits on troops (Elites and heroes keep drawn hits). **Approved 2026-10-31 (GDD v2.9)** |
| B. Tier 2 from Tier 1 edits (already GDD 13.3) | About 60 % of Tier 2 cost | None |
| C. Heroes share one walk and hit base per build (light, medium, heavy) with class overlays | About 30 % of hero locomotion | Less individual movement; signatures stay unique |

The register counts option A (approved) and the full baseline otherwise.

---

## 12. Hero skill animation standards

### 12.1 What every skill gets

`build_register.py` reads each skill's effect, trigger and target types in `data/skills.json` and lists the VFX components it needs (register section 3). Rules:

- **Signature:** a dedicated 12-frame body animation (wind-up 4, action 4, recover 4) plus its full VFX set.
- **Ascended:** changes the signature's numbers, so it changes the signature's VFX (more targets = more arcs, more radius = a larger ring, a new effect = a new component). No new body animation.
- **Pool skills:** procs on hit or kill get a 2-3 frame overlay on the attack (no new body animation); cooldown actives get the class's 8-frame cast; flat-number passives get no visual.
- **Passives with a state** show it: Shelter (Ironwall) draws a faint 2-tile ally ring only while allies stand in it; Unseen (Nightfang) gives a 1 px shimmer when a tower skips it.

### 12.2 Class identities

Numbers from `data/skills.json`; sizes at 1 tile = 24 px; VFX families from `palette_vfx.json`; sheet 11 shows them.

| Class | Body language | Signature presentation | Ascended changes |
|---|---|---|---|
| Ironwall | Planted, heavy, shield forward | **Iron Sweep** (every 10 s, 60 to up to 4 within 1.5 tiles): 4-frame wind-up with the greatsword drawn back, heavy crescent arc 72×36 px, amber sparks, ground scuff; Brace shows a 4 s steel shimmer | Iron Storm: arc 96×48, 6 hits; Iron Verdict: the arc turns crimson-edged on heroes |
| Brightshield | Upright, shield held high | **Challenge** (every 15 s, taunt within 3 tiles for 3 s): shield flare, a gold ring 144×72 px, red ! over each taunted enemy with a 6-frame line to the hero | Sun Duel: a gold line to one enemy hero within 6 tiles; Wide Call: ring 240×120 |
| Nightfang | Crouched, always moving | **Shadow Leap** (every 6 s, to the lowest-HP Light or Unarmored enemy within range + 2): smoke puff, 2 dithered afterimages on the arc, landing puff, crosshair mark on the target | Twin Fangs: violet speed lines for 4 s; Deep Leap: longer arc |
| Galeblade | Light on the feet, sash flowing | **Gale Flurry** (every 8 s, 3 strikes at +15 %): 3 wind crescents in 6 frames, white-teal streaks | Whirlwind: a 360° spin ring 48×24; Cutting Wind: wider, brighter crescents |
| Lightmender | Calm, lantern raised | **Mending Light** (every 2.5 s, heal 70 within 5 tiles): warm beam hand to target, rising plus-motes, a gold ring at the target's feet | Bright Ring: 2 beams; Deep Mend: a brighter core on targets below 30 % HP |
| Runebinder | Precise, runes orbiting | **Rune Chain** (every 4 s, cycles Fire AoE 40 within 1.5 / Frost slow 30 % within 1 / Star 80 Astral): the orbiting rune for the next step glows; triangle fire burst, diamond ice spray with a frost decal, circle-star astral bolt | Rune Storm: a faster orbit; True Name: the Star bolt splits in two |
| Gravecutter | Patient, then sudden | **Final Cut** (every 8 s, leap within 4 tiles, 200 %, execute below 15 %, a kill resets it): scythe wind-up, leap with a bone-white trail, black-red crescent, a bone-white flash and blood flecks on an execute; a reset shows a 2-frame ready flash on the scythe | Reaping Arc: a double crescent on 2 targets; Soul Toll: a cyan soul rising to the hero on each kill |
| Stormwright | Arms raised, sparks in the hair | **Chain Storm** (every 14 s, 3 s channel, 6 pulses, chains to 5 enemies): a lightning crown above the hero for the channel, a jagged 2-3 px bolt per pulse branching at each jump, impact sparks; Charged Air afterwards gives 4 s of sparks on the hands | Thunderhead: 7 jumps; Static Field: a blue slow ring under each target |

### 12.3 Legend signatures (GDD 8.10)

| Legend | Signature | Presentation |
|---|---|---|
| Valen the Bright | **Sunrise:** once per match, brings back all fallen allied heroes at 30 % HP | 16-frame raised-shield pose; a sun disc rises behind Valen; a gold column at each returning hero |
| Sable, the Pale Queen | **Grave Call:** every 45 s, raises 1 Boneling beside her | 12-frame gesture with bone tablets; cracked-ground decal and the Boneling rise |
| Captain Rook | **Pay Day:** 50 % more gold from enemy hero takedowns | On a takedown, a coin flip in Rook's hand and a gold +gold popup |
| Borr Ashfist | **Mountain's Wrath:** below 30 % HP, a fire nova deals 60 within 3 tiles, once per life | 16-frame roar, ground cracks, a magma nova 144×72 px |

### 12.4 Relics and temperaments

Relics with visible effects use shared components: Ember Fang (burn ticks), Thorn Mail (reflect spark), Dawnstar Locket (shield), Lucky Coin (a coin at the return), Moon Shield Edict (block flash). Every temperament blunder shows its 13×13 icon over the hero (GDD 6.4).

---

## 13. VFX standards

### 13.1 Component library

Effects are built from reusable components, tinted by a family ramp:

| Component | Frames | Size | Used by |
|---|---|---|---|
| hit spark (per attack type) | 2-4 | 8×8 to 14×14 | Every attack (blade, pierce, arcane, siege, astral) |
| projectile | loop 2 | 12×5 to 18×5 | Arrows, bolts, harpoons, arcane bolts |
| impact | 4-6 | 12-36 px | Skill and siege hits |
| area ring | 6 | data radius (10.3) | Cleaves, splashes, taunts, novas |
| cleave arc | 4 | radius × 24 | Melee splash (Ironjaw, Skullsplitter, Colossus, Golem) |
| aoe burst | 5 | radius × 24 | Ranged splash (Hedge Mage, Ash Shaman, Flame Seer, Banshee) |
| death burst | 6 | radius × 24 | Rotbelly, Bone Colossus, Lava Golem |
| heal pulse | 6 | 18×18 | Healers, Sun Altar |
| shield | loop 4 | sprite outline + 1 px | Shields, Moon Shield |
| leap trail | 4 | path | Shadow Leap, Final Cut |
| chain beam | 2 per jump | 2-3 px line | Chain Storm, storm harpoons |
| channel loop | loop 4 | 24×15 above the head | Chain Storm |
| rune cycle | loop 6 | 3 orbiting glyphs | Rune Chain |
| status icon | loop 2-4 | 11×11 | 13.4 |
| raise | 6 | 24×12 decal + rise | Boneyard, Lich, Grave Call |
| revive column | 8 | 18×60 | Rebirth, Sunrise |
| resource popup | 8 | text plus icon | Bounties, Soul Toll, Pay Day |
| siege boulder, siege slam | 6 | 24-48 px | Trebuchet, Ram, Stitch Giant, War Mammoth |
| ground decal | 1 (fades in 4) | up to 72×36 | Cracks, scorch, frost, briar |

### 13.2 From data to components

| Data type (`data/README.md`) | Component |
|---|---|
| damage | impact |
| dot (bleed, burn, poison) | DoT ticks and status icon |
| heal | heal pulse |
| shield | shield |
| stun, slow, taunt, mark | status icon (taunt also a line to the taunter) |
| leap | leap trail |
| execute | execute impact |
| reset_cooldown | ready flash |
| channel | channel loop |
| cycle | rune cycle |
| revive, fallen_ally_hero | revive column |
| raise | raise |
| aura | aura ring (only while it affects someone) |
| buff, debuff | buff flash, debuff icon |
| gain | resource popup |
| enemies_in_radius, allies_in_radius | area ring |
| chain | chain beam |
| nearest_enemy_hero | target line |
| modifier, modify_skill, heal_scaling | none (a variant of an existing effect) |

### 13.3 Families

Every effect belongs to one family in `palette_vfx.json` (ramp, motif, priority). The launch set has 33 families: 20 faction and shared families, 11 class families, plus Wrathfall and Breach. **No generic explosion:** each family has its own impact shape (sun star, bone fan, coin burst, magma crack, spectral wisp). Sheet 12 shows the faction families with the unit specials that trigger them.

### 13.4 Status indicators

11×11 icons above the health bar, at most 3 per unit (4 on heroes), in a fixed order: crowd control (stun, taunt), damage over time (Rot, bleed, burn, poison), buffs (shield, mark, Banner, Cheer, Iron Chant). Ramps and shapes are in `palette_vfx.json` `status_indicators`.

### 13.5 Timing

- Start: on the sim event (or the wind-up for predicted attacks, 11.3). End: a clear last frame. On the effects layer the end may be an alpha fade (13.6); on a sprite or a body shader, a fade by dither or frame thinning.
- Lifetimes: hit sparks 2-4 frames; impacts 4-6; signature effects at most 1.2 s; persistent effects (auras, Rot, shields) only while the state lasts.
- Area effects use the data radius exactly (10.3).

### 13.6 The effects layer

**Approved 2026-10-31** (Appendix B #16 and #18, GDD v2.11; decided by Claude at the owner's request). Until then in-world effects were opaque palette pixels with glow drawn from the ramp.

- **Sprites stay opaque.** Unit and building sprites are palette art with 1-bit alpha and the team codes (22.1). Effects drawn on a body (frozen, poisoned, blessed) are shaders, like the troop hit (11.7 A), not baked sheets.
- **Effects get their own layer.** In-world effects draw on their own canvas layer above the lane, where they may use alpha fades, additive light and particles. Each effect is two sheets: a colour sheet on its family ramp (`palette_vfx.json`), checked like a sprite, and an additive light sheet. Only the light and the fades leave the palette on screen (4.6).
- **Limits.** The caps and degradation in 23.3 stay. Troop-level effects (priority 4) get light on the impact frame only, with no light pools. 2D lights only on priority 1-3 effects and on the Keep and Shrine, never per unit (GDD 12.6). No generic explosion (13.3).
- **Resolution.** The layer uses the art's 960×540 grid like everything else. If Appendix B #15 (native-resolution rendering) is approved, it draws at the screen's resolution.
- **Gate.** Overdraw and frame time with 360 units are profiled on the minimum-spec desktop (GDD 12.6) before the 23.3 caps are final for translucent effects (AUDIT R11).
- **Authoring.** pixelfx, under the rules in 21.1.

---

## 14. Building standards

### 14.1 What every faction defines

Primary and secondary material, roof, windows, doors, foundations, banners, emblems, motifs, lighting, damage character:

| | Sunmarch | Marrowkin | Goldbanner | Brimhorn |
|---|---|---|---|---|
| Primary | Pale dressed stone | Cold crypt stone | Timber frame | Rough basalt blocks |
| Secondary | Gilded bronze fittings | Bone lattice, ribs | Canvas pavilions | Blackened iron bands, spikes |
| Roof | Navy slate, tall pitched, spires | Flat mausoleum cornices, broken slate | Striped crimson and cream canvas | Hide over stone, horned gables |
| Windows | Tall arched, warm light | Narrow slits, cyan glow | Shuttered squares, lamplight | Forge mouths, orange glow |
| Doors | Square with a sun lintel | Pointed arch | Tent flaps, wide yard gates | Low, iron-bound |
| Foundations | Plinths, steps | Cracked plinths, tomb slabs | Stakes, crates | Raw rock, magma seams |
| Banners | Tall narrow ivory with a gold sun | Tattered burgundy shrouds | Company pennants, striped | Hide standards with horns |
| Motif | Sun disc, lantern cage | Skull keystone, ribcage | Coin, seal, stripes | Ram horn, totem |
| Damage | Clean breaks, fallen masonry | Crumbling, bones spill out | Torn canvas, splintered timber | Cracks glow, magma leaks |

Sheet 13 shows each faction's full set as blockouts.

### 14.2 Silhouette by function

Inside a faction, each building kind has its own hook, and a Tier 2 building adds one visible element:

| Kind | Hook |
|---|---|
| Infantry barracks | A wide hall with weapon racks; Tier 2 adds a banner tower |
| Archer barracks | A long hall with target butts; Tier 2 adds a gallery |
| Caster barracks | A small sanctuary (chapel, crypt, tent, ash tent); Tier 2 adds a spire or brazier |
| Siege workshop | A yard with the engine's arm or head showing over the wall |
| Tower | Tall and narrow, with its attack origin at the top |
| Sanctum | An open-air monument (altar, standing stone, paymaster's table, totem) |
| Shrine | The tallest structure after the Keep |
| Elite Hall | A walled compound with its Elite's sign (stable, roost, pit) |
| Mint | A small treasury with a coin sign |

### 14.3 Footprint and art

The socket is the footprint (2×2, 3×3, Keep 4×4). Art may rise above the socket and overhang it by up to half a tile to the sides; Y-sorting by the socket's bottom edge keeps units correct in front of and behind it. Attack origins (towers, Keep) are in the specs.

### 14.4 Proportions

Buildings are compressed in height about 2× compared to characters: a barracks is 2.1 H, a tower 2.9 H, the Shrine 3.8 H, the Keep 6 H. Doors stay 1.1-1.3 H tall, so a door always fits a soldier.

### 14.5 States

Construct (scaffold over the lower half), 100 %, 50 % (cracks, a missing roof section, smoke), 25 % (holes, fire, falling debris), destroyed (rubble) for every structure: since GDD v2.12 every unit can destroy everything the player built in its base, as well as the Gate and the Keep. The rubble shows the faction's damage character (14.1); a destroyed socket can be built again, so the rubble clears when the builder starts a new construction. Damage is physical, never a colour change. Fire and smoke are pooled effect loops on top, at priority 5 (23.3).

### 14.6 The Gate

The Gate spans the 4-tile path at tile 10. It is three Y-sorted pieces (north tower, portcullis, south tower) in a 72×168 canvas, so units walk between them. The portcullis stays raised for its own units: GDD v2.12 removed Hold and Release, so it needs no animation (`art_specs.json` lists none). A destroyed Gate stays down (GDD 3.9).

### 14.7 The Keep

192×192, 6 H tall. Idle loop of flags and lights; a 6-frame attack (the Astral shot leaves from the top, attack origin (96, 39)); a Breach loop while the Breach lasts (wards shattered, outline flashing).

---

## 15. Siege standards

| Engine | Faction | Body | Motion | Attack | Impact |
|---|---|---|---|---|---|
| Trebuchet | Sunmarch | Wheeled counterweight frame 2.6 H, arm to 3.2 H, 2 crew | Slow roll (1.2 tiles/s), wheels turn | 8 frames: arm swing, sling release on frame 5 | Boulder arc with its own shadow, `siege_boulder` dust and rubble |
| Ram | Goldbanner | Roofed ram 72×42 px, crew legs below | Crew legs cycle, the roof sways 1 px | 8 frames: the ram head swings back and strikes | `siege_slam`, structure shakes 1 px |
| Stitch Giant | Marrowkin | Stitched giant 2.2 H with a tombstone maul | Heavy lurch | Overhead maul slam | `siege_slam` plus bone shards |
| War Mammoth | Brimhorn | Mammoth 2.4 H, howdah with 2 riders | Heavy four-leg walk; trunk swing | Tusk thrust and stomp | `siege_slam` plus `quake` ring |

Rules:
- Siege reads as siege: wood, iron, crew or a creature hauling a weapon, never a troop with a bigger sword.
- "Targets structures first" (Trebuchet) needs no visual; the impact on a structure always shows the structure's own debris colour.
- Siege engines do not flinch: their hit is a 1 px shake and a 2-frame flash.
- Siege units are 2 Supply (GDD 3.6); their visual weight is the reason, not the cause.

---

## 16. Environment standards

### 16.1 The Conclave arena

| Zone | Where | Ground |
|---|---|---|
| Path | Lane centre, 4 tiles deep | Packed earth: rose-grey #755C5D with #583A2F and khaki pebbles |
| Verge | Between path and base edges | Trampled turf and dust: olive #716854 |
| Banner ring | Tiles 26-34, on the path | Worn stone circle: #7B7E85 slabs, bone sand in the joints |
| Faction base | Tiles −6 to 10 and the mirror, inside fenced plots (10.2) | Sunmarch flagstones, Marrowkin crypt stone, Goldbanner trampled straw, Brimhorn basalt with ember cracks |
| Fences and road | Around each build grid; cobbles from tile −6 to 12 | A low fence, hedge or kerb in the faction's material; grey cobbles inside the value band (16.3) |
| Centre landmark | Above and below the Banner ring, off the path | A Conclave fountain or grove above, a garden or statues below |
| Stands | Top and bottom screen edges, under the UI strips | Static crowd silhouettes, Conclave banners; never over the playfield |

### 16.2 Tiles

24×24 tiles (16×16 before v1.4), 3 variants per ground plus edges and corners (a 16-tile edge set per pair of grounds). Detail is placed on purpose (2.4). Sheet 14 shows the zones and a lane strip.

### 16.3 Value bands

The ground is the quietest thing on screen:
- Ground mid tones stay between 0.08 and 0.15 relative luminance (path #755C5D 0.12, verge #716854 0.14).
- The unit outline keeps 2.5:1 contrast or more against every ground mid tone (path 2.9:1, verge 2.55:1).
- Unit top planes use the light end of their ramps (0.5-1.0 luminance), so bodies separate from the ground by value as well as by outline.
- No saturated colour on the ground except faction accents in the bases (Brimhorn ember cracks).

### 16.4 Props

About 20 at launch (GDD 13.4): braziers, Conclave banners, weapon racks, rubble, broken carts, faction markers; plus the Castle Fight dressing: plot fences and posts per faction, the centre fountain, garden and statues (10.2). At most one prop per 3 tiles on the verge; none on the path. Props never hide a unit's feet.

### 16.5 Battle debris

Decals for scorch, cracks, frost and blood: at most 64 per lane, the oldest fading first (4-frame dither). Blood is small, dark (#70001E) and fades in 10 s.

### 16.6 Shadows

Each unit and building has a solid ground ellipse in the zone's shadow colour (path #583A2F, verge #3C471B, Sunmarch #252B34, Marrowkin #302355, Goldbanner #3C471B, Brimhorn #311E22). It is a separate sprite under the unit, so it Y-sorts with the ground and stays palette-pure. Hovering units keep the ellipse on the ground.

### 16.7 Atmosphere

No fog or haze over the lane. Ambient dust motes, embers in the Brimhorn base and spectral wisps in the Marrowkin base are priority 5 and drop first under load.

---

## 17. UI standards

### 17.1 Principles

- The UI belongs to the same world: dark navy panels, 1 px frames, gold for focus and value, restrained medieval ornament (corner rivets, a single rule line), never mobile-style gloss or bevels.
- Readability first: the smallest text is 14 px at 1920×1080 (GDD 12.2); body text meets 4.5:1 contrast (checked in `palette_ui.json`).
- Desktop, mouse and keyboard (GDD v2.12). Gamepad comes with the Deck port, so every screen still gets a focus order now; the focus ring is the gold token.

### 17.2 Rendering

UI frames, icons and portraits are pixel art drawn at 1× and scaled by the world's integer factor (×2 at 1080p, ×4 at 4K). Text renders at native resolution with a licensed pixel font (none chosen yet; requirements in `palette_ui.json`).

### 17.3 Match HUD layout (sheet 15)

| Region | Content |
|---|---|
| Top strip | Minimap: the whole lane, unit dots, Gate and Keep HP, the Banner |
| Top centre | The Banner holder, the timer (overtime from 10:00), Siege Bell and Final Charge state |
| Top left | Gold, Favor, Supply |
| Bottom left | Hero portraits (2-3), HP, return timer, buyout price |
| Bottom centre | Build bar (the builder's orders), repair, Crowd Boons, Wrathfall |
| Bottom right | Selection: the builder and its queue, a building, or a unit (inspect only) |
| Side strip | Combat log, collapsible |

Wider or taller screens (GDD 12.2) give the battlefield the extra width or rows; the HUD keeps its 960×540 positions anchored to the edges.

### 17.4 Screens

Main menu, company management, recruitment and market, hero roster, hero portraits, skill tree, relics, Edicts draft, faction selection, match HUD, building selection, unit inspection, combat log, victory and defeat, settings, codex, campaign season map. Each screen uses the same panel kit (9-slice frame, header bar, list row, card, button states: normal, hover, focus, pressed, disabled) and the rarity colours (common frost white, rare sky blue, mythic magenta).

### 17.5 Icons and portraits

Icons 24×24 (HUD, status) and 48×48 (menus, skill tree). One silhouette per icon, outline #101E39, at most 6 colours. Portraits 96×96 in the match HUD and 144×144 in the roster; heroes are factionless, so portraits use guild colours and the class colour.

### 17.6 Accessibility

Colour-vision team option (4.4); a setting to reduce screen shake and flashes; HP bars also show segment ticks; team identity never relies on colour alone.

---

## 18. Godot integration

### 18.1 Verified project settings (`project.godot`)

Godot 4.7.2, GL Compatibility renderer; viewport 960×540 (640×360 before v1.4, changed with the spec migration, 8.8); stretch mode `viewport`; scale mode `integer`; window override 1920×1080; default canvas texture filter 0 (nearest). These are right and stay. **Proposed (Appendix B #15):** stretch mode `canvas_items` instead of `viewport`, so the world draws at the screen's resolution while the art keeps its integer scale.

### 18.2 What the view must add

- Wider and taller screens: widen the view at startup to fill the screen at the integer scale (GDD 12.2: 2560×1440 → 1280×720 at ×2). Not built yet.
- The view layer itself: `view/` does not exist. Rendering reads the sim state and never writes to it (core/README.md).

### 18.3 The team shader (proposed, prototype in Phase 3)

```glsl
shader_type canvas_item;
// palette_lut.png: row 0 master, row 1 team A, row 2 team B (filter nearest, no mipmaps)
uniform sampler2D team_lut : filter_nearest;
uniform int team = 1;
uniform float flash = 0.0; // hit flash, 0 or 1

void fragment() {
    vec4 c = texture(TEXTURE, UV);
    int a = int(round(c.a * 255.0));
    if (a >= 252 && a <= 254) {
        c = vec4(texelFetch(team_lut, ivec2(a - 252, team), 0).rgb, 1.0);
    }
    COLOR = vec4(mix(c.rgb, vec3(1.0), flash), c.a);
}
```

Import every sprite as **Lossless**, mipmaps off, filter nearest. Any VRAM compression destroys the alpha code. The art lab proved that the code survives Godot's default 2D import (`compress/mode=0`, `mipmaps/generate=false`) and mirroring (Appendix C). Still to prove: atlas packing. When the view is built, set the texture import default `detect_3d/compress_to = 0` so a texture is never switched to VRAM compression.

### 18.4 Scene structure

- `Lane` (Node2D, `y_sort_enabled`) → one `UnitView` per unit: a Node2D at the sim position plus depth slot, holding the shadow, the `AnimatedSprite2D` offset by −anchor, the team ring and status icons. Enemy units: `UnitView.scale.x = -1`.
- `SpriteFrames` resources are built by a script from the manifests (one per unit), never by hand.
- Structures: a `StructureView` per socket with its states as frames.
- VFX: pooled `AnimatedSprite2D` instances per family; projectiles pooled; `CPUParticles2D` only for small ambient effects (the Compatibility renderer), with per-type caps.

### 18.5 Atlases

One atlas per faction plus a guild atlas (heroes) and a shared VFX atlas (GDD 12.6). Trim transparent borders in the atlas, keep the anchor in the manifest.

### 18.6 Validation resolutions

| Screen | Logical view | Scale |
|---|---|---|
| 960×540 | 960×540 | ×1 (art review) |
| 1920×1080 | 960×540 | ×2 |
| 2560×1440 | 1280×720 | ×2 |
| 3840×2160 | 960×540 | ×4 |
| 1366×768 | 1366×768 | ×1 |

No fractional scaling anywhere. Other sizes take the largest integer scale and widen the view (GDD 12.2).

Checked on screen at the v1.3 640×360 view (C.3): the art lab's `--screen` captures show the 1920×1080 screen is the 640×360 frame at exactly ×3, and a 1280×800 window the 640×400 frame at exactly ×2, every art pixel a whole block. On Windows that holds in **exclusive** fullscreen only. Godot's borderless fullscreen (`WINDOW_MODE_FULLSCREEN`) showed the frame 2 px low and cut its last 2 screen rows (Appendix B #20).

### 18.7 Determinism

No art, effect or animation changes damage, cooldowns, stats, movement, order, seeds or results. The view has its own random source (or hashes of unit ids) and never calls `core/rng.gd`.

---

## 19. Asset naming conventions

### 19.1 Folders (adapted from GDD 13.5 and 14.4)

```
assets/
  palettes/                 master, faction, VFX, UI palettes and exports
  manifests/                art_specs.json, manifest_schema.json
  units/<faction>/<id>/     troops, Tier 2, siege, Elites (GDD 13.5); category is in the manifest
  heroes/<class>/
  legends/<id>/
  buildings/<faction>/<id>/ Keep, Gate, Mint and banner per faction; conclave_banner under buildings/conclave/
  vfx/<family>/<effect>/
  projectiles/<id>/
  environment/<zone>/       props, decals
  tilesets/<zone>/
  icons/<kind>/
  portraits/<id>/
  ui/<kit>/
docs/art/reference_sheets/  reference sheets (Godot ignores docs/)
```

No separate `characters/`, `elites/` or `siege/` folders: they would duplicate `units/`. Future factions live under the same folders with their faction id once approved; concepts stay in `docs/art/`.

### 19.2 Names

- IDs are the `data/` IDs (`snake_case`): `squire`, `bone_colossus`, `lantern_tower`. Tier 2 buildings use the snake case of their `up.name` (`knight_hall`).
- Asset ID: `<category>.<faction>.<id>` (`unit.sunmarch.squire`, `hero.guild.ironwall`, `vfx.execution.final_cut`).
- Files: one horizontal strip per animation, frames left to right, east-facing: `idle.png`, `walk.png`, `attack.png`, `hit.png`, `death.png`, `cast.png`, `signature.png`, `rise.png`, `deploy.png`; structures `construct.png`, `full.png`, `d50.png`, `d25.png`, `destroyed.png`.
- Sources: `<id>.aseprite` next to the strips, with layers `body`, `team`, `fx`.

---

## 20. Asset manifests

- `art_specs.json` holds the spec for every launch entity: body type, height, visible size, canvas, anchor, footprint, profile (animation list, frames, fps), VFX families, silhouette notes. It is the plan.
- Each produced asset gets a `manifest.json` in its folder (`manifest_schema.json`): asset ID, name, faction, category, canvas, visible bounds, world size, footprint, anchor, palette and exceptions, colour count, team slot, animations (frames, fps, loop, impact and release frames, stride), VFX references, files, source and generator (PixelLab character and skeleton IDs, generation IDs, prompt file), review status, review log, integration status.
- `build_register.py` writes `ASSET_REGISTER.md` from the specs and the manifests. A status comes only from a manifest's `review_status`; an image without a manifest shows as unreviewed.

---

## 21. Generation workflow

### 21.1 Tools

PixelLab stays the art platform (GDD 14.1): exact grid sizes, saved characters and skeletons, low top-down view. **PixelLab MCP was connected on 2026-10-31** (`claude mcp add pixellab https://api.pixellab.ai/mcp -t http`, local scope, token in the user's config, never in the repository). Its 103 tool schemas were read. What they and the first golden masters showed:

| Finding | Consequence |
|---|---|
| BLK-NX64, the first master palette, had no neutral grey. Snapping PixelLab's normal output to it afterwards turned grey steel teal and ivory peach, so the six masters were generated **palette-locked** (`create_image_pro_flash` with `palette` = the faction subset and `max_colors` = the tier budget) | guildhall-256 (4.1) has greys: raw v3 output snaps to it with a third to a half of the error (Appendix B #14), so v3 characters and their animations can be snapped, frame by frame to the master frame's own colours. Palette-locked Pro Flash stays an option |
| Pro Flash fills about 96 % of its canvas height; v3 characters about 92-94 % of `size` | The PixelLab canvas is chosen from the spec's visible height, not from the sprite canvas (8.2): Squire 24 for 23 px, Colossus 56×60 for 58 px. `tools/art/import_pixellab.py` then pads to the spec canvas |
| Costs: v3 character 2 generations up to 88 px (8 directions, no palette); Pro Flash image 5 up to 96 px; making a Pro Flash image an animatable character later bills only its rotations (1 at 48 px); v3 animation `ceil(w·h·frames / 65536)` per direction | A golden master costs 5; turning it into a character and animating one direction costs about 1 per animation at 64 px |
| Custom animation (v3 mode) takes 4-16 frames with w·h·frames ≤ 8·256·256, so 16 frames fit up to about 180 px | GDD 13.2's "4 frames above 64 px" no longer holds for the current tools (Appendix B #12) |
| `create_character` v3 without a reference draws humanoids only; quadruped templates are bear, cat, dog, horse, lion (no elephant) | The War Mammoth was made as a Pro Flash image; it can become an object (`create_object_pro_flash` from `source_image_id`, free for one direction) and use `animate_object` |
| Trial plan: 40 generations, one job at a time. The daily bonus did not cover Pro Flash | Not enough for the golden sample's animations (Appendix B #13). The last 2 went on the Squire Hall with `create_image_pixflux` (1 each: init image and forced palette, no style reference), so the trial is spent |
| Paid plans (PixelLab's help agent, 2026-10-31): Apprentice $12 a month for 2,000 generations, Artisan $24 for 5,000, Architect $50 for 10,000; `vfx_workbench` is free for subscribers | The four-faction alpha (GDD v2.11) needs about 2,500 generations before retries, about 6,200 at the GDD's ×2.5: one Architect month, or Apprentice months paced with the cleanup. More than half is buildings and their damage states. At 24 px per tile (v1.4), with every asset the game needs: `docs/BUDGET.md`, `tools/art/estimate_pixellab.py` |

Commercial use: PixelLab's help agent says generated images may be used commercially; the stated restriction is that outputs may not train a competing model. The owner should still read the Terms of Service (GDD 14.1 risks).

**Effects toolkit (Appendix B #18, approved 2026-10-31):** [pixelfx](https://github.com/patch-gg/pixelfx) (MIT), pinned at `a841596`, is the offline tool for effect families. Per effect it exports a palette colour sheet, an additive light sheet (13.6) and JSON with fps, pivot and hit timing. Rules:
- **Scale:** effects are re-authored at Bannerhold's scale. The library draws for a 24×38 character and its everyday hit spark is 136×80; ours are 8×8 to 14×14 (13.1). Sheets are never rescaled (2.1).
- **Colour:** every colour comes from the family ramp in `palette_vfx.json`. The vendored copy's built-in ramps are replaced, and the exporter fails any colour pixel off the palette.
- **Shape:** floor rings at 2:1 (10.3), not the library's flatter default. No generic explosion (13.3): its effects are technique references, and each family keeps its own shape.
- **Bodies:** effects drawn on a body (frozen, poisoned, blessed) become shaders (13.6).
- **What we don't use:** the library's stock character and acting (our characters are PixelLab sprites). Its hit timings inform Appendix B #17.
- **Shipping:** Node is a dev tool only, and the game ships no JavaScript. The vendored copy keeps LICENSE and NOTICE (Hugo Duprez, Hollow Crown) and leaves out the gallery font, which the MIT licence does not cover (AUDIT R13).

### 21.2 Pipeline per asset

1. **Brief:** the spec row from `art_specs.json`, the faction palette, the silhouette hook, and the reference sheets' blockout as the size guide.
2. **Master character:** one approved east-facing still at 1× in its canvas. Save the PixelLab character ID and skeleton.
3. **Animations:** always from the saved character and skeleton; never regenerate the character from scratch.
4. **Cleanup** in Aseprite: quantize to the faction palette (`check_sprites.py --fix` proposes), fix the outline, remove orphans, align feet to the floor row and the anchor, paint the `team` layer.
5. **Check:** `check_sprites.py` (22.1).
6. **Manifest:** fill `manifest.json`; status `cleaned` or `animated`.
7. **Import** and in-game review at 1080p (×2) on PC by the owner (desktop only since GDD v2.12) (GDD 13.5 #6); status `reviewed`, then `integrated`, then `tested`.

### 21.3 Never assume

No generator reliably keeps exact size, anatomy, identity, pixel density, palette or alignment. Every output is checked against the spec; GDD 14.1 records a competitor that returned 72×72 with 576 colours for a 64×64 request.

### 21.4 Large canvases

PixelLab's custom v3 animation takes 4-16 frames with width × height × frames ≤ 524,288 (21.1). At 24 px per tile:
- Every unit canvas, up to the 144×144 Trebuchet and War Mammoth, fits its full frame count; 16 frames fit up to about 181 px. GDD 13.2's old "4 frames above 64 px" no longer holds; test on the War Mammoth first (Appendix B #12).
- Large Elites (96×96) use forward attacks that fit the canvas; the Trebuchet's arm can be drawn as separate pre-rotated parts composed into frames.
- The Keep (192×192, up to 14 frames), Shrine and Gate are images with small animated parts (flags, fire, lanterns).

### 21.5 Image generation for concepts

General image models may make mood and concept images only. They never ship and are never traced pixel for pixel. The three concept PNGs in the repository root are this kind of image.

### 21.6 Review gates

Every batch: the blockout comparison (same scale, side by side), the readability tests (2.7), the checks (22.1), and the owner's review at 1080p on PC. A batch with one failed golden-standard rule goes back as a batch.

---

## 22. Quality assurance

### 22.1 Automated (`tools/art/check_sprites.py`)

| Check | Rule |
|---|---|
| Canvas | Matches the manifest and the spec |
| Palette | Every opaque pixel is a master colour (or an alpha team code) |
| Faction palette | Colours outside the faction palette are listed as exceptions |
| Colour count | Within the tier budget (2.6) |
| Alpha | Only 0, 255 and the team codes 252-254 |
| Orphans | At most 6 per troop frame (2.4) |
| Floor row | Grounded frames touch the floor row; nothing below it except death frames |
| Drift | Visible bounds move at most 1 px between consecutive loop frames |
| Bounds | Visible bounds fit the spec body ±2 px |

### 22.2 Manual

Readability tests (2.7), mirroring (11.6), animation timing against the sim (11.3), VFX readability in a full Final Charge II battle, the base and Keep at Breach, 1080p (×2) and 1440p (×2, wider view).

### 22.3 Phase 8 matrix

Dimensions, scale, pixel integrity, palette, animation consistency, VFX readability, character identity, building footprints, enemy-side mirroring, performance, 1080p readability: each signed off per faction in the register.

---

## 23. Performance standards

### 23.1 Targets (GDD 12.5, 12.6)

60 fps at 1080p on the minimum-spec desktop (GDD 12.6) with 360 units (Final Charge II, Bonelings on both sides); Compatibility renderer; one texture atlas per faction; pooled projectiles; no per-unit lights; particle caps per effect type. The sim runs at 20 Hz regardless.

### 23.2 Budgets

| Item | Budget |
|---|---|
| Unit texture memory, all launch units and heroes | About 47 MB as full canvases, about 18 MB with transparent borders trimmed in the atlas at 24 px per tile (21 MB and 8 MB at 16 px; estimate from art_specs.json: 46 characters, 1,706 frames, uncompressed RGBA) |
| Draw calls | One per atlas per layer with batching; structures, units and VFX on separate canvas layers |
| Overdraw | Giants and siege are at most 12 Supply-weighted units per side on screen in normal play; their art is opaque, not translucent |
| Particles | Ambient 64 per base, weather none |

### 23.3 Effect priority and degradation

| Priority | Effects | Cap on screen | Under load |
|---|---|---|---|
| 1 | Hero signatures, Legend signatures, Wrathfall | Unlimited (at most 6 heroes) | Never reduced |
| 2 | Elite abilities, Sanctum and Shrine triggers, Breach, Quake Totem | 8 | Never reduced |
| 3 | Siege impacts, death bursts | 12 | Debris chunks halved |
| 4 | Unit combat: hit sparks, projectiles, cleave arcs, heals | 48 | Hit sparks shortened to 2 frames, then every other one skipped |
| 5 | Ambient: embers, motes, fire on damaged buildings, coin glints | 24 | Dropped first |

"Under load" means more than the cap, or a frame over 14 ms on the minimum-spec desktop. Profile before adding any system not listed here.

---

## 24. Expansion faction guidelines

1. **Mechanic first:** a faction exists because it breaks a rule (GDD 7.8). Its art must show that rule on the battlefield (decoys, briars, tides, formations).
2. **Distinct on three axes:** silhouette key, value key and principal hues. Check it against all 20 factions in 5.3 before any sprite is drawn.
3. **Palette:** 3-5 principal colours from the master palette, ramps from the master, entries in `palette_factions.json`, a VFX family in `palette_vfx.json`. `build_palettes.py` must pass.
4. **Architecture grammar:** fill the table in 14.1 for the faction.
5. **Scale:** every unit gets a body type and height from 8.3; new body types (serpent, orb, vortex) get a range and a rig note.
6. **Eleven deliverables** (6.7) tracked in the register; concepts stay in `docs/art/` until the faction is approved.
7. **Cultural care:** factions drawn from real cultures use historically informed construction and materials, avoid caricature and franchise imagery, and get a cultural review.
8. **Approval:** no future faction enters the launch game without the owner's approval (GDD 16.2).

---

## Appendix A. Reference sheets

All in `docs/art/reference_sheets/`, rebuilt by `make_reference_sheets.py`. Figures are **scale blockouts** generated from the specs: they prove size, canvas, anchor, palette and silhouette language. They are not final art. Rebuilt at 24 px per tile with the spec migration (8.8, 2026-11-01).

| # | Sheet | Contents |
|---|---|---|
| 01 | Master palette | 256 colours with index, HEX, name, family; all ramps |
| 02 | Launch factions | Principal colours, material ramps, silhouette and architecture notes, the full roster at 2× |
| 03 | Roadmap factions | Eight concept cards with the GDD mechanic and the art it needs |
| 04 | Proposed factions | Six concept cards (proposals) |
| 05 | Additional factions | Sandveil and Beastclans |
| 06 | Master character scale | Every launch unit, hero, Legend and key Sunmarch structure on one ground line with a wu ruler and H lines |
| 07 | Infantry comparison | All infantry at 4× on the pixel grid |
| 08 | Elite and giant comparison | Elites, giants and heroes against one Squire at 3× |
| 09 | Siege and building scale | Siege and structures against a Squire; the proposed base layout at 1× and 2× |
| 10 | Animation reference | Frame counts and timing per profile, anchors, sim sync, mirroring |
| 11 | Hero ability VFX | Each class's families, signature and Ascended text, derived components and a footprint mock |
| 12 | Faction VFX | Families, ramps and the data specials that trigger them |
| 13 | Building architecture | Each faction's structure set and the damage states |
| 14 | Environment and tileset | Ground zones, a lane strip, value bands |
| 15 | UI and HUD | HUD layout at 960×540 (17.3), tokens, 9-slice frame |

Known gaps in the blockouts: the Keep, Gate, tower and Shrine share one massing across factions (the final designs must differ, 14.1); the hero blockouts show proportions, not class costumes.

## Appendix B. Decisions needed from the owner

| # | Decision | Recommendation | Status |
|---|---|---|---|
| 1 | Hero height: replace GDD 13.2's "~38 px, 2× troop" with 1.03-1.15 H (Legends to 1.25 H), keeping the 64×64 canvas | Yes (8.5-8.6) | Approved 2026-10-31, GDD 13.2 |
| 2 | New canvases: Elites 48, large Elites and siege 64, Trebuchet and War Mammoth 96, Pikeman 48, barracks 48, tower 32×64, Shrine 64×80, Elite Hall 64, Keep 128, Gate 48×112 (GDD 13.2) | Yes (8.4, 9) | Approved, GDD 13.2 |
| 3 | Base layout: 6 view-only tiles behind the Keep; the grid in 10.2 | Yes; it changes no sim position | Approved, GDD 3.1 |
| 4 | Troop hit reactions as a shader instead of 3 drawn frames (11.7 A) | Yes | Approved, GDD 13.3; specs updated (22 animations saved) |
| 5 | The team slot as an alpha-coded mask instead of a colour-keyed palette swap (4.4) | Prototype in Phase 3, then decide | Approved for the prototype, GDD 13.1; result in Appendix C |
| 6 | Brimhorn are human war-clans (not orcs or dwarves) | Yes (6.4) | Approved, GDD 7.5 |
| 7 | Mark the reference pack's faction palettes and the concept images as superseded mood references | Yes (1.4, 4.7) | Approved, GDD 13.5 |
| 8 | Proposed faction priority (6.7) | A: Tideborn, Deepforge, Primal Conclave, Jade Shogunate | Approved, GDD 7.8 (as proposals) |
| 9 | Connect PixelLab MCP before Phase 3 | Required for the golden sample | Done 2026-10-31 (local config); schemas read (21.1). Commercial terms still to be checked by you |
| 10 | Generate masters palette-locked (Pro Flash with the faction palette) instead of "quantize in cleanup" (21.2 step 4) | Yes: snapping afterwards cannot work on a palette without greys (21.1); keep `check_sprites.py --fix` only for hand-made art | Closed by #14 (2026-10-31): with greys in the palette, snapping works |
| 11 | Skullsplitter: the cleaver held forward is 30 px wide, more than the 32×32 canvas allows with the feet on the anchor (the feet sit 4 px behind it, and the helm's top row is clipped) | Keep 32×32 and redraw the idle with the cleaver upright or on the shoulder; give the attack a 48×48 canvas only if the swing needs it (as the Pikeman) | Proposed |
| 12 | GDD 13.2: "PixelLab Pro text animation gives 4 frames at 65-128 px", so the Trebuchet and War Mammoth get hand in-betweens | Test v3 animation (16 frames fit at 96 px, 21.1) on the War Mammoth before planning hand in-betweens; GDD edit only after the test | Proposed |
| 13 | PixelLab plan: the trial's 40 generations are spent (38 used: 8 on v3 calibration and style references, 30 on the six masters) | A paid plan before the rest of the golden sample. Estimate for one direction: Squire Hall 5 plus its damage states about 15, re-rolls of Boneling, Skullsplitter and Colossus 15, rotations about 6, animations about 40 (32 clips, the Mammoth's at 2 each); about 80 without retries, about 200 at GDD 14.1's ×2.5 | Open: your decision |
| 14 | Master palette: replace BLK-NX64 with guildhall-256 (256 colours, `docs/art/proposals/guildhall-256/`) | Yes, with conditions. It has what BLK-NX64 lacks: 11 near-neutral colours (BLK-NX64 has 2), muted ramps for stone, slate, parchment and leather, and 32 hue-shifted ramps of 5 or more steps. Raw PixelLab v3 output snaps to it with much less error (mean OKLab ΔE: Squire 0.068 → 0.025, Skullsplitter 0.054 → 0.040, Boneling 0.030 → 0.013; `tools/art/compare_palettes.py`), so steel stays grey and skin stays skin. Conditions: (a) faction subsets and the per-sprite budgets (2.6) stay: the palette is the range, the subset is what an artist uses; (b) animation frames snap to their master frame's colours, not to all 256, so a colour near a boundary cannot flip between frames; (c) the six pure colours at the end of the file (#FF2D2D #FFFF00 #22E040 #00E5FF #2060FF #FF30D0), the most saturated in it, are kept for UI and gameplay signals; (d) outline #12173D → #101E39 (nearest, ΔE 0.025); team ramps re-picked and confirmed in the team test (2.7), starting from the nearest colours: A #1E2E77 #3774D4 #7ECFF6, B #70001E #D64642 #E97970, colour-vision B #755C5D #FFAD8D #F7DAAA; (e) the file's source and licence are recorded (4.1). Then the palette files, LUT and sheets are rebuilt, the six masters are recoloured ramp by ramp or regenerated (their steel is BLK-NX64's violet), #10 closes, and GDD 0.9 #7, 13.1 and 13.5 change (AUDIT D24) | Approved and applied 2026-10-31 (GDD v2.10): palette files, LUT, sheets, art lab and the six masters converted; (e) source recorded (Guildhall 256 by Eric Johnson, Lospec); no licence stated, so credit him and ask for permission before release (4.1); team ramps still to test at 1×. Credit decided 2026-10-31 (Youssef, GDD v2.11): the game uses the palette and credits Eric Johnson |
| 15 | Rendering: draw the world at the screen's resolution with the art kept on the 640×360 grid: stretch mode `canvas_items`, scale mode `integer` (art pixels stay whole: ×3 at 1080p, ×2 on the Deck), transforms snapped to screen pixels (`rendering/2d/snap/snap_2d_transforms_to_pixel`) | Yes, after an art-lab test. Units, projectiles and the camera move by screen pixels (a third of an art pixel at 1080p) instead of 3-pixel steps; 2.1 does not change (no runtime scaling or rotation of art). Cost: neighbouring sprites no longer share one pixel grid. Test: captures at 1920×1080 and 1280×800 in motion, beside today's `viewport` mode; `verify_art_lab.py` gains the native-resolution captures. GDD 12.2 changes (AUDIT D25) | Proposed |
| 16 | Effects layer: in-world effects may use alpha fades, additive light and particles on their own canvas layer at screen resolution; unit and building sprites stay opaque palette art (13.6) | Yes. An effect's colour still comes from its family ramp; only its light and its fades leave the palette on screen, as a new exception in 4.6. Limits: the caps in 23.3 stay; troop-level effects (priority 4) get light on the impact frame only, with no light pools; 2D lights only on priority 1-3 effects and on the Keep and Shrine, never per unit (GDD 12.6). Overdraw and frame time with 360 units are profiled on the Deck before the rule is final (AUDIT R11) | Approved 2026-10-31 (decided by Claude at the owner's request; GDD v2.11): 4.6, 13.6. The Deck profile still gates the caps |
| 17 | Animation feel: attack smears, drawn squash frames on heavy impacts, and a view-only hit-stop of 2-3 frames (0.03-0.1 s) on contact | Yes. The sim never pauses (it is deterministic at 20 Hz): the view holds the attacker's and target's frames and catches up inside the 20 % of the attack interval that 11.3 leaves free. Squash is drawn, not a runtime scale (2.1). Screen shake stays Wrathfall only (1.3) | Proposed |
| 18 | Effects toolkit: author the VFX families with pixelfx (github.com/patch-gg/pixelfx, MIT, pinned at `a841596`) as an offline tool that exports, per effect, a palette colour sheet, an additive light sheet (#16) and JSON with fps, pivot and hit timing | Yes, adapted. The probe (`tools/art/probe_pixelfx.mjs`, results in `docs/art/proposals/pixelfx/`) gave three effects guildhall-256 ramps: the hit spark kept every colour pixel on the palette (914 px, 0 off; its look is in the light buffer, 13,673 px); the torch did not (20,460 of 30,022 off: built-in wood and iron colours and the library's own fire and smoke ramps), nor the heal (11,182 of 21,702 off: its stock character). Rules: (a) effects are re-authored at Bannerhold's scale: the library draws for a 24×38 character and its everyday hit spark is 136×80, ours 5×5 to 9×9 (13.1); sheets are never rescaled (2.1); (b) every colour comes from the family ramp in `palette_vfx.json`: the vendored copy's built-in ramps are replaced and the exporter fails any colour pixel off the palette; (c) floor rings at 2:1 (10.3), not the library's flatter default; (d) effects drawn on a body (frozen, poisoned, blessed) become shaders, like the troop hit (11.7), not baked sheets; (e) the library's stock character and acting are not used (our characters are PixelLab sprites); its hit timings inform #17; (f) no generic explosion (13.3): its effects are technique references, each family keeps its own shape; (g) Node is a dev tool only and the game ships no JavaScript; the copy keeps LICENSE and NOTICE (Hugo Duprez, Hollow Crown) and leaves out the gallery font, which the MIT licence does not cover. Its Claude Code skill (`skills/pixelfx`) can also be installed as a plugin | Approved 2026-10-31 (decided by Claude at the owner's request; GDD v2.11): 21.1 |
| 19 | Raise the minimum canvas from 32 to 64 px (art redrawn at twice the detail) | No. On the 640×360 view the camera would show 20 of the 60 lane tiles instead of 40 (GDD 12.3). With a 1280×720 view instead, 1080p scales ×1.5 (not a whole number); the 1,640 character frames hold about 4× the pixels to clean (5.3M → 21.1M canvas pixels per direction); PixelLab animation costs about 2.4× (283 → 684 generations per direction, from its cost formula); and the Trebuchet and War Mammoth (192 px) and the Keep (256 px) reach PixelLab's 256 px limit. #15-#17 give a smoother, more modern look for less | Not taken: you chose #14-#18 on 2026-10-31; on 2026-11-01 #22 (24 px per tile, 1080p stays whole) was taken instead |
| 20 | Fullscreen on Windows: exclusive (`WINDOW_MODE_EXCLUSIVE_FULLSCREEN`), not Godot's borderless fullscreen (18.6) | Yes. Measured in the art lab (C.3, C.4): borderless fullscreen showed the 1920×1080 frame 2 px low with its last 2 screen rows cut; exclusive fullscreen is exact. Linux and the Deck are not affected by this Windows behaviour, but the Deck still needs its own check on hardware | Proposed |
| 21 | Team slot on the body as well as on forward-held gear (4.4): every troop's slot includes a tabard, sash or back piece, not only a shield face or a weapon pennant | Yes. In the art lab's melee pair at 0.8 tiles the team B Squire's shield covers the team A Squire's shield, its only team pixels, so team A shows no team colour in the clinch (C.7). The same happens where the War Mammoth's tusks cross a Squire | Proposed |
| 22 | Art detail (owner's brief 2026-11-01): units and buildings 48 px minimum, 256 px maximum, as detail per pixel: 24 px per tile, H 30 px, view 960×540 for the same 40 tiles (2.1, 8, 9) | Yes. The camera, the lane and every entity's size in tiles stay; each sprite gets 2.25× the pixels. ×2 on 1080p, ×4 on 4K, ×2 with a wider view on 1440p. PixelLab generations for the whole game +5 % (4,084 → 4,300 before retries, `tools/art/estimate_pixellab.py`; 4,092 → 4,308 before the Gate's Hold and Release loops were dropped), pixels to clean ×2.25. The Deck's non-integer scale no longer blocks it: the Deck is a later port (GDD 12.5). Unlike #19 (2×), 1080p stays whole | **Approved 2026-11-01 (Youssef: "the actual details per pixel"), applied in v1.4 and GDD v2.12.** Spec migration done 2026-11-01 (8.8). Still to do: the seven masters at 24 px per tile |
| 23 | Map: Castle Fight's layout (owner's brief): fenced build plots beside the road at each end, a cobbled road near the bases, the Banner ring as the centre landmark with a fountain and garden off the path, the Conclave stands as the frame (`lane_map.png`) | Yes. It dresses the layout of 10.2. The stands stay because the crowd is a mechanic (Favor, Crowd Boons). Warcraft III screenshots are layout references only (1.4) | **Approved 2026-11-01** (Youssef: "the map and lane look good"), with Castle Fight's match rules (GDD v2.12; #26). Applied: 1.2, 1.4, 10.2, 16.1, 16.4 |
| 24 | References: ChatGPT (GPT Image) concepts as PixelLab input, replacing 21.5's "mood and concept only" | Yes, with rules: one design per image; it guides only the first master of each faction (`concept_image` or `style_image`), then the approved masters are the style reference (GDD 13.5 #1); never shipped, traced or used as a strong init image; recorded in the asset's `source/` and `prompt.md`; disclosed on Steam as AI content. The three new concept sheets: take and reject list in the proposal, section 5 (AUDIT D30) | Proposed |
| 25 | claude-pxl (github.com/crsolver/claude-pxl, MIT): pixel art written as code by Claude, for the UI kit, status and small icons, projectiles, ground tiles, shared damage overlays, team masks and blockouts; not for characters or buildings' main art | Yes, pinned to a commit (it has 2), palette set to the guildhall-256 subsets, team alpha codes added by a Python post-pass, every output through `check_sprites.py`. Shared damage overlays would remove most of the structure state edits, about half of the PixelLab estimate | Proposed |
| 26 | Castle Fight match rules in the art (GDD v2.12): a builder sprite; a destroyed state for every structure; no Gate Hold or Release animation; a HUD without Captain's Horns or Banner Points | Yes: 7.8, 11.1, 14.5, 14.6, 17.3. The register has the builder and the destroyed states since the spec migration (8.8, 2026-11-01) | Applied 2026-11-01 (owner decision, GDD v2.12) |

## Appendix C. Phase 3 status (golden sample)

**v1.4 note:** everything in this appendix was made at 16 px per tile on the 640×360 view, and C.7 also reviewed the Deck, which is now a later port. The seven masters stay as identity and style references; the golden sample is generated again at 24 px per tile (2.1). **Started 2026-10-31.** The rendering pipeline is proven in Godot, first with stand-ins, then with the seven generated master stills (C.6), and on screen at ×3 and ×2 (C.3). Claude reviewed the masters at 1× (C.7). The animations wait on a paid PixelLab plan (Appendix B #13).

### C.1 The golden sample (GDD 16.3)

| Slot | Asset | Why this one |
|---|---|---|
| Sunmarch infantry | Squire | The reference human (H) |
| Marrowkin small creature | Boneling | Smallest body, raised-unit rise |
| Goldbanner hero | Captain Rook (Legend, Galeblade) | Heroes have no faction; Rook is Goldbanner's Legend |
| Brimhorn heavy | Skullsplitter | Tier 2 on the Ironjaw skeleton, horns, cleave |
| Large golem | Bone Colossus | 2.8 H, front anchor |
| Siege engine | War Mammoth | 96×96, front anchor, PixelLab large-canvas workflow |
| Building | Squire Hall | Socket, damage states, team banners |

### C.2 Built

| File | Role |
|---|---|
| `view/shaders/team_slot.gdshader` | The production team shader (4.4, 18.3) |
| `tests/art_lab/art_lab.gd` | Renders the sample the way the view will: a node at the sim position, the sprite offset by its anchor, the enemy mirrored by a parent scale of −1, a Y-sorted lane, the team shader. Captures the logical view of `lab_layout.json` (960×540 since v1.4; 640×360 and the Deck's 640×400 before) with imported textures and with raw PNGs |
| `tests/art_lab/lab_layout.json`, `tests/art_lab/fixtures/` | Placements at sim melee range and the stand-in sprites (blockouts with team codes), written by `tools/art/make_art_lab.py` |
| `tests/art_lab/art_lab.gd -- --screen` | Also captures the window from the screen as a player sees it: exclusive fullscreen 1920×1080 (×2 since v1.4; ×3, plus a 1280×800 Deck window, before) |
| `tools/art/verify_art_lab.py` | Rebuilds each frame without Godot and compares pixel by pixel; checks that the screen capture is its frame at exactly ×2 (1920×1080 over 960×540) |
| `tools/art/import_pixellab.py` | Raw PixelLab sprite → first-pass frame on the spec canvas: palette snap, colour budget, outline, team codes, feet on the anchor; reports what the hand pass must fix |
| `tools/art/make_golden_review.py` | `docs/art/golden_sample/review_masters.png` (blockout, team A, team B, silhouette at 1× and 4×) and a copy of the art lab frame |
| `assets/units/…`, `assets/legends/captain_rook/` | The six masters: `master.png`, `manifest.json`, `prompt.md`, and `source/` (raw PixelLab output and style reference, ignored by Godot) |

```bash
python tools/art/make_art_lab.py
```

```bash
godot --headless --path . --import
```

```bash
godot --path . --script res://tests/art_lab/art_lab.gd
```

```bash
godot --path . --script res://tests/art_lab/art_lab.gd -- --screen
```

```bash
python tools/art/verify_art_lab.py
```

### C.3 Results (Godot 4.7.2, Compatibility renderer, OpenGL 3.3)

| Check | Result |
|---|---|
| 640×360 frame, imported textures | Pixel-identical to the independent composite; every pixel a master palette colour |
| 640×360 frame, raw PNG textures | Pixel-identical; identical to the imported frame, so the team alpha code survives import |
| 640×400 Deck frame (`content_scale_size`) | Pixel-identical; the 40 extra rows show more battlefield |
| Team swap | Team A and team B ramps both present (369 and 228 pixels); a composite with the teams swapped does not match, so the check can fail |
| Mirroring around the anchor, Y-sort, nearest filtering | Covered by the pixel match |
| ×2 and ×3 previews | Written by nearest-neighbour upscaling of the logical frame. This is not a capture of the scaled window |
| Screen captures (`--screen`, 2026-10-31) | The 1920×1080 screen in exclusive fullscreen is the 640×360 frame at exactly ×3, and the 1280×800 borderless window is the 640×400 frame at exactly ×2: all 2.07M and 1.02M screen pixels checked. Monitor 1920×1080, NVIDIA RTX 4060 Laptop, OpenGL 3.3 |
| Rerun with the six generated masters (Squire Hall still a stand-in) | All three captures pixel-identical to the composite, every pixel a master colour, team code intact after import |
| Rerun with all seven masters | The same, and both screen captures exact |

**Appendix B #5 (team slot):** the alpha-coded mask works in the prototype. Recommendation: adopt it, subject to the atlas test.

### C.4 Found and fixed

1. **Front anchors were missing** for the Bone Colossus, Lava Golem and Dawn Lancer: in the lab, the enemy Squire stood inside the Colossus. Fixed in `art_specs.json`, and the rule is now checked automatically (10.4).
2. **The Boneling stand-in had no team slot.** Every body plan now carries one (skeletons as a waist rag).
3. **The Sellsword stand-in went over the troop colour budget** (16 of 14) once the team slot was shaded. The budget stays; the stand-in uses fewer materials.
4. **Troops at 0.8 tiles overlap by 1-3 px.** Accepted (10.4).
5. **Borderless fullscreen on Windows is 2 px off.** With `WINDOW_MODE_FULLSCREEN` the screen showed the ×3 frame 2 px low, with 2 black rows on top and its last 2 rows cut (60,126 pixels differed; shifted back by 2 rows, 0 differ). Godot reported the window as 1920×1080 at (0, 0), so the shift happens after Godot, in how Windows shows a borderless fullscreen window. Exclusive fullscreen is exact, and the lab uses it (Appendix B #20).
6. **Windows 11 rounds a framed window's corners.** 36 pixels in the 1280×800 window's bottom corners differed. The Deck capture uses a borderless window, as the Deck shows the game without a frame.

### C.5 Not done yet

- Every animation, and the PixelLab characters and skeletons built from the masters (Appendix B #13: the trial is spent).
- The hand pass on the seven masters (C.6, C.7), the re-rolls of the Boneling and the Squire Hall, and the owner's review at 1×.
- Three hero ability presentations, projectiles, impacts and status effects (Phase 4).
- The atlas test, the hero ground ring and nameplate, shadows at `draw_cx`.
- A look at 1× on the Steam Deck hardware. The 1280×800 capture is exact, but it does not show the Deck's 7-inch panel (C.7).
- The team test (2.7) on the Deck hardware. On the captures the two ramps tell the teams apart wherever the slot is big enough; 6 of the 7 masters have a slot below the 8 % target (C.7).
- The crowd test (2.7): it needs animations and groups of 12.

### C.6 Golden master stills (2026-10-31, status `generated`)

East-facing stills, generated palette-locked to each faction's subset of BLK-NX64 (21.1), imported with `import_pixellab.py`, then recoloured to guildhall-256 when it became the master palette: each colour moved to the same step of its material's new ramp in the faction palette (steel to grey, bone to khaki, skin to `skin_light`). `source/` keeps the BLK-NX64 generations. The review sheet is `docs/art/golden_sample/review_masters.png`; the art lab frame with them is `docs/art/golden_sample/art_lab_640x360.png`. None is reviewed by the owner yet.

| Asset | PixelLab → spec canvas | Visible (spec) | Colours (budget) | Team slot | `check_sprites.py` | Assessment and hand pass |
|---|---|---|---|---|---|---|
| Squire | 24×24 → 32×32 | 20×23 (16×23) | 10 (14) | 5.7 %, the shield face | 57 orphans (troop limit 6) | Strong: wide-brim kettle hat, face, ivory surcoat, kite shield held forward. Turned slightly toward the camera. Hand pass: orphans, a wider team stripe |
| Boneling | 20×20 → 32×32 | 18×18 (13×17) | 11 (14) | 1.5 %: fails the team test | 26 orphans | Weak: the bone is drawn partly in rot olive (now the `toxic` lime #95B000 and #DBEB48 after the palette change, which makes it more visible) with a checker pattern (2.4 bans dithering on troops). Re-roll, or recolour to the `bone` ramp and paint the waist rag |
| Captain Rook | 28×28 → 64×64 | 27×27 (18×27, rapier extended) | 17 (22) | 2.2 %: fails the team test | OK | Strong: magenta plume, crimson coat, rapier lunge. Hand pass: sash and coat lining as the team slot |
| Skullsplitter | 32×32 → 32×32 | 30×29 (19×29) | 12 (16) | 6.7 %, the sash | 52 orphans | Mixed: the ember-edged cleaver reads; the curled ram horns (its hook) did not survive, and the shoulder plate reads as a face. The cleaver is too wide for the canvas (Appendix B #11). The v3 reference in `source/style_reference.png` has the better horns |
| Bone Colossus | 56×60 → 64×64 | 53×52 (40×58) | 11 (18) | 5.2 %, the hanging cloth | OK | Strong: fused ribcage, small skull, fists forward. 6 px short of 2.8 H (it is 2.55 H, inside the golem range). Re-roll 64 px high, or accept and update the spec |
| War Mammoth | 64×52 → 96×96 | 60×51 (62×50) | 11 (16) | 9.2 %, the banner | OK | Strong: howdah with two horned riders, banner, long tusks, tusk tips on the front anchor (`--front-x 76`). Tusks are ivory with ember tips, not iron caps; check the banner emblem mirrored |
| Squire Hall | 48×48 → 48×48 | 38×43 (46×44) | 20 (20) | 1.0 %, one banner: fails the team test | OK | Mixed. Generated later the same day directly in guildhall-256 with `create_image_pixflux` (the trial's last 2 generations; init image: the blockout at strength 60; forced palette: the sunmarch subset), facing the camera like every building. Ivory stone, a navy slate roof and a blue sun banner read as Sunmarch. But it reads as a chapel (a pointed central gable), not the infantry hall with weapon racks of 14.2; the weapon rack reads as a window; it is 8 px narrower than the spec; and it has one banner. It is the only master not drawn against the Squire as a style reference. The second candidate (strength 110) copied the blockout's flat walls and is rejected. Re-roll with Pro Flash and the Squire as style reference; until then it is the lab's stand-in |

Every master also uses the outline colour for inner lines (33-214 px each), where 2.2 asks for the darkest colour of the local ramp: a hand-pass item. Each folder's `prompt.md` records the exact call; `manifest.json` records the PixelLab image and job IDs.

### C.7 Review at 1× on PC and Deck (Claude, 2026-10-31)

**Method.** The art lab with all seven masters, captured from the screen (C.3): exclusive fullscreen at 1920×1080 (×3, the PC) and a 1280×800 window (×2, the Deck). Both were checked pixel-exact against the logical frame and viewed at native screen pixels, with the readability tests (2.7), the checks (22.1) and the team slot share (4.4, target 8-15 %). Not covered: the crowd test (it needs animations), the Deck's own panel, and the owner's review (21.6), which this does not replace. Every status stays `generated` until the hand pass.

**The Deck is the harder screen.** An art pixel is 2 screen pixels on the Deck's 7-inch 1280×800 panel (0.24 mm) and 3 on a 24-inch 1080p monitor (0.83 mm). With the Deck held at about 35 cm and a monitor at about 60 cm, the Deck shows the art at about half the size, so small details (a 1 % banner, a 7-pixel team patch) are lost there first.

| Asset | Silhouette | Squint at 1× | Team, A beside B | Verdict |
|---|---|---|---|---|
| Squire | Pass: kettle hat, kite shield | Pass on both | Pass alone (5.7 %, the shield face). **Fails in the melee pair:** the team B Squire's shield covers team A's, so team A shows no team colour in the clinch (Appendix B #21) | Keep. Hand pass: a team stripe on the surcoat; 57 orphans (limit 6) |
| Boneling | Weak: a hunched blob with a blade | Fails: green-teal, not bone, on both screens | Fails (1.5 %) | Re-roll on the `bone` ramp with the waist rag as the team slot |
| Captain Rook | Pass: plume, rapier lunge | Pass: the magenta plume is the clearest hero read in the frame | Fails (2.2 %): A and B look the same | Keep. Hand pass: sash and coat lining as the team slot |
| Skullsplitter | Pass: the cleaver; the horns are lost | Pass on PC; on the Deck a dark body with an orange cleaver, still distinct from the Squire | Pass (6.7 %, the sash) | Keep. Hand pass: horns, the shoulder plate that reads as a face, 52 orphans; canvas width (Appendix B #11) |
| Bone Colossus | Pass | Pass: the strongest read in the frame | Pass (5.2 %, 85 px of cloth) | Keep. Decide its height: 2.55 H against 2.8 H (re-roll or update the spec) |
| War Mammoth | Pass | Pass | Pass (9.2 %, in target) | Keep. The front anchor works: its tusk tips reach the Squire it faces, and they cover that Squire's shield (Appendix B #21) |
| Squire Hall | Fails 14.2: reads as a chapel | Pass as a Sunmarch building | Fails (1.0 %): on the Deck the two halls' banners cannot be told apart | Stand-in. Re-roll with Pro Flash (C.6) |

Every master keeps its outline on the path and the verge (the ground test; the faction base grounds are not made yet). The team ramps themselves work: blue and red are told apart at once wherever the slot covers about 5 % or more. What fails is the slot's share: only the War Mammoth reaches the 8 % target.
