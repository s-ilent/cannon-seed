#!/usr/bin/env python3
"""pass 159 - THE RECORD CONSUMER - who walks the communication buffer
(the D_800B8F48 count / D_800B9200 cursor pool the three appender families
fill): func_8002EC80(out6c, out7c) = THE RECORD WALK, called from the main
loop at 0x800239C0 (func_80023100.s, right after the phase-clock writes):
s0 = D_80174014 (THE RECORD POOL BASE - the cursor's reset value), count =
lh D_800B8F48, a 0x18-stride walk; each record's type halfword (lhu +0) is
masked to the low NIBBLE and dispatched through jtbl_80020AF0 (15 entries:
low nibbles 0/1/3/4/5/7/0xE have render handlers, 2/6/8..D fall through
the skip); the handler's s16 return gates the consume step func_8002EDA4:
the FULL type halfword's bit 2 (type & 4) selects the OUTPUT BAND - types
4/5/0x24..0x27 (the family-2 records) advance the 0x7C-stride cursor s2
(D_8014D668) and count s4 (returned through a1), everything else (family
1 + 0xC + 0xE) advances the 0x6C-stride cursor s1 (D_80146A68) and count
s5 (returned through a0) - THE 0x2x TYPE MODIFIER'S SEMANTIC = the render-
band split, closing pass 157's Next (2); the reset func_8004194C (the
D_800B7FB4 gate) zeroes the count and re-points the cursor at the base;
func_8003C384 = the raw append helper (cursor += 0x18, count += 1); the
seven render handlers banked by shape: types 0/4 = the position shape
(lw +4/+8/+C minus the anchor globals D_801788CC/D_801788D0/D_801788D4 -
written by the slot-0x14 band at 8003B8F8/8003BBF4, zeroed at 80040E00),
types 1/5 = the field shape (lh +6/+A/+E), types 3/7 = the transform shape
(jal func_8003360C over the +6/+A/+E triple), type 0xE = the big s1-band
handler; the builders func_8002F160 (the 0x6C band) / func_8002F418 (the
0x7C band).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the reset: func_8004194C: lh D_800B7FB4 == 0 -> sh zero -> D_800B8F48
     (count = 0) AND cursor = D_80174014 (lui/addiu D_80174014 -> sw
     D_800B9200) - THE RECORD POOL BASE PINNED.
  B. func_8003C384: cursor += 0x18; count += 1 (the raw append tail).
  C. the walk head func_8002EC80: s1 = D_80146A68 (the 0x6C-band cursor),
     s2 = D_8014D668 (the 0x7C-band cursor), s0 = D_80174014 (the base),
     count = lh D_800B8F48, blez -> done, s6 = 0xE, s5 = s4 = s3 = 0.
  D. jtbl_80020AF0 (15 entries): [0] = 0x8002ED1C, [1] = 0x8002ED30,
     [2] = func_8002EDDC (the skip), [3] = 0x8002ED44, [4] = 0x8002ED58,
     [5] = 0x8002ED6C, [6] = the skip, [7] = 0x8002ED80, [8..0xD] = the
     skip, [E] = 0x8002ED94.
  E. the dispatch: lhu +0 (the type); andi 0xF; sltu s6(0xE) < masked ->
     the skip; jtbl[jr].
  F. THE SPLIT func_8002EDA4: the handler's return != 0 -> v0 = lh +0 (the
     FULL type); == 0xE -> the s1 advance; else (type & 4) == 0 -> the s1
     advance (s1 += 0x6C; s5 += 1), else s2 += 0x7C; s4 += 1 - THE 0x2x
     MODIFIER'S SEMANTIC = THE RENDER-BAND SPLIT.
  G. the loop tail func_8002EDDC: s3 += 1 vs lh D_800B8F48; the delay s0
     += 0x18 (the record stride).
  H. the outputs: sw s5 -> 0(a0) (the 0x6C-band count), sw s4 -> 0(a1)
     (the 0x7C-band count).
  I. the caller: 0x800239C0 = jal func_8002EC80 in func_80023100.s (the
     main loop, after the phase writes).
  J. the type-0 handler func_8002EE2C: out+0 = the type; lh +2 (the tag);
     lw +4/+8/+C MINUS the anchors D_801788CC/D_801788D0/D_801788D4; lh
     +0x10/+0x12/+0x14; jal func_8002F160(out, ...) (the 0x6C-band
     builder); the s16 return (sll 16 / sra 16).
  K. the type-1 handler func_8002EEB4: out+0 = the type; lh +2/+6/+A/+E
     and lh +0x10/+0x12/+0x14; jal func_8002F160.
  L. the type-3 handler func_8002EF18: lh +6/+A/+E -> stack {0x20/0x24/
     0x28}; jal func_8003360C(sp+20, sp+24, sp+28) (the transform); then
     out+0 = the type, lh +2, the +0x10/12/14 halfwords, lw 0x20/0x24 ->
     a2/a3; jal func_8002F160.
  M. the type-4 handler func_8002F2E8: the SAME position shape as type 0
     (the anchor subtractions) -> jal func_8002F418 (the 0x7C-band
     builder).
  N. the type-5 handler func_8002F350: the same field shape as type 1 ->
     jal func_8002F418.
  O. the type-7 handler func_8002F394: the same transform shape as type 3
     (func_8003360C over +6/+A/+E) -> jal func_8002F418.
  P. the type-0xE handler func_8002EFC0: the big s1-band handler (lw +4/
     +8/+C into stack vectors at sp+0x28/2C/30).
  Q. the anchor globals: D_801788CC/D0/D4 written at 8003B8F8 and
     8003BBF4 (the tick-slot-0x14 band), zeroed at 80040E00.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AF84 = ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s"
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
P100 = ROOT / "asm/g3org_jp/nonmatchings/func_80023100.s"
DATA2 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"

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


def run():
    # A. the reset
    a = [x for _, x, _ in insns_between(BA8, 0x8004194C, 0x80041978)]
    check(any("lw $v0, %lo(D_800B7FB4)" in x for x in a)
          and any("bnez $v0, func_80041978" in x for x in a), "A",
          "func_8004194C: the lh D_800B7FB4 gate (0 = the reset arm)")
    check(any("sh $zero, %lo(D_800B8F48)" in x for x in a)
          and any("lui $v0, %hi(D_80174014)" in x for x in a)
          and any("sw $v0, %lo(D_800B9200)" in x for x in a), "A",
          "the reset: count = 0 AND cursor = D_80174014 - THE RECORD POOL "
          "BASE PINNED")

    # B. the raw append
    b = [x for _, x, _ in insns_between(BA8, 0x8003C384, 0x8003C3B4)]
    check(any("lw $v0, %lo(D_800B9200)" in x for x in b)
          and any("addiu $v0, $v0, 0x18" in x for x in b)
          and any("sw $v0, %lo(D_800B9200)" in x for x in b)
          and any("lhu $v1, %lo(D_800B8F48)" in x for x in b)
          and any("sh $v1, %lo(D_800B8F48)" in x for x in b), "B",
          "func_8003C384 = the raw append helper: cursor += 0x18, count += 1")

    # C. the walk head
    c = [x for _, x, _ in insns_between(AF84, 0x8002EC80, 0x8002ECE8)]
    check(any("addiu $s1, $s1, %lo(D_80146A68)" in x for x in c)
          and any("addiu $s2, $s2, %lo(D_8014D668)" in x for x in c)
          and any("addiu $s0, $s0, %lo(D_80174014)" in x for x in c), "C",
          "func_8002EC80: s1 = D_80146A68 (the 0x6C-band cursor), s2 = "
          "D_8014D668 (the 0x7C-band cursor), s0 = D_80174014 (the record "
          "pool base)")
    check(any("lh $v0, %lo(D_800B8F48)" in x for x in c)
          and any("blez $v0, func_8002EDF4" in x for x in c)
          and any("ori $s6, $zero, 0xE" in x for x in c), "C",
          "count = lh D_800B8F48; blez -> done; s6 = 0xE")

    # D. the jtbl
    txt = text_of(DATA2)
    m = re.search(r"dlabel jtbl_80020AF0\n(.*?)enddlabel jtbl_80020AF0", txt, re.S)
    check(m is not None, "D", "jtbl_80020AF0 found in the data band")
    words = re.findall(r"\.word\s+(\S+)", m.group(1)) if m else []
    check(len(words) == 15, "D", "jtbl_80020AF0 = 15 entries")
    want = {0: "0x8002ED1C", 1: "0x8002ED30", 2: "func_8002EDDC",
            3: "0x8002ED44", 4: "0x8002ED58", 5: "0x8002ED6C",
            6: "func_8002EDDC", 7: "0x8002ED80", 0xE: "0x8002ED94"}
    ok = all(words[k] == v for k, v in want.items())
    skip = all(words[i] == "func_8002EDDC" for i in range(8, 14))
    check(ok and skip, "D",
          "the render map: low nibbles 0/1/3/4/5/7/0xE have handlers "
          "(0x8002ED1C/30/44/58/6C/80/94), 2/6/8..D = func_8002EDDC (the "
          "skip)")

    # E. the dispatch
    e = [x for _, x, _ in insns_between(AF84, 0x8002ECE8, 0x8002EDA4)]
    check(any("lhu $v0, 0x0($s0)" in x for x in e)
          and any("andi $v1, $v0, 0xF" in x for x in e)
          and any("sltu $v0, $s6, $v1" in x for x in e)
          and any("bnez $v0, func_8002EDDC" in x for x in e)
          and any("addiu $at, $at, %lo(jtbl_80020AF0)" in x for x in e)
          and any("jr $v0" in x for x in e), "E",
          "the dispatch: type = lhu +0; low nibble = type & 0xF; the sltu "
          "0xE guard; jr jtbl[nibble]")

    # F. the split
    f = [x for _, x, _ in insns_between(AF84, 0x8002EDA4, 0x8002EDD4)]
    check(any("beqz $v0, func_8002EDDC" in x for x in f)
          and any("lh $v0, 0x0($s0)" in x for x in f)
          and any("beq $v0, $s6, func_8002EDD4" in x for x in f)
          and any("andi $v0, $v1, 0x4" in x for x in f)
          and any("beqz $v0, func_8002EDD4" in x for x in f)
          and any("addiu $s2, $s2, 0x7C" in x for x in f)
          and any("addiu $s4, $s4, 0x1" in x for x in f), "F",
          "THE SPLIT: the handler return != 0; the FULL type == 0xE -> the "
          "s1 advance; else (type & 4) == 0 -> the s1 advance; else s2 += "
          "0x7C; s4 += 1 - THE 0x2x MODIFIER'S SEMANTIC = THE RENDER-BAND "
          "SPLIT")
    d4 = [x for _, x, _ in insns_between(AF84, 0x8002EDD4, 0x8002EDDC)]
    check(any("addiu $s1, $s1, 0x6C" in x for x in d4)
          and any("addiu $s5, $s5, 0x1" in x for x in d4), "F",
          "the s1 advance: s1 += 0x6C (the 0x6C-band stride); s5 += 1")

    # G. the loop tail
    g = [x for _, x, _ in insns_between(AF84, 0x8002EDDC, 0x8002EDF4)]
    check(any("lh $v0, %lo(D_800B8F48)" in x for x in g)
          and any("addiu $s3, $s3, 0x1" in x for x in g)
          and any("slt $v0, $s3, $v0" in x for x in g)
          and any("addiu $s0, $s0, 0x18" in x for x in g)
          and any("bnez $v0, func_8002ECE8" in x for x in g), "G",
          "the loop: s3 += 1 vs the count (re-read每iteration); the delay s0 "
          "+= 0x18 (the record stride)".replace("每iteration", " each iteration"))

    # H. the outputs
    h = [x for _, x, _ in insns_between(AF84, 0x8002EDF4, 0x8002EE2C)]
    check(any("sw $s5, 0x0($s7)" in x for x in h)
          and any("sw $s4, 0x0($fp)" in x for x in h), "H",
          "the outputs: a0 = s5 (the 0x6C-band count), a1 = s4 (the 0x7C-"
          "band count)")

    # I. the caller
    i = [x for _, x, _ in insns_between(P100, 0x800239B8, 0x800239C8)]
    check(any("jal func_8002EC80" in x for x in i), "I",
          "the caller: 0x800239C0 = jal func_8002EC80 in func_80023100.s "
          "(the main loop band, right after the phase-clock writes)")

    # J. the type-0 handler
    j = [x for _, x, _ in insns_between(AF84, 0x8002EE2C, 0x8002EEB4)]
    check(any("lhu $a1, 0x0($a0)" in x for x in j)
          and any("sh $a1, 0x0($t0)" in x for x in j)
          and any("lh $a1, 0x2($a0)" in x for x in j), "J",
          "the type-0 handler 8002EE2C: out+0 = the type; lh +2 (the tag)")
    check(any("lw $t2, 0x4($a0)" in x for x in j)
          and any("lw $t1, 0x8($a0)" in x for x in j)
          and any("lw $v0, 0xC($a0)" in x for x in j)
          and any("lw $a2, %lo(D_801788CC)" in x for x in j)
          and any("lw $a3, %lo(D_801788D0)" in x for x in j)
          and any("lw $v1, %lo(D_801788D4)" in x for x in j)
          and any("subu $a2, $t2, $a2" in x for x in j)
          and any("subu $a3, $t1, $a3" in x for x in j)
          and any("subu $v0, $v0, $v1" in x for x in j), "J",
          "the POSITION SHAPE: lw +4/+8/+C MINUS the anchors "
          "D_801788CC/D_801788D0/D_801788D4")
    check(any("lh $v0, 0x10($a0)" in x for x in j)
          and any("lh $v0, 0x12($a0)" in x for x in j)
          and any("lh $v0, 0x14($a0)" in x for x in j)
          and any("jal func_8002F160" in x for x in j)
          and any("sra $v0, $v0, 16" in x for x in j), "J",
          "the +0x10/12/14 halfwords; jal func_8002F160 (the 0x6C-band "
          "builder); the s16 return")

    # K. the type-1 handler
    k = [x for _, x, _ in insns_between(AF84, 0x8002EEB4, 0x8002EF18)]
    check(any("lh $a2, 0x6($a0)" in x for x in k)
          and any("lh $a3, 0xA($a0)" in x for x in k)
          and any("lh $v0, 0xE($a0)" in x for x in k)
          and any("jal func_8002F160" in x for x in k), "K",
          "the type-1 handler 8002EEB4 = the FIELD SHAPE (lh +6/+A/+E) -> "
          "the same 0x6C-band builder")

    # L. the type-3 handler
    l = [x for _, x, _ in insns_between(AF84, 0x8002EF18, 0x8002EFC0)]
    check(any("sw $v0, 0x20($sp)" in x for x in l)
          and any("sw $v1, 0x24($sp)" in x for x in l)
          and any("jal func_8003360C" in x for x in l)
          and any("lw $a2, 0x20($sp)" in x for x in l)
          and any("jal func_8002F160" in x for x in l), "L",
          "the type-3 handler 8002EF18 = the TRANSFORM SHAPE (jal "
          "func_8003360C over the +6/+A/+E triple) then the 0x6C-band "
          "builder")

    # M. the type-4 handler
    m = [x for _, x, _ in insns_between(AF84, 0x8002F2E8, 0x8002F350)]
    check(any("lw $t2, 0x4($a0)" in x for x in m)
          and any("subu $a2, $t2, $a2" in x for x in m)
          and any("jal func_8002F418" in x for x in m), "M",
          "the type-4 handler 8002F2E8 = the POSITION SHAPE -> jal "
          "func_8002F418 (the 0x7C-band builder)")

    # N. the type-5 handler
    n = [x for _, x, _ in insns_between(AF84, 0x8002F350, 0x8002F394)]
    check(any("lh $a2, 0x6($a0)" in x for x in n)
          and any("jal func_8002F418" in x for x in n), "N",
          "the type-5 handler 8002F350 = the FIELD SHAPE -> the 0x7C-band "
          "builder")

    # O. the type-7 handler
    o = [x for _, x, _ in insns_between(AF84, 0x8002F394, 0x8002F418)]
    check(any("lh $v0, 0x6($s0)" in x for x in o)
          and any("jal func_8003360C" in x for x in o)
          and any("jal func_8002F418" in x for x in o), "O",
          "the type-7 handler 8002F394 = the TRANSFORM SHAPE -> the "
          "0x7C-band builder")

    # P. the type-0xE handler
    p = [x for _, x, _ in insns_between(AF84, 0x8002EFC0, 0x8002F05C)]
    check(any("lw $v0, 0x4($s2)" in x for x in p)
          and any("lw $v1, 0x8($s2)" in x for x in p)
          and any("lw $a3, 0xC($s2)" in x for x in p)
          and any("sw $v0, 0x28($sp)" in x for x in p), "P",
          "the type-0xE handler 8002EFC0 = the big s1-band handler (lw +4/"
          "+8/+C into stack vectors)")

    # Q. the anchors
    q1 = [x for _, x, _ in insns_between(BA8, 0x8003B8F0, 0x8003B910)]
    check(any("sw $t0, %lo(D_801788CC)" in x for x in q1)
          and any("sw $t1, %lo(D_801788D0)" in x for x in q1)
          and any("sw $t2, %lo(D_801788D4)" in x for x in q1), "Q",
          "the anchor triple written at 8003B8F8 (the tick-slot-0x14 band)")
    q2 = [x for _, x, _ in insns_between(BA8, 0x8003BBEC, 0x8003BC10)]
    check(any("sw $v1, %lo(D_801788CC)" in x for x in q2)
          and any("sw $v0, %lo(D_801788D0)" in x for x in q2)
          and any("sw $v1, %lo(D_801788D4)" in x for x in q2), "Q",
          "the second anchor writer at 8003BBF4 (the same band)")
    q3 = [x for _, x, _ in insns_between(BA8, 0x80040DF8, 0x80040E10)]
    check(any("sw $zero, %lo(D_801788CC)" in x for x in q3), "Q",
          "the anchors zeroed at 80040E00")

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
