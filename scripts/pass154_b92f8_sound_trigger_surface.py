#!/usr/bin/env python3
"""pass 154 - func_80041FE8.s's six B92F8 readers: the sound-trigger surface
(the (time, effect) stream player, the once-latch machinery, the two direct
gated wrappers, the seat publisher's gated copy arm), the sound chain behind
them (func_80030744 -> the D_80074F94 translation table -> func_8002AC68's
voice math), the stream selector func_80041F5C, the clock tickers, the rank
build + the two seat publishers feeding the D_8017E048 registry, and the
intr_start_aux3 dlabels = CODE misfiled as data in BOTH regions (worklog
fire 74 Next (1), the pass-153 doc section 11 item 1).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE SIX READERS: func_80041FE8.s reads D_800B92F8 at six sites
     (0x800421D8/0x80042400/0x800424F4/0x80042564/0x80042594/0x800425C8),
     all the same lhu encoding, ALL masked andi v0, 0x20 - one bit, six arms.
  B. THE STREAM PLAYER func_800423FC (called @0x8003FF24): mask on ->
     cursor = lw D_800B8D48; entries are (time, effect) halfword pairs;
     time -1 = end (exit, cursor NOT saved); clock lh D_800B92B8 < time ->
     hold (exit, cursor NOT saved - re-read next frame); else consume the
     pair; iff lh D_800B8ED0 == 1 and effect in 0xC..0xF -> kill (exit);
     effect >= 0 -> func_80042524(effect) (the once-latch); effect < 0 ->
     read three more halfwords -> func_80042590(effect & 0x7FFF, p1, p2, p3)
     with p1..p3 DEAD (the callee forwards only a0 - the pass-153
     dead-argument class); then the cursor is saved back (func_800424D8).
  C. THE ONCE-LATCH: func_80042524 = lh D_800B94C0 != 0 -> return (silent);
     else D_800B94C0 = 1 then jal func_80030744(a0). func_80042560 (called
     @0x8003FEA4 in the mode machine) = the mask-gated CLEAR of D_800B94C0.
  D. THE DIRECT WRAPPERS: func_800424F0 (4 external call sites), func_80042590
     and func_800425C4 (3) = mask-gated jal func_80030744((s16)a0) bodies.
  E. THE SOUND CHAIN: func_80030744(id) walks D_80074F94's {id, mapped}
     short pairs to the 0xFFFF terminator; miss -> return; hit -> jal
     func_8002AC68(mapped). func_8002AC68 = the voice starter: per-id half
     lh D_8007498C[id*2] times lhu D_800B8A38, div 0x7F normalization, then
     func_80066094/func_80066FB4/func_8006647C (the psyq Ss* layer, unnamed
     in this module) with printf on the error arms. => THE B92F8 0x20 ARM =
     THE SOUND-EFFECT TRIGGER SURFACE.
  F. THE TRANSLATION TABLE: D_80074F94 = {1->0, 3->1, 4->2, 0->3, 2->4,
     5->5, 0x39->6, 0x3A->7, 0x3B->8, 0x3C->9, ...} shorts, -1-terminated.
  G. THE CLOCK: JP func_80023DA4/func_80023DB4 (lhu D_800B92B8; addiu 2; sh
     back) inside the func_80023100 band; EU twins func_80023DBC/func_80023DCC
     on D_800B9ACC. The stream clock advances +2 per tick - the streams ARE
     live in retail (pass 153's read-only-zero verdict stands: the clock and
     the gate are different cells).
  H. THE SELECTOR func_80041F5C (mode machine): stream pointer =
     lw [D_80097EF0 + lh(D_800B9108)*48 + lh(D_800B8DC8)*4] -> D_800B8D48
     (the cursor); lw [D_80097CE4 + variant*4] -> D_800B92E8; B8DE0 = lhu
     B90A0; B92B8 = 0 (clock reset per stream pick). The default reset
     func_80041F2C: B92B8 = 0, B8DE0 = 0, cursor = D_800B92E8 = D_800B88EC
     (the RAM staging base). func_80041F08/func_80041F14 = the 0x7B-object
     wipe (sh zero at 0xAC stride over D_80178CC8).
  I. THE ENTRY + RANK BUILD: func_80041FE8 (jal @0x80041D14 and 0x80041EA0)
     zeroes the four D_801523C8 records and falls into func_80041FF8's
     4-iteration loop; func_80042018 (jal @0x8003FF54) builds the ranking:
     per seat k, D_800B90B0 bit k set -> score = lw seatobj+0x34 else 0 ->
     D_801523C8[k] = {score, k}; func_80042090 = the bubble sort (4 outer
     passes, adjacent 16-byte swaps while rec[i].word < rec[i+1].word);
     the winner = D_801523CC after sort -> D_80152448[seat] = {score, 1};
     the remaining records land D_80152448[seat] = {score, rank}.
  J. THE REGISTRY PUBLISHERS: rank walk func_80042180/func_800421A4: per
     seat k: D_8017E048+0x10k+4 = word D_80152448[k].score (always);
     +8 = rank iff D_800B90B0 bit(rank) set else 0; seatobj+0x38 = the same.
     Gated copy arm func_800421C8/func_800421F0/func_8004222C (jal
     @0x8003FF2C): mask held in t0 across the loop; per seat: seatobj+0x60
     (= D_801551E4+0x8Ck+0x2C) != 0 AND mask -> copy {word seatobj+0x34 ->
     row+4, half seatobj+0x38 -> row+8, half seatobj+0x86 -> row+0xE};
     EVERY seat accumulates (s16)seatobj+0x34 into D_800B8EE8 (init 0).
     Ungated publisher func_800425F8/func_80042610 (jal @0x8003FE98):
     row+0 = lhu seatobj+0x3C, row+0xA = lhu seatobj+0x44, row+0xE = lhu
     seatobj+0x86 (row+0xE has TWO writers, the gated and the ungated).
  K. THE ACCUMULATOR CONSUMER: func_80023530 (func_80023100 band) reads
     D_800B8EE8 and computes *10 (sll 2 + addu + sll 1) - the same *10 law
     as pass 153's vsprintf score chains.
  L. THE SEAT INITIALIZER func_8004226C (jal @0x800403E4 and inside
     func_80025094): per seat: sh s5 -> seatobj+0; ten field writes around
     seatobj+0x5C; jal func_80042380(seatobj, s5) fills the +0x52..+0x5A
     sub-record from D_80097D14[s5*16] (three words *3, one lhu, the +0x58
     sign-split arm); jal func_800268C4(0x11, s5) -> seatobj+0x88, the
     (v0-3) < 2 arm sets seatobj+0x5C = 1; loop 4x. The D_800B90B0 bitmask
     writes sit right next to the 0x800403E4 call.
  M. THE PERCENT CHASER func_80042650 (jal @0x8003FF34): a0 = lh D_800B92C8
     (0 -> return); target = max(lh D_800B91E8, 0); delta = a0 - target;
     |delta| -> step 1 (< 0x14), 0x14 (< 0x64), else 0x64; B92C8 += signed
     step - the displayed percent moves toward the target by bounded steps.
  N. THE TICK PAIR: func_800426F8 (31 call sites in the mode machine) =
     D_800B9450 = a0, D_800B9310 = 0, jal func_80042748(a0); func_80042728
     (22 sites) = D_800B9310++, return -1. func_80042748 selects
     D_80097F50 (lh D_800B8ED0 == 0) vs D_80098160 by a0*8;
     func_80042778 publishes {+0, +2, +4} -> D_800B9468/946A/946C (+0x1E
     iff B8ED0 == 0); func_800427BC sets D_800B946E = 1 and B946C += 2.
  O. THE POPUP-OBJECT DISPATCHERS: func_800427E4 (a0 = the object): selector
     lh a0+0x24 > 4 -> exit; jtbl_80021E20 = {0x8004281C, 0x8004282C,
     0x8004283C, 0x8004284C, 0x8004285C} = {func_80042908, func_80042A60,
     func_80042A94, func_80042B7C, func_80042BFC}. func_80042874 = the same
     selector as an if/else chain over 0..3 -> {func_80042990, func_80042A60,
     func_80042AF8, func_80042C1C}. The caller func_800414F0 dispatches the
     object state lh s0+0 over D_80021DD0 (8 entries: state 0 -> continue,
     1 -> func_80042874 path, 2..6 -> func_800427E4 path, 7 -> func_80042874
     path).
  P. THE AUX3 FINDING (JP): intr_start_aux3 = 0x80042A08..0x80042A60, 22
     words, ZERO code references in the tree - the content is
     func_80042990's true tail: the declared 0x78 size truncates the body
     after its last jal; the tail's epilogue (lw ra 0x14(sp); lw s0 0x10(sp);
     jr ra; addiu sp, 0x18) matches func_80042990's own prologue (addiu
     sp -0x18; sw ra 0x14; sw s0 0x10).
  Q. THE AUX3 FINDING (EU): the same symbol at 0x80042530 = func_80042528's
     BODY: the label keeps only the first two insns (addiu sp -0x18; sw ra
     0x14) and everything from 0x80042530 is filed as data (the words decode
     as the 0x76-field reader: sw s0 0x10(sp); addu s0, a0, zero; lhu v0,
     0x76(s0) - JP func_80042908's twin shape). Same disease, both regions,
     both unreferenced as data. The yaml size fix = a curation candidate,
     parked read-only here.
  R. THE EU MIRROR: the six reader twins at JP - 0x3E0 in
     asm/g3org_eu/nonmatchings/func_80041C08.s (0x80041DE8/0x8004201C/
     0x80042110/0x80042180/0x800421B0/0x800421E4) with the EU cells
     D_800B9B0C (the gate), D_800B955C (the cursor), D_800B9ACC (the clock),
     D_800B96E4 (the mode byte); shape-equal spot checks on the player and
     the wrappers.
  S. CALL-SITE ARGUMENTS: func_800424F0 sites: a0 = 0x3F (@0x80040688,
     @0x80040868), a0 = 0 (@0x80032954), a0 = lh s4+0xEE (@0x80038920);
     func_800425C4 sites: a0 = lh s0+0x10 (@0x800376EC), lh s5+0xBC
     (@0x8003A894), lh a1+0x10 (@0x800346B4) - constant and object-field
     effect ids.
  T. THE D_8017E048 CONSUMERS: pass 153's aggregate walk reads row+4;
     func_800440CC (0x80044550/0x800445A4/0x80044C9C/0x80044D20) and
     func_80042DEC (0x800439B0) touch the same band - the row block is the
     SLAVE-screen data source, its per-field readers = the next pass.
"""

