#!/usr/bin/env python3
"""R1 pass 122 census - the applier-cluster cross-reference sweep.

Bodies are read from the asm rows (current-tree labels == runtime
addresses; verified against build/g3_jp.gen.ld placements and the
pass-121 revalidation facts).  This script answers the reference-side
questions against the TRUE retail payloads (plain header+payload;
payload[0] == runtime 0x80020000):

  1. sanity: the banked instruction facts re-read from the payload;
  2. jal/j + 32-bit word-literal + lui+addiu/ori (both hi forms) reference
     censuses for the applier-cluster functions and the below-image
     state cells;
  3. the gp setup site (for the gp-relative cells the walk uses).

Print-only report; writes nothing.
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASE = 0x80020000
HDR = 0x800


def load(target):
    data = (REPO / "baselines" / f"{target}.bin").read_bytes()
    assert data[:8] == b"PS-X EXE", target
    return data[HDR:]


def sign16(x):
    return x - 0x10000 if x >= 0x8000 else x


def scan_jal_j(payload):
    """{target_runtime: [(site, kind)]} over the whole payload."""
    out = {}
    n = len(payload) // 4
    for i in range(n):
        w = struct.unpack_from("<I", payload, i * 4)[0]
        op = w >> 26
        if op == 2 or op == 3:
            tgt = ((BASE + i * 4 + 4) & 0xF0000000) | ((w & 0x3FFFFFF) << 2)
            out.setdefault(tgt, []).append((BASE + i * 4, "jal" if op == 3 else "j"))
    return out


def scan_word_literals(payload):
    """{value: [runtime_addr]} for aligned 32-bit words."""
    out = {}
    n = len(payload) // 4
    for i in range(n):
        w = struct.unpack_from("<I", payload, i * 4)[0]
        if w >= 0x80020000 and w < 0x80200000:
            out.setdefault(w, []).append(BASE + i * 4)
    return out


def scan_hi_lo(payload):
    """lui+addiu / lui+ori pairs (both hi forms) -> {target: [(site, form)]}.

    Form 'plain': lui hi(=v>>16) + addiu lo(=sign16(v&0xFFFF))  (lo<0x8000)
    Form 'hi1':   lui hi+1       + addiu lo-0x10000             (lo>=0x8000)
    Form 'ori':   lui hi         + ori   lo                     (unsigned low)
    The follower must be within 4 instructions of the lui and name the
    same destination register (compiler-schedule tolerant).
    """
    n = len(payload) // 4
    words = struct.unpack_from(f"<{n}I", payload, 0)
    out = {}
    MEMOPS = {0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x28, 0x29, 0x2A,
              0x2B, 0x2E, 0x31, 0x32, 0x39, 0x3A}
    for i in range(n):
        w = words[i]
        if (w >> 26) != 0xF:  # lui
            continue
        rt = (w >> 16) & 0x1F
        hi = w & 0xFFFF
        for j in range(i + 1, min(i + 5, n)):
            w2 = words[j]
            op = w2 >> 26
            rs = (w2 >> 21) & 0x1F
            rt2 = (w2 >> 16) & 0x1F
            imm = w2 & 0xFFFF
            if rs != rt:
                continue
            if op == 9:  # addiu
                cand = (hi << 16) + sign16(imm)
                if cand >= BASE:
                    out.setdefault(cand, []).append((BASE + i * 4, "addiu"))
            elif op == 0xD:  # ori
                cand = (hi << 16) + imm
                if cand >= BASE:
                    out.setdefault(cand, []).append((BASE + i * 4, "ori"))
            elif op in MEMOPS:
                # lui at,%hi(X) + lw/sw/lh/... %lo(X)(at) - the data-cell form;
                # the hi+1/negative-lo form is covered automatically because the
                # effective address is computed from the ACTUAL lui word
                cand = (hi << 16) + sign16(imm)
                if cand >= BASE:
                    out.setdefault(cand, []).append((BASE + i * 4, "mem"))
    return out


def report(label, sites, jit, lit, hil, addr, extra=""):
    hits_j = jit.get(addr, [])
    hits_l = lit.get(addr, [])
    hits_h = hil.get(addr, [])
    total = len(hits_j) + len(hits_l) + len(hits_h)
    print(f"\n== {label} @ 0x{addr:08X}{extra}: {total} refs "
          f"(jal/j {len(hits_j)}, word {len(hits_l)}, lui-pair {len(hits_h)})")
    for site, kind in hits_j:
        print(f"   {kind}  site 0x{site:08X}")
    for a in hits_l:
        print(f"   word @ 0x{a:08X}")
    for site, form in hits_h:
        print(f"   lui-{form} @ 0x{site:08X}")
    return total


OPNAMES = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu",
           0x28: "sb", 0x29: "sh", 0x2B: "sw"}


def classify_sites(payload, hil, addr):
    """For each lui-pair site at addr, name the follower op (read/write)."""
    out = []
    for site, form in hil.get(addr, []):
        i = (site - BASE) // 4
        w2 = struct.unpack_from("<I", payload, i * 4 + 4)[0]
        op = w2 >> 26
        out.append((site, OPNAMES.get(op, f"op{op:02X}")))
    return out


def enclosing_map():
    """[(label, filename)] sorted, across every asm/g3_jp row file."""
    import re
    out = []
    asm = REPO / "asm" / "g3_jp" / "nonmatchings"
    for f in sorted(asm.glob("*.s")):
        for m in re.findall(r"glabel func_([0-9A-F]+)", f.read_text()):
            out.append((int(m, 16), f.name))
    return sorted(out)


def bucket_preset(payload, jit, lit, hil, addr, emap):
    """Read/write classification + enclosing function for one cell."""
    cls = classify_sites(payload, hil, addr)
    print(f"\n== preset cell 0x{addr:08X}: {len(cls)} lui-pair sites")
    for site, op in cls:
        enc = None
        for lab, fname in emap:
            if lab <= site:
                enc = (lab, fname)
        where = f"func_{enc[0]:08X} ({enc[1]})" if enc else "(data row)"
        kind = "WRITE" if op in ("sb", "sh", "sw") else "read"
        print(f"   {op:4s} {kind:5s} site 0x{site:08X}  in {where}")


def main():
    targets = sys.argv[1:] or ["g3_jp"]
    for t in targets:
        payload = load(t)
        jit = scan_jal_j(payload)
        lit = scan_word_literals(payload)
        hil = scan_hi_lo(payload)
        print(f"\n########## {t}: payload 0x{len(payload):X} bytes, "
              f"image end 0x{BASE + len(payload):08X} ##########")

        # --- sanity (banked pass-121 facts) ---
        def word(addr):
            off = addr - BASE
            return struct.unpack_from("<I", payload, off)[0]
        checks = [
            ("func_80027B04 head", 0x80027B04, 0x2408FFFF),
            ("setter head", 0x80025AD8, 0x27BDFFE8),
        ]
        ok = all(word(a) == e for _, a, e in checks)
        for nm, a, e in checks:
            got = word(a)
            print(f"sanity {nm} @ 0x{a:08X}: 0x{got:08X} "
                  f"{'OK' if got == e else 'MISMATCH expect 0x%08X' % e}")
        if not ok:
            print("SANITY FAILED - aborting census for this target")
            continue

        # --- gp setup ---
        n = len(payload) // 4
        gpsites = []
        for i in range(n - 1):
            w = struct.unpack_from("<I", payload, i * 4)[0]
            if (w >> 16) != 0x3C1C:
                continue
            w2 = struct.unpack_from("<I", payload, i * 4 + 4)[0]
            if (w2 >> 16) == 0x279C:
                gpsites.append((BASE + i * 4, ((w & 0xFFFF) << 16) + sign16(w2 & 0xFFFF)))
        for site, gp in gpsites:
            print(f"gp setup: site 0x{site:08X} -> gp 0x{gp:08X}")
        gp = gpsites[0][1] if gpsites else None

        # --- the applier cluster + neighbors ---
        funcs = [
            ("func_80026A80 initializer", 0x80026A80),
            ("func_80026A0C gp+0x8C getter", 0x80026A0C),
            ("func_80026A18 gp+0x8C zeroer", 0x80026A18),
            ("func_80026A24 mask-clear", 0x80026A24),
            ("func_80026A3C mask-clear loop frag", 0x80026A3C),
            ("func_80026D6C pad-check", 0x80026D6C),
            ("func_80027A60 bounds setter", 0x80027A60),
            ("func_80027B04 step-row applier", 0x80027B04),
            ("func_80027B8C scaled-pair publisher", 0x80027B8C),
            ("func_80027C28 pair reset", 0x80027C28),
            ("func_80027C78 selector applier", 0x80027C78),
            ("func_80027D84 rec+0x38 applier", 0x80027D84),
            ("func_80027DC4 rec+0x1A applier", 0x80027DC4),
            ("func_80027E04 rec+0x22 applier", 0x80027E04),
            ("func_80027E3C frag head", 0x80027E3C),
            ("func_80027E44 rec+0x24 getter", 0x80027E44),
            ("func_80027E80 rec+0x20 applier", 0x80027E80),
            ("func_80027EC0 cfg applier A", 0x80027EC0),
            ("func_80027FB0 cfg applier B", 0x80027FB0),
            ("func_80028144 range applier", 0x80028144),
            ("func_800276B8 dispatcher entry", 0x800276B8),
            ("func_800279CC", 0x800279CC),
            ("func_800715BC", 0x800715BC),
            ("func_80071684", 0x80071684),
            ("func_8002FFB8 (movie chain)", 0x8002FFB8),
        ]
        tot = {}
        for nm, a in funcs:
            tot[nm] = report(nm, None, jit, lit, hil, a)

        # --- below-image state cells ---
        cells = [
            ("D_800ABAFC", 0x800ABAFC), ("D_800ABB04", 0x800ABB04),
            ("D_800ABB0C", 0x800ABB0C), ("D_800ABB14", 0x800ABB14),
            ("D_800ABB1C", 0x800ABB1C), ("D_800ABB24", 0x800ABB24),
            ("D_800ABB2C", 0x800ABB2C), ("D_800ABB34", 0x800ABB34),
            ("D_800ABB3C", 0x800ABB3C), ("D_800ABB44", 0x800ABB44),
            ("D_800ABB4C gate", 0x800ABB4C),
            ("D_800ABADC corner", 0x800ABADC), ("D_800ABAE4", 0x800ABAE4),
            ("D_800ABF9C preset", 0x800ABF9C), ("D_800ABFFC preset", 0x800ABFFC),
            ("D_800ABE34 preset", 0x800ABE34),
            ("D_800CFF14", 0x800CFF14), ("D_800CFF24", 0x800CFF24),
            ("D_800CFF32 LUT A", 0x800CFF32), ("D_800CFF4A LUT B", 0x800CFF4A),
            ("D_800CFE24 rewind acc", 0x800CFE24), ("D_800CFE28 live mask", 0x800CFE28),
            ("D_800CFE90", 0x800CFE90), ("D_800CFE94 portbuf", 0x800CFE94),
            ("D_800CFEBC portbuf", 0x800CFEBC), ("D_800CFEE4", 0x800CFEE4),
            ("D_800CFEE8", 0x800CFEE8), ("D_800CFEF0", 0x800CFEF0),
            ("D_800CFEF4", 0x800CFEF4), ("D_800CFEF8", 0x800CFEF8),
        ]
        for nm, a in cells:
            tot[nm] = report(nm, None, jit, lit, hil, a)

        # --- gp-relative cells ---
        if gp:
            for off in (0x10, 0x18, 0x88, 0x8C, 0x90, 0x94):
                report(f"gp+0x{off:02X}", None, jit, lit, hil, gp + off)

        # --- record table cells (D_80165200 stride family) ---
        rec = 0x80165200
        for off in (0x00, 0x02, 0x04, 0x06, 0x08, 0x0E, 0x14, 0x1A, 0x1C,
                    0x1E, 0x20, 0x22, 0x24, 0x26, 0x38, 0x3C, 0x42):
            report(f"D_801652{off:02X}", None, jit, lit, hil, rec + off)

        # --- preset cells: read/write + enclosing bucket (g3_jp only) ---
        if t == "g3_jp":
            emap = enclosing_map()
            for nm, a in (("D_800ABF9C", 0x800ABF9C), ("D_800ABFFC", 0x800ABFFC),
                          ("D_800ABE34", 0x800ABE34)):
                bucket_preset(payload, jit, lit, hil, a, emap)


if __name__ == "__main__":
    main()
