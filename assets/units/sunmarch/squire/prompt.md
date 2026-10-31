# Squire: golden master prompt

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `3163d14f-899a-4960-b405-d0cfd16fe82b`, image `cb97a02f-4100-58ed-a6ee-ca49afe5d104`, 5 generations.

## Description

Squire, a young Sunmarch foot soldier, full body, side view facing right, low top-down three-quarter camera, standing ready. Open-face steel kettle hat with a wide brim, face visible. Ivory white surcoat with a bright blue vertical stripe down the middle, pale blue-violet steel mail and greaves, gold trim. A tall ivory kite shield with a gold rim held forward on the near arm, a short steel sword. Chunky stylised proportions, oversized readable shield and sword, light key colours with dark navy accents, simple clean silhouette, 1 pixel dark navy outline, transparent background.

## Parameters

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

## Import

```bash
python tools/art/import_pixellab.py assets/units/sunmarch/squire/source/pixellab_pro_flash.png --id squire --out assets/units/sunmarch/squire/master.png
```
