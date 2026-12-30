#!/usr/bin/env python3
"""pass 157 - THE CLASS-0x30 FLYING-FLASH TICK + THE APPENDER FAMILY MAP of
g3org_jp (worklog fire 76 Next (1) = pass 156's Next (1)): the class-0x30
tick func_800378F0 (the SAME position integration f4 += f38 / f8 += f3C /
fC += f40 - no mode-word test, no gravity, no clamp - then jal func_8003793C
= the class-0x31 flash body: class 0x30 = a FLASH THAT KEEPS FLYING), the
velocity-halving helper func_80037D58 (a1's f38/f3C/f40 = a0's >> 1; the
0x80037D10 site calls it on the parent as it reclasses to 0x30), the SECOND
appender family func_80032EC4 (the D_800B91D0 gate, the 756 cap, the printf
"DOver flow Communication Buffer !" overflow, the 0x18-byte records with
rec+2 = lhu f30 ALWAYS - no f30 == 1 / 0x1C2 early-game split - rec+0x10 =
f12, rec+0x12 = f14, rec+0x14 = f16, rec+0x16 = 0; family 1 func_80032C60
writes rec+0x10 = f10 and rec+0x16 = 4), the EIGHT type thunks (func_80032
DB4 = 0x26, func_80032DE4 = 6, func_80032E04 = 0x24, func_80032E24 = 4,
func_80032E44 = 0x27, func_80032E64 = 7, func_80032E84 = 0x25, func_80032
EA4 = 5 - the class-0x31 flash renders type 4 (f26 == 0) / type 5), the
THIRD builder func_80032F98 (type 0xC, rec+0xC and rec+0x12 never written,
no live caller in the g3org_jp nonmatching band), the f5C script-cursor
band func_80037D80 ({gate, op} halfword rows over the SAME phase counter
D_800B90A0, func_80037E10 = the op executor at tick-table slot 0x28,
0x80037B98 at slot 0x29; func_80037D80 itself has no live caller), and the
g3org_eu twin func_80037510 (the word-identical 0x30 tick, -0x3D8 band
shift, jal func_8003755C = the flash twin).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. func_800378F0 (the class-0x30 tick, 0x48): v0/v1/a1 = lw f38/f3C/f40,
     a2/a3/t0 = lw f4/f8/fC; f4 = f38 + f4 -> sw, f8 = f3C + f8 -> sw,
     fC = f40 + fC -> sw (in the jal delay); jal func_8003793C(a0) - THE
     FLASH BODY RUNS AFTER THE INTEGRATION. No D_800B8E90 test, no gravity,
     no clamp - the 0x30 object keeps flying while it flashes.
  B. The tick table slot 0x30 = func_800378F0 (0x800974CC), slot 0x31 =
     func_8003793C (0x800974D0) - the 0x30 tick = the 0x31 tick PLUS the
     integration.
  C. func_80037D58(a0, a1): lw f38/f3C/f40 of a0, sra 1 each, sw into a1's
     f38/f3C/f40 - the velocity-halving helper (func_8003AD90's wave-B
     sites call it on the parent, mirroring the wave-B velocity >> 1).
  D. The 0x80037D10 site: jal func_8003AD90(s0), f0 = 0x30, jal
     func_80037D58(s1, s1) - THE PARENT HALVES ITS OWN VELOCITIES as it
     becomes the 0x30 effect - then func_800379F0 + func_8003793C.
  E. The EIGHT family-2 thunks (each = addiu sp -0x18 / sw ra / jal
     func_80032EC4 / delay ori a1, TYPE / lw ra / jr ra): func_80032DB4 =
     0x26, func_80032DE4 = 0x6, func_80032E04 = 0x24, func_80032E24 = 0x4,
     func_80032E44 = 0x27, func_80032E64 = 0x7, func_80032E84 = 0x25,
     func_80032EA4 = 0x5.
  F. The class-0x31 flash's render arms: f26 == 0 -> func_80032E24 (TYPE 4),
     f26 != 0 -> func_80032EA4 (TYPE 5).
  G. func_80032EC4 (the family-2 builder, 0x48): lh D_800B91D0 gate (0 ->
     skip); lh D_800B8F48, slti 0x2F4, the overflow -> printf(D_80021578);
     a2 = the count.
  H. func_80032F0C (the family-2 record): v1 = lw D_800B9200 (the cursor);
     sh a1 -> rec+0 (THE TYPE); lhu f30 -> rec+2 (ALWAYS - no f30 == 1
     split); lw f4/f8/fC -> rec+4/8/C; lhu f12 -> rec+0x10; lhu f14 ->
     rec+0x12; lhu f16 -> rec+0x14 (via the a0 reload lhu 0x16(a0));
     count+1 -> D_800B8F48; cursor+0x18 -> D_800B9200; sh zero -> rec+0x16;
     sh a0 (f16) -> rec+0x14.
  I. THE FAMILY MAP: family 1 (func_80032C60) = types {0, 1, 3, 0x21, 0x23},
     record = {type, tag(f30 or 0x1C2), f4/f8/fC, f10@10, f12@12, f14@14,
     4@16}; family 2 (func_80032EC4) = types {4, 5, 6, 7, 0x24, 0x25, 0x26,
     0x27}, record = {type, f30, f4/f8/fC, f12@10, f14@12, f16@14, 0@16}
     (NO f10); family 3 (func_80032F98) = type 0xC, record = {type, f30,
     f4/f8, f12@10, f16@14, 0@16} (NO fC, NO f14).
  J. func_80032F98/func_80032FE0 (the family-3 builder): the type 0xC is
     pre-loaded in the overflow-path delay (ori v0, 0xC); rec+0xC and
     rec+0x12 are NEVER written; func_80032F98 has NO jal caller in the
     g3org_jp nonmatching band (dead or externally driven).
  K. THE OVERFLOW STRING: dlabel D_80021578 = .asciz "Over flow
     Communication Buffer !\\n" - the record pool IS the communication
     buffer.
  L. THE f5C SCRIPT-CURSOR BAND: func_80037D80: a1 = lw f5C (the object's
     cursor); gate = lh cursor+0; lh D_800B90A0 (the SAME phase counter);
     counter < gate -> jal func_80037E10 (the op executor); else lhu gate
     (sign-ext): < -1 -> done; cursor+2 -> f5C; gate == 0 -> FREE the
     object (sh zero 0x0); gate == 1 -> jal func_80037E10; func_80037DBC =
     the consume block. func_80037E10 = tick-table slot 0x28 (0x800974AC),
     0x80037B98 = slot 0x29 (0x800974B0) - the {gate, op} family belongs
     to classes 0x28/0x29; func_80037D80 itself has NO live caller in the
     g3org_jp nonmatching band.
  M. THE EU TWIN: g3org_eu func_80037510 = the class-0x30 tick twin (the
     same six loads, the same three add/sw, jal func_8003755C = the flash
     twin in the delay) - the -0x3D8 band shift; the "Over flow
     Communication Buffer !" string exists in the EU data too.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
DATA = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
DATA2 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
EU = ROOT / "asm/g3org_eu/nonmatchings/func_800347C8.s"
EUDATA = ROOT / "asm/g3org_eu/nonmatchings/data/data_80020000.data.s"

fact_no = [0]
failures = []


def fact(tag, text):
    fact_no[0] += 1
    print(f"[{tag} {fact_no[0]:03d}] {text}")


def check(cond, tag, text):
    cond = bool(cond)
    if cond:
        fact(tag, text)
    else:
        failures.append(f"{tag}: {text}")
        print(f"[{tag} FAIL] {text}")
    return cond


INSN_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/(.*)")


def insns_between(path, va_start, va_end):
    txt = Path(path).read_text(errors="replace")
    out = []
    for line in txt.splitlines():
        m = INSN_RE.search(line)
        if m:
            va = int(m.group(2), 16)
            if va_start <= va <= va_end:
                out.append((va, re.sub(r"\s+", " ", m.group(4).strip()),
                            int(m.group(3), 16)))
    return out


def text_of(path):
    return Path(path).read_text(errors="replace")


def dlabel_words(path, lbl):
    txt = text_of(path)
    m = re.search(r"dlabel " + lbl + r"\n(.*?)enddlabel " + lbl, txt, re.S)
    if not m:
        return None
    words = []
    for line in m.group(1).splitlines():
        mw = re.search(r"\.word\s+(0x[0-9A-Fa-f]{8}|D_[0-9A-Fa-f]+|func_[0-9A-Fa-f]+)",
                       line)
        if mw:
            words.append(mw.group(1))
    return words


def run():
    # A. the class-0x30 tick
    a = [x for _, x, _ in insns_between(BA8, 0x800378F0, 0x8003793C)]
    check(any("lw $v0, 0x38($a0)" in x for x in a)
          and any("lw $v1, 0x3C($a0)" in x for x in a)
          and any("lw $a1, 0x40($a0)" in x for x in a), "A",
          "func_800378F0: f38/f3C/f40 loaded (the velocity words)")
    check(any("lw $a2, 0x4($a0)" in x for x in a)
          and any("lw $a3, 0x8($a0)" in x for x in a)
          and any("lw $t0, 0xC($a0)" in x for x in a), "A",
          "func_800378F0: f4/f8/fC loaded (the position words)")
    check(any("addu $v0, $v0, $a2" in x for x in a)
          and any("sw $v0, 0x4($a0)" in x for x in a)
          and any("addu $v1, $v1, $a3" in x for x in a)
          and any("sw $v1, 0x8($a0)" in x for x in a)
          and any("addu $a1, $a1, $t0" in x for x in a)
          and any("sw $a1, 0xC($a0)" in x for x in a), "A",
          "func_800378F0: f4 += f38, f8 += f3C, fC += f40 (the SAME integration)")
    check(any("jal func_8003793C" in x for x in a), "A",
          "func_800378F0: jal func_8003793C (THE FLASH BODY) in the tail")
    check(not any("D_800B8E90" in x for x in a)
          and not any("func_8003B170" in x for x in a), "A",
          "func_800378F0: no mode-word test, no clamp (flying flash)")

    # B. the table slots
    tw = dlabel_words(DATA, "D_8009740C")
    check(tw[0x30] == "func_800378F0", "B",
          "table[0x30] = func_800378F0 (the flying-flash tick)")
    check(tw[0x31] == "func_8003793C", "B",
          "table[0x31] = func_8003793C (the flash tick alone)")
    check(tw[0x28] == "func_80037E10" and tw[0x29] == "0x80037B98", "B",
          "table[0x28] = func_80037E10, table[0x29] = 0x80037B98 (the {gate, op} family)")

    # C. the velocity-halving helper
    c = [x for _, x, _ in insns_between(BA8, 0x80037D58, 0x80037D80)]
    check(sum(1 for x in c if "sra $v0, $v0, 1" in x) == 1
          and sum(1 for x in c if "sra $v1, $v1, 1" in x) == 1
          and sum(1 for x in c if "sra $a0, $a0, 1" in x) == 1, "C",
          "func_80037D58: three >> 1 sras")
    check(any("sw $v0, 0x38($a1)" in x for x in c)
          and any("sw $v1, 0x3C($a1)" in x for x in c)
          and any("sw $a0, 0x40($a1)" in x for x in c), "C",
          "func_80037D58: a1's f38/f3C/f40 = a0's halved")

    # D. the 0x30 reclass site
    d = [x for _, x, _ in insns_between(BA8, 0x80037D10, 0x80037D44)]
    check(any("jal func_8003AD90" in x for x in d), "D",
          "0x80037D10: jal func_8003AD90 (wave B)")
    check(any("ori $v0, $zero, 0x30" in x for x in d)
          and any("sh $v0, 0x0($s0)" in x for x in d), "D",
          "0x80037D10: f0 = 0x30 (the parent reclass)")
    check(any("jal func_80037D58" in x for x in d)
          and any("addu $a1, $s1, $zero" in x for x in d), "D",
          "0x80037D10: func_80037D58(parent, parent) - the parent halves itself")

    # E. the eight family-2 thunks
    thunks = ((0x80032DB4, 0x80032DE4, "func_80032DB4", "0x26"),
              (0x80032DE4, 0x80032E04, "func_80032DE4", "0x6"),
              (0x80032E04, 0x80032E24, "func_80032E04", "0x24"),
              (0x80032E24, 0x80032E44, "func_80032E24", "0x4"),
              (0x80032E44, 0x80032E64, "func_80032E44", "0x27"),
              (0x80032E64, 0x80032E84, "func_80032E64", "0x7"),
              (0x80032E84, 0x80032EA4, "func_80032E84", "0x25"),
              (0x80032EA4, 0x80032EC4, "func_80032EA4", "0x5"))
    for lo, hi, name, typ in thunks:
        blk = [x for _, x, _ in insns_between(ACC, lo, hi)]
        ok = any("jal func_80032EC4" in x for x in blk) and \
            any(f"ori $a1, $zero, {typ}" in x for x in blk)
        check(ok, "E", f"{name} = func_80032EC4(obj, {typ})")

    # F. the flash render arms
    f = [x for _, x, _ in insns_between(BA8, 0x80037998, 0x800379B8)]
    check(any("jal func_80032E24" in x for x in f), "F",
          "func_8003793C: f26 == 0 -> func_80032E24 = TYPE 4")
    f2 = [x for _, x, _ in insns_between(BA8, 0x800379A8, 0x800379B8)]
    check(any("jal func_80032EA4" in x for x in f2), "F",
          "func_800379A8: f26 != 0 -> func_80032EA4 = TYPE 5")

    # G. the family-2 builder gates
    g = [x for _, x, _ in insns_between(ACC, 0x80032EC4, 0x80032F0C)]
    check(any("lh $v0, %lo(D_800B91D0)($v0)" in x for x in g)
          and any("beqz $v0, func_80032F88" in x for x in g), "G",
          "func_80032EC4: the D_800B91D0 enable gate")
    check(any("slti $v0, $v0, 0x2F4" in x for x in g)
          and any("jal printf" in x for x in g), "G",
          "func_80032EC4: the 756-record cap with the printf overflow")

    # H. the family-2 record
    h = [x for _, x, _ in insns_between(ACC, 0x80032F0C, 0x80032F88)]
    check(any("sh $a1, 0x0($v1)" in x for x in h), "H",
          "func_80032F0C: rec+0 = the type argument")
    check(any("lhu $v0, 0x30($a0)" in x for x in h)
          and any("sh $v0, 0x2($v1)" in x for x in h), "H",
          "func_80032F0C: rec+2 = lhu f30 (ALWAYS - no f30 == 1 split)")
    check(all(any(f"sw $v0, {off}($v1)" in x for x in h)
              for off in ("0x4", "0x8", "0xC")), "H",
          "func_80032F0C: rec+4/8/C = f4/f8/fC")
    check(any("lhu $v0, 0x12($a0)" in x for x in h)
          and any("sh $v0, 0x10($v1)" in x for x in h), "H",
          "func_80032F0C: rec+0x10 = lhu f12 (NOT f10 - the family-2 marker)")
    check(any("lhu $v0, 0x14($a0)" in x for x in h)
          and any("sh $v0, 0x12($v1)" in x for x in h), "H",
          "func_80032F0C: rec+0x12 = f14")
    check(any("lhu $a0, 0x16($a0)" in x for x in h)
          and any("sh $a0, 0x14($v1)" in x for x in h), "H",
          "func_80032F0C: rec+0x14 = lhu f16")
    check(any("sh $zero, 0x16($v1)" in x for x in h), "H",
          "func_80032F0C: rec+0x16 = 0 (family 1 writes 4)")
    check(any("addiu $v0, $v1, 0x18" in x for x in h)
          and any("sw $v0, %lo(D_800B9200)($at)" in x for x in h), "H",
          "func_80032F0C: cursor += 0x18 (the same record stride)")

    # I/J. the family-3 builder
    j = [x for _, x, _ in insns_between(ACC, 0x80032FE0, 0x80033044)]
    check(any("sh $v0, 0x0($v1)" in x for x in j), "J",
          "func_80032FE0: rec+0 = the pre-loaded type 0xC")
    check(any("lhu $v0, 0x12($a0)" in x for x in j)
          and any("sh $v0, 0x10($v1)" in x for x in j), "J",
          "func_80032FE0: rec+0x10 = f12")
    check(not any("sw $v0, 0xC($v1)" in x for x in j)
          and not any("sh $v0, 0x12($v1)" in x for x in j), "J",
          "func_80032FE0: rec+0xC and rec+0x12 NEVER written (the 0xC shape)")
    acc_txt = text_of(ACC)
    call_lines = [line for line in acc_txt.splitlines()
                  if "jal" in line and "func_80032F98" in re.sub(r"\s+", " ", line)]
    check(len(call_lines) == 0, "J",
          "func_80032F98: no jal caller in the g3org_jp band (dead/external)")

    # K. the overflow string
    txt2 = text_of(DATA2)
    m = re.search(r'dlabel D_80021578\n(.*?)enddlabel D_80021578', txt2, re.S)
    check(m is not None and "Over flow Communication Buffer" in m.group(1), "K",
          'D_80021578 = "Over flow Communication Buffer !\\n"')

    # L. the f5C script-cursor band
    l = [x for _, x, _ in insns_between(BA8, 0x80037D80, 0x80037DBC)]
    check(any("lw $a1, 0x5C($a0)" in x for x in l), "L",
          "func_80037D80: a1 = lw f5C (the object's script cursor)")
    check(any("lh $v0, %lo(D_800B90A0)($v0)" in x for x in l)
          and any("slt $v0, $v0, $v1" in x for x in l)
          and any("jal func_80037E10" in x for x in l), "L",
          "func_80037D80: counter < gate -> jal func_80037E10 (the op executor)")
    l2 = [x for _, x, _ in insns_between(BA8, 0x80037DBC, 0x80037DF8)]
    check(any("slti $v0, $v1, -0x1" in x for x in l2)
          and any("sw $a1, 0x5C($a0)" in x for x in l2), "L",
          "func_80037DBC: the consume (cursor+2 -> f5C, < -1 = done)")
    l3 = [x for _, x, _ in insns_between(BA8, 0x80037DF0, 0x80037E00)]
    check(any("sh $zero, 0x0($a0)" in x for x in l3), "L",
          "func_80037DF0: gate == 0 -> FREE the object")
    ba8_txt = text_of(BA8)
    d80_sites = [line for line in ba8_txt.splitlines()
                 if "jal" in line and " func_80037D80" in re.sub(r"\s+", " ", line)]
    check(len(d80_sites) == 0, "L",
          "func_80037D80: no live caller in g3org_jp (the 0x28/0x29 ticks own it)")

    # M. the EU twin
    eu = [x for _, x, _ in insns_between(EU, 0x80037510, 0x8003755C)]
    check(any("lw $v0, 0x38($a0)" in x for x in eu)
          and any("lw $a1, 0x40($a0)" in x for x in eu)
          and any("addu $v0, $v0, $a2" in x for x in eu)
          and any("sw $v0, 0x4($a0)" in x for x in eu), "M",
          "g3org_eu func_80037510: the same integration (the -0x3D8 shift)")
    check(any("jal func_8003755C" in x for x in eu)
          and any("sw $a1, 0xC($a0)" in x for x in eu), "M",
          "g3org_eu func_80037510: jal func_8003755C (the flash twin) in the delay")
    eu2 = [x for _, x, _ in insns_between(EU, 0x8003755C, 0x800375C8)]
    check(any("lhu $a1, 0x1E($a2)" in x for x in eu2)
          and any("lhu $v0, 0x12($a2)" in x for x in eu2), "M",
          "g3org_eu func_8003755C: the flash-twin head (f12 += f1E)")
    eut = text_of(EUDATA)
    check("Over flow Communication Buffer" in eut, "M",
          "the overflow string exists in the EU data band")

    print(f"\npass157: {fact_no[0]} facts verified, {len(failures)} failures")
    if failures:
        for f_ in failures:
            print(f"  FAIL {f_}")
        raise SystemExit(1)
    raise SystemExit(0)


if __name__ == "__main__":
    run()
