# Gate (Sunmarch)

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 68×160 (the visible size / 0.96; `import_pixellab.py` pads it to the 72×168 spec canvas). 6 generations for the still, 24 for the asset with its states and loops.

### Description

Gate (Sunmarch), a Sunmarch building: the faction Gate: two gate towers and a raised portcullis spanning a road. Pale dressed stone with gilded bronze fittings, navy slate roofs, tall and pitched, with spires, tall arched windows with warm light, square doors with a sun lintel, plinths and steps; tall narrow ivory banners with a gold sun; motif: the sun disc and lantern cages. Three-quarter top-down view, its roof and front wall visible, the front wall square to the camera, never corner-on, standing on a 2x4-tile plot. Team colour: bright blue banners and roof pennants. 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 68,
 "height": 160,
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

`style_image`: `assets/buildings/sunmarch/gate_sunmarch/master.png`; `assets/buildings/marrowkin/archer_crypt/master.png`; `assets/buildings/marrowkin/bone_pit/master.png`; `assets/buildings/marrowkin/colossus_pit/master.png`; `assets/buildings/marrowkin/ghost_crypt/master.png`; `assets/buildings/marrowkin/keep_marrowkin/master.png`; `assets/buildings/marrowkin/lich_tomb/master.png`; `assets/buildings/marrowkin/mint_marrowkin/master.png`; `assets/buildings/marrowkin/necropolis/master.png`; `assets/buildings/marrowkin/rot_pit/master.png`; `assets/buildings/marrowkin/skull_tower/master.png`; `assets/buildings/marrowkin/stitchery/master.png`; `assets/buildings/marrowkin/wailing_tomb/master.png`; `assets/buildings/marrowkin/witch_crypt/master.png`; `assets/buildings/marrowkin/wither_stone/master.png`; `assets/buildings/sunmarch/archer_lodge/master.png`; `assets/buildings/sunmarch/chapel/master.png`; `assets/buildings/sunmarch/dawn_cathedral/master.png`; `assets/buildings/sunmarch/dawn_chapel/master.png`; `assets/buildings/sunmarch/keep_sunmarch/master.png`; `assets/buildings/sunmarch/knight_hall/master.png`; `assets/buildings/sunmarch/lancer_stable/master.png`; `assets/buildings/sunmarch/lantern_tower/master.png`; `assets/buildings/sunmarch/lightbow_gallery/master.png`; `assets/buildings/sunmarch/mint_sunmarch/master.png`; `assets/buildings/sunmarch/seraph_spire/master.png`; `assets/buildings/sunmarch/squire_hall/master.png`; `assets/buildings/sunmarch/sun_altar/master.png`; `assets/buildings/sunmarch/sunforge/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id gate_sunmarch --out assets/buildings/sunmarch/gate_sunmarch/master.png
```

### Then

1. d50 state: the same building at half health: cracks, a missing roof section, smoke (edit_image_pro_flash on the master, 6)
2. d25 state: the same building badly damaged: holes, fire, falling debris (edit_image_pro_flash on the master, 6)
3. destroyed state: the same building destroyed: rubble on its plot, clean breaks and fallen masonry (edit_image_pro_flash on the master, 6)
<!-- plan:end -->

## The master (2026-11-05)

`create_image_pro_flash (palette-locked, with the approved Squire Hall master (70x62 crop) as style image, color_palette on)`, 72x156, seed 31, the Sunmarch palette. Job `94b74bed-fa3e-4dc7-a03d-0c3b3cf10f33`.

> A castle gate seen from high above, three-quarter top-down, in a pixel-art strategy game where the road runs horizontally across the screen: a long stone wall runs vertically from the top of the image to the bottom, cutting across the road; its top is a crenellated wall-walk seen from above. In the middle, where the road crosses, the wall widens into a square stone gatehouse with a dark arched tunnel straight through it: one tunnel mouth opens to the left and one to the right, both seen from the side, with raised iron portcullis teeth, so the road passes under the gatehouse from left to right. At the top end of the wall a round tower with a navy slate cone roof and a small bright blue pennant; at the bottom end another round tower with a navy slate cone roof. Warm cream dressed stone, a gold sun emblem on top of the gatehouse, tall narrow bright blue cloth banners with a gold sun on both towers. The road is not drawn. Muted, worn stone with soft three-step shading, light from the upper left. No glow, no light effects. No blue glow anywhere except the team colour on the banners and pennant. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.
