#!/usr/bin/env python3
"""Check the art specs against the game data and write docs/art/ASSET_REGISTER.md.

It checks:
- every unit, hero class, Legend and structure in data/ has an art spec (assets/manifests/art_specs.json); the
  builder (GDD v2.12) is the one spec that data/ does not define yet
- every spec has a body type, and its height (x H) is inside that type's range
- the visible body fits the canvas above the 3-row floor margin, and the anchor is inside the canvas
- melee units longer than twice their reach have a front anchor (ART_BIBLE.md 10.4)
- every VFX family a spec names exists in assets/palettes/palette_vfx.json
- every asset manifest states its pixel density (px_per_wu). An asset made at another density than the spec's is
  reported as to regenerate when its manifest says so ("regenerate"), and fails otherwise: art is generated again,
  never scaled (ART_BIBLE.md 2.1). At the spec's density, a canvas or anchor that differs from the spec is a warning

It derives, from the data files:
- the VFX components each hero skill needs, from its effect, trigger and target types (data/skills.json)
- the VFX components each unit needs, from its special keys (splash, death_aoe, heal, rot, raise_on_kill)

Status comes only from per-asset manifests (assets/<kind>/.../<id>/manifest.json, field review_status).
An image file without a manifest is reported as unreviewed, never as done.

Usage:
    python tools/art/build_register.py           # check and write the register
    python tools/art/build_register.py --check   # check only
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artlib as A  # noqa: E402

STAGES = ["not_started", "concept", "generated", "cleaned", "animated", "reviewed", "integrated", "tested"]
LABEL = {"not_started": "Not started", "concept": "Concept created", "generated": "Generated", "cleaned": "Cleaned",
         "animated": "Animated", "reviewed": "Reviewed", "integrated": "Integrated", "tested": "Tested"}

# effect / target / trigger type -> VFX component (ART_BIBLE.md 13.2)
COMPONENTS = {
    "damage": "impact", "dot": "dot_ticks", "heal": "heal_pulse", "shield": "shield", "stun": "status_stun",
    "slow": "status_slow", "taunt": "status_taunt", "leap": "leap_trail", "execute": "execute_impact",
    "reset_cooldown": "ready_flash", "channel": "channel_loop", "cycle": "rune_cycle", "mark": "status_mark",
    "revive": "revive_column", "raise": "raise", "aura": "aura_ring", "buff": "buff_flash", "debuff": "debuff_icon",
    "gain": "resource_popup", "cleanse": "cleanse_burst", "interrupt": "interrupt_spark", "reflect": "reflect_spark",
    "survive_lethal": "survive_burst", "repeat_skill": "repeat_echo", "repeat": "repeat_echo",
    "enemies_in_radius": "area_ring", "allies_in_radius": "area_ring_ally", "chain": "chain_beam",
    "nearest_enemy_hero": "target_line", "fallen_ally_hero": "revive_column", "threat": "stealth_shimmer",
}
NO_VFX = {"modifier", "modify_skill", "heal_scaling", "current_target", "self", "skill_target", "healed",
          "lowest_hp_enemy", "lowest_hp_pct_ally"}


def snake(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def title(s):
    return s.replace("_", " ").title()


def types_in(o, out):
    if isinstance(o, dict):
        t = o.get("type")
        if isinstance(t, str):
            out.append(t)
        for v in o.values():
            types_in(v, out)
    elif isinstance(o, list):
        for v in o:
            types_in(v, out)
    return out


def asset_dir(e):
    cat = e["cat"]
    if cat == "hero":
        return os.path.join("assets", "heroes", e["id"])
    if cat == "legend":
        return os.path.join("assets", "legends", e["id"])
    if cat == "structure":
        return os.path.join("assets", "buildings", e["faction"], e["id"])
    return os.path.join("assets", "units", e["faction"], e["id"])


def manifest(e):
    """The asset's manifest.json, or None."""
    p = os.path.join(A.ROOT, asset_dir(e), "manifest.json")
    return A.load_json(p) if os.path.isfile(p) else None


