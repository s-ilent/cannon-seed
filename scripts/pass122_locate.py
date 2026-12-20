#!/usr/bin/env python3
"""Locate the revision-local driver twins (initializer, rewind re-init,
movie chain) in the other seven modules by instruction-shape search.

The leaf appliers sit at the getter delta in every module; the drivers do
not - their placement shifted between revisions.  Search every word offset
for the jp body's opcode/fnct/register shape (immediates masked) and
report the best match and its diff count.
"""

import struct
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASE = 0x80020000
HDR = 0x800

DRIVERS = [
    ("initializer func_80026A80", 0x80026A80, 0x2E8, 12),
    ("rewind re-init func_80026718 (mid anchor)", 0x800267E4, 0x64, 12),
    ("mask-clear func_80026A24", 0x80026A24, 0x5C, 12),
    ("mask-clear loop func_80026A3C", 0x80026A3C, 0x44, 12),
    ("movie chain func_8002FFB8", 0x8002FFB8, 0x40, 8),
    ("pad-check func_80026D6C", 0x80026D6C, 0x184, 8),
]
TARGETS = ["g3_eu", "g3org_jp", "g3org_eu", "mainmenu_jp", "mainmenu_eu",
           "sces_00269", "slps_00270"]


def load(target):
    data = (REPO / "baselines" / f"{target}.bin").read_bytes()
    return data[HDR:]


def shapes(payload):
    n = len(payload) // 4
    words = struct.unpack_from(f"<{n}I", payload, 0)
    return [((w >> 26, (w >> 21) & 0x1F, (w >> 16) & 0x1F, (w >> 6) & 0x3F,
              (w >> 11) & 0x1F, (w >> 21) & 0x1F), w) for w in words]


def main():
    jp = load("g3_jp")
    jpw = shapes(jp)
    for name, addr, size, anchor in DRIVERS:
        off = (addr - BASE) // 4
        span = size // 4
        sig = [w for w, _ in jpw[off:off + span]]
        sig12 = sig[:anchor]
        print(f"\n== {name}: jp 0x{addr:08X}, {span} words, anchor {anchor}; "
              f"head raw 0x{jpw[off][1]:08X}")
        for target in TARGETS:
            pw = shapes(load(target))
            n = len(pw)
            best = None
            for i in range(n - span):
                if [w for w, _ in pw[i:i + anchor]] != sig12:
                    continue
                bad = sum(1 for j in range(span)
                          if pw[i + j][0] != sig[j])
                if best is None or bad < best[1]:
                    best = (i, bad)
            if best:
                i, bad = best
                twin = BASE + i * 4
                verdict = "SHAPE-IDENTICAL" if bad == 0 else f"{bad}/{span} diffs"
                print(f"   {target:12s} best 0x{twin:08X}  {verdict}"
                      f"  head raw 0x{pw[i][1]:08X}")
            else:
                print(f"   {target:12s} NO 12-word anchor match")


if __name__ == "__main__":
    main()
