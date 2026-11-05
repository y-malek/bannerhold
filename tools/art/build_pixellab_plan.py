#!/usr/bin/env python3
"""Write the PixelLab production plan for every launch asset (ART_BIBLE.md 21).

For each character, structure and shared asset it gives the PixelLab tool, the generation size, the palette and colour
budget, the style reference, the prompt, the animations or states, and the generation cost. It reads art_specs.json,
data/ and the palettes; costs use estimate_pixellab.py's rules.

Rules it applies:
- generation size: Pro Flash fills about 96 % of its canvas (21.1), so a master is generated at its visible size
  (spec body plus the 1 px outline on each side) / 0.96, rounded up to a multiple of 4 (Pro Flash accepts no other
  size), and import_pixellab.py pads it to the
  spec canvas. Asking for the spec canvas instead draws the figure too big
- palette: the faction subset check_sprites.py allows (guildhall-256, outline #101E39, team A ramp); max_colors is the
  tier budget (2.6, palette_factions.json colour_budget)
- team slot on the body as well as on forward gear (4.4, Appendix B #21), in the team A blue
- style reference: an owner concept in source/concept_*.png, then the asset's earlier master (identity only); every
  other asset waits for its faction's approved golden master (21.2, 21.6)
- prompts carry no pixel sizes: the canvas sets the size

Writes:
- docs/art/PIXELLAB_PLAN.md
- assets/manifests/pixellab_plan.json
- the "Next generation" block of every existing asset's prompt.md, between the plan markers; the history below stays

Usage:
    python tools/art/build_pixellab_plan.py
"""
import glob
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artlib as A  # noqa: E402
import build_register as R  # noqa: E402
import check_sprites as C  # noqa: E402
import estimate_pixellab as E  # noqa: E402

FILL = 0.96
GOLDEN = ["squire", "boneling", "captain_rook", "skullsplitter", "bone_colossus", "war_mammoth", "squire_hall"]
OUT_MD = os.path.join(A.DOCS_ART, "PIXELLAB_PLAN.md")
OUT_JSON = os.path.join(A.MANIFESTS, "pixellab_plan.json")
START, END = "<!-- plan:start", "<!-- plan:end -->"
STYLE_NOTE = "same design and proportions; ignore its pixel size and its colours"
OPTIONS = {"color_palette": False, "outline": True, "detail": True, "shading": True}

