#!/usr/bin/env python3
"""pass 173 - THE SLOT ARRAY: D_801551B0 (fire 85's Next (1)) - the 4 x 0x8C
element array behind the +0x2A bit-split spawner: the delay-slot -0x8C row walk
(bits 3..0 -> E_3..E_0), the D_800B8D90 slot-index -> 140*slot row resolver, the
twin +0x88 state machines (func_8003574C / func_8003584C) over the two jump
tables, the func_80035A38 nibble decoder (weights 1000/84/10/1) accumulating
E_i+0x34, the second bit-split walk (func_80038C64), the D_800B90B0 demo-side
walks, the D_8017E048/D_801523C8 status fan-out, the slot initializer
(func_8004226C band), the D_80097D14 x3 param seeder, and the E_3 event driver.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. func_80035310/35344/353C4 = the bit-split spawner: the loop-back delay
     slot steps s1 by -0x8C => bit i of obj+0x2A reads the bank word at
     D_80155218 + i*0x8C (bits 3..0 -> +0x1A4/+0x118/+0x8C/+0x0) into
     child+0x4/8/0xC (the three parallel columns D_80155218/1C/20), then the
     class-0x31 reclass ritual (row 0x22, +0x26 = 0).
  B. THE E-ARRAY FRAME: the walkers pin the array to 4 elements x 0x8C at
     D_801551B0 (E_i = 0x801551B0 + i*0x8C, extent ..0x801553E0); the spawner's
     three columns = E_i+0x68/6C/70 (the position triple).
  C. THE SLOT-INDEX CHAIN: func_80035980 writes the slot to D_800B8D90 and
     calls func_8003574C(obj, E_i, s4); func_80035904 = the row resolver:
     slot*5 *7 <<2 = 140*slot + D_801551B0.
  D. func_8003574C = the +0x88 state machine over jtbl_800216E8
     [0x80035820, 0x80035790, 0x800357EC, 0x80035790, 0x800357EC]: state 0 /
     >4 escape = the obj+0x2E countdown + obj+0xA8 = 0; states 1/3 = the
     obj+0xA8 -= 0x4B countdown (on <= 0 the obj+0x2E countdown); states 2/4 =
     the double obj+0x2E countdown then obj+0xA8 = 0 + jal func_80035A38(E_i,
     lh rec+0x6).
  E. func_8003584C = the twin over jtbl_80021700 [0x800358E4, 0x80035890,
     0x800358C8, 0x80035890, 0x800358C8]: state 0 / >4 escape = obj+0x88 += 1
     + obj+0xA8 = 0; states 1/3 = obj+0xA8 -= 0x4B, on <= 0 obj+0x88 += 1 +
     obj+0xA8 += 0x64 (the 100-tick rearm); states 2/4 = obj+0x88 += 1; every
     path tails into func_80035A38(E_i, lh rec+0xE4).
  F. func_80035A38 = THE NIBBLE DECODER: n3 = a1>>12&0xF, n2 = a1>>8&0xF,
     n1 = a1>>4&0xF, n0 = a1&0xF; value = n3*1000 + n2*84 + n1*10 + n0 (the
     125<<3 / 21<<2 / 5<<1 chains); lw E_i+0x34 + value -> sw E_i+0x34 (the
     per-slot accumulator word).
  G. func_80038C64/38CCC/38CF8 = THE SECOND BIT-SPLIT WALK: the lh D_800B91D0
     == 1 phase gate; s3 = lw obj+0x60, s4 = lw obj+0x64; jal func_80035310
     first; then per set bit of lh obj+0x2A (s0 = 3..0, s1 = &E_3 stepping
     -0x8C IN THE DELAY SLOT): jal func_8003584C(obj, E_i, rec) + the direct
     jal func_80035A38(E_i, lh rec+0xE4).
  H. THE D_800B90B0 DEMO-SIDE WALKS: func_80035AFC/35B08/35B34 (s1 = &E_0,
     per set bit of the D_800B90B0 word: jal func_80035A38(E_i, the lhu
     D_800970C4[...] value), s1 += 0x8C IN THE DELAY SLOT, s0 = 0..3);
     func_800241B0/241D4 (the attract driver's bit walk + the pad arms).
  I. THE STATUS FAN-OUT: func_800425F8/42610 (a0 = E_0+0x86 walking +0x8C x4:
     lhu E_i+0x3C -> D_8017E048[i*0x10]+0, lhu E_i+0x44 -> +0xA, lhu E_i+0x86
     -> +0xE); func_80042138/42180/421A4 (lw D_80152448[i*8]+0 ->
     D_8017E048[i*0x10]+4; the bit-gated lh D_80152448[i*8]+4 -> sh
     D_8017E048[i*0x10]+8 AND sh E_i+0x38 - THE +0x38 WRITER; a2 += 0x8C).
  J. THE SLOT INITIALIZER: func_8004226C/422C0/4232C (the 4-slot loop): sh
     slot -> E_i+0x0; sw 0 -> E_i+0x34; sh 0 -> E_i+0x38/3A/44/46/50/5C/5E/60
     (the s1 = E_i+0x5C anchor family); sh func_800268C4(0x11, slot) ->
     E_i+0x88 (the tick-state seed; the 3/4 pass writes 1 -> E_i+0x5C); the
     D_8017E050 side row (sw 0 at -4, sh 1 at 0, s3 += 0x10).
  K. THE D_80097D14 PARAM SEEDER: func_80042380 (a1 = slot*16): lw +0/+4/+8
     each *3 -> sh E_i+0x52/54/56; lhu +0xC -> sh E_i+0x5A and abs+0x2000 ->
     sh E_i+0x58; the retail census: x = {-6,-2,+2,+6}, y = -20, z = 30
     shared, h = {0xFBBC, 0xFEF9, 0x032A, 0x0666}.
  L. THE E_3 EVENT DRIVER: func_80040900 (s0 = E_3 = B0+0x1A4, s2 = E_3+0x44 =
     B0+0x1E8, s1 = 3): state 0 -> func_80040AA0 (sh 0 -> D_800B8EA0[slot*2];
     the lhu E_3+0x24/0x28 gate; the D_800B9410 == 2 gate), state 1 ->
     func_80040B90 (E_3+0x46 countdown; < 0 -> D_800B8EA0[slot] = 1), state 2
     -> func_80040C0C, else func_800409B0 = printf(D_80021D10); 5 call sites
     (func_8003DAA4 x4 + func_800407F0).
  M. THE LATCH + BROADCAST: func_80040E50 (lhu E_i+0x38 -> sh E_i+0x3A, the
     +0x8C walk) and func_80040F2C (the matched-element fan-out: E_i+0x3A ->
     D_80178ECC, E_i+0x0 -> D_80178F40, E_i+0x38 -> D_80178F42 with 0 ->
     D_80178EF0, E_i+0x34 -> D_800B94B0).
  N. THE OR/CLEAR PAIRS: func_8004148C/4149C = the OR of E_i+0x3C over the 4
     elements; func_80041630 = the E_i+0x3C clear; func_80041EB4 = the E_i+0x34
     clear + the global reset (D_800B8D30 = 0, D_800B8D80 = 0x3C, D_800B94D0 =
     0, D_800B9110 = 0).
  O. THE NEGATIVE: the position triple E_i+0x68/6C/70 has NO writer in
     g3org_jp's labeled access space - the spawner's reads are the only textual
     refs of D_80155218/1C/20, no numeric lui 0x8015 exists, and the x3 seeds
     land at +0x52/54/56 (not the triple) - the triple's fill path stays OPEN.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIG = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
AUX = ROOT / "asm/g3org_jp/nonmatchings/func_80041FE8.s"
DEM = ROOT / "asm/g3org_jp/nonmatchings/func_80023100.s"
DAT = [ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s",
       ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"]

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


mem = {}


def parse_data(path):
    for ln in path.read_text().splitlines():
        m = re.match(r"\s*/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)(?:\s+([0-9A-Fa-f]+))?\s*\*/\s*\.(\w+)\s*(.*)", ln)
        if not m:
            continue
        va = int(m.group(1), 16)
        bh = m.group(2)
        d = m.group(3)
        v = m.group(4).strip()
        size = {"word": 4, "short": 2}.get(d)
        if not size:
            continue
        b = bytes.fromhex(bh) if bh and len(bh) == size * 2 else None
        if b is None:
            try:
                b = ((int(v, 16) if v.startswith("0x") else int(v)) & ((1 << (size * 8)) - 1)).to_bytes(size, "little")
            except ValueError:
                b = b"\x00" * size
        for i, byte in enumerate(b):
            mem[va + i] = byte


for p in DAT:
    parse_data(p)


def hw(va):
    return int.from_bytes(bytes(mem[va + i] for i in range(2)), "little") if all(va + i in mem for i in range(2)) else None


def wd(va):
    return int.from_bytes(bytes(mem[va + i] for i in range(4)), "little") if all(va + i in mem for i in range(4)) else None


def s32(x):
    return x - (1 << 32) if x is not None and x >= (1 << 31) else x


big = BIG.read_text(errors="replace")
aux = AUX.read_text(errors="replace")
dem = DEM.read_text(errors="replace")

# --- A. the bit-split spawner with the -0x8C delay-slot walk
b = body(big, "func_80035310")
fact("A", "func_80035310 = the bit-split head: s4 = lh obj+0x2A; zero -> func_800353CC (the exit); else the delay-slot ori s2 = 3 (the bit cursor) then ori s1 = 0x1A4 = 420 (THE ROW SEED = E_3+0x68)",
     "lh $s4, 0x2A($s3)" in b and "beqz $s4, func_800353CC" in b
     and "ori $s2, $zero, 0x3" in b and "ori $s1, $zero, 0x1A4" in b)
b = body(big, "func_80035344") + " " + body(big, "func_800353C4")
fact("A", "func_80035344 = the bit loop: srav v0 = s4 >> s2 & 1; set -> jal func_800323F4 (the alloc) and the THREE bank reads lw D_80155218/1C/20 + s1 -> child+0x4/0x8/0xC (the parallel x/y/z columns) + the row-0x22 class-0x31 reclass + sh 0 -> child+0x26; func_800353C4 = the loop-back bgez s2 with addiu s1, s1, -0x8C IN THE DELAY SLOT => bit i reads D_80155218 + i*0x8C (bits 3..0 -> +0x1A4/+0x118/+0x8C/+0x0)",
     "srav $v0, $s4, $s2" in b and "andi $v0, $v0, 0x1" in b
     and "jal func_800323F4" in b
     and "lui $at, %hi(D_80155218)" in b and "lui $at, %hi(D_8015521C)" in b
     and "lui $at, %hi(D_80155220)" in b
     and "sw $v0, 0x4($s0)" in b and "sw $v0, 0x8($s0)" in b and "sw $v0, 0xC($s0)" in b
     and "ori $a2, $zero, 0x22" in b and "jal func_800379CC" in b
     and "ori $v0, $zero, 0x31" in b and "sh $zero, 0x26($s0)" in b
     and "bgez $s2, func_80035344" in b and "addiu $s1, $s1, -0x8C" in b)

# --- B. the E-array frame
b = body(big, "func_80035960")
fact("B", "func_80035960 = the UP walk with the wrap reset: s0 += 1; sltiu s0 < 4 -> loop with addiu s1, s1, 0x8C IN THE DELAY SLOT; on wrap s0 = 0 and s1 = &D_801551B0 - the array = 4 elements x 0x8C at D_801551B0 (E_i = 0x801551B0 + i*0x8C, extent ..0x801553E0 = D_801553E0)",
     "addiu $s1, $s1, 0x8C" in b and "sltiu $v0, $v0, 0x4" in b
     and "lui $s1, %hi(D_801551B0)" in b and "addiu $s1, $s1, %lo(D_801551B0)" in b)
b = (body(big, "func_8003C6C8") + " " + body(big, "func_8004149C") + " "
     + body(big, "func_80041630") + " " + body(big, "func_80041EB4") + " "
     + body(aux, "func_8004232C"))
fact("B", "the 0x8C stride x 4 count corroborated by five more walkers: func_8003C6C8 (jal func_8003C6F4 per element, s0 += 0x8C, slti < 4), func_8004149C (lh 0x3C OR-accumulate), func_80041630 (sh 0 -> +0x3C), func_80041EB4 (sw 0 -> +0x34), func_8004232C (the initializer's s1/s4 += 0x8C, slti < 4)",
     "addiu $s0, $s0, 0x8C" in b and "slti $v0, $s1, 0x4" in b
     and "lh $v1, 0x3C($a0)" in b and "or $a2, $a2, $v1" in b
     and "sh $zero, 0x3C($v1)" in b and "sw $zero, 0x34($v1)" in b
     and "addiu $s1, $s1, 0x8C" in b and "addiu $s4, $s4, 0x8C" in b)
fact("B", "the spawner's three columns = E_i+0x68/6C/70 (address arithmetic byte-pinned): D_80155218/1C/20 = 0x801551B0+0x68/6C/70 = E_0+0x68/6C/70; the s1 walk from D_80155218 spans exactly the four E_i+0x68 words (0x1A4 = 3*0x8C, so the bit-3 read = 0x801553BC = E_3+0x68); the walk-2 anchor D_80155354 = E_3+0x0; D_80155398 = E_3+0x44, D_80155236 = E_0+0x86, D_801551F4 = E_0+0x44",
     0x80155218 == 0x801551B0 + 0x68 and 0x8015521C == 0x801551B0 + 0x6C
     and 0x80155220 == 0x801551B0 + 0x70 and 0x1A4 == 3 * 0x8C
     and 0x80155218 + 0x1A4 == 0x801553BC
     and 0x801553BC == 0x801551B0 + 3 * 0x8C + 0x68
     and 0x80155354 == 0x801551B0 + 3 * 0x8C and 0x80155398 == 0x801551B0 + 0x1E8
     and 0x80155236 == 0x801551B0 + 0x86 and 0x801551F4 == 0x801551B0 + 0x44)

# --- C. the slot-index chain
b = body(big, "func_80035980") + " " + body(big, "func_800359E4") + " " + body(big, "func_80035A04")
fact("C", "func_80035980 = the slot driver: per set bit of s5 (= lh obj+0x2A) >> s0 & 1 with the lh D_800B91D0 == 1 gate: sh s0 (THE SLOT) -> D_800B8D90, then jal func_8003574C(obj, E_i, s4); func_800359E4 = the obj+0xA8 > 0 skip arm else jal func_80035A38(E_i, lh s4+0x6); func_80035A04 = the s3 countdown loop-back (bgez s3 -> func_80035960)",
     "sh $s0, %lo(D_800B8D90)($at)" in b and "jal func_8003574C" in b
     and "lh $v0, 0xA8($s2)" in b and "lh $a1, 0x6($s4)" in b
     and "jal func_80035A38" in b and "bgez $s3, func_80035960" in b)
b = body(big, "func_80035904")
fact("C", "func_80035904 = THE ROW RESOLVER: s0 = lh D_800B8D90 (the slot); v0 = s0*4 + s0 = s0*5; v1 = (v0*8 - v0) = v0*7 = 35*s0; v1 << 2 = 140*s0 = 0x8C*s0; s1 = D_801551B0 + 140*s0 (the row base of the D_800B8D90 slot)",
     "lh $s0, %lo(D_800B8D90)($s0)" in b and "sll $v0, $s0, 2" in b
     and "addu $v0, $v0, $s0" in b and "sll $v1, $v0, 3" in b
     and "subu $v1, $v1, $v0" in b and "sll $v1, $v1, 2" in b
     and "lui $v0, %hi(D_801551B0)" in b and "addu $s1, $v1, $v0" in b)

# --- D. func_8003574C = the +0x88 state machine (the 3574C family)
b = body(big, "func_8003574C") + " " + body(big, "func_800357C4") + " " + body(big, "func_80035820") + " " + body(big, "func_8003583C")
fact("D", "func_8003574C = the E_i+0x88 state machine over jtbl_800216E8: v1 = lh E_i+0x88; 4 < v1 -> func_80035820 (the escape); the case arms - func_80035820 (state 0/escape): lh obj+0x2E < 0 skip else sh obj+0x2E - 1 and sh 0 -> obj+0xA8; states 1/3 = func_80035790: lhu obj+0xA8 - 0x4B -> sh, bgtz skip else obj+0x88 += 1 + obj+0xA8 += 0x64; states 2/4 = func_800357EC: the double obj+0x2E countdown then sh 0 -> obj+0xA8 + jal func_80035A38(a0 = E_i, a1 = lh rec+0x6); every path tails func_8003583C (the epilogue)",
     "lh $v1, 0x88($a0)" in b and "sltu $v0, $v0, $v1" in b
     and "lui $at, %hi(jtbl_800216E8)" in b and "jr $v0" in b
     and "lhu $v0, 0xA8($s0)" in b and "addiu $v0, $v0, -0x4B" in b
     and "sh $v0, 0xA8($s0)" in b and "lh $v0, 0x2E($s0)" in b
     and "sh $v0, 0x2E($s0)" in b and "sh $zero, 0xA8($s0)" in b
     and "lh $a1, 0x6($a2)" in b and "jal func_80035A38" in b
     and "j func_8003583C" in b)
t = [wd(0x800216E8 + i * 4) for i in range(5)]
fact("D", "jtbl_800216E8 = [0x80035820, 0x80035790, 0x800357EC, 0x80035790, 0x800357EC] (the state-1/3 and state-2/4 pairs share arms)",
     t == [0x80035820, 0x80035790, 0x800357EC, 0x80035790, 0x800357EC])

# --- E. func_8003584C = the twin
b = body(big, "func_8003584C") + " " + body(big, "func_800358E4") + " " + body(big, "func_800358F4")
fact("E", "func_8003584C = the E_i+0x88 state machine over jtbl_80021700 (a0 = the row, s0 = the obj): states 0/>4 = func_800358E4 (lhu obj+0x88 += 1 + sh 0 -> obj+0xA8); states 1/3 = func_80035890 (lhu obj+0xA8 -= 0x4B, bgtz skip else lhu obj+0x88 += 1 + lhu obj+0xA8 += 0x64); states 2/4 = func_800358C8 (lhu obj+0x88 += 1); every path falls into the tail lh a1 = rec+0xE4 + jal func_80035A38(a0 = the row)",
     "lh $v1, 0x88($a0)" in b and "lui $at, %hi(jtbl_80021700)" in b
     and "lhu $v0, 0xA8($s0)" in b and "addiu $v0, $v0, -0x4B" in b
     and "addiu $v1, $v1, 0x64" in b and "sh $v0, 0x88($s0)" in b
     and "sh $zero, 0xA8($s0)" in b and "lh $a1, 0xE4($a2)" in b
     and "jal func_80035A38" in b)
t = [wd(0x80021700 + i * 4) for i in range(5)]
fact("E", "jtbl_80021700 = [0x800358E4, 0x80035890, 0x800358C8, 0x80035890, 0x800358C8]",
     t == [0x800358E4, 0x80035890, 0x800358C8, 0x80035890, 0x800358C8])

# --- F. the nibble decoder
b = body(big, "func_80035A38")
fact("F", "func_80035A38 = THE NIBBLE DECODER + ACCUMULATOR: a3 = a1 << 16 >> 20 (n3 = a1[15:12] sign-extended), a2 = a3 >> 4, n3 = (a2>>4)&0xF, n2 = a2&0xF, n1 = a3&0xF, n0 = a1&0xF; the weight chains n3*125 << 3 (= *1000), n2*21 << 2 (= *84), n1*5 << 1 (= *10); value = n3*1000 + n2*84 + n1*10 + n0; lw v0, 0x34(a0) (the row accumulator) + value -> sw 0x34(a0)",
     "sll $a3, $a1, 16" in b and "sra $a3, $a3, 20" in b
     and "sra $a2, $a3, 4" in b and "andi $v0, $v0, 0xF" in b
     and "sll $v1, $v0, 5" in b and "subu $v1, $v1, $v0" in b
     and "sll $v1, $v1, 2" in b and "addu $v1, $v1, $v0" in b
     and "sll $v1, $v1, 3" in b and "sll $v0, $v0, 2" in b
     and "sll $a2, $a2, 1" in b and "lw $v0, 0x34($a0)" in b
     and "sw $a1, 0x34($a0)" in b)

# --- G. the second bit-split walk
b = body(big, "func_80038C64") + " " + body(big, "func_80038CCC") + " " + body(big, "func_80038CF8")
fact("G", "func_80038C64 = THE SECOND BIT-SPLIT WALK: gate lh D_800B91D0 == 1; s5 = lh obj+0x2A; s3 = lw obj+0x60; jal func_80035310 (the spawner) FIRST; s4 = lw obj+0x64 (the second record); s0 = 3 and s1 = &D_80155354 (= E_3); func_80038CCC per set bit: jal func_8003584C(obj, E_i, rec) then lh a1 = rec+0xE4 + jal func_80035A38(a0 = E_i); func_80038CF8 = the loop-back with addiu s1, s1, -0x8C (the row walk E_3..E_0) and s0 -= 1",
     "lh $v1, %lo(D_800B91D0)($v1)" in b and "bne $v1, $v0, func_80038D7C" in b
     and "jal func_80035310" in b and "lw $s4, 0x64($s2)" in b
     and "lui $s1, %hi(D_80155354)" in b and "lh $s5, 0x2A($s2)" in b
     and "jal func_8003584C" in b and "lh $a1, 0xE4($s3)" in b
     and "jal func_80035A38" in b and "addiu $s1, $s1, -0x8C" in b
     and "bgez $v0, func_80038CCC" in b)

# --- H. the demo-side walks
b = body(big, "func_80035AB0") + " " + body(big, "func_80035B08") + " " + body(big, "func_80035B34")
fact("H", "func_80035AFC/35B08/35B34 = the D_800B90B0 demo-side accumulate walk: s1 = &D_801551B0; s2 = lhu D_800970C4[...] << 16; per set bit of the D_800B90B0 word >> s0 & 1: jal func_80035A38(a0 = E_i, a1 = sra s2, 16); the loop-back addiu s1, s1, 0x8C IN THE DELAY SLOT, s0 = 0..3 (slti < 4)",
     "lui $s1, %hi(D_801551B0)" in b and "lhu $v0, 0x0($at)" in b
     and "srav $v0, $v0, $s0" in b and "andi $v0, $v0, 0x1" in b
     and "jal func_80035A38" in b and "sra $a1, $s2, 16" in b
     and "addiu $s1, $s1, 0x8C" in b and "slti $v0, $v0, 0x4" in b)
b = body(dem, "func_800241B0") + " " + body(dem, "func_800241D4")
fact("H", "func_800241B0/241D4 = the attract driver's bit walk: srav D_800B90B0 >> s2 & 1; set -> func_800241D4 = the pad arms (jal func_80043038 + jal func_800430AC, the D_800B94E0 gate, the D_8006EC2C lookup, jal func_8002AC68(0xA), sh -> s1)",
     "srav $v0, $v0, $s2" in b and "andi $v0, $v0, 0x1" in b
     and "jal func_80043038" in b and "jal func_800430AC" in b
     and "lh $v1, %lo(D_800B94E0)($v1)" in b and "lui $at, %hi(D_8006EC2C)" in b
     and "jal func_8002AC68" in b)

# --- I. the status fan-out
b = body(aux, "func_800425F8") + " " + body(aux, "func_80042610")
fact("I", "func_800425F8/42610 = the status-row assembler: a0 = &D_80155236 (= E_0+0x86), a2 = &D_8017E048, a1 = a2+0xE, a3 = 3; per element (a0 += 0x8C IN THE LOOP): lhu -0x4A(a0) = E_i+0x3C -> sh 0x0(a2), lhu -0x42(a0) = E_i+0x44 -> sh -0x4(a1) = +0xA, lhu 0x0(a0) = E_i+0x86 -> sh 0x0(a1) = +0xE; a2 += 0x10, a1 += 0x10; 4 iterations",
     "lui $a0, %hi(D_80155236)" in b and "lui $a2, %hi(D_8017E048)" in b
     and "lhu $v0, -0x4A($a0)" in b and "sh $v0, 0x0($a2)" in b
     and "lhu $v0, -0x42($a0)" in b and "sh $v0, -0x4($a1)" in b
     and "lhu $v1, 0x0($a0)" in b and "sh $v1, 0x0($a1)" in b
     and "addiu $a0, $a0, 0x8C" in b and "addiu $a2, $a2, 0x10" in b
     and "bgez $v0, func_80042610" in b)
b = body(aux, "func_80042138") + " " + body(aux, "func_80042180") + " " + body(aux, "func_800421A4")
fact("I", "func_80042138/42180/421A4 = the D_80152448 feed: per element (a2 = &E_i walking +0x8C, a0 = &D_8017E048[i*0x10]): lw 0x0(t1) = D_80152448[i*8]+0 -> sw 0x4(a0); lh 0x4(t1) = +4 -> a1; the D_800B90B0 bit gate zeroes a1 when clear; sh a1 -> 0x38(a2) = E_i+0x38 (THE +0x38 WRITER) and sh a1 -> 0x8(a0); t1 += 0x8, a0 += 0x10",
     "lw $v0, 0x0($t1)" in b and "sw $v0, 0x4($a0)" in b
     and "lh $a1, 0x4($t1)" in b and "srav $v0, $a3, $v1" in b
     and "sh $a1, 0x38($a2)" in b and "sh $a1, 0x8($a0)" in b
     and "addiu $a2, $a2, 0x8C" in b and "addiu $a0, $a0, 0x10" in b
     and "slti $v0, $v1, 0x4" in b)

# --- J. the slot initializer
b = body(aux, "func_8004226C") + " " + body(aux, "func_800422C0") + " " + body(aux, "func_8004232C")
fact("J", "func_8004226C/422C0/4232C = THE SLOT INITIALIZER (s4 = &E_i, s1 = E_i+0x5C, the slot counter s6): sh s5 (the slot) -> E_i+0x0; sw fp (0) -> E_i+0x34; sh s2 (0) -> E_i+0x38/0x3A/0x44/0x46/0x50/0x5C/0x5E/0x60 (the s1-anchor family); sh v0 = func_800268C4(0x11, slot) -> E_i+0x88 (s1+0x2C, THE TICK-STATE SEED); the 3/4 pass (andi < 2 after -3) writes sh s7 (1) -> E_i+0x5C and E_i+0x0 = s5; the D_8017E050 side: sw fp -> -0x4(s3), sh s7 -> 0x0(s3), s3 += 0x10; the loop s1/s4 += 0x8C x4",
     "sh $s5, 0x0($s4)" in b and "sw $fp, -0x28($s1)" in b
     and "sh $s2, -0x24($s1)" in b and "sh $s2, -0x22($s1)" in b
     and "sh $s2, -0x18($s1)" in b and "sh $s2, -0x16($s1)" in b
     and "sh $s2, -0xC($s1)" in b and "sh $s2, 0x0($s1)" in b
     and "sh $s2, 0x2($s1)" in b and "sh $s2, 0x4($s1)" in b
     and "jal func_80042380" in b and "jal func_800268C4" in b
     and "sh $v0, 0x2C($s1)" in b and "sh $s7, 0x0($s1)" in b
     and "sw $fp, -0x4($s3)" in b and "sh $s7, 0x0($s3)" in b
     and "addiu $s1, $s1, 0x8C" in b and "addiu $s4, $s4, 0x8C" in b
     and "slti $v0, $v0, 0x4" in b and "ori $a0, $zero, 0x11" in b)

# --- K. the D_80097D14 param seeder
b = body(aux, "func_80042380") + " " + body(aux, "func_800423F0")
fact("K", "func_80042380 = THE D_80097D14 PARAM SEEDER: a1 = slot << 16 >> 12 (= slot*16); per slot: lw +0 -> v1*3 -> sh E_i+0x52; lw +4 -> *3 -> sh E_i+0x54; lw +8 -> *3 -> sh E_i+0x56; lhu +0xC -> sh E_i+0x5A, and (bgez) abs(v)+0x2000 -> sh E_i+0x58 (the +0x2000 negative flag)",
     "sra $a1, $a1, 12" in b and "lui $v0, %hi(D_80097D14)" in b
     and "lw $v1, 0x0($a1)" in b and "sh $v0, 0x52($a0)" in b
     and "lw $v1, 0x4($a1)" in b and "sh $v0, 0x54($a0)" in b
     and "lw $v1, 0x8($a1)" in b and "sh $v0, 0x56($a0)" in b
     and "lhu $v0, 0xC($a1)" in b and "sh $v0, 0x5A($a0)" in b
     and "addiu $v0, $v0, 0x2000" in b and "sh $v0, 0x58($a0)" in b)
rows = []
for i in range(4):
    base = 0x80097D14 + i * 16
    rows.append((s32(wd(base)), s32(wd(base + 4)), s32(wd(base + 8)), hw(base + 12)))
fact("K", "D_80097D14 = THE 4-SLOT FORMATION PARAM TABLE (16 bytes/slot): x = {-6, -2, +2, +6} (the even lateral spread), y = -20 on all four rows, z = +30 on all four rows, h = {0xFBBC, 0xFEF9, 0x032A, 0x0666}; the x3 seeds -> {-18, -6, +6, +18} / -60 / +90 as halfwords at E_i+0x52/54/56",
     [r[0] for r in rows] == [-6, -2, 2, 6]
     and all(r[1] == -20 for r in rows) and all(r[2] == 30 for r in rows)
     and [r[3] for r in rows] == [0xFBBC, 0xFEF9, 0x032A, 0x0666])

# --- L. the E_3 event driver
b = body(big, "func_80040900") + " " + body(big, "func_80040928") + " " + body(big, "func_8004096C") + " " + body(big, "func_8004097C") + " " + body(big, "func_80040990") + " " + body(big, "func_800409B0")
fact("L", "func_80040900 = THE E_3 EVENT DRIVER: s0 = D_801551B0+0x1A4 (= E_3), s2 = +0x1E8 (= E_3+0x44), s1 = 3 (the slot id); the state = lh 0x0(s2) = E_3+0x44: 0 -> jal func_80040AA0(a0 = E_3, a1 = 3), 1 -> jal func_80040B90(E_3, 3), 2 -> jal func_80040C0C(E_3), else -> func_800409B0 = printf(D_80021D10) with s1 -= 1",
     "addiu $s0, $v0, 0x1A4" in b and "addiu $s2, $v0, 0x1E8" in b
     and "ori $s1, $zero, 0x3" in b and "lh $v1, 0x0($s2)" in b
     and "jal func_80040AA0" in b and "jal func_80040B90" in b
     and "jal func_80040C0C" in b and "jal printf" in b
     and "lui $a0, %hi(D_80021D10)" in b)
b = body(big, "func_80040AA0") + " " + body(big, "func_80040B90")
fact("L", "the arms: func_80040AA0 = sra a1*2 -> D_800B8EA0[slot*2] sh 0 (the per-slot flag array); the D_800B9410 == 2 gate; the lhu 0x24/0x28(a0) = E_3+0x24/0x28 gate (either nonzero -> +0xE arm); func_80040B90 = lhu E_3+0x46 - 1 -> sh back, bltz -> D_800B8EA0[slot] = 1",
     "sh $zero, 0x0($a3)" in b and "lh $v1, %lo(D_800B9410)($v1)" in b
     and "lhu $v0, 0x24($a0)" in b and "lhu $v1, 0x28($a0)" in b
     and "lhu $v0, 0x46($a0)" in b and "sh $v0, 0x46($a0)" in b
     and "sh $v1, 0x0($at)" in b and "lui $at, %hi(D_800B8EA0)" in b)
sites = [m.start() for m in re.finditer(r"jal +func_80040900", big)]
fact("L", "func_80040900 has exactly 5 call sites (func_8003DAA4 x4 @8003DAD8/8003DB2C/8003DBC0/8003DC54 + func_800407F0 @8004081C)",
     len(sites) == 5)

# --- M. the latch + broadcast
b = body(big, "func_80040DCC") + " " + body(big, "func_80040E50")
fact("M", "func_80040DCC/40E50 = the +0x38 -> +0x3A latch copy walk (a1 = lh D_800B8EF8 preloaded): per element lhu 0x38($v1) = E_i+0x38 -> sh 0x3A($v1) = E_i+0x3A, with the D_800B8D78 compare arms picking the match",
     "lhu $v0, 0x38($v1)" in b and "sh $v0, 0x3A($v1)" in b
     and "lh $v0, %lo(D_800B8D78)($v0)" in b and "lh $a1, %lo(D_800B8EF8)($a1)" in b)
b = body(big, "func_80040ED4") + " " + body(big, "func_80040F2C")
fact("M", "func_80040ED4 = THE MATCHED-ELEMENT BROADCAST: lhu 0x3A($s0) -> D_80178ECC; lhu 0x0($s0) = E_i+0x0 -> D_80178F40; lhu 0x38($s0) -> D_80178F42 with sh 0 -> D_80178EF0; lhu 0x34($s0) = the accumulator -> D_800B94B0",
     "lhu $v0, 0x3A($s0)" in b and "sh $v0, 0x0($a3)" in b
     and "lhu $v0, 0x0($s0)" in b and "sh $v0, %lo(D_80178F40)($at)" in b
     and "lhu $v0, 0x38($s0)" in b and "sh $v0, %lo(D_80178F42)($at)" in b
     and "sh $zero, %lo(D_80178EF0)($at)" in b and "lhu $v0, 0x34($s0)" in b
     and "sh $v0, %lo(D_800B94B0)($at)" in b)

# --- N. the OR/clear pairs
b = body(big, "func_8004148C") + " " + body(big, "func_8004149C")
fact("N", "func_8004148C/4149C = the flags OR: a0 = &D_801551B0; per element lh 0x3C($a0) = E_i+0x3C, a0 += 0x8C, a1 = 0..3; the return = the OR of the four flag halfwords",
     "lui $a0, %hi(D_801551B0)" in b and "lh $v1, 0x3C($a0)" in b
     and "or $a2, $a2, $v1" in b and "slti $v0, $v0, 0x4" in b)
b = body(big, "func_80041630") + " " + body(big, "func_80041EB4")
fact("N", "the clears: func_80041630 = sh 0 -> E_i+0x3C x4 (v1 += 0x8C); func_80041EB4 = sw 0 -> E_i+0x34 x4 then the global reset (sh 0 -> D_800B8D30, ori 0x3C -> sh D_800B8D80, sh 0 -> D_800B94D0, sh 0 -> D_800B9110)",
     "sh $zero, 0x3C($v1)" in b and "addiu $v1, $v1, 0x8C" in b
     and "sw $zero, 0x34($v1)" in b and "sh $zero, %lo(D_800B8D30)($at)" in b
     and "ori $v0, $zero, 0x3C" in b and "sh $v0, %lo(D_800B8D80)($at)" in b
     and "sh $zero, %lo(D_800B94D0)($at)" in b and "sh $zero, %lo(D_800B9110)($at)" in b)

# --- O. the negative
refs_218 = len(re.findall(r"D_80155218", big))
refs_1c = len(re.findall(r"D_8015521C", big))
refs_20 = len(re.findall(r"D_80155220", big))
numeric = len(re.findall(r"lui +\$\w+, 0x8015$", big))
fact("O", "THE NEGATIVE: the position triple E_i+0x68/6C/70 has NO writer in g3org_jp's labeled space - D_80155218/1C/20 appear exactly twice each (the spawner's lui+addiu read pairs), no numeric lui 0x8015 exists in the module, and the x3 seeds land at +0x52/54/56; the triple's fill path stays OPEN (Next)",
     refs_218 == 2 and refs_1c == 2 and refs_20 == 2 and numeric == 0)

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 173 - the slot array: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
print("D_80097D14 rows:", [(r[0], r[1], r[2], hex(r[3])) for r in rows])
raise SystemExit(1 if fails else 0)
