#!/usr/bin/env python3
"""Gate 6: move the 24 px golden sample into assets/ (2026-11-05).

For each of the seven golden-sample assets:
- the v1.4 16 px files (master.png, manifest.json and the old source/ images) move to source/16px/ with `git mv`,
  so nothing is overwritten and their history stays;
- the new master and animation strips (or building states) are copied in from the staging folder;
- the raw PixelLab output (masters and every clip's frames) is copied to source/ (Godot ignores it: .gdignore);
- a new manifest.json records the spec values, the measured bounds and colours, every PixelLab job id and the
  review log. Status: `generated` (the owner's 1080p review is next, ART_BIBLE.md 21.6).

Usage (from the repository root): python docs/art/proposals/golden-sample-2026-11/assemble_golden.py <staging dir>
"""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 4))
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
from PIL import Image  # noqa: E402

import artlib as A  # noqa: E402
import build_register as R  # noqa: E402
import check_sprites as C  # noqa: E402

ST = sys.argv[1]
BENCH = os.path.join(ROOT, "docs", "art", "proposals", "pipeline-eval-2026-11", "benchmark")
TODAY = "2026-11-05"

# id -> {anim: (strip path, raw frames dir or file, job id, route)}
def g(*p):
    return os.path.join(ST, *p)


def b(*p):
    return os.path.join(BENCH, *p)


