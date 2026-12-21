#!/usr/bin/env python3
"""R1 pass 126 census - the cross-module dead-census for the pad lane.

Closes pass 123's remaining open (4): func_800298E4 (the mouse-test),
func_80029914 (the type-mask held-test) and func_80028B24 (the AB304
clamp quotient tail) are unreferenced / branch-reached twins in g3_jp —
this pass finds their per-module twins and censuses refs INTO them in
ALL EIGHT modules, plus the D_800AB30C permanent-zero proof for the
other seven (AB30C = module_gp + 0xA0, the g3_jp pass-123 derivation).

Print-only report; writes nothing.  Exits 0 always.
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from pass122_appliers import (  # noqa: E402
    BASE, HDR, load, sign16, scan_jal_j, scan_hi_lo,
)
from pass123_walkcells import gp_sites, enclosing_map, where  # noqa: E402

MODS = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
        "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]

# g3_jp reference windows (extent = to the next carved label)
WIN_298E4 = (0x800298E4, 0x80029914)      # 0x30 B mouse-test
WIN_29914 = (0x80029914, 0x80029954)      # 0x40 B type-mask held-test
WIN_28B   = (0x80028B08, 0x80028B38)      # 0x30 B scaled arm + clamp tail
CLAMP_DELTA = 0x80028B24 - 0x80028B08     # +0x1C inside the 28B window

MEMOPS = {0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x28, 0x29, 0x2A,
          0x2B, 0x2E, 0x31, 0x32, 0x39, 0x3A}
OPNAMES = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu",
           0x28: "sb", 0x29: "sh", 0x2A: "swl", 0x2B: "sw", 0x2E: "swr"}


def find_window(payload, lo, hi):
    """Wildcard-match the g3_jp [lo,hi) window in payload.

    Words whose encoding carries module-dependent absolutes are masked:
    lui keeps (op, rt); an addiu/ori directly following a lui with the
    same dest keeps (op, rs, rt); branch/jump immediates are masked.
    Returns the matched head va (the word index where the match starts).
    """
    ref = load("g3_jp")
    n = (hi - lo) // 4
    W = [struct.unpack_from("<I", ref, (lo - BASE) // 4 * 4 + k * 4)[0]
         for k in range(n)]

    def pat(words):
        out, prev_lui = [], None
        for x in words:
            op = x >> 26
            if op == 0xF:
                out.append((op, (x >> 16) & 31, None))
                prev_lui = (x >> 16) & 31
            elif op in (9, 0xD) and prev_lui is not None and \
                    ((x >> 21) & 31) == prev_lui and \
                    ((x >> 16) & 31) == prev_lui:
                out.append((op, (x >> 21) & 31, (x >> 16) & 31))
                prev_lui = None
            elif op in (2, 3, 4, 5, 6, 7, 1):
                out.append((op, None, None))
                prev_lui = None
            else:
                out.append(("exact", x))
                prev_lui = None
        return out

    P = pat(W)
    m = len(payload) // 4
    for i in range(m - n):
        ok = True
        for k, pk in enumerate(P):
            x = struct.unpack_from("<I", payload, (i + k) * 4)[0]
            op = x >> 26
            if pk[0] == "exact":
                if x != pk[1]:
                    ok = False
                    break
            elif pk[0] == 0xF:
                if op != 0xF or ((x >> 16) & 31) != pk[1]:
                    ok = False
                    break
            elif pk[0] in (9, 0xD):
                if op != pk[0] or ((x >> 21) & 31) != pk[1] or \
                        ((x >> 16) & 31) != pk[2]:
                    ok = False
                    break
            else:
                if op != pk[0]:
                    ok = False
                    break
        if ok:
            return BASE + i * 4
    return None


def refs_into(payload, va):
    """All channels: jal/j, branch-into, word-literal, lui-pair mem-op."""
    n = len(payload) // 4
    out = []
    jit = scan_jal_j(payload)
    for s, k in jit.get(va, []):
        out.append((s, k))
    for i in range(n):
        x = struct.unpack_from("<I", payload, i * 4)[0]
        a = BASE + i * 4
        op = x >> 26
        if op in (4, 5, 6, 7, 1):
            if a + 4 + sign16(x & 0xFFFF) * 4 == va:
                out.append((a, "b"))
        elif op in (0xF,):
            rt = (x >> 16) & 31
            hi = x & 0xFFFF
            t_hi, t_lo = va >> 16, va & 0xFFFF
            if hi != t_hi:
                continue
            for j in range(i + 1, min(i + 5, n)):
                y = struct.unpack_from("<I", payload, j * 4)[0]
                if ((y >> 16) & 31) != rt:
                    continue
                op2 = y >> 26
                imm = y & 0xFFFF
                if (op2 == 9 and sign16(imm) == t_lo) or \
                   (op2 == 0xD and imm == t_lo):
                    out.append((a, f"lui-pair {OPNAMES.get(op2, '?')}"))
                    break
    lit = [BASE + i * 4 for i in range(n)
           if struct.unpack_from("<I", payload, i * 4)[0] == va]
    for a in lit:
        out.append((a, "word-lit"))
    out.sort()
    return out


def cell_refs(payload, gpval, addr):
    """gp-relative + lui-pair refs to addr; classify read/write."""
    out = []
    if gpval is not None:
        off = addr - gpval
        if -0x8000 <= off < 0x8000:
            n = len(payload) // 4
            for i in range(n):
                x = struct.unpack_from("<I", payload, i * 4)[0]
                op = x >> 26
                if op not in MEMOPS:
                    continue
                if ((x >> 21) & 31) != 0x1C:   # base $gp
                    continue
                if sign16(x & 0xFFFF) != off:
                    continue
                kind = "WRITE" if op in (0x28, 0x29, 0x2A, 0x2B, 0x2E, 0x39,
                                         0x3A) else "read"
                out.append((BASE + i * 4, f"gp-rel {OPNAMES.get(op, '?')} {kind}"))
    # lui-pair channel (both hi forms via the pass-122 helper + classifier)
    hil = scan_hi_lo(payload)
    from pass123_walkcells import classify, OPNAMES as _OP
    for site, opname, hp in classify(payload, hil.get(addr, [])):
        if hp is None:
            continue
        op2 = _OP.get(opname, None)
        kind = "WRITE" if opname in ("sb", "sh", "sw", "swl", "swr") else "read"
        out.append((site, f"lui-pair {opname} {kind}"))
    out.sort()
    return out


def main():
    ref = load("g3_jp")
    emap = enclosing_map()
    print("=== 1. the g3_jp baseline rows (pass-123 facts re-read) ===")
    for lo, hi, nm in ((WIN_298E4[0], WIN_298E4[1], "func_800298E4 (mouse-test)"),
                       (WIN_29914[0], WIN_29914[1], "func_80029914 (type-mask held-test)"),
                       (WIN_28B[0], WIN_28B[1], "func_80028B08+28B24 (scaled arm + clamp tail)")):
        n = (hi - lo) // 4
        W = struct.unpack_from(f"<{n}I", ref, (lo - BASE) // 4 * 4)
        print(f"  {nm}: first words " +
              " ".join(f"0x{x:08X}" for x in W[:4]))
    gp_jp = gp_sites(ref)[0][1]
    print(f"  g3_jp gp = 0x{gp_jp:08X}; AB30C = gp+0xA0 = "
          f"0x{gp_jp + 0xA0:08X}; AB304 = gp+0x98 = 0x{gp_jp + 0x98:08X}")

    print("\n=== 2. per-module: AB30C refs (writer search) + twins + refs ===")
    summary = []
    for m in MODS:
        p = load(m)
        gps = gp_sites(p)
        gpv = gps[0][1] if gps else None
        ab30c = (gpv + 0xA0) if gpv else None
        rows = cell_refs(p, gpv, ab30c) if ab30c else []
        writers = [r for r in rows if "WRITE" in r[1]]
        print(f"  -- {m}: gp=0x{gpv:08X} AB30C=0x{ab30c:08X} "
              f"refs={len(rows)} writers={len(writers)}")
        for s, d in rows:
            print(f"       0x{s:08X} {d}  in {where(s, emap) if m == 'g3_jp' else '(own map)'}")
        twin_res = {}
        for lo, hi, key in ((WIN_298E4[0], WIN_298E4[1], "298E4"),
                            (WIN_29914[0], WIN_29914[1], "29914"),
                            (WIN_28B[0], WIN_28B[1], "28B")):
            t = find_window(p, lo, hi)
            twin_res[key] = t
        for key, t in twin_res.items():
            if t is None:
                print(f"       twin {key}: NOT FOUND")
                continue
            targets = [t] if key == "28B" else [t]
            if key == "28B":
                targets = [t, t + CLAMP_DELTA]
            allrefs = []
            for tg in targets:
                allrefs += refs_into(p, tg)
            print(f"       twin {key} @ 0x{t:08X}: refs-into "
                  f"{len(allrefs)} :: "
                  + " ".join(f"{k}@0x{s:08X}" for s, k in allrefs[:8]))
        summary.append((m, len(writers), twin_res))

    print("\n=== 3. the clamp tail's AB304 store target (gp+0x98 check) ===")
    for m, _, tw in summary:
        t = tw["28B"]
        if t is None:
            print(f"  {m}: no twin")
            continue
        i = (t + CLAMP_DELTA - BASE) // 4
        # scan the 5-instr window for the sw/sh to gp+0x98 or a lui-pair
        for k in range(-2, 6):
            x = struct.unpack_from("<I", load(m), (i + k) * 4)[0]
            op = x >> 26
            if op in (0x28, 0x29, 0x2B) and ((x >> 21) & 31) == 0x1C:
                print(f"  {m}: clamp store 0x{(t + CLAMP_DELTA + k * 4):08X} "
                      f"{OPNAMES.get(op)} gp{sign16(x & 0xFFFF):+d}")
                break

    print("\n=== 4. summary ===")
    nw = sum(1 for _, w, _ in summary if w == 0)
    print(f"  modules with ZERO AB30C writers: {nw}/8")
    for m, w, tw in summary:
        dead = all(tw.get(k) is not None for k in ("298E4", "29914", "28B"))
        print(f"  {m:12s} AB30C-writers={w} twins-found={'all' if dead else 'partial'}")


if __name__ == "__main__":
    main()
    sys.exit(0)
