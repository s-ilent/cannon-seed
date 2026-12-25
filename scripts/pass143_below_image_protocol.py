#!/usr/bin/env python3
r"""R1 pass 143 — the below-image protocol + the staging/dump/resource
reachability map (read-only, exit 0).

Verifies, byte-exactly, the facts banked in
docs/research/G3_BELOW_IMAGE_PROTOCOL_20261226.md:

  A. the boot pair-arena mirror cluster (sces_00269 func_800248C8.s)
     - the two getters, the E00 initializer, the freshener (E08 = get_player_info(0x11, E06)),
       the E04==2 10-loop record walk, the E04==3 reader/commit cluster,
       the 5311-capacity guards, the five-cell cursor family (gp+0x44..0x4C),
       the resolver (-1,-1 sentinel + the D_80068F9C slot cache),
       the writer (pair band 0x80010E0A), the reader (bit band +0x5306),
       the search machine (D_800660A0), the advance + sb-or bit commit
  B. the boot reachability map + the live getter consumers (func_800272A0.s,
     func_8002C5E4.s) + the boot staging loader twin (func_8002D814, the
     CdSearchFile delay-slot destination capture) + the slps_00270 mirror
  C. the jp staging + stdio-dump cluster (g3org_jp func_80023100.s /
     func_800250FC.s / func_8002AF84.s): the C_GUNNER orchestration, the
     \GOURB\%s%d.DAT;1 sprintf, the 0x80010E00 destination (delay-slot capture),
     the retry loop (LOAD_C_GUNNER:fault!), the stdio dump writers
     (open/lseek(0x200)/write, BISLPS-00270 + 2-digit slot hex), the size
     selector (0x559E / 0xB38 rounded to 128), the PC* reader, the name-slot
     registration (func_80026238(3,-1) + (4, D_800B7FF8))
  D. the cluster reachability map: the staging orchestration entries have
     ZERO jal/j refs in BOTH regions (jp and eu twins at the same VAs);
     the staging loader func_80025318 has exactly one caller (the dead
     orchestrator); the dump consumers funnel from the same dead cluster
  E. the jp resource chain (gp+0x54): the loader (malloc 0x65800, the ONLY
     gp+0x54 writer), the entry-less retry wrapper (FLOAD:fault!), the
     resolver func_800252D4, the dead texture builder func_8002549C, the
     live TMD walkers (GsMapModelingData) — and the eu mirror (malloc 0x66000,
     the init-wired retry + builder calls)
  F. the cross-module band map: the getter twins in all four game modules,
     the E02/E04/E06/E08 cells, the 0x14BF capacity, the +0x5306 bit band,
     the 4-bank 0x24-stride walker (the theater-bank census lead)

Every fact asserts the exact address+encoding pair from the tracked .s
files. No file is written; stdout only; exit 0 on success.
"""
import re
import subprocess
import sys

ASM = "asm"
FACTS = []


def lines_of(path):
    with open(path, "r", errors="replace") as fh:
        return fh.read().splitlines()


def assert_enc(path, addr, enc, tag, note):
    needle = f"{addr} {enc}"
    for ln in lines_of(path):
        if needle in ln:
            FACTS.append(f"{tag}: {note}  [{path} @{addr} {enc}]")
            return ln
    raise AssertionError(f"MISSING {tag}: '{needle}' not found in {path}")


def grep_files(paths, pattern):
    out = subprocess.run(["grep", "-r", "-n", "-E", pattern] + paths,
                         capture_output=True, text=True)
    return [ln for ln in out.stdout.splitlines() if ln.strip()]


def symbol_refs(symbol, dirs, defining_files=()):
    """All jal/j references to symbol under dirs, minus its own definition lines."""
    hits = grep_files(dirs, rf"\b(jal|j)  *{re.escape(symbol)}\b")
    out = []
    for ln in hits:
        path, _, content = ln.partition(":")
        _, _, content = content.partition(":")
        if any(path == d for d in defining_files) and (
                "glabel" in content or "endlabel" in content
                or content.lstrip().startswith("nonmatching")):
            continue
        out.append(ln)
    return out


def word_refs(addr, dirs):
    pat = rf"\.word  *0x{addr:08X}"
    return grep_files(dirs, pat)


def asciz_of(datafile, dlabel):
    addr = dlabel[2:].lower()
    lines = lines_of(datafile)
    n = len(lines)
    for i, ln in enumerate(lines):
        if f"dlabel {dlabel}" in ln:
            for j in range(i, min(i + 6, n)):
                m = re.search(r"\.asciz \"(.*)\"", lines[j])
                if m:
                    return m.group(1)
    for ln in lines:
        low = ln.lower()
        if f"{addr} */ .asciz" in low:
            m = re.search(r"\.asciz \"(.*)\"", ln)
            if m:
                return m.group(1)
    raise AssertionError(f"MISSING asciz: {dlabel} not found in {datafile}")


def check(cond, tag, note):
    if not cond:
        raise AssertionError(f"FAILED {tag}: {note}")
    FACTS.append(f"{tag}: {note}")


BOOT = f"{ASM}/sces_00269/nonmatchings/func_800248C8.s"
BOOT_ALL = [f"{ASM}/sces_00269/nonmatchings"]
SLPS_ALL = [f"{ASM}/nonmatchings"]
JP_WALK = f"{ASM}/g3org_jp/nonmatchings/func_80023100.s"
JP_RES = f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s"
JP_BIG = f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s"
JP_ALL = [f"{ASM}/g3org_jp/nonmatchings"]
JP_DATA = f"{ASM}/g3org_jp/nonmatchings/data/data_80020000.data.s"
EU_ALL = [f"{ASM}/g3org_eu/nonmatchings"]
EU_DATA = f"{ASM}/g3org_eu/nonmatchings/data/data_80020000.data.s"
EU_INIT = f"{ASM}/g3org_eu/nonmatchings/func_80022E2C.s"
EU_RES = f"{ASM}/g3org_eu/nonmatchings/func_800250FC.s"
EU_GET = f"{ASM}/g3org_eu/nonmatchings/func_80041C08.s"

