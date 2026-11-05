import json, sys
import jsonschema
schema = json.load(open(sys.argv[1], encoding="utf-8"))
print("schema", schema.get("$schema"), "LDtk", schema.get("version"))
cls = jsonschema.validators.validator_for(schema)
for f in sys.argv[2:]:
    doc = json.load(open(f, encoding="utf-8"))
    errs = sorted(cls(schema).iter_errors(doc), key=lambda e: list(e.absolute_path))
    print(f.split("/")[-1], "errors:", len(errs))
    for e in errs[:8]:
        print("   ", "/".join(map(str, e.absolute_path))[:90], "->", e.message[:120])