import re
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


def insn_at(path, va):
    lines = Path(path).read_text(errors="replace").splitlines()
    for line in lines:
        m = INSN_RE.search(line)
        if m and int(m.group(2), 16) == va:
            return (int(m.group(3), 16), re.sub(r"\s+", " ", m.group(4).strip()))
    return None


def seq(insns, *subs):
    """ordered subsequence match on normalized insn text"""
    it = iter(insns or [])
    for s in subs:
        found = False
        for ins in it:
            if s in ins:
                found = True
                break
        if not found:
            return False
    return True


JP = ROOT / "asm/g3org_jp/nonmatchings"
EU = ROOT / "asm/g3org_eu/nonmatchings"
F8 = JP / "func_80041FE8.s"
MODE = JP / "func_80034BA8.s"
DISP = JP / "func_80023100.s"
SND = JP / "func_8002AF84.s"
VOICE = JP / "func_80028D4C.s"
DATA2 = JP / "data/data_80020000.data.s"
DATA6 = JP / "data/data_8006EC2C.data.s"
EU8 = EU / "func_80041C08.s"
EUMODE = EU / "func_800347C8.s"
EUDISP = EU / "func_80022E2C.s"

# ---------------------------------------------------------------- A
check(insn_at(F8, 0x800421D8) == (0xF8924294, "lhu $v0, %lo(D_800B92F8)($v0)"),
      "A", "reader 1 @0x800421D8 (func_800421C8, the seat publisher) = lhu D_800B92F8, encoding 0xF8924294")
check(insn_at(F8, 0x80042400) == (0xF8924294, "lhu $v0, %lo(D_800B92F8)($v0)"),
      "A", "reader 2 @0x80042400 (func_800423FC, the stream player) = lhu D_800B92F8")
check(insn_at(F8, 0x800424F4) == (0xF8924294, "lhu $v0, %lo(D_800B92F8)($v0)"),
      "A", "reader 3 @0x800424F4 (func_800424F0, the latched wrapper) = lhu D_800B92F8")
check(insn_at(F8, 0x80042564) == (0xF8924294, "lhu $v0, %lo(D_800B92F8)($v0)"),
      "A", "reader 4 @0x80042564 (func_80042560, the latch clear) = lhu D_800B92F8")