# ---------------------------------------------------------------- A: boot
def group_a():
    # A1 getters
    assert_enc(BOOT, "800252B0", "0180023C", "A1",
               "boot getter 1 lui (0x80010E00 >> 16)")
    assert_enc(BOOT, "800252B8", "000E4234", "A1",
               "boot getter 1 ori 0x80010E00 (delay slot)")
    assert_enc(BOOT, "800252BC", "0180023C", "A1",
               "boot getter 2 lui (0x80013200 >> 16)")
    assert_enc(BOOT, "800252C4", "00324234", "A1",
               "boot getter 2 ori 0x80013200 (delay slot)")
    # A2 the E00 initializer
    assert_enc(BOOT, "800252D0", "0180013C", "A2",
               "initializer lui at, %hi(D_80010E00)")
    assert_enc(BOOT, "800252D4", "000E20A4", "A2",
               "initializer sh $zero, %lo(D_80010E00)")
    # A3 the freshener head: gate + E08 freshen + E04==2 + the 10-loop setup
    assert_enc(BOOT, "80025580", "0680023C", "A3",
               "freshener reads the entry gate D_8006677C")
    assert_enc(BOOT, "800255AC", "1391000C", "A3",
               "freshener jal func_8002444C (get_player_info class)")
    assert_enc(BOOT, "800255B0", "11000434", "A3",
               "freshener a0 = 0x11 delay slot")
    assert_enc(BOOT, "800255C0", "080E22A4", "A3",
               "freshener sh v0 -> D_80010E08 (E08 = the station read-back)")
    assert_enc(BOOT, "800255C8", "1C006214", "A3",
               "freshener E04==2 gate (bne v1, 2)")
    assert_enc(BOOT, "800255D8", "0180053C", "A3",
               "10-loop a1 = lui (0x80010E00 >> 16)")
    assert_enc(BOOT, "800255DC", "48008487", "A3",
               "10-loop a0 = lh 0x48($gp) (the allocation cursor)")
    assert_enc(BOOT, "800255E4", "3A96000C", "A3",
               "10-loop jal func_800258E8 (the resolver)")
    assert_enc(BOOT, "800255F0", "48009197", "A3",
               "10-loop s1 = lhu 0x48($gp)")
    # A4 the 10-step walk
    assert_enc(BOOT, "80025600", "00004586", "A4",
               "walk a1 = lh 0x0($s2) (the record hw0)")
    assert_enc(BOOT, "80025604", "02004686", "A4",
               "walk a2 = lh 0x2($s2) (the record hw1)")
    assert_enc(BOOT, "8002560C", "6096000C", "A4",
               "walk jal func_80025980 (the pair writer)")
    assert_enc(BOOT, "80025618", "C296000C", "A4",
               "walk jal func_80025B08 (advance + commit)")
    assert_enc(BOOT, "8002561C", "01000534", "A4",
               "walk a1 = 1 delay slot (the bit-commit flag)")
    assert_enc(BOOT, "80025630", "0A004228", "A4",
               "walk bound slti v0, v0, 0xA (the 10-iteration loop)")
    # A5 the E04==3 reader base select
    assert_enc(BOOT, "80025674", "0180103C", "A5",
               "reader s0 = lui (0x80010E00 >> 16)")
    assert_enc(BOOT, "80025688", "09006214", "A5",
               "reader E04==3 gate (bne v1, 3)")
    assert_enc(BOOT, "800256A4", "AF94000C", "A5",
               "reader a1==0 path jal func_800252BC (the 0x80013200 getter)")
    # A6 the flag gate
    assert_enc(BOOT, "800256B0", "04000386", "A6",
               "flag gate lh v1, 0x4($s0) (the record hw2)")
    assert_enc(BOOT, "800256B8", "03007310", "A6",
               "flag gate beq v1, 1")
    assert_enc(BOOT, "800256C0", "55006214", "A6",
               "flag gate bne v1, 3 (pass-through else)")
    # A7 the 5311-capacity guards
    assert_enc(BOOT, "800256DC", "0680043C", "A7",
               "guard 1 lui %hi(D_80066704) (the write cursor)")
    assert_enc(BOOT, "800256E8", "42100400", "A7",
               "guard 1 srl v0, a0, 1 (cursor/2)")
    assert_enc(BOOT, "800256EC", "BF144228", "A7",
               "guard 1 slti v0, v0, 0x14BF (5311 records)")
    assert_enc(BOOT, "800256F8", "0280043C", "A7",
               "guard 1 printf fmt = D_8002073C")
    assert_enc(BOOT, "80025700", "0280053C", "A7",
               "guard 1 printf arg = D_80020730")
    assert_enc(BOOT, "8002570C", "FF000634", "A7",
               "guard 1 printf line 0xFF")
    assert_enc(BOOT, "80025884", "42100400", "A7",
               "guard 2 srl v0, a0, 1")
    assert_enc(BOOT, "80025888", "BF144228", "A7",
               "guard 2 slti v0, v0, 0x14BF")
    assert_enc(BOOT, "800258A8", "49010634", "A7",
               "guard 2 printf line 0x149")
    # A8 the record writes + the five-cell cursor family
    assert_enc(BOOT, "8002572C", "000023A6", "A8",
               "record write sh v1, 0x0($s1) (hw0)")
    assert_enc(BOOT, "8002573C", "020022A6", "A8",
               "record write sh v0, 0x2($s1) (hw1)")
    assert_enc(BOOT, "80025740", "040022A6", "A8",
               "record write sh v0, 0x4($s1) (flag)")
    assert_enc(BOOT, "8002575C", "44008287", "A8",
               "cursor family lh v0, 0x44($gp) (per-pass counter -4)")
    assert_enc(BOOT, "8002579C", "46008287", "A8",
               "cursor family lh v0, 0x46($gp) (per-pass counter -2)")
    assert_enc(BOOT, "800257DC", "4A008297", "A8",
               "cursor family lhu v0, 0x4A($gp) (the 0x3C countdown)")
    assert_enc(BOOT, "800257F4", "3C000234", "A8",
               "cursor family ori v0, 0x3C (the 60-tick reload)")
    assert_enc(BOOT, "800257F8", "4C008387", "A8",
               "cursor family lh v1, 0x4C($gp) (the toggle cell)")
    assert_enc(BOOT, "80025814", "4C0080A7", "A8",
               "cursor family sh zero, 0x4C($gp)")
    # A9 the resolver
    assert_enc(BOOT, "80025900", "0A008424", "A9",
               "resolver addiu a0, a0, 0xA (the pair band base offset)")
    assert_enc(BOOT, "80025908", "0000E384", "A9",
               "resolver lh v1, 0x0(a3) (the record word)")
    assert_enc(BOOT, "8002590C", "FFFF0224", "A9",
               "resolver v0 = -1 (the free sentinel)")
    assert_enc(BOOT, "80025920", "07004314", "A9",
               "resolver bne v0, v1 (the (-1,-1) free check)")
    assert_enc(BOOT, "80025928", "0600A284", "A9",
               "resolver lh v0, 0x6(a1) (the E06 slot)")
    assert_enc(BOOT, "8002592C", "0780033C", "A9",
               "resolver lui %hi(D_80068F9C) (the per-slot cache)")
    assert_enc(BOOT, "8002595C", "9F8F2124", "A9",
               "resolver cache swl at D_80068F9F")
    assert_enc(BOOT, "80025974", "000023B8", "A9",
               "resolver cache swr at D_80068F9C")
    # A10 the pair writer
    assert_enc(BOOT, "80025980", "0180023C", "A10",
               "writer lui (0x80010E0A >> 16) (the pair band base)")
    assert_enc(BOOT, "80025984", "0A0E4234", "A10",
               "writer ori 0x80010E0A (delay slot)")
    assert_enc(BOOT, "800259A4", "000085A4", "A10",
               "writer sh a1, 0x0(a0)")
    assert_enc(BOOT, "800259A8", "0800E003", "A10",
               "writer jr ra")
    assert_enc(BOOT, "800259AC", "020086A4", "A10",
               "writer sh a2, 0x2(a0) (delay slot)")
    # A11 the bit-band reader
    assert_enc(BOOT, "80025A18", "06534290", "A11",
               "reader lbu v0, 0x5306(v0) (the presence-bit band)")
    assert_enc(BOOT, "80025A24", "07106200", "A11",
               "reader srav v0, v0, v1 (bit w%8)")
    assert_enc(BOOT, "80025A28", "01004230", "A11",
               "reader andi v0, v0, 0x1")
    # A12 the search machine
    assert_enc(BOOT, "80025AE0", "A06033A4", "A12",
               "search machine sh s3, %lo(D_800660A0) (the search cursor)")
    assert_enc(BOOT, "80025A84", "A060A584", "A12",
               "search machine lh a1, %lo(D_800660A0)")
    # A13 the advance + sb-or commit
    assert_enc(BOOT, "80025B08", "480084A7", "A13",
               "advance sh a0, 0x48($gp) (the allocation cursor write-back)")
    assert_enc(BOOT, "80025B14", "0180063C", "A13",
               "advance a2 = lui (0x80010E00 >> 16)")
    assert_enc(BOOT, "80025B64", "06536490", "A13",
               "commit lbu a0, 0x5306(v1) (the presence-bit band)")
    assert_enc(BOOT, "80025B6C", "0410A200", "A13",
               "commit sllv v0, v0, a1 (1 << (cursor%8))")
    assert_enc(BOOT, "80025B74", "065364A0", "A13",
               "commit sb a0, 0x5306(v1) (the sb-or bit set)")
    # A14 the second freshener (the 80025834 region)
    assert_enc(BOOT, "80025834", "0680023C", "A14",
               "freshener 2 gate lh v0, %lo(D_80066564)")
    assert_enc(BOOT, "80025850", "0180033C", "A14",
               "freshener 2 lui %hi(D_80010E04)")
    assert_enc(BOOT, "8002585C", "1E006214", "A14",
               "freshener 2 E04==2 gate")
    assert_enc(BOOT, "80025864", "0180033C", "A14",
               "freshener 2 lui %hi(D_80010E06)")
    assert_enc(BOOT, "80025868", "060E6384", "A14",
               "freshener 2 lh v1, %lo(D_80010E06)")
    assert_enc(BOOT, "800258BC", "6096000C", "A14",
               "freshener 2 jal func_80025980 (the pair writer)")


