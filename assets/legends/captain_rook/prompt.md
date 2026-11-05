# Captain Rook: golden master prompt

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 28×48 (the visible size / 0.96; `import_pixellab.py` pads it to the 96×96 spec canvas). 5 generations for the still, 23 for the asset with its animations.

### Description

Captain Rook, a legendary Galeblade (skirmisher) of the Goldbanner House. Full body, side view facing right, low top-down three-quarter camera. A dashing mercenary captain and duelist in a confident fencing stance. Wide-brimmed captain's hat with a big magenta plume, long crimson coat with cream lining and copper buttons, a bright blue sash across the chest, a copper coin pouch on the belt, tall brown leather boots, a slender steel rapier held forward. Slim build. No blue glow, blue steel or blue magic anywhere except the team colour. Make the sash and the coat lining the blue team colour; keep the magenta plume, the clearest hero read. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 28,
 "height": 48,
 "no_background": true,
 "max_colors": 22,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the goldbanner subset of guildhall-256 that `check_sprites.py` allows (29 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#101E39 #1E2E77 #252B34 #3774D4 #40261E #4E535B #583A2F #6D2B16 #70001E #7B7E85 #7ECFF6 #884025 #896555 #8A561C #9B1E80 #A15837 #A7A084 #AAADB2 #AD0027 #B8724E #BB957F #CB40A0 #CCC7AA #CD8E68 #E0AA87 #EFA323 #F0C8AB #FAC053 #FFFFFF`

`style_image`: the 16 px still in `assets/legends/captain_rook/master.png` guides identity in words only, never as an image (ART_BIBLE.md 21.7). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id captain_rook --out assets/legends/captain_rook/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 6 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 8 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 2)
4. attack 8 frames at 12 fps: a heavy strike with its weapon (animate_character (custom v3) from the saved character, 2)
5. hit 4 frames at 15 fps: flinches back from a blow (animate_character (custom v3) from the saved character, 1)
6. death 8 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 2)
7. cast 8 frames at 12 fps: raises a hand and casts (animate_character (custom v3) from the saved character, 2)
8. signature 12 frames at 12 fps: signature skill Gale Flurry: wind-up, action, recover (animate_character (custom v3) from the saved character, 2)
9. legend_signature 16 frames at 12 fps: Legend signature Pay Day (animate_character (custom v3) from the saved character, 3)
10. deploy 6 frames at 12 fps: steps forward into the fight and readies (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `05dcfa52-8538-474e-b87d-1f0724df8fb9`, image `19e9a181-9c4a-57af-a04d-be3e1c9f87ce`, 5 generations.

### Description

Captain Rook, a dashing mercenary captain and duelist, full body, side view facing right, low top-down three-quarter camera, confident fencing stance. Wide-brimmed captain's hat with a big magenta plume, long crimson coat with cream lining and copper buttons, a bright blue sash across the chest, a copper coin pouch on the belt, tall brown leather boots, a slender steel rapier held forward. Slim build, chunky stylised proportions, oversized readable hat and rapier, simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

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

### Import

```bash
python tools/art/import_pixellab.py assets/legends/captain_rook/source/pixellab_pro_flash.png --id captain_rook --out assets/legends/captain_rook/master.png
```