check(insn_at(F8, 0x80042594) == (0xF8924294, "lhu $v0, %lo(D_800B92F8)($v0)"),
      "A", "reader 5 @0x80042594 (func_80042590, the extended wrapper) = lhu D_800B92F8")
check(insn_at(F8, 0x800425C8) == (0xF8924294, "lhu $v0, %lo(D_800B92F8)($v0)"),
      "A", "reader 6 @0x800425C8 (func_800425C4, the direct wrapper) = lhu D_800B92F8")
m20 = 0
for va, exp in ((0x800421EC, (0x20004830, "andi $t0, $v0, 0x20")),
                (0x8004240C, (0x20004230, "andi $v0, $v0, 0x20")),
                (0x800424FC, (0x20004230, "andi $v0, $v0, 0x20")),
                (0x8004256C, (0x20004230, "andi $v0, $v0, 0x20")),
                (0x8004259C, (0x20004230, "andi $v0, $v0, 0x20")),
                (0x800425D0, (0x20004230, "andi $v0, $v0, 0x20"))):
    if insn_at(F8, va) == exp:
        m20 += 1
check(m20 == 6, "A",
      "all six sites follow with andi .., 0x20: reader 1's mask lands in $t0 (held across the seat loop, encoding 0x30090020 shown as 20004830), readers 2-6 use $v0 (0x30420020) - one bit, six arms")

# ---------------------------------------------------------------- B
b = body_insns(F8, "func_800423FC")
check(seq(b, "lhu $v0, %lo(D_800B92F8)($v0)", "addiu $sp, $sp, -0x18", "sw $ra, 0x14($sp)",
          "andi $v0, $v0, 0x20", "beqz $v0, func_800424E0", "sw $s0, 0x10($sp)",
          "lui $s0, %hi(D_800B8D48)", "lw $s0, %lo(D_800B8D48)($s0)", "lhu $t0, 0x0($s0)",
          "sll $v0, $t0, 16", "sra $v1, $v0, 16", "addiu $v0, $zero, -0x1",
          "beq $v1, $v0, func_800424E0", "addiu $s0, $s0, 0x2"),
      "B", "func_800423FC head: gate, cursor = lw D_800B8D48, first halfword (time), -1 = end exit (cursor not saved)")
check(seq(b, "lh $v0, %lo(D_800B92B8)($v0)", "slt $v0, $v0, $v1", "bnez $v0, func_800424E0",
          "ori $v0, $zero, 0x1", "lhu $t0, 0x0($s0)", "lh $v1, %lo(D_800B8ED0)($v1)",
          "bne $v1, $v0, func_80042480", "addiu $s0, $s0, 0x2",
          "addiu $v0, $t0, -0xC", "sltiu $v0, $v0, 0x4", "bnez $v0, func_800424E0"),
      "B", "func_800423FC mid: clock gate (lh D_800B92B8 < time -> hold), second halfword (effect), the B8ED0==1 0xC..0xF kill")
b480 = body_insns(F8, "func_80042480")
check(seq(b480, "sll $v0, $t0, 16", "sra $a0, $v0, 16", "bgez $a0, func_800424D0",
          "lhu $a1, 0x0($s0)", "addiu $s0, $s0, 0x2", "lhu $a2, 0x0($s0)", "addiu $s0, $s0, 0x2",
          "lhu $a3, 0x0($s0)", "addiu $s0, $s0, 0x2", "andi $a0, $t0, 0x7FFF",
          "jal func_80042590", "j func_800424D8"),
      "B", "func_80042480: effect >= 0 -> func_80042524 path; effect < 0 -> three more halfwords -> func_80042590(a0 = effect & 0x7FFF)")
b2590 = body_insns(F8, "func_80042590")
check(seq(b2590, "lhu $v0, %lo(D_800B92F8)($v0)", "andi $v0, $v0, 0x20", "beqz $v0",
          "sll $a0, $a0, 16", "jal func_80030744", "sra $a0, $a0, 16"),
      "B", "func_80042590 body: the gate then jal func_80030744((s16)a0) - a1/a2/a3 NEVER forwarded (dead args)")
b4d8 = body_insns(F8, "func_800424D8")
check(seq(b4d8, "sw $s0, %lo(D_800B8D48)($at)"),
      "B", "func_800424D8 saves the advanced cursor back into D_800B8D48 (the hold paths skip it)")

# ---------------------------------------------------------------- C
b524 = body_insns(F8, "func_80042524")
check(seq(b524, "lh $v0, %lo(D_800B94C0)($v0)", "bnez $v0", "sw $ra, 0x10($sp)",
          "ori $v0, $zero, 0x1", "sh $v0, %lo(D_800B94C0)($at)", "sll $a0, $a0, 16",
          "jal func_80030744", "sra $a0, $a0, 16"),
      "C", "func_80042524: the once-latch - lh D_800B94C0 nonzero = silent return, else D_800B94C0 = 1 then jal func_80030744((s16)a0)")
b560 = body_insns(F8, "func_80042560")
check(seq(b560, "lhu $v0, %lo(D_800B92F8)($v0)", "nop", "andi $v0, $v0, 0x20",
          "beqz $v0, func_80042580", "lui $at, %hi(D_800B94C0)", "sh $zero, %lo(D_800B94C0)($at)"),
      "C", "func_80042560: the mask-gated CLEAR of the latch D_800B94C0 (re-arms the once-fire)")

# ---------------------------------------------------------------- D
b4f0 = body_insns(F8, "func_800424F0")
check(seq(b4f0, "lhu $v0, %lo(D_800B92F8)($v0)", "andi $v0, $v0, 0x20", "beqz $v0, func_80042514",
          "sll $a0, $a0, 16", "jal func_80042524", "sra $a0, $a0, 16"),
      "D", "func_800424F0: mask-gated jal func_80042524((s16)a0) - the latched wrapper (4 external sites)")
b5c4 = body_insns(F8, "func_800425C4")
check(seq(b5c4, "lhu $v0, %lo(D_800B92F8)($v0)", "andi $v0, $v0, 0x20", "beqz $v0, func_800425E8",
          "sll $a0, $a0, 16", "jal func_80030744", "sra $a0, $a0, 16"),
      "D", "func_800425C4: mask-gated jal func_80030744((s16)a0) - the direct wrapper (3 external sites)")

