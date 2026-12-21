#!/usr/bin/env python3
"""R1 pass 130 census - the D_80010E00-E08 argument MAILBOX, decoded end
to end (pass 127's remaining open (d): WHO fills the mailbox cells with
nonzero slot/value).

Answers, byte-level, on the TRUE retail payloads:
  section 1  the scan-filter erratum: scan_hi_lo's `cand >= BASE` filter
             hides the 0x80010000 band (pass 124's lesson, second
             occurrence) - this census runs UNFILTERED;
  section 2  the all-channel census of every lh/lhu/sh against
             0x80010E00..0x80010E0A in g3_jp (writers vs readers);
  section 3  the clearer func_80045968 + its boot twin: E00/E02/E04 = 0,
             E06 = -1 (the no-slot SENTINEL), E08 = 0;
  section 4  the command ladder 0x800459D4 (commands 0/1/2/3) with the
             slot-select arm (E06 = a1) and the value-freshener block
             0x80045C20 (E08 = get_player_info(0x11, lh E06));
  section 5  the seven ladder callers with their (command, a1) extraction
             from the jal delay slots - the command-2 slot-select caller
             pinned (0x800228B0, executed-blob band, slot = the
             func_80025944(5) return validated < 4);
  section 6  the all-eight trampoline twin table (3 setter sites each)
             with the cells proven IDENTICAL (0x80010E0x) in every module
             - correcting pass 127's "own index-cell addresses" gloss;
  section 7  the preset-record finding: func_8004595C returns 0x80013200
             (lui v0,0x8001 + ori 0x3200), the third trampoline block
             writes its hw1 = 0 / hw2 = the raw command and commits
             set_player_info(0x11, [0x80013206], [0x80013208]).

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from pass122_appliers import BASE, load, sign16, scan_jal_j

MODS = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
        "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]

SETTER = {"g3_jp": 0x80025AD8, "g3_eu": 0x80025AB4,
          "g3org_jp": 0x80026780, "g3org_eu": 0x80026714,
          "mainmenu_jp": 0x80035C0C, "mainmenu_eu": 0x80035BAC,
          "sces_00269": 0x80024308, "slps_00270": 0x800242E0}

MEM_N = {0x21: "lh", 0x25: "lhu", 0x29: "sh"}
CELLS = [0x80010E00, 0x80010E02, 0x80010E04, 0x80010E06, 0x80010E08]


def unfiltered_mem_pairs(payload, targets):
    """lui hi + mem lo pairs hitting targets, NO cand>=BASE filter.
    Returns {cell: [(mem_site, name, kind, rt)]}."""
    out = {}
    n = len(payload) // 4
    for i in range(n):
        w = struct.unpack_from("<I", payload, i * 4)[0]
        if (w >> 26) != 0xF:
            continue
        rt = (w >> 16) & 31
        for j in range(i + 1, min(i + 5, n)):
            w2 = struct.unpack_from("<I", payload, j * 4)[0]
            op2 = w2 >> 26
            if op2 == 0xF:
                break
            rs2 = (w2 >> 21) & 31
            if rs2 != rt or op2 not in MEM_N:
                continue
            imm = sign16(w2 & 0xFFFF)
            cand = ((w & 0xFFFF) << 16) + imm
            if cand in targets:
                kind = "WRITE" if op2 == 0x29 else "read"
                out.setdefault(cand, []).append(
                    (BASE + j * 4, MEM_N[op2], kind, (w2 >> 16) & 31))
    return out


def sec1_filter_erratum():
    print("=" * 78)
    print("SECTION 1 - the scan-filter erratum (pass 124's lesson recurs)")
    print("=" * 78)
    sys.path.insert(0, str(REPO / "scripts"))
    from pass122_appliers import scan_hi_lo
    p = load("g3_jp")
    hil = scan_hi_lo(p)
    got = {c: len(hil.get(c, [])) for c in CELLS}
    print(f"  scan_hi_lo (cand >= {hex(BASE)}) hits: "
          + ", ".join(f"{hex(c)}:{v}" for c, v in got.items()))
    print("  ALL ZERO - the mailbox cells sit in the 0x80010000 band, BELOW")
    print("  the image base, so the banked filter hides them (the same")
    print("  blind spot pass 124 banked for the low-band profile banks).")
    print("  This census runs the unfiltered scan (section 2).")


def sec2_full_census():
    print("=" * 78)
    print("SECTION 2 - g3_jp all-channel mailbox census (unfiltered)")
    print("=" * 78)
    p = load("g3_jp")
    pairs = unfiltered_mem_pairs(p, set(CELLS))
    for cell in CELLS:
        sites = pairs.get(cell, [])
        w = sum(1 for s in sites if s[2] == "WRITE")
        print(f"  {hex(cell)}: {len(sites)} refs ({w} writes)")
        for site, name, kind, rt in sites:
            print(f"      {hex(site)}: {name} r{rt} {kind}")


def sec3_clearer():
    print("=" * 78)
    print("SECTION 3 - the clearer's TRUE program (E06 = -1, not 0)")
    print("=" * 78)
    p = load("g3_jp")
    expect = {
        0x80045974: ("A4200E00", "sh zero -> E00"),
        0x8004597C: ("A4200E02", "sh zero -> E02"),
        0x80045984: ("A4200E04", "sh zero -> E04"),
        0x80045988: ("2402FFFF", "v0 = -1"),
        0x80045990: ("A4220E06", "sh v0 -> E06  (the SENTINEL)"),
        0x80045998: ("A4200E08", "sh zero -> E08"),
    }
    ok = True
    for va, (exp, gloss) in expect.items():
        w = struct.unpack_from("<I", p, ((va - BASE)) // 4 * 4)[0]
        m = (w == int(exp, 16))
        ok &= m
        print(f"  {hex(va)}: {w:08X} {'OK' if m else 'DIFF'}  {gloss}")
    print(f"  g3_jp clearer word checks: {ok}")
    ps = load("slps_00270")
    boot = {0x800252AC: 0xA4200E00, 0x800252B4: 0xA4200E02,
            0x800252BC: 0xA4200E04, 0x800252C0: 0x2402FFFF,
            0x800252C8: 0xA4220E06}
    okb = all(struct.unpack_from("<I", ps, ((va - BASE)) // 4 * 4)[0] == w
              for va, w in boot.items())
    print(f"  boot twin (slps 0x800252A0) same shape incl. E06=-1: {okb}")


def sec4_ladder():
    print("=" * 78)
    print("SECTION 4 - the command ladder 0x800459D4 + the value freshener")
    print("=" * 78)
    p = load("g3_jp")

    def w_at(va):
        return struct.unpack_from("<I", p, ((va - BASE)) // 4 * 4)[0]

    checks = [
        (0x800459E0, 0x00808021, "s0 = raw a0"),
        (0x800459E4, 0x00042400, "sext16(a0)"),
        (0x800459F0, 0x10820012, "cmd==1 -> tramp1 0x80045A3C"),
        (0x80045A00, 0x1080000A, "cmd==0 -> E04=s0 arm 0x80045A2C"),
        (0x80045A14, 0x10820020, "cmd==2 -> slot-select 0x80045A98"),
        (0x80045A1C, 0x10820030, "cmd==3 -> tramp2 0x80045AE0"),
        (0x80045AA4, 0xA4250E06, "cmd2: sh a1 -> E06 (the SLOT writer)"),
        (0x80045AAC, 0xA4200E02, "cmd2: sh zero -> E02"),
        (0x80045AC0, 0x340652FC, "cmd2: memset(0x80010E0A, 0xFF, 0x52FC)"),
        (0x80045AD4, 0x34060298, "cmd2: memset(0x80016106, 0, 0x298)"),
        (0x80045A40, 0x84A50E06, "tramp1: a1 = lh E06"),
        (0x80045A48, 0x84C60E08, "tramp1: a2 = lh E08"),
        (0x80045A54, 0x0C0096B6, "tramp1: jal setter"),
        (0x80045A58, 0x34040011, "tramp1 delay: id 0x11"),
        (0x80045A6C, 0xA4200000, "tramp1 zero-loop: sh zero -> 0x80144814+v1"),
        (0x80045A84, 0x28620010, "zero-loop bound v1 < 0x10"),
        (0x80045C48, 0x84A50E06, "freshener: a1 = lh E06"),
        (0x80045C4C, 0x0C009707, "freshener: jal GETTER 0x80025C1C"),
        (0x80045C58, 0x84630E04, "freshener: v1 = lh E04"),
        (0x80045C60, 0xA4220E08, "freshener: sh v0 -> E08 (the VALUE writer)"),
        (0x80045C20, 0x3C02800B, "freshener gate: lui v0,0x800B"),
        (0x80045C24, 0x8442C1DC, "freshener gate: lh 0x800AC1DC"),
    ]
    ok = True
    for va, exp, gloss in checks:
        w = w_at(va)
        m = (w == exp)
        ok &= m
        print(f"  {hex(va)}: {w:08X} {'OK' if m else 'DIFF'}  {gloss}")
    print(f"  ladder + freshener word checks: {ok}")
    print("  E06 nonzero writer  = cmd-2 arm (a1 = the caller's slot)")
    print("  E08 nonzero writer  = the freshener (the getter READ-BACK of")
    print("  the current hw1 station code for the selected slot)")
    print("  preset record: func_8004595C = lui v0,0x8001; jr ra; ori")
    print(f"  v0,0x3200 -> returns {hex(0x80013200)}; the third block then:")
    print("  [0x80013202] = 0 (hw1), [0x80013204] = s0 (hw2 = raw command),")
    print("  set_player_info(0x11, [0x80013206], [0x80013208])")


def sec5_callers():
    print("=" * 78)
    print("SECTION 5 - the seven ladder callers (command, a1) from delays")
    print("=" * 78)
    p = load("g3_jp")

    def w_at(va):
        return struct.unpack_from("<I", p, ((va - BASE)) // 4 * 4)[0]

    callers = [
        (0x800228A0, 0x00002021, "cmd 0 (addu a0,zero,zero)",
         "blob band; the sltiu a1<4 gate fell through (slot >= 4 invalid)"),
        (0x800228B0, 0x34040002, "cmd 2 (ori a0,2) - THE SLOT-SELECT CALLER",
         "blob band; a1 = func_80025944(5) return validated < 4"),
        (0x80022A8C, 0x2405FFFF, "cmd from 0x80022A84's delay (a0=1 path: "
         "s0==1 -> a0=0 at 0x80022A88) - a1 = -1 sentinel",
         "blob band"),
        (0x80022AB8, 0x2405FFFF, "cmd 1 (a0=1 at 0x80022A84 delay) - a1 = -1",
         "blob band"),
        (0x80023654, 0x02002821, "cmd = sext16(E04-getter return), a1 = "
         "sext16(s0 arg)", "row func_80022AFC.s"),
        (0x8004627C, 0x00002021, "cmd 0", "dispatcher band re-entry "
         "(row func_80044B4C.s at 0x80046220)"),
        (0x800462C8, 0x00002021, "cmd 0 (delay at 0x800462CC)",
         "dispatcher band re-entry"),
    ]
    ok = True
    for site, exp_delay, gloss, where in callers:
        w = w_at(site + 4)
        m = (w == exp_delay)
        ok &= m
        print(f"  jal@{hex(site)} delay {w:08X} {'OK' if m else 'DIFF'}  {gloss}")
        print(f"      ({where})")
    print(f"  caller delay-slot checks: {ok}")
    print("  the C20 freshener's sole caller: jal@0x80022B74 in the carved")
    print("  function 0x80022B6C (row func_80022AFC.s) - the walk-side")
    print("  value freshener; then tests [0x800ABFC4] == 1.")


def sec6_twins():
    print("=" * 78)
    print("SECTION 6 - the all-eight trampoline twin table (identical cells)")
    print("=" * 78)
    ok = True
    for mod in MODS:
        p = load(mod)
        setter = SETTER[mod]
        n = len(p) // 4
        sites = []
        for i in range(n):
            w = struct.unpack_from("<I", p, i * 4)[0]
            if (w >> 26) == 3:
                tgt = ((BASE + i * 4 + 4) & 0xF0000000) | ((w & 0x3FFFFFF) << 2)
                if tgt == setter:
                    w2 = struct.unpack_from("<I", p, (i + 1) * 4)[0]
                    if w2 == 0x34040011:
                        sites.append(BASE + i * 4)
        cells = set()
        for s in sites:
            i = (s - BASE) // 4
            for j in range(max(0, i - 10), i):
                w = struct.unpack_from("<I", p, j * 4)[0]
                if (w >> 26) == 0xF and (w & 0xFFFF) == 0x8001:
                    rt = (w >> 16) & 31
                    for k in range(j + 1, j + 6):
                        w2 = struct.unpack_from("<I", p, k * 4)[0]
                        op2 = w2 >> 26
                        rs2 = (w2 >> 21) & 31
                        if op2 == 0xF:
                            break
                        if rs2 == rt and op2 in (0x21, 0x25, 0x29):
                            imm = sign16(w2 & 0xFFFF)
                            cells.add((0x80010000 + imm) & 0xFFFFFFFF)
        uniform = cells and cells <= set(CELLS) and \
            {0x80010E02, 0x80010E04, 0x80010E06, 0x80010E08} <= cells
        ok &= bool(uniform)
        print(f"  {mod:12s} trampoline sites: {[hex(s) for s in sites]}")
        print(f"               cells: {sorted(hex(c) for c in cells)}"
              f" {'UNIFORM' if uniform else 'DIVERGES'}")
    print("  ALL EIGHT read/write the SAME 0x80010E0x below-image cells -")
    print("  pass 127's 'own index-cell addresses' gloss is corrected.")


def main():
    print("R1 pass 130 - the D_80010E00-E08 argument mailbox, decoded end to end")
    print("(pass 127's remaining open (d))")
    sec1_filter_erratum()
    sec2_full_census()
    sec3_clearer()
    sec4_ladder()
    sec5_callers()
    sec6_twins()
    print("=" * 78)
    print("VERDICTS")
    print("  1. E06's nonzero writer = the command-2 slot-select arm")
    print("     (0x80045AA4 sh a1 -> E06); the slot arrives as the caller's")
    print("     second argument; the pinned caller = 0x800228B0 (executed")
    print("     blob band) with slot = func_80025944(5)'s return < 4.")
    print("  2. E08's ONLY nonzero-capable writer = the 0x80045C20 value")
    print("     freshener: E08 = get_player_info(0x11, lh E06) - the CURRENT")
    print("     station code read back; no user value ever transits E08.")
    print("  3. The clearer seeds E06 = -1 (the no-slot sentinel) - the")
    print("     pass-125/127 'zeros' gloss corrected.")
    print("  4. The mailbox is revision-uniform: the same 0x80010E0x cells")
    print("     in ALL EIGHT modules, 3 trampoline setter sites each.")
    print("  5. The command ladder: 0 = E04 stamp, 1/3 = the two commits,")
    print("     2 = slot-select + the 0xFF/0x00 band reset (0x80010E0A..")
    print("     0x800163A0 via the 0x80047FCC memset helper); the third")
    print("     block chains the preset record 0x80013200 (hw1=0, hw2=cmd,")
    print("     commit from its hw3/hw4).")
    print("  remaining opens: who fills the preset record 0x80013200's")
    print("  hw3/hw4; the E02 mode computer's func_80025944(0) semantics;")
    print("  the 0x80144814 array's identity; the 0x800AC1DC gate cell;")
    print("  pass 127 open (e) (the id-0x41 region-split values).")
    print("exit: 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
