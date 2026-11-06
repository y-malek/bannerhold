# Bannerhold: Game Design Document

**Version:** 2.13
**Date:** 2026-11-06
**Owner:** Youssef
**Build team:** Claude Code with Godot MCP (code) and PixelLab MCP (art)
**Status:** Deterministic Godot core built (milestone 2); balance re-tuned on it; content tested in simulation; v2.5 fix batch applied and re-tested; v2.6 open balance issues worked through (0.6); v2.7 economy-first play fixed (0.7); v2.8 Gravecutter kit change (0.8); v2.9 art spec from the Art Bible (0.9); v2.10 master palette guildhall-256 (0.10); v2.11 alpha scope, price, palette credit and the effects layer (0.11); v2.12 Castle Fight match rules with a builder, desktop only, 48 px art detail, price $9.50 (0.12); the core plays the v2.12 rules (`balance.json` v0.5.0, 0.12) and section 15 is re-measured on them

**Single source of truth for numbers:** the files in `data/` (`balance.json` v0.5.2 for match numbers, plus 8 content files; see `data/README.md`). The tables in this document copy those files. If they disagree, the data file wins.
**Check:** `python3 tools/validate_data.py` checks the data files and the hero tables in section 8.
**Simulation:** the Godot core (`core/`, see `core/README.md`) is the reference. `sim/` is the first Python model; it is kept for history (section 15.0).

---

## 0. How to read this document

- **Sections 1–2:** what the game is.
- **Sections 3–8:** the match, the economy, combat, factions, and heroes.
- **Section 9:** the guild career (PvE campaign) and the unlocks.
- **Sections 10–12:** the opponent AI, multiplayer-ready code, and the desktop PC target (the Steam Deck is a later port).
- **Sections 13–14:** art, tools, and pipeline.
- **Section 15:** simulation results.
- **Sections 16–19:** scope, open decisions, the name reference, and the change log.

**Tags used in the tables:**
- **[SIM]:** the value was tested in simulation: on the Godot core from v2.4 (section 15), in the Python lane model before. Numbers marked "(Python model)" were not re-measured.
- **[DESIGN]:** the value is a starting point that the Godot build must test.

### 0.1 Decisions applied in v2.1

| # | Decision (Youssef) | Result in this version |
|---|---|---|
| 1 | Destroying the Keep is the way to win | Keep kills ended 72% of simulated matches (Python model; 95% on the Godot core, 15.1). Supremacy is no longer a win; it became **Breach**, which exposes the Keep (3.4). |
| 2 | All factions available from the start; heroes and elite units unlock | No faction unlocks. Hero classes, Elite units, and Legends unlock through the career (9.8). |
| 3 | PC and Steam Deck | New section 12. The art spec changed for integer scaling on both (13.2). |
| 4 | Banner win at 100 points | Done. The Banner now also gives its holder +15% damage (3.5). |
| 5 | Unique, catchy, easy names | Every faction, class, unit, building, skill, relic, edict, and item has a new name (section 18). |

**Additions I proposed in v2.1:**
- The realm is renamed from "Aethelgard" to **Valewyn** (say "VALE-win"). Accepted in v2.2.
- Each faction has 2 Elite units.

### 0.2 Decisions closed in v2.2

| # | Decision (Youssef) | Result |
|---|---|---|
| 1 | Keep the 32/64 art spec | 640×360 logical view, 32×32 troops, 64×64 heroes (13.2). The HD option is dropped. |
| 2 | Accept the realm name Valewyn | Used everywhere. A trademark check is still needed before release (18.1). |
| 3 | Accept the unlock thresholds | 200 / 500 Renown for classes; 3 / 8 faction wins for Elites (9.8) |

### 0.3 Changes in v2.3 (found while writing the data files)

Writing every skill, item, and rule as data exposed these problems. Each fix is in the data files and in this document.

| # | Problem | Fix |
|---|---|---|
| 1 | 10 skill picks from a pool of 10: every level 30 hero of a class ended with the same skills, and the last picks had fewer than 3 offers | 1 pick every 4 levels = 7 picks. A level 30 hero owns 7 of 10 pool skills (8.5). |
| 2 | Unspent Favor converted to Renown 1:1. This paid players to hoard Favor instead of using Crowd Boons, and unlocked the 200 Renown classes in 2–3 matches | 1 Renown per 12 Favor **earned**, spent or not. 200 Renown after about 7 matches, 500 after about 16 (5.2, 9.8). |
| 3 | The HST formula gave 25% cooldown reduction at the baseline, so listed cooldowns were wrong | HST 100 is neutral; reduction grows above 100 (8.5). |
| 4 | Stormwright's Mana Guard needed a mana system that does not exist | Replaced with **Charged Air** (8.2). |
| 5 | Nightfang's Unseen ("ignores the frontage limit") did nothing: frontage limits melee, and Nightfang is ranged | Unseen now makes towers and the Keep attack Nightfang last (8.2). |
| 6 | The sim's "Striker" baseline was Nightfang, a Skirmisher. The Striker role had no buyout minimum of its own | Role minimums: Vanguard 80, Skirmisher 70, Striker 75, Weaver 60 (8.3). |
| 7 | "About 3 Mythic offers per career" was wrong: each pool has 1 Mythic | Pity guarantees the Mythic offer by pick 5 (8.5). |

### 0.4 Changes in v2.4 (Godot core built; untested systems tested)

| # | Change | Result |
|---|---|---|
| 1 | v2.3 changes accepted (Youssef) | – |
| 2 | Deterministic Godot core built and tested (11.1) | 30 tests pass, including replays from the command log |
| 3 | The Python model's results depended on its 0.5 s step (15.0) | The Godot core at 20 Hz is now the reference |
| 4 | Factions re-tuned on the Godot core with real heroes (7.7) | Overall 46–57%; 4 of 6 pairings still outside 40–60 |
| 5 | New [DESIGN] runtime rules: hero retreat, no trigger chains, damage-over-time refresh (8.3, `data/README.md`) | Retreat is worth about +19 points |
| 6 | Every content system tested (15.5) | Fix list in 15.4 and 15.5; nothing changed yet |

### 0.5 Changes in v2.5 (fix batch applied and re-tested)

