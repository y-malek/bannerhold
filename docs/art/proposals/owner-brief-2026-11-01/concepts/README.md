# Owner concept references

**Status (owner, 2026-11-05):** these images are reference and inspiration for every asset made from now on. They are
not game art: nothing here ships, is traced, or is fed to PixelLab as an init image (ART_BIBLE.md 21.5). Use them for
design, materials, poses, timing, layout and mood; the Art Bible decides the camera, size, palette and rules.

How to use them:
- **Before briefing an asset**, find it in the "Used for" column and look at the image. It's the best picture of what
  the owner wants that asset to be.
- **As a PixelLab style image**, crop one figure (never a whole sheet of tiny figures) to the asset's `source/`
  as `concept_owner.png`. The plan builder then lists it first (21.7). After a faction's first approved masters,
  those masters are the style reference for the rest of it (GDD 13.5 #1).
- **The "Don't take" column always wins.** The images were made before several decisions, and every one of
  them breaks at least one rule.

Rules every image breaks somewhere: painterly or fake pixels with hundreds of colours (the palette is guildhall-256,
Bible 4); isometric or corner-on views (the camera is hybrid45: square ground, front walls square to the camera,
Bible 3); effects drawn into the figure (effects live on the effects layer, Bible 13); heroes larger than 1.25 H (8).

## The images

Numbers are the order in this folder, then the repository root.

| # | File | What it shows | Used for | Don't take |
|---|---|---|---|---|
| 1 | `Bannerhold Fantasy Strategy Art Bible(1).png` | Board: the four banners, Sunmarch roster, buildings, UI, VFX, portraits, environments | Sunmarch troop identity (Squire to Trebuchet), banner shapes, UI icon set | Verdantia as the fourth faction, Goldbanner as a gryphon, the diagonal lane |
| 2 | `Bannerhold Fantasy Strategy Art Bible.png` | Board: Sunmarch and Marrowkin rosters, structures, the arena, VFX icons, a mascot | Marrowkin silhouettes (Boneling, Archer, Witch, Lich, Banshee), the coliseum arena | Dracoth as a faction, the tree banner, the mascot (not game content), the stone-golem Giant |
| 3 | `Bannerhold Pixel Art Strategy Showcase-2.png` | Board: four factions with Brimhorn, character classes, faction architecture, VFX, terrain tiles | Faction architecture side by side; VFX families (Holy, Necrotic, Arcane, Fire, Physical, Siege); terrain tile mood | The 3-resource HUD, the isometric terrain tiles, the red-demon Brimhorn banner as a creature |
| 4 | `Bannerhold_ Fantasy RTS Art Bible.png` | Board: heroes, unit tiers, buildings (Keep, Gate, Watchtower, Barracks, Archery Range, Shrine, Mint, Banner), VFX, the arena | Building kit names and silhouettes; the VFX family grid (Strike, Heal, Explosion, Raise, Rot, Arcane, Holy, Siege Impact, Death Burst, Aura); the arena panel | Verdant Circle, HP and mana bars (no mana, GDD 0.3 #4) |
| 5 | `Bannerhold_ Pixel-Art Siege Strategy Board-1.png` | Board: four factions, character roles by tier, buildings, terrain, VFX, damage states | The impact and destruction states row; role-by-tier grid; atmosphere | The three-resource top bar |
| 6 | `Bannerhold_ Pixel-Art Siege Strategy Board.png` | Board: the 35° and 45° camera views, character modularity, faction architecture, HUD, guild screen | Shared-skeleton modularity (GDD 13.3); guild management layout; the 45° view (it agrees with hybrid45) | Survival, Conquest and mod-support "features" (not in the GDD) |
| 7 | `Bannerhold_Battlefield_Concept.png` | Diagram: horizontal siege lane on a square grid, Keeps at both ends, HUD bar | The lane's read: horizontal, square ground, Keeps at the ends, build/train/deploy hierarchy | Its flat side-on figures (the camera is three-quarter top-down) |
| 8 | `Bannerhold_Faction_Character_Concept.png` | Diagram: faction character language, "shape + material > colour alone" | The faction-recognition rule, one silhouette mark per faction (Bible 6) | Its placeholder colours (use the faction palettes) |
| 9 | `Bannerhold_VFX_HUD_Concept.png` | Diagram: per-faction VFX motif, battle HUD hierarchy, readability rules (1 hit flash, 2 status, 3 signature) | VFX priority order and the HUD hierarchy (Bible 1.3, 13, 17) | Its placeholder colours |
| 10 | `Gemini_Generated_Image_51pn9751pn9751pn (1).jpg` | Animation strips: Squire (idle, walk, attack, hit flash, death), Boneling (rise, walk, attack, death), Guild Builder (idle, walk, hammer) | Pose and timing for those clips; the Builder's hammer cycle | The white hit-flash frames (the flash is the shader's, Bible 15) |
| 11 | `Gemini_Generated_Image_51pn9751pn9751pn (2).jpg` | The 8 guild hero classes on blue ground rings; item icons; status and temperament icons | **All 8 hero classes** (Ironwall to Stormwright); relic and item icons; status and temperament icons | Its canvas sizes (use `art_specs.json`); heroes over 1.25 H |
| 12 | `Gemini_Generated_Image_51pn9751pn9751pn (3).jpg` | **Every faction troop**, by name, Sunmarch to Brimhorn | **The design reference for each troop** in the specs (Sun Knight to Trebuchet, Rotbelly to Banshee, Sellsword to Longbow Captain, Ironjaw to Wyvern Rider) | Brimhorn faces drawn as beasts (they're human under the helm, Bible 21.7) |
| 13 | `Gemini_Generated_Image_51pn9751pn9751pn (4).jpg` | Gameplay: a Sunmarch push breaching a Brimhorn lava Keep | Brimhorn base mood (black iron, lava cracks); siege-impact and holy-strike mood; Sun Seraph | The diagonal lane; the damage numbers |
| 14 | `Gemini_Generated_Image_51pn9751pn9751pn (5).jpg` | Gameplay: the arena floor with crowd stands, striped awnings, fenced plots, the Builder bar | **The Castle Fight dressing** (Bible 10: fenced plots, Goldbanner awnings, the crowd stands); the build menu | The 3 counters (gold and Favor only, GDD 4.1); supply 48/60 |
| 15 | `Gemini_Generated_Image_51pn9751pn9751pn (6).jpg` | Gameplay: Goldbanner against Marrowkin around the Banner ring, fountains, graveyard base | The centre landmark (Banner ring, fountains, statues); Marrowkin base dressing; the spectral cyan accents | The near-isometric angle |
| 16 | `Gemini_Generated_Image_51pn9751pn9751pn.jpg` | Animation strips: Captain Rook (walk 8, lunge 8, Gale Flurry 12, Pay Day 16), Skullsplitter (idle 4, cleave 6), War Mammoth (walk 6, tusk thrust and quake stomp 8) | Frame counts and key poses for these clips; the Rook's signature; the Mammoth's 4-leg walk | The Skullsplitter as a bull-headed beast; the ember arcs drawn into the cleave (effects layer) |
| 17 | `Gemini_Generated_Image_gjgj0ugjgj0ugjgj (1).jpg` | Building states, construct → 100 % → d50 → d25 → destroyed, for the Squire Hall and Ironjaw Den | **The state edits for every building** (`edit_image_pro_flash`, 21.2); damage character per faction (smoke, fire, lava, rubble) | Corner-on view (front wall square to the camera, 3) |
| 18 | `Gemini_Generated_Image_gjgj0ugjgj0ugjgj (2).jpg` | Faction buildings: four Keeps plus a Dawn Cathedral, Necropolis, Hall and Forge | **Each House's architecture** (Bible 14.1): Sunmarch white and blue spires, Marrowkin violet crypt, Goldbanner striped timber, Brimhorn black iron and lava | Corner-on view; Keep proportions (use the specs) |
| 19 | `Gemini_Generated_Image_gjgj0ugjgj0ugjgj (3).jpg` | "Batch 0": the golden sample (Squire, Boneling, Skullsplitter, Captain Rook, Bone Colossus, War Mammoth, Guild Builder, Squire Hall) | Identity check for the approved golden sample; **the Guild Builder's design** | None beyond the general rules |
| 20 | `Gemini_Generated_Image_gjgj0ugjgj0ugjgj (4).jpg` | The whole arena from above: coliseum, a Keep at each end, fenced plots, centre fountain and banner, statues | **The arena layout** (Bible 10.2, Appendix B #23); base dressing per faction | The angled camera and the Keep scale |
| 21 | `Gemini_Generated_Image_gjgj0ugjgj0ugjgj.jpg` | Hero signature moments: Ironwall, Lightmender, Gravecutter, Runebinder, Valen the Bright, Ashfist | Signature poses and effect families for those heroes and Legends (Borr Ashfist, Valen) | Effects drawn into the figure; the isometric tiles |
| 22 | `Pixel-Art Camera Angle Comparison.png` | 35°, 45°, 60° side by side; recommends 45° | Agrees with the approved hybrid45 camera (Bible 3, Appendix B #27) | Its isometric maps |
| 23 | `sheet_a_four_houses.webp`, `sheet_b_grand_siege_conclave.webp`, `sheet_c_dracoth_mascot.webp` | The three GPT Image sheets of 2026-11-01 | As the 2026-11-01 brief, section 5 | As that brief, section 5 |
| 24 | `../../../../../Bannerhold_ Four Factions, One Realm.png` (repository root) | Faction postcards | Each faction's colour mood (Bible 1.4) | Painterly rendering |
| 25 | `../../../../../Bannerhold_ Four Factions, Twelve Heroes.png` (root) | Three heroes per faction | Character attitude, faction trim | 12 faction heroes (the GDD has 8 classes and 4 Legends) |
| 26 | `../../../../../Bannerhold Gameplay & UI Concept.png` (root) | UI concept | Dark-navy panels, gold framing, the hero panel (Bible 1.4, 17) | Isometric map, mana, wood, 2-4 player modes |
| 27 | `../../../../../Screenshot 2026-10-30 150857.png` (root) | The BLK-NX64 palette | History only: the palette guildhall-256 replaced (Bible 4) | As a palette |

## The best reference per asset type

| Making | Look at first |
|---|---|
| A faction troop | 12 (its design), then 16 or 10 (its clips), then the faction's approved masters |
| A guild hero or a Legend | 11 (its design), 21 (its signature), 16 (the Rook's clips) |
| A building and its states | 18 (the House's architecture), 17 (the states) |
| The arena, bases and props | 20 (layout), 14 and 15 (dressing), 13 (Brimhorn) |
| Effects | 4 (families), 9 (priority), 21 (signatures) |
| UI | 26 and 9 (hierarchy), 6 (guild screen), 11 (icons) |
