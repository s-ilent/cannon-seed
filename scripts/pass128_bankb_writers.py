#!/usr/bin/env python3
"""R1 pass 128 census - bank B's writer census (pass 125's open (c)).

Who composes addresses in the bank-B span [0x800105EC, 0x80010B28) across
all eight payloads, are those sites stores or loads, and is every site
behind the D_80010000 bank-select flag gate?  Verdict on bank B's retail
content: seeded / written / read, or never touched.

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from pass122_appliers import (  # noqa: E402
    BASE, HDR, load, sign16,
)

MODS = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
        "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]

# bank B proper + its extended edge cells (pass 113's 0x800105EC/EE (A)
# and 0x80010B24/26 (B) - the census span covers both banks' edges)
BB_LO = 0x800105EC
BB_HI = 0x80010B28          # exclusive (the 0x80010B28 array is phase C)
BANK_A = 0x800100B8
FLAG = 0x80010000

LOAD_OPS = {0x20, 0x21, 0x22, 0x23, 0x24, 0x25}
STORE_OPS = {0x28, 0x29, 0x2A}


def word(payload, va):
    i = (va - BASE) // 4
    return struct.unpack_from("<I", payload, i * 4)[0]


def compositions(payload, lo, hi):
    """lui + addiu/ori pairs -> {target: [(site, form, reg)]}."""
    n = len(payload) // 4
    out = {}
    for i in range(n):
        w = struct.unpack_from("<I", payload, i * 4)[0]
        if w >> 26 != 0xF:
            continue
        hi16 = w & 0xFFFF
        rt = (w >> 16) & 31
        for j in range(i + 1, min(i + 5, n)):
            y = struct.unpack_from("<I", payload, j * 4)[0]
            if ((y >> 16) & 31) != rt:
                continue
            op, imm = y >> 26, y & 0xFFFF
            if op == 9:
                tgt = ((hi16 << 16) + sign16(imm)) & 0xFFFFFFFF
                form = "addiu"
            elif op == 0xD:
                tgt = ((hi16 << 16) + imm) & 0xFFFFFFFF
                form = "ori"
            else:
                continue
            if lo <= tgt < hi or tgt == BANK_A or tgt == FLAG:
                out.setdefault(tgt, []).append((BASE + i * 4, form, rt))
            break
    return out


def uses(payload, site, reg):
    """Memops with base reg in [site+4, site+32): (va, op, kind)."""
    out = []
    i0 = (site - BASE) // 4
    for k in range(1, 8):
        w = struct.unpack_from("<I", payload, (i0 + k) * 4)[0]
        op = w >> 26
        if (w >> 21) & 31 == reg and (op in LOAD_OPS or op in STORE_OPS):
            kind = "store" if op in STORE_OPS else "load"
            out.append((BASE + (i0 + k) * 4, op, kind,
                        sign16(w & 0xFFFF), (w >> 16) & 31))
    return out


def flag_gate(payload, site):
    """Is there an lh of D_80010000 + conditional within 12 instrs back?

    Also recognizes the FUSED compose shape: lui(site) + bnez(site+4) +
    delay-slot ori(site+8) — the bank-B compose riding the bnez's delay
    slot with the fall-through re-ori to bank A (verified g3_jp
    0x80025EA0: lui v1 / bnez -> bank-B arm / ori v1, 0x5F0 (delay) /
    lui v1 / ori v1, 0xB8)."""
    w0 = word(payload, site)
    w1 = word(payload, site + 4)
    if w0 >> 26 == 0xF and w1 >> 26 == 5:
        return True          # fused delay-slot compose
    i0 = (site - BASE) // 4
    for k in range(1, 13):
        if i0 - k < 0:
            break
        w = struct.unpack_from("<I", payload, (i0 - k) * 4)[0]
        # lh rt, off(base): op 0x21; the flag compose = lui 0x8001 + lh 0
        if w >> 26 == 0x21:
            # walk back further for the lui 0x8001 naming the same base
            rs = (w >> 21) & 31
            off = sign16(w & 0xFFFF)
            if off != 0:
                continue
            for m in range(k + 1, k + 6):
                if i0 - m < 0:
                    break
                u = struct.unpack_from("<I", payload, (i0 - m) * 4)[0]
                if u >> 26 == 0xF and ((u >> 16) & 31) == rs and \
                        (u & 0xFFFF) == 0x8001:
                    # now the conditional between lh and site
                    for c in range(1, k):
                        x = struct.unpack_from("<I", payload,
                                               (i0 - k + c) * 4)[0]
                        if x >> 26 in (4, 5, 6, 7, 1):
                            return True
                    return False
    return False


def main():
    print("=== 1. per-module composition census over the bank-B span ===")
    print(f"    span [0x{BB_LO:08X}, 0x{BB_HI:08X}) + bank A 0x{BANK_A:08X} "
          f"+ flag 0x{FLAG:08X} for contrast")
    for m in MODS:
        p = load(m)
        comp = compositions(p, BB_LO, BB_HI)
        rows = []
        for tgt, sites in sorted(comp.items()):
            for s, form, reg in sites:
                us = uses(p, s, reg)
                ustr = " ".join(
                    f"{'st' if k == 'store' else 'ld'} r{rd}{o:+d}@0x{a:08X}"
                    for a, op, k, o, rd in us) or "(no memop in 8)"
                gate = flag_gate(p, s)
                rows.append((tgt, s, form, ustr, gate))
        print(f"  {m:12s} composition sites: {len(rows)}")
        for tgt, s, form, ustr, gate in rows:
            print(f"    -> 0x{tgt:08X} via {form} @0x{s:08X} "
                  f"{'[FLAG-GATED]' if gate else '[no gate seen]'} {ustr}")

    print("\n=== 2. the flag-gated entry arms (the bank-B compose sites) ===")
    p = load("g3_jp")
    comp = compositions(p, BB_LO, BB_HI)
    frags = []
    for tgt, sites in comp.items():
        for s, form, reg in sites:
            frags.append((s, tgt, form))
    frags.sort()
    print("  g3_jp bank-B compose sites in address order:")
    prev = None
    for s, tgt, form in frags:
        nxt = word(p, s + 4)
        gloss = ""
        if nxt >> 26 == 2:
            t = ((s + 8) & 0xF0000000) | ((nxt & 0x3FFFFFF) << 2)
            gloss = f"then j 0x{t:08X} (the common handler)"
        print(f"    0x{s:08X} {form} -> 0x{tgt:08X} {gloss}")
        if prev and s - prev == 4:
            print("      (adjacent pair)")
        prev = s

    print("\n=== 2b. the bare ori 0x5F0 fragments (the lui-pair census's")
    print("    blind spot: bank-B composed off the pre-loaded register) ===")
    for m in MODS:
        p = load(m)
        hits = []
        for i in range(len(p) // 4):
            w = struct.unpack_from("<I", p, i * 4)[0]
            if w >> 26 == 0xD and (w & 0xFFFF) == 0x05F0:
                hits.append(BASE + i * 4)
        nxt = []
        for h in hits:
            i = (h - BASE) // 4
            w_m1 = struct.unpack_from("<I", p, (i - 1) * 4)[0]
            w_m2 = struct.unpack_from("<I", p, (i - 2) * 4)[0]
            if w_m2 >> 26 == 0xF and w_m1 >> 26 == 5:
                tag = "(fused delay-slot ori: lui-8 + bnez-4)"
            elif w_m1 >> 26 == 0xF:
                tag = "(branch-target fragment, own lui-pair)"
            else:
                tag = "(branch-target stub, pre-loaded register)"
            nxt.append(f"0x{h:08X} {tag}")
        print(f"  {m:12s} ori-0x5F0 sites: {len(hits)}  " + "  ".join(nxt))
    print("  (6 per module = one bank-B compose per family entry: two")
    print("   branch-target stubs on the pre-loaded register, three")
    print("   branch-target fragments with their own lui-pair, one fused")
    print("   delay-slot ori; all behind the flag select)")

    print("\n=== 3. verdict (bank B's retail content) ===")
    print("  - the ONLY compositions of bank-B-span addresses in any")
    print("    module are the gameinfo family's six bank-B entry arms")
    print("    (lui-pair sites + the bare ori fragments, all behind")
    print("    `lh D_80010000` gates); no extended-cell lui-pairs exist")
    print("    (the id-12 fixed read rides the flag-read lui as lh 0x5EE)")
    print("  - the flag D_80010000's sole writer is the initializer's zero")
    print("    store (pass 124's byte-fact) -> the bnez arms never execute")
    print("  => bank B is never seeded, never written, never read in")
    print("    retail: its content is undefined below-image scratch.")
    print("    Pass 125's open (c) closes dead-consistent with the")
    print("    permanent-zero flag verdict.")


if __name__ == "__main__":
    main()
    sys.exit(0)