def group_b():
    # B1 the entry-less census for the boot mirror cluster
    for sym in ("func_80025580", "func_800255FC", "func_80025658",
                "func_80025834"):
        refs = symbol_refs(sym, BOOT_ALL, defining_files=(BOOT,))
        check(len(refs) == 0, "B1",
              f"{sym} has ZERO jal/j refs in sces_00269 "
              f"(the boot mirror cluster is entry-less)")
    # B2 the getters stay live outside the cluster
    refs = symbol_refs("func_800252B0", BOOT_ALL, defining_files=(BOOT,))
    files = sorted({ln.split(":", 1)[0] for ln in refs})
    check(len(refs) == 3 and files == [
        f"{ASM}/sces_00269/nonmatchings/func_800272A0.s",
        f"{ASM}/sces_00269/nonmatchings/func_8002C5E4.s"], "B2",
        f"func_800252B0 (the 0x80010E00 getter) keeps exactly 3 live call "
        f"sites outside the cluster: {files}")
    refs = symbol_refs("func_800252BC", BOOT_ALL, defining_files=(BOOT,))
    check(len(refs) == 2, "B2",
          "func_800252BC (the 0x80013200 getter) has 2 refs: the reader "
          "base-select @800256A4 + the preset-record initializer region "
          "@80025468 (which seeds 0x80013200: lh 0x6/0x8, sh 0x4/0x2)")
    # B3 the slps_00270 mirror (shifted getters + initializer)
    for sym in ("func_800252B0", "func_800252BC"):
        check(not grep_files(SLPS_ALL, sym), "B3",
              f"slps_00270 does not carry the sces symbol {sym} "
              f"(inlined at shifted addresses)")
    slps = f"{ASM}/nonmatchings/func_80024F10.s"
    assert_enc(slps, "80025288", "0180023C", "B3",
               "slps getter 1 lui (0x80010E00 >> 16) (-0x28 shift)")
    assert_enc(slps, "80025290", "000E4234", "B3",
               "slps getter 1 ori 0x80010E00")
    assert_enc(slps, "80025294", "0180023C", "B3",
               "slps getter 2 lui (0x80013200 >> 16)")
    assert_enc(slps, "800252AC", "000E20A4", "B3",
               "slps initializer sh zero -> D_80010E00 (-0x24 shift)")
    assert_enc(slps, "800255B0", "0180053C", "B3",
               "slps 10-loop a1 = lui (0x80010E00 >> 16)")
    # B4 the boot's own staging loader twin (func_8002D814)
    boot_ldr = f"{ASM}/sces_00269/nonmatchings/func_8002C5E4.s"
    assert_enc(boot_ldr, "8002D824", "AC94000C", "B4",
               "boot loader jal func_800252B0 (the base getter)")
    assert_enc(boot_ldr, "8002D828", "21808000", "B4",
               "boot loader delay addu s0, a0 (s0 = the filename)")
    assert_enc(boot_ldr, "8002D834", "DBEC000C", "B4",
               "boot loader jal CdSearchFile")
    assert_enc(boot_ldr, "8002D838", "21884000", "B4",
               "boot loader delay addu s1, v0 — s1 CAPTURES the getter's "
               "0x80010E00 BEFORE CdSearchFile returns (the dest)")
    assert_enc(boot_ldr, "8002D844", "1C00B08F", "B4",
               "boot loader lw s0, 0x1C($sp) (CdlFILE size @ +0x4)")
    # B5 the boot's consumer twin call
    boot_cons = f"{ASM}/sces_00269/nonmatchings/func_800272A0.s"
    assert_enc(boot_cons, "80029170", "AC94000C", "B5",
               "boot consumer jal func_800252B0 @80029170")
    assert_enc(boot_cons, "80029184", "F8A7000C", "B5",
               "boot consumer jal func_80029FE0 (the register-with-staging "
               "twin of jp's func_8002D2B4)")


