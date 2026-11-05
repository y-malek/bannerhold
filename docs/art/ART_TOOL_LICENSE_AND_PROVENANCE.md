# Bannerhold art tools: licences and provenance

**Date:** 2026-11-04. **Status:** record for Gate 1. It lists every outside tool evaluated, its licence, what that licence does and does not cover, and how generated art must be traced. The evaluation itself is [ART_PIPELINE_TOOL_EVALUATION.md](ART_PIPELINE_TOOL_EVALUATION.md). This is not legal advice; the owner reads each provider's terms before a paid or commercial use.

## 1. The rule

A tool's code licence says how the **code** may be used. It does not decide who owns, or how you may use, an **image the tool helped make**. That depends on (a) the licence of any art the tool feeds in (LPC sheets, references), and (b) the terms of the image or video **provider** that drew it. All three are recorded per asset.

## 2. Tools evaluated

None of these is installed in the Bannerhold tree or shipped with the game. All were cloned into the session scratchpad and run in their own virtual environments.

| Tool | Pinned commit | Release | Code licence | Ships in the game? | Notes |
|---|---|---|---|---|---|
| Universal LPC Spritesheet Character Generator | `86160e7507d6841259cff624a51a63c1d4847ee3` | none | GPL-3.0 | No | The **art** has per-file licences (section 3) |
| Agent Sprite Forge | `5324342fdfab72430f4e9604f3fe427009f8596d` | v0.4.0 | MIT (© 2026 0x0funky) | No | Output terms follow the provider used |
| sprite-gen | `4f5ccd55c7cf06685a41f954acc1e476b7772ece` | v3.15.0 | Apache-2.0 (© 2026 Alex Kim) | No | NOTICE credits MIT ports from perfectpixel-studio (Andrew Kim) and a hatch-pet inspiration; keep NOTICE if any code is copied |
| LDtk | `2b7b5512f2f88fa281cb6492debbb26ead7838d4` | v1.5.3 | MIT | No (editor) | |
| LDtk importer for Godot 4 (heygleeson) | `0ecab8d1cc6531801b487157848059c3b8971aa0` | 2.0.1 | MIT | Only if adopted (editor plugin, `addons/`); keep its LICENSE | Not adopted |
| Sprite Fusion Pixel Snapper | `02f9315d73d3219274d17767b36d9a231a6b1f4b` | v1.0.0 | MIT (© 2025 Hugo Duprez) | No | |
| pixelfx (already approved, Bible 21.1) | `a841596` | – | MIT (Hugo Duprez, Hollow Crown) | No (dev tool) | Gallery font excluded (AUDIT R13) |
| PixelLab (already in use) | MCP service | – | Service terms | Its outputs do | Commercial use allowed; no training of a competing model (Bible 21.1) |

Python packages installed in the evaluation environments only: numpy 2.5.4, Pillow 13.0.0 and 12.3.0, scipy 1.18.1 (BSD/MIT-CMU style licences). None is added to Bannerhold.

## 3. LPC art licences

From `CREDITS.csv` at the pinned commit (13,915 files):

| Licence options on the file | Files | Usable in a commercial Steam build? |
|---|---:|---|
| CC0 offered | 1,011 | Yes, no attribution required (credit anyway) |
| OGA-BY offered (usually with CC-BY-SA and GPL as alternatives) | 10,617 | Yes under OGA-BY 3.0: attribution required, DRM allowed |
| Only CC-BY-SA, CC-BY and/or GPL | 2,287 | **Not without legal review.** CC-BY-SA forbids technical protection measures (Steam is DRM) and is share-alike; GPL is share-alike |

How to read a row with several licences: the LPC README presents them as the licences the file is available under; when a sheet combines several authors' work, every part's terms apply. **Check each selected file's source page on OpenGameArt before use.**

**Bannerhold rule (proposed):** LPC art does not enter the build. If an LPC sheet is ever used as a pose or layer-order reference, use CC0 or OGA-BY files only, save the generator's credits export next to the reference (`docs/art/references/lpc/<date>/credits.csv`), and record it in the asset's manifest. An LPC image is never an image-to-image input to a generator.

## 4. Provider terms for generated images (to re-read before paid use)

| Provider | Route | What its terms say (summary; read the current text) |
|---|---|---|
| PixelLab | MCP, in use | Commercial use allowed; outputs may not train a competing model (its help agent, 2026-10-31) |
| OpenAI (GPT Image) | ASF, sprite-gen, Codex CLI | The user owns the output, subject to the usage policies |
| xAI (Grok Imagine image and video) | ASF, sprite-gen | Read the xAI terms for output ownership and commercial use |
| Google Gemini, BytePlus, fal.ai (and the models fal hosts) | ASF | Each model's own terms; fal resells several vendors |
| Anthropic API | sprite-gen `pixel-draw` | Commercial terms of the API account (not Claude Pro) |

Steam requires a disclosure of AI-generated content in the store questionnaire; the Bible already plans it (Appendix B #24).

## 5. Credentials

- No key or token is in the repository, the evaluation folders or this document. The PixelLab token stays in the user's Claude config (local scope), as before.
- No API keys were set for this evaluation; ASF's doctor reported every key as not configured, and it never prints values.
- A future paid run sets the key in the shell for that run only, never in a file under the repository, and uses the tool's spending caps (`--budget-usd`, `--max-calls`, `FORGE_MAX_PAID_REQUESTS`).

## 6. Provenance for every generated asset

Each asset's `manifest.json` (`manifest_schema.json`) already records the PixelLab IDs and the prompt file. For any outside tool or provider, it should also record (schema change proposed for Gate 3):

| Field | Example |
|---|---|
| `generator.tool` | `pixellab`, `agent-sprite-forge`, `sprite-gen`, `pixel-snapper`, `hand` |
| `generator.tool_version` | `v0.4.0` / commit `5324342` |
| `generator.route` | `pixellab:create_image_pro_flash`, `xai:grok-imagine-video-1.5`, `openai:gpt-image-2` |
| `generator.provider_terms_checked` | date the owner read the terms |
| `inputs[]` | each reference image with its path, sha256 and licence (`owner concept`, `PixelLab master`, `LPC OGA-BY 3.0 + credits.csv`) |
| `post[]` | each processing step in order with its tool and commit (`pixel-snapper 02f9315 --palette …`, `import_pixellab.py`) |
| `cost` | generations or USD spent, from the tool's ledger |

Originals are never overwritten: raw provider output stays in the asset's `source/`, each processed version beside it under its own name, and only `check_sprites.py`-passing frames go to the strips next to the manifest.

## 7. Evidence kept in the repository

`docs/art/proposals/pipeline-eval-2026-11/`: the ASF doctor report (local paths removed), the Godot export probe (input manifest, exported `.tres`, `.tscn` and atlas, `probe.gd`, the capture), and the grid-recovery test (truth sprite, outputs, scripts). All inputs are Bannerhold's own stand-in art; no outside art is included.
