#!/usr/bin/env python3
"""Check the Bannerhold data files.

It checks:
- IDs and references between files
- effect, trigger, target and condition types against the vocabulary (data/README.md)
- modify_skill paths
- numbers in each "text" field against the numbers in the data
- hero stats against the simulation stand-ins in balance.json
- Conclave rule patch paths
- the base layout: sockets inside the Keep premises, off the path and not overlapping (GDD 3.1)
- pacing targets (XP, Renown)
- names in the GDD hero tables

Usage:
    python3 tools/validate_data.py            # errors fail the run
    python3 tools/validate_data.py --strict   # warnings fail the run too
    python3 tools/validate_data.py --quiet    # print errors and warnings only
"""
import copy
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
GDD = os.path.join(ROOT, "GDD_Bannerhold.md")
FILES = ["balance", "skills", "heroes", "temperaments", "relics", "edicts", "contracts", "conclave_rules", "career"]

# ---------------------------------------------------------------- vocabulary
# effect type: (required keys, optional keys). "one_of" groups need exactly one key present.
EFFECTS = {
    "modifier": ({"stat"}, {"add", "mult", "when", "source_skill", "scope", "filter"}),
    "buff": ({"stat", "add", "duration_s"}, {"target", "max_stacks"}),
    "debuff": ({"stat", "add", "duration_s"}, set()),
    "aura": ({"radius", "applies_to", "stat", "add"}, set()),
    "modify_skill": ({"skill", "path"}, {"add", "mult", "set"}),
    "damage": ({"atk"}, {"amount", "mult"}),
    "dot": ({"kind", "dps", "duration_s", "atk"}, set()),
    "heal": (set(), {"amount", "pct_max_hp", "target"}),
    "heal_scaling": ({"stat", "base", "divisor"}, set()),
    "shield": ({"pct_max_hp", "duration_s"}, {"target", "when"}),
    "stun": ({"duration_s"}, {"when"}),
    "slow": ({"duration_s"}, {"move", "attack"}),
    "taunt": ({"duration_s"}, set()),
    "interrupt": (set(), set()),
    "leap": (set(), set()),
    "mark": ({"damage_taken_add", "from", "duration_s"}, set()),
    "execute": ({"below_hp"}, set()),
    "reset_cooldown": ({"skill"}, {"when"}),
    "repeat": ({"times", "effects"}, set()),
    "repeat_skill": ({"skill", "times"}, {"when", "chance"}),
    "cycle": ({"order", "steps"}, {"all_runes_every_nth_cycle"}),
    "channel": ({"duration_s", "pulses", "effects"}, set()),
    "revive": ({"hp_pct", "cost"}, set()),
    "raise": ({"faction", "unit", "count"}, set()),
    "survive_lethal": ({"hp"}, set()),
    "threat": (set(), {"structures_target_last"}),
    "gain": ({"resource", "amount"}, set()),
    "cleanse": ({"removes"}, set()),
    "bounty_mult": ({"kind", "mult", "scope"}, set()),
    "overheal_shield": ({"ratio", "duration_s"}, set()),
    "supply_override": ({"context", "supply"}, set()),
    "free_return": ({"delay_s"}, set()),
    "reflect": ({"ratio"}, {"when"}),
    "attack_type": ({"atk"}, {"when"}),
    "block_big_hit": ({"scope", "threshold_pct_max_hp", "per"}, set()),
    "banner_favor": ({"every_n_ticks", "favor"}, {"scope"}),
}
ONE_OF = {
    "modifier": {"add", "mult"},
    "modify_skill": {"add", "mult", "set"},
    "damage": {"amount", "mult"},
    "heal": {"amount", "pct_max_hp"},
}
TRIGGERS = {
    "passive": (set(), set()),
    "cooldown": ({"cd_s"}, set()),
    "on_hit": (set(), set()),
    "on_kill": (set(), {"source_skill", "when"}),
    "on_skill": ({"skill"}, set()),
    "on_skill_end": ({"skill"}, set()),
    "every_n_hits": ({"n"}, {"same_target"}),
    "every_n_heals": ({"n"}, set()),
    "on_heal": (set(), set()),
    "on_dodge": (set(), set()),
    "on_hp_below": ({"below", "per"}, set()),
    "on_lethal_damage": ({"per"}, set()),
    "on_ally_hero_death": ({"per"}, set()),
    "on_death": ({"per"}, set()),
}
TARGETS = {
    "self": (set(), set()),
    "current_target": (set(), {"extra_targets"}),
    "skill_target": ({"skill"}, set()),
    "healed": (set(), set()),
    "enemies_in_radius": ({"radius", "max", "center"}, {"exclude_target"}),
    "allies_in_radius": ({"radius"}, {"include_self", "center"}),
    "lowest_hp_enemy": ({"count"}, {"filter", "range_bonus"}),
    "lowest_hp_pct_ally": ({"range", "count"}, set()),
    "nearest_enemy_hero": ({"range"}, {"count"}),
    "chain": ({"count", "jump_range"}, set()),
    "fallen_ally_hero": (set(), {"count"}),
}
# condition key -> value kind
CONDITIONS = {
    "target_kind": "kinds", "target_armor": "armors", "target_faction": "factions",
    "target_hp_below": "frac", "target_hp_above": "frac", "self_hp_below": "frac", "self_hp_above": "frac",
    "attacker_range_min": "num", "attacker_range_max": "num",
    "target_died": "bool", "first_hit_on_target": "bool", "first_chain_target": "bool",
    "self_channeling": "bool", "self_ranged": "bool", "target_slowed": "bool",
    "target_not_attacking_self": "bool", "target_is_taunted_by_self": "bool", "target_is_grudge_rival": "bool",
}
FILTERS = {"armor": "armors", "kind": "kinds", "ranged": "bool", "hp_below": "frac"}
UNIT_STATS = {
    "damage", "damage_taken", "attack_speed", "move_speed", "max_hp", "ward", "range", "heal_range", "dodge",
    "healing_done", "cooldown", "cc_duration_taken", "regen_hp_per_s", "blunder_chance",
    "market_price", "favor_from_kills",
}
# side stat -> balance.json path it changes (None = no single value; computed by the game)
SIDE_STATS = {
    "upgrade_cost": None, "t1_barracks_cost": None, "workshop_cost": None, "tower_cost": None,
    "buyout_cost": None, "sanctum_cooldown": None,
    "base_income": "economy.base_income", "build_tiles": "economy.build_tiles",
    "tower_slots": "economy.tower_slots", "gate_hp": "match.gate.hp",
    "breach_supply": "match.breach.supply", "wrathfall_unlock_s": "match.wrathfall.unlock_s",
    "favor_gain": None,
}
UNIT_SCOPES = {"self", "enemies", "allies", "troops", "heroes"}
SIDE_SCOPES = {"economy", "structures", "rules"}
KINDS = {"troop", "hero", "siege", "elite", "gate", "tower", "keep", "structure"}
HERO_STATS = {"vit", "mgt", "wrd", "hst"}
ENUMS = {
    "aura.applies_to": {"allies", "enemies"},
    "mark.from": {"self", "all"},
    "dot.kind": {"bleed", "burn", "poison"},
    "cleanse.removes": {"rot", "slow", "stun", "burn", "bleed", "poison"},
    "gain.resource": {"favor", "gold"},
    "revive.cost": {"free", "buyout"},
    "supply_override.context": {"banner", "breach"},
    "per": {"life", "match"},
    "center": {"self", "target"},
    "string_target": {"self", "healed"},
    "behavior": {"hesitate", "waste_skill", "hold_position", "duel_strongest", "drift_edge",
                 "chase_low", "no_retreat", "overchase"},
    "relic_source": {"contract", "event", "market", "boss", "tournament"},
    "contract_op": {"<", "<=", "==", ">=", ">"},
}
CONTRACT_STATS = {
    "towers_built": "int", "vanguard_deaths": "int", "win_reason": {"keep"},
    "match_time_s": "num", "banner_checks": "int", "wrathfall_used": "int", "buyouts": "int",
    "gate_lost": "int", "hero_kills": "int", "armory_levels": "int", "elite_hall_built": "int",
    "faction": "faction", "keep_hp_pct_end": "frac", "mints_built": "int", "boons_used": "int",
    "second_mint_s": "int", "buildings_lost": "int", "repaired_hp": "int",
}
TOL = 1e-6


