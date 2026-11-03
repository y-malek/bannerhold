# Bannerhold data files

These JSON files are the source of truth for the game's numbers and content. The GDD tables describe them. If the GDD and a data file disagree, the data file is correct and the GDD needs an edit.

The Godot build loads these files. It does not hard-code any number that is in them.

## Files

| File | Contents | Status |
|---|---|---|
| `balance.json` | Match rules (incl. the builder, the base layout and building HP, overtime), economy, damage matrix, the 4 factions (units, lines, elites, towers, Sanctums, Shrines), simulation hero stand-ins, faction tuning | [SIM] tested in `sim/lane_sim.py` |
| `skills.json` | 116 hero skills: 8 classes × (1 signature, 2 Ascended, 1 passive, 10 pool) + 4 Legend skills | [DESIGN] |
| `heroes.json` | Stat formulas, affinities, levels and XP, skill picks, roles, 8 classes, 4 Legends | [DESIGN], except the level 10 stats of Ironwall and Nightfang, which match the sim stand-ins. 4 classes raised in v2.5 from Godot core tests |
| `temperaments.json` | 8 temperaments: blunder chance, bonus, blunder behavior, price | [DESIGN] |
| `relics.json` | 12 relics and market prices | [DESIGN] |
| `edicts.json` | 12 pre-match Edicts (upside + downside) | [DESIGN] |
| `contracts.json` | 16 sponsor contracts with post-match conditions | [DESIGN] |
| `conclave_rules.json` | 12 season rules, each a patch to `balance.json` | [DESIGN] |
| `career.json` | Guild career: divisions, season map, nodes, Boss Citadels, treasury, market, Renown, fatigue, injuries, Scars, facilities, rivals, unlocks | [DESIGN] |

[SIM] means the simulation uses the number. [DESIGN] means the number is a first value that no test has checked yet.

## How to change data

1. Edit the JSON file.
2. Run `python3 tools/validate_data.py` from the repository root. Fix every ERROR.
3. If you changed `balance.json`, run the simulation again (`sim/README.md`) and update GDD section 15.
4. Update the GDD table that shows the value.

`--strict` makes warnings fail the run too. `--quiet` hides the notes.

## Conventions

- **Time** is in seconds. Keys end in `_s` (`duration_s`, `cd_s`).
- **Distance** is in tiles (`radius`, `range`, `range_bonus`).
- **Fractions** go from 0 to 1. `0.15` means 15%.
- **IDs** are `snake_case` and unique in their file. Display names are in `name`. `say` gives the pronunciation.
- **`text`** is the player-facing description. Every number in it must also be in the data. The validator checks this, with `%` converted to a fraction, `M:SS` converted to seconds, and `mult` values also read as `1 − mult` (so `mult: 0.85` matches "15% faster").
- **Precision:** use at most 4 decimal places. The Godot core converts numbers to fixed point when it loads them.

### How modifiers stack

| Stat group | Stats | Result |
|---|---|---|
| Percent | `damage`, `damage_taken`, `attack_speed`, `move_speed`, `max_hp`, `healing_done`, `cooldown`, `cc_duration_taken` | `base × (1 + sum of add) × product of mult`. `add: 0.1` = +10%. |
| Flat | `ward` (points), `range` (tiles), `heal_range` (tiles, added to the range of heals that pick the most injured ally), `dodge` (chance), `regen_hp_per_s` (HP per second), `blunder_chance` (chance) | `(base + sum of add) × product of mult` |
| Career only | `market_price`, `favor_from_kills` | Use `mult` only |

Caps from `balance.json`: dodge 30%, miss chance 30%. A repeat stun within 10 s lasts 50% as long.

## Vocabulary

The validator rejects any type or key that is not in these tables.

### Triggers (when a skill or relic acts)

