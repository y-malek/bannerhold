# Acolyte

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 24×36 (the visible size / 0.96; `import_pixellab.py` pads it to the 48×48 spec canvas). 5 generations for the still, 10 for the asset with its animations.

### Description

Acolyte, a Sunmarch soldier of the Sunlit Order. Full body, side view facing right, low top-down three-quarter camera, standing ready. Human proportions, chunky and stylised. Hooded ivory robe, censer on a chain. Polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth; shape language: rectangles and verticals. Team colour: a bright blue sash or tabard stripe across the chest and a blue back piece, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 24,
 "height": 36,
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

`palette`: the sunmarch subset of guildhall-256 that `check_sprites.py` allows (27 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#101E39 #1E2E77 #203453 #252B34 #324C6D #3774D4 #40261E #466587 #4E535B #583A2F #7699B8 #7B7E85 #7ECFF6 #884025 #896555 #8A561C #92B4CF #AAADB2 #B0CFE5 #B8724E #BB957F #DDDEE1 #E0AA87 #EFA323 #F0C8AB #FAC053 #FFFFFF`

`style_image`: `assets/units/sunmarch/acolyte/source/concept_owner.png`; `assets/units/sunmarch/acolyte/master.png`; `assets/units/sunmarch/bowman/master.png`; `assets/units/sunmarch/dawn_lancer/master.png`; `assets/units/sunmarch/dawn_priest/master.png`; `assets/units/sunmarch/lightbow/master.png`; `assets/units/sunmarch/squire/master.png`; `assets/units/sunmarch/sun_knight/master.png`; `assets/units/sunmarch/sun_seraph/master.png`; `assets/units/sunmarch/trebuchet/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id acolyte --out assets/units/sunmarch/acolyte/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 1)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 6 frames at 12 fps: raises its focus and heals an ally (animate_character (custom v3) from the saved character, 1)
5. death 6 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The batch 1a generation (2026-11-05)

`create_image_pro_flash`, 24x36, seed 0, `max_colors` 14, palette sunmarch (27 colours of guildhall-256, the outline and team A ramp included), no style image. Job `c951733d-3b81-4b57-806c-c34d9c7f839e`.

> Acolyte, a young Sunmarch healer-monk of the Sunlit Order. Full body, side view facing right, low top-down three-quarter camera, standing ready. Human proportions, chunky and stylised. Short brown hair, no helmet, face visible. A long ivory robe with a bright blue stripe down the front and a bright blue sash at the waist, gold trim at the collar and hem, brown sandals. A brass censer on a chain held forward in the near hand, with a thin wisp of pale grey smoke. Shape language: rectangles and verticals. Team colour: the blue stripe and sash, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Clean pixel clusters, no noise. Chunky stylised proportions, a readable censer, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

## v2 (2026-11-05, after the owner's review)

`create_image_pro_flash`, 24x36, seed 0, style image `assets/units/sunmarch/squire/master.png` (color_palette true), job `6809e234-8cb8-42cf-bc99-6345d2b55b57`. The prompt is v1's, shortened to the golden style: the design sentence, then "Muted, worn materials with soft three-step shading, light from the upper left; small gold accents only." The full text is stored with the job.
