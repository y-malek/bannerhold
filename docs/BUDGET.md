# Bannerhold: budget and Steam revenue estimate

**Date:** 2026-11-01. **Scope (GDD v2.12, Youssef):** the art and the game only, for a desktop release. Not budgeted: audio, the Steam Deck port, a trailer, marketing, and your Claude Pro plan (you already pay it). Prices were checked on this date where a source is linked; EGP at about 52 EGP per USD (September 2026 reference rate), except the two plans you priced in EGP yourself.

## Summary

| | Lean | Recommended | Comfortable |
|---|---:|---:|---:|
| Cash to launch | **$219** (about 11,400 EGP) | **$907** (about 47,200 EGP) | **$2,917** (about 151,700 EGP) |
| Sales to earn it back at $5.70 | about 75 | about 305 | about 980 |

**PixelLab covers every asset the game needs for $72-99.** The whole launch set (characters and animations, every building state, tiles, props, VFX, item and skill icons, portraits, the UI kit and backgrounds) is about 4,300 generations, about 10,800 with retries. The $99-a-year Apprentice plan gives 24,000 (2.2× the need); paid monthly it is 6 months at $12. The rest of the budget is the Steam fee, the store capsule art and optional help.

## 1. What PixelLab has to make

`python tools/art/estimate_pixellab.py` counts the assets from `art_specs.json` and `data/`, at 24 px per tile (the 48 px minimum, GDD v2.12), with PixelLab's cost rules of 2026-11-01 and the GDD's ×2.5 for retries. The shared assets come from `art_specs.json` `shared_assets`. Every asset's brief (tool, generation size, palette, colour budget, style reference, prompt and cost per step) is `docs/art/PIXELLAB_PLAN.md`; its total, 4,298 before retries, is a little under this estimate because it prices each master at its generation size, not the spec canvas.

| Group | What | Before retries | With retries |
|---|---|---:|---:|
| Characters and animations | 34 troops, siege and Elites (151 animations), 8 hero classes (64), 4 Legends (36), the builder (3) | 650 | 1,625 |
| Buildings | 63 structures with 285 states (a destroyed state on every one, GDD v2.12) and 114 loops (idle, spawn, attack) | 1,655 | 4,138 |
| Environment | 11 ground tilesets, 35 props (with the plot fences, fountain, statues and stands), 8 animated props, 6 decals, 6 backgrounds (menu, season map, victory, defeat, loading, codex) | 528 | 1,320 |
| Effects | 33 VFX families, 5 hit sparks, 8 match-wide effects (`vfx_workbench`, free for subscribers); 17 projectiles and 12 damage overlays (claude-pxl, free) | 0 | 0 |
| Icons and items | 197 drawn icons: 116 skills, 12 relics, 12 Edicts, 8 temperaments, 16 contracts, 12 Conclave rules, Armory, Boons, Wrathfall, facilities, career nodes. 28 small icons in claude-pxl (free); 110 unit and building icons cut from their sprites (free) | 985 | 2,463 |
| Portraits and UI | 47 portraits and crests (classes, Legends, rivals, sponsors, factions), 20 UI-kit sheets (frames, buttons, bars, panels, radial menu, cursors) | 482 | 1,205 |
| **Total** | | **4,300** | **10,750** |

| PixelLab plan | Generations a month | Months for the whole game | Yearly plan |
|---|---:|---:|---|
| Apprentice, $12 a month (about 625 EGP) | 2,000 | 6 ($72) | $99 (about 5,150 EGP): 24,000, **2.2× the need** |
| Artisan, $24 | 5,000 | 3 ($72) | $220: 60,000, 5.6× |
| Architect, $50 | 10,000 | 2 ($100) | $500: 120,000, 11× |

- **The hand pass sets the pace, not the generator.** Cleaning 1,640 character frames and 285 building states at 24 px per tile takes months, so a monthly plan you can pause, or the yearly Apprentice, fits better than a big plan for one month.
- **VFX are free only while you subscribe** (`vfx_workbench`); pixelfx stays free either way. Made with PixelLab's paid animation tools instead, the effects would add about 1,600 generations with retries.
- **Unused generations do not roll over.** Generate in batches that pass review (Art Bible 21.6).
- **The cheapest place to save:** structure states are 38 % of the total. Shared damage overlays drawn in claude-pxl, instead of one PixelLab edit per state, would remove most of them.
- Commercial use in a paid Steam game is allowed; outputs may not train a competing model.

## 2. All costs (art and game)

| Item | Lean | Recommended | Comfortable | Notes |
|---|---:|---:|---:|---|
| PixelLab | $99 | $149 | $220 | Apprentice yearly; + one Architect month for a push; or Artisan yearly |
| ChatGPT Plus (reference images, section 3) | $0 | $38 (2 × 999 EGP) | $77 (4 × 999 EGP) | Only during the concept months; the free tier for one design at a time |
| Aseprite | $20 | $20 | $20 | The hand pass. Free if you build it from source; LibreSprite and Pixelorama are free |
| claude-pxl, pixelfx, Godot, OFL pixel fonts | $0 | $0 | $0 | MIT or open licences |
| Steam Direct fee | $100 | $100 | $100 | Per game; Valve pays it back once the game earns $1,000 adjusted gross |
| Store capsule art | $0 | $600 | $1,000 | Self-made from PixelLab art, or a pixel-art capsule artist ($300-1,500) |
| Freelance hand pass | $0 | $0 | $1,500 | A pixel artist cleans the heroes, Legends and Keeps |
| **Total** | **$219** | **$907** | **$2,917** | |

## 3. ChatGPT Plus (999 EGP) or the X plan (1,800 EGP), beside Claude Pro

