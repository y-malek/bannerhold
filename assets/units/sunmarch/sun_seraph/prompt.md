# Sun Seraph

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 52×56 (the visible size / 0.96; `import_pixellab.py` pads it to the 72×72 spec canvas). 5 generations for the still, 13 for the asset with its animations.

### Description

Sun Seraph, a Sunmarch soldier of the Sunlit Order; an Elite unit with richer trim and an Elite plume or pennant. Full body, side view facing right, low top-down three-quarter camera, standing ready. A tall figure with a soldier's head size: the height comes from the body. Winged healer, hovers, halo ring. Floating above the ground; its shadow stays on the ground. Polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth; shape language: rectangles and verticals. Team colour: a bright blue sash or tabard stripe across the chest and a blue back piece, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 52,
 "height": 56,
 "no_background": true,
 "max_colors": 18,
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

`style_image`: `assets/units/sunmarch/sun_seraph/source/concept_owner.png`; `assets/units/sunmarch/sun_seraph/master.png`; `assets/units/sunmarch/acolyte/master.png`; `assets/units/sunmarch/bowman/master.png`; `assets/units/sunmarch/dawn_lancer/master.png`; `assets/units/sunmarch/dawn_priest/master.png`; `assets/units/sunmarch/lightbow/master.png`; `assets/units/sunmarch/squire/master.png`; `assets/units/sunmarch/sun_knight/master.png`; `assets/units/sunmarch/trebuchet/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id sun_seraph --out assets/units/sunmarch/sun_seraph/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 8 frames at 12 fps: raises its focus and heals an ally (animate_character (custom v3) from the saved character, 1)
5. hit 3 frames at 15 fps: flinches back from a blow (animate_character (custom v3) from the saved character, 1)
6. death 8 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
7. signature 8 frames at 12 fps: signature skill : wind-up, action, recover (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The batch 1a generation (2026-11-05)

`create_image_pro_flash`, 52x56, seed 0, `max_colors` 18, palette sunmarch (27 colours of guildhall-256, the outline and team A ramp included), no style image. Job `7dc84099-f01a-4230-9598-edac5b6468cf`.

> Sun Seraph, a Sunmarch winged healer; an Elite unit with richer trim. Full body, filling the whole height of the canvas from halo to feet. Side view facing right, low top-down three-quarter camera, hovering. A tall figure with a soldier's head size: the height comes from the body. A winged woman with golden hair and a gold halo ring above her head, large white feathered wings spread behind her, a flowing white and ivory robe with gold trim and a bright blue sash, bare feet, one hand raised in blessing. Floating above the ground. Shape language: rectangles and verticals. Team colour: the blue sash, as a clear bright blue patch. The light is white and gold only. No blue glow, blue steel or blue magic anywhere except the team colour. Clean pixel clusters, no noise. Chunky stylised proportions, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

## v2 (2026-11-05, after the owner's review)

`create_image_pro_flash`, 52x56, seed 0, style image `assets/units/sunmarch/squire/master.png` (color_palette true), job `bd283d5c-704d-455a-a172-a15fceaf4e0b`. The prompt is v1's, shortened to the golden style: the design sentence, then "Muted, worn materials with soft three-step shading, light from the upper left; small gold accents only." The full text is stored with the job.
