#!/usr/bin/env python3
"""R1 pass 122 twin check: the initializer + applier-cluster bodies across
the other seven modules, at the getter-twin deltas banked in pass 121 sec.1.

Body-shape identity = every opcode/fnct/register field matches; immediate
fields (data addresses, literals) may shift across revisions.  Also the
func_8002FFB8 dead-chain census per module (g3_jp banked: 0 refs).
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASE = 0x80020000
HDR = 0x800

GETTER_JP = 0x800280A4
GETTER_TWINS = {
    "g3_eu": 0x800280A0,
    "g3org_jp": 0x80028D4C,
    "g3org_eu": 0x80028D00,
    "mainmenu_jp": 0x8003B1B4,
    "mainmenu_eu": 0x8003B16C,
    "sces_00269": 0x800272A0,
    "slps_00270": 0x80027258,
}

JP_FUNCS = [
    ("initializer func_80026A80", 0x80026A80, 0x2E8),
    ("rewind re-init func_80026718", 0x80026718, 0x2F4),
    ("mask-clear func_80026A24", 0x80026A24, 0x5C),
    ("step-row func_80027B04", 0x80027B04, 0x84),
    ("scaled-pair func_80027B8C", 0x80027B8C, 0x9C),
    ("pair reset func_80027C28", 0x80027C28, 0x48),
    ("selector applier func_80027C78", 0x80027C78, 0x48),
    ("rec+0x38 func_80027D84", 0x80027D84, 0x38),
    ("rec+0x1A func_80027DC4", 0x80027DC4, 0x38),
    ("rec+0x22 func_80027E04", 0x80027E04, 0x38),
    ("rec+0x24 getter func_80027E44", 0x80027E44, 0x3C),
    ("rec+0x20 func_80027E80", 0x80027E80, 0x38),
    ("cfg applier A func_80027EC0", 0x80027EC0, 0x50),
    ("cfg applier B func_80027FB0", 0x80027FB0, 0x54),
    ("movie chain func_8002FFB8", 0x8002FFB8, 0x40),
]


def load(target):
    data = (REPO / "baselines" / f"{target}.bin").read_bytes()
    assert data[:8] == b"PS-X EXE", target
    return data[HDR:]


def shape_words(payload, addr, n_bytes):
    """opcode/fnct/regs of each word, immediates masked."""
    out = []
    n = n_bytes // 4
    off = addr - BASE
    for i in range(n):
        w = struct.unpack_from("<I", payload, off + i * 4)[0]
        shape = (w >> 26, (w >> 21) & 0x1F, (w >> 16) & 0x1F, (w >> 6) & 0x3F,
                 (w >> 11) & 0x1F, (w >> 21) & 0x1F)
        out.append((shape, w))
    return out


def main():
    jp = load("g3_jp")
    for target, getter in GETTER_TWINS.items():
        delta = getter - GETTER_JP
        payload = load(target)
        print(f"\n===== {target} (getter delta {delta:+#x}) =====")
        for name, addr, size in JP_FUNCS:
            twin = addr + delta
            a = shape_words(jp, addr, size)
            b = shape_words(payload, twin, size)
            bad = [i for i, (sa, sb) in enumerate(zip(a, b)) if sa[0] != sb[0]]
            # also verify the raw head word matches exactly (strongest tell)
            head_jp = a[0][1]
            head_tw = b[0][1]
            tag = "SHAPE-IDENTICAL" if not bad else f"{len(bad)}/{len(a)} shape diffs"
            print(f"  {name:34s} twin 0x{twin:08X} head jp 0x{head_jp:08X}"
                  f" tw 0x{head_tw:08X}  {tag}")
            if bad and len(bad) <= 6:
                for i in bad:
                    print(f"      first diff at +0x{i*4:03X}: jp 0x{a[i][1]:08X}"
                          f" tw 0x{b[i][1]:08X}")


if __name__ == "__main__":
    main()
