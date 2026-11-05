# Lightbow

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 24×36 (the visible size / 0.96; `import_pixellab.py` pads it to the 48×48 spec canvas). 5 generations for the still, 10 for the asset with its animations.

### Description

Lightbow, a Sunmarch soldier of the Sunlit Order; the Tier 2 upgrade of the Bowman: the same skeleton with heavier gear. Full body, side view facing right, low top-down three-quarter camera, standing ready. Human proportions, chunky and stylised. Tall white-and-gold longbow, half-plate, arrows of light. Polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth; shape language: rectangles and verticals. Team colour: a bright blue sash or tabard stripe across the chest and a blue back piece, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 24,
 "height": 36,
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

`style_image`: `assets/units/sunmarch/lightbow/source/concept_owner.png`; `assets/units/sunmarch/lightbow/master.png`; the approved `bowman` master (same skeleton, GDD 13.3). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id lightbow --out assets/units/sunmarch/lightbow/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 1)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 6 frames at 12 fps: casts a bolt forward (animate_character (custom v3) from the saved character, 1)
5. death 6 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The batch 1a generation (2026-11-05)

`create_image_pro_flash`, 24x40, seed 11, `max_colors` 16, palette sunmarch (27 colours of guildhall-256, the outline and team A ramp included), no style image. Job `19c76181-aa10-40b8-bb6d-ca039bcd6029`.

> Lightbow, a Sunmarch archer; the Tier 2 upgrade of the Bowman with heavier gear. Full body, side view facing right, low top-down three-quarter camera, standing ready. Human proportions, chunky and stylised. A young archer with light brown hair tied back, a fair face visible; polished cool grey steel half-plate on the shoulders and chest over a bright blue tunic, brown leather trousers and boots, steel greaves. A tall white-and-gold longbow with a gold sun at the grip held forward in the near hand, an arrow of white-gold light nocked. Gold trim on the top planes; shape language: rectangles and verticals. Team colour: the blue tunic only, as a clear bright blue patch; hair, face and trousers are brown, never blue or navy. The light is white and gold only. No blue glow, blue steel or blue magic anywhere except the team colour. Clean pixel clusters, no noise. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

## v2 (2026-11-05, after the owner's review)

`create_image_pro_flash`, 24x40, seed 11, style image `assets/units/sunmarch/squire/master.png` (color_palette true), job `0d78f610-cb9e-4b7e-b392-b37fa70e9a9f`. The prompt is v1's, shortened to the golden style: the design sentence, then "Muted, worn materials with soft three-step shading, light from the upper left; small gold accents only." The full text is stored with the job.
