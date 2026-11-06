# Next steps after the golden sample (prepared 2026-11-05)

**Status:** preparation only. No generation spent, no reviewed art changed. Two decisions are the owner's (section 4).

The golden sample is merged and owner-reviewed (Art Bible C.8, PR #21). Production Recommendation section 8 orders
what comes next: **the hand pass on the golden sample, then one faction at a time** (its troops, its buildings, then
shared assets), each batch through the quality gates (Production Recommendation 5, Bible 21.6).

## 1. What's ready

| Ready | Where |
|---|---|
| The owner's concept images, tracked and indexed: what to take from each and what not to | `docs/art/proposals/owner-brief-2026-11-01/concepts/README.md`; Bible 1.4 |
| **A concept crop for 49 assets**: all 29 faction troops, the 8 hero classes, the Builder, the four Keeps, the Dawn Cathedral, the Necropolis and the Ironjaw Den (with its state strip); signature poses for 4 heroes and 2 Legends | `<asset>/source/concept_owner.png` (`signature_concept_owner.png`, `states_concept_owner.png`); made by `docs/art/proposals/owner-brief-2026-11-01/crop_concepts.py` |
| Every brief names its references, best first: the owner's concept, then the shared skeleton or the faction's owner-reviewed masters (the Rook for guild heroes, the Squire Hall's camera and finish for buildings) | `docs/art/PIXELLAB_PLAN.md`, `assets/manifests/pixellab_plan.json` |
| The working methods found in the review | Key-posed attacks (Bible C.8, round 2); `tools/art/stabilize_clip.py` for big bodies (round 3); buildings' loops made from the master (`hall_loops.py`) |
| PixelLab: **1,505 generations** left in this cycle (resets 2026-12-05) | `get_balance`, 2026-11-05 |

## 2. The hand pass on the golden sample

Lone ("orphan") pixels in the reviewed troops, all frames together, from `check_sprites.py` (it counts them on troops
only; more than 6 in a frame fails):

| Asset | Orphan pixels | Worst clips | Walk frames over the drift rule |
|---|---:|---|---:|
| Skullsplitter | 2,284 | attack 623, walk 582 | 2 (and idle 1) |
| Squire | 1,243 | walk 333, attack 303 | 2 |
| Boneling | 486 | walk 126, attack 99 | 5 (and idle 1) |
| Captain Rook, Bone Colossus, War Mammoth | not counted (not troops) | | 2, 4, 2 |
| Squire Hall | not counted | | 0 |

Two ways to do it (Bible 21.2 step 4, Production Recommendation risk 2):
- **A. Automatic first pass, then by hand.** Re-import each clip from its kept raw frames with
  `import_pixellab.py --strip --fix-orphans` (lone pixels take their commonest neighbour's colour, down to 6 a frame).
  Then the owner or an artist finishes faces, weapon tips and walk contacts in Aseprite. It's quick, but it changes
  reviewed art, so the owner looks again at 1080p.
- **B. By hand only**, in Aseprite. Slower; nothing changes without an artist's eye.

The walk-drift rule (bounding box moves more than 1 px between frames) flags walks the owner called "good for now".
A walk's legs swing, so the box moves. The rule should measure the body (above the legs) instead. That's a tool fix,
not art.

## 3. The first faction batch

Generations before retries, from the plan. Gate 3 measured about ×1.5 in retries for characters; buildings aren't
measured yet.

| Faction | Characters | Buildings | Total | With ×1.5 | Already approved |
|---|---|---|---:|---:|---|
| **Sunmarch** | 8 troops 92, Valen 23 | 14: 391 | **506** | about 760 | Squire, Squire Hall |
| Marrowkin | 7 troops 78, Sable 23 | 15: 418 | 519 | about 780 | Boneling, Bone Colossus |
| Brimhorn | 7 troops 78, Borr 23 | 15: 418 | 519 | about 780 | Skullsplitter, War Mammoth |
| Goldbanner | 7 troops 77 | 17: 384 | 461 | about 690 | Captain Rook |
| Guild | 8 heroes 160, the Builder 9 | | 169 | about 250 | |

(Sunmarch troops: Sun Knight 10, Bowman 10, Lightbow 10, Acolyte 10, Dawn Priest 10, Dawn Lancer 12, Sun Seraph 13,
Trebuchet 17 = 92, plus Valen's 23.)

**Recommendation: Sunmarch first.** It has two approved assets that set its style (the Squire for its troops, with
the Sun Knight sharing its skeleton; the Squire Hall for its buildings). It's the example faction in most of the
owner's concept sheets, so its references are the strongest. One faction (about 760 with retries) fits this cycle's
1,505 with room for a second faction's troops.

Order inside the batch:
1. **Troops (1a):** the Bowman and the Acolyte first (the Lightbow and the Dawn Priest share their skeletons), then
   the Sun Knight (on the approved Squire's), the Lightbow and the Dawn Priest; then the Trebuchet, Dawn Lancer and
   Sun Seraph (siege and Elites); then Valen.
2. **Buildings (1b):** the Keep first (it sets the House's architecture), then the 13 others with their states as
   edits.
3. Each half goes through the gates, then the owner's 1080p review in a scene like `tests/art_lab/golden_review.gd`.

## 4. Decisions for the owner

1. **Which faction first?** **Decided (owner, 2026-11-05): "Sunmarch first".** Batch 1a starts with the 8 troop
   masters, shown to the owner beside their concepts before any animation is generated.
2. **The hand pass: A or B?** (Section 2.)

## 5. Batch 1a: the Sunmarch troop masters (2026-11-05)

**v1** was generated palette-locked with no style image. Pro Flash refuses a style image larger than its canvas
(a 240 px concept crop for a 24x36 master), so each concept's design went into the prompt in words. Owner's review:
"the units seem fine but they need to be refined more and be true detailed pixel art"; "the units in the golden
sample were better looking". At 7x zoom, v1 was flat (the Bowman used 9 of its 14 colours), gold-heavy (every
prompt repeated "gold trim on the top planes") and speckled.

**v2** (kept): the same designs in **short golden-style prompts** ("muted, worn materials with soft three-step shading,
light from the upper left; small gold accents only") with an **owner-reviewed master as Pro Flash's style image**,
which carries the golden finish. A test on the Bowman showed the style image does the work: the same prompt without
it came back as busy as v1. The reference must fit inside the canvas, and it sets the figure's size, so each unit takes
the largest approved master that fits:

| Unit | Style image | Visible | Team slot | Note |
|---|---|---|---:|---|
| Bowman | golden Squire | 21x34 | 8.2 % | |
| Acolyte | golden Squire | 22x34 | 7.3 % | |
| Lightbow | golden Squire | 19x34 | 5.6 % | thin stripe: widen in the hand pass (21.2 step 4) |
| Dawn Priest | golden Squire | 20x37 | 8.1 % | |
| Sun Knight | golden Squire | 29x40 | 5.6 % | thin stripe: widen in the hand pass |
| Dawn Lancer | golden Squire | 64x48 | 7.5 % | |
| Sun Seraph | golden Squire | 32x50 | 5.3 % | **3 px under its 53 px spec** with every reference and seed tried: owner's call |
| Trebuchet | War Mammoth (finish only, not its colours) | 81x82 | 2.4 % | siege: pennants and crew carry the team colour; the Squire Hall as style gave a cleaner engine 5 px short |

**The rule for the rest of the roster:** brief each master with the golden prompt style and the largest approved
master that fits its canvas as `style_image` (`color_palette` on for the same faction, off for another). Generations for
batch 1a masters: 165 (v1 95, v2 70), 1,340 left in this cycle. Every try is kept in each asset's `source/`
(`master_v1.png`, `master_r*.png`, `master_v2*.png` and the raw `pixellab_pro_flash_*.png`).

Review sheets: `docs/art/batch1a/lineup_with_golden_squire.png` (the eight beside the golden Squire at 3x and 1x),
`masters_troops.png`, `masters_heavy.png` (concept, master at 1x, team A and team B). Next, after the owner's review:
the hand pass (lone pixels, thin team stripes), then the animations (key-posed attacks, Bible C.8).

## 6. Hand pass on the batch 1a masters (2026-11-05)

Owner: "Yes, hand pass next". Done on the masters, before animation, because every clip is generated from its master.
The new `tools/art/hand_pass.py` does the mechanical part by the Bible's rules:
- **Lone pixels (2.4):** each one merges into the neighbour nearest in tone, then the commonest, least distinct first,
  until at most 6 are left. The eyes and glints are the most distinct, so they survive. Nearest in tone matters:
  merging into the commonest neighbour first pulled the Sun Knight's speckled highlights into the dark plate around
  them.
- **Inner lines (2.2):** outline-navy pixels inside the figure take a darker shade of their own material, two steps
  down, using only colours the sprite already has. The tier colour budget still holds.
- **Thin team stripes (4.4):** widened one column on the shadow side (Lightbow, Sun Knight, Sun Seraph).
- **Unchanged:** the outer outline, silhouette and canvas. Each pre-pass master is kept as
  `source/master_v2_before_hand_pass.png`.

| Unit | Lone pixels | Team slot | `check_sprites.py` |
|---|---|---:|---|
| Bowman | 45 to 6 | 8.2 % | OK |
| Acolyte | 57 to 6 | 7.3 % | OK |
| Lightbow | 60 to 6 | 7.1 % | OK |
| Dawn Priest | 57 to 4 | 8.1 % | OK |
| Sun Knight | 86 to 6 | 6.5 % | OK |
| Dawn Lancer | 112 to 6 | 7.8 % | OK |
| Sun Seraph | 166 to 6 | 7.0 % | height 50 of 53 (owner's call, section 5) |
| Trebuchet | 389 to 8 | 2.5 % | OK (lone-pixel limit applies to troops) |

Status: `cleaned`. Still by eye, for the owner: the Lancer's horse neck keeps a checker pattern, which is dithering
(2.4 bans it on standard troops; the Lancer is an Elite). Sheets: `docs/art/batch1a/hand_pass_*.png` (before and
after) and the refreshed `lineup_with_golden_squire.png`. The same tool can clean the golden sample and the animation
strips (`--frame-width`). Next: the animations.

## 7. Batch 1a animations (2026-11-05)

Owner: "the only thing i would edit is the angel's halo above their head. they should be golden or yellow from the
color palette, other than that start animations". The halo is gold (#FAC053 on top, #EFA323 below), and the Seraph's
50 px height is accepted with the rest of her master.

| Clip | Route | Notes |
|---|---|---|
| Idle, walk, death | `animate_image` on the cleaned master | Idles pinned at both ends where the first try drifted (Bowman, Lightbow, Lancer, Seraph). The Bowman's bow still moved, so his idle is made from the master: the body sinks 1 px, nothing else moves |
| Attack | Key-posed: `edit_image_pro_flash` wind-up and impact keys, `animate_image` between pinned ends | Frames with painted swooshes, sparks or arcs skipped. The Seraph's cast returns along its own path, because both generated recoveries painted gold arcs off her halo |
| Hit | Troops: the shader (GDD v2.9). Lancer and Seraph: 3 frames pinned to the master. Trebuchet: procedural (Bible 15) | |
| Seraph signature | Key-posed blessing (arms raised, wings spread) | Her attack is the arcane cast (`balance.json`) |

Then every clip goes through the same `hand_pass.py` as the masters. The Seraph's halo is the master's, put back at the
head's offset in every frame (`docs/art/proposals/golden-sample-2026-11/seraph_halo.py`): the import outlines a 1 px
ring navy, and the generator moved or dropped it. Flying stones and stray rings leave as islands (effects layer).
Every raw frame, key and segment is kept in each asset's `source/`.

- **Cost:** 154 generations for the animations, 1,186 left in this cycle. Batch 1a in all: 319, against the 506
  planned before retries.
- **Checks:** `check_sprites.py` passes every clip. The exceptions are the walk-drift rule, which measures the whole
  bounding box, so swinging bows, lances and wings trip it (flagged for review in section 2), and the Seraph's
  accepted height.
- **Review:** `godot --path . --script res://tests/art_lab/golden_review.gd -- --set sunmarch` plays every clip
  in both teams at ×2. Capture: `docs/art/batch1a/sunmarch_review_960x540.png`. Status: `reviewed`
  (below).

**Owner review (2026-11-05): "All good".** The eight batch 1a units are `reviewed`, and Sunmarch now has 9 reviewed
troops with the golden Squire. Next in the batch (section 3): Valen the Bright (the Legend), then batch 1b, the 14
Sunmarch buildings with the Keep first.

## 8. Valen the Bright (2026-11-05)

- **v1 master:** gilded trim on steel. Owner: "He needs to be more majestic and unique than the other units to stand
  out."
- **v2 master:** a gilded paladin in his class colour (Brightshield's radiant gold), with big white helm wings, the sword
  raised in salute, a white cape lined in team blue and a sunburst tower shield (Bible 7.4). The finish comes from the
  reviewed Sun Knight as style image, without its colours: the Captain Rook as style speckled the gold. Owner: "Use it,
  animate". The wing tips stand 3 px above the old spec, so `art_specs.json` now gives him body 41 with a note, as the
  Skullsplitter's horns have.
- **Clips:** idle, walk, attack, hit, death, cast, deploy, the Challenge signature (taunt: sword raised, shield thrust
  out) and the Sunrise Legend signature (kneels with the sword planted, rises with it lifted to the sky), all
  hand-passed. Retreat is the walk mirrored. The portrait is a UI asset, made with the UI.
- **Painted light:** PixelLab painted holy light on him in most segments (blade arcs, bursts, beams). So each clip is
  built from its clean frames, with holds, and the light stays on the effects layer. His hit is a procedural recoil from
  the master, because both generated hits painted beams.
- **Cost:** 79 generations for Valen in all (masters 30, clips 49); 1,107 left in this cycle.
- **Checks:** the team-leak rule flags the frames where his cape spreads. The red-team copies show only the cape lining
  and the sash in red, as his spec intends. Like the walk-drift rule, it needs refining: compare team pixels per part,
  not per frame.

**Owner review (2026-11-05): "All good".** Valen is `reviewed`. With him, every Sunmarch character is reviewed: 9 troops and the Legend. Next: batch 1b, the 14 Sunmarch buildings, with the Keep first.

## 9. Batch 1b: the Sunmarch Keep (2026-11-05)

- **Master:** made from the owner's concept (cream stone castle, four towers with navy cones, a gold sun gable, blue
  banners), turned to face the camera, in the approved Squire Hall's materials. No style image, because no reviewed
  asset is near its 192 px size. Five candidates on two canvas sizes: at 180×176 they came out 9–14 px short; at
  188×188 seed 13 landed at 167 px (spec 166 + 2). Hand pass: lone pixels 1,579 to 19, with the masonry kept.
- **States:** half health, badly damaged and destroyed, as edits of the master. Physical damage only; fire and smoke
  are pooled effect loops on top (Bible 14.5). The Keep has no construction state.
- **Loops:** from the master (`docs/art/proposals/golden-sample-2026-11/keep_loops.py`), the parts found
  automatically:
  - **idle:** 5 pennants wave, 4 banner hems ripple, the windows flicker;
  - **attack:** the gable sun charges and releases (the Astral shot is an effect);
  - **breach:** the outline pulses dark gold, gold, bright gold and back, once a second (8 frames at 8 fps). It was a
    4-frame blink, four flashes a second, until the owner found it "quite fast" (2026-11-05).
- **Review:** `docs/art/batch1b/keep_loops.gif` (the loops at their fps, ×2) and `keep_states.png`. A 192 px
  building doesn't fit the review scene's rows.
- **Cost:** 48 generations (master 30, states 18).

**Owner review (2026-11-05): "All good, but the breach animation is quite fast, so slow it down and proceed."** The
breach is slowed (above). The Keep's re-check of the breach goes with the next review.

## 10. Batch 1b: the other Sunmarch building masters (2026-11-05)

- **Route:** Pro Flash, palette-locked, the golden-style prompt with each building's Bible 14.2 hook in Sunmarch
  materials (14.1), the front wall square to the camera. The approved Squire Hall master (70×62 crop) is the style
  image wherever it fits the canvas. The Lantern Tower (48 px wide) and the Sun Altar (68×60) had none, and neither
  did the first tries of the 96 px buildings.
- **T2 halls are edits of their T1 master** (GDD 13.3): the Knight Hall of the approved Squire Hall (a banner tower),
  the Lightbow Gallery of the Archer Lodge (a two-level gallery), the Dawn Chapel of the Chapel (a spirelet and two
  braziers). If the owner changes a T1, its T2 is edited again from the new one.
- **Installed (`master.png`, `manifest.json`, `prompt.md`, status `cleaned`):** 12 masters, hand-passed. Nine are
  within the 2 px height tolerance. Three are outside it and are for the owner:
  - **Lightbow Gallery and Dawn Chapel, +5 px:** the T2 addition is the extra height. Two edits each came out 5–6 over.
    Either accept them with a T2 spec note (body +5), or edit them again to a lower gallery and spirelet.
  - **Mint, −4 px:** three tries landed at −3, +5 (with a roof turret) and −4. Either accept, or try once more.
- **Open choices** (`docs/art/batch1b/sunmarch_open_choices.png`):
  - **Dawn Cathedral:** the installed version (−2 px) or an edit adding the owner concept's central crossing spire
    (+6 px, nearer the concept, kept at `source/master_spire.png`).
  - **Gate:** not installed. Two tries (`source/master_s0.png`, `master_s7.png`) read as a tower, an arch and a
    tower stacked top to bottom, with the arch facing the camera. Units cross it left to right (14.6), and it must
    split into three Y-sorted pieces. The question is whether the front-facing arch is an acceptable shorthand, or
    whether the gateway should be drawn side-on as a passage between the towers.
- **Review sheets:** `docs/art/batch1b/sunmarch_building_masters.png` (×3, by row) and `sunmarch_buildings_lineup.png`
  (×2, with the Keep and a Squire for scale).
- **Next, after the owner's review:** states (construct, d50, d25, destroyed) as edits of each master, and loops made
  from the master like the Squire Hall's and the Keep's.
- **Cost:** 137 generations (1,059 to 922 left until 2026-12-05).

**Owner review (2026-11-06): "Approve, build states".** The 12 masters are approved as installed, with the Dawn
Cathedral without the central spire. The three heights outside tolerance (Lightbow Gallery and Dawn Chapel +5 px, Mint
−4 px) were accepted with them. Each manifest records the exact offset as a `height_exception`, and `check_sprites.py`
reports that offset as a note, not an error; any other height still fails. The spec bodies are unchanged. The Gate stays
open.

### States (2026-11-06)

- **Route:** construct, d50, d25 and destroyed for each of the 12, as edits of the master, like the Squire Hall's and
  the Keep's. `full` is the master. Prompts name each building's own parts: the belfry leans, the trebuchet arm snaps,
  the Seraph's wings fall, the coin sign hangs. Physical damage only; fire and smoke are pooled effects (14.5).
  Strip-imported on the master's colours and floor row, then hand-passed.
- **One redo:** the Archer Lodge's construct state drew its lower walls in navy. It was redone with the cream stone
  named; the first try is kept at `source/construct_v1.png`.
- **Known and kept:**
  - The construct states have no banners yet, so no team colour, as on the Squire Hall. `check_sprites` notes it.
    Ownership under construction is read from the socket and the build bar.
  - The Lantern Tower's construct state kept its banner. The two Elite Hall compounds kept theirs on the finished
    lower wall.
  - At d25 the Knight Hall's banner tower and the Lightbow's gallery still stand, damaged rather than fallen.
- **Review sheet:** `docs/art/batch1b/sunmarch_building_states.png` (×2: one row per building, construct to
  destroyed, the approved Squire Hall first).
- **Cost:** 249 generations (48 edits and one redo; 922 to 673 left).
- **Next:** loops made from each master (idle, spawn pulse, the tower's attack, the altar's trigger, the Mint's
  income, the Cathedral's raise), like `hall_loops.py` and `keep_loops.py`. Then the Gate, once its design is settled.

**Owner review (2026-11-06): "Approve, build loops".** The states are approved.

### Loops (2026-11-06)

- **Route:** made from each master by `docs/art/proposals/golden-sample-2026-11/building_loops.py`. As with the
  Squire Hall and the Keep, only parts move and nothing is redrawn (14.7, 21.4). No generations.
- **Parts found automatically:**
  - pennants: team cloth that flies, with most of its edge open sky; team shields on racks and walls stay still;
  - banners: tall team cloth, counted together with the gold sun drawn on it;
  - window light: gold clusters of 8–80 px;
  - the door: the wooden piece at the foot of the front wall;
  - the focus to charge: the lantern, the sun disc, the coin sign, or the rose window (all its spoked clusters together).
  Three doors are measured by hand (`DOOR_BOX`): the Knight Hall's wood touches its weapon racks, the Lightbow's search
  found the quiver stand, and the Lancer Stable's gate is stone.
- **Clips (art_specs frames at fps):**

  | Buildings | Idle loop | Action clip |
  |---|---|---|
  | Barracks, T2 halls, Sunforge, Elite Halls | 4 @ 6: pennants wave, banner hems ripple 1 px, windows flicker | spawn_pulse 4 @ 12: the door opens a 3 px crack for two frames (the Squire Hall's softened pulse), the banners snap |
  | Lantern Tower | 4 @ 6 | attack 4 @ 12: the lantern flares to a full white core and fades (the shot is an effect) |
  | Sun Altar | 4 @ 6 | trigger 6 @ 12: the sun disc charges to white and the corner lanterns brighten |
  | Mint | 4 @ 6 | income 4 @ 12: the coin sign glints |
  | Dawn Cathedral | 6 @ 6 | raise 12 @ 12: the rose window slowly charges to white and every window brightens |
- **Checks:** every strip passes `check_sprites.py`, including bounds drift and the team-leak rule.
- **Review:** `docs/art/batch1b/sunmarch_building_idle.gif` and `sunmarch_building_actions.gif` (×2, 4×3 grid; each
  action plays at 12 fps, then rests on the master).
- **Status:** all 12 are `animated`, waiting for the owner's review. With them and the Keep, every Sunmarch building
  but the Gate has its master, states and loops.

**Owner review (2026-11-06):** the idle loops are "what I like the most", but the building actions are "clunky and not
what I need". The Lancer Stable's spawn pulse looked glitchy because its gate is stone, with no door to open.
**Decision (owner's choice: effects only):** a building draws only its idle loop. When it acts, it keeps idling and
the effects layer shows the action: the unit walking out, a flare at the lantern or altar, coins at the Mint, light at
the rose window. Applied as Bible 14.8 and 7.6, Appendix B #31, and `art_specs.json` 1.3.1 (the action clips are gone
from every building kind but the Keep's).

- The 12 action strips and the Squire Hall's approved spawn pulse moved to each `source/` as `<clip>_retired.png`;
  their manifests list them under `retired_animations`. `building_loops.py` now makes idle loops only, pixel for pixel
  the same as the approved ones. `hall_loops.py` writes the spawn pulse to `source/` only.
- All 12 buildings are `reviewed`: master, states and idle loop.
- The Keep keeps its reviewed attack (the gable sun) and its Breach pulse. The breach marks a match state, not an
  action. **Owner, 2026-11-06: "Keep it as is"**: the Keep's attack stays a drawn clip (14.7).
- The new buildings' `source/` folders, the Keep's and the Gate's got the `.gdignore` that keeps Godot from importing
  the raw candidates. Only the Squire Hall had one.
- Plan and register rebuilt (4,248 generations before retries). Data validation, the 28 art-tool tests, the sprite
  checks and the Godot suite (52) pass.
- **Next:** the building action effects belong with the effects work (Bible 13.6, 23). Then the Gate, once its design
  is settled.

## 11. Batch 1b: the Sunmarch Gate (2026-11-06)

- **Design (owner: "front-facing arch is better i guess"):** stacked top to bottom, as the path crosses it left to
  right. A north tower stands behind a wide crenellated gatehouse whose arch faces the camera, with the portcullis
  raised. A south tower stands in front of the arch. One pennant, on the north tower.
- **Master:** `source/master_s13.png` (72×152, seed 13, Squire Hall style image), hand-passed. Earlier and later tries
  are in `source/`:
  - s0: 9 px over, and the south pennant stretched into a bar;
  - s7: narrow, the arch on thin legs, the pennant smeared;
  - s21: 7 px short;
  - h156: two front towers, which breaks the three pieces.
  **Height:** 148 px is 3 under the spec's 151, 1 px outside the tolerance, for the owner to decide.
- **States:** d50, d25 and destroyed as edits of the master (physical damage only). At destroyed, two gatehouse stumps
  and rubble remain, with the passage open; the north tower has fallen.
- **Pieces (Bible 14.6)** by `docs/art/proposals/golden-sample-2026-11/gate_pieces.py`, as `<piece>_<state>.png` on the
  full 72×168 canvas, so all three share the Gate's origin:
  - **north_tower:** the rows above the gatehouse, within the tower's own columns;
  - **south_tower:** the tower grown from the bottom row (open passage separates it from the gatehouse inside the arch),
    plus everything below the gatehouse;
  - **portcullis:** the gatehouse.

  Each sorts on the row under its lowest pixel: 65, 121 and 165. The cut is made on the master and used for every
  state, and the pieces add back up to each image exactly. The fallen north tower has no destroyed file (`null`).
- **How units read:** a unit just behind the gatehouse shows through the open arch. Units crossing in front of the
  gatehouse pass beside the south tower, and behind it where they cross its columns (`docs/art/batch1b/sunmarch_gate.png`,
  the Y-sort demo). That is the front-facing arch's shorthand; the game decides where on the path units walk.
- **No animation** (14.6). Its banners could share the buildings' idle loop if wanted.
- **Cost:** 36 generations (three tries 18, states 18; 673 to 637 left).

**Owner review (2026-11-06): "Approve the Gate".** The Gate is `reviewed`, its height (−3 px) accepted as a
`height_exception`. With it, every Sunmarch building is reviewed except the Keep, which waits only for a look at its
slowed breach (`docs/art/batch1b/keep_loops.gif`).

## 12. Sunmarch in the game: the match viewer (2026-11-06)

**Owner: "Sunmarch's slow breach is fine, begin with in-game sunmarch".** The Keep is `reviewed`, so every Sunmarch
asset is. Owner choices: watch AI vs AI first, in a Sunmarch mirror.

- **What runs:** `view/match_view.tscn`, now the project's main scene, so Play in Godot opens it. The Architect AI
  plays both sides of the real simulation, drawn with the reviewed art:
  - troops with walk, attack and death, enemies mirrored and in red through the team shader;
  - halls from scaffold to their idle loop, then d50, d25 and rubble; T2 halls after an upgrade;
  - the Lantern Tower, the Cathedral, the Elite Halls, the Mint;
  - the Keep with its attack and Breach loop;
  - the Gate in its three Y-sorted pieces.
  See `view/README.md` for the controls and how each piece reads the simulation.
- **Placeholders:** the ground (no environment art yet), the guild heroes and the builder (labelled markers), and shot
  streaks instead of projectiles. The building action effects (14.8) are still to make.
- **Checks:** `tests/view_smoke.gd` (now in CI, after a texture import) follows 5 simulated minutes and confirms the
  view leaves the match unchanged (300 checksums equal a plain run). `tests/view_capture.gd` saves review frames to
  `out/view/`.
- **Finding for the owner, the base is crowded:** the build sockets sit 2.25 tiles apart (`balance.json`
  `match.buildings.sockets`), but a hall's art is about 3 tiles wide. The Keep's art (8 tiles) also spreads over the
  first socket column. So neighbouring halls overlap, and halls near the Keep hide partly behind it. The Y-sorting is
  right. The spacing is a layout question for the GDD (3.1, 17 #9; Bible 10.2's grid proposal differs from the data),
  not changed here.

**Owner, after watching it (2026-11-06):** "this space should be wider and also the buildings should not overlap each
other. Applay grid system"; "the units seem to have huge health bars"; "the keep premise ... be big"; "the
buildings should be clickable to upgrade and allow for multi selection"; "the mechanics that exist in castle fight
should be there"; and the Gate "should be rendered facing the lane".

- **The base grid** (GDD v2.13, `balance.json` v0.5.1, Bible 10.2, Appendix B #32): each socket sits in a cell the size
  of its art, with half-tile streets between cells. The Keep premises are 22 tiles deep (were 6). The validator fails
  any layout whose art cells overlap.
- **Faster kills** (`balance.json` v0.5.2, `match.unit_damage_mult` 3; GDD 15.4 #18): units die 3× faster, and heals
  keep pace. Duels take about 20 s instead of a minute; match length is unchanged.
- **You play blue** (`view/player_controls.gd`):
  - build on any plot, select with click, Shift-click, a dragged box or a double-click, then upgrade (U) or repair (R)
    everything selected;
  - click the Keep for the armory, boons, Wrathfall and hero buy-backs;
  - F hands your side to the AI.
- **Gate:** back to `review_requested_changes`, to redraw side-on, facing along the lane.

## 13. The Gate facing the lane, and Marrowkin batch 2a masters (2026-11-06)

**Owner: "Redraw the gate and proceed with the Marrowkin afterwards".**

### The Gate, redrawn

- **Design:** the wall crosses the road from top to bottom, its wall-walk seen from above, with a round tower at each
  end. The gatehouse's tunnel opens to the left and right, with raised portcullis teeth (`source/master_side_c31.png`,
  72×156, seed 31). Seven tries:
  - a3 and a11 turned the arch back toward the camera;
  - b5 was side-on but 7 px short, with no exit on the right;
  - b17 mixed both;
  - c5 was 5 px over;
  - c23 was like c31, with smaller arches.
  The front-facing Gate, with its states, pieces and manifest, is kept in `source/front_facing/`.
- **States:** d50, d25 and destroyed, as edits of the new master.
- **Pieces:** `gate_pieces.py` now finds the gatehouse as the first row clearly wider than the north tower. It cuts by
  rows when a wall-walk joins the south tower to the gatehouse, so the gatehouse piece holds the whole block (rows
  66–108) and hides a unit in its tunnel. Sort rows: 66, 109, 165.
- **In the match:** near a Gate the view draws units narrowing into its tunnel floor (`passage_row` 106 in its
  manifest, view only). Review sheet: `docs/art/batch1b/sunmarch_gate.png`; the old one is
  `sunmarch_gate_front_facing.png`. Bible 14.6 updated.
- **Cost:** 60 generations. **Status:** `cleaned`, for the owner's review.

### Marrowkin batch 2a: the troop and Legend masters

- **Masters:** 7 troops (Bone Archer, Ghost Archer, Grave Witch, Lich, Rotbelly, Banshee, Stitch Giant) and the Legend,
  Sable the Pale Queen, beside the approved Boneling and Bone Colossus.
- **Method:** each is drawn from the owner's concept crop (Sable has none), in the golden finish. The style image is the
  approved Sunmarch master of the same size, with colour transfer off (another faction), and the Marrowkin palette is
  locked:
  - Bowman for the Bone Archer;
  - Lightbow for the Ghost Archer;
  - Dawn Priest for the Grave Witch;
  - Sun Knight for the Lich, Rotbelly and Banshee;
  - Valen for Sable.
  The ghosts use Marrowkin's spectral teal, never the team blue.
- **Team colour:** the Lich's sash, Rotbelly's belt and the Stitch Giant's loincloth came out teal, so they would not turn
  red. The new `tools/art/team_cloth.py` recodes a cloth's connected pieces to the team ramp, leaving small accents such
  as eyes. An edit with palette correction cannot recolour: it holds the source's colours.
- **Stitch Giant:** every style reference that fit sized it short, so it has no style image, on a 60×80 canvas
  (`master_t7`). Kept as an alternative: `master_w7.png`, with a clearer tombstone but 5 px short.
- **For the owner:**
  - Rotbelly's skin is grey-brown, not the concept's green. Marrowkin's greens are the bright toxic ramp, which would
    dominate a body that size.
  - The Bone Archer's team strap is small (1.8 %).
- **Review sheet:** `docs/art/batch2a/marrowkin_masters.png` (concepts above, masters ×3 below, the approved Marrowkin
  units and a Squire for scale).
- **Cost:** 70 generations (8 masters 40, fixes 30). 507 are left until 2026-12-05; Marrowkin's animations come next,
  after the owner's review.

### Marrowkin batch 2a: the animations

- **Owner:** the masters were approved ("All good, animate"), grey-brown Rotbelly included.
- **Clips:** 40 strips across the 8 units, each hand-passed per frame, with the picks and job ids in each manifest
  (`review_status` `reviewed`: the owner approved them, "Approve, commit and PR"):
  - every troop: idle 4, walk 6, attack 6, death 6 (Rotbelly 8). Hit is the shader flash, except the Banshee, Stitch
    Giant and Sable, who have a short recoil strip;
  - the Banshee's wail signature; Sable's cast, signature, Legend signature and deploy.
- **Fixes made while assembling:**
  - Rotbelly's attack is key-posed (wind-up and impact edits, three pinned segments), because one clip turned the
    cleaver into a pickaxe. The Stitch Giant's attack and death skip the frames where the maul became a swoosh or a
    sledgehammer.
  - Painted rings, orbs and lightning above Sable's head (and specks above the Banshee in her walk) are cut away; the
    effects layer carries them (Bible 14.8). Her first Legend signature drew a ring on her body and was re-rolled.
  - The Ghost Archer and Banshee never fell in their generated deaths, so they dissolve procedurally from the feet up.
  - Recoil hits are pasted straight, not blended, so the team codes in the alpha stay exact.
- **Checks:** `check_sprites.py` is clean except bounds drift on the hovering ghosts and the Banshee's trailing wisps, the
  known false positive for a bobbing figure.
- **Left for the owner's eye:** Sable's deploy is a quiet rise (the effects will do most of the work); a small white wisp
  in one Ghost Archer walk frame.
- **Review sheet:** `docs/art/batch2a/marrowkin_clips.gif` (team A, ×2, at each clip's fps) and
  `marrowkin_clips_still.png`.
- **Cost:** 64 generations. 443 are left until 2026-12-05. Marrowkin's buildings (about 470) wait for the refill.
