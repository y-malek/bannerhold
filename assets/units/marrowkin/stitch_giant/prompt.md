# Stitch Giant

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 52×72 (the visible size / 0.96; `import_pixellab.py` pads it to the 96×96 spec canvas). 5 generations for the still, 14 for the asset with its animations.

### Description

Stitch Giant, a huge Marrowkin creature; a siege unit. Full body, side view facing right, low top-down three-quarter camera, standing ready. A huge creature with a small head. Lumpy stitched giant hauling a tombstone maul. Warm dirty bone, charcoal and burgundy shrouds, rusted iron; shape language: thin, jagged, uneven lines and tattered hems. Team colour: a bright blue cloth banner on the body, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 52,
 "height": 72,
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

`palette`: the marrowkin subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#008589 #00A8A5 #00CBC0 #101E39 #1E2E77 #262F0D #302355 #311E22 #3774D4 #534D6F #583A2F #587500 #68EAD8 #6B234B #70001E #716854 #746B91 #755C5D #7ECFF6 #95B000 #978AB2 #A44D6E #A7A084 #CCC7AA #D16485 #DBEB48 #FFFFFF`

`style_image`: `assets/units/marrowkin/stitch_giant/source/concept_owner.png`; `assets/units/marrowkin/stitch_giant/master.png`; `assets/units/marrowkin/banshee/master.png`; `assets/units/marrowkin/bone_archer/master.png`; `assets/units/marrowkin/bone_colossus/master.png`; `assets/units/marrowkin/boneling/master.png`; `assets/units/marrowkin/ghost_archer/master.png`; `assets/units/marrowkin/grave_witch/master.png`; `assets/units/marrowkin/lich/master.png`; `assets/units/marrowkin/rotbelly/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id stitch_giant --out assets/units/marrowkin/stitch_giant/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 4 frames at 5 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 8 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 8 frames at 10 fps: an overhead slam with the tombstone maul (animate_character (custom v3) from the saved character, 2)
5. hit 2 frames at 12 fps: flinches back from a blow (animate_character (custom v3) from the saved character, 1)
6. death 8 frames at 9 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 2)
<!-- plan:end -->

## The master (2026-11-06)

`create_image_pro_flash`, 60x80, seed 7, the Marrowkin palette, no style image. Job `a1e9611c-b8ef-43f6-8ff1-614b4f6592f1`.

> Stitch Giant, a Marrowkin unit of the Bone Court. Full body, side view facing right, low top-down three-quarter camera. A huge lumpy giant sewn together from grey dead flesh, thick crude black stitches across its chest and arms, a small scarred head with a heavy brow, massive arms, short thick legs, iron bands around its forearms, a torn bright blue loincloth, hauling a giant maul whose head is a cracked grey tombstone on a thick wooden haft. Muted, worn materials with soft three-step shading, light from the upper left; small accents only. No blue glow anywhere except the team colour; the team colour is the blue loincloth. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.