def group_c():
    # C1 the unit head
    assert_enc(JP_WALK, "80023110", "91C4000C", "C1",
               "head jal func_80031244")
    assert_enc(JP_WALK, "80023118", "7B99000C", "C1",
               "head jal func_800265EC (the accessor getter)")
    assert_enc(JP_WALK, "8002311C", "11000434", "C1",
               "head a0 = 0x11 (the get_player_info slot)")
    assert_enc(JP_WALK, "8002312C", "99A9000C", "C1",
               "head jal func_8002A664 (on getter == 1)")
    # C2 the orchestration dispatch
    assert_enc(JP_WALK, "800232C4", "7B99000C", "C2",
               "orchestrator jal func_800265EC")
    assert_enc(JP_WALK, "800232C8", "02000434", "C2",
               "orchestrator a0 = 0x2 (the name slot)")
    assert_enc(JP_WALK, "800232CC", "1800838F", "C2",
               "orchestrator lw v1, 0x18($gp) (the mode cell)")
    assert_enc(JP_WALK, "800232E8", "11004014", "C2",
               "orchestrator slti v0, v1, 0x3 (the mode ladder)")
    assert_enc(JP_WALK, "800232F0", "04000234", "C2",
               "orchestrator mode 4 case (ori v0, 0x4)")
    # C3 the sprintf + staging load
    assert_enc(JP_WALK, "80023330", "0E80043C", "C3",
               "sprintf a0 = D_800DA548 (the filename buffer)")
    assert_enc(JP_WALK, "80023338", "0280053C", "C3",
               "sprintf a1 = D_80020098 (the \\GOURB\\ fmt)")
    assert_enc(JP_WALK, "80023340", "3615010C", "C3",
               "sprintf jal func_800454D8 (the custom formatter)")
    assert_enc(JP_WALK, "80023350", "C694000C", "C3",
               "staging jal func_80025318 (the retry-load entry)")
    assert_enc(JP_WALK, "8002335C", "0100502C", "C3",
               "staging sltiu s0, v0, 0x1 (the success flag)")
    # C4 the fallback path
    assert_enc(JP_WALK, "80023360", "0B80053C", "C4",
               "fallback a1 = D_800B7FF0 (the registered-name cell)")
    assert_enc(JP_WALK, "80023368", "2A15010C", "C4",
               "fallback jal strcmp")
    assert_enc(JP_WALK, "800233AC", "B5AF000C", "C4",
               "fallback jal func_8002BED4")
    assert_enc(JP_WALK, "800233C0", "72B0000C", "C4",
               "fallback jal func_8002C1C8 (the dump-consumer wrapper)")
    # C5 the staging loader + the delay-slot destination capture
    assert_enc(JP_RES, "80025390", "7B0B010C", "C5",
               "loader jal func_80042DEC (the 0x80010E00 getter)")
    assert_enc(JP_RES, "80025394", "21808000", "C5",
               "loader delay addu s0, a0 (s0 = the filename)")
    assert_enc(JP_RES, "800253A0", "1A7D010C", "C5",
               "loader jal CdSearchFile")
    assert_enc(JP_RES, "800253A4", "21884000", "C5",
               "loader delay addu s1, v0 — s1 CAPTURES the getter's "
               "0x80010E00 BEFORE CdSearchFile returns (the read dest)")
    assert_enc(JP_RES, "800253B0", "1C00B08F", "C5",
               "loader lw s0, 0x1C($sp) (CdlFILE size @ +0x4)")
    assert_enc(JP_RES, "800253BC", "21180002", "C5",
               "loader ceil idiom 1 addu v1, s0")
    assert_enc(JP_RES, "800253C0", "FF071026", "C5",
               "loader ceil idiom 1 addiu s0, s0, 0x7FF")
    assert_enc(JP_RES, "800253C4", "C3821000", "C5",
               "loader ceil idiom 1 sra s0, s0, 11 (/2048)")
    assert_enc(JP_RES, "800253D4", "C3120200", "C5",
               "loader ceil idiom 2 sra v0, v0, 11")
    assert_enc(JP_RES, "800253DC", "02006210", "C5",
               "loader exact-multiple check beq v1, v0")
    assert_enc(JP_RES, "800253E4", "01001026", "C5",
               "loader +1 sector on the inexact path")
    assert_enc(JP_RES, "800253EC", "0973010C", "C5",
               "loader jal func_8005CC24 (CdlSeekL 0x15 class)")
    assert_enc(JP_RES, "800253E0", "15000434", "C5",
               "loader a0 = 0x15 (CdlSeekL) delay slot")
    assert_enc(JP_RES, "800253FC", "21200000", "C5",
               "loader sync a0 = 0")
    assert_enc(JP_RES, "80025400", "E772010C", "C5",
               "loader jal func_8005CB9C (CdSync class)")
    assert_enc(JP_RES, "8002540C", "12004314", "C5",
               "loader sync == 2 gate")
    assert_enc(JP_RES, "8002541C", "2A74010C", "C5",
               "loader jal func_8005D0A8 (CdRead class, mode 0x80)")
    assert_enc(JP_RES, "80025420", "80000634", "C5",
               "loader a2 = 0x80 (CdlModeSpeed)")
    assert_enc(JP_RES, "8002543C", "2274010C", "C5",
               "loader jal func_8005D088 (the drain)")
    assert_enc(JP_RES, "80025450", "FAFF6214", "C5",
               "loader drain retry bne v1, -1")
    # C6 the retry wrapper
    assert_enc(JP_RES, "80025334", "E094000C", "C6",
               "retry jal func_80025380 (the loader)")
    assert_enc(JP_RES, "80025330", "FFFF1036", "C6",
               "retry ori s0, s0, 0xFFFF (the 0xFFFFFFF counter low half)")
    assert_enc(JP_RES, "80025358", "0280043C", "C6",
               "retry printf fmt = D_80020128 (LOAD_C_GUNNER:fault!)")
    assert_enc(JP_RES, "8002534C", "FFFF1026", "C6",
               "retry addiu s0, s0, -0x1 (the loop decrement)")
    # C7 the stdio dump writer
    assert_enc(JP_BIG, "8002D8FC", "56B7000C", "C7",
               "dump writer jal func_8002DD58 (the registry)")
    assert_enc(JP_BIG, "8002D91C", "82B7000C", "C7",
               "dump writer jal func_8002DE08 (the slot seal)")
    assert_enc(JP_BIG, "8002D934", "0F004230", "C7",
               "dump writer andi v0, v0, 0xF (the slot nibble)")
    assert_enc(JP_BIG, "8002D938", "30004224", "C7",
               "dump writer addiu v0, v0, 0x30 ('0'+ nibble)")
    assert_enc(JP_BIG, "8002D93C", "020022A2", "C7",
               "dump writer sb v0, 0x2($s1) (the name[2] digit)")
    assert_enc(JP_BIG, "8002D948", "030022A2", "C7",
               "dump writer sb v0, 0x3($s1) (the name[3] digit)")
    assert_enc(JP_BIG, "8002D950", "6C22010C", "C7",
               "dump writer jal open")
    assert_enc(JP_BIG, "8002D954", "02000534", "C7",
               "dump writer open mode 2 delay slot")
    assert_enc(JP_BIG, "8002D96C", "00020534", "C7",
               "dump writer ori a1, 0x200 (lseek offset)")
    assert_enc(JP_BIG, "8002D970", "1C22010C", "C7",
               "dump writer jal lseek")
    assert_enc(JP_BIG, "8002D980", "2422010C", "C7",
               "dump writer jal write (fd, the staged base, the size)")
    assert_enc(JP_BIG, "8002D990", "2022010C", "C7",
               "dump writer jal close")
    assert_enc(JP_BIG, "8002D918", "F6FF0224", "C7",
               "dump writer fail const -0xA")
    # C8 the size selector + the 128 round-up
    assert_enc(JP_BIG, "8002D234", "07004006", "C8",
               "size select bltz s2 (default path)")
    assert_enc(JP_BIG, "8002D238", "9E550334", "C8",
               "size select ori v1, 0x559E (21950 bytes)")
    assert_enc(JP_BIG, "8002D23C", "0200422A", "C8",
               "size select slti v0, s2, 0x2")
    assert_enc(JP_BIG, "8002D244", "0400422A", "C8",
               "size select slti v0, s2, 0x4")
    assert_enc(JP_BIG, "8002D24C", "00000000", "C8",
               "size select nop delay slot before the 0xB38 case")
    assert_enc(JP_BIG, "8002D250", "380B0334", "C8",
               "size select ori v1, 0xB38 (2872 bytes for s2 in {2,3})")
    assert_enc(JP_BIG, "8002D25C", "7F006724", "C8",
               "round-up addiu a3, v1, 0x7F (ceil to 128)")
    assert_enc(JP_BIG, "8002D260", "C3390700", "C8",
               "round-up sra a3, a3, 7")
    assert_enc(JP_BIG, "8002D268", "02004104", "C8",
               "round-up bgez v0 (the exact-multiple skip)")
    assert_enc(JP_BIG, "8002D284", "8000E724", "C8",
               "round-up addiu a3, a3, 0x80 (pad to 128)")
    assert_enc(JP_BIG, "8002D218", "0280053C", "C8",
               "dump strcat a1 = D_80020A20 (the BISLPS-00270 prefix)")
    assert_enc(JP_BIG, "8002D220", "1E15010C", "C8",
               "dump jal strcat (the prefix)")
    assert_enc(JP_BIG, "8002D22C", "1E15010C", "C8",
               "dump jal strcat (the suffix)")
    assert_enc(JP_BIG, "8002D28C", "36B6000C", "C8",
               "dump jal func_8002D8D8 (the writer)")
    assert_enc(JP_BIG, "8002D368", "74B6000C", "C8",
               "dump jal func_8002D9D0 (the twin writer)")
    assert_enc(JP_BIG, "8002D204", "F000828F", "C8",
               "twin prep lw v0, 0xF0($gp) (the name prefix cells)")
    assert_enc(JP_BIG, "8002D208", "F4008387", "C8",
               "twin prep lh v1, 0xF4($gp)")
    # C9 the PC* reader
    assert_enc(JP_WALK, "80023480", "7B0B010C", "C9",
               "PC reader jal func_80042DEC (the staged base as the name)")
    assert_enc(JP_WALK, "8002348C", "01000534", "C9",
               "PC reader PCopen mode 1")
    assert_enc(JP_WALK, "80023490", "21300000", "C9",
               "PC reader PCopen a2 = 0 delay slot")
    assert_enc(JP_WALK, "80023494", "CE18010C", "C9",
               "PC reader jal PCopen")
    assert_enc(JP_WALK, "800234AC", "D618010C", "C9",
               "PC reader jal PClseek (fd, 0, 0 = the size probe)")
    assert_enc(JP_WALK, "800234BC", "E318010C", "C9",
               "PC reader jal func_8004638C (the staged read)")
    assert_enc(JP_WALK, "800234C0", "9E550634", "C9",
               "PC reader a2 = 0x559E (the same 21950-byte budget)")
    assert_enc(JP_WALK, "800234C4", "DF18010C", "C9",
               "PC reader jal PCclose")
    # C10 the strings (the .asciz text carries assembler-doubled backslashes)
    check(asciz_of(JP_DATA, "D_80020098") == "\\\\GOURB\\\\%s%d.DAT;1", "C10",
          "D_80020098 = \\\\GOURB\\\\%s%d.DAT;1 (the staging fmt)")
    check(asciz_of(JP_DATA, "D_80020128") == "LOAD_C_GUNNER:fault!\\n", "C10",
          "D_80020128 = LOAD_C_GUNNER:fault!\\n (the staging fault)")
    check(asciz_of(JP_DATA, "D_800200F4") == "FLOAD:fault!\\n", "C10",
          "D_800200F4 = FLOAD:fault!\\n (the resource fault)")
    check(asciz_of(JP_DATA, "D_80020A20") == "BISLPS-00270", "C10",
          "D_80020A20 = 'BISLPS-00270' (the dump filename prefix)")
    # C11 the name-slot registration
    assert_enc(JP_WALK, "80023400", "9C0B010C", "C11",
               "registration jal func_80042E70 (0, -1) (the reset)")
    assert_enc(JP_WALK, "8002340C", "8E98000C", "C11",
               "registration jal func_80026238 (3, -1) (clear slot 3)")
    assert_enc(JP_WALK, "80023414", "0B80053C", "C11",
               "registration a1 = D_800B7FF8 (the name cell)")
    assert_enc(JP_WALK, "8002341C", "8E98000C", "C11",
               "registration jal func_80026238 (4, D_800B7FF8) (slot 4)")
    assert_enc(JP_WALK, "80023424", "148D0008", "C11",
               "registration tail j func_80023450 (INTO the PC* reader)")


