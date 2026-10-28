#!/usr/bin/env python3
"""Bannerhold lane simulation: first-pass pacing and faction balance check.

An abstract 1D model of one Bannerhold match. Two AI architects build on
their grids, barracks spawn waves, heroes deploy and respawn for gold, siege
attacks structures, and the Crown Tithe taxes income. It is not the game.
It exists to tune data/balance.json before the Godot build has its own
deterministic simulation.

Not modeled: the Gate (it stays open), caging, Hold/Sync, edicts, relics,
Captain's Calls, Crowd Boons, hero levels and skills beyond one per class.

Usage:
  python3 lane_sim.py                         # full matchup table
  python3 lane_sim.py --runs 40               # fewer runs per matchup
  python3 lane_sim.py --one sunmarch marrowkin --seed 3
"""
import argparse
import bisect
import json
import os
import random
import statistics
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "..", "data", "balance.json")
DT = 0.5

with open(DATA_PATH) as fh:
    D = json.load(fh)

ARMORS = D["damage_matrix"]["armor_types"]
ARM_I = {a: i for i, a in enumerate(ARMORS)}
MATRIX = {k: v for k, v in D["damage_matrix"].items() if k != "armor_types"}
WARD_K = D["ward_constant"]
M = D["match"]
E = D["economy"]
H = D["heroes"]
LANE = M["lane_tiles"]
MID = LANE / 2

STYLES = {
    #            barracks  up   up_t  siege siege_t sanct sanct_t eco
    "balanced": (1.0,      0.9, 150,  0.8,  180,    0.9,  100,    0.6),
    "rush":     (1.0,      1.1, 100,  1.0,  140,    0.5,  160,    0.0),
    "greed":    (0.9,      0.8, 200,  0.7,  220,    0.7,  120,    1.3),
}


class Ent:
    __slots__ = ("side", "x", "hp", "maxhp", "arm", "ward", "atk", "dmg", "cd", "rng", "spd",
                 "bounty", "splash_r", "splash_n", "heal", "heal_cd", "kind", "death_aoe", "death_r",
                 "raise_unit", "raise_cd", "t_atk", "t_heal", "t_raise", "t_skill", "stun",
                 "heavy", "shield", "banner", "alive", "dmg_mult", "cd_mult", "name", "slot", "skill", "raised", "supply", "rot", "rot_s", "rot_until")

    def __init__(self, side, x, st, name, kind=None):
        self.side = side
        self.x = x
        self.hp = self.maxhp = float(st["hp"])
        self.arm = ARM_I[st["armor"]]
        self.ward = st.get("ward", 0)
        self.atk = st["atk"]
        self.dmg = float(st["dmg"])
        self.cd = st["cd"]
        self.rng = st["range"]
        self.spd = st.get("speed", 0.0)
        self.bounty = st.get("bounty", 0)
        self.splash_r = st.get("splash_r", 0.0)
        self.splash_n = st.get("splash_n", 1)
        self.heal = st.get("heal", 0)
        self.heal_cd = st.get("heal_cd", 0)
        self.kind = kind or st.get("kind", "troop")
        self.death_aoe = st.get("death_aoe", 0)
        self.death_r = st.get("death_radius", 0)
        self.raise_unit = st.get("raise_on_kill")
        self.raise_cd = st.get("raise_cd", 0)
        self.t_atk = random.random() * self.cd
        self.t_heal = self.heal_cd
        self.t_raise = 0.0
        self.t_skill = 0.0
        self.stun = 0.0
        self.heavy = st["armor"] == "heavy"
        self.shield = False
        self.banner = False
        self.alive = True
        self.dmg_mult = 1.0
        self.cd_mult = 1.0
        self.name = name
        self.slot = None
        self.skill = st.get("skill")
        self.raised = False
        self.rot = st.get("rot", 0.0)
        self.rot_s = st.get("rot_s", 0.0)
        self.rot_until = -1.0
        default_supply = {"siege": 2.0, "hero": 2.0}.get(self.kind, 1.0)
        self.supply = st.get("supply", default_supply)


class Side:
    def __init__(self, idx, fk, rng):
        self.idx = idx
        self.dir = 1 if idx == 0 else -1
        self.fk = fk
        self.f = D["factions"][fk]
        self.gold = float(E["start_gold"])
        self.favor = 0.0
        self.barracks = []
        self.workshops = []
        self.sanctum = None
        self.counting = 0
        self.towers = []
        self.shrine = False
        self.units = []
        self.bones = 0
        self.last_net = float(E["base_income"])
        self.sky_used = False
        self.sup_timer = 0.0
        self.free_respawns = 0
        self.hold = False
        self.hold_since = 0.0
        self.armory = {k: 0 for k in E["armory"]["tracks"]}
        self.breached = False
        self.banner_held = False
        self.elite = None
        self.elite_hall = None
        self.rally_until = -1.0
        self.rally_ready = 0.0
        self.points = 0
        self.wait = 0.0
        self.rng = rng
        style = rng.choice(list(STYLES))
        self.style_name = style
        self.style = STYLES[style]
        self.w_line = [rng.uniform(0.7, 1.3) for _ in self.f["lines"]]
        self.heroes = [{"type": t, "state": "unsummoned", "deaths": 0, "ready": 0.0, "ent": None}
                       for t in self.f["heroes"]]
        keep = dict(M["keep"])
        self.keep = Ent(idx, self.pos(M["keep_x"]), keep, "keep", kind="keep")
        self.gate = Ent(idx, self.pos(M["gate_x"]), M["gate"], "gate", kind="gate")
        self.gold_earned = 0.0

    def pos(self, local):
        return local if self.idx == 0 else LANE - local

    def local(self, x):
        return x if self.idx == 0 else LANE - x

    def tiles_used(self):
        return len(self.barracks) + len(self.workshops) + (1 if self.sanctum else 0) + self.counting


