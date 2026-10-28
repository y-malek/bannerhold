# Bannerhold lane simulation

A first-pass balance tool. It plays thousands of AI-vs-AI matches on an abstract 1D lane and reports match length, end reasons, and faction win rates. All numbers come from `../data/balance.json`.

**Status (v2.4): history.** The Godot core (`core/`) is now the reference simulation. This model steps at 0.5 s, and its balance results depended on that step: at 10–20 Hz the same rules give different endings and faction rates (GDD 15.0). `balance.json` v0.4.0 is tuned on the Godot core, so these scripts no longer reproduce `results.json`. Use `tools/batch.py` and `tools/experiments.py` instead.

## Files

| File | Purpose |
|---|---|
| `lane_sim.py` | The match model and the matchup table runner |
| `autotune.py` | Scales each faction's troop power until win rates converge near 50% |
| `normalize.py` | Puts every barracks line on one gold budget. It resets faction tuning, so run `autotune.py` after it. |
| `budget.py` | Prints combat value per 100 gold for every line |
| `diag.py` | Damage dealt and units spawned per unit type |
| `trace.py` | Prints one match timeline |
| `timeline.py` | Median time of key events (first upgrade, Gate down, Breach) |
| `elites_check.py` | Win rate and Elite Hall build rate per elite unit |
| `sens.py` | Measures how much a faction's win rate moves per power change |
| `results.json` | Last validation run without elites (1,000 matches) |
| `results_elites.json` | Last validation run with one Elite Hall per side (1,000 matches) |

## Commands

```bash
python3 lane_sim.py --runs 100 --json results.json             # 100 runs per matchup
python3 lane_sim.py --runs 100 --elites --json results_elites.json
python3 lane_sim.py --one sunmarch marrowkin --seed 3          # one match, with a log
python3 trace.py brimhorn marrowkin 77 30                      # timeline every 30 s
python3 diag.py marrowkin brimhorn 16                          # damage by unit type
python3 elites_check.py 1600
ALPHA=0.12 python3 autotune.py 4 60                            # damped faction tuning
```

## What the model includes

- **Economy:** Crown Tithe, the Mint, the Armory.
- **Production:** barracks waves, Tier 2 upgrades and Contracts, Elite Halls, siege.
- **Base defense:** towers, Gate, Keep, Breach, Home Ground, Muster Bell.
- **Combat limits:** frontage, Supply and the unit cap.
- **Heroes:** free return and buyout.
- **Faction systems:** passives, Rot, Sanctums, Shrines.
- **Abilities:** Wrathfall, the Roaring Cheer boon.
- **Win and timing rules:** the Banner (holder bonus and 100-point win), Siege Bell, Final Charge, and the Verdict.

## What it does not include

- Lane width and flanking paths
- Captain's Calls, Edicts, Relics
- Hero levels, skill picks, temperaments and blunders
- Repair, selling, and Sync

The AI uses three build styles (rush, balanced, greed) with random line weights.

## Known limits

- Units stack on one axis. Splash and frontage are approximations.
- The AI is simple. It does not counter-pick lines against the enemy faction.
- A balanced result here is a starting point. Expect changes once the Godot simulation runs with real geometry.