ASSETS = {
    "squire": dict(master=(b("squire", "master.png"), b("squire", "source", "pro_flash_master_r2.png"), "bdfec1de-dc95-4cf5-bbbb-c6faeccf473a", "e93b08b9-3c6b-563d-9804-051a03d1af07"),
                   anims={"idle": (g("clips", "squire_idle.png"), g("clips", "squire_idle"), "1568d3d8-da94-40ac-b74d-9140f00ee43b"),
                          "walk": (g("clips", "squire_walk.png"), g("clips", "squire_walk"), "35bf0627-253f-448b-ad30-4bf10c2f4985"),
                          "attack": (b("squire", "attack.png"), b("squire", "source", "a_attack_frames"), "a2d28e3d-78a1-4aa7-9387-b1c866431aaf"),
                          "death": (b("squire", "death.png"), b("squire", "source", "a_death_frames"), "8e020db8-5535-44a7-96ce-43db80c98ab6")}),
    "boneling": dict(master=(b("boneling", "master.png"), b("boneling", "source", "pro_flash_master_r2.png"), "2b071db3-2fbf-4854-97c1-27aedd4ccf66", "805ca051-6971-5116-9915-32b4d57ccb58"),
                     anims={"rise": (b("boneling", "rise.png"), b("boneling", "source", "a_rise_frames"), "ce28c740-68ea-49fb-b237-d121222fc1c2", "a sink played backwards"),
                            "idle": (b("boneling", "idle.png"), b("boneling", "source", "a_idle_frames"), "226ef56a-fc62-4308-9aa2-1e92a2b887ec"),
                            "walk": (b("boneling", "walk.png"), b("boneling", "source", "a_walk_frames"), "7a518f70-6e72-4529-8d2b-5a257fea0cc1"),
                            "attack": (g("clips", "boneling_attack.png"), g("clips", "boneling_attack"), "f5022f63-ca42-423f-bf4b-d1d2800cdcfc"),
                            "death": (b("boneling", "death.png"), b("boneling", "source", "a_death_frames"), "f9695f9a-3a16-46e9-bfb1-794a3bfa1b48")}),
    "skullsplitter": dict(master=(g("skullsplitter", "master.png"), g("skullsplitter", "source", "pro_flash_master.png"), "df0e8746-6495-47ff-aa01-c1fc1c9184d4", "4d3119bb-0d65-5ff6-bcbd-60bc95e7a5da"),
                          anims={"idle": (g("skullsplitter", "idle.png"), g("skullsplitter", "source", "idle_frames"), "5ecf863e-0455-496a-8f2c-2948bf658a99"),
                                 "walk": (g("skullsplitter", "walk.png"), g("skullsplitter", "source", "walk_frames"), "8d9cc41a-bcb9-442b-8a98-af4f5bacfc45"),
                                 "attack": (g("skullsplitter", "attack.png"), g("skullsplitter", "source", "attack_frames"), "2dcd0a9b-5a6b-45b7-8f40-7dea2aba8430"),
                                 "death": (g("skullsplitter", "death.png"), g("skullsplitter", "source", "death_frames"), "e64c275e-068d-46e2-80c8-7be0556b7c02")}),
    "bone_colossus": dict(master=(g("bone_colossus", "master.png"), g("bone_colossus", "source", "pro_flash_master.png"), "3ffeb899-28f1-4dfc-bf9f-9328f300bcc9", "313fa165-393f-568e-aebc-ddfc5623e585"),
                          anims={"idle": (g("bone_colossus", "idle.png"), g("bone_colossus", "source", "idle_frames"), "dc25e784-4d01-45be-aa85-ca1ade9c3dbd"),
                                 "walk": (g("bone_colossus", "walk.png"), g("bone_colossus", "source", "walk_frames"), "31e40702-bf68-41af-9233-da2d4eb2c116"),
                                 "attack": (g("bone_colossus", "attack.png"), g("bone_colossus", "source", "attack_frames_pmm"), "6ed28ef3-d16d-4521-8ae3-ec41fb5d3946", "animate_image_pixminimax: animate_image twice baked white impact flashes into the body"),
                                 "hit": (g("bone_colossus", "hit.png"), g("bone_colossus", "source", "hit_frames"), "5f927a0e-c621-4ab8-a4f8-18e57eb1ec2e", "4 generated, the first 3 kept"),
                                 "death": (g("bone_colossus", "death.png"), g("bone_colossus", "source", "death_frames"), "305a1790-149e-4786-a304-6e5fa29c5dee")}),
    "war_mammoth": dict(master=(g("war_mammoth", "master.png"), g("war_mammoth", "source", "pro_flash_master.png"), "bf6374f6-cd11-41da-a139-ee69ee8d3193", "b0b2815e-f7a1-5f38-9f78-d5bf605053b9"),
                        anims={"idle": (g("war_mammoth", "idle.png"), g("war_mammoth", "source", "idle_frames"), "5e6458df-aadb-485e-b214-042534d1cf53"),
                               "walk": (g("war_mammoth", "walk.png"), g("war_mammoth", "source", "walk_frames"), "196c0982-1872-4ab1-be5f-15937451431b"),
                               "attack": (g("war_mammoth", "attack.png"), g("war_mammoth", "source", "attack_frames"), "18786166-a471-463f-89ae-f2bc5ed2955c"),
                               "hit": (g("war_mammoth", "hit.png"), None, None, "procedural: the master shifted 1 px back, then the master (siege engines do not flinch, ART_BIBLE.md 15); the flash is the shader's"),
                               "death": (g("war_mammoth", "death.png"), g("war_mammoth", "source", "death_frames"), "a7df2ede-f2a2-4a5e-9524-eae8355afd29")}),
    "captain_rook": dict(master=(g("captain_rook", "master.png"), g("captain_rook", "source", "pro_flash_master_r3.png"), "ca1b85d6-9f5d-46dd-98cf-599506c538c4", "22d4610c-c8e3-58a6-96fc-b43dd9b4a8cf"),
                         anims={"deploy": (g("captain_rook", "deploy.png"), g("captain_rook", "source", "deploy_frames_r2"), "97f0fb0b-d717-42b1-a8b5-7efb4888260d"),
                                "idle": (g("captain_rook", "idle.png"), g("captain_rook", "source", "idle_frames"), "39a12290-8100-4233-bbc9-115ec7e9d235"),
                                "walk": (g("captain_rook", "walk.png"), g("captain_rook", "source", "walk_frames"), "e238a250-f1ce-42a7-bf5e-04c811da937d"),
                                "attack": (g("captain_rook", "attack.png"), g("captain_rook", "source", "attack_frames"), "c22da49c-1068-4333-8c94-bfd7a46a17d3"),
                                "hit": (g("captain_rook", "hit.png"), g("captain_rook", "source", "hit_frames"), "15fab63f-015e-4207-acbc-0416198b9632"),
                                "cast": (g("captain_rook", "cast.png"), g("captain_rook", "source", "cast_frames_r2"), "fc8d31e8-4b17-4d16-93ef-0a50aee3a75c", "islands up to 40 px removed (effect debris)"),
                                "signature": (g("captain_rook", "signature.png"), g("captain_rook", "source", "signature_frames_r2"), "29e69124-4e33-4c31-97ca-f5cacb5238e5", "islands up to 400 px removed: detached slash trails, which belong on the effects layer (13.6)"),
                                "legend_signature": (g("captain_rook", "legend_signature.png"), g("captain_rook", "source", "legend_signature_frames"), "f5b7ca72-836b-406a-beea-b59fea226b84", "Pay Day: a coin flip (12.3)"),
                                "death": (g("captain_rook", "death.png"), g("captain_rook", "source", "death_frames"), "0604fbbd-d23e-4662-a10f-e7223187b87b")}),
    "squire_hall": dict(master=(g("squire_hall", "master.png"), g("squire_hall", "source", "pro_flash_master_r3.png"), "b8d5f59a-3be9-4df4-8f76-2a7d38ca9ecc", "9a01ed23-9895-5097-881a-fcf8c7f8d63a"),
                        states={"construct": ("d61730bb-2230-4c27-8ff6-5dac475e3415", "edit_construct.png"),
                                "full": (None, None),
                                "d50": ("a3fa3fa2-d3aa-4f57-a141-89c78d8b74a2", "edit_d50.png"),
                                "d25": ("d8041342-35e7-4ed3-a275-09cc7324bcc1", "edit_d25.png"),
                                "destroyed": ("7341a139-4320-44a5-a377-530aa358ebc4", "edit_destroyed.png")},
                        anims={"idle_loop": (g("squire_hall", "idle_loop.png"), g("squire_hall", "source", "idle_loop_frames"), "eaf39094-fca1-4854-92d1-ebd484c4888e"),
                               "spawn_pulse": (g("squire_hall", "spawn_pulse.png"), g("squire_hall", "source", "spawn_pulse_frames_r2"), "70e257e2-624f-4677-926d-a68e3a18844e")}),
}
LOOPS = {"idle", "walk", "idle_loop"}
NOTES = {
    "squire": "Master reused from the Gate 3 benchmark (round 2, no style reference); idle and walk re-rolled on 2026-11-05 (the first idle spawned a floating blob).",
    "boneling": "Master reused from the Gate 3 benchmark (round 2: the round-1 master with the 16 px style reference read as a white-blue blob); the attack re-rolled (the Gate 3 attack drew a pale blue blade that leaked into the team slot). Rise: lies down and stands up rather than clawing out of the ground.",
    "skullsplitter": "Round 1 of 2: the curled ram horns read and the face is human. The horns rise 4 px above the helm, so the spec has a 48x56 canvas and a 45 px body (art_specs.json 1.3.0). Attack frames 2-4 carry an ember smear arc drawn on the body (Appendix B #17, proposed).",
    "bone_colossus": "Round 1 of 3 (round 2 was 4 px short, round 3 sliced its back at the canvas edge); spec set to the measured 2.83 H. The attack is PixMiniMax: two animate_image attempts baked white impact flashes into the body; frames 5-6 still have small white dust puffs at the feet (hand pass: move them to the effects layer).",
    "war_mammoth": "Round 1; front anchor on the tusk tips (--front-x 114). Hit is procedural (ART_BIBLE.md 15).",
    "captain_rook": "Round 3 (round 1 was 6 px short, round 2 3 px tall); the plume counts in the 42 px body. Cast and signature re-rolled with 'no effects'; their detached slash trails were removed in the import; a few signature frames turn towards the camera.",
    "squire_hall": "Round 3: rounds 1 drew it corner-on with columns, 2 was 4 px short. States are edit_image_pro_flash edits of the master, registered on it; d50's fallen block sits 1 px below the floor row.",
}