class Match:
    def __init__(self, fa, fb, seed, verbose=False, elites=False):
        self.rng = random.Random(seed)
        random.seed(seed)
        self.sides = [Side(0, fa, self.rng), Side(1, fb, self.rng)]
        if elites:
            for sd in self.sides:
                sd.elite = self.rng.choice(sd.f["elites"])
        self.t = 0.0
        self.bell = 1.0
        self.verbose = verbose
        self.result = None
        self.next_tick = E["tick_s"]
        self.next_ai = 1.0
        self.next_aura = 1.0
        self.log = []
        self.dmg_by = {}
        self.spawned = {}

    # ---------- helpers ----------
    def say(self, msg):
        if self.verbose:
            print(f"[{int(self.t // 60)}:{int(self.t % 60):02d}] {msg}")

    def structures(self, s):
        out = [t for t in s.towers if t.alive]
        if s.gate.alive:
            out.append(s.gate)
        if s.keep.alive:
            out.append(s.keep)
        return out

    def spawn(self, s, unit_key, count, local_x=None, mods=None, raised=False):
        st = s.f["units"][unit_key]
        base = M["spawn_x"] if local_x is None else local_x
        for _ in range(count):
            e = Ent(s.idx, s.pos(base) + self.rng.uniform(-0.6, 0.6), st, unit_key)
            e.raised = raised
            if mods:
                e.hp *= mods.get("hp", 1.0)
                e.maxhp = e.hp
                e.dmg_mult *= mods.get("dmg", 1.0)
            if e.kind in ("troop", "siege"):
                tr = E["armory"]["tracks"]
                e.dmg_mult *= 1 + tr["keen_edges"]["per_level"] * s.armory["keen_edges"]
                e.ward += tr["stout_plate"]["per_level"] * s.armory["stout_plate"]
            if s.shrine and s.f["shrine"]["type"] == "war_frenzy" and e.kind in ("troop", "siege"):
                e.cd_mult /= s.f["shrine"]["atk_speed_mult"]
                e.spd *= s.f["shrine"]["move_mult"]
            s.units.append(e)
            self.spawned[(s.idx, unit_key)] = self.spawned.get((s.idx, unit_key), 0) + 1

    def hero_cost(self, s, h):
        """Buyout price to return a fallen hero before the free return time."""
        ht = H["types"][h["type"]]
        cost = max(ht["buyout_min"], H["buyout_income_ticks"] * s.last_net)
        cost *= 1 + H["buyout_death_step"] * (h["deaths"] - 1)
        if s.f["passive"]["type"] == "free_companies":
            cost *= s.f["passive"]["respawn_cost_mult"]
        if s.free_respawns > 0:
            cost = 0
        return cost

    def deploy_hero(self, s, h):
        ht = H["types"][h["type"]]
        e = Ent(s.idx, s.pos(M["spawn_x"]), ht, h["type"], kind="hero")
        if s.shrine and s.f["shrine"]["type"] == "hero_oath":
            e.dmg_mult *= s.f["shrine"]["hero_mult"]
            e.hp *= s.f["shrine"]["hero_mult"]
            e.maxhp = e.hp
        e.slot = h
        h["ent"] = e
        h["state"] = "alive"
        s.units.append(e)

    # ---------- combat ----------
    def deal(self, att, tgt, amount=None, atk=None, true_dmg=False):
        if not tgt.alive:
            return
        gate_mult = 1.0
        if tgt.kind == "gate" and att.kind not in M["gate_breakers"]:
            gate_mult = M["gate_troop_mult"]
        a = atk or att.atk
        dmg = (att.dmg if amount is None else amount) * att.dmg_mult
        s = self.sides[att.side]
        if s.f["passive"]["type"] == "bloodrage" and att.kind in ("troop", "siege"):
            p = s.f["passive"]
            dmg *= 1 + min(p["max_bonus"], (1 - att.hp / att.maxhp) * p["per_missing"])
        if att.banner:
            dmg *= 1 + s.f["passive"]["banner_bonus"]
        if att.kind in ("troop", "siege", "hero"):
            for step in M["final_charge"]:
                if self.t >= step["start_s"]:
                    fc_dmg = step["dmg_mult"]
            if self.t >= M["final_charge"][0]["start_s"]:
                dmg *= fc_dmg
        if s.banner_held and att.kind in ("troop", "siege", "hero"):
            dmg *= 1 + M["banner"]["holder_dmg_bonus"]
        if self.t < s.rally_until and att.kind in ("troop", "siege", "hero"):
            dmg *= 1 + M["favor"]["roaring_cheer"]["dmg_bonus"]
        exposed = tgt.kind == "keep" and self.sides[tgt.side].breached
        if not true_dmg:
            ward = 0 if exposed else tgt.ward
            dmg *= MATRIX[a][tgt.arm] * (1 - ward / (ward + WARD_K))
        if exposed:
            dmg *= M["breach"]["keep_damage_mult"]
        if tgt.kind in ("tower", "keep", "gate"):
            dmg *= self.bell * gate_mult
        if tgt.shield:
            dmg *= 1 - self.sides[tgt.side].f["passive"]["reduction"]
        if tgt.kind in ("troop", "siege", "hero"):
            own = self.sides[tgt.side]
            if self.t < M["home_ground"]["until_s"] and own.local(tgt.x) < M["gate_x"] + M["home_ground"]["reach"]:
                dmg *= 1 - M["home_ground"]["reduction"]
        tgt.hp -= dmg
        if att.rot and tgt.kind in ("troop", "siege", "hero"):
            tgt.rot_until = self.t + att.rot_s
        key = (att.side, att.name)
        self.dmg_by[key] = self.dmg_by.get(key, 0.0) + dmg
        if tgt.hp <= 0:
            self.kill(tgt, att)

    def kill(self, ent, att=None, bounty=True):
        if not ent.alive:
            return
        ent.alive = False
        owner = self.sides[ent.side]
        enemy = self.sides[1 - ent.side]
        if ent.kind in ("troop", "siege"):
            if bounty:
                enemy.gold += ent.bounty
                enemy.gold_earned += ent.bounty
            enemy.favor += M["favor"]["troop_kill"]
            for s in self.sides:
                if s.f["passive"]["type"] == "bone_harvest" and s.local(ent.x) < MID and not ent.raised:
                    s.bones += 1
            if ent.death_aoe:
                hit = sorted(self.in_radius(enemy.units, ent.x, ent.death_r), key=lambda v: abs(v.x - ent.x))
                for v in hit[:M["death_burst_max_targets"]]:
                    self.deal(ent, v, amount=ent.death_aoe, true_dmg=True)
            if att is not None and att.raise_unit and att.t_raise <= 0 and att.alive and ent.side != att.side:
                self.spawn(self.sides[att.side], att.raise_unit, 1, local_x=self.sides[att.side].local(ent.x), raised=True)
                att.t_raise = att.raise_cd
        elif ent.kind == "hero":
            if bounty:
                enemy.gold += H["kill_bounty"]
                enemy.gold_earned += H["kill_bounty"]
            enemy.favor += M["favor"]["hero_kill"]
            h = ent.slot
            h["state"] = "dead"
            h["deaths"] += 1
            delay = H["free_return_s"] + H["free_return_per_death_s"] * (h["deaths"] - 1)
            if owner.f["passive"]["type"] == "free_companies":
                delay *= owner.f["passive"]["respawn_delay_mult"]
            if owner.sanctum and owner.f["sanctum"]["type"] == "hero_pay":
                delay *= owner.f["sanctum"]["respawn_delay_mult"]
            h["ready"] = self.t + delay
            h["ent"] = None
            self.say(f"{owner.fk} hero {h['type']} falls (death {h['deaths']})")
        elif ent.kind in ("tower", "gate"):
            enemy.favor += M["favor"]["structure_kill"]
            enemy.points += M["banner"]["structure_points"]
        elif ent.kind == "keep":
            self.finish(1 - ent.side, "keep")

    def heal_amount(self, tgt, amount):
        """Rot cuts healing received while it lasts."""
        if self.t < tgt.rot_until:
            return amount * (1 - M["rot_heal_cut"])
        return amount

    @staticmethod
    def in_radius(units, x, r):
        return [u for u in units if u.alive and abs(u.x - x) <= r]

    # ---------- match flow ----------
    def finish(self, winner, reason):
        if self.result is None:
            a, b = self.sides
            self.result = {
                "winner": winner, "reason": reason, "t": self.t,
                "fa": a.fk, "fb": b.fk, "style_a": a.style_name, "style_b": b.style_name,
                "keep_a": max(0.0, a.keep.hp) / a.keep.maxhp, "keep_b": max(0.0, b.keep.hp) / b.keep.maxhp,
                "gold_a": a.gold_earned, "gold_b": b.gold_earned,
            }

    def econ_tick(self):
        for s in self.sides:
            rates = E["income_rate"]
            untaxed = 0.0
            for b in s.barracks:
                untaxed += b["invested"] * rates["barracks"]
            for w in s.workshops:
                untaxed += w["invested"] * rates["workshop"]
            if s.elite_hall:
                untaxed += s.elite_hall["invested"] * rates["barracks"]
            if s.sanctum:
                untaxed += s.f["sanctum"]["cost"] * rates["sanctum"]
            for t in s.towers:
                untaxed += s.f["tower"]["cost"] * rates["tower"]
            untaxed += s.counting * E["mint"]["cost"] * rates["mint"]
            net, lo = 0.0, 0.0
            for hi, tax in E["tax_brackets"]:
                part = max(0.0, min(untaxed, hi) - lo)
                net += part * (1 - tax)
                lo = hi
                if untaxed <= hi:
                    break
            net += E["base_income"]
            if s.sanctum and s.f["sanctum"]["type"] == "hero_pay":
                alive = sum(1 for h in s.heroes if h["state"] == "alive")
                net += alive * s.f["sanctum"]["gold_per_hero_tick"]
            s.gold += net
            s.gold_earned += net
            s.last_net = net
        # The Banner: the side with more units near midfield holds it
        bn = M["banner"]
        near = [sum(u.supply for u in s.units if u.alive and abs(u.x - MID) <= bn["radius"]) for s in self.sides]
        holder = 0 if near[0] > near[1] else (1 if near[1] > near[0] else None)
        for sd in self.sides:
            sd.banner_held = holder == sd.idx
        if holder is not None:
            hs = self.sides[holder]
            hs.points += bn["points_per_tick"]
            hs.favor += M["favor"]["control_per_tick"]
            if hs.points >= bn["win_points"]:
                self.finish(holder, "banner")

    def ai(self, s):
        t = self.t
        enemy = self.sides[1 - s.idx]
        # 1. Heroes
        if t >= H["unlock_s"] and s.barracks:
            for hi, h in enumerate(s.heroes):
                req = s.f.get("hero_requires", {}).get(str(hi))
                if req == "sanctum" and not s.sanctum:
                    continue
                if h["state"] == "unsummoned" or (h["state"] == "dead" and t >= h["ready"]):
                    self.deploy_hero(s, h)
                elif h["state"] == "dead" and h["ready"] - t > H["buyout_min_wait_s"]:
                    cost = self.hero_cost(s, h)
                    if s.gold >= cost:
                        s.gold -= cost
                        if s.free_respawns > 0:
                            s.free_respawns -= 1
                        self.deploy_hero(s, h)
        # 2. Shrine
        if not s.shrine and s.favor >= M["favor"]["shrine_cost"]:
            s.favor -= M["favor"]["shrine_cost"]
            s.shrine = True
            sh = s.f["shrine"]
            self.say(f"{s.fk} raises shrine {sh['id']}")
            if sh["type"] == "hero_oath":
                s.free_respawns += sh["free_respawn"]
                for h in s.heroes:
                    if h["ent"] is not None:
                        h["ent"].dmg_mult *= sh["hero_mult"]
                        h["ent"].maxhp *= sh["hero_mult"]
                        h["ent"].hp *= sh["hero_mult"]
            if sh["type"] == "war_frenzy":
                for u in s.units:
                    if u.kind in ("troop", "siege"):
                        u.cd_mult /= sh["atk_speed_mult"]
                        u.spd *= sh["move_mult"]
        # 2b. Crowd Boon: Roaring Cheer
        rl = M["favor"]["roaring_cheer"]
        if s.shrine and s.favor >= rl["cost"] and t >= s.rally_ready:
            my_front = max((s.local(u.x) for u in s.units if u.alive), default=0)
            near = sum(1 for u in enemy.units if u.alive and abs(s.local(u.x) - my_front) < 8)
            if near >= 10:
                s.favor -= rl["cost"]
                s.rally_until = t + rl["duration_s"]
                s.rally_ready = t + rl["cooldown_s"]
        # 3. Wrathfall
        sw = M["wrathfall"]
        if not s.sky_used and t >= sw["unlock_s"]:
            foes = [u for u in enemy.units if u.alive]
            best, best_x = 0, None
            for u in foes:
                n = sum(1 for v in foes if abs(v.x - u.x) <= sw["radius"])
                if n > best:
                    best, best_x = n, u.x
            if best >= sw["min_targets"]:
                s.sky_used = True
                self.say(f"{s.fk} casts Wrathfall on {best} units")
                for v in foes:
                    if abs(v.x - best_x) <= sw["radius"]:
                        if v.kind == "hero":
                            dmg = sw["hero_pct"] * v.maxhp
                        else:
                            dmg = sw["troop_dmg"] + sw["troop_pct"] * v.maxhp
                        v.hp -= dmg
                        if v.hp <= 0:
                            self.kill(v, None, bounty=False)
        # 4. Hold the Gate under pressure, release as one wave
        pressure = sum(1 for u in enemy.units if u.alive and s.local(u.x) < M["gate_x"] + 8)
        outside = sum(1 for u in s.units if u.alive and s.local(u.x) > M["gate_x"])
        inside = sum(1 for u in s.units if u.alive and s.local(u.x) <= M["gate_x"])
        if not s.hold and s.gate.alive and pressure >= 6 and outside < pressure * 0.8:
            s.hold, s.hold_since = True, t
        elif s.hold and (inside >= pressure * 1.3 or t - s.hold_since >= 30 or not s.gate.alive):
            s.hold = False
        # 5. Reactive towers
        intruders = sum(1 for u in enemy.units if u.alive and s.local(u.x) < M["gate_x"] + 4)
        tw = s.f["tower"]
        if intruders >= 3 and len([x for x in s.towers if x.alive]) < E["tower_slots"] and s.gold >= tw["cost"]:
            s.gold -= tw["cost"]
            slot = len(s.towers) % len(M["tower_x"])
            e = Ent(s.idx, s.pos(M["tower_x"][slot]), tw, tw["id"], kind="tower")
            s.towers.append(e)
            return
        # 6. Planned action
        b_w, up_w, up_t, sg_w, sg_t, sc_w, sc_t, eco_w = s.style
        tiles_free = s.tiles_used() < E["build_tiles"]
        cands = []
        f = s.f
        for i, line in enumerate(f["lines"]):
            n = sum(1 for b in s.barracks if b["line"] == i)
            if tiles_free:
                cands.append((b_w * s.w_line[i] / (1 + n), line["cost"], ("barracks", i)))
            if t >= up_t:
                todo = [b for b in s.barracks if b["line"] == i and not b["up"]]
                if todo:
                    up_cost = line["up"]["cost"] if "up" in line else line["oath"]["cost"]
                    cands.append((up_w * s.w_line[i] * 1.1, up_cost, ("up", todo[0])))
        stalled = enemy.gate.alive and any(enemy.local(u.x) < M["gate_x"] + 3 for u in s.units if u.alive)
        if tiles_free and len(s.workshops) < 2 and (t >= sg_t or (stalled and t >= 90)):
            w = sg_w * (2.0 if stalled and not s.workshops else 1.0)
            cands.append((w / (1 + len(s.workshops)), f["workshop"]["cost"], ("workshop", None)))
        if tiles_free and t >= sc_t and not s.sanctum:
            cands.append((sc_w, f["sanctum"]["cost"], ("sanctum", None)))
        ch = E["mint"]
        if tiles_free and eco_w > 0 and t >= ch["unlock_s"] and s.counting < ch["max"]:
            cands.append((eco_w / (1 + s.counting), ch["cost"], ("counting", None)))
        ar = E["armory"]
        if t >= ar["unlock_s"]:
            for k, tr in ar["tracks"].items():
                lvl = s.armory[k]
                if lvl < len(ar["costs"]):
                    w = 0.9 if not tiles_free else 0.45
                    cands.append((w / (1 + lvl), ar["costs"][lvl], ("armory", k)))
        if s.elite and not s.elite_hall and t >= E["elite_hall"]["unlock_s"]:
            cands.append((b_w * 0.9, s.elite["cost"], ("elite", None)))
        if not cands:
            return
        cands = [(sc * self.rng.uniform(0.85, 1.15), c, act) for sc, c, act in cands]
        cands.sort(key=lambda c: -c[0])
        score, cost, act = cands[0]
        if s.gold < cost:
            s.wait += 1.0
            if s.wait < 12:
                return
            cheap = [c for c in cands if c[1] <= s.gold]
            if not cheap:
                return
            score, cost, act = cheap[0]
        s.wait = 0.0
        s.gold -= cost
        kind, ref = act
        if kind == "barracks":
            line = f["lines"][ref]
            s.barracks.append({"line": ref, "up": False, "timer": 5 + line["spawn_s"] * 0.5,
                               "invested": line["cost"], "spawns": 0})
        elif kind == "up":
            ref["up"] = True
            ref["invested"] += cost
        elif kind == "workshop":
            w = f["workshop"]
            s.workshops.append({"timer": 5 + w["spawn_s"] * 0.5, "invested": w["cost"]})
        elif kind == "sanctum":
            s.sanctum = {"timer": f["sanctum"].get("every_s", 1)}
        elif kind == "counting":
            s.counting += 1
        elif kind == "armory":
            s.armory[ref] += 1
        elif kind == "elite":
            s.elite_hall = {"timer": 5 + s.elite["spawn_s"] * 0.5, "invested": s.elite["cost"]}

    def spawns(self):
        if self.t < M["muster_s"]:
            return
        for s in self.sides:
            f = s.f
            enemy = self.sides[1 - s.idx]
            press = sum(1 for u in enemy.units if u.alive and s.local(u.x) < M["gate_x"] + 8)
            mb = M["muster_bell"]
            rate = mb["spawn_mult"] if press >= mb["min_enemies"] and self.t < mb["until_s"] else 1.0
            rate *= 1 + E["armory"]["tracks"]["swift_drills"]["per_level"] * s.armory["swift_drills"]
            cap = M["unit_cap"]
            fc = None
            for step in M["final_charge"]:
                if self.t >= step["start_s"]:
                    fc = step
            if fc is not None:
                rate *= fc["spawn_mult"]
                cap += fc["cap_bonus"]
            troops = sum(u.supply for u in s.units if u.alive and u.kind in ("troop", "siege"))
            if troops >= cap:
                rate = 0.0
            for b in s.barracks:
                b["timer"] -= DT * rate
                if b["timer"] > 0:
                    continue
                line = f["lines"][b["line"]]
                b["timer"] += line["spawn_s"]
                b["spawns"] += 1
                extra = 0
                if s.shrine and f["shrine"]["type"] == "duplicate_spawn" and b["spawns"] % f["shrine"]["every_n"] == 0:
                    extra = 1
                if b["up"] and "up" in line:
                    up = line["up"]
                    self.spawn(s, up["unit"], up["count"] + extra)
                    if "extra" in up:
                        self.spawn(s, up["extra"]["unit"], up["extra"]["count"])
                else:
                    mods = None
                    if b["up"] and "oath" in line:
                        mods = {"hp": line["oath"]["hp_mult"], "dmg": line["oath"]["dmg_mult"]}
                    self.spawn(s, line["unit"], line["count"] + extra, mods=mods)
            if s.elite_hall:
                s.elite_hall["timer"] -= DT * rate
                if s.elite_hall["timer"] <= 0:
                    s.elite_hall["timer"] += s.elite["spawn_s"]
                    self.spawn(s, s.elite["unit"], s.elite["count"])
            for w in s.workshops:
                w["timer"] -= DT
                if w["timer"] <= 0:
                    w["timer"] += f["workshop"]["spawn_s"]
                    self.spawn(s, f["workshop"]["unit"], f["workshop"]["count"])
            p = f["passive"]
            if p["type"] == "bone_harvest":
                thr = f["shrine"]["threshold"] if s.shrine else p["threshold"]
                while s.bones >= thr and sum(u.supply for u in s.units if u.alive and u.kind != "hero") < M["unit_cap"]:
                    s.bones -= thr
                    self.spawn(s, p["raise_unit"], p["raise_count"], local_x=M["gate_x"], raised=True)
                    if s.shrine:
                        self.spawn(s, f["shrine"]["extra_unit"], 1, local_x=M["gate_x"], raised=True)

    def auras(self):
        for s in self.sides:
            sc = s.sanctum
            if not sc:
                continue
            spec = s.f["sanctum"]
            enemy = self.sides[1 - s.idx]
            if spec["type"] == "withering_aura":
                for u in enemy.units:
                    if u.alive and u.kind != "hero" and s.local(u.x) <= M["gate_x"] + spec["reach_from_gate"]:
                        u.hp -= spec["dps"]
                        if u.hp <= 0:
                            self.kill(u, None)
                continue
            if spec["type"] == "hero_pay":
                continue
            sc["timer"] -= 1.0
            if sc["timer"] > 0:
                continue
            sc["timer"] = spec["every_s"]
            if spec["type"] == "mass_heal":
                hurt = sorted((u for u in s.units if u.alive and u.hp < u.maxhp), key=lambda u: u.hp - u.maxhp)
                for u in hurt[:spec["targets"]]:
                    u.hp = min(u.maxhp, u.hp + self.heal_amount(u, spec["amount"]))
            elif spec["type"] == "stun_pulse":
                foes = sorted((u for u in enemy.units if u.alive and u.kind != "hero"), key=lambda u: s.local(u.x))
                for u in foes[:spec["targets"]]:
                    u.stun = max(u.stun, spec["stun_s"])
                    if spec.get("dmg"):
                        u.hp -= spec["dmg"]
                        if u.hp <= 0:
                            self.kill(u, None)

    def flags(self):
        for s in self.sides:
            p = s.f["passive"]
            if p["type"] == "shieldwall":
                hv = sorted((u for u in s.units if u.alive and u.heavy), key=lambda u: u.x)
                xs = [u.x for u in hv]
                for i, u in enumerate(hv):
                    lo = bisect.bisect_left(xs, u.x - p["radius"])
                    hi = bisect.bisect_right(xs, u.x + p["radius"])
                    u.shield = (hi - lo - 1) >= p["min_allies"]
            elif p["type"] == "free_companies":
                troops = sorted(u.x for u in s.units if u.alive and u.kind == "troop")
                for u in s.units:
                    if u.kind == "hero" and u.alive:
                        lo = bisect.bisect_left(troops, u.x - p["banner_radius"])
                        hi = bisect.bisect_right(troops, u.x + p["banner_radius"])
                        u.banner = (hi - lo) >= p["banner_min_troops"]

    def act(self):
        sides = self.sides
        views = []
        for s in sides:
            alive = sorted((u for u in s.units if u.alive), key=lambda u: u.x)
            views.append((alive, [u.x for u in alive]))
        front_ok = set()
        for s in sides:
            melee = [u for u in views[s.idx][0] if u.rng < 2.0 and u.kind != "hero"]
            melee.sort(key=lambda u: -s.local(u.x))
            front_ok.update(id(u) for u in melee[:M["frontage"]])
        order = [u for s in sides for u in views[s.idx][0]]
        self.rng.shuffle(order)
        for u in order:
            if not u.alive:
                continue
            s = sides[u.side]
            if u.stun > 0:
                u.stun -= DT
                continue
            foes, fx = views[1 - u.side]
            structs = self.structures(sides[1 - u.side])
            # Heal (support units and Weaver heroes)
            heal_amt, heal_cd = u.heal, u.heal_cd
            if u.skill and u.skill.get("type") == "heal":
                heal_amt, heal_cd = u.skill["amount"], u.skill["every_s"]
            if heal_amt:
                u.t_heal -= DT
                if u.t_heal <= 0:
                    allies = [a for a in views[u.side][0] if a.alive and a.hp < a.maxhp and abs(a.x - u.x) <= 5.0]
                    if allies:
                        a = min(allies, key=lambda a: a.hp / a.maxhp)
                        a.hp = min(a.maxhp, a.hp + self.heal_amount(a, heal_amt))
                        u.t_heal = heal_cd
            if u.t_raise > 0:
                u.t_raise -= DT
            # Find the nearest enemy unit
            near, nd = None, 1e9
            i = bisect.bisect_left(fx, u.x)
            for j in (i - 1, i):
                if 0 <= j < len(foes) and foes[j].alive:
                    d = abs(foes[j].x - u.x)
                    if d < nd:
                        near, nd = foes[j], d
            snear, snd = None, 1e9
            for st in structs:
                d = abs(st.x - u.x)
                if d < snd:
                    snear, snd = st, d
            target = None
            if u.kind == "siege" and snear is not None and snd <= u.rng:
                target = snear
            elif near is not None and nd <= u.rng:
                target = near
            elif snear is not None and snd <= u.rng:
                target = snear
            # Striker heroes flank: lowest-HP Light/Unarmored target in extended range
            flank = False
            if u.skill and u.skill.get("type") == "flank":
                R = u.rng + u.skill["extra_range"]
                lo = bisect.bisect_left(fx, u.x - R)
                hi = bisect.bisect_right(fx, u.x + R)
                soft = [v for v in foes[lo:hi] if v.alive and ARMORS[v.arm] in ("light", "unarmored")]
                if soft:
                    target = min(soft, key=lambda v: v.hp)
                    flank = True
            # Vanguard cleave
            if u.skill and u.skill.get("type") == "cleave":
                u.t_skill -= DT
                if u.t_skill <= 0 and near is not None and nd <= u.skill["radius"]:
                    hits = [v for v in foes if v.alive and abs(v.x - u.x) <= u.skill["radius"]][:u.skill["max"]]
                    for v in hits:
                        self.deal(u, v, amount=u.skill["dmg"])
                    u.t_skill = u.skill["every_s"]
            u.t_atk -= DT
            if target is not None and u.rng < 2.0 and u.kind != "hero" and id(u) not in front_ok and target.kind not in ("gate", "tower", "keep"):
                target = None
                u.t_atk = max(u.t_atk, 0)
                continue
            if target is not None:
                if u.t_atk <= 0:
                    u.t_atk += u.cd * u.cd_mult
                    if u.t_atk < 0:
                        u.t_atk = 0
                    mult = 1 + u.skill["bonus"] if flank else 1.0
                    self.deal(u, target, amount=u.dmg * mult)
                    if u.splash_n > 1 and target.kind not in ("tower", "keep", "gate"):
                        others = [v for v in foes if v.alive and v is not target and abs(v.x - target.x) <= u.splash_r]
                        for v in others[:u.splash_n - 1]:
                            self.deal(u, v, amount=u.dmg * 0.6)
                continue
            if u.t_atk < 0:
                u.t_atk = 0
            # Move toward the enemy Keep, stopping at the edge of range
            ahead = min(nd if near is not None else 1e9, snd)
            step = min(u.spd * DT, max(0.0, ahead - u.rng * 0.95))
            if s.hold:
                room = (M["gate_x"] - 0.5) - s.local(u.x)
                if room < step:
                    step = max(0.0, room) if room > -0.01 else step
            u.x += s.dir * step
        for s in sides:
            foes, fx = views[1 - s.idx]
            for st in [t for t in s.towers if t.alive] + ([s.keep] if s.keep.alive else []):
                st.t_atk -= DT
                if st.t_atk > 0:
                    continue
                i = bisect.bisect_left(fx, st.x)
                best, bd = None, 1e9
                for j in (i - 1, i):
                    if 0 <= j < len(foes) and foes[j].alive:
                        d = abs(foes[j].x - st.x)
                        if d < bd:
                            best, bd = foes[j], d
                if best is not None and bd <= st.rng:
                    self.deal(st, best)
                    st.t_atk = st.cd
                else:
                    st.t_atk = 0
        for s in sides:
            s.units = [u for u in s.units if u.alive]

    def checks(self):
        """Breach: enough Supply inside the enemy Gate line exposes the enemy Keep."""
        br = M["breach"]
        need = br["supply"]
        for t0, n in br.get("late", []):
            if self.t >= t0:
                need = n
        for s in self.sides:
            enemy = self.sides[1 - s.idx]
            inside = sum(u.supply for u in s.units if enemy.local(u.x) < M["gate_x"])
            enemy.breached = inside >= need

    def verdict(self):
        a, b = self.sides
        ka, kb = a.keep.hp / a.keep.maxhp, b.keep.hp / b.keep.maxhp
        if abs(ka - kb) > M["banner"]["keep_margin"]:
            self.finish(0 if ka > kb else 1, "verdict")
            return
        if a.points != b.points:
            self.finish(0 if a.points > b.points else 1, "verdict")
        else:
            self.finish(-1, "draw")

    def run(self):
        L = M["length_s"]
        while self.result is None:
            self.t += DT
            for t0, mult in M["siege_bell"]:
                if self.t >= t0:
                    self.bell = mult
            if self.t >= self.next_tick:
                self.next_tick += E["tick_s"]
                self.econ_tick()
            if self.t >= self.next_ai:
                self.next_ai += 1.0
                order = list(self.sides)
                self.rng.shuffle(order)
                for s in order:
                    self.ai(s)
            if self.t >= self.next_aura:
                self.next_aura += 1.0
                self.auras()
            self.spawns()
            self.flags()
            self.act()
            if self.result is None:
                self.checks()
            if self.result is None and self.t >= L:
                self.verdict()
        return self.result


