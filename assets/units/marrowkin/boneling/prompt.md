# Boneling: golden master prompt

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 20×28 (the visible size / 0.96; `import_pixellab.py` pads it to the 48×48 spec canvas). 5 generations for the still, 11 for the asset with its animations.

### Description

Boneling, a Marrowkin undead of the Bone Court. Full body, side view facing right, low top-down three-quarter camera. Crouching low and ready. An oversized cracked skull with glowing cyan eye sockets, thin bony limbs, exposed ribs, a short tattered bright blue rag tied around the waist, a small rusted shortsword held forward. Dirty warm bone with dark charcoal shadows. No blue glow, blue steel or blue magic anywhere except the team colour. Draw the bones in warm bone and khaki, never green or teal, with no checker dithering; the team colour is a blue rag at the waist. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 20,
 "height": 28,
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

`palette`: the marrowkin subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#008589 #00A8A5 #00CBC0 #101E39 #1E2E77 #262F0D #302355 #311E22 #3774D4 #534D6F #583A2F #587500 #68EAD8 #6B234B #70001E #716854 #746B91 #755C5D #7ECFF6 #95B000 #978AB2 #A44D6E #A7A084 #CCC7AA #D16485 #DBEB48 #FFFFFF`

`style_image`: the 16 px still in `assets/units/marrowkin/boneling/master.png` guides identity in words only, never as an image (ART_BIBLE.md 21.7). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id boneling --out assets/units/marrowkin/boneling/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 1)
2. rise 6 frames at 12 fps: claws up out of the ground (animate_character (custom v3) from the saved character, 1)
3. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
4. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
5. attack 6 frames at 12 fps: a forward strike with its weapon (animate_character (custom v3) from the saved character, 1)
6. death 6 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `3b7bb880-4976-4d7a-a6b2-3d099c046914`, image `9ade7382-c727-51b2-ae0a-46d3d94915f2`, 5 generations.

### Description

Boneling, a tiny hunched skeleton, full body, side view facing right, low top-down three-quarter camera, crouching low and ready. Oversized cracked skull with glowing cyan eye sockets, thin bony limbs, exposed ribs, a short tattered bright blue rag tied around the waist, a small rusted shortsword held forward. Dirty warm bone with dark charcoal shadows. Chunky stylised, big head on a small body, simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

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

### Import

```bash
python tools/art/import_pixellab.py assets/units/marrowkin/boneling/source/pixellab_pro_flash.png --id boneling --out assets/units/marrowkin/boneling/master.png
```