| Type | Keys | Meaning |
|---|---|---|
| `passive` | – | Always on |
| `cooldown` | `cd_s` | Acts every `cd_s` seconds |
| `on_hit` | – | Each basic attack hit |
| `every_n_hits` | `n`, `same_target`? | Every `n`th hit (on the same target if set) |
| `every_n_heals` | `n` | Every `n`th heal |
| `on_heal` | – | Each heal this hero gives |
| `on_kill` | `source_skill`?, `when`? | This hero kills a unit |
| `on_skill` | `skill` (or `"any"`) | The named skill starts |
| `on_skill_end` | `skill` | The named skill ends (for channels) |
| `on_dodge` | – | This hero dodges a hit |
| `on_hp_below` | `below`, `per` | HP drops below the fraction, once per `life` or `match` |
| `on_lethal_damage` | `per` | A hit would kill this hero |
| `on_death` | `per` | This hero falls |
| `on_ally_hero_death` | `per` | An allied hero falls |

### Targets (who an effect hits)

| Type | Keys | Meaning |
|---|---|---|
| `self` | – | This hero |
| `current_target` | `extra_targets`? | The unit this hero attacks |
| `skill_target` | `skill` | The target of the named skill |
| `healed` | – | The ally this hero just healed |
| `enemies_in_radius` | `radius`, `max`, `center` (`self`/`target`), `exclude_target`? | Enemies near a point |
| `allies_in_radius` | `radius`, `include_self`?, `center`? | Allies near a point |
| `lowest_hp_enemy` | `count`, `filter`?, `range_bonus`? | Lowest-HP enemies within attack range + `range_bonus` |
| `lowest_hp_pct_ally` | `range`, `count` | Most injured allies (by HP fraction) |
| `nearest_enemy_hero` | `range`, `count`? | Closest enemy hero |
| `chain` | `count`, `jump_range` | Jumps from the target to `count` enemies |
| `fallen_ally_hero` | `count`? | Allied heroes waiting to return |

`buff`, `shield` and `heal` effects can also take `target: "self"` or `"healed"`.

### Effects

| Type | Keys | Meaning |
|---|---|---|
| `modifier` | `stat`, `add` or `mult`, `when`?, `scope`?, `filter`?, `source_skill`? | Changes a stat while the condition is true |
| `buff` / `debuff` | `stat`, `add`, `duration_s`, `target`?, `max_stacks`? | Timed stat change |
| `aura` | `radius`, `applies_to` (`allies`/`enemies`), `stat`, `add` | Stat change around the hero |
| `damage` | `atk`, `amount` or `mult` | `amount` = flat damage, `mult` = × weapon hit. `atk: "weapon"` uses the hero's attack type |
| `dot` | `kind` (`bleed`/`burn`/`poison`), `dps`, `duration_s`, `atk` | Damage over time |
| `heal` | `amount` or `pct_max_hp`, `target`? | Heal |
| `heal_scaling` | `stat`, `base`, `divisor` | Healing multiplier = `base + stat / divisor` (replaces the MGT formula) |
| `shield` | `pct_max_hp`, `duration_s`, `target`?, `when`? | Absorbs damage |
| `stun` / `slow` / `taunt` | `duration_s` (+ `move`, `attack` for slow) | Crowd control |
| `interrupt` | – | Stops a channel |
| `leap` | – | Moves to the skill target |
| `mark` | `damage_taken_add`, `from` (`self`/`all`), `duration_s` | Target takes more damage. The hero's basic attacks go to its newest mark while it lives and is in attack range |
| `execute` | `below_hp` | Kills a target below the HP fraction |
| `reset_cooldown` | `skill`, `when`? | Readies the skill |
| `repeat` | `times`, `effects` | Runs the inner effects `times` times |
| `repeat_skill` | `skill`, `times`, `when`?, `chance`? | Casts the skill again |
| `cycle` | `order`, `steps`, `all_runes_every_nth_cycle`? | Each cast runs the next step in `order`. 0 turns the all-steps cast off |
| `channel` | `duration_s`, `pulses`, `effects` | Hero stands still; effects fire `pulses` times |
| `revive` | `hp_pct`, `cost` (`free`/`buyout`) | Returns a fallen hero |
| `raise` | `faction`, `unit`, `count` | Creates units from `balance.json` |
| `survive_lethal` | `hp` | Hero stays alive at this HP |
| `threat` | `structures_target_last`? | Changes how enemies pick targets |
| `gain` | `resource` (`favor`/`gold`), `amount` | Gives a resource |
| `cleanse` | `removes` | Removes the listed effects |
| `reflect` | `ratio`, `when`? | Returns part of the damage taken |
| `attack_type` | `atk`, `when`? | Weapon hits use this attack type while the condition is true (passive) |
| `overheal_shield` | `ratio`, `duration_s` | Overhealing becomes a shield |
| `free_return` | `delay_s` | Early free return |
| `supply_override` | `context` (`banner`/`breach`), `supply` | Hero counts as this much Supply |
| `bounty_mult` | `kind`, `mult`, `scope` | Changes kill gold |
| `block_big_hit` | `scope`, `threshold_pct_max_hp`, `per` | Blocks one large hit |
| `banner_favor` | `every_n_ticks`, `favor`, `scope`? | Extra Favor every n-th Banner check held (v2.12; was `banner_bonus`, extra Banner Points) |
| `modify_skill` | `skill`, `path`, `set` or `add` or `mult` | Changes another skill's data (below) |

