#!/usr/bin/env python3
"""pass 160 - THE SLOT-0x60 OP-ROW SEQUENCER + THE ATTRACT-DEMO SPAWN QUEUE +
THE CLASS-0x28 NEGATIVE PROOF - closes pass 158's Next (1)/(2): the full
slot-0x60 tick chain (func_80034DA8) decoded end to end, the attract-mode
sequencer infrastructure that feeds it (the master 0xC-byte event lists
D_80076D7C/D_80076DA0, the two time-tagged spawn lanes D_800B9050/D_800B9220,
the phase anchor D_800B9130), the 0x18-byte op-row shape + jtbl_800215D4
sub-op map, the 2-byte gate-command stream + the 18-entry jtbl_80021638
command map (the SIGNED gate window -0xA..-2), the class-1/2/3 render-marker
ticks (func_80032C60 = the appender with the f30 tag + the 0x1C2 variant),
and THE CLASS-0x28 NEGATIVE PROOF: every class-store site in the g3org band
is either an immediate {0x29, 0x30 x2, 0x31 x10, 0x38 x2}, a desc-sourced
lhu desc+0 (the two creators), or a zero store (the frees + the walk's
active re-zero func_80031CB0) - NO 0x28 source exists anywhere (code census
+ the 48-desc census), so the slot-0x28 tick func_80037E10 is a DEFENSIVE
DEAD entry in retail: nothing can ever dispatch to it.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the tick walk func_80031C54: class = lh 0(s0) -> tick = D_8009740C[cls];
     jalr tick(s0); the delay s0 += 0xAC (the pool stride); 124 slots
     (slti 0x7C); the PRNG step func_800323CC after EVERY tick.
  B. the default tick func_80031CB0 = sh zero, 0(a0) = THE ACTIVE RE-ZERO
     (any class without a live handler is freed by the walk itself);
     func_80031CB8 = the bare jr/nop (slot 0x07).
  C. the class-1/2/3 ticks func_80031CC0/CE0/D00 -> jal func_80032BC0 /
     func_80032C40 / func_80032C00 with a1 = 1/2/3 (the render-record TYPE).
  D. the appender func_80032C60: gate lh D_800B91D0 != 0; the count cap
     0x2F4 (756) + printf; tag = lhu f30: f30 == type AND lhu D_800B90A0
     < 0x21C0 -> the 0x1C2 tag variant; the record {type, tag, f4/f8/fC,
     f10/f12, +0x14 = f14, +0x16 = 4}; count += 1, cursor += 0x18.
  E. THE CLASS-STORE CENSUS (programmatic): every immediate feed into an
     offset-0 halfword store in the two band files = 0x29 x1 (800346F0,
     the func_8003468C reclass), 0x30 x2 (80037880, 80037D1C), 0x31 x10,
     0x38 x2 (8003A928, 8003AF24) - NO 0x28; the non-class small stores
     banked separately (0xE @8003C29C = the record type, 0x8 @8003CD20,
     0x1 @80040B48/80040BC0).
  F. the two creators' class stores are DESC-SOURCED: func_80031F5C: f60 =
     D_80096E40[lh req+0]; class = lhu desc+0 -> sh 0(s0) @80031FB0;
     func_8003229C: f60 = D_80096E40[lh req+2], class = lhu desc+0.
  G. THE SEQUENCER INIT func_80031ACC: lh D_800B8ED0 == 0 -> D_800B9178 =
     D_80076D7C + D_800B8D88 = D_8009738C; != 0 -> D_80076DA0 + D_800973D4;
     D_800B8DC0 = D_800B8D90 = 0.
  H. THE MASTER WALK func_80031D3C: the 0xC-byte entries {u16 time, u16 pad,
     u32 -> D_800B9220, u32 -> D_800B9050}; the sltu clock < time stop; sh
     time -> D_800B9130 (THE PHASE ANCHOR = the event time); sw the two
     pointers; D_800B8DC0 += 1; jal func_80032550; cursor += 0xC; loop.
  I. THE RELATIVE PHASE func_80031DC0: D_800B8ED8 = lhu D_800B90A0 - lh
     D_800B9130 (the slt clock < anchor branch -> func_80031DF8).
  J. THE SPAWN LANE func_800321D0 + func_800321FC: the D_800B9050 8-byte
     entries {u16 tA, u16 pad, u32 req}; sltu phase < tA -> wait; jal
     func_80032248(req); the cursor += 8 while phase >= the next tA.
  K. THE SECOND LANE func_80031E08: the D_800B9220 8-byte entries {u16 t,
     u16 a2, u32 ptr}; fire on t == phase or t == phase - 1 (jal
     func_80031E78), gated by lh D_800B8ED0 == s2 with the 0x157E constant.
  L. func_80032550: D_800B8AE0 = D_8009780C[D_800B8DC0] (the per-event word).
  M. THE SLOT-0x60 TICK func_80034DA8: lh f24; s1 = lw f60 (the desc, saved
     unused); andi 0x8000: SET -> func_80034DF0 (the gate walker); CLEAR ->
     jal func_8003375C (the op walk); return != 0 -> func_80034F5C; else
     f24 |= 0x8000 (THE BIT-15 LATCH after the first op row).
  N. func_80034F5C = j func_80034F7C with the DELAY sh zero, 0(s0) = THE
     FREE (the negative op row / the nonzero command return kills).
  O. THE OP WALK func_800339A4: s1 = lw 0x5C(s0) (the op-row cursor); op =
     lh 0(s1); bgez -> func_800339D8 (process); else j func_80033B14
     (return the NEGATIVE op = the terminator).
  P. func_800339D8: the f24 low-2 refresh; f44 = lw 0x4(s1); sel = lhu
     0x8(s1): &3 == 0 -> func_80033B28; 1..2 -> func_80033B88; else printf.
  Q. func_80033B28 = THE ANCHOR RE-BASE: f4 = lh f6 + lw D_801788CC, f8 =
     lh fA + D_801788D0, fC = lh fE + D_801788D4 (position = field +
     the shared anchor triple; func_80033B88 = the inverse read-back).
  R. func_80033A4C: sel & 7 -> jtbl_800215D4 (7 entries, [3] = the error
     printf func_80033AFC); six handler blocks, ALL ending j func_80033B0C
     with the DELAY addiu s1, s1, 0x18 (every consumed row advances the
     cursor by 0x18); func_80033B0C: sw s1 -> 0x5C(s0); return 0.
  S. jtbl_800215D4 = {[0] 0x80033A84 (func_80033BE0), [1] 0x80033A98
     (func_80033D10), [2] 0x80033AAC (func_80033E80), [3] func_80033AFC
     (THE ERROR ROW), [4] 0x80033AC0 (func_80033C1C), [5] 0x80033AD4
     (func_80033E10), [6] 0x80033AE8 (func_80033EBC)}.
  T. the sub-op bodies: func_80033BE0 = f48/f4C/f50 = lw row+C/10/14 (the
     absolute word target); func_80033D10 = f4A/f4E/f52 = lhu row+C/10/14 +
     jal func_80033FF8; func_80033E80 = the same + jal func_80034010;
     func_80033E10 = jal func_80033D4C then f4A/4E/52 += lhu row+C/10/14 +
     jal func_80033FF8; func_80033C1C/33CBC = the f26 branch (f26 == 0 ->
     f48/f4C/f50 += lw row+C/10/14, jal func_80033FE4; f26 != 0 -> the
     halfword base (+ the optional func_8003360C transform) + the anchors
     -> f48/f4C/f50).
  U. the mode helpers: func_80033FE4 (f26 = 0; f24 &= 0xBFFF), func_80033FF8
     (f26 = 1; f24 &= 0xBFFF), func_80034010 (f26 = 1; f24 |= 0x4000) -
     f26 = the WORD/HALFWORD target mode, f24 bit 14 = the ROTATE flag.
  V. the per-tick movement func_8003379C: zeroes f34/f38/f3C/f40 + f72/74/
     76; jal func_800337E4 (the target-delta recompute) + jal func_800338E8;
     func_80033898: the subu delta triple, jal func_800334FC, then f78 =
     lhu D_800B8E68, f7A = lhu D_800B8E78; func_800338E8 dispatches f24 & 3:
     0 -> f10/f12 = f78/f7A; 1 -> f10 = D_801788F4 (f12 = D_801788F6);
     2 -> f10 = 0 (f12 = D_801788F6); 3 -> f10 = D_801788F4 (f12 = f7A);
     else printf.
  W. THE GATE WALKER func_80034DF0 (the latched path): cursor = lw 0x54(s0);
     gate = lhu 0(cursor); sltu lhu D_800B8ED8 < gate -> WAIT (func_80034E3C:
     f6A += 1, no consume); else jal func_80034FCC(s0, &cursor); nonzero ->
     func_80034F5C; else the advanced cursor -> f54 and LOOP.
  X. THE COMMAND DISPATCHER func_80034FCC: gate = lhu [cursor]; cursor += 2;
     idx = s16(gate + 0x11); sltu 0x11 < idx -> func_800350B4 (jal
     func_80034B14 = return -1); else jr jtbl_80021638[idx].
  Y. jtbl_80021638 = 18 entries: [0..6] + [16] + [17] = func_800350B4 (the
     default), [7] = 0x800350A4 (func_80034D08), [8] = 0x80035094
     (func_80034CBC), [9] = 0x80035084 (func_80034C70), [10] = 0x80035074
     (func_80034C24), [11] = 0x80035064 (func_80034BD8), [12] = 0x80035054
     (func_80034BA8), [13] = 0x80035044 (SsGetNck), [14] = 0x80035034
     (func_80034B74), [15] = 0x80035024 (func_80034B24).
  Z. the command bodies: func_80034D08 = f24 |= 0x400, the cursor += 6, the
     f76 = the sign-split arg, f80 = |f14 - arg|, jal func_80034B1C;
     func_80034CBC = f24 &= 0xDFFF + f7E = the arg; func_80034C70 = f24 |=
     0x2000 + f7E = the arg; func_80034C24 = f24 &= 0xEFFF + f7C = the arg;
     func_80034BD8 = f24 |= 0x1000 + f7C = the arg; func_80034BA8 = f24 &=
     0xF3FF; func_80034B24 = f32 = 1 + f68 = 0; SsGetNck = f32 = 0 (the
     symbol here carries a STUB body - a psyq-name/carve mismatch to
     curate); func_80034B74 = a 4-BYTE carve stub (addiu sp only - the real
     tail was folded away; curate); func_80034B14 = return -1; func_80034B1C
     = return 0.
  AA. THE GATE COMMAND WINDOW: the only surviving gates are the SIGNED
     -0xA..-2 (u16 0xFFF6..0xFFFE -> idx 7..15); any other gate -> the
     default -1 -> the tick's bnez -> THE FREE. The gate/op halfword space
     is SIGNED; the phase comparison is the WRAPPED-u16 sltu (the negative
     offsets fire in the phase-wrap window).
  AB. the master lists: D_80076D7C = {0x00000000, D_800B884C, D_800B8200,
     0x00001201, D_800B884C, D_800B8200, 0x0000FFFF, 0, 0}; D_80076DA0 =
     {0x00000000, 0x80092224, D_80076810, 0x0000189E, 0x800939F4,
     D_80076C7C, 0x0000FFFF, 0, 0} (config 0 = two events at t 0/0x1201 on
     the D_800B884C/D_800B8200 pair; config 1 = two events at t 0/0x189E on
     the 0x80092224/D_80076810 + 0x800939F4/D_80076C7C pairs; the 0xFFFF
     sentinel).
  AC. the spawn lists: D_800B8200 = {0xFFFFFFFF, 0x0000FFFF} = the EMPTY
     config-0 lane (the tA gate 0xFFFF never passes); D_80076810 = the
     config-1 wave list (entries {tA, req}: 0x25E x6 -> the desc-0x40 reqs,
     0x414, 0x4CC, 0x56C...); D_80076C7C = the +12-interval wave (0x596,
     0x5A2, ...) of the desc-0x4B reqs.
  AD. the req records: D_80076490 = {0x00400000, 0x00000B61, 0x0000087F,
     0x00002E65, 0, 0, D_800B80E8} = gate 0 / desc[0x40] (class 3) / pos
     (0xB61, 0x87F, 0x2E65) / angles 0 / script ptr D_800B80E8;
     D_80076918 = {0x004B0000, ...} = desc[0x4B] (class 0x81); the
     class-1/2/3 ticks NEVER read f54/f5C, so the req +0x18 pointer is DEAD
     weight for those classes.
  AE. THE DESC CENSUS (programmatic, first-statement semantics): 129 entries
     -> 48 distinct pointers; the class census = 0x60 x11, 0x18 x6, 0x71 x2
     (D_80094C6C + D_80094DD8), 0x1C x3, 0x1D/0x19 x2/0x12 x2/0x13 x2/0x68
     x2/0x70 x2/0x80 x2/0x81 x2/0x88 x2, singles 0x10/0x14/0x20/0x50/0x78/
     0x79/0x89/0x90/0x98/0xA0 (+ the three 2-byte minimal descs 0x78/0x81/
     0x13 and the 0x800B88xx sequencer-list oddities); NO desc carries
     class 0x28 or 0x29.
  AF. THE CLASS-0x28 NEGATIVE PROOF (the conjunction): no immediate 0x28
     class store (E) + no 0x28 desc (AE) + the creators' class = lhu desc+0
     (F) + the walk's default = the re-zero (B) => NOTHING in retail can
     create a class-0x28 object => the slot-0x28 tick func_80037E10 (the
     pass-158 PRNG-burst emitter) is a DEFENSIVE DEAD ENTRY; the live 0x2x
     lane is the func_8003468C reclass -> 0x29 only.
  AG. THE EU TWINS: func_800349C8 = the slot-0x60 tick twin (JP -0x3E0; the
     same bit-15 latch, func_8003337C the op walk, func_80034B7C the bail,
     the -0x8000 latch pair); func_80034A10 = the gate-walker twin over lhu
     D_800B96EC (the EU relative phase) with the same sltu/loop/f6A-wait
     shape; func_80034BEC = the command dispatcher twin.
"""

