#!/usr/bin/env python3
"""Gate 4 environment test, route 2: write arena.json as an LDtk 1.5.3 project (arena.ldtk).

The LDtk editor is not installed (Gate 1). To test the JSON import path honestly, the file is built on LDtk's own
1.5.3 sample (Typical_TopDown_example.ldtk, from the pinned LDtk clone) so every key and default is the editor's;
only the definitions and the one level are replaced with the arena's. Layers: Entities (props, structures,
decals; fields sprite, kind, team, mirror, ax, ay) above Ground (a Tiles layer, 24 px grid, y offset -6).

Usage (from the repository root):
    python docs/art/proposals/pipeline-eval-2026-11/environment/make_ldtk.py <path to Typical_TopDown_example.ldtk>
"""
import copy
import json
import os
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))


def iid():
    return str(uuid.uuid4())


def main():
    tpl = json.load(open(sys.argv[1], encoding="utf-8"))
    a = json.load(open(os.path.join(HERE, "arena.json")))
    T, cols, rows = a["tile"], a["cols"], a["rows"]
    d = copy.deepcopy(tpl)
    D = d["defs"]
    tiles_layer = copy.deepcopy(next(l for l in D["layers"] if l["__type"] == "Tiles"))
    ent_layer = copy.deepcopy(next(l for l in D["layers"] if l["__type"] == "Entities"))
    ent_def = copy.deepcopy(D["entities"][0])
    ts_def = copy.deepcopy(D["tilesets"][0])
    field_tpl = copy.deepcopy(next(f for e in D["entities"] for f in e["fieldDefs"]))
    uid = [900]

    def nuid():
        uid[0] += 1
        return uid[0]

    ts_def.update({"identifier": "Arena_tiles", "uid": nuid(), "relPath": "art/tiles.png", "pxWid": 8 * T, "pxHei": 2 * T,
                   "tileGridSize": T, "__cWid": 8, "__cHei": 2, "spacing": 0, "padding": 0, "tags": [], "enumTags": [],
                   "customData": [], "savedSelections": [], "cachedPixelData": None, "tagsSourceEnumUid": None,
                   "embedAtlas": None})
    tiles_layer.update({"identifier": "Ground", "uid": nuid(), "gridSize": T, "pxOffsetX": 0, "pxOffsetY": a["grid_offset"][1],
                        "tilesetDefUid": ts_def["uid"], "autoRuleGroups": [], "autoSourceLayerDefUid": None})
    ent_layer.update({"identifier": "Entities", "uid": nuid(), "gridSize": T, "pxOffsetX": 0, "pxOffsetY": 0,
                      "requiredTags": [], "excludedTags": []})
    fields = []
    for name, typ, ftype in (("sprite", "String", "F_String"), ("kind", "String", "F_String"), ("team", "Int", "F_Int"),
                             ("mirror", "Bool", "F_Bool"), ("ax", "Int", "F_Int"), ("ay", "Int", "F_Int")):
        f = copy.deepcopy(field_tpl)
        f.update({"identifier": name, "__type": typ, "type": ftype, "uid": nuid(), "isArray": False, "canBeNull": False,
                  "defaultOverride": None, "min": None, "max": None, "regex": None, "acceptFileTypes": None,
                  "allowedRefs": "OnlySame", "allowedRefTags": [], "tilesetUid": None, "editorDisplayMode": "Hidden"})
        fields.append(f)
    ent_def.update({"identifier": "Thing", "uid": nuid(), "width": 8, "height": 8, "pivotX": 0, "pivotY": 0,
                    "fieldDefs": fields, "tags": [], "tilesetId": None, "tileRect": None, "uiTileRect": None,
                    "renderMode": "Rectangle", "maxCount": 0})
    D.update({"layers": [ent_layer, tiles_layer], "entities": [ent_def], "tilesets": [ts_def], "enums": [],
              "externalEnums": [], "levelFields": []})

    lvl = copy.deepcopy(tpl["levels"][0])
    lvl_iid = iid()
    W, H = cols * T, rows * T + a["grid_offset"][1]
    grid_tiles = []
    for r, row in enumerate(a["ground"]):
        for c, t in enumerate(row):
            grid_tiles.append({"px": [c * T, r * T], "src": [(t % 8) * T, (t // 8) * T], "f": 0, "t": t,
                               "d": [r * cols + c], "a": 1})
    li_tpl = copy.deepcopy(tpl["levels"][0]["layerInstances"][0])
    ground_li = copy.deepcopy(li_tpl)
    ground_li.update({"__identifier": "Ground", "__type": "Tiles", "__cWid": cols, "__cHei": rows, "__gridSize": T,
                      "__opacity": 1, "__pxTotalOffsetX": 0, "__pxTotalOffsetY": a["grid_offset"][1],
                      "__tilesetDefUid": ts_def["uid"], "__tilesetRelPath": "art/tiles.png", "iid": iid(),
                      "levelId": lvl["uid"], "layerDefUid": tiles_layer["uid"], "pxOffsetX": 0, "pxOffsetY": 0,
                      "visible": True, "optionalRules": [], "intGridCsv": [], "autoLayerTiles": [], "seed": 1,
                      "overrideTilesetUid": None, "gridTiles": grid_tiles, "entityInstances": []})
    ents = []
    for o in a["objects"]:
        sp = a["sprites"][o["sprite"]]
        vals = {"sprite": o["sprite"], "kind": o["kind"], "team": o["team"], "mirror": o["mirror"],
                "ax": sp["anchor"][0], "ay": sp["anchor"][1]}
        fi = [{"__identifier": f["identifier"], "__type": f["__type"], "__value": vals[f["identifier"]], "__tile": None,
               "defUid": f["uid"], "realEditorValues": [{"id": "V_" + f["__type"], "params": [vals[f["identifier"]]]}]}
              for f in fields]
        ents.append({"__identifier": "Thing", "__grid": [o["x"] // T, o["y"] // T], "__pivot": [0, 0], "__tags": [],
                     "__tile": None, "__smartColor": "#BE4A2F", "iid": iid(), "width": 8, "height": 8,
                     "defUid": ent_def["uid"], "px": [o["x"], o["y"]], "fieldInstances": fi,
                     "__worldX": o["x"], "__worldY": o["y"]})
    ent_li = copy.deepcopy(li_tpl)
    ent_li.update({"__identifier": "Entities", "__type": "Entities", "__cWid": cols, "__cHei": rows + 1, "__gridSize": T,
                   "__opacity": 1, "__pxTotalOffsetX": 0, "__pxTotalOffsetY": 0, "__tilesetDefUid": None,
                   "__tilesetRelPath": None, "iid": iid(), "levelId": lvl["uid"], "layerDefUid": ent_layer["uid"],
                   "pxOffsetX": 0, "pxOffsetY": 0, "visible": True, "optionalRules": [], "intGridCsv": [],
                   "autoLayerTiles": [], "seed": 1, "overrideTilesetUid": None, "gridTiles": [], "entityInstances": ents})
    lvl.update({"identifier": "Arena", "iid": lvl_iid, "worldX": 0, "worldY": 0, "worldDepth": 0, "pxWid": W, "pxHei": H,
                "bgRelPath": None, "bgPos": None, "__bgPos": None, "fieldInstances": [], "__neighbours": [],
                "externalRelPath": None, "layerInstances": [ent_li, ground_li]})
    d.update({"iid": iid(), "worldLayout": "Free", "levels": [lvl], "worlds": [], "toc": [], "nextUid": uid[0] + 1,
              "externalLevels": False, "defaultGridSize": T})
    out = os.path.join(HERE, "arena.ldtk")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1)
    print(out, os.path.getsize(out), "bytes,", len(grid_tiles), "tiles,", len(ents), "entities")


if __name__ == "__main__":
    main()