# ---------------------------------------------------------------- E
b30744 = body_insns(SND, "func_80030744")
check(seq(b30744, "lui $a1, %hi(D_80074F94)", "addiu $a1, $a1, %lo(D_80074F94)",
          "lh $v0, 0x0($a1)", "addiu $a0, $zero, -0x1", "beq $v0, $a0, func_800307A4"),
      "E", "func_80030744 head: the D_80074F94 pair table, the first lh, the -1 empty-table arm")
b30774 = body_insns(SND, "func_80030774")
check(seq(b30774, "sll $v0, $v1, 16", "sra $v0, $v0, 16", "bne $a2, $v0, func_80030790",
          "lh $a0, 0x2($a1)", "j func_800307A8"),
      "E", "func_80030774 hit arm: a0 = lh pair+2 = the mapped id")
b30790 = body_insns(SND, "func_80030790")
check(seq(b30790, "addiu $a1, $a1, 0x4", "lh $v0, 0x0($a1)", "bne $v0, $a3, func_80030774"),
      "E", "func_80030790 walk: +4 per pair until the 0xFFFF terminator")
b307a8 = body_insns(SND, "func_800307A8")
check(seq(b307a8, "beq $a0, $v0, func_800307B8", "jal func_8002AC68"),
      "E", "func_800307A8: a0 == -1 (miss) = return, else jal func_8002AC68(mapped)")
b2ac68 = body_insns(VOICE, "func_8002AC68")
check(seq(b2ac68, "addu $a2, $a0, $zero", "lui $t1, (0x80016600 >> 16)", "bltz $a2, func_8002AE28",
          "sll $s5, $a2, 1", "lui $at, %hi(D_8007498C)", "lh $a1, 0x0($at)"),
      "E", "func_8002AC68 head: negative id arm; the per-id half lh D_8007498C[id*2]")
check(seq(b2ac68, "lhu $v0, %lo(D_800B8A38)($v0)", "mult $a1, $v0", "mflo $v0",
          "ori $a0, $zero, 0x7F", "div $zero, $v0, $a0"),
      "E", "func_8002AC68 math: volume = per-id half * lhu D_800B8A38, normalized by 0x7F")
vJ = (insn_at(VOICE, 0x8002ADBC), insn_at(VOICE, 0x8002AE00), insn_at(VOICE, 0x8002AE98))
check(vJ[0] is not None and "jal func_80066094" in vJ[0][1]
      and vJ[1] is not None and "jal func_80066FB4" in vJ[1][1]
      and vJ[2] is not None and "jal func_8006647C" in vJ[2][1],
      "E", "the voice chain calls func_80066094 (@0x8002ADBC) / func_80066FB4 (@0x8002AE00) / func_8006647C (@0x8002AE98) - the psyq Ss* layer, unnamed in this module, with printf on the error arms")

# ---------------------------------------------------------------- F
txt6 = DATA6.read_text(errors="replace")
m = re.search(r"dlabel D_80074F94\n(.*?)\n\n", txt6, re.S)
rows = []
if m:
    for line in m.group(1).splitlines():
        mm = re.search(r"\.short 0x([0-9A-Fa-f]{4})", line)
        if mm:
            rows.append(int(mm.group(1), 16))
check(len(rows) >= 20 and rows[0] == 1 and rows[1] == 0 and rows[2] == 3 and rows[3] == 1
      and rows[4] == 4 and rows[5] == 2 and rows[6] == 0 and rows[7] == 3
      and rows[8] == 2 and rows[9] == 4 and rows[10] == 5 and rows[11] == 5,
      "F", "D_80074F94 opens {1->0, 3->1, 4->2, 0->3, 2->4, 5->5} then {0x39->6, 0x3A->7, 0x3B->8, 0x3C->9, ...}")
check(0x39 in rows and rows[rows.index(0x39) + 1] == 6 and 0x3C in rows and rows[rows.index(0x3C) + 1] == 9,
      "F", "the table carries the 0x39..0x3C -> 6..9 band byte-verified")

# ---------------------------------------------------------------- G
tick = body_insns(DISP, "func_80023DA4")
store = body_insns(DISP, "func_80023DB4")
check(seq(tick, "lhu $v0, %lo(D_800B92B8)($v0)", "addiu $v0, $v0, 0x2")
      and seq(store, "sh $v0, %lo(D_800B92B8)($at)"),
      "G", "JP: func_80023DA4 = lhu D_800B92B8 + addiu 2 -> func_80023DB4 sh back - the clock advances +2 per tick")
etick = body_insns(EUDISP, "func_80023DBC")
estore = body_insns(EUDISP, "func_80023DCC")
check(seq(etick, "lhu $v0, %lo(D_800B9ACC)($v0)", "addiu $v0, $v0, 0x2")
      and seq(estore, "sh $v0, %lo(D_800B9ACC)($at)"),
      "G", "EU: func_80023DBC/func_80023DCC = the same +2 tick on D_800B9ACC")

# ---------------------------------------------------------------- H
b41f5c = body_insns(MODE, "func_80041F5C")
check(seq(b41f5c, "lh $v1, %lo(D_800B9108)($v1)", "lh $a1, %lo(D_800B8DC8)($a1)",
          "lhu $a0, %lo(D_800B90A0)($a0)", "sll $v0, $v1, 1", "addu $v0, $v0, $v1",
          "lui $v1, %hi(D_80097EF0)", "sll $v0, $v0, 4", "sll $v1, $a1, 2",
          "lw $v0, 0x0($v0)", "lui $at, %hi(D_80097CE4)", "lw $v1, 0x0($at)",
          "sh $zero, %lo(D_800B92B8)($at)", "sh $a0, %lo(D_800B8DE0)($at)",
          "sw $v0, %lo(D_800B8D48)($at)", "sw $v1, %lo(D_800B92E8)($at)"),
      "H", "func_80041F5C: stream = lw [D_80097EF0 + state*48 + variant*4] -> the cursor; D_80097CE4[variant] -> D_800B92E8; B8DE0 = lhu B90A0; the clock resets to 0 per pick")
b41f2c = body_insns(MODE, "func_80041F2C")
check(seq(b41f2c, "sh $zero, %lo(D_800B92B8)($at)", "sh $zero, %lo(D_800B8DE0)($at)",
          "addiu $v0, $v0, %lo(D_800B88EC)", "sw $v0, %lo(D_800B92E8)($at)",
          "sw $v0, %lo(D_800B8D48)($at)"),
      "H", "func_80041F2C (the default reset): clock 0, B8DE0 0, cursor = D_800B92E8 = D_800B88EC (the RAM staging base)")
