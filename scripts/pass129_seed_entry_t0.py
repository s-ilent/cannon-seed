#!/usr/bin/env python3
"""R1 pass 129 census - the gameinfo seed's ENTRY-t0 question closes BY
REFUTATION (pass 125 open (b), pass 127 remaining open (b)).

Pass 125 section 3 claimed "THE t0 QUIRK (byte-fact)": the seed's
record-loop counter t0 has no in-function initialization, making the
4-record phase entry-t0 dependent and motivating a PCSX-Redux runtime
question.  This census re-reads the bytes and REFUTES the byte-fact:
every one of the eight seed twins initializes t0 = 0 at head+0x24
(`addu t0, zero, zero`, word 00004021) - the record phase is
entry-t0-INDEPENDENT and runs exactly 4 iterations in all eight.

Supporting sections (the census that found the refutation):
  - the loop-tail word identity at head+0xB0..+0xC0 across all eight
    (all inside the banked 264-byte common prefix);
  - the reductio: the boot entry's own t0 materialization
    (lui t0,0x8000 for the ra KSEG-bit trick) is the last t0 write on
    the static boot path - had the init been absent, retail would have
    run ~2^31 record-loop iterations (signed slti), an impossibility
    that flags the misread;
  - the boot-chain t0-flow census: sces/slps entry regions decoded
    (the KSEG trick, the ra save/restore cells, the no-op stub), the
    chain functions' zero-t0-write verdicts, the mainmenu wrapper's
    zero-t0 prefix + zero static refs into its head.

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from pass122_appliers import BASE, load, sign16, scan_jal_j, scan_word_literals, scan_hi_lo

MODS = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
        "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]

SEED = {
    "g3_jp": 0x800252A8, "g3_eu": 0x80025284,
    "g3org_jp": 0x80025F50, "g3org_eu": 0x80025EE4,
    "mainmenu_jp": 0x800353DC, "mainmenu_eu": 0x8003537C,
    "sces_00269": 0x80023AD8, "slps_00270": 0x80023AB0,
}
CALLER_JAL = {
    "mainmenu_jp": 0x8002405C, "mainmenu_eu": 0x80024050,
    "sces_00269": 0x80021844, "slps_00270": 0x80021828,
}

ADDU_T0_ZERO = 0x00004021   # addu t0, zero, zero


def words(payload, va, n):
    i = (va - BASE) // 4
    return [struct.unpack_from("<I", payload, (i + k) * 4)[0] for k in range(n)]


def sec1_refutation():
    print("=" * 78)
    print("SECTION 1 - THE REFUTATION CORE: head+0x24 = addu t0, zero, zero")
    print("=" * 78)
    ok = True
    ref = None
    for mod in MODS:
        p = load(mod)
        seed = SEED[mod]
        w = struct.unpack_from("<I", p, ((seed + 0x24 - BASE)) // 4 * 4)[0]
        head = words(p, seed, 10)
        same = (w == ADDU_T0_ZERO)
        ok &= same
        if ref is None:
            ref = head
        ident = (head == ref)
        print(f"  {mod:12s} head+0x24={w:08X} {'INIT-PRESENT' if same else 'DIFF!'}"
              f"  head[0..9]{'==g3_jp' if ident else ' DIVERGES'}")
        if not ident:
            print("      head words:", " ".join(f"{x:08X}" for x in head))
    print(f"  all-eight init present: {ok}")
    print("  reading: `addu t0, zero, zero` at head+0x24 zeroes the record-loop")
    print("  counter in-function, BEFORE the vocabulary setup and the loop;")
    print("  pass 125's 'THE t0 QUIRK (byte-fact)' head-write census omitted rd=8.")
    return ok


def sec2_loop_tail():
    print("=" * 78)
    print("SECTION 2 - the record-loop tail word identity (head+0xB0..+0xC0)")
    print("=" * 78)
    EXPECT = {0xB0: 0x25080001,   # addiu t0, t0, 1
              0xB4: 0x2463002C,   # addiu v1, v1, 0x2C
              0xB8: 0x29020004,   # slti v0, t0, 4   (SIGNED)
              0xBC: 0x1440FFE6,   # bne v0, zero -> loop top
              0xC0: 0x24C6002C}   # addiu a2, a2, 0x2C (delay slot)
    ok = True
    ref = None
    for mod in MODS:
        p = load(mod)
        seed = SEED[mod]
        got = {off: struct.unpack_from("<I", p, (seed + off - BASE) // 4 * 4)[0]
               for off in EXPECT}
        if ref is None:
            ref = got
        same = all(got[o] == ref[o] for o in EXPECT)
        ok &= same and all(got[o] == EXPECT[o] for o in EXPECT)
        print(f"  {mod:12s} " + " ".join(f"+{o:X}:{got[o]:08X}" for o in sorted(EXPECT))
              + ("  ==g3_jp" if same else "  DIVERGES"))
    print(f"  loop-tail identity + expected words: {ok}")
    print("  semantics: t0 = 0 -> slti (signed) 0 < 4 holds for t0 = 0..3 ->")
    print("  EXACTLY 4 iterations; no truncation, no skip, entry-t0-independent.")
    return ok


def sec3_reductio():
    print("=" * 78)
    print("SECTION 3 - the reductio (why the misread could not be real)")
    print("=" * 78)
    p = load("sces_00269")
    w = struct.unpack_from("<I", p, (0x8002D950 - BASE) // 4 * 4)[0]
    print(f"  sces boot entry 0x8002D950: {w:08X} = lui t0, 0x8000")
    print("  purpose: `or ra, v0, t0` at 0x8002D954 sets the KSEG bit on the")
    print("  return address; ra saved to 0x800661C0 (sw 0x8002D984), restored")
    print("  0x8002D99C-9A0 before the jal func_8002180C at 0x8002D9A8.")
    print("  The chain functions carry ZERO t0 writes (section 4), so without")
    print("  the seed's own init the record loop would enter with t0 =")
    print("  0x80000000 (signed -2147483648) and run")
    iters = 4 - (0x80000000 - (1 << 32))
    print(f"  {iters} signed-slti iterations before reaching 4 - a retail")
    print("  impossibility (RAM-clobbering ~2^31 stores). The reductio flags")
    print("  the pass-125 misread; the head+0x24 word (section 1) resolves it.")


def scan_t0_writes(payload, lo, hi):
    out = []
    for va in range(lo, hi, 4):
        w = struct.unpack_from("<I", payload, ((va - BASE)) // 4 * 4)[0]
        op = w >> 26
        wr = None
        if op == 0:
            fn = w & 0x3F
            rd = (w >> 11) & 31
            if fn in (0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27,
                      0x2A, 0x2B, 0x00, 0x02, 0x03, 0x04, 0x06, 0x07):
                wr = rd
            elif fn in (0x10, 0x12):
                wr = rd
            elif fn == 0x09:
                wr = rd or 31
        elif op in (0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x0F, 0x20, 0x21,
                    0x22, 0x23, 0x24, 0x25, 0x26):
            wr = (w >> 16) & 31
        elif op == 3:
            wr = 31
        elif op == 1 and ((w >> 16) & 31) in (0x10, 0x11, 0x12, 0x13):
            wr = 31
        if wr == 8:
            out.append((va, w))
    return out


def first_jr_ra(payload, lo, cap=0x900):
    """Address of the first `jr ra` at/after lo, or None."""
    for va in range(lo, lo + cap, 4):
        if struct.unpack_from("<I", payload, ((va - BASE)) // 4 * 4)[0] == 0x03E00008:
            return va
    return None


def sec4_boot_chain():
    print("=" * 78)
    print("SECTION 4 - the boot-chain t0-flow census (the tool that found it)")
    print("=" * 78)
    for mod, entry, entry_end, ra_cell, chain in [
        ("sces_00269", 0x8002D908, 0x8002D9B0, 0x800661C0,
         [0x8002D900, 0x8002F3C8, 0x8002E674, 0x800219BC, 0x8002228C]),
        ("slps_00270", 0x8002DB14, 0x8002DBBC, 0x80066524,
         [0x8002DB0C, 0x8002F8BC, 0x80021964]),
    ]:
        p = load(mod)
        print(f"--- {mod} ---")
        tw = scan_t0_writes(p, entry, entry_end)
        print(f"  entry region {hex(entry)}..{hex(entry_end)} t0 writes: "
              + (", ".join(f"{hex(v)}:{w:08X}" for v, w in tw) or "none"))
        cj = CALLER_JAL[mod]
        cstart = 0x8002180C if mod == "sces_00269" else 0x80021800
        ctw = scan_t0_writes(p, cstart, cj + 8)
        print(f"  caller {hex(cstart)}..{hex(cj+8)} (prologue..jal+slot) t0 writes: "
              + (", ".join(f"{hex(v)}:{w:08X}" for v, w in ctw) or "none"))
        # sces: the two mid-row callees live in the carved row whose whole
        # extent was scanned t0-free; everything else bounded at first jr ra
        row_lo, row_hi = (0x8002E610, 0x8002F4A8) if mod == "sces_00269" else (None, None)
        for fn in chain:
            if struct.unpack_from("<I", p, ((fn - BASE)) // 4 * 4)[0] == 0x03E00008:
                end = fn + 8
                label = "[jr-ra stub, 2 instructions)"
            elif row_lo and row_lo <= fn < row_hi:
                end = row_hi
                label = f"[whole carved row {hex(row_lo)}..{hex(row_hi)}) - definitive"
            else:
                end = first_jr_ra(p, fn + 4)
                label = f"[first jr ra at {hex(end)})" if end else "[cap 0x900)"
            hi = end if end else fn + 0x900
            tws = scan_t0_writes(p, fn, hi)
            print(f"  chain {hex(fn)} {label}: {len(tws)} t0 writes"
                  + (f" -> {[(hex(v), f'{w:08X}') for v, w in tws[:6]]}" if tws else " (t0-ambient)"))
        print(f"  ra save/restore cell {hex(ra_cell)} (the KSEG-bit round trip)")
    for mod, wh in [("mainmenu_jp", 0x80024054), ("mainmenu_eu", 0x80024048)]:
        p = load(mod)
        tws = scan_t0_writes(p, wh, wh + 0x14)
        jit = scan_jal_j(p)
        lit = scan_word_literals(p)
        hil = scan_hi_lo(p)
        n_br = 0
        n = len(p) // 4
        for i in range(n):
            w = struct.unpack_from("<I", p, i * 4)[0]
            op = w >> 26
            if op in (4, 5, 6, 7, 1, 0x14, 0x15, 0x16, 0x17):
                va = BASE + i * 4
                t = va + 4 + (sign16(w & 0xFFFF) << 2)
                if t == wh:
                    n_br += 1
        print(f"--- {mod} wrapper {hex(wh)} ---")
        print(f"  prefix t0 writes: {len(tws)} (prologue + jal, delay slot incl.)")
        print(f"  static channels into head: jal/j={len(jit.get(wh, []))}, "
              f"word-literal={len(lit.get(wh, []))}, lui-pair={len(hil.get(wh, []))}, "
              f"branch={n_br} - the wrapper is entered only by statically")
        print("  unmaterialized dispatch (the data-carved boot band's threading).")


def main():
    print("R1 pass 129 - the seed's entry-t0 question closes BY REFUTATION")
    print("(pass 125 open (b); pass 127 remaining open (b))")
    print("=" * 78)
    ok1 = sec1_refutation()
    ok2 = sec2_loop_tail()
    sec3_reductio()
    sec4_boot_chain()
    print("=" * 78)
    print("VERDICTS")
    print("  1. ALL EIGHT seed twins initialize the record-loop counter")
    print("     (addu t0, zero, zero at head+0x24, word 00004021). The record")
    print("     phase runs exactly 4 iterations in every module; it is")
    print("     entry-t0-INDEPENDENT.")
    print("  2. pass 125 section 3's 'THE t0 QUIRK (byte-fact)' is REFUTED -")
    print("     a census misread (the head-write list omitted rd = 8).")
    print("  3. The PCSX-Redux runtime question (pass 125 open (b), pass 127")
    print("     open (b)) is MOOT - no runtime register state is observable")
    print("     in the seed's control flow.")
    print("  4. The boot-chain t0-flow census stands as corroboration: the")
    print("     boots' entries materialize t0 = 0x80000000 (the ra KSEG-bit")
    print("     trick) and every chain function is t0-ambient; the reductio")
    print("     (a 2^31-iteration signed-slti record loop) proves the init")
    print("     is REQUIRED, which locates it.")
    print("  errata: pass 125 section 3 t0-QUIRK paragraph + section 8")
    print("  INFERRED ('callers' entry-t0 = 0') + remaining open (b);")
    print("  pass 127 remaining open (b); the fire-55/56 Next entries that")
    print("  carried the question.")
    print(f"  sections 1/2 word checks: {'OK' if ok1 and ok2 else 'MISMATCH - INVESTIGATE'}")
    print("exit: 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
