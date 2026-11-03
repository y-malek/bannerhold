#!/usr/bin/env python3
"""Build the Art Bible reference sheets (docs/art/reference_sheets/*.png).

Every sheet is drawn from the spec and palette files, so it can be rebuilt after any change:
  assets/manifests/art_specs.json, assets/palettes/*.json, data/*.json.
Figures on the sheets are scale blockouts (tools/art/blockouts.py), not production art.

Usage:
    python tools/art/make_reference_sheets.py            # all sheets
    python tools/art/make_reference_sheets.py 06 09      # only these
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402

import artlib as A  # noqa: E402
import blockouts as B  # noqa: E402
import build_register as R  # noqa: E402

SPECS = A.load_json(A.MANIFESTS, "art_specs.json")
FAC = A.load_json(A.PALETTES, "palette_factions.json")
VFX = A.load_json(A.PALETTES, "palette_vfx.json")
UI = A.load_json(A.PALETTES, "palette_ui.json")
BAL = A.load_json(A.DATA, "balance.json")
HEROES = A.load_json(A.DATA, "heroes.json")
SKILLS = {s["id"]: s for s in A.load_json(A.DATA, "skills.json")["skills"]}
ENTS = R.expand_entities(SPECS)
STRUCTS = R.expand_structures(SPECS, BAL)
LAUNCH = ["sunmarch", "marrowkin", "goldbanner", "brimhorn"]
VIEW_H = A.VIEW[1] / A.PX_PER_WU     # tiles in the view's height (22.5)
NOTE = "Figures are scale blockouts generated from art_specs.json: they prove size, canvas and anchor, not final art."

# ------------------------------------------------------------------ entity kits

KITS = {
    "squire": dict(mats=dict(body="plate", legs="plate", metal="plate", cloth="team", skin="skin"), head="helm", weapon="sword", shield="kite", shield_mat="cloth"),
    "sun_knight": dict(mats=dict(body="plate", legs="plate", metal="plate", cloth="team", skin="skin"), head="crest", crest_mat="trim", weapon="sword", shield="kite", shield_mat="cloth", bulk=1.1),
    "bowman": dict(mats=dict(body="leather", legs="leather", cloth="team", skin="skin"), head="hood", hood_mat="cloth", weapon="bow", back="quiver"),
    "lightbow": dict(mats=dict(body="plate", legs="leather", metal="plate", cloth="team", skin="skin"), head="helm", weapon="longbow", bow_mat="trim", back="quiver"),
    "acolyte": dict(mats=dict(body="cloth", cloth="team", skin="skin"), robe=True, robe_mat="cloth", head="hood", hood_mat="cloth", weapon="staff", staff_top="healing"),
    "dawn_priest": dict(mats=dict(body="cloth", cloth="team", skin="skin"), robe=True, robe_mat="cloth", head="mitre", hat_mat="trim", weapon="staff", staff_top="trim"),
    "sun_seraph": dict(mats=dict(body="cloth", cloth="team", skin="skin"), robe=True, robe_mat="cloth", head="crown", crown_mat="trim", wings="cloth", hover=4, weapon="staff", staff_top="healing"),
    "boneling": dict(mats=dict(body="bone", metal="metal_rusted", skin="bone", cloth="team"), skeleton=True, weapon="sword", eye="spectral"),
    "rotbelly": dict(mats=dict(body="flesh", legs="flesh", skin="flesh", metal="metal_rusted", cloth="team"), belly="flesh", weapon="cleaver", bulk=1.4),
    "bone_archer": dict(mats=dict(body="bone", skin="bone", cloth="team"), skeleton=True, weapon="bow", eye="spectral"),
    "ghost_archer": dict(mats=dict(body="spectral", skin="spectral", cloth="team"), robe=True, robe_mat="spectral", head="hood", hood_mat="spectral", weapon="bow", hem_fade=True, hover=2),
    "grave_witch": dict(mats=dict(body="cloth", skin="skin_undead", cloth="team"), robe=True, robe_mat="cloth", head="pointed", hat_mat="cloth", weapon="staff", staff_top="spectral"),
    "lich": dict(mats=dict(body="cloth", skin="bone", cloth="team"), robe=True, robe_mat="cloth", head="crown", crown_mat="bone", hover=2, weapon="staff", staff_top="spectral", eye="spectral"),
    "banshee": dict(mats=dict(body="spectral", skin="skin_undead", cloth="team"), robe=True, robe_mat="spectral", hover=4, hem_fade=True, eye="spectral"),
    "sellsword": dict(mats=dict(body="cloth_red", legs="cloth_cream", metal="steel", cloth="team", skin="skin"), head="hat", hat_mat="cloth_red", weapon="sword", shield="buckler"),
    "pikeman": dict(mats=dict(body="steel", legs="cloth_cream", metal="steel", cloth="team", skin="skin"), head="helm", weapon="pike"),
    "crossbow": dict(mats=dict(body="cloth_cream", legs="leather", metal="steel", cloth="team", skin="skin"), head="hat", hat_mat="steel", weapon="crossbow"),
    "hedge_mage": dict(mats=dict(body="cloth_red", cloth="team", skin="skin"), robe=True, robe_mat="cloth_red", head="pointed", hat_mat="cloth_red", weapon="book"),
    "knight_errant": dict(mats=dict(body="steel", legs="steel", metal="steel", cloth="team", skin="skin"), head="crest", crest_mat="cloth_red", weapon="greatsword", cape=True, bulk=1.15),
    "longbow_captain": dict(mats=dict(body="cloth_cream", legs="leather", cloth="team", skin="skin"), head="hat", hat_mat="cloth_red", weapon="longbow", cape=True),
    "ironjaw": dict(mats=dict(body="hide", legs="hide", metal="iron_black", cloth="team", skin="skin"), head="horns", weapon="cleaver", bulk=1.2),
    "skullsplitter": dict(mats=dict(body="iron_black", legs="hide", metal="iron_black", cloth="team", skin="skin"), head="horns", weapon="cleaver", bulk=1.3),
    "harpooner": dict(mats=dict(body="hide", legs="hide", metal="iron_black", cloth="team", skin="skin"), head="horns", weapon="harpoon", tip_mat="fire"),
    "storm_harpooner": dict(mats=dict(body="iron_black", legs="hide", metal="iron_black", cloth="team", skin="skin"), head="horns", weapon="harpoon", tip_mat="ice"),
    "ash_shaman": dict(mats=dict(body="hide", legs="hide", cloth="team", skin="skin"), head="skull", weapon="staff", staff_top="fire"),
    "flame_seer": dict(mats=dict(body="cloth", legs="hide", cloth="team", skin="skin"), head="skull", weapon="staff", staff_top="lava"),
    "ironwall": dict(mats=dict(body="steel", legs="steel", metal="steel", cloth="team", skin="skin"), head="helm", weapon="greatsword", shield="tower", bulk=1.2),
    "brightshield": dict(mats=dict(body="steel", legs="steel", metal="steel", cloth="team", skin="skin"), head="helm", weapon="mace", shield="round", shield_mat="sig", cape=True),
    "nightfang": dict(mats=dict(body="cloth", legs="cloth", metal="steel", cloth="team", skin="skin"), head="hood", hood_mat="sig", weapon="fangs"),
    "galeblade": dict(mats=dict(body="cloth", legs="leather", metal="sig", cloth="team", skin="skin"), weapon="sword", cape=True),
    "lightmender": dict(mats=dict(body="cloth", cloth="team", skin="skin"), robe=True, robe_mat="cloth", head="hood", hood_mat="sig", weapon="staff", staff_top="sig"),
    "runebinder": dict(mats=dict(body="cloth", cloth="team", skin="skin"), robe=True, robe_mat="cloth", head="pointed", hat_mat="cloth", orbit=["fire", "ice", "arcane"]),
    "gravecutter": dict(mats=dict(body="cloth", legs="cloth", metal="steel", cloth="team", skin="bone"), head="hood", hood_mat="sig", weapon="scythe"),
    "stormwright": dict(mats=dict(body="cloth", legs="leather", cloth="team", skin="skin"), weapon="rod", cape=True, eye="sig"),
    "valen_the_bright": dict(mats=dict(body="plate", legs="plate", metal="plate", cloth="team", skin="skin"), head="crest", crest_mat="trim", weapon="mace", shield="round", shield_mat="trim", cape=True, bulk=1.15),
    "sable_pale_queen": dict(mats=dict(body="cloth", cloth="team", skin="skin_undead"), robe=True, robe_mat="cloth", head="crown", crown_mat="bone", hover=2, orbit=["bone", "spectral", "bone"]),
    "captain_rook": dict(mats=dict(body="cloth_red", legs="leather", metal="steel", cloth="team", skin="skin"), head="hat", hat_mat="cloth_red", weapon="sword", cape=True),
    "builder": dict(mats=dict(body="leather", legs="cloth", cloth="team", skin="skin"), head="hat", hat_mat="team", weapon="mace",
                    weapon_mat="leather_wood", back="quiver"),
    "borr_ashfist": dict(mats=dict(body="iron_black", legs="hide", metal="iron_black", cloth="team", skin="skin"), head="horns", weapon="mace", weapon_mat="lava", shield="tower", shield_mat="stone", bulk=1.4),
}


def ramps_for(e):
    fid = e["faction"]
    r = B.faction_ramps(fid if fid in FAC["factions"] else "guild")
    if fid == "guild" and e["id"] in FAC["hero_classes"]["classes"]:
        r["sig"] = FAC["hero_classes"]["classes"][e["id"]]["signature"]
    elif e.get("class"):
        r["sig"] = FAC["hero_classes"]["classes"][e["class"]]["signature"]
    return r


def render(e, team_alpha=False):
    cw, ch = e["canvas"]
    r = ramps_for(e)
    # draw one row up: the outline under the feet is the lowest row, and the anchor is its bottom edge.
    # A front-anchored body is drawn around draw_cx, not around its anchor.
    f = B.Fig(cw, ch, [e.get("draw_cx", e["anchor"][0]), e["anchor"][1] - 1], r)
    i = e["id"]
    kit = KITS.get(i, {})
    if i == "dawn_lancer":
        B.quadruped_horse(f, dict(mats=dict(horse="cloth", body="plate", metal="plate"), crest=True))
    elif i == "war_mammoth":
        B.mammoth(f, dict(mats=dict(fur="hide", wood="hide", body="iron_black")))
    elif i == "wyvern_rider":
        B.wyvern(f, dict(mats=dict(scale="cloth", wing="hide", body="iron_black", metal="iron_black")))
    elif i == "lava_golem":
        B.golem(f, e["body"][1], e["body"][0], dict(mats=dict(core="stone"), glow="lava", eye="fire"))
    elif i == "bone_colossus":
        B.golem(f, e["body"][1], e["body"][0], dict(mats=dict(core="bone"), ribs=True, eye="spectral"))
    elif i == "stitch_giant":
        B.stitch_giant(f, e["body"][1], e["body"][0], dict(mats=dict(flesh="flesh")))
    elif i == "trebuchet":
        B.trebuchet(f, dict(mats=dict(wood="leather", metal="plate")))
    elif i == "ram":
        B.ram(f, dict(mats=dict(roof="leather", wood="leather", metal="steel")))
    else:
        stature = round(e["h"] * A.HUMAN_H_PX)
        B.humanoid(f, stature, e["body"][0], kit)
    return f.render(team_alpha)


def render_structure(s, fid=None, team_alpha=False):
    fid = fid or s["faction"]
    cw, ch = s["canvas"]
    f = B.Fig(cw, ch, [cw // 2, ch - 4], B.faction_ramps(fid if fid in FAC["factions"] else "sunmarch"))
    kind = "barracks" if s["kind"] == "overlay" else s["kind"]
    body = s["body"] or SPECS["structures"]["kinds"]["barracks"]["body"]
    B.building(f, kind, body, fid, f.ramps)
    return f.render(team_alpha)


# ------------------------------------------------------------------ drawing helpers

def ruler(s, x, base, top_px, Z, label=True):
    """World-unit ruler: a tick every wu (A.PX_PER_WU px) at zoom Z."""
    for k in range(0, top_px // A.PX_PER_WU + 1):
        y = base - k * A.PX_PER_WU * Z
        s.line([(x, y), (x + 8, y)], "dusk_violet")
        if label:
            s.text((x - 4, y), f"{k}", 10, "lavender_grey", "rm")


def h_lines(s, x0, x1, base, Z, max_h=4):
    for k in range(1, max_h + 1):
        y = base - k * A.HUMAN_H_PX * Z
        for xx in range(x0, x1, 8):
            s.line([(xx, y), (xx + 3, y)], "deep_violet")
        s.text((x1 + 4, y), f"{k} H", 10, "dusk_violet", "lm")


def place(s, img, x, base, anchor, Z, box=True):
    """Paste a 1x canvas so its anchor sits on the ground line at zoom Z. Returns the drawn width."""
    ax, ay = anchor
    top = base - ay * Z
    if box:
        s.rect((x, top, x + img.width * Z - 1, top + img.height * Z - 1), outline="deep_violet")
    s.paste_scaled(img, (x, top), Z)
    cx = x + ax * Z
    s.line([(cx - 3, base), (cx + 3, base)], "sun_gold")
    s.line([(cx, base - 3), (cx, base + 3)], "sun_gold")
    return img.width * Z


def swatches(s, x, y, hexes, size=14, gap=2):
    for i, h in enumerate(hexes):
        s.rect((x + i * (size + gap), y, x + i * (size + gap) + size - 1, y + size - 1), fill=h, outline="gunmetal")
    return len(hexes) * (size + gap)


def wrap(s, x, y, text, width, size=11, fill="frost_white", lh=14):
    words, line = text.split(), ""
    f = A.font(size)
    for w in words:
        t = (line + " " + w).strip()
        if s.d.textlength(t, font=f) > width:
            s.text((x, y), line, size, fill)
            y += lh
            line = w
        else:
            line = t
    if line:
        s.text((x, y), line, size, fill)
        y += lh
    return y


def lineup(s, items, x0, base, Z, label_fn, gap=14, box=True):
    x = x0
    for img, anchor, labels in items:
        wdraw = place(s, img, x, base, anchor, Z, box)
        lw = max(s.d.textlength(t, font=A.font(10)) for t in labels)
        for k, t in enumerate(labels):
            s.text((x, base + 8 + k * 12), t, 10, "frost_white" if k == 0 else "lavender_grey")
        x += int(max(wdraw, lw)) + gap
    return x


def ent_labels(e):
    return [e["id"], f"{e['h']:.2f} H  body {e['body'][0]}x{e['body'][1]}", f"canvas {e['canvas'][0]}x{e['canvas'][1]}",
            f"ground {e['footprint'][0]}x{e['footprint'][1]} wu"]


# ------------------------------------------------------------------ sheets

def sheet_01():
    shutil.copy(os.path.join(A.PALETTES, "palette_reference.png"), os.path.join(A.SHEETS, "01_master_palette.png"))


def faction_card(s, x, y, w, fid, f, figures=None, extra=None):
    s.rect((x, y, x + w - 1, y + 10), fill="iron")
    s.text((x + 8, y + 16), A_title(fid), 16, "sun_gold")
    s.text((x + w - 8, y + 18), f["status"].upper(), 10, "lavender_grey", "ra")
    yy = y + 42
    for p in f["principal"]:
        s.rect((x + 8, yy, x + 24, yy + 12), fill=p["hex"], outline="gunmetal")
        s.text((x + 30, yy), f"{p['hex']}  {p['role']}", 10, "frost_white")
        yy += 16
    yy += 4
    _, _, master = A.master()
    for mat, r in list(f["ramps"].items())[:8]:
        hexes = master[r] if isinstance(r, str) else r
        s.text((x + 8, yy + 1), mat, 10, "lavender_grey")
        swatches(s, x + 84, yy, hexes, 11, 1)
        yy += 14
    yy += 6
    yy = wrap(s, x + 8, yy, "Silhouette: " + f.get("silhouette_key", ""), w - 16, 10)
    a = f.get("architecture", {})
    yy = wrap(s, x + 8, yy + 2, f"Architecture: {a.get('primary', '')}; {a.get('secondary', '')}; roof {a.get('roof', '')}; glow {a.get('glow', '')}.", w - 16, 10)
    yy = wrap(s, x + 8, yy + 2, "VFX: " + ", ".join(f.get("vfx", [])), w - 16, 10, "spirit_glow")
    for k, v in f.get("distinct_from", {}).items():
        yy = wrap(s, x + 8, yy + 2, f"Not {A_title(k)}: {v}", w - 16, 10, "amber")
    if extra:
        for line in extra:
            yy = wrap(s, x + 8, yy + 2, line, w - 16, 10, "pale_steel")
    return yy


def A_title(s):
    return s.replace("_", " ").title()


def sheet_02():
    Z = 2
    W = 1960
    s = A.Sheet(W, 2400)
    s.title("02  LAUNCH FACTIONS: palette, materials, silhouette language, roster at 2x",
            "Colours from palette_factions.json. Team slot shown in team A blue. " + NOTE)
    cw = W // 4
    top0 = max(faction_card(s, k * cw + 8, 64, cw - 16, fid, FAC["factions"][fid]) for k, fid in enumerate(LAUNCH)) + 24
    bottom = 0
    for k, fid in enumerate(LAUNCH):
        x = k * cw + 8
        # pack the roster by visible width (transparent canvas margins may overlap); each row is as tall as its tallest figure
        rows, row, used = [], [], 0
        for uid in BAL["factions"][fid]["units"]:
            e = ENTS[uid]
            img = render(e)
            bb = img.getbbox()
            ww = max((bb[2] - bb[0]) * Z, s.d.textlength(uid, font=A.font(9)))
            if row and used + ww > cw - 24:
                rows.append(row)
                row, used = [], 0
            row.append((e, img, bb, ww))
            used += ww + 10
        rows.append(row)
        top = top0
        for row in rows:
            base = top + max((e["anchor"][1] - bb[1]) * Z for e, _, bb, _ in row)
            xx = x
            for e, img, bb, ww in row:
                place(s, img, int(xx) - bb[0] * Z, base, e["anchor"], Z, box=False)
                s.text((int(xx), base + 6), e["id"], 9, "lavender_grey")
                xx += ww + 10
            s.line([(x, base), (x + cw - 24, base)], "gunmetal")
            top = base + 30
        bottom = max(bottom, top)
    s.fit(max(820, bottom + 10))
    s.save("02_launch_factions.png")


def concept_sheet(name, ids, title, subtitle, extras, cols):
    W = 1960
    cw = W // cols
    rows = (len(ids) + cols - 1) // cols
    H = 80 + rows * 520
    s = A.Sheet(W, H)
    s.title(title, subtitle)
    for n, fid in enumerate(ids):
        x, y = (n % cols) * cw + 8, 64 + (n // cols) * 520
        faction_card(s, x, y, cw - 16, fid, FAC["factions"][fid], extra=extras.get(fid))
    s.save(name)


ROADMAP_MECH = {
    "thornwild": ["Mechanic (GDD 7.8): Terrain. Plants briar slow zones in the lane. Art need: ground decals that read under units."],
    "moonspire": ["Mechanic (GDD 7.8): Mana. One shared mana pool for all casters. Art need: a HUD mana bar and thin links between casters."],
    "voidmaw": ["Mechanic (GDD 7.8): Sacrifice. Sacrifices own units for power spikes. Art need: a dissolve-and-rise sacrifice effect."],
    "cogwrights": ["Mechanic (GDD 7.8): Repair. Overclocked barracks spawn faster and damage themselves. Art need: overclock and repair building states."],
    "silver_ledger": ["Mechanic (GDD 7.8): Economy. Borrows gold against future income. Art need: debt-chain UI and vault buildings."],
    "glass_court": ["Mechanic (GDD 7.8): Information. Decoy buildings fool scouting and targeting. Art need: decoy versions of every building."],
    "frostwake": ["Mechanic (GDD 7.8): Time. Lane-wide slow waves and glacial artillery. Art need: a lane-wide ripple at priority 2."],
    "starfallen": ["Campaign boss faction, AI-only at first (GDD 7.8). Art need: boss-scale Keep and a Starfall signature at priority 1."],
}
PROPOSED_MECH = {
    "jade_shogunate": ["PROPOSAL. Mechanic: Formation Discipline. Units in coordinated formations gain bonuses; breaking formation weakens them.", "Units: Ashigaru Guard, Katana Vanguard, Yumi Archer, Onmyoji, Oni Crusher (large, 2.2 H), Kitsune Adept, Shogun Champion (elite).", "Priority A."],
    "aetherion": ["PROPOSAL. Mechanic: Ancient Attunement. Structures and units build bonuses through sustained battlefield presence.", "Units: Elven Sentinel, Moon Archer, Arcane Dancer, Grove Oracle, Crystal Warden (golem, 2.6 H), Phoenix Knight (mounted flyer).", "Priority B."],
    "deepforge": ["PROPOSAL. Mechanic: Masterwork. Units and buildings bank upgrade potential through sustained production and investment.", "Units: Shieldthane, Forgeguard, Rune Gunner, Demolition Crew, Iron Behemoth (golem, 2.8 H), Siege Engineer. Dwarves 0.80 H.", "Priority A."],
    "redmaw": ["PROPOSAL. Mechanic: War Momentum. Consecutive kills and successful pushes strengthen later waves.", "Units: War Grunt, Cleaver, Beast Rider (boar, 1.6 H), War Drummer, Bloodcaller, War Chief. Orcs 1.20 H.", "Priority B."],
    "tideborn": ["PROPOSAL. Mechanic: Tidal Cycle. High and low tide change movement, attack or defence.", "Units: Tide Guard, Coil Spearman, Coral Archer, Siren, Abyssal Priest, Leviathan (colossal, 3.6 H). Serpent bodies slither: new locomotion rig.", "Priority A."],
    "primal_conclave": ["PROPOSAL. Mechanic: Elemental Resonance. Compatible element types deployed together create combination effects.", "Units: Emberling (0.7 H), Stone Sentinel, Gale Wisp, Tide Elemental, Crystal Golem (2.8 H), Storm Titan (3.5 H). Non-humanoid body plans.", "Priority A (highest VFX cost)."],
}
EXTRA_MECH = {
    "sandveil": ["PROPOSAL. Mechanic: battlefield visibility and temporary mirages (mirage units and hidden lanes of sight).", "Units: Dune Guard, Veil Archer, Mirage Dancer, Sand Guardian (golem, 2.6 H), Djinn (hovering, 1.6 H), Sandstorm Caller.", "Priority C."],
    "beastclans": ["PROPOSAL. Mechanic: coordinated pack bonuses and hunting marks on enemy units.", "Units: Hyena Skirmisher, Wolf Rider (1.6 H), Bear Brute (1.9 H), Pack Shaman, Great Cat (beast, 1.4 H long body), Packmother (elite).", "Priority C."],
}


def sheet_03():
    concept_sheet("03_roadmap_factions.png", list(ROADMAP_MECH), "03  ROADMAP FACTIONS (GDD 7.8): art direction cards",
                  "Mechanics are the GDD's and are not changed here. Palettes from palette_factions.json. Text concepts only: no figures yet.", ROADMAP_MECH, 4)


def sheet_04():
    concept_sheet("04_proposed_factions.png", list(PROPOSED_MECH), "04  PROPOSED FACTIONS (Art Bible): concept cards, not approved content",
                  "Every mechanic here is a proposal that needs a design review, the budget check and a 45-55% simulated win rate (GDD 7.8).", PROPOSED_MECH, 3)


def sheet_05():
    concept_sheet("05_additional_factions.png", list(EXTRA_MECH), "05  ADDITIONAL RECOMMENDED FACTIONS: long-term concept cards",
                  "Priority C. Proposals only.", EXTRA_MECH, 2)


def scale_rows(groups, Z, title, subtitle, fname, extra_bottom=0):
    rows = []
    for label, ents in groups:
        imgs = [(render(e) if e.get("cat") != "structure" else render_structure(e), e) for e in ents]
        top = max((e["anchor"][1] if "anchor" in e else e["canvas"][1] - 3) for _, e in imgs)
        rows.append((label, imgs, top))
    H = 80 + sum(r[2] * Z + 90 for r in rows) + extra_bottom
    W = 60
    for _, imgs, _ in rows:
        w = 140
        for img, e in imgs:
            w += max(img.width * Z, 150) + 14
        W = max(W, w + 60)
    s = A.Sheet(W, H)
    s.title(title, subtitle)
    y = 76
    for label, imgs, top in rows:
        base = y + top * Z + 8
        s.text((16, y + 4), label, 13, "sun_gold")
        ruler(s, 120, base, top, Z)
        h_lines(s, 132, W - 60, base, Z, max(1, top // A.HUMAN_H_PX))
        s.line([(132, base), (W - 60, base)], "gunmetal")
        x = 140
        for img, e in imgs:
            anchor = e.get("anchor", [e["canvas"][0] // 2, e["canvas"][1] - 3])
            place(s, img, x, base, anchor, Z)
            labels = ent_labels(e) if e.get("cat") != "structure" else [
                e["id"], f"{e['h']:.1f} H  body {e['body'][0]}x{e['body'][1]}" if e.get("h") else "overlay",
                f"canvas {e['canvas'][0]}x{e['canvas'][1]}", f"socket {e['footprint'][0]}x{e['footprint'][1]} tiles" if e.get("footprint") else ""]
            for k, t in enumerate(labels):
                s.text((x, base + 8 + k * 12), t, 10, "frost_white" if k == 0 else "lavender_grey")
            x += max(img.width * Z, 150) + 14
        y = base + 64
    return s, y


def sheet_06():
    groups = []
    for fid in LAUNCH:
        groups.append((A_title(fid), [ENTS[u] for u in BAL["factions"][fid]["units"]]))
    groups.append(("Hero classes", [e for e in ENTS.values() if e["cat"] == "hero"]))
    groups.append(("Legends", [e for e in ENTS.values() if e["cat"] == "legend"]))
    groups.append(("The builder", [e for e in ENTS.values() if e["cat"] == "builder"]))
    keyset = ["keep_sunmarch", "gate_sunmarch", "squire_hall", "knight_hall", "lantern_tower", "dawn_cathedral", "lancer_stable", "conclave_banner"]
    groups.append(("Structures (Sunmarch)", [next(x for x in STRUCTS if x["id"] == k) for k in keyset]))
    s, y = scale_rows(groups, 2, "06  MASTER CHARACTER SCALE  (2x zoom, every launch entity on one ground line)",
                      f"Ruler: world units (1 wu = 1 tile = {A.PX_PER_WU} px). Dashed lines: multiples of H (human infantry = {A.HUMAN_H_PX} px). Violet box = canvas; gold cross = anchor (sim position). " + NOTE,
                      "06_master_scale.png")
    s.save("06_master_scale.png")


def sheet_07():
    inf = [ENTS[i] for i in ("boneling", "squire", "sun_knight", "bowman", "acolyte", "bone_archer", "ghost_archer", "grave_witch", "lich",
                             "sellsword", "pikeman", "crossbow", "hedge_mage", "ironjaw", "skullsplitter", "harpooner", "ash_shaman", "flame_seer")]
    Z = 4
    rh = A.plan_px(40)       # row height above the ground line, px at 1x
    W = 60 + max(sum(max(e["canvas"][0] * Z, 130) + 12 for e in part) for part in (inf[:9], inf[9:])) + 80
    H = 110 + 2 * (rh * Z + 120) - 40
    s = A.Sheet(W, H)
    s.title("07  INFANTRY COMPARISON  (4x zoom, pixel grid)",
            f"Reference human H = {A.HUMAN_H_PX} px ({A.HUMAN_H_PX / A.PX_PER_WU:g} wu). Tier 2 keeps the Tier 1 skeleton and canvas. Boneling 0.75 H; Brimhorn folk 1.05-1.20 H. " + NOTE)
    for row, chunk in enumerate((inf[:9], inf[9:])):
        base = 110 + rh * Z + row * (rh * Z + 120)
        ruler(s, 40, base, rh, Z)
        h_lines(s, 52, W - 70, base, Z, 1)
        s.line([(52, base), (W - 70, base)], "gunmetal")
        x = 60
        for e in chunk:
            img = render(e)
            top = base - e["anchor"][1] * Z
            for gx in range(img.width + 1):
                s.line([(x + gx * Z, top), (x + gx * Z, top + img.height * Z)], "midnight_blue")
            for gy in range(img.height + 1):
                s.line([(x, top + gy * Z), (x + img.width * Z, top + gy * Z)], "midnight_blue")
            place(s, img, x, base, e["anchor"], Z)
            for k, t in enumerate(ent_labels(e)[:3]):
                s.text((x, base + 8 + k * 12), t, 10, "frost_white" if k == 0 else "lavender_grey")
            x += max(img.width * Z, 130) + 12
    s.save("07_infantry_comparison.png")


def sheet_08():
    ref = ENTS["squire"]
    big = [ENTS[i] for i in ("dawn_lancer", "sun_seraph", "rotbelly", "banshee", "knight_errant", "longbow_captain", "wyvern_rider",
                             "lava_golem", "bone_colossus", "stitch_giant")]
    heroes = [ENTS[i] for i in ("ironwall", "gravecutter", "nightfang", "valen_the_bright", "borr_ashfist")]
    groups = [("Elites and giants vs one Squire", [ref] + big[:6]), ("Large units", [ref] + big[6:]), ("Heroes stay human-sized", [ref] + heroes)]
    s, _ = scale_rows(groups, 3, "08  ELITE AND GIANT COMPARISON  (3x zoom)",
                      "Large golems tower at 2.6-2.8 H; heroes stay at 1.03-1.25 H and stand out by silhouette, motion and markers, not size. " + NOTE,
                      "08_elite_giant_comparison.png")
    s.save("08_elite_giant_comparison.png")


def base_layout(s, x0, y0, Z, fid="sunmarch"):
    """Proposed base layout at true scale: 10-tile base, 4-tile path, sockets from art_specs.json."""
    T = A.PX_PER_WU * Z
    view_h = VIEW_H
    s.rect((x0, y0, x0 + int(16 * T), y0 + int(view_h * T)), fill="olive_drab")
    path_top = y0 + int(9.25 * T)
    s.rect((x0, path_top, x0 + int(16 * T), path_top + 4 * T), fill="dark_umber")
    s.rect((x0, y0, x0 + int(16 * T), y0 + int(1.5 * T)), fill="iron")
    s.text((x0 + 6, y0 + 4), "minimap strip (UI)", 10, "frost_white")
    s.rect((x0, y0 + int(20.5 * T), x0 + int(16 * T), y0 + int(view_h * T)), fill="iron")
    s.text((x0 + 6, y0 + int(20.6 * T)), "hero and build bar (UI)", 10, "frost_white")
    for k in range(0, 17):
        X = x0 + k * T
        s.line([(X, y0 + int(1.5 * T)), (X, y0 + int(20.5 * T))], "forest_shadow")
        s.text((X, y0 + int(view_h * T) + 4), f"{k - 6}", 9, "lavender_grey", "ma")
    ox = x0 + 6 * T          # tile 0 of the lane

    def box(tx, ty, w, h, label, col):
        s.rect((ox + int(tx * T), y0 + int(ty * T), ox + int((tx + w) * T) - 1, y0 + int((ty + h) * T) - 1), fill=col, outline="night_navy")
        s.text((ox + int(tx * T) + 3, y0 + int(ty * T) + 2), label, 9 if Z < 3 else 10, "pure_white")
    box(-0.5, 9.25, 4, 4, "KEEP 4x4", "royal_blue")
    n = 0
    for ty in (2.0, 4.25, 6.5):
        for tx in (-0.5, 1.75, 4.0):
            if n < 7:
                box(tx, ty, 2, 2, f"B{n + 1}", "pine_teal")
            n += 1
    n = 7
    for ty in (14.0, 16.25, 18.5):
        for tx in (-0.5, 1.75, 4.0):
            if n < 14:
                box(tx, ty, 2, 2, f"B{n + 1}", "pine_teal")
            n += 1
    box(4.0, 6.5, 2, 2, "MINT", "amber")
    box(4.0, 18.5, 2, 2, "MINT", "amber")
    box(-5.5, 3.0, 3, 3, "SHRINE 3x3", "sun_gold")
    box(-5.5, 15.5, 3, 3, "ELITE 3x3", "amethyst")
    box(7.0, 7.25, 2, 2, "T1 8.0", "pale_steel")
    box(7.6, 13.25, 2, 2, "T2 8.6", "pale_steel")
    box(8.2, 5.0, 2, 2, "T3 9.2", "pale_steel")
    box(9.5, 8.25, 1, 6, "GATE", "brick_red")
    box(10.0, 9.25, 2, 4, "HOME", "deep_pine")
    sx = ox + 8 * T
    s.line([(sx, path_top), (sx, path_top + 4 * T)], "sun_gold", 2)
    s.text((sx + 3, path_top + 4 * T - 12), "spawn 8.0", 9, "sun_gold")
    s.text((ox + 3, path_top + 2 * T - 6), "PATH 4 tiles deep", 10, "frost_white")


def sheet_09():
    sieges = [ENTS[i] for i in ("trebuchet", "ram", "stitch_giant", "war_mammoth")]
    structs = [next(x for x in STRUCTS if x["id"] == k) for k in ("keep_sunmarch", "gate_sunmarch", "dawn_cathedral", "lancer_stable", "lantern_tower", "squire_hall", "knight_hall", "sunforge", "sun_altar", "mint_sunmarch")]
    groups = [("Siege engines vs one Squire", [ENTS["squire"]] + sieges), ("Structures vs one Squire", [ENTS["squire"]] + structs)]
    T = A.PX_PER_WU
    vw, vh = A.VIEW
    s0, y = scale_rows(groups, 2, "09  SIEGE AND BUILDING SCALE, BASE LAYOUT AT TRUE SCALE",
                       f"Top: 2x zoom on one ground line. Bottom: proposed base layout at 1x and 2x (tile = {T} px; lane tiles 0-10 plus 6 tiles behind the Keep, view-only). " + NOTE,
                       "09_siege_building_scale.png", extra_bottom=int(VIEW_H * T * 2) + 100)
    base_layout(s0, 40, y + 30, 2)
    s0.text((40, y + 10), f"Proposed base layout, 2x (16 x {VIEW_H:g} tiles of the {vw}x{vh} view)", 13, "sun_gold")
    x1 = 40 + 16 * T * 2 + 60
    s0.text((x1, y + 10), f"Same layout at 1x (real pixel size on a {vw}x{vh} screen)", 13, "sun_gold")
    base_layout(s0, x1, y + 30, 1)
    wrap(s0, x1, y + 30 + int(VIEW_H * T) + 20, "Today only the Keep (1.5), the towers (8.0 / 8.6 / 9.2), the spawn point (8.0) and the Gate (10.0) have simulation "
         "positions (data/balance.json match). GDD v2.12 lets every unit attack every building, so the sockets get positions too, and this grid is "
         f"the proposal for them (ART_BIBLE.md 10.2). The GDD wireframe draws the base 25 tiles long; at {T} px per tile the simulation's base is 10 tiles ({10 * T} px). 14 sockets of 2x2 tiles "
         "fit beside a 4-tile path only in a 3-column grid, with the Shrine and Elite Hall placed behind the Keep (tiles -6 to -1). The enemy base is the mirror image.",
         640, 11)
    s0.save("09_siege_building_scale.png")


ANIM_PROFILES = ("troop", "troop_t2", "raised", "elite", "elite_large", "siege", "siege_large", "hero", "legend", "builder")


def sheet_10():
    # the anchor demo: one square canvas of each size the unit profiles use, at 4x (2x for the largest)
    demo = [(cw, cw, 4 if cw <= A.plan_px(64) else 2) for cw in sorted({SPECS["profiles"][p]["canvas"][0] for p in ANIM_PROFILES})]
    tx = 16 + sum(cw * Z + 40 for cw, _, Z in demo) + 20
    W = max(2040, tx + 1060)
    s = A.Sheet(W, 2400)
    s.title("10  ANIMATION REFERENCE: frame counts, timing, anchors, sim sync, mirroring",
            "Profiles from art_specs.json. Bars: one cell per frame; width = frame time at the listed fps (1 px = 4 ms).")
    y = 70
    for pname in ANIM_PROFILES:
        p = SPECS["profiles"][pname]
        s.text((16, y), pname, 12, "sun_gold")
        x = 130
        for an, v in p["anims"].items():
            if not isinstance(v, list) or v[1] == 0:
                continue
            n, fps = v
            cell = max(4, round(1000 / fps / 4))
            s.text((x, y - 1), f"{an} {n}@{fps}", 10, "frost_white")
            for k in range(n):
                s.rect((x + k * cell, y + 13, x + (k + 1) * cell - 2, y + 22), fill="azure" if an not in ("attack", "signature", "legend_signature", "cast") else "flame")
            x += max(n * cell, 70) + 14
        y += 36
    y += 8
    s.text((16, y), "ANCHORS AND FLOOR MARGIN (canvas at 4x, the largest at 2x; gold = anchor, red rows = 3-row floor margin)", 13, "sun_gold")
    x = 16
    top = y + 24
    tallest = max(chh * Z for _, chh, Z in demo)
    for cw, chh, Z in demo:
        s.rect((x, top, x + cw * Z, top + chh * Z), outline="dusk_violet")
        for r in range(3):
            s.rect((x + 1, top + (chh - 3 + r) * Z, x + cw * Z - 1, top + (chh - 2 + r) * Z - 1), fill="oxblood")
        ax, ay = cw // 2, chh - 3
        s.line([(x + ax * Z, top), (x + ax * Z, top + chh * Z)], "deep_violet")
        s.line([(x + ax * Z - 6, top + ay * Z), (x + ax * Z + 6, top + ay * Z)], "sun_gold", 2)
        wrap(s, x, top + tallest + 6, f"{cw}x{chh}: anchor ({ax},{ay}); lowest pixel (outline under the feet) on row {chh - 4}",
             cw * Z + 30, 10, lh=13)
        x += cw * Z + 40
    yy = y + 24
    rules = [
        f"WALK, no foot sliding: playback fps = speed (tiles/s) x {A.PX_PER_WU} px / stride_px x frames. Stride per cycle is in the manifest (walk 6 frames, about 2 steps).",
        "ATTACK, synced to the sim: damage is instant at the attack time (core/unit.gd t_atk; no projectiles in the sim). The view starts the wind-up early from the attack timer so the impact frame lands on the hit. Projectiles are cosmetic and fly for (impact frame time) only.",
        "Attack frames: anticipation 2, strike 1 (impact), follow-through 2, recover 1 (6-frame troop). Elite 8: 3-1-3-1.",
        "INTERVAL: an attack animation fills at most 80% of the unit's current attack interval. When attack-speed buffs shorten it (War Forge, Charged Air, Twin Fangs, Frenzied), the view plays it up to 1.5x faster, then skips follow-through frames. The rest of the interval is idle.",
        "HIT: troops and Tier 2 use the shader only (2-frame white flash, 1 px recoil; GDD v2.9). Elites 3 and heroes 4 drawn frames; a hit interrupts idle and walk only, never attack or cast.",
        "DEATH: last frame is the corpse, held 0.5 s, then a 4-frame dither fade. Raised units rise from their own death frame reversed.",
        "MIRRORING: the enemy side mirrors with a parent Node2D scale.x = -1 placed at the anchor (not Sprite2D.flip_h, which mirrors around the texture centre and breaks front anchors). No text or asymmetric emblems on sprites.",
        "LIGHT: top-front, no left/right bias, so mirrored sprites keep the same light.",
        "TRANSITIONS: idle <-> walk on any frame; walk -> attack at the next contact frame; any -> death immediately; cast locks movement for its frames.",
    ]
    for r in rules:
        yy = wrap(s, tx, yy, r, W - tx - 24, 11) + 6
    y2 = max(yy, top + tallest + 6 + 3 * 13 + 10) + 10
    s.text((16, y2), "ATTACK TIMING EXAMPLE: Squire (interval 1.2 s) and Trebuchet (3.5 s), 1 px = 5 ms", 13, "sun_gold")
    for k, (nm, interval, frames, fps, impact) in enumerate((("squire", 1.2, 6, 12, 2), ("trebuchet", 3.5, 8, 10, 4))):
        yy = y2 + 26 + k * 40
        s.text((16, yy + 2), nm, 11, "frost_white")
        x0 = 120
        s.rect((x0, yy, x0 + int(interval * 200), yy + 14), outline="gunmetal")
        fl = 1000 / fps / 5
        for f in range(frames):
            s.rect((x0 + int(f * fl), yy + 2, x0 + int((f + 1) * fl) - 2, yy + 12), fill="crimson" if f == impact else "azure")
        s.text((x0 + int(interval * 200) + 8, yy + 2), f"interval {interval} s; impact on frame {impact + 1}; {frames} frames at {fps} fps = {frames / fps:.2f} s", 10, "lavender_grey")
    s.fit(max(900, y2 + 26 + 80 + 30))
    s.save("10_animation_reference.png")


def ring(s, cx, cy, r, col, Z=1):
    s.d.ellipse((cx - r * Z, cy - r * Z // 2, cx + r * Z, cy + r * Z // 2), outline=A.rgb(col), width=Z)


def sheet_11():
    W, H = 1960, 900
    s = A.Sheet(W, H)
    s.title("11  HERO ABILITY VFX: one visual identity per class (signature + Ascended)",
            f"Sizes from data/skills.json at 1 tile = {A.PX_PER_WU} px (shown 2x). Components derived by build_register.py. Ramps from palette_vfx.json.")
    fams = VFX["families"]
    cols = 4
    cw = W // cols
    rows = R.skill_rows(SKILLS, HEROES)
    for n, (cid, c) in enumerate(HEROES["classes"].items()):
        x, y = (n % cols) * cw + 8, 64 + (n // cols) * 412
        s.rect((x, y, x + cw - 16, y + 400), outline="gunmetal")
        s.text((x + 8, y + 8), f"{A_title(cid)}  ({c['role']})", 15, "sun_gold")
        fam_ids = ENTS[cid].get("vfx", [])
        yy = y + 34
        for fam in fam_ids:
            fd = fams[fam]
            s.text((x + 8, yy + 1), fam, 10, "lavender_grey")
            swatches(s, x + 90, yy, fd["ramp"], 12, 1)
            yy = wrap(s, x + 90 + len(fd["ramp"]) * 13 + 8, yy, fd["motif"], cw - 16 - (90 + len(fd["ramp"]) * 13 + 16), 9, "frost_white", 11) + 4
            yy = max(yy, yy)
        sig = SKILLS[c["signature"]]
        yy += 4
        yy = wrap(s, x + 8, yy, f"Signature: {sig.get('name')} - {sig.get('text', '')}", cw - 32, 10, "pure_white")
        for a in c["ascended"]:
            yy = wrap(s, x + 8, yy + 2, f"Ascended {SKILLS[a].get('name')}: {SKILLS[a].get('text', '')}", cw - 32, 10, "pale_steel")
        r = next(rr for rr in rows if rr["id"] == c["signature"])
        yy = wrap(s, x + 8, yy + 4, "Components: " + ", ".join(r["vfx"]), cw - 32, 10, "spirit_glow")
        # a 2x mock of the signature's footprint
        Z = 2
        cx, cy = x + cw // 2 - 8, y + 324
        s.line([(x + 12, cy), (x + cw - 28, cy)], "olive_drab")
        fam0 = fams[fam_ids[0]]["ramp"]
        radius = None
        for eff in sig.get("effects", []):
            t = eff.get("target", {}) if isinstance(eff.get("target"), dict) else {}
            radius = radius or t.get("radius") or t.get("jump_range")
        hero = render(ENTS[cid])
        place(s, hero, cx - ENTS[cid]["anchor"][0] * Z, cy, ENTS[cid]["anchor"], Z, box=False)
        if cid in ("ironwall",):
            rr = int(1.5 * A.PX_PER_WU)
            s.d.arc((cx - rr * Z, cy - rr * Z, cx + rr * Z, cy + rr * Z), 250, 340, fill=A.hex_rgb(fam0[-1]), width=3)
            ring(s, cx, cy, rr, fam0[1], Z)
        elif cid == "brightshield":
            ring(s, cx, cy, 3 * A.PX_PER_WU, fam0[1], Z)
            for k in range(5):
                s.line([(cx + 70 + k * 8, cy - 30), (cx + 64 + k * 8, cy - 24), (cx + 70 + k * 8, cy - 18)], fam0[1], 2)
        elif cid == "nightfang":
            s.d.arc((cx - 10, cy - 90, cx + 150, cy + 60), 200, 340, fill=A.hex_rgb(fam0[2]), width=2)
            for k in range(3):
                s.d.rectangle((cx + 120 + k * 10, cy - 34, cx + 124 + k * 10, cy - 8), fill=A.hex_rgb(fam0[1]))
        elif cid == "galeblade":
            for k in range(3):
                s.d.arc((cx + 10 + k * 12, cy - 60, cx + 70 + k * 12, cy), 280, 360, fill=A.hex_rgb(fam0[-1]), width=2)
        elif cid == "lightmender":
            s.line([(cx + 10, cy - 30), (cx + 120, cy - 30)], fam0[1], 3)
            ring(s, cx + 130, cy, 10, fam0[2], Z)
            for k in range(5):
                s.text((cx + 118 + k * 6, cy - 50 - (k % 2) * 8), "+", 12, "mint_glow")
        elif cid == "runebinder":
            for k, col in enumerate(("#E76C00", "#7ECFF6", "#BB7BE0")):
                s.d.regular_polygon((cx + 40 + k * 44, cy - 46, 12), 3 + k, fill=None, outline=A.hex_rgb(col), width=2)
            ring(s, cx + 160, cy, 24, "#E76C00", Z)
        elif cid == "gravecutter":
            s.d.arc((cx - 10, cy - 80, cx + 90, cy + 30), 210, 330, fill=A.hex_rgb("#716854"), width=2)
            s.d.arc((cx + 70, cy - 60, cx + 150, cy + 10), 240, 360, fill=A.hex_rgb(fam0[2]), width=4)
            s.text((cx + 150, cy - 70), "execute <15%", 10, "bone_cream")
        elif cid == "stormwright":
            pts = [(cx + 10, cy - 40)]
            for k in range(1, 6):
                pts.append((cx + 10 + k * 34, cy - 40 + (14 if k % 2 else -10)))
            s.d.line(pts, fill=A.hex_rgb(fam0[-1]), width=2)
            s.d.line([(p[0], p[1] + 2) for p in pts], fill=A.hex_rgb(fam0[2]), width=1)
            for p in pts[1:]:
                s.d.ellipse((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), outline=A.hex_rgb(fam0[-2]))
        if radius:
            s.text((x + 12, y + 378), f"radius {radius} tiles = {int(radius * A.PX_PER_WU)} px at 1x", 10, "lavender_grey")
    s.save("11_hero_vfx_reference.png")


def sheet_12():
    W, H = 1960, 640
    s = A.Sheet(W, H)
    s.title("12  FACTION VFX: families, ramps and the unit specials that trigger them",
            "Specials derived from data/balance.json (splash, death_aoe, heal, rot, raise_on_kill, attack type). Effects show when the mechanic triggers, not as constant particles.")
    cw = W // 4
    fams = VFX["families"]
    for k, fid in enumerate(LAUNCH):
        x, y = k * cw + 8, 64
        s.text((x + 8, y), A_title(fid), 16, "sun_gold")
        yy = y + 28
        for fam in FAC["factions"][fid]["vfx"]:
            fd = fams[fam]
            s.text((x + 8, yy + 2), fam, 11, "frost_white")
            swatches(s, x + 120, yy, fd["ramp"], 16, 2)
            yy = wrap(s, x + 8, yy + 20, fd["motif"], cw - 24, 10, "lavender_grey") + 6
            # pixel mock: concentric ring in the ramp
            cx = x + cw - 60
            for j, h in enumerate(fd["ramp"]):
                rr = 14 - j * 3
                if rr > 0:
                    s.d.ellipse((cx - rr, yy - 26 - rr // 2, cx + rr, yy - 26 + rr // 2), outline=A.hex_rgb(h), width=2)
        yy += 8
        s.text((x + 8, yy), "Unit specials -> VFX", 12, "sun_gold")
        yy += 18
        for uid, u in BAL["factions"][fid]["units"].items():
            yy = wrap(s, x + 8, yy, f"{uid}: " + ", ".join(R.unit_vfx(u)), cw - 24, 10, "frost_white") + 2
        sh = BAL["factions"][fid]["shrine"]
        sa = BAL["factions"][fid]["sanctum"]
        yy = wrap(s, x + 8, yy + 6, f"Sanctum {sa['id']} ({sa['type']}) and Shrine {sh['id']} ({sh['type']}): one trigger effect each at priority 2.", cw - 24, 10, "spirit_glow")
    s.text((16, H - 40), "Attack-type hit sparks (shared by all factions):", 12, "sun_gold")
    x = 360
    for at, d in VFX["attack_types"].items():
        s.text((x, H - 40), at, 11, "frost_white")
        swatches(s, x + 50, H - 42, d["ramp"], 14, 2)
        x += 220
    s.save("12_faction_vfx.png")


def sheet_13():
    Z = 2
    sets = {fid: [(st, render_structure(st)) for st in STRUCTS if st["faction"] == fid and st["kind"] != "overlay"] for fid in LAUNCH}
    W = max(2140, max(250 + sum(img.width * Z + 10 for _, img in row) for row in sets.values()) + 20)
    top = max(img.height for row in sets.values() for _, img in row) - 3
    s = A.Sheet(W, 3000)
    s.title("13  BUILDING ARCHITECTURE: one civilisation per faction, recognisable by silhouette",
            "Every faction's full structure set at 2x in its own materials, plus damage states. Blockouts: roof language and massing only. " + NOTE)
    y = 64
    for fid in LAUNCH:
        f = FAC["factions"][fid]
        a = f["architecture"]
        s.text((16, y + 8), A_title(fid), 15, "sun_gold")
        wrap(s, 16, y + 28, f"{a['primary']}; {a['secondary']}; roof: {a['roof']}; glow: {a['glow']}", 220, 10)
        base = y + top * Z + 4
        x = 250
        s.line([(250, base), (W - 20, base)], "gunmetal")
        for st, img in sets[fid]:
            place(s, img, x, base, [img.width // 2, img.height - 3], Z, box=False)
            s.text((x, base + 6), st["id"], 9, "lavender_grey")
            x += img.width * Z + 10
        y = base + 26
    s.text((16, y + 4), "DAMAGE STATES (barracks, 3x): construct, 100%, 50%, 25%, destroyed - physical damage, not colour change", 13, "sun_gold")
    st = next(x for x in STRUCTS if x["id"] == "squire_hall")
    img = render_structure(st)
    x = 16
    base = y + 30 + img.height * 3
    for lvl, label in enumerate(("construct", "100%", "50%", "25%", "destroyed")):
        if label == "construct":
            im = img.copy()
            p = im.load()
            for yy in range(im.height):
                for xx in range(im.width):
                    if p[xx, yy][3] and (yy < im.height // 2 or (xx + yy) % 4 == 0):
                        p[xx, yy] = (0, 0, 0, 0) if yy < im.height // 2 else A.hex_rgb("#755C5D") + (255,)
        else:
            im = B.damage_state(img, lvl - 1)
        place(s, im, x, base, [im.width // 2, im.height - 3], 3, box=False)
        s.text((x, base + 6), label, 11, "frost_white")
        x += im.width * 3 + 30
    s.fit(max(1500, base + 30))
    s.save("13_building_architecture.png")


def tile(kind, seed):
    """One ground tile at the spec's tile size; detail is placed on purpose (ART_BIBLE.md 2.4, 16.2)."""
    import random
    r = random.Random(seed)
    n = A.PX_PER_WU
    zones = {"path": ["#583A2F", "#755C5D", "#A7A084"], "verge": ["#3C471B", "#716854", "#A7A084"],
             "sunmarch": ["#252B34", "#4E535B", "#7B7E85"], "marrowkin": ["#302355", "#534D6F", "#746B91"],
             "goldbanner": ["#3C471B", "#716854", "#A7A084"], "brimhorn": ["#311E22", "#583A2F", "#9B443C"],
             "ring": ["#4E535B", "#7B7E85", "#CCC7AA"]}
    d, m, l = (A.hex_rgb(h) + (255,) for h in zones[kind])
    im = Image.new("RGBA", (n, n), m)
    p = im.load()
    paved = kind in ("sunmarch", "marrowkin", "ring")
    if paved:
        # flagstones: mortar lines, offset every row of stones, one lit edge per stone
        half = n // 2
        for yy in (0, half):
            for i in range(n):
                p[i, yy] = d
            off = 0 if yy == 0 else n // 4
            for xx in (off, off + half):
                for j in range(yy, yy + half):
                    p[xx % n, j] = d
                p[(xx + 1) % n, yy + 1] = l
                p[(xx + 2) % n, yy + 1] = l
    else:
        # packed earth: a few deliberate pebbles (lit top pixel, shadow pixel below), never single-pixel noise;
        # as many per tile area as at 16 px per tile
        for _ in range(round((3 if kind == "path" else 4) * (n / A.PLAN_PX_PER_WU) ** 2)):
            x, y = r.randrange(1, n - 2), r.randrange(1, n - 3)
            p[x, y] = l
            p[x + 1, y] = l
            p[x, y + 1] = d
            p[x + 1, y + 1] = d
        x, y = r.randrange(2, n - 4), r.randrange(3, n - 3)
        for k in range(4):
            p[x + k, y + (k % 2)] = d
    if kind == "brimhorn":
        x, y = r.randrange(5, n - 5), 0
        while y < n:
            p[x, y] = A.hex_rgb("#EFA323") + (255,)
            if y % 3 == 2:
                x = max(1, min(n - 2, x + r.choice((-1, 1))))
            y += 1
    return im