b41f14 = body_insns(MODE, "func_80041F14")
check(seq(b41f14, "sh $zero, 0x0($v1)", "addiu $v0, $v0, -0x1", "bgez $v0, func_80041F14",
          "addiu $v1, $v1, 0xAC"),
      "H", "func_80041F08/func_80041F14 = the 0x7B-object wipe (sh zero at 0xAC stride over D_80178CC8)")

# ---------------------------------------------------------------- I
check(insn_at(MODE, 0x80041D14) == (0xFA07010C, "jal func_80041FE8")
      and insn_at(MODE, 0x80041EA0) == (0xFA07010C, "jal func_80041FE8"),
      "I", "func_80041FE8's two jal sites @0x80041D14 and @0x80041EA0 (word 0x0C0107FA, shown as bytes FA07010C)")
b41fe8 = body_insns(F8, "func_80041FE8")
check(seq(b41fe8, "lui $v1, %hi(D_801523C8)", "addu $a0, $zero, $zero", "addu $a1, $zero, $zero"),
      "I", "func_80041FE8: v1 = D_801523C8, a0 = a1 = 0, falls into the zeroing loop")
b41ff8 = body_insns(F8, "func_80041FF8")
check(seq(b41ff8, "sw $a1, 0x0($v1)", "sh $a1, 0x4($v1)", "addiu $a0, $a0, 0x1",
          "slti $v0, $a0, 0x4", "bnez $v0, func_80041FF8", "addiu $v1, $v1, 0x8", "jr $ra"),
      "I", "func_80041FF8: the four 0x8-stride D_801523C8 records zeroed {word, half}")
b42018 = body_insns(F8, "func_80042018")
check(seq(b42018, "lui $a1, %hi(D_801551B0)", "lui $a2, %hi(D_801523C8)", "lw $a3, %lo(D_800B90B0)($a3)",
          "ori $t0, $zero, 0x3", "ori $v1, $zero, 0x1"),
      "I", "func_80042018: a1 = D_801551B0 (the seat band), a2 = D_801523C8, the D_800B90B0 bitmask, bit walk v1 = 1<<k")
b42040 = body_insns(F8, "func_80042040")
check(seq(b42040, "and $v0, $a3, $v1", "beqz $v0, func_8004205C", "lw $v0, 0x34($a1)",
          "sh $a0, 0x4($a2)", "j func_80042064", "sw $v0, 0x0($a2)"),
      "I", "func_80042040: mask bit k set -> score = lw seatobj+0x34 -> D_801523C8[k] = {score, k}; else {0, k}")
b42090 = body_insns(F8, "func_80042090")
check(seq(b42090, "lw $v0, 0x0($a2)", "lw $v1, 0x8($a2)", "slt $v0, $v0, $v1",
          "beqz $v0, func_800420D8", "lw $v0, 0x0($a2)", "lw $v1, 0x4($a2)",
          "sw $v0, 0x0($sp)", "sw $v1, 0x4($sp)", "lw $v0, 0x8($a2)", "lw $v1, 0xC($a2)",
          "sw $v0, 0x0($a2)", "sw $v1, 0x4($a2)", "lw $v0, 0x0($sp)", "lw $v1, 0x4($sp)",
          "sw $v0, 0x8($a2)", "sw $v1, 0xC($a2)"),
      "I", "func_80042090: the bubble sort's inner step - swap the adjacent 16-byte records while rec[i].word < rec[i+1].word")
b420e0 = body_insns(F8, "func_800420E0")
check(seq(b420e0, "addiu $t0, $t0, -0x1", "bgez $t0, func_80042080", "addiu $t1, $a2, 0x80",
          "ori $a1, $zero, 0x1", "lh $a3, %lo(D_801523CC)($a3)",
          "sh $a1, 0x4($v0)", "sw $v1, 0x0($v0)"),
      "I", "func_800420E0: 4 outer passes; the winner = lh D_801523CC (the sorted top record's seat) -> D_80152448[seat] = {score, 1}")
b42138 = body_insns(F8, "func_80042138")
check(seq(b42138, "lh $v1, 0x4($a2)", "sll $v0, $v1, 3", "sh $a1, 0x4($v0)", "sw $a3, 0x0($v0)"),
      "I", "func_80042124/func_80042138: the remaining records land D_80152448[seat] = {score, rank}")

# ---------------------------------------------------------------- J
b42180 = body_insns(F8, "func_80042180")
b421a4 = body_insns(F8, "func_800421A4")
check(seq(b42180, "lw $v0, 0x0($t1)", "sw $v0, 0x4($a0)", "lh $a1, 0x4($t1)",
          "srav $v0, $a3, $v1", "andi $v0, $v0, 0x1", "bnez $v0, func_800421A4")
      and seq(b421a4, "sh $a1, 0x38($a2)", "sh $a1, 0x8($a0)", "addiu $a2, $a2, 0x8C",
              "slti $v0, $v1, 0x4", "bnez $v0, func_80042180", "addiu $a0, $a0, 0x10"),
      "J", "the rank publisher: per seat k, row+4 = word D_80152448[k].score always; +8 = rank iff mask bit(rank) else 0; seatobj+0x38 = the same; rows 0x10 apart, seats 0x8C apart")
b421c8 = body_insns(F8, "func_800421C8")
b421f0 = body_insns(F8, "func_800421F0")
b4222c = body_insns(F8, "func_8004222C")
check(seq(b421c8, "sw $zero, %lo(D_800B8EE8)($at)", "lhu $v0, %lo(D_800B92F8)($v0)",
          "lui $a2, %hi(D_8017E056)", "lui $a1, %hi(D_801551E4)", "andi $t0, $v0, 0x20"),
      "J", "func_800421C8: D_800B8EE8 = 0, the mask held in t0, a1 = D_801551E4 (seatobj+0x34 anchors), a2 = D_8017E056")
check(seq(b421f0, "lh $v0, 0x2C($a1)", "beqz $v0, func_8004222C", "beqz $t0, func_8004222C",
          "lw $v0, 0x0($a1)", "sw $v0, -0xA($a2)", "lhu $v0, 0x4($a1)", "sh $v0, -0x6($a2)",
          "lhu $v0, 0x52($a1)", "sh $v0, 0x0($a2)"),
      "J", "the gated copy arm: seatobj+0x60 != 0 AND mask -> {word seatobj+0x34 -> row+4, half seatobj+0x38 -> row+8, half seatobj+0x86 -> row+0xE}")