def to_regenerate(m):
    """A manifest made at another pixel density than the spec's: generated again, never scaled (ART_BIBLE.md 2.1)."""
    return m is not None and m.get("px_per_wu") != A.PX_PER_WU


def status_of(e):
    """Review status from the asset's manifest; never from the presence of images alone."""
    d = os.path.join(A.ROOT, asset_dir(e))
    m = manifest(e)
    if m:
        st = m.get("review_status", "not_started")
        stale = f" ({m.get('px_per_wu', '?')} px per tile: to regenerate at {A.PX_PER_WU})" if to_regenerate(m) else ""
        return LABEL.get(st, st) + stale
    if os.path.isdir(d) and any(f.lower().endswith(".png") for f in os.listdir(d)):
        return "Files without manifest (unreviewed)"
    return LABEL["not_started"]


def load():
    specs = A.load_json(A.MANIFESTS, "art_specs.json")
    bal = A.load_json(A.DATA, "balance.json")
    heroes = A.load_json(A.DATA, "heroes.json")
    skills = {s["id"]: s for s in A.load_json(A.DATA, "skills.json")["skills"]}
    vfx = A.load_json(A.PALETTES, "palette_vfx.json")["families"]
    return specs, bal, heroes, skills, vfx


def expand_entities(specs):
    prof = specs["profiles"]
    bt_of = {}
    for bt, v in specs["body_types"].items():
        if bt == "notes":
            continue
        for i in v["ids"]:
            bt_of[i] = bt
    out = {}
    for e in specs["entities"]:
        p = prof[e["profile"]]
        m = {"canvas": p["canvas"], "anims": dict(p.get("anims", {}))}
        m.update({k: v for k, v in e.items() if k != "anims"})
        m["anims"].update(e.get("anims", {}))
        m.setdefault("anchor", [m["canvas"][0] // 2, m["canvas"][1] - 3])
        m["body_type"] = bt_of.get(e["id"])
        out[e["id"]] = m
    return out


def expand_structures(specs, bal):
    prof, kinds = specs["profiles"], specs["structures"]["kinds"]
    out = []

    def add(fid, sid, name, kind, base_kind=None, **extra):
        p = prof[base_kind or kind]
        k = kinds.get(kind, {})
        e = {"id": sid, "name": name, "faction": fid, "cat": "structure", "kind": kind, "canvas": p["canvas"],
             "footprint": p.get("footprint"), "states": p.get("states", []), "anims": p.get("anims", {}),
             "h": k.get("h"), "body": k.get("body")}
        e.update(extra)
        out.append(e)

    for fid, f in bal["factions"].items():
        for line in f["lines"]:
            add(fid, line["id"], title(line["id"]), "barracks", unit=line["unit"])
            if "up" in line:
                add(fid, snake(line["up"]["name"]), line["up"]["name"], "barracks_t2", "barracks", unit=line["up"]["unit"])
            if "oath" in line:
                out.append({"id": f"veteran_contract_{line['id']}", "name": f"Veteran Contract ({title(line['id'])})",
                            "faction": fid, "cat": "structure", "kind": "overlay", "canvas": prof["barracks"]["canvas"], "footprint": [2, 2],
                            "states": ["overlay"], "anims": {}, "h": None, "body": None,
                            "notes": "palette and banner overlay on the barracks and its troops (GDD 13.3)"})
        add(fid, f["workshop"]["id"], title(f["workshop"]["id"]), "workshop", unit=f["workshop"]["unit"])
        add(fid, f["tower"]["id"], title(f["tower"]["id"]), "tower")
        add(fid, f["sanctum"]["id"], title(f["sanctum"]["id"]), "sanctum")
        add(fid, f["shrine"]["id"], title(f["shrine"]["id"]), "shrine")
        for el in f["elites"]:
            add(fid, el["id"], el.get("name", title(el["id"])), "elite_hall", unit=el["unit"])
        for sh in specs["structures"]["shared"]:
            if sh["per_faction"]:
                p = prof[sh["kind"]]
                out.append({"id": f"{sh['id']}_{fid}", "name": f"{title(sh['id'])} ({title(fid)})", "faction": fid,
                            "cat": "structure", "kind": sh["kind"], "canvas": p["canvas"], "footprint": p.get("footprint"),
                            "states": p.get("states", []), "anims": p.get("anims", {}), "h": sh["h"], "body": sh["body"]})
    for sh in specs["structures"]["shared"]:
        if not sh["per_faction"]:
            p = prof[sh["kind"]]
            out.append({"id": sh["id"], "name": title(sh["id"]), "faction": "conclave", "cat": "structure",
                        "kind": sh["kind"], "canvas": p["canvas"], "footprint": p.get("footprint"),
                        "states": p.get("states", []), "anims": p.get("anims", {}), "h": sh["h"], "body": sh["body"]})
    return out


def check(specs, bal, heroes, ents, structs, vfx):
    errors, warns, regen = [], [], []
    margin = specs["world"]["floor_margin_rows"]
    want = set()
    for f in bal["factions"].values():
        want.update(f["units"].keys())
    want.update(heroes["classes"].keys())
    want.update(heroes["legends"].keys())
    reach = {uid: u.get("range", 0) for f in bal["factions"].values() for uid, u in f["units"].items()}
    reach.update({cid: c["attack"]["range"] for cid, c in heroes["classes"].items()})
    reach.update({lid: heroes["classes"][l["class"]]["attack"]["range"] for lid, l in heroes["legends"].items()})
    for i in sorted(want - set(ents)):
        errors.append(f"{i}: in data/ but has no art spec")
    for i in sorted(set(ents) - want):
        if ents[i]["cat"] != "builder":     # GDD v2.12 3.7: core/ and data/ still play v2.11
            errors.append(f"{i}: art spec for an id that data/ does not define")
    for i, e in ents.items():
        bt = e["body_type"]
        if not bt:
            errors.append(f"{i}: no body type in art_specs.json body_types")
        else:
            lo, hi = specs["body_types"][bt]["range"]
            if not lo <= e["h"] <= hi:
                errors.append(f"{i}: height {e['h']} H is outside the {bt} range {lo}-{hi}")
        cw, ch = e["canvas"]
        bw, bh = e["body"]
        ax, ay = e["anchor"]
        if not (0 <= ax <= cw and 0 <= ay <= ch - margin):
            errors.append(f"{i}: anchor {e['anchor']} is outside the canvas {cw}x{ch} or inside the floor margin")
        if bh > ay:
            errors.append(f"{i}: body height {bh} px does not fit above the anchor row {ay}")
        r = reach.get(i, 0)
        if 0 < r <= 1.5 and bw / 2 > r * A.PX_PER_WU and ax == cw // 2:
            errors.append(f"{i}: half its body ({bw / 2:.0f} px) is longer than its {r}-tile reach ({r * A.PX_PER_WU:.0f} px), so it needs a front anchor (ART_BIBLE.md 10.4)")
        if e.get("draw_cx") is not None and not (0 <= e["draw_cx"] - bw / 2 and e["draw_cx"] + bw / 2 <= cw):
            errors.append(f"{i}: body {bw} px around draw_cx {e['draw_cx']} does not fit the canvas {cw}")
        if e["anchor"] == [cw // 2, ch - 3] and bw > cw:
            errors.append(f"{i}: body width {bw} px is wider than the canvas {cw}")
        if bt != "machine":
            # headgear, hover or wings may add up to 0.6 H above the body height; 0.1 H below is rounding
            extra = bh - e["h"] * A.HUMAN_H_PX
            if extra < -0.1 * A.HUMAN_H_PX or extra > 0.6 * A.HUMAN_H_PX:
                warns.append(f"{i}: body {bh} px vs height {e['h']} H = {e['h'] * A.HUMAN_H_PX:.0f} px ({extra:+.0f} px of headgear, hover or wings)")
        for fam in e.get("vfx", []):
            if fam not in vfx:
                errors.append(f"{i}: VFX family '{fam}' is not in palette_vfx.json")
    for s in structs:
        if s["body"]:
            cw, ch = s["canvas"]
            if s["body"][1] > ch - margin or s["body"][0] > cw:
                errors.append(f"{s['id']}: body {s['body']} does not fit the {cw}x{ch} canvas with the floor margin")
    for e in list(ents.values()) + structs:
        m = manifest(e)
        if m is None:
            continue
        cw, ch = e["canvas"]
        if "px_per_wu" not in m:
            errors.append(f"{e['id']}: manifest.json has no px_per_wu (the pixel density it was drawn at)")
        elif to_regenerate(m):
            if m.get("regenerate"):
                regen.append(f"{e['id']}: made at {m['px_per_wu']} px per tile on {m['canvas'][0]}x{m['canvas'][1]}; "
                             f"the spec is {A.PX_PER_WU} px per tile on {cw}x{ch}")
            else:
                errors.append(f"{e['id']}: manifest at {m['px_per_wu']} px per tile, the spec at {A.PX_PER_WU}: generate it again, "
                              "or set 'regenerate' in its manifest (art is never scaled, ART_BIBLE.md 2.1)")
        else:
            anchor = e.get("anchor", [cw // 2, ch - 3])
            if m["canvas"] != e["canvas"] or m["anchor"] != anchor:
                warns.append(f"{e['id']}: manifest canvas {m['canvas']} and anchor {m['anchor']} differ from the spec's "
                             f"{e['canvas']} and {anchor} (a review finding)")
    return errors, warns, regen


def skill_rows(skills, heroes):
    owner = {}
    for cid, c in heroes["classes"].items():
        owner[c["signature"]] = (cid, "signature")
        for a in c["ascended"]:
            owner[a] = (cid, "ascended")
        owner[c["passive"]] = (cid, "passive")
        for p in c["pool"]:
            owner[p] = (cid, "pool")
    for lid, l in heroes["legends"].items():
        owner[l["skill"]] = (lid, "legend")
    rows = []
    for sid, s in skills.items():
        cid, kind = owner.get(sid, (s.get("class") or "?", s.get("kind", "?")))
        trig = s.get("trigger", {})
        trig = trig.get("type") if isinstance(trig, dict) else trig
        types = types_in(s.get("effects", []), [])
        if isinstance(s.get("target"), dict):
            types_in(s["target"], types)
        comps = []
        for t in types:
            c = COMPONENTS.get(t)
            if c and c not in comps:
                comps.append(c)
        if "modify_skill" in types and not comps:
            comps = ["variant of the modified skill"]
        if trig == "on_kill" and "impact" not in comps:
            comps.append("kill_burst")
        if kind == "signature":
            anim = "signature"
        elif kind == "legend":
            anim = "legend_signature"
        elif trig in ("cooldown", "on_skill") and kind == "pool" and any(c in comps for c in ("impact", "area_ring", "status_taunt", "heal_pulse")):
            anim = "cast"
        elif trig in ("on_hit", "every_n_hits"):
            anim = "attack overlay"
        else:
            anim = "-"
        effects = sorted(set(t for t in types if t not in NO_VFX or t in ("modifier", "modify_skill")))
        rows.append({"id": sid, "name": s.get("name", title(sid)), "owner": cid, "kind": kind,
                     "rarity": s.get("rarity", "-"), "trigger": trig or "-", "effects": effects,
                     "vfx": comps or ["none (passive number; no visual)"], "anim": anim})
    order = {"signature": 0, "ascended": 1, "passive": 2, "pool": 3, "legend": 4}
    rarity = {"core": 0, "common": 1, "rare": 2, "mythic": 3, "-": 4}
    rows.sort(key=lambda r: (r["owner"], order.get(r["kind"], 9), rarity.get(r["rarity"], 9), r["id"]))
    return rows


def unit_vfx(u):
    out = []
    ranged = u.get("range", 0) > 2.0 and u.get("atk") != "siege"   # the Pikeman's 1.5-tile pike is melee reach
    if ranged:
        out.append(f"projectile_{u['atk']}")
    elif u.get("atk") == "siege" and u.get("range", 0) > 2:
        out.append("projectile_siege")
    out.append(f"hit_{u['atk']}")
    if u.get("splash_n"):
        out.append(("aoe_burst" if ranged else "cleave_arc") + f" ({u['splash_n']} within {u.get('splash_r')})")
    if u.get("death_aoe"):
        out.append(f"death_burst ({u['death_aoe']} within {u.get('death_radius')})")
    if u.get("heal"):
        out.append("heal_pulse")
    if u.get("rot"):
        out.append("status_rot")
    if u.get("raise_on_kill"):
        out.append("raise")
    return out


def frames(anims):
    return sum(v[0] for v in anims.values() if isinstance(v, list))


def anim_str(anims):
    return ", ".join(f"{k} {v[0]}" for k, v in anims.items() if isinstance(v, list) and v[1] > 0)


def write(specs, bal, heroes, skills, ents, structs, warns, regen):
    L = []
    w = L.append
    w("# Bannerhold Asset Register")
    w("")
    w("Generated by `python tools/art/build_register.py` from `assets/manifests/art_specs.json`, `data/balance.json`, "
      "`data/heroes.json` and `data/skills.json`. Do not edit by hand: change the specs or the data and run the script again.")
    w("")
    w("**Status rule.** A status comes only from the asset's own `manifest.json` (`review_status`). An image without a manifest "
      "shows as *unreviewed*. Stages: " + " → ".join(LABEL[s] for s in STAGES) + ".")
    w("")
    started = [e["id"] for e in list(ents.values()) + structs if status_of(e) != LABEL["not_started"]]
    if started:
        w(f"**Started: {len(started)} assets** ({', '.join(started)}); every other launch asset below is *Not started*. "
          "The four concept PNGs in the repository root are mood images, not assets (ART_BIBLE.md 1.4).")
    else:
        w("**No game art exists in the repository yet.** Every launch asset below is *Not started*. "
          "The four concept PNGs in the repository root are mood images, not assets (ART_BIBLE.md 1.4).")
    w("")
    w(f"**Pixel density:** {A.PX_PER_WU} px per tile, H = {A.HUMAN_H_PX} px, logical view {A.VIEW[0]}×{A.VIEW[1]} "
      "(`art_specs.json` world; ART_BIBLE.md 8.1). Every size below is at that density.")
    w("")
    if regen:
        w(f"**To regenerate at {A.PX_PER_WU} px per tile ({len(regen)}):** made at an earlier density, kept as identity and style "
          "references, generated again and never upscaled (ART_BIBLE.md 2.1, 8.8; `regenerate` in each manifest).")
        w("")
        for x in regen:
            w(f"- {x}")
        w("")

    units = {i: e for i, e in ents.items() if e["cat"] not in ("hero", "legend")}
    n_anim = sum(len([a for a in e["anims"].values() if isinstance(a, list) and a[1] > 0]) for e in ents.values())
    n_frames = sum(frames(e["anims"]) for e in ents.values())
    n_struct_states = sum(len(s["states"]) for s in structs)
    w("## Summary")
    w("")
    w("| Group | Assets | Animations | Frames (one direction) |")
    w("|---|---:|---:|---:|")
    for label, cats in (("Troops, Tier 2, siege and Elites", ("troop_t1", "troop_t2", "siege", "elite")),
                        ("Hero classes", ("hero",)), ("Legends", ("legend",)), ("The builder (GDD v2.12)", ("builder",))):
        es = [e for e in ents.values() if e["cat"] in cats]
        w(f"| {label} | {len(es)} | {sum(len([a for a in e['anims'].values() if isinstance(a, list) and a[1] > 0]) for e in es)} | {sum(frames(e['anims']) for e in es)} |")
    w(f"| Structures (incl. Keep, Gate, Mint, Banner, Contract overlays) | {len(structs)} | {sum(len(s['anims']) for s in structs)} loops | {n_struct_states} state images |")
    w(f"| **Total characters** | **{len(ents)}** | **{n_anim}** | **{n_frames}** |")
    w("")
    w("GDD 13.4 estimated 34 troop types / 136 animations, 8 classes / 48, 4 Legends / 24 and 56 structures × 3 states. "
      "The register counts more because the Art Bible adds Elite and hero hit reactions, Elite and hero signature animations, the Boneling rise, "
      "hero deploy, the builder, and construction and destroyed states (ART_BIBLE.md 7.8, 11.1, 14.5). Troop hits are a shader (GDD v2.9), so they add no frames. ART_BIBLE.md 11.7 lists the cost-saving options.")
    w("")

    w("## 1. Launch units (troops, Tier 2, siege, Elites)")
    w("")
    for fid in bal["factions"]:
        w(f"### {title(fid)}")
        w("")
        w("| ID | Tier | Body type | Height | Body px | Canvas | Anchor | Animations (frames) | VFX from data | Status |")
        w("|---|---|---|---:|---|---|---|---|---|---|")
        for uid, u in bal["factions"][fid]["units"].items():
            e = ents[uid]
            shares = f" (on {e['shares']})" if e.get("shares") else ""
            fam = ", ".join(e.get("vfx", []))
            v = ", ".join(unit_vfx(u)) + (f"; families: {fam}" if fam else "")
            w(f"| `{uid}` | {e['cat'].replace('troop_', '').upper()}{shares} | {e['body_type']} | {e['h']:.2f} H | "
              f"{e['body'][0]}×{e['body'][1]} | {e['canvas'][0]}×{e['canvas'][1]} | {e['anchor'][0]},{e['anchor'][1]} | "
              f"{anim_str(e['anims'])} | {v} | {status_of(e)} |")
        w("")
    w("### The builder (GDD v2.12)")
    w("")
    w("The only unit the player controls; it cannot attack or be targeted, so it has no attack, hit or death (ART_BIBLE.md 7.8). "
      "One guild builder for every House. Not in `data/` yet: the simulation still plays v2.11.")
    w("")
    w("| ID | Faction | Body type | Height | Body px | Canvas | Anchor | Animations (frames) | Status |")
    w("|---|---|---|---:|---|---|---|---|---|")
    for i, e in ents.items():
        if e["cat"] == "builder":
            w(f"| `{i}` | {e['faction']} | {e['body_type']} | {e['h']:.2f} H | {e['body'][0]}×{e['body'][1]} | "
              f"{e['canvas'][0]}×{e['canvas'][1]} | {e['anchor'][0]},{e['anchor'][1]} | {anim_str(e['anims'])} | {status_of(e)} |")
    w("")

    w("## 2. Hero classes and Legends")
    w("")
    w("| ID | Class / home | Height | Body px | Canvas | Animations (frames) | VFX families | Status |")
    w("|---|---|---:|---|---|---|---|---|")
    for i, e in ents.items():
        if e["cat"] in ("hero", "legend"):
            who = e.get("class", e["id"]) + (f" / {e['faction']}" if e["cat"] == "legend" else " / no faction")
            w(f"| `{i}` | {who} | {e['h']:.2f} H | {e['body'][0]}×{e['body'][1]} | {e['canvas'][0]}×{e['canvas'][1]} | "
              f"{anim_str(e['anims'])} | {', '.join(e.get('vfx', []))} | {status_of(e)} |")
    w("")

    w("## 3. Hero skills → VFX components")
    w("")
    w("Derived from each skill's effect, trigger and target types in `data/skills.json` (mapping: ART_BIBLE.md 13.2). "
      "*Variant* means the skill changes another skill's numbers, so it re-tints or extends that skill's VFX instead of adding its own.")
    w("")
    rows = skill_rows(skills, heroes)
    owner = None
    for r in rows:
        if r["owner"] != owner:
            owner = r["owner"]
            w(f"### {title(owner)}")
            w("")
            w("| Skill | Kind | Rarity | Trigger | Gameplay effect types | VFX components | Animation | Status |")
            w("|---|---|---|---|---|---|---|---|")
        w(f"| {r['name']} (`{r['id']}`) | {r['kind']} | {r['rarity']} | {r['trigger']} | {', '.join(r['effects']) or '-'} | "
          f"{', '.join(r['vfx'])} | {r['anim']} | Not started |")
    w("")
    w(f"{len(rows)} skills in `data/skills.json`.")
    w("")

    w("## 4. Launch structures")
    w("")
    w("| ID | Name | Faction | Kind | Canvas | Footprint (tiles) | Height | States | Loops | Status |")
    w("|---|---|---|---|---|---|---:|---|---|---|")
    for s in structs:
        fp = f"{s['footprint'][0]}×{s['footprint'][1]}" if s.get("footprint") else "-"
        h = f"{s['h']:.1f} H" if s.get("h") else "-"
        w(f"| `{s['id']}` | {s['name']} | {s['faction']} | {s['kind']} | {s['canvas'][0]}×{s['canvas'][1]} | {fp} | {h} | "
          f"{', '.join(s['states'])} | {', '.join(s['anims'])} | {status_of(s)} |")
    w("")

    w("## 5. Shared launch assets")
    w("")
    w("| Asset group | Contents | Source of the list | Status |")
    w("|---|---|---|---|")
    shared = [
        ("Lane tilesets", f"Conclave arena path, verges, Banner ring, 4 faction base grounds ({A.PX_PER_WU}×{A.PX_PER_WU} tiles, 3 variants each + edges)", "GDD 3.1, 13.4; ART_BIBLE.md 16"),
        ("Environment props", "about 20: stands, braziers, banners, rubble, debris, crowd silhouettes", "GDD 13.4"),
        ("Projectiles", "arrow, bolt, light arrow, spectral arrow, ember harpoon, storm harpoon, arcane bolt (3 tints), boulder, Keep astral shot, tower bolts (4)", "data: every unit and tower with range above 2 tiles"),
        ("Hit sparks", "blade, pierce, arcane, siege, astral", "data: damage_matrix attack types"),
        ("Status icons", "stun, slow, taunt, Rot, bleed, burn, poison, shield, mark, Banner, Roaring Cheer, Iron Chant", "data/README.md effects; GDD 5.2, 6.3"),
        ("Blunder icons", "one per temperament blunder (8)", "data/temperaments.json; GDD 6.4"),
        ("Match-wide VFX", "Wrathfall, Breach, Siege Bells, Final Charge, Muster Bell, Home Ground stripe, spawn puff, Shrine raise (4)", "GDD 3.2-3.11"),
        ("Icons", "about 140: units, buildings, skills (116), relics (12), Edicts (12), resources, commands", "GDD 13.4; data files"),
        ("Portraits and crests", "8 classes × variants, 4 Legends, 4 faction crests, Conclave crest", "GDD 13.4"),
        ("UI kit", "9-slice frames, buttons, bars, radial menus, minimap strip, cursor, glyph sets", "GDD 12; ART_BIBLE.md 17"),
    ]
    for a, b, c in shared:
        w(f"| {a} | {b} | {c} | Not started |")
    w("")

    w("## 6. Reference sheets (ART_BIBLE.md Appendix A)")
    w("")
    w("| # | Sheet | File | Status |")
    w("|---|---|---|---|")
    for n, (name, fn) in enumerate(SHEET_LIST, 1):
        p = os.path.join(A.SHEETS, fn)
        st = "Concept created (spec sheet, blockouts, not final art)" if os.path.isfile(p) else "Not started"
        w(f"| {n} | {name} | `docs/art/reference_sheets/{fn}` | {st} |")
    w("")

    w("## 7. Expansion factions (not launch content)")
    w("")
    w("Roadmap factions come from GDD 7.8; proposed factions come from the Art Bible and are not approved. "
      "Only the palette and the written concept exist for each.")
    w("")
    fac = A.load_json(A.PALETTES, "palette_factions.json")["factions"]
    deliv = ["Concept sheet", "Palette", "Architecture", "Infantry", "Elite", "Siege", "Hero concepts", "Signature VFX",
             "Gameplay identity", "Unique mechanic", "Production estimate"]
    w("| Faction | Status | " + " | ".join(deliv) + " |")
    w("|---|---|" + "---|" * len(deliv))
    for fid, f in fac.items():
        if f["status"] == "launch":
            continue
        cells = []
        for d in deliv:
            if d == "Palette":
                cells.append("Concept created")
            elif d in ("Gameplay identity", "Unique mechanic", "Production estimate", "Concept sheet"):
                cells.append("Concept created (text)")
            else:
                cells.append("Not started")
        w(f"| {title(fid)} | {f['status']} | " + " | ".join(cells) + " |")
    w("")

    if warns:
        w("## 8. Spec warnings")
        w("")
        for x in warns:
            w(f"- {x}")
        w("")
    with open(os.path.join(A.DOCS_ART, "ASSET_REGISTER.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))


SHEET_LIST = [
    ("Master palette", "01_master_palette.png"),
    ("Launch faction overview", "02_launch_factions.png"),
    ("Roadmap faction overview (GDD 7.8)", "03_roadmap_factions.png"),
    ("Proposed faction overview (six)", "04_proposed_factions.png"),
    ("Additional recommended factions (two)", "05_additional_factions.png"),
    ("Master character scale", "06_master_scale.png"),
    ("Infantry comparison", "07_infantry_comparison.png"),
    ("Elite and giant comparison", "08_elite_giant_comparison.png"),
    ("Siege and building scale, base layout at 1x", "09_siege_building_scale.png"),
    ("Animation reference", "10_animation_reference.png"),
    ("Hero ability VFX reference", "11_hero_vfx_reference.png"),
    ("Faction VFX", "12_faction_vfx.png"),
    ("Building architecture", "13_building_architecture.png"),
    ("Environment and tileset", "14_environment_tileset.png"),
    ("UI and HUD", "15_ui_hud.png"),
]


def main():
    specs, bal, heroes, skills, vfx = load()
    ents = expand_entities(specs)
    structs = expand_structures(specs, bal)
    errors, warns, regen = check(specs, bal, heroes, ents, structs, vfx)
    for x in warns:
        print("  WARN  " + x)
    for x in regen:
        print("  REGEN " + x)
    if errors:
        print("\n".join("  ERROR " + e for e in errors))
        sys.exit(1)
    print(f"Specs OK at {A.PX_PER_WU} px per tile: {len(ents)} characters, {len(structs)} structures, {len(skills)} skills cover data/"
          + (f"; {len(regen)} assets to regenerate." if regen else "."))
    if "--check" not in sys.argv:
        os.makedirs(A.DOCS_ART, exist_ok=True)
        write(specs, bal, heroes, skills, ents, structs, warns, regen)
        print("Wrote docs/art/ASSET_REGISTER.md")


if __name__ == "__main__":
    main()
