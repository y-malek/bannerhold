# Owner brief, 2026-11-01: sizes, map, perspective, references

**Status (2026-11-01, later the same day):** Youssef decided #22 and #23 and the match rules, applied in GDD v2.12 and Art Bible v1.4. #22 is taken as **detail per pixel** (24 px per tile, the same camera and sizes in tiles), not a zoom; the Steam Deck is now a later port, so the Deck rows in section 1 no longer block it. The generation counts in section 1 cover the specced roster only; the whole game is in `docs/BUDGET.md` (about 4,300 before retries). #24 and #25 are still proposals.

**Status when written:** proposals. Nothing in the GDD, `data/` or `art_specs.json` is changed. Each item is an entry in [ART_BIBLE.md](../../ART_BIBLE.md) Appendix B (#22-#25) and [AUDIT.md](../../AUDIT.md) (D26-D30) until Youssef decides. The money side is in [docs/BUDGET.md](../../../BUDGET.md).

The brief (Youssef, 2026-11-01):

1. Minimum pixel size 48 px, maximum 256 px.
2. Consider [crsolver/claude-pxl](https://github.com/crsolver/claude-pxl).
3. The map should look like Castle Fight's (Warcraft III).
4. The perspective should match Eslabong and Castle Fight.
5. Three new concept sheets from GPT Image (`concepts/`).
6. ChatGPT for reference images, then PixelLab.
7. An estimated budget; Steam price $9.50, $5.70 at launch (in BUDGET.md).

| File | What it is |
|---|---|
| `lane_map.png` | The whole lane as a Castle Fight style map at Bannerhold's real size (`python tools/art/make_lane_map.py`) |
| `concepts/*.webp` | The three GPT Image sheets from the brief, kept as mood references (section 5) |
| `tools/art/estimate_pixellab.py` | PixelLab generation counts from `art_specs.json` at any scale (section 1) |

---

## 1. Sizes: 48 px minimum, 256 px maximum (Appendix B #22)

### What it means

Today the smallest unit canvas is 32×32 (a Squire is 21 px tall) and the largest is the Keep at 128×128, on a 640×360 view with 16 px tiles. A 48 px minimum is the same game drawn at **1.5×**: every canvas, tile and height grows by half, and the camera still shows 40 of the 60 lane tiles, so the view becomes 960×540.

| | Today | 48 px proposal (1.5×) | 64 px (2×; #19, not taken) |
|---|---|---|---|
| Troop canvas / Squire height | 32 / 21 px | **48 / 32 px** | 64 / 42 px |
| Elite, large Elite, big siege | 48, 64, 96 | 72, 96, 144 | 96, 128, 192 |
| Hero canvas / height | 64 / 21-25 px | 96 / 32-38 px | 128 / 42-50 px |
| Keep | 128 | **192** | 256 |
| Tile, H | 16, 20 px | 24, 30 px | 32, 40 px |
| View for 40 tiles | 640×360 | **960×540** | 1280×720 |
| 1920×1080 | ×3 | **×2** | ×1.5 (not whole) |
| 2560×1440 | ×4 | ×2, view grows to 1280×720 (53 tiles) | ×2 |
| 3840×2160 | ×6 | ×4 | ×3 |
| Steam Deck 1280×800 | ×2 (640×400) | **not whole:** ×1 (view 1280×800, Squire 32 screen px, today 42), or 960×600 at ×4/3 with a sharp-bilinear filter (Squire 43 screen px, edges 1 px soft) | ×1 |
| PixelLab generations, before retries | 2,475 | **2,640 (+7 %)** | 2,914 (+18 %) |
| With retries ×2.5 | 6,188 | 6,600 | 7,285 |
| Canvas pixels to clean (all frames, one direction) | 8.8M | **19.7M (×2.25)** | 35.0M (×4) |

Generation counts: `python tools/art/estimate_pixellab.py` (PixelLab's cost bands as of 2026-11-01). The count barely moves because PixelLab bills by size band, and almost every asset stays in the cheapest band (up to 96 px: 5 generations per image) at 1.5×. 

The 256 px maximum holds at 1.5×: the largest asset is the Keep at 192×192. PixelLab's own limits are 256 px for Pro Flash images and v3 characters, 256 px for one-direction objects and 524,288 canvas pixels × frames per animation (the 192 px Keep can have up to 14 frames; its loops use 4-6). Some things stay under 48 px by nature: tiles (24), projectiles (12-24), hit sparks, status icons and decals. The 48 px minimum is for units and buildings.

### Why it is worth considering now

- **It is the look in the concept sheets.** A 32 px troop canvas cannot hold the trim, faces and gear those images show; 48 px gets 2.25× the pixels per unit.
- **1080p, the main target (GDD 12.1), stays a whole-number scale.** GDD v2.2 dropped the HD option because 1280×720 scales ×1.5 on 1080p. 960×540 does not have that problem: ×2 on 1080p, ×4 on 4K, ×2 with a wider view on 1440p.
- **PixelLab works better at these sizes.** The weakest golden masters were the smallest generations: the 20 px Boneling failed, the Skullsplitter lost its horns at 32 px, and 6 of 7 masters have team slots under the 8 % target because a 5 % slot on a 21 px troop is a handful of pixels (C.6, C.7). At 1.5× the same shares are 2.25× as many pixels.
- **Money barely changes** (+7 % generations; one PixelLab plan covers either, BUDGET.md).
- **Nothing is approved yet.** The trial is spent, no master has passed the owner's review, and art is never upscaled (2.1), so the seven masters would be generated again either way once a plan is bought. Changing scale later means regenerating everything made until then.

### What it costs

- **The Deck is no longer a whole-number scale.** Either the Deck shows the whole lane at ×1 with units a quarter smaller than today (the Deck was already the harder screen, C.7), or it keeps today's size at ×4/3 with a sharp-bilinear filter (render ×2, then scale down with linear filtering: pixel centres stay crisp, each edge blends over 1 screen pixel). This is the one real trade-off.
- **2.25× more pixels to clean by hand.** The money is in the generations; the time is in the hand pass (orphans, outline, team slot). Expect the hand pass per asset to take longer.
- **Rework of the standard:** `art_specs.json` (`px_per_wu` 24, `human_h_px` 30, every canvas, anchor and body), `artlib.py` constants, reference sheets 06-15, the art lab, `project.godot` (960×540), GDD 12.2, 12.3 and 13.2, Art Bible 2-3, 8-10, 16-18. The simulation is in tiles and does not change.
- Texture memory goes from about 21 MB to about 47 MB as full canvases (about 8 → 18 MB trimmed in atlases; 23.2). Fine on the Deck.

### Recommendation

**Yes, gated by one test.** Before any new generation: render the art lab at 960×540 with the seven blockouts rebuilt at 1.5×, and capture it at 1920×1080 (×2), 2560×1440 (×2, expanded view) and on the Deck at both options (×1, and ×4/3 sharp-bilinear). If the ×4/3 Deck capture reads in the 2.7 tests, adopt 1.5× and make it the Deck default; if neither Deck option reads, keep today's 32 px spec. The test costs no PixelLab generations.

---

## 2. The map: Castle Fight's layout (Appendix B #23)

### What Castle Fight's map is

One road from one castle to the other; at each end, fenced build plots above and below the road (one per player in team games); a neutral middle with a landmark (a pond and trees); forest and water framing the field. Units only walk the road; buildings sit beside it and spawn them.

### How close Bannerhold already is

Most of that is already the design: a horizontal 60-tile lane, a Keep at each end, 14 build sockets in two grids above and below the path, towers and a Gate in front, the Banner ring in the middle (GDD 3.1, Art Bible 10.2, sheet 09). What differs is how it is dressed:

| Castle Fight | Bannerhold today | Proposal (`lane_map.png`) |
|---|---|---|
| Fenced plots, a clear border around the build area | Sockets on the faction base ground, no border | A low fence, hedge or kerb in the faction's material around each build grid and the Shrine and Elite Hall sockets; the faction ground inside the fence |
| Cobbled road | Packed-earth path the whole way | Cobbles from behind the Keep to Home Ground (tile 12), packed earth in the field |
| A landmark in the middle | The Banner ring on the path | The Banner ring stays the landmark; a fountain or grove above and a garden or statues below it, off the path |
| Forest and a river frame the map | The Conclave stands at the top and bottom edges | **Keep the stands.** The crowd is a mechanic (Favor and Crowd Boons, GDD 5), and concept sheet B's "The Arena" panel shows the same coliseum. Trees and banners can stand between the plots and the stands |

None of this changes a simulation number: only the Keep, towers, spawn and Gate have positions in `balance.json`; plots, Mints, the Shrine and the Elite Hall are view-only (GDD 3.1). Two plots per side (above and below the road) also suit the later 2v2 (GDD 16.2): one plot per player, as in Castle Fight.

**Take the layout, not the look.** The screenshots in the brief are Blizzard's Warcraft III art: use them for proportions and readability only, the same rule the Art Bible applies to Eslabong (1.4). The Art Bible's rule that the battlefield is the Conclave arena floor and not an open field with a river and forests (1.2, 1.4) stays, unless you want the premise changed (GDD 1.2), which would be a separate decision.

---

## 3. Perspective: Eslabong and Castle Fight

| Game | Projection | What a 2D pixel game can take from it |
|---|---|---|
| Eslabong (Steam, shirowita) | Flat 2D three-quarter top-down: a square floor grid, the arena wall drawn with its front face, small upright sprites (checked on its store screenshots, 2026-11-01) | All of it |
| Castle Fight | Warcraft III's 3D camera: by default about 56° below the horizon, with perspective (far things smaller) | The steep look-down and roofs that read; not the perspective, which 2D sprites cannot do |

This is already the standard (Art Bible 3): low top-down three-quarter view, square tiles, upright characters, top planes and fronts visible, no isometric diamonds, no straight-down tops, horizontal lane. **No change is needed.** Two working rules follow from the brief:

- In PixelLab, characters use the **low top-down** view (Eslabong's sprites); buildings are prompted with **roof and front wall visible**, so they read like Castle Fight's buildings from above.
- The gameplay panels in all three concept sheets draw the lane **diagonally, close to isometric**. That matches neither reference. Never give those panels to PixelLab as a style or init image.

---

## 4. ChatGPT for references, then PixelLab (Appendix B #24)

Good advice, with limits. GPT Image is strong at ideas (costume, silhouette, faction mood, a building's character) and weak at everything the spec checks: its "pixel art" is not on a pixel grid, has hundreds of colours, ignores the master palette, invents roster details and drifts from image to image. PixelLab can take an outside image as input (PixelLab help, 2026-11-01): `create_character(mode="pro", concept_image_url=...)` for a concept guiding a character, `create_character_pro_flash(style_image=...)` for style, `create_image_pixflux(init_image_url=...)`, `image_to_pixelart(...)`.

Proposed workflow (replaces Art Bible 21.5's "mood and concept only"):

1. **ChatGPT (free or Go is enough; Plus for heavy weeks):** one design per image, not a sheet: a single unit or building on a plain background, three-quarter top-down, facing right, with the faction's principal colours as hex from `palette_factions.json` and its silhouette hook from the Bible (6.1-6.4). Ask for several variants; pick one.
2. **Record it:** the chosen concept and its prompt go into the asset's `source/` and `prompt.md`, as the PixelLab outputs do today.
3. **PixelLab master:** the concept as the concept or style image **for the first master of each faction only**. After that, the approved masters are the style reference (GDD 13.5 #1), so 46 characters stay one style instead of following 46 different GPT images.
4. **The usual pipeline from there:** palette snap, hand pass, checks, manifest, review at 1× (21.2).

Rules: GPT images never ship and are never traced; no GPT image as an init image at high strength (it carries its fake pixels into the result); no sheets with many tiny figures as input (crop one figure, or ask again for one).

**Steam:** sprites from PixelLab and any GPT-made store art are pre-generated AI content and must be disclosed in the Steamworks content survey; the store page shows an "AI Generated Content Disclosure" section (rules rewritten January 2026 to cover content players see). A share of players reads these and avoids AI-made games, so the honest description of the hand pass matters (BUDGET.md, risks).

---

## 5. The three new concept sheets

Sheet A "The Four Houses", sheet B "Grand Siege Conclave", sheet C (with Dracoth and a mascot). They are closer to the GDD than the older root PNGs: the arena, the unit names and the VFX families match it.

| Take | Reject or fix (with the rule it breaks) |
|---|---|
| The Conclave as a coliseum with a long dirt floor (B, "The Arena") | The diagonal, near-isometric lane in every gameplay panel (Art Bible 3) |
| Sunmarch: blue and gold, the sun banner, the roster's names and roles (Squire, Sun Knight, Bowman, Lightbow, Acolyte, Dawn Priest, Dawn Lancer, Sun Seraph, Trebuchet: GDD 7.2) | The fourth faction as Verdantia (A), Verdant Circle (B) or Dracoth (C). The launch fourth is the **Brimhorn Clans**, human war-clans in hide, blackened iron and horn (GDD 7.5, Bible 6.4) |
| Marrowkin: purple, the skull banner, Boneling, Bone Archer, Grave Witch, Lich, Banshee | Goldbanner as a gryphon (A, B) or a tree (C). It is the mercenary companies: coin, contract seals, striped awnings (Bible 6.3) |
| Building set ideas: Keep, Gate, tower, barracks, archery range, Shrine, Mint, Banner (A, B) | Marrowkin's "Giant" as a stone golem (C). The launch giants are the Stitch Giant and the Bone Colossus |
| HUD ideas: hero portrait with a level badge, a skill bar, a minimap, a match timer between two team bars (all three) | HP and mana bars (B): there is no mana system (GDD 0.3 #4). Three resource counters (C): the game has gold and Favor (GDD 4.1) |
| VFX families: Strike, Heal, Explosion, Raise, Rot, Arcane, Holy, Siege Impact, Death Burst, Aura (B) | Faction heroes and heroes twice troop height. Heroes are factionless classes plus 4 Legends, human-sized (GDD 8.1, Bible 8.5) |
| The style notes in C: readable silhouettes, bold colours | Painterly rendering and the sheets' own swatches (the palette is guildhall-256, Bible 4) |
| | The mascot (C) is not in the GDD. It could be a marketing idea; it is not game content |

---

## 6. claude-pxl (Appendix B #25)

[crsolver/claude-pxl](https://github.com/crsolver/claude-pxl) (MIT, Node 22.18 or later, no dependencies; 2 commits at the time of writing) is "pixel art as code": an agent skill and CLI where Claude writes a small JavaScript file of text-grid sprites, shapes, palette ramps, outlines, palette swaps and frame patches, and builds 1× PNGs, sprite sheets with JSON, previews and GIFs. No image model is involved: every pixel is placed by the code.

| Use it for | Do not use it for |
|---|---|
| The UI kit: 9-slice frames, buttons, bars, the minimap strip, radial menus | Characters and their animations (1,640 frames): PixelLab's figures are better, and hand-coding them is slow |
| Status icons (7-11 px), small UI icons, projectiles (8-24 px) | Buildings' main art |
| Ground tiles with placed detail (Bible 2.4 bans noise; pxl's guide says the same) | Anything a PixelLab master already covers well |
| Shared damage overlays (cracks, scorch, rubble) laid over each building's full state | |
| Team-slot masks, Tier 2 palette swaps, blockouts | |

Why it helps: it is free, exact and deterministic, it locks to the palette by construction, and Claude can review and patch the code. Structures are 56 % of the PixelLab estimate, mostly one 5-generation edit per damage state; shared overlays drawn in pxl would remove most of those edits and make damage look the same across a faction. Conditions: pin a commit, as with pixelfx (AUDIT R13); load the guildhall-256 subset as its palette; set the team alpha codes 252-254 in a Python post-pass (its docs do not mention partial alpha); every output goes through `check_sprites.py`. Install it per project as a skill in `.claude/skills/pxl-pixel-art` only after you approve it.
