"""Scale blockouts for the reference sheets.

A blockout is a flat-shaded silhouette at the exact pixel size of an art spec. It proves
proportions, canvas fit and anchors. It is not production art and never ships.

Shapes are drawn without anti-aliasing into a material-index image, shaded with the
mirror-safe light rule (light on top planes, shade underneath; no left/right bias,
ART_BIBLE.md 2.5) and outlined with the universal outline colour.

Body plans are written in plan pixels (artlib.PLAN_PX_PER_WU, sixteenths of a tile) around the
figure's anchor; Fig maps every coordinate to the spec's density, so one plan draws at any
density. Shading lines, single-pixel accents and the outline stay 1 px.
"""
import math

from PIL import Image, ImageDraw

import artlib as A

OUTLINE = A.hex_rgb("#101E39")
K = A.PX_PER_WU / A.PLAN_PX_PER_WU     # canvas px per plan px


def steps(a, b, step):
    """range() for plan coordinates, which are fractional when K is not a whole number."""
    while a < b:
        yield a
        a += step


class Fig:
    def __init__(self, cw, ch, anchor, ramps):
        self.cw, self.ch = cw, ch
        self.ax, self.ay = anchor
        self.k = K
        self.ramps = ramps                     # material -> [dark, mid, light] hex
        self.mats = list(ramps)
        self.im = Image.new("L", (cw, ch), 0)
        self.d = ImageDraw.Draw(self.im)

    def v(self, mat, tone=1):
        return 1 + self.mats.index(mat) * 3 + tone

    def _edge(self, v, o):
        """A pixel edge in plan px -> canvas px, scaled around the anchor coordinate o."""
        return round(o + (v - o) * self.k)

    def _pt(self, x, y):
        """A pixel in plan px -> the canvas pixel under its scaled centre."""
        return (math.floor(self.ax + (x + 0.5 - self.ax) * self.k),
                math.floor(self.ay + (y + 0.5 - self.ay) * self.k))

    def _box(self, x0, y0, x1, y1):
        """An inclusive plan-px box -> an inclusive canvas box."""
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        X0, Y0 = self._edge(x0, self.ax), self._edge(y0, self.ay)
        X1, Y1 = self._edge(x1 + 1, self.ax) - 1, self._edge(y1 + 1, self.ay) - 1
        return X0, Y0, max(X0, X1), max(Y0, Y1)

    def rect(self, x0, y0, x1, y1, mat, shade=True):
        x0, y0, x1, y1 = self._box(x0, y0, x1, y1)
        self.d.rectangle((x0, y0, x1, y1), fill=self.v(mat))
        if shade and y1 - y0 >= 2:
            self.d.line((x0, y0, x1, y0), fill=self.v(mat, 2))
            self.d.line((x0, y1, x1, y1), fill=self.v(mat, 0))

    def ell(self, x0, y0, x1, y1, mat, shade=True):
        x0, y0, x1, y1 = self._box(x0, y0, x1, y1)
        self.d.ellipse((x0, y0, x1, y1), fill=self.v(mat, 0 if shade else 1))
        if shade:
            if y1 - y0 >= 2:
                self.d.ellipse((x0, y0, x1, y1 - 1), fill=self.v(mat))
            if y1 - y0 >= 4 and x1 - x0 >= 3:
                h = max(1, (y1 - y0) // 3)
                self.d.ellipse((x0 + 1, y0, x1 - 1, y0 + h), fill=self.v(mat, 2))

    def poly(self, pts, mat, tone=1):
        self.d.polygon([self._pt(x, y) for x, y in pts], fill=self.v(mat, tone))

    def line(self, pts, mat, tone=1, width=1):
        self.d.line([self._pt(x, y) for x, y in pts], fill=self.v(mat, tone), width=max(1, int(width * self.k)))

    def px(self, x, y, mat, tone=1):
        x, y = self._pt(x, y)
        if 0 <= x < self.cw and 0 <= y < self.ch:
            self.im.putpixel((x, y), self.v(mat, tone))

    def render(self, team_alpha=False):
        """RGBA image. team_alpha: write team-slot pixels with alpha 252/253/254 (ART_BIBLE.md 4.4)."""
        src = self.im.load()
        out = Image.new("RGBA", (self.cw, self.ch), (0, 0, 0, 0))
        o = out.load()
        cols = {}
        for i, m in enumerate(self.mats):
            for t in range(3):
                a = 252 + t if team_alpha and m == "team" else 255
                cols[1 + i * 3 + t] = A.hex_rgb(self.ramps[m][t]) + (a,)
        for y in range(self.ch):
            for x in range(self.cw):
                if src[x, y]:
                    o[x, y] = cols[src[x, y]]
        for y in range(self.ch):
            for x in range(self.cw):
                if src[x, y]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.cw and 0 <= ny < self.ch and src[nx, ny]:
                        o[x, y] = OUTLINE + (255,)
                        break
        return out


def ramp3(r):
    """Pick dark, mid, light from a ramp of any length."""
    if len(r) == 1:
        return [r[0]] * 3
    if len(r) == 2:
        return [r[0], r[1], r[1]]
    return [r[0], r[len(r) // 2], r[-1]] if len(r) <= 4 else [r[1], r[len(r) // 2], r[-2]]


def faction_ramps(fid):
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    _, _, master = A.master()
    out = {"team": fac["teams"]["a"]["ramp"]}
    if fid in fac["factions"]:
        rs = fac["factions"][fid]["ramps"]
    else:
        rs = dict(fac["hero_classes"]["guild_materials"])
    for k, r in rs.items():
        out[k] = ramp3(master[r] if isinstance(r, str) else r)
    for k in ("bone", "steel_cool", "leather_wood", "skin_light", "fire", "spectral", "arcane", "lava", "gold_warm",
              "stone_pale", "stone_crypt", "basalt", "skin_undead", "copper", "olive_cloth", "healing", "ice"):
        out.setdefault(k, ramp3(master[k]))
    return out


# ------------------------------------------------------------------ body plans

def humanoid(f, s, w, kit):
    """East-facing humanoid. s = stature px (feet to crown), w = body width px; kit lengths are plan px."""
    s, w = s / f.k, w / f.k
    ax, gy = f.ax, f.ay - kit.get("hover", 0)
    m = kit.get("mats", {})
    body, cloth, skin, metal = m.get("body", "steel_cool"), m.get("cloth", "team"), m.get("skin", "skin_light"), m.get("metal", "steel_cool")
    tiny = s < 17
    hd = max(4, round(s * (0.30 if tiny else 0.24)))
    ll = round(s * 0.40)
    tl = s - ll - hd
    sw = max(6, round(w * 0.62 * kit.get("bulk", 1.0)))
    top = gy - s
    head_y, torso_y, leg_y = top, top + hd, gy - ll
    if kit.get("cape"):
        f.rect(ax - sw // 2 - 2, torso_y, ax - sw // 2 + 1, gy - 3, cloth)
    if kit.get("back") == "quiver":
        f.rect(ax - sw // 2 - 1, torso_y - 1, ax - sw // 2 + 1, torso_y + tl, "leather_wood")
    if kit.get("wings"):
        f.poly([(ax - 2, torso_y + 1), (ax - sw - 6, torso_y - 6), (ax - sw - 4, torso_y + tl + 2)], kit["wings"], 2)
        f.poly([(ax - 2, torso_y + 3), (ax - sw - 3, torso_y + 1), (ax - sw - 2, torso_y + tl + 3)], kit["wings"], 1)
    if kit.get("robe"):
        f.poly([(ax - sw // 2, torso_y + tl - 1), (ax + sw // 2, torso_y + tl - 1), (ax + sw // 2 + 2, gy - 1), (ax - sw // 2 - 2, gy - 1)], kit.get("robe_mat", cloth))
        f.line([(ax - sw // 2 - 2, gy - 1), (ax + sw // 2 + 2, gy - 1)], kit.get("robe_mat", cloth), 0)
    else:
        lw = max(2, sw // 3)
        lm = "bone" if kit.get("skeleton") else m.get("legs", body)
        f.rect(ax - lw - 1, leg_y, ax - 1, gy - 1, lm)
        f.rect(ax + 1, leg_y, ax + lw + 1, gy - 1, lm)
    tw = sw if not kit.get("skeleton") else max(4, sw - 2)
    f.rect(ax - tw // 2, torso_y, ax + tw // 2, torso_y + tl, body)
    if kit.get("belly"):
        f.ell(ax - tw // 2 - 2, torso_y + tl // 3, ax + tw // 2 + 3, torso_y + tl + 3, kit["belly"])
    if kit.get("skeleton"):
        for yy in steps(torso_y + 2, torso_y + tl, 2):
            f.line([(ax - tw // 2 + 1, yy), (ax + tw // 2 - 1, yy)], "bone", 0)
        # skeletons carry their team slot as a rag sash at the waist
        f.rect(ax - tw // 2, torso_y + tl - 1, ax + tw // 2, torso_y + tl + 1, "team")
    if kit.get("tabard", True) and not kit.get("skeleton"):
        f.rect(ax - 1, torso_y + 1, ax + 1, torso_y + tl + (2 if not kit.get("robe") else 0), cloth)
    hw = max(3, hd - (0 if tiny else 1))
    hx0 = ax - hw // 2 + (1 if not tiny else 0)
    f.rect(hx0, head_y, hx0 + hw - 1, head_y + hd - 1, "bone" if kit.get("skeleton") else skin)
    hat = kit.get("head")
    if hat == "helm":
        f.rect(hx0 - 1, head_y - 1, hx0 + hw, head_y + hd - 2, metal)
        f.line([(hx0 + 1, head_y + hd // 2), (hx0 + hw, head_y + hd // 2)], "night", 0) if "night" in f.mats else None
    elif hat == "crest":
        f.rect(hx0 - 1, head_y - 1, hx0 + hw, head_y + hd - 2, metal)
        f.rect(ax - 1, head_y - 3, ax + 1, head_y - 1, kit.get("crest_mat", "gold_warm"))
    elif hat == "hood":
        f.poly([(hx0 - 1, head_y + hd), (hx0 - 1, head_y), (ax, head_y - 2), (hx0 + hw, head_y), (hx0 + hw, head_y + 2)], kit.get("hood_mat", cloth))
        f.rect(hx0 + 1, head_y + 2, hx0 + hw - 1, head_y + hd - 2, skin)
    elif hat == "hat":
        f.rect(hx0 - 3, head_y + 1, hx0 + hw + 2, head_y + 1, kit.get("hat_mat", "leather_wood"))
        f.rect(hx0, head_y - 2, hx0 + hw - 1, head_y + 1, kit.get("hat_mat", "leather_wood"))
    elif hat == "pointed":
        f.poly([(hx0 - 2, head_y + 1), (hx0 + hw + 1, head_y + 1), (ax - 3, head_y - 5)], kit.get("hat_mat", cloth))
    elif hat == "horns":
        f.rect(hx0 - 1, head_y - 1, hx0 + hw, head_y + hd // 2, metal)
        f.line([(hx0 - 1, head_y), (hx0 - 3, head_y - 2), (hx0 - 2, head_y - 4)], "bone", 2, 1)
        f.line([(hx0 + hw, head_y), (hx0 + hw + 2, head_y - 2), (hx0 + hw + 1, head_y - 4)], "bone", 2, 1)
    elif hat == "crown":
        f.rect(hx0, head_y - 2, hx0 + hw - 1, head_y, kit.get("crown_mat", "gold_warm"))
        f.px(hx0, head_y - 3, kit.get("crown_mat", "gold_warm"), 2)
        f.px(hx0 + hw - 1, head_y - 3, kit.get("crown_mat", "gold_warm"), 2)
    elif hat == "mitre":
        f.poly([(hx0, head_y), (hx0 + hw - 1, head_y), (ax + 1, head_y - 4)], kit.get("hat_mat", "gold_warm"))
    elif hat == "skull":
        f.rect(hx0 - 1, head_y - 2, hx0 + hw, head_y + 1, "bone")
        f.line([(hx0 - 1, head_y - 1), (hx0 - 3, head_y - 4)], "bone", 2)
        f.line([(hx0 + hw, head_y - 1), (hx0 + hw + 2, head_y - 4)], "bone", 2)
    eye = kit.get("eye")
    if eye:
        f.px(hx0 + hw - 2, head_y + hd // 2, eye, 2)
    fx = ax + tw // 2
    arm_y = torso_y + 1
    wpn = kit.get("weapon")
    wm = kit.get("weapon_mat", metal)
    if wpn == "sword":
        f.line([(fx + 1, arm_y + 3), (fx + 3, arm_y - 3)], wm, 2)
    elif wpn == "greatsword":
        f.line([(fx + 1, arm_y + 4), (fx + 5, arm_y - 6)], wm, 2, 2)
    elif wpn == "cleaver":
        f.line([(fx + 1, arm_y + 4), (fx + 3, arm_y - 2)], "leather_wood", 0)
        f.rect(fx + 2, arm_y - 5, fx + 6, arm_y - 1, wm)
    elif wpn == "mace":
        f.line([(fx + 1, arm_y + 3), (fx + 3, arm_y - 2)], "leather_wood", 0)
        f.rect(fx + 2, arm_y - 4, fx + 4, arm_y - 2, wm)
    elif wpn == "bow":
        f.line([(fx + 3, arm_y - 3), (fx + 5, arm_y + 2), (fx + 3, arm_y + 7)], "leather_wood", 1)
    elif wpn == "longbow":
        f.line([(fx + 3, torso_y - hd - 1), (fx + 5, arm_y + 3), (fx + 3, gy - 3)], kit.get("bow_mat", "leather_wood"), 2)
    elif wpn == "crossbow":
        f.rect(fx, arm_y + 2, fx + 5, arm_y + 3, "leather_wood")
        f.line([(fx + 5, arm_y), (fx + 5, arm_y + 5)], wm, 1)
    elif wpn == "staff":
        f.line([(fx + 2, gy - 1), (fx + 2, top - 1)], "leather_wood", 1)
        f.rect(fx + 1, top - 3, fx + 3, top - 1, kit.get("staff_top", "gold_warm"))
    elif wpn == "pike":
        f.line([(fx + 1, gy - 1), (fx + 1, gy - 37)], "leather_wood", 1)
        f.line([(fx + 1, gy - 37), (fx + 1, gy - 40)], wm, 2)
    elif wpn == "harpoon":
        f.line([(fx - 6, arm_y + 6), (fx + 8, arm_y - 2)], "leather_wood", 1)
        f.line([(fx + 8, arm_y - 2), (fx + 10, arm_y - 3)], kit.get("tip_mat", wm), 2)
    elif wpn == "scythe":
        f.line([(fx + 1, gy - 1), (fx + 2, top - 3)], "leather_wood", 0)
        f.line([(fx + 2, top - 3), (fx + 8, top - 1), (fx + 10, top + 3)], wm, 2, 1)
    elif wpn == "rod":
        f.line([(fx + 1, arm_y + 4), (fx + 3, arm_y - 4)], "copper", 2)
    elif wpn == "fangs":
        f.line([(fx + 1, arm_y + 2), (fx + 4, arm_y)], wm, 2)
        f.line([(ax - tw // 2 - 1, arm_y + 3), (ax - tw // 2 - 3, arm_y + 1)], wm, 2)
    elif wpn == "book":
        f.rect(fx, arm_y + 2, fx + 3, arm_y + 4, "leather_wood")
    sh = kit.get("shield")
    if sh == "kite":
        f.poly([(fx - 1, arm_y), (fx + 4, arm_y), (fx + 4, arm_y + tl - 2), (fx + 1, arm_y + tl + 2), (fx - 1, arm_y + tl - 2)], kit.get("shield_mat", cloth))
    elif sh == "tower":
        f.rect(fx - 1, arm_y - 2, fx + 4, gy - 3, kit.get("shield_mat", metal))
    elif sh == "round":
        f.ell(fx - 2, arm_y - 1, fx + 5, arm_y + 7, kit.get("shield_mat", "gold_warm"))
    elif sh == "buckler":
        f.ell(ax - tw // 2 - 3, arm_y + 1, ax - tw // 2 + 1, arm_y + 5, metal)
    if kit.get("orbit"):
        for i, c in enumerate(kit["orbit"]):
            f.rect(fx + 4 + i * 3, arm_y - 2 - (i % 2) * 2, fx + 5 + i * 3, arm_y - 1 - (i % 2) * 2, c)
    if kit.get("hem_fade"):
        for x in steps(ax - sw // 2 - 1, ax + sw // 2 + 2, 2):
            f.px(x, gy, kit.get("robe_mat", cloth), 0)


def quadruped_horse(f, kit):
    ax, gy = f.ax, f.ay
    m = kit["mats"]
    f.rect(ax - 14, gy - 18, ax + 8, gy - 10, m["horse"])
    for lx in (ax - 13, ax - 9, ax + 3, ax + 6):
        f.rect(lx, gy - 10, lx + 1, gy - 1, m["horse"])
    f.poly([(ax + 6, gy - 18), (ax + 12, gy - 24), (ax + 14, gy - 22), (ax + 10, gy - 15)], m["horse"])
    f.rect(ax - 14, gy - 17, ax + 6, gy - 13, "team", shade=False)
    humanoid_rider(f, ax - 4, gy - 18, m, kit)
    f.line([(ax - 2, gy - 22), (ax + 20, gy - 24)], "leather_wood", 2)
    f.line([(ax + 20, gy - 24), (ax + 23, gy - 25)], m.get("metal", "steel_cool"), 2)


def humanoid_rider(f, cx, seat_y, m, kit):
    f.rect(cx - 3, seat_y - 9, cx + 3, seat_y, m.get("body", "steel_cool"))
    f.rect(cx - 2, seat_y - 14, cx + 2, seat_y - 10, m.get("metal", "steel_cool"))
    if kit.get("crest"):
        f.rect(cx - 1, seat_y - 16, cx + 1, seat_y - 14, "gold_warm")


def mammoth(f, kit):
    ax, gy = f.ax, f.ay
    m = kit["mats"]
    f.ell(ax - 42, gy - 44, ax + 2, gy - 12, m["fur"])
    for lx in (ax - 38, ax - 30, ax - 12, ax - 4):
        f.rect(lx, gy - 16, lx + 6, gy - 1, m["fur"])
    f.ell(ax - 6, gy - 46, ax + 12, gy - 26, m["fur"])
    f.line([(ax + 10, gy - 30), (ax + 14, gy - 18), (ax + 12, gy - 8)], m["fur"], 0, 3)
    f.line([(ax + 6, gy - 28), (ax + 16, gy - 22), (ax + 18, gy - 28)], "bone", 2, 2)
    f.rect(ax - 34, gy - 52, ax - 12, gy - 42, m["wood"])
    f.rect(ax - 33, gy - 51, ax - 13, gy - 49, "team", shade=False)
    f.rect(ax - 28, gy - 58, ax - 24, gy - 52, m["body"])
    f.rect(ax - 20, gy - 58, ax - 16, gy - 52, m["body"])


def wyvern(f, kit):
    ax, gy = f.ax, f.ay - 8
    m = kit["mats"]
    f.ell(ax - 16, gy - 18, ax + 8, gy - 6, m["scale"])
    f.poly([(ax - 16, gy - 12), (ax - 30, gy - 8), (ax - 16, gy - 9)], m["scale"])
    f.poly([(ax + 4, gy - 16), (ax + 14, gy - 26), (ax + 18, gy - 24), (ax + 10, gy - 12)], m["scale"])
    f.poly([(ax - 8, gy - 16), (ax - 20, gy - 38), (ax + 2, gy - 22)], m["wing"], 1)
    f.rect(ax - 10, gy - 6, ax - 8, gy - 1, m["scale"])
    f.rect(ax - 2, gy - 6, ax, gy - 1, m["scale"])
    humanoid_rider(f, ax - 6, gy - 16, m, kit)
    f.line([(ax - 4, gy - 22), (ax + 16, gy - 30)], "leather_wood", 1)
    f.ell(ax - 18, f.ay - 3, ax + 10, f.ay - 1, "shadow", shade=False) if "shadow" in f.mats else None


def golem(f, h, w, kit):
    h, w = h / f.k, w / f.k
    ax, gy = f.ax, f.ay
    m = kit["mats"]
    core = m["core"]
    leg = round(h * 0.33)
    f.rect(ax - w // 3, gy - leg, ax - 3, gy - 1, core)
    f.rect(ax + 3, gy - leg, ax + w // 3, gy - 1, core)
    f.rect(ax - w // 2 + 2, gy - h + 8, ax + w // 2 - 2, gy - leg + 2, core)
    f.rect(ax - 3, gy - h, ax + 4, gy - h + 7, core)
    if kit.get("eye"):
        f.px(ax + 2, gy - h + 3, kit["eye"], 2)
    f.rect(ax + w // 2 - 3, gy - h + 9, ax + w // 2 + 4, gy - leg + 6, core)
    f.rect(ax + w // 2 - 2, gy - leg + 5, ax + w // 2 + 6, gy - leg + 12, core)
    f.rect(ax - w // 2 - 3, gy - h + 9, ax - w // 2 + 3, gy - leg + 4, core)
    if kit.get("glow"):
        for y in steps(gy - h + 12, gy - leg, 5):
            f.line([(ax - w // 2 + 4, y), (ax + w // 2 - 5, y + 2)], kit["glow"], 2)
    if kit.get("ribs"):
        for y in steps(gy - h + 11, gy - leg, 3):
            f.line([(ax - w // 2 + 4, y), (ax + w // 2 - 4, y)], "bone", 0)
    f.rect(ax - 2, gy - h + 9, ax + 2, gy - leg, "team", shade=False) if kit.get("team_strip", True) else None


def stitch_giant(f, h, w, kit):
    h, w = h / f.k, w / f.k
    ax, gy = f.ax, f.ay
    m = kit["mats"]
    f.rect(ax - 9, gy - 14, ax - 3, gy - 1, m["flesh"])
    f.rect(ax + 3, gy - 14, ax + 9, gy - 1, m["flesh"])
    f.ell(ax - w // 2, gy - h + 6, ax + w // 2, gy - 11, m["flesh"])
    f.rect(ax + 2, gy - h, ax + 8, gy - h + 6, m["flesh"])
    for y in steps(gy - h + 12, gy - 14, 6):
        f.line([(ax - 8, y), (ax + 6, y + 3)], "bone", 0)
    f.line([(ax + w // 2 - 2, gy - h + 14), (ax + w // 2 + 6, gy - 6)], "leather_wood", 0, 2)
    f.rect(ax + w // 2 + 2, gy - 12, ax + w // 2 + 10, gy - 2, "stone_crypt")
    f.rect(ax - 4, gy - h + 10, ax - 1, gy - 14, "team", shade=False)


def trebuchet(f, kit):
    ax, gy = f.ax, f.ay
    m = kit["mats"]
    wood = m["wood"]
    f.rect(ax - 28, gy - 10, ax + 28, gy - 7, wood)
    for wx in (ax - 22, ax + 18):
        f.ell(wx - 5, gy - 11, wx + 5, gy - 1, wood)
    f.poly([(ax - 14, gy - 9), (ax - 2, gy - 44), (ax + 2, gy - 44), (ax + 14, gy - 9)], wood, 1)
    f.poly([(ax - 9, gy - 9), (ax - 1, gy - 38), (ax + 1, gy - 38), (ax + 9, gy - 9)], wood, 0)
    f.line([(ax - 20, gy - 30), (ax + 26, gy - 52)], wood, 2, 2)
    f.rect(ax + 18, gy - 50, ax + 28, gy - 40, m["metal"])
    f.line([(ax - 20, gy - 30), (ax - 26, gy - 18)], "leather_wood", 0)
    f.rect(ax - 28, gy - 18, ax - 24, gy - 14, "stone_crypt")
    f.rect(ax - 6, gy - 44, ax + 6, gy - 42, "team", shade=False)


def ram(f, kit):
    ax, gy = f.ax, f.ay
    m = kit["mats"]
    f.poly([(ax - 34, gy - 8), (ax - 30, gy - 28), (ax + 6, gy - 28), (ax + 10, gy - 8)], m["roof"])
    f.line([(ax - 30, gy - 27), (ax + 6, gy - 27)], "team", 1, 2)
    f.rect(ax - 26, gy - 14, ax + 14, gy - 11, m["wood"])
    f.rect(ax + 10, gy - 16, ax + 14, gy - 9, m["metal"])
    for wx in (ax - 28, ax - 16, ax - 4):
        f.ell(wx - 3, gy - 7, wx + 3, gy - 1, m["wood"])


# ------------------------------------------------------------------ structures

def building(f, kind, body, fid, ramps):
    """A faction-dressed structure blockout. body = [w, h] visible px."""
    ax, gy = f.ax, f.ay
    w, h = (v / f.k for v in body)
    stone = "stone" if "stone" in ramps else ("leather" if "leather" in ramps else "stone_pale")
    roof = "roof" if "roof" in ramps else stone
    trim = "trim" if "trim" in ramps else "gold_warm"
    x0, x1 = ax - w // 2, ax + w // 2 - 1
    style = {"sunmarch": "spire", "marrowkin": "crypt", "goldbanner": "tent", "brimhorn": "horned"}.get(fid, "spire")
    if kind in ("barracks", "barracks_t2", "workshop", "sanctum", "mint", "elite_hall"):
        wall_top = gy - round(h * 0.55)
        f.rect(x0, wall_top, x1, gy - 1, stone)
        if style == "tent":
            f.poly([(x0 - 1, wall_top + 1), (ax, gy - h), (x1 + 1, wall_top + 1)], "cloth_red" if "cloth_red" in ramps else roof)
            for sx in steps(x0 + 2, x1, 6):
                f.line([(sx, wall_top), (ax, gy - h + 2)], "cloth_cream" if "cloth_cream" in ramps else trim, 1)
        elif style == "crypt":
            # flat mausoleum: heavy cornice, pointed arch door, bone spikes at the corners
            f.rect(x0 - 2, wall_top - 3, x1 + 2, wall_top, stone)
            f.rect(x0 + 4, gy - h + 6, x1 - 4, wall_top - 3, stone)
            f.poly([(ax - 5, gy - 9), (ax, gy - 18), (ax + 4, gy - 9)], "stone", 0)
            for sx in (x0 - 1, x1 + 1):
                f.line([(sx, wall_top - 3), (sx, gy - h + 2)], "bone", 2, 2)
            f.rect(ax - 3, gy - h + 8, ax + 2, gy - h + 12, "bone")
            f.px(ax - 1, gy - h + 10, "spectral", 2)
        elif style == "horned":
            f.poly([(x0 - 2, wall_top + 1), (ax, gy - h + 4), (x1 + 2, wall_top + 1)], "hide" if "hide" in ramps else roof)
            f.line([(x0, wall_top), (x0 - 4, gy - h + 2)], "horn" if "horn" in ramps else "bone", 2, 2)
            f.line([(x1, wall_top), (x1 + 4, gy - h + 2)], "horn" if "horn" in ramps else "bone", 2, 2)
        else:
            f.poly([(x0 - 1, wall_top + 1), (ax, gy - h + 6), (x1 + 1, wall_top + 1)], roof)
            f.rect(ax - 2, gy - h, ax + 1, gy - h + 8, roof)
            f.px(ax, gy - h - 1, trim, 2)
        f.rect(ax - 3, gy - 9, ax + 2, gy - 1, "leather_wood")
        f.rect(x0 + 3, wall_top + 3, x0 + 5, wall_top + 5, "team", shade=False)
        f.rect(x1 - 5, wall_top + 3, x1 - 3, wall_top + 5, "team", shade=False)
        if kind == "barracks_t2":
            f.rect(x1 - 8, gy - h - 2, x1 - 2, wall_top, stone)
            f.rect(x1 - 7, gy - h - 4, x1 - 3, gy - h - 2, trim)
        if kind == "workshop":
            f.line([(x0 + 4, wall_top - 2), (x1 - 2, gy - h - 4)], "leather_wood", 2, 2)
        if kind == "mint":
            f.ell(ax - 4, wall_top - 8, ax + 4, wall_top, "gold_warm")
        if kind == "sanctum":
            f.rect(ax - 4, gy - h, ax + 3, wall_top, trim)
        if kind == "elite_hall":
            f.rect(x0 + 2, gy - h, x0 + 9, wall_top, stone)
            f.rect(x1 - 9, gy - h, x1 - 2, wall_top, stone)
            f.rect(ax - 1, gy - h - 6, ax + 1, gy - h, "leather_wood")
            f.rect(ax + 2, gy - h - 6, ax + 8, gy - h - 2, "team", shade=False)
    elif kind == "tower":
        f.rect(x0 + 2, gy - h + 10, x1 - 2, gy - 1, stone)
        f.rect(x0, gy - h + 4, x1, gy - h + 12, stone)
        for bx in steps(x0, x1, 4):
            f.rect(bx, gy - h, bx + 1, gy - h + 4, stone)
        f.rect(ax - 1, gy - h + 16, ax, gy - h + 22, "night" if "night" in f.mats else roof, shade=False)
        f.rect(x0 + 4, gy - h + 6, x0 + 6, gy - h + 8, "team", shade=False)
    elif kind == "shrine":
        f.rect(x0 + 6, gy - round(h * 0.5), x1 - 6, gy - 1, stone)
        f.poly([(x0 + 4, gy - round(h * 0.5) + 1), (ax, gy - round(h * 0.8)), (x1 - 4, gy - round(h * 0.5) + 1)], roof)
        f.rect(ax - 4, gy - h + 6, ax + 3, gy - round(h * 0.7), stone)
        f.poly([(ax - 5, gy - h + 7), (ax, gy - h), (ax + 4, gy - h + 7)], roof)
        f.rect(x0, gy - round(h * 0.4), x0 + 6, gy - 1, stone)
        f.rect(x1 - 6, gy - round(h * 0.4), x1, gy - 1, stone)
        f.ell(ax - 4, gy - round(h * 0.45), ax + 3, gy - round(h * 0.35), trim)
    elif kind == "keep":
        f.rect(x0 + 6, gy - round(h * 0.55), x1 - 6, gy - 1, stone)
        for tx in (x0, x1 - 22):
            f.rect(tx, gy - round(h * 0.7), tx + 22, gy - 1, stone)
            for bx in steps(tx, tx + 22, 5):
                f.rect(bx, gy - round(h * 0.7) - 4, bx + 2, gy - round(h * 0.7), stone)
        f.rect(ax - 16, gy - h + 8, ax + 15, gy - round(h * 0.5), stone)
        for bx in steps(ax - 16, ax + 15, 5):
            f.rect(bx, gy - h + 3, bx + 2, gy - h + 8, stone)
        f.poly([(ax - 18, gy - h + 9), (ax, gy - h - 8), (ax + 17, gy - h + 9)], roof) if style == "spire" else None
        f.rect(ax - 7, gy - 20, ax + 6, gy - 1, "leather_wood")
        f.rect(ax - 2, gy - h + 12, ax + 1, gy - h + 30, "team", shade=False)
    elif kind == "gate":
        f.rect(x0, gy - h, x0 + 12, gy - h + 40, stone)
        f.rect(x0 + 6, gy - h + 34, x1 - 6, gy - 30, stone, shade=False)
        for yy in steps(gy - h + 40, gy - 30, 4):
            f.line([(x0 + 8, yy), (x1 - 8, yy)], "leather_wood", 0)
        f.rect(x1 - 12, gy - 44, x1, gy - 1, stone)
        f.rect(x1 - 9, gy - 40, x1 - 3, gy - 36, "team", shade=False)
    elif kind == "banner":
        f.line([(ax, gy - 1), (ax, gy - h)], "leather_wood", 1, 2)
        f.rect(ax + 1, gy - h + 2, ax + w - 4, gy - h + 26, "team", shade=False)
        f.rect(ax - 3, gy - 4, ax + 3, gy - 1, stone)


def damage_state(img, level, seed=7):
    """Cut cracks and missing chunks into a structure blockout (state preview only); holes scale with the density."""
    if level <= 0:
        return img
    out = img.copy()
    p = out.load()
    w, h = out.size
    import random
    r = random.Random(seed)
    holes = round({1: 3, 2: 7, 3: 14}[level] * K * K)
    for _ in range(holes):
        cx, cy = r.randrange(w), r.randrange(h // 3, h)
        rad = round(r.choice((1, 2, 2, 3)) * K)
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                if 0 <= x < w and 0 <= y < h and p[x, y][3]:
                    p[x, y] = A.hex_rgb("#101E39") + (255,) if (x + y) % 3 else (0, 0, 0, 0)
    if level == 3:
        for y in range(h // 2):
            for x in range(w):
                if p[x, y][3] and r.random() < 0.85:
                    p[x, y] = (0, 0, 0, 0)
    return out
