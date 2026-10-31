# Boneling: golden master prompt

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `3b7bb880-4976-4d7a-a6b2-3d099c046914`, image `9ade7382-c727-51b2-ae0a-46d3d94915f2`, 5 generations.

## Description

Boneling, a tiny hunched skeleton, full body, side view facing right, low top-down three-quarter camera, crouching low and ready. Oversized cracked skull with glowing cyan eye sockets, thin bony limbs, exposed ribs, a short tattered bright blue rag tied around the waist, a small rusted shortsword held forward. Dirty warm bone with dark charcoal shadows. Chunky stylised, big head on a small body, simple clean silhouette, 1 pixel dark navy outline, transparent background.

## Parameters

```json
{
 "width": 20,
 "height": 20,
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

`palette`: the marrowkin subset of BLK-NX64 that `check_sprites.py` allows (26 colours, team A ramp included so the blue cloth becomes the team slot):

`#008782 #00AAA5 #12173D #27D3CB #322D89 #353F23 #3C2C68 #3E83D1 #3F1F3C #53427F #5C5D41 #61393B #721C2F #723352 #78FAE6 #7B6AA5 #895654 #8CDAFF #919B45 #988F64 #994C69 #A293C4 #AFD370 #C37289 #CDC599 #FFFFFF`

`style_image`: `source/style_reference.png`, east rotation of PixelLab v3 character 4734d8a9-cc1f-4bc1-b461-5ed0f8fc4206 (2 generations), colours ignored. Usage note: "same creature design, outline weight and pixel density; ignore its colours".

## Import

```bash
python tools/art/import_pixellab.py assets/units/marrowkin/boneling/source/pixellab_pro_flash.png --id boneling --out assets/units/marrowkin/boneling/master.png
```