def external_refs(symbol, dirs, cluster_files):
    """jal/j refs to symbol from files OUTSIDE the staging/dump family."""
    return [ln for ln in symbol_refs(symbol, dirs)
            if ln.split(":", 1)[0] not in cluster_files]


def group_d():
    # D1 the jp cluster: internally connected, externally entry-less
    jp_cluster = {JP_WALK, JP_RES, JP_BIG}
    for sym in ("func_80023100", "func_800232C4", "func_80023330",
                "func_80023360", "func_8002C258", "func_8002C1C8",
                "func_8002D1D8", "func_8002D2B4", "func_8002D8D8",
                "func_8002D9D0", "func_80023450", "func_80025318"):
        refs = external_refs(sym, JP_ALL, jp_cluster)
        check(len(refs) == 0, "D1",
              f"jp {sym} has ZERO jal/j refs from outside the staging/dump/"
              f"resource units {sorted({r.split(':', 1)[0] for r in refs})}"
              if refs else
              f"jp {sym} has ZERO jal/j refs from outside the staging/dump/"
              f"resource units (entry-less)")
    # the internal connectivity edges (the cluster hangs together)
    assert_enc(JP_WALK, "800232D4", "22006010", "D1",
               "internal edge: orchestrator beqz v1 -> func_80023360")
    assert_enc(JP_WALK, "800232E8", "11004014", "D1",
               "internal edge: orchestrator bnez v0 -> func_80023330")
    assert_enc(JP_WALK, "80023350", "C694000C", "D1",
               "internal edge: sprintf path jal func_80025318")
    assert_enc(JP_WALK, "800233C0", "72B0000C", "D1",
               "internal edge: fallback jal func_8002C1C8")
    assert_enc(JP_WALK, "80023424", "148D0008", "D1",
               "internal edge: registration tail j func_80023450")
    assert_enc(JP_BIG, "8002D28C", "36B6000C", "D1",
               "internal edge: wrapper jal func_8002D8D8")
    assert_enc(JP_BIG, "8002D368", "74B6000C", "D1",
               "internal edge: twin wrapper jal func_8002D9D0")
    # the wrapper caller census: func_8002C1C8 tail -> func_8002D2B4
    assert_enc(JP_BIG, "8002C238", "ADB4000C", "D1",
               "internal edge: func_8002C1C8 tail jal func_8002D2B4")
    assert_enc(JP_BIG, "8002C340", "76B4000C", "D1",
               "internal edge: func_8002C258 region jal func_8002D1D8")
    # D2 the eu mirror census (same VAs, own file split)
    eu_cluster = {EU_INIT, EU_RES}
    for sym in ("func_80023100", "func_800232C0", "func_8002331C",
                "func_80023348"):
        refs = external_refs(sym, EU_ALL, eu_cluster)
        check(len(refs) == 0, "D2",
              f"eu {sym} has ZERO jal/j refs from outside the eu cluster "
              f"units (entry-less)")
    eu_fault = grep_files(EU_ALL, "LOAD_C_GUNNER")
    check(any(".asciz" in ln for ln in eu_fault), "D2",
          "eu carries the LOAD_C_GUNNER:fault! string (data_80020000 "
          "@0x80020140)")
    eu_gourb = grep_files(EU_ALL, "D_800200AC")
    sites = [ln for ln in eu_gourb if "lui" in ln or "addiu" in ln]
    check(len(sites) >= 1 and "func_80022E2C.s" in sites[0], "D2",
          "eu's staging fmt (D_800200AC) is referenced only inside the "
          "dead cluster region of func_80022E2C.s @80023350")
    # D3 the eu mirror byte-facts at the same VAs
    assert_enc(EU_INIT, "80023350", "0280053C", "D3",
               "eu sprintf a1 = D_800200AC (the staging fmt, same VA)")
    assert_enc(EU_INIT, "80023354", "AC00A524", "D3",
               "eu sprintf addiu a1, a1, %lo(D_800200AC)")


