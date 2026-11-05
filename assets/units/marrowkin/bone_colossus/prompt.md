# Bone Colossus: golden master prompt

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 64×92 (the visible size / 0.96; `import_pixellab.py` pads it to the 96×96 spec canvas). 5 generations for the still, 14 for the asset with its animations.

### Description

Bone Colossus, a huge Marrowkin creature; an Elite unit with richer trim and an Elite plume or pennant. Full body, side view facing right, low top-down three-quarter camera. A towering hunched giant built from many fused skeletons: a huge barrel ribcage torso of many ribs and small skulls, massive long arms reaching forward ending in big knuckled bone fists, short thick legs, a tiny skull head with glowing cyan eyes sunk low between the shoulders, scraps of burgundy shroud, a tattered bright blue cloth hanging down the front of the ribcage. Dirty warm bone with dark charcoal and violet shadows. No blue glow, blue steel or blue magic anywhere except the team colour. Fill the frame height: it is the tallest unit, nearly three soldiers tall. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 64,
 "height": 92,
 "no_background": true,
 "max_colors": 18,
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

`style_image`: the 16 px still in `assets/units/marrowkin/bone_colossus/master.png` guides identity in words only, never as an image (ART_BIBLE.md 21.7). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id bone_colossus --out assets/units/marrowkin/bone_colossus/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 4 frames at 5 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 8 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 8 frames at 10 fps: a wide sweeping strike with its weapon (animate_character (custom v3) from the saved character, 2)
5. hit 3 frames at 12 fps: flinches back from a blow (animate_character (custom v3) from the saved character, 1)
6. death 8 frames at 9 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 2)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `1bd259c3-6d42-4814-b0fd-37dc19a80d06`, image `a92be8b2-aee3-55b1-8682-6f538996e2aa`, 5 generations.

### Description

Bone Colossus, a towering hunched giant built from many fused skeletons, full body, side view facing right, low top-down three-quarter camera. A huge barrel ribcage torso made of many ribs and small skulls, massive long arms reaching forward ending in big knuckled bone fists, short thick legs, a tiny skull head with glowing cyan eyes sunk low between the shoulders, scraps of burgundy shroud, a tattered bright blue cloth hanging down the front of the ribcage. Dirty warm bone with dark charcoal and violet shadows. Enormous heavy mass, very small head, simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 56,
 "height": 60,
 "no_background": true,
 "max_colors": 18,
 "seed": 11,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the marrowkin subset of BLK-NX64 that `check_sprites.py` allows (26 colours, team A ramp included so the blue cloth becomes the team slot):

`#008782 #00AAA5 #12173D #27D3CB #322D89 #353F23 #3C2C68 #3E83D1 #3F1F3C #53427F #5C5D41 #61393B #721C2F #723352 #78FAE6 #7B6AA5 #895654 #8CDAFF #919B45 #988F64 #994C69 #A293C4 #AFD370 #C37289 #CDC599 #FFFFFF`

`style_image`: `source/style_reference.png`, the Squire's Pro Flash master (source/pixellab_pro_flash.png of unit.sunmarch.squire), colours ignored. Usage note: "same game art style: outline weight, shading and pixel density; a different, giant creature; ignore its colours".

### Import

```bash
python tools/art/import_pixellab.py assets/units/marrowkin/bone_colossus/source/pixellab_pro_flash.png --id bone_colossus --out assets/units/marrowkin/bone_colossus/master.png
```