Decisions (Youssef): apply the fix batch, keep the hero retreat rule, keep the Banner win at 100 points. The budget for flat +10% stat Commons stays open (17 #2). Before-and-after numbers: 15.6.

| # | Change | Result |
|---|---|---|
| 1 | Fan of Fangs data bug fixed. 28 pool skills, Galeblade's passive and 6 relics re-priced, in 5 test rounds (8.2, 8.8) | Arena: 76 of 80 pool skills in budget (v2.4: 55); none too strong (v2.4: 13). The other 4 are arena-limited (15.6) |
| 2 | 11 of 16 Ascended skills re-balanced (8.2) | Every Ascended skill except Sun Duel tests at +3% to +27% in the arena (v2.4: 7 of 16 at +1.4% or less). Sun Duel −14% vs Wide Call +3%; in full matches +1 vs +5 points, within noise |
| 3 | New [DESIGN] rule: **healers keep heal reach** (8.3, `data/README.md`) | Owl Feather on Lightmender: −40% → −9% in the arena, −13 → −3 points in full matches |
| 4 | 6 classes raised (VIT and MGT; 8.1) | As a second hero: 43–49% (v2.4: 27–43%). Runebinder needed ×2.3 power; after v2.5 a kit change replaced its raise (48%, 15.4 #3) |
| 5 | Legends cut: no birth bonus, home House bonus +10% → +3%, no Peerless affinities, Grave Call and Mountain's Wrath cut (8.10) | +10 to +14 points at home (v2.4: +26 to +38); target +8 to +12 |
| 6 | 7 Edicts re-priced (8.9) | All 12 between −3 and +9 points (v2.4: −9 to +17) |
| 7 | 3 contract thresholds raised (`contracts.json`) | Iron Keep 41% of wins (v2.4: 100%), Hero Hunter 28% of matches (77%), Banner Bearer 39% (62%) |
| 8 | Temperament prices follow measured value (8.7) | – |
| 9 | Rival hero levels 6 / 15 / 20 / 25 / 29 (9.1) | Win rate from levels alone: 46–54% per division (v2.4: 58–77%) |
| 10 | Faction balance re-checked at 20 Hz (15.2) | Within 2 points of v2.4; the 4 pairings outside 40–60 are unchanged (15.4 #1) |
| 11 | Faction matchups fixed with per-unit levers (`balance.json` v0.4.1; 7.7): Arcane harpoons, Hedge Mage splash, stronger Lantern and Spike Towers, Sunmarch heals −30% and Squire +5%, Ghost Archer Rot, Lightbow −5% | Every pairing 43–57%, every faction 47–53% on seeds not used for tuning (v2.5: 4 pairings outside 40–60). Class results unchanged within noise (15.2) |

### 0.6 Changes in v2.6 (open balance issues worked through)

Decisions (Youssef): move the flat +10% stat Commons to Rare; keep Brimhorn's Arcane harpoons; remove the Legends' +3% home bonus if it balances them (it did). Request: solve the open balance issues (15.4) before the art work.

| # | Change | Result |
|---|---|---|
| 1 | 5 skills and 2 relics move from Common to Rare (8.2, 8.8). Class pools: 10 skills, 1 Mythic, 5–6 Common (`heroes.json`, validator) | They test +7.6% to +15.4% against the 10% Rare budget; only Stag Heart on Lightmender is under it (+3.2%) (15.4 #7) |
| 2 | The arena's troops are frozen at their v2.5 stats (`tools/arena_units.json`) | Faction tuning no longer moves the item benchmark: 0 skills and 0 relics too strong (v0.4.1 troops: 4 and 2) (15.4 #13) |
| 3 | Legends: no home House bonus; Mountain's Wrath 75 → 60 (8.10) | All four Legends at +8 to +12 points: Valen +11.1, Sable +9.3, Rook +11.1, Borr +8.2 (with the bonus: +9 to +18) (15.4 #11) |
| 4 | Conclave rule Brittle Keeps → Brittle Gates (Gates −20% HP) | Median match 410 s vs 430 s with no rule; Brittle Keeps changed nothing (15.4 #6) |
| 5 | Keep HP: the Breach stays as it is | A weaker Breach changes no winner; the first side to breach wins 99.8% (15.4 #6) |
| 6 | Gravecutter: a leaping Final Cut tested, the ×1.75 raise kept | The leap is worth 0 to +6 points (15.4 #3). Its Ascended pair is even on a second test: Soul Toll +6.0, Reaping Arc +6.2 (15.4 #12) |
| 7 | Economy-first play tested, not changed | Mints are not the cause: an AI with balanced timings that builds Mints is even with balanced, and rush beats every style. A Mint without a build tile or tax helped economy-first play but moved faction balance, so it was not kept (15.4 #5, still open) |
| 8 | Tools: per-match `balance_patches`, arena template rows, Mint flags `uses_build_tile` and `taxed` (default: the current rules), a test-only `eco` AI style, `economy` and `breach` experiments, `--seed0` for `match_items` and `match_items2` (`core/README.md`) | Default matches are unchanged: 30 of 30 checksums identical to v2.5 |

Faction balance, classes, contracts, the Favor pace and the match rhythm keep their v0.4.1 results (15.1–15.3): no v2.6 change touches a match without Legends or Conclave rules.

### 0.7 Changes in v2.7 (economy-first play)

Request: fix the last open balance issue, weak economy-first play (15.4 #5), without moving faction balance.

| # | Change | Result |
|---|---|---|
| 1 | Mints move off the build grid into 2 sockets of their own (3.8, 4.2; `balance.json` v0.4.2) | A Mint's real price was the barracks it pushed off the full grid. Every barracks also pays 3% income per tick, so economy-first play earned no extra gold (15.4 #5) |
| 2 | Economy-first AI: upgrades from 1:40 (was 3:20), Sanctum from 2:40 (was 2:00) (10) | Its slow upgrades were the largest single cause: +12 points against rush |
| 3 | Goldbanner Veteran Contracts 90 → 125 gold; Storm Harpooner damage 37 → 36 (7.4, 7.5, 7.7 item 5) | Offset the faction side effects of item 1: Goldbanner turns gold into troops fastest, and Brimhorn got the most tiles back |
| 4 | Tools: `econ_ablate` experiment, `tools/econ_diag.py`, match `trace`, AI style arrays and array indexes in `balance_patches` (`core/README.md`) | On the v0.4.1 data, default matches are unchanged: 20 of 20 checksums identical |
| 5 | Mint Master: "Win with both Mints built by 5:15" (was "Win with 2 Mints built"; `contracts.json` v0.2.1). New post-match stat `second_mint_s` (`data/README.md`) | Item 1 made the old condition free for any win without rushing (62% of wins). Now 32.6% of wins: economy-first wins 79%, balanced 23%, rush 0 (15.4 #14) |
| 6 | Captain Rook: WRD Strong instead of MGT Strong (8.10; `heroes.json` v0.2.3) | Rook read +14.4 on v0.4.2. Pay Day was not the cause (about 1.5 points on both the v2.6 and the v2.7 rules); the evener AI styles let Rook's stat edge decide more Goldbanner mirrors. Now +9.4 on five seed sets not used for choosing (15.4 #11) |

**Results.** Fixed AI styles in mirror matches, on seeds not used for tuning (1,200 matches): economy-first vs balanced 55.2%, vs rush 44.8%, rush vs balanced 50.7% (v2.6: 37.2%, 25.3%, 57.0%). Over five seed sets (2,000 matches per pair): 50.0%, 42.9% and 55.2%; no set is outside 40–60. Faction table: reference baseline 48.0–52.1% per faction and 45.0–54.0% per pairing; new seeds (500 per pairing) 48.5–51.1% and 46.8–55.0% (15.2). Matches run about 10 s longer (median 7:22). The class and Legend tests moved within sampling noise on the same seeds (15.2), but on three new seed sets Captain Rook read +14.4, above the +8 to +12 target; with WRD Strong instead of MGT Strong (item 6) Rook reads +9.4 on five seed sets not used for choosing (15.4 #11). Of the other content tests re-run on v0.4.2 (15.6), only the Elites table and one level-gap row moved beyond noise: with Elites, Sunmarch won 40% at 10 Hz. At the reference settings (20 Hz, two new seed sets) it wins 45%, and the Elites cost it about 3 points, mostly through the Lancer Stable (15.4 #15, closed without a data change). Side effect: the Mint Master contract got easy (62% of wins), so it now asks for both Mints by 5:15 (item 5, 15.4 #14).

### 0.8 Changes in v2.8 (Gravecutter kit)

Request (Youssef): Gravecutter first, before the art work. It was the last class carried by a stat raise (×1.75 power since v2.5; 15.4 #3).

| # | Change | Result |
|---|---|---|
| 1 | **Final Cut** hunts: every 8 s (was 12), leap to the lowest-HP enemy within 4 tiles and strike it for 200% damage; execute it if it is left below 15% HP; a kill resets it (8.2; `skills.json` v0.2.3) | Its damage now reaches the back line. The leap alone or the strike alone is worth about +6 points, both together +27 (15.6) |
| 2 | Gravecutter's ×1.75 stat raise is removed: VIT 105, MGT 115 at level 10 (was 139, 152; `heroes.json` v0.2.4) | As a second hero: 49.6% on three new seed sets (1,200 matches, ±1.4; the v2.7 Gravecutter 47.7% on the same seeds), 53.7% in the class test (v2.7: 44.0%) (15.4 #3) |
| 3 | Reaping Arc strikes the 2 lowest-HP enemies for 125% each and executes below 20%; Death's Door strikes for 300% and executes below 35% (8.2) | Arena: Reaping Arc +19.2%, Soul Toll +17.7%; full matches +5.7 and +5.9 points (15.4 #12). Death's Door +17.2% (Mythic budget 18%); with only the new Final Cut it fell to +4.2% |
| 4 | Tools: `kit_sweep` rows `gravecutter:v28_*`; the older Gravecutter rows restore the v2.7 kit and raise explicitly (`tools/experiments.py`) | The older rows keep their meaning on the v2.8 data: the v2.7 row reproduces 48.0% (47.5% recorded) |

**Side effect:** as the first hero, in Ironwall's Vanguard slot, Gravecutter reads 43.3% (v2.7: 49.0%, ±2.9). Without the raise it has less HP to hold the front line. It is a Striker, not a Vanguard; not changed. Every other class row in the class test is identical to v2.7, every other arena item is unchanged, and no default match has a Gravecutter, so faction balance and the other tests are untouched.

### 0.9 Changes in v2.9 (art spec)

Decisions (Youssef): accept the recommendations in the Art Bible (`docs/art/ART_BIBLE.md`, Appendix B). The Art Bible is now the art standard; this section and section 13 summarise it. No number in `data/` and no simulation rule changed.

| # | Change | Why |
|---|---|---|
| 1 | Heroes are human-sized: classes 1.03–1.15× troop height (21–23 px), Legends up to 1.25× (25 px). The 64×64 canvas stays (13.2) | At 2× (about 38 px) heroes read as giants and collide with the golems; heroes now stand out by silhouette, motion, a team ground ring and their class colour |
| 2 | New canvases sized to the artwork, not the reverse: Elites 48, large Elites and siege 64, Trebuchet and War Mammoth 96, Pikeman 48, barracks 48, tower 32×64, Shrine 64×80, Elite Hall 64, Keep 128, Gate 48×112 (13.2) | Golems must tower, siege must look like siege, a Keep must look like a fortress, and the Gate must span the path |
| 3 | The view draws 6 more tiles of base behind the Keep; base layout v1 at true scale (3.1) | The 10-tile base holds 14 build sockets beside the path only in a 3-column grid. Only the Keep, towers, spawn and Gate have simulation positions, so nothing in the simulation moves |
| 4 | Troop hit reactions are a shader flash and a 1 px recoil, not drawn frames; Elites and heroes keep drawn hits (13.3) | Saves 22 animations (66 frames); with up to 360 units drawn troop hits are rarely seen |
| 5 | Team colours use a team slot on every sprite; the alpha-coded mask is prototyped in milestone 3 before it is final (13.1) | A colour-keyed swap would ban its key colours from every faction palette |
| 6 | Brimhorn are human war-clans, not orcs or dwarves (7.5) | Keeps them distinct from the proposed Redmaw and Deepforge factions |
| 7 | The master palette is BLK-NX64 (64 colours; replaced by guildhall-256 in v2.10, 0.10). The reference pack's faction palettes and the concept images are mood references only (13.5) | One authoritative palette |
| 8 | Eight proposed expansion factions added to the roadmap as proposals, with a priority (7.8) | Proposals only; each still needs the budget check and a 45–55% win rate |
| 9 | Milestone 3 is the 7-asset golden sample of the Art Bible (16.3) | It tests every scale tier, not only troops and one hero |

### 0.10 Changes in v2.10 (master palette)

Decision (Youssef): approve Art Bible Appendix B #14. No number in `data/` and no simulation rule changed.

| # | Change | Why |
|---|---|---|
| 1 | The master palette is guildhall-256 (256 colours) instead of BLK-NX64 (13.1, 13.5). Faction subsets and per-sprite colour budgets stay; six signal colours are kept for UI and gameplay signals | BLK-NX64 has no neutral grey: generated art snapped to it turned steel teal. With greys, PixelLab output can be snapped to the palette, so its characters and animations can be used |
| 2 | Outline #101E39 instead of #12173D (13.1); team ramps A #1E2E77 #3774D4 #7ECFF6, B #70001E #D64642 #E97970 (Art Bible 4.4) | The nearest guildhall-256 colours; the team ramps still need the 1× team test |

### 0.11 Changes in v2.11 (alpha, price, effects)

Decisions (Youssef): #1-#3. Youssef left Art Bible Appendix B #16 and #18 to Claude ("you decide the best for the game"); Claude approved both with the Art Bible's conditions (#4, #5). No number in `data/` and no simulation rule changed.

| # | Change | Why |
|---|---|---|
| 1 | Milestone 4, the vertical slice that 5–10 outside players test (the alpha), has all 4 factions instead of 2 (16.3) | Testers play the whole launch roster, and every faction pairing gets played by people as well as tested in simulation (15.2) |
| 2 | Business model: premium, no microtransactions. Price $9 (USD), $5 at launch (17) | Steam caps a launch discount at 40% for 7–14 days, so $9 can go no lower than $5.40 at launch; how to reach $5 is open (17 #1) |
| 3 | The master palette, Guildhall 256, is used with credit to its author, Eric Johnson, in the game's credits (13.1) | Its page states no licence |
| 4 | Effects layer: in-world effects may use alpha fades, additive light and particles on their own canvas layer. Unit and building sprites stay opaque palette art, and an effect's colour still comes from its family ramp (13.1; Art Bible 4.6, 13.6) | Light and soft fades make hits, heals and spells read at a glance, and opaque dithered fades cannot do that; the sprites keep the pixel look. The effect caps stay; the overdraw with 360 units is profiled on the Deck before the caps are final |
| 5 | Effects are authored offline with pixelfx (MIT, pinned), redrawn at Bannerhold's scale in the family ramps. It exports a colour sheet, a light sheet and the hit timing per effect; the game ships no JavaScript (14.1; Art Bible 21.1) | A free toolkit for the 33 launch effect families. In the probe, its hit spark kept every colour pixel on the palette; its torch and heal used their own colours, which the Art Bible's rules replace |

### 0.12 Changes in v2.12 (Castle Fight rules, desktop, art detail)

Decisions (Youssef, 2026-11-01): #1-#8. Where a decision left a detail open, the GDD sets a default and lists it in section 17 (#6-#11). **The Godot core and `data/` play these rules since `balance.json` v0.5.0** (table below); section 15 reports the match lengths, faction rates, rhythm and contracts measured on them.

| # | Change | Why |
|---|---|---|
| 1 | **The builder.** The Architect is a unit on the field: the builder. It is the only unit the player controls. It never leaves its own Keep premises (the base, tiles −6 to 10, behind its Gate line). It builds every building and repairs (3.7) | Castle Fight's rules: one builder, everything else automatic |
| 2 | **No unit commands.** Troops, siege, Elites and heroes act on their own. Gate Hold and Release, Captain's Horns and the per-line and per-hero priority rules are removed (3.7, 3.10, 8.3, 10). The match is strategy, composition and economy | "The builder is the only controllable unit" |
| 3 | **Everything in a base can be destroyed.** Every unit can attack the towers, barracks, workshops, Sanctum, Mints, Shrine and Elite Hall the player built, as well as the Gate and the Keep (3.1, 3.8) | Was: troops ignored barracks; only siege and Raze heroes targeted them |
| 4 | **One way to win: destroy the enemy Keep.** The Banner win (100 points) and the Verdict at 10:00 are removed. The Banner stays as the centre objective for Favor and damage. From 10:00, overtime raises structure damage until a Keep falls (3.2, 3.3, 3.5) | "A player only wins by overwhelming the enemy and destroying their main Keep" |
| 5 | **Desktop only at launch:** Windows and Linux PCs with mouse and keyboard. The Steam Deck (and gamepad play) is a port after launch (1.4, 12, 16) | Owner decision |
| 6 | **Art detail: 48 px minimum, 256 px maximum.** Units and buildings are drawn on canvases from 48 px (the smallest troop) to at most 256 px (the largest asset, the Keep, is 192). This is detail per pixel, not a zoom: the camera still shows 40 lane tiles and every entity keeps its size in tiles; each is drawn at 24 px per tile instead of 16 (2.25× the pixels). The logical view becomes 960×540: ×2 on 1080p, ×4 on 4K (12.2, 13.2; Art Bible v1.4) | Owner decision. With the Deck dropped, 960×540 scales by a whole number on the main desktop screens; PixelLab generations for the whole game rise about 5 % (4,092 → 4,308 before retries; `tools/art/estimate_pixellab.py`) |
| 7 | **Price: $9.50, $5.70 at launch** (exactly Steam's 40 % launch-discount cap). Closes 17 #1 | Owner decision |
| 8 | **Budget scope:** the budget covers the art and the game only (`docs/BUDGET.md`); audio is not budgeted for now (14.3) | Owner decision |

**In the core and the data (`balance.json` v0.5.0, 2026-11-03; proposed by Claude, for Youssef's approval).** Each number is the section 17 default or a new detail the rules needed; none was tuned. Evidence: 15.1–15.3 and 15.4 #16.

| # | Change in the data | Evidence |
|---|---|---|
| a | **Builder** (`match.builder`): 4 tiles/s, builds for 5 s, starts on the path at tile 3.5 beside the Keep, reaches a footprint from 0.5 tiles; stays in the premises, tiles −6 to 10 (`match.premises`). Repair uses the existing `economy.repair` (1 gold per 20 HP, 50 HP/s). The AI repairs when its builder is idle, it has 200 gold or more, and a structure has lost 10% of its HP or more (10) | Core tests: walk + 5 s to a barracks, one job at a time, the premises limit, 50 HP/s for 1 gold per 20 HP. **The one-at-a-time 5 s build is what moved faction balance** (15.4 #16) |
| b | **Building positions** (`match.buildings`): the 14 build tiles, 2 Mint sockets, the Shrine and the Elite Hall at the cells of `docs/art/ART_BIBLE.md` 10.2, as [x, distance from the path]; build tiles listed safest first (nearest the Keep), plus the 2 empty cells as spares for Open Field's extra tile | The validator checks every footprint is in the premises, off the path, and overlaps none |
| c | **Building HP and armor** (17 #9): Fortified, Ward 20 (as towers), 10 HP per gold invested (towers average 10.7); an upgrade adds its price; the Shrine 2,000 HP | At 5 / 10 / 15 HP per gold the median match is 6:48 / 7:09 / 7:24 and no winner changes on the same seeds (15.1) |
| d | **Targeting:** units fight units first, then the nearest enemy structure within reach of its footprint; inside the enemy premises they walk to the nearer of the nearest enemy unit and building, leaving the path (siege: the structure); inside either premises an enemy unit behind them turns them back (defenders now turn on intruders) | Core tests: a troop leaves the path to hit a barracks; siege hits a building before the unit beside it |
| e | **Victory and overtime** (`match.overtime`, 17 #7): the Keep only; ×2.5 structure damage from 10:00, +0.5 per full minute. `match.sim_stop_s` 30:00 is a simulation safety stop, not a rule. Removed: `length_s`, the Banner win and points (`banner.points_per_tick`, `win_points`, `structure_points`, `keep_margin`), the Verdict, Gate Hold, `captains_horns` | 100% of 5,000 measured matches ended with a Keep destroyed; 0–0.2% reached overtime; none reached the stop (15.1) |
| f | **High Banner** (`edicts.json` v0.3.0): +1 Favor every 3rd Banner check held. **Banner Bearer** (`contracts.json` v0.3.0): hold the Banner for 60 checks (17 #10) | Banner Bearer is met in 10.6% of matches (60 points: 41.3%) (15.2) |
| g | **Early Overtime** replaces the Conclave rule Short Banner: overtime starts at 9:00 (`conclave_rules.json` v0.2.0; 17 #11) | Not measured |
| h | Smaller rule details: a destroyed tower stops paying its income (it kept paying before); a building pays and spawns from when it is finished, a barracks' first spawn half an interval later; the 2nd-Mint time (`second_mint_s`) is when both Mints stand | Core tests |

**Open after v0.5.0:** faction balance (Marrowkin 31.9%, Sunmarch 61.2%, Brimhorn 60.4%; 15.4 #16) needs a re-tune whose lever is the owner's choice; the content tests (15.5, 15.6), the Elites at the reference settings and the Conclave rules are still on v2.11 results. Siege Breaker and Gate Crusher still name only the Gate, towers and the Keep (`target_kind`), so they do nothing against the new buildings. `career.json` rival personalities keep a `hold` bias that no code reads now that Gate Hold is gone.


### 0.13 Changes in v2.13 (the base grid, faster kills)

Decisions (Youssef, 2026-11-06, watching the match viewer): #1-#3, the base "should be wider and also the buildings should not overlap each other. Apply grid system"; "the keep premise and all its surrounding be big". #4: "the units seem to have huge health bars which makes it longer to kill and not fun to watch".

| # | Change | Why |
|---|---|---|
| 1 | **The base grid** (`balance.json` v0.5.1 `match.buildings`): each socket in a cell the size of its art (3×3 tiles for a 2×2 socket, 4×5 for the Shrine, 4×4 for the Elite Hall), half-tile streets between cells, half a tile from the path. Below the path, 5 columns × 2 rows from behind the Keep to the towers. Above it, 4 columns × 2 rows behind the Keep, whose art covers the space above it. The 16 build cells (14 + 2 spares, safest first) and the 2 Mint cells fill them; the Shrine and the Elite Hall sit behind. | A hall's art is 3 tiles wide, but the sockets were 2.25 tiles apart, and the Keep's 8-tile art covered the first column: neighbouring halls overlapped and hid behind the Keep |
| 2 | **Keep premises: tiles −22 to 10** (were −6 to 10), so the builder reaches every cell. | The grid needs the room |
| 3 | **The validator checks the art cells:** no two overlap, nor the Keep's art. | The old check compared only the 2×2 footprints, so the art overlaps passed |
| 4 | **Units die 3× faster** (`balance.json` v0.5.2 `match.unit_damage_mult` 3): damage to troops, siege and heroes ×3, and every heal, regeneration and max-HP shield ×3 with it, so every matchup and healer keeps its relative strength. Structures are unchanged. One Squire kills another in about 20 s (was 59 s); a Bowman kills a Squire in 17 s (52) | Castle Fight's fights resolve in seconds; at ×1 a single duel took a minute (15.4 #18) |

Effect on matches: see 15.4 #17 and #18.
---

## 1. Vision

### 1.1 Pitch

*Bannerhold* is a single-lane siege auto-battler with a mercenary guild career, played by Castle Fight's rules. The only unit you control is your builder, and it never leaves your base. You choose:
- what your builder builds, and where,
- how you spend your economy (barracks, upgrades, Mints, towers, repairs),
- when to pay gold to bring a fallen hero back,
- which heroes to train across seasons.

Everything else fights on its own. You win only by overwhelming the enemy and destroying their Keep. Most matches end in 5½ to 8½ minutes; from 10:00, overtime pushes every match to a Keep kill.

### 1.2 Premise

In the realm of **Valewyn**, the Twelve Sovereign Houses outlawed open war. They settle disputes in the **Grand Siege Conclave**, a single-lane coliseum where chartered mercenary guilds fight sanctioned sieges.

- **The Houses lend their troops.** Before each siege, a guild signs a charter with one House and flies its colors. That is why any guild can field any faction.
- **The heroes belong to the guild.** They are mercenaries the guild hires, trains, and keeps across seasons.
- **The Banner:** the Conclave plants its banner at the center of the lane. The crowd and the judges favor whoever holds it.
- **The Bannerhold:** the guild that wins the Conclave Championship raises its own banner over the coliseum for a year.

### 1.3 Design pillars

| Pillar | Meaning | Test |
|---|---|---|
| **Build, don't command** | All agency is in building, economy, composition and roster choices. The builder is the only unit you control; no unit piloting. | A player can explain a win in terms of decisions. |
| **Break the Keep** | Destroying the enemy Keep is the only way to win (v2.12). | Every match ends with a Keep destroyed. |
| **Ten-minute sieges** | Most matches end at 5½–8½ minutes; from 10:00, overtime raises structure damage until a Keep falls. | Median 7:10; 90% end by 8:19; every match a Keep kill [SIM] (v2.12 rules, 15.1). |
| **A guild that remembers** | Heroes level, scar, retire, and hold grudges across seasons. | Players name their heroes and remember their stories. |
| **Read and counter** | Armor types and factions counter each other. Scouting shows what is coming. | The strongest pairing is 70/30 [SIM]. |

### 1.4 Platform, audience, mode

- **Platforms:** desktop PC (Windows and Linux on Steam). The Steam Deck is a port after launch (v2.12). See section 12.
- **Controls:** mouse and keyboard. Gamepad support comes with the Deck port.
- **Mode at launch:** single-player PvE career, plus custom matches vs AI.
- **Multiplayer:** after launch, in three steps: Ghost Guilds, then co-op, then PvP (section 11).
- **Audience:** players of Castle Fight, Legion TD 2, Mechabellum, and Eslabong, and management-sim players who like auto-battlers.

---

## 2. Core loops

```
CAREER LOOP (minutes to hours)
  Season map → choose a node → scout the rival → choose faction, heroes, relics
      → MATCH → results (gold, Renown, XP, Favor, injuries, grudges, unlocks)
      → manage (market, wages, facilities, rest) → next node

MATCH LOOP (about 10 minutes)
  Draft edict → Muster (your builder builds) → waves meet → heroes deploy
      → fight for the Banner → upgrade, siege, Armory, Elite Hall, repair
      → break the Gate → Breach → tear down the base → break the Keep (the only win)
```

**Links between the loops:**

| Direction | What flows across |
|---|---|
| Career → match | Heroes, relics, temperaments, fatigue, scouting, unlocked Elites |
| Match → career | Prize gold, Renown (from the result and from Favor earned), hero XP, injuries, grudges, sponsor results |

---

## 3. The match

### 3.1 Arena layout

The lane is 60 tiles long. Each side owns 10 tiles of base. The layout is mirrored. The map follows Castle Fight's layout: one road between the two Keeps, fenced build plots on both sides of the road in each base, a neutral middle with the Banner as its landmark (`docs/art/proposals/owner-brief-2026-11-01/lane_map.png`).

| Position (tiles from own end) | Element |
|---|---|
| 1.5 | **Keep:** 4,500 HP, Fortified, Ward 20, attacks Astral 50 damage per 1.0 s, range 7 |
| −21.5–7.5 | **Base grid** (v2.13): 14 build tiles (and 2 spares) beside the path, plus 3 tower slots, 1 Shrine socket, 1 Elite Hall socket and 2 Mint sockets |
| 8.0 / 8.6 / 9.2 | Tower slots |
| 8.0 | Spawn point |
| 10.0 | **Gate:** 3,000 HP, Fortified, Ward 30 |
| 10–26 | Own field |
| 26–34 | **Banner ring** (center of the lane, ±4 tiles) |
| 34–50 | Enemy field |

- Units walk the center path.
- **Keep premises** (v2.12; v2.13 wider): each base, from 22 tiles behind its end of the lane (tile −22) to its Gate line (tile 10), with the base grid above and below the path. The builder stays inside its own premises (3.7).
- **Every structure can be destroyed** (v2.12) [DESIGN]: barracks, workshops, the Sanctum, Mints, the Shrine, the Elite Hall and towers, as well as the Gate and the Keep. Any unit attacks them. Units fight enemy units first; with no enemy unit in reach they attack the nearest enemy structure in reach, and inside the enemy premises they leave the path to reach a building. Siege units target structures first. Was: troops ignored barracks; only siege and Raze heroes targeted them.
- **On screen** (v2.9; v2.13 detail): 1 tile = 24 px; the path is 4 tiles deep. The view draws the whole premises behind the Keep (tiles −22 to 0, plus a tile). **The base grid** (v2.13, owner 2026-11-06: "the buildings should not overlap"): every socket sits in a cell the size of its art, 3×3 tiles for a 2×2 socket, 4×5 for the Shrine, 4×4 for the Elite Hall, with half-tile streets between cells. No cell overlaps another or the Keep's art, and `tools/validate_data.py` checks it (layout: `docs/art/ART_BIBLE.md` 10.2).
- **Building positions** [SIM]: each build socket, Mint socket, the Shrine and the Elite Hall has a simulation position: the socket's tile column and its distance from the path (`balance.json` `match.buildings`, the layout of `docs/art/ART_BIBLE.md` 10.2). A unit reaches a building when the building's footprint is within its range. Units leave the path only to reach buildings; between units, distances are still measured along the lane (15.4 #8).

### 3.2 Match timeline

| Time | Event | Source |
|---|---|---|
| 0:00 | **Muster.** Both sides build. No spawns. | [SIM] |
| 0:20 | Barracks start to spawn. | [SIM] |
| 0:45 | **Heroes deploy** for free. | [SIM] |
| 1:30 | The **Elite Hall** socket opens. | [SIM] |
| 2:30 | **Mints** unlock. | [SIM] |
| 3:00 | **Wrathfall** and the **Armory** unlock. | [SIM] |
| 7:00 | **Siege Bell I:** structures take ×1.25 damage. **Home Ground** ends. | [SIM] |
| 7:30 | **Final Charge I:** +25% damage, +25% spawn speed, cap +15. | [SIM] |
| 8:00 | **Siege Bell II** (×1.6). **Muster Bell** ends. Breach needs 9 Supply. | [SIM] |
| 8:45 | **Final Charge II:** +50% damage, +50% spawn speed, cap +30. | [SIM] |
| 9:00 | **Siege Bell III** (×2.0). | [SIM] |
| 10:00 | **Overtime** (v2.12; was the Verdict): structures take ×2.5 damage, and +0.5 more every minute after (×3.0 at 11:00, ×3.5 at 12:00) until a Keep falls. | [SIM] (reached in 0–0.2% of matches, 15.1) |

**Why the late phases exist:**
- The early game allows comebacks through the Gate, Home Ground, and the Muster Bell.
- The late game removes those protections step by step, so small leads become decisive.
- Without these phases, about 25–30% of simulated matches stalled at midfield until 10:00 [SIM] (Python model).

### 3.3 Victory conditions

**One condition (v2.12): destroy the enemy Keep.** Nothing else ends a match: no points win, no time win, no draw. Overtime (3.2) makes sure a Keep falls.

**Removed in v2.12:** the Banner win (100 Banner Points, 4.9% of sim matches on the Godot core) and the Verdict at 10:00 (the higher Keep, then more Banner Points, then a draw; 0%). Keep kills already ended 95.1% of v2.11 matches (15.0, 15.4 #2). In the core every match now ends with a Keep destroyed (15.1). The simulation has a safety stop at 30:00 that is not a rule; no reference match reached it.

### 3.4 Breach

- **Trigger:** your units hold **12 Supply** inside the enemy Gate line (9 Supply from 8:00).
- **Effect:** while the Breach lasts, the enemy Keep **loses all Ward and takes ×2.5 damage**.
- **Timing:** the first Breach comes at a median 7:11. It happens in 98% of matches [SIM].
- **Why it exists:** in v2.0, Supremacy won the match instantly, so attackers rarely needed to kill the Keep. Breach keeps the "flood the courtyard" moment and turns it into the way to finish the Keep.

### 3.5 The Banner and Banner Points

Every 5 s, the side with more **Supply** inside the Banner ring holds the Banner. The holder gets:
- **2 Favor**,
- **+15% damage for all its units** until the next check.

**v2.12:** Banner Points are removed with the Banner win (3.3), including the 3 points for an enemy tower or the Gate. The Banner stays the centre objective: it feeds Favor (section 5) and pushes stalled fronts.

**Why the damage bonus:** without it, equal armies stalled at midfield and 22% of matches went to the Verdict. The bonus alone cut that to 13.5%. Together with the earlier Final Charge, Verdicts fell to 9% [SIM] (Python model).

The HUD shows who holds the Banner at all times.

### 3.6 Supply and the unit cap

| Unit | Supply |
|---|---|
| Standard troop | 1 |
| Boneling (Marrowkin fodder) | 0.5 |
| Siege unit, Bone Colossus, Lava Golem | 2 |
| Hero | 2 (Banner and Breach only; heroes do not use the cap) |

- **Cap:** 60 Supply of troops and siege per side. It becomes 75 from 7:30 and 90 from 8:45.
- **At the cap:** a barracks pauses its timer.
- **Why Supply:** counting heads let cheap swarms win the Banner too easily [SIM].

### 3.7 What the player does (the builder)

**The builder is the Architect on the field** (v2.12; it was a portrait and a cursor). It is the only unit the player controls, as in Castle Fight.

| Builder rule | | Source |
|---|---|---|
| **Where** | It starts beside its Keep and never leaves its Keep premises (3.1): it cannot pass its own Gate line, even when the Gate is down. | [DESIGN] |
| **Moving** | Right-click to move. Speed 4 tiles/s, so it crosses its base in about 4 s. It walks the path and the build plots. | [DESIGN] |
| **Safe** | It cannot attack, and enemy units and effects cannot target it. | [SIM] (17 #6) |
| **One job at a time** | It builds or repairs one structure at a time; orders can be queued (Shift). | [DESIGN] |

| Action | Rule | Source |
|---|---|---|
| **Build** | Order the builder to a free build tile. It walks there and builds for 5 s. The first spawn comes after half a spawn interval. Every building is built this way: barracks, workshops, the Sanctum, towers, Mints, the Shrine and the Elite Hall. | [SIM] for the 5 s; walking [DESIGN] |
| **Repair** | The builder stands at a damaged structure: 1 gold per 20 HP, up to 50 HP/s, one structure at a time. | [DESIGN] |
| **Upgrade** | Tier 1 → Tier 2, or a Contract for Goldbanner, bought from the building (the builder need not walk there). It takes effect on the next spawn. | [SIM] |
| **Elite Hall** | 1 per match, in its own socket, from 1:30. Choose which unlocked Elite before the match. | [SIM] |
| **Sell** | 50% refund, only if the building took no damage in the last 5 s. | [DESIGN] |
| **Sync** | Link barracks so their spawn timers fire together as one wave. | [DESIGN] |
| **Hero buyout** | Pay to bring a fallen hero back now (8.3). | [SIM] |
| **Wrathfall** | Once per match, from 3:00 (3.11). | [SIM] |
| **Crowd Boons** | Spend Favor (section 5). | [SIM] for Roaring Cheer |

**Removed in v2.12 (no unit commands):** Hold / Release Gate ([SIM] in v2.11: your units now always march), Captain's Horns (3.10) and the priority rules per barracks line and per hero. Wrathfall, Crowd Boons, the hero buyout, Edicts and the Armory stay: they spend resources and command no unit (17 #8).

### 3.8 Barracks, spawns, and the Elite Hall

- **Spawn intervals:** each barracks spawns its unit on a fixed interval: 16–22 s for troops, 24–30 s for Elites, 30–32 s for siege. Spawned units march at once and act on their own (v2.12).
- **A destroyed building** (v2.12) stops spawning and paying its income; its socket can be built again. Barracks, workshops, the Sanctum, Mints, the Shrine and the Elite Hall are Fortified (Ward 20) with 10 HP per gold invested (an upgrade adds its price; the Shrine 2,000 HP) (`balance.json` `match.buildings`) [SIM] (17 #9). A building pays income and spawns from the moment the builder finishes it.
- **Muster Bell:** when 4 or more enemy units stand within 8 tiles outside your Gate, your barracks spawn 25% faster. It ends at 8:00 [SIM].
- **Build limits:**
  - 14 build tiles hold barracks, Siege Workshops (max 2) and the Sanctum (max 1).
  - Towers use their own 3 slots.
  - The Shrine, the Elite Hall and the 2 Mints use their own sockets.
- **Why the Elite Hall has its own socket:** with a build-tile cost, Marrowkin built its Elite Hall in only 0–2% of matches, because its cheap Bone Pits filled every tile first [SIM].

### 3.9 The Gate, Home Ground, and frontage

- **The Gate** blocks enemy units. Your own units pass it.
- **Gate damage:** only Siege units and heroes deal full damage to the Gate. Other troops deal 25% [SIM]. Without this rule, the first big fight at about 2:00 usually decided the match.
- **A destroyed Gate** stays down for the rest of the match [DESIGN].
- **Home Ground:** your units within 2 tiles in front of your Gate take 25% less damage, until 7:00 [SIM].
- **Frontage:** at most 6 melee units per side can strike at one time. The lane is wide but not unlimited. Ranged units have no limit [SIM].

### 3.10 Captain's Horns (removed in v2.12)

The three Horns (Retreat, Charge, Focus) moved, released or aimed units. Under the v2.12 rules the builder is the only unit the player controls, so they are removed. They were [DESIGN] and never built in the core.

### 3.11 Wrathfall

- **Use:** once per match, from 3:00. Choose a point; it hits a 5-tile radius.
- **Damage:** troops take 200 + 25% of max HP. Heroes take 20% of max HP. Structures take none.
- **Bounty:** these kills give no gold [SIM].
- **Why it scales with HP:** a flat 300 damage does not kill most Tier 2 units, which have 450–750 HP.

---

## 4. Economy (in match)

### 4.1 Resources

| Resource | Source | Use |
|---|---|---|
| **Gold** | Base income, building income, kill bounties | Everything except Shrines and Boons |
| **Favor** | Kills, the Banner, destroyed structures | Shrine, Crowd Boons. Favor earned also gives Renown after the match (5.2). |

### 4.2 Income

**Basics:**
- **Start:** 400 gold.
- **Income tick:** every 5 s.
- **Base income:** 10 gold per tick.
- **Building income:** every building adds untaxed income per tick, equal to the total gold invested in it × its rate.

| Building class | Rate per tick | Example | Payback (untaxed) |
|---|---|---|---|
| Barracks and Elite Hall (incl. upgrades) | 3.0% | 150 g → +4.5 per tick | 33 ticks = 2:47 |
| Siege Workshop | 2.5% | 230 g → +5.75 | 40 ticks = 3:20 |
| Sanctum | 2.0% | 200 g → +4.0 | 50 ticks = 4:10 |
| Tower | 1.0% | 140 g → +1.4 | 100 ticks = 8:20 |
| **Mint** (no troops; max 2, in their own sockets; from 2:30) | 4.5% | 160 g → +7.2 | 22 ticks = 1:51 |

### 4.3 Crown Tithe (tax on building income)

| Untaxed building income per tick | Tax on that slice |
|---|---|
| 0–25 | 0% |
| 25–50 | 15% |
| 50–75 | 30% |
| 75+ | 45% |

- **Example:** 100 untaxed → 25 + 21.25 + 17.5 + 13.75 = 77.5 net, plus 10 base = 87.5 per tick.
- **Bounties are not taxed.**
- **Sim income curve** (mean net per tick): 28.6 at 1:00, 39.4 at 2:00, 54.6 at 3:00, 87.9 at 5:00, 99.3 at 7:00 [SIM] (Python model).

### 4.4 Kill bounties

- **Troops:** 2–10 gold (listed per unit in section 7).
- **Heroes:** 25 gold.

### 4.5 The Armory (late-game gold sink)

Unlocks at 3:00. Each track has 3 levels, which cost 250, 450, and 700 gold.

| Track | Effect per level |
|---|---|
| **Keen Edges** | Troop and siege damage +8% |
| **Stout Plate** | Troop and siege Ward +8 |
| **Swift Drills** | Barracks spawn 8% faster |

**Why it exists:** both sides fill all 14 build tiles by about 4:30. Without a sink, they bank thousands of unused gold [SIM].

---

## 5. Favor and Crowd Boons

### 5.1 Favor sources

| Source | Favor |
|---|---|
| Enemy troop killed | 0.34 (about 1 per 3 kills) |
| Enemy hero killed | 10 |
| Enemy tower or Gate destroyed | 8 |
| Holding the Banner | 2 per tick |

### 5.2 Favor uses

| Use | Cost | Effect | Source |
|---|---|---|---|
| **Shrine** (faction ultimate) | 100 | Section 7 | [SIM] (median 3:16) |
| **Roaring Cheer** | 40 | All your units +20% damage for 15 s. 45 s cooldown. Requires the Shrine. | [SIM] |
| **Healing Hymn** | 40 | Heal all your units for 15% of max HP. 45 s cooldown. Requires the Shrine. | [DESIGN] |
| **Iron Chant** | 40 | Your units take 20% less damage for 10 s. 45 s cooldown. Requires the Shrine. | [DESIGN] |

**Favor → Renown:** after the match, every 12 Favor **earned** gives 1 **Renown** (rounded down). Favor counts whether you spent it or not, so a Crowd Boon costs no Renown.

- **Sim data:** a side earns 236 Favor per match on average (winners 328, losers 143; 3,000 matches, Godot core, `balance.json` v0.5.0, the v2.12 rules; v0.4.2: 282) [SIM]. That is about 23 Renown per match from Favor. The Python model gave 305.
- **Why not 1:1 for unspent Favor (v2.2):** it paid players to skip Boons, and it reached 200 Renown in 2–3 matches.

---

## 6. Combat rules

### 6.1 Damage pipeline

```
damage = base damage
       × hero power (heroes only, section 8.5)
       × attack-vs-armor multiplier (6.2)
       × (1 − Ward / (Ward + 100))
       × modifiers (passives, Banner, Roaring Cheer, Final Charge; Siege Bell and Breach for structures)
```

**Ward examples:**

| Ward | Damage reduction |
|---|---|
| 20 | 16.7% |
| 50 | 33% |
| 100 | 50% |
| 300 | 75% |

### 6.2 Attack vs armor matrix [SIM]

| Attack ↓ / Armor → | Unarmored | Light | Medium | Heavy | Fortified | Champion |
|---|---|---|---|---|---|---|
| **Blade** | 1.25 | 1.00 | **1.35** | 0.75 | 0.50 | 1.00 |
| **Pierce** | **1.35** | **1.50** | 0.80 | 0.65 | 0.35 | 1.00 |
| **Arcane** | 0.85 | 1.20 | 0.80 | **1.50** | 0.50 | 1.00 |
| **Siege** | 1.00 | 0.50 | 0.50 | 0.75 | **2.00** | 0.75 |
| **Astral** | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

**What beats what:**
- Blade beats Medium.
- Pierce beats Light and swarms.
- Arcane beats Heavy.
- Siege beats structures.
- Astral is neutral. Only the Keep, some Sanctum effects, and some hero skills use it.

**Armor types:** Champion armor is for heroes. Fortified is for structures and siege engines.

### 6.3 Other rules

| Rule | Value | Source |
|---|---|---|
| **Splash** | Extra targets within the splash radius take 60%, up to the listed count | [SIM] |
| **Death burst** | Max 3 targets | [SIM] |
| **Rot** (Marrowkin) | A unit hit by Rot receives 50% less healing for 4 s | [SIM] |
| **Healing** | Heals the lowest-HP% ally within 5 tiles | [SIM] |
| **Stuns** | 2 s maximum. A unit stunned again within 10 s is stunned 50% shorter. | 2 s [SIM]; repeat rule [DESIGN] |
| **Miss chance** | Capped at 30% | [DESIGN] |
| **Dodge** | Capped at 30% | [DESIGN] |

### 6.4 Hero blunders [DESIGN]

- **Decision tick:** heroes make one combat decision per second.
- **Variance:** each hero's blunder chance varies by ±15% of its value, rolled at birth.
- **Behavior:** blunders follow a pattern for each temperament (8.7), so players can learn them and counter them with their roster, temperament and build choices (v2.12: the priority rules are removed).
- **Visibility:** every blunder shows an icon above the hero and one line in the combat log.
- **Replays:** all randomness comes from one seeded generator per match, so a match replays exactly.

---

## 7. Factions

All four factions are open from the first match. Elite units unlock per faction (9.8).

### 7.1 Launch roster

| Faction | Say it | Identity | Strong vs | Weak vs |
|---|---|---|---|---|
| **Sunmarch** | SUN-march | Sun knights, heavy shields, healers, long-range siege | Marrowkin | Goldbanner |
| **Marrowkin** | MARROW-kin | Undead swarm, Rot, death economy | Goldbanner (slightly) | Sunmarch, Brimhorn |
| **Goldbanner Company** | GOLD-banner | Mercenary companies built around heroes | Sunmarch, Brimhorn | – |
| **Brimhorn Clans** | BRIM-horn | Volcanic war-clans, cleaving bruisers, quakes | Sunmarch | Goldbanner |

Matchup numbers are in section 15. Scouting (9.6) lets the player counter-pick.

**How to read the unit tables:**
- **Interval:** seconds between attacks.
- **Range:** tiles.
- **Speed:** tiles per second.
- **Bounty:** gold paid to the killer.
- **Costs:** upgrade costs are added to the base cost.

### 7.2 Sunmarch

**Fantasy:** a sunlit order of knights and priests. Durable, patient, hard to break.

- **Passive: Dawn Wall.** Heavy troops take 15% less damage when 2 or more other Heavy allies are within 1.5 tiles.
- **Strong at:** holding the Banner with Heavy lines, healing through attrition, siege from range.
- **Weak against:** fast hero dives (Goldbanner).

| Building | Cost | Spawn | Output | Tier 2 upgrade |
|---|---|---|---|---|
| Squire Hall | 150 | 18 s | 1 Squire | Knight Hall +190 → Sun Knight |
| Archer Lodge | 140 | 18 s | 1 Bowman | Lightbow Gallery +170 → Lightbow |
| Chapel | 170 | 20 s | 1 Acolyte | Dawn Chapel +200 → Dawn Priest |
| Sunforge (siege) | 230 | 30 s | 1 Trebuchet | – |
| Lantern Tower | 140 | – | 1,960 HP; Pierce 42 per 1.0 s; range 6.5 | – |
| Sun Altar (Sanctum) | 200 | – | Every 10 s: heals the 4 most injured allies for 70 | – |
| **Shrine: Dawn Cathedral** | 100 Favor | – | Every 4th spawn of each barracks adds 1 extra unit | – |
| Elite: Lancer Stable | 260 | 24 s | 1 Dawn Lancer | – |
| Elite: Seraph Spire | 280 | 26 s | 1 Sun Seraph | – |

| Unit | Tier | Armor | Ward | HP | Attack | Dmg | Interval | Range | Speed | Bounty | Special |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Squire | T1 | Heavy | 25 | 397 | Blade | 13.5 | 1.2 | 0.8 | 1.8 | 4 | Dawn Wall |
| Sun Knight | T2 | Heavy | 45 | 742 | Blade | 24.6 | 1.2 | 0.8 | 1.8 | 7 | Dawn Wall |
| Bowman | T1 | Light | 5 | 230 | Pierce | 22 | 1.5 | 5.5 | 2.0 | 4 | – |
| Lightbow | T2 | Light | 10 | 422 | Arcane | 39.8 | 1.4 | 6.0 | 2.0 | 6 | Arrows of light |
| Acolyte | T1 | Light | 5 | 276 | Arcane | 20.3 | 1.6 | 5.0 | 2.0 | 4 | Heals 14.6 every 2.5 s |
| Dawn Priest | T2 | Light | 10 | 503 | Arcane | 41.9 | 1.6 | 5.5 | 2.0 | 6 | Heals 28 every 2.5 s |
| Trebuchet | Siege | Fortified | 10 | 378 | Siege | 67.3 | 3.5 | 9.0 | 1.2 | 8 | Targets structures first |
| Dawn Lancer | Elite | Heavy | 35 | 680 | Blade | 28.9 | 1.3 | 0.8 | 2.6 | 8 | Fast heavy cavalry |
| Sun Seraph | Elite | Light | 10 | 519 | Arcane | 37 | 1.6 | 6.5 | 2.0 | 8 | Heals 74.5 every 3 s |

### 7.3 Marrowkin

**Fantasy:** a bone-court of the restless dead. Many cheap bodies; every death feeds them; their touch rots.

- **Passive: Boneyard.**
  - Every troop that dies in Marrowkin's half gives 1 Bone. This counts both sides, but never raised units.
  - At 12 Bones, 3 Bonelings rise at the Gate. Raised units count toward the cap.
- **Passive: Rot.** Bonelings, Rotbellies, Ghost Archers, Grave Witches, and Liches apply Rot. Their target receives 50% less healing for 4 s.
- **Strong at:** grinding fights near its own half; wearing down Heavy lines with Arcane.
- **Weak against:** steady Heavy lines with Pierce support (Sunmarch) and cleave (Brimhorn).

| Building | Cost | Spawn | Output | Tier 2 upgrade |
|---|---|---|---|---|
| Bone Pit | 90 | 18 s | 2 Bonelings | Rot Pit +170 → 1 Rotbelly + 1 Boneling |
| Archer Crypt | 130 | 18 s | 1 Bone Archer | Ghost Crypt +160 → Ghost Archer |
| Witch Crypt | 180 | 20 s | 1 Grave Witch | Lich Tomb +210 → Lich |
| Stitchery (siege) | 250 | 30 s | 1 Stitch Giant | – |
| Skull Tower | 160 | – | 1,200 HP; Arcane 34 per 1.2 s; range 6 | – |
| Wither Stone (Sanctum) | 200 | – | Enemy troops within 12 tiles of the Marrowkin Gate take 5 damage per second (ignores Ward) | – |
| **Shrine: Necropolis** | 100 Favor | – | Bone threshold 12 → 8. Each raise adds 1 Rotbelly. | – |
| Elite: Colossus Pit | 300 | 30 s | 1 Bone Colossus | – |
| Elite: Wailing Tomb | 260 | 24 s | 1 Banshee | – |

| Unit | Tier | Armor | Ward | HP | Attack | Dmg | Interval | Range | Speed | Bounty | Special |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Boneling | T1 | Unarmored | 0 | 99 | Blade | 7 | 1.0 | 0.8 | 2.2 | 2 | Supply 0.5; Rot |
| Rotbelly | T2 | Heavy | 20 | 614 | Blade | 16.6 | 1.3 | 0.8 | 1.8 | 6 | Rot; death burst 40 to max 3 within 1.5 |
| Bone Archer | T1 | Light | 5 | 222 | Pierce | 22.4 | 1.4 | 5.5 | 2.0 | 3 | – |
| Ghost Archer | T2 | Light | 10 | 406 | Arcane | 44.1 | 1.3 | 6.0 | 2.0 | 6 | Spectral arrows; Rot |
| Grave Witch | T1 | Light | 5 | 390 | Arcane | 39 | 1.8 | 5.0 | 2.0 | 4 | Rot |
| Lich | T2 | Light | 10 | 785 | Arcane | 69.5 | 1.8 | 5.5 | 2.0 | 7 | Rot; raises 1 Boneling per kill (6 s cooldown) |
| Stitch Giant | Siege | Fortified | 15 | 906 | Siege | 48.8 | 2.5 | 1.0 | 1.4 | 8 | Melee siege |
| Bone Colossus | Elite | Heavy | 30 | 1,619 | Blade | 37 | 1.5 | 1.0 | 1.6 | 10 | Supply 2; splash 3; death burst 80 |
| Banshee | Elite | Light | 5 | 526 | Arcane | 49.5 | 1.8 | 5.0 | 2.2 | 7 | Wail: splash 3 within 1.5 |

### 7.4 Goldbanner Company

**Fantasy:** sellswords loyal to coin and to their captains. Their troops are cheap; their heroes are the army.

- **Passive: Hired Heroes.**
  - A 3rd hero slot, which needs the Paymaster.
  - Hero buyout costs 30% less, and free return is 40% faster.
- **Passive: Company Colors.** Heroes deal 10% more damage while 3 or more friendly troops are within 3 tiles.
- **No Tier 2.** Instead, each barracks can take a **Veteran Contract** for +125 gold: its troops get +40% HP and +30% damage.
- **Strong at:** early hero pressure and fast dives on Light backlines.
- **Weak against:** losing its heroes together.

| Building | Cost | Spawn | Output | Upgrade |
|---|---|---|---|---|
| Sellsword Hall | 120 | 18 s | 1 Sellsword | Veteran Contract +125 |
| Pike Yard | 150 | 20 s | 1 Pikeman | Veteran Contract +125 |
| Crossbow Range | 130 | 18 s | 1 Crossbow | Veteran Contract +125 |
| Mage Tent | 170 | 22 s | 1 Hedge Mage | Veteran Contract +125 |
| Ram Shed (siege) | 200 | 30 s | 1 Ram | – |
| Guard Post (tower) | 130 | – | 1,200 HP; Pierce 26 per 1.0 s; range 6 | – |
| Paymaster (Sanctum) | 180 | – | +3 gold per tick per living hero. Free return 30% faster. Unlocks the 3rd hero. | – |
| **Shrine: Hall of Gold** | 100 Favor | – | Heroes +15% HP and damage. The next buyout is free. | – |
| Elite: Errant Hall | 260 | 24 s | 1 Knight Errant | – |
| Elite: Longbow Range | 260 | 24 s | 1 Longbow Captain | – |

| Unit | Tier | Armor | Ward | HP | Attack | Dmg | Interval | Range | Speed | Bounty | Special |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sellsword | T1 | Medium | 15 | 305 | Blade | 15.7 | 1.1 | 0.8 | 2.0 | 4 | – |
| Pikeman | T1 | Heavy | 30 | 598 | Blade | 17.2 | 1.4 | 1.5 | 1.8 | 4 | Reach |
| Crossbow | T1 | Light | 5 | 251 | Pierce | 27.2 | 1.6 | 5.5 | 2.0 | 4 | – |
| Hedge Mage | T1 | Light | 5 | 357 | Arcane | 37.4 | 2.0 | 5.0 | 2.0 | 4 | Splash 5 within 1.5 |
| Ram | Siege | Fortified | 15 | 659 | Siege | 50.2 | 2.5 | 1.0 | 1.5 | 7 | Melee siege |
| Knight Errant | Elite | Heavy | 40 | 841 | Blade | 31.3 | 1.2 | 0.9 | 2.0 | 8 | Wandering champion |
| Longbow Captain | Elite | Light | 10 | 578 | Pierce | 60.7 | 1.6 | 7.5 | 2.0 | 7 | Longest troop range |

### 7.5 Brimhorn Clans

**Fantasy:** horned war-clans from the fire mountains. They cleave through crowds and hit harder as they bleed. They are human, built heavier than lowlanders; not orcs or dwarves (v2.9).

- **Passive: Ember Blood.** Troops deal +1% damage per 4% missing HP, up to +20%.
- **Strong at:** cleaving massed fronts and shaking the enemy front line with quakes.
- **Weak against:** Medium armor suffers from Blade-heavy armies.

| Building | Cost | Spawn | Output | Tier 2 upgrade |
|---|---|---|---|---|
| Ironjaw Den | 140 | 16 s | 1 Ironjaw | Skullsplitter Pit +190 → Skullsplitter |
| Harpoon Lodge | 150 | 18 s | 1 Harpooner | Storm Lodge +170 → Storm Harpooner |
| Ash Tent | 170 | 20 s | 1 Ash Shaman | Flame Circle +200 → Flame Seer |
| Mammoth Pen (siege) | 260 | 32 s | 1 War Mammoth | – |
| Spike Tower | 150 | – | 1,820 HP; Pierce 42 per 1.0 s; range 6 | – |
| Quake Totem (Sanctum) | 220 | – | Every 30 s: the 10 most advanced enemy troops take 60 damage and are stunned for 2 s | – |
| **Shrine: War Forge** | 100 Favor | – | Troops +15% attack speed, +10% move speed | – |
| Elite: Lava Forge | 300 | 28 s | 1 Lava Golem | – |
| Elite: Wyvern Roost | 270 | 24 s | 1 Wyvern Rider | – |

| Unit | Tier | Armor | Ward | HP | Attack | Dmg | Interval | Range | Speed | Bounty | Special |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ironjaw | T1 | Medium | 15 | 257 | Blade | 14.7 | 1.1 | 0.8 | 2.1 | 4 | Cleave 3 within 1.0 |
| Skullsplitter | T2 | Heavy | 25 | 478 | Blade | 26.3 | 1.1 | 0.8 | 2.1 | 7 | Cleave 4 within 1.2 |
| Harpooner | T1 | Medium | 10 | 277 | Arcane | 22.3 | 1.5 | 5.0 | 2.0 | 4 | Ember harpoons |
| Storm Harpooner | T2 | Medium | 15 | 478 | Arcane | 36 | 1.4 | 5.5 | 2.0 | 6 | Storm harpoons |
| Ash Shaman | T1 | Light | 5 | 336 | Arcane | 34.1 | 1.8 | 5.0 | 2.0 | 4 | Splash 2 within 1.0 |
| Flame Seer | T2 | Light | 10 | 596 | Arcane | 59.1 | 1.8 | 5.5 | 2.0 | 7 | Splash 3 within 1.5 |
| War Mammoth | Siege | Fortified | 20 | 1,170 | Siege | 49.8 | 2.5 | 1.2 | 1.5 | 9 | Melee siege |
| Lava Golem | Elite | Heavy | 30 | 1,251 | Blade | 28.7 | 1.4 | 1.0 | 1.6 | 10 | Supply 2; splash 3; death burst 70 |
| Wyvern Rider | Elite | Medium | 15 | 603 | Pierce | 44.5 | 1.4 | 4.5 | 2.8 | 8 | Fastest unit |

### 7.6 Elite units

- **Sidegrades, not upgrades.** Each Elite line sits on the Tier 2 gold budget, so an unlock adds options, not raw power.
- **Build rule:** you can build one Elite Hall per match, in its own socket.
- **Sim check:** each Elite unit's win rate is 43–55% [SIM]. The weakest are the Bone Colossus (43%) and the Sun Seraph (44%).
- **Godot core check (v2.7, `balance.json` v0.4.2; 20 Hz, 6,000 matches; 15.2):** in the Elites table the side that fields each Elite wins 43.2% (Lancer Stable) to 54.8% (Wyvern Roost), inside the 43–55% band. Against the same seeds without Elites, one Elite moves its faction by −4.5 (Lancer Stable, ±1.8) to +3.3 points (Colossus Pit, ±1.7); Sunmarch's pair costs it 3.3 points (15.4 #15).

### 7.7 How the factions were balanced

1. **One gold budget.** Every Tier 1 line delivers the same combat value per 100 gold. Tier 2 and Elites deliver 10% less per gold but more per build tile. Siege delivers less, because it exists to break structures (`sim/budget.py`, `sim/normalize.py`).
2. **Faction power factors.** Each faction's troops (HP, damage and healing together) are scaled until win rates converge near 50%. v2.4 re-tuned them on the Godot core in full hero mode (`tools/autotune.py`; 15.0). Factors vs the budget:

   | Faction | v2.1 (Python model) | v2.4 (Godot core) |
   |---|---|---|
   | Sunmarch | 0.95 | 0.91 |
   | Marrowkin | 1.01 | 1.07 |
   | Goldbanner | 1.18 | 1.15 |
   | Brimhorn | 1.10 | 1.13 |

   The unit tables in 7.2–7.5 show the v2.4 numbers plus the matchup fixes in item 4.

3. **Measured fixes in v2.1:**
   - **Rotbelly death burst cut from 60 to 40.** Experiments showed it alone swung Marrowkin vs Brimhorn from 10% to 76%.
   - **Rot added to Marrowkin.** Unit healing alone swung Sunmarch vs Marrowkin from 41% to 83%.
   - **Sunmarch unit heals −30%, other stats +4%.** This moved power from healing into stats.
   - **Brimhorn cleave raised** (Ironjaw 3 targets, Skullsplitter 4) and the **Quake Totem** now damages as well as stuns. Both give Brimhorn anti-swarm tools.
   - **Ghost Archer deals Arcane damage.** It mirrors Sunmarch's Lightbow.

4. **Matchup fixes after v2.5** (`balance.json` v0.4.1; 15.4 #1). The pairings formed a cycle, Sunmarch > Brimhorn > Marrowkin > Goldbanner > Sunmarch, which no faction-wide factor can fix. `tools/diag.py` (damage, spawns and deaths per unit) showed which units decide each pairing. Each change below was then measured alone on the three pairings it touches (400 matches per pairing, same seeds as the base), then in combination; final results on new seeds in 15.2.

   | Change | Why (measured alone, points for the first faction) |
   |---|---|
   | **Harpooner and Storm Harpooner deal Arcane** (ember and storm harpoons); Storm Harpooner damage 42.1 → 37 | Brimhorn's Pierce did ×0.65 to Sunmarch's Heavy front, and its Pierce harpoons were its swarm-killer vs Marrowkin's Bonelings (Arcane ×0.85 vs Unarmored). Both lines Arcane at full damage: Sunmarch vs Brimhorn −23, Goldbanner vs Brimhorn −20, Marrowkin vs Brimhorn +4. Storm Harpooner damage is the dial for all three Brimhorn pairings (×0.85 to ×1.0 moved Sunmarch vs Brimhorn by 12 points). The T2 line now mirrors the Lightbow and the Ghost Archer |
   | **Hedge Mage splash 3 → 5 targets** | Goldbanner had no answer to the Boneling swarm (45% of its damage went into Bonelings). Marrowkin vs Goldbanner −12; side effects Sunmarch vs Goldbanner −7, Goldbanner vs Brimhorn +7, which the tower changes offset |
   | **Lantern Tower and Spike Tower: HP and damage ×1.4** (Pierce 30 → 42) | Towers hold off Goldbanner's hero dives in the short Sunmarch and Brimhorn matches. Lantern Tower ×1.25: Sunmarch vs Goldbanner +11 (vs Marrowkin +4, vs Brimhorn +4). Spike Tower ×1.4: Goldbanner vs Brimhorn −4, other pairings within 1.5 |
   | **All Sunmarch heals −30%** (Acolyte 20.8 → 14.6, Dawn Priest 40 → 28, Sun Altar 100 → 70), **Squire HP and damage +5%** | Moves Sunmarch power from late sustain, which decides the Marrowkin match, to its Tier 1 front, which decides the Brimhorn match (unit heals −30%: vs Marrowkin −8, vs Goldbanner −5, vs Brimhorn −3; Sun Altar −30%: vs Marrowkin −2, others within 1; Squire +15%: vs Brimhorn +19, vs Goldbanner +9, vs Marrowkin +9) |
   | **Ghost Archer applies Rot**; **Lightbow damage 41.9 → 39.8** (−5%) | Sunmarch vs Marrowkin stayed at 57–60% on new seeds after the changes above. Ghost Archer Rot: vs Marrowkin −2, the other Marrowkin pairings unchanged. Lightbow −5%: vs Marrowkin −2, vs Goldbanner −3, vs Brimhorn −3; it gives back part of what the Lantern Tower added |

   Levers that were tested and dropped: Rot on the Flame Seer, Flame Seer splash, Storm Harpooner range, Pikeman or Sellsword cleave, Rotbelly death burst, Lich damage (all within noise or the wrong way). Rotbelly Medium armor (Sunmarch vs Marrowkin −34, Marrowkin vs Brimhorn +20) and Rotbelly HP +15% (vs Sunmarch −6 but Marrowkin vs Goldbanner +4, vs Brimhorn +6) moved too much at once. A −5% Ghost Archer damage trim was in the first candidate set; on new seeds it left Sunmarch vs Marrowkin at 57%, so it was taken back out. Pikeman Medium armor helped against Pierce-heavy Brimhorn only while its harpoons dealt Pierce; with Arcane harpoons it raised Goldbanner vs Brimhorn to 64%. Not changed: heroes, skills, relics, Edicts, faction passives, Shrines and the Elite units (the Sun Seraph keeps its heal).

5. **Side effects of the economy fix** (`balance.json` v0.4.2; 15.4 #5). Moving Mints off the build grid gave tiles back to the factions that had built Mints on it, and more gold to every side that builds them. 10 Hz screens, no mirrors, random AI styles, 300 matches per pairing (±1.7 per faction):

   | Change | Why |
   |---|---|
   | **Veteran Contract 90 → 125 gold** | With the Mint and AI changes, Goldbanner rose from 51.8% to 62.8% (seeds 160000, 200 per pairing). It turns gold into troop power fastest: its 14 Contracts cost 1,260 gold, other factions' 14 Tier 2 upgrades about 2,660. With a 3% Mint it still had 60.5%, so the gain comes from its cheap upgrades, not from Mint gold. Contracts at 120 / 125 / 130 gold: Goldbanner 52.1 / 50.8 / 48.1% (seeds 165000; unchanged data 49.3%) |
   | **Storm Harpooner damage 37 → 36** | On the grid, Brimhorn built the most Mints (1.1 per match on the balanced style, 1.9 on economy-first) and so got the most tiles back. Marrowkin built almost none (0.01 / 0.30: its 90-gold Bone Pits fill the grid before Mints unlock) and got nothing back. Marrowkin vs Brimhorn fell from 51.0% to 44.0% on seeds 165000 (−8 on seeds 160000). With 36: 48.7%, and Brimhorn 53.9 → 51.8% |

   Tested and dropped: balanced building fewer Mints (weight 600 → 300; Marrowkin unchanged, economy-first vs balanced −4), a 9% Mint (economy-first even with rush, but Goldbanner and Brimhorn +1 each), 1 Mint at most (Goldbanner 61%).

### 7.8 Faction roadmap (after launch)

| Faction | Say it | Merged from v1 | Rule it breaks | Signature |
|---|---|---|---|---|
| **Thornwild** | THORN-wild | Sylvaneth, Verdant Briarheart | Terrain | Plants briar slow zones in the lane |
| **Moonspire** | MOON-spire | Aurelian, Primordial Conflux | Mana | One shared mana pool for all casters |
| **Voidmaw** | VOID-maw | Abyssal Maw, Tidecaller | Sacrifice | Sacrifice own units for power spikes |
| **Cogwrights** | COG-rites | Clockwork, Dune-Viper | Repair | Overclock barracks: faster spawns that damage the building |
| **Silver Ledger** | SIL-ver LEJ-er | New | Economy | Borrows gold against future income |
| **Glass Court** | GLASS court | New, plus Mist-Walkers | Information | Decoy buildings fool scouting and targeting |
| **Frostwake** | FROST-wake | Rimeguard | Time | Waves of lane-wide slow; glacial artillery |
| **Starfallen** | STAR-fallen | v1 Star-Forged Exiles | – | Campaign boss faction, AI-only at first |

Every new faction must pass the budget check and a simulated 45–55% win rate before release.

**Proposed in the Art Bible (v2.9; proposals, not approved content).** Their mechanics need a design review before any of the work above. Art direction: `docs/art/ART_BIBLE.md` 6.6; priority 6.7.

| Faction | Proposed mechanic | Priority |
|---|---|---|
| **Tideborn** (Naga Empire) | Tidal Cycle: high and low tide change movement, attack or defence | A |
| **Deepforge** (Dwarven Holds) | Masterwork: units and buildings bank upgrade potential | A |
| **Primal Conclave** (Elemental Dominion) | Elemental Resonance: compatible elements deployed together combine | A |
| **Jade Shogunate** | Formation Discipline: formations grant bonuses; breaking them weakens them | A |
| **Aetherion** (High Elven Dominion) | Ancient Attunement: bonuses grow with time on the battlefield | B |
| **Redmaw** (Orc Warbands) | War Momentum: kills and pushes strengthen later waves | B |
| **Sandveil** (Desert Covenant) | Battlefield visibility and temporary mirages | C |
| **Beastclans** (Wild Pact) | Pack bonuses and hunting marks | C |

The names are not yet checked for uniqueness (18.1).

---

## 8. Heroes

### 8.1 Roles and launch classes

| Role | Lane position | Starting class | Unlockable class |
|---|---|---|---|
| **Vanguard** | Front: absorbs and controls | **Ironwall** | **Brightshield** |
| **Skirmisher** | Flank: hunts the backline | **Nightfang** | **Galeblade** |
| **Weaver** | Back: heals or casts | **Lightmender** | **Runebinder** |
| **Striker** | Middle: bursts and finishes | **Gravecutter** | **Stormwright** |

Heroes have no faction. They fight for whichever House the guild flies.

**Simulation baselines:** the Python sim used Ironwall (Vanguard), Nightfang (Skirmisher), and Lightmender (Weaver) at level 10. Ironwall and Nightfang keep those level 10 numbers, and the validator checks it. v2.5 raised Lightmender and 5 other classes from Godot core tests (15.6); Runebinder (v2.5) and Gravecutter (v2.8) later got kit changes instead (15.4 #3).

### 8.2 Class skills [DESIGN]

Each class has:
- a **signature skill** with 2 **Ascended** evolutions (choose 1 at rank 3),
- a **passive**,
- a pool of 10 skills: 1 Mythic, 5 or 6 Common, the rest Rare. Flat +10% stat skills are Rare (v2.6, decision 17 #2), so Ironwall, Brightshield, Nightfang, Lightmender and Gravecutter have 5 Common and 4 Rare.

Three pool examples per class are shown. All 116 skills, with exact numbers, are in `data/skills.json`.

| Class | Signature (Ascended choices) | Passive | Common | Rare | Mythic |
|---|---|---|---|---|---|
| **Ironwall** | **Iron Sweep:** cleave 60 to up to 4 within 1.5, every 10 s (*Iron Storm:* hits 6 within 2, +10 damage / *Iron Verdict:* +60% vs heroes, cooldown −2 s) | **Shelter:** allies within 2 tiles take 5% less damage | **Brace:** −20% damage taken for 4 s after Iron Sweep | **Taunting Roar:** enemies within 3 attack Ironwall for 2 s | **Unbroken:** once per life, survive a killing blow, heal 35% max HP and gain a 20% HP shield |
| **Brightshield** | **Challenge:** taunt enemies within 3 for 3 s, every 15 s (*Sun Duel:* also taunts the nearest enemy hero within 6 for 5 s / *Wide Call:* radius 5, −15% damage from taunted enemies) | **Shield Bash:** hits interrupt channels | **Sun Ward:** +15 Ward above 50% HP | **Rebuke:** taunted enemies take +15% damage | **Dawnbreak:** Challenge heals allies within 3 for 5% max HP |
| **Nightfang** | **Shadow Leap:** jump to the lowest-HP Light or Unarmored enemy within range +2, +20% damage on it (*Twin Fangs:* after Shadow Leap, +25% attack speed for 4 s / *Deep Leap:* range +4) | **Unseen:** enemy towers and the Keep attack Nightfang last | **Venom Edge:** hits slow attack speed 15% for 3 s | **Second Leap:** a kill resets Shadow Leap | **Night Hunt:** +30% damage to targets not attacking Nightfang |
| **Galeblade** | **Gale Flurry:** 3 fast strikes at +15% damage, every 8 s (*Whirlwind:* hits up to 2 within 1 / *Cutting Wind:* +60% damage, +40% more vs siege) | **Siegebane:** +15% damage vs siege units, +10% dodge | **Wind Step:** +20% dodge for 2 s after Gale Flurry | **Crosswind:** Gale Flurry strikes 4 times | **Tempest Dance:** Gale Flurry repeats once if the target dies |
| **Lightmender** | **Mending Light:** heal 70 every 2.5 s (*Bright Ring:* heals 2 targets / *Deep Mend:* +60% on targets below 30% HP) | **Steady Hands:** heals scale with VIT, not MGT: healing × (0.5 + VIT / 170) | **Warm Glow:** healed allies take 5% less damage for 2 s | **Dawn Pulse:** every 4th heal also heals all within 2 tiles for 15 | **Rebirth:** once per life, bring a fallen allied hero back at 70% HP, free |
| **Runebinder** | **Rune Chain:** every 4 s, cycles Fire (AoE 40), Frost (slow 30% for 3 s), Star (Astral bolt 80) (*Rune Storm:* cooldown −0.7 s / *True Name:* Star hits 2) | **Runic Focus:** after each hit, its attacks and runes fix on the lowest-HP Light enemy in range (+10% damage to it for 3 s) | **Quick Script:** runes cast 8% faster | **Rune of Ruin:** Fire burns 6 per second for 3 s | **Grand Glyph:** every 3rd cycle casts all three runes at once |
| **Gravecutter** | **Final Cut:** every 8 s, leap to the lowest-HP enemy within 4 tiles and strike it for 200% damage; execute it if it is left below 15% HP; a kill resets it (*Reaping Arc:* strikes the 2 lowest-HP enemies for 125% each, executes below 20% / *Soul Toll:* +1 Favor and heal 5% per Final Cut kill) | **Grim Focus:** +20% damage vs targets below 35% HP | **Bloodletting:** hits bleed 2 per second for 3 s | **Harvest:** each kill heals 4% max HP | **Death's Door:** Final Cut strikes for 300% and executes below 35% HP |
| **Stormwright** | **Chain Storm:** 3 s channel; lightning chains to 5 targets (*Thunderhead:* 7 targets / *Static Field:* slows move and attack 30% for 3 s) | **Charged Air:** +15% attack speed for 4 s after Chain Storm ends | **Static:** every 5th hit stuns for 1 s | **Overcharge:** +25% damage on the first chain | **Eye of the Storm:** takes 40% less damage while channeling; Chain Storm +8% damage |

### 8.3 Heroes in the match [SIM]

**Basic rules:**
- **Cap:** 2 heroes per match. Goldbanner gets 3; the third needs the Paymaster.
- **Deploy:** free at 0:45, from any barracks.
- **No commands** (v2.12): heroes fight on their own, like every unit except the builder. Their class kit decides how they play (8.1 lane positions); the per-hero priority rules and the Raze priority are removed (3.7).
- **Free return:** a fallen hero comes back for free after 45 s, plus 15 s for each earlier death in this match.
- **Kill reward:** 25 gold and 10 Favor for the killer.
- **Retreat [DESIGN]:** below 25% HP a hero falls back behind its front line for up to 10 s. After 2 s without damage it regains 3% max HP per second, and it returns at 50% HP. The Frenzied blunder cancels a retreat. Measured effect in 15.5.

**Buyout (pay to return now):**
- **Price:** `max(role minimum, 4 × current net income per tick) × (1 + 0.25 × (deaths − 1))`.
- **Role minimums:** Vanguard 80, Skirmisher 70, Striker 75, Weaver 60. The sim tested the first three through their baseline classes; Striker 75 is [DESIGN].
- **Availability:** only while the free return is 15 s or more away.
- **Why it scales with income:** in v1, a flat fee cost 4.2 minutes of income early and 0.5 minutes late.

### 8.4 Baseline hero stats (sim, "level 10 equivalent")

| Baseline | Armor | Ward | HP | Attack | Dmg | Interval | Range | Speed |
|---|---|---|---|---|---|---|---|---|
| Ironwall (Vanguard) | Champion | 60 | 1,500 | Blade | 38 | 1.2 | 0.9 | 1.9 |
| Nightfang (Skirmisher) | Champion | 25 | 950 | Pierce | 50 | 1.3 | 5.5 | 2.2 |
| Lightmender (Weaver), sim stand-in | Champion | 20 | 850 | Arcane | 26 | 1.5 | 5.5 | 2.0 |

The Lightmender class differs from its stand-in since v2.5: 1,090 HP and damage 33 (VIT 109, MGT 128 at level 10; 15.6).

### 8.5 Stats and progression [DESIGN]

| Stat | Effect |
|---|---|
| **VIT** | Max HP = 10 × VIT |
| **MGT** | Damage multiplier = MGT / 100. Healing multiplier = 0.5 + MGT / 200. |
| **WRD** | Ward (6.1) |
| **HST** | Cooldown reduction = (HST − 100) / (HST + 200), from 0% to 40%. Move speed × (1 + (HST − 100) / 1,000), max +25%. HST 100 is neutral. |

**Why HST 100 is neutral:** every class has HST of about 100 at level 10 (Galeblade and Gravecutter 105). So the cooldowns in 8.2 are the real cooldowns of a level 10 hero. The v2.2 formula gave 25% reduction at HST 100, so every listed cooldown was wrong.

**Levels and growth:**
- **Levels:** 1–30.
- **XP:** level L → L+1 needs 60 + 15 × L XP; 8,265 XP to reach level 30. A match gives 150 XP, +75 for a win, +10 per hero takedown. That is about 40 matches to level 30. A 5-season career has about 60 matches, so a hero who plays 2 of 3 matches reaches level 30 in the last season.
- **Growth per level:** class growth × affinity for each stat. Affinities are Frail ×0.6, Normal ×1.0, Strong ×1.3, and Peerless ×1.6.
- **Example:** Ironwall gains VIT +3.08, MGT +2.05, WRD +1.0, and HST +0.89 per level before affinity.
- **Power target:** a level 30 hero with normal affinities has about 3× the power (HP × damage) of a level 1 hero. With Ward growth, effective power is 3.2–3.6×, depending on the class.

**Skill picks:**
- Every 4 levels (4, 8, … 28), choose 1 of 3 offers from the class pool. That is 7 picks per career, so a level 30 hero owns 7 of the 10 pool skills.
- **Offer odds per slot:** Mythic 8%, Rare 25%, Common 67%. If that rarity has no skill left, the slot rolls the next lower rarity.
- **Pity:** after 4 picks without a Mythic offer, the next pick includes the Mythic. So every hero sees the Mythic by pick 5.
- **Offers not chosen** go back to the pool.
- **Dead picks are skipped:** a skill that does nothing for the hero's build is not offered. The list of such pairs is made when the career code is built. (The v2.4 example, Crosswind after Whirlwind, stopped being one when Crosswind became "Gale Flurry strikes 4 times".)

**Re-Oath:** at the War School, reset a hero to level 1 and re-roll one affinity. It costs gold and one season of rest.

### 8.6 Fatigue and Scars [DESIGN]

| Event | Fatigue |
|---|---|
| Play a match | +12% |
| Sit out a match | −8% |
| Rest node | −25% |

| Fatigue | Effect |
|---|---|
| 30%+ | −10% HP and damage |
| 60%+ | −20% HP and damage; blunder chance ×1.5 |

- **Scars:** a hero who dies 3 or more times in one match rolls for a Scar. A Scar is a lasting trait with one upside and one downside.
- **Example:** "Burned Hand": −10% attack speed, +15% damage vs Brimhorn.

### 8.7 Temperaments [DESIGN]

| Temperament | Blunder | Bonus | Blunder behavior | Market price |
|---|---|---|---|---|
| Steady | 2% | – | Hesitates for 1 s | ×1.00 |
| Strategist | 3% | Skill cooldowns −10% | Uses a skill on a low-value target | ×1.05 |
| Sentinel | 3% | Damage taken −8% | Holds position when the line moves | ×1.15 |
| Challenger | 4% | +15% damage vs targets above 50% HP | Duels the strongest enemy in range | ×1.20 |
| Outrider | 5% | Max HP +12% | Drifts to the lane edge | ×0.95 |
| Executioner | 6% | +25% damage vs targets below 35% HP | Chases a low-HP target 3 tiles | ×1.25 |
| Frenzied | 8% | +25% attack speed below 50% HP | Does not retreat when low | ×1.15 |
| Bloodthirsty | 10% | +20% damage at all times | Chases past the frontline | ×0.95 |

### 8.8 Relics (launch: 12) [DESIGN]

| Relic | Rarity | Effect |
|---|---|---|
| **Dawnstar Locket** | Rare | All overhealing becomes a shield for 8 s; +8% max HP |
| **Hollow Brand** | Rare | Every 3rd hit on the same target deals +20 Astral |
| **Swift Hourglass** | Common | After a skill: +7% attack speed for 4 s (stacks 3) |
| **Sunstone Ring** | Rare (v2.6) | +10% damage |
| **Banner Sash** | Rare | This hero counts as 4 Supply for the Banner |
| **Lucky Coin** | Rare | First death each match: free return in 15 s |
| **Wardstone** | Common | +15 Ward |
| **Stag Heart** | Rare (v2.6) | +12% max HP |
| **Ember Fang** | Common | Attacks burn for 2 damage per second for 3 s |
| **Owl Feather** | Common | Ranged heroes: +1 tile range and +1 tile heal range |
| **Thorn Mail** | Rare | Reflects 25% of melee damage taken; +5 Ward |
| **King's Purse** | Rare | Hero takedowns give +25 gold |

### 8.9 Edicts (launch: 12) [DESIGN]

Before a match, each side drafts 1 of 3 random Edicts. Each aims for a net value of 0 to +10 points.

| Edict | Upside | Downside |
|---|---|---|
| **Eagle Eye** | Ranged troops +15% range | Melee troops −8% HP |
| **Master Smiths** | Tier 2 upgrades and Contracts −25% cost | Tier 1 barracks +5% cost |
| **Blood Haste** | Troops +12% move and attack speed | Base income −15% |
| **Gate Crusher** | Siege +25% damage vs Gate and towers | Workshops +30 gold |
| **Iron Phalanx** | Heavy troops +15 Ward | Light troops −5% damage |
| **Wind Pact** | Heroes +15% move speed, buyout −10% | Heroes −5% HP |
| **Wellspring** | Healing +20% | Sanctum cooldowns +20% |
| **Moon Shield** | Heroes block one hit over 15% max HP per life | Heroes −2% damage |
| **Stone Gate** | Gate +25% HP | Towers +20% cost |
| **Open Field** | +1 build tile | No towers |
| **High Banner** | +1 extra Favor every 3rd Banner check held (v2.12; was +1 Banner Point; 17 #10) | Breach needs +2 Supply |
| **Crowd Darling** | Favor gain +30% | Wrathfall unlocks at 3:30 |

### 8.10 Legends (named heroes) [DESIGN]

Each Legend is a rival boss in the career first. Beat them in their Boss Citadel and they offer to join. Legends get no stat bonus at birth or for their home House (v2.6, Youssef; v2.4: +10% at birth and +10% at home; v2.5: +3% at home; 15.6). Legends have Strong affinities at most: Valen VIT and WRD, Rook HST and WRD (v2.7; was HST and MGT, 15.4 #11); Sable and Borr none.

| Legend | Home | Role | Signature |
|---|---|---|---|
| **Valen the Bright** | Sunmarch | Vanguard | **Sunrise:** once per match, brings back all fallen allied heroes at 30% HP |
| **Sable, the Pale Queen** | Marrowkin | Weaver | **Grave Call:** every 45 s, raises 1 Boneling beside her |
| **Captain Rook** | Goldbanner | Skirmisher | **Pay Day:** your side earns 50% more gold from enemy hero takedowns |
| **Borr Ashfist** | Brimhorn | Vanguard | **Mountain's Wrath:** below 30% HP, a fire nova deals 60 in 3 tiles (once per life) |

---

## 9. The guild career (PvE campaign)

### 9.1 Structure

- **Length:** 5 seasons: Division IV → III → II → I → the Conclave Championship. An endless mode opens after that.
- **Season shape:** each season is one story chapter of the Twelve Houses. It is a branching map of 15–20 nodes, similar to Slay the Spire or FTL.
- **Season size:** about 12 matches, which takes about 2–2.5 hours.
- **Conclave Rule Rotation:** each season the Conclave changes 2 rules, for example "towers pay double tithe".
- **Rival hero levels** (average per division): 6 / 15 / 20 / 25 / 29. They track the player's expected hero levels at mid-season, so levels alone do not decide matches (15.5). Difficulty rises through the AI levers in section 10, not through a level edge. [SIM] for the level-gap curve; [DESIGN] for the career.

### 9.2 Node types

| Node | What happens |
|---|---|
| League fixture | Standard match vs a rival guild |
| Sponsor contract | Standard match plus a condition (9.5) |
| Tournament | 3 matches in a row; fatigue carries over |
| Hold the Breach | Waves only, no enemy Architect. Survive N waves. |
| Escort | Your siege engine walks to the enemy Keep. Protect it. |
| Boss Citadel | A Keep with unique mechanics, held by a Legend (8.10) |
| Grudge match | A rematch vs a rival hero with a grudge |
| Market | Buy and sell mercenaries |
| Event | A text event with a choice |
| Rest | Fatigue −25%; injury recovery |

### 9.3 Treasury and wages

- **Income:** prize gold, sponsor gold, and sold heroes. (Renown is not gold; it only unlocks classes, 9.8.)
- **Costs:** weekly wages, facilities, healers, and market buyouts.
- **Advisor guideline:** keep wages under 45% of average income, with a reserve of 2,000 gold. This is advice, not a rule.
- **Fail state:** bankruptcy is the main fail state.
- **Safety net:** if you cannot field a full squad, free temporary recruits fill the slots. They cannot carry relics.
- **Ironman:** optional mode with one save and no reloads.

### 9.4 Roster and facilities

**Roster:** 8–12 heroes. 2 play each match; Goldbanner fields 3.

| Facility | Effect |
|---|---|
| **War School** | Bench heroes gain XP. One free respec per hero. Re-Oath. |
| **Relic Vault** | Relic slots per hero: 1 → 2 → 3 |
| **Spy Tower** | Scouting accuracy 40% → 65% → 90%. Reveals hidden stats on the market. |
| **Healer's House** | Faster injury recovery. Fatigue recovery +5% per level. |

### 9.5 Sponsor contracts

The Houses pay for wins that meet a condition. For example:
- "Win with 2 towers or fewer."
- "Your Vanguard must not die."
- "Break the Keep before 7:00."

Failing costs reputation with that House.

### 9.6 Scouting and counter-pick

- **Before a match** you see the rival's likely faction, heroes, and personality. Accuracy depends on the Spy Tower level.
- **Then you choose** your faction, heroes, relics, and Elite.
- **Why it matters:** matchups move win rates by up to 20 points from 50% [SIM].

### 9.7 Rivals, grudges, and stories

- **Rival personalities:** Rusher, Builder, Banker, Turtle, Hero-carry.
  - The Godot core measures three of the matching AI styles (faction table, random styles, v2.7): rush wins 54%, balanced 47%, economy-first 49% [SIM]. Against a fixed style in mirror matches each is within 40–60% of the others (15.4 #5).
- **Grudges:** heroes who kill each other become rivals. Each gets +10% damage vs the other.
- **Text content:** headlines and taunts are text. Claude can write them in bulk; you review them.
- **Retirement:** retired heroes become staff (coach, scout, quartermaster).

### 9.8 Progression and unlocks

All four factions and their base units are open from the start. Progression unlocks **heroes** and **Elite units**.

| Unlock | How |
|---|---|
| **Starting classes** | Ironwall, Nightfang, Lightmender, Gravecutter |
| Brightshield, Galeblade | 200 Renown |
| Runebinder, Stormwright | 500 Renown |
| **Elite I** of a faction (Lancer Stable, Colossus Pit, Errant Hall, Lava Forge) | 3 career wins with that faction |
| **Elite II** of a faction (Seraph Spire, Wailing Tomb, Longbow Range, Wyvern Roost) | 8 career wins with that faction |
| **Legends** | Beat them in their Boss Citadel (Seasons 2–4) |
| Future classes | Post-launch updates |

- **Why Elites unlock per faction:** it rewards trying every House.
- **Why it is safe:** Elites are sidegrades (7.6), so unlocking them does not make a guild stronger, only more flexible.
- **Custom matches vs AI** offer an "all unlocked" option.
- **Status:** thresholds confirmed in v2.2. During the career slice (milestone 5), tune only how fast Renown and wins come in, not the thresholds.

**Renown sources:**

| Source | Renown |
|---|---|
| Match win | 10 (Division IV) to 20 (Championship) |
| Favor earned in the match | 1 per 12 Favor (about 22 per match, 5.2) |
| Sponsor contract met | 15 |
| Tournament win | 40 |
| Boss Citadel win | 40 |

**Pace check** (`tools/validate_data.py`): at a 50% win rate, with sim Favor and about 2 contracts per season, the guild reaches 200 Renown after about 7 matches (mid Season 1) and 500 after about 17 (early Season 2), with the Godot core's Favor numbers. Targets: about 6 and 15. The Favor number comes from AI-vs-AI matches; measure real players in the career slice.

---

## 10. Opponent AI

| Layer | Behavior |
|---|---|
| **Heroes** | Deploy at 0:45. Free return when ready. Buyout when the free return is 15 s or more away and gold allows. |
| **Shrine and Boons** | Build the Shrine at 100 Favor. Roaring Cheer when 10 or more enemies are near the front. |
| **Wrathfall** | Cast at the densest enemy cluster when it holds 8 or more units. |
| **Builder** (v2.12) | The AI has a builder under the same rules (3.7): it walks to each planned build, and repairs the most damaged structure when it has nothing to build and gold to spare [DESIGN]. |
| **Towers** | Build when 3 or more enemies are near the Gate. |
| **Planned build** | Utility scores per action: barracks per line, upgrades after a style time, siege (double weight when stalled at the enemy Gate), Sanctum, Mint, Armory, Elite Hall. Save for the top action; after 12 s, take the best affordable one. |
| **Style** | Rush (upgrades from 1:40, siege from 2:20, no Mints), balanced (Sanctum from 1:40, upgrades from 2:30, siege from 3:00, some Mints) or economy-first (Mints first from 2:30, upgrades from 1:40; v2.7, 15.4 #5), plus ±30% random line weights per match |

**Removed in v2.12:** the Gate Hold layer (hold when 6 or more enemies were within 8 tiles of the Gate).

**Repairs** (core, [DESIGN]): when the builder has nothing queued, the AI has 200 gold or more and a structure has lost 10% of its HP or more, it repairs the structure that has lost the largest share. It fills build tiles safest first (`balance.json` socket order: the column nearest the Keep first).

**Difficulty levers:**
- decision interval (2 s → 0.5 s)
- score noise (±30% → ±5%)
- scouting accuracy
- counter-pick logic
- a learned build book per matchup

The AI never gets bonus stats.

---

## 11. Multiplayer-ready architecture

Build these rules into the first prototype:

1. **Fixed tick:** the simulation runs at 20 ticks per second, separate from rendering.
2. **Integer or fixed-point math** in the simulation. `sin`, `cos`, and `pow` can differ across platforms, and lockstep play then goes out of sync.
3. **Commands only:** every player action is a command with a tick number.
4. **Own seeded random generator** in the simulation. Never use the global `randf()` for gameplay.
5. **No Godot physics or Area2D signals** for gameplay logic.
6. **Checksums:** hash the simulation state every N ticks. Automated tests replay saved matches.

**What these rules give you:**
- replays,
- headless AI-vs-AI balance runs,
- reproducible bugs,
- Ghost Guilds (async), then co-op, then PvP with normalized heroes.

**Save anywhere:** a deterministic simulation can save at any tick. That makes pausing, quitting mid-match and the later Deck port's suspend and resume safe (12.5).

---

### 11.1 Status (v2.4)

All six rules are built into `core/` and tested by `tests/run_tests.gd` (30 tests):
- 20 ticks per second; every time is in milliseconds.
- Integer fixed point (× 1000). Floats only at match setup.
- Every Architect and AI action is a logged command. The AI has its own random generator, so a replay needs only the seed, the setup and the command log.
- One gameplay generator (xoshiro128**). Its output matches an independent Python implementation.
- No Godot physics, nodes or signals in the core.
- A checksum every simulated second. A replay with the AI off gives the same checksum at every second, in stand-in and full hero modes.

**v2.12 rules built** (`balance.json` v0.5.0; 52 tests): the builder (movement, build, repair and move orders as logged commands, the queue, the premises limit), positions, HP and targeting for every building, the Keep as the only victory condition, overtime, and the Banner win, the Verdict and Gate Hold removed. The builder's state is in the checksum, and replays with the AI off still match every second. Captain's Horns and the priority rules were never built and are now removed.

Not built yet: Sell, Sync, unqueued (replace) build orders and cancelling a queued order, rendering, input.

---

## 12. Platform: desktop PC

v2.12: the launch is desktop only. The Steam Deck is a port after launch (12.5).

### 12.1 Targets

| Platform | Target |
|---|---|
| PC | Windows and Linux (native Godot export) on Steam, mouse and keyboard. 1080p is the main target (about half of Steam users); 1440p and 4K supported. |
| Steam Deck | After launch, with gamepad support (12.5). |

### 12.2 Resolution and scaling

Pixel art stays crisp only at whole-number scale factors. The game renders the world at a **logical resolution** of 960×540 (v2.12; 640×360 before, when art was drawn at 16 px per tile) and scales it by an integer:

| Screen | Logical world view | Scale |
|---|---|---|
| 1920×1080 | 960×540 | ×2 |
| 2560×1440 | 1280×720 (the wider view shows more of the lane) | ×2 |
| 3840×2160 | 960×540 | ×4 |
| 1920×1200, 2560×1600 | 960×600, 1280×800 (extra rows) | ×2 |
| Smaller screens (1366×768, 1600×900) | The screen's own size | ×1 |
| Other sizes | Largest integer scale that fits; the view widens to fill the screen, never narrower than 960×540 | – |

- **UI layer:** the UI renders separately at native resolution, so text is always sharp.
- **Text size:** the smallest text is **14 px at 1920×1080** [DESIGN] (was 12 px at 1280×800 for the Deck).

### 12.3 Camera

- **View:** the view shows 40 of the 60 lane tiles: your base, the Banner, and part of the enemy field.
- **Minimap:** a strip across the top shows the whole lane with unit dots, Gate and Keep health, and the Banner.
- **Snap views:** **Home** (your base and your builder) and **Front** (the Banner and the enemy Gate), on the Q/E keys.
- **Follow mode** (optional): the camera tracks your frontline.

### 12.4 Controls (mouse and keyboard)

| Input | Action |
|---|---|
| Left click | Select the builder, a building or a unit (units can be inspected, not commanded) |
| Right click | Move the builder (inside its premises) |
| Build hotkeys, then left click on a socket | The builder walks there and builds; Shift queues |
| R, then left click on a structure | The builder repairs it |
| Esc | Cancel or back; pause |
| 4 / 5 / 6 | Crowd Boons |
| W, then click | Wrathfall |
| Q / E | Camera snap Home / Front |
| Edge scroll / arrow keys | Camera pan |
| Tab | Codex overlay |

Removed in v2.12: Hold / Release Gate (Space) and Captain's Horns (1 / 2 / 3).

### 12.5 Later: Steam Deck port

Kept for the port, not for launch:
- Gamepad and touch controls, with on-screen glyphs that match the active device.
- The Deck Verified checklist: the default controller configuration reaches all content; the smallest text is 9 px or more at 1280×800 (Valve recommends 12 px); 1280×800 and 1280×720; a playable frame rate by default; no separate launcher; the Steam on-screen keyboard for hero names; suspend and resume mid-match.
- Scaling: 1280×800 does not take 960×540 by a whole number. Options for the port: ×1 with a 1280×800 view (units about a quarter smaller than on a 1080p monitor's ×2), or 960×600 at ×4/3 with a sharp-bilinear filter (`docs/art/proposals/owner-brief-2026-11-01/` section 1).

### 12.6 Performance budget [DESIGN]

- **Renderer:** Godot's Compatibility renderer. The game is 2D-only, so it does not need Vulkan features.
- **Minimum spec:** to set during the alpha; the starting point is a laptop with integrated graphics from about 2018, at 60 fps at 1080p.
- **Unit load:** worst case is 90 Supply per side during Final Charge II. That is about 180 troops for most matches, and up to 360 when both sides field Bonelings (Supply 0.5).
- **Draw costs:** one texture atlas per faction, pooled projectiles, no per-unit lights.
- **Effects:** particle caps per effect type.
- **Simulation cost:** the simulation runs at 20 Hz, independent of frame rate.

---

## 13. Art direction and asset spec

### 13.1 View and style

The full standard is `docs/art/ART_BIBLE.md` (v2.9). This section is its summary.

- **Look:** pixel art, low top-down view, horizontal lane. The lane is the Conclave arena floor: neutral packed earth, each base dressed by its House, laid out like Castle Fight's map (fenced build plots beside the road, the Banner as the centre landmark; v2.12).
- **Detail** (v2.12): units and buildings on canvases from 48 px to at most 256 px, drawn at 24 px per tile (13.2).
- **Facing:** every unit faces east. The engine mirrors sprites for the enemy side, with a parent node scaled −1 at the sprite's anchor.
- **Light:** from the top and slightly toward the camera, with no left/right bias, so mirrored sprites keep the same light.
- **Team colors:** every sprite has a team slot (tabard, sash, plume, shield face, banners) that a shader recolours, so one sprite serves both teams. The slot is marked with alpha codes 252–254; the technique is prototyped in milestone 3 before it is final (v2.9).
- **Outlines:** 1 px #101E39 on all units and structures.
- **Palette:** guildhall-256, 256 colours (`assets/palettes/palette_master.json`; BLK-NX64 until v2.10). It is [Guildhall 256](https://lospec.com/palette-list/guildhall-256) by Eric Johnson (Lospec). No licence is stated; the game uses it and credits him in its credits (v2.11; Art Bible 4.1).
- **Effects:** on their own canvas layer, effects may use alpha fades, additive light and particles, with colours from their family ramp; units and buildings stay opaque palette art (v2.11; Art Bible 13.6).

### 13.2 Sizes (changed in v2.1 for integer scaling, in v2.9 for scale, in v2.12 for detail)

**v2.12: art detail is 48 px minimum, 256 px maximum.** Units and buildings are drawn on canvases from 48 px (the smallest troop) up to at most 256 px; the largest asset, the Keep, is 192. This is detail per pixel, not a zoom: the camera still shows 40 lane tiles and every entity keeps its size in tiles and in H. Only the pixel density changes: **1 tile = 24 px** (was 16) and troop height **H = 30 px** (was 20), so each sprite has 2.25× the pixels. **The canvas does not set an entity's size:** each entity's height, visible size, canvas, anchor and footprint are in `assets/manifests/art_specs.json` (still at 16 px per tile until its migration; Art Bible 8.8).

| Asset | Canvas | Visible size |
|---|---|---|
| Troops and Tier 2 | 48×48 (Pikeman 72×72 for its reach; Rotbelly 72×72) | 23–41 px tall (Boneling 0.75 H, humans 1.0 H, heavies up to 1.3 H) |
| The builder | 48×48 | About 30 px (1.0 H) |
| Humanoid Elites and cavalry | 72×72 | 39–51 px |
| Large Elites (Lava Golem, Bone Colossus, Wyvern Rider) | 96×96 | 57–84 px (golems 2.6–2.8 H) |
| Siege: Ram, Stitch Giant | 96×96 | Ram 72×42, Stitch Giant 66 px tall |
| Siege: Trebuchet, War Mammoth | 144×144 | Trebuchet 78 px (arm to 96), Mammoth 90×72 |
| Heroes and Legends | 96×96 | 32–35 px (1.03–1.15 H); Legends up to 38 px |
| Barracks, workshops, Sanctums, Mints | 72×72 | 60–69 px, 2×2-tile socket |
| Towers | 48×96 | 42×87, 2×2-tile socket |
| Shrine | 96×120 | 90×114, 3×3-tile socket |
| Elite Hall | 96×96 | 90×90, 3×3-tile socket |
| Keep | 192×192 | 168×180 (6 H), 4×4 tiles |
| Gate | 72×168, three Y-sorted pieces | Spans the 4-tile path |
| Banner | 48×96 | 30×90 |
| Lane tiles | 24×24 | – |
| Icons | 24×24 and 48×48 | – |
| Portraits | 96×96 (match), 144×144 (roster) | – |

Tiles, projectiles, hit sparks, status icons and decals are smaller than 48 px by nature; the 48 px minimum is for units and buildings.

**Why 24 px per tile (v2.12):**
- **Detail:** a 48 px troop canvas holds the trim, faces and gear a 32 px one cannot; PixelLab's weakest golden masters were its smallest generations (Art Bible C.6).
- **Whole-number scaling on desktop:** 960×540 scales ×2 on 1080p and ×4 on 4K. v2.2 dropped an HD option because 1280×720 scales ×1.5 on 1080p; 960×540 does not have that problem. The Deck, which does not take 960×540 by a whole number, is now a later port (12.5).
- **Cost:** PixelLab generations for the whole game rise about 5 % (4,092 → 4,308 before retries; `tools/art/estimate_pixellab.py`), because PixelLab bills by size band. The hand pass has 2.25× the pixels to clean.

**History.** v2.0 used 64/128 sprites; v2.1 moved to 32/64 at 640×360 for integer scaling on 1080p and the Deck; v2.2 kept 32/64 and dropped the HD option (1280×720, ×1.5 on 1080p); v2.9 made heroes human-sized and gave large units, siege and buildings canvases that fit their real size; v2.12 raised the detail to 24 px per tile (Art Bible Appendix B #19, #22).

### 13.3 Animations

Frame counts and rates per profile are in `assets/manifests/art_specs.json`; rules in `docs/art/ART_BIBLE.md` 11.

| Asset | Animations (frames) |
|---|---|
| Troop | Idle 4, walk 6, attack 6, death 6. Hit: a shader flash and 1 px recoil, no drawn frames (v2.9). Raised units: rise 6 |
| Tier 2 troop | Tier 1 base with armor overlays and a new palette, plus its own attack. The Rotbelly is a new body |
| Elite | Idle 4, walk 6, attack 8, hit 3, death 8; signature 8 where the unit has one |
| Hero | Idle 6, walk 8, attack 8, hit 4, death 8, cast 8, signature 12, deploy 6 |
| Legend | As a hero, plus a 16-frame Legend signature |
| Veteran Contract | Palette and banner overlay only |
| The builder (v2.12) | Idle 4, walk 6, build 6 (a loop, also used for repair). No attack, hit or death: it cannot be targeted |
| Structures | A construction state and 3 damage states (100%, 50%, 25%), and a destroyed state for every structure (v2.12: units destroy everything in a base; was towers, the Gate and the Keep only) |

### 13.4 Launch asset count (estimate)

`docs/art/ASSET_REGISTER.md` is generated from `data/` and the art specs and tracks every asset's status. Totals from it (v2.9):

| Group | Count |
|---|---|
| Troops, siege, and Elites | 34 types → 151 animations |
| The builder (v2.12) | 1 guild character → 3 animations (17 #6) |
| Hero classes | 8 → 64 animations |
| Legends | 4 → 36 animations |
| Structures | 63 (incl. Keep, Gate and Mint per faction, the Banner and 4 Contract overlays) with 4–5 states each, a destroyed state on every one (v2.12) |
| Lane tilesets and props | 4 base grounds plus the arena path, verge and Banner ring; about 20 props |
| Icons | About 140 |
| Portraits and crests | About 30 |
| Effects | 33 launch VFX families (`assets/palettes/palette_vfx.json`) |

### 13.5 Consistency rules

1. Make the golden sample first (16.3), cleaned by hand. Use it as the style reference.
2. One master palette (guildhall-256, 256 colours; v2.10); each faction uses a subset (`palette_factions.json`) within a colour budget of 14–24 per sprite. `tools/art/check_sprites.py` checks every output and proposes a quantized copy. The reference pack's faction palettes are superseded (v2.9).
3. Canvases from `art_specs.json`; the outline under the feet on the same pixel row (canvas height − 4) in every frame.
4. Save every PixelLab character ID and skeleton. Always animate from the saved character.
5. Store files as `assets/units/<faction>/<unit>/<anim>.png` plus a JSON manifest (`assets/manifests/manifest_schema.json`). A script builds Godot `SpriteFrames`.
6. **Human review gate:** Youssef reviews every batch in the game at 1080p (×2) before import (v2.12: desktop only; the Deck review returns with the port).
---

## 14. Tools and pipeline

### 14.1 Art platform: PixelLab

v2.0 compared PixelLab and SpriteCook in detail. The decision stands.

**Why PixelLab:**
- It draws on a true pixel grid at exact sizes.
- Its skeletons and template animations can be reused across characters.
- It supports side and low top-down views.
- It is cheaper per finished animation.

**SpriteCook's problem:** it runs general image models plus a grid cleanup pass. One competitor's test asked for 64×64 and got 72×72 with 576 colors.

**Updated cost estimate for the v2.1 asset list.** Assumptions: retries ×2.5; a PixelLab character costs about 4 generations, a template animation about 1, a Pro animation 20, and an image about 1. SpriteCook charges 8 credits per image and 26 per animation.

| | PixelLab | SpriteCook |
|---|---|---|
| Volume | About 7,100 generations | About 27,600 credits |
| Plan | Tier 3 ($50) for 1 month, or Tier 2 ($24) for 2 months | About 4 months of Archmage ($70) |
| Total | **About $50** | **About $276** |

**v2.12 estimate** (24 px per tile, every asset the game needs: characters and animations, every building state, tiles, props, VFX, icons and items, portraits, the UI kit and backgrounds; `tools/art/estimate_pixellab.py`, PixelLab's cost bands of 2026-11-01): about 4,300 generations before retries, **about 10,800 with the ×2.5 retries**. The $99-a-year Apprentice plan (24,000) covers it 2.2 times; monthly it is 6 months at $12. Effects cost nothing while subscribed (`vfx_workbench`). Costs and plans: `docs/BUDGET.md`.

**Pixel size:** PixelLab's custom v3 animation takes 4–16 frames up to 524,288 canvas pixels × frames, so every unit canvas of the v2.12 spec (at most 144 px) gets its full frame count, and the 192 px Keep up to 14 frames.

**Effects:** [pixelfx](https://github.com/patch-gg/pixelfx) (MIT, pinned at `a841596`), an offline tool that exports each effect as a colour sheet, a light sheet and its timing. Effects are redrawn at Bannerhold's scale in their family ramps (v2.11; Art Bible 21.1, Appendix B #18).

**Risks and fixes:**

| Risk | Fix |
|---|---|
| Frame drift | Animate from saved characters; reject frames more than 2 px off the pivot |
| Generation caps unclear | Check the account page on day 1; track generations per finished asset |
| MCP needs a subscription | Do the style test in the free trial; subscribe for production |
| Terms | Confirm commercial terms before release |

### 14.2 Engine and Godot MCP

- **Engine:** Godot 4.7.2 (official build, SHA-512 checked), pinned for the whole project. Compatibility renderer.
- **MCP:** Coding-Solo `godot-mcp` (free, MIT). It runs the project and returns debug output. The cloud build used the Godot command line directly, which is what the MCP calls.
- **Screenshots:** a debug script saves the game view as PNG. This needs a windowed run.
- **Balance runs:** `python3 tools/batch.py table --mode full --tick 100` starts one headless Godot process per CPU core (`tools/sim_batch.gd`). Sweeps run at 10 Hz; results at 10 Hz and 20 Hz agree within sampling noise (15.0).
- **Speed:** about 3.6 s of CPU for one full-mode match at 20 Hz, 1.8 s at 10 Hz, 0.15 s for an arena skirmish. Four cores run about 1,000 full matches in 30 minutes at 10 Hz.
- **Deck testing:** with the Deck port (12.5): build the Linux export and run it on the Deck through Steam (Steamworks dev build or Deck Dev Kit tools).

### 14.3 Audio

**Not budgeted for now** (v2.12): the budget covers the art and the game only (`docs/BUDGET.md`). Audio is outside the single art subscription.
- **ElevenLabs** is connected to your account. It makes sound effects and music; paid plans include commercial rights.
- **Free option:** Claude can script retro sound effects with an sfxr-style generator.

### 14.4 Repository layout

```
bannerhold/
  project.godot            Godot 4.7.2 project (the repository root is the project root)
  GDD_Bannerhold.md        this document
  core/                    deterministic match simulation (GDScript, no nodes); core/README.md
  tests/run_tests.gd       determinism, replay, data and command tests
  tools/sim_batch.gd       headless batch runner (one shard per process)
  tools/batch.py           parallel batches, summaries, comparisons
  tools/autotune.py        faction power tuning on the Godot core
  tools/experiments.py     content tests (arena and full matches)
  tools/report.py          builds results/TEST_REPORT.md
  results/                 summaries of every run this document cites
  data/README.md           file list, units, effect vocabulary, how to validate
  data/balance.json        match rules, economy, factions (tested in sim/)
  data/skills.json         116 hero skills
  data/heroes.json         stat formulas, progression, 8 classes, 4 Legends
  data/temperaments.json   8 temperaments
  data/relics.json         12 relics
  data/edicts.json         12 Edicts
  data/contracts.json      16 sponsor contracts
  data/conclave_rules.json 12 season rules (patches to balance.json)
  data/career.json         divisions, season map, nodes, facilities, rivals, unlocks
  tools/validate_data.py   checks all data files and the section 8 tables
  sim/                     first Python model (history; Godot ignores it via .gdignore)
  view/                    rendering, UI, audio (not started; the team shader is in view/shaders/)
  assets/                  palettes (assets/palettes/), art specs and the manifest schema (assets/manifests/); art by faction and unit (not started)
  docs/art/                Art Bible, art audit, asset register, reference sheets (Godot ignores docs/)
  tools/art/               palette, spec and sprite checks; register and reference-sheet builders (need Pillow)
```

---

## 15. Balance status (Godot core)

**Method:**
- **Reference:** the Godot core (`core/`) in full hero mode. Each faction fields its default heroes at level 10 (signature, passive and Rank 2; no pool picks, no relics; Steady temperament). AI vs AI, fixed seeds, sides alternate.
- **Tick rate:** sweeps run at 10 Hz; the reference results run at 20 Hz, the game's rate. The two agree within sampling noise (15.0).
- **Not modeled yet:** lane width and flanking paths, Repair, Sync, selling.
- **Rules measured (v2.12):** the match lengths (15.1), the faction rates (15.2), the match rhythm (15.3), the contracts and the Favor pace were measured again on the v2.12 rules (`balance.json` v0.5.0: the builder, destructible buildings, Keep-only victory, overtime, no Gate Hold); their v2.11 results are kept in the columns marked v0.4.2 and in `results/v2.11/`. Everything else in this section (15.0, 15.4 except #16, the content tests in 15.5 and 15.6, the Elites at the reference settings) is still on the v2.11 rules and must be measured again.
- **Result files:** `results/` (summaries) and `results/TEST_REPORT.md` (every content test). `sim/results*.json` are the old Python results.

**Sampling error:** ±1.6 points for an overall faction rate (1,000 matches), ±5 points for one pairing (100 matches), ±2.9 points for one pairing or one content test (300 matches), ±2.2 points for one pairing at 500 matches. From v0.4.1 the reference baseline runs 300 matches per pairing (`tools/experiments.py baseline --tick 50 --runs 300`): at 100, a perfectly even pairing still lands outside 40–60 one time in 20.

### 15.0 From the Python model to the Godot core

| Measure | Python (2 Hz) | Godot (2 Hz) | Godot (10 Hz) | Godot (20 Hz) | Godot, full heroes (10 Hz, before tuning) |
|---|---|---|---|---|---|
| Keep destroyed | 72.0% | 73.5% | 95.3% | 97.5% | 96.3% |
| Banner | 19.1% | 17.7% | 4.7% | 2.5% | 3.7% |
| Verdict | 8.8% | 8.7% | 0.0% | 0.0% | 0.0% |
| Sunmarch wins | 50.7% | 48.3% | 58.7% | 59.3% | 70.7% |
| Marrowkin wins | 46.3% | 51.3% | 70.7% | 65.3% | 37.3% |
| Goldbanner Company wins | 52.3% | 55.7% | 32.0% | 33.3% | 54.3% |
| Brimhorn Clans wins | 50.7% | 44.7% | 38.7% | 42.0% | 37.7% |
| Median length | 7:23 | 7:21 | 7:16 | 7:15 | 7:02 |
| 90th percentile | 9:49 | 9:49 | 8:28 | 8:21 | 8:13 |

The first four columns use the 3 simulation stand-in heroes and the old target rule (below).

**What this shows:**
1. **The port is faithful.** At the Python model's 0.5 s step, the Godot core gives the same endings (within 1.5 points), the same match lengths, and faction rates within 5 points (Brimhorn 6).
2. **The Python results depended on its 0.5 s step.** At 10 Hz and 20 Hz the Keep ends 95%+ of matches, the Banner about 3%, and the Verdict none; faction rates move by up to 24 points. 10 Hz and 20 Hz agree, so the model has converged and 2 Hz was too coarse.
3. **One cause found** (how much of the shift it explains is not measured): in a coarse step many units die at once. A unit checked only the two enemies next to it; if both had died earlier in the same step, it found no target and walked forward instead of attacking. The core now searches past dead units.
4. **Real heroes move faction balance by up to 33 points** (full hero mode, before tuning: Sunmarch 71%, Marrowkin 37%). Heroes now have passives, Rank 2, skills and the retreat rule (8.3). This comparison also includes the target-search fix, because the stand-in run came before it.
5. **The factions were re-tuned on the Godot core** (`tools/autotune.py`, full hero mode, 10 Hz, steps of at most ±3%):

   | Faction | Factor before (Python) | Factor now |
   |---|---|---|
   | Sunmarch | 0.953 | 0.913 |
   | Marrowkin | 1.013 | 1.066 |
   | Goldbanner | 1.180 | 1.155 |
   | Brimhorn | 1.100 | 1.130 |

6. **Win rates are steep in troop power.** In the first tuning attempt, a 10% cut flipped Sunmarch from 74% to 22% (the other factions changed at the same time). With steps of 3%, a faction moved by about 10–15 points per round. Faction balance is fragile: every unit change needs a re-run.

### 15.1 Match length and endings

| Measure | **Base (20 Hz, v2.12)** | With Elites (10 Hz, v2.12) | Same seeds, no Elites (10 Hz, v2.12) | Base (20 Hz, v0.4.2) | Base (20 Hz, v0.4.1) | Base (20 Hz, v2.5) | With Elites (10 Hz, v0.4.2) | Same seeds, no Elites (10 Hz, v0.4.2) |
|---|---|---|---|---|---|---|---|---|
| Median length | **7:10** | 7:14 | 7:19 | 7:22 | 7:13 | 7:10 | 7:32 | 7:25 |
| 10th / 90th percentile | **5:21 / 8:19** | 5:40 / 8:32 | 5:41 / 8:29 | 5:49 / 8:16 | 5:35 / 8:12 | 5:28 / 8:09 | 5:50 / 8:22 | 5:53 / 8:22 |
| **Keep destroyed** | **100%** | 100% | 100% | 93.3% | 93.1% | 95.2% | 91.8% | 94.4% |
| Reached overtime (10:00) | **0.0%** | 0.1% | 0.2% | – | – | – | – | – |
| Buildings lost by the loser (mean) | **7.4** | 7.7 | 7.9 | – | – | – | – | – |
| Banner (100 points; removed in v2.12) | – | – | – | 6.7% | 6.9% | 4.8% | 8.2% | 5.6% |
| Verdict, draw (removed in v2.12) | – | – | – | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

**v2.12 (`balance.json` v0.5.0):** every match ends with a Keep destroyed, as 3.3 wants; none reached the 30:00 safety stop, and only 1 match in 500–1,000 reached overtime, so overtime is a backstop, not a phase (17 #7). The median is 12 s shorter than v2.11 and the spread wider (10th percentile 5:21, was 5:49): the side that breaks the Gate first now also tears down the buildings that pay and spawn for the loser (7.4 of them in a typical loss), so leads snowball (see the contracts below and 15.4 #16). Building HP sets the length but no winner: at 5 / 10 / 15 HP per gold the median is 6:48 / 7:09 / 7:24 on the same seeds (10 Hz, 500 matches each) and not one winner changes (`results/experiments/v212_rules.json`).

The Elites table was last run on v2.4 (7:18, 5:35 / 8:13, Keep 95.0%). On the same seeds, Elites add about 7 s and 2.6 points of Banner wins.

### 15.2 Faction win rates

**v2.12 rules (`balance.json` v0.5.0, 15.4 #16): faction balance broke.** The reference baseline (seeds from 90001, 3,000 matches, 20 Hz) gives Sunmarch 61.2% and Brimhorn 60.4%, Marrowkin 31.9%; 4 of 6 pairings are outside 40–60 and Marrowkin vs Brimhorn is 23/77. The 10 Hz table (seeds from 1001) agrees: 61.0 / 39.0 / 43.7 / 56.3% (with Elites 65.3 / 37.7 / 40.0 / 57.0%). No faction data changed; the cause is the builder (15.4 #16). Re-tuning the factions on the v2.12 core is the next balance step and needs the owner's choice of lever.

**Economy fix (`balance.json` v0.4.2, 15.4 #5).** The Mint, AI and Contract changes touch every match, so the table was re-run. Both v0.4.2 columns use seeds that chose nothing: the reference baseline (300 matches per pairing, seeds from 90001) and a separate check (500 per pairing, seeds from 940001). Every faction is between 48% and 52%, every pairing between 45% and 55%.

**Matchup fixes (`balance.json` v0.4.1, 7.7).** In v2.5, 4 of 6 pairings were outside 40–60. After the unit changes in 7.7, all 6 pairings were between 43% and 57% and every faction between 47% and 53%, on the reference baseline and on a separate check (500 per pairing, seeds from 900001).

| Faction | **v2.12 baseline** | v0.4.2 baseline | v0.4.2 new seeds | v0.4.1 baseline | v0.4.1 new seeds | v2.5 | With Elites (10 Hz, v0.4.2) |
|---|---|---|---|---|---|---|---|
| Sunmarch | **61.2%** | 51.4% | 49.5% | 47.0% | 49.7% | 47.7% | 40.3% |
| Marrowkin | **31.9%** | 48.0% | 51.1% | 48.6% | 47.8% | 57.0% | 55.7% |
| Goldbanner Company | **46.4%** | 48.4% | 50.9% | 52.8% | 50.5% | 49.3% | 53.0% |
| Brimhorn Clans | **60.4%** | 52.1% | 48.5% | 51.7% | 51.9% | 46.0% | 51.0% |

| Pairing (first faction wins) | **v2.12 baseline (300)** | v0.4.2 baseline (300) | v0.4.2 new seeds (500) | v0.4.1 baseline (300) | v0.4.1 new seeds (500) | v2.5 (100) | With Elites (10 Hz, v0.4.2, 100) |
|---|---|---|---|---|---|---|---|
| Sunmarch vs Marrowkin | **63.0%** | 54.0% | 46.8% | 52.7% | 56.6% | 38.0% | 43.0% |
| Sunmarch vs Goldbanner | **64.7%** | 53.0% | 51.6% | 45.0% | 47.8% | 39.0% | 35.0% |
| Sunmarch vs Brimhorn | **56.0%** | 47.3% | 50.0% | 43.3% | 44.8% | 66.0% | 43.0% |
| Marrowkin vs Goldbanner | **35.7%** | 53.0% | 50.6% | 49.7% | 51.4% | 69.0% | 55.0% |
| Marrowkin vs Brimhorn | **23.0%** | 45.0% | 49.4% | 48.7% | 48.6% | 40.0% | 55.0% |
| Goldbanner vs Brimhorn | **39.7%** | 51.3% | 55.0% | 53.0% | 50.8% | 56.0% | 49.0% |

All columns are 20 Hz except With Elites.

- **Contracts and Favor on v2.12** (re-derived from the v2.12 baseline; v2.11 in brackets): losing the Gate now almost always loses the match. **Comeback** (win after losing your Gate) 3.2% of wins (39.5%); The Gate Holds 96.8% (60.5%); Iron Keep 71% (36%); Thin Walls 83% (48%). **Banner Bearer** (60 Banner checks held, 17 #10) 10.6% of matches (41.3% with 60 Banner Points). Crowd Pleaser 21.7% (37.9%), Mint Master 23.9% of wins (32.6%), Swift Siege 44% (31%). **Favor** 236 per match (282): winners 328, losers 143, about 27 Renown per Division IV match (31). Contract thresholds, Comeback's and Banner Bearer's most of all, need a new look once the factions are re-tuned (15.4 #16).

- **Least even (v0.4.2, both seed sets together, ±1.8):** Goldbanner vs Brimhorn 53.6%, Marrowkin vs Brimhorn 47.8%. Sunmarch vs Brimhorn is now even (49.0%; v0.4.1 44%, which leaned Brimhorn as the roster intent in 7.1 says).
- **Sampling (v0.4.1):** on the 100 seeds per pairing that gave the v2.5 numbers, v0.4.1 Sunmarch read 43.3% (±2.9). The 100-match baseline is too small to judge a faction against a 45% line, hence the 300-match reference (15, sampling error).
- **With Elites (v0.4.2, 10 Hz, 1,000 matches): Sunmarch 40.3%** (±2.8; v2.4 53.0%), the only faction below 45%; Sunmarch vs Goldbanner 35% (±4.8). On the same seeds without Elites (`results/godot_full_10hz.json`) the factions read 45.7 / 53.7 / 55.3 / 45.3%, so this seed set and tick rate already put Sunmarch lower than the 20 Hz tables do. Paired by seed, the Elites themselves move Sunmarch −5.3 and Brimhorn +5.7 (±3.0 each), Marrowkin +2.0, Goldbanner −2.3; the largest single Elite is Sunmarch's Seraph Spire, −9.0 (±4.2). Sunmarch builds its Elite Hall in 80% of matches (the others 87–92%). 15.4 #15; the re-run at the reference settings is below.
- **v2.5 note:** the v2.5 hero changes did not move faction balance; every faction and pairing was within 2 points of v2.4.
- **Checks on other results (v0.4.2):** contracts and the Renown pace, re-derived from the new baseline: Iron Keep 36% of wins (v0.4.1 41%), Hero Hunter 33% of matches (31%), Banner Bearer 41% (39%), Swift Siege 31% of wins (39%); Favor 282 per match (272). The other contracts moved by 5 points of wins or less, except Mint Master: 18% → 62% of wins with the old condition, 32.6% with the new one (both Mints by 5:15; 15.4 #14). The class test (seeds 95000, 300 per class) and the Legend test (seeds 86000, 250 each), re-run on the same seeds as v2.6: every class within 1.3 standard errors of v2.6 (range 41.3–52.3%; mean shift −2.5 ±1.2; Ironwall as second hero 41.3%, was 44.3%), every Legend within 0.8 (Valen +11.6, Sable +10.8, Rook +16.0, Borr +12.4; mean +2.2). On three new seed sets Rook stays above its target: +14.4 over 1,450 matches (15.4 #11). With WRD Strong instead of MGT Strong (v2.7, 8.10), Rook reads +8.4 on seeds 86000 and +9.4 on five seed sets not used for choosing (15.4 #11). The Elites table, levels, retreat, Crowd Boons, Edicts, match-only items and Conclave rules were re-run on v0.4.2 afterwards (15.6): only the Elites table (above) and one level-gap row moved beyond sampling noise. The arena uses neither the economy nor the faction troops.
- **Checks in v0.4.1:** contracts moved by 2 points or less; the class test was within 1.5 standard errors of v2.5 for every class (largest move Galeblade as second hero, +5.7 ±4.1).

**Elites at the reference settings (v2.7, v0.4.2 data; 15.4 #15).** `tools/experiments.py elites --tick 50 --runs 300` runs the Elites table and the same seeds without Elites, on two new seed sets (500001+ and 600001+; 3,000 matches each way per set). The paired effect is the win with Elites minus the win without, match by match, mirrors excluded. Every side fields an Elite, so it measures a faction's Elites against its opponents' Elites. Results: `results/experiments/elites.json`.

| Faction | With Elites | Same seeds, no Elites | Paired Elite effect | 10 Hz paired (seeds 1001+, above) |
|---|---|---|---|---|
| Sunmarch | 45.1% | 48.4% | −3.3 (±1.3) | −5.3 (±3.0) |
| Marrowkin | 51.1% | 49.3% | +1.8 (±1.2) | +2.0 (±2.9) |
| Goldbanner Company | 51.8% | 50.9% | +0.9 (±1.3) | −2.3 (±3.1) |
| Brimhorn Clans | 52.0% | 51.4% | +0.6 (±1.3) | +5.7 (±3.1) |

- **Per set:** Sunmarch 44.8 / 45.4% with Elites, 48.9 / 47.9% without; paired −4.1 / −2.4 (±1.8). With Elites every pairing is between 44% and 50%; the Elites move Sunmarch vs Goldbanner the most (51.2 → 45.0%, −6.2 ±2.2).
- **Per Elite** (the side that fields it, paired, ±1.8): Lancer Stable −4.5, Seraph Spire −2.0, Colossus Pit +3.3, Wailing Tomb +0.1, Errant Hall +0.1, Longbow Range +1.8, Lava Forge −0.8, Wyvern Roost +1.8. In Sunmarch mirrors with different Elites, the Lancer Stable side wins 43.6% (±2.9). At 10 Hz (seeds 1001+) Sunmarch's two were the other way round: Seraph Spire −9.0, Lancer Stable −1.4 (±4.3).
- **Elite Halls** are built in 83–90% of matches at a median 5:19–5:45, Goldbanner's in 98% at 4:20. Elites add about 3 s to the median match.

**Side bias:** mirror matches give side 0 49.3% (1,200 matches, v2.12; v0.4.2 50.1%; v0.4.1 50.2%).

AI styles, as each side draws one at random in these tables (the fixed-style test is in 15.4 #5):

| AI style | **v2.12 baseline** | v0.4.2 baseline | v0.4.2 new seeds | v0.4.1 baseline |
|---|---|---|---|---|
| balanced | **49.7%** | 46.7% | 48.2% | 52.2% |
| greed (economy-first) | **45.1%** | 49.4% | 48.5% | 38.4% |
| rush | **55.1%** | 53.9% | 53.3% | 59.4% |

### 15.3 Typical match rhythm (medians, first time either side does it, 10 Hz)

| Event | **v2.12** | v0.4.2 | v0.4.1 |
|---|---|---|---|
| First Tier 2 upgrade | **2:14** | 2:05 | 2:33 |
| First Shrine | **3:10** | 3:19 | 3:16 |
| First Wrathfall | **3:00** | 3:00 | 3:00 |
| Build grid full | **4:33 (97%)** | 4:29 (98% of matches) | 3:18 (100%) |
| First Siege Workshop | **4:00 (95%)** | 4:05 (96% of matches) | 3:55 (84%) |
| First Armory level | **4:55 (98%)** | 4:51 (99% of matches) | 4:25 (99%) |
| First tower | **2:45** | 2:45 | 2:45 |
| First Gate destroyed | **5:52** | 5:30 | 5:25 |
| First Breach | **6:24 (100%)** | 7:11 (98% of matches) | 6:50 (98%) |

**v2.12:** times are when the order is given; the builder then needs its walk and 5 s. The first Tier 2 comes 9 s later than in v2.11 (an upgrade needs a finished barracks). The first Gate falls 22 s later, but the first Breach comes 47 s earlier, because attackers now stay inside the enemy Gate line to tear down buildings instead of only crossing it to the Keep. In v0.4.2 the economy-first AI upgrades as early as rush, and Mints no longer fill build tiles, so the grid fills about 70 s later.

### 15.4 Known issues and next steps (v2.5)

| # | Issue | Evidence | Status or next step |
|---|---|---|---|
| 1 | **4 of 6 pairings were outside 40–60** | v2.5: Marrowkin vs Goldbanner 69/31, Sunmarch vs Brimhorn 66/34, Sunmarch vs Goldbanner 39/61, Sunmarch vs Marrowkin 38/62 (±5, 20 Hz). Factions 46.0–57.0% | Fixed in `balance.json` v0.4.1 with per-unit matchup levers (7.7). On seeds not used for tuning (3,000 + 3,000 matches): every pairing 43–57%, every faction 47–53% (15.2). Least even: Sunmarch vs Marrowkin, 55% (±1.8). Brimhorn's harpoons now deal Arcane (open decision 17 #3) |
| 2 | **The Banner and the Verdict almost never end a match** | Keep 95%, Banner 5%, Verdict 0% | Closed (Youssef): keep the Banner win at 100 points. The Keep is the main win. **Superseded in v2.12:** the Keep is the only win; the Banner win and the Verdict are removed (3.3) |
| 3 | **Stat boosts are a weak lever for some classes** | To reach about 50% as a second hero, Gravecutter needed ×1.75 power and Runebinder ×2.3. Damage, cooldown and targeting changes to their kits did nothing (Runebinder with +43% damage dealt: still 34%). Runebinder ended v2.5 at 43% (±2.9) | **Runebinder fixed with a kit change** (diagnosis below): its damage hit the enemy front line, not the Light ranged troops that deal most of a side's damage. Runic Focus now aims it at Light enemies, Rune Chain casts every 4 s, and the stat raise is gone: **48.0%** (±2.9, new seeds). Gravecutter keeps its ×1.75 raise (below): in v2.6 a Final Cut that leaps to its target (range +3 or +5) was worth 0 to +6 points over two seed sets, not enough to replace the raise. Gravecutter needs a redesign, not a kit tweak. **Gravecutter fixed in v2.8 with a kit change** (15.6): Final Cut leaps to the lowest-HP enemy within 4 tiles and strikes it for 200%, and the ×1.75 raise is gone: 49.6% as a second hero on three new seed sets (±1.4), 53.7% in the class test (±2.9) |
| 4 | **Career rivals trailed the player by 2–7 levels** | Level-gap curve (15.5) | Fixed in data: rival levels 6 / 15 / 20 / 25 / 29 (9.1); levels alone now give 46–54% (v0.4.2: 46–55%). Check with real XP when the career is built |
| 5 | **Economy-first play was weak** | v2.6, fixed AI styles in mirror matches: economy-first 31%, balanced 53%, rush 66%; economy-first vs rush 25% (Goldbanner mirrors 5%). Faction table styles: rush 59%, balanced 52%, economy-first 38% | **Fixed in v2.7** (diagnosis below). Rush won on earlier upgrades (about 4 points) and on never building Mints (4–6); siege and Sanctum timing did nothing. Economy-first lost on its AI (upgrades at 3:20; at 1:40: +12 against rush) and on the Mint's build tile (no tile: +4 more; an untaxed, cheaper or 9% Mint: nothing). Mints now have their own sockets, the economy-first AI upgrades from 1:40, and Goldbanner Contracts (125 gold) and the Storm Harpooner (36) offset the faction side effects (7.7 item 5). Seeds not used for tuning: economy-first vs balanced 55.2%, vs rush 44.8%, rush vs balanced 50.7% (±2.5); five seed sets: 50.0 / 42.9 / 55.2%. Faction table in range (15.2) |
| 6 | **Keep HP barely matters** | Brittle Keeps (−15% HP) changed no winner (15.5) | **Closed in v2.6: accepted; Brittle Keeps replaced.** `tools/experiments.py breach`, 500 matches per cell: with Breach Keep damage ×2.5, ×2.0 or ×1.6, a −15% Keep changes 0% of winners; the side that breaches first wins 99.8%; the Keep falls 10–12 s after the first Breach. A Breach at 9 Supply changes nothing either (median 440 s). The lane fight decides the match before the Breach, so a weaker Breach cannot make Keep HP count. The Conclave rule Brittle Keeps did nothing and is now **Brittle Gates: Gates −20% HP**, the mirror of Heavy Gates (+25%): median 428 s vs 440 s; Brimhorn −5 points on the same seeds (within the ±9 Conclave tolerance, 15.5) |
| 7 | **Flat +10% stat Commons** | Sunstone Ring +13%, Blessed Plate +11% (Common budget 5%) | **Closed in v2.6 (Youssef): moved to Rare.** Thick Hide, Blessed Plate, Hardened, Quick Fangs, Bright Hands, Sunstone Ring and Stag Heart. Pools are now 10 skills with 1 Mythic and 5–6 Common (8.2). Arena (frozen troops, #13): the 5 skills test +7.6% to +15.4%, the 2 relics +8.7% to +13.3% (Rare budget 10%); only Stag Heart on Lightmender is under budget (+3.2%) |
| 8 | **The 1D model stacks units on one axis** | Area skills depend on how tightly units stack | Re-test area effects with lane width (2D) |
| 9 | **Not built yet** | Sell, Sync, the career. Captain's Horns and the priority rules are removed (v2.12) | **The v2.12 rules are built** (milestone 2b, `balance.json` v0.5.0; 11.1): the builder with Repair, destructible buildings, Keep-only victory, overtime. The rest with the vertical slice |
| 10 | **Siege Breaker does nothing** | 0 points in full matches in v2.4 and v2.5, after a raise to +60% vs structures | Open. Code check (static, not measured): no bug; the +60% reaches every hit on a Gate, tower or Keep. A hero hits a structure only when no enemy unit is in its reach (0.9 for Galeblade), and Blade does ×0.5 to Fortified (Siege ×2.0), so the bonus touches a small share of a small number. Redesigned (Youssef): weapon hits on the Gate, towers and the Keep deal Siege damage (new `attack_type` effect, `data/README.md`), with −55% damage to them, so about ×1.8 per hit instead of +60%. Full matches: **+1.7 points** (±0.8, 4000 matches), median 409 s. Same seeds at ×2 (−50%): +2.2 (±0.8), 407 s. First 1000 seeds at ×4 (no cut): +6.0 (±1.6), 396 s. v2.5: −0.4 (±3.2), 415 s. By the 15.6 scale a Rare's 10% is about +1 point; +1.7 is within 1 SE of that and 2 SE above zero. v0.4.2 (v2.7), same 4,000 seeds: +1.0 (±0.8), median 423 s |
| 11 | **Legends sit above their target** | +10 to +14 points at home (target +8 to +12; 15.6). With the faction levers (7.7) and the Runebinder kit: Valen +14, Sable +10, Rook +14, **Borr +19** (250 matches each, ±3.1) | **Fixed in v2.6 (Youssef: remove the home bonus if it balances).** The +3% home bonus is gone and Borr's Mountain's Wrath is 60 (was 75); details in 15.6. Final data: Valen +9.6, Sable +10.8, Rook +12.8, Borr +8.8 (seeds 86000, 250 each, ±3.1); new seeds 125000 (400 each, ±2.5): +12.0, +8.3, +10.0, +9.5. Pooled: Valen +11.1, Sable +9.3, Rook +11.1, Borr +8.2 (Borr over 1,050 matches): all in the +8 to +12 target. **v2.7 (v0.4.2 data): Rook rose above the target again; fixed in v2.7 with WRD Strong instead of MGT Strong (8.10; diagnosis below).** Seeds 86000: +11.6 / +10.8 / +16.0 / +12.4, each within 0.8 standard errors of v2.6 on the same seeds. Three more sets (125000, 210000, 220000; 400 each, ±2.5): Valen +13.0 / +9.8 / +15.2, Sable +10.5 / +13.0 / +4.7, Rook +15.5 / +13.0 / +13.7, Borr +9.5 / +14.5 / +10.8. Pooled (1,450 matches each, ±1.3): Valen +12.5, Sable +9.6, **Rook +14.4**, Borr +11.7. Rook read +13 to +16 on every set; on the two sets also run in v2.6 it rose by +3.2 (86000) and +5.5 (125000). The cause was not Pay Day (worth about 1.5 points on both the v2.6 and the v2.7 rules): v2.7 evened the AI styles, so Rook's stat edge now decides Goldbanner mirrors that the style used to decide. **After the fix:** Rook +8.4 / +10.3 / +10.5 / +9.0 on the same four sets (+9.7 pooled, ±1.3); on the five sets not used for choosing (210000–250000, 2,000 matches) **+9.4 (±1.1)**. The other three Legends are unchanged (same data, identical rows). Valen is at the top of the target |
| 12 | **Gravecutter's Ascended pair is uneven in full matches** | Soul Toll +7, Reaping Arc −1 points (±3.2); equal in the arena (+12% / +10%) | **Closed in v2.6: even.** Second test on new seeds (121000, 500 matches each, ±2.2): Soul Toll +6.0, Reaping Arc +6.2. No change. v0.4.2 (v2.7), same seeds: +4.0 / +5.0, still even. **v2.8** (new Final Cut; Reaping Arc strikes 2 targets for 125% each): Soul Toll +5.9, Reaping Arc +5.7 (seeds 87000 and 121000, 750 matches each, ±1.8); arena +17.7% / +19.2%. Even |
| 13 | **The arena benchmark moves with faction tuning** | The arena's troops come from the faction data. After the faction levers (Squire +5%), 4 Commons test too strong: Warm Glow +14.7%, Quick Challenge +17.7%, Blessed Plate +14.9%, Heavy Swing +13.3% (budget 5%). So does Swift Hourglass on Lightmender (+15.2%). All were in budget on v2.5 data. Skills: 72 in budget, 4 too strong (v2.5: 76, 0) | **Fixed in v2.6:** the arena's 5 troop types are frozen copies of their v2.5 stats (`tools/arena_units.json`; only the Squire differed), so faction tuning no longer moves the benchmark. Re-run (120 seeds): skills 76 in budget, 0 too strong, 3 too weak, 1 harmful (as in v2.5); relics 0 too strong (v0.4.1 data: 2). Warm Glow +9.5%, Quick Challenge +12.9%, Heavy Swing +12.5%, Swift Hourglass on Lightmender +9.8%: all in budget by the report's rule |
| 14 | **Mint Master got easy** | "Win with 2 Mints built": 62% of wins in the v0.4.2 baseline (v0.4.1: 18%), since Mints no longer compete with barracks for build tiles (15.2) | **Fixed in v2.7 (Youssef: both Mints by 5:15).** Every balanced (94%) and economy-first (100%) win had 2 Mints and no rush win did, so the contract only meant "do not rush". New post-match stat `second_mint_s` (when the 2nd Mint was built; −1 if never) and the condition "Win with both Mints built by 5:15": **32.6% of wins** (±0.9; reference baseline, re-run with the stat: 0 of 3,000 matches changed). Economy-first wins meet it 79%, balanced 23%, rush 0. By faction 16–44% (Marrowkin lowest; Swift Siege 10–46%, Iron Keep 22–55%). Other deadlines: 5:00 28.5%, 5:30 39.5%, 3:00 1.9%. Rejected: 2 Mints and the Gate standing (35.7%; a third Gate contract), 2 Mints in under 7:30 (33.1%; overlaps Short Work and Swift Siege) |
| 18 | **v2.13: units took a minute to kill one another** | At v0.5.1 one Squire needed 59 s to kill another, a Sun Knight 70 s, a Boneling 95 s for a Squire (HP over damage per second after armour and ward) | **Applied: ×3 (`match.unit_damage_mult`).** Same seeds, 20 matches per pairing (`tools/batch.py table --runs 20`, 20 Hz; S / M / G / B overall): ×1 48 / 67 / 23 / 62%, median 450 s, 90th percentile 509 s, overtime 0.5%; **×3 55 / 67 / 18 / 60%, median 451 s, 90th 548 s, overtime 3%**; ×4 65 / 75 / 7 / 53%, median 468 s, 90th 569 s, overtime 6%. Matches keep their length (the Gate and Keep still have to fall) and ×3 moves the faction rates within this sample's noise (±11 points a faction). ×4 collapses Goldbanner. Measure ×3 with 100+ matches per pairing in the faction re-tune of #16 |
| 17 | **v2.13: the base grid moves the builder's walks** | The wider premises put the farthest cells 22 tiles behind the Keep (were 6), so a build there costs the builder up to about 4 s more walking | **Open (small sample): no change seen yet.** Old and new layouts on the same seeds (`tools/batch.py table --runs 10`, 20 Hz, 10 matches per pairing): median length 452 s → 445 s, 90th percentile 502 s → 513 s, every Keep destroyed. Faction rates moved 3–13 points (S / M / G / B 43 / 67 / 17 / 73% → 47 / 63 / 30 / 60%), inside this sample's noise (±16 points a pairing). Measure with 100 or more matches per pairing before the faction re-tune of #16 |
| 16 | **v2.12: the builder broke faction balance** | Reference baseline on v0.5.0 (3,000 matches, 20 Hz): Sunmarch 61.2%, Brimhorn 60.4%, Goldbanner 46.4%, Marrowkin 31.9%; Marrowkin vs Brimhorn 23.0% (15.2) | **Open (owner decision: the lever).** Diagnosis, one rule at a time on the same seeds (700001+, 10 Hz, 500 matches each; `results/experiments/v212_rules.json`; S / M / G / B): v0.5.0 54.7 / 38.0 / 42.0 / 65.3%. Building HP ×0.5, ×1.5 or ×10: no winner changes (only the length). A builder 10× faster: 55.3 / 38.0 / 39.3 / 67.3% (walking is not the cause). **Build time 1 s instead of 5 s: 63.3 / 56.0 / 35.3 / 45.3%; an instant builder: 59.3 / 58.7 / 34.0 / 48.0%.** The cause is the one-at-a-time 5 s build: before v2.12 every order was built at once, in parallel. A faction that fields its army from many cheap buildings (Marrowkin's 90-gold Bone Pits) spends the most builder time per gold and falls behind; Brimhorn's few dear buildings lose least. No single builder number fixes it (a short build brings Marrowkin back and drops Goldbanner to 34–35%). Options: re-tune faction power on the v2.12 core (`tools/autotune.py`, as in 15.0), change the build time, build time by price, or let the builder start the next site while one is building. Then re-run the content tests and contract thresholds |
| 15 | **Sunmarch is weak with Elites** | Elites table (v0.4.2, 10 Hz, 100 matches per pairing): Sunmarch 40.3% (±2.8; v2.4 53.0%). Same seeds without Elites: 45.7%. Paired Elite effect: Sunmarch −5.3, Brimhorn +5.7 (±3.0); Seraph Spire −9.0 (±4.2) (15.2) | **Closed in v2.7: Sunmarch is at the 45% line, not at 40%; no data change.** Reference settings on two new seed sets (20 Hz, 300 per pairing, 6,000 matches with Elites and the same seeds without; 15.2): Sunmarch 45.1% with Elites (±1.2), 48.4% without. The 10 Hz seed set already had Sunmarch at 45.7% without Elites. The Elites do cost Sunmarch 3.3 points (±1.3), mostly through the Lancer Stable (−4.5 ±1.8; it loses Sunmarch mirrors to the Seraph Spire, 43.6% ±2.9). The Seraph Spire's −9.0 does not repeat at 20 Hz (−2.0 ±1.8). Levers tried, as Sunmarch's paired effect on seeds 500001+ (unchanged data −4.1): both Sunmarch Elite units' HP, damage and heal ×1.15 −2.7, ×1.30 −1.8; both Halls 40 gold cheaper (220 / 240) −0.7. The Hall cut did not hold on new seeds. Same matches with and without it: Sunmarch +3.4 (±1.0) on the seeds it was chosen on, −0.2 (±1.0) on 600001+ (20 Hz), +3.7 (±1.7) on 1001+ (10 Hz). Every Elite's table win rate (43.2–54.8%) is inside the 43–55% band (7.6), the Lancer Stable at the bottom. If it should rise, find out why it loses first (`tools/diag.py`): stats ×1.30 moved it only +1.7 |

**#3 in detail: why Runebinder's damage did not win matches.** `tools/diag.py --second <class>` runs the class test's mirror matches and splits each hero's damage by target kind and armor, by source, by overkill, and by whether the target died later. v2.5 Runebinder (×2.3 power) against Nightfang, the other side's second hero; 400 matches (10 Hz, seeds 81000):

| Per match | Runebinder | Nightfang |
|---|---|---|
| Damage dealt (without overkill) | 15,600 | 7,600 |
| Overkill (share of all damage) | 7% | 14% |
| Damage to units that died later / that lived to the end | 93% / 7% | 98% / 2% |
| Kills (of them Light) | 30.1 (5.6) | 30.2 (12.6) |
| Damage to Heavy / Light / Unarmored | 34% / 25% / 8% | 8% / 54% / 16% |
| Deaths | 2.4 | 2.8 |

- **Not the cause:** overkill, damage to units that survive, damage spread over front-liners that never die, and dying. Runebinder does as well or better than Nightfang on each.
- **The cause is the target.** Every unit and hero attacks the nearest enemy, and that is the front line. Arcane (×1.5 vs Heavy) and the old Runic Focus (+10% vs Heavy) pulled Runebinder further onto Heavy melee troops. Nightfang's Shadow Leap marks a Light or Unarmored enemy, and a hero's attacks follow its own mark while the target is in range.
- **Light ranged troops deal most of the damage:** 71–77% of a side's troop damage. Facing Runebinder, the enemy's Light ranged troops dealt 86,800 per match; facing Nightfang, 68,500. So Runebinder's side lost 16,700 troop damage and 42 more troops per match, twice its own +8,000 hero damage.
- **Why the v2.5 kit tests failed:** +43% damage went to the same targets. Star aimed at Light enemies moved one rune in three (10% of Runebinder's damage) and not its attacks: 29% (at v2.4 stats).

**Fix (after v2.5).** Runic Focus: after each hit, Runebinder marks the lowest-HP Light enemy in range (+10% damage from Runebinder for 3 s); its attacks and runes follow the mark. Rune Chain casts every 4 s (was 6 s). Stats return to the v2.4 level 10 targets (VIT 80, MGT 110; the ×1.52 raise is gone). Rune Storm −1 s → −0.7 s and Rune Ward 5 s → 3.5 s keep their v2.5 share of a faster cycle. New runtime rule: a mark from the same hero and skill refreshes instead of stacking (`data/README.md`). The rule changes nothing in the class test and moves Nightfang at level 20 by less than 0.1% in the arena.

Screens at v2.4 stats (second slot, 800 matches each on seeds 81000 and 85000, ±1.7; these seeds chose the change):

| Variant | Win |
|---|---|
| No change | 29.9% |
| Runic Focus aims at Light enemies | 38.3% |
| … and Rune Chain every 5 / 4.5 / **4** s | 43.9% / 42.2% / **49.5%** |
| … and ×1.2 / ×1.44 power instead | 43.2% / 47.7% |
| +10% damage to Light without aiming (400 matches) | 28.0% |

Aiming at the lowest-HP enemy of any armor works as well as the Light filter (39.5% / 39.3%, 400 matches, earlier cooldown version). The Light filter keeps Runebinder apart from Nightfang, which hunts Light and Unarmored enemies and leaps.

**Confirmation on new seeds:**
- Class test (`experiments.py classes`, seeds 95000, 300 matches): **Runebinder 48.0%** (±2.9; v2.5 with ×2.3 power: 43.3%). Every other class is unchanged to the match.
- On the merged data with the faction levers (`balance.json` v0.4.1, 7.7): class test (seeds 95000) **48.0%** (±2.9). Kit on seeds 120000: 46.5% (±2.5); old Runic Focus 34.5%, 6 s cooldown 38.3%, both 26.0%, kit + ×1.25 power 55.5%. Arena: all 12 Runebinder skills in budget; Rune Storm / True Name +23% / +25%. Sable +10. No retune needed.
- Each part taken back (`kit_sweep`, seeds 120000, 400 matches, ±2.5): kit 47.7%, old Runic Focus 34.0%, 6 s cooldown 36.5%, both (the v2.4 Runebinder) 27.3%, kit + ×1.25 power 54.2%. The two parts are worth more together (+20 points) than apart (+9 and +7).
- `diag.py` on seeds 120000: Light gets 45% of Runebinder's damage (v2.5: 25%) and Heavy 21% (34%). Light kills 12.3 (Nightfang 13.2). The side's troop damage gap is −4,500 (v2.5: −16,700). Overkill is 4.7%. Damage to units that live to the end rises to 11% (v2.5: 7%).
- Arena (v2.4 stats): all 12 Runebinder pool and Ascended skills stay in budget by the report's rule. Echo Rune +10% → +17%, Grand Glyph +16% → +24%, Quick Script +8% → +10.5%, Frost Lock +9% → +2.5%. Quick Script and Sharp Glyphs (+13.5%) sit at 2–3× the Common budget; their lower bounds stay under 2×. Rune Storm / True Name is now an even pair (+27% / +26%; v2.5: +22% / +9%).
- Sable (a Runebinder Legend): +10 → +9 points, inside the +8 to +12 target.

**Gravecutter (×1.75 raise kept).** Same diag, current stats, seeds 81000: Light gets 11% of its damage (Nightfang 55%). Medium, Heavy and enemy heroes get 64%; it has 1.2 hero kills per match. It deals 4,800 damage (Nightfang 7,100) and retreats 10 times per match (Nightfang 5). Its side's Light ranged troops dealt 7% less than the enemy's. The cause looks the same: wrong targets, plus less damage and less time fighting. But Gravecutter is melee (range 0.9), so an aim-at-Light rule cannot reach the back line without a leap or more reach. Redesigned in v2.8 (below).

**v2.6 leap test** (`tools/experiments.py kit_sweep`, second slot vs Nightfang; HP and damage scaled to undo or shrink the raise). Final Cut searches range +3 or +5 tiles and leaps to its execute target first. Seeds 81000:

| Variant | Win | Matches |
|---|---|---|
| ×1.75 (current) / with leap +3 | 45.7% / 51.7% | 300 |
| No raise / leap +3 / leap +5 / leap +3, cooldown 8 s | 34.7% / 38.7% / 38.3% / 38.7% | 300 |
| ×1.5 / with leap +3 / leap and a +20% mark / leap, mark, searching below 25% HP | 45.0% / 45.3% / 45.3% / 46.5% | 400 |
| No raise, leap, mark, searching below 25% HP | 41.0% | 400 |

The leap is worth 0 to +6 points (±2.5 to ±2.9 each), and the mark changes nothing (the target is executed at once). The raise stays.

**v2.8 redesign** (`kit_sweep`, second slot vs Nightfang, no stat raise, 400 matches per row, ±2.4). Final Cut leaps to the lowest-HP enemy within range + 4 tiles unless stated. Seeds 300000; the picks were also run on 310000:

| Variant | Win |
|---|---|
| v2.7 Gravecutter (×1.75 raise) / no raise | 47.5% / 29.5% |
| Leap and a +20% mark (its attacks follow the mark), every 8 s / Light and Unarmored targets only / every 6 s | 36.0% / 36.7% / 41.7% |
| Leap, mark and a 200% strike / range +5 and every 6 s | 56.8% / 60.8% |
| 200% strike without the leap (lowest HP in reach) / a 200% swing at the current target | 36.0% / 35.5% |
| Attacks fix on the weakest enemy in reach (on-hit mark, like Runic Focus) / with +0.6 reach / with the leap | 36.5% / 35.2% / 43.8% |
| Leap and strike with: a +0% mark / a 150% strike / every 10 s / range +3 | 52.2% / 52.5% / 48.2% / 52.5% |
| Same on 310000: +0% mark / 150% strike / every 10 s; v2.7 Gravecutter | 52.2% / 53.7% / 52.0%; 50.2% |
| **Leap and 200% strike, no mark (chosen)**; on 310000 | **47.2%**; 48.7% |

The leap and the strike are each worth about +6 points, and +27 together, as with Runebinder's two parts: a strike pays only when it lands on a weak back-line unit, and a leap pays only when that unit then dies. The plain version was chosen for its short text; the mark variants test 2 to 5 points higher, if Gravecutter needs more later.

**Confirmation** (the data as shipped):
- Seeds 320000, not used for choosing: **52.5%** (±2.5); the v2.7 Gravecutter on the same seeds 45.5%. Over seeds 300000–320000 (1,200 matches, ±1.4): 49.6% vs 47.7%.
- Class test (seeds 95000, 300 matches, ±2.9): second hero **53.7%** (v2.7: 44.0%); first hero 43.3% (v2.7: 49.0%). Every other row is identical to v2.7.
- Before the change (v2.7 kit, seeds 81000, 400 matches, `diag.py --second`): Gravecutter put 11% of its damage on Light troops (Nightfang 54%) and dealt 4,763 per match (Nightfang 6,877), the same profile as Galeblade, the other melee class.
- Arena (120 seeds): all 10 pool skills in budget by the report's rule; Quick Cut (Common) +11.0% (lower bound +4.8%), Widow Maker +17.5%, Death's Door +17.2%. Death's Door with only the new Final Cut (execute below 25%) fell to +4.2%; execute below 35% +8.3%, strike 300% +12.0%, both +17.2%. Ascended: Soul Toll +17.7%, Reaping Arc +19.2%; with 200% on both targets Reaping Arc was +43.2%, with 150% +26.4%, with 100% +4.2%.
- Ascended pair in full matches (level 20): Soul Toll +8.8 / +4.4, Reaping Arc +5.2 / +6.0 (seeds 87000 at 250 matches / 121000 at 500); pooled +5.9 and +5.7 (±1.8).

**#5 in detail: why rush beat every style.** `tools/experiments.py econ_ablate` runs the `economy` test's mirror matches (fixed AI styles, sides alternating, 400 matches per row, ±2.5) and changes one part of a style or rule at a time; its v2.6 rows add patches that restore the v2.6 rules. `tools/econ_diag.py` logs each build and a 10 s snapshot of each side's gold and troops (match key `trace`). v2.6 rules, seeds 140000:

| Rush's advantage | Win |
|---|---|
| Rush vs balanced | 58.3% (Goldbanner mirrors 72%) |
| … rush upgrades at 2:30, as balanced does | 54.2% |
| … balanced upgrades at 1:40, as rush does (vs balanced) | 52.7% |
| … rush builds siege at 3:00 / balanced at 2:20 (vs balanced) | 58.0% / 48.5% |
| … rush builds the Sanctum as balanced does | 57.0% |
| … rush builds Mints as balanced does / balanced builds none (vs balanced) | 52.2% / 52.7% |
| … no Tier 2 before 2:30 for anyone (a rule) | 55.7% |

- **Not the cause:** siege timing and the Sanctum.
- **The cause:** rush upgrades first (about 4 points) and never spends on Mints (4–6 points). A Tier 2 upgrade multiplies a line's HP × damage by 3 to 4 (Goldbanner's Contract by 1.8) for about 1.2 times the barracks' price and no tile, so the side that upgrades first leads the first big fights. An unlock time for Tier 2 moves little, because rush still upgrades first.

| Economy-first | Win |
|---|---|
| Economy-first vs rush | 26.3% (Goldbanner mirrors 5%) |
| … with a 9% Mint (twice the income) | 27.0% |
| … vs balanced, no Tier 2 before 2:30 | 29.5% |
| … upgrading at 1:40, vs rush / vs balanced | 38.5% / 44.0% |
| … and a Mint without a build tile: vs rush / vs balanced (rush vs balanced) | 42.7% / 47.7% (57.0%) |
| … or an untaxed Mint / a 120-gold Mint instead, vs rush | 37.5% / 34.5% |

- **Economy-first earned no extra gold.** Trace of rush vs economy-first (240 matches, seeds 150000): gold earned by 5:00, 3,681 vs 3,650; by 6:00, 5,125 vs 5,159. Every barracks and upgrade already pays 3% of its price per tick; a Mint pays 4.5% and fields no troops. Its real price was its build tile: the grid was full at 3:15, and each Mint was then one barracks fewer for the rest of the match. So more Mint income did nothing, and removing the tile did.
- **Its AI was slow.** Economy-first upgraded at 3:25 (rush 2:10) and filled its grid with Tier 1 barracks and Mints first. At 3:00 both sides had the same troop HP × DPS; at 4:00 rush led in 72% of matches.

**Fix and side effects.** The rule (Mints in their own sockets) and the AI (upgrades from 1:40; Sanctum from 2:40 as rush does, +3.5 points against rush on seeds 170000) moved the faction table: Goldbanner +11, Marrowkin −3 (10 Hz screens, 7.7 item 5). Goldbanner Contracts at 125 gold and the Storm Harpooner at 36 damage offset this. Other economy-first variants (seeds 170000 and 180000) were within noise or worse: Mint weight 1300 → 1000, barracks weight 1000, upgrade weight 1300, siege at 3:00, upgrades at 2:00, Mints from 2:00 or 3:00. A 9% Mint made economy-first even with rush (50.0%, seeds 190000) but moved Goldbanner and Brimhorn; the 40–60 target does not need it.

**Result** (`experiments.py economy` and `econ_ablate`, v0.4.2 data, 400 matches per cell, ±2.5):

| Seeds | Economy-first vs balanced | Economy-first vs rush | Rush vs balanced |
|---|---|---|---|
| 92000 (not used for tuning) | 55.2% | 44.8% | 50.7% |
| 170000 / 180000 / 190000 (used to choose the AI and the Mint rate) | 47.0 / 49.0 / 49.0% | 40.7 / 42.5 / 45.5% | 55.2 / 54.2 / 59.8% |
| 200000 (new) | 49.7% | 41.2% | 56.0% |
| All five (2,000 matches, ±1.1) | 50.0% | 42.9% | 55.2% |

Rush still leads in Goldbanner mirrors (rush vs balanced 60–73%, economy-first vs rush 30–44%, 100 matches per cell): Goldbanner's Contracts still reward the earliest upgrades most.

**#11 in detail: why Captain Rook rose in v2.7.** `tools/experiments.py legend_kit` runs the Legend test (Goldbanner mirror, level 20, Rook against a Steady Galeblade with normal affinities) with one change per row. Rows with `rules` fix both AI styles from the seed, the same draw in every row, and play either the current rules or the v2.6 ones (Mints on a build tile, Contracts 90 gold, the v2.6 economy-first AI). They use a different random stream from the plain test, so they are compared only with each other. Seeds 86000 and 125000, 800 matches per row (±1.7), on Rook's v2.7 data (HST and MGT Strong):

| Rook (`rules` rows) | v2.6 rules | v2.7 rules |
|---|---|---|
| With Pay Day | +9.3 | +11.4 |
| Without Pay Day | +7.7 | +10.0 |
| Pay Day's value | +1.7 | +1.4 |
| Rook's side wins, same AI style on both sides (273 matches) | 61.9% | 58.6% |
| … different styles (527 matches) | 57.9% | 62.8% |
| … Rook rushes vs balanced / economy-first | 83.8 / 85.4% | 75.7 / 60.4% |
| … Rook plays economy-first vs rush / balanced | 36.0 / 32.5% | 67.4 / 68.8% |

- **Not the cause: Pay Day.** It pays 12.5 gold per enemy hero takedown. Rook's side takes down about 6.3 heroes per match, so that is about 80 gold of the 5,870 it earns (1.4%). It is worth 1–2 points on both rules, and it did not grow.
- **The cause: evener AI styles.** In v2.6 Goldbanner mirrors, the AI style decided many of the matches in which the two sides played different styles: Rook's side won 84–85% when it rushed and 33–36% when it played economy-first. A Legend's edge can only change matches that are otherwise close. v2.7 evened the styles (#5), so Rook's edge shows in more matches: in different-style matches it went from +7.9 to +12.8, while in same-style matches it did not rise (+11.9 → +8.6, within noise). On these seeds Rook gained +2.1 (±2.4); on the plain test, +3.2 and +5.5.

What Rook's edge is made of (plain test, the same seeds and matches, ±1.7):

| Rook | Points |
|---|---|
| v2.7 data: HST and MGT Strong, Challenger, Pay Day | +14.6 |
| Pay Day ×1.25 (was ×1.5) / no Pay Day | +15.6 / +13.4 |
| HST Normal | +13.1 |
| VIT Strong instead of MGT Strong | +14.8 |
| **WRD Strong instead of MGT Strong** | **+9.7** |
| Steady instead of Challenger | +7.8 |
| MGT Normal | +7.1 |

MGT Strong (+9.7% damage at level 20) is worth about 7 points. VIT Strong (+9.7% HP) is worth the same, since power is HP × damage. Galeblade's WRD grows slowly (+3 Ward from Strong), so WRD Strong instead of MGT Strong costs about 5 points and keeps two Strong affinities, as Valen has. Pay Day cannot carry the cut: removing it entirely is −1.2. Confirmation on the new data: see the table row above (+9.4 over 2,000 matches on seeds not used for choosing). The seed-125000 row of the plain test equals the `wrd_for_mgt` row (60.3%), so both tools agree. Rook's identity changes from a hard hitter to a warded skirmisher (17 #4).

### 15.5 Content tests (v2.4)

Every system that the Python model did not cover, tested on the Godot core. These are the v2.4 results, before the fix batch; v2.5 results are in 15.6, and so is the v2.7 re-run of these tests on the v0.4.2 data (the levels, retreat, Crowd Boon and Conclave rows had kept their v2.4 results until then). Full tables: `results/TEST_REPORT.md`. Reproduce: `tools/run_all_tests.sh`.

**Two test tiers:**
- **Arena:** a short skirmish. Each side has 1 hero, 8 troops (Heavy, Medium, Unarmored, Light) and 1 siege unit, in 2 waves. The treated hero has one item; the other hero is the same class without it. 120 paired seeds per item. The result is converted to **equivalent hero power** (HP × damage) with a calibration curve from plain stat boosts. The rarity budget (8.2): Common +5%, Rare +10%, Mythic +18%.
- **Full matches:** mirror matches; the treated side alternates. 250–300 matches per item. "Points" = win rate − 50%.

| System | Result | Verdict |
|---|---|---|
| **Pool skills** (80) | 55 in budget, 13 too strong, 11 too weak, 1 harmful (Taunting Roar −3% in the arena, but +6 points in full matches). Median power: Common +6.9%, Rare +12.6%, Mythic +13.2% | Tiers roughly hold; Mythics are under budget |
| Too strong (power) | Fan of Fangs +68%, Marked for Death +48%, Sanctuary +46%, Dawnbreak +45%, Crosswind +45%, Warm Glow +43%, Storm Edge +33%, Bloodletting +31%, Shining Blow +26%, Forked Bolt +23%, High Voltage +20%, Steady Guard +19% | Cut |
| Too weak or no effect | Unbroken (Mythic, 0 in full matches), Stand Firm (0), Riposte (needs a dodge source; +2 with one), Widow Maker, Last Bastion, Rune Ward, Eye of the Storm (Mythic), Lightning Rod, Crippling Fang, Siege Breaker (0 in full matches) | Raise or redesign |
| **Data bug** | Fan of Fangs hits its own target a second time; its text says "also hits … enemies within 1.5 tiles of the target" | Add `exclude_target` |
| **Budget definition** | A flat "+10% HP" or "+10% damage" Common is +10% power by definition, twice the Common budget (measured +7% to +14%) | Decide: +5% stat Commons, or a +10% Common budget |
| **Ascended pairs** (arena power) | Wide Call +12% vs Sun Duel −39% (full matches: −3 vs +2 points); Whirlwind +66% vs Cutting Wind 0%; Deep Leap +12% vs Twin Fangs 0%; True Name +13% vs Rune Storm −1%; Thunderhead +8% vs Static Field +1%; Deep Mend +30% vs Bright Ring +25%; Iron Storm +5% vs Iron Verdict +4% | 5 of 8 pairs are not real choices |
| **Relics** | Hollow Brand +36% to +55% on every class. Owl Feather −40% on Lightmender: its stand-off distance (6.2 tiles) passes its heal range (5). In full matches Owl Feather on Lightmender is −13 points. Thorn Mail and Dawnstar Locket under budget | Cut Hollow Brand; fix Owl Feather for healers |
| **Temperaments** | Every temperament beats Steady by +2% to +22%, except Bloodthirsty on Ironwall (−15%) and Outrider on Lightmender (−12%). Frenzied is +5% to +9% but costs ×0.90 | Blunders cost less than the bonuses; re-price or raise blunder costs |
| **Classes** | As a second hero: Runebinder 27%, Gravecutter 37%, Lightmender 40%, Brightshield 42%, Stormwright 43%, Galeblade 43% (±2.8). Gravecutter as Vanguard: 29% | Raise the 6 weak classes (4 unlockable, plus the starting classes Gravecutter and Lightmender); done in v2.5 (15.6) |
| **Hero levels** | Level 1 vs 10: 25% (stats only) / 20% (with picks). Level 5: 36% / 30%. Level 20: 72% / 88%. Level 30: 88% / 98% | See 15.4 #4 |
| **Retreat rule** | A side without it wins 31.3% (±2.7) | Keep; it is worth about +19 points |
| **Crowd Boons** | An AI that also uses Healing Hymn and Iron Chant: 51.0% (±2.9). They compete with Roaring Cheer for Favor | Sidegrades; no change |
| **Edicts** (target 0 to +10) | In target: Eagle Eye +9, Blood Haste +6, Stone Gate +6, Gate Crusher +1, Wellspring +1. About 0: Iron Phalanx, High Banner, Crowd Darling −1, Wind Pact −2. Harmful: Master Smiths −7, Moon Shield −9. Too strong: Open Field +17 | Fix 3; nudge 4. High Banner triples Banner wins (13%) |
| **Legends** (level 20, home House, vs the same class at level 20) | Valen 82%, Sable 77%, Rook 76%, Borr 88% | +26 to +38 points; the +10% birth and +10% home bonuses compound to about +46% power |
| **Match-only items** (points) | Banner Sash +11, Wardstone +7 (reference), Lucky Coin +6, Taunting Roar +6, King's Purse +4, Rebirth +4 (Mythic, under budget), Siege Breaker 0, Soul Toll −4 | Rebirth, Siege Breaker and Soul Toll need more value |
| **Arena-limited effects, re-tested in full matches** (points) | Whirlwind +13 vs Cutting Wind +3; Reaping Arc +2; Riposte with Light Feet +2 over Light Feet alone; Sun Duel +2 vs Wide Call −3; Unbroken 0 (Mythic); Stand Firm 0; Dawnstar Locket 0; Lightning Rod −3; Owl Feather on Lightmender −13 | Unbroken, Stand Firm and Dawnstar Locket show no value; Owl Feather confirmed harmful; Sun Duel is neutral in matches (harmful only in the arena) |
| **Conclave rules** | Only Short Banner changes how matches end (Banner 18%). Heavy Gates +12 s median; Rich Purses −13 s; Short Mercy −15 s; Brittle Keeps changes nothing (15.4 #6). No rule moves faction balance beyond sampling noise (±9 points at 200 matches) | Keep; re-check Brittle Keeps |
| **Contracts** (how often the AI meets them) | Too easy: Iron Keep (100% of wins), Hero Hunter (77% of matches), Banner Bearer (62%). Depends on AI habits: Steady Hands 0% and Lean Armory 3% (the AI always uses Wrathfall and buys Armory) | Raise 3 thresholds |
| **Renown pace** | 268 Favor per match (winner 358, loser 178) → about 30 Renown per match in Division IV, counting wins and contracts: 200 Renown after about 7 matches, 500 after about 17 | On target |


### 15.6 The v2.5 fix batch: before and after

Same tests as 15.5, on the v2.5 data. Full tables: `results/TEST_REPORT.md`. The v2.4 results are in `results/v2.4/`; `python3 tools/compare_v24.py` prints the comparison.

**How the fixes were made:** 5 rounds of change and re-test. Rounds 1 and 2 re-priced the items on the v2.4 fix list. Round 3 cut 3 Lightmender items that became too strong with the healer-reach rule. Raising the classes changed some items' value on those classes: round 4 cut 4 of them and raised 1, and round 5 cut Soul Toll after its full-match test. Each change was sized from the measured excess, then measured again.

**Pool skills and relics (arena, equivalent hero power)**

| Verdict | Skills v2.4 | Skills v2.5 | Relics v2.4 | Relics v2.5 |
|---|---|---|---|---|
| In budget | 55 | 76 | 14 | 23 |
| Too strong | 13 | 0 | 5 | 1 (Sunstone Ring on Ironwall, open decision 17 #2) |
| Too weak | 11 | 3 | 16 | 11 |
| Harmful | 1 | 1 | 1 | 1 (Owl Feather on Lightmender, −9%; −3 points in full matches) |

The 3 "too weak" skills (Unbroken, Rebirth, Siege Breaker) and 10 of the 11 "too weak" relics act only in full matches (Banner, gold, Favor, a second death) or not at all for that class (Owl Feather on a melee hero). The 11th is Dawnstar Locket on Lightmender (+3%). Taunting Roar is −3% in the arena and +6 points in full matches.

| Item (budget) | v2.4 | v2.5 |
|---|---|---|
| Fan of Fangs (10%, data bug) | +68% | +7% |
| Marked for Death (10%) | +48% | +6% |
| Sanctuary (10%) | +46% | +10% |
| Dawnbreak (Mythic, 18%) | +45% | +20% |
| Crosswind (10%) | +44% | +9% |
| Warm Glow (5%) | +43% | +10% |
| Storm Edge (10%) | +33% | +9% |
| Bloodletting (5%) | +31% | +12% |
| Hollow Brand (relic, 10%) | +36% to +55% | +7% to +14% |
| Eye of the Storm (Mythic, 18%) | +5% | +14% |
| Widow Maker (10%) | +1% | +15% |
| Crippling Fang (10%) | −6% | +1% |
| Owl Feather on Lightmender (5%) | −40% | −9% |

**Ascended pairs**

| Pair | Arena v2.4 | Arena v2.5 | Full matches v2.4 (points) | Full matches v2.5 (points) |
|---|---|---|---|---|
| Iron Storm / Iron Verdict | +5% / +4% | +21% / +13% | – | – |
| Sun Duel / Wide Call | −39% / +12% | −14% / +3% | +2 / −3 | +1 / +5 |
| Twin Fangs / Deep Leap | 0% / +12% | +12% / +12% | – | – |
| Whirlwind / Cutting Wind | +66% / 0% | +27% / +23% | +13 / +3 | +3 / +11 |
| Rune Storm / True Name | −1% / +13% | +22% / +9% (after the 15.4 #3 kit change: +27% / +26%) | – | – |
| Static Field / Thunderhead | +1% / +8% | +6% / +5% | – | – |
| Bright Ring / Deep Mend | +25% / +30% | +21% / +24% | – | – |
| Reaping Arc / Soul Toll | 0% / 0% | +10% / +12% | +2 / −4 | −1 / +7 |

Sun Duel stays below Wide Call in the arena (the cause is not checked); in full matches the two are within noise of each other (±3.2).

**Classes** (second hero slot vs Nightfang, 300 matches each on new seeds, ±2.9; Nightfang itself: 49.0%)

| Class | v2.4 | Power raise (VIT and MGT) | v2.5 |
|---|---|---|---|
| Brightshield | 41.7% | ×1.67 (×1.29 each) | 47.3% |
| Galeblade | 43.3% | ×1.34 (×1.16 each) | 46.3% |
| Lightmender | 40.3% | ×1.64 (×1.28 each) | 46.7% |
| Runebinder | 27.3% | ×2.30 (×1.52 each), later removed for a kit change (15.4 #3) | 43.3% (with the kit change and no raise: 48.0%) |
| Gravecutter | 36.7% | ×1.75 (×1.32 each) | 48.3% |
| Stormwright | 42.7% | ×1.39 (×1.18 each) | 49.0% |
| Gravecutter as Vanguard | 28.7% | – | 46.3% |
| Brightshield / Galeblade as Vanguard | 40.0% / 39.3% | – | 51.3% / 51.7% |

With the faction levers (7.7) and the Runebinder kit, same seeds: Ironwall 44.3%, Brightshield 47.3%, Nightfang 53.3%, Galeblade 52.0%, Lightmender 49.3%, Runebinder 48.0%, Gravecutter 48.0%, Stormwright 52.3%; as Vanguard: Brightshield 54.7%, Gravecutter 47.0%, Galeblade 54.7% (±2.9). Every class is within 2 standard errors of 50%.

**Method:** each class was run at ×1.0, ×1.25 and ×1.5 power (HP and damage × √p); the raise is where the curve crosses 50%. Gravecutter and Runebinder did not reach 50% at ×1.5, so they were also run at ×1.75 to ×2.5 on a second seed set. Kit changes for those two (damage, cooldown, a stronger Grim Focus, a faster Final Cut, Star aimed at the weakest or a Light enemy) moved nothing. For Runebinder they did once its attacks were aimed at Light enemies (15.4 #3).

**Legends** (level 20, home House, vs the same class at level 20)

| Legend | v2.4 | v2.5 changes | v2.5 |
|---|---|---|---|
| Valen the Bright | +32 | No birth bonus; home +3% | +14 |
| Captain Rook | +26 | No birth bonus; home +3% | +12 |
| Sable, the Pale Queen | +27 | Also: MGT Peerless → Normal; Grave Call 1 Boneling every 45 s (was 2 every 20 s) | +10 (+9 after the Runebinder kit change, 15.4 #3) |
| Borr Ashfist | +38 | Also: VIT Peerless → Normal; Mountain's Wrath 150 → 75 | +11 |

250 matches each (±3), on seeds that were not used to choose the changes. On the seed set used to choose them, Sable and Borr measured +12 and +16 (400 matches each); the differences are within noise. Without the +3% home bonus, Valen and Rook measured +8.5 each, so removing it would land every Legend in the +8 to +12 target, at the cost of the home-House feature.

**v2.6 (home bonus removed, Youssef).** On v0.4.1 data with the Runebinder kit, 500 matches each (±2.2), seeds 86000: with the +3% bonus Valen +16.0, Sable +9.0, Rook +14.8, Borr +17.8; without it +10.6, +10.8, +14.2, +14.2. The bonus mattered for Valen (−5.4) and Borr (−3.6), not for Rook or Sable. Rook on a second seed set (87000, 400 matches) measured +7.3, so +11.1 over 900 matches: no change. Borr stayed high on both sets (+13.7 at 87000); Mountain's Wrath 75 → 50 gives +10.5 there (nova removed: +7.5; Steady temperament: +6.5). With 50, two new seed sets read +4.2 and +5.7 (125000 and 128000, 400 each), +7.4 over all four sets; 60 reads +9.5 and +6.5 on the same new seeds, about 3 points more, so Mountain's Wrath is 60 (about +10 overall). Confirmation in 15.4 #11.

**Edicts** (target 0 to +10 points; ±2.9): Eagle Eye +9, Blood Haste +6, Stone Gate +6, Open Field +5 (v2.4 +17), Gate Crusher +1, Wellspring +1, Crowd Darling +1, Master Smiths 0 (v2.4 −7), Iron Phalanx −1, High Banner −1, Wind Pact −2, Moon Shield −3 (v2.4 −9). The last four are within noise of 0. High Banner still gives the most Banner wins (12%).

**Other full-match items** (points, ±3.2): Banner Sash +11, Wardstone +7, Lucky Coin +6, Taunting Roar +6, King's Purse +4, Riposte with Light Feet +4 over Light Feet alone, Unbroken +3, Lightning Rod +3 (v2.4 −3), Dawnstar Locket +3, Rebirth +2, Stand Firm +1, Siege Breaker 0, Owl Feather on Lightmender −3 (v2.4 −13).

**Scale:** one item moves a full match much less than the arena suggests. A ×1.25 power boost on a second hero is worth +0.4 to +6 points, +2.4 on average (class sweep), so a Mythic at its 18% budget should give about +2 points. By that scale Unbroken (+3) and Rebirth (+2) are in budget. Siege Breaker (0) still does nothing in either test; a code check found no bug (likely cause in 15.4 #10).

**Career levels:** with rival levels 6 / 15 / 20 / 25 / 29, the expected level gap gives the player 46–54% per division from levels alone (v2.4: 58–77%).

**Contracts** (how often the AI meets them): Iron Keep 41% of wins (v2.4 100%), Hero Hunter 28% of matches (77%), Banner Bearer 39% (62%).

**Not re-run in v2.5:** the Elites table, the match timeline, the retreat, Crowd Boon, level-gap and Conclave tests. They use the default heroes (Ironwall, Nightfang; Lightmender only as Goldbanner's third hero), which v2.5 did not change except Lightmender. Of the Edicts, only the 7 changed ones were re-run. The re-run baseline matches v2.4 within 2 points, and the "no Edict" control gives the same result as in v2.4. All of these were re-run on v0.4.2 in v2.7 (below).

**v2.7 re-run on the v0.4.2 data.** The economy change (15.4 #5) touches every match, so the content tests not yet re-run in v2.7 were run again with the same seeds and settings as before (`tools/run_all_tests.sh`). "Before" is each test's last run; a move counts as beyond noise at 2 combined standard errors.

| Test | Last run | Before | v0.4.2 | Beyond noise? |
|---|---|---|---|---|
| Elites table (10 Hz, 1,000 matches), faction win rates | v2.4 | 42.7–54.7% | 40.3–55.7% | **Yes: Sunmarch 53.0 → 40.3% (±4.0), Brimhorn 42.7 → 51.0% (±4.1)** (15.2). At 20 Hz on two new seed sets: Sunmarch 45.1% (15.4 #15, closed) |
| Hero levels, stats only: level 1 / 5 / 20 / 30 vs 10 | v2.4 | 25 / 36 / 72 / 88% | 22 / 34 / 69 / 91% | No |
| Hero levels, with picks | v2.4 | 20 / 30 / 88 / 98% | 17 / 29 / 95 / 98% | Level 20 only: +6.4 (±2.4) |
| Career: win rate from levels alone | v2.5 | 46–54% | 46–55% | No |
| Retreat rule off | v2.4 | 31.3% | 31.0% | No |
| AI uses all Crowd Boons | v2.4 | 51.0% (3.3 Boons per match vs 2.2) | 50.0% (3.3 vs 2.2) | No |
| Edicts (12) | v2.5 (5 unchanged ones: v2.4) | −3 to +9 points | −5 to +11 | No (largest move: Gate Crusher +1 → −5, ±4.1) |
| Match-only items (8) | v2.6 | Rebirth +2 to Banner Sash +11 | Rebirth +1 to Banner Sash +11 | No (all within 1 SE) |
| Arena-limited effects in full matches (11) | v2.6 | Owl Feather −3 to Cutting Wind +11 | Owl Feather −8 to Wide Call +8 | No (all within 1.3 SE) |
| Conclave rules (12 and no rule) | v2.6 | – | – | Medians and endings: no. Faction shifts: below |
| Legends (seeds 86000 and 3 new sets) | v2.6 | +8.2 to +11.1 (pooled) | +9.6 to +14.4 (pooled) | Rook: +3.2 and +5.5 on the two shared seed sets; after the v2.7 Rook fix +9.7 on these sets, so +9.6 to +12.5 (15.4 #11) |

- **Edicts** (target 0 to +10 points, ±2.9): Eagle Eye +11, Blood Haste +8, Master Smiths +3, Stone Gate +2, Open Field +1, Crowd Darling +1, Wind Pact 0, Wellspring −1, Moon Shield −2, High Banner −2, Iron Phalanx −3, Gate Crusher −5. No Edict moved beyond noise; Gate Crusher is now 1.8 standard errors below 0 and Eagle Eye at the top of the target. High Banner still gives the most Banner wins (17%).
- **Other full-match items** (points, ±3.1): Banner Sash +11, Lucky Coin +10, Taunting Roar +9, Wardstone +8, King's Purse +8, Lightning Rod +6, Riposte with Light Feet +4 over Light Feet alone, Stand Firm +1, Unbroken +1, Rebirth +1, Dawnstar Locket 0, Siege Breaker +1.0 (±0.8, 4,000 matches; 15.4 #10), Owl Feather on Lightmender −8. Ascended pairs: Soul Toll +8 / Reaping Arc +4 (second seed set +4.0 / +5.0, 15.4 #12), Whirlwind +4 / Cutting Wind +7, Sun Duel −4 / Wide Call +8. Owl Feather's move (−5.6, ±4.5) is within noise, but at −8 it is 2.7 standard errors below 0. The Mythics Unbroken and Rebirth (+1 each) are within noise of both 0 and the +2 the 15.6 scale expects.
- **Hero levels:** only the level 20 row with picks moved (88% → 95%). The test had not run since v2.4, so the move may come from the v2.5 skill and Ascended changes rather than v0.4.2.
- **Conclave rules** (200 matches each, seeds 88000): with no rule the faction spread is 5 points (v2.6: 20), the median 441 s and the Banner 7.5%. Only Short Banner changes how matches end (Banner 32.5%; v2.6 29%). Median against no rule: Rich Purses −29 s, Short Mercy −16 s, Brittle Gates −15 s, Heavy Gates +11 s; the rest within 7 s. Faction shifts beyond ±9 points against no rule: Lean Purses (Marrowkin −17, Brimhorn +17, Sunmarch +10; v2.6 −18 / +32 / −3), Rich Purses (Marrowkin +13, Goldbanner −12; v2.6 +2 / −3), Heavy Gates (Brimhorn +12; v2.6 +8). With 60 matches per faction, a 17-point shift is about 2 standard errors. Lean Purses (start gold −25%) moved the same way on both versions, on the same seeds, so it is the rule to re-test with more matches.

---

## 16. Scope and milestones

### 16.1 In the launch version

- 4 factions, each with 3 barracks lines, siege, a tower, a Sanctum, a Shrine, and 2 Elites
- 8 hero classes (4 to unlock), 4 Legends, 8 temperaments, 12 relics, 12 edicts, about 100 skills
- PvE career: 5 seasons, branching season maps, 10 node types, 5 rival personalities
- Custom match vs AI with 4–5 rule presets
- Castle Fight match rules: one builder per side, everything else automatic, destructible bases, the Keep as the only win (v2.12)
- Desktop PC (Windows and Linux), mouse and keyboard (v2.12)

### 16.2 Not in the launch version

- All multiplayer (section 11)
- The Steam Deck port and gamepad support (12.5; v2.12)
- Audio is not budgeted yet (14.3; v2.12)
- Steam Workshop hero export
- 8v8 and 2v2 formats
- The 8 roadmap factions and 12 roadmap classes

### 16.3 Milestones

| # | Milestone | Done when |
|---|---|---|
| 1 | Data and docs | `data/*.json` holds every number; the GDD matches it |
| 2 | Deterministic core | Headless Godot matches match `sim/` within ±5 points; replays pass checksum tests. **Done in v2.4** (15.0): the port matches `sim/` at the same 2 Hz step; replays pass. |
| 2b | Castle Fight rules (v2.12) | The core plays the v2.12 rules (0.12, 11.1): the builder, building positions and HP, the Keep as the only win, overtime; Gate Hold, the Banner win and the Verdict removed. The balance is measured again (section 15) |
| 3 | Art bake-off | The golden sample, drawn at 24 px per tile (v2.12), passes review at 1080p on PC: one Sunmarch infantry unit, one Marrowkin small creature, one Goldbanner hero, one Brimhorn heavy unit, one large golem, one siege engine, one building, with complete animations and three hero ability presentations (v2.9; `docs/art/ART_BIBLE.md` 8.8) |
| 4 | Vertical slice (the alpha) | 4 factions (v2.11; was 2), 4 heroes, the builder, full match UI, mouse and keyboard (v2.12: controller support moves to the Deck port). 5–10 outside players test it. |
| 5 | Career slice | One season map, market, fatigue, rivals, unlocks |
| 6 | Content complete | 4 factions, 5 seasons, minimum-spec desktop at 60 fps (12.6), Steam page, demo (v2.12: the Deck Verified checklist moves to the port) |
| 7 | Launch, then Ghost Guilds | – |

---

## 17. Open decisions

| # | Question | Default |
|---|---|---|
| 4 | Captain Rook's second Strong affinity: WRD (a warded skirmisher, +9.4) instead of MGT (a hard hitter, +14.4). The other measured single changes, MGT Normal (+7.1) and Steady instead of Challenger (+7.8), land just below the +8 to +12 target (15.4 #11) | WRD (v2.7) |
| 5 | Gravecutter's kit: Final Cut hunts and strikes (leap to the lowest-HP enemy within 4 tiles, 200% strike) instead of the ×1.75 stat raise. The variants with a mark test 2 to 5 points higher if it should hit harder (15.6) | Hunt and strike (v2.8) |
| 6 | The builder (v2.12): can enemies kill it, and does each House get its own? In Castle Fight the builder stays out of the fighting; a killable builder would make a Breach also stop the loser's building | It cannot be targeted; one guild builder in neutral guild materials and the team colour, like the heroes (3.7, 13.4) |
| 7 | Overtime (v2.12): what makes a Keep fall after 10:00 now that the Verdict is gone | Structures take ×2.5 damage at 10:00, +0.5 every minute after (3.2). In the core (v0.5.0): 0–0.2% of matches reach it, so it is a backstop; no tuning needed yet (15.1) |
| 8 | Player powers that command no unit (v2.12): Wrathfall, Crowd Boons, the hero buyout, Edicts and the Armory. Castle Fight has none of them; keep them or cut them for a stricter Castle Fight match | Keep them: they spend gold or Favor and leave all unit behaviour automatic (3.7) |
| 9 | Building HP and armor (v2.12): barracks, workshops, the Sanctum, Mints, the Shrine and the Elite Hall can now be destroyed but have no HP in `balance.json` | Fortified armor; HP scaled from each building's price (towers are the reference). In the core (v0.5.0): Ward 20, 10 HP per gold, Shrine 2,000; HP sets the match length, not the winner (3.8, 15.1) |
| 10 | Content built on Banner Points (v2.12): the High Banner Edict (+1 point every 3rd held tick) and the Banner Bearer contract ("earn 60 or more Banner Points", `contracts.json`) | High Banner: +1 Favor every 3rd held tick. Banner Bearer: hold the Banner for 60 checks (5 minutes), the same count as 60 points. In the data since `balance.json` v0.5.0 (`edicts.json` v0.3.0, `contracts.json` v0.3.0) |
| 11 | The Conclave rule Short Banner ("the Banner wins at 80 points") lost its Banner win in v2.12 | **Early Overtime:** overtime starts at 9:00 (`conclave_rules.json` v0.2.0). It keeps the one rule that changed how matches end. Not yet measured with the other Conclave rules |

**Closed in v2.12 (Youssef):** the price (was #1): $9.50, $5.70 at launch, exactly Steam's 40% launch-discount cap. Castle Fight match rules with a builder, desktop only, 48 px art detail, budget for the art and the game only (0.12).

**Closed in v2.11 (Youssef):** the business model and price (was #1): premium, no microtransactions, $9 with $5 at launch; the alpha has all 4 factions; Guildhall 256 is used with credit to Eric Johnson (0.11). **Decided by Claude at Youssef's request:** Art Bible Appendix B #16 (effects layer) and #18 (pixelfx), both approved with their conditions (0.11).

**Closed in v2.10 (Youssef):** the master palette is guildhall-256 (Art Bible Appendix B #14; 0.10).

**Closed in v2.9 (Youssef):** the art spec of the Art Bible (`docs/art/ART_BIBLE.md` Appendix B): human-sized heroes, canvases sized to real scale, the view-only base area, troop hits as a shader, the team slot (alpha mask to be prototyped), Brimhorn as human war-clans, BLK-NX64 as the only palette, the proposed factions' priority (0.9).

**Closed in v2.6 (Youssef):** flat +10% stat Commons move to Rare: Thick Hide, Blessed Plate, Hardened, Quick Fangs, Bright Hands, Sunstone Ring and Stag Heart (8.2, 8.8; was 17 #2). Brimhorn's harpoons keep Arcane (7.7; was 17 #3). The Legends' +3% home House bonus is removed, since it brought the Legends closer to their target (8.10, 15.4 #11); Borr's Mountain's Wrath goes 75 → 60.

**Closed in v2.5 (Youssef):** keep the Banner win at 100 points; apply the content fix batch (done, 15.6); keep the hero retreat rule. See 0.5.

**Closed in v2.2:** art spec (32/64), realm name (Valewyn), unlock thresholds. See 0.2.

---

## 18. Name reference

### 18.1 Naming rules

1. One or two plain English words, joined. Max 3 syllables per word.
2. No apostrophes, no hyphens, no silent letters, no "ae" or "y" fantasy spellings.
3. Each faction has a word family:

   | Faction | Word family |
   |---|---|
   | Sunmarch | sun, dawn, light |
   | Marrowkin | bone, grave, rot |
   | Goldbanner | coin, contract, company |
   | Brimhorn | ember, horn, iron |

4. Different first syllables across factions and classes, so names do not blur together.
5. **Uniqueness:** web searches found no existing game using these names:
   - Factions: Sunmarch, Marrowkin, Goldbanner, Brimhorn.
   - Classes: Ironwall, Nightfang, Galeblade, Lightmender, Runebinder, Gravecutter, Stormwright.

   Two first choices already existed and were replaced:
   - **Stormsinger** is a D&D prestige class.
   - **Sunwarden** is a class spec in a WoW-based project.

   Checked in v2.2:
   - **Valewyn:** no match found. The closest is "Valeune", a user-made world on fables.gg.
   - **Brightshield:** appears only as a character's surname (Loric Brightshield) in *Spelljammer: Pirates of Realmspace* (1992). It is not a class name, so the risk is low.

   Not yet checked: the roadmap names and the unit names. A web search is not a trademark search. Clear the final names before release.

### 18.2 Old → new names

| Type | v2.0 / v1 name | v2.1 name |
|---|---|---|
| Realm | Aethelgard | Valewyn |
| Faction | Solaris Covenant | Sunmarch |
| Faction | Ossuary Covenant | Marrowkin |
| Faction | Oathsworn Free Companies | Goldbanner Company |
| Faction | Krag'mar Ironbloods | Brimhorn Clans |
| Campaign faction | Star-Forged Exiles | Starfallen |
| Class | Dread-Vanguard | Ironwall |
| Class | Dawn-Templar | Brightshield |
| Class | Night-Stalker | Nightfang |
| Class | Zephyr-Duelist | Galeblade |
| Class | Luminar Confessor | Lightmender |
| Class | Runic Savant | Runebinder |
| Class | Soul-Reaper | Gravecutter |
| Class | Storm-Caller | Stormwright |
| Roadmap classes | Rift-Gauntlet, Crag-Breaker, Dusk-Weaver, Sun-Hierophant, Cinder-Monk, Siege-Taur, Sun-Dragoon, Chrono-Warden, Pit-Grappler, Aether-Artificer, Rime-Reaver, Bone-Strider | Voidfist, Stonebreaker, Shadeweaver, Dawncaller, Ashmonk, Ironhorn, Skylancer, Hourwarden, Pitfighter, Gearmage, Frostguard, Bonerunner |
| Legend | High Justiciar Valerius | Valen the Bright |
| Legend | Gor'thak the Ash-Titan | Borr Ashfist |
| Legend | (new) | Sable, the Pale Queen; Captain Rook |
| Ability | Sky-Wrath | Wrathfall |
| Ability | Captain's Calls (Fall Back, All In, Focus) | Captain's Horns (Retreat Horn, Charge Horn, Focus Horn) |
| Boon | Rally, Second Wind, Iron Resolve | Roaring Cheer, Healing Hymn, Iron Chant |
| Economy | Counting House | Mint |
| Armory | Forged Steel, Tempered Plate, Drill Masters | Keen Edges, Stout Plate, Swift Drills |
| Objective | Supremacy (win) | Breach (exposes the Keep) |
| Objective | Conclave Points | Banner Points |
| Passive | Shieldwall | Dawn Wall |
| Passive | Bone Harvest | Boneyard (+ Rot) |
| Passive | Free Companies, Company Banner | Hired Heroes, Company Colors |
| Passive | Bloodrage | Ember Blood |
| Upgrade | Oath | Veteran Contract |
| Facilities | War-College, Reliquary, Spymaster's Observatory, Apothecary | War School, Relic Vault, Spy Tower, Healer's House |
| Relics | Amulet of the Dawn-Star, Void-Brand, Chrono-Pendulum, Solstice Medallion, Bannerman's Sash, Iron Oath | Dawnstar Locket, Hollow Brand, Swift Hourglass, Sunstone Ring, Banner Sash, Lucky Coin (+6 new) |
| Edicts | Hawkeye Vigil, Forgemaster's Surge, Blood-Tithe Haste, Cagebreaker Focus, Phalanx Extension, Gale-Rider's Pact, Leyline Surge, Aether Barrier, Bastion Ward, Unwalled Decree, Banner Zeal, Crowd Darling | Eagle Eye, Master Smiths, Blood Haste, Gate Crusher, Iron Phalanx, Wind Pact, Wellspring, Moon Shield, Stone Gate, Open Field, High Banner, Crowd Darling |

Unit and building renames per faction are in the section 7 tables. The data file uses the new names as IDs.

---

## 19. Change log

### 19.0 v2.11 → v2.12

| Change | Why |
|---|---|
| The builder: the Architect is a unit, the only one the player controls; it stays in its Keep premises, builds every building and repairs (0.12, 3.7) | Owner decision: Castle Fight's rules |
| No unit commands: Gate Hold and Release, Captain's Horns and the priority rules removed; heroes fight on their own (3.7, 3.10, 8.3, 10) | Owner decision: the builder is the only controllable unit |
| Every unit can destroy every structure in a base, not only siege (3.1, 3.8) | Owner decision |
| The Keep is the only victory condition; the Banner win, Banner Points and the Verdict removed; overtime from 10:00 (3.2, 3.3, 3.5) | Owner decision. Overtime numbers are a default (17 #7) |
| Desktop only at launch; the Steam Deck and gamepad become a port (1.4, 12, 16) | Owner decision |
| Art detail 48 px minimum, 256 px maximum: 24 px per tile, H 30 px, view 960×540 (12.2, 13.2) | Owner decision: detail per pixel, not a zoom |
| Price $9.50, $5.70 at launch; 17 #1 closed (0.12) | Owner decision; exactly Steam's 40% cap |
| Budget covers the art and the game; audio not budgeted (14.3, `docs/BUDGET.md`) | Owner decision |
| New open decisions 17 #6-#10 (builder, overtime, player powers, building HP, content built on Banner Points) | Defaults set where the decisions left a detail open |
| The core plays the v2.12 rules: `balance.json` v0.5.0, `edicts.json` v0.3.0, `contracts.json` v0.3.0, `conclave_rules.json` v0.2.0; Early Overtime replaces Short Banner (17 #11); 52 core tests; section 15 re-measured (0.12) | Faction balance broke on the builder's 5 s one-at-a-time build (15.4 #16); re-tune is open |

### 19.1 v2.10 → v2.11

| Change | Why |
|---|---|
| Milestone 4, the alpha, has all 4 factions instead of 2 (0.11, 16.3) | Owner decision |
| Price: premium, no microtransactions, $9 with $5 at launch (0.11, 17) | Owner decision. Steam caps a launch discount at 40%, so how to reach $5 is still open (17 #1) |
| Guildhall 256 is used with credit to Eric Johnson (0.11, 13.1) | Owner decision; the palette states no licence |
| Effects layer with alpha fades, additive light and particles; sprites stay opaque (0.11, 13.1) | Art Bible Appendix B #16, decided by Claude at the owner's request |
| pixelfx is the offline effects toolkit (0.11, 14.1) | Art Bible Appendix B #18, decided by Claude at the owner's request |

### 19.2 v2.9 → v2.10

| Change | Why |
|---|---|
| Master palette guildhall-256 instead of BLK-NX64; outline #101E39; new team ramps (0.10, 13.1, 13.5) | BLK-NX64 has no neutral grey, so generated art could not be snapped to it |
| Palette files, LUT, reference sheets, art lab and the six golden masters converted (`assets/palettes/palette_migration.json` keeps the colour map) | One palette everywhere |

### 19.3 v2.8 → v2.9

| Change | Why |
|---|---|
| Art Bible adopted as the art standard: `docs/art/ART_BIBLE.md`, `AUDIT.md`, `ASSET_REGISTER.md`, 15 reference sheets, palettes and specs in `assets/`, tools in `tools/art/` (0.9) | Phases 1-2 of the art plan; decisions in Appendix B |
| Heroes human-sized; canvases sized to real scale; Gate spans the path (13.2) | Scale sheets 06-09 |
| Troop hits as a shader; hero and Legend frame counts raised; Elite and structure states (13.3, 13.4) | Coverage of the brief, 22 animations saved on troops |
| Team slot with an alpha-coded mask (13.1, prototype) | No faction palette has to give up colours |
| View-only base area behind the Keep (3.1) | 14 sockets fit beside the path only that way |
| Brimhorn are human (7.5); proposed expansion factions listed as proposals (7.8) | Faction distinctness |
| Milestone 3 is the 7-asset golden sample (16.3) | Tests every scale tier |

### 19.4 v2.7 → v2.8

| Change | Why |
|---|---|
| Final Cut: every 8 s, leap to the lowest-HP enemy within 4 tiles, strike it for 200%, execute it below 15%, a kill resets it (`skills.json` v0.2.3; 8.2) | 15.4 #3: Gravecutter's damage did not reach the back line, so it needed a ×1.75 stat raise |
| Gravecutter's ×1.75 raise removed: level 10 VIT 105, MGT 115 (`heroes.json` v0.2.4) | The kit change carries it (15.6) |
| Reaping Arc: 2 targets at 125% each, execute below 20%. Death's Door: strike 300%, execute below 35% (8.2) | Keep the Ascended pair even (15.4 #12) and Death's Door in its Mythic budget after the new Final Cut |
| Tools: `kit_sweep` rows `gravecutter:v28_*` (seeds 300000+); the older Gravecutter rows restore the v2.7 kit and raise explicitly; the report's kit table explains the new rows | Kit screens; the older rows keep their meaning on the new data |
| Re-run: class test, arena items and calibration, Soul Toll and Reaping Arc in full matches (both seed sets); 15.4 #3 and #12, 15.6 and decision 17 #5 updated | Every test with a Gravecutter in it |

### 19.5 v2.6 → v2.7

| Change | Why |
|---|---|
| Mints use 2 sockets of their own, not build tiles (`balance.json` v0.4.2, `economy.mint.uses_build_tile`; 3.8, 4.2) | 15.4 #5: once the grid filled, a Mint cost a barracks, so economy-first play earned no extra gold |
| Economy-first AI style: upgrades from 1:40 (was 3:20), Sanctum from 2:40 (was 2:00) (`core/architect_ai.gd`; 10). The v2.6 style stays as the test-only `greed_v26` | 15.4 #5: its slow upgrades were the largest single cause |
| Goldbanner Veteran Contracts 90 → 125 gold; Storm Harpooner damage 37 → 36 (7.4, 7.5, 7.7 item 5) | Offset the faction side effects of the Mint change |
| Section 15 re-run on v0.4.2: 15.1, 15.2, 15.3, contracts and the Favor pace (5.2); 15.4 #5 fixed; new 15.4 #14 (Mint Master) | The changes touch every match |
| Mint Master: "Win with both Mints built by 5:15" (`contracts.json` v0.2.1). New post-match stat `second_mint_s` (`core/side.gd`, set in `core/match.gd`); the validator knows its type, rejects a deadline before `economy.mint.unlock_s`, and requires `mints_built >= 2` beside it (`data/README.md`) | 15.4 #14: the old condition was met in 62% of wins; now 32.6% (decision: Youssef) |
| Tools: `econ_ablate` experiment; `economy` variants `mint_tile` and `v26_rules` (v2.6 rows kept in `economy.json` as "v2.6 …"); `tools/econ_diag.py`; match `trace`, AI style arrays, array indexes and `economy.upgrade_unlock_s` in `balance_patches` (`core/README.md`); `tools/report.py` reports the economy tests; `run_all_tests.sh` runs `economy` | Needed for the diagnosis |
| Re-run on v0.4.2, same seeds as before: the Elites table, levels and career, retreat, Crowd Boons, Edicts, match-only items (with Siege Breaker's 4,000 matches and the seed-121000 Ascended rows) and Conclave rules; Legends on 3 new seed sets (125000, 210000, 220000). 15.1, 15.2, 15.4 #4, #10–#12, new #15 (Sunmarch with Elites) and 15.6 updated | Not yet re-run after the economy change, which touches every match. Rook +14.4 is above its target again (15.4 #11) |
| Tools: `experiments.py legends --seed0` (adds "@seedN" rows) and `--only`, both merged into `legends.json`; new same-seed table without Elites (`results/godot_full_10hz.json`, in `run_all_tests.sh`) | Rook on new seeds; separates the Elites' effect from the seed set |
| Captain Rook: WRD Strong instead of MGT Strong (`heroes.json` v0.2.3; 8.10). Legend test re-run (`legends.json`): Rook on seeds 86000, 125000, 210000, 220000 and 3 new sets (230000, 240000, 250000) | 15.4 #11: Rook read +14.4. Pay Day was worth 1–2 points on both the v2.6 and v2.7 rules; the evener AI styles let Rook's stat edge decide more Goldbanner mirrors. Now +9.4 on the 5 seed sets not used for choosing; the other Legends' rows are identical |
| Tools: `legend_kit` rows with `rules` (both AI styles fixed from the seed, on the current or the v2.6 rules); `legend_kit --seed0` adds "@seedN" to row names | The Rook diagnosis (15.4 #11) |
| Elites table at the reference settings, paired with the same seeds without Elites, on two new seed sets: new `experiments.py elites` (`results/experiments/elites.json`; in `run_all_tests.sh` and `report.py`). 7.6, 15.2 and 15.6 updated; 15.4 #15 closed without a data change | 15.4 #15: at 10 Hz and 100 matches per pairing, a 5-point Elite effect was within 2 standard errors of 0. Tested and dropped: Sunmarch Elite units ×1.15 / ×1.30, and both Sunmarch Halls 40 gold cheaper (it held on the seeds it was chosen on, not on new ones) |

### 19.6 v2.5 → v2.6

| Change | Why |
|---|---|
| Thick Hide, Blessed Plate, Hardened, Quick Fangs, Bright Hands, Sunstone Ring and Stag Heart move to Rare; pools allow 5–6 Common and 3–4 Rare (`skills.json` v0.2.2, `heroes.json` v0.2.2, `relics.json` v0.2.1; 8.2, 8.8; validator) | Decision (Youssef): 17 #2 |
| Brimhorn's Arcane harpoons kept (7.7) | Decision (Youssef): 17 #3 |
| Legends: home House bonus removed; Mountain's Wrath 75 → 60 (8.10) | Decision (Youssef), after the test in 15.6 showed it brings the Legends into their target |
| Arena troops frozen at v2.5 stats (`tools/arena_units.json`); core arena rows can carry a unit template | 15.4 #13: faction tuning moved the item benchmark |
| Brittle Keeps replaced by Brittle Gates (`conclave_rules.json` v0.1.1) | 15.4 #6: Keep HP cannot change a winner |
| Gravecutter leap, economy-first play and Breach variants tested; no data change (15.4 #3, #5, #6, #12) | Open balance issues |
| Swift Hourglass in 8.8 corrected to +7% (the data value since v2.5) | Table did not match the data |
| Tools: `balance_patches`, Mint flags, test-only `eco` AI style, `economy` and `breach` experiments, `--seed0` for the match item tests (`core/README.md`) | Needed for the tests above |

### 19.7 v2.4 → v2.5

| Change | Why |
|---|---|
| Fix batch applied: pool skills, Ascended skills, relics, Edicts, temperament prices, contract thresholds, rival levels (0.5) | Request (Youssef): apply the fix batch |
| 6 classes raised (`heroes.json` v0.2.0; 8.1). Lightmender no longer matches its sim stand-in; the validator reports that as a note | Class tests (15.6) |
| Legend bonuses and kits cut (8.10) | Legends were +26 to +38 points (15.5) |
| New [DESIGN] runtime rule: healers keep heal reach (8.3) | Owl Feather pushed Lightmender out of heal range |
| Retreat rule and the Banner win at 100 points kept; open decisions renumbered (17) | Decisions (Youssef) |
| Section 15 updated: v2.5 baseline (15.1, 15.2), known issues (15.4), before and after (15.6). v2.4 results kept in `results/v2.4/` | Re-test of the fix batch |
| Faction matchup fixes (`balance.json` v0.4.1; 7.2–7.5, 7.7); reference baseline at 300 matches per pairing (15.1, 15.2); 15.4 #1 fixed; new open decision 17 #3. `tools/diag.py` runs full hero mode by default and gives each side its default heroes | 15.4 #1: 4 of 6 pairings outside 40–60. Without hero specs, `diag.py --mode full` fell back to the stand-in heroes |
| Tools: `class_sweep`, `kit_sweep`, `legend_sweep`, `legend_kit` experiments; `tools/class_buff.py`; `tools/compare_v24.py`; tuning keys in hero specs (`core/README.md`) | Needed to tune classes and Legends |
| After v2.5: Runebinder kit change (Runic Focus aims at Light enemies, Rune Chain every 4 s, Rune Storm −0.7 s, Rune Ward 3.5 s) and its stat raise removed (`heroes.json`, `skills.json` v0.2.1; 8.2). Runtime rule: marks from the same hero and skill refresh. `tools/diag.py --second` breaks a hero's damage down | Diagnosis in 15.4 #3 |

### 19.8 v2.3 → v2.4

| Change | Why |
|---|---|
| Godot 4.7.2 project at the repository root; deterministic core in `core/`; tests, batch tools, tuning and experiments in `tests/` and `tools/` | Request (Youssef): start the Godot build |
| Section 15 rewritten with Godot core results; new 15.5 content tests | Request (Youssef): test what was not tested |
| Faction troop stats re-tuned (`balance.json` v0.4.0; tables in 7.2–7.5) | The old tuning depended on the Python model's 0.5 s step |
| Victory shares, timeline, Favor and Renown pace updated to Godot core numbers | Measured |
| Hero retreat rule added (8.3); runtime rules documented in `data/README.md` | The Frenzied blunder needs a retreat to cancel; trigger loops needed a rule |
| New open decisions 2–5 (17) | Findings that need Youssef's call |

### 19.9 v2.2 → v2.3

| Change | Why |
|---|---|
| 8 content data files written (`data/`), plus `data/README.md` and `tools/validate_data.py` | Request (Youssef): write the data files |
| Skill picks every 4 levels (7 picks), not every 3 (10 picks) | 10 picks from a pool of 10 gave every hero of a class the same skills |
| Renown from Favor: 1 per 12 Favor earned, not 1:1 for unspent Favor | The old rule rewarded hoarding Favor and was about 3× too fast |
| HST formula: 100 is neutral | The old formula gave 25% cooldown reduction at the baseline |
| Stormwright passive: Charged Air replaces Mana Guard | No mana system exists |
| Nightfang passive Unseen: structures target it last | The old effect did nothing on a ranged hero |
| Role buyout minimums for all 4 roles; baselines named by class | The sim "Striker" was Nightfang, a Skirmisher |
| Healing Hymn and Iron Chant: 45 s cooldown, require the Shrine; dodge cap 30% | Missing values, now set in `balance.json` |
| Sable's Grave Call raises Bonelings beside her; Pay Day wording | Matches the data |
| Mythic offer statement corrected | Each pool has 1 Mythic; pity shows it by pick 5 |
| Galeblade HST 115 → 105 | Keeps listed cooldowns true at level 10 |
| No match-rule or faction changes | Section 15 results still apply (`balance.json` v0.3.1 gives the same sim results as v0.3.0) |

### 19.10 v2.1 → v2.2

| Change | Why |
|---|---|
| Art spec fixed at 32/64; HD option dropped | Decision (Youssef) |
| Realm name Valewyn confirmed; name check added for Valewyn and Brightshield | Decision (Youssef) |
| Unlock thresholds confirmed (200 / 500 Renown; 3 / 8 wins) | Decision (Youssef) |
| No rule or number changes | Balance results in section 15 still apply |

### 19.11 v2.0 → v2.1

| Change | Why |
|---|---|
| Supremacy win → **Breach** (Keep loses Ward, takes ×2.5) | Decision 1. Keep kills rose from 2.5% to 72%. |
| Keep HP 6,000 → 4,500 | So Breach can finish a Keep in time |
| Banner win 80 → **100**, plus a +15% damage bonus for the holder | Decision 4. The bonus and the earlier Final Charge cut Verdicts from 22% to 9%. |
| Final Charge moved to 7:30 and 8:45 | Fewer stalemates |
| All factions open; heroes, Elites, and Legends unlock | Decision 2 |
| 8 Elite units, Elite Hall socket | Decision 2; sidegrades on the Tier 2 budget |
| PC and Steam Deck section; 640×360 logical view; 32/64 sprites | Decision 3 |
| Every name changed | Decision 5 |
| Rot, Rotbelly burst 40, Brimhorn cleave and Quake damage, Ghost Archer Arcane, Sunmarch heals −30% | Measured matchup fixes (7.7) |

### 19.12 v1 → v2.0 (summary)

| Change | Why |
|---|---|
| 10:00 hard cap, phases, rebuilt economy | Matches had no length limit |
| Click-to-build Architect | Removed the walking avatar and Blink |
| Favor and the Armory replaced Aether-Timber | Fewer resources |
| Free hero return plus income-scaled buyout | Replaced the flat respawn fee |
| Gate rules, Home Ground, Muster Bell, frontage, Supply, unit cap | Stopped snowballs found in the simulation |
| Original attack and armor names, moderate multipliers, no Divine armor | Removed the Warcraft III naming and the hard counters |
| 4 launch factions + roadmap; 8 classes | Scope |
| Levels 1–30; 8 rebalanced temperaments | Simpler, with no trap choices |
| Rare Mythic skills; edicts with real trade-offs | Fixed the v1 numbers |
| PvE first | Multiplayer comes later |

---

## Appendix: sources

**Platform and players:**
- [Steamworks: Steam Deck compatibility](https://partner.steamgames.com/doc/steamdeck/compat)
- [Blendo Games: planning for Deck verification](https://blendogames.com/news/post/2026-02-19-steamdeckverification/)
- [Guru3D: Steam survey, June 2026](https://www.guru3d.com/story/steam-june-survey-16gb-ram-gains-ground-as-32gb-adoption-slows/)
- [Budgetloadout: average gaming PC specs 2026](https://budgetloadout.com/?p=9632)
- [Godot forum: fullscreen scaling](https://forum.godotengine.org/t/how-to-get-scaling-to-work-properly-in-fullscreen/72894/5)
- [itch.io: 640×360 pixel art base](https://itch.io/post/15960844)

**Name checks:**
- [D&D Beyond: Stormsinger](https://www.dndbeyond.com/classes/2240467-arcane-tradition-stormsinger)
- [EN World: Frostburn Stormsinger](https://www.enworld.org/threads/magical-aptitude-case-closed.106652/)
- [Conquest of Azeroth: Sun Cleric (Sunwarden)](https://conquest-of-azeroth.wiki/es/classes/sun-cleric/)
- [fables.gg: Valeune](https://fables.gg/worlds/valeune-qgfl0wlegoev/lore/valeune-core-world-summary)
- [VideoGameGeek: Loric Brightshield](https://videogamegeek.com/videogamecharacter/27031/loric-brightshield)

**Art tools:**
- [PixelLab: Animate with text (Pro)](https://www.pixellab.ai/docs/tools/animate-with-text-pro)
- [PixelLab: skeleton animation](https://www.pixellab.ai/docs/tools/skeleton-animation)
- [SpriteCook vs PixelLab (vendor)](https://www.spritecook.ai/compare/pixellab)
- [Ludo: pixel art generator comparison](https://ludo.ai/compare/best-ai-pixel-art-generators)
- [Sprite AI: generator test](https://www.sprite-ai.art/blog/best-pixel-art-generators-2026)
- [Cinevva: AI pixel art generators guide](https://app.cinevva.com/guides/ai-pixel-art-generators)
