# Next steps after the golden sample (prepared 2026-11-05)

**Status:** preparation only. No generation spent, no reviewed art changed. Two decisions are the owner's (section 4).

The golden sample is merged and owner-reviewed (Art Bible C.8, PR #21). Production Recommendation section 8 orders
what comes next: **the hand pass on the golden sample, then one faction at a time** (its troops, its buildings, then
shared assets), each batch through the quality gates (Production Recommendation 5, Bible 21.6).

## 1. What's ready

| Ready | Where |
|---|---|
| The owner's concept images, tracked and indexed: what to take from each and what not to | `docs/art/proposals/owner-brief-2026-11-01/concepts/README.md`; Bible 1.4 |
| **A concept crop for 49 assets**: all 29 faction troops, the 8 hero classes, the Builder, the four Keeps, the Dawn Cathedral, the Necropolis and the Ironjaw Den (with its state strip); signature poses for 4 heroes and 2 Legends | `<asset>/source/concept_owner.png` (`signature_concept_owner.png`, `states_concept_owner.png`); made by `docs/art/proposals/owner-brief-2026-11-01/crop_concepts.py` |
| Every brief names its references, best first: the owner's concept, then the shared skeleton or the faction's owner-reviewed masters (the Rook for guild heroes, the Squire Hall's camera and finish for buildings) | `docs/art/PIXELLAB_PLAN.md`, `assets/manifests/pixellab_plan.json` |
| The working methods found in the review | Key-posed attacks (Bible C.8, round 2); `tools/art/stabilize_clip.py` for big bodies (round 3); buildings' loops made from the master (`hall_loops.py`) |
| PixelLab: **1,505 generations** left in this cycle (resets 2026-12-05) | `get_balance`, 2026-11-05 |

## 2. The hand pass on the golden sample

Lone ("orphan") pixels in the reviewed troops, all frames together, from `check_sprites.py` (it counts them on troops
only; more than 6 in a frame fails):

| Asset | Orphan pixels | Worst clips | Walk frames over the drift rule |
|---|---:|---|---:|
| Skullsplitter | 2,284 | attack 623, walk 582 | 2 (and idle 1) |
| Squire | 1,243 | walk 333, attack 303 | 2 |
| Boneling | 486 | walk 126, attack 99 | 5 (and idle 1) |
| Captain Rook, Bone Colossus, War Mammoth | not counted (not troops) | | 2, 4, 2 |
| Squire Hall | not counted | | 0 |

Two ways to do it (Bible 21.2 step 4, Production Recommendation risk 2):
- **A. Automatic first pass, then by hand.** Re-import each clip from its kept raw frames with
  `import_pixellab.py --strip --fix-orphans` (lone pixels take their commonest neighbour's colour, down to 6 a frame).
  Then the owner or an artist finishes faces, weapon tips and walk contacts in Aseprite. It's quick, but it changes
  reviewed art, so the owner looks again at 1080p.
- **B. By hand only**, in Aseprite. Slower; nothing changes without an artist's eye.

The walk-drift rule (bounding box moves more than 1 px between frames) flags walks the owner called "good for now".
A walk's legs swing, so the box moves. The rule should measure the body (above the legs) instead. That's a tool fix,
not art.

## 3. The first faction batch

Generations before retries, from the plan. Gate 3 measured about ×1.5 in retries for characters; buildings aren't
measured yet.

| Faction | Characters | Buildings | Total | With ×1.5 | Already approved |
|---|---|---|---:|---:|---|
| **Sunmarch** | 8 troops 92, Valen 23 | 14: 391 | **506** | about 760 | Squire, Squire Hall |
| Marrowkin | 7 troops 78, Sable 23 | 15: 418 | 519 | about 780 | Boneling, Bone Colossus |
| Brimhorn | 7 troops 78, Borr 23 | 15: 418 | 519 | about 780 | Skullsplitter, War Mammoth |
| Goldbanner | 7 troops 77 | 17: 384 | 461 | about 690 | Captain Rook |
| Guild | 8 heroes 160, the Builder 9 | | 169 | about 250 | |

(Sunmarch troops: Sun Knight 10, Bowman 10, Lightbow 10, Acolyte 10, Dawn Priest 10, Dawn Lancer 12, Sun Seraph 13,
Trebuchet 17 = 92, plus Valen's 23.)

**Recommendation: Sunmarch first.** It has two approved assets that set its style (the Squire for its troops, with
the Sun Knight sharing its skeleton; the Squire Hall for its buildings). It's the example faction in most of the
owner's concept sheets, so its references are the strongest. One faction (about 760 with retries) fits this cycle's
1,505 with room for a second faction's troops.

Order inside the batch:
1. **Troops (1a):** the Bowman and the Acolyte first (the Lightbow and the Dawn Priest share their skeletons), then
   the Sun Knight (on the approved Squire's), the Lightbow and the Dawn Priest; then the Trebuchet, Dawn Lancer and
   Sun Seraph (siege and Elites); then Valen.
2. **Buildings (1b):** the Keep first (it sets the House's architecture), then the 13 others with their states as
   edits.
3. Each half goes through the gates, then the owner's 1080p review in a scene like `tests/art_lab/golden_review.gd`.

## 4. Decisions for the owner

1. **Which faction first?** Recommended: Sunmarch.
2. **The hand pass: A or B?** (Section 2.)
