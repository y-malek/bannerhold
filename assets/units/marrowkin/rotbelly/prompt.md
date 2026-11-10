# Rotbelly

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 36×44 (the visible size / 0.96; `import_pixellab.py` pads it to the 72×72 spec canvas). 5 generations for the still, 11 for the asset with its animations.

### Description

Rotbelly, a Marrowkin undead of the Bone Court; the Tier 2 upgrade of the : the same skeleton with heavier gear. Full body, side view facing right, low top-down three-quarter camera, standing ready. A wide heavy body, broad shoulders, a low centre of mass. Bloated stitched corpse, cleaver, distended gut. Warm dirty bone, charcoal and burgundy shrouds, rusted iron; shape language: thin, jagged, uneven lines and tattered hems. Team colour: a bright blue sash or tabard stripe across the chest and a blue back piece, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 36,
 "height": 44,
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

`style_image`: `assets/units/marrowkin/rotbelly/source/concept_owner.png`; `assets/units/marrowkin/rotbelly/master.png`; `assets/units/marrowkin/banshee/master.png`; `assets/units/marrowkin/bone_archer/master.png`; `assets/units/marrowkin/bone_colossus/master.png`; `assets/units/marrowkin/boneling/master.png`; `assets/units/marrowkin/ghost_archer/master.png`; `assets/units/marrowkin/grave_witch/master.png`; `assets/units/marrowkin/lich/master.png`; `assets/units/marrowkin/stitch_giant/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id rotbelly --out assets/units/marrowkin/rotbelly/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 6 frames at 12 fps: a forward strike with its weapon (animate_character (custom v3) from the saved character, 1)
5. death 8 frames at 12 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The master (2026-11-06)

`create_image_pro_flash`, 36x44, seed 0, the Marrowkin palette, style image: the owner-reviewed sun knight master (another faction, color_palette off). Job `4520a634-79bb-48d2-9029-88083f5b603e`.

> Rotbelly, a Marrowkin unit of the Bone Court. Full body, side view facing right, low top-down three-quarter camera. A huge bloated stitched corpse with sickly grey-green rotting skin, a distended belly crossed by crude dark stitches and red wounds, a small bald head with a slack jaw, thick arms, a heavy rusted butcher's cleaver in one hand, torn brown trousers held up by a tattered bright blue cloth belt. Muted, worn materials with soft three-step shading, light from the upper left; small accents only. No blue glow anywhere except the team colour; the team colour is the blue cloth belt. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.
