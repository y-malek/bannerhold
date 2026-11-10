# Sable, the Pale Queen

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 32×44 (the visible size / 0.96; `import_pixellab.py` pads it to the 96×96 spec canvas). 5 generations for the still, 23 for the asset with its animations.

### Description

Sable, the Pale Queen, a legendary Runebinder (weaver) of the Marrowkin House. Full body, side view facing right, low top-down three-quarter camera, standing ready. A tall figure with a soldier's head size: the height comes from the body. Pale queen in a bone crown, hovering, rune tablets of bone. Floating above the ground; its shadow stays on the ground. Warm dirty bone, charcoal and burgundy shrouds, rusted iron; shape language: thin, jagged, uneven lines and tattered hems. Team colour: a bright blue sash and coat or cape lining, as a clear bright blue patch. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 32,
 "height": 44,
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

`palette`: the marrowkin subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#008589 #00A8A5 #00CBC0 #101E39 #1E2E77 #262F0D #302355 #311E22 #3774D4 #534D6F #583A2F #587500 #68EAD8 #6B234B #70001E #716854 #746B91 #755C5D #7ECFF6 #95B000 #978AB2 #A44D6E #A7A084 #CCC7AA #D16485 #DBEB48 #FFFFFF`

`style_image`: `assets/legends/sable_pale_queen/master.png`; `assets/legends/captain_rook/master.png`; `assets/legends/valen_the_bright/master.png`; `assets/units/marrowkin/banshee/master.png`; `assets/units/marrowkin/bone_archer/master.png`; `assets/units/marrowkin/bone_colossus/master.png`; `assets/units/marrowkin/boneling/master.png`; `assets/units/marrowkin/ghost_archer/master.png`; `assets/units/marrowkin/grave_witch/master.png`; `assets/units/marrowkin/lich/master.png`; `assets/units/marrowkin/rotbelly/master.png`; `assets/units/marrowkin/stitch_giant/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id sable_pale_queen --out assets/legends/sable_pale_queen/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 6 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 8 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 2)
4. attack 8 frames at 12 fps: shoots or casts at range (animate_character (custom v3) from the saved character, 2)
5. hit 4 frames at 15 fps: flinches back from a blow (animate_character (custom v3) from the saved character, 1)
6. death 8 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 2)
7. cast 8 frames at 12 fps: raises a hand and casts (animate_character (custom v3) from the saved character, 2)
8. signature 12 frames at 12 fps: signature skill Rune Chain: wind-up, action, recover (animate_character (custom v3) from the saved character, 2)
9. legend_signature 16 frames at 12 fps: Legend signature Grave Call (animate_character (custom v3) from the saved character, 3)
10. deploy 6 frames at 12 fps: steps forward into the fight and readies (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The master (2026-11-06)

`create_image_pro_flash`, 32x44, seed 0, the Marrowkin palette, style image: the owner-reviewed valen master (another faction, color_palette off). Job `dc066145-c757-4fc0-b958-54fee819223e`.

> Sable, the Pale Queen, a Marrowkin Legend of the Bone Court. Full body, side view facing right, low top-down three-quarter camera. A majestic undead queen who stands apart from every other unit: a tall regal figure hovering a little above the ground, pale bone-white skin, a tall jagged crown of carved bone with a faint cyan gem, long flowing dark hair, a sweeping gown of deep burgundy tomb velvet with ragged edges trailing below her, a high collar of fine ribs, a bright blue sash across her chest, three small rune tablets of carved bone orbiting at her side with faint cyan runes, one hand raised in command. Muted, worn materials with soft three-step shading, light from the upper left; small accents only. No blue glow anywhere except the team colour; the team colour is the blue sash. Clean pixel clusters, no noise. 1 pixel dark navy outline, transparent background.
