# Dawn Priest

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 24×40 (the visible size / 0.96; `import_pixellab.py` pads it to the 48×48 spec canvas). 5 generations for the still, 10 for the asset with its animations.

### Description

Dawn Priest, a Sunmarch soldier of the Sunlit Order; the Tier 2 upgrade of the Acolyte: the same skeleton with heavier gear. Full body, side view facing right, low top-down three-quarter camera, standing ready. Human proportions, chunky and stylised. Sun mitre, staff topped by a sun disc. Polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth; shape language: rectangles and verticals. Team colour: a bright blue sash or tabard stripe across the chest and a blue back piece, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 24,
 "height": 40,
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

`palette`: the sunmarch subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#101E39 #1E2E77 #203453 #252B34 #324C6D #3774D4 #40261E #466587 #4E535B #583A2F #7699B8 #7B7E85 #7ECFF6 #884025 #896555 #8A561C #92B4CF #AAADB2 #B0CFE5 #B8724E #BB957F #DDDEE1 #E0AA87 #EFA323 #F0C8AB #FAC053 #FFFFFF`

`style_image`: `assets/units/sunmarch/dawn_priest/source/concept_owner.png`; `assets/units/sunmarch/dawn_priest/master.png`; the approved `acolyte` master (same skeleton, GDD 13.3). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id dawn_priest --out assets/units/sunmarch/dawn_priest/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 1)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 6 frames at 12 fps: raises its focus and heals an ally (animate_character (custom v3) from the saved character, 1)
5. death 6 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The batch 1a generation (2026-11-05)

`create_image_pro_flash`, 24x40, seed 0, `max_colors` 16, palette sunmarch (27 colours of guildhall-256, the outline and team A ramp included), no style image. Job `51aadf7d-dde0-49bb-b9d6-7339444ac859`.

> Dawn Priest, a Sunmarch high priest; the Tier 2 upgrade of the Acolyte with richer robes. Full body, side view facing right, low top-down three-quarter camera, standing ready. Human proportions, chunky and stylised. A tall gold mitre with a sun emblem; long ivory robes with gold trim and a bright blue stole hanging down the front; a staff topped by a gold sun disc held upright in the near hand. Shape language: rectangles and verticals. Team colour: the blue stole, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Clean pixel clusters, no noise. Chunky stylised proportions, a readable staff, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

## v2 (2026-11-05, after the owner's review)

`create_image_pro_flash`, 24x40, seed 0, style image `assets/units/sunmarch/squire/master.png` (color_palette true), job `246daa92-3868-422a-9aa8-39904860fb17`. The prompt is v1's, shortened to the golden style: the design sentence, then "Muted, worn materials with soft three-step shading, light from the upper left; small gold accents only." The full text is stored with the job.