class Report:
    def __init__(self):
        self.errors, self.warnings, self.infos = [], [], []

    def error(self, where, msg):
        self.errors.append(f"ERROR {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"WARN  {where}: {msg}")

    def info(self, where, msg):
        self.infos.append(f"INFO  {where}: {msg}")


R = Report()


def load():
    out = {}
    for name in FILES:
        with open(os.path.join(DATA, name + ".json"), encoding="utf-8") as fh:
            out[name] = json.load(fh)
    return out


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def resolve(obj, path):
    """Return (True, value) if the dotted path exists in obj, else (False, None)."""
    cur = obj
    for part in path.split("."):
        if isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False, None
    return True, cur


def assign(obj, path, value):
    parts = path.split(".")
    cur = obj
    for part in parts[:-1]:
        cur = cur[int(part)] if isinstance(cur, list) else cur[part]
    last = parts[-1]
    if isinstance(cur, list):
        cur[int(last)] = value
    else:
        cur[last] = value


def apply_patch(obj, path, op, value):
    found, old = resolve(obj, path)
    if not found:
        return False
    if op == "set":
        new = copy.deepcopy(value)
    elif op == "add":
        new = old + value if not isinstance(old, list) else old + copy.deepcopy(value)
    else:
        new = old * value
    assign(obj, path, new)
    return True


# ---------------------------------------------------------------- shape checks
class Ctx:
    """What a block of effects may refer to."""

    def __init__(self, where, data, cls=None, class_skills=None):
        self.where, self.data, self.cls = where, data, cls
        self.class_skills = class_skills or set()
        b = data["balance"]
        self.armors = set(b["damage_matrix"]["armor_types"])
        self.atks = {k for k in b["damage_matrix"] if k != "armor_types"} | {"weapon"}
        self.factions = set(b["factions"])


def check_keys(where, kind, obj, table):
    t = obj.get("type")
    if t not in table:
        R.error(where, f"unknown {kind} type '{t}'")
        return False
    req, opt = table[t]
    keys = set(obj) - {"type"}
    for k in req - keys:
        R.error(where, f"{kind} '{t}' is missing '{k}'")
    for k in keys - req - opt:
        R.error(where, f"{kind} '{t}' has unknown key '{k}'")
    return req <= keys  # deeper checks need the required keys


def check_value(where, key, kind, v, ctx):
    ok = True
    if kind == "kinds":
        ok = isinstance(v, list) and set(v) <= KINDS
    elif kind == "armors":
        ok = isinstance(v, list) and set(v) <= ctx.armors
    elif kind == "factions":
        ok = isinstance(v, list) and set(v) <= ctx.factions
    elif kind == "frac":
        ok = is_num(v) and 0 <= v <= 1
    elif kind == "num":
        ok = is_num(v)
    elif kind == "bool":
        ok = isinstance(v, bool)
    if not ok:
        R.error(where, f"'{key}' has a bad value {v!r} (expected {kind})")


def check_when(where, when, ctx):
    if not isinstance(when, dict):
        R.error(where, "'when' must be an object")
        return
    for k, v in when.items():
        if k not in CONDITIONS:
            R.error(where, f"unknown condition '{k}'")
        else:
            check_value(where, k, CONDITIONS[k], v, ctx)


def check_filter(where, filt, ctx):
    for k, v in filt.items():
        if k not in FILTERS:
            R.error(where, f"unknown filter '{k}'")
        else:
            check_value(where, k, FILTERS[k], v, ctx)


def check_skill_ref(where, sid, ctx, allow_any=False):
    if allow_any and sid == "any":
        return
    if sid not in ctx.class_skills:
        R.error(where, f"skill '{sid}' is not a skill of class '{ctx.cls}'")


def check_target(where, tgt, ctx):
    if isinstance(tgt, str):
        if tgt not in ENUMS["string_target"]:
            R.error(where, f"unknown target '{tgt}'")
        return
    if not check_keys(where, "target", tgt, TARGETS):
        return
    if "center" in tgt and tgt["center"] not in ENUMS["center"]:
        R.error(where, f"bad center '{tgt['center']}'")
    if "filter" in tgt:
        check_filter(where, tgt["filter"], ctx)
    if tgt["type"] == "skill_target":
        check_skill_ref(where, tgt["skill"], ctx)


def check_trigger(where, trg, ctx):
    if not check_keys(where, "trigger", trg, TRIGGERS):
        return
    if "per" in trg and trg["per"] not in ENUMS["per"]:
        R.error(where, f"bad 'per' value '{trg['per']}'")
    if "when" in trg:
        check_when(where, trg["when"], ctx)
    if trg["type"] in ("on_skill", "on_skill_end"):
        check_skill_ref(where, trg["skill"], ctx, allow_any=True)
    if "source_skill" in trg:
        check_skill_ref(where, trg["source_skill"], ctx)


def check_stat(where, e, ctx):
    stat, scope = e["stat"], e.get("scope")
    if scope is not None and scope not in UNIT_SCOPES | SIDE_SCOPES | {"side"}:
        R.error(where, f"unknown scope '{scope}'")
        return
    if scope in SIDE_SCOPES:
        if stat not in SIDE_STATS:
            R.error(where, f"stat '{stat}' is not a side stat (scope '{scope}')")
        elif SIDE_STATS[stat]:
            found, _ = resolve(ctx.data["balance"], SIDE_STATS[stat])
            if not found:
                R.error(where, f"side stat '{stat}' maps to missing balance path {SIDE_STATS[stat]}")
    elif scope == "side":
        if stat not in UNIT_STATS and stat not in SIDE_STATS:
            R.error(where, f"unknown stat '{stat}'")
    elif stat not in UNIT_STATS:
        R.error(where, f"unknown unit stat '{stat}'")


def check_effects(where, effects, ctx):
    if not isinstance(effects, list):
        R.error(where, "effects must be a list")
        return
    for i, e in enumerate(effects):
        w = f"{where}.effects[{i}]"
        if not isinstance(e, dict) or not check_keys(w, "effect", e, EFFECTS):
            continue
        t = e["type"]
        if t in ONE_OF and len(ONE_OF[t] & set(e)) != 1:
            R.error(w, f"'{t}' needs exactly one of {sorted(ONE_OF[t])}")
        if t in ("modifier", "buff", "debuff"):
            check_stat(w, e, ctx)
        if t == "aura" and e["stat"] not in UNIT_STATS:
            R.error(w, f"unknown aura stat '{e['stat']}'")
        if "when" in e:
            check_when(w, e["when"], ctx)
        if "filter" in e:
            check_filter(w, e["filter"], ctx)
        if "target" in e:
            check_target(w, e["target"], ctx)
        if "source_skill" in e:
            check_skill_ref(w, e["source_skill"], ctx)
        if t in ("damage", "dot") and e["atk"] not in ctx.atks:
            R.error(w, f"unknown attack type '{e['atk']}'")
        if t == "attack_type" and e["atk"] not in ctx.atks - {"weapon"}:
            R.error(w, f"unknown attack type '{e['atk']}'")
        for key in ("applies_to", "from", "kind", "resource", "cost", "context"):
            enum = ENUMS.get(f"{t}.{key}")
            if enum and e.get(key) not in enum:
                R.error(w, f"bad {key} '{e.get(key)}'")
        if t == "cleanse" and not set(e["removes"]) <= ENUMS["cleanse.removes"]:
            R.error(w, f"bad cleanse list {e['removes']}")
        if "per" in e and e["per"] not in ENUMS["per"]:
            R.error(w, f"bad 'per' value '{e['per']}'")
        if t == "heal_scaling" and e["stat"] not in HERO_STATS:
            R.error(w, f"heal_scaling stat '{e['stat']}' is not a hero stat")
        if t in ("reset_cooldown", "repeat_skill"):
            check_skill_ref(w, e["skill"], ctx)
        if t in ("repeat", "channel"):
            check_effects(w, e["effects"], ctx)
        if t == "cycle":
            runes = [s.get("rune") for s in e["steps"]]
            if len(set(runes)) != len(runes):
                R.error(w, "cycle runes must be unique")
            if not set(e["order"]) <= set(runes):
                R.error(w, f"cycle order {e['order']} names a rune that has no step")
            for j, step in enumerate(e["steps"]):
                check_target(f"{w}.steps[{j}]", step["target"], ctx)
                check_effects(f"{w}.steps[{j}]", step["effects"], ctx)
        if t == "raise":
            fac = ctx.data["balance"]["factions"].get(e["faction"])
            if not fac or e["unit"] not in fac["units"]:
                R.error(w, f"raise refers to unknown unit {e['faction']}.{e['unit']}")
        if t == "modify_skill":
            check_skill_ref(w, e["skill"], ctx)


# ---------------------------------------------------------------- text numbers
NUM_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(%)?")
TIME_RE = re.compile(r"\b(\d+):(\d\d)\b")
IGNORE_RE = re.compile(r"\bTier \d\b")


def numbers_in(obj, out=None):
    out = set() if out is None else out
    if is_num(obj):
        out.add(abs(float(obj)))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("text", "name", "say", "fantasy"):
                continue
            numbers_in(v, out)
            if k == "mult" and is_num(v):
                out.add(abs(1.0 - v))
    elif isinstance(obj, list):
        for v in obj:
            numbers_in(v, out)
    return out


def text_numbers(text):
    vals = []
    text = IGNORE_RE.sub("", text)
    for m in TIME_RE.finditer(text):
        vals.append((m.group(0), int(m.group(1)) * 60 + int(m.group(2))))
    text = TIME_RE.sub("", text)
    for m in NUM_RE.finditer(text):
        v = float(m.group(1))
        vals.append((m.group(0).strip(), v / 100 if m.group(2) else v))
    return vals


def check_text(where, text, obj, extra=()):
    nums = numbers_in(obj)
    nums.update(abs(float(x)) for x in extra)
    for raw, v in text_numbers(text):
        if not any(abs(v - n) < TOL for n in nums):
            R.error(where, f"text number '{raw}' is not in the data")


# ---------------------------------------------------------------- file checks
def check_skills(D):
    skills = D["skills"]["skills"]
    heroes = D["heroes"]
    by_id = {}
    for s in skills:
        if s["id"] in by_id:
            R.error("skills", f"duplicate id '{s['id']}'")
        by_id[s["id"]] = s
    classes = heroes["classes"]
    of_class = {}
    for s in skills:
        if s["slot"] == "legend":
            if s.get("class") is not None:
                R.error(f"skills.{s['id']}", "legend skills have class null")
            if s.get("legend") not in heroes["legends"]:
                R.error(f"skills.{s['id']}", f"unknown legend '{s.get('legend')}'")
            continue
        if s["class"] not in classes:
            R.error(f"skills.{s['id']}", f"unknown class '{s['class']}'")
            continue
        of_class.setdefault(s["class"], []).append(s)

    rarity_of_slot = {"signature": {"core"}, "ascended": {"core"}, "passive": {"core"},
                      "pool": {"common", "rare", "mythic"}, "legend": {"legend"}}
    for s in skills:
        if s["rarity"] not in rarity_of_slot.get(s["slot"], set()):
            R.error(f"skills.{s['id']}", f"rarity '{s['rarity']}' does not fit slot '{s['slot']}'")

    prog = D["heroes"]["progression"]
    want = prog["pool_rarity_counts"]  # rarity -> [min, max] skills in each class pool
    for cid, cls in classes.items():
        own = of_class.get(cid, [])
        slots = {}
        for s in own:
            slots.setdefault(s["slot"], []).append(s)
        w = f"skills[{cid}]"
        for slot, n in (("signature", 1), ("ascended", 2), ("passive", 1)):
            if len(slots.get(slot, [])) != n:
                R.error(w, f"needs {n} {slot} skill(s), has {len(slots.get(slot, []))}")
        pool = slots.get("pool", [])
        counts = {r: sum(1 for s in pool if s["rarity"] == r) for r in want}
        if len(pool) != prog["pool_size"] or any(not lo <= counts[r] <= hi for r, (lo, hi) in want.items()):
            R.error(w, f"pool of {len(pool)} with rarity counts {counts}, expected {prog['pool_size']} "
                    f"within {want}")
        sig = slots.get("signature", [{}])[0].get("id")
        for a in slots.get("ascended", []):
            if a.get("evolves") != sig:
                R.error(f"skills.{a['id']}", f"evolves '{a.get('evolves')}', expected '{sig}'")
        # heroes.json lists must match skills.json
        if cls["signature"] != sig:
            R.error(f"heroes.classes.{cid}", "signature does not match skills.json")
        if sorted(cls["ascended"]) != sorted(a["id"] for a in slots.get("ascended", [])):
            R.error(f"heroes.classes.{cid}", "ascended list does not match skills.json")
        if cls["passive"] != slots.get("passive", [{}])[0].get("id"):
            R.error(f"heroes.classes.{cid}", "passive does not match skills.json")
        if sorted(cls["pool"]) != sorted(s["id"] for s in pool):
            R.error(f"heroes.classes.{cid}", "pool list does not match skills.json")

    for s in skills:
        w = f"skills.{s['id']}"
        own = {x["id"] for x in of_class.get(s.get("class"), [])} if s.get("class") else {s["id"]}
        ctx = Ctx(w, D, s.get("class"), own)
        check_trigger(w + ".trigger", s["trigger"], ctx)
        if "target" in s:
            check_target(w + ".target", s["target"], ctx)
        check_effects(w, s["effects"], ctx)
        check_text(w + ".text", s["text"], s)

    check_modify_skill(skills, by_id, of_class)


def check_modify_skill(skills, by_id, of_class):
    """Every modify_skill path must exist in its target skill. Report pool skills that do
    nothing after an Ascended choice: the offer roll must skip them for that build."""
    for s in skills:
        for i, e in enumerate(s["effects"]):
            if e.get("type") != "modify_skill" or e["skill"] not in by_id:
                continue
            w = f"skills.{s['id']}.effects[{i}]"
            base = by_id[e["skill"]]
            found, old = resolve(base, e["path"])
            if not found:
                R.error(w, f"path '{e['path']}' does not exist in skill '{e['skill']}'")
                continue
            op = next(k for k in ("set", "add", "mult") if k in e)
            val = e[op]
            if op in ("add", "mult") and not (is_num(old) or (op == "add" and isinstance(old, list))):
                R.error(w, f"'{op}' on non-numeric value at '{e['path']}'")
            if op == "add" and isinstance(old, list) and not isinstance(val, list):
                R.error(w, f"'add' on a list needs a list at '{e['path']}'")
            if op == "set" and type(old) is not type(val) and not (is_num(old) and is_num(val)):
                R.error(w, f"'set' changes the type at '{e['path']}' ({type(old).__name__} -> {type(val).__name__})")
            if op == "set" and isinstance(old, list) and old and val and type(old[0]) is not type(val[0]):
                R.error(w, f"'set' changes the list item type at '{e['path']}'")

    for cid, own in of_class.items():
        asc = [s for s in own if s["slot"] == "ascended"]
        pool = [s for s in own if s["slot"] == "pool"]
        for a in asc:
            evolved = copy.deepcopy(by_id[a["evolves"]])
            for e in a["effects"]:
                if e.get("type") == "modify_skill" and e["skill"] == a["evolves"]:
                    op = next(k for k in ("set", "add", "mult") if k in e)
                    apply_patch(evolved, e["path"], op, e[op])
            for p in pool:
                for e in p["effects"]:
                    if e.get("type") == "modify_skill" and e["skill"] == a["evolves"]:
                        if not resolve(evolved, e["path"])[0]:
                            R.info(f"skills.{p['id']}", f"does nothing after Ascended '{a['id']}' (offer roll skips it)")


def hero_stat(cls, stat, level, aff=1.0):
    return cls["stats_l1"][stat] + (level - 1) * cls["growth_per_level"][stat] * aff


def eval_formula(expr, **vals):
    env = {"clamp": lambda x, lo, hi: max(lo, min(hi, x)), "__builtins__": {}}
    env.update({k.upper(): v for k, v in vals.items()})
    return eval(expr, env)  # data written by us; no user input


def check_heroes(D):
    H, B = D["heroes"], D["balance"]
    prog, roles, classes = H["progression"], H["roles"], H["classes"]
    f = H["stat_formulas"]
    for name, table in (("affinities.roll_weights", H["affinities"]["roll_weights"]),
                        ("progression.offer_rarity_odds", prog["offer_rarity_odds"])):
        if abs(sum(table.values()) - 1) > TOL:
            R.error(f"heroes.{name}", f"sums to {sum(table.values())}, expected 1")
    if set(H["affinities"]["roll_weights"]) != set(H["affinities"]["multipliers"]):
        R.error("heroes.affinities", "roll_weights and multipliers name different affinities")

    # Skill picks: every offer must have a full set of choices.
    cap, every = prog["level_cap"], prog["skill_pick_every_levels"]
    picks = cap // every
    pool_size = prog["pool_size"]
    left_at_last = pool_size - (picks - 1)
    if left_at_last < prog["offers_per_pick"]:
        R.error("heroes.progression", f"{picks} picks from a pool of {pool_size}: the last pick has only "
                f"{left_at_last} skill(s) left for {prog['offers_per_pick']} offers, and every hero ends with the same skills")
    else:
        R.info("heroes.progression", f"{picks} picks per career; a level {cap} hero owns {picks} of {pool_size} pool skills")
    if prog.get("picks_per_career") not in (None, picks):
        R.error("heroes.progression", f"picks_per_career {prog['picks_per_career']} but cap/every gives {picks}")

    # XP pacing
    xp = prog["xp_to_next_level"]
    need = sum(eval_formula(xp["formula"].replace("current_level", "L"), l=lv) for lv in range(1, cap))
    tgt = prog.get("xp_target", {})
    if isinstance(tgt, dict) and "matches_to_cap" in tgt:
        a = tgt["assumes"]
        per = prog["xp_per_match"]["played"] + a["win_rate"] * prog["xp_per_match"]["win_bonus"] \
            + a["takedowns"] * prog["xp_per_match"]["per_hero_takedown"]
        n = need / per
        msg = f"{need:.0f} XP to level {cap}; {per:.1f} XP per match -> {n:.1f} matches (target {tgt['matches_to_cap']})"
        if abs(n - tgt["matches_to_cap"]) / tgt["matches_to_cap"] > 0.10:
            R.error("heroes.progression.xp_target", msg)
        else:
            R.info("heroes.progression.xp_target", msg)
    else:
        R.warn("heroes.progression.xp_target", "no numeric target; cannot check XP pacing")

    starts = {}
    for cid, c in classes.items():
        w = f"heroes.classes.{cid}"
        if c["role"] not in roles:
            R.error(w, f"unknown role '{c['role']}'")
        starts.setdefault(c["role"], []).append(c["unlock"] == "start")
        if c["attack"]["atk"] not in B["damage_matrix"]:
            R.error(w, f"unknown attack type '{c['attack']['atk']}'")
        for st in HERO_STATS:
            l10 = hero_stat(c, st, 10)
            t = c["level10_target"][st]
            tol = 1.0 if st == "hst" else 0.03 * t
            if abs(l10 - t) > tol:
                R.error(w, f"{st.upper()} at level 10 is {l10:.1f}, target {t}")
        v1, m1 = hero_stat(c, "vit", 1), hero_stat(c, "mgt", 1)
        v30, m30 = hero_stat(c, "vit", cap), hero_stat(c, "mgt", cap)
        ratio = (v30 * m30) / (v1 * m1)
        lo, hi = 0.9 * prog["power_target_l30_vs_l1"], 1.1 * prog["power_target_l30_vs_l1"]
        if not lo <= ratio <= hi:
            R.error(w, f"level {cap}/1 power (HP x damage) is {ratio:.2f}, target {prog['power_target_l30_vs_l1']}")
        k = B["ward_constant"]
        w1, w30 = hero_stat(c, "wrd", 1), hero_stat(c, "wrd", cap)
        ehp_ratio = ratio * ((w30 + k) / k) / ((w1 + k) / k)
        cdr30 = eval_formula(f["cooldown_reduction"], hst=hero_stat(c, "hst", cap))
        R.info(w, f"L{cap}/L1 HP x damage {ratio:.2f}; with Ward {ehp_ratio:.2f}; CDR at L{cap} {cdr30:.1%}")
        cdr10 = eval_formula(f["cooldown_reduction"], hst=hero_stat(c, "hst", 10))
        if cdr10 > 0.02:
            R.error(w, f"cooldown reduction at level 10 is {cdr10:.1%}; listed cooldowns would be wrong")
        if "sim_baseline" in c:
            check_baseline(D, cid, c, R.info if c.get("tuned_after_sim") else R.error)

    for role, flags in starts.items():
        if flags.count(True) != 1 or len(flags) != 2:
            R.error(f"heroes.roles.{role}", f"needs 1 starting and 1 unlockable class, has {flags}")

    for lid, lg in H["legends"].items():
        w = f"heroes.legends.{lid}"
        if lg["class"] not in classes:
            R.error(w, f"unknown class '{lg['class']}'")
        if lg["home"] not in B["factions"]:
            R.error(w, f"unknown home '{lg['home']}'")
        if lg["temperament"] not in D["temperaments"]["temperaments"]:
            R.error(w, f"unknown temperament '{lg['temperament']}'")
        sk = next((s for s in D["skills"]["skills"] if s["id"] == lg["skill"]), None)
        if not sk or sk["slot"] != "legend" or sk.get("legend") != lid:
            R.error(w, f"skill '{lg['skill']}' is not this legend's legend skill")
        for st, aff in lg["affinities"].items():
            if st not in HERO_STATS or aff not in H["affinities"]["multipliers"]:
                R.error(w, f"bad affinity {st}: {aff}")
        cit = D["career"]["boss_citadels"].get(lg["boss"]["citadel"])
        if not cit or cit["legend"] != lid or cit["faction"] != lg["home"]:
            R.error(w, f"boss citadel '{lg['boss']['citadel']}' does not point back to this legend and home")
        if not 2 <= lg["boss"]["season"] <= len(D["career"]["divisions"]):
            R.error(w, f"boss season {lg['boss']['season']} is outside 2..{len(D['career']['divisions'])}")


SIM_SKILL_MAP = {
    "cleave": {"every_s": "trigger.cd_s", "dmg": "effects.0.amount", "radius": "target.radius", "max": "target.max"},
    "flank": {"bonus": "effects.1.damage_taken_add", "extra_range": "target.range_bonus"},
    "heal": {"every_s": "trigger.cd_s", "amount": "effects.0.amount", "range": "target.range"},
}


def check_baseline(D, cid, c, report):
    """report: R.error, or R.info for a class re-tuned on the Godot core after the sim (tuned_after_sim)."""
    w = f"heroes.classes.{cid}"
    stand = D["balance"]["heroes"]["types"].get(c["sim_baseline"])
    if not stand:
        R.error(w, f"sim_baseline '{c['sim_baseline']}' not in balance.heroes.types")
        return
    f = D["heroes"]["stat_formulas"]
    vit, mgt, wrd = (hero_stat(c, s, 10) for s in ("vit", "mgt", "wrd"))
    checks = [
        ("hp", eval_formula(f["max_hp"], vit=vit), stand["hp"]),
        ("ward", wrd, stand["ward"]),
        ("dmg", c["attack"]["dmg"] * eval_formula(f["damage_mult"], mgt=mgt), stand["dmg"]),
    ]
    for name, mine, theirs in checks:
        if abs(mine - theirs) > 0.03 * theirs:
            report(w, f"level 10 {name} {mine:.1f} vs sim stand-in {theirs}")
    for key in ("atk", "cd", "range"):
        if c["attack"][key] != stand[key]:
            R.error(w, f"attack {key} {c['attack'][key]} vs sim stand-in {stand[key]}")
    if c["speed"] != stand["speed"]:
        R.error(w, f"speed {c['speed']} vs sim stand-in {stand['speed']}")
    if D["heroes"]["roles"][c["role"]]["buyout_min"] != stand["buyout_min"]:
        R.error(w, f"role buyout_min differs from the sim stand-in ({stand['buyout_min']})")
    sig = next(s for s in D["skills"]["skills"] if s["id"] == c["signature"])
    for key, path in SIM_SKILL_MAP.get(stand["skill"]["type"], {}).items():
        found, v = resolve(sig, path)
        if not found or abs(v - stand["skill"][key]) > TOL:
            R.error(w, f"signature {path} = {v} vs sim stand-in skill.{key} = {stand['skill'][key]}")
    # healing multiplier at level 10 must be 1.0 so the sim heal amount holds
    if stand["skill"]["type"] == "heal":
        hs = next((e for e in D["skills"]["skills"] if e["id"] == c["passive"]), {}).get("effects", [{}])[0]
        if hs.get("type") == "heal_scaling":
            mult = hs["base"] + hero_stat(c, hs["stat"], 10) / hs["divisor"]
        else:
            mult = eval_formula(f["healing_mult"], mgt=mgt)
        if abs(mult - 1) > 0.03:
            report(w, f"healing multiplier at level 10 is {mult:.2f}; the sim assumes 1.0")


def check_items(D):
    temps = D["temperaments"]["temperaments"]
    for tid, t in temps.items():
        w = f"temperaments.{tid}"
        check_effects(w, t["bonus"], Ctx(w, D))
        if t["behavior"]["type"] not in ENUMS["behavior"]:
            R.error(w, f"unknown behavior '{t['behavior']['type']}'")
        if not 0 < t["blunder"] <= 0.2:
            R.error(w, f"blunder {t['blunder']} outside (0, 0.2]")
        check_text(w + ".text", t["text"], t)

    rel = D["relics"]
    for rid, r in rel["relics"].items():
        w = f"relics.{rid}"
        ctx = Ctx(w, D)
        if r["rarity"] not in rel["market_price"]:
            R.error(w, f"rarity '{r['rarity']}' has no market price")
        if "trigger" in r:
            check_trigger(w + ".trigger", r["trigger"], ctx)
        check_effects(w, r["effects"], ctx)
        if not set(r["sources"]) <= ENUMS["relic_source"]:
            R.error(w, f"unknown source in {r['sources']}")
        check_text(w + ".text", r["text"], r)

    ed = D["edicts"]
    if ed["draft"]["picked"] > ed["draft"]["offered"] or ed["draft"]["offered"] > len(ed["edicts"]):
        R.error("edicts.draft", "bad draft counts")
    for eid, e in ed["edicts"].items():
        w = f"edicts.{eid}"
        check_effects(w + ".upside", e["upside"], Ctx(w, D))
        check_effects(w + ".downside", e["downside"], Ctx(w, D))
        check_text(w + ".text", e["text"], e)


def check_contracts(D):
    C, B = D["contracts"], D["balance"]
    for sp in C["sponsors"]:
        if sp not in B["factions"]:
            R.error("contracts.sponsors", f"unknown faction '{sp}'")
    limits = contract_limits(B)
    for cid, c in C["contracts"].items():
        w = f"contracts.{cid}"
        for cond in c["conditions"]:
            st, op, v = cond["stat"], cond["op"], cond["value"]
            kind = CONTRACT_STATS.get(st)
            if kind is None:
                R.error(w, f"unknown stat '{st}'")
                continue
            if op not in ENUMS["contract_op"]:
                R.error(w, f"unknown op '{op}'")
            ok = {"int": isinstance(v, int) and not isinstance(v, bool), "num": is_num(v),
                  "frac": is_num(v) and 0 <= v <= 1,
                  "faction": v in B["factions"] or v == "sponsor"}.get(kind) if isinstance(kind, str) else v in kind
            if not ok:
                R.error(w, f"bad value {v!r} for '{st}'")
        # second_mint_s is -1 when no 2nd Mint was built, so "<" and "<=" alone would pass without Mints.
        if any(cond["stat"] == "second_mint_s" for cond in c["conditions"]) and not any(
                cond["stat"] == "mints_built" and cond["op"] in (">=", "==") and cond["value"] >= 2 for cond in c["conditions"]):
            R.error(w, "a second_mint_s condition also needs mints_built >= 2")
        check_text(w + ".text", c["text"], c)
        if not feasible(c, limits):
            R.error(w, "cannot be met under the base rules")
    # Conclave rules that make a contract impossible: the career must not pair them.
    for rid, rule in D["conclave_rules"]["rules"].items():
        patched = copy.deepcopy(B)
        for p in rule["patches"]:
            op = next(k for k in ("set", "add", "mult") if k in p)
            apply_patch(patched, p["path"], op, p[op])
        lim = contract_limits(patched)
        for cid, c in C["contracts"].items():
            if not feasible(c, lim):
                R.info(f"conclave_rules.{rid}", f"makes contract '{cid}' impossible (do not offer it that season)")


def contract_limits(B):
    """(lowest, highest) value a stat can reach under these rules."""
    m = B["economy"]["mint"]
    stop = B["match"]["sim_stop_s"]
    return {"mints_built": (0, m["max"]), "towers_built": (0, B["economy"]["tower_slots"]),
            "match_time_s": (0, stop), "banner_checks": (0, stop // B["economy"]["tick_s"]),
            "second_mint_s": (m["unlock_s"], stop)}


def feasible(c, lim):
    for cond in c["conditions"]:
        if cond["stat"] not in lim:
            continue
        lo, hi = lim[cond["stat"]]
        v, op = cond["value"], cond["op"]
        if (op in (">=", "==") and v > hi) or (op == ">" and v >= hi) or (op in ("<=", "==") and v < lo) or (op == "<" and v <= lo):
            return False
    return True


# The base grid (ART_BIBLE.md 10.2; owner, 2026-11-06: "the buildings should not overlap"): every socket sits in a cell
# the size of its art, and no two cells overlap, nor the Keep's art. Cells are tiles: width, height above the socket's
# front edge. The view draws the path 4 tiles deep, and y counts from the path's edge (view/lane_layout.gd).
ART_CELL = {2: (3.0, 3.0), 3: (4.0, 4.0)}      # by socket size; the Shrine's art is taller
SHRINE_CELL = (4.0, 5.0)
KEEP_ART = (8.0, 8.0)                          # the Keep's 192 px canvas, standing on the path's lower edge
PATH_HALF = 2.0


def _cell(x, y, half, size):
    """The art cell of a footprint centred at (x, y): (x0, y0, x1, y1) in tiles from the path's centre line."""
    cw, ch = size
    centre = y + (PATH_HALF if y > 0 else -PATH_HALF)
    front = centre + half                       # the socket's front edge: the art's anchor
    return (x - cw / 2, front - ch, x + cw / 2, front)


def check_art_cells(m, bl, boxes, w):
    cells = []
    for name, (x, y), h in boxes:
        if abs(y) < 1.0 - TOL:
            R.warn(f"{w}.{name}", "socket within 1 tile of the path: its art cell is not checked")
            continue
        size = SHRINE_CELL if name == "shrine" else ART_CELL[round(2 * h)]
        cells.append((name, _cell(x, y, h, size)))
    kx = m["keep_x"]
    cells.append(("the Keep's art", (kx - KEEP_ART[0] / 2, PATH_HALF - KEEP_ART[1], kx + KEEP_ART[0] / 2, PATH_HALF)))
    for i, (na, a) in enumerate(cells):
        for nb, b in cells[i + 1:]:
            if a[0] < b[2] - TOL and b[0] < a[2] - TOL and a[1] < b[3] - TOL and b[1] < a[3] - TOL:
                R.error(w, f"the art of {na} and {nb} would overlap (cells {a} and {b})")


def check_layout(D):
    """Building positions (GDD 3.1, ART_BIBLE 10.2): inside the premises, off the path, no overlaps."""
    B = D["balance"]
    m, e = B["match"], B["economy"]
    lo, hi = m["premises"]
    bl = m["buildings"]
    w = "balance.match.buildings"
    boxes = [(f"sockets[{i}]", p, bl["socket_tiles"] / 2) for i, p in enumerate(bl["sockets"])]
    boxes += [(f"mint_sockets[{i}]", p, bl["socket_tiles"] / 2) for i, p in enumerate(bl["mint_sockets"])]
    boxes += [("shrine", bl["shrine"], bl["large_socket_tiles"] / 2), ("elite_hall", bl["elite_hall"], bl["large_socket_tiles"] / 2)]
    for name, (x, y), h in boxes:
        if x - h < lo - TOL or x + h > hi + TOL:
            R.error(f"{w}.{name}", f"footprint {x - h}..{x + h} leaves the Keep premises {lo}..{hi}")
        if abs(y) < h - TOL:
            R.error(f"{w}.{name}", "footprint covers the path (|y| below half its size)")
    for i, (na, (xa, ya), ha) in enumerate(boxes):
        for nb, (xb, yb), hb in boxes[i + 1:]:
            if abs(xa - xb) < ha + hb - TOL and abs(ya - yb) < ha + hb - TOL:
                R.error(w, f"{na} and {nb} overlap")
    check_art_cells(m, bl, boxes, w)
    if len(bl["sockets"]) < e["build_tiles"]:
        R.error(f"{w}.sockets", f"{len(bl['sockets'])} sockets for {e['build_tiles']} build tiles")
    if not e["mint"].get("uses_build_tile", True) and len(bl["mint_sockets"]) < e["mint"]["max"]:
        R.error(f"{w}.mint_sockets", f"fewer sockets than economy.mint.max ({e['mint']['max']})")
    for x in m["tower_x"] + [m["keep_x"], m["spawn_x"], m["builder"]["start_x"]]:
        if not lo <= x <= hi:
            R.error("balance.match", f"position {x} is outside the Keep premises {lo}..{hi}")
    if m["premises"][1] != m["gate_x"]:
        R.warn("balance.match.premises", "the premises should end at the Gate line (GDD 3.1)")
    ot = m["overtime"]
    if not (ot["structure_mult"] > 0 and ot["per_minute"] >= 0 and ot["start_s"] < m["sim_stop_s"]):
        R.error("balance.match.overtime", "needs a positive multiplier and a start before sim_stop_s")
    if bl["hp_per_gold"] <= 0 or bl["shrine_hp"] <= 0:
        R.error(w, "building HP must be positive")


def check_conclave(D):
    B = D["balance"]
    CR = D["conclave_rules"]
    if CR["rules_per_season"] > len(CR["rules"]):
        R.error("conclave_rules", "rules_per_season is larger than the rule list")
    for rid, rule in CR["rules"].items():
        w = f"conclave_rules.{rid}"
        extra = []
        for p in rule["patches"]:
            ops = [k for k in ("set", "add", "mult") if k in p]
            if len(ops) != 1:
                R.error(w, f"patch {p['path']} needs exactly one of set/add/mult")
                continue
            found, old = resolve(B, p["path"])
            if not found or not is_num(old):
                R.error(w, f"path '{p['path']}' is not a number in balance.json")
                continue
            op = ops[0]
            new = p[op] if op == "set" else old + p[op] if op == "add" else old * p[op]
            if new < 0:
                R.error(w, f"patch makes '{p['path']}' negative ({new})")
            extra += [old, new]
        check_text(w + ".text", rule["text"], rule, extra)


def check_career(D):
    K, B, H = D["career"], D["balance"], D["heroes"]
    divs = K["divisions"]
    for a, b in zip(divs, divs[1:]):
        for key in ("win_prize", "rival_avg_level", "renown_win"):
            if not b[key] > a[key]:
                R.error(f"career.divisions.{b['id']}", f"{key} does not rise from {a['id']}")
        if not b["ai"]["noise"] < a["ai"]["noise"] or not b["ai"]["decision_interval_s"] < a["ai"]["decision_interval_s"]:
            R.error(f"career.divisions.{b['id']}", "AI does not get sharper than the division below")
    if divs[-1]["rival_avg_level"] > H["progression"]["level_cap"]:
        R.error("career.divisions", "rival level above the level cap")

    nodes = K["node_types"]
    for key in K["season_map"]["guaranteed"]:
        base = key.replace("_from_season", "")
        if base not in nodes:
            R.error("career.season_map.guaranteed", f"unknown node type '{base}'")
    for cid, cit in K["boss_citadels"].items():
        w = f"career.boss_citadels.{cid}"
        lg = H["legends"].get(cit["legend"])
        if not lg or lg["boss"]["citadel"] != cid:
            R.error(w, f"legend '{cit['legend']}' does not point to this citadel")
        if cit["faction"] not in B["factions"]:
            R.error(w, f"unknown faction '{cit['faction']}'")
        unit = cit["mechanic"].get("unit")
        if unit and unit not in B["factions"][cit["faction"]]["units"]:
            R.error(w, f"unit '{unit}' is not a {cit['faction']} unit")
        check_text(w + ".text", cit["text"], cit)

    un = K["unlocks"]["classes"]
    start = set(un["start"])
    by_renown = {cls: step["at"] for step in un["renown"] for cls in step["classes"]}
    for cid, c in H["classes"].items():
        w = f"heroes.classes.{cid}.unlock"
        if c["unlock"] == "start":
            if cid not in start:
                R.error(w, "class starts unlocked but career.unlocks.classes.start does not list it")
        elif by_renown.get(cid) != c["unlock"].get("renown"):
            R.error(w, f"Renown {c['unlock'].get('renown')} vs career unlocks {by_renown.get(cid)}")
    listed = list(start) + list(by_renown)
    if sorted(listed) != sorted(H["classes"]):
        R.error("career.unlocks.classes", "must list every class exactly once")
    for member in K["start"]["roster"]:
        if member["class"] not in start:
            R.error("career.start.roster", f"'{member['class']}' is not a starting class")
    for t in K["start"]["temperament_exclude"]:
        if t not in D["temperaments"]["temperaments"]:
            R.error("career.start.temperament_exclude", f"unknown temperament '{t}'")
    for step in K["unlocks"]["elites"]["wins_with_faction"]:
        for fid, fac in B["factions"].items():
            if step["slot"] >= len(fac["elites"]):
                R.error("career.unlocks.elites", f"slot {step['slot']} missing in {fid}.elites")

    for fid, fac in K["facilities"].items():
        costs = [lv["cost"] for lv in fac["levels"]]
        if costs != sorted(costs) or len(set(costs)) != len(costs):
            R.error(f"career.facilities.{fid}", "level costs must rise")
    req = H["progression"]["re_oath"]["requires_facility"]
    for fid, lvl in req.items():
        lv = next((x for x in K["facilities"].get(fid, {}).get("levels", []) if x["level"] == lvl), None)
        if not lv or not lv.get("re_oath"):
            R.error("heroes.progression.re_oath", f"facility {fid} level {lvl} does not grant re_oath")

    ctx = Ctx("career", D)
    for i, th in enumerate(K["fatigue"]["thresholds"]):
        check_effects(f"career.fatigue.thresholds[{i}]", th["effects"], ctx)
    for sid, sc in K["scars"]["list"].items():
        w = f"career.scars.{sid}"
        check_effects(w, sc["effects"], ctx)
        check_text(w + ".text", sc["text"], sc)

    # Renown pacing
    rn = K["renown"]
    pace = rn.get("pace_model")
    if not pace:
        R.warn("career.renown", "no pace_model; cannot check Renown pacing")
        return
    total, matches, out = 0.0, 0, {}
    per_div = K["season_map"]["matches_target"]
    targets = {int(k): v for k, v in pace["targets_matches"].items()}
    for d in divs:
        per = pace["win_rate"] * d["renown_win"] + pace["favor_earned_per_match"] / rn["favor_per_renown"] \
            + pace.get("other_renown_per_match", 0)
        for _ in range(per_div):
            total += per
            matches += 1
            for at in targets:
                if at not in out and total >= at:
                    out[at] = matches
    for at, want in sorted(targets.items()):
        got = out.get(at)
        msg = f"{at} Renown after {got} matches (target about {want})"
        if got is None or abs(got - want) / want > 0.30:
            R.error("career.renown.pace", msg)
        else:
            R.info("career.renown.pace", msg)


def check_gdd(D):
    """Names in GDD 8.1-8.10 table rows must exist in the data, and key data names must appear in the GDD."""
    if not os.path.exists(GDD):
        R.warn("gdd", "GDD_Bannerhold.md not found; skipped")
        return
    text = open(GDD, encoding="utf-8").read()
    m = re.search(r"^### 8\.1 .*?(?=^## 9\.)", text, re.S | re.M)
    section = m.group(0) if m else ""
    names = set()
    for s in D["skills"]["skills"]:
        names.add(s["name"])
    H = D["heroes"]
    names |= {c["name"] for c in H["classes"].values()} | {r["name"] for r in H["roles"].values()}
    names |= {lg["name"] for lg in H["legends"].values()}
    names |= {r["name"] for r in D["relics"]["relics"].values()}
    names |= {e["name"] for e in D["edicts"]["edicts"].values()}
    names |= {t["name"] for t in D["temperaments"]["temperaments"].values()}
    names |= {f["name"] for f in D["balance"]["factions"].values()}
    names |= {s.upper() for s in HERO_STATS}
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        for term in re.findall(r"\*\*([^*]+?)\*\*|(?<!\*)\*([^*]+?)\*(?!\*)", line):
            t = (term[0] or term[1]).strip().rstrip(":").strip()
            if t and t not in names:
                R.error("gdd 8.x", f"table names '{t}', which is not in the data")
    must = [c["name"] for c in H["classes"].values()]
    must += [s["name"] for s in D["skills"]["skills"] if s["slot"] in ("signature", "ascended", "passive", "legend")]
    must += [r["name"] for r in D["relics"]["relics"].values()]
    must += [e["name"] for e in D["edicts"]["edicts"].values()]
    must += [t["name"] for t in D["temperaments"]["temperaments"].values()]
    must += [lg["name"] for lg in H["legends"].values()]
    for n in must:
        if n not in section:
            R.warn("gdd 8.x", f"'{n}' is in the data but not in GDD section 8")


def check_balance_refs(D):
    B = D["balance"]
    for fid, fac in B["factions"].items():
        for h in fac["heroes"]:
            if h not in B["heroes"]["types"]:
                R.error(f"balance.factions.{fid}.heroes", f"unknown hero stand-in '{h}'")
            elif h not in D["heroes"]["classes"]:
                R.error(f"balance.factions.{fid}.heroes", f"stand-in '{h}' is not a class id")


def main():
    strict, quiet = "--strict" in sys.argv, "--quiet" in sys.argv
    D = load()
    for step in (check_balance_refs, check_layout, check_skills, check_heroes, check_items, check_contracts,
                 check_conclave, check_career, check_gdd):
        step(D)
    lines = R.errors + R.warnings + ([] if quiet else R.infos)
    print("\n".join(lines))
    n_sk = len(D["skills"]["skills"])
    print(f"\nchecked {n_sk} skills, {len(D['heroes']['classes'])} classes, {len(D['relics']['relics'])} relics, "
          f"{len(D['edicts']['edicts'])} edicts, {len(D['contracts']['contracts'])} contracts, "
          f"{len(D['conclave_rules']['rules'])} Conclave rules")
    print(f"{len(R.errors)} errors, {len(R.warnings)} warnings, {len(R.infos)} notes")
    sys.exit(1 if R.errors or (strict and R.warnings) else 0)


if __name__ == "__main__":
    main()
