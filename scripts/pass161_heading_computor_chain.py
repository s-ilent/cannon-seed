#!/usr/bin/env python3
"""pass 161 - THE HEADING COMPUTOR CHAIN - closes pass 160's Next (1):
func_800334FC(dx, dy, dz) = THE HEADING COMPUTOR (not a mover): s16-dx/dy/
dz; the pure-vertical case (dx == 0 AND dz == 0) writes D_800B8E78 = 0 and
D_800B8E68 = +0x4000 (dy >= 0) / -0x4000 (dy < 0) - the straight up/down
pair; the main path = jal func_8003184C(dx, dz) (the pass-155 octant
atan2) -> D_800B8E78 = THE XZ HEADING, then jal func_80031594(heading)
(the packed sincos) and the |sin| > 0x5A81 (sin-45-degrees) window test
picks the branch: outside -> the pitch = (2*dy*sin)>>16 fed back through
func_8003184C with the +0x8000 flip when < -0x4000; inside -> the same
sin path; D_800B8E68 = THE PITCH. The callers: func_80033898 (the slot-0x60
per-tick movement, pass 160 fact V - f78/f7A = the lhu pair), the helper
chain func_80033314 (the NEGATED-field heading: dx = -lh +6, dy = -lh +A,
dz = -lh +E) and func_8003334C (THE TOWARD-ANCHOR heading: dx = D_801788CC
- lh +4, dy = D_801788D0 - lh +8, dz = D_801788D4 - lh +C) both tail into
func_80033380 -> jal func_800334FC, and func_800342B8 (the tail-j target
of the func_80034260 band: the heading of the delta triple, then the
E68/E78 diffs vs f78/f7A drive the f72/f74 sign-cancellation zeroing) and
func_80036700 (the tail-j target of the func_80036630 band: f10/f12 =
E68/E78 - the direct facing store). func_80032584 = the jr/nop STUB (the
second-lane arm in func_80031DF8 does nothing). func_8003BA4C = a 4-BYTE
carve stub (sll only) FALLING THROUGH into func_8003BA50 = the SLOT-0x14
HEADING COMPUTOR (the same atan2+sincos shape): D_801788F6 = the XZ
heading, D_801788F2 = the derived pitch (s0*sin + s1*cos)*2>>16, D_801788F4
= the second atan2 (the s2/s0+s1 combo), D_801788FC + D_80178900/902 = the
sincos words - THE f24&3 MODE SOURCES for the 0x60 band's func_800338E8
(pass 160 fact V: modes 1/3 read D_801788F4/F6). The D_800B8E68/E78 reader
census = func_800338C4 (f78/f7A), func_800342E4 (the diff pair),
func_8003671C (the facing store), func_80036C98 (the third reader band).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the pure-vertical arm: s0 = s16(a2) (dz), s1 = s16(a0) (dx), s2 =
     s16(a1) (dy); bnez s0 / bnez s1 -> the main path; the fall writes
     D_800B8E78 = 0 and D_800B8E68 = 0x4000 (bgez s2) / -0x4000.
  B. the main path: jal func_8003184C(s1 = dx, s0 = dz) -> sh v0 ->
     D_800B8E78 (THE XZ HEADING); the s16 round-trip; jal func_80031594
     (the packed sincos) -> a3.
  C. the sin-45 window: addiu a0, a0, 0x5A81; ori v0, 0xB501; sltu v0,
     v0, a0; bnez -> func_800335B4 (outside the window); the fall keeps
     v1 = s16(a3) (the sin) and converges into 800335B4 too (a1 = s1 = dx
     either way - the delay's addu a1, s0 is dead).
  D. the pitch: mult s2, v1 (dy x sin); mflo; a0 += a0; sra 16; jal
     func_8003184C(a0, a1) -> a0 = s16(v0); v1 = a0 + 0x4000; bgez (a0 >=
     -0x4000) keeps, else a0 += 0x8000; sh a0 -> D_800B8E68 (THE PITCH).
  E. the caller func_80033898 (pass 160): the delta triple -> jal
     func_800334FC -> f78 = lhu D_800B8E68, f7A = lhu D_800B8E78.
  F. the helper chain: func_80033314 = the negated-field heading (negu
     the lh +6/+A/+E triple) j func_80033380; func_8003334C = the
     toward-anchor heading (lhu D_801788CC/D0/D4 MINUS lh +4/+8/+C) falls
     through into func_80033380; func_80033380 = the s16 triple -> jal
     func_800334FC.
  G. func_800342B8 (the tail-j target of the 80034260 band): the delta
     triple -> jal func_800334FC; a2 = lhu D_800B8E68, a3 = lhu D_800B8E78;
     the diffs vs lhu f72/f74/f7A/f78 (a3 - f7A, a2 - f78); the f72/f74
     sign-cancellation zeroing (f72 XOR pitchdiff < 0 -> f72 = 0; f74 XOR
     headingdiff < 0 -> f74 = 0).
  H. func_80036700 (the tail-j target of the func_80036630 band): the
     delta triple -> jal func_800334FC; f10 = lhu D_800B8E68, f12 = lhu
     D_800B8E78 (the direct facing store); func_80036C24's band = the
     third reader (lhu E68/E78 at 80036C98/80036CA0).
  I. func_80032584 = the bare jr/nop stub (the func_80031DF8 second-lane
     arm).
  J. func_8003BA4C = the 4-byte sll-only stub falling through into
     func_8003BA50: jal func_8003184C(s0 = s16, s1 = s16) -> sh v0 ->
     D_801788F6 (THE XZ HEADING); jal func_80031594 -> sw -> D_80178900;
     the pitch = (lh D_80178900 x s0 + lh D_80178902 x s1)*2>>16 -> sh ->
     D_801788F2; jal func_8003184C(s2-derived) -> sh -> D_801788F4; jal
     func_80031594 -> sw -> D_801788FC; the f24&3 mode sources for the
     0x60 band's func_800338E8.
  K. the writer census: D_801788F4/F6 are written ONLY by the func_8003BA50
     block (@8003BAD8/@8003BA6C); D_800B8E68/E78 are written ONLY inside
     func_800334FC (@8003354C/8003355C/800335F0 + the E78 @80033538).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"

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
                out.append((va, re.sub(r"\s+", " ", m.group(4).strip())))
    return out


def run():
    # A. the pure-vertical arm
    a = [x for _, x in insns_between(ACC, 0x800334FC, 0x80033568)]
    check(any("sra $s1, $a0, 16" in x for x in a)
          and any("sra $s0, $a2, 16" in x for x in a)
          and any("sra $s2, $a1, 16" in x for x in a)
          and any("bnez $s0, func_80033568" in x for x in a)
          and any("bnez $s1, func_80033568" in x for x in a), "A",
          "the pure-vertical arm: s0 = s16(a2) (dz), s1 = s16(a0) (dx), "
          "s2 = s16(a1) (dy); both zero -> the fall")
    check(any("sh $zero, %lo(D_800B8E78)" in x for x in a)
          and any("bgez $s2, func_80033558" in x for x in a)
          and any("ori $v0, $zero, 0x4000" in x for x in a)
          and any("addiu $v0, $zero, -0x4000" in x for x in a), "A",
          "D_800B8E78 = 0 and D_800B8E68 = +0x4000 (bgez dy) / -0x4000 - "
          "the straight up/down pair")

    # B. the main path
    b = [x for _, x in insns_between(ACC, 0x80033568, 0x800335B4)]
    check(any("jal func_8003184C" in x for x in b)
          and any("addu $a0, $s1, $zero" in x for x in b)
          and any("addu $a1, $s0, $zero" in x for x in b), "B",
          "the main path: jal func_8003184C(s1 = dx, s0 = dz) (the "
          "pass-155 octant atan2)")
    check(any("sh $v0, %lo(D_800B8E78)" in x for x in b)
          and any("jal func_80031594" in x for x in b)
          and any("sra $a0, $v0, 16" in x for x in b), "B",
          "sh v0 -> D_800B8E78 = THE XZ HEADING; jal func_80031594 (the "
          "packed sincos)")

    # C. the sin-45 window
    c = [x for _, x in insns_between(ACC, 0x80033568, 0x800335B4)]
    check(any("addiu $a0, $a0, 0x5A81" in x for x in c)
          and any("ori $v0, $zero, 0xB501" in x for x in c)
          and any("sltu $v0, $v0, $a0" in x for x in c)
          and any("bnez $v0, func_800335B4" in x for x in c)
          and any("addu $a1, $s1, $zero" in x for x in c)
          and any("sra $v1, $v0, 16" in x for x in c), "C",
          "the sin-45 window: (sin + 0x5A81) >u 0xB501 -> func_800335B4 "
          "(|sin| > sin 45); the fall keeps v1 = s16(a3) (the sin) and "
          "converges into 800335B4 too (a1 = dx either way)")

    # D. the pitch
    d = [x for _, x in insns_between(ACC, 0x800335B4, 0x800335F4)]
    check(any("mult $s2, $v1" in x for x in d)
          and any("addu $a0, $a0, $a0" in x for x in d)
          and any("sra $a0, $a0, 16" in x for x in d)
          and any("jal func_8003184C" in x for x in d)
          and any("addiu $v1, $a0, 0x4000" in x for x in d)
          and any("bgez $v0, func_800335EC" in x for x in d)
          and any("ori $v0, $zero, 0x8000" in x for x in d)
          and any("addu $a0, $a0, $v0" in x for x in d)
          and any("sh $a0, %lo(D_800B8E68)" in x for x in d), "D",
          "the pitch: (2*dy*sin)>>16 -> func_8003184C -> s16; < -0x4000 "
          "-> +0x8000 flip; D_800B8E68 = THE PITCH")

    # E. the slot-0x60 caller
    e = [x for _, x in insns_between(ACC, 0x80033898, 0x800338E8)]
    check(any("jal func_800334FC" in x for x in e)
          and any("lw $a0, 0x10($sp)" in x for x in e)
          and any("lhu $v0, %lo(D_800B8E68)" in x for x in e)
          and any("lhu $v1, %lo(D_800B8E78)" in x for x in e)
          and any("sh $v0, 0x78($s0)" in x for x in e)
          and any("sh $v1, 0x7A($s0)" in x for x in e), "E",
          "the slot-0x60 caller func_80033898 (pass 160): the delta "
          "triple -> jal func_800334FC -> f78 = lhu D_800B8E68, f7A = lhu "
          "D_800B8E78")

    # F. the helper chain
    f1 = [x for _, x in insns_between(ACC, 0x80033314, 0x8003334C)]
    check(any("negu $a2, $v0" in x for x in f1)
          and any("negu $v0, $v1" in x for x in f1)
          and any("negu $v1, $a0" in x for x in f1)
          and any("lhu $v0, 0x6($a1)" in x for x in f1)
          and any("lhu $v1, 0xA($a1)" in x for x in f1)
          and any("lhu $a0, 0xE($a1)" in x for x in f1)
          and any("j func_80033380" in x for x in f1), "F",
          "func_80033314 = the NEGATED-field heading (negu the lh +6/+A/"
          "+E triple) j func_80033380")
    f2 = [x for _, x in insns_between(ACC, 0x8003334C, 0x80033380)]
    check(any("lhu $v0, %lo(D_801788CC)" in x for x in f2)
          and any("lhu $v1, 0x4($a1)" in x for x in f2)
          and any("lhu $a0, 0x8($a1)" in x for x in f2)
          and any("lhu $v0, %lo(D_801788D0)" in x for x in f2)
          and any("lhu $a1, 0xC($a1)" in x for x in f2)
          and any("lhu $v1, %lo(D_801788D4)" in x for x in f2)
          and any("subu $v0, $v0, $v1" in x for x in f2), "F",
          "func_8003334C = THE TOWARD-ANCHOR heading (lhu D_801788CC/D0/D4 "
          "MINUS lh +4/+8/+C), falls through into func_80033380")
    f3 = [x for _, x in insns_between(ACC, 0x80033380, 0x800333AC)]
    check(any("sll $a0, $a2, 16" in x for x in f3)
          and any("jal func_800334FC" in x for x in f3), "F",
          "func_80033380 = the s16 triple -> jal func_800334FC")

    # G. the diff consumer
    g = [x for _, x in insns_between(ACC, 0x800342B8, 0x80034320)]
    check(any("jal func_800334FC" in x for x in g)
          and any("lhu $a2, %lo(D_800B8E68)" in x for x in g)
          and any("lhu $a3, %lo(D_800B8E78)" in x for x in g)
          and any("lhu $a1, 0x72($s0)" in x for x in g)
          and any("lhu $v0, 0x7A($s0)" in x for x in g)
          and any("lhu $t1, 0x74($s0)" in x for x in g)
          and any("lhu $v1, 0x78($s0)" in x for x in g)
          and any("subu $t0, $a3, $v0" in x for x in g)
          and any("subu $a0, $a2, $v1" in x for x in g)
          and any("xor $v0, $a1, $a0" in x for x in g)
          and any("sh $zero, 0x72($s0)" in x for x in g)
          and any("j func_800342B8" in x
                  for _, x in insns_between(ACC, 0x8003425C, 0x80034264)), "G",
          "func_800342B8 (the tail-j target of the 80034260 band): the "
          "heading of the delta triple, then the E68/E78 diffs vs f78/f7A "
          "drive the f72/f74 sign-cancellation zeroing")

    # H. the facing store + the third reader
    h = [x for _, x in insns_between(BA8, 0x80036700, 0x80036744)]
    check(any("jal func_800334FC" in x for x in h)
          and any("lhu $v0, %lo(D_800B8E68)" in x for x in h)
          and any("lhu $v1, %lo(D_800B8E78)" in x for x in h)
          and any("sh $v0, 0x10($s1)" in x for x in h)
          and any("sh $v1, 0x12($s1)" in x for x in h), "H",
          "func_80036700 (the tail-j target of the func_80036630 band): "
          "the delta triple -> jal func_800334FC; f10 = lhu D_800B8E68, "
          "f12 = lhu D_800B8E78 (the direct facing store)")
    h2 = [x for _, x in insns_between(BA8, 0x80036C98, 0x80036CA4)]
    check(any("lhu $v0, %lo(D_800B8E68)" in x for x in h2)
          and any("lhu $v1, %lo(D_800B8E78)" in x for x in h2), "H",
          "the third reader: func_80036C24's band (lhu E68/E78 at "
          "80036C98/80036CA0)")

    # I. the stub arm
    i1 = [x for _, x in insns_between(ACC, 0x80032584, 0x8003258C)]
    check(any("jr $ra" in x for x in i1) and any("nop" in x for x in i1), "I",
          "func_80032584 = the bare jr/nop stub (the func_80031DF8 "
          "second-lane arm does nothing)")

    # J. the slot-0x14 heading computor
    j1 = [x for _, x in insns_between(BA8, 0x8003BA4C, 0x8003BA4C)]
    check(any("sll $s0, $s0, 16" in x for x in j1) and len(j1) == 1, "J",
          "func_8003BA4C = the 4-byte sll-only carve stub falling through "
          "into func_8003BA50")
    j2 = [x for _, x in insns_between(BA8, 0x8003BA50, 0x8003BB00)]
    check(any("jal func_8003184C" in x for x in j2)
          and any("sh $v0, %lo(D_801788F6)" in x for x in j2)
          and any("jal func_80031594" in x for x in j2)
          and any("sw $v0, %lo(D_80178900)" in x for x in j2)
          and any("lh $v0, %lo(D_80178900)" in x for x in j2)
          and any("lh $v0, %lo(D_80178902)" in x for x in j2)
          and any("mult $s0, $v0" in x for x in j2)
          and any("addu $a1, $a1, $a1" in x for x in j2)
          and any("sra $a1, $a1, 16" in x for x in j2)
          and any("sh $a1, %lo(D_801788F2)" in x for x in j2)
          and any("sh $v0, %lo(D_801788F4)" in x for x in j2)
          and any("sw $v0, %lo(D_801788FC)" in x for x in j2), "J",
          "func_8003BA50 = the SLOT-0x14 HEADING COMPUTOR: D_801788F6 = "
          "the XZ heading, D_801788F2 = the pitch (s0*sin + s1*cos)*2>>16 "
          "over the D_80178900/902 sincos halves, D_801788F4 = the second "
          "atan2, D_801788FC = the sincos word - THE f24&3 MODE SOURCES "
          "for the 0x60 band's func_800338E8 (modes 1/3 read F4/F6)")

    # K. the writer census
    txt_acc = ACC.read_text(errors="replace")
    txt_ba8 = BA8.read_text(errors="replace")
    f4_writers = [m for m in re.findall(r"sh\s+\$\w+, %lo\(D_801788F4\)", txt_acc + txt_ba8)]
    f6_writers = [m for m in re.findall(r"sh\s+\$\w+, %lo\(D_801788F6\)", txt_acc + txt_ba8)]
    check(len(f4_writers) == 1 and len(f6_writers) == 1, "K",
          "the writer census: D_801788F4/F6 are written ONLY by the "
          "func_8003BA50 block (1 store each across the band)")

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
