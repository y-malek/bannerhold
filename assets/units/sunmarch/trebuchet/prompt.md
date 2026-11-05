# Trebuchet

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 92×84 (the visible size / 0.96; `import_pixellab.py` pads it to the 144×144 spec canvas). 5 generations for the still, 17 for the asset with its animations.

### Description

Trebuchet, a Sunmarch siege engine; a siege unit. Full body, side view facing right, low top-down three-quarter camera, at rest. The whole engine in side view, its crew small beside it. Wheeled counterweight trebuchet, arm raises on the throw, 2 crew. Polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth; shape language: rectangles and verticals. Team colour: bright blue pennants on the frame, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Chunky stylised proportions, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 92,
 "height": 84,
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

`style_image`: `assets/units/sunmarch/trebuchet/source/concept_owner.png`; `assets/units/sunmarch/trebuchet/master.png`; `assets/units/sunmarch/acolyte/master.png`; `assets/units/sunmarch/bowman/master.png`; `assets/units/sunmarch/dawn_lancer/master.png`; `assets/units/sunmarch/dawn_priest/master.png`; `assets/units/sunmarch/lightbow/master.png`; `assets/units/sunmarch/squire/master.png`; `assets/units/sunmarch/sun_knight/master.png`; `assets/units/sunmarch/sun_seraph/master.png`. Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id trebuchet --out assets/units/sunmarch/trebuchet/master.png
```

### Then

1. one-direction object (animate_object) (create_object_pro_flash (source_image_id), 0)
2. idle 4 frames at 5 fps: breathing and a small weight shift; loops (animate_object (v3), 2)
3. walk 6 frames at 8 fps: a walk cycle facing right; loops, feet planted on each contact (animate_object (v3), 2)
4. attack 8 frames at 10 fps: the arm swings and the sling releases a boulder (animate_object (v3), 3)
5. hit 2 frames at 12 fps: flinches back from a blow (animate_object (v3), 2)
6. death 8 frames at 9 fps: falls and collapses on the ground (animate_object (v3), 3)
<!-- plan:end -->

## The batch 1a generation (2026-11-05)

`create_image_pro_flash`, 92x84, seed 2, `max_colors` 16, palette sunmarch (27 colours of guildhall-256, the outline and team A ramp included), no style image. Job `eaf14318-38b8-45a0-8cc8-ec7f4c8f7aa8`.

> Trebuchet, a Sunmarch siege engine. Full body, filling the whole height of the canvas. Side view facing right, low top-down three-quarter camera, at rest. A classic counterweight trebuchet in side view: a dark brown timber A-frame on a wheeled wooden base with four wheels, a tall pivot beam, the long throwing arm angled up at rest with its sling hanging, a heavy iron-banded counterweight box hanging from the short end, ropes and iron fittings, a gold sun painted on the frame. Two small Sunmarch crewmen beside it in ivory surcoats with blue stripes. Bright blue pennants on top of the frame. Gold trim on the top planes; shape language: rectangles and verticals. Team colour: the blue pennants and the crew's stripes, as a clear bright blue patch. No blue glow, blue steel or blue magic anywhere except the team colour. Clean pixel clusters, no noise. Chunky stylised proportions, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

## v2 (2026-11-05, after the owner's review)

`create_image_pro_flash`, 92x84, seed 2, style image `assets/units/brimhorn/war_mammoth/master.png` (color_palette false), job `ab68e367-691d-4fd3-b122-993c379e6f00`. The prompt is v1's, shortened to the golden style: the design sentence, then "Muted, worn materials with soft three-step shading, light from the upper left; small gold accents only." The full text is stored with the job.
