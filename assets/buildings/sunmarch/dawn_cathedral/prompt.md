# Dawn Cathedral

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 96×112 (the visible size / 0.96; `import_pixellab.py` pads it to the 96×120 spec canvas). 6 generations for the still, 32 for the asset with its states and loops.

### Description

Dawn Cathedral, a Sunmarch building: the faction shrine, the tallest structure after the Keep. Pale dressed stone with gilded bronze fittings, navy slate roofs, tall and pitched, with spires, tall arched windows with warm light, square doors with a sun lintel, plinths and steps; tall narrow ivory banners with a gold sun; motif: the sun disc and lantern cages. Three-quarter top-down view, its roof and front wall visible, the front wall square to the camera, never corner-on, standing on a 3x3-tile plot. Team colour: bright blue banners and roof pennants. 1 pixel dark navy outline, transparent background.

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

`palette`: the sunmarch subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#101E39 #1E2E77 #203453 #252B34 #324C6D #3774D4 #40261E #466587 #4E535B #583A2F #7699B8 #7B7E85 #7ECFF6 #884025 #896555 #8A561C #92B4CF #AAADB2 #B0CFE5 #B8724E #BB957F #DDDEE1 #E0AA87 #EFA323 #F0C8AB #FAC053 #FFFFFF`

`style_image`: `assets/buildings/sunmarch/dawn_cathedral/source/concept_owner.png`; `assets/buildings/sunmarch/dawn_cathedral/master.png`; `assets/buildings/marrowkin/archer_crypt/master.png`; `assets/buildings/marrowkin/bone_pit/master.png`; `assets/buildings/marrowkin/colossus_pit/master.png`; `assets/buildings/marrowkin/ghost_crypt/master.png`; `assets/buildings/marrowkin/keep_marrowkin/master.png`; `assets/buildings/marrowkin/lich_tomb/master.png`; `assets/buildings/marrowkin/mint_marrowkin/master.png`; `assets/buildings/marrowkin/necropolis/master.png`; `assets/buildings/marrowkin/rot_pit/master.png`; `assets/buildings/marrowkin/skull_tower/master.png`; `assets/buildings/marrowkin/stitchery/master.png`; `assets/buildings/marrowkin/wailing_tomb/master.png`; `assets/buildings/marrowkin/witch_crypt/master.png`; `assets/buildings/marrowkin/wither_stone/master.png`; `assets/buildings/sunmarch/archer_lodge/master.png`; `assets/buildings/sunmarch/chapel/master.png`; `assets/buildings/sunmarch/dawn_chapel/master.png`; `assets/buildings/sunmarch/gate_sunmarch/master.png`; `assets/buildings/sunmarch/keep_sunmarch/master.png`; `assets/buildings/sunmarch/knight_hall/master.png`; `assets/buildings/sunmarch/lancer_stable/master.png`; `assets/buildings/sunmarch/lantern_tower/master.png`; `assets/buildings/sunmarch/lightbow_gallery/master.png`; `assets/buildings/sunmarch/mint_sunmarch/master.png`; `assets/buildings/sunmarch/seraph_spire/master.png`; `assets/buildings/sunmarch/squire_hall/master.png`; `assets/buildings/sunmarch/sun_altar/master.png`; `assets/buildings/sunmarch/sunforge/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id dawn_cathedral --out assets/buildings/sunmarch/dawn_cathedral/master.png
```

### Then

1. construct state: the same building half built: a wooden scaffold over its lower half (edit_image_pro_flash on the master, 6)
2. d50 state: the same building at half health: cracks, a missing roof section, smoke (edit_image_pro_flash on the master, 6)
3. d25 state: the same building badly damaged: holes, fire, falling debris (edit_image_pro_flash on the master, 6)
4. destroyed state: the same building destroyed: rubble on its plot, clean breaks and fallen masonry (edit_image_pro_flash on the master, 6)
5. idle_loop 6 frames at 6 fps: flags wave and lights flicker (animate_object (v3) on the master, 2)
<!-- plan:end -->

## The master (2026-11-05)

`create_image_pro_flash (palette-locked, with the approved Squire Hall master (70x62 crop) as style image, color_palette on)`, 96x116, seed 7, the Sunmarch palette. Job `47e45942-17a5-4c06-afce-db1fe0285935`.

> Dawn Cathedral, the Sunmarch shrine, the tallest building after the Keep, wide and grand. Three-quarter top-down view, its roofs and front facade visible, the front facade square to the camera and facing the viewer, no side wall showing, never corner-on, standing on a 3x3-tile plot. A broad grand cathedral of warm cream dressed stone: a tall front facade with a central pointed gable holding a large round gold sun rose window, two tall spired bell towers with steep navy slate cones and gold finials on either side, low side chapels with navy slate roofs beyond the towers, a tall arched double door under a gold sun lintel at the top of wide stone steps, tall narrow arched windows glowing warm gold, slender buttresses, tall narrow bright blue cloth banners with a gold sun hanging on both towers, bright blue pennants on the spires. Muted, worn warm cream stone and navy slate with soft three-step shading, light from the upper left; gold accents only on the trim, the rose window, the suns and the windows. Large clean shapes and calm stone areas, not busy. No glow, no light effects. No blue glow anywhere except the team colour on the banners and pennants. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.
