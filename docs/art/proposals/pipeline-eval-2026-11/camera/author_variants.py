#!/usr/bin/env python3
"""Gate 4 camera test: author the same scene for each camera variant (evaluation tool, not production).

Nothing is rotated, skewed or scaled at runtime. Each variant's ground, fences, buildings, shadows and rings are
DRAWN for its camera, from one geometric model:

    camera tilt t (degrees down from the horizon), orthographic, looking straight along the lane's depth (no yaw)
    screen x  = lane x * 24 px                      (unchanged: 24 px per tile, the lane stays horizontal)
    screen y  = - height * cos(t) - depth * sin(t)  (a depth tile is 24 * sin(t) px, a height is cos(t) of its size)

Variants:
    bible  the Art Bible as drawn today: square 24 x 24 ground tiles, 2:1 ground ellipses (Bible 3, 10.3, 16.6);
           buildings use the 35 degree model. It is the reference, not a camera.
    35     geometric 35 degrees: a depth tile is 13.8 px, ellipses 1.74:1
    45     geometric 45 degrees: a depth tile is 17.0 px, ellipses 1.41:1
    hybrid45  the Bible's square ground and layout (the sim's spacing kept on screen), with every drawn element
           (buildings, shadows, rings) at 45 degrees

Buildings are calibrated so that the 35 degree barracks has the spec's on-screen height (art_specs.json: barracks
66 x 63); the same true sizes then give the 45 degree versions. Units are the Gate 3 benchmark sprites, identical in
every variant: PixelLab offers only "low top-down" and "high top-down" views, so a per-degree character variant does
not exist; at 30 px the camera changes a character by 1-2 px of head and shoulder top, which is below what a
generator holds steady. That limit is part of the finding.

Writes, per variant, into out/<variant>/: ground.png, grid.png (tile-corner overlay), the building, shadow and ring
sprites, and layout.json for the Godot probe (bench_scene.gd).

Usage (from the repository root):
    python docs/art/proposals/pipeline-eval-2026-11/camera/author_variants.py
"""
import json
import math
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
from PIL import Image, ImageDraw  # noqa: E402

import artlib as A  # noqa: E402
import make_reference_sheets as RS  # noqa: E402
import check_sprites as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(HERE, "..", "benchmark")
T = 24                       # px per tile
VW, VH = 960, 540
FIELD_ROWS = 22.5            # the field's depth in tiles (Bible 10.2 rows, lane map)
PATH_TOP = 9.25              # tiles from the field's top edge
VIEW_X0 = -6                 # the HOME view: tiles -6 to 34
OUTLINE = "#101E39"
TEAM_A = {"#1E2E77": 252, "#3774D4": 253, "#7ECFF6": 254}

COL = {
    "stand": "#311E22", "stand2": "#473135", "crowd": "#5E4649", "crowd2": "#755C5D",
    "path": "#755C5D", "peb_d": "#583A2F", "peb_l": "#A7A084",
    "verge": "#716854", "tuft": "#837A63", "tuft_d": "#54602B",
    "cob": "#7B7E85", "cob_d": "#646870", "cob_l": "#92959B",
    "ring": "#7B7E85", "ring_j": "#CCC7AA",
    "flag": "#92959B", "flag_j": "#7B7E85",
    "post": "#896555", "rail": "#583A2F",
    "wall_l": "#DDDEE1", "wall": "#AAADB2", "wall_d": "#7B7E85",
    "roof_l": "#466587", "roof": "#324C6D", "roof_d": "#203453",
    "gold": "#FAC053", "gold_d": "#EFA323", "door": "#583A2F", "door_d": "#40261E", "window": "#FAC053",
    "team": "#3774D4", "team_d": "#1E2E77", "team_l": "#7ECFF6",
    "sh_path": "#583A2F", "sh_verge": "#3C471B", "sh_base": "#252B34",
    "grid_path": "#5E4649", "grid_verge": "#54602B",
}

