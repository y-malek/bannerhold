# Knight Hall

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 72×68 (the visible size / 0.96; `import_pixellab.py` pads it to the 72×72 spec canvas). 5 generations for the still, 26 for the asset with its states and loops.

### Description

Knight Hall, a Sunmarch building: an infantry barracks: a wide hall with weapon racks, with a banner tower added. Pale dressed stone with gilded bronze fittings, navy slate roofs, tall and pitched, with spires, tall arched windows with warm light, square doors with a sun lintel, plinths and steps; tall narrow ivory banners with a gold sun; motif: the sun disc and lantern cages. Three-quarter top-down view, its roof and front wall visible, the front wall square to the camera, never corner-on, standing on a 2x2-tile plot. Team colour: bright blue banners and roof pennants. 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 72,
 "height": 68,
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

`style_image`: `assets/buildings/sunmarch/knight_hall/master.png`; `assets/buildings/marrowkin/archer_crypt/master.png`; `assets/buildings/marrowkin/bone_pit/master.png`; `assets/buildings/marrowkin/colossus_pit/master.png`; `assets/buildings/marrowkin/ghost_crypt/master.png`; `assets/buildings/marrowkin/keep_marrowkin/master.png`; `assets/buildings/marrowkin/lich_tomb/master.png`; `assets/buildings/marrowkin/mint_marrowkin/master.png`; `assets/buildings/marrowkin/necropolis/master.png`; `assets/buildings/marrowkin/rot_pit/master.png`; `assets/buildings/marrowkin/skull_tower/master.png`; `assets/buildings/marrowkin/stitchery/master.png`; `assets/buildings/marrowkin/wailing_tomb/master.png`; `assets/buildings/marrowkin/witch_crypt/master.png`; `assets/buildings/marrowkin/wither_stone/master.png`; `assets/buildings/sunmarch/archer_lodge/master.png`; `assets/buildings/sunmarch/chapel/master.png`; `assets/buildings/sunmarch/dawn_cathedral/master.png`; `assets/buildings/sunmarch/dawn_chapel/master.png`; `assets/buildings/sunmarch/gate_sunmarch/master.png`; `assets/buildings/sunmarch/keep_sunmarch/master.png`; `assets/buildings/sunmarch/lancer_stable/master.png`; `assets/buildings/sunmarch/lantern_tower/master.png`; `assets/buildings/sunmarch/lightbow_gallery/master.png`; `assets/buildings/sunmarch/mint_sunmarch/master.png`; `assets/buildings/sunmarch/seraph_spire/master.png`; `assets/buildings/sunmarch/squire_hall/master.png`; `assets/buildings/sunmarch/sun_altar/master.png`; `assets/buildings/sunmarch/sunforge/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id knight_hall --out assets/buildings/sunmarch/knight_hall/master.png
```

### Then

1. construct state: the same building half built: a wooden scaffold over its lower half (edit_image_pro_flash on the master, 5)
2. d50 state: the same building at half health: cracks, a missing roof section, smoke (edit_image_pro_flash on the master, 5)
3. d25 state: the same building badly damaged: holes, fire, falling debris (edit_image_pro_flash on the master, 5)
4. destroyed state: the same building destroyed: rubble on its plot, clean breaks and fallen masonry (edit_image_pro_flash on the master, 5)
5. idle_loop 4 frames at 6 fps: flags wave and lights flicker (animate_object (v3) on the master, 1)
<!-- plan:end -->

## The master (2026-11-05)

`edit_image_pro_flash (text) on the approved Squire Hall master, palette correction on`, 72x72, seed 7, the Sunmarch palette. Job `b0b2ba83-9500-4d2d-9037-e1dea8b5d082`.

> Upgrade this Sunmarch hall to its Tier 2 Knight Hall, keeping the same hall, camera, front wall, door, windows, roof height and colours: replace the small bell spire with a short square stone banner tower on the roof's right side, its top only a little above the bell spire's height, with a low navy slate pyramid roof and a gold finial, no pennant; hang a tall narrow bright blue cloth banner with a gold sun down the tower's front; add gilded bronze trim along the roof ridge and a pair of crossed swords over a kite shield above the door. Same pixel-art finish, muted worn stone, 1 pixel dark navy outline, transparent background.
