# Bannerhold

A 2D pixel-art lane-siege game for desktop PC (a Steam Deck port comes later), built in Godot 4.7.2. You are the Architect of a mercenary guild, played by Castle Fight's rules: your builder, the only unit you control, builds barracks and towers inside your base; troops and heroes fight on their own; you win by breaking the enemy Keep. A PvE guild career wraps the matches.

**Status:** design document v2.12 (Castle Fight match rules with a builder, desktop only, art at 24 px per tile; the simulation plays them, `balance.json` v0.5.0), data files, a deterministic match simulation, and the Art Bible with palettes, art specs, reference sheets and seven golden master stills (no animations or game view yet).

## Start here

| File | What it is |
|---|---|
| `GDD_Bannerhold.md` | The game design document. Section 0 lists every decision and change. |
| `data/` | Every number and every skill, relic, Edict, contract and career rule. `data/README.md` explains the format. |
| `core/` | The match simulation (GDScript). `core/README.md` explains the rules it follows. |
| `results/TEST_REPORT.md` | Every balance and content test, with numbers. |
| `docs/art/ART_BIBLE.md` | The art standard: palette, scale, animation, VFX, buildings, UI, pipeline. `docs/art/ASSET_REGISTER.md` tracks every asset; `docs/art/PIXELLAB_PLAN.md` is each asset's PixelLab brief (size, palette, prompt, cost). |
| `docs/BUDGET.md` | Cost to launch, PixelLab generations, Steam price and revenue estimate. |

## Requirements

- Godot **4.7.2** (standard build, not .NET): <https://github.com/godotengine/godot/releases/tag/4.7.2-stable>
- Python 3.10 or newer (only for the batch tools)
- Put `godot` on your PATH, or set `GODOT=/path/to/godot` for the Python tools and `tools/run_all_tests.sh`. On Windows, point it at the `_console.exe` build so output and exit codes reach the terminal; `tools/batch.py` starts the engine exe next to it instead (`Godot_v4.7.2-stable_win64.exe`), because only that process can be opted out of power throttling (see `core/README.md`, Speed). `PYTHON` overrides the Python command in `run_all_tests.sh` (default `python3`, else `python`).

## Open in Godot

Open Godot, choose **Import**, and select `project.godot` in this folder. There is no main scene yet; the simulation runs headless.

## Run

```bash
godot --headless --path . --script res://tests/run_tests.gd                         # 52 core tests
godot --headless --path . --script res://tools/sim_batch.gd -- --one sunmarch marrowkin 3
python3 tools/validate_data.py                                                      # check the data files
python3 tools/batch.py table --runs 20 --tick 100 --mode full                       # a small balance table
tools/run_all_tests.sh                                                              # every test (about 3.5 h on 4 cores)
```

On Windows, run the shell script from Git Bash, or run its lines one by one.

GitHub Actions (`.github/workflows/checks.yml`) runs the quick checks on every pull request and every push to `main`: the data validator, the script check and the 52 core tests, on Linux with Godot 4.7.2 (about a minute). A Windows job runs the validator and core tests there too, plus a small batch through `tools/batch.py`, a rebuild of `results/TEST_REPORT.md` (it must not change) and a dry run of `tools/run_all_tests.sh` with a stub for Python and Godot. Neither job runs the balance experiments.

## Folders

| Folder | Contents |
|---|---|
| `core/` | Deterministic simulation: fixed tick, integer math, seeded random, logged commands, checksums |
| `data/` | JSON data (source of truth for numbers) |
| `tests/` | Godot tests |
| `tools/` | Batch runner, tuning, experiments, report and data validator |
| `results/` | Result summaries cited by the GDD (`results/v2.4/` holds the results before the v2.5 fixes, `results/v2.11/` the last ones on the v2.11 match rules) |
| `sim/` | The first Python lane model (history; Godot ignores it) |
| `assets/` | Palettes (`palettes/`), art specs and the manifest schema (`manifests/`); game art goes here by faction and unit |
| `docs/art/` | Art Bible, art audit, asset register and reference sheets (Godot ignores `docs/`) |
| `tools/art/` | Art checks and builders; they need Pillow (`pip install pillow`) and are not part of CI |
| `view/` | Rendering. Only the team shader so far (`view/shaders/team_slot.gdshader`) |