# ART_BIBLE.md 6.1-6.4 (people) and 14.1 (architecture)
FACTION = {
    "sunmarch": {"name": "Sunmarch", "who": "a Sunmarch soldier of the Sunlit Order",
                 "materials": "polished cool steel plate, an ivory surcoat, gold trim on the top planes, navy cloth",
                 "shape": "rectangles and verticals",
                 "arch": ["pale dressed stone", "gilded bronze fittings", "navy slate roofs, tall and pitched, with spires",
                          "tall arched windows with warm light", "square doors with a sun lintel", "plinths and steps",
                          "tall narrow ivory banners with a gold sun", "the sun disc and lantern cages"],
                 "damage": "clean breaks and fallen masonry"},
    "marrowkin": {"name": "Marrowkin", "who": "a Marrowkin undead of the Bone Court",
                  "materials": "warm dirty bone, charcoal and burgundy shrouds, rusted iron",
                  "shape": "thin, jagged, uneven lines and tattered hems",
                  "arch": ["cold crypt stone", "bone lattice and ribs", "flat mausoleum cornices and broken slate",
                           "narrow slit windows with a cyan glow", "pointed arch doors", "cracked plinths and tomb slabs",
                           "tattered burgundy shrouds", "skull keystones and ribcages"],
                  "damage": "crumbling stone with bones spilling out"},
    "goldbanner": {"name": "Goldbanner", "who": "a Goldbanner Company mercenary",
                   "materials": "boiled leather, a cream padded jack, crimson and magenta cloth, copper fittings, cool munitions steel",
                   "shape": "mixed, practical, mismatched gear",
                   "arch": ["a timber frame", "canvas pavilions", "striped crimson and cream canvas roofs",
                            "shuttered square windows with lamplight", "tent flaps and wide yard gates", "stakes and crates",
                            "striped company pennants", "coins, seals and stripes"],
                   "damage": "torn canvas and splintered timber"},
    "brimhorn": {"name": "Brimhorn", "who": "a Brimhorn clan warrior, a burly human of the fire mountains (not an orc, not a dwarf) with a human face under the helm",
                 "materials": "dark brown hide and fur, blackened iron, cream horn, ember orange war paint",
                 "shape": "horned helms and spiked iron bands",
                 "arch": ["rough basalt blocks", "blackened iron bands and spikes", "hide over stone with horned gables",
                          "forge mouths with an orange glow", "low iron-bound doors", "raw rock with magma seams",
                          "hide standards with horns", "ram horns and totems"],
                 "damage": "cracks that glow and leak magma"},
    "conclave": {"name": "Conclave", "arch": ["worn grey stone", "bronze fittings", "no roof", "none", "none",
                                              "a ring of stone slabs", "a cream Conclave banner", "the Conclave crown"],
                 "damage": "chipped stone"},
}
BODY = {
    "tiny": "A tiny hunched figure with an oversized head",
    "human": "Human proportions, chunky and stylised",
    "human_tall": "A tall figure with a soldier's head size: the height comes from the body",
    "human_heavy": "A wide heavy body, broad shoulders, a low centre of mass",
    "elite_fighter": "An elite fighter, richer trim than a soldier",
    "mounted": "A rider on a horse, both in side view",
    "large_beast": "A huge creature with a small head",
    "golem": "A towering golem: a small head on a huge body",
    "machine": "The whole engine in side view, its crew small beside it",
}
TEAM = {
    "tiny": "a bright blue rag tied at the waist",
    "machine": "bright blue pennants on the frame",
    "mounted": "a bright blue stripe on the horse's caparison and a blue sash on the rider",
    "large_beast": "a bright blue cloth banner on the body",
    "golem": "a bright blue cloth banner hanging on the body",
}
SIEGE_ATTACK = {
    "trebuchet": "the arm swings and the sling releases a boulder",
    "ram": "the ram head swings back and strikes",
    "stitch_giant": "an overhead slam with the tombstone maul",
    "war_mammoth": "a tusk thrust and a stomp",
}
# ART_BIBLE.md C.6 and C.7 (the 1x review of the golden masters) and Appendix B #11, #21
FIXES = {
    "squire": "Put a blue stripe down the ivory surcoat as well as the blue shield face, so the team colour shows in a clinch. Clean pixel clusters, no noise.",
    "boneling": "Draw the bones in warm bone and khaki, never green or teal, with no checker dithering; the team colour is a blue rag at the waist.",
    "captain_rook": "Make the sash and the coat lining the blue team colour; keep the magenta plume, the clearest hero read.",
    "skullsplitter": "Make the curled ram horns big and clear, the strongest shape on the head; the shoulder plate must not read as a face; in the idle the cleaver is held upright or rests on the shoulder, so it fits the frame.",
    "bone_colossus": "Fill the frame height: it is the tallest unit, nearly three soldiers tall.",
    "war_mammoth": "Iron caps on the tusk tips; a symmetric banner emblem, so it mirrors.",
    "squire_hall": "An infantry hall with weapon racks on the front wall and two blue banners, not a chapel: no pointed central gable.",
}
ANIM = {
    "idle": "breathing and a small weight shift; loops",
    "walk": "a walk cycle facing right; loops, feet planted on each contact",
    "hit": "flinches back from a blow",
    "death": "falls and collapses on the ground",
    "rise": "claws up out of the ground",
    "cast": "raises a hand and casts",
    "deploy": "steps forward into the fight and readies",
    "build": "strikes a stake with the mallet, building; loops (repair plays it too)",
}
STATE = {
    "construct": "the same building half built: a wooden scaffold over its lower half",
    "d50": "the same building at half health: cracks, a missing roof section, smoke",
    "d25": "the same building badly damaged: holes, fire, falling debris",
    "destroyed": "the same building destroyed: rubble on its plot, {damage}",
    "neutral": "the banner in neutral cream",
    "team_a": "the banner in the team blue",
    "team_b": "the banner in the team red",
}
LOOP = {
    "idle_loop": "flags wave and lights flicker", "spawn_pulse": "the door flag snaps as a unit marches out",
    "attack": "fires from the top", "trigger": "the monument flares", "raise": "the shrine flares and raises the fallen",
    "income": "a coin glints over the sign", "breach_loop": "the wards shatter and the outline flashes",
    "wave": "the banner waves", "capture": "the banner swings to the holder's colour",
}


