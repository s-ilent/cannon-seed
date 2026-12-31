#!/usr/bin/env python3
"""pass 162 - THE TURN FOLLOWER: func_80034228's band + the f72/f74 accumulator
integrators - closes pass 161's Next (1) and the worklog Next (1).

THE BAND (func_80034228..0x800342B8 head + func_800342B8..0x8003440C tail, one
logical routine split by the carve): a0 = the 0xAC-stride pool object.
  - gate: lh +0x26; zero -> the WORD arm (lw +0x48/+0x4C/+0x50 TARGET minus
    lw +0x4/+0x8/+0xC POSITION), nonzero -> the HALFWORD arm (lh +0x4A/+0x4E/
    +0x52 TARGET, transformed through func_8003360C (the pass-159 type-3/7
    transform) when lhu +0x24 bit 0x4000 is set, minus lh +0x6/+0xA/+0xE).
  - both arms converge on the sp delta triple -> jal func_800334FC (the
    pass-161 heading computor) -> a2 = lhu D_800B8E68 (pitch), a3 = lhu
    D_800B8E78 (heading).
  - THE DIFF BLOCK: headingdiff t0 = a3 - lhu f7A; pitchdiff a0 = a2 - lhu
    f78; the f72/f74 SIGN-CANCELLATION ZEROING (xor acc^diff, sll 16, bgez
    keep / sh zero acc) when the aim flips polarity vs the stored step.
  - THE INTEGRATORS (0x80034338..0x80034400): parent = lw +0x60 (the class
    master record); pitch integrand = s16-clamp(pitchdiff, +-s16(lhu
    rec+0xA8)) via the bltz/negu/slt saturation shape; heading integrand =
    s16-clamp(headingdiff, +-s16(lhu rec+0xAA)); then THE DOUBLE INTEGRATION
    f72 += pitch_step; f78 += f72 (sh 0x78/0x72); f74 += heading_step; f7A +=
    f74 (sh 0x7A/0x74). f78/f7A = THE FOLLOWER STATE chasing the aim
    D_800B8E68/E78 at a per-tick rate bounded by the record's limits;
    f72/f74 = THE APPLIED STEP (the accumulator) feeding the sign test.
  - THE LIMIT SOURCE: +0x60 = D_80096E40[class] (both spawn paths: the
    attract spawn func_80031F5C @80031F90 sw a0 and the desc spawn
    func_8003229C @800322D0 sw v1, each after the lh<<2 table index).
    Class 0x13 -> desc D_80096084, class 0x14 -> D_80096138 (each +0xA8/
    +0xAA = 0x00C8/0x00C8 = +-200/tick); class 0x1c -> the default desc
    D_8009467C (a 0x24-byte record) whose +0xA8 read lands at 0x80094724 =
    the word 0x001E001E = +-30/tick (inside the D_800946A0 data).
  - THE TICK WIRING (all four call sites of the band): slot-0x13 tick
    func_8003B2D4 -> jal func_8003B4F8 @8003B338 -> the f6E countdown; on
    expiry the +0x26-gated anchor store (D_801788CC/D0/D4 -> +0x48/+0x4C/
    +0x50) and jal func_80034228 @8003B55C; slot-0x14 tick func_8003B574 ->
    jal func_8003B740 @8003B610 -> the f6E countdown + sh zero reload ->
    jal func_80034228 @8003B764; slot-0x1c tick func_80038018 -> jal
    func_80038158 @800380A4 -> bnez -> func_800381A8 -> jal func_80034228
    @800381B0 (the 5-jal chain). THE DEAD FOURTH ARM: func_80034E4C (zero
    external references; its internal j/bnez chain runs 34E4C -> 34E94 ->
    func_80034ED8 -> jal func_80034228 @80034ED8) = STATICALLY UNREACHED;
    its tail (jal func_800339A4; s16 >= 0) zeroes f72/f74 @80034F18/F1C.
  - THE APPLIER: func_80034410 lh f78 + lh +0x36 -> func_80031594 (packed
    sincos) -> the 2-scaled components -> +0x3C/+0x40/+0x38; the slot-0x13
    tick integrates position +0x4/+0x8/+0xC += (+0x38/+0x3C/+0x40) with the
    +0x26 sra mode - THE TURN -> MOVE LOOP CLOSED.
  - THE LIFECYCLE: the allocator func_80032510 walks the D_80178CC8 pool in
    0xAC strides while lh +0 != 0; on the first class-0 block sh 0x64 ->
    fA8 and sh -1 -> f30 (THE PASS-155 ERRATUM: the doc says fA8 = 0, the
    code seeds 100); the desc spawn func_8003229C writes +0x60, class =
    lhu rec+0, f28 = -1, f2A = 0, f2C = rec+0xA, f32 = 1, f68 = 0, f26 = 0,
    position from req; the 0x60-band per-tick reset func_8003379C zeroes
    the velocity words +0x34..+0x40 and f72/f74/f76 then chains 337E4/338E8.
  - THE EU TWINS at the uniform -0x3E0 shift: the band = func_80033E48, the
    applier = func_80034030, the arm = 0x80034AF8 (identical zero tail at
    0x80034B38/B3C), the reset = 0x800333DC; verified by the jal-target
    arithmetic (every EU jal target = its JP counterpart - 0x3E0).
  - THE WRITER CENSUS: f78/f7A stores in JP = the 0x60 direct copy
    {800338D0/D4}, the eight state-clone pairs {80036864/70, 8003699C/A8,
    80036AB8/C4, 80036BF0/C0C, 80036CA4/CAC, 80036CB8/CC4, 80036E10/E20,
    8003706C/708C} + the band's rate-limited pair {800343E8/800343F4} - the
    band is the ONLY rate-limited writer; f72/f74 stores = the reset
    {800337BC/C0}, the sign-cancellation {8003431C/34334}, the integration
    {800343F8/343FC}, the dead-arm zero {80034F18/F1C}, and the six
    state-clone clears {80036894/98, 800369CC/D0, 80036AEC/F0, 80036BFC/00,
    80036D5C/60, 80036E8C/90}.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the band entry: the prologue, the +0x26 gate, the word arm (lw +0x48/
     +0x4C/+0x50 vs lw +0x4/+0x8/+0xC), the tail j func_800342B8 with the
     delay subu.
  B. the halfword arm: the lh +0x4A/+0x4E/+0x52 -> sp triple, the +0x24 bit
     0x4000 gate -> jal func_8003360C, the lh +0x6/+0xA/+0xE triple, the
     three subus, the lh round-trip, jal func_800334FC.
  C. the diff block: a2/a3 = lhu E68/E78; t0 = a3 - f7A; a0 = a2 - f78; the
     f72 zero (xor a1^a0 / sll 16 / bgez keep / sh zero f72); the f74 zero
     (xor t1^t0 / sh zero f74).
  D. the integrators: lw +0x60; the pitch clamp (bltz a0 -> negu v0 = -lim /
     slt a0 < -lim -> a2 = -lim; else slt lim < a0 -> a2 = +lim); the
     heading clamp over rec+0xAA; f72 += pitch; f78 += f72 (sh 0x78/0x72);
     f74 += heading; f7A += f74 (sh 0x7A/0x74); the epilogue.
  E. the limit source: both spawn paths index D_80096E40[class<<2] and sw to
     +0x60 (80031F90 the attract path, 800322D0 the desc path).
  F. the class/desc/limit table: D_8009740C[0x13] = func_8003B2D4, [0x14] =
     func_8003B574, [0x1c] = func_80038018; D_80096E40[0x13] = D_80096084,
     [0x14] = D_80096138, [0x1c] = D_8009467C; D_80096084+0xA8 word =
     0x00C800C8, D_80096138+0xA8 word = 0x00C800C8; the default-desc read
     word @80094724 = 0x001E001E.
  G. the tick wiring: slot-0x13's func_8003B4F8 (the f6E countdown, the
     +0x26-gated anchor store, jal @8003B55C) and slot-0x14's func_8003B740
     (the f6E countdown + reload, jal @8003B764); slot-0x1c's chain jal
     func_80038158 @800380A4 / bnez -> func_800381A8 / jal @800381B0.
  H. the applier: func_80034410 lh f78 + lh +0x36 -> jal func_80031594 ->
     the 2-scaled sw +0x3C/+0x40/+0x38; the slot-0x13 position += with the
     sra mode.
  I. the lifecycle: the allocator seed (sh 0x64 -> 0xA8 / sh -1 -> 0x30 /
     the 0xAC stride walk / the exhausted return 0) - the pass-155 erratum;
     the desc spawn field writes; the 0x60-band per-tick reset.
  J. the dead arm: zero external references to func_80034E4C; the internal
     chain 34E4C -> 34E94 -> 34ED8 -> jal @80034ED8; the zero tail
     (jal func_800339A4 / sll-bgez / sh zero f72/f74 @80034F18/F1C).
  K. the EU twins: the -0x3E0 arithmetic (33E48 = 34228-3E0, 34030 = 34410-
     3E0, 80034AF8 = 80034ED8-3E0, 800333DC = 800337BC-3E0) + the EU band's
     own lhu 0x72/0x74 + sh 0x78/0x7A/0x72/0x74 + the EU arm's zero tail.
  L. the writer census: the f78/f7A store set (the 0x60 direct pair + the
     eight state-clone pairs + the band's rate-limited pair) and the
     f72/f74 store set (the reset, the sign-cancellation, the integration,
     the dead-arm zero, and the six state-clone clears) over the two JP
     band files.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
AF2C = ROOT / "asm/g3org_eu/nonmatchings/func_8002AF2C.s"
E47C8 = ROOT / "asm/g3org_eu/nonmatchings/func_800347C8.s"
DATA = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"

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
ROW_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+(?:[0-9A-Fa-f]{8}\s+)?\*/\s*(\.word|\.short)\s+(\S+)")


def insns(path, va_start, va_end):
    txt = Path(path).read_text(errors="replace")
    out = []
    for line in txt.splitlines():
        m = INSN_RE.search(line)
        if m:
            va = int(m.group(2), 16)
            if va_start <= va <= va_end:
                out.append((va, re.sub(r"\s+", " ", m.group(4).strip())))
    return out


def has(seq, *subs):
    return all(any(s in x for _, x in seq) for s in subs)


def data_rows(path):
    rows = {}
    txt = Path(path).read_text(errors="replace")
    for line in txt.splitlines():
        m = ROW_RE.search(line)
        if m:
            rows[int(m.group(2), 16)] = (m.group(3), m.group(4))
    return rows


def dlabel_base(txt, name):
    m = re.search(r"dlabel\s+" + name + r"\b", txt)
    if not m:
        return None
    m2 = ROW_RE.search(txt[m.end():m.end() + 400])
    return int(m2.group(2), 16) if m2 else None


def run():
    # A. the band entry
    a = insns(ACC, 0x80034228, 0x80034264)
    check(has(a, "addiu $sp, $sp, -0x28", "sw $ra, 0x24($sp)", "sw $s0, 0x20($sp)",
              "addu $s0, $a0, $zero", "lh $v0, 0x26($s0)", "bnez $v0, func_80034268"), "A",
          "the band entry func_80034228: s0 = a0 (the 0xAC pool object); the +0x26 "
          "gate halfword routes word/halfword arms")
    check(has(a, "lw $v0, 0x48($s0)", "lw $a1, 0x4($s0)", "lw $v1, 0x4C($s0)",
              "lw $a2, 0x8($s0)", "lw $a0, 0x50($s0)", "lw $a3, 0xC($s0)",
              "j func_800342B8", "subu $v0, $v0, $a1"), "A",
          "the WORD arm (+0x26 == 0): the target words +0x48/+0x4C/+0x50 minus the "
          "position words +0x4/+0x8/+0xC; the tail j func_800342B8 with the delay "
          "subu (dx)")

    # B. the halfword arm
    b = insns(ACC, 0x80034268, 0x800342DC)
    check(has(b, "lh $v1, 0x4A($s0)", "lh $a0, 0x4E($s0)", "lh $a1, 0x52($s0)",
              "lhu $v0, 0x24($s0)", "sw $v1, 0x10($sp)", "sw $a0, 0x14($sp)",
              "andi $v0, $v0, 0x4000", "beqz $v0, func_8003429C",
              "jal func_8003360C"), "B",
          "the HALFWORD arm: lh +0x4A/+0x4E/+0x52 -> sp+0x10/14/18; the +0x24 bit "
          "0x4000 gate -> jal func_8003360C (the pass-159 type-3/7 transform)")
    check(has(b, "lh $a1, 0x6($s0)", "lh $a2, 0xA($s0)", "lh $a3, 0xE($s0)",
              "subu $v0, $v0, $a1", "subu $v1, $v1, $a2", "subu $a0, $a0, $a3",
              "lh $a0, 0x10($sp)", "lh $a1, 0x14($sp)", "lh $a2, 0x18($sp)",
              "jal func_800334FC"), "B",
          "the position halfwords lh +0x6/+0xA/+0xE minus the (transformed) target "
          "triple; the sp round-trip; jal func_800334FC (the pass-161 heading "
          "computor)")

    # C. the diff block
    c = insns(ACC, 0x800342E0, 0x80034338)
    check(has(c, "lhu $a2, %lo(D_800B8E68)", "lhu $a3, %lo(D_800B8E78)",
              "lhu $a1, 0x72($s0)", "lhu $v0, 0x7A($s0)", "lhu $t1, 0x74($s0)",
              "lhu $v1, 0x78($s0)", "subu $t0, $a3, $v0", "subu $a0, $a2, $v1"), "C",
          "the diff block: a2 = lhu D_800B8E68 (pitch), a3 = lhu D_800B8E78 "
          "(heading); headingdiff t0 = a3 - f7A; pitchdiff a0 = a2 - f78")
    check(has(c, "xor $v0, $a1, $a0", "sll $v0, $v0, 16", "bgez $v0, func_80034320",
              "sh $zero, 0x72($s0)",
              "xor $v0, $t1, $t0", "sll $v0, $v0, 16", "bgez $v0, func_80034338",
              "sh $zero, 0x74($s0)"), "C",
          "the f72/f74 SIGN-CANCELLATION ZEROING: (f72 ^ pitchdiff) < 0 -> f72 = 0; "
          "(f74 ^ headingdiff) < 0 -> f74 = 0 (the aim-flip unwind)")

    # D. the integrators
    d = insns(ACC, 0x80034338, 0x8003440C)
    check(has(d, "lw $v1, 0x60($s0)", "lhu $v1, 0xA8($v1)"), "D",
          "the limit source: parent = lw +0x60 (the class master record); the "
          "pitch limit = lhu rec+0xA8")
    check(has(d, "sra $a0, $v0, 16", "bltz $a0, func_80034364", "sll $v0, $v1, 16",
              "sra $v0, $v0, 16", "slt $v0, $v0, $a0", "negu $v0, $v1",
              "slt $v0, $a0, $v0", "beqz $v0, func_80034384",
              "addu $a2, $v1, $zero"), "D",
          "the pitch integrand = s16-clamp(pitchdiff, +-s16(lhu rec+0xA8)) via the "
          "bltz/negu/slt saturation shape")
    check(has(d, "lhu $a0, 0xAA($v1)", "bltz $v1, func_800343B0",
              "negu $v0, $a0", "slt $v0, $v1, $v0", "beqz $v0, func_800343D0",
              "addu $a3, $a0, $zero"), "D",
          "the heading integrand = s16-clamp(headingdiff, +-s16(lhu rec+0xAA))")
    check(has(d, "lhu $a0, 0x72($s0)", "lhu $a1, 0x74($s0)", "lhu $v0, 0x78($s0)",
              "lhu $v1, 0x7A($s0)",
              "addu $a0, $a2, $a0", "addu $v0, $a0, $v0", "sh $v0, 0x78($s0)",
              "addu $a1, $a3, $a1", "addu $v1, $a1, $v1", "sh $v1, 0x7A($s0)",
              "sh $a0, 0x72($s0)", "sh $a1, 0x74($s0)",
              "lw $ra, 0x24($sp)", "jr $ra"), "D",
          "THE DOUBLE INTEGRATION: f72 += pitch_step; f78 += f72; f74 += "
          "heading_step; f7A += f74 - f78/f7A = THE FOLLOWER STATE chasing the "
          "aim at the record-bounded rate, f72/f74 = the applied step")

    # E. the limit source provenance
    e1 = insns(ACC, 0x80031F70, 0x80031F94)
    check(has(e1, "sll $v0, $v0, 2", "%lo(D_80096E40)", "lw $a0, 0x0($at)",
              "sw $a0, 0x60($s0)"), "E",
          "the attract spawn path: D_80096E40[class<<2] -> sw +0x60 @80031F90")
    e2 = insns(ACC, 0x800322B0, 0x800322D4)
    check(has(e2, "lh $v0, 0x2($s1)", "sll $v0, $v0, 2", "%lo(D_80096E40)",
              "lw $v1, 0x0($at)", "sw $v1, 0x60($s0)"), "E",
          "the desc spawn path func_8003229C: D_80096E40[lh req+2 << 2] -> sw "
          "+0x60 @800322D0")
    e3 = insns(ACC, 0x800322D4, 0x8003231C)
    check(has(e3, "lhu $a0, 0x0($v1)", "sh $a0, 0x0($s0)",
              "addiu $v0, $zero, -0x1", "sh $v0, 0x28($s0)",
              "lhu $a0, 0xA($v1)", "sh $a0, 0x2C($s0)",
              "ori $v0, $zero, 0x1", "sh $v0, 0x32($s0)",
              "sh $zero, 0x68($s0)", "sh $zero, 0x26($s0)"), "E",
          "the desc spawn fields: class = lhu rec+0 -> +0x0, f28 = -1, f2C = lhu "
          "rec+0xA, f32 = 1, f68 = 0, f26 = 0")

    # F. the class/desc/limit table
    rows = data_rows(DATA)
    dtxt = DATA.read_text(errors="replace")
    tick13 = rows.get(0x8009740C + 0x13 * 4)
    tick14 = rows.get(0x8009740C + 0x14 * 4)
    tick1c = rows.get(0x8009740C + 0x1c * 4)
    check(tick13 == (".word", "func_8003B2D4") and tick14 == (".word", "func_8003B574")
          and tick1c == (".word", "func_80038018"), "F",
          "the tick table D_8009740C: [0x13] = func_8003B2D4, [0x14] = "
          "func_8003B574, [0x1c] = func_80038018")
    i = dtxt.find("dlabel D_80096E40")
    j = dtxt.find("enddlabel D_80096E40")
    ent = {}
    for line in dtxt[i:j].splitlines():
        m = re.match(r"\s*/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*\.word\s+(\S+)", line)
        if m:
            ent[(int(m.group(1), 16) - 0x80096E40) // 4] = m.group(2)
    check(ent.get(0x13) == "D_80096084" and ent.get(0x14) == "D_80096138"
          and ent.get(0x1c) == "D_8009467C", "F",
          "the master-record table D_80096E40: class 0x13 -> D_80096084, 0x14 -> "
          "D_80096138, 0x1c -> the default desc D_8009467C")
    b6084 = dlabel_base(dtxt, "D_80096084")
    b6138 = dlabel_base(dtxt, "D_80096138")
    check(b6084 == 0x80096084 and b6138 == 0x80096138, "F",
          "the desc bases: D_80096084 @80096084, D_80096138 @80096138")
    check(rows.get(0x80096084 + 0xA8) == (".word", "0x00C800C8")
          and rows.get(0x80096138 + 0xA8) == (".word", "0x00C800C8"), "F",
          "the class-0x13/0x14 limits: +0xA8/+0xAA = 0x00C8/0x00C8 each (+-200 "
          "per tick)")
    check(rows.get(0x8009467C + 0xA8) == (".word", "0x001E001E"), "F",
          "the class-0x1c limits: the default desc's +0xA8 read lands at "
          "0x80094724 = 0x001E001E (+-30 per tick)")

    # G. the tick wiring
    g1 = insns(BA8, 0x8003B2D4, 0x8003B34C)
    check(has(g1, "lw $s2, 0x60($s1)", "lhu $v0, 0x6C($s1)", "addiu $v0, $v0, -0x1",
              "sh $v0, 0x6C($s1)", "sll $v0, $v0, 16", "bltz $v0, func_8003B4DC",
              "jal func_800341D8", "jal func_8003B4F8", "jal func_80034410"), "G",
          "the slot-0x13 tick func_8003B2D4: the record +0x60 load, the f6C life "
          "countdown, then the chain func_800341D8 -> func_8003B4F8 -> func_80034410")
    g2 = insns(BA8, 0x8003B4F8, 0x8003B574)
    check(has(g2, "lhu $v0, 0x6E($a0)", "addiu $v0, $v0, -0x1", "sh $v0, 0x6E($a0)",
              "sll $v0, $v0, 16", "bgez $v0, func_8003B564",
              "lh $v0, 0x26($a0)", "bnez $v0, func_8003B55C",
              "%lo(D_801788CC)", "sw $v0, 0x48($a0)", "%lo(D_801788D0)",
              "sw $v0, 0x4C($a0)", "%lo(D_801788D4)", "sw $v0, 0x50($a0)",
              "jal func_80034228"), "G",
          "func_8003B4F8 (slot-0x13's sub-arm): the f6E interval countdown; on "
          "expiry the +0x26-gated ANCHOR TARGET store D_801788CC/D0/D4 -> "
          "+0x48/+0x4C/+0x50 then jal func_80034228 @8003B55C")
    g3 = insns(BA8, 0x8003B574, 0x8003B620)
    check(has(g3, "jal func_8003B740", "jal func_800341D8", "jal func_80034410",
              "%lo(D_801788CC)", "sw $v0, 0x48($s0)"), "G",
          "the slot-0x14 tick func_8003B574: the +0x26-gated anchor store inline, "
          "then the chain func_800341D8 -> func_8003B740 -> func_80034410")
    g4 = insns(BA8, 0x8003B740, 0x8003B780)
    check(has(g4, "lhu $v0, 0x6E($a0)", "addiu $v0, $v0, -0x1",
              "bgez $v0, func_8003B76C", "jal func_80034228",
              "sh $zero, 0x6E($a0)"), "G",
          "func_8003B740 (slot-0x14's sub-arm): the f6E countdown; on expiry jal "
          "func_80034228 @8003B764 with the sh zero reload in the delay")
    g5 = insns(BA8, 0x800380A0, 0x800381C8)
    check(has(g5, "jal func_80038158", "bnez $v0, func_800381A8",
              "jal func_800341D8", "jal func_80034228", "jal func_80034410",
              "jal func_80038410", "jal func_800381E0"), "G",
          "the slot-0x1c chain: tick func_80038018 -> jal func_80038158 @800380A4 "
          "-> bnez -> func_800381A8 (the 5-jal chain incl. jal func_80034228 "
          "@800381B0)")

    # H. the applier
    h1 = insns(ACC, 0x80034410, 0x800344C4)
    check(has(h1, "lh $a0, 0x78($s1)", "lh $s0, 0x36($s1)", "jal func_80031594",
              "sw $s0, 0x3C($s1)", "lh $a0, 0x7A($s1)", "sw $v0, 0x40($s1)",
              "sw $v1, 0x38($s1)"), "H",
          "func_80034410 = THE VELOCITY INTEGRATOR: (f78, f7A) x speed(+0x36) "
          "through func_80031594 -> the 2-scaled components -> +0x3C/+0x40/+0x38")
    h2 = insns(BA8, 0x8003B348, 0x8003B394)
    check(has(h2, "lw $v0, 0x4($s1)", "lw $v1, 0x8($s1)", "lw $a1, 0xC($s1)",
              "addu $v0, $a2, $v0", "sw $v0, 0x4($s1)",
              "addu $a1, $t0, $a1", "sw $a1, 0xC($s1)",
              "sra $a2, $a2, 16", "lh $v0, 0x26($s1)", "bnez $v0, func_8003B36C"), "H",
          "the slot-0x13 tick integrates position +0x4/+0x8/+0xC += (+0x38/+0x3C/"
          "+0x40) with the +0x26 sra-16 mode - THE TURN -> MOVE LOOP CLOSED")

    # I. the lifecycle
    i1 = insns(ACC, 0x80032510, 0x8003254C)
    check(has(i1, "lh $v0, 0x0($a0)", "beqz $v0, func_80032538",
              "ori $v0, $zero, 0x64", "addiu $a0, $a0, 0xAC",
              "sltu $v0, $a0, $a1", "bnez $v0, func_80032510",
              "sh $v0, 0xA8($a0)", "addiu $v0, $zero, -0x1", "sh $v0, 0x30($a0)",
              "addu $v0, $a0, $zero"), "I",
          "the allocator func_80032510: the 0xAC-stride walk while lh +0 != 0; "
          "claim = sh 0x64 -> fA8 + sh -1 -> f30; exhausted -> v0 = 0. THE "
          "PASS-155 ERRATUM: the doc's fA8 = 0, the code seeds 100")
    i2 = insns(ACC, 0x8003379C, 0x800337E4)
    check(has(i2, "sw $zero, 0x34($s0)", "sw $zero, 0x38($s0)",
              "sw $zero, 0x3C($s0)", "sw $zero, 0x40($s0)",
              "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)",
              "jal func_800337E4", "sh $zero, 0x76($s0)", "jal func_800338E8"), "I",
          "the 0x60-band per-tick reset func_8003379C: the velocity words "
          "+0x34..+0x40 and f72/f74/f76 zeroed, then the 337E4 -> 338E8 chain")

    # J. the dead arm
    ba8_txt = BA8.read_text(errors="replace")
    refs = [m for m in re.findall(r"func_80034E4C", ba8_txt)]
    glabel_ext = len(re.findall(r"(?:glabel|endlabel|nonmatching)\s+func_80034E4C", ba8_txt))
    check(len(refs) - glabel_ext <= 1, "J",
          "func_80034E4C has ZERO external references in g3org_jp (the only hit "
          "is its own carve bookkeeping)")
    j1 = insns(BA8, 0x80034E4C, 0x80034EE0)
    check(has(j1, "bnez $v1, func_80034E94", "j func_80034E4C",
              "beqz $v1, func_80034ED8", "bgez $v1, func_80034ED8",
              "jal func_80034228"), "J",
          "the DEAD FOURTH ARM: the internal chain func_80034E4C -> (bnez) "
          "func_80034E94 -> (beqz/bgez) func_80034ED8 -> jal func_80034228 "
          "@80034ED8 - statically unreached from the tick walk")
    j2 = insns(BA8, 0x80034EF0, 0x80034F24)
    check(has(j2, "jal func_80034028", "addiu $v1, $zero, -0x1",
              "bne $v0, $v1, func_80034F20", "jal func_800339A4",
              "sll $v0, $v0, 16", "bltz $v0, func_80034F5C",
              "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)",
              "jal func_800353EC"), "J",
          "the dead arm's tail: the -1 sentinel test, jal func_800339A4; the s16 "
          ">= 0 case zeroes f72/f74 @80034F18/F1C then jal func_800353EC")

    # K. the EU twins
    k1 = insns(AF2C, 0x80033E48, 0x80033E88)
    check(has(k1, "lh $v0, 0x26($s0)", "bnez $v0, func_80033E88",
              "lw $v0, 0x48($s0)", "lw $a1, 0x4($s0)",
              "j func_80033ED8"), "K",
          "the EU band func_80033E48 (= func_80034228 - 0x3E0): the same +0x26 "
          "gate and word arm, tail j func_80033ED8 (= func_800342B8 - 0x3E0)")
    k2 = insns(AF2C, 0x80033F10, 0x8003402C)
    check(has(k2, "lhu $a1, 0x72($s0)", "lhu $t1, 0x74($s0)",
              "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)",
              "lhu $a0, 0x72($s0)", "sh $v0, 0x78($s0)", "sh $a0, 0x72($s0)",
              "sh $a1, 0x74($s0)"), "K",
          "the EU diff+integrator block (0x80033F10..0x8003401C): the same f72/"
          "f74 zeroing and the same double integration")
    k3 = insns(E47C8, 0x80034AF8, 0x80034B48)
    check(has(k3, "jal func_80033E48", "jal func_80033DF8", "jal func_80034030",
              "jal func_80033C48", "jal func_800335C4",
              "sh $zero, 0x72($s0)", "sh $zero, 0x74($s0)",
              "jal func_8003500C"), "K",
          "the EU arm 0x80034AF8 (= func_80034ED8 - 0x3E0): the same 4-jal shape "
          "with jal func_80033E48 (the band twin) and the identical zero tail at "
          "0x80034B38/B3C; every EU jal target = its JP counterpart - 0x3E0")

    # L. the writer census
    pat78 = re.compile(r"sh\s+\$\w+, 0x78\(\$(?:s0|a0)\)")
    pat7A = re.compile(r"sh\s+\$\w+, 0x7A\(\$(?:s0|a0)\)")
    acc_txt = ACC.read_text(errors="replace")
    sites78 = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(acc_txt)
                         for m2 in [pat78.search(m.group(4))] if m2))
    sites7A = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(acc_txt)
                         for m2 in [pat7A.search(m.group(4))] if m2))
    ba8_sites78 = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(ba8_txt)
                             for m2 in [pat78.search(m.group(4))] if m2))
    ba8_sites7A = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(ba8_txt)
                             for m2 in [pat7A.search(m.group(4))] if m2))
    check(sites78 == [0x800338D0, 0x800343E8] and sites7A == [0x800338D4, 0x800343F4],
          "L",
          "the f78/f7A writer census in func_80031ACC.s: exactly the 0x60-band "
          "direct copy {800338D0/D4} and the band's rate-limited pair {800343E8/"
          "800343F4}")
    check(ba8_sites78 == [0x80036864, 0x8003699C, 0x80036AB8, 0x80036BF0,
                          0x80036CA4, 0x80036CB8, 0x80036E10, 0x8003706C]
          and ba8_sites7A == [0x80036870, 0x800369A8, 0x80036AC4, 0x80036C0C,
                              0x80036CAC, 0x80036CC4, 0x80036E20, 0x8003708C], "L",
          "the direct-copy family in func_80034BA8.s: eight more f78/f7A store "
          "pairs {80036864/70, 8003699C/A8, 80036AB8/C4, 80036BF0/C0C, "
          "80036CA4/CAC, 80036CB8/CC4, 80036E10/E20, 8003706C/708C} - the band "
          "stays the ONLY rate-limited writer")
    pat72 = re.compile(r"sh\s+\$\w+, 0x72\(\$(?:s0|a0)\)")
    pat74 = re.compile(r"sh\s+\$\w+, 0x74\(\$(?:s0|a0)\)")
    sites72 = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(acc_txt)
                         for m2 in [pat72.search(m.group(4))] if m2))
    sites74 = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(acc_txt)
                         for m2 in [pat74.search(m.group(4))] if m2))
    b72 = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(ba8_txt)
                     for m2 in [pat72.search(m.group(4))] if m2))
    b74 = sorted(set(int(m.group(2), 16) for m in INSN_RE.finditer(ba8_txt)
                     for m2 in [pat74.search(m.group(4))] if m2))
    check(sites72 == [0x800337BC, 0x8003431C, 0x800343F8]
          and sites74 == [0x800337C0, 0x80034334, 0x800343FC]
          and b72 == [0x80034F18, 0x80036894, 0x800369CC, 0x80036AEC,
                      0x80036BFC, 0x80036D5C, 0x80036E8C]
          and b74 == [0x80034F1C, 0x80036898, 0x800369D0, 0x80036AF0,
                      0x80036C00, 0x80036D60, 0x80036E90], "L",
          "the f72/f74 writer census: JP = the reset {800337BC/C0}, the sign-"
          "cancellation {8003431C/34334}, the integration {800343F8/343FC}, the "
          "dead-arm zero {80034F18/F1C}, and the six STATE-CLONE clears "
          "{80036894/98, 800369CC/D0, 80036AEC/F0, 80036BFC/00, 80036D5C/60, "
          "80036E8C/90} - the clone quartets copy the aim f78/f7A and start the "
          "fresh object's accumulators at zero")

    print()
    if failures:
        print(f"FAILURES: {len(failures)}")
        for f in failures:
            print("  -", f)
        return 1
    print(f"ALL {fact_no[0]} FACTS VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
