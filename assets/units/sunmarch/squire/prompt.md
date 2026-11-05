# Squire: golden master prompt

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 24×36 (the visible size / 0.96; `import_pixellab.py` pads it to the 48×48 spec canvas). 5 generations for the still, 10 for the asset with its animations.

### Description

Squire, a Sunmarch soldier of the Sunlit Order. Full body, side view facing right, low top-down three-quarter camera. A young foot soldier. Open-face steel kettle hat with a wide brim, face visible. Ivory white surcoat with a bright blue vertical stripe down the middle, cool grey steel mail and greaves, gold trim. A tall ivory kite shield with a gold rim held forward on the near arm, a short steel sword. No blue glow, blue steel or blue magic anywhere except the team colour. Put a blue stripe down the ivory surcoat as well as the blue shield face, so the team colour shows in a clinch. Clean pixel clusters, no noise. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 24,
 "height": 36,
 "no_background": true,
 "max_colors": 14,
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

`style_image`: the 16 px still in `assets/units/sunmarch/squire/master.png` guides identity in words only, never as an image (ART_BIBLE.md 21.7). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id squire --out assets/units/sunmarch/squire/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 1)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 6 frames at 12 fps: a forward strike with its weapon (animate_character (custom v3) from the saved character, 1)
5. death 6 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `3163d14f-899a-4960-b405-d0cfd16fe82b`, image `cb97a02f-4100-58ed-a6ee-ca49afe5d104`, 5 generations.

### Description

Squire, a young Sunmarch foot soldier, full body, side view facing right, low top-down three-quarter camera, standing ready. Open-face steel kettle hat with a wide brim, face visible. Ivory white surcoat with a bright blue vertical stripe down the middle, pale blue-violet steel mail and greaves, gold trim. A tall ivory kite shield with a gold rim held forward on the near arm, a short steel sword. Chunky stylised proportions, oversized readable shield and sword, light key colours with dark navy accents, simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 24,
 "height": 24,
 "no_background": true,
 "max_colors": 14,
 "seed": 11,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the sunmarch subset of BLK-NX64 that `check_sprites.py` allows (17 colours, team A ramp included so the blue cloth becomes the team slot):

`#12173D #293268 #322D89 #3E83D1 #3F1F3C #464B8C #61393B #6B74B2 #895654 #8CDAFF #909EDD #C1D9F2 #CC817A #FFAA6E #FFD3AD #FFE091 #FFFFFF`

`style_image`: `source/style_reference.png`, east rotation of PixelLab v3 character 4b46b38e-9616-45c3-8a4c-b956f705ffc2 (2 generations), colours ignored. Usage note: "same character design, outline weight and pixel density; ignore its colours".

### Import

```bash
python tools/art/import_pixellab.py assets/units/sunmarch/squire/source/pixellab_pro_flash.png --id squire --out assets/units/sunmarch/squire/master.png
```
