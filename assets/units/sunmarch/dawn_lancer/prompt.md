# Dawn Lancer

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 68×56 (the visible size / 0.96; `import_pixellab.py` pads it to the 72×72 spec canvas). 5 generations for the still, 12 for the asset with its animations.

### Description

Dawn Lancer, a Sunmarch rider; an Elite unit with richer trim and an Elite plume or pennant. Full body, side view facing right, low top-down three-quarter camera, standing ready. A rider on a horse, both in side view. Barded warhorse, couched lance, sun-crest helm. Polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth; shape language: rectangles and verticals. Team colour: a bright blue stripe on the horse's caparison and a blue sash on the rider, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 68,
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

`style_image`: `assets/units/sunmarch/dawn_lancer/source/concept_owner.png`; `assets/units/sunmarch/dawn_lancer/master.png`; `assets/units/sunmarch/acolyte/master.png`; `assets/units/sunmarch/bowman/master.png`; `assets/units/sunmarch/dawn_priest/master.png`; `assets/units/sunmarch/lightbow/master.png`; `assets/units/sunmarch/squire/master.png`; `assets/units/sunmarch/sun_knight/master.png`; `assets/units/sunmarch/sun_seraph/master.png`; `assets/units/sunmarch/trebuchet/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id dawn_lancer --out assets/units/sunmarch/dawn_lancer/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 2)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 8 frames at 12 fps: a forward strike with its weapon (animate_character (custom v3) from the saved character, 1)
5. hit 3 frames at 15 fps: flinches back from a blow (animate_character (custom v3) from the saved character, 1)
6. death 8 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## The batch 1a generation (2026-11-05)

`create_image_pro_flash`, 68x52, seed 5, `max_colors` 18, palette sunmarch (27 colours of guildhall-256, the outline and team A ramp included), no style image. Job `db6c87a1-fd73-4a40-b8fd-d712fbb7c0e4`.

> Dawn Lancer, a Sunmarch knight rider; an Elite unit with richer trim and a tall plume. Full body, side view facing right, low top-down three-quarter camera, standing ready. A brown warhorse in full side profile, its long head and neck pointing right, all four legs and hooves visible below a short ivory caparison that ends above the knees; the rider sits upright in the saddle. The rider in polished cool grey steel plate with a closed sun-crest helm and a tall bright blue plume, a long steel lance couched forward past the horse's head. The horse's caparison is ivory with a bright blue stripe and gold trim; brown leather reins. Shape language: rectangles and verticals. Team colour: the blue plume, the caparison stripe and a blue sash on the rider, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Clean pixel clusters, no noise. Chunky stylised proportions, an oversized readable lance, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

## v2 (2026-11-05, after the owner's review)

`create_image_pro_flash`, 68x52, seed 5, style image `assets/units/sunmarch/squire/master.png` (color_palette true), job `23b4cc04-cafe-49e6-8eb9-d6cdc272f39f`. The prompt is v1's, shortened to the golden style: the design sentence, then "Muted, worn materials with soft three-step shading, light from the upper left; small gold accents only." The full text is stored with the job.
