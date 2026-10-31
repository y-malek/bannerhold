# Skullsplitter: golden master prompt

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `9eb59a68-1b2c-4f6f-ad4b-aadf4e401b02`, image `e6e15d1c-97d7-5a2a-8dc0-ec711262b121`, 5 generations.

## Description

Skullsplitter, a heavy Brimhorn clan warrior, a burly human (not an orc), full body, side view facing right, low top-down three-quarter camera, standing ready. Blackened iron half-helm with big curled cream horn ram horns, broad shoulders, one big blackened iron shoulder plate with spikes, dark brown hide and fur clothing, ember orange war paint, a bright blue sash across the chest, a huge two-handed blackened iron cleaver with a glowing ember orange edge. Wide heavy body, low centre of mass, chunky stylised proportions, oversized readable cleaver, simple clean silhouette, 1 pixel dark navy outline, transparent background.

## Parameters

```json
{
 "width": 32,
 "height": 32,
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

`style_image`: `source/style_reference.png`, east rotation of PixelLab v3 character 6d08eff9-1056-4b70-a177-7dae559f0550 (2 generations), colours ignored. Usage note: "same warrior design, outline weight and pixel density; ignore its colours".

## Import

```bash
python tools/art/import_pixellab.py assets/units/brimhorn/skullsplitter/source/pixellab_pro_flash.png --id skullsplitter --out assets/units/brimhorn/skullsplitter/master.png
```