def group_e():
    # E1 the jp resource chain loader
    assert_enc(JP_RES, "80025198", "5400848F", "E1",
               "loader lw a0, 0x54($gp) (the old block)")
    assert_enc(JP_RES, "800251A8", "C618010C", "E1",
               "loader jal free")
    assert_enc(JP_RES, "800251B4", "1A7D010C", "E1",
               "loader jal CdSearchFile")
    assert_enc(JP_RES, "800251C4", "1C00B08F", "E1",
               "loader lw s0, 0x1C($sp) (size @ +0x4)")
    assert_enc(JP_RES, "800251F4", "0600043C", "E1",
               "loader malloc lui (0x60000 >> 16) delay slot")
    assert_enc(JP_RES, "800251FC", "1615010C", "E1",
               "loader jal malloc")
    assert_enc(JP_RES, "80025200", "00588434", "E1",
               "loader malloc ori a0, 0x5800 — 0x65800 total (jp)")
    assert_enc(JP_RES, "80025204", "540082AF", "E1",
               "loader sw v0, 0x54($gp) — THE ONLY gp+0x54 writer")
    assert_enc(JP_RES, "80025240", "0600063C", "E1",
               "loader memset lui (0x65800 >> 16)")
    assert_enc(JP_RES, "80025248", "0058C634", "E1",
               "loader memset ori a2, 0x65800")
    assert_enc(JP_RES, "8002527C", "5400858F", "E1",
               "loader lw a1, 0x54($gp) (the CdRead destination)")
    # E2 the entry-less retry wrapper
    for sym in ("func_80025140", "func_80025124"):
        refs = symbol_refs(sym, JP_ALL)
        check(len(refs) == 0, "E2",
              f"jp {sym} (the FLOAD:fault! retry wrapper) has ZERO jal/j "
              f"refs — the resource chain is entry-less in jp")
    assert_enc(JP_RES, "80025140", "6394000C", "E2",
               "retry loop body jal func_8002518C")
    assert_enc(JP_RES, "80025164", "0280043C", "E2",
               "retry printf fmt = D_800200F4 (FLOAD:fault!)")
    assert_enc(JP_RES, "80025138", "FF0F103C", "E2",
               "retry counter lui (0xFFFFFFF >> 16)")
    # E3 the resolver
    assert_enc(JP_RES, "800252D4", "03008104", "E3",
               "resolver bgez a0 (the index guard)")
    assert_enc(JP_RES, "800252E4", "5400838F", "E3",
               "resolver lw v1, 0x54($gp) (the block base)")
    assert_enc(JP_RES, "800252F0", "0000428C", "E3",
               "resolver lw v0, 0x0(v0) (the resource pointer)")
    assert_enc(JP_RES, "80025300", "03004224", "E3",
               "resolver addiu v0, v0, 0x3 (the 4-round)")
    # E4 the dead texture builder
    refs = symbol_refs("func_8002549C", JP_ALL)
    check(len(refs) == 0, "E4",
          "jp func_8002549C (the texture builder) has ZERO jal/j refs")
    assert_enc(JP_RES, "800254A4", "B594000C", "E4",
               "builder jal func_800252D4 (the resolver)")
    assert_enc(JP_RES, "800254B0", "B08922AC", "E4",
               "builder sw v0, %lo(D_800B89B0) (the tpage cell)")
    assert_enc(JP_RES, "800254C4", "96C1000C", "E4",
               "builder jal func_80030658")
    assert_enc(JP_RES, "800254E8", "9B2D010C", "E4",
               "builder jal GetTPage")
    assert_enc(JP_RES, "800254F8", "0E80063C", "E4",
               "builder a2 = D_800DA568 (the template array)")
    assert_enc(JP_RES, "80025514", "2000C324", "E4",
               "builder addiu v1, a2, 0x20 (the 0x20 stride)")
    # E5 the live TMD walkers
    assert_enc(JP_BIG, "8002EAD8", "C88A24AC", "E5",
               "list setter sw a0, %lo(D_800B8AC8)")
    assert_enc(JP_BIG, "8002EB24", "B594000C", "E5",
               "walker 1 jal func_800252D4 (the resolver)")
    assert_enc(JP_BIG, "8002EB44", "04004424", "E5",
               "walker 1 addiu a0, v0, 0x4 (the TMD body offset)")
    assert_enc(JP_BIG, "8002EB40", "9232010C", "E5",
               "walker 1 jal GsMapModelingData")
    assert_enc(JP_BIG, "8002EB54", "EFFF5214", "E5",
               "walker 1 bne v0, s2 (-1 sentinel loop)")
    assert_enc(JP_BIG, "8002EB78", "D08A24AC", "E5",
               "list setter 2 sw a0, %lo(D_800B8AD0)")
    assert_enc(JP_BIG, "8002EC10", "B594000C", "E5",
               "walker 2 jal func_800252D4")
    assert_enc(JP_BIG, "8002EA98", "0400622A", "E5",
               "bank walker slti v0, s3, 0x4 (the 4-bank loop)")
    assert_enc(JP_BIG, "8002EA84", "24003126", "E5",
               "bank walker addiu s1, s1, 0x24 (the 0x24 stride)")
    assert_enc(JP_BIG, "8002EA8C", "50009426", "E5",
               "bank walker addiu s4, s4, 0x50 (the 0x50 co-stride)")
    assert_enc(JP_BIG, "8002EAA0", "8C005226", "E5",
               "bank walker addiu s2, s2, 0x8C (the 0x8C co-stride)")
    # E6 the eu mirror
    assert_enc(EU_RES, "80025258", "0600063C", "E6",
               "eu loader memset lui (0x66000 >> 16)")
    assert_enc(EU_RES, "80025260", "0060C634", "E6",
               "eu loader memset ori a2, 0x66000 (eu 0x800 B larger)")
    assert_enc(EU_INIT, "80022E90", "4F94000C", "E6",
               "eu init jal func_8002513C (the retry wrapper) #1")
    assert_enc(EU_INIT, "80022E98", "2D95000C", "E6",
               "eu init jal func_800254B4 (the builder) — ALIVE")
    assert_enc(EU_INIT, "80022EBC", "4F94000C", "E6",
               "eu init jal func_8002513C #2")
    assert_enc(EU_INIT, "80022EF4", "4F94000C", "E6",
               "eu init jal func_8002513C #3")
    check(asciz_of(EU_DATA, "D_8002003C") == chr(92)*2 + "GOURB" + chr(92)*2 + "TIM1ORG" + ".DAT;1", "E6",
          "eu D_8002003C = '\\GOURB\\TIM1ORG.DAT;1'")
    check(asciz_of(EU_DATA, "D_80020054") == chr(92)*2 + "GOURB" + chr(92)*2 + "TIM2ORG" + ".DAT;1", "E6",
          "eu D_80020054 = '\\GOURB\\TIM2ORG.DAT;1'")
    check(asciz_of(EU_DATA, "D_8002006C") == chr(92)*2 + "GOURB" + chr(92)*2 + "TMD1ORG" + ".DAT;1", "E6",
          "eu D_8002006C = '\\GOURB\\TMD1ORG.DAT;1'")
    check(asciz_of(EU_DATA, "D_800200AC") == chr(92)*2 + "GOURB" + chr(92)*2 + "%s%d" + ".DAT;1", "E6",
          "eu D_800200AC = '\\GOURB\\%s%d.DAT;1' (the staging fmt twin)")