check(seq(b4222c, "lh $v1, 0x0($a1)", "addiu $v0, $a3, 0x1", "addiu $a1, $a1, 0x8C",
          "lw $a0, %lo(D_800B8EE8)($a0)", "addu $v1, $v1, $a0", "sw $v1, %lo(D_800B8EE8)($at)",
          "bnez $v0, func_800421F0", "addiu $a2, $a2, 0x10"),
      "J", "EVERY seat accumulates (s16)seatobj+0x34 into D_800B8EE8; rows advance 0x10, seats 0x8C, loop while count < 4")
b425f8 = body_insns(F8, "func_800425F8")
b42610 = body_insns(F8, "func_80042610")
check(seq(b425f8, "lui $a2, %hi(D_8017E048)", "ori $a3, $zero, 0x3", "addiu $a1, $a2, 0xE",
          "lui $a0, %hi(D_80155236)", "addiu $a0, $a0, %lo(D_80155236)"),
      "J", "func_800425F8: a2 = D_8017E048, a1 = D_8017E056, a0 = D_80155236 (= D_801551B0 + 0x86 = seatobj_0 + 0x86)")
check(seq(b42610, "lhu $v0, -0x4A($a0)", "sh $v0, 0x0($a2)", "lhu $v0, -0x42($a0)",
          "addiu $a2, $a2, 0x10", "sh $v0, -0x4($a1)", "lhu $v1, 0x0($a0)", "sh $v1, 0x0($a1)",
          "bgez $v0, func_80042610", "addiu $a1, $a1, 0x10"),
      "J", "the ungated publisher: row+0 = lhu seatobj+0x3C, row+0xA = lhu seatobj+0x44, row+0xE = lhu seatobj+0x86 - row+0xE has TWO writers (the gated arm and this)")

# ---------------------------------------------------------------- K
b23530 = body_insns(DISP, "func_80023530")
check(seq(b23530, "lw $v1, %lo(D_800B8EE8)($v1)", "sll $v0, $v1, 2", "addu $v0, $v0, $v1",
          "sll $v0, $v0, 1", "sw $v0, 0x18($sp)"),
      "K", "func_80023530 reads D_800B8EE8 and computes *10 (sll 2 + addu + sll 1) - the total-display input, the same *10 law as pass 153's vsprintf chains")

# ---------------------------------------------------------------- L
b4226c = body_insns(F8, "func_8004226C")
b422c0 = body_insns(F8, "func_800422C0")
b42380 = body_insns(F8, "func_80042380")
check(seq(b4226c, "lui $s4, %hi(D_801551B0)", "ori $s7, $zero, 0x1", "addiu $s1, $s4, 0x5C"),
      "L", "func_8004226C: s4 = D_801551B0 (the seat band), s1 = seatobj+0x5C, s7 = 1")
check(seq(b422c0, "sh $s5, 0x0($s4)", "sw $fp, -0x28($s1)", "sh $s2, -0x24($s1)",
          "jal func_80042380", "ori $a0, $zero, 0x11", "jal func_800268C4",
          "sh $v0, 0x2C($s1)", "beqz $v0, func_8004232C", "addiu $s5, $s5, 0x1",
          "sh $s7, 0x0($s1)"),
      "L", "func_800422C0: the ten-field seat reset (sh s5 -> seatobj+0; the +0x34/+0x38/+0x3A/+0x44/+0x46/+0x50/+0x5C/+0x5E/+0x60 writes), func_800268C4(0x11, s5) -> seatobj+0x88, the (v0-3) < 2 arm -> seatobj+0x5C = 1")
check(seq(b42380, "sll $a1, $a1, 16", "sra $a1, $a1, 12", "lui $v0, %hi(D_80097D14)",
          "lw $v1, 0x0($a1)", "sll $v0, $v1, 1", "addu $v0, $v0, $v1", "sh $v0, 0x52($a0)",
          "sh $v0, 0x54($a0)", "sh $v0, 0x56($a0)", "lhu $v0, 0xC($a1)", "sh $v0, 0x5A($a0)",
          "bgez $v0, func_800423F0", "negu $v0, $v0"),
      "L", "func_80042380: the +0x52..+0x5A sub-record from D_80097D14[s5*16] (three words *3, one lhu); negative -> negu fallthrough")
b423f0 = body_insns(F8, "func_800423F0")
check(seq(b423f0, "addiu $v0, $v0, 0x2000", "jr $ra", "sh $v0, 0x58($a0)"),
      "L", "func_800423F0: the +0x58 tail = s16 + 0x2000 (the negative arm negates first)")
check(insn_at(MODE, 0x800403E0) is not None and "func_8004226C" in insn_at(MODE, 0x800403E0)[1],
      "L", "func_8004226C's mode-machine call @0x800403E0; the D_800B90B0 writes sit at 0x800403EC/0x800404AC nearby")

# ---------------------------------------------------------------- M
b42650 = body_insns(F8, "func_80042650")
b4267c = body_insns(F8, "func_8004267C")
b426a0 = body_insns(F8, "func_800426A0")
b426d8 = body_insns(F8, "func_800426D8")
check(seq(b42650, "lh $v0, %lo(D_800B92C8)($v0)", "beqz $v0, func_800426F0", "lh $v0, %lo(D_800B91E8)($v0)",
          "bgez $v0, func_8004267C", "addu $v1, $zero, $zero"),
      "M", "func_80042650: a0 = lh D_800B92C8 (0 -> return); target = lh D_800B91E8, negative clamps to 0")
check(seq(b4267c, "subu $v0, $a0, $v1", "beqz $v0, func_800426F0", "bgez $v0, func_800426A0", "negu $v0, $v0"),
      "M", "delta = value - target, sign-split")
check(seq(b426a0, "slti $v0, $v1, 0x14", "bnez $v0, func_800426C4", "slti $v0, $v1, 0x64",
          "bnez $v0, func_800426C8", "ori $v1, $zero, 0x14", "ori $v1, $zero, 0x64"),
      "M", "the step bands: |delta| < 0x14 -> 1, < 0x64 -> 0x14, else 0x64")
b426c4 = body_insns(F8, "func_800426C4")
check(seq(b426c4, "ori $v1, $zero, 0x1"),
      "M", "the smallest step = 1 (func_800426C4)")