def sheet_14():
    W, H = 1960, 1180
    n = A.PX_PER_WU
    cell = n * 6 + 8
    zs = 48 // n             # the lane strip: 1 tile = 48 px on the sheet
    s = A.Sheet(W, 2400)
    s.title("14  ENVIRONMENT AND TILESET: the Grand Siege Conclave arena (GDD 1.2)",
            f"The lane is a coliseum floor: neutral packed earth in the middle, each base dressed by its faction. {n}x{n} tiles shown at 6x and as a 1x strip. Ground stays mid-dark and low-saturation so outlined units read.")
    x, y = 16, 70
    for k, kind in enumerate(("path", "verge", "ring", "sunmarch", "marrowkin", "goldbanner", "brimhorn")):
        for v in range(3):
            im = tile(kind, k * 10 + v)
            s.paste_scaled(im, (x + v * cell, y), 6)
        s.text((x + 3 * cell + 8, y + n * 3 - 8), kind, 13, "frost_white")
        y += cell
        if y > 70 + cell * 4:
            x, y = 720, 70
    # lane cross-section strip
    yy = 70 + cell * 5 + 20
    s.text((16, yy), f"LANE AT {zs}x: faction base | verge | Conclave path | Banner ring | path | enemy base (tiles -2 to 60 scaled down, 1 tile = {n * zs} px here)", 12, "sun_gold")
    strip = Image.new("RGBA", (n * 40, n * 8), (0, 0, 0, 0))
    for tx in range(40):
        for ty in range(8):
            kind = "verge" if ty in (0, 1, 6, 7) else "path"
            if tx < 6 and ty in (0, 1, 6, 7):
                kind = "sunmarch"
            if tx > 33 and ty in (0, 1, 6, 7):
                kind = "brimhorn"
            if 17 <= tx <= 22 and 2 <= ty <= 5:
                kind = "ring"
            strip.paste(tile(kind, tx * 31 + ty), (tx * n, ty * n))
    s.paste_scaled(strip, (16, yy + 20), zs)
    # value band chart
    vy = yy + 20 + n * 8 * zs + 20
    s.text((16, vy), "VALUE BANDS (WCAG relative luminance). Units must sit above or below the ground band, and the outline must contrast with the ground.", 12, "sun_gold")
    bands = [("ground path", ["#583A2F", "#755C5D", "#A7A084"]), ("ground verge", ["#3C471B", "#716854", "#A7A084"]),
             ("outline", ["#101E39"]), ("unit lights", ["#FFFFFF", "#DDDEE1", "#CCC7AA", "#FAC053", "#F0C8AB"])]
    bx = 16
    for name, hexes in bands:
        s.text((bx, vy + 22), name, 11, "frost_white")
        for j, h in enumerate(hexes):
            s.rect((bx + j * 26, vy + 40, bx + j * 26 + 22, vy + 62), fill=h, outline="gunmetal")
            s.text((bx + j * 26, vy + 66), f"{A.luminance(h):.2f}", 9, "lavender_grey")
        bx += max(len(hexes) * 26, 110) + 40
    wrap(s, 1000, vy + 20, f"Outline #101E39 on the verge mid #716854: {A.contrast('#101E39', '#716854'):.2f}:1; on the path mid #755C5D: "
         f"{A.contrast('#101E39', '#755C5D'):.2f}:1. Rule: ground mid tones stay between 0.08 and 0.15 luminance so the outline keeps 2.5:1 or more (ART_BIBLE.md 16.3). Props: at most 1 per 3 tiles on the verge, none on the path.", 900, 11)
    s.fit(max(H, vy + 110))
    s.save("14_environment_tileset.png")


