#!/usr/bin/env python3
"""Repack cleaned strips into copies of the staging pack/data JS files.
Mapping key<->state is rebuilt by byte-identity between extract/<group>/
named/*.webp and the k*.webp files of the same group.
Verification: (a) each replaced payload decodes byte-identical to the
cleaned webp; (b) swapping the new payloads back to the originals restores
the staging file byte-for-byte (nothing else changed).
Output: repacked/ (same filenames as staging).
"""
import base64
import hashlib
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
STAGING = os.path.join(ROOT, "staging-videotest")
EXTRACT = os.path.join(BASE, "alpha-clean", "extract")
CLEANED = os.path.join(BASE, "alpha-clean", "cleaned")
OUT = os.path.join(BASE, "repacked")
os.makedirs(OUT, exist_ok=True)

JOBS = {  # group -> (pack filename, [states])
    "archer_male": ("pack-hero_archer_male.js", ["attack", "attack_side", "run", "run_back", "run_right", "run_side", "skill1", "skill1_side", "skill2", "skill2_side", "skill3_side"]),
    "archer_female": ("pack-hero_archer_female.js", ["run", "run_back", "run_left", "run_right", "run_side", "skill1", "skill1_side", "skill2", "skill2_side", "skill3", "skill4"]),
    "mage_female": ("pack-hero_mage_female.js", ["run", "run_back", "run_left", "run_right", "run_side"]),
    "mage_male": ("pack-hero_mage_male.js", ["run_back", "run_left"]),
    "mon_goblin": ("pack-mon_goblin.js", ["move", "attack", "hurt"]),
}
BOOT = [("assets-data-2.js", "k70"), ("assets-data-2.js", "k78"), ("assets-data-2.js", "k62"), ("assets-data-1.js", "k46")]

def h(b):
    return hashlib.md5(b).hexdigest()

def keymap(group):
    d = os.path.join(EXTRACT, group)
    by_hash = {}
    for f in os.listdir(d):
        if re.fullmatch(r"k\d+\.webp", f):
            by_hash[h(open(os.path.join(d, f), "rb").read())] = f[:-5]
    m = {}
    nd = os.path.join(d, "named")
    for f in os.listdir(nd):
        if f.endswith(".webp"):
            state = f[:-5].split("__", 1)[1]
            m[state] = by_hash[h(open(os.path.join(nd, f), "rb").read())]
    return m

def replace_payload(text, key, new_b64):
    pat = re.compile(r'(__A\.' + key + r'="data:image/webp;base64,)([A-Za-z0-9+/=]+)(")')
    m = pat.search(text)
    if not m:
        raise SystemExit(f"KEY NOT FOUND: {key}")
    return text[:m.start(2)] + new_b64 + text[m.end(2):], m.group(2)

def main():
    touched = {}
    for group, (packfile, states) in JOBS.items():
        km = keymap(group)
        path = os.path.join(STAGING, packfile)
        text = open(path, encoding="utf-8").read()
        orig = text
        swaps = []
        done_keys = {}
        for st in states:
            key = km[st]
            cfile = [f for f in os.listdir(os.path.join(CLEANED, group)) if f.endswith(f"__{st}.webp")][0]
            raw = open(os.path.join(CLEANED, group, cfile), "rb").read()
            if key in done_keys:  # run_right/run_side share one strip key
                assert done_keys[key] == raw, f"shared key {key} cleaned outputs differ"
                print(f"{packfile} {key} ({st}): shared key, already replaced")
                continue
            done_keys[key] = raw
            text, old = replace_payload(text, key, base64.b64encode(raw).decode())
            swaps.append((key, old, raw))
            print(f"{packfile} {key} ({st}): {len(old)} -> {len(raw)}B")
        # verify (a): payloads decode to cleaned bytes
        for key, old, raw in swaps:
            m = re.search(r'__A\.' + key + r'="data:image/webp;base64,([A-Za-z0-9+/=]+)"', text)
            assert base64.b64decode(m.group(1)) == raw, f"decode mismatch {key}"
        # verify (b): restore
        back = text
        for key, old, raw in swaps:
            back, _ = replace_payload(back, key, old)
        assert back == orig, f"RESTORE MISMATCH {packfile}"
        open(os.path.join(OUT, packfile), "w", encoding="utf-8").write(text)
        touched[packfile] = len(swaps)
    byfile = {}
    for fname, key in BOOT:
        byfile.setdefault(fname, []).append(key)
    for fname, keys in byfile.items():
        path = os.path.join(STAGING, fname)
        text = open(path, encoding="utf-8").read()
        orig = text
        swaps = []
        for key in keys:
            dname = "data-2" if fname == "assets-data-2.js" else "data-1"
            raw = open(os.path.join(CLEANED, "boot", f"{dname}_{key}.webp"), "rb").read()
            text, old = replace_payload(text, key, base64.b64encode(raw).decode())
            swaps.append((key, old, raw))
            print(f"{fname} {key} (idle): -> {len(raw)}B")
        for key, old, raw in swaps:
            m = re.search(r'__A\.' + key + r'="data:image/webp;base64,([A-Za-z0-9+/=]+)"', text)
            assert base64.b64decode(m.group(1)) == raw
        back = text
        for key, old, raw in swaps:
            back, _ = replace_payload(back, key, old)
        assert back == orig, f"RESTORE MISMATCH {fname}"
        open(os.path.join(OUT, fname), "w", encoding="utf-8").write(text)
        touched[fname] = len(swaps)
    print("REPACKED:", touched)

if __name__ == "__main__":
    main()