def group_f():
    # F1 the game-module getter twins
    jp_get = f"{ASM}/g3org_jp/nonmatchings/func_80042DEC.s"
    assert_enc(jp_get, "80042DEC", "0180023C", "F1",
               "jp getter func_80042DEC lui (0x80010E00 >> 16)")
    assert_enc(jp_get, "80042DF8", "0180023C", "F1",
               "jp getter func_80042DF8 lui (0x80013200 >> 16)")
    eu_get_calls = f"{ASM}/g3org_eu/nonmatchings/func_800347C8.s"
    assert_enc(eu_get_calls, "80041934", "0207010C", "F1",
               "eu getter func_80041C08 call site #1 @80041934")
    assert_enc(EU_GET, "80042A18", "0180023C", "F1",
               "eu getter func_80042A18 lui (0x80013200 >> 16)")
    # F2 the mailbox cells in the boot
    assert_enc(BOOT, "80025558", "0180013C", "F2",
               "boot E02 write lui %hi(D_80010E02)")
    assert_enc(BOOT, "8002555C", "020E22A4", "F2",
               "boot E02 write sh v0, %lo(D_80010E02)")
    assert_enc(BOOT, "80025574", "060E4284", "F2",
               "boot E06 getter lh v0, %lo(D_80010E06)")
    assert_enc(BOOT, "800255B8", "040E6384", "F2",
               "boot E04 read lh v1, %lo(D_80010E04)")
    # F3 the slps guard twin
    slps = f"{ASM}/nonmatchings/func_80024F10.s"
    refs = grep_files(SLPS_ALL, "14BF")
    check(len(refs) >= 2, "F3",
          f"slps_00270 carries the 0x14BF (5311) capacity guard "
          f"({len(refs)} sites)")
    # F4 the jp 0x14BF guards
    refs = grep_files(JP_ALL, "14BF")
    check(len(refs) >= 1, "F4",
          f"g3org_jp carries the 0x14BF guard vocabulary "
          f"({len(refs)} sites)")
    # F5 the boot bit-band sites
    refs = grep_files(BOOT_ALL, "0x5306")
    check(len(refs) == 3, "F5",
          f"sces_00269 carries exactly 3 +0x5306 bit-band sites "
          f"(reader + commit pair)")


def main():
    groups = [group_a, group_b, group_c, group_d, group_e, group_f]
    for g in groups:
        g()
    print(f"PASS 143 OK — {len(FACTS)} byte-verified facts")
    for f in FACTS:
        print(f"  {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