What the game needs from a second AI plan is narrow: concept references for the first master of each faction and building family, and ideas for the store capsule (Art Bible Appendix B #24). Claude Pro already covers the code, the documents and the planning; PixelLab makes the art that ships.

| | ChatGPT Plus, 999 EGP a month | X plan, 1,800 EGP a month |
|---|---|---|
| What it is | GPT Image, ChatGPT, Codex (a coding agent) | Taken here as X Premium+ with Grok (I could not confirm a plan called "unified"): Grok, Grok Imagine images and short videos, X Premium perks |
| Concept references | Strong: it follows detailed design prompts and edits an image you upload, such as a PixelLab master turned into costume variants. Your three concept sheets came from it | Grok Imagine is built for fast images and short videos; less suited to precise, one-design-at-a-time references |
| Helps the code | Codex is a second coding agent when Claude Pro's limits run out | No coding agent comparable to Claude Code or Codex |
| What the rest buys | Little else for this game | Video and X reach, which serve marketing, and marketing is not in this budget |
| Cost for 2 concept months | 1,998 EGP | 3,600 EGP |

**Recommendation: ChatGPT Plus, only for the concept months (1-2), then cancel.** It is the cheaper of the two and the better fit for references, and Codex is a useful backup coder. The X plan costs 1.8× for features the art pipeline does not use. If OpenAI's Go plan is offered in Egypt it may be enough for one design at a time; the free tier also works at a slow pace. Neither replaces PixelLab: if you can afford only one subscription, it is PixelLab (about 625 EGP a month).

## 4. Price: $9.50, $5.70 at launch

- **$5.70 is $9.50 minus 40 %, exactly Steam's cap** for a launch discount (7-14 days, set up before release). This closes GDD 17 #1.
- After the launch discount ends, no discount for 30 days; the first seasonal sale must go deeper than 40 % to look like news.
- Steamworks takes a USD base price and suggests regional prices from it. Check that $9.50 is accepted when you enter it; the nearest alternatives are $9.49 → $5.69 and $9.99 → $5.99.

### What you receive per copy

Steam keeps 30 % (up to $10M). Before that, regional prices, VAT included in many prices, and refunds take their share. Planning factor: **you receive about 52 % of the USD list price** (0.80 regional and tax × 0.93 after refunds × 0.70 after Steam's share).

| Price | You receive |
|---|---:|
| $9.50 (full) | about $4.95 |
| $5.70 (launch, −40 %) | about $2.97 |
| $4.75 (a later −50 % sale) | about $2.47 |
| First-year mix: 40 % at launch, 30 % full, 30 % at −50 % | **about $3.41** |

Valve may withhold US tax on your payments; the Steamworks tax interview applies the rate of your country's tax treaty with the US (Egypt has one). Your own income tax comes after that.

### Scenarios (first year, at about $3.41 a copy)

| Copies | You receive | Wishlists needed at launch (about 10 % buy in week 1) |
|---:|---:|---|
| 500 | about $1,700 | about 5,000 for 500 in week 1 |
| 2,000 | about $6,800 | about 20,000 for 2,000 in week 1 |
| 7,500 | about $25,600 | |
| 25,000 | about $85,300 | |

The 10 % is GameDiscoverCo's median first-week conversion for 2024-2025 Steam releases, and it is lower for games above $10. Results spread very widely, so spend the lean or recommended budget before launch and let sales pay for the rest.

## 5. Risks that move these numbers

| Risk | Effect | What to do |
|---|---|---|
| AI disclosure on the store page | Pre-generated AI content (PixelLab sprites, any GPT-made art) must be declared in the Steamworks content survey and shows on the store page; a share of players avoids such games | Declare it, and say what is hand-made (the hand pass, the design, the code); keep the capsule hand-finished |
| Hand pass time | 2.25× more pixels per asset at 24 px per tile | Pace PixelLab to the hand pass; generate in batches that pass review (Art Bible 21.6) |
| PixelLab prices or limits change | The estimate uses the cost bands of 2026-11-01 | Re-run `tools/art/estimate_pixellab.py` after any change, and before buying a yearly plan |
| Palette credit | Guildhall 256 states no licence | Credit Eric Johnson and ask his permission before release (GDD v2.11) |
| Copyright in AI output | Pure AI output may not be protected by copyright in some countries; the human edits are | Keep the PixelLab outputs and your cleaned versions (`source/` already does) |

## Sources

- PixelLab plans, costs and terms: PixelLab's help agent (`search_help`), 2026-11-01; [pixellab.ai](https://pixellab.ai)
- Steam launch discount cap, cooldowns: [Steamworks: Discounting](https://partner.steamgames.com/doc/marketing/discounts), [Steamworks: Seasonal sales](https://partner.steamgames.com/doc/marketing/discounts/seasonalsales)
- ChatGPT plans: [CometAPI: ChatGPT pricing 2026](https://www.cometapi.com/chatgpt-pricing-2026-free-vs-go-vs-plus-vs-pro/); Egypt price and the EGP rate: [GlobalGPT: ChatGPT Plus in Egypt](https://www.glbgpt.com/hub/chatgpt-plus-subscription-price-in-egypt-2026-guide/) (check the app store before paying)
- Grok and X plans: [Krater: Grok pricing 2026](https://krater.ai/blog/grok-pricing), [tech.co: Grok pricing](https://tech.co/news/grok-ai-pricing)
- Wishlist conversion: [GameDiscoverCo: The State of Steam Wishlist Conversions (2024-2025)](https://gamedevreports.substack.com/p/gamediscoverco-the-state-of-steam)
- Steam AI disclosure: [VGC: Valve rewrote Steam's AI disclosure rules](https://videogameschronicle.com/news/valve-has-significantly-rewritten-steams-rules-for-how-developers-much-disclose-ai-use)
