# Grave Witch

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 24×40 (the visible size / 0.96; `import_pixellab.py` pads it to the 48×48 spec canvas). 5 generations for the still, 10 for the asset with its animations.

### Description

Grave Witch, a Marrowkin undead of the Bone Court. Full body, side view facing right, low top-down three-quarter camera, standing ready. Human proportions, chunky and stylised. Hunched crone, crooked hat, lantern staff. Warm dirty bone, charcoal and burgundy shrouds, rusted iron; shape language: thin, jagged, uneven lines and tattered hems. Team colour: a bright blue sash or tabard stripe across the chest and a blue back piece, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 24,
 "height": 40,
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

`style_image`: `assets/units/marrowkin/grave_witch/source/concept_owner.png`; `assets/units/marrowkin/grave_witch/master.png`; `assets/units/marrowkin/banshee/master.png`; `assets/units/marrowkin/bone_archer/master.png`; `assets/units/marrowkin/bone_colossus/master.png`; `assets/units/marrowkin/boneling/master.png`; `assets/units/marrowkin/ghost_archer/master.png`; `assets/units/marrowkin/lich/master.png`; `assets/units/marrowkin/rotbelly/master.png`; `assets/units/marrowkin/stitch_giant/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id grave_witch --out assets/units/marrowkin/grave_witch/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 1)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 6 frames at 12 fps: casts a bolt forward (animate_character (custom v3) from the saved character, 1)
5. death 6 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The master (2026-11-06)

`create_image_pro_flash`, 24x40, seed 0, the Marrowkin palette, style image: the owner-reviewed dawn priest master (another faction, color_palette off). Job `a29fa3b4-0295-4c7c-b60e-b3e42db8466a`.

> Grave Witch, a Marrowkin unit of the Bone Court. Full body, side view facing right, low top-down three-quarter camera. A hunched old crone in a ragged hooded charcoal-brown robe with a tattered bright blue shawl over her shoulders, a pale grey-green wrinkled face with a long crooked nose under the hood, bony hands, leaning on a tall crooked wooden staff topped by a small hanging bone charm with a faint cyan glow. Muted, worn materials with soft three-step shading, light from the upper left; small accents only. No blue glow anywhere except the team colour; the team colour is the blue shawl. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.
