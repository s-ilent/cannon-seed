#!/usr/bin/env python3
"""pass 163 - THE SCRIPT-DRIVEN CLONE FAMILY: the func_800360BC op dispatcher +
its ten op handlers + the clone prelude/tail + the facing-jitter band
(func_800365E0/func_80036630/func_800366A4/func_80036700) + the five per-tick
call sites - closes fire 80's queue item (1) (pass 161's Next (2)).

THE HEADLINE: func_800360BC is THE SCRIPT-DRIVEN CLONE FAMILY dispatcher. The
parent record's static op (lh rec+0x2A, 0..0xA) selects one of ten handlers in
jtbl_80021750; every handler claims a fresh 0xAC pool object via
func_80032494, initializes it as a CLONE of the caller (position, facing,
follower state, mode), seeds its +0xA4 lifecycle bound from the chain-stepped
parent record's +0xB4 word, and hands the wait-timer discipline to
func_800361D0 (the parent's per-stage timer table + the PRNG jitter). The op
re-fires every f68 expiry - the op is a permanent per-object behavior, not a
one-shot. THE CLONE FAMILY = the spawner behind the attract/feature object
population; ops 1/2 chain-step the desc, ops 3/4/9/10 clone with the
rec+0xB6/B8 seeds, op 8 = the double-PRNG facing burst, op 9 = the 180-degree
MIRROR clone (f78 = -src.f10, f7A = src.f12 - 0x8000), op 7 = the
anchor-relative horizontal clone with the slope-bucket kill table
D_80097818.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged (see the doc for the full prose):
  A. the dispatcher func_800360BC (the f32 gate, the f68 countdown, the op
     bound, the jtbl dispatch).
  B. jtbl_80021750 (11 words) + the ten dispatch stubs in op order.
  C. the timer reloader func_800361D0 + the wrapper func_8003626C.
  D. the clone prelude func_8003632C (the field-A/B tests, the WORD-arm
     pin, the position copy, the 180-degree flip arm).
  E. the clone tail func_800363E8 (the minimal chain step, the rec+0x28
     countdown pair, the two sincos, the speed from the parent record, the
     mover).
  F. func_800365E0 + the facing-jitter band func_80036630/func_800366A4/
     func_80036700 (the two PRNG draws, the pass-159 transform, the anchor
     add, the aim stores into the clone).
  G. op 1 func_8003646C (+364C0/364D0/3654C/36564).
  H. op 2 func_80036744 (+3678C/3679C/367D8/367FC/36804).
  I. op 3 func_800369FC (+36A60/36B08) - the pass-158 seeds re-derived.
  J. op 4 func_80036C24 (+36CB0/36CC8/36D08/36D78) - the aim-chase clone.
  K. ops 5/6 (func_8003628C/362D4, func_800362F0/36314).
  L. op 7 func_80036F68 (+37024/3704C/37100..3728C) - the anchor-relative
     clone with the D_80097818 slope buckets and the < 0x78 kill.
  M. op 8 func_80036B24 (+36B58/36B94) - the double-PRNG facing burst.
  N. op 9 func_80036D98 (+36DCC/36E74) + func_80036EB4 - the mirror clone.
  O. op 10 func_800368C8 (+368FC/3693C/36944/369E8) - the pool-lock clone.
  P. the five per-tick call sites (A = the dead arm, B = slot 0x71,
     C/D = slot 0x81, E = slot 0xB0).
  Q. the EU twins (the -0x3E0 code shift, jtbl -4, the +0x814 data shift).
  R. D_80097818 = the 16-entry stride-4 linear ramp.
  S. the claim wrappers (func_80032494/324BC/324E4 over D_80178CC8).
  T. the D_8009740C tick-table slots + the single-file carve census.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
DATA = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
DAT2 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
EU = ROOT / "asm/g3org_eu/nonmatchings/func_800347C8.s"
EU_DATA = ROOT / "asm/g3org_eu/nonmatchings/data/data_80020000.data.s"

text = BA8.read_text()
acc_text = ACC.read_text()
data_text = DATA.read_text()
dat2_text = DAT2.read_text()
eu_text = EU.read_text()
eu_data_text = EU_DATA.read_text()

results = []
checks = 0


def fact(tag, desc, ok):
    global checks
    checks += 1
    status = "PASS" if ok else "FAIL"
    results.append((tag, desc, status))
    return ok


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


def block(va, count, src=None):
    """Return the next `count` NORMALIZED instruction operands from VA
    (nops included, so counts must be generous)."""
    src_text = text if src is None else src
    hits = re.findall(r"/\* \w+ (800[0-9A-Fa-f]{5}) \w{8} \*/\s+(.*)", src_text)
    start = None
    for i, (addr, op) in enumerate(hits):
        if addr.lower() == va.lower():
            start = i
            break
    if start is None:
        return []
    return [norm(h[1]) for h in hits[start:start + count]]


def stream(va, count, src=None):
    """Return the next `count` NON-NOP normalized operands from VA."""
    return [x for x in block(va, 4 * count + 8, src=src) if x != "nop"][:count]


def insn_at(va, src=None):
    src_text = text if src is None else src
    m = re.search(r"/\* \w+ %s (\w{8}) \*/\s+(.*)" % va, src_text)
    return norm(m.group(2)) if m else None


def has(seq, *pats):
    return all(any(p in x for x in seq) for p in pats)


# --- A. the dispatcher func_800360BC prologue + gates
disp = stream("800360BC", 14)
fact("A", "dispatcher prologue addiu sp,-0x18 / sw ra 0x10",
     disp[0] == "addiu $sp, $sp, -0x18" and disp[1] == "sw $ra, 0x10($sp)")
fact("A", "the f32 gate lh +0x32 -> beqz func_800361C0",
     disp[2] == "lh $v0, 0x32($a0)" and disp[3] == "beqz $v0, func_800361C0")
fact("A", "the f68 countdown lhu +0x68 / addiu -1 / sh back / sll 16 / bgez exit",
     disp[4] == "lhu $v0, 0x68($a0)" and disp[5] == "addiu $v0, $v0, -0x1"
     and disp[6] == "sh $v0, 0x68($a0)" and disp[7] == "sll $v0, $v0, 16"
     and disp[8] == "bgez $v0, func_800361C0")
fact("A", "parent = lw +0x60; op = lh rec+0x2A; the op>0xA exit (ori 0xA; sltu; bnez)",
     disp[9] == "lw $v0, 0x60($a0)" and disp[10] == "lh $v1, 0x2A($v0)"
     and disp[11] == "ori $v0, $zero, 0xA" and disp[12] == "sltu $v0, $v0, $v1"
     and disp[13] == "bnez $v0, func_800361C0")
fact("A", "the jtbl dispatch: sll 2 / jtbl_80021750 / jr v0",
     insn_at("8003610C") == "lui $at, %hi(jtbl_80021750)"
     and insn_at("80036120") == "jr $v0")

# --- B. jtbl_80021750 + the ten stubs
jt = re.search(r"dlabel jtbl_80021750(.*?)enddlabel jtbl_80021750", data_text, re.S).group(1)
words = re.findall(r"\.word (\S+)", jt)
fact("B", "jtbl_80021750 = 11 words, [0] = func_800361C0, then ten 0x8003612x..B8 stubs",
     len(words) == 11 and words[0] == "func_800361C0" and words[1] == "0x80036128" and words[10] == "0x800361B8")
stubs = ["func_8003646C", "func_80036744", "func_800369FC", "func_80036C24",
         "func_8003628C", "func_800362F0", "func_80036F68", "func_80036B24",
         "func_80036D98", "func_800368C8"]
ok = True
for i, name in enumerate(stubs):
    va = "800361%02X" % (0x28 + i * 0x10)
    line = insn_at(va)
    if line is None or line != "jal " + name:
        ok = False
fact("B", "the ten dispatch stubs jal the handler set in op order 1..10", ok)

# --- C. the timer reloader func_800361D0
t = stream("800361D0", 20)
fact("C", "the reloader reads D_800B8D28 + D_800B9098, parent = lw +0x60",
     has(t, "lh $a0, %lo(D_800B8D28)", "lh $v1, %lo(D_800B9098)", "lw $s0, 0x60($s2)"))
fact("C", "idx = D_800B8D28*7 + stage; base = lh parent+0x34+idx*2",
     has(t, "sll $v0, $a0, 3", "subu $a0, $v0, $a0", "addu $a0, $a0, $v1",
         "sll $v0, $a0, 1", "addu $v0, $v0, $s0", "lh $s1, 0x34($v0)"))
fact("C", "the PRNG step before the jitter sample (jal func_800323CC)",
     has(t, "jal func_800323CC"))
j = stream("8003621C", 14)
fact("C", "jitter = s16((2*f32*PRNG)>>16) - s16(f32); f68 = base + jitter (sh -> +0x68)",
     has(j, "lhu $v0, 0x32($s0)", "lh $v1, %lo(D_800B9440)", "addu $a0, $a0, $a0",
         "mult $a0, $v1", "mflo $a0", "sra $a0, $a0, 16", "subu $a0, $a0, $v0",
         "addu $a0, $a0, $s1", "sh $a0, 0x68($s2)"))
w = stream("8003626C", 4)
fact("C", "func_8003626C = the wrapper (jal func_800361D0)",
     has(w, "jal func_800361D0"))

# --- D. the clone prelude func_8003632C
p = stream("8003632C", 18)
fact("D", "the prelude: parent = lw +0x60; jal func_80033314; field A = lh rec+0x2E via func_800372FC",
     has(p, "lw $s0, 0x60($s2)", "jal func_80033314", "lh $a1, 0x2E($s0)", "jal func_800372FC"))
fact("D", "v0 == 0 -> abort (beqz -> func_80036454); dest.f26 = 0 (the WORD arm)",
     has(p, "beqz $v0, func_80036454", "sh $zero, 0x26($s1)"))
pos = stream("8003636C", 10)
fact("D", "the position copy lw src+4/+8/+0xC -> dest+4/+8/+0xC",
     has(pos, "lw $v0, 0x4($s2)", "sw $v0, 0x4($s1)", "lw $v0, 0x8($s2)",
         "sw $v0, 0x8($s1)", "lw $v0, 0xC($s2)", "sw $v0, 0xC($s1)"))
fb = stream("80036390", 12)
fact("D", "field B = lh rec+0x30 via func_800372FC; v0 == -1 -> func_800365E0",
     has(fb, "lh $a1, 0x30($s0)", "jal func_800372FC", "bne $v0, $v1, func_800363C4",
         "jal func_800365E0"))
fl = stream("800363C4", 8)
fact("D", "THE 180-DEGREE FLIP: dest+0x10 = -src+0x10 (negu), dest+0x12 = src+0x12 + -0x8000",
     has(fl, "lhu $v0, 0x10($s2)", "negu $v0, $v0", "sh $v0, 0x10($s1)",
         "lhu $v0, 0x12($s2)", "addu $v0, $v0, $v1", "sh $v0, 0x12($s1)")
     and insn_at("800363AC") == "addiu $v1, $zero, -0x8000")

# --- E. the clone tail func_800363E8
tl = stream("800363E8", 26)
fact("E", "the tail: jal func_80037360 (the minimal chain step); rec+0x28 -> dest f6C (f6E = 0 first)",
     has(tl, "jal func_80037360", "lhu $v0, 0x28($s0)", "sh $zero, 0x6E($s1)",
         "sh $v0, 0x6C($s1)"))
fact("E", "the two sincos into dest f18/f1C; src f14 -> dest f14; src f20 -> dest f20",
     has(tl, "lh $a0, 0x10($s1)", "lh $a0, 0x12($s1)", "jal func_80031594",
         "sw $v0, 0x18($s1)", "sw $v0, 0x1C($s1)", "sh $v0, 0x14($s1)",
         "sw $v0, 0x20($s1)"))
fact("E", "the speed from the PARENT's record: lhu rec+0x22 -> dest f36 AND dest f46; jal func_8003740C; return -1",
     has(tl, "lhu $v0, 0x22($s0)", "sh $v0, 0x36($s1)", "sh $v0, 0x46($a1)",
         "jal func_8003740C", "addiu $v0, $zero, -0x1"))

# --- F. the facing-jitter band
f5 = stream("800365E0", 20)
fact("F", "func_800365E0: the PRNG step; (PRNG>>3)&0x3F; the D_801788FA slt vs the aim E78; the +/- store",
     has(f5, "jal func_800323CC", "lhu $v0, %lo(D_800B9440)", "lh $v1, %lo(D_800B8E78)",
         "lh $a0, %lo(D_801788FA)", "srl $v0, $v0, 3", "andi $v0, $v0, 0x3F",
         "slt $v1, $v1, $a0", "beqz $v1, func_80036630", "negu $v0, $v0",
         "sw $v0, 0x10($sp)"))
g = stream("80036630", 12)
fact("F", "func_80036630: the SECOND PRNG step; (PRNG>>4)&0x3F - 0x20; jal func_8003360C over the sp triple",
     has(g, "jal func_800323CC", "sw $zero, 0x18($sp)", "addiu $a0, $sp, 0x10",
         "lhu $v0, %lo(D_800B9440)", "addiu $a1, $sp, 0x14", "addiu $a2, $sp, 0x18",
         "srl $v0, $v0, 4", "andi $v0, $v0, 0x3F", "addiu $v0, $v0, -0x20",
         "jal func_8003360C", "sw $v0, 0x14($sp)"))
h = stream("80036664", 14)
fact("F", "the f26 arm split: the halfword arm diffs src+0x6/+0xA/+0xE vs the sp triple",
     has(h, "lh $v0, 0x26($s0)", "beqz $v0, func_800366A4", "lh $a1, 0x6($s0)",
         "lw $v0, 0x10($sp)", "lh $a2, 0xA($s0)", "lw $v1, 0x14($sp)",
         "lh $a3, 0xE($s0)", "lw $a0, 0x18($sp)", "subu $v0, $v0, $a1",
         "j func_80036700"))
i2 = stream("800366A4", 23)
fact("F", "the word arm adds the anchors D_801788CC/D0/D4 before the src+4/+8/+0xC subtraction",
     has(i2, "lw $a1, %lo(D_801788CC)", "lw $a2, %lo(D_801788D0)",
         "lw $a3, %lo(D_801788D4)", "lw $t0, 0x4($s0)", "lw $t1, 0x8($s0)",
         "lw $t2, 0xC($s0)", "addu $v0, $v0, $a1", "subu $v0, $v0, $t0",
         "subu $v1, $v1, $t1", "subu $a0, $a0, $t2"))
k = stream("80036700", 14)
fact("F", "func_80036700: jal func_800334FC; dest.f10 = lhu E68; dest.f12 = lhu E78 (THE AIM STORES)",
     has(k, "sw $a0, 0x18($sp)", "jal func_800334FC", "lhu $v0, %lo(D_800B8E68)",
         "lhu $v1, %lo(D_800B8E78)", "sh $v0, 0x10($s1)", "sh $v1, 0x12($s1)",
         "lw $ra, 0x28($sp)", "lw $s1, 0x24($sp)"))

# --- G. op 1
o1 = stream("8003646C", 18)
fact("G", "op 1: the claim; jal func_80033314; field A via func_800372A0; bnez -> func_800364D0",
     has(o1, "jal func_80032494", "lw $s3, 0x60($s0)", "jal func_80033314",
         "lh $a1, 0x2E($s3)", "jal func_800372A0", "bnez $v0, func_800364D0"))
o1b = stream("800364D0", 28)
fact("G", "op 1: jal func_80037360 (the minimal chain step); dest.f26 = src.f26; jal func_8003740C(src,src,dest)",
     has(o1b, "jal func_80037360", "lhu $v1, 0x26($s0)", "sh $v1, 0x26($s1)",
         "lw $v1, 0x4($s0)", "addu $a0, $s0, $zero", "addu $a2, $s1, $zero",
         "jal func_8003740C", "jal func_80033314", "jal func_800372A0",
         "bne $v0, $v1, func_8003654C", "jal func_800365E0"))
o1c = stream("80036564", 22)
fact("G", "op 1 tail: rec+0x28 -> dest f6C; the two sincos; rec+0x22 -> f46; rec+0x22 + src f36 -> f36; reload",
     has(o1c, "lhu $v0, 0x28($s2)", "sh $zero, 0x6E($s1)", "sh $v0, 0x6C($s1)",
         "lhu $v0, 0x22($s2)", "sh $v0, 0x46($s1)", "lhu $v1, 0x36($s0)",
         "sh $v0, 0x36($s1)", "jal func_8003626C"))

# --- H. op 2
o2 = stream("80036744", 16)
fact("H", "op 2: the claim; field A via func_800372A0; bnez -> func_8003679C",
     has(o2, "jal func_80032494", "lw $s2, 0x60($s1)", "lh $a1, 0x2E($s2)",
         "jal func_800372A0", "bnez $v0, func_8003679C"))
o2b = stream("8003679C", 12)
fact("H", "op 2: jal func_800373A8 (THE FULL CHAIN STEP); sh zero -> dest f24; rec+0xBE -> dest f6C",
     has(o2b, "jal func_800373A8", "sh $zero, 0x24($s0)", "lhu $v0, 0xBE($a1)",
         "sh $v0, 0x6C($s0)"))
o2c = stream("800367B8", 18)
fact("H", "op 2: src f34 -> dest f34; the bgez skip of the +3; f44 = f34 + (a0>>2)",
     has(o2c, "lw $v0, 0x34($s1)", "sw $v0, 0x34($s0)", "lw $a0, 0x34($s1)",
         "bgez $a0, func_800367D8", "addiu $a0, $a0, 0x3", "sra $a0, $a0, 2",
         "addu $v0, $a0, $v0", "sw $v0, 0x44($s0)"))
fact("H", "op 2: the config sentinel v1 = 0x2F44 (attract 0) / 0x13F84 (attract 1)",
     insn_at("800367F4") == "j func_80036804" and insn_at("800367F8") == "ori $v1, $zero, 0x2F44"
     and insn_at("800367FC") == "lui $v1, (0x13F84 >> 16)"
     and insn_at("80036800") == "ori $v1, $v1, (0x13F84 & 0xFFFF)"
     and insn_at("800367E0").startswith("lh $v1, %lo(D_800B8ED0)")
     and insn_at("800367EC") == "bnez $v1, func_800367FC")
o2e = stream("80036804", 44)
fact("H", "op 2: fA4 = (lw rec+0xB4)^2 + v1; the copies; the mover; f78/f7A inherited; f72/f74 = 0; f48/f4C/f50 = 0",
     has(o2e, "lw $v0, 0xB4($a1)", "mult $v0, $v0", "addu $v0, $v0, $v1",
         "sw $v0, 0xA4($s0)", "sh $v0, 0x78($s0)", "sh $v0, 0x7A($s0)",
         "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)", "sw $zero, 0x48($s0)",
         "sw $zero, 0x4C($s0)", "sw $zero, 0x50($s0)", "jal func_8003740C",
         "jal func_8003626C", "sh $v0, 0x10($s0)"))

# --- I. op 3
o3 = stream("800369FC", 23)
fact("I", "op 3: the seeds lhu rec+0xB6 -> f6C, rec+0xB8 -> f6E, rec+0xB4 -> f46 (THE PASS-158 SEEDS)",
     has(o3, "jal func_80032494", "jal func_800373A8", "lhu $v0, 0xB6($a0)",
         "sh $v0, 0x6C($s0)", "lhu $v0, 0xB8($a0)", "sh $v0, 0x6E($s0)",
         "lhu $v0, 0xB4($a0)", "sh $v0, 0x46($s0)"))
fact("I", "op 3: a1 = 0x10810 (attract 0) / 0x2F44 (attract 1); the LH arm enters func_80036A60",
     insn_at("80036A4C") == "lui $a1, (0x10810 >> 16)"
     and insn_at("80036A50") == "ori $a1, $a1, (0x10810 & 0xFFFF)"
     and insn_at("80036A5C") == "ori $a1, $zero, 0x2F44"
     and insn_at("80036A54") == "bnez $v1, func_80036A60")
o3b = stream("80036A60", 38)
fact("I", "op 3: the LH square variant s16(rec+0xB4)^2 + a1 -> fA4; dest f20 = 0x7FFF; the f26-gated f48/f4C/f50 zero",
     has(o3b, "lh $v0, 0xB4($a0)", "mult $v0, $v0", "addu $v0, $v0, $a1",
         "sw $v0, 0xA4($s0)", "ori $v0, $zero, 0x7FFF", "sw $v0, 0x20($s0)",
         "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)", "beqz $a0, func_80036B08",
         "sw $zero, 0x48($s0)", "sw $zero, 0x4C($s0)", "sw $zero, 0x50($s0)",
         "jal func_8003626C"))

# --- J. op 4
o4 = stream("80036C24", 24)
fact("J", "op 4: the claim; jal func_80033314 ON THE FRESH SLOT; the field A/B reads via func_800372A0(src)",
     has(o4, "jal func_80032494", "jal func_80033314", "addu $a0, $s0, $zero",
         "lw $s2, 0x60($s1)", "lh $a1, 0x2E($s2)", "jal func_800372A0",
         "beqz $v0, func_80036D78", "lh $a1, 0x30($s2)",
         "bne $v0, $v1, func_80036CB0"))
o4b = stream("80036C94", 8)
fact("J", "op 4: the -1 arm seeds the fresh follower WITH THE CURRENT AIM (f78/f7A = E68/E78)",
     has(o4b, "lhu $v0, %lo(D_800B8E68)", "lhu $v1, %lo(D_800B8E78)",
         "sh $v0, 0x78($s0)", "sh $v1, 0x7A($s0)", "j func_80036CC8"))
o4c = stream("80036CB0", 6)
fact("J", "op 4: the non-(-1) arm copies the source's facing (f78 = src.f10, f7A = src.f12)",
     has(o4c, "lhu $v0, 0x10($s1)", "sh $v0, 0x78($s0)", "lhu $v0, 0x12($s1)",
         "sh $v0, 0x7A($s0)"))
o4d = stream("80036CC8", 14)
fact("J", "op 4: the chain step + the seeds; a1 = 0x104 (attract 1) / 0x6E (attract 0)",
     has(o4d, "jal func_800373A8", "lhu $v0, 0xB6($a0)", "sh $v0, 0x6C($s0)",
         "lhu $v0, 0xB8($a0)", "sh $v0, 0x6E($s0)", "lhu $v0, 0xB4($a0)",
         "sh $v0, 0x46($s0)")
     and insn_at("80036CF8") == "ori $a1, $zero, 0x104"
     and insn_at("80036D04") == "ori $a1, $zero, 0x6E")
o4e = stream("80036D08", 24)
fact("J", "op 4: the OFFSET SQUARE (rec+0xB4 + a1)^2 -> fA4; the copies; the always f72/f74 zero; reload on f26 == 0",
     has(o4e, "lh $v0, 0xB4($a0)", "addu $v0, $v0, $a1", "mult $v0, $v0",
         "sw $v0, 0xA4($s0)", "lhu $v0, 0x26($s1)", "sh $v0, 0x26($s0)",
         "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)", "beqz $v1, func_80036D78"))

# --- K. ops 5/6
o5 = stream("8003628C", 18)
fact("K", "op 5: claim -> jal func_8003632C; the dest+8 cursor advance += 0x28 on success",
     has(o5, "jal func_80032494", "beqz $s0, func_800362D4", "jal func_8003632C",
         "beqz $v0, func_800362D4", "lw $v0, 0x8($s0)", "addiu $v0, $v0, 0x28",
         "sw $v0, 0x8($s0)", "jal func_8003626C"))
o6 = stream("800362F0", 8)
fact("K", "op 6: claim -> jal func_8003632C; NO advance, NO reload on success (the bare fall-through)",
     has(o6, "jal func_80032494", "beqz $v0, func_80036314", "jal func_8003632C")
     and insn_at("8003630C") == "jal func_8003632C")

# --- L. op 7
o7 = stream("80036F68", 22)
fact("L", "op 7: the claim; the chain step; lhu rec+0x22 -> dest f36; fA4 = (lh rec+0x22 + 0xC8)^2",
     has(o7, "jal func_80032494", "jal func_800373A8", "lhu $v1, 0x22($v0)",
         "sh $v1, 0x36($s0)", "lh $v0, 0x22($v0)", "addiu $v0, $v0, 0xC8",
         "mult $v0, $v0", "sw $v0, 0xA4($s0)"))
o7b = stream("80036FC0", 22)
fact("L", "op 7: dest.f26 = 1 FORCED (attract-arm) + dest f6/A/E = lhu src pos - lhu anchors (THE ANCHOR-RELATIVE TARGET)",
     has(o7b, "ori $v0, $zero, 0x1", "sh $v0, 0x26($s0)", "lhu $v0, 0x4($s1)",
         "lhu $v1, %lo(D_801788CC)", "subu $v0, $v0, $v1", "sh $v0, 0x6($s0)",
         "lhu $v1, %lo(D_801788D0)", "sh $v0, 0xA($s0)",
         "lhu $v1, %lo(D_801788D4)", "sh $v0, 0xE($s0)"))
o7c = stream("8003704C", 20)
fact("L", "op 7: dest f10/f12 = 0; the pure-horizontal aim jal func_800334FC(a1 = 0); f7A = lhu E78",
     has(o7c, "sh $zero, 0x10($s0)", "sh $zero, 0x12($s0)", "sh $zero, 0x78($s0)",
         "negu $a0, $a0", "negu $a2, $a2", "addu $a1, $zero, $zero",
         "jal func_800334FC", "lhu $a0, %lo(D_800B8E78)", "sh $a0, 0x7A($s0)"))
o7d = stream("8003709C", 14)
fact("L", "op 7: the 2-scaled velocity components (the pass-162 applier shape) -> f38/f40",
     has(o7d, "lh $a0, 0x36($s0)", "mult $a1, $a0", "addu $v1, $v1, $v1",
         "sw $v1, 0x40($s0)", "mult $a2, $a0", "addu $v0, $v0, $v0",
         "sw $v0, 0x38($s0)", "bnez $a2, func_80037124"))
o7e = stream("80037170", 8)
fact("L", "op 7: the kill gate slti a2 < 0x78 -> sh zero -> dest+0; the |slope|>>8 < 0x10 table gate",
     insn_at("8003716C") == "slti $v0, $a2, 0x78"
     and has(o7e, "bnez $v0, func_80037184", "sra $v1, $a2, 8",
         "slti $v0, $v1, 0x10", "bnez $v0, func_80037198", "sh $zero, 0x0($s0)",
         "sll $v0, $v1, 2"))
o7f = stream("80037198", 51)
fact("L", "op 7: a1 = lhu D_80097818[(slope>>8)<<2]; the ratio mults + the div guards; sh a1 -> dest f84; sw v0 -> dest f3C; reload",
     has(o7f, "addiu $at, $at, %lo(D_80097818)", "lhu $a1, 0x0($at)",
         "mult $a2, $v0", "sh $a1, 0x84($s0)", "sw $v0, 0x3C($s0)",
         "jal func_8003626C", "ori $v1, $zero, 0x13"))

# --- M. op 8
o8 = stream("80036B24", 26)
fact("M", "op 8: the claim; the chain step; the seeds; sh zero -> dest f36 (SPEED = 0); a1 = 0xEA/0x6E",
     has(o8, "jal func_80032494", "jal func_800373A8", "lhu $v0, 0xB6($a0)",
         "sh $v0, 0x6C($s0)", "lhu $v0, 0xB8($a0)", "sh $zero, 0x36($s0)",
         "sh $v0, 0x6E($s0)", "lhu $v0, 0xB4($a0)", "sh $v0, 0x46($s0)")
     and insn_at("80036B84") == "ori $a1, $zero, 0xEA"
     and insn_at("80036B90") == "ori $a1, $zero, 0x6E")
o8b = stream("80036B94", 30)
fact("M", "op 8: the offset square (rec+0xB4 + a1)^2; dest.f26 = 0; the TWO PRNG draws (f78 = draw1>>3, f7A = draw2)",
     has(o8b, "lh $v0, 0xB4($a0)", "addu $v0, $v0, $a1", "mult $v0, $v0",
         "sh $zero, 0x26($s0)", "sw $v0, 0xA4($s0)", "jal func_800323CC",
         "sll $v0, $v0, 16", "sra $v0, $v0, 19", "sh $v0, 0x78($s0)",
         "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)", "sh $v0, 0x7A($s0)",
         "jal func_8003626C"))

# --- N. op 9 + func_80036EB4
o9 = stream("80036D98", 12)
fact("N", "op 9: the claim; jal func_80036EB4 (THE FULL FIELD CLONE); reload on failure",
     has(o9, "jal func_80032494", "jal func_80036EB4", "jal func_8003626C",
         "j func_80036EA0"))
o9b = stream("80036DCC", 34)
fact("N", "op 9: THE MIRROR: dest.f78 = -src.f10 (negu), dest.f7A = src.f12 - 0x8000; the seeds; speed = rec+0xB4/2 (sra 1)",
     has(o9b, "lhu $v1, 0x26($s1)", "sh $v1, 0x26($s0)", "lhu $v1, 0x10($s1)",
         "negu $v1, $v1", "sh $v1, 0x78($s0)", "lhu $v1, 0x12($s1)",
         "addiu $a0, $zero, -0x8000", "sh $v1, 0x7A($s0)",
         "lhu $v0, 0xB6($a0)", "sh $v0, 0x6C($s0)", "lhu $v0, 0xB8($a0)",
         "sh $v0, 0x6E($s0)", "lh $v0, 0xB4($a0)", "srl $v1, $v0, 31",
         "sra $v0, $v0, 1", "sh $v0, 0x36($s0)", "lhu $v0, 0xB4($a0)",
         "sh $v0, 0x46($s0)")
     and insn_at("80036E64") == "ori $a1, $zero, 0xB6"
     and insn_at("80036E70") == "ori $a1, $zero, 0xF2")
eb = stream("80036EB4", 44)
fact("N", "func_80036EB4: the chain-step parent + the full param-band map (f10 = rec+0xBA..f1C = rec+0xC4, f1A = -rec+0xC4)",
     has(eb, "lw $v0, 0x60($a0)", "lh $v0, 0x2C($v0)", "sw $v0, 0x60($a1)",
         "lhu $a0, 0x0($v0)", "sh $v1, 0x28($a1)", "sh $zero, 0x2A($a1)",
         "sh $a0, 0x0($a1)", "lhu $v1, 0x14($v0)", "sh $v1, 0x2E($a1)",
         "lhu $v1, 0xA($v0)", "sh $v1, 0x2C($a1)", "lhu $v1, 0xBA($v0)",
         "sh $v1, 0x10($a1)", "lhu $v1, 0xBC($v0)", "sh $v1, 0x12($a1)",
         "lhu $v1, 0xBE($v0)", "sh $v1, 0x14($a1)", "lhu $v1, 0xC0($v0)",
         "sh $v1, 0x16($a1)", "lhu $v1, 0xC2($v0)", "sh $v1, 0x18($a1)",
         "lhu $v1, 0xC4($v0)", "sh $v1, 0x1C($a1)", "negu $v1, $v1",
         "sh $v1, 0x1A($a1)"))

# --- O. op 10
o10 = stream("800368C8", 12)
fact("O", "op 10: the claim; reload on failure (j func_800369E8)",
     has(o10, "jal func_80032494", "bnez $s0, func_800368FC", "jal func_8003626C",
         "j func_800369E8"))
o10b = stream("800368FC", 16)
fact("O", "op 10: the chain step; rec+0xBE -> dest f6C; src f34 -> dest f34 AND dest f44 (THE f34/f44 PAIR)",
     has(o10b, "jal func_800373A8", "lhu $v0, 0xBE($a0)", "sh $v0, 0x6C($s0)",
         "lw $v0, 0x34($s1)", "sw $v0, 0x34($s0)", "sw $v0, 0x44($s0)",
         "bnez $v1, func_8003693C")
     and insn_at("8003693C") == "lui $v1, (0x25224 >> 16)"
     and insn_at("80036940") == "ori $v1, $v1, (0x25224 & 0xFFFF)"
     and insn_at("80036938") == "ori $v1, $zero, 0x2F44")
o10c = stream("80036944", 36)
fact("O", "op 10: fA4 = (lw rec+0xB4)^2 + v1; the copies (f78/f7A inherited); f72/f74 = 0; f48/f4C/f50 = 0; reload",
     has(o10c, "lw $v0, 0xB4($a0)", "mult $v0, $v0", "addu $v0, $v0, $v1",
         "sw $v0, 0xA4($s0)", "lhu $v0, 0x26($s1)", "sh $v0, 0x26($s0)",
         "sh $v0, 0x78($s0)", "sh $v0, 0x7A($s0)", "sh $zero, 0x72($s0)",
         "sw $zero, 0x48($s0)", "sw $zero, 0x4C($s0)", "sw $zero, 0x50($s0)",
         "jal func_8003626C", "sh $v0, 0x10($s0)"))

# --- P. the per-tick wiring
p1 = stream("80034ED8", 26)
fact("P", "SITE A (the dead arm): jal 34228/341D8/34410/34028, the 339A4 gate, the f72/f74 zero, 353EC + the 10810/2F44 sentinel",
     has(p1, "jal func_80034228", "jal func_800341D8", "jal func_80034410",
         "jal func_80034028", "jal func_800339A4", "sh $zero, 0x72($s0)",
         "sh $zero, 0x74($s0)", "jal func_800353EC")
     and insn_at("80034F30") == "lui $a0, (0x10810 >> 16)"
     and insn_at("80034F38") == "ori $a0, $a0, (0x10810 & 0xFFFF)"
     and insn_at("80034F3C") == "ori $a0, $zero, 0x2F44")
p1b = stream("80034F64", 6)
fact("P", "SITE A: jal func_8003475C + func_8003471C + jal func_800360BC @80034F74 (inside the unreached chain)",
     has(p1b, "jal func_8003475C", "jal func_8003471C", "jal func_800360BC"))
ext = re.findall(r"(?:jal|j)\s+func_80034ED8", text)
brs = re.findall(r"(?:bnez|beqz|bnel|beql|bltz|bgez|bltzal|bgezal)\s+\S+\s*func_80034ED8", text)
fact("P", "func_80034ED8 entry = the TWO dead-arm-internal branches (beqz @80034EA0 + bgez @80034EC0 from func_80034E94), zero jal/j, zero outside refs",
     len(ext) == 0 and len(brs) == 2 and insn_at("80034EA0") == "beqz $v1, func_80034ED8"
     and insn_at("80034EC0") == "bgez $v1, func_80034ED8"
     and insn_at("80034EC8") == "jal func_80034644")
p2 = stream("80037654", 10)
fact("P", "SITE B (slot 0x71): sh 1 -> f32 + jal func_800360BC @80037674 in func_80037654",
     has(p2, "lhu $v1, 0x70($s0)", "lhu $v0, %lo(D_800B8ED8)", "sltu $v0, $v0, $v1",
         "ori $v0, $zero, 0x1", "sh $v0, 0x32($s0)", "jal func_800360BC"))
p2b = stream("800375F4", 20)
fact("P", "SITE B context: the f5C gate wait (sltu phase < gate); the kill sh zero -> +0 at func_8003768C; the rec+0xAE/D_800B91F0/0x898 gates",
     has(p2b, "lw $v0, 0x5C($s0)", "lhu $a0, %lo(D_800B8ED8)", "lhu $v0, 0x0($v0)",
         "sltu $v0, $a0, $v0", "beqz $v0, func_8003768C", "lh $v0, 0xAE($s1)",
         "lh $v1, %lo(D_800B8ED0)", "bne $v1, $v0, func_80037654",
         "lh $v0, %lo(D_800B91F0)", "sltiu $v0, $a0, 0x898",
         "beqz $v0, func_8003768C"))
p3 = stream("8003898C", 16)
fact("P", "SITE C (slot 0x81): the f6C countdown runner; sh zero -> f68 + jal func_800360BC @800389D4 on the expiry lane",
     has(p3, "lhu $v0, 0x6C($s2)", "addiu $v0, $v0, -0x1", "sh $v0, 0x6C($s2)",
         "sll $v0, $v0, 16", "blez $v0, func_800389DC", "j func_800388D0",
         "jal func_80038DA0", "sra $v0, $v0, 15", "lhu $v1, 0x34($v0)",
         "sh $zero, 0x68($s2)", "jal func_800360BC"))
p4 = stream("80038B28", 36)
fact("P", "SITE D (slot 0x81 f84 == 2): the rec+0x102 & ~f8A heading offset (xor-sub); the f8C counter vs D_800B887C; the D_80097AAA[f8C<<2] gate -> dispatch",
     has(p4, "lw $s0, 0x60($s2)", "lhu $v1, 0x8A($s2)", "lhu $a0, 0x102($s0)",
         "xor $a0, $a0, $v1", "subu $a0, $a0, $v1", "sh $a0, 0x12($s2)",
         "jal func_80031594", "lh $v1, 0x8C($s2)", "bltz $v1, func_80038BC0",
         "lh $v1, %lo(D_800B887C)", "bgez $v1, func_80038BB8", "sh $s1, 0x8C($s2)",
         "sh $v0, 0x8C($s2)", "jal func_800360BC"))
p5 = stream("8003A83C", 8)
fact("P", "SITE E (slot 0xB0): |quadrant-clamped angle| < lhu s5+0x2E -> sh zero -> f68 + jal func_800360BC @8003A854 (a0 = s3)",
     has(p5, "lhu $v1, 0x2E($s5)", "andi $v0, $a2, 0xFFFF", "sltu $v0, $v0, $v1",
         "beqz $v0, func_8003A85C", "sh $zero, 0x68($s3)", "jal func_800360BC"))
p5b = stream("8003A808", 12)
fact("P", "SITE E descent: a2 = a2 - lhu D_801788DA (bgez keep / negu), then a2 = a2 - 0x4000 (bgez keep / negu)",
     has(p5b, "lhu $v0, %lo(D_801788DA)", "subu $v1, $a2, $v0", "sll $v0, $v1, 16",
         "bgez $v0, func_8003A828", "negu $a2, $v1", "addiu $v1, $a2, -0x4000",
         "bgez $v0, func_8003A83C"))

# --- Q. the EU twins
eu_disp = stream("80035CDC", 20, src=eu_text)
fact("Q", "EU dispatcher func_80035CDC: the same f32/f68/op prologue over jtbl_8002174C",
     has(eu_disp, "lh $v0, 0x32($a0)", "lhu $v0, 0x68($a0)", "lw $v0, 0x60($a0)",
         "lh $v1, 0x2A($v0)", "ori $v0, $zero, 0xA", "sltu $v0, $v0, $v1",
         "lui $at, %hi(jtbl_8002174C)", "jr $v0"))
eu_jt = re.search(r"dlabel jtbl_8002174C(.*?)enddlabel jtbl_8002174C", eu_data_text, re.S).group(1)
eu_words = re.findall(r"\.word (\S+)", eu_jt)
fact("Q", "jtbl_8002174C = jtbl_80021750 - 4 (11 words, [0] = func_80035DE0)",
     len(eu_words) == 11 and eu_words[0] == "func_80035DE0" and eu_words[1] == "0x80035D48" and eu_words[10] == "0x80035DD8")
eu_stubs = ["func_8003608C", "func_80036364", "func_8003661C", "func_80036844",
            "func_80035EAC", "func_80035F10", "func_80036B88", "func_80036744",
            "func_800369B8", "func_800364E8"]
ok = True
for i, name in enumerate(eu_stubs):
    va = "80035D%02X" % (0x48 + i * 0x10)
    line = insn_at(va, src=eu_text)
    if line is None or line != "jal " + name:
        ok = False
fact("Q", "the ten EU stubs jal the handler set in op order 1..10 (all = JP - 0x3E0)", ok)
eu_w = stream("80035DE0", 18, src=eu_text)
fact("Q", "the EU data globals at the +0x814 shift (D_800B953C = D_800B8D28 + 0x814, D_800B98AC = D_800B9098 + 0x814)",
     has(eu_w, "lh $a0, %lo(D_800B953C)", "lh $v1, %lo(D_800B98AC)", "lw $s0, 0x60($s2)",
         "sll $v0, $a0, 3", "subu $a0, $v0, $a0", "addu $a0, $a0, $v1")
     and (0x800B953C - 0x800B8D28) == 0x814 and (0x800B98AC - 0x800B9098) == 0x814)
eu_f32 = stream("80037274", 10, src=eu_text)
fact("Q", "the EU f32-writer site func_80037274 = func_80037654 - 0x3E0: the sltu gate over D_800B96EC, sh 1 -> f32, jal func_80035CDC",
     has(eu_f32, "lhu $v1, 0x70($s0)", "lhu $v0, %lo(D_800B96EC)", "sltu $v0, $v0, $v1",
         "bnez $v0, func_8003729C", "ori $v0, $zero, 0x1", "sh $v0, 0x32($s0)",
         "jal func_80035CDC"))
fact("Q", "the EU shift arithmetic: 35CDC = 360BC-3E0, 3608C = 3646C-3E0, 36844 = 36C24-3E0, 35EAC = 3628C-3E0, 37274 = 37654-3E0",
     (0x80035CDC - 0x800360BC) == -0x3E0 and (0x8003608C - 0x8003646C) == -0x3E0
     and (0x80036844 - 0x80036C24) == -0x3E0 and (0x80035EAC - 0x8003628C) == -0x3E0
     and (0x80037274 - 0x80037654) == -0x3E0)

# --- R. the slope bucket table
tab = re.search(r"dlabel D_80097818(.*?)enddlabel D_80097818", dat2_text, re.S).group(1)
vals = re.findall(r"\.short (0x\w{4})", tab)
expected = [0x90C4, 0x87B7, 0x7EAB, 0x759F, 0x6C93, 0x6386, 0x5A7A,
            0x516E, 0x4862, 0x3F55, 0x3649, 0x2D3D, 0x2431, 0x1B24,
            0x1218, 0x090C]
fact("R", "D_80097818 = the 16-entry stride-4 ramp 0x90C4..0x090C (step -0x90C/-0x90D)",
     len(vals) == 32 and [int(v, 16) for v in vals[0::2]] == expected
     and all(v == "0x0000" for v in vals[1::2])
     and all(expected[i] - expected[i + 1] in (0x90C, 0x90D) for i in range(15)))

# --- S. the claim wrappers
cl = stream("80032494", 6, src=acc_text)
fact("S", "func_80032494 = the wrapper over D_8017BE80 -> func_800324E4 -> func_80032510 over D_80178CC8",
     has(cl, "lui $a0, %hi(D_8017BE80)", "addiu $a0, $a0, %lo(D_8017BE80)",
         "jal func_800324E4"))
cl2 = stream("800324E4", 6, src=acc_text)
fact("S", "func_800324E4 passes D_80178CC8 into func_80032510 (THE PASS-162 POOL)",
     has(cl2, "lui $a0, %hi(D_80178CC8)", "addiu $a0, $a0, %lo(D_80178CC8)",
         "jal func_80032510"))

# --- T. the tick-table slots + the carve census
tbl = re.search(r"dlabel D_8009740C(.*?)enddlabel D_8009740C", dat2_text, re.S).group(1)
twords = re.findall(r"\.word (\S+)", tbl)
fact("T", "D_8009740C[0x71] = func_800374B4, [0x81] = 0x800384C0, [0xA0] = func_80038DD0, [0xB0] = func_80039D74",
     len(twords) == 256 and twords[0x71] == "func_800374B4" and twords[0x81] == "0x800384C0"
     and twords[0xA0] == "func_80038DD0" and twords[0xB0] == "func_80039D74")
fact("T", "the dispatcher + all ten handlers live in ONE carve file (func_80034BA8.s)",
     all(("glabel %s" % f) in text for f in ["func_800360BC", "func_8003646C", "func_80036744",
          "func_800369FC", "func_80036C24", "func_8003628C", "func_800362F0", "func_80036F68",
          "func_80036B24", "func_80036D98", "func_800368C8", "func_8003632C", "func_800365E0"]))
fact("T", "the EU handler twins live in the EU carve file (func_800347C8.s)",
     all(("glabel %s" % f) in eu_text for f in ["func_80035CDC", "func_8003608C",
          "func_80036364", "func_8003661C", "func_80036844", "func_80035EAC",
          "func_80035F10", "func_80036B88", "func_80036744", "func_800369B8",
          "func_800364E8", "func_80035DE0"]))

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 163 - the script-driven clone family: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