ELITES = False


def run_one(args):
    fa, fb, seed = args[:3]
    elites = args[3] if len(args) > 3 else ELITES
    return Match(fa, fb, seed, elites=elites).run()


def table(runs, workers, elites=None):
    elites = ELITES if elites is None else elites
    facs = list(D["factions"])
    jobs = []
    seed = 1000
    for i, fa in enumerate(facs):
        for fb in facs[i:]:
            for r in range(runs):
                seed += 1
                if r % 2 == 0:
                    jobs.append((fa, fb, seed, elites))
                else:
                    jobs.append((fb, fa, seed, elites))
    with Pool(workers) as p:
        res = p.map(run_one, jobs, chunksize=4)
    return facs, res


def summarize(facs, res):
    durs = [r["t"] for r in res]
    reasons = {}
    for r in res:
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    side0 = [r for r in res if r["fa"] == r["fb"]]
    s0w = sum(1 for r in side0 if r["winner"] == 0) / max(1, len(side0))
    q = statistics.quantiles(durs, n=10)
    out = {
        "matches": len(res),
        "duration_median_s": statistics.median(durs),
        "duration_p10_s": q[0],
        "duration_p90_s": q[8],
        "end_reasons": {k: round(v / len(res), 3) for k, v in sorted(reasons.items())},
        "mirror_side0_winrate": round(s0w, 3),
        "pairs": {},
        "overall": {},
    }
    wins = {f: [0, 0] for f in facs}
    for i, fa in enumerate(facs):
        for fb in facs[i + 1:]:
            rs = [r for r in res if {r["fa"], r["fb"]} == {fa, fb}]
            w = 0.0
            for r in rs:
                if r["winner"] == -1:
                    w += 0.5
                    continue
                winner_fac = r["fa"] if r["winner"] == 0 else r["fb"]
                if winner_fac == fa:
                    w += 1
            wr = w / len(rs)
            out["pairs"][f"{fa} vs {fb}"] = {"winrate_first": round(wr, 3),
                                              "median_s": statistics.median(r["t"] for r in rs)}
            wins[fa][0] += w
            wins[fa][1] += len(rs)
            wins[fb][0] += len(rs) - w
            wins[fb][1] += len(rs)
    for f in facs:
        out["overall"][f] = round(wins[f][0] / wins[f][1], 3)
    styles = {}
    for r in res:
        if r["fa"] == r["fb"] or r["winner"] == -1:
            continue
        for side, key in ((0, "style_a"), (1, "style_b")):
            st = r[key]
            styles.setdefault(st, [0, 0])
            styles[st][1] += 1
            if r["winner"] == side:
                styles[st][0] += 1
    out["style_winrate"] = {k: round(v[0] / v[1], 3) for k, v in styles.items()}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=60)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--one", nargs=2, metavar=("FA", "FB"))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--json", help="write the summary to this path")
    ap.add_argument("--elites", action="store_true", help="each side brings one Elite Hall")
    a = ap.parse_args()
    if a.one:
        r = Match(a.one[0], a.one[1], a.seed, verbose=True, elites=a.elites).run()
        print(json.dumps(r, indent=2))
        return
    facs, res = table(a.runs, a.workers, elites=a.elites)
    out = summarize(facs, res)
    print(json.dumps(out, indent=2))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(out, fh, indent=2)


if __name__ == "__main__":
    sys.exit(main())
