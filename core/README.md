# Bannerhold deterministic core

The match simulation, with the GDD v2.12 (Castle Fight) rules. It is plain GDScript (RefCounted objects, no nodes), so it runs the same in the game, in headless batch runs, and in tests. Rendering (`view/`, first milestone: the match viewer, see `view/README.md`) and the UI read its state and never change it.

## Rules (GDD section 11)

- **Fixed tick:** 20 ticks per second in the game (`tick_ms` 50). Every time is in milliseconds, so the tick rate is a setting.
- **Fixed-point integers:** distances, HP, damage, gold, Favor and Supply are ints × 1000. Multipliers are per-mille (1000 = ×1.0). Floats appear only when a match is set up (hero stats from the JSON files).
- **One seeded generator:** `rng.gd` (xoshiro128**, 32-bit math). The AI has its own generator, so replays do not need the AI.
- **Commands only:** every Architect action goes through `match.command()` and is logged as `[tick, side, type, arg]`.
- **Checksums:** `match.checksum()` every simulated second. `tests/run_tests.gd` replays a logged match with the AI off and compares every checksum.
- **No physics, no signals, no global random calls** in gameplay code.

## Files

| File | Contents |
|---|---|
| `defs.gd` | Loads `data/*.json`, applies Conclave rule patches, compiles `balance.json` to fixed point |
| `rng.gd` | Gameplay random generator |
| `unit.gd` | One unit, hero, tower, Gate, Keep or building (plain data) |
| `side.gd` | One side: economy, sockets and buildings, the builder, units, heroes, stats for contracts |
| `match.gd` | Match flow, commands, the builder, buildings, economy, spawning, combat and targeting, Banner, Breach, overtime, checksums, arena mode |
| `architect_ai.gd` | Opponent AI (GDD section 10); issues commands |
| `heroes.gd` | Edicts, hero deployment, skill/effect runtime, temperaments, relics, retreat |
| `hero_state.gd` | Builds one hero from `heroes.json`, `skills.json`, `temperaments.json`, `relics.json` |

## Hero modes

- `standin`: the 3 simulation heroes in `balance.json` (`heroes.types`), as in `sim/lane_sim.py`.
- `full`: heroes built from the content files. A spec is `{class | legend, level, skills, ascended, temperament, relics, affinities}`. This is the game mode.
- Tuning keys in a spec (used only by `tools/experiments.py`): `hp_mult`, `dmg_mult` (scale VIT and MGT), `legend_birth`, `legend_home`, `legend_affinities`, `legend_temperament` (override a Legend's bonuses and traits), `patches` (a list of `modify_skill`-style edits to the hero's own skills).
- Tuning keys in a match setup (used only by the tools):
  - `balance_patches`: a list of patches to `balance.json` in the Conclave rule format (`{"path", "set" | "add" | "mult"}`), applied after the rules. A path part that names an array element is its index (`factions.goldbanner.lines.0.oath.cost`). `economy.upgrade_unlock_s` (no Tier 2 upgrade or Contract before this time; 0 when absent) exists only for these patches.
  - `ai_styles`: an entry may be a style array in the `STYLES` layout of `architect_ai.gd` instead of a style name.
  - `trace`: the result also holds `builds` (every command that succeeded, `[t, side, type, arg]`) and `snaps` (each side every 10 s: gold, troops, buildings, Gate and Keep HP; see `_snap` in `match.gd`). `tools/econ_diag.py` reads them.
- Arena mode (`arena` in the setup): each unit row is `[faction, unit, count, x]`, or `[template, name, count, x]` with a raw unit template. The item benchmark uses frozen templates from `tools/arena_units.json`, so faction tuning does not move it.

Rules that exist only in full mode [DESIGN]:
- **Hero retreat:** below 25% HP a hero falls back behind its front line for up to 10 s, regains 3% max HP per second after 2 s without being hit, and returns at 50% HP.
- **Stun repeat:** a unit stunned again within 10 s is stunned for half as long.
- **No trigger chains:** an effect started by an event trigger (on hit, on kill, on heal, …) does not start other event triggers. "Survive a killing blow" is the exception.
- **Damage over time** from the same source and kind refreshes instead of stacking. So does a **mark** from the same hero and skill.
- **Healers keep heal reach:** a healing hero engages only within its heal range, so the front line stays in reach.

## The v2.12 match rules (GDD 3.1–3.8)

