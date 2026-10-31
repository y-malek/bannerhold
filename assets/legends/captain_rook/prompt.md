# Captain Rook: golden master prompt

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `05dcfa52-8538-474e-b87d-1f0724df8fb9`, image `19e9a181-9c4a-57af-a04d-be3e1c9f87ce`, 5 generations.

## Description

Captain Rook, a dashing mercenary captain and duelist, full body, side view facing right, low top-down three-quarter camera, confident fencing stance. Wide-brimmed captain's hat with a big magenta plume, long crimson coat with cream lining and copper buttons, a bright blue sash across the chest, a copper coin pouch on the belt, tall brown leather boots, a slender steel rapier held forward. Slim build, chunky stylised proportions, oversized readable hat and rapier, simple clean silhouette, 1 pixel dark navy outline, transparent background.

## Parameters

```json
{
 "width": 28,
 "height": 28,
 "no_background": true,
 "max_colors": 22,
 "seed": 11,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the goldbanner subset of BLK-NX64 that `check_sprites.py` allows (22 colours, team A ramp included so the blue cloth becomes the team slot):

`#12173D #293268 #322D89 #3E83D1 #3F1F3C #464B8C #61393B #6B74B2 #721C2F #895654 #8CDAFF #909EDD #988F64 #A52639 #B22E69 #CC817A #CDC599 #E54286 #FFAA6E #FFD3AD #FFE091 #FFFFFF`

`style_image`: `source/style_reference.png`, the Squire's Pro Flash master (source/pixellab_pro_flash.png of unit.sunmarch.squire), colours ignored. Usage note: "same game art style: outline weight, shading and pixel density; a different character; ignore its colours".

## Import

```bash
python tools/art/import_pixellab.py assets/legends/captain_rook/source/pixellab_pro_flash.png --id captain_rook --out assets/legends/captain_rook/master.png
```