def sheet_15():
    W = 1960
    vw, vh = A.VIEW
    y9 = 70 + vh + 40            # below the HUD and its label
    s = A.Sheet(W, max(760, y9 + 190))
    s.title(f"15  UI AND HUD: the match HUD at the {vw}x{vh} logical view (1x)",
            "UI art is pixel art at 1x scaled by the world's integer factor; text renders at native resolution (GDD 12.2). Smallest text: 14 px at 1920x1080. "
            "Layout: ART_BIBLE.md 17.3 (GDD v2.12).")
    t = UI["tokens"]

    def hud(x0, y0, w, h, Z, label):
        # UI art is drawn at 1x on the logical view, so its lengths follow the density (A.plan_px); text does not
        u = A.plan_px
        s.rect((x0, y0, x0 + w * Z, y0 + h * Z), fill="olive_drab", outline="gunmetal")
        s.rect((x0, y0 + int(h * 0.42) * Z, x0 + w * Z, y0 + int(h * 0.42 + 4 * A.PX_PER_WU) * Z), fill="dark_umber")
        s.rect((x0, y0, x0 + w * Z, y0 + u(24) * Z), fill=t["panel_bg"], outline=t["panel_border"])
        s.text((x0 + 6, y0 + 4), "MINIMAP STRIP: lane 0-60, unit dots, Gates, Keeps, Banner", 10, "frost_white")
        s.rect((x0 + w * Z // 2 - u(60), y0 + u(24) * Z, x0 + w * Z // 2 + u(60), y0 + u(40) * Z), fill=t["panel_bg_raised"], outline=t["frame_gold"])
        s.text((x0 + w * Z // 2, y0 + (u(24) + 2) * Z), "Banner: A   7:10", 12, "pure_white", "ma")
        s.rect((x0 + u(4), y0 + u(26) * Z, x0 + u(150), y0 + u(38) * Z), fill=t["panel_bg"], outline=t["panel_border"])
        s.text((x0 + u(4) + 4, y0 + (u(26) + 2) * Z), "gold 342  favor 60  supply 18", 10, "sun_gold")
        bar_h = u(52)
        s.rect((x0, y0 + (h - bar_h) * Z, x0 + w * Z, y0 + h * Z), fill=t["panel_bg"], outline=t["panel_border"])
        for k in range(3):
            px = x0 + u(6) + k * u(35) * Z
            s.rect((px, y0 + (h - bar_h + u(6)) * Z, px + u(32) * Z, y0 + (h - u(6)) * Z), fill=t["panel_bg_raised"], outline=t["frame_gold"])
            s.text((px + 4, y0 + (h - bar_h + u(6) + 2) * Z), f"hero {k + 1}", 10, "frost_white")
        s.text((x0 + u(230), y0 + (h - u(40)) * Z), "build bar (the builder's orders) / repair / Crowd Boons / Wrathfall", 10, "lavender_grey")
        s.rect((x0 + w * Z - u(110), y0 + (h - bar_h + u(6)) * Z, x0 + w * Z - u(6), y0 + (h - u(6)) * Z), fill=t["panel_bg_raised"], outline=t["panel_border"])
        s.text((x0 + w * Z - u(110) + 6, y0 + (h - bar_h + u(6) + 2) * Z), "selection: builder", 10, "frost_white")
        s.text((x0, y0 + h * Z + 6), label, 12, "sun_gold")
    hud(16, 70, vw, vh, 1, f"{vw}x{vh} logical at 1x (x{1080 // vh} = 1920x1080, x{2160 // vh} = 3840x2160); "
        "wider or taller screens widen the battlefield and keep the HUD anchored to the edges (GDD 12.2)")
    x, y = 1380, 70
    s.text((x, y), "UI TOKENS (palette_ui.json)", 13, "sun_gold")
    y += 22
    for k, (name, h) in enumerate(t.items()):
        s.rect((x, y, x + 14, y + 12), fill=h, outline="gunmetal")
        s.text((x + 20, y), f"{name}  {h}", 10, "frost_white")
        y += 15
        if y > s.im.height - 30:
            x, y = 1680, 92
    s.text((16, y9), "9-SLICE PANEL FRAME at 4x: 1 px outline (#000000), 1 px bevel light, 1 px gold inner line on focus. Corners 4x4; edges tile.", 12, "sun_gold")
    fx, fy, Z = 16, y9 + 30, 4
    frame = Image.new("RGBA", (24, 16), A.hex_rgb(t["panel_bg"]) + (255,))
    p = frame.load()
    for i in range(24):
        p[i, 0] = p[i, 15] = (0, 0, 0, 255)
        p[i, 1] = A.hex_rgb(t["panel_bevel_light"]) + (255,)
        if 1 < i < 22:
            p[i, 2] = A.hex_rgb(t["frame_gold"]) + (255,)
    for j in range(16):
        p[0, j] = p[23, j] = (0, 0, 0, 255)
        p[1, j] = A.hex_rgb(t["panel_border"]) + (255,)
    s.paste_scaled(frame, (fx, fy), Z)
    s.paste_scaled(frame, (fx + 120, fy), 2)
    wrap(s, 16, y9 + 120, "Hierarchy: 1 match state (the Banner holder, the timer, Siege Bell and Final Charge; Keep and Gate HP on the minimap) top centre; "
         "2 heroes and buyouts bottom left; 3 the builder's build bar, repair, Crowd Boons and Wrathfall bottom centre; "
         "4 selection (the builder and its queue, a building, or a unit) bottom right; 5 combat log as a collapsible side strip. Team colours appear only on team-owned information. Rarity: common frost white, rare sky blue, mythic magenta.",
         1300, 11)
    s.save("15_ui_hud.png")


SHEETS = {"01": sheet_01, "02": sheet_02, "03": sheet_03, "04": sheet_04, "05": sheet_05, "06": sheet_06, "07": sheet_07,
          "08": sheet_08, "09": sheet_09, "10": sheet_10, "11": sheet_11, "12": sheet_12, "13": sheet_13, "14": sheet_14, "15": sheet_15}


def main():
    os.makedirs(A.SHEETS, exist_ok=True)
    want = sys.argv[1:] or list(SHEETS)
    for k in want:
        SHEETS[k]()
        print(f"sheet {k} done")


if __name__ == "__main__":
    main()
