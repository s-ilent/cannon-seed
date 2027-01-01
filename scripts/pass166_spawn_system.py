#!/usr/bin/env python3
"""pass 166 - THE SPAWN SYSTEM: func_80031ACC's cluster end to end (pass 160
Next (2), fire 81's Next (1)) - the list selector, the 12-byte event
scheduler, the wrapped-phase walker, the 8-byte spawn lanes (the
0x80092224/0x800939F4 lists), the gate (the class-0x18 arm + the late-window
div), the spawner func_80031F5C (the master-record fetch + the seed set +
the pass-155 fA8 confirmation), the mode dispatch (word/halfword coordinate
seeders), the secondary catch-up lane, the pool allocator bounds, AND the
D_800B8D70/B8E90 writers (pass 160 Next (3)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the pool: D_80178CC8..D_8017CFF8 = 0x4330 = exactly 100 slots x 0xAC;
     func_80032510 = the allocator (0xAC stride, h0 == 0 = free, 0x64 =
     failure).
  B. func_80031ACC = the list selector (the D_800B8ED0 gate over the game
     pair (D_80076D7C, D_8009738C) vs the demo pair (D_80076DA0,
     D_800973D4) -> D_800B9178/D_800B8D88); the two callers.
  C. func_80031B50 = the master spawn tick; func_80031C2C/31C54 = the
     124-slot tick walk (s1 < 0x7C, jalr D_8009740C[class], the PRNG step
     after every tick) - the pass-160 confirmations.
  D. the scheduler func_80031D20->31D3C: the 12-byte records {h time,
     w laneA, w laneB} at stride 0xC; the gate (frame D_800B90A0 >= time);
     anchor D_800B9130 = time; D_800B9220 = laneA; D_800B9050 = laneB;
     D_800B8DC0++; the wrapped phase D_800B8ED8 = frame - anchor;
     func_80032550 = D_800B8AE0 = D_8009780C[event].
  E. the two event lists parsed from the data image (3 records each, the
     0xFFFF terminator record) + the disabled D_800B8200 lane + the
     terminator question (the clock resets).
  F. the 0x80092224/0x800939F4 lane arrays: the 8-byte entries {h tA, h req,
     w desc} walked from the data image; the descriptor blob band.
  G. the primary walker func_80031E08: the advance-then-match walk (spawn on
     tA == phase or tA == phase-1; the 0x157E one-shot arm).
  H. the gate func_80031E78: the req min-stage, the pool alloc, the
     class-0x18 arm (stage >= 2, query(3), the D_800B91E8/0x64 >= 0x55
     late window).
  I. the spawner func_80031F5C: the master-record fetch and the seed set.
  J. the mode dispatch + the common tail.
  K. the secondary catch-up lane (func_800321D0/321FC/32248).
  L. the D_800B8D70/B8E90 writers (func_80031BE0, stride-8 secondary table)
     and their four reader sites - pass 160 Next (3)'s writer half.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CL = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
BIG = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
DAT1 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
DAT2 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
DAT3 = ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s"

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


# --- the memory image
mem = {}


def parse_data(path):
    for ln in path.read_text().splitlines():
        m = re.match(
            r"\s*/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)(?:\s+([0-9A-Fa-f]+))?\s*\*/\s*\.(word|short|byte|space)\s*(.*)",
            ln)
        if not m:
            continue
        va = int(m.group(1), 16)
        bh = m.group(2)
        d = m.group(3)
        v = m.group(4).strip()
        if d == "word":
            b = bytes.fromhex(bh) if bh and len(bh) == 8 else None
            if b is None:
                try:
                    val = int(v, 16) if v.startswith("0x") else int(v)
                    b = (val & 0xFFFFFFFF).to_bytes(4, "little")
                except ValueError:
                    b = b"\x00\x00\x00\x00"
            for i, byte in enumerate(b):
                mem[va + i] = byte
        elif d == "short":
            b = bytes.fromhex(bh) if bh and len(bh) == 4 else None
            if b is None:
                try:
                    val = int(v, 16) if v.startswith("0x") else int(v)
                    b = (val & 0xFFFF).to_bytes(2, "little")
                except ValueError:
                    b = b"\x00\x00"
            for i, byte in enumerate(b):
                mem[va + i] = byte


for p in (DAT1, DAT2, DAT3):
    parse_data(p)


def hw(va):
    if va in mem and va + 1 in mem:
        return mem[va] | (mem[va + 1] << 8)
    return None


def wd(va):
    if all(va + i in mem for i in range(4)):
        return mem[va] | (mem[va + 1] << 8) | (mem[va + 2] << 16) | (mem[va + 3] << 24)
    return None


cl = CL.read_text(errors="replace")

# --- A. the pool
diff = 0x8017CFF8 - 0x80178CC8
fact("A", "the object pool D_80178CC8..D_8017CFF8 = 0x%X bytes = exactly %d slots x 0xAC" % (diff, diff // 0xAC),
     diff == 0x4330 and diff % 0xAC == 0 and diff // 0xAC == 100)
alloc = norm(func_body(cl, "func_80032510"))
fact("A", "func_80032510 = the allocator: the 0xAC stride walk, h0 == 0 = the free slot, ori 0x64 = the failure return; func_8003246C = the wrapper with a0 = the caller's pool base (s0) and a1 = D_8017CFF8",
     "addiu $a0, $a0, 0xAC" in alloc and "ori $v0, $zero, 0x64" in alloc
     and "lh $v0, 0x0($a0)" in alloc and "beqz $v0, func_80032538" in alloc
     and "%lo(D_8017CFF8)" in norm(func_body(cl, "func_8003246C")))

# --- B. the list selector
sel = norm(func_body(cl, "func_80031ACC")) + " " + norm(func_body(cl, "func_80031B10")) \
    + " " + norm(func_body(cl, "func_80031B28"))
ok = all(p in sel for p in [
    "lh $v0, %lo(D_800B8ED0)($v0)", "bnez $v0, func_80031B10",
    "%lo(D_80076D7C)", "sw $v0, %lo(D_800B9178)($at)", "%lo(D_8009738C)",
    "%lo(D_80076DA0)", "%lo(D_800973D4)",
    "sw $v0, %lo(D_800B8D88)($at)", "sh $zero, %lo(D_800B8DC0)($at)",
    "sh $zero, %lo(D_800B8D90)($at)"])
fact("B", "func_80031ACC = the list selector: D_800B8ED0 != 0 -> the demo pair (&D_80076DA0 -> D_800B9178, D_800973D4 -> D_800B8D88) else the game pair (&D_80076D7C, D_8009738C); func_80031B28 zeroes D_800B8DC0/D_800B8D90",
     ok)
callers = []
for f in (ROOT / "asm/g3org_jp/nonmatchings").rglob("*.s"):
    t = f.read_text(errors="replace")
    for m in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*jal\s+func_80031ACC\b", t):
        callers.append((m.group(1), f.name))
fact("B", "func_80031ACC has exactly 2 callers: the game-band hook (func_8003FE54.s carve) and the boot band (func_80023100.s)",
     len(callers) == 2 and {f for _, f in callers} == {"func_80034BA8.s", "func_80023100.s"})
print(f"selector callers: {callers}")

# --- C. the master spawn tick + the 124-slot walk
tick = norm(func_body(cl, "func_80031B50"))
walk = norm(func_body(cl, "func_80031C2C")) + " " + norm(func_body(cl, "func_80031C54"))
ok = ("jal func_80031BE0" in tick and "jal func_80031D20" in tick and "jal func_80031C2C" in tick)
ok2 = all(p in walk for p in [
    "%lo(D_80178CC8)", "%lo(D_8009740C)", "jalr $v0", "addiu $s0, $s0, 0xAC",
    "jal func_800323CC", "slti $v0, $v0, 0x7C", "bnez $v0, func_80031C54"])
fact("C", "func_80031B50 = the master spawn tick (BE0 -> D20 -> C2C); func_80031C2C/31C54 = the tick walk over the D_80178CC8 pool, 0xAC stride, 124 slots (s1 < 0x7C), jalr D_8009740C[class], jal func_800323CC (the PRNG step) after every tick",
     ok and ok2)

# --- D. the scheduler
sched = norm(func_body(cl, "func_80031D20")) + " " + norm(func_body(cl, "func_80031D3C")) \
    + " " + norm(func_body(cl, "func_80031DC0")) + " " + norm(func_body(cl, "func_80032550"))
ok = all(p in sched for p in [
    "addiu $sp, $sp, -0x28", "sw $s2, 0x20($sp)",                       # the shared frame
    "%lo(D_800B9178)", "lhu $v1, 0x0($a1)", "sltu $v0, $v0, $v1",
    "lhu $v0, %lo(D_800B90A0)($v0)",                                    # the frame counter
    "lw $a0, 0x4($a1)", "lw $a1, 0x8($a1)",
    "sh $v1, %lo(D_800B9130)($at)", "sw $a0, %lo(D_800B9220)($at)",
    "sw $a1, %lo(D_800B9050)($at)", "addiu $v0, $v0, 0x1",
    "addiu $v0, $v0, 0xC", "j func_80031D3C",
    "subu $v0, $v0, $a0", "sh $v0, %lo(D_800B8ED8)($at)",               # the wrapped phase
    "sll $v0, $v0, 2", "%lo(D_8009780C)", "sw $v0, %lo(D_800B8AE0)($at)"])
fact("D", "the scheduler: func_80031D20's 0x28 frame falls through into func_80031D3C; the 12-byte records {h time, w laneA, w laneB} at stride 0xC; the gate = frame D_800B90A0 >= time; anchor D_800B9130 = time, D_800B9220 = laneA, D_800B9050 = laneB, D_800B8DC0++; the wrapped phase D_800B8ED8 = frame - anchor; func_80032550 = D_800B8AE0 = D_8009780C[event]",
     ok)
fact("D", "the shared frame closes: func_80031F44's epilogue restores ra/s2/s1/s0 from 0x24/0x20/0x1C/0x18 (the func_80031D20 layout)",
     "lw $ra, 0x24($sp)" in norm(func_body(cl, "func_80031F44"))
     and "lw $s2, 0x20($sp)" in norm(func_body(cl, "func_80031F44")))

# --- E. the two event lists
recs_g = [(0x80076D7C + i * 12) for i in range(3)]
recs_d = [(0x80076DA0 + i * 12) for i in range(3)]


def rec(va):
    return (hw(va), hw(va + 2), wd(va + 4), wd(va + 8))


g = [rec(va) for va in recs_g]
d = [rec(va) for va in recs_d]
fact("E", "the game list D_80076D7C = 3 records: {0, &D_800B884C, &D_800B8200}, {0x1201, &D_800B884C, &D_800B8200}, {0xFFFF, 0, 0, 0} (the 0xFFFF sentinel - the scheduler's frame < 0xFFFF gate always skips it, so the walk STOPS there; no null-lane crash)",
     g == [(0, 0, 0x800B884C, 0x800B8200), (0x1201, 0, 0x800B884C, 0x800B8200),
           (0xFFFF, 0, 0, 0)])
fact("E", "the demo list D_80076DA0 = 3 records: {0, &0x80092224, &D_80076810}, {0x189E, &0x800939F4, &D_80076C7C}, {0xFFFF, 0, 0, 0} (the 0xFFFF sentinel terminator)",
     d == [(0, 0, 0x80092224, 0x80076810), (0x189E, 0, 0x800939F4, 0x80076C7C),
           (0xFFFF, 0, 0, 0)])
fact("E", "the D_800B8200 lane = DISABLED: its word = 0xFFFFFFFF (tA = 0xFFFF; the walkers' tA > phase exits skip it forever)",
     wd(0x800B8200) == 0xFFFFFFFF)
print(f"game records: {g}")
print(f"demo records: {d}")

# --- F. the lane arrays
def walk_lane(va):
    entries = []
    while True:
        t, r, p = hw(va), hw(va + 2), wd(va + 4)
        if t is None or p is None or not (0x80089000 <= p < 0x80094000):
            break
        entries.append((t, r, p))
        va += 8
    return entries, (hw(va), hw(va + 2), wd(va + 4))


lane1, stop1 = walk_lane(0x80092224)
lane2, stop2 = walk_lane(0x800939F4)
fact("F", "the 0x80092224 demo lane = %d 8-byte entries {h tA, h req, w desc}; the walk stops on the 0xFFFF sentinel %s" % (len(lane1), stop1),
     stop1[0] == 0xFFFF and len(lane1) > 100)
fact("F", "the 0x800939F4 demo lane = %d entries; the walk stops on the 0xFFFF sentinel %s" % (len(lane2), stop2),
     stop2[0] == 0xFFFF and len(lane2) > 0)
descs1 = sorted(set(p for _, _, p in lane1))
descs2 = sorted(set(p for _, _, p in lane2))
fact("F", "the lane-1 descriptor band = %d distinct pointers, all at the 0x20 stride from D_80089104" % len(descs1),
     descs1 == [0x80089104 + i * 0x20 for i in range(len(descs1))])
fact("F", "the lane-2 descriptor band = %d distinct pointers, all at the 0x20 stride from 0x8008F024" % len(descs2),
     descs2 == [0x8008F024 + i * 0x20 for i in range(len(descs2))])
t1 = [e[0] for e in lane1]
fact("F", "the lane-1 tA sequence = the pass-160 event times (0x3E x5, 0x42, 0x46 x3, 0x48 x5, ...); the req halfword = 0, 2 or 3 (the min-stage gate)",
     t1[:5] == [0x3E] * 5 and t1[5] == 0x42 and t1[6:9] == [0x46] * 3
     and set(e[1] for e in lane1) <= {0, 2, 3})
print(f"lane1 ({len(lane1)} entries, descs {len(descs1)}): head {lane1[:6]} tail {lane1[-4:]}")
print(f"lane2 ({len(lane2)} entries, descs {len(descs2)}): {lane2}")
blob = [hw(0x80089104), hw(0x80089106), wd(0x80089108), wd(0x8008910C),
        wd(0x80089110), wd(0x80089114), wd(0x80089118)]
fact("F", "the first descriptor D_80089104 = {h class 0x11, h mode 0, coords 0x20D0/-0x96/0x23BE, w 0, w 0x80076DD4, w D_800B8200, w D_800B822C}",
     blob[0] == 0x11 and blob[1] == 0 and blob[2] == 0x20D0
     and blob[3] == 0xFFFFFF6A and blob[4] == 0x23BE and blob[5] == 0
     and blob[6] == 0x80076DD4)

# --- G. the primary walker
w = norm(func_body(cl, "func_80031E08"))
ok = all(p in w for p in [
    "lw $v1, %lo(D_800B9220)($v1)", "lhu $a0, %lo(D_800B8ED8)($a0)",
    "lhu $a2, 0x2($v1)", "lhu $a1, 0x0($v1)", "lw $s1, 0x4($v1)",
    "sltu $v0, $a0, $a1", "bnez $v0, func_80031F44",
    "addiu $v0, $v1, 0x8", "sw $v0, %lo(D_800B9220)($at)",
    "beq $a1, $a0, func_80031E78", "addiu $v0, $a0, -0x1",
    "beq $a1, $v0, func_80031E78", "bne $v0, $s2, func_80031E08",
    "ori $v0, $zero, 0x157E", "bne $a1, $v0, func_80031E08",
    "lw $v0, 0x8AC($gp)", "sw $s2, 0x8AC($gp)"])
fact("G", "the primary walker func_80031E08 = the advance-then-match walk: the 8-byte lane {h tA, h req, w desc}; RETURN while phase < tA; the cursor advances +8 per visit; spawn on tA == phase or tA == phase-1; the 0x157E one-shot arm (D_800B8ED0 == 1 + gp+0x8AC flag)",
     ok)

# --- H. the gate
gate = norm(func_body(cl, "func_80031E78")) + " " + norm(func_body(cl, "func_80031F04")) \
    + " " + norm(func_body(cl, "func_80031F1C")) + " " + norm(func_body(cl, "func_80031F30"))
ok = all(p in gate for p in [
    "lh $v1, %lo(D_800B9098)($v1)", "sra $v0, $v0, 16", "slt $v1, $v1, $v0",
    "bnez $v1, func_80031E08", "jal func_8003246C",
    "lh $v1, 0x0($s1)", "bne $v1, $v0, func_80031F30",  # v0 = 0x18
    "slti $v0, $v0, 0x2", "jal func_800265EC", "ori $a0, $zero, 0x3",
    "beq $v0, $s2, func_80031E08", "ori $v1, $zero, 0x64",
    "lh $v0, %lo(D_800B91E8)($v0)", "div $zero, $v0, $v1",
    "mflo $v0", "slti $v0, $v0, 0x55", "bnez $v0, func_80031E08",
    "jal func_80031F5C"])
fact("H", "the gate func_80031E78: skip while stage < the lane's req halfword; s0 = func_8003246C(s0) (the pool alloc); the class-0x18 desc takes the extra arm (stage >= 2, query(3) != 1, the late window D_800B91E8/0x64 >= 0x55); all other classes spawn directly via func_80031F30",
     ok)

# --- I. the spawner
sp = norm(func_body(cl, "func_80031F5C"))
ok = all(p in sp for p in [
    "lh $v0, 0x0($s1)", "sll $v0, $v0, 2", "%lo(D_80096E40)", "lw $a0, 0x0($at)",
    "sw $a0, 0x60($s0)", "lhu $v1, 0x0($a0)", "ori $v0, $zero, 0x1",
    "sh $v0, 0x28($s0)", "lh $v0, %lo(D_800B9098)($v0)",
    "sh $zero, 0x24($s0)", "sh $zero, 0x2A($s0)", "sh $v1, 0x0($s0)",
    "lhu $v1, 0xA($a0)", "sll $v0, $v0, 1", "addu $v0, $v0, $a0",
    "sh $v1, 0x2C($s0)", "lhu $v1, 0x14($v0)", "ori $v0, $zero, 0x64",
    "sh $v0, 0xA8($s0)", "sh $zero, 0x32($s0)", "sh $zero, 0x7C($s0)",
    "sh $zero, 0x7E($s0)", "sh $v1, 0x2E($s0)", "lhu $v0, 0x2($s1)",
    "andi $v1, $v0, 0x7"])
fact("I", "the spawner func_80031F5C: master record = D_80096E40[desc class]; seeds obj +0x60 = record, +0x28 = 1, +0x24/0x2A = 0, +0x0 = rec.class0, +0x2C = rec.0xA, +0x2E = rec[0x14 + stage*2] (THE PER-STAGE FIELD-A), +0xA8 = 0x64 (the pass-155 seed CONFIRMED at the source), +0x32/0x7C/0x7E = 0; mode = desc[1] & 7",
     ok)

# --- J. the mode dispatch + the tail
arms = norm(func_body(cl, "func_80032010")) + " " + norm(func_body(cl, "func_80032024")) \
    + " " + norm(func_body(cl, "func_80032034")) + " " + norm(func_body(cl, "func_80032048")) \
    + " " + norm(func_body(cl, "func_80032058"))
arm0 = norm(func_body(cl, "func_800320B0"))
arm1 = norm(func_body(cl, "func_800320F0"))
tail = norm(func_body(cl, "func_80032068"))
ok = ("beq $v1, $v0, func_80032048" in arms and "jal func_800320B0" in arms
      and "jal func_800320F0" in arms and "jal func_80032134" in arms
      and "printf" in arms and "%lo(D_80021568)" in arms)
ok = ok and all(p in arm0 for p in [
    "sh $zero, 0x26($a1)", "ori $v0, $zero, 0x800", "sh $v0, 0x24($a1)",
    "lw $v0, 0x4($a0)", "sw $v0, 0x48($a1)", "sw $v0, 0x4($a1)",
    "lw $v0, 0x8($a0)", "sw $v0, 0x4C($a1)", "sw $v0, 0x8($a1)",
    "lw $v0, 0xC($a0)", "sw $v0, 0x50($a1)"])
ok = ok and all(p in arm1 for p in [
    "ori $v0, $zero, 0x1", "sh $v0, 0x26($a1)", "sh $v0, 0x24($a1)",
    "lhu $v0, 0x4($a0)", "sh $v0, 0x4A($a1)", "sh $v0, 0x6($a1)",
    "lhu $v0, 0x8($a0)", "sh $v0, 0x4E($a1)", "sh $v0, 0xA($a1)",
    "lhu $v0, 0xC($a0)", "sh $v0, 0x52($a1)"])
ok = ok and all(p in tail for p in [
    "lhu $v0, 0x10($s1)", "sh $v0, 0x14($s0)", "lw $v0, 0x14($s1)",
    "sw $v0, 0x5C($s0)", "lw $v0, 0x18($s1)", "sw $v0, 0x54($s0)",
    "lw $v1, 0x1C($s1)", "addiu $v0, $zero, -0x1", "sh $v0, 0x6A($s0)",
    "sw $v1, 0x58($s0)"])
fact("J", "the mode dispatch: 0 = func_800320B0 (the WORD seeder: desc w4/8/0xC -> obj 0x48/4C/50 AND 0x4/8/0xC; +0x24 = 0x800, +0x26 = 0), 1 = func_800320F0 (the HALFWORD seeder: desc h4/8/0xC -> obj 0x4A/4E/52 AND 0x6/A/E; +0x24 = 0x800, +0x26 = 1), 2 = func_80032134, 3..7 = printf(D_80021568); the common tail func_80032068 (+0x14 = desc h0x10, +0x5C/0x54/0x58 = desc w0x14/0x18/0x1C, +0x6A = -1) - the pass-162 word/halfword gate arms CONFIRMED at the seed source",
     ok)

# --- K. the secondary lane
sec = norm(func_body(cl, "func_800321D0")) + " " + norm(func_body(cl, "func_800321FC")) \
    + " " + norm(func_body(cl, "func_80032248"))
ok = all(p in sec for p in [
    "lw $a1, %lo(D_800B9050)($a1)", "lhu $v0, %lo(D_800B8ED8)($v0)",
    "lhu $v1, 0x0($a1)", "sltu $v0, $v0, $v1", "bnez $v0, func_80032238",
    "lw $a0, 0x4($a1)", "jal func_80032248", "lhu $a0, 0x8($v0)",
    "addiu $v0, $v0, 0x8", "sw $v0, %lo(D_800B9050)($at)",
    "beqz $v1, func_800321FC",
    "%lo(D_80178CC8)", "jal func_8003241C", "lh $v0, 0x0($s0)",
    "bnez $v0, func_8003228C", "jal func_8003229C"])
fact("K", "the secondary catch-up lane: func_800321D0/321FC walk the D_800B9050 array (8-byte {h time, h ?, w ptr}) with catch-up semantics (skip while phase < time; the while phase >= next-time loop); func_80032248 = the D_80178CC8 alloc via func_8003241C + the desc h0 == 0 marker test + jal func_8003229C",
     ok)

# --- L. the B8D70/B8E90 writers
sw_w = norm(func_body(cl, "func_80031BE0"))
ok = all(p in sw_w for p in [
    "lw $a1, %lo(D_800B8D88)($a1)", "lhu $v1, 0x0($a1)", "sltu $v0, $v0, $v1",
    "addiu $v1, $a1, 0x8", "lhu $v0, 0x2($a1)", "lw $a0, 0x4($a1)",
    "sw $v1, %lo(D_800B8D88)($at)", "sh $v0, %lo(D_800B8E90)($at)",
    "sw $a0, %lo(D_800B8D70)($at)"])
fact("L", "THE D_800B8D70/B8E90 WRITERS FOUND: func_80031BE0 = the stride-8 walker over D_800B8D88 ({h time, h param, w ptr}); D_800B8E90 = the entry's param halfword, D_800B8D70 = the entry's pointer word",
     ok)
readers = []
for f in (ROOT / "asm/g3org_jp/nonmatchings").rglob("*.s"):
    t = f.read_text(errors="replace")
    for m in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*(l\w+)\s+\$\w+, %lo\((D_800B8D70|D_800B8E90)\)", t):
        readers.append((m.group(3), m.group(2), m.group(1)))
fact("L", "the reader census = exactly 4 sites: D_800B8E90 @8003B088 (lh, func_8003B078), D_800B8D70 @8003B1C4 (lw, func_8003B1C0), D_800B8E90 @8003B1E4 (lhu, func_8003B1E0), D_800B8E90 @8003B234 (lhu, func_8003B230)",
     sorted(readers) == [("D_800B8D70", "lw", "8003B1C4"), ("D_800B8E90", "lh", "8003B088"),
                         ("D_800B8E90", "lhu", "8003B1E4"), ("D_800B8E90", "lhu", "8003B234")])
print(f"B8D70/B8E90 readers: {sorted(readers)}")
sec_tbl = [(hw(0x8009738C + i * 8), hw(0x8009738C + i * 8 + 2), wd(0x8009738C + i * 8 + 4)) for i in range(4)]
fact("L", "the game secondary table D_8009738C = 4 stride-8 entries: {0,0,0}, {0x1200,1,0}, {0x1AC0,1,0xFFFFF300}, {0x1D00,0,0}",
     sec_tbl == [(0, 0, 0), (0x1200, 1, 0), (0x1AC0, 1, 0xFFFFF300), (0x1D00, 0, 0)])
print(f"game secondary table: {sec_tbl}")

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 166 - the spawn system: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