- **Victory:** only a destroyed Keep. From `match.overtime.start_s` (10:00) structures take ×2.5 damage, +0.5 at each full minute after. `match.sim_stop_s` (30:00) is a safety stop for the simulation (`reason` `"stopped"`, winner −1); it is not a rule.
- **The builder:** one per side, not a unit (it is in `SideState`, not in `units`): untargetable, cannot attack. It starts on the path at `builder.start_x` and never leaves the premises (local x `premises[0]` to `premises[1]`). Jobs run one at a time, oldest first: walk (octile path, `builder.speed`) until within `builder.reach` of the footprint, then build for `build_s`, or repair (`economy.repair`) until full HP, out of gold or destroyed.
- **Buildings:** a build command pays at once and reserves the socket (a site: no HP, income or spawns). The finished building is a `BUILDING` unit (towers stay `TOWER`) at its socket: x along the lane, y off the path, `half` its footprint. HP = gold invested × `hp_per_gold` (an upgrade adds its price); the Shrine has `shrine_hp`. A barracks' first spawn comes half an interval after it is finished (timers still wait for the Muster). A destroyed building stops spawning and paying and frees its socket.
- **Targeting:** units fight units first (along the lane, as before), then the nearest enemy structure in reach; reach to a building is the octile distance to its footprint. Siege takes a structure first. Inside the enemy premises (past the enemy Gate line) a unit with nothing in reach walks to the nearer of the nearest enemy unit and the nearest structure, leaving the path for a building (siege: always the structure). Inside either premises an enemy unit behind a unit turns it back. Elsewhere units march along the path. `y` matters only for reaching buildings: unit-to-unit distances, skills, auras, towers and the Keep still measure along the lane.
- **Banner:** every 5 s, the holder gets Favor and +15% damage and its `banner_checks` stat counts up; no points.

## Commands

| Type | Argument | Notes |
|---|---|---|
| `barracks` | line, or `[line, socket]` | Order a Tier 1 barracks (first free build tile if no socket is given) |
| `upgrade` | socket | Tier 2 upgrade or Goldbanner Contract on a finished barracks (no builder needed) |
| `workshop`, `sanctum`, `mint`, `tower` | – or socket / slot | Order the building (Mints use the Mint sockets unless `economy.mint.uses_build_tile`) |
| `elite`, `shrine` | – | Order the Elite Hall (its own socket) or the Shrine (100 Favor, paid at the order) |
| `repair` | structure key | `keep`, `gate`, `tower:<slot>`, `socket:<i>`, `mint:<i>`, `shrine`, `elite` |
| `move` | `[x, y]` local milli-tiles | Walk the builder there (clamped to the premises) |
| `armory` | track | Buy the next Armory level |
| `buyout` | hero slot | Return a fallen hero now |
| `boon` | name | Crowd Boon |
| `wrathfall` | x (milli-tiles) | Once per match |

Build, repair and move orders join the builder's queue; there is no unqueued (replace) order or cancel yet. Not built yet: Sell, Sync. Removed in v2.12: `hold` (Gate Hold), Captain's Horns, priority rules.

## Running

```bash
godot --headless --path . --script res://tests/run_tests.gd                # core tests
godot --headless --path . --script res://tools/sim_batch.gd -- --one sunmarch marrowkin 3
python3 tools/batch.py table --runs 100 --tick 100 --mode full --json results/x.json
python3 tools/batch.py compare results/x.json results/y.json
python3 tools/diag.py marrowkin goldbanner --runs 40 --tick 100             # damage per unit type
python3 tools/diag.py --second runebinder --runs 400 --tick 100          # one class's damage by target, overkill, kills
python3 tools/autotune.py --rounds 6 --runs 60 --tick 100 --mode full       # faction power tuning
python3 tools/experiments.py <arena|classes|class_sweep|kit_sweep|levels|retreat|edicts|boons|legends|legend_sweep|match_items|match_items2|conclave|baseline|elites|contracts|career|economy|econ_ablate|breach>
python3 tools/experiments.py elites --tick 50 --runs 300 --seed0 600000   # Elites table vs the same seeds without Elites, paired
python3 tools/econ_diag.py --pair rush,greed --n 100                         # two AI styles: build times, gold, troops
python3 tools/class_buff.py                                                  # class stat changes from class_sweep
```

`tools/batch.py` runs one Godot process per CPU core. Balance sweeps run at 10 Hz (`--tick 100`): results at 10 Hz and 20 Hz agree within sampling noise (`results/godot_base_10hz.json`, `results/godot_base_20hz.json`).

## Speed

CPU time per match on this machine: about 3.3 s at 20 Hz and 1.6 s at 10 Hz in stand-in mode, 1.8 s at 10 Hz in full mode; an arena skirmish takes about 0.15 s. GDScript member access on another object costs about 75 ns, so the hot loops avoid per-unit dictionaries and temporary arrays.

On Windows, power throttling (EcoQoS) can park windowless background processes on efficiency cores, where a Godot worker gets about a third of a core: a batch then runs 4–15× slower, with the same results. `tools/batch.py` opts every worker it starts out of throttling. The opt-out does not reach a child process, so when `GODOT` names the `_console.exe` wrapper (which runs the engine as a child), `batch.py` starts the engine exe next to it (`Godot_v4.7.2-stable_win64.exe`); its stderr still reaches the tools. If your engine exe is somewhere else, set `GODOT` to it directly.
