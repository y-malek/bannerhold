# Squire Hall: golden master prompt

PixelLab MCP `create_image_pixflux`, 2026-10-31. Job `90fc636d-eee5-439d-aa90-4534d551f461`, image `e5b4fc58-7122-50dc-969e-f24290fab22f`, 1 generation.

Pro Flash (the tool behind the other six masters) costs 5 generations; the trial had 2 left, so this master uses pixflux, which takes an init image and a forced palette but no style reference. Re-roll it with Pro Flash and the Squire as `style_image` once a plan is active (Art Bible Appendix B #13).

## Description

Squire Hall, a Sunmarch infantry barracks building, a wide stone hall seen from a low top-down three-quarter camera, front wall facing the viewer. Pale dressed ivory stone walls on a stone plinth with two front steps, a tall pitched navy blue slate roof with a small square bell spire, a square wooden door under a gold sun lintel, two tall arched windows glowing warm gold, a weapon rack with spears and kite shields beside the door, two tall narrow bright blue cloth banners with a gold sun hanging on the front wall. Chunky readable shapes, simple clean silhouette, 1 pixel dark navy outline, transparent background.

## Parameters

```json
{
 "width": 48,
 "height": 48,
 "init_image_strength": 60,
 "no_background": true,
 "view": "low top-down",
 "outline": "single color outline",
 "shading": "medium shading",
 "detail": "medium detail",
 "seed": 11
}
```

`init_image`: `source/init_blockout.png`, the Squire Hall blockout from `tools/art/make_art_lab.py` with the team codes made opaque (44×42 body on the 2×2 socket).

`color_image`: the sunmarch subset of guildhall-256 that `check_sprites.py` allows (27 colours, team A ramp included so the blue banner becomes the team slot):

`#101E39 #1E2E77 #203453 #252B34 #324C6D #3774D4 #40261E #466587 #4E535B #583A2F #7699B8 #7B7E85 #7ECFF6 #884025 #896555 #8A561C #92B4CF #AAADB2 #B0CFE5 #B8724E #BB957F #DDDEE1 #E0AA87 #EFA323 #F0C8AB #FAC053 #FFFFFF`

## Rejected candidate

`source/pixellab_pixflux_rejected.png`, job `79eca4c1-0e4b-4c12-a6b3-9e432e28e849` (1 generation): the same palette and init at strength 110, seed 12, with a prompt for a longer, lower hall with weapon racks on both sides. It kept the blockout's flat pale-blue walls and dropped the banners and racks.

## Import

```bash
python tools/art/import_pixellab.py assets/buildings/sunmarch/squire_hall/source/pixellab_pixflux.png --id squire_hall --out assets/buildings/sunmarch/squire_hall/master.png
```