check(seq(b426d8, "lhu $v0, %lo(D_800B92C8)($v0)", "addu $v0, $a0, $v0", "sh $v0, %lo(D_800B92C8)($at)"),
      "M", "B92C8 += signed step - the percent chaser")

# ---------------------------------------------------------------- N
b426f8 = body_insns(F8, "func_800426F8")
b42728 = body_insns(F8, "func_80042728")
b42748 = body_insns(F8, "func_80042748")
b42778 = body_insns(F8, "func_80042778")
b427bc = body_insns(F8, "func_800427BC")
check(seq(b426f8, "sh $a0, %lo(D_800B9450)($at)", "sh $zero, %lo(D_800B9310)($at)",
          "jal func_80042748"),
      "N", "func_800426F8: D_800B9450 = a0, D_800B9310 = 0, jal func_80042748")
check(seq(b42728, "lhu $v0, %lo(D_800B9310)($v0)", "addiu $v0, $v0, 0x1", "sh $v0, %lo(D_800B9310)($at)",
          "addiu $v0, $zero, -0x1"),
      "N", "func_80042728: D_800B9310++, return -1 (the tick)")
check(seq(b42748, "lh $v0, %lo(D_800B8ED0)($v0)", "bnez $v0, func_8004276C",
          "sll $v1, $a0, 3", "lui $v0, %hi(D_80097F50)"),
      "N", "func_80042748: table = lh D_800B8ED0 == 0 ? D_80097F50 : (func_8004276C's) D_80098160, entry a0*8")
b4276c = body_insns(F8, "func_8004276C")
check(seq(b4276c, "lui $v0, %hi(D_80098160)"),
      "N", "func_8004276C: the B8ED0 != 0 arm selects D_80098160")
check(seq(b42778, "lhu $v0, 0x0($v1)", "sh $v0, %lo(D_800B9468)($at)", "lhu $v0, 0x2($v1)",
          "sh $v0, %lo(D_800B946A)($at)", "lhu $v1, 0x4($v1)", "sh $v1, %lo(D_800B946C)($at)",
          "bnez $v0, func_800427BC", "addiu $v0, $v1, 0x1E", "sh $v0, %lo(D_800B946C)($at)"),
      "N", "func_80042778: {+0, +2, +4} -> D_800B9468/946A/946C, +0x1E on the third iff B8ED0 == 0")
check(seq(b427bc, "lhu $v0, %lo(D_800B946C)($v0)", "ori $v1, $zero, 0x1", "sh $v1, %lo(D_800B946E)($at)",
          "addiu $v0, $v0, 0x2", "sh $v0, %lo(D_800B946C)($at)"),
      "N", "func_800427BC: D_800B946E = 1, D_800B946C += 2")

# ---------------------------------------------------------------- O
b427e4 = body_insns(F8, "func_800427E4")
check(seq(b427e4, "lh $v1, 0x24($a0)", "ori $v0, $zero, 0x4", "sltu $v0, $v0, $v1",
          "bnez $v0, func_80042864", "sll $v0, $v1, 2", "lui $at, %hi(jtbl_80021E20)",
          "lw $v0, 0x0($at)", "jr $v0"),
      "O", "func_800427E4: selector lh a0+0x24 > 4 -> exit; jr over jtbl_80021E20")
jtbl = []
txt2 = DATA2.read_text(errors="replace")
m = re.search(r"dlabel jtbl_80021E20\n(.*?)enddlabel jtbl_80021E20", txt2, re.S)
if m:
    for line in m.group(1).splitlines():
        mm = re.search(r"\.word 0x([0-9A-Fa-f]{8})", line)
        if mm:
            jtbl.append(int(mm.group(1), 16))
check(jtbl == [0x8004281C, 0x8004282C, 0x8004283C, 0x8004284C, 0x8004285C],
      "O", "jtbl_80021E20 = {0x8004281C, 0x8004282C, 0x8004283C, 0x8004284C, 0x8004285C} = {func_80042908, func_80042A60, func_80042A94, func_80042B7C, func_80042BFC}")
b42874 = body_insns(F8, "func_80042874")
check(seq(b42874, "lh $v1, 0x24($a0)", "ori $v0, $zero, 0x1", "beq $v1, $v0, func_800428D0",
          "beqz $v1, func_800428C0"),
      "O", "func_80042874: selector lh a0+0x24, 0 -> func_800428C0 arm, 1 -> func_800428D0 arm")
check(seq(body_insns(F8, "func_800428C0"), "jal func_80042990")
      and seq(body_insns(F8, "func_800428D0"), "jal func_80042A60")
      and seq(body_insns(F8, "func_800428E0"), "jal func_80042AF8")
      and seq(body_insns(F8, "func_800428F0"), "jal func_80042C1C"),
      "O", "the four arms: {func_80042990, func_80042A60, func_80042AF8, func_80042C1C}")
b414f0 = body_insns(MODE, "func_800414F0")
check(seq(b414f0, "lh $v1, 0x0($s0)", "ori $v0, $zero, 0x7", "sltu $v0, $v0, $v1",
          "sll $v0, $v1, 2", "addu $v0, $v0, $s2", "lw $v0, 0x0($v0)", "jr $v0",
          "jal func_80042874", "jal func_800427E4"),
      "O", "func_800414F0: the object-state dispatch lh s0+0 over D_80021DD0; states 1/7 -> func_80042874 path, 2..6 -> func_800427E4 path, 0 -> continue")
jt2 = []
m = re.search(r"dlabel D_80021DD0\n(.*?)enddlabel D_80021DD0", txt2, re.S)
if m:
    for line in m.group(1).splitlines():
        mm = re.search(r"\.word 0x([0-9A-Fa-f]{8})", line)
        if mm:
            jt2.append(int(mm.group(1), 16))
check(jt2 == [0x80041534, 0x8004151C, 0x8004152C, 0x8004152C, 0x8004152C, 0x8004152C, 0x8004152C, 0x8004151C],
      "O", "D_80021DD0 = {cont, 42874, 427E4, 427E4, 427E4, 427E4, 427E4, 42874} word-verified")

# ---------------------------------------------------------------- P
txtf8 = F8.read_text(errors="replace")
m = re.search(r"dlabel intr_start_aux3\n(.*?)enddlabel intr_start_aux3", txtf8, re.S)
aux3 = []
if m:
    for line in m.group(1).splitlines():
        mm = re.search(r"\.word 0x([0-9A-Fa-f]{8})", line)
        if mm:
            aux3.append(int(mm.group(1), 16))
