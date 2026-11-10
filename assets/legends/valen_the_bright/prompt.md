# Valen the Bright

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 36×48 (the visible size / 0.96; `import_pixellab.py` pads it to the 96×96 spec canvas). 5 generations for the still, 23 for the asset with its animations.

### Description

Valen the Bright, a legendary Brightshield (vanguard) of the Sunmarch House. Full body, side view facing right, low top-down three-quarter camera, standing ready. A tall figure with a soldier's head size: the height comes from the body. Gilded paladin, sunburst shield, winged helm. Polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth; shape language: rectangles and verticals. Team colour: a bright blue sash and coat or cape lining, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 36,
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

`palette`: the sunmarch subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#101E39 #1E2E77 #203453 #252B34 #324C6D #3774D4 #40261E #466587 #4E535B #583A2F #7699B8 #7B7E85 #7ECFF6 #884025 #896555 #8A561C #92B4CF #AAADB2 #B0CFE5 #B8724E #BB957F #DDDEE1 #E0AA87 #EFA323 #F0C8AB #FAC053 #FFFFFF`

`style_image`: `assets/legends/valen_the_bright/master.png`; `assets/legends/captain_rook/master.png`; `assets/legends/sable_pale_queen/master.png`; `assets/units/sunmarch/acolyte/master.png`; `assets/units/sunmarch/bowman/master.png`; `assets/units/sunmarch/dawn_lancer/master.png`; `assets/units/sunmarch/dawn_priest/master.png`; `assets/units/sunmarch/lightbow/master.png`; `assets/units/sunmarch/squire/master.png`; `assets/units/sunmarch/sun_knight/master.png`; `assets/units/sunmarch/sun_seraph/master.png`; `assets/units/sunmarch/trebuchet/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id valen_the_bright --out assets/legends/valen_the_bright/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 6 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 8 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 2)
4. attack 8 frames at 12 fps: a heavy strike with its weapon (animate_character (custom v3) from the saved character, 2)
5. hit 4 frames at 15 fps: flinches back from a blow (animate_character (custom v3) from the saved character, 1)
6. death 8 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 2)
7. cast 8 frames at 12 fps: raises a hand and casts (animate_character (custom v3) from the saved character, 2)
8. signature 12 frames at 12 fps: signature skill Challenge: wind-up, action, recover (animate_character (custom v3) from the saved character, 2)
9. legend_signature 16 frames at 12 fps: Legend signature Sunrise (animate_character (custom v3) from the saved character, 3)
10. deploy 6 frames at 12 fps: steps forward into the fight and readies (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The master (2026-11-05)

`create_image_pro_flash`, 36x44, seed 0, `max_colors` 22, the Sunmarch palette, style image the reviewed Sun Knight (`color_palette` true). Job `dbe050f7-7fbe-43ea-abd1-b19dfbdb6597`.

> Valen the Bright, a legendary Sunmarch paladin, a Brightshield of the vanguard. Full body, side view facing right, low top-down three-quarter camera, standing ready. A tall figure with a soldier's head size: the height comes from the body. Short blond hair and a strong face visible under an open steel helm with small white wings at the sides. Ivory-white plate armour with polished gold trim over a dark navy undersuit, a long ivory cape lined in bright blue, a bright blue sash at the waist. A steel longsword held low in the near hand; a large ivory kite shield with a gold sunburst held forward on the far arm. Muted, worn materials with soft three-step shading, light from the upper left; gold on the trim and the sunburst only. No glow, no light effects. No blue glow, blue steel or blue magic anywhere except the team colour. Clean pixel clusters, no noise. Chunky stylised proportions, an oversized readable sword and shield, a simple clean silhouette, 1 pixel dark navy outline, transparent background.
