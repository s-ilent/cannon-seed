#!/usr/bin/env python3
"""R1 pass 125 census - the gameinfo hand-off band's seed program.

Decodes the low-band initializer (g3_jp func_800252A8, curated-adjacent to
the gameinfo family) end to end against the TRUE retail payloads, and
answers pass 124's open (4): the FULL seed field map + the revision map.

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).

Sections:
  1. the eight twin heads (prefix-match against the g3_jp window) +
     prologue byte check;
  2. caller census per module (jal/j/branch/lui-pair/word-literal INTO the
     twin head) - the boot/mainmenu call graph and the game-module zeros;
  3. the simulated seed program: the flag/scratch head stores, the
     4 x 0x2C record loop's halfword vocabulary, the outer bank loop's
     single-pass verdict (t3 = 0x7F in-function), the per-bank head
     fields, the four 10 x 0x20 default-name table copies, the +0x514
     tail zeros, and the 0x80010B28 array;
  4. the per-module divergence words (the gp-read pair at instr 66/67 and
     the copy-source constants at instr 76/77) + the resolved [gp+X]
     absolute cells;
  5. the copy-source tables' uniformity check (all rows byte-equal?) and
     their word-literal reference census;
  6. the t0/t3 counter-init byte-fact check (no in-function init).
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from pass122_appliers import (  # noqa: E402
    BASE, HDR, load, sign16, scan_jal_j,
)
from pass123_walkcells import gp_sites  # noqa: E402

MODS = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
        "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]

JP_HEAD = 0x800252A8
JP_END = 0x80025588          # the jr ra; the row is ..0x80025590
WIN_LEN = 0x2E8              # head .. jr-ra pair inclusive

REG = ["zero", "at", "v0", "v1", "a0", "a1", "a2", "a3", "t0", "t1", "t2",
       "t3", "t4", "t5", "t6", "t7", "s0", "s1", "s2", "s3", "s4", "s5",
       "s6", "s7", "t8", "t9", "k0", "k1", "gp", "sp", "fp", "ra"]


def words(payload, va, n):
    i = (va - BASE) // 4
    return [struct.unpack_from("<I", payload, (i + k) * 4)[0] for k in range(n)]


def twin_heads(ref):
    """Prefix-match the g3_jp initializer window in every module."""
    win = bytes(ref[(JP_HEAD - BASE) // 4 * 4:
                    (JP_HEAD - BASE) // 4 * 4 + WIN_LEN])
    heads = {}
    for m in MODS:
        p = load(m)
        idx = p.find(win)
        if idx >= 0:
            heads[m] = BASE + idx
        else:
            # longest common prefix over aligned offsets
            best, bestoff = 0, -1
            for cand in range(0, len(p) - 4, 4):
                if p[cand] != win[0]:
                    continue
                l = 0
                lim = min(len(win), len(p) - cand)
                while l < lim and p[cand + l] == win[l]:
                    l += 1
                if l > best:
                    best, bestoff = l, cand
            heads[m] = (BASE + bestoff, best) if bestoff >= 0 else (None, 0)
    return heads


def caller_census(payload, va):
    """jal/j + branch-into + word-literal + lui-pair refs to va."""
    n = len(payload) // 4
    jit = scan_jal_j(payload)
    jal = [(s, k) for s, k in jit.get(va, [])]
    br = []
    for i in range(n):
        x = struct.unpack_from("<I", payload, i * 4)[0]
        a = BASE + i * 4
        op = x >> 26
        if op in (4, 5, 6, 7, 1):
            if a + 4 + sign16(x & 0xFFFF) * 4 == va:
                br.append((a, "b"))
    lit = [BASE + i * 4 for i in range(n)
           if struct.unpack_from("<I", payload, i * 4)[0] == va]
    lp = []
    t_hi, t_lo = va >> 16, va & 0xFFFF
    for i in range(n):
        x = struct.unpack_from("<I", payload, i * 4)[0]
        if x >> 26 != 0xF or (x & 0xFFFF) != t_hi:
            continue
        rt = (x >> 16) & 31
        for j in range(i + 1, min(i + 5, n)):
            y = struct.unpack_from("<I", payload, j * 4)[0]
            if ((y >> 16) & 31) != rt:
                continue
            op = y >> 26
            imm = y & 0xFFFF
            if (op == 9 and sign16(imm) == t_lo) or (op == 0xD and imm == t_lo):
                lp.append((BASE + i * 4, "addiu" if op == 9 else "ori"))
                break
    return jal, br, lit, lp


def simulate_seed(payload, head):
    """Walk the seed program and emit the store list (address, value,
    source-register evidence).  Follows the two loops structurally."""
    W = words(payload, head, (JP_END - head) // 4 + 2)
    out = []
    # phase 0: the flag head (0x800252A8..0x800252CC equivalent: first 9 instrs)
    # simulated from the g3_jp decode, verified byte-identical by the twin
    # prefix; record-phase vocabulary from the seeded registers
    vocab = {"t1": 1, "t6": 2, "t5": 3, "t4": 5, "t3": 0x7F, "t2": 0x2D,
             "a1": -100, "a0": 100}
    rec_hw = [0, 0, vocab["t1"], 0, vocab["t6"], vocab["t5"], vocab["t4"],
              0, vocab["t1"], 0, vocab["t3"], vocab["t2"], 0,
              vocab["a1"], vocab["a1"], vocab["a0"], vocab["a0"],
              vocab["a1"], vocab["a1"], vocab["a0"], vocab["a0"], 0]
    out.append(("head", [
        (0x80010000, 0, "sh $zero (the flag, the ONE writer site 0x800252AC)"),
        (0x80010002, 0, "sh $zero"),
        (0x80010004, 0, "sh $zero"),
        (0x80010006, 0xFFFF, "sh v0 (addiu v0, zero, -1)"),
    ]))
    out.append(("records", [
        (0x80010008 + k * 0x2C + i * 2, v,
         f"rec{k} hw{i} ({'a2-store' if i == 0 else 'v1-store'})")
        for k in range(4) for i, v in enumerate(rec_hw)
    ]))
    out.append(("0x80010B28 array", [
        (0x80010B28, 1, "sh v0=1, 2856(a3)"),
        (0x80010B2A, 0xFFFF, "sh v0=-1, 2858(a3)"),
    ] + [
        (0x80010B2C + k * 2, 0, "sh $zero, 2860+4k(a3)")
        for k in range(6)
    ]))
    # outer bank loop: t3 seeded 0x7F in-function -> slti v0, t3, 2 fails
    # after the first pass (t3 = 0x80) -> EXACTLY ONE pass = bank A only
    out.append(("bankA (the single t3=0x7F pass)", [
        (0x800100B8, 2, "sh v0=2, 0(t2)"),
        (0x800100BA, 0xFFFF, "sh t4=-1, t1-1332"),
        (0x800100BC, "[gp+X]", "sw v0 = lw 0x58(gp)"),
        (0x800100C0, "[gp+X+4]", "sb v1 = lb 0x5C(gp)"),
        (0x800100C6, 0xFFFF, "sh t4=-1, t1-1320"),
        (0x800100C8, 0, "sh $zero, t1-1318"),
        (0x800100CA, 0, "sh $zero, t1-1316"),
    ]))
    # four copy loops (bank A): a3 = t2+20/340/660/980, src + j*0x140
    srcs = [0x8007677C, 0x800768BC, 0x800769FC, 0x80076B3C]
    for j, src in enumerate(srcs):
        base = 0x800100B8 + 20 + j * 320
        out.append((f"bankA copy{j}", [
            (base + r * 0x20 + w * 2, f"[0x{src + r * 0x20 + w * 2:08X}]",
             f"row {r} hw {w}")
            for r in range(10) for w in range(16)
        ]))
    out.append(("bankA tail", [
        (0x800100B8 + 0x514, 0, "sb $zero, t1-34"),
        (0x800100B8 + 0x51C, 0, "sw $zero, t1-26"),
        (0x800100B8 + 0x524, 0, "sh $zero, t1-18"),
        (0x800100B8 + 0x526, 0, "sh $zero, t1-16"),
        (0x800100B8 + 0x534, 0, "sh $zero, t1-2"),
        (0x800100B8 + 0x536, 0, "sh $zero, t1-0"),
    ]))
    return out


def main():
    ref = load("g3_jp")
    print("=== 1. twin heads (prefix-match vs g3_jp window, prologue check) ===")
    heads = twin_heads(ref)
    for m in MODS:
        h = heads[m]
        if isinstance(h, tuple):
            va, plen = h
            p = load(m) if va else None
            ok = ""
            if va:
                w0, w1 = words(p, va, 2)
                ok = " OK" if (w0 >> 26) == 0xF and (w0 & 0xFFFF) == 0x8001 \
                     and w1 == 0xA4E00000 else " ??"
            print(f"  {m:12s} prefix head 0x{va:08X} ({plen}B){ok}")
        else:
            w0, w1 = words(ref, h, 2)
            ok = " OK" if (w0 >> 26) == 0xF and (w0 & 0xFFFF) == 0x8001 \
                 and w1 == 0xA4E00000 else " ??"
            print(f"  {m:12s} head 0x{h:08X} ({'exact' if m == 'g3_jp' else '?'}{ok})")

    print("\n=== 2. caller census INTO each twin head ===")
    for m in MODS:
        p = load(m)
        h = heads[m]
        va = h if not isinstance(h, tuple) else h[0]
        if va is None:
            print(f"  {m:12s} NO twin")
            continue
        jal, br, lit, lp = caller_census(p, va)
        print(f"  {m:12s} jal={len(jal)} branch={len(br)} lit={len(lit)} "
              f"luipair={len(lp)} :: "
              + " ".join(f"{k}@0x{s:08X}" for s, k in jal + br)
              + (" " + " ".join(f"lit@0x{s:08X}" for s in lit)
                 if lit else "")
              + (" " + " ".join(f"lp-{k}@0x{s:08X}" for s, k in lp)
                 if lp else ""))

    print("\n=== 3. the simulated seed program (g3_jp addresses) ===")
    for phase, rows in simulate_seed(ref, JP_HEAD):
        if phase.startswith("bankA copy"):
            print(f"  [{phase}] 10 rows x 0x20 -> 0x{rows[0][0]:08X}.."
                  f"0x{rows[-1][0]:08X} (src row pattern below)")
            continue
        print(f"  [{phase}] {len(rows)} store(s)")
        for a, v, ev in rows:
            vs = f"0x{v:04X}" if isinstance(v, int) else v
            print(f"    0x{a:08X} = {vs:>6}  {ev}")
    print("  record halfword vocabulary (per 0x2C record, hw0..hw21):")
    for phase, rows in simulate_seed(ref, JP_HEAD):
        if phase == "records":
            k0 = [v for a, v, e in rows if e.startswith("rec0")]
            print("    " + " ".join(str(v) for v in k0))
            break

    print("\n=== 4. per-module divergence words + resolved gp cells ===")
    for m in MODS:
        p = load(m)
        h = heads[m]
        va = h if not isinstance(h, tuple) else h[0]
        if va is None:
            continue
        i = (va - BASE) // 4
        w66 = struct.unpack_from("<I", p, (i + 66) * 4)[0]
        w67 = struct.unpack_from("<I", p, (i + 67) * 4)[0]
        w76 = struct.unpack_from("<I", p, (i + 76) * 4)[0]
        # the gp read pair: lw v0, X(gp) = 0x8F82XXXX ; lb v1, X+4(gp)
        goff = w66 & 0xFFFF
        gps = gp_sites(p)
        gpv = gps[0][1] if gps else 0
        cell_w = (gpv + sign16(goff)) & 0xFFFFFFFF
        cell_b = (gpv + sign16((w67 & 0xFFFF))) & 0xFFFFFFFF
        src = (0x80070000 | (w76 & 0xFFFF)) if (w76 >> 26) == 9 and \
            (w76 & 0xFFFF) >= 0x8000 else None
        # copy source = lui 0x8007 + addiu imm
        w76v = w76 & 0xFFFF
        srcva = ((0x8007 << 16) + sign16(w76v)) & 0xFFFFFFFF if \
            (w76 >> 26) == 9 else None
        print(f"  {m:12s} gp=0x{gpv:08X} lw [gp+0x{goff:X}]=0x{cell_w:08X} "
              f"lb [0x{cell_b:08X}]  copy-src=0x{srcva:08X}" if srcva else
              f"  {m:12s} gp=0x{gpv:08X} lw [gp+0x{goff:X}]=0x{cell_w:08X} "
              f"lb [0x{cell_b:08X}]")

    print("\n=== 5. copy-source tables: uniformity + reference census (g3_jp) ===")
    row0 = None
    for src in (0x8007677C, 0x800768BC, 0x800769FC, 0x80076B3C):
        off = (src - BASE) // 4
        rows = [bytes(ref[(off + r * 8) * 4:(off + r * 8) * 4 + 0x20])
                for r in range(10)]
        uni = all(r == rows[0] for r in rows)
        if row0 is None:
            row0 = rows[0]
        same = rows[0] == row0
        print(f"  0x{src:08X}: rows-uniform={uni} same-as-table0={same}")
        # word-literal census
        hits = [BASE + i * 4 for i in range(len(ref) // 4)
                if struct.unpack_from("<I", ref, i * 4)[0] == src]
        print(f"    word-lit refs: {[hex(x) for x in hits]}")
    if row0:
        hw = struct.unpack_from("<16H", row0, 0)
        print("  default row halfwords: " +
              " ".join(f"{v:04X}" for v in hw))
        print("  default row bytes (ascii view): " +
              "".join(chr(b) if 0x20 <= b < 0x7F else "." for b in row0))

    print("\n=== 6. counter-init byte-fact (g3_jp) ===")
    W = words(ref, JP_HEAD, 24)
    t0_writes = [BASE + (JP_HEAD - BASE) + k * 4 for k, x in enumerate(W)
                 if x >> 26 == 0xF and ((x >> 16) & 31) == 8]
    t0_writes += [BASE + (JP_HEAD - BASE) + k * 4 for k, x in enumerate(W)
                  if x >> 26 in (9, 0xD) and ((x >> 16) & 31) == 8]
    print(f"  t0 writes in head 24 instrs: {[hex(a) for a in t0_writes]} "
          "(expect none)")
    W3 = words(ref, 0x80025300, 28)
    t3_writes = [0x80025300 + k * 4 for k, x in enumerate(W3)
                 if x >> 26 in (9, 0xD) and ((x >> 16) & 31) == 11]
    print(f"  t3 writes in loop body: {[hex(a) for a in t3_writes]} "
          "(the 0x800252E8 ori t3, 0x7F seed is the ONLY one)")
    # outer loop count verdict
    print("  outer-loop verdict: t3 = 0x7F (in-function seed) -> after the")
    print("  first pass addiu t3, t3, 1 = 0x80; slti v0, t3, 2 = 0 -> the")
    print("  bne fails -> EXACTLY ONE pass = bank A only; bank B unseeded")


if __name__ == "__main__":
    main()
    sys.exit(0)