VARIANTS = {
    "bible": {"depth_px": 24.0, "ell": 0.5, "tilt": 35},
    "35": {"depth_px": T * math.sin(math.radians(35)), "ell": math.sin(math.radians(35)), "tilt": 35},
    "45": {"depth_px": T * math.sin(math.radians(45)), "ell": math.sin(math.radians(45)), "tilt": 45},
    "hybrid45": {"depth_px": 24.0, "ell": math.sin(math.radians(45)), "tilt": 45},
}


def rgb(h):
    return A.hex_rgb(h) + (255,)


class View:
    def __init__(self, v):
        self.dp = v["depth_px"]
        self.ell = v["ell"]
        self.c = math.cos(math.radians(v["tilt"]))
        self.s = math.sin(math.radians(v["tilt"]))
        self.y0 = round((VH - FIELD_ROWS * self.dp) / 2)

    def X(self, tx):
        return round((tx - VIEW_X0) * T)

    def Y(self, row):
        return round(self.y0 + row * self.dp)


# ------------------------------------------------------------------ ground

def ground(v):
    vw = View(v)
    rnd = random.Random(7)
    im = Image.new("RGBA", (VW, VH), rgb(COL["stand"]))
    d = ImageDraw.Draw(im)
    # crowd silhouettes in the stands above and below the field (static, quiet)
    for band in ((0, vw.Y(1.5)), (vw.Y(20.5), VH)):
        y = band[0] + 3
        while y < band[1] - 4:
            x = rnd.randint(0, 6)
            while x < VW:
                hc = COL["crowd"] if rnd.random() < 0.7 else COL["crowd2"]
                d.rectangle((x, y + 2, x + 3, y + 6), fill=rgb(hc))
                d.rectangle((x + 1, y, x + 2, y + 1), fill=rgb(hc))
                x += rnd.randint(5, 8)
            y += 9
    # field: verge everywhere, then the path, cobbles near the base, the Banner ring
    d.rectangle((0, vw.Y(1.5), VW, vw.Y(20.5) - 1), fill=rgb(COL["verge"]))
    for _ in range(int(900 * vw.dp / 24)):
        x, y = rnd.randrange(VW), rnd.randrange(vw.Y(1.5), vw.Y(20.5))
        d.point((x, y), fill=rgb(COL["tuft"]))
        d.point((x + 1, y), fill=rgb(COL["tuft"]))
        d.point((x, y + 1), fill=rgb(COL["tuft_d"]))
    py0, py1 = vw.Y(PATH_TOP), vw.Y(PATH_TOP + 4) - 1
    d.rectangle((0, py0, VW, py1), fill=rgb(COL["path"]))
    for _ in range(int(700 * vw.dp / 24)):
        x, y = rnd.randrange(VW), rnd.randrange(py0 + 1, py1)
        d.point((x, y), fill=rgb(COL["peb_l"]))
        d.point((x, y + 1), fill=rgb(COL["peb_d"]))
    # cobbles from tile -6 to 12 on the path: each stone is a ground rectangle, so it foreshortens with the tile
    cw, ch = 6, max(2, round(6 * vw.dp / 24))
    for row in range(int((py1 - py0) / (ch + 1)) + 1):
        yy = py0 + row * (ch + 1)
        off = (row % 2) * 3
        for xx in range(vw.X(-6) + off, vw.X(12), cw + 1):
            d.rectangle((xx, yy, xx + cw - 1, min(yy + ch - 1, py1)), fill=rgb(COL["cob"]))
            d.line((xx, yy, xx + cw - 2, yy), fill=rgb(COL["cob_l"]))
        d.line((vw.X(-6), yy + ch, vw.X(12), yy + ch), fill=rgb(COL["cob_d"]))
    # the Banner ring: a stone circle 8 tiles across centred at tile 30, on the ground (an ellipse on screen)
    cx, cy = vw.X(30), (py0 + py1) / 2
    rx, ry = 4 * T, 4 * T * vw.dp / 24
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=rgb(COL["ring"]), outline=rgb(COL["ring_j"]))
    d.ellipse((cx - rx + 10, cy - ry + 10 * vw.dp / 24, cx + rx - 10, cy + ry - 10 * vw.dp / 24), outline=rgb(COL["ring_j"]))
    for k in range(16):
        a = k * math.pi / 8
        d.line((cx + (rx - 10) * math.cos(a), cy + (ry - 10 * vw.dp / 24) * math.sin(a),
                cx + rx * math.cos(a), cy + ry * math.sin(a)), fill=rgb(COL["ring_j"]))
    # Sunmarch flagstones inside the two fenced build grids (tiles -0.75..6.25, rows 1.75..8.75 and 13.75..20.75)
    for r0 in (1.75, 13.75):
        x0, x1, y0, y1 = vw.X(-0.75), vw.X(6.25) - 1, vw.Y(r0), vw.Y(min(r0 + 7.0, 20.5)) - 1
        d.rectangle((x0, y0, x1, y1), fill=rgb(COL["flag"]))
        fh = max(3, round(8 * vw.dp / 24))
        for yy in range(y0, y1, fh):
            d.line((x0, yy, x1, yy), fill=rgb(COL["flag_j"]))
            for xx in range(x0 + (yy // fh % 2) * 6, x1, 12):
                d.line((xx, yy, xx, min(yy + fh, y1)), fill=rgb(COL["flag_j"]))
    return im


def grid(v):
    """Tile-corner dots: the ground grid made visible, to compare foreshortening."""
    vw = View(v)
    im = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
    for tx in range(VIEW_X0, VIEW_X0 + 41):
        for r in range(2, 21):
            y = vw.Y(r)
            on_path = vw.Y(PATH_TOP) <= y <= vw.Y(PATH_TOP + 4)
            im.putpixel((min(vw.X(tx), VW - 1), y), rgb("#E7CF90" if on_path else "#DFDCBF"))
    return im


# ------------------------------------------------------------------ buildings (drawn from the geometric model)

def outline_pass(im):
    p = im.load()
    w, h = im.size
    edge = []
    for y in range(h):
        for x in range(w):
            if p[x, y][3] and any(not (0 <= x + dx < w and 0 <= y + dy < h) or p[x + dx, y + dy][3] == 0
                                  for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge.append((x, y))
    for x, y in edge:
        p[x, y] = rgb(OUTLINE)
    # team codes (Bible 4.4)
    for y in range(h):
        for x in range(w):
            r, g, b, a = p[x, y]
            hx = "#%02X%02X%02X" % (r, g, b)
            if a and hx in TEAM_A:
                p[x, y] = (r, g, b, TEAM_A[hx])
    return im


class Bld:
    """One structure in one variant. Coordinates: x across (px), depth back from the front edge (true px),
    z up (true px). The canvas is sized to fit; the anchor is the front edge's centre at ground level."""

    def __init__(self, vw, width, depth, top):
        self.vw = vw
        self.w = int(width)
        self.h = math.ceil(top * vw.c + depth * vw.s) + 6
        self.im = Image.new("RGBA", (self.w + 8, self.h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.ax, self.ay = (self.w + 8) // 2, self.h - 3

    def P(self, x, depth, z):
        return (self.ax - self.w / 2 + x, self.ay - z * self.vw.c - depth * self.vw.s)

    def poly(self, pts, col):
        self.d.polygon([self.P(*p) for p in pts], fill=rgb(col))

    def box(self, x0, x1, d0, d1, z0, z1, front, top):
        """A box: its front face and its top face (no side faces: the camera has no yaw)."""
        self.poly([(x0, d0, z0), (x1, d0, z0), (x1, d0, z1), (x0, d0, z1)], front)
        self.poly([(x0, d0, z1), (x1, d0, z1), (x1, d1, z1), (x0, d1, z1)], top)

    def crenels(self, x0, x1, d0, z, col, step=6):
        for x in range(int(x0), int(x1) - 2, step):
            self.box(x, x + 3, d0, d0 + 3, z, z + 4, col, COL["wall_l"])

    def rect_on_front(self, x0, x1, z0, z1, col, d0=0.0):
        self.poly([(x0, d0, z0), (x1, d0, z0), (x1, d0, z1), (x0, d0, z1)], col)

    def done(self):
        return outline_pass(self.im), (self.ax, self.ay)


def barracks(vw):
    # true sizes, calibrated on the 35 degree model to the spec's 66 x 63 (see the module docstring)
    W, D, HW, HR = 62, 38, 36, 28
    b = Bld(vw, W + 4, D, HW + HR)
    b.box(2, W + 2, 0, D, 0, HW, COL["wall"], COL["wall_l"])
    # pitched roof, ridge along x at half depth: the front slope, then (if it shows) the back slope above the ridge
    ridge = HW + HR
    b.poly([(0, -2, HW - 1), (W + 4, -2, HW - 1), (W + 4, D / 2, ridge), (0, D / 2, ridge)], COL["roof_l"])
    b.poly([(0, D / 2, ridge), (W + 4, D / 2, ridge), (W + 4, D + 2, HW - 1), (0, D + 2, HW - 1)], COL["roof_d"])
    b.poly([(0, D / 2 - 1, ridge), (W + 4, D / 2 - 1, ridge), (W + 4, D / 2, ridge + 1), (0, D / 2, ridge + 1)], COL["gold"])
    # door (fits a soldier: 1.2 H true), two warm windows, the team banner and a sun disc on the front wall
    b.rect_on_front(W / 2 - 5, W / 2 + 5, 0, 36, COL["door"], -0.1)
    b.rect_on_front(W / 2 - 4, W / 2 + 4, 0, 34, COL["door_d"], -0.2)
    for wx in (10, W - 14):
        b.rect_on_front(wx, wx + 5, 18, 28, COL["window"], -0.1)
    b.rect_on_front(W / 2 - 3, W / 2 + 3, HW - 2, HW + 4, COL["gold"], -2.5)
    b.rect_on_front(4, 9, HW - 14, HW - 1, COL["team"], -0.2)
    b.rect_on_front(W - 5, W, HW - 14, HW - 1, COL["team"], -0.2)
    return b.done()


def tower(vw):
    W, D, H = 36, 30, 98
    b = Bld(vw, W + 6, D, H + 4)
    b.box(3, W + 3, 0, D, 0, H - 14, COL["wall"], COL["wall_l"])
    b.box(0, W + 6, -2, D + 2, H - 16, H, COL["wall"], COL["wall_l"])
    b.crenels(0, W + 6, -2, H, COL["wall"])
    b.rect_on_front(W / 2, W / 2 + 6, H - 40, H - 26, COL["roof_d"], -0.1)
    b.rect_on_front(6, 11, H - 14, H - 4, COL["team"], -2.2)
    return b.done()


def keep(vw):
    W, D = 150, 70
    b = Bld(vw, W + 4, D + 30, 200)
    b.box(24, W - 20, 10, D, 0, 108, COL["wall"], COL["wall_l"])          # main block, set back
    b.crenels(24, W - 20, 10, 108, COL["wall"])
    b.box(50, W - 46, 25, D - 10, 108, 152, COL["wall"], COL["wall_l"])   # central hall
    b.poly([(46, 23, 150), (W - 42, 23, 150), (W - 42, D / 2 + 8, 184), (46, D / 2 + 8, 184)], COL["roof_l"])
    b.poly([(46, D / 2 + 8, 184), (W - 42, D / 2 + 8, 184), (W - 42, D - 6, 150), (46, D - 6, 150)], COL["roof_d"])
    for tx in (0, W - 30):                                              # two front towers
        b.box(tx + 2, tx + 32, 0, 30, 0, 128, COL["wall"], COL["wall_l"])
        b.crenels(tx + 2, tx + 32, 0, 128, COL["wall"])
        b.rect_on_front(tx + 14, tx + 20, 92, 108, COL["roof_d"], -0.1)
    b.rect_on_front(W / 2 - 14, W / 2 + 14, 0, 44, COL["door"], -0.1)
    b.rect_on_front(W / 2 - 12, W / 2 + 12, 0, 42, COL["door_d"], -0.2)
    b.rect_on_front(W / 2 - 4, W / 2 + 4, 132, 166, COL["team"], 24.0)
    b.rect_on_front(W / 2 - 5, W / 2 + 5, 52, 62, COL["gold"], 9.8)
    return b.done()


def gate_tower(vw):
    W, D, H = 30, 26, 120
    b = Bld(vw, W + 4, D, H + 4)
    b.box(2, W + 2, 0, D, 0, H - 12, COL["wall"], COL["wall_l"])
    b.box(0, W + 4, -2, D + 2, H - 14, H, COL["wall"], COL["wall_l"])
    b.crenels(0, W + 4, -2, H, COL["wall"])
    b.rect_on_front(W / 2 - 2, W / 2 + 4, 60, 76, COL["roof_d"], -0.1)
    b.rect_on_front(W / 2 - 3, W / 2 + 5, H - 34, H - 18, COL["team"], -2.2)
    return b.done()


def fence(vw, tiles_w, tiles_d):
    """A low post-and-rail fence around a plot: the front and back rails, posts every tile, no side rails drawn
    (they are seen edge-on, so they are posts only)."""
    W, D = int(tiles_w * T), int(tiles_d * T)
    b = Bld(vw, W + 2, D * (vw.dp / (T * vw.s)), 12)
    k = vw.dp / (T * vw.s)          # the bible variant stretches depth to square tiles
    for depth in (0, D * k):
        b.poly([(0, depth, 6), (W + 2, depth, 6), (W + 2, depth, 8), (0, depth, 8)], COL["rail"])
        for x in range(0, int(W) + 3, T):
            b.poly([(x, depth, 0), (x + 2, depth, 0), (x + 2, depth, 11), (x, depth, 11)], COL["post"])
    for x in (0, W):
        for t in range(1, int(tiles_d)):
            depth = t * T * k
            b.poly([(x, depth, 0), (x + 2, depth, 0), (x + 2, depth, 11), (x, depth, 11)], COL["post"])
    return b.done()


def ellipse_sprite(w, ratio, col, ring=False):
    hh = max(3, round(w * ratio))
    im = Image.new("RGBA", (w + 2, hh + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if ring:
        d.ellipse((1, 1, w, hh), outline=rgb(col), width=1)
    else:
        d.ellipse((1, 1, w, hh), fill=rgb(col))
    if ring:
        p = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = p[x, y]
                hx = "#%02X%02X%02X" % (r, g, b)
                if a and hx in TEAM_A:
                    p[x, y] = (r, g, b, TEAM_A[hx])
    return im, ((w + 2) // 2, (hh + 2) // 2)


def blockout(eid):
    """A Bible blockout of a large unit at 24 px per tile (tools/art/make_reference_sheets.py)."""
    e = C.spec_for(eid)
    return RS.render(e, team_alpha=True), tuple(e["anchor"]), e


# ------------------------------------------------------------------ scene

def scene(name, v):
    vw = View(v)
    out = os.path.join(HERE, "out", name)
    os.makedirs(out, exist_ok=True)
    ground(v).save(os.path.join(out, "ground.png"))
    grid(v).save(os.path.join(out, "grid.png"))
    items, sprites = [], {}

    def sprite(key, img_anchor):
        img, anc = img_anchor
        img.save(os.path.join(out, key + ".png"))
        sprites[key] = {"file": key + ".png", "anchor": list(anc), "size": list(img.size)}

    sprite("barracks", barracks(vw))
    sprite("tower", tower(vw))
    sprite("keep", keep(vw))
    sprite("gate_tower", gate_tower(vw))
    sprite("fence", fence(vw, 7.0, 7.0))
    for eid in ("war_mammoth", "trebuchet"):
        img, anc, e = blockout(eid)
        img.save(os.path.join(out, eid + ".png"))
        sprites[eid] = {"file": eid + ".png", "anchor": list(anc), "size": list(img.size)}
    # shadows: a unit's footprint width is its ground ellipse's width; its depth follows the camera (Bible 16.6)
    for key, wtiles in (("sh_troop", 0.9), ("sh_heavy", 1.0), ("sh_small", 0.6), ("sh_mammoth", 2.4), ("sh_treb", 2.2)):
        sprite(key, ellipse_sprite(round(wtiles * T), vw.ell, COL["sh_path"]))
    sprite("ring_hero", ellipse_sprite(21, vw.ell if name != "bible" else 8 / 21, COL["team"], ring=True))

    def put(key, tx, row, kind, sort=None, mirror=False, team=1, frame=None, strip=None):
        items.append({"sprite": key, "x": vw.X(tx), "y": vw.Y(row), "kind": kind, "mirror": mirror, "team": team,
                      "frame": frame, "strip": strip, "sort": sort})

    # base: fenced grids with barracks, the Keep on the path, three towers, the Gate's two towers
    for r0 in (1.75, 13.75):
        put("fence", 2.75, r0 + 7.0, "structure")
    for r_top in (2.0, 4.25, 6.5, 14.0, 16.25):
        for tx in (-0.5, 1.75, 4.0):
            if (r_top, tx) in ((6.5, 4.0),):
                continue
            put("barracks", tx + 1.0, r_top + 2.0, "structure")
    put("keep", 1.5, PATH_TOP + 4.0, "structure")
    for tx, r in zip((8.0, 8.6, 9.2), (7.25 + 2, 13.25 + 2, 5.0 + 2)):
        put("tower", tx, r, "structure")
    put("gate_tower", 10.0, PATH_TOP - 0.1, "structure")
    put("gate_tower", 10.0, PATH_TOP + 4.6, "structure")
    # units on the path: 9 depth slots spread over the path's 4 tiles (Bible 10.5)
    slots = [PATH_TOP + 0.4 + k * (3.2 / 8) for k in range(9)]
    ally = [("squire", "walk"), ("sellsword", "walk"), ("squire", "attack"), ("builder", "walk"),
            ("squire", "walk"), ("sellsword", "attack"), ("squire", "idle"), ("sellsword", "walk"), ("squire", "attack")]
    foe = [("ironjaw", "attack"), ("ash_shaman", "attack"), ("ironjaw", "walk"), ("boneling", "walk"),
           ("ironjaw", "attack"), ("ash_shaman", "walk"), ("boneling", "attack"), ("ironjaw", "walk"), ("ash_shaman", "idle")]
    for k, row in enumerate(slots):
        u, an = ally[k]
        ax = 18.4 + (k % 3) * 0.7 - (0.5 if an == "walk" else 0)
        put("sh_small" if u == "boneling" else "sh_troop", ax, row, "shadow")
        put(u, ax, row, "unit", strip=an, frame=k % 4)
        u, an = foe[k]
        fx = ax + 1.6 + (k % 2) * 0.5
        put("sh_small" if u == "boneling" else ("sh_heavy" if u == "ironjaw" else "sh_troop"), fx, row, "shadow")
        put(u, fx, row, "unit", strip=an, frame=(k + 2) % 4, mirror=True, team=2)
    # a "hero" (a sellsword with the hero ring) and the builder inside the plot
    put("ring_hero", 16.4, slots[4], "shadow")
    put("sellsword", 16.4, slots[4], "unit", strip="attack", frame=2)
    put("builder", 3.0, PATH_TOP - 0.6, "unit", strip="build", frame=1)
    # large units: an allied trebuchet behind the line, an enemy war mammoth pushing in
    put("sh_treb", 13.0, slots[2], "shadow")
    put("trebuchet", 13.0, slots[2], "unit")
    put("sh_mammoth", 25.5, slots[6], "shadow")
    put("war_mammoth", 25.5, slots[6], "unit", mirror=True, team=2)

    for it in items:
        if it["sort"] is None:
            it["sort"] = it["y"]
    layout = {"variant": name, "depth_px_per_tile": round(vw.dp, 2), "ellipse_ratio": round(vw.ell, 3),
              "tilt": v["tilt"], "field_top": vw.Y(0), "path_px": [vw.Y(PATH_TOP), vw.Y(PATH_TOP + 4)],
              "sprites": sprites, "items": items, "bench": "res://bench/"}
    with open(os.path.join(out, "layout.json"), "w") as f:
        json.dump(layout, f, indent=1)
    meas = {k: sprites[k]["size"] for k in ("barracks", "tower", "keep", "gate_tower", "sh_troop", "ring_hero")}
    print(name, "depth tile %.1f px, path %d px, slot spacing %.1f px" % (vw.dp, round(4 * vw.dp), 0.4 * vw.dp), meas)


def main():
    for name, v in VARIANTS.items():
        scene(name, v)


if __name__ == "__main__":
    main()
