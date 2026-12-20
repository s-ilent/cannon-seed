#!/usr/bin/env python3
"""Pull .s instruction windows around pass-123 census sites.

Usage: python3 scripts/pass123_windows.py
Print-only; the site list is baked in below.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

SITES = {
    "asm/g3_jp/nonmatchings/func_80022AFC.s": [
        0x80026D10, 0x80026F5C, 0x80026FE0, 0x80027024, 0x8002712C,
        0x80027154, 0x80027180, 0x800271A4, 0x80027210, 0x80027280,
        0x800273E4, 0x80027424, 0x800274B8, 0x80027580, 0x80027710,
        0x80027734, 0x80027758, 0x80027768, 0x80027864, 0x800278A8,
        0x800279E0, 0x800279F8, 0x80023B10, 0x8002684C,
    ],
    "asm/g3_jp/nonmatchings/func_80027B04.s": [
        0x80027CB0,
    ],
    "asm/g3_jp/nonmatchings/func_800280A4.s": [
        0x800283F0, 0x80028468, 0x800284E0, 0x800285B8, 0x80028A50,
        0x80028A7C, 0x80028B28, 0x80028B4C, 0x800292F0, 0x80029474,
        0x80029484, 0x800294E8, 0x80029520, 0x8002955C, 0x80029870,
        0x80029930, 0x80029A48, 0x80029BA4, 0x80029BB4, 0x80029BD8,
    ],
}

BEFORE = 6
AFTER = 6


def windows(path, sites):
    text = path.read_text()
    lines = text.splitlines()
    # line index by runtime address
    addr2line = {}
    pat = re.compile(r"/\* [0-9A-Fa-f]+ ([0-9A-Fa-f]{8}) [0-9A-Fa-f]{8} \*/")
    for i, ln in enumerate(lines):
        m = pat.search(ln)
        if m:
            addr2line[int(m.group(1), 16)] = i
    for site in sites:
        i = addr2line.get(site)
        if i is None:
            print(f"--- {path.name} 0x{site:08X}: NOT FOUND")
            continue
        lo = max(0, i - BEFORE)
        hi = min(len(lines), i + AFTER + 1)
        print(f"--- {path.name} @ 0x{site:08X} (lines {lo+1}-{hi})")
        for j in range(lo, hi):
            mark = ">>" if j == i else "  "
            print(f" {mark} {lines[j]}")
        print()


def main():
    for rel, sites in SITES.items():
        windows(REPO / rel, sites)


if __name__ == "__main__":
    main()
