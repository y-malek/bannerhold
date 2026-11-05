# Skullsplitter: golden master prompt

<!-- plan:start: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->
## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)

PixelLab MCP `create_image_pro_flash` at 32×52 (the visible size / 0.96; `import_pixellab.py` pads it to the 48×56 spec canvas). 5 generations for the still, 10 for the asset with its animations.

### Description

Skullsplitter, a Brimhorn clan warrior, a burly human of the fire mountains (not an orc, not a dwarf) with a human face under the helm; the Tier 2 upgrade of the Ironjaw: the same skeleton with heavier gear. Full body, side view facing right, low top-down three-quarter camera. Blackened iron half-helm with big curled cream ram horns, broad shoulders, one big blackened iron shoulder plate with spikes, dark brown hide and fur clothing, ember orange war paint, a bright blue sash across the chest, a huge two-handed blackened iron cleaver with a glowing ember orange edge. No blue glow, blue steel or blue magic anywhere except the team colour. Make the curled ram horns big and clear, the strongest shape on the head; the shoulder plate must not read as a face; in the idle the cleaver is held upright or rests on the shoulder, so it fits the frame. Chunky stylised proportions, an oversized readable weapon, a simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 32,
 "height": 52,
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

`palette`: the brimhorn subset of guildhall-256 that `check_sprites.py` allows (29 colours: the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):

`#101E39 #1E2E77 #29140F #311E22 #3774D4 #40261E #473135 #52170B #583A2F #5E4649 #6D2B16 #70001E #716854 #755C5D #7ECFF6 #896555 #8E7273 #9B443C #A15837 #A7A084 #BB957F #C42531 #CCC7AA #CD8E68 #E76C00 #EFA323 #FAC053 #FF9D4F #FFFFFF`

`style_image`: `assets/units/brimhorn/skullsplitter/source/concept_spritecook.png`; the 16 px still in `assets/units/brimhorn/skullsplitter/master.png` guides identity in words only, never as an image (ART_BIBLE.md 21.7). Usage note: "same design and proportions; ignore its pixel size and its colours".

### Import

```bash
python tools/art/import_pixellab.py <raw.png> --id skullsplitter --out assets/units/brimhorn/skullsplitter/master.png
```

### Then

1. character from the still (rotations) (create_character_pro_flash (source image), 1)
2. idle 4 frames at 6 fps: breathing and a small weight shift; loops (animate_character (custom v3) from the saved character, 1)
3. walk 6 frames at 10 fps: a walk cycle facing right; loops, feet planted on each contact (animate_character (custom v3) from the saved character, 1)
4. attack 6 frames at 12 fps: a wide sweeping strike with its weapon (animate_character (custom v3) from the saved character, 1)
5. death 6 frames at 10 fps: falls and collapses on the ground (animate_character (custom v3) from the saved character, 1)
<!-- plan:end -->

## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the section above)

PixelLab MCP `create_image_pro_flash`, 2026-10-31. Job `9eb59a68-1b2c-4f6f-ad4b-aadf4e401b02`, image `e6e15d1c-97d7-5a2a-8dc0-ec711262b121`, 5 generations.

### Description

Skullsplitter, a heavy Brimhorn clan warrior, a burly human (not an orc), full body, side view facing right, low top-down three-quarter camera, standing ready. Blackened iron half-helm with big curled cream horn ram horns, broad shoulders, one big blackened iron shoulder plate with spikes, dark brown hide and fur clothing, ember orange war paint, a bright blue sash across the chest, a huge two-handed blackened iron cleaver with a glowing ember orange edge. Wide heavy body, low centre of mass, chunky stylised proportions, oversized readable cleaver, simple clean silhouette, 1 pixel dark navy outline, transparent background.

### Parameters

```json
{
 "width": 32,
 "height": 32,
 "no_background": true,
 "max_colors": 16,
 "seed": 11,
 "style_options": {
  "color_palette": false,
  "outline": true,
  "detail": true,
  "shading": true
 }
}
```

`palette`: the brimhorn subset of BLK-NX64 that `check_sprites.py` allows (18 colours, team A ramp included so the blue cloth becomes the team slot):

`#12173D #322D89 #3E83D1 #3F1F3C #5C5D41 #61393B #721C2F #895654 #8CDAFF #988F64 #B23C40 #CC817A #CDC599 #DD3745 #FF695A #FFAA6E #FFE091 #FFFFFF`

`style_image`: `source/style_reference.png`, east rotation of PixelLab v3 character 6d08eff9-1056-4b70-a177-7dae559f0550 (2 generations), colours ignored. Usage note: "same warrior design, outline weight and pixel density; ignore its colours".

### Import

```bash
python tools/art/import_pixellab.py assets/units/brimhorn/skullsplitter/source/pixellab_pro_flash.png --id skullsplitter --out assets/units/brimhorn/skullsplitter/master.png
```
