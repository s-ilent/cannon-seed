#!/usr/bin/env python3
"""pass 156 - THE CLASS-0x38 FRAGMENT FAMILY of g3org_jp (worklog fire 75
Next (1) = pass 155's Next (1)): the tick chain func_8003B020 (the f6C
countdown, the free arm) -> func_8003B054 (the f26 velocity normalize) ->
func_8003B078 (the position integration + the D_800B8E90-gated gravity
0xFFFEDE78 = -74120 + the clamp call) -> func_8003B170 (the arena bound
clamp: the D_800B8D70 Y floor, the Z band {0x322CF, 0x324C3}, the X band
{0xF47C, 0xF5A8}, the mode gates sltiu 2/3, the return flag + the f26 zero)
-> func_8003B0DC (the f84 one-tick keep-alive) -> func_8003B0F0 (the three
angle walks f10+=f4A / f12+=f4E / f14+=f52 into func_80031594, the f18/f1C/
f20 caches, the f26 render split func_80032BC0 type 0 vs func_80032C40
type 1) - and the two death/reclass sites func_8003B298 (clamp hit -> f0 =
0x31 + func_800379CC(obj, obj, 3) + func_8003793C) and func_8003AABC (the
parent+0xBA row index), the class-0x31 impact-flash tick func_8003793C
(the f1A += f1C accumulator, the f18 cap, f30 = f10 + ((acc >> 4) & 0xFFF),
the type-4 appender func_80032E24 / func_80032EA4), the effect init
func_80037A1C over the D_80097858 0x10-byte rows (f1A = -f1C), the FULL-POOL
walk func_80031C2C/func_80031C54 (124 slots, the per-class tick table
D_8009740C: 0x38 -> func_8003B020, 0x31 -> func_8003793C, 0x30 ->
func_800378F0, 7 -> func_80031CB8 no-op, default -> func_80031CB0 sh zero
0(a0)), the script-driven clamp-mode loader func_80031BE0 (the 8-byte rows
{u16 gate, u16 mode, u32 floor} at the D_800B8D88 cursor over D_800973D4,
gated by the phase counter D_800B90A0), the frame counter func_800323CC
(D_800B9440 = 5*n + 1), the initializer func_8003AF10 (f0 = 0x38, f30 =
lhu rec+0, f6C = lhu rec+2, the 0x500 spin via D_800B9440 & 0xC), the two
spawn walks func_8003AB28+func_8003AB94 (wave A, f84 = 0, f6C >>= 1, the
0xA-byte stream rows {key, countdown, speed, dA, dB} with dA >> 2 / dB >> 1,
the velocity = 2*transform_out*speed + parent terms, s6 = D_801788F8) and
func_8003AD90+func_8003ADE4 (wave B, f84 = 1, the parent 0x78/0x7A angles,
vel = 2*out*speed + parent_vel/2), the four op-call sites (0x80034FB4 /
0x8003892C wave A behind the func_80035E74 window test, 0x80037D10 /
0x80038824 wave B with the 0x30/0x31 parent reclasses), the appender
func_80032C60 (the 0x18-byte records at the D_800B9200 cursor, the 756 cap,
the f30 == 1 early-game 0x1C2-tag shape vs the model-key shape), and the
g3org_eu twin (func_8003AC40, the mode word D_800B96A4 = JP + 0x814, the
same gravity constant; g3_jp/g3_eu carry it at 0x8003DB94/0x8003D7FC).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE FULL-POOL WALK: func_80031C2C sets s0 = D_80178CC8, s2 = D_8009740C;
     func_80031C54 lh v0 = 0(s0), sll 2, addu s2, lw v0, jalr v0 (a0 = s0),
     s0 += 0xAC, then jal func_800323CC; loop while (s1+1) < 0x7C - the walk
     covers 124 objects of stride 0xAC (the popup walk reads only [0..3]).
  B. THE TICK TABLE D_8009740C indexed by the class byte (lh +0): slot 0x38
     = func_8003B020 (0x800974EC), slot 0x31 = func_8003793C (0x800974D0),
     slot 0x30 = func_800378F0 (0x800974CC), slot 7 = func_80031CB8,
     slot 1/2/3 = func_80031CC0/31CE0/31D00, slot 0 = func_80031CB0.
  C. THE DEFAULT TICK func_80031CB0 = jr ra with delay sh zero, 0(a0) - free
     cells are actively re-zeroed every walk; func_80031CB8 = a pure no-op
     (the popup-family class 7 keeps its own walk).
  D. THE TICK func_8003B020 (0x34): s0 = a0; v0 = lhu f6C; f6C = v0 - 1;
     sll 16 + bgez -> continue at func_8003B054; negative -> j func_8003B160
     (the epilogue) with delay sh zero, 0(s0) = THE FREE (f0 = 0 = the
     allocator's free marker).
  E. THE VELOCITY NORMALIZE func_8003B054 (0x24): a2/a3/t0 = lw f38/f3C/f40;
     lh f26; f26 != 0 -> branch to func_8003B078 with the RAW words; f26 == 0
     -> sra 16 all three (the integer part) then fall through.
  F. THE INTEGRATION func_8003B078: v0/v1/a0 = lw f4/f8/fC; a1 = lh
     D_800B8E90 (THE MODE WORD); f4 += a2 -> sw, f8 += a3 -> sw, fC += t0 ->
     sw (in the beqz delay); a1 == 0 -> j func_8003B0F0 (no gravity, no
     clamp); else v1 = 0xFFFEDE78 = -74120, v0 = lw f3C, a0 = s0, jal
     func_8003B170 with delay f3C = f3C - 74120 = THE GRAVITY (the Y
     velocity loses 74120 per tick while the mode word is nonzero).
  G. THE ARENA CLAMP func_8003B170: t0 = a0; a2/a3/t1 = lw f4/f8/fC; lh f26;
     f26 == 0 -> branch to func_8003B1C0 with a1 = 0 (positions RAW);
     f26 != 0 -> sra 16 all three (positions shifted to integers). NOTE the
     polarity is OPPOSITE to func_8003B054: f26 selects WHICH side is 16.16-
     packed - f26 == 0 = packed velocities/integer positions, f26 != 0 =
     integer velocities/packed positions.
  H. THE Y FLOOR func_8003B1C0: v1 = lw D_800B8D70; slt v0 = (t1 < v1); if
     set -> t1 = v1 (the floor) and a1 |= 1 (the hit flag).
  I. THE Z BAND (mode >= 2, func_8003B1E0/func_8003B214): lhu D_800B8E90;
     sltiu v0, 2; mode < 2 -> done (Y only). Else Z > 0x324C2 (205762) ->
     a3 = 0x324C3 (205763) + flag; else Z > 0x322CE (200398) -> skip (the
     free band); else (Z <= 200398) -> a3 = 0x322CF (200399) + flag. The Z
     free band = [200399, 205763].
  J. THE X BAND (mode >= 3, func_8003B230/func_8003B25C): sltiu v0, 3; mode
     < 3 -> done. Else X > 0xF5A7 (62887) -> a2 = 0xF5A8 (62888) + flag;
     else X > 0xF47B (62843) -> skip; else (X <= 62843) -> a2 = 0xF47C
     (62844) + flag. The X free band = [62844, 62888].
  K. THE CLAMP RETURN func_8003B270/func_8003B280: a1 != 0 -> store f26 = 0
     (sh zero 0x26) + f4 = a2 + f8 = t1 + fC = a3, return v0 = 1 (the delay
     ori v0, 1); a1 == 0 -> return v0 = 0 with the positions UNCHANGED.
     func_8003B290 = jr ra.
  L. THE KEEP-ALIVE func_8003B0DC (reached when the clamp returned 0): lh
     f84; f84 == 0 -> fall to func_8003B0F0; f84 != 0 -> f6C = 1 (THE ONE-
     TICK EXTENSION - wave-B objects with f84 = 1 never expire; the func_8003
     AAE8 band shows f84 being DECREMENTED elsewhere, so f84 = a count not a
     boolean).
  M. THE ANGLE WALK func_8003B0F0: a0 = lh f10, v0 = lh f4A; f10 = a0 + v0
     (sh in the jal delay); jal func_80031594; f18 = v0 (sw 0x18). f12 += f4E
     -> f1C = sincos; f14 += f52 -> f20 = sincos (sw 0x20 in the bnez delay
     of lh f26). f26 == 0 -> jal func_80032BC0(s0) = THE TYPE-0 APPENDER;
     f26 != 0 -> func_8003B158 jal func_80032C40(s0) = THE TYPE-1 APPENDER.
  N. THE TYPE THUNKS: func_80032BC0 = func_80032C60(obj, 0); func_80032C40 =
     func_80032C60(obj, 1); func_80032C00 = (obj, 3) (the popup type);
     func_80032C20 = (obj, 0x21); func_80032BE0 = (obj, 0x23).
  O. THE APPENDER func_80032C60: lh D_800B91D0 == 0 -> skip; lh D_800B8F48 >=
     0x2F4 (756) -> printf(D_80021578) overflow + skip; else the record at
     lw D_800B9200 (the cursor): f30 == 1 path (func_80032CA8, reached with
     v0 = the slti leftover = 1 AND the phase counter lhu D_800B90A0 < 0x21C0
     = 8640) = {type@0, 0x1C2@2, f4@4, f8@8, fC@C, f10@10, f12@12, f14@14};
     else func_80032D2C = {type@0, f30@2 (THE MODEL KEY), the same body};
     func_80032D94: D_800B8F48 = count+1, D_800B9200 = rec + 0x18 (the
     stride), rec+0x14 = f14, rec+0x16 = 4.
  P. THE CLAMP-HIT DEATH func_8003B298 (jal'd from func_8003B078 when the
     clamp returned nonzero): f0 = 0x31 (sh 0x0) = THE RECLASS; a0 = a1 = s0,
     a2 = 3 -> jal func_800379CC(obj, obj, 3) (the effect init, ROW 3); jal
     func_8003793C(s0) (one 0x31 tick immediately).
  Q. THE SECOND DEATH SITE func_8003AABC: func_800379CC(s3, s3, lh s5+0xBA)
     - the effect ROW INDEX comes from the parent's +0xBA halfword - then
     f0 = 0x31 + func_8003793C(s3).
  R. THE EFFECT INIT func_800379CC(obj, idx) -> func_80037A1C(obj, idx): row
     = D_80097858 + idx*4 (a1 << 4 = idx*16); f10 = h(row+0), f12 = h(+2),
     f14 = h(+4), f16 = h(+6), f18 = h(+8), f1E = 0, f28 = 0, f1C = h(+0xA),
     f1A = -f1C (the accumulator starts one tick negative).
  S. THE 0x31 TICK func_8003793C (table slot 0x31): f12 = lhu f1E + lhu f12;
     v1 = lhu f1A + lhu f1C -> sh f1A; the cap test (v1 & 0xFFFF) < lhu f18:
     fail -> func_800379B8 sh zero 0x0(a2) = FREE; pass -> v0 = (v1 << 16)
     >> 20 = (v1 >> 4) & 0xFFF; f30 = lhu f10 + v0 (sh 0x30); lh f26 != 0 ->
     jal func_80032EA4(obj) else jal func_80032E24(obj) = THE TYPE-4
     APPENDER (the func_80032EC4 family).
  T. THE EFFECT TABLE D_80097858 (0x10-byte rows): row 0 = {0x0335, 0x00C8,
     0x01FF, 0x0004, 0x0180, 0x0010}; row 1 = {0x0392, 0x00C8, ...}; row 2 =
     {0x034D, 0x00C8, ...}; ROW 3 (the clamp-hit flash, 0x80097888) =
     {0x0335, 0x0040, 0x01FF, 0x0004, 0x0180, 0x0010} = f10 = 821, f12 = 64,
     f14 = 511, f16 = 4, f18 = 384 (the cap), f1C = 16 (the rate): the f30
     counter walks 821 -> 845 over 25 ticks.
  U. THE MODE-WORD LOADER func_80031BE0: a1 = lw D_800B8D88 (the cursor);
     v0 = lhu D_800B90A0 (THE PHASE COUNTER); lhu v1 = 0(a1); sltu (counter
     < gate) -> skip (func_80031C24 jr ra); else cursor += 8 (sw), D_800B8E90
     = lhu cursor+2, D_800B8D70 = lw cursor+4 - the clamp mode and the Y
     floor are SCRIPT-DRIVEN. func_80031B28 = the cursor INIT: D_800B8D88 =
     D_800973D4 (v0 carried from func_80031B10's tail), D_800B8DC0 = 0,
     D_800B8D90 = 0.
  V. THE COMMAND LIST D_800973D4 as 8-byte rows {gate, mode, floor}: row 0 =
     {0x0000, 0x0000, 0x00000000}; row 1 = {0x13C7, 0x0001, 0}; row 2 =
     {0x189F, 0x0000, 0}; row 3 = {0x1E46, 0x0001, 0xFFFFFA00 = -1536} (THE
     FLOOR DROP); row 4 = {0x206C, 0x0000, 0}; row 5 = {0x231E, 0x0000, 0};
     row 6 = {0xFFFF, 0x0000, 0} (the terminal never-fire).
  W. THE PHASE COUNTER: D_800B90A0 is WRITTEN at 0x80023890 as v0 = a0 << 1
     (a game variable times two), gated by D_800B93C8 == 1 (func_80023100.s
     band); the appender reads it with the 0x21C0 cap.
  X. THE FRAME COUNTER func_800323CC: v1 = lh D_800B9440; v0 = 5*v1 + 1; sh
     -> D_800B9440 - stepped +5 per call, called once per walked slot by the
     full-pool walk AND once by the initializer (the & 0xC spin-axis select
     reads it: 4 phases of 4).
  Y. THE INITIALIZER func_8003AF10(parent, obj, rec) (0xE0): s0 = a1 (obj);
     f0 = 0x38 (ori + sh); f28 = 0; the copy block f26/f4/f8/fC (the parent
     words), f10/f12/f14 (halfs), f18/f1C/f20 (words); f30 = lhu rec+0; f48/
     f4C/f50 = 0; jal func_800323CC with delay sh v0 -> f6C (v0 = lhu rec+2 =
     THE COUNTDOWN SEED); v1 = lhu D_800B9440 & 0xC: == 4 -> f4A = 0x500, ==
     8 -> f52 = 0x500, else f4E = 0x500 (THE SPIN AXIS PICK).
  Z. THE SPAWN SETUP func_8003AB28 (wave A prologue): s3 = a0 (the parent);
     v0 = lw parent+0x60 (the parent's data block); v1 = lh v0+0xE; s2 =
     D_80178CC8; s6 = D_801788F8 (the global angle halfwords +0/+2); s5 =
     D_80097338[v1] (THE SCRIPT-STREAM BASE); fp = sp+0x1A; s7 = sp+0x1C;
     s4 = s5 + 8. func_8003AD90 = the wave-B prologue (s3/s5/s2/s4, no s6/
     fp/s7 - the B loop reads the parent's own 0x78/0x7A angles instead).
 AA. THE WAVE-A LOOP func_8003AB94: v0 = lh s5+0; bltz -> func_8003AD60 (the
     epilogue - the sign bit terminates); obj = func_800324BC(s2); beqz ->
     done; jal func_8003AF10(s3, obj, s5); f84 = 0; f6C = lhu f6C >> 1 (THE
     SEED HALVED); v0 = lhu s4-2 = rec+6, sll 16 sra 18 (sign-ext >> 2); a0
     = lh s6+0; a0 += that; jal func_80031594; v1 = lhu s4+0 = rec+8, sll 16
     sra 17 (>> 1); a0 = lh s6+2; a0 += that; jal func_80031594; s1 = R1,
     v0 = R2; jal func_800332C8(s1, v0, sp+0x18, fp) (the transform triple to
     the stack); s0 = sign-ext(lhu s4-4 = rec+4) = THE SPEED; a1 = out0*speed
     -> 2x; a2 = out1*speed -> 2x; a0 = out2*speed -> 2x (each mflo doubled);
     lh f26(s3) (the PARENT's f26): != 0 -> func_8003ACA0 stores f38/f3C/f40
     = the 2*out*speed triple, walks the parent's 0x78/0x7A through sincos +
     func_800332C8 with the parent+0x36 multiplier, adds 2*(out*parent36) to
     each velocity word; f26 == 0 -> add the parent's -0xC/-0xA/-0x8 halfwords
     sign-extended (<< 16) to a1/a2/a0 - THE PACKED INHERITED TERM; s4 += 0xA
     and s5 += 0xA per iteration (THE 0xA-BYTE ROW STRIDE = 5 halfwords {key,
     countdown, speed, dA, dB}); j func_8003AB94 (loop).
 AB. THE WAVE-B LOOP func_8003ADE4: same alloc/init; f84 = 1 (vs A's 0);
     a1 = lh s4-2 (rec+6 RAW), a0 = lh parent+0x78 -> sincos; a1 = lh s4+0
     (rec+8), a0 = lh parent+0x7A -> sincos; func_800332C8(s1, v0, sp+0x18,
     sp+0x1A); s0 = sign-ext(rec+4); v1 = out0*s0, a0 = out1*s0, v0(out2)*s0;
     a1 = lw parent+0x38 >> 1; f38 = 2*(out0*s0) + parent38/2; f3C = 2*(out1*
     s0) + parent3C/2; f40 = 2*(out2*s0) + parent40/2 (THE PARENT VELOCITY
     HALVED); s5 += 0xA; s4 += 0xA; loop.
 AC. THE OP-CALL SITES: jal func_8003AB28 at 0x80034FB4 (func_80034F90's op:
     func_80035E74(obj) = the WINDOW test (func_80035D0C coords; Y' = Y +
     0x1555 < 2*0x1555; X' = X + {0x16C1 mode 0 / 0x1A4F mode!=0} < 2*that;
     D_800B8ED0 selects) - in-window -> spawn wave A, else f0 = 0 = free) and
     at 0x8003892C (behind the s4+0xE2 negative gate + func_800424F0); jal
     func_8003AD90 at 0x80037D10 (wave B + f0 = 0x30 + func_80037D58 +
     func_800379F0 + func_8003793C on the parent) and at 0x80038824 (wave B +
     func_800425C4 + D_800B8FC0++ + func_800379F0 + f0 = 0x31 + func_8003793C
     on s2).
 AD. THE D_80097338 TABLE = 13 pointer rows (0x80097338..0x80097368: D_800970
     FC, 97138, 9716C, 971A8, 971C8, 971E8, 97210, 97244, 9726C, 972A0,
     972C8, 972E8, 97310) into the 0xFFFF-terminated script-stream blocks
     (pass 155's "7 pointer rows" is corrected to 13 by the dlabel bounds).
 AE. THE EU TWIN: g3org_eu func_8003AC40 = the tick twin (0x34, the same f6C
     countdown + bgez + sh zero 0(s0) free arm), func_8003AC74 = the
     normalize twin, func_8003AC98 = the integration twin with THE EU MODE
     WORD D_800B96A4 (= JP D_800B8E90 + 0x814) and the same gravity constant
     0xFFFEDE78 at 0x8003ACC8 (the -0x3E0 band shift); the g3_jp/g3_eu
     modules carry the same constant at 0x8003DB94/0x8003D7FC (all four game
     modules embed the family).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
DATA = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
DATA2 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
M100 = ROOT / "asm/g3org_jp/nonmatchings/func_80023100.s"
EU = ROOT / "asm/g3org_eu/nonmatchings/func_800347C8.s"
G3JP = ROOT / "asm/g3_jp/nonmatchings/func_80033C44.s"
G3EU = ROOT / "asm/g3_eu/nonmatchings/func_800338AC.s"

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


def has(path, *subs):
    txt = text_of(path)
    it = iter(txt.splitlines())
    for s in subs:
        found = False
        for line in it:
            if s in line:
                found = True
                break
        if not found:
            return False
    return True


def dlabel_shorts(path, lbl):
    txt = text_of(path)
    m = re.search(r"dlabel " + lbl + r"\n(.*?)enddlabel " + lbl, txt, re.S)
    if not m:
        return None
    shorts = []
    for line in m.group(1).splitlines():
        ms = re.search(r"\.short\s+0x([0-9A-Fa-f]{4})", line)
        if ms:
            shorts.append(int(ms.group(1), 16))
    return shorts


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
    # A. the full-pool walk
    w = insns_between(ACC, 0x80031C2C, 0x80031CB0)
    body = " | ".join(t for _, t, _ in w)
    check("lui $s0, %hi(D_80178CC8)" in body and "addiu $s0, $s0, %lo(D_80178CC8)" in body,
          "A", "func_80031C2C: s0 = D_80178CC8 (the pool base)")
    check("lui $s2, %hi(D_8009740C)" in body and "addiu $s2, $s2, %lo(D_8009740C)" in body,
          "A", "func_80031C2C: s2 = D_8009740C (the per-class tick table)")
    check("lh $v0, 0x0($s0)" in body and "sll $v0, $v0, 2" in body
          and "jalr $v0" in body and "addiu $s0, $s0, 0xAC" in body,
          "A", "func_80031C54: tick = table[lh +0], jalr with a0 = s0, stride 0xAC")
    check("jal func_800323CC" in body, "A",
          "func_80031C54: jal func_800323CC after every tick (the counter step)")
    check("slti $v0, $v0, 0x7C" in body, "A",
          "func_80031C54: the loop bound 0x7C = 124 slots (vs the popup walk's 4)")

    # B. the tick table slots
    tw = dlabel_words(DATA, "D_8009740C")
    check(tw is not None and len(tw) >= 0x39, "B",
          f"D_8009740C = {len(tw)} word rows at parse time")
    slot = lambda i: tw[i] if tw and len(tw) > i else None
    check(slot(0x38) == "func_8003B020", "B",
          "table[0x38] = func_8003B020 (the fragment tick)")
    check(slot(0x31) == "func_8003793C", "B",
          "table[0x31] = func_8003793C (the impact-flash tick)")
    check(slot(0x30) == "func_800378F0", "B",
          "table[0x30] = func_800378F0")
    check(slot(7) == "func_80031CB8", "B",
          "table[7] = func_80031CB8 (the no-op - the popup walk owns class 7)")
    check(slot(0) == "func_80031CB0", "B", "table[0] = func_80031CB0 (the free-cell re-zero)")
    check(slot(1) == "func_80031CC0" and slot(2) == "func_80031CE0"
          and slot(3) == "func_80031D00", "B",
          "table[1..3] = func_80031CC0/31CE0/31D00 (the small per-class ticks)")

    # C. the default tick
    d = insns_between(ACC, 0x80031CB0, 0x80031CB8)
    check(any("jr $ra" in t for _, t, _ in d)
          and any("sh $zero, 0x0($a0)" in t for _, t, _ in d),
          "C", "func_80031CB0 = jr ra, delay sh zero, 0(a0) - free cells stay free")
    n = insns_between(ACC, 0x80031CB8, 0x80031CBF)
    check([va for va, _, _ in n] == [0x80031CB8, 0x80031CBC]
          and any("jr $ra" in t for _, t, _ in n),
          "C", "func_80031CB8 = jr ra, nop - the pure no-op (2 insns only)")

    # D. the tick countdown + free arm
    t = insns_between(BA8, 0x8003B020, 0x8003B054)
    tt = [x for x in t]
    check(any("addu $s0, $a0, $zero" in x for _, x, _ in tt), "D", "func_8003B020: s0 = a0")
    check(any("lhu $v0, 0x6C($s0)" in x for _, x, _ in tt)
          and any("addiu $v0, $v0, -0x1" in x for _, x, _ in tt)
          and any("sh $v0, 0x6C($s0)" in x for _, x, _ in tt), "D",
          "func_8003B020: f6C-- (the countdown decrement)")
    check(any("bgez $v0, func_8003B054" in x for _, x, _ in tt), "D",
          "func_8003B020: (f6C-1) >= 0 -> continue at func_8003B054")
    check(any("sh $zero, 0x0($s0)" in x for _, x, _ in tt)
          and any("j func_8003B160" in x for _, x, _ in tt), "D",
          "func_8003B020: negative -> epilogue with delay f0 = 0 = THE FREE")

    # E. the velocity normalize
    e = insns_between(BA8, 0x8003B054, 0x8003B078)
    et = [x for _, x, _ in e]
    check(any("lw $a2, 0x38($s0)" in x for x in et)
          and any("lw $a3, 0x3C($s0)" in x for x in et)
          and any("lw $t0, 0x40($s0)" in x for x in et), "E",
          "func_8003B054: a2/a3/t0 = f38/f3C/f40 (the velocity words)")
    check(any("lh $v0, 0x26($s0)" in x for x in et)
          and any("bnez $v0, func_8003B078" in x for x in et), "E",
          "func_8003B054: f26 select; nonzero -> raw velocities")
    check(all(any(f"sra ${r}, ${r}, 16" in x for x in et) for r in ("a2", "a3", "t0")),
          "E", "func_8003B054: f26 == 0 -> sra 16 all three (the integer part)")

    # F. the integration + gravity
    f = insns_between(BA8, 0x8003B078, 0x8003B0DC)
    ft = [x for _, x, _ in f]
    check(any("lw $v0, 0x4($s0)" in x for x in ft)
          and any("lw $v1, 0x8($s0)" in x for x in ft)
          and any("lw $a0, 0xC($s0)" in x for x in ft), "F",
          "func_8003B078: f4/f8/fC loaded")
    check(any("lh $a1, %lo(D_800B8E90)($a1)" in x for x in ft), "F",
          "func_8003B078: a1 = lh D_800B8E90 (THE MODE WORD)")
    check(any("addu $v0, $a2, $v0" in x for x in ft)
          and any("sw $v0, 0x4($s0)" in x for x in ft)
          and any("addu $v1, $a3, $v1" in x for x in ft)
          and any("sw $v1, 0x8($s0)" in x for x in ft)
          and any("addu $a0, $t0, $a0" in x for x in ft)
          and any("sw $a0, 0xC($s0)" in x for x in ft), "F",
          "func_8003B078: f4 += a2, f8 += a3, fC += t0 (the integration)")
    check(any("beqz $a1, func_8003B0F0" in x for x in ft), "F",
          "func_8003B078: mode == 0 -> skip gravity + clamp (straight to 3B0F0)")
    check(any("lui $v1, (0xFFFEDE78 >> 16)" in x for x in ft)
          and any("ori $v1, $v1, (0xFFFEDE78 & 0xFFFF)" in x for x in ft), "F",
          "func_8003B078: the gravity word 0xFFFEDE78 = -74120")
    check(any("lw $v0, 0x3C($s0)" in x for x in ft)
          and any("sw $v0, 0x3C($s0)" in x for x in ft)
          and any("jal func_8003B170" in x for x in ft), "F",
          "func_8003B078: f3C -= 74120 (THE GRAVITY) in the jal delay, then the clamp")

    # G. the clamp structure
    g = insns_between(BA8, 0x8003B170, 0x8003B1C0)
    gt = [x for _, x, _ in g]
    check(any("lh $v0, 0x26($t0)" in x for x in gt)
          and any("beqz $v0, func_8003B1C0" in x for x in gt), "G",
          "func_8003B170: f26 == 0 -> skip the sras (RAW positions)")
    check(all(any(f"sra ${r}, ${r}, 16" in x for x in gt) for r in ("a2", "t1", "a3")),
          "G", "func_8003B170: f26 != 0 -> sra 16 the positions (the OPPOSITE polarity)")

    # H. the Y floor
    h = insns_between(BA8, 0x8003B1C0, 0x8003B1E0)
    ht = [x for _, x, _ in h]
    check(any("lw $v1, %lo(D_800B8D70)($v1)" in x for x in ht), "H",
          "func_8003B1C0: v1 = lw D_800B8D70 (THE Y FLOOR)")
    check(any("slt $v0, $t1, $v1" in x for x in ht)
          and any("beqz $v0, func_8003B1E0" in x for x in ht)
          and any("addu $t1, $v1, $zero" in x for x in ht)
          and any("ori $a1, $zero, 0x1" in x for x in ht), "H",
          "func_8003B1C0: Y < floor -> Y = floor + a1 = 1 (the hit flag)")

    # I. the Z band
    i1 = insns_between(BA8, 0x8003B1E0, 0x8003B214)
    i1t = [x for _, x, _ in i1]
    check(any("sltiu $v0, $v0, 0x2" in x for x in i1t)
          and any("bnez $v0, func_8003B270" in x for x in i1t), "I",
          "func_8003B1E0: mode < 2 -> Y-only clamp")
    check(any("lui $v0, (0x324C2 >> 16)" in x for x in i1t)
          and any("ori $v0, $v0, (0x324C2 & 0xFFFF)" in x for x in i1t)
          and any("sltu $v0, $v0, $a3" in x for x in i1t), "I",
          "func_8003B1E0: Z > 0x324C2 (205762)?")
    check(any("lui $a3, (0x324C3 >> 16)" in x for x in i1t)
          and any("ori $a3, $a3, (0x324C3 & 0xFFFF)" in x for x in i1t), "I",
          "func_8003B1E0: hit -> Z = 0x324C3 (205763)")
    i2 = insns_between(BA8, 0x8003B214, 0x8003B230)
    i2t = [x for _, x, _ in i2]
    check(any("ori $v0, $v0, 0x22CE" in x for x in i2t), "I",
          "func_8003B214: the inner bound 0x322CE (200398)")
    check(any("bnez $v0, func_8003B230" in x for x in i2t), "I",
          "func_8003B214: Z > 200398 -> the free band, skip to the X clamp")
    check(any("lui $a3, (0x322CF >> 16)" in x for x in i2t)
          and any("ori $a3, $a3, (0x322CF & 0xFFFF)" in x for x in i2t), "I",
          "func_8003B214: Z <= 200398 -> Z = 0x322CF (200399) + flag")

    # J. the X band
    j1 = insns_between(BA8, 0x8003B230, 0x8003B25C)
    j1t = [x for _, x, _ in j1]
    check(any("sltiu $v0, $v0, 0x3" in x for x in j1t)
          and any("bnez $v0, func_8003B270" in x for x in j1t), "J",
          "func_8003B230: mode < 3 -> done (Y+Z only)")
    check(any("ori $v0, $zero, 0xF5A7" in x for x in j1t)
          and any("sltu $v0, $v0, $a2" in x for x in j1t)
          and any("beqz $v0, func_8003B25C" in x for x in j1t), "J",
          "func_8003B230: X > 0xF5A7 (62887)?")
    check(any("ori $a2, $zero, 0xF5A8" in x for x in j1t), "J",
          "func_8003B230: hit -> X = 0xF5A8 (62888) + flag via 3B26C")
    j2 = insns_between(BA8, 0x8003B25C, 0x8003B270)
    j2t = [x for _, x, _ in j2]
    check(any("ori $v0, $zero, 0xF47B" in x for x in j1t), "J",
          "func_8003B230: the inner bound 0xF47B (62843) pre-loaded")
    check(any("sltu $v0, $v0, $a2" in x for x in j2t)
          and any("bnez $v0, func_8003B270" in x for x in j2t), "J",
          "func_8003B25C: X > 62843 -> the free band (no clamp)")
    check(any("ori $a2, $zero, 0xF47C" in x for x in j2t), "J",
          "func_8003B25C: X <= 62843 -> X = 0xF47C (62844) + flag")

    # K. the clamp return
    k = insns_between(BA8, 0x8003B270, 0x8003B298)
    kt = [x for _, x, _ in k]
    check(any("bnez $a1, func_8003B280" in x for x in kt)
          and any("ori $v0, $zero, 0x1" in x for x in kt), "K",
          "func_8003B270: flag != 0 -> the store path, v0 = 1")
    check(any("sh $zero, 0x26($t0)" in x for x in kt), "K",
          "func_8003B280: f26 = 0 zeroed on a clamp hit")
    check(any("sw $a2, 0x4($t0)" in x for x in kt)
          and any("sw $t1, 0x8($t0)" in x for x in kt)
          and any("sw $a3, 0xC($t0)" in x for x in kt), "K",
          "func_8003B280: the clamped f4/f8/fC stored")
    check(any("addu $v0, $zero, $zero" in x for x in kt), "K",
          "func_8003B270: no hit -> v0 = 0, positions unchanged")

    # L. the keep-alive
    l = insns_between(BA8, 0x8003B0DC, 0x8003B0F0)
    lt = [x for _, x, _ in l]
    check(any("lh $v0, 0x84($s0)" in x for x in lt)
          and any("beqz $v0, func_8003B0F0" in x for x in lt), "L",
          "func_8003B0DC: f84 == 0 -> the angle walk (no extension)")
    check(any("ori $v0, $zero, 0x1" in x for x in lt)
          and any("sh $v0, 0x6C($s0)" in x for x in lt), "L",
          "func_8003B0DC: f84 != 0 -> f6C = 1 (THE ONE-TICK KEEP-ALIVE)")

    # M. the angle walk + render split
    m = insns_between(BA8, 0x8003B0F0, 0x8003B170)
    mt = [x for _, x, _ in m]
    check(any("lh $a0, 0x10($s0)" in x for x in mt)
          and any("lh $v0, 0x4A($s0)" in x for x in mt)
          and any("addu $a0, $a0, $v0" in x for x in mt)
          and any("sh $a0, 0x10($s0)" in x for x in mt), "M",
          "func_8003B0F0: f10 += f4A (sh in the first jal delay)")
    check(any("jal func_80031594" in x for x in mt) and
          sum(1 for x in mt if "jal func_80031594" in x) == 3, "M",
          "func_8003B0F0: three func_80031594 calls (f10/f12/f14)")
    check(any("sw $v0, 0x18($s0)" in x for x in mt)
          and any("sw $v0, 0x1C($s0)" in x for x in mt)
          and any("sw $v0, 0x20($s0)" in x for x in mt), "M",
          "func_8003B0F0: the sincos caches f18/f1C/f20 stored")
    check(any("jal func_80032BC0" in x for x in mt), "M",
          "func_8003B0F0: f26 == 0 -> func_80032BC0 = THE TYPE-0 APPENDER")
    check(any("jal func_80032C40" in x for x in mt), "M",
          "func_8003B158: f26 != 0 -> func_80032C40 = THE TYPE-1 APPENDER")

    # N. the type thunks (type 0 = addu a1, zero, zero; the rest = ori)
    for lo, hi, name, typ in ((0x80032BC0, 0x80032BE0, "func_80032BC0", "addu $a1, $zero, $zero"),
                              (0x80032C40, 0x80032C60, "func_80032C40", "ori $a1, $zero, 0x1"),
                              (0x80032C00, 0x80032C20, "func_80032C00", "ori $a1, $zero, 0x3"),
                              (0x80032C20, 0x80032C40, "func_80032C20", "ori $a1, $zero, 0x21"),
                              (0x80032BE0, 0x80032C00, "func_80032BE0", "ori $a1, $zero, 0x23")):
        blk = [x for _, x, _ in insns_between(ACC, lo, hi)]
        ok = any("jal func_80032C60" in x for x in blk) and \
            any(typ in x for x in blk)
        check(ok, "N", f"{name} = func_80032C60(obj, {typ.split(',')[-1].strip()})")

    # O. the appender
    o = insns_between(ACC, 0x80032C60, 0x80032CA8)
    ot = [x for _, x, _ in o]
    check(any("lh $v0, %lo(D_800B91D0)($v0)" in x for x in ot)
          and any("beqz $v0, func_80032DB4" in x for x in ot), "O",
          "func_80032C60: the D_800B91D0 enable gate")
    check(any("slti $v0, $v0, 0x2F4" in x for x in ot)
          and any("jal printf" in x for x in ot), "O",
          "func_80032C60: the 756-record cap with the printf overflow")
    o2 = insns_between(ACC, 0x80032CA8, 0x80032D2C)
    o2t = [x for _, x, _ in o2]
    check(any("lhu $v0, %lo(D_800B90A0)($v0)" in x for x in o2t)
          and any("sltiu $v0, $v0, 0x21C0" in x for x in o2t), "O",
          "func_80032CA8: the phase counter < 0x21C0 gate for the f30 == 1 shape")
    check(any("sh $a1, 0x0($a2)" in x for x in o2t)
          and any("ori $v0, $zero, 0x1C2" in x for x in o2t)
          and any("sh $v0, 0x2($a2)" in x for x in o2t), "O",
          "func_80032CA8: rec = {type@0, 0x1C2@2} (the early-game tag shape)")
    o3 = insns_between(ACC, 0x80032D2C, 0x80032D94)
    o3t = [x for _, x, _ in o3]
    check(any("lhu $v0, 0x30($a0)" in x for x in o3t)
          and any("sh $v0, 0x2($a2)" in x for x in o3t), "O",
          "func_80032D2C: rec+2 = f30 (THE MODEL KEY shape)")
    o4 = insns_between(ACC, 0x80032D94, 0x80032DB4)
    o4t = [x for _, x, _ in o4]
    check(any("sh $v0, %lo(D_800B8F48)($at)" in x for x in o4t)
          and any("addiu $v0, $a2, 0x18" in x for x in o4t)
          and any("sw $v0, %lo(D_800B9200)($at)" in x for x in o4t)
          and any("ori $v0, $zero, 0x4" in x for x in o4t)
          and any("sh $v0, 0x16($a2)" in x for x in o4t), "O",
          "func_80032D94: count++, cursor += 0x18 (THE RECORD STRIDE), rec+0x16 = 4")

    # P. the clamp-hit death
    p = insns_between(BA8, 0x8003B298, 0x8003B2D4)
    pt = [x for _, x, _ in p]
    check(any("ori $v0, $zero, 0x31" in x for x in pt)
          and any("sh $v0, 0x0($s0)" in x for x in pt), "P",
          "func_8003B298: f0 = 0x31 (THE RECLASS on the clamp hit)")
    check(any("jal func_800379CC" in x for x in pt)
          and any("ori $a2, $zero, 0x3" in x for x in pt), "P",
          "func_8003B298: func_800379CC(obj, obj, 3) - ROW 3 effect init")
    check(any("jal func_8003793C" in x for x in pt), "P",
          "func_8003B298: one func_8003793C tick immediately")

    # Q. the second death site
    q = insns_between(BA8, 0x8003AABC, 0x8003AAE8)
    qt = [x for _, x, _ in q]
    check(any("lh $a2, 0xBA($s5)" in x for x in qt), "Q",
          "func_8003AABC: the effect row = lh parent+0xBA")
    check(any("jal func_800379CC" in x for x in qt)
          and any("ori $v0, $zero, 0x31" in x for x in qt)
          and any("jal func_8003793C" in x for x in qt), "Q",
          "func_8003AABC: the same init + reclass + tick pattern")

    # R. the effect init
    r = insns_between(BA8, 0x80037A1C, 0x80037A84)
    rt = [x for _, x, _ in r]
    check(any("sll $a1, $a1, 4" in x for x in rt)
          and any("lui $v0, %hi(D_80097858)" in x for x in rt), "R",
          "func_80037A1C: row = D_80097858 + idx*16 (the 0x10-byte rows)")
    for off, fld in (("0x10", "f10"), ("0x12", "f12"), ("0x14", "f14"),
                     ("0x16", "f16"), ("0x18", "f18"), ("0x1C", "f1C")):
        check(any(f"sh $v0, {off}($a0)" in x for x in rt), "R",
              f"func_80037A1C: {fld} = lhu row (offset {off})")
    check(any("sh $zero, 0x1E($a0)" in x for x in rt)
          and any("sh $zero, 0x28($a0)" in x for x in rt), "R",
          "func_80037A1C: f1E = 0, f28 = 0")
    check(any("negu $v0, $v0" in x for x in rt)
          and any("sh $v0, 0x1A($a0)" in x for x in rt), "R",
          "func_80037A1C: f1A = -f1C (the accumulator starts negative)")

    # S. the 0x31 tick
    s = insns_between(BA8, 0x8003793C, 0x800379A8)
    st = [x for _, x, _ in s]
    check(any("lhu $a1, 0x1E($a2)" in x for x in st)
          and any("lhu $v0, 0x12($a2)" in x for x in st)
          and any("sh $v0, 0x12($a2)" in x for x in st), "S",
          "func_8003793C: f12 += f1E")
    check(any("lhu $v1, 0x1C($a2)" in x for x in st)
          and any("lhu $a1, 0x1A($a2)" in x for x in st)
          and any("sh $a1, 0x1A($a2)" in x for x in st), "S",
          "func_8003793C: f1A += f1C (the accumulator)")
    check(any("sltu $v0, $v0, $a0" in x for x in st)
          and any("beqz $v0, func_800379B8" in x for x in st), "S",
          "func_8003793C: the cap test (acc & 0xFFFF) < f18")
    check(any("sh $zero, 0x0($a2)" in x for x in
              [x for _, x, _ in insns_between(BA8, 0x800379B8, 0x800379BC)]), "S",
          "func_800379B8: acc >= f18 -> f0 = 0 = FREE")
    check(any("sll $v0, $v1, 16" in x for x in st)
          and any("srl $v0, $v0, 20" in x for x in st), "S",
          "func_8003793C: v0 = (acc << 16) >> 20 = (acc >> 4) & 0xFFF")
    check(any("lhu $v1, 0x10($a2)" in x for x in st)
          and any("sh $a1, 0x30($a2)" in x for x in st), "S",
          "func_8003793C: f30 = f10 + (acc >> 4 & 0xFFF)")
    check(any("jal func_80032E24" in x for x in st)
          and any("jal func_80032EA4" in x for x in
                  [x for _, x, _ in insns_between(BA8, 0x800379A8, 0x800379B8)]), "S",
          "func_8003793C: f26 == 0 -> func_80032E24 (type 4), else func_80032EA4")

    # T. the effect table
    esh = dlabel_shorts(DATA, "D_80097858")
    check(esh is not None and len(esh) >= 40, "T",
          f"D_80097858 = {len(esh)} shorts parsed")
    row0 = esh[0:6]
    row3 = esh[24:30]  # row 3 = shorts[24:30] (8 shorts per 0x10-byte row)
    check(row0 == [0x0335, 0x00C8, 0x01FF, 0x0004, 0x0180, 0x0010], "T",
          f"row 0 = {[hex(x) for x in row0]}")
    check(row3 == [0x0335, 0x0040, 0x01FF, 0x0004, 0x0180, 0x0010], "T",
          f"row 3 (the clamp-hit flash) = {[hex(x) for x in row3]}: "
          "f10 = 821, cap = 384, rate = 16 -> f30 walks 821..845 over 25 ticks")

    # U. the mode-word loader
    u = insns_between(ACC, 0x80031BE0, 0x80031C2C)
    ut = [x for _, x, _ in u]
    check(any("lw $a1, %lo(D_800B8D88)($a1)" in x for x in ut), "U",
          "func_80031BE0: a1 = lw D_800B8D88 (the command cursor)")
    check(any("lhu $v0, %lo(D_800B90A0)($v0)" in x for x in ut)
          and any("sltu $v0, $v0, $v1" in x for x in ut), "U",
          "func_80031BE0: the gate test lhu counter < lhu gate")
    check(any("addiu $v1, $a1, 0x8" in x for x in ut)
          and any("sh $v0, %lo(D_800B8E90)($at)" in x for x in ut)
          and any("sw $a0, %lo(D_800B8D70)($at)" in x for x in ut), "U",
          "func_80031BE0: cursor += 8, D_800B8E90 = h(cursor+2), D_800B8D70 = w(cursor+4)")
    u2 = insns_between(ACC, 0x80031B28, 0x80031BE0)
    u2t = [x for _, x, _ in u2]
    check(any("sw $v0, %lo(D_800B8D88)($at)" in x for x in u2t), "U",
          "func_80031B28: D_800B8D88 = the cursor init")
    check(any("addiu $v0, $v0, %lo(D_800973D4)" in x for x in
              [x for _, x, _ in insns_between(ACC, 0x80031B10, 0x80031B28)]), "U",
          "func_80031B10 tail: v0 = D_800973D4 (the cursor's base)")

    # V. the command list
    cw = dlabel_words(DATA, "D_800973D4")
    check(cw is not None and len(cw) == 14, "V",
          f"D_800973D4 = {len(cw)} words (7 rows of {0x00000000} pairs)")
    rows = [(int(cw[2 * i], 16) & 0xFFFF, (int(cw[2 * i], 16) >> 16) & 0xFFFF,
             int(cw[2 * i + 1], 16)) for i in range(7)]
    check(rows[3] == (0x1E46, 0x0001, 0xFFFFFA00), "V",
          f"row 3 = {{gate 0x1E46 = {0x1E46}, mode {rows[3][1]}, floor "
          f"{rows[3][2] - (1 << 32)}}} - THE FLOOR DROP TO -1536")
    check(rows[1] == (0x13C7, 0x0001, 0) and rows[2] == (0x189F, 0, 0)
          and rows[4] == (0x206C, 0, 0) and rows[5] == (0x231E, 0, 0)
          and rows[6] == (0xFFFF, 0, 0), "V",
          "rows = {0,0,0}, {5063,1,0}, {6303,0,0}, {7750,1,-1536}, {8300,0,0}, "
          "{8990,0,0}, {65535,0,0}")

    # W. the phase counter write
    wm = insns_between(M100, 0x8002383C, 0x80023898)
    wmt = [x for _, x, _ in wm]
    check(any("sh $v0, %lo(D_800B90A0)($at)" in x for x in wmt)
          and any("sll $v0, $a0, 1" in x for x in wmt)
          and any("lh $v1, %lo(D_800B93C8)($v1)" in x for x in wmt), "W",
          "0x80023890: D_800B90A0 = game_var << 1, gated by D_800B93C8 == 1")

    # X. the frame counter
    x = insns_between(ACC, 0x800323CC, 0x800323F4)
    xt = [x for _, x, _ in x]
    check(any("lh $v1, %lo(D_800B9440)($v1)" in x for x in xt)
          and any("sll $v0, $v1, 2" in x for x in xt)
          and any("addu $v0, $v0, $v1" in x for x in xt)
          and any("addiu $v0, $v0, 0x1" in x for x in xt)
          and any("sh $v0, %lo(D_800B9440)($at)" in x for x in xt), "X",
          "func_800323CC: D_800B9440 = 5*n + 1 (the +5 frame counter)")

    # Y. the initializer
    y = insns_between(BA8, 0x8003AF10, 0x8003AFF0)
    yt = [x for _, x, _ in y]
    check(any("ori $v0, $zero, 0x38" in x for x in yt)
          and any("sh $v0, 0x0($s0)" in x for x in yt), "Y",
          "func_8003AF10: f0 = 0x38 (THE CLASS)")
    check(any("sh $zero, 0x28($s0)" in x for x in yt), "Y", "func_8003AF10: f28 = 0")
    check(any("lhu $v0, 0x0($a2)" in x for x in yt)
          and any("sh $v0, 0x30($s0)" in x for x in yt), "Y",
          "func_8003AF10: f30 = lhu rec+0 (the stream key)")
    check(any("lhu $v0, 0x2($a2)" in x for x in yt)
          and any("sh $v0, 0x6C($s0)" in x for x in yt)
          and any("jal func_800323CC" in x for x in yt), "Y",
          "func_8003AF10: f6C = lhu rec+2 (the countdown seed) in the 323CC delay")
    y3 = insns_between(BA8, 0x8003AF10, 0x8003B010)  # the arms extend into 3AFF0/3B004
    y3t = [x for _, x, _ in y3]
    check(any("andi $v1, $v0, 0xC" in x for x in y3t)
          and any("sh $v0, 0x4A($s0)" in x for x in y3t)
          and any("sh $v0, 0x4E($s0)" in x for x in y3t)
          and any("sh $v0, 0x52($s0)" in x for x in y3t)
          and any("ori $v0, $zero, 0x500" in x for x in y3t), "Y",
          "func_8003AF10+arms: D_800B9440 & 0xC picks the 0x500 spin axis (f4A/f4E/f52)")

    # Z. the spawn setups
    z = insns_between(BA8, 0x8003AB28, 0x8003AB94)
    zt = [x for _, x, _ in z]
    check(any("lw $v0, 0x60($s3)" in x for x in zt)
          and any("lh $v1, 0xE($v0)" in x for x in zt), "Z",
          "func_8003AB28: v1 = lh parent+0x60 block +0xE")
    check(any("lw $s5, 0x0($at)" in x for x in zt)
          and any("lui $at, %hi(D_80097338)" in x for x in zt), "Z",
          "func_8003AB28: s5 = D_80097338[v1] (the stream base)")
    check(any("lui $s6, %hi(D_801788F8)" in x for x in zt), "Z",
          "func_8003AB28: s6 = D_801788F8 (the global angle halfwords)")
    z2 = insns_between(BA8, 0x8003AD90, 0x8003ADE4)
    z2t = [x for _, x, _ in z2]
    check(any("lw $s5, 0x0($at)" in x for x in z2t)
          and any("lh $a1, 0xE($v0)" in x for x in z2t), "Z",
          "func_8003AD90: the wave-B setup (s5 = D_80097338[lh block+0xE])")

    # AA. the wave-A loop
    aa = insns_between(BA8, 0x8003AB94, 0x8003ACA0)
    aat = [x for _, x, _ in aa]
    check(any("bltz $v0, func_8003AD60" in x for x in aat), "AA",
          "func_8003AB94: the row-key sign bit terminates the loop")
    check(any("sh $zero, 0x84($s2)" in x for x in aat), "AA",
          "func_8003AB94: f84 = 0 (wave A)")
    check(any("srl $v0, $v0, 1" in x for x in aat)
          and any("sh $v0, 0x6C($s2)" in x for x in aat), "AA",
          "func_8003AB94: f6C = f6C >> 1 (THE SEED HALVED)")
    check(any("sra $v1, $v0, 18" in x for x in aat), "AA",
          "func_8003AB94: rec+6 sign-ext >> 2 (the dA addend)")
    check(any("sra $v1, $v1, 17" in x for x in aat), "AA",
          "func_8003AB94: rec+8 sign-ext >> 1 (the dB addend)")
    check(any("jal func_800332C8" in x for x in aat), "AA",
          "func_8003AB94: the func_800332C8 transform (the triple to the stack)")
    check(any("lh $v0, 0x26($s3)" in x for x in aat)
          and any("bnez $v0, func_8003ACA0" in x for x in aat), "AA",
          "func_8003AB94: the PARENT's f26 splits the velocity assembly")
    check(any("lh $v0, -0xC($s6)" in x for x in aat)
          and any("lh $v0, -0xA($s6)" in x for x in aat)
          and any("lh $v1, -0x8($s6)" in x for x in aat), "AA",
          "func_8003AB94: the parent -0xC/-0xA/-0x8 halfwords (<< 16 = the packed term)")
    check(any("addiu $s4, $s4, 0xA" in x for x in
              [x for _, x, _ in insns_between(BA8, 0x8003ACA0, 0x8003AD60)])
          and any("addiu $s5, $s5, 0xA" in x for x in
                  [x for _, x, _ in insns_between(BA8, 0x8003ACA0, 0x8003AD60)]), "AA",
          "func_8003ACA0: s4/s5 += 0xA (THE 0xA-BYTE ROW STRIDE)")
    check(any("j func_8003AB94" in x for x in
              [x for _, x, _ in insns_between(BA8, 0x8003ACA0, 0x8003AD60)]), "AA",
          "func_8003ACA0: the loop back")

    # AB. the wave-B loop
    ab = insns_between(BA8, 0x8003ADE4, 0x8003AEEC)
    abt = [x for _, x, _ in ab]
    check(any("ori $v0, $zero, 0x1" in x for x in abt)
          and any("sh $v0, 0x84($s2)" in x for x in abt), "AB",
          "func_8003ADE4: f84 = 1 (wave B - the keep-alive)")
    check(any("lh $a0, 0x78($s3)" in x for x in abt)
          and any("lh $a0, 0x7A($s3)" in x for x in abt), "AB",
          "func_8003ADE4: the parent's own 0x78/0x7A angles")
    check(all(any(f"lw $a1, {off}($s3)" in x for x in abt)
              and sum(1 for x in abt if "sra $a1, $a1, 1" in x) >= 3
              for off in ("0x38", "0x3C", "0x40")), "AB",
          "func_8003ADE4: the parent f38/f3C/f40 loaded + three >> 1 sras (THE VELOCITY HALVED)")
    check(any("j func_8003ADE4" in x for x in abt), "AB", "func_8003ADE4: the loop back")

    # AC. the op-call sites (match on the NORMALIZED insn text)
    sites = []
    for va, txt_, _ in insns_between(BA8, 0x80034000, 0x8003AB28):
        if "jal func_8003AB28" in txt_ or "jal func_8003AD90" in txt_:
            sites.append(va)
    check(sorted(sites) == [0x80034FB4, 0x80037D10, 0x80038824, 0x8003892C], "AC",
          f"the four call sites = {[hex(s) for s in sorted(sites)]} "
          "(A: 0x80034FB4/0x8003892C, B: 0x80037D10/0x80038824)")
    w = [x for _, x, _ in insns_between(BA8, 0x80034F90, 0x80034FBC)]
    check(any("jal func_80035E74" in x for x in w)
          and any("bnez $v0, func_80034FB4" in x for x in w)
          and any("sh $zero, 0x0($s0)" in x for x in w), "AC",
          "func_80034F90: in-window -> wave A, else f0 = 0 = free")
    w2 = [x for _, x, _ in insns_between(BA8, 0x80038804, 0x80038868)]
    check(any("jal func_8003AD90" in x for x in w2)
          and any("ori $v0, $zero, 0x31" in x for x in w2)
          and any("jal func_8003793C" in x for x in w2), "AC",
          "func_80038804: wave B + f0 = 0x31 + the tick on s2")
    w3 = [x for _, x, _ in insns_between(BA8, 0x80037D10, 0x80037D44)]
    check(any("jal func_8003AD90" in x for x in w3)
          and any("ori $v0, $zero, 0x30" in x for x in w3), "AC",
          "func_80037D10: wave B + f0 = 0x30 (the OTHER reclass)")

    # AD. the D_80097338 table
    pt = dlabel_words(DATA, "D_80097338")
    check(pt is not None and len(pt) == 13, "AD",
          f"D_80097338 = {len(pt)} pointer rows (13, correcting pass 155's 7)")
    check(pt[0] == "D_800970FC" and pt[-1] == "D_80097310", "AD",
          f"first = {pt[0]}, last = {pt[-1]}")

    # AE. the EU twin
    eu = insns_between(EU, 0x8003AC40, 0x8003AC74)
    eut = [x for _, x, _ in eu]
    check(any("lhu $v0, 0x6C($s0)" in x for x in eut)
          and any("addiu $v0, $v0, -0x1" in x for x in eut)
          and any("sh $v0, 0x6C($s0)" in x for x in eut), "AE",
          "g3org_eu func_8003AC40: the same f6C countdown")
    check(any("sh $zero, 0x0($s0)" in x for x in eut), "AE",
          "g3org_eu func_8003AC40: the same free arm")
    eu2 = insns_between(EU, 0x8003AC98, 0x8003AD10)
    eu2t = [x for _, x, _ in eu2]
    check(any("lh $a1, %lo(D_800B96A4)($a1)" in x for x in eu2t), "AE",
          "g3org_eu func_8003AC98: the EU mode word D_800B96A4 (JP + 0x814)")
    check(any("lui $v1, (0xFFFEDE78 >> 16)" in x for x in eu2t), "AE",
          "g3org_eu: the same gravity constant at 0x8003ACC8")
    for path, va, name in ((G3JP, 0x8003DB94, "g3_jp"), (G3EU, 0x8003D7FC, "g3_eu")):
        blk = insns_between(path, va, va + 0x10)
        ok = any("lui $v1, (0xFFFEDE78 >> 16)" in x for _, x, _ in blk)
        check(ok, "AE", f"{name}: the gravity constant present at {hex(va)}")

    print(f"\npass156: {fact_no[0]} facts verified, {len(failures)} failures")
    if failures:
        for f_ in failures:
            print(f"  FAIL {f_}")
        raise SystemExit(1)
    raise SystemExit(0)


if __name__ == "__main__":
    run()
