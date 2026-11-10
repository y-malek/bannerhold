# Necropolis

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 96×112 (the visible size / 0.96; `import_pixellab.py` pads it to the 96×120 spec canvas). 6 generations for the still, 32 for the asset with its states and loops.

### Description

Necropolis, a Marrowkin building: the faction shrine, the tallest structure after the Keep. Cold crypt stone with bone lattice and ribs, flat mausoleum cornices and broken slate, narrow slit windows with a cyan glow, pointed arch doors, cracked plinths and tomb slabs; tattered burgundy shrouds; motif: skull keystones and ribcages. Three-quarter top-down view, its roof and front wall visible, the front wall square to the camera, never corner-on, standing on a 3x3-tile plot. Team colour: bright blue banners and roof pennants. 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 96,
 "height": 112,
 "no_background": true,
 "max_colors": 20,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the marrowkin subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#008589 #00A8A5 #00CBC0 #101E39 #1E2E77 #262F0D #302355 #311E22 #3774D4 #534D6F #583A2F #587500 #68EAD8 #6B234B #70001E #716854 #746B91 #755C5D #7ECFF6 #95B000 #978AB2 #A44D6E #A7A084 #CCC7AA #D16485 #DBEB48 #FFFFFF`

`style_image`: `assets/buildings/marrowkin/necropolis/source/concept_owner.png`; `assets/buildings/marrowkin/necropolis/master.png`; `assets/buildings/marrowkin/archer_crypt/master.png`; `assets/buildings/marrowkin/bone_pit/master.png`; `assets/buildings/marrowkin/colossus_pit/master.png`; `assets/buildings/marrowkin/ghost_crypt/master.png`; `assets/buildings/marrowkin/keep_marrowkin/master.png`; `assets/buildings/marrowkin/lich_tomb/master.png`; `assets/buildings/marrowkin/mint_marrowkin/master.png`; `assets/buildings/marrowkin/rot_pit/master.png`; `assets/buildings/marrowkin/skull_tower/master.png`; `assets/buildings/marrowkin/stitchery/master.png`; `assets/buildings/marrowkin/wailing_tomb/master.png`; `assets/buildings/marrowkin/witch_crypt/master.png`; `assets/buildings/marrowkin/wither_stone/master.png`; `assets/buildings/sunmarch/archer_lodge/master.png`; `assets/buildings/sunmarch/chapel/master.png`; `assets/buildings/sunmarch/dawn_cathedral/master.png`; `assets/buildings/sunmarch/dawn_chapel/master.png`; `assets/buildings/sunmarch/gate_sunmarch/master.png`; `assets/buildings/sunmarch/keep_sunmarch/master.png`; `assets/buildings/sunmarch/knight_hall/master.png`; `assets/buildings/sunmarch/lancer_stable/master.png`; `assets/buildings/sunmarch/lantern_tower/master.png`; `assets/buildings/sunmarch/lightbow_gallery/master.png`; `assets/buildings/sunmarch/mint_sunmarch/master.png`; `assets/buildings/sunmarch/seraph_spire/master.png`; `assets/buildings/sunmarch/squire_hall/master.png`; `assets/buildings/sunmarch/sun_altar/master.png`; `assets/buildings/sunmarch/sunforge/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id necropolis --out assets/buildings/marrowkin/necropolis/master.png
```

### Then

1. construct state: the same building half built: a wooden scaffold over its lower half (edit_image_pro_flash on the master, 6)
2. d50 state: the same building at half health: cracks, a missing roof section, smoke (edit_image_pro_flash on the master, 6)
3. d25 state: the same building badly damaged: holes, fire, falling debris (edit_image_pro_flash on the master, 6)
4. destroyed state: the same building destroyed: rubble on its plot, crumbling stone with bones spilling out (edit_image_pro_flash on the master, 6)
5. idle_loop 6 frames at 6 fps: flags wave and lights flicker (animate_object (v3) on the master, 2)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

### The master (2026-11-10)

`create_image_pro_flash`, 96x112, seed 7, `max_colors` 20, the Marrowkin palette, style image: the owner-reviewed Sunmarch `dawn_cathedral` master cropped to its visible box (another faction, color_palette off). Job `4d38f2b6-167e-4b96-861c-c94777eb408a`.

> Necropolis, the Marrowkin shrine: a tall ruined crypt citadel, the tallest structure after the Keep. Three-quarter top-down view, its roofs and front wall visible from above, the front wall square to the camera and facing the viewer, no side wall showing, never corner-on, standing on a 3x3-tile plot. A stepped cluster of cold violet-grey crypt stone: a low front wall with a tall pointed arch gate lit flat spectral teal inside, two square towers at the left and right with flat crenellated tops and bone spikes, and behind them a taller central square tower with a flat crenellated top, narrow pointed windows lit flat spectral teal, crumbling broken battlements, a crooked bone scaffold of lashed bone poles along the upper walls, tattered burgundy shrouds, and tall narrow torn bright blue cloth banners on bone flagpoles on the towers. Muted, worn materials with soft three-step shading, light from the upper left; small bone and teal accents only. No glow, no light effects. No blue anywhere except the team colour on the banners. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.

From the owner's concept (source/concept_owner.png, described in words), turned to face the camera. 6 generations.