def git_mv(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    r = subprocess.run(["git", "mv", src, dst], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        shutil.move(src, dst)


def copy_any(src, dst):
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)


def mammoth_hit(master, out):
    m = Image.open(master).convert("RGBA")
    s = Image.new("RGBA", (m.width * 2, m.height))
    back = Image.new("RGBA", m.size)
    back.paste(m, (-1, 0))
    s.paste(back, (0, 0))
    s.paste(m, (m.width, 0))
    s.save(out)


def measure(paths, cw, ch):
    x0 = y0 = 10 ** 9
    x1 = y1 = -1
    colours = 0
    for p in paths:
        im = Image.open(p).convert("RGBA")
        colours = max(colours, len({q[:3] for q in im.getdata() if q[3]}))
        for k in range(im.width // cw):
            bb = im.crop((k * cw, 0, (k + 1) * cw, ch)).getbbox()
            if bb:
                x0, y0, x1, y1 = min(x0, bb[0]), min(y0, bb[1]), max(x1, bb[2]), max(y1, bb[3])
    return [x0, y0, x1 - x0, y1 - y0], colours


def main():
    fac = A.load_json(A.PALETTES, "palette_factions.json")
    for eid, a in ASSETS.items():
        spec = C.spec_for(eid)
        d = os.path.join(ROOT, R.asset_dir(spec))
        old = os.path.join(d, "source", "16px")
        # 1. the v1.4 files to source/16px/
        if not os.path.exists(os.path.join(old, "manifest.json")):
            for f in ("master.png", "manifest.json"):
                git_mv(os.path.join(d, f), os.path.join(old, f))
            for f in sorted(os.listdir(os.path.join(d, "source"))):
                if f.endswith(".png"):
                    git_mv(os.path.join(d, "source", f), os.path.join(old, f))
        old_m = json.load(open(os.path.join(old, "manifest.json"), encoding="utf-8"))
        # 2. the new files
        cw, ch = spec["canvas"]
        shutil.copy2(a["master"][0], os.path.join(d, "master.png"))
        copy_any(a["master"][1], os.path.join(d, "source", "pixellab_pro_flash.png"))
        sheet, anims, gen_ids = {"master": "master.png"}, {}, [a["master"][2]]
        prof_anims = spec.get("anims", {})
        for name, row in a.get("anims", {}).items():
            strip, frames, job = row[0], row[1], row[2]
            note = row[3] if len(row) > 3 else None
            if eid == "war_mammoth" and name == "hit":
                mammoth_hit(a["master"][0], os.path.join(d, "hit.png"))
            else:
                shutil.copy2(strip, os.path.join(d, name + ".png"))
            if frames:
                copy_any(frames, os.path.join(d, "source", name + "_frames"))
            n = Image.open(os.path.join(d, name + ".png")).width // cw
            fps = prof_anims.get(name, [n, 10])[1] if isinstance(prof_anims.get(name), list) else 10
            anims[name] = {"frames": n, "fps": fps, "loop": name in LOOPS, "job_id": job,
                           "route": "pixellab:animate_image" if job and "pixminimax" not in (note or "") else (
                               "pixellab:animate_image_pixminimax" if job else "procedural")}
            if note:
                anims[name]["note"] = note
            sheet[name] = name + ".png"
            if job:
                gen_ids.append(job)
        for st, (job, raw) in a.get("states", {}).items():
            src = a["master"][0] if st == "full" else os.path.join(ST, eid, st + ".png")
            shutil.copy2(src, os.path.join(d, st + ".png"))
            if raw:
                shutil.copy2(os.path.join(ST, eid, "source", raw), os.path.join(d, "source", raw))
                gen_ids.append(job)
            sheet[st] = st + ".png"
        files = [os.path.join(d, f) for f in sheet.values()]
        bounds, colours = measure(files, cw, ch)
        team = Image.open(os.path.join(d, "master.png")).convert("RGBA")
        tp = sum(1 for q in team.getdata() if q[3] in (252, 253, 254))
        op = sum(1 for q in team.getdata() if q[3])
        m = {
            "asset_id": old_m["asset_id"], "name": old_m["name"], "faction": old_m["faction"], "category": old_m["category"],
            "canvas": [cw, ch], "visible_bounds": bounds,
            "world_size_wu": [round(spec["body"][0] / A.PX_PER_WU, 2), round(spec["body"][1] / A.PX_PER_WU, 2)],
            "height_h": spec.get("h"), "footprint": spec.get("footprint"), "anchor": spec["anchor"],
            "px_per_wu": A.PX_PER_WU, "palette": old_m["palette"], "palette_exceptions": [], "unique_colors": colours,
            "team_slot": True, "team_slot_pct": round(100 * tp / op, 1), "animations": anims,
            "vfx_refs": old_m.get("vfx_refs", []), "sheet_files": sheet, "source": "pixellab",
            "generator": {"tool": "PixelLab", "operation": "create_image_pro_flash (palette-locked, no style reference)",
                          "image_id": a["master"][3], "job_id": a["master"][2], "generation_ids": gen_ids,
                          "prompt_file": "prompt.md", "import": "tools/art/import_pixellab.py (master; --strip for animations)",
                          "previous": "source/16px/ (the v1.4 still at 16 px per tile, kept, never upscaled)"},
            "review_status": "generated",
            "review_log": old_m.get("review_log", []) + [{
                "date": TODAY, "by": "Claude (PixelLab MCP)", "stage": "generated",
                "notes": "Golden sample regenerated at 24 px per tile under ART_BIBLE.md v1.5 (hybrid45). " + NOTES[eid] +
                         " Raw output in source/. Orphans and the outline's inner lines are left for the hand pass. Not yet reviewed by the owner."}],
            "integration_status": "none",
        }
        if eid == "squire_hall":
            m["states"] = list(a["states"])
        with open(os.path.join(d, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(m, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print(eid, "->", os.path.relpath(d, ROOT), "|", ", ".join(sheet), "| bounds", bounds, "colours", colours, "team", m["team_slot_pct"], "%")


if __name__ == "__main__":
    main()