### Conditions (`when`) and filters (`filter`)

| Key | Value |
|---|---|
| `target_kind` | List of `troop`, `hero`, `siege`, `elite`, `gate`, `tower`, `keep`, `structure` |
| `target_armor` | List of armor types from `balance.json` |
| `target_faction` | List of faction IDs |
| `target_hp_below`, `target_hp_above`, `self_hp_below`, `self_hp_above` | Fraction |
| `attacker_range_min`, `attacker_range_max` | Tiles |
| `target_died`, `first_hit_on_target`, `first_chain_target`, `self_channeling`, `self_ranged`, `target_slowed`, `target_not_attacking_self`, `target_is_taunted_by_self`, `target_is_grudge_rival` | `true`/`false` |

Filters pick which units a target or modifier applies to: `armor` (list), `kind` (list), `ranged` (bool), `hp_below` (fraction).

### Scopes

A `modifier` without `scope` changes the hero that owns it.

| Scope | Applies to | Stats |
|---|---|---|
| `self`, `enemies`, `allies`, `troops`, `heroes` | Units | Unit stats (table above) |
| `side` | Everything on one side | Unit stats and side stats |
| `economy`, `structures`, `rules` | One side's buildings, costs and match rules | Side stats only |

Side stats: `base_income`, `build_tiles`, `tower_slots`, `gate_hp`, `breach_supply` and `wrathfall_unlock_s` change the matching `balance.json` value. `upgrade_cost`, `t1_barracks_cost`, `workshop_cost`, `tower_cost`, `buyout_cost`, `sanctum_cooldown` and `favor_gain` change values the game calculates.

## `modify_skill`

`path` is a dotted path into the target skill's JSON. Numbers in the path are list indexes. Example: `effects.0.steps.2.target` is the target of the third rune in Rune Chain.

- `set` replaces the value. The new value must have the same type.
- `add` adds to a number. On a list, it appends the items.
- `mult` multiplies a number.

**Order:** the Ascended choice applies first, then pool skills in the order the hero picked them.

**Offer rule:** if a pool skill's path does not exist after the hero's Ascended choice, the offer roll skips that skill. The validator lists these cases as notes (today: Crosswind after Whirlwind).

## Skill picks

- A hero picks a pool skill every 4 levels: 7 picks by level 30, from a pool of 10.
- Each pick shows 3 offers. Offers not chosen go back to the pool.
- Each offer slot rolls a rarity (common 67%, rare 25%, mythic 8%). If that rarity has no skill left, it rolls the next lower rarity.
- After 4 picks without a Mythic offer, the next pick includes the Mythic.

## Runtime rules (Godot core)

These rules come from building the skill runtime (`core/heroes.gd`). They are [DESIGN] until players test them.

