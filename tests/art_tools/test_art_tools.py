#!/usr/bin/env python3
"""Tests for the art pipeline tools changed at Gate 4 (2026-11-05). Standard library unittest plus Pillow (which the
art tools already need); synthetic sprites only, so nothing depends on generated art or the network.

    python tests/art_tools/test_art_tools.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ART = os.path.join(ROOT, "tools", "art")
sys.path.insert(0, ART)
from PIL import Image  # noqa: E402

import build_pixellab_plan as BP  # noqa: E402
import check_sprites as C  # noqa: E402
import import_pixellab as I  # noqa: E402

OUTLINE = (0x10, 0x1E, 0x39)
STEEL = (0xAA, 0xAD, 0xB2)       # sunmarch palette
IVORY = (0xDD, 0xDE, 0xE1)
BLUE = (0x37, 0x74, 0xD4)        # team A mid: coded as alpha 253
PALE_BLUE = (0x7E, 0xCF, 0xF6)   # team A light: coded as alpha 254
OFF = (0xA0, 0xB0, 0xB8)         # not a palette colour: must snap


def figure(w=21, h=32, canvas=(48, 48), floor=45, team_rows=(10, 20), dx=0, colour=STEEL):
    """A rectangle 'unit' with a 1 px outline, its feet on the floor row (anchor y - 1), a team stripe."""
    im = Image.new("RGBA", canvas, (0, 0, 0, 0))
    x0 = canvas[0] // 2 - (w + 2) // 2 + dx
    y1 = floor - 1
    y0 = y1 - (h + 2) + 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x0 + w + 2):
            edge = y in (y0, y1) or x in (x0, x0 + w + 1)
            c = OUTLINE if edge else (BLUE if team_rows[0] <= y - y0 <= team_rows[1] and x - x0 in (10, 11) else colour)
            im.putpixel((x, y), c + (255,))
    return im


def coded(im):
    """Team codes as import_pixellab writes them."""
    out = im.copy()
    p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = p[x, y]
            if a and (r, g, b) == BLUE:
                p[x, y] = (r, g, b, 253)
            if a and (r, g, b) == PALE_BLUE:
                p[x, y] = (r, g, b, 254)
    return out


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=ROOT)


class PlanSizes(unittest.TestCase):
    def test_up4(self):
        self.assertEqual([BP.up4(x) for x in (1, 4, 4.0001, 33.3, 34, 42, 44)], [4, 4, 8, 36, 36, 44, 44])

    def test_gen_size_multiple_of_4_and_capped(self):
        for body, canvas in (((21, 32), (48, 48)), ((24, 38), (48, 48)), ((17, 23), (48, 48)), ((66, 63), (72, 72)),
                             ((40, 46), (48, 48)), ((90, 114), (114, 138))):
            w, h = BP.gen_size(body, canvas)
            self.assertEqual((w % 4, h % 4), (0, 0), (body, canvas))
            self.assertLessEqual(w, canvas[0])
            self.assertLessEqual(h, canvas[1])
            self.assertGreaterEqual(w, min(body[0] + 2, canvas[0] // 4 * 4))

    def test_plan_json_has_no_bad_sizes(self):
        plan = json.load(open(os.path.join(ROOT, "assets", "manifests", "pixellab_plan.json")))
        bad = [a["id"] for a in plan["assets"] if a.get("generation", {}).get("tool") == "create_image_pro_flash"
               and (a["generation"]["width"] % 4 or a["generation"]["height"] % 4)]
        self.assertEqual(bad, [])


class ReferenceTiers(unittest.TestCase):
    """build_pixellab_plan.reviewed_masters: a troop never takes a Legend as its style reference (owner, 2026-11-05)."""

    def setUp(self):
        import artlib as A
        self.A = A
        self.tmp = tempfile.TemporaryDirectory()
        self.root0 = A.ROOT
        A.ROOT = self.tmp.name
        for path, cat, fac in (("assets/units/sunmarch/squire", "troop_t1", "sunmarch"),
                               ("assets/units/marrowkin/boneling", "troop_t1", "marrowkin"),
                               ("assets/legends/valen_the_bright", "legend", "sunmarch"),
                               ("assets/legends/captain_rook", "legend", "goldbanner")):
            d = os.path.join(self.tmp.name, path)
            os.makedirs(d)
            json.dump({"category": cat, "faction": fac, "review_status": "reviewed", "px_per_wu": A.PX_PER_WU},
                      open(os.path.join(d, "manifest.json"), "w"))

    def tearDown(self):
        self.A.ROOT = self.root0
        self.tmp.cleanup()

    def refs(self, eid, cat, fac):
        return {r.split("/")[-2] for r in BP.reviewed_masters({"id": eid, "cat": cat, "faction": fac})}

    def test_troops_take_their_faction_units_only(self):
        self.assertEqual(self.refs("bowman", "troop_t1", "sunmarch"), {"squire"})
        self.assertEqual(self.refs("sun_seraph", "elite", "sunmarch"), {"squire"})

    def test_heroes_and_the_builder_take_legends(self):
        self.assertEqual(self.refs("ironwall", "hero", "guild"), {"valen_the_bright", "captain_rook"})
        self.assertEqual(self.refs("builder", "builder", "guild"), {"valen_the_bright", "captain_rook"})

    def test_legends_take_legends_and_their_faction(self):
        self.assertEqual(self.refs("borr_ashfist", "legend", "brimhorn"), {"valen_the_bright", "captain_rook"})
        self.assertEqual(self.refs("sable_pale_queen", "legend", "marrowkin"), {"valen_the_bright", "captain_rook", "boneling"})


class Islands(unittest.TestCase):
    def test_small_detached_piece_removed_large_kept(self):
        px = {(x, y): "#AAADB2" for x in range(10) for y in range(10)}          # body, 100 px
        px.update({(20 + x, 0): "#AAADB2" for x in range(5)})                  # debris, 5 px
        px.update({(40 + x, y): "#AAADB2" for x in range(6) for y in range(6)})  # a 36 px piece: kept at 24
        self.assertEqual(I.drop_islands(px, 24), 5)
        self.assertIn((40, 0), px)
        self.assertNotIn((20, 0), px)

    def test_diagonal_contact_counts_as_connected(self):
        px = {(0, 0): "#AAADB2", (1, 1): "#AAADB2", (2, 2): "#AAADB2", (9, 9): "#AAADB2"}
        self.assertEqual(I.drop_islands(px, 24), 1)
        self.assertIn((2, 2), px)

    def test_off(self):
        px = {(0, 0): "#AAADB2", (9, 9): "#AAADB2"}
        self.assertEqual(I.drop_islands(px, 0), 0)
        self.assertEqual(len(px), 2)


class StripMode(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.master = os.path.join(self.d, "master.png")
        coded(figure()).save(self.master)

    def tearDown(self):
        self.tmp.cleanup()

    def strip(self, frames, *extra):
        raw = os.path.join(self.d, "raw.png")
        fw = frames[0].width
        s = Image.new("RGBA", (fw * len(frames), frames[0].height))
        for k, f in enumerate(frames):
            s.paste(f, (k * fw, 0))
        s.save(raw)
        out = os.path.join(self.d, "out.png")
        r = run(os.path.join(ART, "import_pixellab.py"), raw, "--id", "squire", "--strip", "--master", self.master,
                "--out", out, *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return Image.open(out).convert("RGBA"), json.loads(r.stdout)

    def test_snaps_to_master_colours_and_keeps_x(self):
        f1 = figure(dx=3, colour=OFF)                 # an off-palette body, moved 3 px right (a step forward)
        out, rep = self.strip([figure(), f1])
        master_cols = {p[:3] for p in Image.open(self.master).convert("RGBA").getdata() if p[3]}
        cols = {p[:3] for p in out.getdata() if p[3]}
        self.assertTrue(cols <= master_cols, cols - master_cols)
        self.assertEqual(rep["per_frame"][1]["bounds"][0] - rep["per_frame"][0]["bounds"][0], 3)   # not re-centred

    def test_floor_row_and_outline(self):
        lifted = figure(floor=40)                     # the generator drew it 5 px too high
        out, rep = self.strip([lifted])
        self.assertEqual(rep["per_frame"][0]["bounds"][3], 45)      # lowest pixel's bottom edge on the anchor
        p = out.load()
        for y in range(48):
            for x in range(48):
                if p[x, y][3] and any(not (0 <= x + dx < 48 and 0 <= y + dy < 48) or p[x + dx, y + dy][3] == 0
                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.assertEqual(p[x, y][:3], OUTLINE)

    def test_no_floor_keeps_height(self):
        _, rep = self.strip([figure(floor=40)], "--no-floor")
        self.assertEqual(rep["per_frame"][0]["bounds"][3], 40)

    def test_team_codes_and_one_bit_alpha(self):
        out, _ = self.strip([figure()])
        alphas = {p[3] for p in out.getdata()}
        self.assertTrue(alphas <= {0, 255, 252, 253, 254}, alphas)
        self.assertIn(253, alphas)

    def test_islands_removed(self):
        f = figure()
        for x in range(3):
            for y in range(3):
                f.putpixel((5 + x, 2 + y), STEEL + (255,))
        _, rep = self.strip([f])
        self.assertEqual(rep["per_frame"][0]["islands_removed_px"], 9)

    def test_debris_below_the_feet_does_not_set_the_floor(self):
        f = figure(floor=40)                          # feet 5 px high, a dust puff below them
        for x in range(30, 33):
            for y in range(44, 46):
                f.putpixel((x, y), STEEL + (255,))
        _, rep = self.strip([f])
        self.assertEqual(rep["per_frame"][0]["islands_removed_px"], 6)
        self.assertEqual(rep["per_frame"][0]["bounds"][3], 45)    # the body, not the puff, sits on the floor row

    def test_skip_reverse_offset(self):
        a, b = figure(dx=-4), figure(dx=4)
        _, rep = self.strip([figure(), a, b], "--skip", "1", "--reverse")
        self.assertEqual(rep["frames"], 2)
        self.assertGreater(rep["per_frame"][0]["bounds"][0], rep["per_frame"][1]["bounds"][0])   # b first
        tall = Image.new("RGBA", (48, 64))
        tall.paste(figure(), (0, 8))                 # a v3-style 48x64 frame with the canvas 8 px down
        _, rep = self.strip([tall], "--frame-width", "48", "--offset", "0,8")
        self.assertEqual(rep["per_frame"][0]["clipped_px"], 0)

    def test_needs_master(self):
        raw = os.path.join(self.d, "raw.png")
        figure().save(raw)
        r = run(os.path.join(ART, "import_pixellab.py"), raw, "--id", "squire", "--strip", "--out", os.path.join(self.d, "x.png"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--master", r.stderr)


class Checks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.spec = C.spec_for("squire")
        self.allowed = C.faction_allowed("sunmarch", "squire")

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, name, im):
        p = os.path.join(self.d, name + ".png")
        im.save(p)
        return C.check_strip(p, self.spec, self.allowed, 14)

    def test_master_height_is_an_error(self):
        errs, _ = self.check("master", coded(figure(h=22)))     # 10 px short
        self.assertTrue(any("visible height" in e for e in errs), errs)
        errs, _ = self.check("master", coded(figure(h=32)))     # on spec
        self.assertFalse(any("visible height" in e for e in errs), errs)

    def test_approved_height_exception_is_a_note_for_that_offset_only(self):
        im = coded(figure(h=22))
        bb = im.getchannel("A").point(lambda a: 255 if a else 0).getbbox()
        off = bb[3] - bb[1] - 2 - self.spec["body"][1]
        self.spec = dict(self.spec, height_exception=off)
        errs, notes = self.check("master", im)
        self.assertFalse(any("visible height" in e for e in errs), errs)
        self.assertTrue(any("approved exception" in n for n in notes), notes)
        self.spec = dict(self.spec, height_exception=off + 3)     # a different height is still an error
        errs, _ = self.check("master", im)
        self.assertTrue(any("visible height" in e for e in errs), errs)

    def test_idle_height_stays_a_note(self):
        errs, notes = self.check("idle", coded(figure(h=22)))
        self.assertFalse(any("visible height" in e for e in errs))
        self.assertTrue(any("visible height" in n for n in notes))

    def test_team_leak_fails(self):
        coded(figure()).save(os.path.join(self.d, "master.png"))     # 22 team pixels
        blade = figure()
        for y in range(14, 40):                                        # a glowing pale-blue blade drawn in front
            for x in (34, 35, 36):
                blade.putpixel((x, y), PALE_BLUE + (255,))
        errs, _ = self.check("attack", coded(blade))
        self.assertTrue(any("team-slot pixels" in e for e in errs), errs)

    def test_team_normal_passes_and_loss_is_a_note(self):
        coded(figure()).save(os.path.join(self.d, "master.png"))
        errs, notes = self.check("walk", coded(figure(dx=1)))
        self.assertFalse(any("team-slot" in e for e in errs), errs)
        errs, notes = self.check("death", coded(figure(team_rows=(10, 13))))   # 8 of 22: still over a quarter
        self.assertFalse(any("team" in n for n in notes), notes)
        errs, notes = self.check("death", coded(figure(team_rows=(10, 11))))   # 4 of 22: under a quarter
        self.assertTrue(any("team read may be lost" in n for n in notes), notes)

    def test_no_master_no_team_check(self):
        errs, notes = self.check("attack", coded(figure()))
        self.assertFalse(any("team" in m for m in errs + notes))


class HandPass(unittest.TestCase):
    """hand_pass.py: lone pixels merge, inner lines leave the outline colour, the outline and team codes stay."""

    def setUp(self):
        import hand_pass as H
        self.H = H
        self.allowed = C.faction_allowed("sunmarch", "squire")

    def noisy(self):
        f = coded(figure())
        p = f.load()
        for x, y in ((16, 20), (18, 26), (30, 36)):        # lone light pixels in the steel
            p[x, y] = IVORY + (255,)
        for y in range(22, 30):                           # an inner line in the outline colour
            p[20, y] = OUTLINE + (255,)
        return f

    def test_lone_pixels_merge_and_the_outline_stays(self):
        f = self.noisy()
        out, rep = self.H.hand_pass(f, self.allowed, keep=0, steps=2)
        self.assertEqual(rep["lone_after"], 0)
        o, src = out.load(), f.load()
        for x, y in ((16, 20), (18, 26), (30, 36)):
            self.assertEqual(o[x, y][:3], STEEL)
        for y in range(f.height):                          # every edge pixel is still the outline, nothing moved
            for x in range(f.width):
                if src[x, y][3] and any(not (0 <= x + dx < f.width and 0 <= y + dy < f.height) or not src[x + dx, y + dy][3]
                                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.assertEqual(o[x, y][:3], OUTLINE)
        self.assertEqual(out.getbbox(), f.getbbox())

    def test_inner_lines_take_a_darker_colour_the_sprite_already_has(self):
        f = self.noisy()
        p = f.load()
        p[5, 5] = (0x7B, 0x7E, 0x85, 255)                  # the sprite already uses a darker steel step
        p[6, 5] = (0x7B, 0x7E, 0x85, 255)
        out, rep = self.H.hand_pass(f, self.allowed, keep=6, steps=2)
        o = out.load()
        self.assertGreater(rep["inner_lines_recoloured"], 0)
        for y in range(22, 30):
            self.assertNotEqual(o[20, y][:3], OUTLINE)
            self.assertEqual(o[20, y][:3], (0x7B, 0x7E, 0x85))   # #AAADB2's darker step, already in the sprite
        used = {px[:3] for px in f.getdata() if px[3]}
        self.assertTrue({px[:3] for px in out.getdata() if px[3]} <= used)   # no new colour: the budget holds

    def test_team_codes_stay_and_a_stripe_widens_on_its_shadow_side(self):
        f = coded(figure(team_rows=(5, 25)))
        team0 = sum(1 for px in f.getdata() if px[3] in C.TEAM_ALPHA)
        out, rep = self.H.hand_pass(f, self.allowed, keep=6, steps=2)
        self.assertEqual(sum(1 for px in out.getdata() if px[3] in C.TEAM_ALPHA), team0)
        out, rep = self.H.hand_pass(f, self.allowed, keep=6, steps=2, widen=1)
        self.assertGreater(rep["team_px_added"], 0)
        self.assertEqual(sum(1 for px in out.getdata() if px[3] in C.TEAM_ALPHA), team0 + rep["team_px_added"])


class Stabilize(unittest.TestCase):
    """stabilize_clip.py: the master's pixels come back where the figure has not moved; what moved is kept."""

    def boiled(self, dy=0, leg_dx=0):
        """The figure moved dy px, its interior recoloured in a checker (the generator's redraw), and a 'leg' below
        the leg line pushed leg_dx px sideways."""
        f = Image.new("RGBA", (48, 48))
        f.paste(figure(), (0, dy))
        p = f.load()
        for y in range(48):
            for x in range(48):
                if p[x, y][:3] == STEEL and (x + y) % 2:
                    p[x, y] = IVORY + (255,)
        if leg_dx:
            for y in range(36, 45):
                for x in range(47, -1, -1):
                    p[x, y] = p[x - leg_dx, y] if x - leg_dx >= 0 else (0, 0, 0, 0)
        return f

    def test_body_takes_the_master_at_its_offset(self):
        import stabilize_clip as S
        m = figure()
        f = self.boiled(dy=-2)
        out, rep = S.stabilize(f, m, leg_line=36)
        self.assertEqual(rep["offset"], [0, -2])
        o, mp = out.load(), m.load()
        for y in range(16, 30):                       # deep inside the body: no checker left
            for x in range(16, 30):
                if mp[x, y + 2][:3] == STEEL:
                    self.assertEqual(o[x, y], mp[x, y + 2])

    def test_moved_leg_keeps_its_own_pixels(self):
        import stabilize_clip as S
        m = figure()
        f = self.boiled(leg_dx=3)
        out, _ = S.stabilize(f, m, leg_line=36)
        o, fp = out.load(), f.load()
        for y in range(37, 44):
            for x in range(0, 48):
                if fp[x, y][3] and (x <= 16 or x >= 33):   # the leg's edges, where the shape changed
                    self.assertEqual(o[x, y], fp[x, y])
        self.assertEqual(out.getbbox(), f.getbbox())       # nothing drawn outside the frame's own shape


if __name__ == "__main__":
    unittest.main(verbosity=2)
