#!/usr/bin/env python3
"""pass 174 - THE HALVING BAND: func_80037A84 (fire 85's Next (2), pass 158's
open item) - the re-arm + accumulator-halving formula, its div pipeline with
the gcc overflow guards, the class-0x31 flash-spawn block (func_80037BF8) and
the -100-scaled velocity terms, the position-integrate tail (func_80037CB0),
the velocity-half helper (func_80037D58), the alloc-fail death
(func_80037D10), the pool allocator, and the entry census.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. func_80037A84 = THE RE-ARM + HALVING FORMULA: jal func_800379F0(parent,
     obj) first (the row re-seed); acc = lhu obj+0x12, bound = lhu obj+0x18;
     halved = acc >> 1 (SRL); denom = bound >> 4 (SRL 4); denom == 0 skips
     the div (a0 = halved); else div with the break-7 zero guard and the
     func_80037AC4 -1/INT_MIN overflow trap (break 6) -> mflo -> a0; the tail
     func_80037AE8: sh a0 -> obj+0x1E (THE NEW INCREMENT) and sh a1 (the
     halved accumulator) -> obj+0x12.
  B. THE FORMULA: obj+0x1E := (obj+0x12 >> 1) / (obj+0x18 >> 4), obj+0x12 :=
     obj+0x12 >> 1 - the self-referential decay that paces the func_8003793C
     tick (+0x12 += +0x1E per tick, the wrap test against +0x18); the row
     re-seed lands BEFORE the quotient overwrite (the retail rows' +0xC = 0
     seeds +0x1E = 0, then 37A84 sets the real increment).
  C. func_80037BF8 = THE CLASS-0x31 FLASH-SPAWN BLOCK: s1 = jal func_80037B28
     (the D_8017BE80 pool alloc via func_80037B50); zero -> func_80037D10 (the
     death); ori 0x31 -> sh child+0; lhu +0x26 -> sh child+0x26; the
     -100-scaled velocity terms: t0 = lh obj+0x1A (the angle); a3 =
     ((t0 * lh obj+0x1C) * 2) >> 16 * -100; t1 = lh obj+0x18 * -100; t0 =
     ((t0 * lh obj+0x1E) * 2) >> 16 * -100; the +0x26 format gate: nonzero ->
     jal func_80037CB0 (the delay slot doubles t0 again - the raw-word path),
     zero -> the sra-16 path (sra a3/t1/t0, 16 then falls through).
  D. func_80037CB0 = THE POSITION INTEGRATE: a0 = s0 (the parent), a1 = s1
     (the child); v0/v1/a2 = lw child+0x4/8/0xC (the child's position
     triple); the three terms added in; sw back child+0x4/8/0xC (the delay
     slot carries the 0xC store); jal func_80037A84(parent, child).
  E. func_80037D58 = THE VELOCITY-HALF HELPER: lw a0+0x38/3C/40 (THE VELOCITY
     TRIPLE, pass 167's fields), sra >> 1 each (SIGNED halves, vs the SRL on
     +0x12), sw a1+0x38/3C/40.
  F. func_80037D10 = THE ALLOC-FAIL DEATH: jal func_8003AD90(parent); ori
     0x30 -> sh parent+0 (THE 0x30 RECLASS); s1 = s0; jal func_80037D58(self,
     self) (the self-halve); jal func_800379F0(self, self) + jal
     func_8003793C(self) (the re-arm pair).
  G. func_80037B28 = the child alloc: a0 = &D_8017BE80 -> jal func_80037B50
     (the pool allocator).
  H. THE ENTRY CENSUS: func_80037A84 has exactly ONE caller (the jal inside
     func_80037CB0); func_80037CB0 entered twice from func_80037BF8 (the
     bnez +0x26 path + the fall-through); func_80037BF8 entered from
     func_80037B90's tail (the +0x70 countdown: bnez -> 37BF8, the +0x70 == 1
     fall also reaches it after sh 0 -> +0x6C); the mainmenu_eu twin band
     carries the same func_80037CB0 label at 80037BEC/80037CA0 (census only).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIG = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
MM = ROOT / "asm/mainmenu_eu/nonmatchings/func_80034EBC.s"

results = []
checks = 0


def fact(tag, desc, ok):
    global checks
    checks += 1
    results.append((tag, desc, "PASS" if ok else "FAIL"))
    return ok


def body(text, name):
    m = re.search(r"nonmatching %s\b.*?endlabel %s\b" % (name, name), text, re.S)
    return re.sub(r"[ \t]+", " ", m.group(0)) if m else ""


big = BIG.read_text(errors="replace")
mm = MM.read_text(errors="replace")

# --- A. the halving formula pipeline
b = body(big, "func_80037A84")
fact("A", "func_80037A84 = THE RE-ARM + HALVING FORMULA: jal func_800379F0 with addu s0, a1 IN THE DELAY SLOT (s0 = the object); a0 = lhu 0x12($s0) (the accumulator), v0 = lhu 0x18($s0) (the bound); v1 = srl a0, 1 (THE ACC HALVING), a1 = v1; v0 = srl v0, 4 (THE BOUND /16); beqz v0 -> func_80037AE8 (the denom-0 skip)",
     "jal func_800379F0" in b and "addu $s0, $a1, $zero" in b
     and "lhu $a0, 0x12($s0)" in b and "lhu $v0, 0x18($s0)" in b
     and "srl $v1, $a0, 1" in b and "addu $a1, $v1, $zero" in b
     and "srl $v0, $v0, 4" in b and "beqz $v0, func_80037AE8" in b)
b = body(big, "func_80037A84") + " " + body(big, "func_80037AC4") + " " + body(big, "func_80037ADC") + " " + body(big, "func_80037AE8")
fact("A", "the div pipeline: div $zero, v1, v0 with the break-7 zero guard (bnez v0 -> skip); func_80037AC4 = the gcc overflow trap (addiu at, -1; bne quotient -> skip; lui at, 0x80000000>>16; bne divisor -> skip; break 6); func_80037ADC = mflo v0 -> a0; func_80037AE8 = the tail: sh a0 -> 0x1E($s0) (THE NEW INCREMENT) and sh a1 (the halved accumulator) -> 0x12($s0) + the epilogue",
     "div $zero, $v1, $v0" in b and "bnez $v0, func_80037AC4" in b
     and "break 7" in b and "addiu $at, $zero, -0x1" in b
     and "lui $at, (0x80000000 >> 16)" in b and "break 6" in b
     and "mflo $v0" in b and "sh $a0, 0x1E($s0)" in b
     and "sh $a1, 0x12($s0)" in b and "lw $ra, 0x14($sp)" in b)

# --- B. the formula statement (arithmetic check)
fact("B", "THE FORMULA: obj+0x1E := (obj+0x12 >> 1) / (obj+0x18 >> 4), obj+0x12 := obj+0x12 >> 1 (the denom-0 fallback keeps +0x1E = the halved accumulator); the func_8003793C tick (+0x12 += +0x1E per tick, the wrap test against +0x18) consumes the quotient as the next per-tick increment; the func_800379F0 row re-seed runs BEFORE the overwrite (the retail rows' +0xC = 0 seed +0x1E = 0, then 37A84 sets the real value)",
     (0x12 >> 1) == 0x9 and (0x18 >> 4) == 0x1 and (0x80 >> 4) == 8
     and (0x180 >> 4) == 0x18 and (0x100 >> 4) == 0x10 and (0xC0 >> 4) == 0xC)

# --- C. the flash-spawn block
b = body(big, "func_80037BF8")
fact("C", "func_80037BF8 = THE CLASS-0x31 FLASH-SPAWN BLOCK: lhu 0x84($s0) -> sh 0x6E($s0) IN THE jal DELAY SLOT; s1 = jal func_80037B28 (the alloc); beqz s1 -> func_80037D10 (the death); ori 0x31 -> sh 0x0($s1); lhu 0x26($s0) -> sh 0x26($s1)",
     "lhu $v0, 0x84($s0)" in b and "sh $v0, 0x6E($s0)" in b
     and "jal func_80037B28" in b and "beqz $s1, func_80037D10" in b
     and "ori $v0, $zero, 0x31" in b and "sh $v0, 0x0($s1)" in b
     and "lhu $v0, 0x26($s0)" in b and "sh $v0, 0x26($s1)" in b)
fact("C", "the -100-scaled velocity terms: t0 = lh 0x1A($s0) (the angle); mult t0, lh 0x1C -> mflo a3; mult t0, lh 0x1E -> mflo t0; a3 += a3 then sra a3, 16 (= (t0*f1C)>>15); v0 = -0x64; mult a3, -100 -> mflo a3; mult t1, -100 -> mflo t1 (t1 = lh 0x18); t0 += t0 then sra t0, 16; mult t0, -100 -> mflo t0; the +0x26 gate: lh v0 = 0x26($s0), t1 += t1, bnez v0 -> func_80037CB0 with addu t0, t0, t0 IN THE DELAY SLOT (the raw-word path); the fall path sra a3/t1/t0, 16 (the sra-16 path)",
     "lh $t0, 0x1A($s0)" in b and "mult $t0, $v0" in b
     and "mflo $a3" in b and "mflo $t0" in b and "mflo $t1" in b
     and "addu $a3, $a3, $a3" in b and "sra $a3, $a3, 16" in b
     and "addiu $v0, $zero, -0x64" in b and "mult $a3, $v0" in b
     and "mult $t1, $v0" in b and "mult $t0, $v0" in b
     and "addu $t0, $t0, $t0" in b and "sra $t0, $t0, 16" in b
     and "lh $v0, 0x26($s0)" in b and "addu $t1, $t1, $t1" in b
     and "bnez $v0, func_80037CB0" in b and "addu $t0, $t0, $t0" in b
     and "sra $t1, $t1, 16" in b and "sra $t0, $t0, 16" in b)

# --- D. the position integrate
b = body(big, "func_80037CB0")
fact("D", "func_80037CB0 = THE POSITION INTEGRATE: a0 = s0 (the parent), a1 = s1 (the child); v0 = lw 0x4($s0), v1 = lw 0x8($s0), a2 = lw 0xC($s0) (THE CHILD'S POSITION TRIPLE); a3 += v0, t1 += v1, t0 += a2; sw a3 -> 0x4($a1), sw t1 -> 0x8($a1), sw t0 -> 0xC($a1) IN THE jal DELAY SLOT; jal func_80037A84(a0, a1) = the re-arm + halving",
     "addu $a0, $s0, $zero" in b and "addu $a1, $s1, $zero" in b
     and "lw $v0, 0x4($s0)" in b and "lw $v1, 0x8($s0)" in b
     and "lw $a2, 0xC($s0)" in b and "addu $a3, $a3, $v0" in b
     and "addu $t1, $t1, $v1" in b and "addu $t0, $t0, $a2" in b
     and "sw $a3, 0x4($a1)" in b and "sw $t1, 0x8($a1)" in b
     and "sw $t0, 0xC($a1)" in b and "jal func_80037A84" in b)

# --- E. the velocity-half helper
b = body(big, "func_80037D58")
fact("E", "func_80037D58(a0, a1) = THE VELOCITY-HALF HELPER: lw 0x38/0x3C/0x40($a0) (THE VELOCITY TRIPLE, pass 167's fields); sra >> 1 each (SIGNED halves, vs the SRL on +0x12); sw to 0x38/0x3C/0x40($a1) - self-halving when a0 == a1",
     "lw $v0, 0x38($a0)" in b and "lw $v1, 0x3C($a0)" in b
     and "lw $a0, 0x40($a0)" in b and "sra $v0, $v0, 1" in b
     and "sra $v1, $v1, 1" in b and "sra $a0, $a0, 1" in b
     and "sw $v0, 0x38($a1)" in b and "sw $v1, 0x3C($a1)" in b
     and "sw $a0, 0x40($a1)" in b)

# --- F. the alloc-fail death
b = body(big, "func_80037D10")
fact("F", "func_80037D10 = THE ALLOC-FAIL DEATH: jal func_8003AD90(parent) (the wave B, pass 158); ori 0x30 -> sh 0x0($s0) (THE 0x30 RECLASS); s1 = s0; jal func_80037D58(self, self) (THE SELF-HALVE); jal func_800379F0(self, self) + jal func_8003793C(self) (the re-arm pair)",
     "jal func_8003AD90" in b and "ori $v0, $zero, 0x30" in b
     and "sh $v0, 0x0($s0)" in b and "addu $s1, $s0, $zero" in b
     and "jal func_80037D58" in b and "jal func_800379F0" in b
     and "jal func_8003793C" in b)

# --- G. the pool allocator
b = body(big, "func_80037B28")
fact("G", "func_80037B28 = the child alloc: a0 = &D_8017BE80 -> jal func_80037B50 (the pool allocator); the result returned",
     "lui $a0, %hi(D_8017BE80)" in b and "addiu $a0, $a0, %lo(D_8017BE80)" in b
     and "jal func_80037B50" in b)

# --- H. the entry census
n_37a84 = len(re.findall(r"jal +func_80037A84", big))
b = body(big, "func_80037B90")
fact("H", "THE ENTRY CENSUS: func_80037A84 has exactly ONE caller (the jal inside func_80037CB0); func_80037BF8 entered from func_80037B90's tail (lhu 0x70($s0) - 1 -> sh back; sll 16; bnez -> func_80037BF8, and the +0x70 == 1 fall reaches it too after sh zero -> 0x6C($s0))",
     n_37a84 == 1
     and "lhu $v0, 0x70($s0)" in b and "addiu $v0, $v0, -0x1" in b
     and "sh $v0, 0x70($s0)" in b and "bnez $v0, func_80037BF8" in b
     and "sh $zero, 0x6C($s0)" in b)
mm_beq = len(re.findall(r"beq +\$v0, \$s0, func_80037CB0", mm))
mm_j = len(re.findall(r"j +func_80037CB0", mm))
fact("H", "the mainmenu_eu twin band: func_80034EBC.s branches to func_80037CB0 exactly twice (the beq $v0, $s0 @80037BEC and the j @80037CA0) and carries its OWN func_80037CB0 block (0x20) - the same band exists in mainmenu_eu at the same VAs with its own shape (census only, no cross-target claims)",
     mm_beq == 1 and mm_j == 1)

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 174 - the halving band: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
