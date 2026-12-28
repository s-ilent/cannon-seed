#!/usr/bin/env python3
"""pass 152 - the SLAVE_ENTRY seat row: the four class drawers, the shared
sub-arms, the 0x3B2/0x3E2/0x100 bands' producers, the dead-gate verdict on
D_800B8D60, the vsprintf engine call, the mode-3 digit display, the full
12-arm dispatch with the mode->string mapping, and the state writers
(worklog fire 72 Next (1)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE MODE-3 HEAD: func_80043938 = func_800236CC(D_80021F1c
     "SLAVE_ENTRY") -> func_80043984(0x3E2, 0x3B2) -> func_800440CC ->
     func_80044104 -> func_80043FE0.
  B. THE SEAT WALKER: func_80043984(cx=0x3E2, cy=0x3B2) keeps s4=cx, s3=cy,
     s2=-0xB9 (y base), s1=i, s0=D_8017E048; the loop head func_800439B8
     dispatches class = lhu +0xA & 3 to shims {43A04->B0C, 43A34->BB4,
     43A68->DF0, 43A9C->E8C}; every shim passes (obj, i, cx, cy, y) with y
     at stack+0x10; the tail func_80043AC8 advances s4/s3/s1, y += 0x7A,
     loops while i+1 < 4, s0 += 0x10.
  C. THE CLASS-0 DRAWER func_80043B0C: E94(cy,y), EC4(obj,y), F28(y),
     F80(obj,y), 44060(i,y), MAPPER(obj,i,y), 4409C(cx,y).
  D. THE CLASS-1 DRAWER func_80043BB4: E94(cy,y), F54(y), 44060(i,y),
     MAPPER(obj,i,y), 4409C(cx,y).
  E. THE CLASS-2 DRAWER func_80043DF0: 44060(i,y), E94(cy,y),
     E8C(obj,i,cx,cy,y) [the class-3 no-op as a sub-call], 4421C(i,y).
  F. THE CLASS-3 DRAWER func_80043E8C = jr ra; nop (0x8 bytes).
  G. THE LANDED WRAPPERS (the counters ARE keys): src/func_80043E94.c =
     func_80041AB0(x, y, 0x4B) [cy band 0x3B2+i]; src/func_80044060.c =
     func_80041AB0(i*4+0x100, y, 0x14) [the per-seat tag band 0x100+4i];
     src/func_8004409C.c = func_80041AB0(x, y, 0x17) [cx band 0x3E2+i];
     all three are landed c rows in the yaml (0x24694/0x24860/0x2489C).
  H. THE STATIC ARMS: func_800440CC = {0x3DC, -0x73, -0x53} + {0x3DF,
     -0x46, -0x49}; func_80044104 = {0x3E8, 0x73, -0x53} + {0x3E0, 0x46,
     -0x49}; func_80043F28 = {0x3B0, y, -0x17} (class 0), func_80043F54 =
     {0x3B1, y, -0x17} (class 1); func_80043F80 = {0x3F6, y, 0x32} gated
     B8D60 == 2 && lhu B9258 & 0x30; func_800441CC/441F4 = {0x3EA, -0x5A,
     -0x3C} / {0x3EC, 0x32, -0x3C} gated B9258 & 0x1C (mode 11).
  I. THE DEAD-GATE VERDICT: D_800B8D60 is written ONLY zero (func_80041C44
     @80041CD4 and func_80041DEC @80041E60, both sh zero; no other writer
     in the tree) -> the == 2 branches in func_80043EC4 and func_80043F80
     never open in retail JP; func_80043EC4 = vsprintf(D_800B8954 "%d",
     D_800B8FC8 - lh obj+0) into EC4's own stack buffer and returns - the
     output has no consumer -> the countdown call is dead twice over.
  J. THE VSPRINTF ENGINE: func_800454D8(out, fmt, ...) - the varargs spill
     (a0@0x258, a1@0x25C, a2@0x260, a3@0x264), lb a1[0] with 0 ->
     func_80046228 done, '%' (0x25) dispatch; D_800B8954 = "%d".
  K. THE MODE-3 DIGIT DISPLAY: func_80043FE0 early-outs while B8D60 != 0
     (always falls through in retail: B8D60 == 0), then B9228 != 0 gate,
     then two nibble digits of D_800B94F0 ((>>4)&0xF and &0xF, each
     + 0x3BF) at (-0xA, -0x36) and (0x16, -0x36), then {0x3E1, 0, -0x2C}.
  L. THE DISPATCH TABLE: jtbl_80021EC4 = 12 arms -> epilogue func_800438B0
     (mode 0), func_800438C0 (mode 1), func_80043908 gated lh B94E0 == 4
     (mode 2), func_80043938 (mode 3), func_8004413C (mode 4), func_800442E4
     (mode 5), func_800443D4 (mode 6), func_8004446C (mode 7), func_80044538
     (mode 8), func_80044A4C (mode 9), func_80044B30 (mode 10), func_80044170
     (mode 11). The strings: D_80021EF4 "SLAVE_CLR_MSG_BOARD" (mode 1),
     D_80021F08 "SLAVE_WINDOW_MGR" (mode 2), D_80021F1C "SLAVE_ENTRY"
     (mode 3), D_80021F28 "SLAVE_TAKEOFF" (mode 4), D_80021F38
     "SLAVE_DEPATURE" (mode 11) - the string-table order is NOT the arm
     order. Modes 4 and 11 reuse func_80043984(0x3E2, 0x3B2) verbatim.
  M. THE STATE WRITERS: func_800419B0 = the UI-state publisher (v1 ->
     D_800B8F78 the system_mode, t3 -> D_800B9228, t4 -> D_800B94F0, plus
     11 more halfwords; lhu D_800B8FC0 -> s0 -> D_800B8CD0); func_80041C44
     = the zero-reset block (B9228 = 0, sw zero D_800B90B0, B8D60 = 0,
     0x2710 -> B91E8/B92C8, v1 -> B8FC8); func_80041DEC carries the second
     reset pair (B8D60 = 0 @41E60, v1 -> B8FC8 @41E78).
  N. THE EU MIRROR: shape-equal (funcs/D_ masked, whitespace collapsed per
     the fire-72 lesson) on {func_800440CC, func_80043CEC}, {func_80043B0C,
     func_8004372C}, {func_80043938, func_80043558}, {func_80043DF0,
     func_80043A10} - 14/42/19/39 insns; JP's shared epilogue twin is EU's
     func_80043E94 (0x14 epilogue bytes at EU 80043E94 = JP 80044274 - 0x3E0)
     while JP's 0x80043E94 label is the landed c row (yaml
     [0x24694, c, func_80043E94] # 0x30) - same numeric address, different
     code in the two region maps.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

fact_no = [0]
failures = []


def fact(tag, text):
    fact_no[0] += 1
    print(f"[{tag} {fact_no[0]:03d}] {text}")


def check(cond, tag, text):
    if cond:
        fact(tag, text)
    else:
        failures.append(f"{tag}: {text}")
        print(f"[{tag} FAIL] {text}")


INSN_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/(.*)")


def grab(path, va, n=1):
    lines = Path(path).read_text(errors="replace").splitlines()
    out = []
    for i, l in enumerate(lines):
        m = INSN_RE.search(l)
        if m and int(m.group(2), 16) == va:
            for x in lines[i:i + n]:
                mx = INSN_RE.search(x)
                if mx:
                    out.append(re.sub(r"\s+", " ", mx.group(4).strip()))
            break
    return out


def insn_at(path, va):
    g = grab(path, va, 1)
    return g[0] if g else ""


def body_insns(path, lbl):
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"glabel " + lbl + r"\n(.*?)endlabel " + lbl, txt, re.S)
    if not m:
        return None
    insns = []
    for line in m.group(1).splitlines():
        mm = INSN_RE.search(line)
        if mm:
            insns.append(re.sub(r"\s+", " ", mm.group(4).strip()))
    return insns


def mask(insns):
    return [re.sub(r"func_[0-9A-Fa-f]{8}", "F", re.sub(r"D_[0-9A-Fa-f]{8}", "D", i))
            for i in insns]


G42 = ROOT / "asm/g3org_jp/nonmatchings/func_80042DEC.s"
G40 = ROOT / "asm/g3org_jp/nonmatchings/func_800440CC.s"
GE4 = ROOT / "asm/g3org_jp/nonmatchings/func_80043EC4.s"
G54 = ROOT / "asm/g3org_jp/nonmatchings/func_800454D8.s"
G34 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
DBIG = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
DFMT = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
EU42 = ROOT / "asm/g3org_eu/nonmatchings/func_80041C08.s"
EU40 = ROOT / "asm/g3org_eu/nonmatchings/func_80043CEC.s"

# ---------------------------------------------------------------- A
print("== A: the mode-3 head ==")
check(insn_at(G42, 0x80043948) == "jal func_800236CC"
      and insn_at(G42, 0x80043944) == "addiu $a0, $a0, %lo(D_80021F1C)",
      "A", "func_80043938 prints D_80021F1C via func_800236CC")
check('asciz "SLAVE_ENTRY"' in DBIG.read_text(errors="replace"),
      "A", "D_80021F1C = the string \"SLAVE_ENTRY\"")
check(insn_at(G42, 0x80043950) == "ori $a0, $zero, 0x3E2"
      and insn_at(G42, 0x80043954) == "jal func_80043984"
      and insn_at(G42, 0x80043958) == "ori $a1, $zero, 0x3B2",
      "A", "the seat walk func_80043984(0x3E2, 0x3B2) - the two counters are the sprite-key band bases")
check(insn_at(G42, 0x8004395C) == "jal func_800440CC"
      and insn_at(G42, 0x80043964) == "jal func_80044104"
      and insn_at(G42, 0x8004396C) == "jal func_80043FE0",
      "A", "then the three static arms func_800440CC -> func_80044104 -> func_80043FE0")

# ---------------------------------------------------------------- B
print("== B: the seat walker ==")
check(insn_at(G42, 0x800439A8) == "addiu $s2, $zero, -0xB9"
      and insn_at(G42, 0x800439B4) == "addiu $s0, $s0, %lo(D_8017E048)",
      "B", "func_80043984: s2 = -0xB9 (the y base), s0 = D_8017E048 (the 0x10-byte seat objects)")
check(insn_at(G42, 0x800439B8) == "lhu $v0, 0xA($s0)"
      and insn_at(G42, 0x800439C0) == "andi $v1, $v0, 0x3",
      "B", "the loop head reads class = lhu +0xA & 3")
check(insn_at(G42, 0x800439C8) == "beq $v1, $v0, func_80043A34"
      and insn_at(G42, 0x80043A24) == "jal func_80043B0C"
      and insn_at(G42, 0x80043A58) == "jal func_80043BB4",
      "B", "class dispatch: 0 -> shim func_80043A04 -> drawer func_80043B0C, 1 -> func_80043A34 -> func_80043BB4")
check(insn_at(G42, 0x800439EC) == "beq $v1, $v0, func_80043A68"
      and insn_at(G42, 0x80043A8C) == "jal func_80043DF0"
      and insn_at(G42, 0x80043ABC) == "jal func_80043E8C",
      "B", "class 2 -> shim func_80043A68 -> drawer func_80043DF0, class 3 -> func_80043A9C -> func_80043E8C")
check(insn_at(G42, 0x80043AC4) == "addiu $s2, $s2, 0x7A"
      and insn_at(G42, 0x80043AE0) == "slti $v0, $v0, 0x4"
      and insn_at(G42, 0x80043AE8) == "addiu $s0, $s0, 0x10",
      "B", "the tail func_80043AC8: y += 0x7A per seat, loop while i+1 < 4, obj += 0x10")
check(insn_at(G42, 0x80043A1C) == "sra $a2, $a2, 16"
      and insn_at(G42, 0x80043A18) == "sll $a2, $s4, 16"
      and insn_at(G42, 0x80043B30) == "lh $s0, 0x38($sp)",
      "B", "each shim passes (obj, i, cx, cy) in a0..a3 with y at stack+0x10 (the callee's 0x38($sp))")

# ---------------------------------------------------------------- C
print("== C: the class-0 drawer ==")
seq = [
    (0x80043B3C, "jal func_80043E94"), (0x80043B48, "jal func_80043EC4"),
    (0x80043B50, "jal func_80043F28"), (0x80043B5C, "jal func_80043F80"),
    (0x80043B70, "jal func_80044060"), (0x80043B80, "jal func_80043C44"),
    (0x80043B90, "jal func_8004409C"),
]
ok = all(insn_at(G42, va) == want for va, want in seq)
check(ok, "C", "func_80043B0C (class 0) = the 7-step chain E94(cy,y) -> EC4(obj,y) -> F28(y) -> F80(obj,y) -> 44060(i,y) -> MAPPER(obj,i,y) -> 4409C(cx,y)")

# ---------------------------------------------------------------- D
print("== D: the class-1 drawer ==")
seq = [
    (0x80043BE4, "jal func_80043E94"), (0x80043BEC, "jal func_80043F54"),
    (0x80043C00, "jal func_80044060"), (0x80043C10, "jal func_80043C44"),
    (0x80043C20, "jal func_8004409C"),
]
ok = all(insn_at(G42, va) == want for va, want in seq)
check(ok, "D", "func_80043BB4 (class 1) = the 5-step chain E94(cy,y) -> F54(y) -> 44060(i,y) -> MAPPER(obj,i,y) -> 4409C(cx,y) - no EC4/F28/F80")

# ---------------------------------------------------------------- E
print("== E: the class-2 drawer ==")
seq = [
    (0x80043E28, "jal func_80044060"), (0x80043E3C, "jal func_80043E94"),
    (0x80043E58, "jal func_80043E8C"), (0x80043E64, "jal func_8004421C"),
]
ok = all(insn_at(G42, va) == want for va, want in seq)
check(ok, "E", "func_80043DF0 (class 2) = the 4-step chain 44060(i,y) -> E94(cy,y) -> E8C(obj,i,cx,cy,y) -> SELECTOR(i,y)")
check(insn_at(G42, 0x80043E44) == "sw $s3, 0x10($sp)"
      and insn_at(G42, 0x80043E54) == "sra $a2, $s1, 16",
      "E", "the class-3 sub-call carries the full 5-arg shape (y re-stored to stack+0x10)")

# ---------------------------------------------------------------- F
print("== F: the class-3 drawer ==")
check(insn_at(G42, 0x80043E8C) == "jr $ra" and insn_at(G42, 0x80043E90) == "nop"
      and Path(str(G42)).read_text(errors="replace").find("nonmatching func_80043E8C, 0x8") >= 0,
      "F", "func_80043E8C (class 3) = jr ra; nop - the 0x8-byte no-op; class-2 seats call it as an empty sub-step")

# ---------------------------------------------------------------- G
print("== G: the landed wrappers (the counters ARE keys) ==")
src_e94 = (ROOT / "src/func_80043E94.c").read_text(errors="replace")
check("func_80041AB0(x, y, 0x4B);" in src_e94
      and "void func_80043E94(short x, short y)" in src_e94,
      "G", "src/func_80043E94.c = func_80041AB0(x, y, 0x4B) - the cy band: the drawers append key 0x3B2+i")
src_60 = (ROOT / "src/func_80044060.c").read_text(errors="replace")
check("func_80041AB0((short)(x * 4 + 0x100), y, 0x14);" in src_60,
      "G", "src/func_80044060.c = func_80041AB0(i*4+0x100, y, 0x14) - the per-seat tag band 0x100+4i")
src_9c = (ROOT / "src/func_8004409C.c").read_text(errors="replace")
check("func_80041AB0(x, y, 0x17);" in src_9c,
      "G", "src/func_8004409C.c = func_80041AB0(x, y, 0x17) - the cx band: key 0x3E2+i")
yaml = (ROOT / "config/splat.g3org_jp.yaml").read_text(errors="replace")
check("[0x24694, c, func_80043E94]" in yaml
      and "[0x24860, c, func_80044060]" in yaml
      and "[0x2489C, c, func_8004409C]" in yaml,
      "G", "all three wrappers are landed c rows in the yaml (0x24694/0x24860/0x2489C)")

# ---------------------------------------------------------------- H
print("== H: the static arms ==")
check(insn_at(G40, 0x800440D4) == "ori $a0, $zero, 0x3DC"
      and insn_at(G40, 0x800440D8) == "addiu $a1, $zero, -0x73"
      and insn_at(G40, 0x800440E0) == "addiu $a2, $zero, -0x53"
      and insn_at(G40, 0x800440E4) == "ori $a0, $zero, 0x3DF"
      and insn_at(G40, 0x800440E8) == "addiu $a1, $zero, -0x46"
      and insn_at(G40, 0x800440F0) == "addiu $a2, $zero, -0x49",
      "H", "func_800440CC = {0x3DC, -0x73, -0x53} + {0x3DF, -0x46, -0x49}")
check(insn_at(G40, 0x8004410C) == "ori $a0, $zero, 0x3E8"
      and insn_at(G40, 0x80044110) == "ori $a1, $zero, 0x73"
      and insn_at(G40, 0x80044118) == "addiu $a2, $zero, -0x53"
      and insn_at(G40, 0x8004411C) == "ori $a0, $zero, 0x3E0"
      and insn_at(G40, 0x80044120) == "ori $a1, $zero, 0x46"
      and insn_at(G40, 0x80044128) == "addiu $a2, $zero, -0x49",
      "H", "func_80044104 = {0x3E8, 0x73, -0x53} + {0x3E0, 0x46, -0x49}")
check(insn_at(GE4, 0x80043F34) == "ori $a0, $zero, 0x3B0"
      and insn_at(GE4, 0x80043F40) == "addiu $a2, $zero, -0x17",
      "H", "func_80043F28 (class 0) = {0x3B0, y, -0x17}")
check(insn_at(GE4, 0x80043F60) == "ori $a0, $zero, 0x3B1"
      and insn_at(GE4, 0x80043F6C) == "addiu $a2, $zero, -0x17",
      "H", "func_80043F54 (class 1) = {0x3B1, y, -0x17}")
check(insn_at(GE4, 0x80043F90) == "beq $v1, $v0, func_80043FA8"
      and insn_at(GE4, 0x80043FB4) == "andi $v0, $v0, 0x30"
      and insn_at(GE4, 0x80043FBC) == "ori $a0, $zero, 0x3F6"
      and insn_at(GE4, 0x80043FCC) == "ori $a2, $zero, 0x32",
      "H", "func_80043F80 = {0x3F6, y, 0x32} gated lh D_800B8D60 == 2 && lhu D_800B9258 & 0x30")
check(insn_at(G40, 0x800441D4) == "ori $a0, $zero, 0x3EA"
      and insn_at(G40, 0x800441D8) == "addiu $a1, $zero, -0x5A"
      and insn_at(G40, 0x800441E0) == "addiu $a2, $zero, -0x3C"
      and insn_at(G40, 0x800441FC) == "ori $a0, $zero, 0x3EC"
      and insn_at(G40, 0x80044200) == "ori $a1, $zero, 0x32"
      and insn_at(G40, 0x80044208) == "addiu $a2, $zero, -0x3C"
      and insn_at(G40, 0x800441A0) == "andi $v0, $v0, 0x1C",
      "H", "func_80044170's gated pair = {0x3EA, -0x5A, -0x3C} + {0x3EC, 0x32, -0x3C} behind lhu D_800B9258 & 0x1C")

# ---------------------------------------------------------------- I
print("== I: the dead-gate verdict ==")
check(insn_at(G34, 0x80041CD4) == "sh $zero, %lo(D_800B8D60)($at)"
      and insn_at(G34, 0x80041E60) == "sh $zero, %lo(D_800B8D60)($at)",
      "I", "D_800B8D60's two writers (func_80041C44 @80041CD4, func_80041DEC @80041E60) both store ZERO")
check(insn_at(GE4, 0x80043ED4) == "beq $v1, $v0, func_80043F18"
      and insn_at(GE4, 0x80043ED0) == "ori $v0, $zero, 0x2",
      "I", "func_80043EC4 early-outs unless D_800B8D60 == 2 - never open in retail JP (the var is zero-only)")
check(insn_at(GE4, 0x80043F84) == "lh $v1, %lo(D_800B8D60)($v1)",
      "I", "func_80043F80's {0x3F6} branch rides the same == 2 gate - also never open")
check(insn_at(GE4, 0x80043EE4) == "lh $v1, %lo(D_800B8FC8)($v1)"
      and insn_at(GE4, 0x80043F04) == "negu $a2, $a2"
      and insn_at(GE4, 0x80043F08) == "addu $a2, $a2, $a3",
      "I", "the countdown operand = D_800B8FC8 - lh obj+0 (negu+addu), the seat's own halfword vs the global counter")
check(insn_at(GE4, 0x80043EF8) == "addiu $a0, $sp, 0x10"
      and insn_at(GE4, 0x80043F10) == "jal func_800454D8"
      and insn_at(GE4, 0x80043F18) == "lw $ra, 0x28($sp)",
      "I", "the vsprintf writes into EC4's OWN stack buffer (sp+0x10) and EC4 returns - no consumer -> dead twice over")

# ---------------------------------------------------------------- J
print("== J: the vsprintf engine ==")
check(insn_at(G54, 0x800454D8) == "addiu $sp, $sp, -0x258"
      and insn_at(G54, 0x800454DC) == "sw $a1, 0x25C($sp)"
      and insn_at(G54, 0x800454E0) == "sw $ra, 0x1C($sp)",
      "J", "func_800454D8 = the varargs engine: 0x258-byte locals, a0/a1/a2/a3 spilled at 0x258/0x25C/0x260/0x264")
check(insn_at(G54, 0x80045504) == "lb $t8, 0x0($t7)"
      and insn_at(G54, 0x8004550C) == "beqz $t8, func_80046228"
      and insn_at(G54, 0x80045518) == "addiu $at, $zero, 0x25"
      and insn_at(G54, 0x8004551C) == "bne $t9, $at, func_80046028",
      "J", "the fmt walk: lb a1[0], 0 -> done (func_80046228), '%' (0x25) -> the format dispatch")
fmt = DFMT.read_text(errors="replace")
m = re.search(r"dlabel D_800B8954.*?asciz \"([^\"]*)\"", fmt, re.S)
check(m is not None and m.group(1) == "%d",
      "J", "D_800B8954 = the format string \"%d\" - the countdown renders as plain decimal")

# ---------------------------------------------------------------- K
print("== K: the mode-3 digit display ==")
check(insn_at(GE4, 0x80043FEC) == "bnez $v0, func_80044050"
      and insn_at(GE4, 0x80043FE4) == "lh $v0, %lo(D_800B8D60)($v0)",
      "K", "func_80043FE0 early-outs while D_800B8D60 != 0 - in retail (zero-only) it ALWAYS falls through")
check(insn_at(GE4, 0x80044000) == "beqz $v0, func_80044050"
      and insn_at(GE4, 0x80043FF8) == "lh $v0, %lo(D_800B9228)($v0)",
      "K", "the real gate: D_800B9228 != 0 (else return)")
check(insn_at(GE4, 0x80044014) == "srl $a0, $a0, 4"
      and insn_at(GE4, 0x80044018) == "andi $a0, $a0, 0xF"
      and insn_at(GE4, 0x80044020) == "addiu $a0, $a0, 0x3BF"
      and insn_at(GE4, 0x80044034) == "andi $a0, $a0, 0xF",
      "K", "the two digits = the nibbles of lhu D_800B94F0 ((>>4)&0xF first, then &0xF), each + 0x3BF (the 0x3BF..0x3C8 digit band)")
check(insn_at(GE4, 0x80044004) == "addiu $a1, $zero, -0xA"
      and insn_at(GE4, 0x80044010) == "addiu $a2, $zero, -0x36"
      and insn_at(GE4, 0x8004402C) == "ori $a1, $zero, 0x16"
      and insn_at(GE4, 0x80044040) == "ori $a0, $zero, 0x3E1"
      and insn_at(GE4, 0x80044044) == "addu $a1, $zero, $zero"
      and insn_at(GE4, 0x8004404C) == "addiu $a2, $zero, -0x2C",
      "K", "digit 1 at (-0xA, -0x36), digit 2 at (0x16, -0x36), then the {0x3E1, 0, -0x2C} static")

# ---------------------------------------------------------------- L
print("== L: the dispatch table ==")
tbl = DBIG.read_text(errors="replace")
arms = [
    (0x80021EC4, "func_800438B0"), (0x80021EC8, "0x800437DC"),
    (0x80021ECC, "0x800437EC"), (0x80021ED0, "0x80043810"),
    (0x80021ED4, "0x80043820"), (0x80021ED8, "0x80043830"),
    (0x80021EDC, "0x80043840"), (0x80021EE0, "0x80043850"),
    (0x80021EE4, "0x80043860"), (0x80021EE8, "0x80043870"),
    (0x80021EEC, "0x80043880"), (0x80021EF0, "0x80043890"),
]
ok = True
for va, want in arms:
    m2 = re.search(r"/\*\s*[0-9A-Fa-f]+\s+" + f"{va:08X}" + r"\s+[0-9A-Fa-f]{8}\s*\*/\s*\.word\s+(\S+)", tbl)
    if not m2 or m2.group(1) != want:
        ok = False
        break
check(ok, "L", "jtbl_80021EC4 = 12 arms: epilogue(0), 438C0(1), 43908-gated(2), 43938(3), 4413C(4), 442E4(5), 443D4(6), 4446C(7), 44538(8), 44A4C(9), 44B30(10), 44170(11)")
check('asciz "SLAVE_CLR_MSG_BOARD"' in tbl and 'asciz "SLAVE_WINDOW_MGR"' in tbl
      and 'asciz "SLAVE_ENTRY"' in tbl and 'asciz "SLAVE_TAKEOFF"' in tbl
      and 'asciz "SLAVE_DEPATURE"' in tbl,
      "L", "the five string labels banked: SLAVE_CLR_MSG_BOARD/SLAVE_WINDOW_MGR/SLAVE_ENTRY/SLAVE_TAKEOFF/SLAVE_DEPATURE")
check(insn_at(G40, 0x80044158) == "jal func_80043984"
      and insn_at(G40, 0x80044154) == "ori $a0, $zero, 0x3E2"
      and insn_at(G40, 0x8004418C) == "jal func_80043984",
      "L", "modes 4 and 11 (func_8004413C, func_80044170) reuse func_80043984(0x3E2, 0x3B2) verbatim")
check(insn_at(G42, 0x80043820) == "jal func_8004413C"
      and insn_at(G42, 0x80043890) == "jal func_80044170",
      "L", "arm[4] -> func_8004413C (SLAVE_TAKEOFF), arm[11] -> func_80044170 (SLAVE_DEPATURE) - the string-table order is NOT the arm order")

# ---------------------------------------------------------------- M
print("== M: the state writers ==")
check(insn_at(G34, 0x80041A38) == "sh $v1, %lo(D_800B8F78)($at)"
      and insn_at(G34, 0x80041A78) == "sh $t3, %lo(D_800B9228)($at)"
      and insn_at(G34, 0x80041A80) == "sh $t4, %lo(D_800B94F0)($at)"
      and insn_at(G34, 0x80041A24) == "lhu $s0, %lo(D_800B8FC0)($s0)"
      and insn_at(G34, 0x80041AA0) == "sh $s0, %lo(D_800B8CD0)($at)",
      "M", "func_800419B0 = the UI-state publisher: system_mode (B8F78), B9228, B94F0 + 11 more halfwords; lhu B8FC0 -> B8CD0")
check(insn_at(G34, 0x80041CB4) == "sh $zero, %lo(D_800B9228)($at)"
      and insn_at(G34, 0x80041CAC) == "sw $zero, %lo(D_800B90B0)($at)"
      and insn_at(G34, 0x80041CE0) == "sh $v0, %lo(D_800B91E8)($at)"
      and insn_at(G34, 0x80041CF0) == "sh $v1, %lo(D_800B8FC8)($at)",
      "M", "func_80041C44 = the zero-reset block: B9228 = 0, sw zero D_800B90B0 (the pass-144 bitmask cell), 0x2710 -> B91E8, v1 -> B8FC8")
check(insn_at(G34, 0x80041E60) == "sh $zero, %lo(D_800B8D60)($at)"
      and insn_at(G34, 0x80041E7C) == "sh $v1, %lo(D_800B8FC8)($at)",
      "M", "func_80041DEC carries the second reset pair (B8D60 = 0, v1 -> B8FC8)")

# ---------------------------------------------------------------- N
print("== N: the EU mirror ==")
pairs = [
    (G40, "func_800440CC", EU40, "func_80043CEC", 14),
    (G42, "func_80043B0C", EU42, "func_8004372C", 42),
    (G42, "func_80043938", EU42, "func_80043558", 19),
    (G42, "func_80043DF0", EU42, "func_80043A10", 39),
]
for jf, jl, ef, el, n in pairs:
    jp = body_insns(jf, jl)
    eu = body_insns(ef, el)
    check(jp is not None and eu is not None and len(jp) == len(eu) == n
          and mask(jp) == mask(eu),
          "N", f"EU twin shape-equal: JP {jl} vs EU {el} ({n} insns, funcs/D_ masked, whitespace collapsed)")

eu_txt = EU40.read_text(errors="replace")
check("nonmatching func_80043E94, 0x14" in eu_txt
      and insn_at(EU40, 0x80043E94) == "lw $ra, 0x18($sp)",
      "N", "EU 0x80043E94 = a 0x14-byte shared epilogue block - JP's same-numbered address is the landed c row instead (EU 80043E94 = JP 80044274 - 0x3E0)")

print()
print(f"pass 152: {fact_no[0]} facts checked, {len(failures)} failures")
if failures:
    for f in failures:
        print("FAIL:", f)
    sys.exit(1)
sys.exit(0)