def up4(x):
    """Round up to a multiple of 4: Pro Flash refuses other sizes (seen in the Gate 3 benchmark, 2026-11-05)."""
    n = math.ceil(x - 1e-9)
    return -(-n // 4) * 4


def gen_size(body, canvas):
    """Visible size / FILL, rounded up to a multiple of 4, never above the spec canvas (itself rounded down to 4).
    Rounding to the nearest multiple was tried and rejected (2026-11-05): Pro Flash often fills well under FILL (the
    Gate 3 Ironjaw and Ash Shaman filled 82 % of 44 px), so rounding down would make short figures shorter."""
    return [min(up4((body[i] + 2) / FILL), canvas[i] // 4 * 4) for i in (0, 1)]


def clean(sil):
    s = re.sub(r"\s*(to\s+)?\d+\s*px", "", sil).strip().rstrip(".")
    return s[:1].upper() + s[1:] + "."


def budget(cat, kind=None):
    b = A.load_json(A.PALETTES, "palette_factions.json")["colour_budget"]
    if kind == "keep":
        return b["keep"]
    return b[C.TIER_BUDGET.get(cat, "structure")]


def palette(fid, eid):
    return sorted(C.faction_allowed(fid, eid))


def palette_name(e):
    return e["faction"] if e["faction"] in FACTION and e["faction"] != "conclave" else \
        ("guild" if e["cat"] == "builder" else f"guild + {e.get('class', e['id'])}")


TEAM_RAMP = {"#1E2E77", "#3774D4", "#7ECFF6"}   # palette_factions.json teams.a


def sig_colours(e):
    """A hero class's or Legend's signature colours (palette_factions.json hero_classes)."""
    hc = A.load_json(A.PALETTES, "palette_factions.json")["hero_classes"]["classes"]
    cls = e["id"] if e.get("cat") == "hero" else e.get("class")
    return [h.upper() for h in hc.get(cls, {}).get("signature", [])]


def refs(e):
    """Style references for the master, best first: owner concepts, then the asset's earlier still."""
    d = R.asset_dir(e)
    out = [p.replace("\\", "/") for p in sorted(glob.glob(os.path.join(A.ROOT, d, "source", "concept_*.png")))]
    out = [os.path.relpath(p, A.ROOT).replace("\\", "/") for p in out]
    if os.path.exists(os.path.join(A.ROOT, d, "master.png")):
        man = os.path.join(A.ROOT, d, "manifest.json")
        density = A.load_json(man).get("px_per_wu") if os.path.exists(man) else A.PX_PER_WU
        if density == A.PX_PER_WU:
            out.append(f"{d}/master.png".replace("\\", "/"))
        else:
            # v1.5 (21.7): never a reference smaller than the target; a 16 px still shrank the Squire to 24 of 34 px
            out.append(f"the {density} px still in `{d.replace(chr(92), "/")}/master.png` guides identity in words only, never as an image (ART_BIBLE.md 21.7)")
    # After the owner's concept: the shared skeleton (GDD 13.3), else the faction's owner-reviewed masters (13.5 #1)
    if e.get("shares"):
        out.append(f"the approved `{e['shares']}` master (same skeleton, GDD 13.3)")
    elif e["id"] not in GOLDEN:
        out += reviewed_masters(e) or [f"the approved {palette_name(e)} golden master, once the golden sample passes (ART_BIBLE.md 21.6)"]
    return out


def reviewed_masters(e):
    """The owner-reviewed masters the asset should match (GDD 13.5 #1), by tier:
    - a troop, Elite or siege engine: its own faction's reviewed units, never a Legend or a hero. A Legend is made to
      stand out (owner, 2026-11-05: Valen "more majestic and unique than the other units"), so its gold and wings
      must not become a soldier's style;
    - a hero class or the builder (no faction, GDD 8.1): the reviewed Legends and heroes, the nearest human-sized finish;
    - a Legend: the reviewed Legends and heroes, and its own faction's units (its home palette and regalia, Bible 7.4);
    - a building: the reviewed buildings, any faction (they set the camera and finish, not the architecture)."""
    structure = e["cat"] == "structure"
    heroic = ("hero", "legend")
    out = []
    for p in sorted(glob.glob(os.path.join(A.ROOT, "assets", "**", "manifest.json"), recursive=True)):
        m = A.load_json(p)
        if m.get("review_status") not in ("reviewed", "integrated", "tested") or m.get("px_per_wu") != A.PX_PER_WU:
            continue
        if (m.get("category") == "structure") != structure:
            continue
        if not structure:
            same_faction = m.get("faction") == e.get("faction")
            m_heroic = m.get("category") in heroic
            if e.get("cat") in ("hero", "builder"):
                ok = m_heroic
            elif e.get("cat") == "legend":
                ok = m_heroic or same_faction
            else:
                ok = same_faction and not m_heroic
            if not ok:
                continue
        d = os.path.relpath(os.path.dirname(p), A.ROOT).replace("\\", "/")
        if d == R.asset_dir(e).replace("\\", "/"):
            continue
        out.append(f"{d}/master.png")
    return out


def attack_desc(e, units, classes):
    if e["cat"] == "builder":
        return None
    if e["cat"] in ("hero", "legend"):
        a = classes[e.get("class", e["id"])]["attack"]
        return "shoots or casts at range" if a["range"] > 2 else "a heavy strike with its weapon"
    if e["id"] in SIEGE_ATTACK:
        return SIEGE_ATTACK[e["id"]]
    u = units.get(e["id"], {})
    if u.get("heal"):
        return "raises its focus and heals an ally"
    if u.get("range", 0) > 2:
        return "draws and shoots" if u.get("atk") == "pierce" else "casts a bolt forward"
    return "a wide sweeping strike with its weapon" if u.get("splash_n") else "a forward strike with its weapon"


def char_prompt(e, heroes, skills):
    f = FACTION.get(e["faction"], {})
    cat, bt = e["cat"], e["body_type"]
    name = heroes["legends"][e["id"]]["name"] if cat == "legend" else \
        heroes["classes"][e["id"]]["name"] if cat == "hero" else "The Architect" if cat == "builder" else R.title(e["id"])
    if cat == "builder":
        who = "the guild's master builder, a human worker"
    elif cat == "hero":
        c = heroes["classes"][e["id"]]
        who = f"a mercenary hero of the guild, a {c['role']}, factionless: neutral guild leathers and steel with its class colour"
    elif cat == "legend":
        c = heroes["classes"][e["class"]]
        who = f"a legendary {c['name']} ({c['role']}) of the {f['name']} House"
    elif bt == "machine":
        who = f"a {f['name']} siege engine"
    elif bt in ("large_beast", "golem"):
        who = f"a huge {f['name']} creature"
    elif bt == "mounted":
        who = f"a {f['name']} rider"
    else:
        who = f["who"]
    tier = {"troop_t2": f"; the Tier 2 upgrade of the {R.title(e.get('shares', ''))}: the same skeleton with heavier gear",
            "elite": "; an Elite unit with richer trim and an Elite plume or pennant",
            "siege": "; a siege unit"}.get(cat, "")
    pose = "at rest" if bt == "machine" else "standing, a mallet in hand" if cat == "builder" else "standing ready"
    look = e.get("look")
    parts = [f"{name}, {who}{tier}.",
             "Full body, side view facing right, low top-down three-quarter camera" + ("." if look else f", {pose}.")]
    if look:
        parts.append(look)
    else:
        parts += [BODY.get(bt, BODY["human"]) + ".", clean(e["sil"])]
    if e["id"] in C.HOVER:
        parts.append("Floating above the ground; its shadow stays on the ground.")
    if f.get("materials") and cat not in ("hero", "builder") and not look:
        parts.append(f["materials"][:1].upper() + f["materials"][1:] + f"; shape language: {f['shape']}.")
    team = "a bright blue tabard and cap" if cat == "builder" else \
        "a bright blue sash and coat or cape lining" if cat in ("hero", "legend") else \
        TEAM.get(bt, "a bright blue sash or tabard stripe across the chest and a blue back piece")
    if not (look and "blue" in look):
        parts.append(f"Team colour: {team}, as a clear bright blue patch.")
    if not (set(sig_colours(e)) & TEAM_RAMP):
        # v1.5 (21.7, 22.1): a generated blue glow or blue steel lands on the team ramp and turns red on the enemy
        parts.append("No blue glow, blue steel or blue magic anywhere except the team colour.")
    if e["id"] in FIXES:
        parts.append(FIXES[e["id"]])
    tail = "a tool in hand, never a weapon, " if cat == "builder" else "" if bt == "machine" else "an oversized readable weapon, "
    parts.append(f"Chunky stylised proportions, {tail}a simple clean silhouette, 1 pixel dark navy outline, transparent background.")
    return name, " ".join(parts)


def characters(specs, bal, heroes, skills):
    units = {uid: u for f in bal["factions"].values() for uid, u in f["units"].items()}
    sigs = {s["class"]: s["name"] for s in skills.values() if s["slot"] == "signature"}
    out = []
    for e in R.expand_entities(specs).values():
        name, prompt = char_prompt(e, heroes, skills)
        canvas, gen = e["canvas"], gen_size(e["body"], e["canvas"])
        obj = e["id"] in E.OBJECTS
        steps = [{"step": "master still", "tool": "create_image_pro_flash", "size": gen, "cost": E.image_cost(max(gen))}]
        steps.append({"step": "one-direction object (animate_object)" if obj else "character from the still (rotations)",
                      "tool": "create_object_pro_flash (source_image_id)" if obj else "create_character_pro_flash (source image)",
                      "size": canvas, "cost": 0 if obj else E.rotation_cost(max(canvas))})
        cls = e.get("class", e["id"])
        for an, v in e["anims"].items():
            if not (isinstance(v, list) and v[0] > 1):
                continue
            desc = attack_desc(e, units, heroes["classes"]) if an == "attack" else \
                f"signature skill {sigs.get(cls, '')}: wind-up, action, recover" if an == "signature" else \
                f"Legend signature {skills[heroes['legends'][e['id']]['skill']]['name']}" if an == "legend_signature" else \
                ANIM.get(an, an)
            steps.append({"step": f"{an} {v[0]} frames at {v[1]} fps", "tool": "animate_object (v3)" if obj else
                          "animate_character (custom v3) from the saved character", "size": canvas, "prompt": desc,
                          "cost": E.anim_cost(canvas[0], canvas[1], v[0])})
        out.append({"id": e["id"], "name": name, "faction": e["faction"], "cat": e["cat"], "h": e["h"],
                    "status": R.status_of(e), "batch": 0 if e["id"] in GOLDEN else 1, "spec_canvas": canvas,
                    "anchor": e["anchor"], "generation": {"tool": "create_image_pro_flash", "width": gen[0], "height": gen[1],
                    "no_background": True, "max_colors": budget(e["cat"]), "palette": palette_name(e),
                    "style_options": OPTIONS, "style_image": refs(e), "style_note": STYLE_NOTE, "description": prompt},
                    "steps": steps, "cost": sum(s["cost"] for s in steps), "folder": R.asset_dir(e).replace("\\", "/"),
                    "palette_hex": palette(e["faction"], e["id"])})
    return out


def hook(st, units):
    kind, unit = st["kind"], st.get("unit")
    u = units.get(unit, {})
    sub = "caster" if u.get("heal") or (u.get("range", 0) > 2 and u.get("atk") == "arcane") else \
        "archer" if u.get("range", 0) > 2 else "infantry"
    t2 = {"infantry": "a banner tower", "archer": "a gallery", "caster": "a spire or brazier"}[sub]
    base = {"infantry": "an infantry barracks: a wide hall with weapon racks",
            "archer": "an archer barracks: a long hall with target butts", "caster": "a caster barracks: a small sanctuary"}[sub]
    return {"barracks": base, "barracks_t2": f"{base}, with {t2} added",
            "workshop": f"a siege workshop: a yard with the {R.title(unit or '')}'s arm or head showing over the wall",
            "tower": "a defence tower: tall and narrow, its attack origin at the top", "sanctum": "an open-air monument",
            "shrine": "the faction shrine, the tallest structure after the Keep",
            "elite_hall": f"a walled compound with the sign of its Elite, the {R.title(unit or '')}",
            "mint": "a small treasury with a coin sign",
            "keep": "the faction Keep: a fortress about six soldiers tall, flags and lights on top",
            "gate": "the faction Gate: two gate towers and a raised portcullis spanning a road",
            "banner": "the Conclave Banner on a tall pole in a worn stone ring"}.get(kind, kind)


def structures(specs, bal):
    units = {uid: u for f in bal["factions"].values() for uid, u in f["units"].items()}
    looks = specs["structures"].get("looks", {})
    out = []
    for st in R.expand_structures(specs, bal):
        f = FACTION[st["faction"]]
        canvas = st["canvas"]
        st.setdefault("anchor", [canvas[0] // 2, canvas[1] - 3])
        body = st["body"] or [canvas[0] - 4, canvas[1] - 4]
        gen = gen_size(body, canvas)
        img = E.image_cost(max(gen))
        if st["kind"] == "overlay":
            barracks = st["id"].replace("veteran_contract_", "")
            prompt = (f"Edit of the approved `{barracks}` master: add a Goldbanner company banner over the door and gold trim; "
                      "nothing else changes.")
            steps = [{"step": "overlay edit", "tool": "edit_image_pro_flash", "size": gen, "cost": img}]
        else:
            a = f["arch"]
            fw, fh = st["footprint"] or [2, 2]
            look = looks.get(st["id"])
            design = look or (f"{a[0][:1].upper() + a[0][1:]} with {a[1]}, {a[2]}, {a[3]}, {a[4]}, {a[5]}; {a[6]}; "
                              f"motif: {a[7]}.")
            team = "" if (look and "blue" in look) or st["kind"] == "banner" else " Team colour: bright blue banners and roof pennants."
            view = "Three-quarter top-down view" if st["kind"] == "banner" else                 "Three-quarter top-down view, its roof and front wall visible, the front wall square to the camera, never corner-on"
            fix = f" {FIXES[st['id']]}" if st["id"] in FIXES else ""
            prompt = (f"{st['name']}, a {f['name']} building: {hook(st, units)}. {design}{fix} {view}, "
                      f"standing on a {fw}x{fh}-tile plot.{team} "
                      "1 pixel dark navy outline, transparent background.")
            states = st["states"]
            first = "full" if "full" in states else states[0]
            cut = "; cut into three Y-sorted pieces after import (ART_BIBLE.md 14.6)" if st["kind"] == "gate" else ""
            steps = [{"step": f"{first} (master still{cut})", "tool": "create_image_pro_flash", "size": gen, "cost": img}]
            for s in states:
                if s != first:
                    steps.append({"step": f"{s} state", "tool": "edit_image_pro_flash on the master", "size": gen,
                                  "prompt": STATE.get(s, s).format(damage=f["damage"]), "cost": img})
            for an, v in st["anims"].items():
                if isinstance(v, list) and v[0] > 1:
                    steps.append({"step": f"{an} {v[0]} frames at {v[1]} fps", "tool": "animate_object (v3) on the master",
                                  "size": canvas, "prompt": LOOP.get(an, an), "cost": E.anim_cost(canvas[0], canvas[1], v[0])})
        e = {"id": st["id"], "faction": st["faction"], "cat": "structure"}
        out.append({"id": st["id"], "name": st["name"], "faction": st["faction"], "cat": "structure", "kind": st["kind"],
                    "status": R.status_of(dict(st, cat="structure")), "batch": 0 if st["id"] in GOLDEN else 1,
                    "spec_canvas": canvas, "anchor": st["anchor"], "generation": {"tool": "create_image_pro_flash",
                    "width": gen[0], "height": gen[1], "no_background": True,
                    "max_colors": budget("structure", st["kind"]), "palette": st["faction"], "style_options": OPTIONS,
                    "style_image": refs(dict(e, body_type=None)), "style_note": STYLE_NOTE, "description": prompt},
                    "steps": steps, "cost": sum(s["cost"] for s in steps), "folder": R.asset_dir(dict(st, cat="structure")).replace("\\", "/"),
                    "palette_hex": palette(st["faction"], st["id"])})
    return out


def shared(specs, n_sprites):
    out = []
    for item in specs["shared_assets"]:
        n = E.shared_count(item, n_sprites)
        each = E.shared_cost(item)
        out.append(dict(item, how_many=n, cost_each=each, cost=n * each))
    return out


def size(s):
    return f"{s[0]}×{s[1]}"


def md_asset(a):
    gen = a["generation"]
    lines = [f"### `{a['id']}`: {a['name']}", "",
             f"{FACTION.get(a['faction'], {}).get('name', a['faction'].title())} · {a['cat']} · status: {a['status']}"
             + (" · **batch 0, golden sample**" if a["batch"] == 0 else ""), "",
             "| Step | Tool | Size | Generations |", "|---|---|---|---:|"]
    for s in a["steps"]:
        what = s["step"] + (f": {s['prompt']}" if s.get("prompt") else "")
        lines.append(f"| {what} | {s['tool']} | {size(s['size'])} | {s['cost']} |")
    lines += [f"| **Total** | | spec canvas {size(a['spec_canvas'])}, anchor {a['anchor'][0]},{a['anchor'][1]} | "
              f"**{a['cost']}** (×2.5 with retries: {math.ceil(a['cost'] * E.RETRIES)}) |", "",
              f"- **Master:** {size([gen['width'], gen['height']])}, palette `{gen['palette']}` "
              f"({len(a['palette_hex'])} colours, section 2), `max_colors` {gen['max_colors']}.",
              "- **Style reference:** " + ("; ".join(f"`{r}`" if r.endswith(".png") else r for r in gen["style_image"])
                                           if gen["style_image"] else "none: this is a first master; it sets the faction's style")
              + (f" ({STYLE_NOTE})" if any(r.endswith(".png") for r in gen["style_image"]) else ""), "",
              f"> {gen['description']}", ""]
    return lines


def prompt_block(a):
    gen = a["generation"]
    params = {k: gen[k] for k in ("width", "height", "no_background", "max_colors")}
    params["style_options"] = gen["style_options"]
    imp = f"python tools/art/import_pixellab.py <raw.png> --id {a['id']} --out {a['folder']}/master.png"
    then = "\n".join(f"{i}. {s['step']}" + (f": {s['prompt']}" if s.get("prompt") else "") + f" ({s['tool']}, {s['cost']})"
                     for i, s in enumerate(a["steps"][1:], 1))
    style = "; ".join(f"`{r}`" if r.endswith(".png") else r for r in gen["style_image"]) or "none"
    return "\n".join([
        f"{START}: written by tools/art/build_pixellab_plan.py from art_specs.json; change the specs, not this block -->",
        "## Next generation (ART_BIBLE.md v1.4: 24 px per tile, guildhall-256)", "",
        f"PixelLab MCP `create_image_pro_flash` at {size([gen['width'], gen['height']])} (the visible size / 0.96; "
        f"`import_pixellab.py` pads it to the {size(a['spec_canvas'])} spec canvas). {a['steps'][0]['cost']} generations for "
        f"the still, {a['cost']} for the asset with its {'states and loops' if a['cat'] == 'structure' else 'animations'}.", "",
        "### Description", "", gen["description"], "",
        "### Parameters", "", "```json", json.dumps(params, indent=1), "```", "",
        f"`palette`: the {gen['palette']} subset of guildhall-256 that `check_sprites.py` allows ({len(a['palette_hex'])} colours: "
        "the outline #101E39 and the team A ramp included, so the blue cloth becomes the team slot):", "",
        "`" + " ".join(a["palette_hex"]) + "`", "",
        f"`style_image`: {style}. Usage note: \"{STYLE_NOTE}\".", "",
        "### Import", "", "```bash", imp, "```", "",
        "### Then", "", then or "Nothing: a still.", END, ""])


def write_prompt(a):
    path = os.path.join(A.ROOT, a["folder"], "prompt.md")
    if not os.path.exists(path):
        return False
    s = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    block = prompt_block(a)
    if START in s:
        s = s[:s.index(START)] + block + "\n" + s[s.index(END) + len(END):].lstrip("\n")
    else:
        title, _, rest = s.partition("\n")
        rest = re.sub(r"^## ", "### ", rest.strip("\n"), flags=re.M)
        s = (f"{title}\n\n{block}\n## History: the 2026-10-31 generation (16 px per tile, BLK-NX64; superseded by the "
             f"section above)\n\n{rest}\n")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s)
    return True


def write_md(chars, structs, shared_items, palettes):
    groups = {}
    for a in chars + structs:
        groups.setdefault("Characters" if a["cat"] != "structure" else "Buildings", 0)
        groups["Characters" if a["cat"] != "structure" else "Buildings"] += a["cost"]
    for s in shared_items:
        groups[s["group"]] = groups.get(s["group"], 0) + s["cost"]
    total = sum(groups.values())
    L = ["# Bannerhold PixelLab Plan", "",
         "Generated by `python tools/art/build_pixellab_plan.py` from `assets/manifests/art_specs.json`, `data/` and the "
         "palettes. Do not edit by hand. The same plan, for a generation session, is `assets/manifests/pixellab_plan.json`; "
         "each existing asset's `prompt.md` carries its own block.", "",
         f"**Pixel density:** {A.PX_PER_WU} px per tile, H = {A.HUMAN_H_PX} px (ART_BIBLE.md 2.1, 8.1). Units and buildings "
         "from 48 px to at most 256 px.", "",
         "## 1. How to use it", "",
         "1. **Order:** the golden sample first (batch 0, section 3). Nothing else is generated before it passes the owner's "
         "review at 1080p (ART_BIBLE.md 8.8, 21.6). Then one faction at a time: its troops, then its buildings, then the shared assets.",
         "2. **Master still:** `create_image_pro_flash` at the size given, with the palette, `max_colors`, style reference and "
         "description given. Pro Flash fills about 96 % of its canvas, so the size is the visible size / 0.96, not the spec "
         "canvas: asking for the spec canvas draws the figure too big (ART_BIBLE.md 21.1).",
         "3. **Import:** `tools/art/import_pixellab.py` snaps to the faction palette, fits the colour budget, sets the outline "
         "and team codes and pads to the spec canvas with the feet on the anchor. Then the hand pass and `check_sprites.py` (21.2).",
         "4. **Animate from the saved character or object**, never from a new generation (GDD 13.5 #4). Save every PixelLab "
         "id in the manifest.",
         "5. **Style references:** an owner concept in `source/concept_*.png` guides the design only; it never ships and is "
         "never traced (ART_BIBLE.md 21.5). Pro Flash refuses a `style_image` larger than its canvas, so the concept is "
         "**described in the prompt** (its hair, gear, pose and colours), not passed as an image; a reviewed master "
         "may go in as `style_image` only when it fits the canvas and isn't smaller than the target (21.7). The crops come "
         "from the owner's concept sheets "
         "(`docs/art/proposals/owner-brief-2026-11-01/concepts/README.md`, which also says what not to take from them). "
         "After the golden sample, a faction's owner-reviewed masters are the style reference for the rest of it. A "
         "building listed with another House's reviewed master takes only the camera, finish and states from it: its "
         "architecture is its own House's (14.1).",
         "6. **Costs** are PixelLab's cost bands of 2026-11-01, before retries; plan ×2.5 (GDD 14.1). "
         "`tools/art/estimate_pixellab.py` prices the master on the spec canvas, so it is the upper bound.", "",
         "## 2. Palettes (guildhall-256 subsets that check_sprites.py allows)", ""]
    for name, hexes in palettes.items():
        L.append(f"- **{name}** ({len(hexes)}): `{' '.join(hexes)}`")
    L += ["", "Colour budgets per sprite (`max_colors`): " + ", ".join(
        f"{k} {v}" for k, v in A.load_json(A.PALETTES, "palette_factions.json")["colour_budget"].items()) + ".", "",
          "## 3. Batch 0: the golden sample", ""]
    for a in [x for x in chars + structs if x["batch"] == 0]:
        L += md_asset(a)
    def sub_section(title, rows):
        out = [title, ""]
        for a in rows:
            out += ["#" + x if x.startswith("### ") else x for x in md_asset(a)]
        return out
    L += ["## 4. Characters", ""]
    for n, fid in enumerate(["sunmarch", "marrowkin", "goldbanner", "brimhorn"], 1):
        L += sub_section(f"### 4.{n} {FACTION[fid]['name']} units", [a for a in chars if a["batch"] and a["faction"] == fid
                                                                      and a["cat"] not in ("hero", "legend", "builder")])
    L += sub_section("### 4.5 Heroes, Legends and the builder",
                     [a for a in chars if a["batch"] and a["cat"] in ("hero", "legend", "builder")])
    L += ["## 5. Buildings", ""]
    for n, fid in enumerate(["sunmarch", "marrowkin", "goldbanner", "brimhorn", "conclave"], 1):
        L += sub_section(f"### 5.{n} {FACTION[fid]['name']}", [a for a in structs if a["batch"] and a["faction"] == fid])
    L += ["## 6. Shared assets", "", "| Group | What | How many | Tool | Each | Generations | Prompt template |",
          "|---|---|---:|---|---:|---:|---|"]
    for s in shared_items:
        L.append(f"| {s['group']} | {s['what']} | {s['how_many']} | {s['tool']} | {s['cost_each']} | {s['cost']:,} | {s['prompt']} |")
    L += ["", "## 7. Totals", "", "| Group | Before retries | With ×2.5 |", "|---|---:|---:|"]
    for g, v in groups.items():
        L.append(f"| {g} | {v:,} | {math.ceil(v * E.RETRIES):,} |")
    L += [f"| **Total** | **{total:,}** | **{math.ceil(total * E.RETRIES):,}** |", "",
          "Plans and what they cover: `docs/BUDGET.md`.", ""]
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    return total


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    specs, bal, heroes, skills, _vfx = R.load()
    chars = characters(specs, bal, heroes, skills)
    structs = structures(specs, bal)
    items = shared(specs, len(chars) + len(structs))
    palettes = {}
    for a in chars + structs:
        palettes.setdefault(a["generation"]["palette"], a["palette_hex"])
    total = write_md(chars, structs, items, palettes)
    plan = {"generated_by": "tools/art/build_pixellab_plan.py", "px_per_wu": A.PX_PER_WU, "fill": FILL,
            "retries": E.RETRIES, "palettes": palettes,
            "assets": [{k: v for k, v in a.items() if k != "palette_hex"} for a in chars + structs], "shared": items,
            "total_before_retries": total}
    with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(plan, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    done = [a["id"] for a in chars + structs if write_prompt(a)]
    print(f"Wrote {os.path.relpath(OUT_MD, A.ROOT)} and {os.path.relpath(OUT_JSON, A.ROOT)}: {len(chars)} characters, "
          f"{len(structs)} structures, {len(items)} shared groups, {total:,} generations before retries.")
    print(f"Refreshed prompt.md: {', '.join(done) or 'none'}")


if __name__ == "__main__":
    main()