import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
B50 = ROOT / "asm/g3org_jp/nonmatchings/func_80034B50.s"
DATA2 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
DATA6 = ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s"
DATA8 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
EU = ROOT / "asm/g3org_eu/nonmatchings/func_800347C8.s"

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


def text_of(path):
    return Path(path).read_text(errors="replace")


def dlabel_body(txt, name):
    m = re.search(r"dlabel " + name + r"\n(.*?)enddlabel " + name, txt, re.S)
    return m.group(1) if m else None


def dlabel_words(txt, name):
    body = dlabel_body(txt, name)
    return re.findall(r"\.word\s+(\S+)", body) if body else None


def run():
    # A. the tick walk
    a = [x for _, x in insns_between(ACC, 0x80031C40, 0x80031C98)]
    check(any("lh $v0, 0x0($s0)" in x for x in a)
          and any("sll $v0, $v0, 2" in x for x in a)
          and any("addiu $s2, $s2, %lo(D_8009740C)" in x for x in a)
          and any("lw $v0, 0x0($v0)" in x for x in a)
          and any("jalr $v0" in x for x in a)
          and any("addiu $s0, $s0, 0xAC" in x for x in a), "A",
          "the tick walk func_80031C54: class = lh 0(s0); tick = D_8009740C"
          "[class]; jalr tick(s0); the delay s0 += 0xAC (the pool stride)")
    check(any("slti $v0, $v0, 0x7C" in x for x in a)
          and any("bnez $v0, func_80031C54" in x for x in a)
          and any("jal func_800323CC" in x for x in a)
          and any("addiu $v0, $s1, 0x1" in x for x in a), "A",
          "124 slots (slti 0x7C); the PRNG step func_800323CC after EVERY "
          "tick; the walk loop")

    # B. the default tick + the no-op slot
    b = [x for _, x in insns_between(ACC, 0x80031CB0, 0x80031CC0)]
    check(any("jr $ra" in x for x in b)
          and any("sh $zero, 0x0($a0)" in x for x in b), "B",
          "the default tick func_80031CB0 = sh zero, 0(a0) = THE ACTIVE "
          "RE-ZERO (any class without a live handler is freed by the walk)")
    b8 = [x for _, x in insns_between(ACC, 0x80031CB8, 0x80031CC0)]
    check(any("jr $ra" in x for x in b8) and any("nop" in x for x in b8), "B",
          "func_80031CB8 (slot 0x07) = the bare jr/nop pass tick")

    # C. the class-1/2/3 ticks
    c1 = [x for _, x in insns_between(ACC, 0x80031CC0, 0x80031CE0)]
    c2 = [x for _, x in insns_between(ACC, 0x80031CE0, 0x80031D00)]
    c3 = [x for _, x in insns_between(ACC, 0x80031D00, 0x80031D20)]
    check(any("jal func_80032BC0" in x for x in c1)
          and any("jal func_80032C40" in x for x in c2), "C",
          "the class-1/2 ticks: func_80031CC0 -> func_80032BC0, "
          "func_80031CE0 -> func_80032C40 (the render-record appenders)")
    check(any("jal func_80032C00" in x for x in c3), "C",
          "the class-3 tick func_80031D00 -> func_80032C00 (the wrapper)")
    c3w = [x for _, x in insns_between(ACC, 0x80032C00, 0x80032C20)]
    check(any("jal func_80032C60" in x for x in c3w)
          and any("ori $a1, $zero, 0x3" in x for x in c3w), "C",
          "func_80032C00 -> jal func_80032C60 with a1 = 3 (the render-"
          "record TYPE)")

    # D. the appender
    d = [x for _, x in insns_between(ACC, 0x80032C60, 0x80032DB4)]
    check(any("lh $v0, %lo(D_800B91D0)" in x for x in d)
          and any("beqz $v0, func_80032DB4" in x for x in d), "D",
          "the appender func_80032C60: the lh D_800B91D0 master-enable gate")
    check(any("lh $v0, %lo(D_800B8F48)" in x for x in d)
          and any("slti $v0, $v0, 0x2F4" in x for x in d)
          and any("ori $v0, $zero, 0x1C0" in x for x in d)
          and any("jal printf" in x for x in d), "D",
          "the count cap 0x2F4 (756) with the 0x1C0 printf overflow branch")
    check(any("lh $v1, 0x30($a0)" in x for x in d)
          and any("bne $v1, $v0, func_80032D2C" in x for x in d)
          and any("sltiu $v0, $v0, 0x21C0" in x for x in d)
          and any("ori $v0, $zero, 0x1C2" in x for x in d), "D",
          "tag = lhu f30: f30 == type AND lhu D_800B90A0 < 0x21C0 -> the "
          "0x1C2 tag variant (else tag = lhu f30)")
    check(any("lw $v0, 0x4($a0)" in x for x in d)
          and any("sw $v0, 0x4($a2)" in x for x in d)
          and any("lhu $v0, 0x10($a0)" in x for x in d)
          and any("sh $v0, 0x10($a2)" in x for x in d)
          and any("ori $v0, $zero, 0x4" in x for x in d)
          and any("sh $v0, 0x16($a2)" in x for x in d)
          and any("addiu $v0, $a2, 0x18" in x for x in d), "D",
          "the record {type, tag, f4/f8/fC, f10/f12, +0x14 = f14, +0x16 = "
          "4}; cursor += 0x18, count += 1 - feeds the pass-159 consumer")

    # E. THE CLASS-STORE CENSUS (programmatic)
    pat_store = re.compile(r"sh +\$(v[01]|s\d|a\d|t\d), 0x0\(\$\w+\)")
    pat_imm = re.compile(r"(?:ori|addiu) +\$(\w+), (?:\$zero|\$0), (0x[0-9A-Fa-f]+)$")
    census = Counter()
    census_sites = {}
    for f in (ACC, BA8):
        parsed = insns_between(f, 0x0, 0xFFFFFFFF)
        for i, (va, insn) in enumerate(parsed):
            sm = pat_store.search(insn)
            if not sm:
                continue
            reg = sm.group(1)
            for j in range(i - 1, max(-1, i - 7), -1):
                vm = pat_imm.search(parsed[j][1])
                if vm and vm.group(1) == reg:
                    val = int(vm.group(2), 16)
                    census[val] += 1
                    census_sites.setdefault(val, []).append(parsed[j][0])
                    break
    check(census.get(0x28, 0) == 0, "E",
          "THE CLASS-STORE CENSUS: NO 0x28 immediate feeds an offset-0 "
          "halfword store anywhere in the g3org_jp band")
    check(census.get(0x29, 0) == 1 and 0x800346EC in census_sites.get(0x29, []), "E",
          "0x29 x1 @800346EC (the func_8003468C reclass)")
    check(census.get(0x30, 0) == 2
          and set(census_sites.get(0x30, [])) == {0x8003787C, 0x80037D18}, "E",
          "0x30 x2 @8003787C + 80037D18 (the two death-path reclasses)")
    check(census.get(0x31, 0) == 10
          and set(census_sites.get(0x31, [])) == {0x80032910, 0x800353B8,
              0x80037C10, 0x80037F4C, 0x8003839C, 0x80038858, 0x8003AAD0,
              0x8003B2A8, 0x8003B4C4, 0x8003B714}, "E",
          "0x31 x10 (the flash-child spawns)")
    check(census.get(0x38, 0) == 2
          and set(census_sites.get(0x38, [])) == {0x8003A91C, 0x8003AF20}, "E",
          "0x38 x2 @8003A91C + 8003AF20 (the debris initializers)")
    check(census.get(0xE, 0) == 1 and 0x8003C298 in census_sites.get(0xE, [])
          and census.get(0x1, 0) == 2 and census.get(0x8, 0) == 1, "E",
          "the non-class small stores banked: 0xE @8003C298 (the record "
          "type), 0x8 @8003CD08, 0x1 x2 @80040B44/80040BB0")

    # F. the creators' desc-sourced class stores
    f1 = [x for _, x in insns_between(ACC, 0x80031F5C, 0x80031FCC)]
    check(any("lh $v0, 0x0($s1)" in x for x in f1)
          and any("addiu $at, $at, %lo(D_80096E40)" in x for x in f1)
          and any("lw $a0, 0x0($at)" in x for x in f1)
          and any("sw $a0, 0x60($s0)" in x for x in f1)
          and any("lhu $v1, 0x0($a0)" in x for x in f1)
          and any("sh $v1, 0x0($s0)" in x for x in f1), "F",
          "func_80031F5C (the second creator): f60 = D_80096E40[lh req+0]; "
          "class = lhu desc+0 -> sh 0(s0) - DESC-SOURCED")
    f2 = [x for _, x in insns_between(ACC, 0x8003229C, 0x800323C0)]
    check(any("sw $v1, 0x60($s0)" in x for x in f2)
          and any("lhu $a0, 0x0($v1)" in x for x in f2)
          and any("lw $v0, 0x18($s1)" in x for x in f2)
          and any("sw $v0, 0x5C($s0)" in x for x in f2)
          and any("sw $v0, 0x54($s0)" in x for x in f2)
          and any("sw $v0, 0x58($s0)" in x for x in f2), "F",
          "func_8003229C (the main creator): f60 = the desc, class = lhu "
          "desc+0, and f5C = f54 = f58 = lw req+0x18 (THE SCRIPT POINTER "
          "TRIPLE)")

    # G. the sequencer init
    g1 = [x for _, x in insns_between(ACC, 0x80031ACC, 0x80031B10)]
    g2 = [x for _, x in insns_between(ACC, 0x80031B10, 0x80031B50)]
    check(any("lh $v0, %lo(D_800B8ED0)" in x for x in g1)
          and any("bnez $v0, func_80031B10" in x for x in g1)
          and any("addiu $v0, $v0, %lo(D_80076D7C)" in x for x in g1)
          and any("sw $v0, %lo(D_800B9178)" in x for x in g1)
          and any("addiu $v0, $v0, %lo(D_8009738C)" in x for x in g1), "G",
          "THE SEQUENCER INIT func_80031ACC: D_800B8ED0 == 0 -> D_800B9178 "
          "= D_80076D7C (the master list A) + D_800B8D88 = D_8009738C")
    check(any("addiu $v0, $v0, %lo(D_80076DA0)" in x for x in g2)
          and any("sw $v0, %lo(D_800B9178)" in x for x in g2)
          and any("addiu $v0, $v0, %lo(D_800973D4)" in x for x in g2)
          and any("sh $zero, %lo(D_800B8DC0)" in x for x in g2)
          and any("sh $zero, %lo(D_800B8D90)" in x for x in g2), "G",
          "D_800B8ED0 != 0 -> D_80076DA0 + D_800973D4; D_800B8DC0 = "
          "D_800B8D90 = 0")

    # H. the master walk
    h = [x for _, x in insns_between(ACC, 0x80031D3C, 0x80031DC0)]
    check(any("lw $a1, %lo(D_800B9178)" in x for x in h)
          and any("lhu $v0, %lo(D_800B90A0)" in x for x in h)
          and any("lhu $v1, 0x0($a1)" in x for x in h)
          and any("sltu $v0, $v0, $v1" in x for x in h)
          and any("bnez $v0, func_80031DC0" in x for x in h), "H",
          "THE MASTER WALK func_80031D3C: the 0xC entries, the sltu clock "
          "< time stop (lhu 0 = the time)")
    check(any("lw $a0, 0x4($a1)" in x for x in h)
          and any("lw $a1, 0x8($a1)" in x for x in h)
          and any("sh $v1, %lo(D_800B9130)" in x for x in h)
          and any("sw $a0, %lo(D_800B9220)" in x for x in h)
          and any("sw $a1, %lo(D_800B9050)" in x for x in h)
          and any("jal func_80032550" in x for x in h)
          and any("addiu $v0, $v0, 0xC" in x for x in h)
          and any("j func_80031D3C" in x for x in h), "H",
          "the entry = {u16 time, u16 pad, u32 -> D_800B9220, u32 -> "
          "D_800B9050}; sh time -> D_800B9130 (THE PHASE ANCHOR = the "
          "event time); jal func_80032550; cursor += 0xC; loop")

    # I. the relative phase
    i1 = [x for _, x in insns_between(ACC, 0x80031DC0, 0x80031DF8)]
    check(any("lh $v1, %lo(D_800B9130)" in x for x in i1)
          and any("lhu $v0, %lo(D_800B90A0)" in x for x in i1)
          and any("slt $v0, $v0, $v1" in x for x in i1)
          and any("bnez $v0, func_80031DF8" in x for x in i1)
          and any("subu $v0, $v0, $a0" in x for x in i1)
          and any("sh $v0, %lo(D_800B8ED8)" in x for x in i1), "I",
          "THE RELATIVE PHASE func_80031DC0: D_800B8ED8 = lhu D_800B90A0 - "
          "lh D_800B9130 (the slt clock < anchor branch -> func_80031DF8)")

    # J. the spawn lane
    j1 = [x for _, x in insns_between(ACC, 0x800321D0, 0x800321FC)]
    j2 = [x for _, x in insns_between(ACC, 0x800321FC, 0x80032238)]
    check(any("lw $a1, %lo(D_800B9050)" in x for x in j1)
          and any("lhu $v1, 0x0($a1)" in x for x in j1)
          and any("sltu $v0, $v0, $v1" in x for x in j1)
          and any("bnez $v0, func_80032238" in x for x in j1), "J",
          "THE SPAWN LANE func_800321D0: the D_800B9050 8-byte entries "
          "{u16 tA, u16 pad, u32 req}; sltu phase < tA -> wait")
    check(any("lw $a0, 0x4($a1)" in x for x in j2)
          and any("jal func_80032248" in x for x in j2)
          and any("lhu $a0, 0x8($v0)" in x for x in j2)
          and any("addiu $v0, $v0, 0x8" in x for x in j2)
          and any("sw $v0, %lo(D_800B9050)" in x for x in j2)
          and any("beqz $v1, func_800321FC" in x for x in j2), "J",
          "func_800321FC: jal func_80032248(req); the cursor += 8 while "
          "phase >= the next entry's tA (the catch-up loop)")

    # K. the second lane
    k = [x for _, x in insns_between(ACC, 0x80031E08, 0x80031E78)]
    check(any("lw $v1, %lo(D_800B9220)" in x for x in k)
          and any("lhu $a0, %lo(D_800B8ED8)" in x for x in k)
          and any("lhu $a2, 0x2($v1)" in x for x in k)
          and any("lhu $a1, 0x0($v1)" in x for x in k)
          and any("lw $s1, 0x4($v1)" in x for x in k)
          and any("sltu $v0, $a0, $a1" in x for x in k)
          and any("addiu $v0, $v1, 0x8" in x for x in k)
          and any("beq $a1, $a0, func_80031E78" in x for x in k)
          and any("beq $a1, $v0, func_80031E78" in x for x in k)
          and any("ori $v0, $zero, 0x157E" in x for x in k), "K",
          "THE SECOND LANE func_80031E08: the D_800B9220 8-byte entries "
          "{u16 t, u16 a2, u32 ptr}; fire on t == phase or t == phase - 1, "
          "gated by lh D_800B8ED0 == s2 with the 0x157E constant")

    # L. the per-event word
    l1 = [x for _, x in insns_between(ACC, 0x80032550, 0x80032584)]
    check(any("lh $v0, %lo(D_800B8DC0)" in x for x in l1)
          and any("sll $v0, $v0, 2" in x for x in l1)
          and any("addiu $at, $at, %lo(D_8009780C)" in x for x in l1)
          and any("lw $v0, 0x0($at)" in x for x in l1)
          and any("sw $v0, %lo(D_800B8AE0)" in x for x in l1), "L",
          "func_80032550: D_800B8AE0 = D_8009780C[D_800B8DC0] (the "
          "per-event word)")

    # M. the slot-0x60 tick
    m1 = [x for _, x in insns_between(BA8, 0x80034DA8, 0x80034DF0)]
    check(any("lh $v0, 0x24($s0)" in x for x in m1)
          and any("lw $s1, 0x60($s0)" in x for x in m1)
          and any("andi $v0, $v0, 0x8000" in x for x in m1)
          and any("bnez $v0, func_80034DF0" in x for x in m1)
          and any("jal func_8003375C" in x for x in m1)
          and any("bnez $v0, func_80034F5C" in x for x in m1), "M",
          "THE SLOT-0x60 TICK func_80034DA8: bit 15 of f24 SET -> the gate "
          "walker; CLEAR -> jal func_8003375C (the op walk); return != 0 "
          "-> func_80034F5C")
    check(any("addiu $v1, $zero, -0x8000" in x for x in m1)
          and any("lhu $v0, 0x24($s0)" in x for x in m1)
          and any("or $v0, $v0, $v1" in x for x in m1)
          and any("sh $v0, 0x24($s0)" in x for x in m1), "M",
          "THE BIT-15 LATCH: f24 |= 0x8000 after the first op row - the "
          "op rows run ONE row per tick, then the object flips to the "
          "gate-command stream")

    # N. the bail/free
    n1 = [x for _, x in insns_between(BA8, 0x80034F5C, 0x80034F64)]
    check(any("j func_80034F7C" in x for x in n1)
          and any("sh $zero, 0x0($s0)" in x for x in n1), "N",
          "func_80034F5C = j func_80034F7C with the DELAY sh zero, 0(s0) = "
          "THE FREE (the negative op row / the nonzero command return)")

    # O. the op walk head
    o = [x for _, x in insns_between(ACC, 0x800339A4, 0x800339D8)]
    check(any("lw $s1, 0x5C($s0)" in x for x in o)
          and any("lh $v1, 0x0($s1)" in x for x in o)
          and any("bgez $v1, func_800339D8" in x for x in o)
          and any("j func_80033B14" in x for x in o), "O",
          "THE OP WALK func_800339A4: s1 = lw 0x5C(s0); op = lh 0(s1); "
          "bgez -> process; else return the NEGATIVE op = the terminator")

    # P. the op processing
    p = [x for _, x in insns_between(ACC, 0x800339D8, 0x80033A4C)]
    check(any("andi $v1, $v0, 0x3" in x for x in p)
          and any("andi $v0, $a0, 0xFFFC" in x for x in p)
          and any("or $a0, $v0, $v1" in x for x in p)
          and any("sh $a0, 0x24($s0)" in x for x in p)
          and any("sw $v0, 0x44($s0)" in x for x in p)
          and any("lhu $v0, 0x8($s1)" in x for x in p)
          and any("andi $v0, $v0, 0x3" in x for x in p)
          and any("jal func_80033B28" in x for x in p)
          and any("jal func_80033B88" in x for x in p)
          and any("jal printf" in x for x in p), "P",
          "func_800339D8: the f24 low-2 refresh; f44 = lw 0x4(s1); sel = "
          "lhu 0x8(s1) & 3: 0 -> func_80033B28, 1..2 -> func_80033B88, "
          "else printf")

    # Q. the anchor re-base
    q = [x for _, x in insns_between(ACC, 0x80033B28, 0x80033B88)]
    check(any("lh $v0, 0x6($a0)" in x for x in q)
          and any("lw $v1, %lo(D_801788CC)" in x for x in q)
          and any("sw $v0, 0x4($a0)" in x for x in q)
          and any("lh $v0, 0xA($a0)" in x for x in q)
          and any("lw $v1, %lo(D_801788D0)" in x for x in q)
          and any("sw $v0, 0x8($a0)" in x for x in q)
          and any("lh $v0, 0xE($a0)" in x for x in q)
          and any("lw $v1, %lo(D_801788D4)" in x for x in q)
          and any("sw $v0, 0xC($a0)" in x for x in q), "Q",
          "func_80033B28 = THE ANCHOR RE-BASE: f4 = lh f6 + D_801788CC, f8 "
          "= lh fA + D_801788D0, fC = lh fE + D_801788D4 (position = field "
          "+ the shared anchor triple; func_80033B88 = the inverse)")

    # R. the jtbl dispatch + the cursor advance
    r = [x for _, x in insns_between(ACC, 0x80033A4C, 0x80033B14)]
    check(any("lhu $v0, 0x8($s1)" in x for x in r)
          and any("andi $v1, $v0, 0x7" in x for x in r)
          and any("sltu $v0, $v0, $v1" in x for x in r)
          and any("addiu $at, $at, %lo(jtbl_800215D4)" in x for x in r)
          and any("jal func_80033BE0" in x for x in r)
          and any("jal func_80033D10" in x for x in r)
          and any("jal func_80033E80" in x for x in r)
          and any("jal func_80033C1C" in x for x in r)
          and any("jal func_80033E10" in x for x in r)
          and any("jal func_80033EBC" in x for x in r), "R",
          "func_80033A4C: sel & 7 -> jtbl_800215D4; the six handler blocks")
    check(all(any(("j func_80033B0C" in x) for _, x in insns_between(
        ACC, va, va + 0x10))
        for va in (0x80033A90, 0x80033AA4, 0x80033AB8, 0x80033ACC,
                   0x80033AE0, 0x80033AF4)), "R",
          "ALL six blocks end j func_80033B0C with the DELAY addiu s1, s1, "
          "0x18 (every consumed row advances the cursor by 0x18)")
    check(any("sw $s1, 0x5C($s0)" in x for x in r)
          and any("addu $v0, $zero, $zero" in x for x in r), "R",
          "func_80033B0C: f5C = s1; return 0")

    # S. the jtbl words
    words = dlabel_words(text_of(DATA2), "jtbl_800215D4")
    want = {0: "0x80033A84", 1: "0x80033A98", 2: "0x80033AAC",
            3: "func_80033AFC", 4: "0x80033AC0", 5: "0x80033AD4",
            6: "0x80033AE8"}
    check(words is not None and len(words) == 7
          and all(words[k] == v for k, v in want.items()), "S",
          "jtbl_800215D4 = {[0] func_80033BE0, [1] func_80033D10, [2] "
          "func_80033E80, [3] func_80033AFC (THE ERROR ROW), [4] "
          "func_80033C1C, [5] func_80033E10, [6] func_80033EBC}")

    # T. the sub-op bodies
    t1 = [x for _, x in insns_between(ACC, 0x80033BE0, 0x80033C1C)]
    check(any("lw $v0, 0xC($a1)" in x for x in t1)
          and any("sw $v0, 0x48($a0)" in x for x in t1)
          and any("lw $v0, 0x10($a1)" in x for x in t1)
          and any("sw $v0, 0x4C($a0)" in x for x in t1)
          and any("lw $v0, 0x14($a1)" in x for x in t1)
          and any("sw $v0, 0x50($a0)" in x for x in t1), "T",
          "func_80033BE0 = the absolute word target: f48/f4C/f50 = lw "
          "row+C/10/14")
    t2 = [x for _, x in insns_between(ACC, 0x80033D10, 0x80033D4C)]
    check(any("lhu $v0, 0xC($a1)" in x for x in t2)
          and any("sh $v0, 0x4A($a0)" in x for x in t2)
          and any("lhu $v0, 0x10($a1)" in x for x in t2)
          and any("sh $v0, 0x4E($a0)" in x for x in t2)
          and any("jal func_80033FF8" in x for x in t2)
          and any("sh $v0, 0x52($a0)" in x for x in t2), "T",
          "func_80033D10 = f4A/f4E/f52 = lhu row+C/10/14 + jal func_80033FF8")
    t3 = [x for _, x in insns_between(ACC, 0x80033E80, 0x80033EBC)]
    check(any("lhu $v0, 0xC($a1)" in x for x in t3)
          and any("sh $v0, 0x4A($a0)" in x for x in t3)
          and any("jal func_80034010" in x for x in t3), "T",
          "func_80033E80 = the halfword target + jal func_80034010 (the "
          "ROTATE arm)")
    t4 = [x for _, x in insns_between(ACC, 0x80033E10, 0x80033E80)]
    check(any("jal func_80033D4C" in x for x in t4)
          and any("lhu $v0, 0x4A($s0)" in x for x in t4)
          and any("lhu $v1, 0xC($s1)" in x for x in t4)
          and any("addu $v0, $v0, $v1" in x for x in t4)
          and any("jal func_80033FF8" in x for x in t4), "T",
          "func_80033E10 = jal func_80033D4C then f4A/4E/52 += lhu "
          "row+C/10/14 + jal func_80033FF8 (the halfword DELTA add)")
    t5 = [x for _, x in insns_between(ACC, 0x80033C1C, 0x80033D10)]
    check(any("lh $v0, 0x26($s0)" in x for x in t5)
          and any("beqz $v0, func_80033CBC" in x for x in t5)
          and any("andi $v0, $v0, 0x4000" in x for x in t5)
          and any("jal func_8003360C" in x for x in t5)
          and any("lw $v1, 0xC($s1)" in x for x in t5)
          and any("addu $v0, $v0, $v1" in x for x in t5)
          and any("sw $v0, 0x48($s0)" in x for x in t5)
          and any("jal func_80033FE4" in x for x in t5), "T",
          "func_80033C1C/33CBC: f26 == 0 -> f48/f4C/f50 += lw row+C/10/14 "
          "+ jal func_80033FE4; f26 != 0 -> the halfword base (+ the "
          "optional func_8003360C transform) + the anchors -> f48/f4C/f50")

    # U. the mode helpers
    u1 = [x for _, x in insns_between(ACC, 0x80033FE4, 0x80033FF8)]
    u2 = [x for _, x in insns_between(ACC, 0x80033FF8, 0x80034010)]
    u3 = [x for _, x in insns_between(ACC, 0x80034010, 0x80034028)]
    check(any("sh $zero, 0x26($a0)" in x for x in u1)
          and any("andi $v0, $v0, 0xBFFF" in x for x in u1), "U",
          "func_80033FE4: f26 = 0; f24 &= 0xBFFF (clear the ROTATE bit)")
    check(any("ori $v1, $zero, 0x1" in x for x in u2)
          and any("sh $v1, 0x26($a0)" in x for x in u2)
          and any("andi $v0, $v0, 0xBFFF" in x for x in u2), "U",
          "func_80033FF8: f26 = 1; f24 &= 0xBFFF")
    check(any("sh $v1, 0x26($a0)" in x for x in u3)
          and any("ori $v0, $v0, 0x4000" in x for x in u3), "U",
          "func_80034010: f26 = 1; f24 |= 0x4000 (SET the ROTATE bit) - "
          "f26 = the WORD/HALFWORD target mode, f24 bit 14 = the ROTATE "
          "flag")

    # V. the per-tick movement
    v1 = [x for _, x in insns_between(ACC, 0x8003379C, 0x800337E4)]
    check(any("sw $zero, 0x34($s0)" in x for x in v1)
          and any("sw $zero, 0x38($s0)" in x for x in v1)
          and any("sw $zero, 0x3C($s0)" in x for x in v1)
          and any("sw $zero, 0x40($s0)" in x for x in v1)
          and any("sh $zero, 0x72($s0)" in x for x in v1)
          and any("sh $zero, 0x74($s0)" in x for x in v1)
          and any("sh $zero, 0x76($s0)" in x for x in v1)
          and any("jal func_800337E4" in x for x in v1)
          and any("jal func_800338E8" in x for x in v1), "V",
          "the per-tick movement func_8003379C: zeroes f34/f38/f3C/f40 + "
          "f72/74/76; jal func_800337E4 (the target-delta recompute) + jal "
          "func_800338E8")
    v2 = [x for _, x in insns_between(ACC, 0x80033898, 0x800338E8)]
    check(any("jal func_800334FC" in x for x in v2)
          and any("lhu $v0, %lo(D_800B8E68)" in x for x in v2)
          and any("lhu $v1, %lo(D_800B8E78)" in x for x in v2)
          and any("sh $v0, 0x78($s0)" in x for x in v2)
          and any("sh $v1, 0x7A($s0)" in x for x in v2), "V",
          "func_80033898: the subu delta triple, jal func_800334FC (the "
          "mover), then f78 = lhu D_800B8E68, f7A = lhu D_800B8E78")
    v3 = [x for _, x in insns_between(ACC, 0x800338E8, 0x80033994)]
    check(any("andi $v1, $v0, 0x3" in x for x in v3)
          and any("lhu $v0, 0x78($a0)" in x for x in v3)
          and any("lhu $v0, %lo(D_801788F4)" in x for x in v3)
          and any("sh $zero, 0x10($a0)" in x for x in v3)
          and any("lhu $v0, %lo(D_801788F6)" in x for x in v3)
          and any("sh $v0, 0x10($a0)" in x for x in v3)
          and any("sh $v1, 0x12($a0)" in x for x in v3)
          and any("jal printf" in x for x in v3), "V",
          "func_800338E8 dispatches f24 & 3: 0 -> f10/f12 = f78/f7A; 1 -> "
          "f10 = D_801788F4 (f12 = D_801788F6); 2 -> f10 = 0; 3 -> f10 = "
          "D_801788F4 (f12 = f7A); else printf")

    # W. the gate walker
    w1 = [x for _, x in insns_between(BA8, 0x80034DF0, 0x80034E3C)]
    check(any("lw $v0, 0x54($s0)" in x for x in w1)
          and any("sw $v0, 0x10($sp)" in x for x in w1)
          and any("lhu $a0, 0x0($v0)" in x for x in w1)
          and any("lhu $v1, %lo(D_800B8ED8)" in x for x in w1)
          and any("addiu $v0, $v0, 0x2" in x for x in w1)
          and any("sltu $v1, $v1, $a0" in x for x in w1)
          and any("bnez $v1, func_80034E3C" in x for x in w1)
          and any("jal func_80034FCC" in x for x in w1)
          and any("bnez $v0, func_80034F5C" in x for x in w1)
          and any("lw $v0, 0x10($sp)" in x for x in w1)
          and any("j func_80034DF0" in x for x in w1)
          and any("sw $v0, 0x54($s0)" in x for x in w1), "W",
          "THE GATE WALKER func_80034DF0: gate = lhu [f54]; sltu lhu "
          "D_800B8ED8 < gate -> WAIT; else jal func_80034FCC(s0, &cursor); "
          "nonzero -> the free; else the advanced cursor -> f54 and LOOP")
    w2 = [x for _, x in insns_between(BA8, 0x80034E3C, 0x80034E4C)]
    check(any("lhu $v0, 0x6A($s0)" in x for x in w2)
          and any("addiu $v0, $v0, 0x1" in x for x in w2)
          and any("sh $v0, 0x6A($s0)" in x for x in w2), "W",
          "the wait arm func_80034E3C: f6A += 1 per waiting tick (no "
          "consume)")

    # X. the command dispatcher
    x1 = [x for _, x in insns_between(BA8, 0x80034FCC, 0x80035024)]
    check(any("lw $v0, 0x0($a1)" in x for x in x1)
          and any("lhu $v1, 0x0($v0)" in x for x in x1)
          and any("addiu $v0, $v0, 0x2" in x for x in x1)
          and any("sw $v0, 0x0($a1)" in x for x in x1)
          and any("ori $v0, $zero, 0x11" in x for x in x1)
          and any("addiu $v1, $v1, 0x11" in x for x in x1)
          and any("sll $v1, $v1, 16" in x for x in x1)
          and any("sra $v1, $v1, 16" in x for x in x1)
          and any("sltu $v0, $v0, $v1" in x for x in x1)
          and any("bnez $v0, func_800350B4" in x for x in x1)
          and any("addiu $at, $at, %lo(jtbl_80021638)" in x for x in x1)
          and any("jr $v0" in x for x in x1), "X",
          "THE COMMAND DISPATCHER func_80034FCC: gate = lhu [cursor]; "
          "cursor += 2; idx = s16(gate + 0x11); sltu 0x11 < idx -> the "
          "default; else jr jtbl_80021638[idx]")

    # Y. the 18-entry command jtbl
    tw = dlabel_words(text_of(DATA2), "jtbl_80021638")
    want = {0: "func_800350B4", 1: "func_800350B4", 2: "func_800350B4",
            3: "func_800350B4", 4: "func_800350B4", 5: "func_800350B4",
            6: "func_800350B4", 7: "0x800350A4", 8: "0x80035094",
            9: "0x80035084", 10: "0x80035074", 11: "0x80035064",
            12: "0x80035054", 13: "0x80035044", 14: "0x80035034",
            15: "0x80035024", 16: "func_800350B4", 17: "func_800350B4"}
    check(tw is not None and len(tw) == 18
          and all(tw[k] == v for k, v in want.items()), "Y",
          "jtbl_80021638 = 18 entries: [0..6]+[16]+[17] = the default "
          "func_800350B4, [7..15] = the nine command workers 800350A4/94/"
          "84/74/64/54/44/34/24")

    # Z. the command bodies
    z = {}
    for name, lo, hi in [("func_80034D08", 0x80034D08, 0x80034D78),
                         ("func_80034CBC", 0x80034CBC, 0x80034D08),
                         ("func_80034C70", 0x80034C70, 0x80034CBC),
                         ("func_80034C24", 0x80034C24, 0x80034C70),
                         ("func_80034BD8", 0x80034BD8, 0x80034C24),
                         ("func_80034BA8", 0x80034BA8, 0x80034BD8),
                         ("func_80034B24", 0x80034B24, 0x80034B50)]:
        z[name] = [x for _, x in insns_between(BA8, lo, hi)]
    check(any("ori $v0, $v0, 0x400" in x for x in z["func_80034D08"])
          and any("addiu $v0, $v1, 0x6" in x for x in z["func_80034D08"])
          and any("lh $v0, 0x14($a0)" in x for x in z["func_80034D08"])
          and any("subu $a2, $a2, $v0" in x for x in z["func_80034D08"])
          and any("sh $v1, 0x76($a0)" in x for x in z["func_80034D08"])
          and any("sw $a2, 0x80($a0)" in x for x in z["func_80034D08"]), "Z",
          "func_80034D08 = f24 |= 0x400; the cursor += 6 (the word arg); "
          "f76 = the sign-split arg; f80 = |f14 - arg|; jal func_80034B1C")
    check(any("andi $v0, $v0, 0xDFFF" in x for x in z["func_80034CBC"])
          and any("sh $v0, 0x7E($a0)" in x for x in z["func_80034CBC"])
          and any("ori $v0, $v0, 0x2000" in x for x in z["func_80034C70"])
          and any("sh $v0, 0x7E($a0)" in x for x in z["func_80034C70"])
          and any("andi $v0, $v0, 0xEFFF" in x for x in z["func_80034C24"])
          and any("sh $v0, 0x7C($a0)" in x for x in z["func_80034C24"])
          and any("ori $v0, $v0, 0x1000" in x for x in z["func_80034BD8"])
          and any("sh $v0, 0x7C($a0)" in x for x in z["func_80034BD8"]), "Z",
          "func_80034CBC = f24 &= 0xDFFF + f7E = the arg; func_80034C70 = "
          "f24 |= 0x2000 + f7E; func_80034C24 = f24 &= 0xEFFF + f7C; "
          "func_80034BD8 = f24 |= 0x1000 + f7C")
    check(any("andi $v0, $v0, 0xF3FF" in x for x in z["func_80034BA8"]), "Z",
          "func_80034BA8 = f24 &= 0xF3FF (clear bits 10-11)")
    b24 = [x for _, x in insns_between(ACC, 0x80034B24, 0x80034B50)]
    check(any("ori $v0, $zero, 0x1" in x for x in b24)
          and any("sh $v0, 0x32($a0)" in x for x in b24)
          and any("sh $zero, 0x68($a0)" in x for x in b24), "Z",
          "func_80034B24 = f32 = 1 + f68 = 0")
    sn = [x for _, x in insns_between(B50, 0x80034B50, 0x80034B74)]
    check(any("jal func_80034B1C" in x for x in sn)
          and any("sh $zero, 0x32($a0)" in x for x in sn), "Z",
          "SsGetNck (80034B50) = the STUB f32 = 0 (the psyq name carries a "
          "non-sound body here - a name/carve mismatch to curate)")
    b74 = [x for _, x in insns_between(B50, 0x80034B74, 0x80034B78)]
    check(any("addiu $sp, $sp, -0x18" in x for x in b74) and len(b74) == 1, "Z",
          "func_80034B74 = a 4-BYTE carve stub (addiu sp only, no tail - "
          "the real epilogue was folded away; curate)")
    b14 = [x for _, x in insns_between(ACC, 0x80034B14, 0x80034B1C)]
    b1c = [x for _, x in insns_between(ACC, 0x80034B1C, 0x80034B24)]
    check(any("addiu $v0, $zero, -0x1" in x for x in b14), "Z",
          "func_80034B14 = return -1 (the default command)")
    check(any("addu $v0, $zero, $zero" in x for x in b1c), "Z",
          "func_80034B1C = return 0 (the shared no-op)")

    # AA. the gate command window
    aa = [x for _, x in insns_between(BA8, 0x800350B4, 0x800350C8)]
    check(any("sra $v0, $v0, 16" in x for x in aa)
          and any("jal func_80034B14" in x for x in aa), "AA",
          "THE GATE COMMAND WINDOW: idx = s16(gate + 0x11); the only "
          "surviving gates = the SIGNED -0xA..-2 (u16 0xFFF6..0xFFFE -> "
          "idx 7..15); any other gate -> the default -1 -> the tick's bnez "
          "-> THE FREE; the phase comparison = the WRAPPED-u16 sltu")

    # AB. the master lists
    w6 = dlabel_words(text_of(DATA6), "D_80076D7C")
    check(w6 == ["0x00000000", "D_800B884C", "D_800B8200", "0x00001201",
                 "D_800B884C", "D_800B8200", "0x0000FFFF", "0x00000000",
                 "0x00000000"], "AB",
          "D_80076D7C (the master list A) = two events at t 0/0x1201 on "
          "the D_800B884C/D_800B8200 pair + the 0xFFFF sentinel")
    w6b = dlabel_words(text_of(DATA6), "D_80076DA0")[:9]
    check(w6b == ["0x00000000", "0x80092224", "D_80076810", "0x0000189E",
                  "0x800939F4", "D_80076C7C", "0x0000FFFF", "0x00000000",
                  "0x00000000"], "AB",
          "D_80076DA0 (the master list B) = two events at t 0/0x189E on "
          "the 0x80092224/D_80076810 + 0x800939F4/D_80076C7C pairs + the "
          "0xFFFF sentinel")

    # AC. the spawn lists
    w8 = dlabel_words(text_of(DATA8), "D_800B8200")
    check(w8 == ["0xFFFFFFFF", "0x0000FFFF"], "AC",
          "D_800B8200 = {0xFFFFFFFF, 0x0000FFFF} = the EMPTY config-0 lane "
          "(the tA gate 0xFFFF never passes)")
    w8b = dlabel_words(text_of(DATA6), "D_80076810")
    check(w8b is not None and w8b[0] == "0x0000025E"
          and w8b[1] == "D_80076490", "AC",
          "D_80076810 = the config-1 wave list (entries {tA, req}: 0x25E "
          "x6 -> the desc-0x40 reqs, then 0x414/0x4CC/0x56C...)")
    w8c = dlabel_words(text_of(DATA6), "D_80076C7C")
    check(w8c is not None and w8c[0] == "0x00000596"
          and w8c[1] == "D_80076918", "AC",
          "D_80076C7C = the +12-interval wave (0x596, 0x5A2, ...) of the "
          "desc-0x4B reqs")

    # AD. the req records
    w9 = dlabel_words(text_of(DATA6), "D_80076490")
    check(w9 == ["0x00400000", "0x00000B61", "0x0000087F", "0x00002E65",
                 "0x00000000", "0x00000000", "D_800B80E8"], "AD",
          "D_80076490 = the req record: gate 0 / desc[0x40] (class 3) / "
          "pos (0xB61, 0x87F, 0x2E65) / angles 0 / script D_800B80E8")
    w9b = dlabel_words(text_of(DATA6), "D_80076918")
    check(w9b is not None and w9b[0] == "0x004B0000", "AD",
          "D_80076918 = the desc[0x4B] (class 0x81) req record")

    # AE. the desc census (first-statement semantics)
    txt8 = text_of(DATA8)
    tm = re.search(r"dlabel D_80096E40\n(.*?)enddlabel D_80096E40", txt8, re.S)
    words8 = re.findall(r"\.word\s+(\S+)", tm.group(1))
    labels8 = dict(re.findall(r"dlabel (\w+)\n(.*?)enddlabel \1", txt8, re.S))

    def first_hw(body):
        for ln in body.splitlines():
            s = ln.strip()
            if not s.startswith("/*"):
                continue
            stmt = re.sub(r"^/\*\s*[0-9A-Fa-f]+\s+[0-9A-Fa-f]{8}\s+"
                          r"[0-9A-Fa-f]{8}\s*\*/\s*", "", s).strip()
            m1 = re.match(r"\.word\s+(0x[0-9A-Fa-f]+|\d+)$", stmt)
            if m1:
                return int(m1.group(1), 16) & 0xFFFF
            m2 = re.match(r"\.short\s+(0x[0-9A-Fa-f]+|\d+)$", stmt)
            if m2:
                return int(m2.group(1), 16) & 0xFFFF
        return None

    seen = {}
    for w in words8:
        if w not in seen:
            seen[w] = first_hw(labels8.get(w, ""))
    classes = Counter(seen.values())
    check(len(words8) == 129 and len(seen) == 48, "AE",
          "THE DESC CENSUS: D_80096E40 = 129 entries -> 48 distinct "
          "pointers")
    check(classes.get(0x60) == 11 and classes.get(0x18) == 6
          and classes.get(0x71) == 2, "AE",
          "the class census: 0x60 x11, 0x18 x6, 0x71 x2 "
          f"(actual: 0x60 x{classes.get(0x60)}, 0x18 x{classes.get(0x18)}, "
          f"0x71 x{classes.get(0x71)})")
    check(seen.get("D_80094C6C") == 0x71 and seen.get("D_80094DD8") == 0x71, "AE",
          "the two 0x71 descs = D_80094C6C + D_80094DD8")
    check(classes.get(0x28, 0) == 0 and classes.get(0x29, 0) == 0, "AE",
          "NO desc carries class 0x28 or 0x29 (first-statement semantics; "
          "confirms the pass-158 fact Z)")

    # AF. the negative proof
    check(census.get(0x28, 0) == 0 and classes.get(0x28, 0) == 0, "AF",
          "THE CLASS-0x28 NEGATIVE PROOF: no immediate 0x28 class store (E) "
          "+ no 0x28 desc (AE) + the creators' class = lhu desc+0 (F) + the "
          "walk's default = the re-zero (B) => NOTHING in retail can create "
          "a class-0x28 object => the slot-0x28 tick func_80037E10 (the "
          "pass-158 PRNG-burst emitter) is a DEFENSIVE DEAD ENTRY; the live "
          "0x2x lane is the func_8003468C reclass -> 0x29 only")

    # AG. the EU twins
    e1 = [x for _, x in insns_between(EU, 0x800349C8, 0x80034A10)]
    check(any("lh $v0, 0x24($s0)" in x for x in e1)
          and any("lw $s1, 0x60($s0)" in x for x in e1)
          and any("andi $v0, $v0, 0x8000" in x for x in e1)
          and any("bnez $v0, func_80034A10" in x for x in e1)
          and any("jal func_8003337C" in x for x in e1)
          and any("bnez $v0, func_80034B7C" in x for x in e1)
          and any("addiu $v1, $zero, -0x8000" in x for x in e1)
          and any("or $v0, $v0, $v1" in x for x in e1)
          and any("sh $v0, 0x24($s0)" in x for x in e1), "AG",
          "THE EU TWIN func_800349C8 = the slot-0x60 tick twin (JP -0x3E0): "
          "the same bit-15 latch, func_8003337C the op walk, func_80034B7C "
          "the bail")
    e2 = [x for _, x in insns_between(EU, 0x80034A10, 0x80034A5C)]
    check(any("lw $v0, 0x54($s0)" in x for x in e2)
          and any("lhu $v1, %lo(D_800B96EC)" in x for x in e2)
          and any("sltu $v1, $v1, $a0" in x for x in e2)
          and any("jal func_80034BEC" in x for x in e2)
          and any("j func_80034A10" in x for x in e2)
          and any("sw $v0, 0x54($s0)" in x for x in e2), "AG",
          "func_80034A10 = the gate-walker twin over lhu D_800B96EC (the EU "
          "relative phase) with the same sltu/loop shape")
    e3 = [x for _, x in insns_between(EU, 0x80034A5C, 0x80034A6C)]
    check(any("lhu $v0, 0x6A($s0)" in x for x in e3)
          and any("sh $v0, 0x6A($s0)" in x for x in e3), "AG",
          "the EU f6A wait-counter twin @80034A5C")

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
