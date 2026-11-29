import json
import struct
import sys

fn = sys.argv[1]
b = open(fn, "rb").read()
jl, jt = struct.unpack("<II", b[12:20])
j = json.loads(b[20 : 20 + jl])
rest = b[20 + jl :]
for m in j["materials"]:
    m.setdefault("extensions", {})["KHR_materials_unlit"] = {}
j["extensionsUsed"] = sorted(set(j.get("extensionsUsed", []) + ["KHR_materials_unlit"]))
js = json.dumps(j, separators=(",", ":")).encode()
js += b" " * ((4 - len(js) % 4) % 4)
open(fn, "wb").write(
    b"glTF"
    + struct.pack("<II", 2, 20 + len(js) + len(rest))
    + struct.pack("<II", len(js), 0x4E4F534A)
    + js
    + rest
)
