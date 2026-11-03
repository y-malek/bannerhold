"""Shared helpers for the Bannerhold art tools (tools/art/*.py).

Needs Pillow (pip install pillow). The art tools are not part of the CI checks.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PALETTES = os.path.join(ROOT, "assets", "palettes")
MANIFESTS = os.path.join(ROOT, "assets", "manifests")
DOCS_ART = os.path.join(ROOT, "docs", "art")
SHEETS = os.path.join(DOCS_ART, "reference_sheets")
DATA = os.path.join(ROOT, "data")


def load_json(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return json.load(f)


# The pixel density comes from art_specs.json "world" (ART_BIBLE.md 8.1); no tool hard-codes it.
WORLD = load_json(MANIFESTS, "art_specs.json")["world"]
PX_PER_WU = WORLD["px_per_wu"]           # 1 world unit = 1 lane tile, in px at 1x
HUMAN_H_PX = WORLD["human_h_px"]         # reference human infantry height H, feet to crown
VIEW = tuple(WORLD["logical_view_px"])   # the logical view at 1x (ART_BIBLE.md 3, 18.6)
# Blockout body plans and sheet layouts are written in plan pixels: sixteenths of a tile, the density they were
# drawn at (ART_BIBLE.md v1.3). plan_px() turns a plan length into pixels at the spec's density.
PLAN_PX_PER_WU = 16


def plan_px(n):
    return round(n * PX_PER_WU / PLAN_PX_PER_WU)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def master():
    """The master palette: (list of colour dicts, set of upper-case hex, ramps)."""
    m = load_json(PALETTES, "palette_master.json")
    return m["colors"], {c["hex"].upper() for c in m["colors"]}, m["ramps"]


def P(name):
    """Hex of a master colour by name (palette_master.json)."""
    for c in _COLORS:
        if c["name"] == name:
            return c["hex"]
    raise KeyError(name)


_COLORS = load_json(PALETTES, "palette_master.json")["colors"]


def rgb(name_or_hex):
    s = name_or_hex if name_or_hex.startswith("#") else P(name_or_hex)
    return hex_rgb(s)


def luminance(h):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = hex_rgb(h)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def font(size):
    return ImageFont.load_default(size=size)


class Sheet:
    """A reference sheet canvas with palette colours and simple text helpers."""

    def __init__(self, w, h, bg="night_navy"):
        self.im = Image.new("RGB", (w, h), rgb(bg))
        self.d = ImageDraw.Draw(self.im)

    def text(self, xy, s, size=12, fill="pure_white", anchor="la"):
        self.d.text(xy, s, font=font(size), fill=rgb(fill), anchor=anchor)

    def title(self, title, subtitle=""):
        self.text((16, 12), title, 20, "sun_gold")
        if subtitle:
            self.text((16, 38), subtitle, 12, "frost_white")

    def rect(self, box, fill=None, outline=None, width=1):
        self.d.rectangle(box, fill=rgb(fill) if fill else None, outline=rgb(outline) if outline else None, width=width)

    def line(self, pts, fill="gunmetal", width=1):
        self.d.line(pts, fill=rgb(fill), width=width)

    def paste_scaled(self, img, xy, scale):
        """Paste a 1x RGBA image with nearest-neighbour integer scaling."""
        big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        self.im.paste(big, xy, big)

    def fit(self, h):
        """Cut the sheet to height h: a layout that grows with the density is drawn on a tall canvas first."""
        self.im = self.im.crop((0, 0, self.im.width, h))
        self.d = ImageDraw.Draw(self.im)

    def save(self, name):
        os.makedirs(SHEETS, exist_ok=True)
        path = os.path.join(SHEETS, name)
        self.im.save(path, optimize=True)
        return path
