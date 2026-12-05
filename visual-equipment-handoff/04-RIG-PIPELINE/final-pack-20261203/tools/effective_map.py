#!/usr/bin/env python3
"""Build the EFFECTIVE strip map: for each hero/state, the image actually
used = pack assignment if the hero pack overrides it, else the boot
assets-data key from index partsAnim. Prints states whose image file has
not been covered by the pack named-extract, with the file to scan.
"""
import os
import re
import sys

GAME = os.path.expanduser("~/workspace/game-danh-quai-fantasy")
STAGING = os.path.join(GAME, "staging-videotest")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACT = os.path.join(BASE, "alpha-clean", "extract")
DATA_EXTRACT = os.path.join(BASE, "alpha-clean", "data-extract")

index = open(os.path.join(STAGING, "index.html"), encoding="utf-8").read()
# partsAnim block in index: hero -> state -> __A key
pa = re.findall(r"'(swordsman|mage|archer)-(male|female)': \{(.*?)\n    \},", index, re.S)
boot = {}
for cls, gen, body in pa:
    hero = f"{cls}-{gen}"
    for m in re.finditer(r"(\w+): \{ src: __A\.(k\d+)", body):
        boot[(hero, m.group(1))] = m.group(2)

pack_assign = {}
for pack in os.listdir(STAGING):
    if not pack.startswith("pack-hero_"):
        continue
    text = open(os.path.join(STAGING, pack), encoding="utf-8").read()
    for m in re.finditer(r'ASSETS\.partsAnim\["([^"]+)"\]\.(\w+)\.src=__A\.(k\d+)', text):
        pack_assign[(m.group(1), m.group(2))] = (pack, m.group(3))

print("hero/state bootKey packKey effectiveFile")
for (hero, state), bk in sorted(boot.items()):
    pk = pack_assign.get((hero, state))
    if pk:
        packfile, key = pk
        folder = packfile[len("pack-"):-len(".js")].replace("hero_", "")
        f = os.path.join(EXTRACT, folder, key + ".webp")
        print(f"{hero}/{state} {bk} {key} PACK {f} exists={os.path.exists(f)}")
    else:
        # find in data extracts
        found = None
        for d in sorted(os.listdir(DATA_EXTRACT)):
            cand = os.path.join(DATA_EXTRACT, d, bk + ".webp")
            if os.path.exists(cand):
                found = cand
                break
        print(f"{hero}/{state} {bk} - BOOT {found}")
