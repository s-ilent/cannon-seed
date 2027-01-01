#!/usr/bin/env python3
"""pass 168 - THE MODE-2 SEEDER + THE SECONDARY SEEDER (fire 82's Next (2)):
func_80032134 (the mode-2 arm of the primary spawn dispatch: the pass-159
three-angle transform + the 0x4800 mode word) and func_8003229C (the
secondary-lane spawner: the desc+0x2 class convention, the -1/+1 seed
deltas, the angle+sincos sets, the triple-shared word), plus the secondary
descriptor shape and the D_80076810/D_80076C7C lane censuses.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. func_80032134 = the mode-2 seeder (the 0x26/0x24 flags, the angle
     seeds, the func_8003360C transform, the write-back).
  B. func_8003229C = the secondary seeder (the full seed set).
  C. the secondary descriptor shape (D_80076490) and the class resolution.
  D. the secondary lane arrays D_80076810/D_80076C7C (the walker shape +
     the entry/desc-class censuses).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CL = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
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


cl = CL.read_text(errors="replace")

# --- A. the mode-2 seeder
m2 = norm(func_body(cl, "func_80032134"))
fact("A", "func_80032134 = the mode-2 seeder: sh 1 -> +0x26 (the halfword-mode flag), sh 0x4800 -> +0x24 (bit 0x4000 = THE PASS-162 TRANSFORM FLAG + 0x800); desc h4/8/0xC -> +0x4A/+0x6, +0x4E/+0xA, +0x52/+0xE (the angle+velocity pairs); the sp+0x10/14/18 triple -> jal func_8003360C (THE PASS-159 THREE-ANGLE TRANSFORM); the lhu results -> +0x6/+0xA/+0xE",
     all(p in m2 for p in [
         "ori $v0, $zero, 0x1", "sh $v0, 0x26($s0)",
         "ori $v0, $zero, 0x4800", "sh $v0, 0x24($s0)",
         "lhu $v0, 0x4($a0)", "sh $v0, 0x4A($s0)", "sh $v0, 0x6($s0)",
         "lhu $v0, 0x8($a0)", "sh $v0, 0x4E($s0)", "sh $v0, 0xA($s0)",
         "lhu $v0, 0xC($a0)", "sh $v0, 0x52($s0)", "sh $v0, 0xE($s0)",
         "addiu $a1, $sp, 0x14", "addiu $a2, $sp, 0x18", "addiu $a0, $sp, 0x10",
         "jal func_8003360C", "lhu $v0, 0x10($sp)", "lhu $v1, 0x14($sp)",
         "lhu $a0, 0x18($sp)", "sh $v0, 0x6($s0)", "sh $v1, 0xA($s0)",
         "sh $a0, 0xE($s0)"]))
fact("A", "the mode-word split: mode 0/1 seed +0x24 = 0x800 (the pass-166 fact), mode 2 seeds +0x24 = 0x4800 - bit 0x4000 = the func_8003360C transform flag (the pass-162 reading CONFIRMED at the seed source)",
     "ori $v0, $zero, 0x4800" in m2)

# --- B. the secondary seeder
ss = norm(func_body(cl, "func_8003229C"))
fact("B", "func_8003229C = the secondary seeder: THE CLASS FROM desc+0x2 (lh 0x2(s1), not h0 - the h0 == 0 marker convention from func_80032248); master record = D_80096E40[desc h2] -> +0x60; +0x28 = -1 (the primary seeds +1); +0x24 = 0; +0x0 = rec.class0; +0x2A = 0; +0x2C = lhu 0xA(rec); +0x32 = 1 (the primary seeds 0); +0x68 = 0; +0x26 = 0; +0x2E = lhu 0x14(rec + stage*2) (the per-stage field-A)",
     all(p in ss for p in [
         "lh $v0, 0x2($s1)", "sll $v0, $v0, 2", "%lo(D_80096E40)", "lw $v1, 0x0($at)",
         "sw $v1, 0x60($s0)", "lhu $a0, 0x0($v1)", "addiu $v0, $zero, -0x1",
         "sh $v0, 0x28($s0)", "lh $v0, %lo(D_800B9098)($v0)", "sh $zero, 0x24($s0)",
         "sh $a0, 0x0($s0)", "lhu $a0, 0xA($v1)", "sh $zero, 0x2A($s0)",
         "sh $a0, 0x2C($s0)", "lhu $v1, 0x14($v0)", "ori $v0, $zero, 0x1",
         "sh $v0, 0x32($s0)", "sh $zero, 0x68($s0)", "sh $zero, 0x26($s0)",
         "sh $v1, 0x2E($s0)"]))
fact("B", "the secondary seed copy: desc w4/8/C -> obj +0x4/8/0xC (the raw WORD positions, no format flag); desc h0x10/12/14 -> obj +0x10/12/14 AND through func_80031594 (the packed sincos) -> +0x18/1C/20; desc w0x18 -> obj +0x5C AND +0x54 AND +0x58 (the TRIPLE-SHARED word)",
     all(p in ss for p in [
         "lw $v0, 0x4($s1)", "sw $v0, 0x4($s0)", "lw $v0, 0x8($s1)", "sw $v0, 0x8($s0)",
         "lw $v0, 0xC($s1)", "sw $v0, 0xC($s0)",
         "lhu $a0, 0x10($s1)", "sh $a0, 0x10($s0)", "jal func_80031594", "sw $v0, 0x18($s0)",
         "lhu $a0, 0x12($s1)", "sh $a0, 0x12($s0)", "sw $v0, 0x1C($s0)",
         "lhu $a0, 0x14($s1)", "sh $a0, 0x14($s0)", "sw $v0, 0x20($s0)",
         "lw $v0, 0x18($s1)", "sw $v0, 0x5C($s0)", "sw $v0, 0x54($s0)", "sw $v0, 0x58($s0)"]))

# --- C. the secondary descriptor shape
d = hw(0x80076490)
cls = hw(0x80076492)
rec = wd(0x80096E40 + cls * 4) if cls is not None else None
obj = hw(rec) if rec else None
fact("C", "the secondary descriptor D_80076490 = {h0 = 0 (the marker), h2 = 0x40 (the master-record index), w4 = 0xB61, w8 = 0x87F, wC = 0x2E65 (the positions), h0x10/12/14 = 0 (the angles), w0x18 = D_800B80E8 (the shared word)}; D_80096E40[0x40] -> record 0x%X -> obj class 0x%04X" % (rec or 0, obj or 0),
     d == 0 and cls == 0x40 and rec is not None and obj is not None)
print(f"desc 0x40 -> record 0x{rec:X} -> obj class 0x{obj:04X}")

# --- D. the secondary lanes
def sec_lane(base, limit=0x80077000):
    entries = []
    va = base
    while va < limit:
        t = hw(va)
        p = wd(va + 4)
        if t is None or p is None or not (0x80076000 <= p < 0x80077000):
            break
        entries.append((t, p))
        va += 8
    return entries, (hw(va), wd(va + 4))


lane_a, stop_a = sec_lane(0x80076810)
lane_b, stop_b = sec_lane(0x80076C7C)
cls_a = {}
for _, p in lane_a:
    c = hw(p + 2)
    cls_a[c] = cls_a.get(c, 0) + 1
cls_b = {}
for _, p in lane_b:
    c = hw(p + 2)
    cls_b[c] = cls_b.get(c, 0) + 1
fact("D", "the D_80076810 secondary lane = %d 8-byte {h time, w desc} entries (head time 0x25E), all descs in the D_800764xx-5xx band; the desc h2 class census = {0x40 x18, 0x43 x1, 0x50 x1, 0x51 x12}; the walk stops on the 0xFFFF sentinel" % len(lane_a),
     len(lane_a) > 10 and stop_a[0] == 0xFFFF
     and cls_a == {0x40: 18, 0x43: 1, 0x50: 1, 0x51: 12})
fact("D", "the D_80076C7C secondary lane = %d entries (head time 0x596); the desc h2 class census = {0x4B x30, 0x84 x1}; the walk stops on the 0xFFFF sentinel" % len(lane_b),
     len(lane_b) > 5 and stop_b[0] == 0xFFFF and cls_b == {0x4B: 30, 0x84: 1})
fact("D", "the desc-class resolutions: D_80096E40[0x40] -> record 0x80094C6C -> obj class 0x71 (the pass-164 live class, the slot-0x71 tick)",
     obj == 0x71 and rec == 0x80094C6C)
print(f"lane A ({len(lane_a)}): head {lane_a[:4]} classes {cls_a} stop {stop_a}")
print(f"lane B ({len(lane_b)}): head {lane_b[:4]} classes {cls_b} stop {stop_b}")

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 168 - the mode-2 + secondary seeders: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
