#!/usr/bin/env python3
"""Extract __A.kNN data-URI images from a game pack/assets-data JS file.

Usage: extract_pack.py <file.js> <outdir> [--map]
--map: also resolve ASSETS.partsAnim["hero"].state.src=__A.kNN assignments
       and copy those images to <outdir>/named/<hero>__<state>.<ext>
"""
import base64
import os
import re
import sys

def main():
    src, outdir = sys.argv[1], sys.argv[2]
    do_map = "--map" in sys.argv
    os.makedirs(outdir, exist_ok=True)
    text = open(src, encoding="utf-8").read()
    pat = re.compile(r'__A\.(k\d+)="(data:image/(webp|png|jpeg);base64,([A-Za-z0-9+/=]+))"')
    found = {}
    for m in pat.finditer(text):
        key, _uri, ext, b64 = m.group(1), m.group(2), m.group(3), m.group(4)
        ext = "jpg" if ext == "jpeg" else ext
        path = os.path.join(outdir, f"{key}.{ext}")
        with open(path, "wb") as fh:
            fh.write(base64.b64decode(b64))
        found[key] = path
    print(f"{os.path.basename(src)}: {len(found)} images -> {outdir}")
    if do_map:
        named = os.path.join(outdir, "named")
        os.makedirs(named, exist_ok=True)
        pat2 = re.compile(r'ASSETS\.partsAnim\["([^"]+)"\]\.(\w+)\.src=__A\.(k\d+)')
        pat3 = re.compile(r'ASSETS\.monAnim\.(\w+)\.(\w+)\.src=__A\.(k\d+)')
        pairs = [(m.group(1), m.group(2), m.group(3)) for m in pat2.finditer(text)]
        pairs += [(m.group(1), m.group(2), m.group(3)) for m in pat3.finditer(text)]
        n = 0
        for hero, state, key in pairs:
            if key in found:
                ext = os.path.splitext(found[key])[1]
                dst = os.path.join(named, f"{hero}__{state}{ext}")
                with open(found[key], "rb") as fsrc, open(dst, "wb") as fdst:
                    fdst.write(fsrc.read())
                n += 1
        print(f"  named strips: {n}")

if __name__ == "__main__":
    main()