- **No trigger chains:** an effect started by an event trigger (`on_hit`, `on_kill`, `on_heal`, `every_n_heals`, …) does not start other event triggers. Without this rule, Dawn Pulse (every 4th heal) heals, and its own heals count as heals, so it fires again without end. `on_lethal_damage` (Unbroken) is the one exception.
- **`on_skill` comes only from cooldown skills.** A relic that reacts to "any skill" (Swift Hourglass) does not react to itself or to other triggered effects.
- **Damage over time refreshes:** a `dot` from the same source and of the same `kind` replaces the running one instead of stacking.
- **Marks refresh:** a `mark` from the same hero and skill on the same target replaces the running one instead of stacking (Runic Focus marks on every hit).
- **Signature Rank 2** (level 10) multiplies these numbers of the signature by `effect_mult`: damage `amount` and `mult`, heal `amount` and `pct_max_hp`, mark `damage_taken_add`, taunt `duration_s`.
- **Self conditions fixed at birth** (`self_ranged`) are decided when the hero is built. Owl Feather does nothing on a melee hero.
- **Hero retreat:** below 25% HP a hero falls back behind its front line for up to 10 s. After 2 s without damage it regains 3% max HP per second. It returns at 50% HP. The Frenzied blunder (`no_retreat`) cancels a retreat for 5 s.
- **Blunders:** each hero rolls its blunder chance once per second (the decision tick). Behavior lengths come from `duration_s` or `distance_tiles`. `chase_low` lasts 3 s. `no_retreat` lasts 5 s.
- **Dodge** applies to basic attacks only, with a 30% cap.
- **Healers keep heal reach** (v2.5): a hero with a cooldown heal on the most injured ally engages enemies only within that heal's range (plus `heal_range`), not its full attack range. Without this, a longer attack range (Owl Feather) parked the healer out of reach of its own front line.

## Conclave rules

Each rule is a list of patches to `balance.json`: `{"path": "...", "mult" | "add" | "set": value}`. The path must point to a number. A patch applies for one season only.

Some rules make a contract impossible (for example, Mint Ban and Mint Master). The validator lists these pairs. The career must not offer such a contract in that season.

## Contract conditions

A condition is `{"stat", "op", "value"}`. `op` is one of `<`, `<=`, `==`, `>=`, `>`. The game records these stats after each match:

`towers_built`, `vanguard_deaths`, `win_reason` (`keep`; the only win since v2.12), `match_time_s`, `banner_checks` (5 s Banner checks held; replaces `banner_points`), `wrathfall_used`, `buyouts`, `gate_lost`, `hero_kills`, `armory_levels`, `elite_hall_built`, `faction` (a faction ID or `"sponsor"`), `keep_hp_pct_end`, `mints_built`, `second_mint_s`, `boons_used`, `buildings_lost`, `repaired_hp`.

`second_mint_s` is the match time in whole seconds when the side's 2nd Mint was finished (both standing), and −1 if it never did. A contract that tests it must also require `mints_built >= 2`, so a side with no Mints cannot meet it; the validator checks this, and that the value is not below `economy.mint.unlock_s`.

## What the validator checks

- Unique IDs; every reference resolves (classes, skills, Legends, Boss Citadels, factions, units, temperaments, elite slots).
- Each class has 1 signature, 2 Ascended skills that evolve it, 1 passive, and a pool of `pool_size` (10) skills whose rarity counts fall within `progression.pool_rarity_counts` ([min, max]: 5–6 common, 3–4 rare, exactly 1 mythic). `heroes.json` lists the same skills as `skills.json`.
- Types and keys match the vocabulary above.
- `modify_skill` paths exist and keep the value type.
- Every number in a `text` field is in the data.
- Level 10 stats match each class's targets. HST 100 at level 10 gives no cooldown reduction, so listed cooldowns are real.
- Ironwall and Nightfang match the sim stand-ins in `balance.json` (HP, Ward, damage, attack, speed, signature skill numbers, healing multiplier, role buyout minimum). A class with `"tuned_after_sim": true` (Lightmender since v2.5) was re-tuned on the Godot core; its differences from the stand-in are notes, not errors.
- Level 30 vs level 1 power (HP × damage) is within 10% of the 3× target.
- Odds and weights sum to 1. Every skill offer has 3 choices.
- XP to level 30 and Renown unlock pace stay near their targets.
- Conclave rule paths point to numbers. No patch makes a value negative.
- The base layout (`balance.json` `match.buildings`): every socket footprint is inside the Keep premises, off the path, and overlaps no other; there are enough sockets for the build tiles and Mints.
- Contracts can be met under the base rules.
- Bold names in the GDD hero tables (sections 8.1–8.10) exist in the data, and the main data names appear in the GDD.
