# Bone Colossus: golden master prompt

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `1bd259c3-6d42-4814-b0fd-37dc19a80d06`, image `a92be8b2-aee3-55b1-8682-6f538996e2aa`, 5 generations.

## Description

Bone Colossus, a towering hunched giant built from many fused skeletons, full body, side view facing right, low top-down three-quarter camera. A huge barrel ribcage torso made of many ribs and small skulls, massive long arms reaching forward ending in big knuckled bone fists, short thick legs, a tiny skull head with glowing cyan eyes sunk low between the shoulders, scraps of burgundy shroud, a tattered bright blue cloth hanging down the front of the ribcage. Dirty warm bone with dark charcoal and violet shadows. Enormous heavy mass, very small head, simple clean silhouette, 1 pixel dark navy outline, transparent background.

## Parameters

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

## Import

```bash
python tools/art/import_pixellab.py assets/units/marrowkin/bone_colossus/source/pixellab_pro_flash.png --id bone_colossus --out assets/units/marrowkin/bone_colossus/master.png
```
