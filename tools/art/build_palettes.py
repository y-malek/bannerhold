#!/usr/bin/env python3
"""Check the palette files and build the palette exports.

It checks:
- palette_master.json has 256 unique colours, in index order, and every ramp uses them
- palette_factions.json, palette_vfx.json and palette_ui.json use only master colours
- no faction or VFX colour is one of the six signal colours, which are kept for UI and gameplay signals
- every VFX family a faction names exists in palette_vfx.json
- UI text pairs meet their contrast minimum (body 4.5, large 3.0)

It writes (assets/palettes/):
- palette_reference.png   the master palette sheet (swatches, names, ramps)
- bannerhold_master.gpl   GIMP / Aseprite / LibreSprite palette
- bannerhold_master.hex   Lospec / PixelLab palette
- palette_lut.png         256x3 lookup texture for the team and palette shaders
                          (row 0 master, row 1 team A, row 2 team B)

Usage:
    python tools/art/build_palettes.py           # check and write
    python tools/art/build_palettes.py --check   # check only
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402

import artlib as A  # noqa: E402

MASTER_SIZE = 256    # guildhall-256 (ART_BIBLE.md 4.1)
MIN_CONTRAST = {"body": 4.5, "large": 3.0, "decorative": 0.0}


def walk_hex(o, out, path=""):
    """Collect every '#RRGGBB' string in a JSON value with its path."""
    if isinstance(o, str):
        if o.startswith("#") and len(o) == 7:
            out.append((path, o.upper()))
    elif isinstance(o, dict):
        for k, v in o.items():
            walk_hex(v, out, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk_hex(v, out, f"{path}[{i}]")


def check():
    errors = []
    colors, hexset, ramps = A.master()
    if len(colors) != MASTER_SIZE or len(hexset) != MASTER_SIZE:
        errors.append(f"master: expected {MASTER_SIZE} unique colours, found {len(colors)} entries / {len(hexset)} unique")
    for i, c in enumerate(colors):
        if c["index"] != i:
            errors.append(f"master: colour {c['name']} has index {c['index']}, expected {i}")
    names = [c["name"] for c in colors]
    if len(set(names)) != len(names):
        errors.append("master: colour names are not unique")

    files = {
        "palette_master.json (ramps)": {"ramps": ramps},
        "palette_factions.json": A.load_json(A.PALETTES, "palette_factions.json"),
        "palette_vfx.json": A.load_json(A.PALETTES, "palette_vfx.json"),
        "palette_ui.json": A.load_json(A.PALETTES, "palette_ui.json"),
    }
    for fname, data in files.items():
        found = []
        walk_hex(data, found)
        for path, h in found:
            if h not in hexset:
                errors.append(f"{fname}: {path} = {h} is not in the master palette")

    signal = {c["hex"].upper() for c in colors if c["family"] == "signal"}
    for fname in ("palette_factions.json", "palette_vfx.json"):
        found = []
        walk_hex(files[fname], found)
        for path, h in found:
            if h in signal:
                errors.append(f"{fname}: {path} = {h} is a signal colour (UI and gameplay signals only)")

    fac = files["palette_factions.json"]
    vfx = files["palette_vfx.json"]["families"]
    for fid, f in fac["factions"].items():
        for fam in f.get("vfx", []):
            if fam not in vfx:
                errors.append(f"palette_factions.json: {fid} names VFX family '{fam}', which palette_vfx.json does not define")
        for mat, r in f.get("ramps", {}).items():
            if isinstance(r, str) and r not in ramps:
                errors.append(f"palette_factions.json: {fid}.ramps.{mat} names ramp '{r}', which the master does not define")
        n = len(f.get("principal", []))
        if not 3 <= n <= 5:
            errors.append(f"palette_factions.json: {fid} has {n} principal colours (3-5 allowed)")

    ui = files["palette_ui.json"]
    report = []
    for p in ui["text_pairs"]:
        fg, bg = ui["tokens"][p["fg"]], ui["tokens"][p["bg"]]
        cr = A.contrast(fg, bg)
        need = MIN_CONTRAST[p["use"]]
        report.append(f"  {p['fg']:>15} on {p['bg']:<16} {cr:5.2f}:1  ({p['use']}, needs {need})")
        if cr < need:
            errors.append(f"palette_ui.json: {p['fg']} on {p['bg']} is {cr:.2f}:1, below {need} for {p['use']} text")
    return errors, report


def write_exports():
    colors, _, ramps = A.master()
    with open(os.path.join(A.PALETTES, "bannerhold_master.gpl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("GIMP Palette\nName: Bannerhold Master (guildhall-256)\nColumns: 16\n"
                "# Guildhall 256 by Eric Johnson, https://lospec.com/palette-list/guildhall-256\n#\n")
        for c in colors:
            r, g, b = A.hex_rgb(c["hex"])
            f.write(f"{r:3d} {g:3d} {b:3d}\t{c['index']:03d} {c['name']}\n")
    with open(os.path.join(A.PALETTES, "bannerhold_master.hex"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(c["hex"][1:].lower() for c in colors) + "\n")

    # Shader LUT: row 0 the master palette, rows 1-2 the team ramps in slots 0-2.
    lut = Image.new("RGBA", (len(colors), 3), (0, 0, 0, 255))
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    for c in colors:
        lut.putpixel((c["index"], 0), A.hex_rgb(c["hex"]) + (255,))
    for row, team in ((1, "a"), (2, "b")):
        for i, h in enumerate(fac["teams"][team]["ramp"]):
            lut.putpixel((i, row), A.hex_rgb(h) + (255,))
    lut.save(os.path.join(A.PALETTES, "palette_lut.png"))

    # Reference sheet: 16 swatches per row in palette order, then the ramps.
    sw, sh, pad, cols = 116, 64, 12, 16
    ramp_rows = len(ramps)
    rows = -(-len(colors) // cols)
    W = pad + cols * (sw + 6) + pad
    H = 70 + rows * (sh + 6) + 40 + ramp_rows * 22 + 24
    s = A.Sheet(W, H)
    s.title(f"BANNERHOLD MASTER PALETTE  (guildhall-256, {len(colors)} colours)",
            "Source of truth: assets/palettes/palette_master.json. Index, name and HEX. Ramps run dark to light.")
    for c in colors:
        i = c["index"]
        x, y = pad + (i % cols) * (sw + 6), 70 + (i // cols) * (sh + 6)
        s.rect((x, y, x + sw - 1, y + sh - 1), fill=c["hex"], outline="gunmetal")
        ink = "night_navy" if A.luminance(c["hex"]) > 0.35 else "pure_white"
        s.text((x + 5, y + 4), f"{i:03d}  {c['hex']}", 11, ink)
        s.text((x + 5, y + 20), c["name"], 11, ink)
        s.text((x + 5, y + 44), c["family"], 10, ink)
    y = 70 + rows * (sh + 6) + 16
    s.text((pad, y), "MATERIAL AND EFFECT RAMPS", 14, "sun_gold")
    y += 24
    for name, r in ramps.items():
        s.text((pad, y + 3), name, 11, "frost_white")
        for j, h in enumerate(r):
            x = pad + 130 + j * 40
            s.rect((x, y, x + 37, y + 17), fill=h, outline="gunmetal")
        s.text((pad + 130 + 6 * 40 + 8, y + 3), "  ".join(r), 10, "lavender_grey")
        y += 22
    s.im.save(os.path.join(A.PALETTES, "palette_reference.png"), optimize=True)


def main():
    errors, report = check()
    print("UI text contrast:")
    print("\n".join(report))
    if errors:
        print(f"\n{len(errors)} error(s):")
        print("\n".join("  ERROR " + e for e in errors))
        sys.exit(1)
    print(f"\nPalettes OK: {MASTER_SIZE} master colours; every faction, VFX and UI colour is in the master palette.")
    if "--check" not in sys.argv:
        write_exports()
        print("Wrote palette_reference.png, bannerhold_master.gpl, bannerhold_master.hex, palette_lut.png")


if __name__ == "__main__":
    main()
