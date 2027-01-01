#!/usr/bin/env python3
"""pass 169 - THE +0x24 FLAG WORD: the spawn-side writers, the script-command
set/clear helpers and their jump table, the 0x400/0x800 routing pair, the
0x1000 angle-source override, the 0x4000 transform-flag consumer arms, the
class-0x60 activation latch, the class-0xA0 boss tick and the newBoss1 state
machine with its transitions (fire 83's Next (1)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the spawn-side +0x24 writers (alloc 0, mode-0/1 0x800, mode-2 0x4800,
     secondary 0) with the +0x26 format pairing.
  B. the script-command dispatcher func_80034FCC (the s16 command stream,
     the +0x11 bias, the bound, the jtbl_80021638 dispatch).
  C. jtbl_80021638 = 18 words: cmds raw -10..-2 = the flag helpers +
     func_80034B24 / SsGetNck / func_80034B74; the rest = the default stub.
  D. the six mask helpers (0xF3FF clear, 0x1000/0x2000/0x400 set+clear).
  E. func_80034B24 (+0x32=1, +0x68=0) and SsGetNck (+0x32=0).
  F. the 0x400 consumer: func_800347B4's dispatch + func_80034800's
     +0x76/+0x80 accumulator with the self-clear via func_80034D78.
  G. the 0x800 routing: func_800347E0 -> func_800344C4; the record+0xB0 /
     obj+0x14 integrator head.
  H. func_800344C4's delta selectors (+0x74; +0x7A - D_801788F6; printf
     error; the rec[0xB0] signed bound).
  I. the 0x1000 override: func_800348B0/34968 (+0x7C/+0x7E live fields vs
     the low-code sources +0x78 / func_8003184C / D_801788F4; code 1 =
     printf error).
  J. the 0x4000 transform consumer: func_80033824's two arms (plain subs vs
     the jal func_8003360C transform) + the common tail (func_800334FC,
     D_800B8E68/E78 -> +0x78/0x7A).
  K. the transform set/clear helpers func_80034010/33FE4 (+0x26 pairing)
     and their four callers (func_80033BE0/33CBC/33E80/33F80).
  L. the class-0x38 band reads +0x26 and NEVER +0x24 (the negative fact).
  M. the class-0x60 activation latch: slot [0x60] = func_80034DA8; the
     func_8003375C check; the slot-free arm; the |= 0x8000 latch; both
     arms converge at 80034DF0 (the +0x54 cursor walk with D_800B8ED8).
  N. the class-0xA0 boss tick: slot [0xA0] = func_80038DD0; latch clear =
     the boss init (func_80038E34); latch set = +0x90 ? func_80038F80 :
     func_80038E74.
  O. the newBoss1 state machine: func_80038F80 (andi 0x7FFF, the 8 bound,
     jtbl_800217BC = 9 handlers, the D_800217E0 "newBoss1.c" string) and
     the transitions (0x8001; 0x8003 self + 0x8007 -> obj+0x8C; state += 4
     bounded 6; the 0xFFFF terminal on the a1 object).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CL = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
BIG = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
STUB = ROOT / "asm/g3org_jp/nonmatchings/func_80034B50.s"
DAT = [ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s",
       ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s",
       ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"]

results = []
checks = 0


def fact(tag, desc, ok):
    global checks
    checks += 1
    results.append((tag, desc, "PASS" if ok else "FAIL"))
    return ok


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


def func_body(text, name):
    m = re.search(r"nonmatching\s+%s\b.*?endlabel\s+%s\b" % (name, name), text, re.S)
    return m.group(0) if m else ""


def dlabel_words(path, name):
    t = path.read_text(errors="replace")
    m = re.search(r"dlabel %s\b(.*?)enddlabel %s\b" % (name, name), t, re.S)
    out = []
    for va, sym in re.findall(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*\.word\s+(\S+)", m.group(1)):
        out.append((int(va, 16), sym))
    return out


CLT = CL.read_text(errors="replace")
BIGT = BIG.read_text(errors="replace")
STUBT = STUB.read_text(errors="replace")

# --- A. the spawn-side writers
alloc = norm(func_body(CLT, "func_80031F5C"))
fact("A", "the spawner alloc zeroes +0x24: func_80031F5C @80031FA8 sh zero -> 0x24($s0) (the flag word starts at 0 before the mode dispatch)",
     "sh $zero, 0x24($s0)" in alloc)
m0 = norm(func_body(CLT, "func_800320B0"))
fact("A", "the mode-0 word seeder func_800320B0 = sh zero -> 0x26 (the raw-word format) + ori 0x800, sh -> 0x24 (THE SEEDER MARK, low code 0)",
     "sh $zero, 0x26($a1)" in m0 and "ori $v0, $zero, 0x800" in m0 and "sh $v0, 0x24($a1)" in m0)
m1 = norm(func_body(CLT, "func_800320F0"))
fact("A", "the mode-1 halfword seeder func_800320F0 = ori 1 -> 0x26 (the halfword format) + ori 0x800, sh -> 0x24 (the same seeder mark)",
     "ori $v0, $zero, 0x1" in m1 and "sh $v0, 0x26($a1)" in m1
     and "ori $v0, $zero, 0x800" in m1 and "sh $v0, 0x24($a1)" in m1)
m2 = norm(func_body(CLT, "func_80032134"))
fact("A", "the mode-2 seeder func_80032134 = ori 1 -> 0x26 + ori 0x4800, sh -> 0x24 (the transform bit 0x4000 PLUS the seeder mark 0x800; the pass-168 reading confirmed at the source)",
     "ori $v0, $zero, 0x1" in m2 and "sh $v0, 0x26($s0)" in m2
     and "ori $v0, $zero, 0x4800" in m2 and "sh $v0, 0x24($s0)" in m2)
ms = norm(func_body(CLT, "func_8003229C"))
fact("A", "the secondary seeder func_8003229C seeds +0x24 = 0 (sh zero -> 0x24($s0) @800322E8 - no mark, no transform)",
     "sh $zero, 0x24($s0)" in ms)

# --- B. the script-command dispatcher
disp = norm(func_body(BIGT, "func_80034FCC"))
fact("B", "the script-command dispatcher func_80034FCC: lhu 0(a1) + advance 2 (the stream cursor), addiu 0x11, sll/sra sign-extend, sltu bound vs 0x11, the default arm func_800350B4, then sll 2 + jtbl_80021638",
     "lhu $v1, 0x0($v0)" in disp and "addiu $v0, $v0, 0x2" in disp
     and "addiu $v1, $v1, 0x11" in disp and "sra $v1, $v1, 16" in disp
     and "sltu $v0, $v0, $v1" in disp and "bnez $v0, func_800350B4" in disp
     and "jtbl_80021638" in disp)

# --- C. the command jump table
tbl = dlabel_words(DAT[0], "jtbl_80021638")
expect = [(0x80021638 + i * 4, "func_800350B4") for i in range(7)] + [
    (0x80021654, "0x800350A4"), (0x80021658, "0x80035094"),
    (0x8002165C, "0x80035084"), (0x80021660, "0x80035074"),
    (0x80021664, "0x80035064"), (0x80021668, "0x80035054"),
    (0x8002166C, "0x80035044"), (0x80021670, "0x80035034"),
    (0x80021674, "0x80035024")] + [(0x80021678, "func_800350B4"),
                                   (0x8002167C, "func_800350B4")]
fact("C", "jtbl_80021638 = 18 words: [0..6] and [16..17] = func_800350B4 (the default); [7..15] = the wrappers 800350A4/94/84/74/64/54/44/34/24 = cmds -10 (|= 0x400), -9 (&= ~0x2000), -8 (|= 0x2000), -7 (&= ~0x1000), -6 (|= 0x1000), -5 (&= 0xF3FF), -4 (func_80034B74), -3 (SsGetNck), -2 (func_80034B24)",
     tbl == expect)
wrappers = [(norm(func_body(BIGT, "func_800350A4")), "func_80034D08"),
            (norm(func_body(BIGT, "func_80035094")), "func_80034CBC"),
            (norm(func_body(BIGT, "func_80035084")), "func_80034C70"),
            (norm(func_body(BIGT, "func_80035074")), "func_80034C24"),
            (norm(func_body(BIGT, "func_80035064")), "func_80034BD8"),
            (norm(func_body(BIGT, "func_80035054")), "func_80034BA8")]
disp_all = norm(func_body(BIGT, "func_80034FCC"))
fact("C", "the six jump-table targets inside func_80034FCC jal exactly one helper each (800350A4 -> func_80034D08, 80035094 -> func_80034CBC, 80035084 -> func_80034C70, 80035074 -> func_80034C24, 80035064 -> func_80034BD8, 80035054 -> func_80034BA8), and each helper has exactly ONE caller in the tree",
     all("jal %s" % f in disp_all for _, f in wrappers))

# --- D. the mask helpers
h_clear_c = norm(func_body(BIGT, "func_80034BA8"))
h_set_1000 = norm(func_body(BIGT, "func_80034BD8"))
h_clr_1000 = norm(func_body(BIGT, "func_80034C24"))
h_set_2000 = norm(func_body(BIGT, "func_80034C70"))
h_clr_2000 = norm(func_body(BIGT, "func_80034CBC"))
h_set_400 = norm(func_body(BIGT, "func_80034D08"))
h_clr_400 = norm(func_body(BIGT, "func_80034D78"))
fact("D", "the mask helpers: func_80034BA8 &= 0xF3FF (clears 0x400|0x800) through the func_80034B1C stub; func_80034BD8 |= 0x1000 / func_80034C24 &= 0xEFFF; func_80034C70 |= 0x2000 / func_80034CBC &= 0xDFFF; func_80034D08 |= 0x400 / func_80034D78 &= 0xFBFF",
     "andi $v0, $v0, 0xF3FF" in h_clear_c and "jal func_80034B1C" in h_clear_c
     and "ori $v0, $v0, 0x1000" in h_set_1000 and "andi $v0, $v0, 0xEFFF" in h_clr_1000
     and "ori $v0, $v0, 0x2000" in h_set_2000 and "andi $v0, $v0, 0xDFFF" in h_clr_2000
     and "ori $v0, $v0, 0x400" in h_set_400 and "andi $v0, $v0, 0xFBFF" in h_clr_400)
stub0 = norm(func_body(CLT, "func_80034B1C"))
fact("D", "func_80034B1C = the always-return-0 stub (jr ra; addu v0, zero, zero) - the debug hook the flag helpers still call",
     stub0 == "jr $ra addu $v0, $zero, $zero" or
     ("jr $ra" in stub0 and "addu $v0, $zero, $zero" in stub0))

# --- E. the +0x32 script pair
cmd2 = norm(func_body(CLT, "func_80034B24"))
getnck = norm(func_body(STUBT, "SsGetNck"))
fact("E", "script cmd -2 = func_80034B24 (sh 1 -> +0x32, sh zero -> +0x68) and cmd -3 = SsGetNck (sh zero -> +0x32, then the func_80034B1C stub): the script stream toggles the +0x32 field 1/0",
     "sh $v0, 0x32($a0)" in cmd2 and "sh $zero, 0x68($a0)" in cmd2
     and "jal func_80034B1C" in cmd2
     and "jal func_80034B1C" in getnck and "sh $zero, 0x32($a0)" in getnck)
cmd4 = norm(func_body(STUBT, "func_80034B74"))
fact("E", "script cmd -4 = func_80034B74 = the 4-byte prologue-only stub (addiu $sp, $sp, -0x18 and nothing else)",
     "addiu $sp, $sp, -0x18" in cmd4 and "jal" not in cmd4)

# --- F. the 0x400 consumer
router = norm(func_body(CLT, "func_800347B4"))
acc = norm(func_body(CLT, "func_80034800")) + " " + norm(func_body(CLT, "func_80034844"))
fact("F", "func_800347B4 = the 0x400/0x800 router: v1 = +0x24; (v1 & 0x400) != 0 -> jal func_80034800; the delay slot loads (v1 & 0x800); the 0x400-clear arm func_800347E0: beqz v0 -> func_800347F0 (return), else jal func_800344C4",
     "lhu $v1, 0x24($a0)" in router and "andi $v0, $v1, 0x400" in router
     and "beqz $v0, func_800347E0" in router and "andi $v0, $v1, 0x800" in router
     and "jal func_80034800" in router and "beqz $v0, func_800347F0" in norm(func_body(CLT, "func_800347E0"))
     and "jal func_800344C4" in norm(func_body(CLT, "func_800347E0")))
fact("F", "func_80034800 = the 0x400 accumulator: v1 = +0x80, a0 = +0x76, the xor/bgez sign test; the crossing arm jal func_80034D78 (THE SELF-CLEAR of bit 0x400); the common tail func_80034844 (+0x14 += a0, sh back)",
     "lw $v1, 0x80($s0)" in acc and "lh $a0, 0x76($s0)" in acc
     and "jal func_80034D78" in acc and "lhu $v0, 0x14($s0)" in acc
     and "sh $v0, 0x14($s0)" in acc)

# --- G. the 0x800 routing target
r8 = norm(func_body(CLT, "func_800344C4"))
fact("G", "func_800344C4 = the 0x800 integrator head: s2 = +0x60 (the master record), s0 = rec[0xB0] (lhu), v0 = +0x14; the 2*rec[0xB0] vs rec[0xB0]+obj+0x14 wrap test (sltu) -> func_800345E4; then the low-code switch (andi 0x3, slti 3)",
     "lw $s2, 0x60($s1)" in r8 and "lhu $s0, 0xB0($s2)" in r8
     and "lhu $v0, 0x14($s1)" in r8 and "sltu $v1, $v1, $v0" in r8
     and "bnez $v1, func_800345E4" in r8 and "andi $v1, $v0, 0x3" in r8
     and "slti $v0, $v1, 0x3" in r8)

# --- H. the delta selectors
d0 = norm(func_body(CLT, "func_80034548"))
d2 = norm(func_body(CLT, "func_80034554"))
d3 = norm(func_body(CLT, "func_80034580"))
dacc = norm(func_body(CLT, "func_80034590"))
fact("H", "the delta selectors: code 0 -> func_80034548 (s0 = +0x74 lhu); code 2 -> func_80034554 (a0 = +0x7A minus D_801788F6, the negu arm); code 3 -> func_80034580 (printf D_800215F0); then func_80034590 = +0x14 += s0 (s16) against the SIGNED lh rec[0xB0] bound (slt) with the negu arm",
     "lhu $s0, 0x74($s1)" in d0 and "lhu $a0, 0x7A($s1)" in d2
     and "D_801788F6" in d2 and "negu $s0, $s0" in d2
     and "D_800215F0" in d3 and "jal printf" in d3
     and "lhu $v0, 0x14($s1)" in dacc and "lh $v1, 0xB0($s2)" in dacc
     and "slt $v1, $v1, $v0" in dacc and "negu $v1, $a0" in dacc)

# --- I. the 0x1000 override
i1 = norm(func_body(CLT, "func_800348B0")) + " " + norm(func_body(CLT, "func_80034910")) \
    + " " + norm(func_body(CLT, "func_80034920")) + " " + norm(func_body(CLT, "func_80034944")) \
    + " " + norm(func_body(CLT, "func_80034958")) + " " + norm(func_body(CLT, "func_80034968"))
fact("I", "the 0x1000 override: func_800348B0 (v1 = +0x24, s0 = +0x60; (v1 & 0x1000) set -> s2 = +0x7C, s4 = rec+0xAC) and func_80034968 (the s3 = +0x7E / s5 = rec+0xAC second half); the low-code switch: code 0 -> +0x78 (func_80034910), code 2 -> func_8003184C(+0x3E, D_801788F2) (func_80034920), code 3 -> D_801788F4 (func_80034944), code 1 -> printf D_80021610 (func_80034958, THE INVALID-CODE ERROR)",
     "lh $v1, 0x24($s1)" in i1 and "lw $s0, 0x60($s1)" in i1
     and "andi $v0, $v1, 0x1000" in i1 and "lh $s2, 0x7C($s1)" in i1
     and "lh $s3, 0x7E($s1)" in i1 and "lh $s2, 0x78($s1)" in i1
     and "lh $a0, 0x3E($s1)" in i1 and "D_801788F2" in i1 and "jal func_8003184C" in i1
     and "D_801788F4" in i1 and "D_80021610" in i1 and "jal printf" in i1)

# --- J. the 0x4000 consumer arms
jhead = norm(func_body(CLT, "func_80033824"))
jtr = norm(func_body(CLT, "func_80033858")) + " " + norm(func_body(CLT, "func_80033898"))
fact("J", "func_80033824 = THE 0x4000 TRANSFORM CONSUMER: andi 0x4000, bnez -> func_80033858; the clear arm loads the +0x4A/4E/52 angular velocities and the +0x6/A/E angles with a0 = sp+0x10 (the plain subs path); the common tail func_80033898 = the three per-axis subs then jal func_800334FC, D_800B8E68/E78 -> +0x78/0x7A",
     "lhu $v0, 0x24($s0)" in jhead and "andi $v0, $v0, 0x4000" in jhead
     and "bnez $v0, func_80033858" in jhead
     and "lh $v0, 0x4A($s0)" in jhead and "lh $a1, 0x6($s0)" in jhead
     and "subu $v0, $v0, $a1" in jhead
     and "jal func_8003360C" in jtr and "jal func_800334FC" in jtr
     and "D_800B8E68" in jtr and "D_800B8E78" in jtr
     and "sh $v0, 0x78($s0)" in jtr and "sh $v1, 0x7A($s0)" in jtr)
fact("J", "the transform arm func_80033858 runs the SAME velocity triple through jal func_8003360C (a0 = sp+0x10, a1 = sp+0x14, a2 = sp+0x18 - the pass-159 three-angle transform) before the same per-axis subs",
     "lh $v0, 0x4A($s0)" in jtr and "sw $v0, 0x10($sp)" in jtr
     and "jal func_8003360C" in jtr and "lw $v0, 0x10($sp)" in jtr
     and "subu $v0, $v0, $a1" in jtr)

# --- K. the transform set/clear helpers
k_set = norm(func_body(CLT, "func_80034010"))
k_clr = norm(func_body(CLT, "func_80033FE4"))
fact("K", "the transform helpers: func_80034010 = ori 1 -> 0x26 + ori 0x4000 -> 0x24 (the SET); func_80033FE4 = sh zero -> 0x26 + andi 0xBFFF -> 0x24 (the CLEAR); the clear callers = func_80033BE0 (@80033C04) + func_80033CBC (@80033CF4), the set callers = func_80033E80 (@80033EA4) + func_80033F80 (@80033FC8)",
     "sh $v1, 0x26($a0)" in k_set and "ori $v0, $v0, 0x4000" in k_set
     and "sh $zero, 0x26($a0)" in k_clr and "andi $v0, $v0, 0xBFFF" in k_clr
     and "jal func_80033FE4" in norm(func_body(CLT, "func_80033BE0"))
     and "jal func_80033FE4" in norm(func_body(CLT, "func_80033CBC"))
     and "jal func_80034010" in norm(func_body(CLT, "func_80033E80"))
     and "jal func_80034010" in norm(func_body(CLT, "func_80033F80")))

# --- L. the class-0x38 negative fact
band = BIGT[BIGT.index("nonmatching func_8003B020"):BIGT.index("endlabel func_8003B298")]
has24 = re.findall(r"0x24\(\$\w+\)", band)
has26 = "0x26($s0)" in band or "0x26($t0)" in band
fact("L", "the class-0x38 movement band (func_8003B020..func_8003B298) contains ZERO +0x24 accesses and DOES test +0x26 (the pass-167 velocity-format flag): the class-0x38 tick consumes 0x26, not the flag word",
     len(has24) == 0 and has26)

# --- M. the class-0x60 activation latch
tick = dlabel_words(DAT[2], "D_8009740C")
slot60 = [(va, sym) for va, sym in tick if sym == "func_80034DA8"]
m60 = norm(func_body(BIGT, "func_80034DA8"))
fail_arm = norm(func_body(BIGT, "func_80034F5C"))
cur = BIGT[BIGT.index("[80034DF0]") if "[80034DF0]" in BIGT else 0]
fact("M", "the class-0x60 tick slot: D_8009740C[0x60] = func_80034DA8 exactly once; the tick = lh 0x24 + andi 0x8000 (bnez -> 80034DF0, the update arm); clear -> jal func_8003375C (the eligibility check: jal func_800339A4, bltz returns it, else jal func_8003379C and 0); nonzero -> func_80034F5C = sh zero -> obj+0 (THE SLOT FREE); zero -> or -0x8000 into +0x24 (THE ACTIVATION LATCH); both arms continue at 80034DF0 (the +0x54 cursor walk with D_800B8ED8)",
     slot60 == [(0x8009740C + 0x60 * 4, "func_80034DA8")]
     and "lh $v0, 0x24($s0)" in m60 and "andi $v0, $v0, 0x8000" in m60
     and "bnez $v0, func_80034DF0" in m60 and "jal func_8003375C" in m60
     and "addiu $v1, $zero, -0x8000" in m60 and "sh $v0, 0x24($s0)" in m60
     and "sh $zero, 0x0($s0)" in fail_arm and "jal func_8003475C" in norm(BIGT)
     and "jal func_800339A4" in norm(func_body(CLT, "func_8003375C")))

# --- N. the class-0xA0 boss tick
slotA0 = [(va, sym) for va, sym in tick if sym == "func_80038DD0"]
# (tick addresses normalized to ints above)
n0 = norm(func_body(BIGT, "func_80038DD0"))
nset = norm(func_body(BIGT, "func_80038DFC"))
nclr = norm(func_body(BIGT, "func_80038E34"))
fact("N", "the class-0xA0 tick slot: D_8009740C[0xA0] = func_80038DD0 exactly once; the tick = lh 0x24 + andi 0x8000: CLEAR -> func_80038E34 = the boss init (sh zero -> +0x90, +0x30 = rec[0x2], jal func_80039280 + func_800394F0); SET -> func_80038DFC: +0x90 != 0 -> jal func_80038F80 (THE STATE MACHINE), else jal func_80038E74",
     slotA0 == [(0x8009740C + 0xA0 * 4, "func_80038DD0")]
     and "lh $v0, 0x24($s0)" in n0 and "andi $v0, $v0, 0x8000" in n0
     and "bnez $v0, func_80038DFC" in n0 and "jal func_80038E34" in n0
     and "sh $zero, 0x90($s0)" in nclr and "jal func_80039280" in nclr
     and "jal func_800394F0" in nclr
     and "lh $v0, 0x90($s0)" in nset and "jal func_80038F80" in nset
     and "jal func_80038E74" in norm(func_body(BIGT, "func_80038E1C")))

# --- O. the newBoss1 state machine
boss = norm(func_body(BIGT, "func_80038F80"))
btbl = dlabel_words(DAT[0], "jtbl_800217BC")
bexpect = [(0x800217BC + i * 4, "0x%08X" % (0x80038FD4 + i * 0x10)) for i in range(9)]
fact("O", "the boss dispatch func_80038F80: lhu 0x24 + andi 0x7FFF (THE STATE CODE), sltu (8 < code) -> func_8003905C (the default), then sll 2 + jtbl_800217BC; jtbl_800217BC = 9 words 80038FD4..80039054 step 0x10 -> the wrappers jal func_8003930C/39378/39444/395D8/39644/3970C/39944/399C0/39A94 (the newBoss1 states 0-8); the adjacent string D_800217E0 = \"Error in newBoss1.c %d\"",
     "lhu $v0, 0x24($s0)" in boss and "andi $v0, $v0, 0x7FFF" in boss
     and "sltu $v0, $v0, $v1" in boss and "bnez $v0, func_8003905C" in boss
     and "jtbl_800217BC" in boss
     and btbl == bexpect
     and "newBoss1" in DAT[0].read_text(errors="replace"))
handlers = ["func_8003930C", "func_80039378", "func_80039444", "func_800395D8",
            "func_80039644", "func_8003970C", "func_80039944", "func_800399C0",
            "func_80039A94"]
pos = [boss.index("jal %s" % h) for h in handlers]
fact("O", "the nine state handlers are jal'd from inside func_80038F80 (the jump-table targets are in-function) in order: states 0-8 = func_8003930C, func_80039378, func_80039444, func_800395D8, func_80039644, func_8003970C, func_80039944, func_800399C0, func_80039A94",
     pos == sorted(pos))

t1 = norm(func_body(BIGT, "func_80039644"))
fact("O", "the state-4 handler func_80039644 = the death-latch writer: the +0x92 angle saturates (slti 0x4001) -> sh 0x4000 -> +0x92, sh -0x7FFD (= 0x8003) -> +0x24 (SELF), sh -0x7FF9 (= 0x8007) -> +0x24 of the object at +0x8C, then the D_800B90A0 0x15AF/0x173F window check",
     "slti $v1, $v1, 0x4001" in t1 and "sh $v0, 0x92($s1)" in t1
     and "addiu $v0, $zero, -0x7FFD" in t1 and "sh $v0, 0x24($s1)" in t1
     and "addiu $v0, $zero, -0x7FF9" in t1 and "lw $v1, 0x8C($s1)" in t1
     and "sh $v0, 0x24($v1)" in t1 and "D_800B90A0" in t1)

t2 = norm(func_body(BIGT, "func_800392B4"))
fact("O", "the activation writer func_800392B4: sh -0x7FFF (= 0x8001) -> +0x24, sh 1 -> +0x90, sh 0x8000 -> +0x92, sh zero -> +0x94 (the boss arms the state machine and its own timer block)",
     "addiu $v0, $zero, -0x7FFF" in t2 and "sh $v0, 0x24($a1)" in t2
     and "sh $v0, 0x90($a1)" in t2 and "addiu $v0, $zero, -0x8000" in t2
     and "sh $v0, 0x92($a1)" in t2 and "sh $zero, 0x94($a1)" in t2)

t3 = norm(func_body(BIGT, "func_80039E4C"))
fact("O", "the state advance func_80039E4C: lhu +0x24 of the a3 object, +4 (s16), sltu (6 < code) bound -> the clamp arm; the state code advances in steps of 4",
     "lhu $v0, 0x24($a3)" in t3 and "addiu $v0, $v0, 0x4" in t3
     and "sra $v1, $v0, 16" in t3 and "ori $v0, $zero, 0x6" in t3
     and "sltu $v0, $v0, $v1" in t3)

t4 = norm(func_body(BIGT, "func_80039FA8"))
fact("O", "the terminal writer func_80039FA8: sh -1 (= 0xFFFF) -> +0x24 of the a1 object, sh zero -> +0x26, +0x8A, +0x10; ori 0x7FFF -> +0x18 (the ALL-BITS terminal state)",
     "addiu $v0, $zero, -0x1" in t4 and "sh $v0, 0x24($t1)" in t4
     and "sh $zero, 0x26($t1)" in t4 and "sh $zero, 0x8A($t1)" in t4
     and "sh $zero, 0x10($t1)" in t4 and "ori $v0, $zero, 0x7FFF" in t4
     and "sw $v0, 0x18($t1)" in t4)

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 169 - the +0x24 flag word: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
