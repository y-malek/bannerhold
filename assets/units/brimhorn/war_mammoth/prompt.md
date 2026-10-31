# War Mammoth: golden master prompt

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `ad61c6d5-e1da-4ee2-a65f-d6e1ecbe5349`, image `a629d065-3fea-5cdb-ab31-a98aa25e5fef`, 5 generations.

## Description

War Mammoth of the Brimhorn clans, full body, side view facing right, low top-down three-quarter camera, standing on all four legs. A huge woolly mammoth with dark brown shaggy fur, long curved cream tusks capped with blackened iron, a small wooden war howdah on its back with hide walls, a bright blue banner cloth draped over the howdah, two small horned warriors riding in the howdah. Massive heavy body, trunk hanging down, simple clean silhouette, 1 pixel dark navy outline, transparent background.

## Parameters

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

## Import

```bash
python tools/art/import_pixellab.py assets/units/brimhorn/war_mammoth/source/pixellab_pro_flash.png --id war_mammoth --out assets/units/brimhorn/war_mammoth/master.png --front-x 76
```
