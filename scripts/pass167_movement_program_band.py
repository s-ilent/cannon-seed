#!/usr/bin/env python3
"""pass 167 - THE MOVEMENT PROGRAM BAND: the D_800B8E90/D_800B8D70 pair's
reader-side decode (fire 82's Next (1)) - the secondary-table (mode,
threshold) semantics, the class-0x38 tick chain (func_8003B020 -> 3B054 ->
3B078), the mode engine (the angle integrator vs the word-arm anchor path
with the escalating clamp windows), the clamp->reclass-to-0x31 transition,
and the descriptor -> master-record -> object-class indirection census over
the demo wave lanes.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the pair semantics re-verified: D_800B8E90 = the mode param (h@2),
     D_800B8D70 = the signed threshold (w@4) from func_80031BE0's stride-8
     walk; the game table D_8009738C and the demo table D_800973D4 entries.
  B. the tick slot: D_8009740C[0x38] = func_8003B020 (exactly one slot);
     the +0x6C lifetime countdown -> the slot free at expiry.
  C. func_8003B054 = the 0x26 velocity-format dispatch over +0x38/3C/40.
  D. func_8003B078 = the accumulator integration + the mode engine.
  E. func_8003B0F0 = THE ANGLE INTEGRATOR (+0x10/12/14 += the +0x4A/4E/52
     angular velocities through func_80031594 = the packed sincos).
  F. func_8003B170 = the word-arm engine (sra16 + the anchors; the
     halfword arm = the D_800B8D70 signed floor clamp on the raw +8).
  G. the escalating clamps (B8E90 >= 2 / >= 3) and the return arms.
  H. the reclass func_8003B298 (obj class = 0x31 + the two calls).
  I. the descriptor indirection census over the demo lanes (the wave
     objects = class 0x60).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CL = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
BIG = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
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
        if d == "word":
            if bh and len(bh) == 8:
                b = bytes.fromhex(bh)
            else:
                try:
                    val = int(v, 16) if v.startswith("0x") else int(v)
                    b = (val & 0xFFFFFFFF).to_bytes(4, "little")
                except ValueError:
                    b = b"\x00\x00\x00\x00"
            for i, byte in enumerate(b):
                mem[va + i] = byte
        elif d == "short":
            if bh and len(bh) == 4:
                b = bytes.fromhex(bh)
            else:
                try:
                    val = int(v, 16) if v.startswith("0x") else int(v)
                    b = (val & 0xFFFF).to_bytes(2, "little")
                except ValueError:
                    b = b"\x00\x00"
            for i, byte in enumerate(b):
                mem[va + i] = byte


for p in DAT:
    parse_data(p)


def hw(va):
    return mem[va] | (mem[va + 1] << 8) if va in mem and va + 1 in mem else None


def wd(va):
    return mem[va] | (mem[va + 1] << 8) | (mem[va + 2] << 16) | (mem[va + 3] << 24) \
        if all(va + i in mem for i in range(4)) else None


def sgn(w):
    return w - (1 << 32) if w is not None and w >> 31 else w


# --- A. the pair semantics
big = BIG.read_text(errors="replace")
be0 = norm(func_body(CL.read_text(errors="replace"), "func_80031BE0"))
fact("A", "the writer re-verified: func_80031BE0 stores the stride-8 entry's param halfword -> D_800B8E90 and pointer word -> D_800B8D70 (the mode/threshold pair)",
     "sh $v0, %lo(D_800B8E90)($at)" in be0 and "sw $a0, %lo(D_800B8D70)($at)" in be0)
game_tbl = [(hw(0x8009738C + i * 8), hw(0x8009738C + i * 8 + 2), sgn(wd(0x8009738C + i * 8 + 4))) for i in range(4)]
demo_tbl = [(hw(0x800973D4 + i * 8), hw(0x800973D4 + i * 8 + 2), sgn(wd(0x800973D4 + i * 8 + 4))) for i in range(6)]
fact("A", "the game table D_8009738C = [(0,0,0), (0x1200,1,0), (0x1AC0,1,-3328), (0x1D00,0,0)] - the param = the movement mode (0/1), the word = the signed threshold (0xFFFFF300 = -3328)",
     game_tbl == [(0, 0, 0), (0x1200, 1, 0), (0x1AC0, 1, -3328), (0x1D00, 0, 0)])
fact("A", "the demo table D_800973D4 = [(0,0,0), (0x13C7,1,0), (0x189F,0,0), (0x1E46,1,-1536), (0x206C,0,0), (0x231E,0,0)] - the same (mode, threshold) program shape",
     demo_tbl == [(0, 0, 0), (0x13C7, 1, 0), (0x189F, 0, 0), (0x1E46, 1, -1536),
                  (0x206C, 0, 0), (0x231E, 0, 0)])
print(f"game table: {game_tbl}")
print(f"demo table: {demo_tbl}")

# --- B. the tick slot
dt = DAT[2].read_text()
m = re.search(r"dlabel D_8009740C(.*?)enddlabel D_8009740C", dt, re.S)
twords = re.findall(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*\.word\s+(\S+)", m.group(1))
slots = [(int(va, 16), sym) for va, sym in twords if sym == "func_8003B020"]
fact("B", "func_8003B020 occupies exactly ONE tick-table slot: D_8009740C[0x38] (VA 800974EC) - the class-0x38 movement-program tick",
     slots == [(0x800974EC, "func_8003B020")] and (0x800974EC - 0x8009740C) // 4 == 0x38)
tick = norm(func_body(big, "func_8003B020"))
fact("B", "func_8003B020 = the tick entry: lhu 0x6C, -1, sh (the lifetime countdown); the sign-extended bgez -> func_8003B054; the negative arm = sh zero -> obj+0 (THE SLOT FREE) and return",
     "lhu $v0, 0x6C($s0)" in tick and "addiu $v0, $v0, -0x1" in tick
     and "sh $v0, 0x6C($s0)" in tick and "bgez $v0, func_8003B054" in tick
     and "sh $zero, 0x0($s0)" in tick)

# --- C. the format dispatch
disp = norm(func_body(big, "func_8003B054"))
fact("C", "func_8003B054 = the velocity-format dispatch: lh 0x26 + lw 0x38/3C/40 (the velocities); 0x26 != 0 -> func_8003B078 with the RAW words; 0x26 == 0 -> sra 16 on all three then FALLS THROUGH into func_8003B078",
     "lh $v0, 0x26($s0)" in disp and "lw $a2, 0x38($s0)" in disp
     and "bnez $v0, func_8003B078" in disp and "sra $a2, $a2, 16" in disp
     and "sra $a3, $a3, 16" in disp and "sra $t0, $t0, 16" in disp)

# --- D. the mode engine entry
eng = norm(func_body(big, "func_8003B078"))
fact("D", "func_8003B078 = the accumulator integration (+4/8/0xC += the a2/a3/t0 velocities) + the mode engine: B8E90 == 0 -> func_8003B0F0; else +0x3C += 0xFFFEDE78, jal func_8003B170, the return 0 arm -> func_8003B0DC (the 0x84 gate: sh 1 -> 0x6C; falls into the integrator), the return 1 arm -> func_8003B298 (the reclass)",
     "lh $a1, %lo(D_800B8E90)($a1)" in eng and "sw $v0, 0x4($s0)" in eng
     and "sw $v1, 0x8($s0)" in eng and "sw $a0, 0xC($s0)" in eng
     and "beqz $a1, func_8003B0F0" in eng and "lui $v1, (0xFFFEDE78 >> 16)" in eng
     and "jal func_8003B170" in eng and "beqz $v0, func_8003B0DC" in eng
     and "jal func_8003B298" in eng)

# --- E. the angle integrator
ang = norm(func_body(big, "func_8003B0F0"))
fact("E", "func_8003B0F0 = THE ANGLE INTEGRATOR: +0x10 += +0x4A, +0x12 += +0x4E, +0x14 += +0x52 (the angular velocities = the pass-166 mode-1 seeder's halfword seeds), each through func_80031594 (THE PACKED SINCOS, pass 155/158), results -> +0x18/0x1C/0x20; then the lh 0x26 == 0 gate -> jal func_80032BC0(s0); falls into the return func_8003B160",
     all(p in ang for p in ["lh $a0, 0x10($s0)", "lh $v0, 0x4A($s0)", "sh $a0, 0x10($s0)",
                            "lh $a0, 0x12($s0)", "lh $v1, 0x4E($s0)", "sh $a0, 0x12($s0)",
                            "lh $a0, 0x14($s0)", "lh $v1, 0x52($s0)", "sh $a0, 0x14($s0)",
                            "jal func_80031594", "sw $v0, 0x18($s0)", "sw $v0, 0x1C($s0)",
                            "sw $v0, 0x20($s0)", "lh $v1, 0x26($s0)",
                            "jal func_80032BC0", "j func_8003B160"]))

# --- F. the word-arm engine
we = norm(func_body(big, "func_8003B170")) + " " + norm(func_body(big, "func_8003B1C0"))
fact("F", "func_8003B170 = the word-arm engine: 0x26 == 0 -> func_8003B1C0 (the D_800B8D70 SIGNED FLOOR CLAMP on the raw +8 accumulator: slt t1 < threshold -> t1 = threshold, a1 = 1); 0x26 != 0 -> sra 16 on all three accumulators + the anchors D_801788CC/D0/D4 additions",
     "lh $v0, 0x26($t0)" in we and "beqz $v0, func_8003B1C0" in we
     and "sra $a2, $a2, 16" in we and "lw $v0, %lo(D_801788CC)($v0)" in we
     and "lw $v1, %lo(D_801788D0)($v1)" in we and "lw $a0, %lo(D_801788D4)($a0)" in we
     and "lw $v1, %lo(D_800B8D70)($v1)" in we and "slt $v0, $t1, $v1" in we
     and "addu $t1, $v1, $zero" in we and "ori $a1, $zero, 0x1" in we)

# --- G. the escalating clamps
cl = norm(func_body(big, "func_8003B1E0")) + " " + norm(func_body(big, "func_8003B214")) \
    + " " + norm(func_body(big, "func_8003B22C")) + " " + norm(func_body(big, "func_8003B230")) \
    + " " + norm(func_body(big, "func_8003B25C")) + " " + norm(func_body(big, "func_8003B26C")) \
    + " " + norm(func_body(big, "func_8003B270")) + " " + norm(func_body(big, "func_8003B280"))
fact("G", "the escalating clamps: B8E90 >= 2 gates the a3 window (a3 > 0x324C2 -> the 0x322CE test -> a3 = 0x322CF or continue); B8E90 >= 3 gates the a2 window (0xF5A7 < a2 -> a2 = 0xF5A8; else a2 <= 0xF47B -> a2 = 0xF47C); each clamp arm bumps a1 via addiu a1, 1; the return func_8003B270: a1 != 0 -> func_8003B280 (sh zero -> 0x26, the write-back sw a2/t1/a3 -> 4/8/0xC, v0 = 1) else v0 = 0 with NO write-back",
     all(p in cl for p in ["sltiu $v0, $v0, 0x2", "lui $v0, (0x324C2 >> 16)",
                           "ori $v0, $v0, 0x22CE", "lui $a3, (0x322CF >> 16)",
                           "sltiu $v0, $v0, 0x3", "ori $v0, $zero, 0xF5A7",
                           "ori $a2, $zero, 0xF5A8", "ori $v0, $zero, 0xF47B",
                           "ori $a2, $zero, 0xF47C", "addiu $a1, $a1, 0x1",
                           "bnez $a1, func_8003B280", "sh $zero, 0x26($t0)",
                           "sw $a2, 0x4($t0)", "sw $t1, 0x8($t0)", "sw $a3, 0xC($t0)"]))

# --- H. the reclass
rc = norm(func_body(big, "func_8003B298"))
fact("H", "the reclass func_8003B298: sh 0x31 -> obj+0 (the class-0x38 -> 0x31 transition, the pass-164 live-class pair), jal func_800379CC(obj, obj, 3), jal func_8003793C(obj)",
     "ori $v0, $zero, 0x31" in rc and "sh $v0, 0x0($s0)" in rc
     and "jal func_800379CC" in rc and "ori $a2, $zero, 0x3" in rc
     and "jal func_8003793C" in rc)

# --- I. the descriptor indirection census
def lane_classes(base, n, stop=0xFFFF):
    classes = {}
    va = base
    for _ in range(n):
        t = hw(va)
        if t is None or t == stop:
            break
        desc = wd(va + 4)
        cls = hw(desc)
        classes[cls] = classes.get(cls, 0) + 1
        va += 8
    return classes


lane1 = lane_classes(0x80092224, 800)
lane2 = lane_classes(0x800939F4, 450)


def obj_class(cls):
    rec = wd(0x80096E40 + cls * 4)
    return hw(rec) if rec else None


l1_obj = {cls: obj_class(cls) for cls in lane1}
l2_obj = {cls: obj_class(cls) for cls in lane2}
fact("I", "lane 1 (761 entries) desc classes = {0x11 x523, 0x12 x64, 0x15 x28, 0x17 x145, 0x80 x1}; their master records resolve to obj classes {0x60, 0xA0} - THE DEMO WAVES = CLASS-0x60 OBJECTS (the pass-160 op-row sequencer class) plus one 0xA0",
     lane1 == {0x11: 523, 0x12: 64, 0x15: 28, 0x17: 145, 0x80: 1}
     and set(l1_obj.values()) == {0x60, 0xA0})
fact("I", "lane 2 (400 entries) desc classes = {0x11 x68, 0x12 x22, 0x13 x154, 0x14 x38, 0x15 x62, 0x17 x55, 0x18 x1}; ALL resolve to obj class 0x60",
     lane2 == {0x11: 68, 0x12: 22, 0x13: 154, 0x14: 38, 0x15: 62, 0x17: 55, 0x18: 1}
     and set(l2_obj.values()) == {0x60})
print(f"lane1 classes: {lane1} -> obj {l1_obj}")
print(f"lane2 classes: {lane2} -> obj {l2_obj}")

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 167 - the movement program band: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