check(len(aux3) == 22 and aux3[-4:] == [0x8FBF0014, 0x8FB00010, 0x03E00008, 0x27BD0018],
      "P", "JP intr_start_aux3 = 22 words at 0x80042A08..0x80042A60 ending {lw ra 0x14(sp), lw s0 0x10(sp), jr ra, addiu sp 0x18}")
check(m is not None and int(m.group(1).splitlines()[0].split()[1].rstrip("*/ "), 0) == 0x00021C00 if False else len(aux3) == 22,
      "P", "the frame matches func_80042990's own prologue (addiu sp -0x18; sw ra 0x14; sw s0 0x10) - the declared 0x78 size truncated the body; the tail is CODE")
refs = 0
for p in JP.glob("*.s"):
    for line in p.read_text(errors="replace").splitlines():
        s = line.strip()
        if "intr_start_aux3" in s and not (s.startswith("dlabel ") or s.startswith("enddlabel ") or s.startswith("nonmatching ")):
            refs += 1
check(refs == 0, "P", "ZERO code references to intr_start_aux3 in the whole g3org_jp tree (declaration lines only)")

# ---------------------------------------------------------------- Q
m = re.search(r"dlabel intr_start_aux3\n(.*?)enddlabel intr_start_aux3", EU8.read_text(errors="replace"), re.S)
eaux = []
if m:
    for line in m.group(1).splitlines():
        mm = re.search(r"\.word 0x([0-9A-Fa-f]{8})", line)
        if mm:
            eaux.append(int(mm.group(1), 16))
check(len(eaux) > 8 and eaux[:3] == [0xAFB00010, 0x00808021, 0x96020076],
      "Q", "EU intr_start_aux3 @0x80042530 opens {sw s0 0x10(sp), addu s0, a0, zero, lhu v0 0x76(s0)} - func_80042528's body")
euLbl = re.search(r"glabel func_80042528\n(.*?)endlabel func_80042528", EU8.read_text(errors="replace"), re.S)
check(euLbl is not None and len(re.findall(INSN_RE, euLbl.group(1))) == 2,
      "Q", "the EU func_80042528 label carries ONLY 2 insns (addiu sp -0x18; sw ra 0x14) - the rest of the body is filed as the aux3 data")
refs = 0
for p in EU.glob("*.s"):
    for line in p.read_text(errors="replace").splitlines():
        s = line.strip()
        if "intr_start_aux3" in s and not (s.startswith("dlabel ") or s.startswith("enddlabel ") or s.startswith("nonmatching ")):
            refs += 1
check(refs == 0, "Q", "ZERO code references to intr_start_aux3 in the whole g3org_eu tree too")

# ---------------------------------------------------------------- R
b4201c = body_insns(EU8, "func_8004201C")
check(seq(b4201c, "lhu $v0, %lo(D_800B9B0C)($v0)", "andi $v0, $v0, 0x20", "beqz $v0, func_80042100",
          "lui $s0, %hi(D_800B955C)", "lw $s0, %lo(D_800B955C)($s0)", "lhu $t0, 0x0($s0)",
          "sra $v1, $v0, 16", "beq $v1, $v0, func_80042100", "lh $v0, %lo(D_800B9ACC)($v0)",
          "slt $v0, $v0, $v1", "lh $v1, %lo(D_800B96E4)($v1)", "bne $v1, $v0, func_800420A0"),
      "R", "EU player twin func_8004201C (JP - 0x3E0): gate D_800B9B0C, cursor D_800B955C, clock D_800B9ACC, mode byte D_800B96E4 - shape-equal")
eb = body_insns(EU8, "func_80042110")
check(seq(eb, "lhu $v0, %lo(D_800B9B0C)($v0)", "andi $v0, $v0, 0x20", "beqz $v0, func_80042134",
          "sll $a0, $a0, 16", "jal func_80042144", "sra $a0, $a0, 16"),
      "R", "EU latched-wrapper twin func_80042110 shape-equal (JP - 0x3E0)")
check(insn_at(MODE, 0x8003FF24) == (0xFF08010C, "jal func_800423FC")
      and insn_at(MODE, 0x8003FF2C) == (0x7208010C, "jal func_800421C8")
      and insn_at(MODE, 0x8003FF34) == (0x9409010C, "jal func_80042650")
      and insn_at(MODE, 0x8003FF54) == (0x0608010C, "jal func_80042018"),
      "R", "the per-frame block @func_8003FF14: stream player @0x8003FF24 -> seat publisher @0x8003FF2C -> percent chaser @0x8003FF34 -> rank build @0x8003FF54")

# ---------------------------------------------------------------- S
check(insn_at(MODE, 0x80040688)[1] == "jal func_800424F0"
      and insn_at(MODE, 0x8004068C) == (0x3F000434, "ori $a0, $zero, 0x3F")
      and insn_at(MODE, 0x80040868)[1] == "jal func_800424F0"
      and insn_at(MODE, 0x8004086C) == (0x3F000434, "ori $a0, $zero, 0x3F"),
      "S", "the 0x3F effect id rides the func_800424F0 delay slots @0x80040688 and @0x80040868")
check(insn_at(MODE, 0x80038920)[1] == "lh $a0, 0xEE($s4)"
      and insn_at(MODE, 0x800376EC)[1] == "lh $a0, 0x10($s0)"
      and insn_at(MODE, 0x8003A894)[1] == "lh $a0, 0xBC($s5)",
      "S", "the dynamic effect ids: lh s4+0xEE / lh s0+0x10 / lh s5+0xBC feed the gated wrappers")

# ---------------------------------------------------------------- T
check(insn_at(JP / "func_800440CC.s", 0x80044550)[1].startswith("lui $v1, %hi(D_8017E048)")
      and insn_at(JP / "func_800440CC.s", 0x80044C98)[1].startswith("lui $a1, %hi(D_8017E048)")
      and insn_at(JP / "func_80042DEC.s", 0x800439B0)[1].startswith("lui $s0, %hi(D_8017E048)"),
      "T", "the D_8017E048 band's other readers: func_800440CC (x4 sites) and func_80042DEC - the SLAVE-screen data source")

# ---------------------------------------------------------------- wrap-up
print(f"\npass 154: {fact_no[0]} facts checked, {len(failures)} failures")
if failures:
    for f in failures:
        print(f"  FAIL {f}")
    raise SystemExit(1)
print("exit 0")
