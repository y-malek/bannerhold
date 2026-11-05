# War Mammoth: golden master prompt

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 96×80 (the visible size / 0.96; `import_pixellab.py` pads it to the 144×144 spec canvas). 5 generations for the still, 17 for the asset with its animations.

### Description

War Mammoth, a huge Brimhorn creature; a siege unit. Full body, side view facing right, low top-down three-quarter camera. Standing on all four legs. A huge woolly mammoth with dark brown shaggy fur, long curved cream tusks capped with blackened iron, a small wooden war howdah on its back with hide walls, a bright blue banner cloth draped over the howdah, two small horned warriors riding in the howdah, its trunk hanging down. No blue glow, blue steel or blue magic anywhere except the team colour. Iron caps on the tusk tips; a symmetric banner emblem, so it mirrors. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 96,
 "height": 80,
 "no_background": true,
 "max_colors": 16,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the brimhorn subset of guildhall-256 that `check_sprites.py` allows (29 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#101E39 #1E2E77 #29140F #311E22 #3774D4 #40261E #473135 #52170B #583A2F #5E4649 #6D2B16 #70001E #716854 #755C5D #7ECFF6 #896555 #8E7273 #9B443C #A15837 #A7A084 #BB957F #C42531 #CCC7AA #CD8E68 #E76C00 #EFA323 #FAC053 #FF9D4F #FFFFFF`

`style_image`: the 16 px still in `assets/units/brimhorn/war_mammoth/master.png` guides identity in words only, never as an image (ART_BIBLE.md 21.7). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id war_mammoth --out assets/units/brimhorn/war_mammoth/master.png
```

### Then

1. one-direction object (animate_object) (create_object_pro_flash (source_image_id), 0)
2. idle 4 frames at 5 fps: breathing and a small weight shift; loops (animate_object (v3), 2)
3. walk 6 frames at 8 fps: a walk cycle facing right; loops, feet planted on each contact (animate_object (v3), 2)
4. attack 8 frames at 10 fps: a tusk thrust and a stomp (animate_object (v3), 3)
5. hit 2 frames at 12 fps: flinches back from a blow (animate_object (v3), 2)
6. death 8 frames at 9 fps: falls and collapses on the ground (animate_object (v3), 3)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `ad61c6d5-e1da-4ee2-a65f-d6e1ecbe5349`, image `a629d065-3fea-5cdb-ab31-a98aa25e5fef`, 5 generations.

### Description

War Mammoth of the Brimhorn clans, full body, side view facing right, low top-down three-quarter camera, standing on all four legs. A huge woolly mammoth with dark brown shaggy fur, long curved cream tusks capped with blackened iron, a small wooden war howdah on its back with hide walls, a bright blue banner cloth draped over the howdah, two small horned warriors riding in the howdah. Massive heavy body, trunk hanging down, simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 64,
 "height": 52,
 "no_background": true,
 "max_colors": 16,
 "seed": 11,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the brimhorn subset of BLK-NX64 that `check_sprites.py` allows (18 colours, team A ramp included so the blue cloth becomes the team slot):

`#12173D #322D89 #3E83D1 #3F1F3C #5C5D41 #61393B #721C2F #895654 #8CDAFF #988F64 #B23C40 #CC817A #CDC599 #DD3745 #FF695A #FFAA6E #FFE091 #FFFFFF`

`style_image`: `source/style_reference.png`, the Squire's Pro Flash master (source/pixellab_pro_flash.png of unit.sunmarch.squire), colours ignored. Usage note: "same game art style: outline weight, shading and pixel density; a war beast; ignore its colours".

### Import

```bash
python tools/art/import_pixellab.py assets/units/brimhorn/war_mammoth/source/pixellab_pro_flash.png --id war_mammoth --out assets/units/brimhorn/war_mammoth/master.png --front-x 76
```
