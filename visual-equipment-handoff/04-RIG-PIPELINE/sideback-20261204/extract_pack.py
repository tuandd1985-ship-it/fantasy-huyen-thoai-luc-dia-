#!/usr/bin/env python3
"""Extract __A.kXX webp strips from a hero pack JS into PNGs + report sizes."""
import re, sys, base64, os, json
from PIL import Image
from io import BytesIO

pack_path, outdir, keys = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
os.makedirs(outdir, exist_ok=True)
src = open(pack_path).read()
entries = dict(re.findall(r'__A\.(k\d+)\s*=\s*"(data:image/webp;base64,[^"]+)"', src))
report = {}
for k in keys:
    if k not in entries:
        report[k] = "MISSING"
        continue
    raw = base64.b64decode(entries[k].split(",", 1)[1])
    im = Image.open(BytesIO(raw))
    p = os.path.join(outdir, f"{k}.png")
    im.save(p)
    report[k] = {"size": im.size, "cells768": im.size[0] // 768, "bytes": len(raw), "path": p}
print(json.dumps(report, indent=1))
