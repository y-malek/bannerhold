# Keep (Marrowkin)

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 180×176 (the visible size / 0.96; `import_pixellab.py` pads it to the 192×192 spec canvas). 6 generations for the still, 37 for the asset with its states and loops.

### Description

Keep (Marrowkin), a Marrowkin building: the faction Keep: a fortress about six soldiers tall, flags and lights on top. Cold crypt stone with bone lattice and ribs, flat mausoleum cornices and broken slate, narrow slit windows with a cyan glow, pointed arch doors, cracked plinths and tomb slabs; tattered burgundy shrouds; motif: skull keystones and ribcages. Three-quarter top-down view, its roof and front wall visible, the front wall square to the camera, never corner-on, standing on a 4x4-tile plot. Team colour: bright blue banners and roof pennants. 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 180,
 "height": 176,
 "no_background": true,
 "max_colors": 24,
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

`style_image`: `assets/buildings/marrowkin/keep_marrowkin/source/concept_owner.png`; `assets/buildings/marrowkin/keep_marrowkin/master.png`; `assets/buildings/marrowkin/archer_crypt/master.png`; `assets/buildings/marrowkin/bone_pit/master.png`; `assets/buildings/marrowkin/colossus_pit/master.png`; `assets/buildings/marrowkin/ghost_crypt/master.png`; `assets/buildings/marrowkin/lich_tomb/master.png`; `assets/buildings/marrowkin/mint_marrowkin/master.png`; `assets/buildings/marrowkin/necropolis/master.png`; `assets/buildings/marrowkin/rot_pit/master.png`; `assets/buildings/marrowkin/skull_tower/master.png`; `assets/buildings/marrowkin/stitchery/master.png`; `assets/buildings/marrowkin/wailing_tomb/master.png`; `assets/buildings/marrowkin/witch_crypt/master.png`; `assets/buildings/marrowkin/wither_stone/master.png`; `assets/buildings/sunmarch/archer_lodge/master.png`; `assets/buildings/sunmarch/chapel/master.png`; `assets/buildings/sunmarch/dawn_cathedral/master.png`; `assets/buildings/sunmarch/dawn_chapel/master.png`; `assets/buildings/sunmarch/gate_sunmarch/master.png`; `assets/buildings/sunmarch/keep_sunmarch/master.png`; `assets/buildings/sunmarch/knight_hall/master.png`; `assets/buildings/sunmarch/lancer_stable/master.png`; `assets/buildings/sunmarch/lantern_tower/master.png`; `assets/buildings/sunmarch/lightbow_gallery/master.png`; `assets/buildings/sunmarch/mint_sunmarch/master.png`; `assets/buildings/sunmarch/seraph_spire/master.png`; `assets/buildings/sunmarch/squire_hall/master.png`; `assets/buildings/sunmarch/sun_altar/master.png`; `assets/buildings/sunmarch/sunforge/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id keep_marrowkin --out assets/buildings/marrowkin/keep_marrowkin/master.png
```

### Then

1. d50 state: the same building at half health: cracks, a missing roof section, smoke (edit_image_pro_flash on the master, 6)
2. d25 state: the same building badly damaged: holes, fire, falling debris (edit_image_pro_flash on the master, 6)
3. destroyed state: the same building destroyed: rubble on its plot, crumbling stone with bones spilling out (edit_image_pro_flash on the master, 6)
4. idle_loop 6 frames at 6 fps: flags wave and lights flicker (animate_object (v3) on the master, 4)
5. attack 6 frames at 12 fps: fires from the top (animate_object (v3) on the master, 4)
6. breach_loop 8 frames at 8 fps: the wards shatter and the outline flashes (animate_object (v3) on the master, 5)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

### The master (2026-11-10)

`create_image_pro_flash`, 180x176, seed 7, `max_colors` 24, the Marrowkin palette, style image: the owner-reviewed Sunmarch `keep_sunmarch` master cropped to its visible box (another faction, color_palette off). Job `635e5fe3-8cb1-44f8-8aac-fa3e076453c3`.

> Keep of the Marrowkin, the Bone Court's grand crypt fortress about six soldiers tall. Three-quarter top-down view, the front wall square to the camera and facing the viewer, its roofs visible from above, never corner-on, standing on a 4x4-tile plot. A broad front curtain wall of cold violet-grey crypt stone blocks with jagged spiked crenellations and a tall pointed arch gate of dark iron bars lit flat spectral teal inside, under a bone skull keystone; two square towers at the front left and right corners with spiked crenellated tops and tall narrow slit windows lit flat spectral teal; behind them a tall central crypt hall with a steep broken charcoal slate roof ringed by tall bone spikes and spires, its front gable covered by a giant ribcage of curved bone ribs; two more spiked towers at the back corners; curved bone ribs climbing the front wall; tattered burgundy shrouds; tall narrow bright blue cloth banners hanging on the front wall and towers. Muted, worn materials with soft three-step shading, light from the upper left; small bone and teal accents only. No glow, no light effects. No blue anywhere except the team colour on the banners. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.

From the owner's concept (source/concept_owner.png, described in words: the crop is larger than the canvas), turned to face the camera. 6 generations (longest side over 96 px).
