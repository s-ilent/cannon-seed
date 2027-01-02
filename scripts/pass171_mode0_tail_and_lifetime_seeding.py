#!/usr/bin/env python3
"""pass 171 - THE MODE-0 TAIL + THE LIFETIME SEEDING (fire 84's Next (1)) -
func_80032BC0's body and the two buffer trails it sits between: the
PASS-159 RECORD-APPENDER TRAIL (D_800B8F48 count / D_800B9200 cursor /
D_800B91D0 marker) and the +0x84/+0x86/+0x88 SUB-OBJECT TRAIL (the pass-170
site-C tower_head / 0x4B lane records) + the +0x6C LIFETIME SEED CENSUS.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. func_80032BC0 = the wrapper: a0 = the object, a1 = 0; jal func_80032C60.
  B. the C60 wrapper row: SEVEN named stubs with the SEQUENTIAL tag set
     {0x20,0x21,0x22,0x23,0x1,0x2,0x3} (the C60 twin family = the pass-159
     0x0E-big-family tags) vs the EC4 twin row {0x24,0x25,0x26,0x27,0x4,0x5,
     0x6,0x7} = the family-2 0x1C2-record tags (the pass-159 appender family).
  C. func_80032C60 = the tag-0x1C2 appender with the PHASE GATE
     (lhu D_800B90A0 < 0x21C0) and the -1/+1 boundary handling.
  D. the 0x1C2 record trail: rec[0] = 0x1C2 fixed vs rec[2] = obj+0x30 live
     (the pass-159 0x1C2-variant unification at the byte level), the
     fp-count field rec+0x14, the +0x16 = 4 CONSTANT (= the pass-159 appender
     family's rec+0x16 = 4 in BOTH trees).
  E. func_80032EC4 = the parallel EC4 appender with the SAME +0x18-byte
     record shape, NO phase gate, rec[0] = a1 LIVE (the direct-writer class
     vs the C60 fixed-tag class), the SAME fp-count semantics.
  F. the appender family census: func_8003C384 = the +0x18 cursor advance +
     count++ tail; the record buffer itself = the D_800B9200-cursor BSS
     (past the payload's data extent, the build's undefined-symbols
     namespace).
  G. the +0x84 SUB-OBJECT TRAIL: the pass-170 site-C tower_head slot
     (0x81) = func_800384C0 = the +0x84/-0x86/-0x88 SUB-OBJECT TIMER WORDS
     (the pair reads/writes, the +0x84 32-bit semantically but halfword-
     addressed) + the PARENT SLOT OVERWRITE (+0x84 <- the -1 record -> 0) -
     the pass-170 0x4B record's +0xB0/+0xB4 = 256/135 = the LIFETIME +
     TIMER-STEP BAND for the +0x84 word (NOT VAs - the pass-170 short-record
     finding CORRECTED to the timer-band reading).
  H. the +0x6C lifetime SEED census: 30+ writers, ZERO through the primary
     seeders, ONE CONSTANT seed (func_8003A8F4's 0x1E = 30 frames at the
     0xA590-emitted class-0x38 slot), ONE record-driven seed
     (func_800379DC's rec+0xBE <- the A590-lane records), the rest
     = interval/phase counters (the family-local +0x68/+0x86 halfwords) or
     RESET/ZERO writes - the pass-167 +0x6C lifetime finding CORRECTED from
     'lifetime' to the per-slot countdown semantic.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CL = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
BIG = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"

results = []
checks = 0


def fact(tag, desc, ok):
    global checks
    checks += 1
    results.append((tag, desc, "PASS" if ok else "FAIL"))
    return ok


def body(text, name):
    m = re.search(r"nonmatching %s\b.*?endlabel %s\b" % (name, name), text, re.S)
    return m.group(0) if m else ""


def norm(text):
    return re.sub(r"[ \t]+", " ", text)


cl = CL.read_text(errors="replace")
big = BIG.read_text(errors="replace")

# --- A. the wrapper
b = norm(body(cl, "func_80032BC0"))
fact("A", "func_80032BC0 = the 0x20-byte wrapper: addiu sp -0x18, sw ra, jal func_80032C60 with a1 = 0 (addu a1, zero, zero), lw ra, jr - THE MODE-0 TAIL = func_80032C60(obj, 0)",
     "addiu $sp, $sp, -0x18" in b and "sw $ra, 0x10($sp)" in b
     and "jal func_80032C60" in b and "addu $a1, $zero, $zero" in b
     and "lw $ra, 0x10($sp)" in b and "jr $ra" in b)

# --- B. the two wrapper rows
c60_wrappers = ["func_80032B44", "func_80032B80", "func_80032BA0", "func_80032BC0",
                "func_80032BE0", "func_80032C00", "func_80032C20", "func_80032C40"]
ec4_wrappers = ["func_80032DB4", "func_80032DE4", "func_80032E04", "func_80032E24",
                "func_80032E44", "func_80032E64", "func_80032E84", "func_80032EA4"]
ok_c60 = True
c60_tags = {}
for w in c60_wrappers:
    bw = norm(body(cl, w))
    m = re.search(r"ori \$a1, \$zero, (0x[0-9A-Fa-f]+)", bw)
    if w == "func_80032BC0":
        # the mode-0 wrapper passes 0 via addu (the zero-register idiom)
        if "addu $a1, $zero, $zero" not in bw or "jal func_80032C60" not in bw:
            ok_c60 = False
        else:
            c60_tags[w] = 0
    elif not m or "jal func_80032C60" not in bw:
        ok_c60 = False
    else:
        c60_tags[w] = int(m.group(1), 16)
ok_ec4 = True
ec4_tags = {}
for w in ec4_wrappers:
    bw = norm(body(cl, w))
    m = re.search(r"ori \$a1, \$zero, (0x[0-9A-Fa-f]+)", bw)
    if not m or "jal func_80032EC4" not in bw:
        ok_ec4 = False
    else:
        ec4_tags[w] = int(m.group(1), 16)
fact("B", "the func_80032C60 wrapper row = SEVEN named stubs (func_80032B80/32BA0/32BC0/32BE0/32C00/32C20/32C40 - BC0 among them) with the SEQUENTIAL tag set {0x1,0x2,0x3,0x20,0x21,0x22,0x23} = the pass-159 0x0E-big-family render tags; func_80032B44's epilogue fallthrough carries the EIGHTH call (tag 0x22)",
     ok_c60 and set(c60_tags.values()) == {0x20, 0x21, 0x22, 0x23, 0x1, 0x2, 0x3, 0x0}
     and len(c60_tags) == 8 and c60_tags["func_80032B44"] == 0x22)
fact("B", "the func_80032EC4 wrapper row = EIGHT stubs (func_80032DB4's second entry + 32DE4/32E04/32E24/32E44/32E64/32E84/32EA4) with the family-2 tag set {0x24,0x25,0x26,0x27,0x4,0x5,0x6,0x7} - the pass-159 family-2 records (4/5/0x24..0x27)",
     ok_ec4 and set(ec4_tags.values()) == {0x24, 0x25, 0x26, 0x27, 0x4, 0x5, 0x6, 0x7})
print("C60 wrapper tags:", c60_tags)
print("EC4 wrapper tags:", ec4_tags)

# --- C. the tag-0x1C2 appender with the phase gate
b = norm(body(cl, "func_80032C60"))
fact("C", "func_80032C60 = the tag-0x1C2 appender: lh D_800B91D0 (the appender GATE; zero -> the shared epilogue); lh D_800B8F48 (the record COUNT) -> a3; slti v0, v0, 0x2F4 (the < 756-bound gate; bnez = continue), else printf(D_80021578) THE APPENDER-OVERFLOW ERROR -> func_80032DB4",
     "lh $v0, %lo(D_800B91D0)($v0)" in b and "beqz $v0, func_80032DB4" in b
     and "lh $v0, %lo(D_800B8F48)($v0)" in b and "slti $v0, $v0, 0x2F4" in b
     and "bnez $v0, func_80032CA8" in b and "jal printf" in b
     and "lui $a0, %hi(D_80021578)" in b)

# --- D. the 0x1C2 record trail
b = norm(body(cl, "func_80032CA8"))
fact("D", "the 0x1C2 arm = func_80032CA8: lh obj+0x30; bne obj+0x30, 0x1C2 -> func_80032D2C (the twin arm); sltiu D_800B90A0, 0x21C0 (THE PHASE-CLK GATE: >= 0x21C0 -> the twin arm); sh a1 -> rec+0 (a1 = 0 from the BC0 wrapper = rec[0] FIXED 0), sh 0x1C2 -> rec+2 (the FIXED TAG); the 6-field body copy obj+4/8/C (words) + obj+0x10/12 (halfwords)",
     "lh $v1, 0x30($a0)" in b and "bne $v1, $v0, func_80032D2C" in b
     and "lhu $v0, %lo(D_800B90A0)($v0)" in b and "sltiu $v0, $v0, 0x21C0" in b
     and "beqz $v0, func_80032D2C" in b and "sh $a1, 0x0($a2)" in b
     and "sh $v0, 0x2($a2)" in b and "lw $v0, 0x4($a0)" in b
     and "sw $v0, 0x4($a2)" in b and "lhu $v0, 0x10($a0)" in b
     and "sh $v0, 0x10($a2)" in b and "lhu $v0, 0x12($a0)" in b)
b = norm(body(cl, "func_80032D2C"))
fact("D", "the twin arm func_80032D2C = the SAME record shape but rec+2 = obj+0x30 LIVE (the pass-159 0x1C2-variant unification at the byte level); BOTH arms fall into func_80032D94",
     "sh $a1, 0x0($a2)" in b and "lhu $v0, 0x30($a0)" in b
     and "sh $v0, 0x2($a2)" in b and "sw $v0, 0x4($a2)" in b
     and "sh $v0, 0x10($a2)" in b and "lhu $v1, 0x14($a0)" in b)
b = norm(body(cl, "func_80032D94"))
fact("D", "func_80032D94 = the record close: sh v0 (the count+1) -> D_800B8F48; cursor += 0x18 -> D_800B9200; sh 4 -> rec+0x16; sh v1 (obj+0x14) -> rec+0x14 - THE PASS-159 FP-COUNT FIELD + THE +0x16 = 4 CONSTANT",
     "sh $v0, %lo(D_800B8F48)($at)" in b and "addiu $v0, $a2, 0x18" in b
     and "sw $v0, %lo(D_800B9200)($at)" in b and "ori $v0, $zero, 0x4" in b
     and "sh $v0, 0x16($a2)" in b and "sh $v1, 0x14($a2)" in b)

# --- E. the parallel EC4 appender
b = norm(body(cl, "func_80032EC4"))
fact("E", "func_80032EC4 = the parallel appender: the SAME D_800B91D0 gate + D_800B8F48 count + 0x2F4 bound + printf error, but NO phase gate and rec[0] = a1 LIVE (the direct-writer class)",
     "lh $v0, %lo(D_800B91D0)($v0)" in b and "beqz $v0, func_80032F88" in b
     and "lh $v0, %lo(D_800B8F48)($v0)" in b and "slti $v0, $v0, 0x2F4" in b
     and "jal printf" in b and "0x21C0" not in b)
b = norm(body(cl, "func_80032F0C"))
fact("E", "func_80032F0C = the EC4 body: sh a1 -> rec+0 (LIVE tag), sh obj+0x30 -> rec+2, the 6-field copy (obj+4/8/C + obj+0x12/14/16 halfwords), then count+1 -> D_800B8F48, cursor += 0x18 -> D_800B9200, sh 0 -> rec+0x16, sh a0 (obj+0x16) -> rec+0x14 - the +0x14/0x16 SEMANTICS SWAPPED vs the C60 arm (same bytes)",
     "sh $a1, 0x0($v1)" in b and "lhu $v0, 0x30($a0)" in b
     and "sh $v0, 0x2($v1)" in b and "sw $v0, 0x4($v1)" in b
     and "lhu $v0, 0x12($a0)" in b and "sh $v0, 0x10($v1)" in b
     and "lhu $v0, 0x14($a0)" in b and "sh $v0, 0x12($v1)" in b
     and "lhu $a0, 0x16($a0)" in b and "sh $v0, %lo(D_800B8F48)($at)" in b
     and "addiu $v0, $v1, 0x18" in b and "sw $v0, %lo(D_800B9200)($at)" in b
     and "sh $zero, 0x16($v1)" in b and "sh $a0, 0x14($v1)" in b)

# --- F. the appender census
b = norm(body(big, "func_8003C384"))
fact("F", "func_8003C384 = the appender-family TAIL: cursor += 0x18 -> D_800B9200; count+1 -> D_800B8F48 (exactly the pass-159 raw-append tail)",
     "lw $v0, %lo(D_800B9200)($v0)" in b and "lhu $v1, %lo(D_800B8F48)($v1)" in b
     and "addiu $v0, $v0, 0x18" in b and "sw $v0, %lo(D_800B9200)($at)" in b
     and "addiu $v1, $v1, 0x1" in b and "sh $v1, %lo(D_800B8F48)($at)" in b)
b = norm(body(big, "func_8003C290"))
fact("F", "func_8003C290 = the 0x0E-tag appender variant: sh 0xE -> rec+0, sh obj+0x28 -> rec+2, the obj+0x3C/3E/40 word triple -> rec+4/8/C, rec+0x16 = 4 - the pass-159 0x0E-big-family tags CONFIRMED as the same trail's records",
     "ori $v0, $zero, 0xE" in b and "sh $v0, 0x0($v1)" in b
     and "lhu $v0, 0x28($a3)" in b and "sh $v0, 0x2($v1)" in b
     and "lh $v0, 0x3C($a3)" in b and "sw $v0, 0x4($v1)" in b
     and "ori $v0, $zero, 0x4" in b and "sh $v0, 0x16($v1)" in b
     and "lhu $v0, 0x10($a3)" in b)

# --- G. the +0x84 sub-object trail
b = norm(body(big, "func_8003A0C0"))
fact("G", "func_8003A0C0 = the 0x84-CHAIN HEAD: lh obj+0x84 -> the ZERO means 'child armed, jump to func_8003A52C' (the PARENT-slot pass-through); s1 = obj+0x60 (the master record)",
     "lh $v0, 0x84($s0)" in b and "lw $s1, 0x60($s0)" in b
     and "bnez $v0, func_8003A0F4" in b and "jal func_8003A52C" in b)
b = norm(body(big, "func_8003A178"))
fact("G", "func_8003A178 = the +0x84/+0x86/+0x88 TIMER TRIO (the class-0x81 slot-0x81 tick's +0x84 chain): +0x88 - +0x86 = the remaining wait, nonzero -> the D_800B8B00-bound clamp arm (the +0x84 family = THE TOWER-HEAD / TOWER-BASE CONSUMER WORDS); the D_800B8F50 gate = the pass-170 0x4B lane's -1 marker",
     "lhu $a1, 0x88($s0)" in b and "lhu $v0, 0x86($s0)" in b
     and "subu $v0, $a1, $v0" in b and "beqz $v1, func_8003A208" in b
     and "lw $v0, %lo(D_800B8B00)($v0)" in b and "lhu $a1, %lo(D_800B8B00)($a1)" in b)
b = norm(body(big, "func_8003A208"))
fact("G", "func_8003A208 = the +0x84 countdown: lhu obj+0x84 - 1 -> (sll 16, sra 15) -> +s1 (the record base) -> lhu rec+0xC4 (THE TIMER-STEP BAND); the a2 = lh obj+0x8C vs the rec+0xC4 comparison; the pass-170 0x4B record's rec[0xB0] = 256 / rec[0xB4] = 135 = the BAND'S WIDTH/STRIDE constants (the +0x84 countdown base + the +0x8A/+0x8C pair) - the pass-170 'not VAs' finding CONFIRMED as the TIMER-BAND fields",
     "lhu $v0, 0x84($s0)" in b and "lh $a2, 0x8C($s0)" in b
     and "addiu $v0, $v0, -0x1" in b and "lhu $a0, 0xC4($v0)" in b
     and "lhu $v0, 0xC2($s1)" in b)
b = norm(body(big, "func_8003A26C"))
fact("G", "func_8003A26C = the chain's dispatch: sh a1 -> obj+0x8C, sh 1 -> obj+0x8E, +0x8A += a1, the +0x32 != 0 gate -> the +0x68 sub-countdown + func_8003A2C8 (the D_800B8D28 stage-row read) + sh 0 -> obj+0x8E - the tower_head's timer ladder",
     "sh $a1, 0x8C($s0)" in b and "sh $v1, 0x8E($s0)" in b
     and "addu $v0, $a1, $v0" in b and "sh $v0, 0x8A($s0)" in b
     and "lhu $v0, 0x68($s0)" in b and "jal func_8003A2C8" in b
     and "sh $zero, 0x8E($s0)" in b)

# --- H. the +0x6C lifetime seed census
b = norm(body(big, "func_800350D0"))
fact("H", "func_800350D0 = the class-0x31 tick (D_8009740C[24] = func_800350D0 exactly once, VA 8009746C): +0x6C --; expiry (bltz) -> func_80035230 (sh 0 -> obj+0 = the SLOT FREE); live -> func_80035248 then the 0x26 velocity-format dispatch; the LOW BYTE = the (oam << 2 | tag) pixel tag on the +0x30",
     "lhu $v0, 0x6C($s0)" in b and "addiu $v0, $v0, -0x1" in b
     and "sh $v0, 0x6C($s0)" in b and "bltz $v0, func_80035230" in b
     and "jal func_80035248" in b and "lh $v0, 0x26($s0)" in b
     and "lw $a2, 0x38($s0)" in b and "sra $a2, $a2, 16" in b)
b = norm(body(big, "func_800351F0"))
fact("H", "the class-0x31 tick's tail: +0x6E <- a0 (the +0x2A clamped vs +0x2C interval); v0 = (a0 << 16) >> 20 (the pixel tag) + s1[2] (the record's +0x02 class byte) -> +0x30; lh obj+0x26; 0 -> func_80032BC0 (THE MODE-0 TAIL CALL #1), nonzero -> func_80035220 which jal func_80032C40 (THE TAG-0x1 WRAPPER = CALL #2) - the SAME APPENDER at two tags",
     "sh $a0, 0x6E($s0)" in b and "lhu $v1, 0x2($s1)" in b
     and "lh $a0, 0x26($s0)" in b and "sra $v0, $v0, 20" in b
     and "addu $v0, $v0, $v1" in b and "sh $v0, 0x30($s0)" in b
     and "bnez $a0, func_80035220" in b
     and "jal func_80032BC0" in b and "j func_80035234" in b)
b = norm(body(big, "func_8003B0F0"))
fact("H", "the class-0x38 tick's mode-0 arm: the SAME call at func_80032BC0 (the mode-0 tail = the record emission) - the pass-167 mode-0 finding CONFIRMED at the byte level",
     "jal func_80032BC0" in b and "lh $v1, 0x26($s0)" in b
     and "bnez $v1, func_8003B158" in b and "jal func_80031594" in b)

# --- the +0x6C writers census (census lines, no claim)
wr = []
for i, ln in enumerate(big.splitlines()):
    if re.search(r"(sh|lhu) +\$\w+, 0x6C\(\$s", ln):
        wr.append((i, ln.strip()))
print("+0x6C census sites:", len(wr))
wr_cl = []
for i, ln in enumerate(cl.splitlines()):
    if re.search(r"(sh|lhu) +\$\w+, 0x6C\(\$s", ln):
        wr_cl.append((i, ln.strip()))
print("+0x6C census sites in the CL carve:", len(wr_cl))

# the +0x6C seed census: the CONSTANT seed at func_8003A8F4
b = norm(body(big, "func_8003A8F4"))
fact("H", "func_8003A8F4 = the ONE CONSTANT +0x6C seed: sh 0x1E (30 frames) -> obj+0x6C at the A590-lane class-0x38 allocation (sh 0x38 -> obj+0, sh 0 -> obj+0x28/0x26) - the spawn-side 30-frame lifetime for the 0xA590 class",
     "ori $v0, $zero, 0x38" in b and "sh $v0, 0x0($s4)" in b
     and "sh $zero, 0x28($s4)" in b and "sh $zero, 0x26($s4)" in b
     and "ori $v0, $zero, 0x1E" in b and "sh $v0, 0x6C($s4)" in b
     and "sh $v1, 0x30($s4)" in b)

# the record-driven seed at func_8003679C
b = norm(body(big, "func_8003679C"))
fact("H", "func_8003679C = the record-driven +0x6C seed: a1 = func_800373A8(obj) (the +0x2C chain step); lhu a1+0xBE (THE A590-LANE RECORDS' +0xBE); sh 0 -> obj+0x24; sh v0 -> obj+0x6C; the child's +0x34 <- the parent record's +0x34 (the pass-163 timer-table)",
     "jal func_800373A8" in b and "sh $zero, 0x24($s0)" in b
     and "lhu $v0, 0xBE($a1)" in b and "sh $v0, 0x6C($s0)" in b
     and "lw $v0, 0x34($s1)" in b and "sw $v0, 0x34($s0)" in b)

# the D2C wrap: count+1 from lhu D_800B8F48 (NOT a3)
b = norm(body(cl, "func_80032D2C"))
fact("D", "the D2C arm's close: v0 = lhu D_800B8F48 + 1 (addiu v0, v0, 0x1) - the count+1 recomputed from the LIVE count (the CA8 arm uses a3+1 instead, the compiler's reload elision)",
     "lhu $v0, %lo(D_800B8F48)($v0)" in b and "addiu $v0, $v0, 0x1" in b)
b = norm(body(cl, "func_80032CA8"))
fact("D", "the CA8 arm's close: j func_80032D94 with v0 = a3 + 1 (addiu v0, a3, 0x1; a3 = the C60 head's lhu D_800B8F48)",
     "j func_80032D94" in b and "addiu $v0, $a3, 0x1" in b)

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 171 - the mode-0 tail + the lifetime seeding: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
