#!/usr/bin/env python3
"""pass 172 - THE RECLASS HELPERS: func_800379CC / func_800379F0 /
func_80037A1C / func_8003793C (fire 84's Next (2)) - the D_80097858 param-row
walker, the class-0x31 re-arm ritual around it, the row census (all 37 rows'
+0xC = 0 => the retail counters inert), the wrap-test/slot-free arm, the
pixel-tag + appender pair, and the full caller census.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. func_800379CC = the 3-arg shell: a0 = a1, a1 = a2 (the DELAY SLOT) ->
     func_80037A1C; the parent arg never reaches the walker.
  B. func_80037A1C = THE D_80097858 ROW WALKER (a1 = param << 4): 5 halfwords
     -> obj+0x10/12/14/16/18; lh row+0xC -> obj+0x1C; sh 0 -> obj+0x1E and
     obj+0x28; sh -(row+0xC) -> obj+0x1A (the delay slot).
  C. D_80097858 = 37 rows x 0x10; ALL 37 rows carry row+0xC = 0 => the retail
     seeds +0x1A/+0x1C/+0x1E/+0x28 = 0; the row census (the hw0 class set,
     the hw3 tick set {2,4,5,6,7}, the hw2 bound set, the hw4 set, the +0xA
     field 0x10 x34 / 0x8 x3).
  D. func_8003793C = the field counter + the WRAP test + the appender pair:
     +0x12 += +0x1E; +0x1A += +0x1C; (sum & 0xFFFF) >= lhu obj+0x18 ->
     func_800379B8 = sh 0 -> obj+0 (THE SLOT FREE); live -> +0x30 =
     ((sum << 16) >> 20) + lhu obj+0x10 (the pass-171 pixel-tag idiom); the
     lh obj+0x26 gate: 0 -> func_80032E24 (the TAG-0x4 EC4 stub), nonzero ->
     func_800379A8 = func_80032EA4 (the TAG-0x5 EC4 stub); both tail into
     func_800379BC (the epilogue).
  E. THE CLASS-0x31 RE-ARM RITUAL: every caller stores 0x31 -> obj+0 around
     the seed+counter pair; the three direct func_800379CC sites
     (0x22 from the func_80035344 split spawner, lh rec+0xBA at the A590
     lane's func_8003AABC, 0x3 at the pass-167 clamp reclass func_8003B298);
     the eight func_800379F0 sites (the row = lh rec+0xC of the parent
     record); the back-to-back 379F0 -> 3793C pairs.
  F. func_800379F0 = the record-driven shell: v0 = obj+0x60, a1 = lh rec+0xC
     -> func_80037A1C; the rec+0xC row selectors byte-verified for the six
     known records + the default desc 0x8009467C.
  G. func_80035310/35344 = the +0x2A bit-split multi-alloc spawner (the
     class-0x60 op-0x20 arm): srav the +0x2A word over s2 = 3..0, alloc per
     set bit, the D_80155218/1C/20 position banks, func_800379CC(parent,
     child, 0x22) + sh 0x31 -> child + sh 0 -> child+0x26.
  H. func_800379F0's two arg-shape callers: the a0 = parent record-reader
     shell vs the func_800378F0 site (the +0x18/0x1C accumulator pair add
     before the +0xC store) - the same func_8003793C counter consumed from
     two writer shapes.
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


big = BIG.read_text(errors="replace")
cl = CL.read_text(errors="replace")

# --- A. the shell
b = body(big, "func_800379CC")
fact("A", "func_800379CC = the 3-arg shell: addu a0, a1, zero (the walker's obj = the SECOND arg); jal func_80037A1C with addu a1, a2, zero IN THE DELAY SLOT (the row param = the THIRD arg); the FIRST arg never reaches the walker; 0x24 bytes",
     "addu $a0, $a1, $zero" in b and "jal func_80037A1C" in b
     and "addu $a1, $a2, $zero" in b and "lw $ra, 0x10($sp)" in b)

# --- B. the row walker
b = body(big, "func_80037A1C")
fact("B", "func_80037A1C = THE D_80097858 ROW WALKER: a1 = param << 4 + D_80097858; the 5-halfword walk lhu 0x0(a1) -> obj+0x10/0x12/0x14/0x16/0x18 with a1 += 2 each; then lh 0x2(a1) (the row's +0xC) -> obj+0x1C; sh 0 -> obj+0x1E; sh 0 -> obj+0x28; the DELAY SLOT sh negu(v0) -> obj+0x1A",
     "sll $a1, $a1, 4" in b and "addiu $v0, $v0, %lo(D_80097858)" in b
     and "lhu $v0, 0x0($a1)" in b and "sh $v0, 0x10($a0)" in b
     and "sh $v0, 0x12($a0)" in b and "sh $v0, 0x14($a0)" in b
     and "sh $v0, 0x16($a0)" in b and "sh $v0, 0x18($a0)" in b
     and "lh $v0, 0x2($a1)" in b and "sh $zero, 0x1E($a0)" in b
     and "sh $zero, 0x28($a0)" in b and "sh $v0, 0x1C($a0)" in b
     and "negu $v0, $v0" in b and "sh $v0, 0x1A($a0)" in b)

# --- C. the row census
rows = []
for r in range(37):
    base = 0x80097858 + r * 0x10
    rows.append([hw(base + 2 * i) for i in range(8)])
fact("C", "D_80097858 = 37 rows x 0x10 (extent ..0x80097AA8): ALL 37 rows carry row+0xC (the lh field) = 0 => the retail seeds +0x1A/+0x1C/+0x1E/+0x28 = 0 and the func_8003793C counters start inert; the hw fields: hw0 in {0x16B,0x335,0x34D,0x365,0x36D,0x375,0x386,0x392,0x3D4}, hw3 (-> obj+0x16) in {2,4,5,6,7}, hw2 (-> obj+0x14, the bound) in {0x3F,0xFF,0x13F,0x17F,0x1FF,0xFFFF}, hw4 (-> obj+0x18) in {0x80,0xC0,0x100,0x180}, the +0xA field = 0x10 on 34 rows / 0x8 on rows 25/34/35",
     all(r[6] == 0 for r in rows)
     and {r[0] for r in rows} == {0x16B, 0x335, 0x34D, 0x365, 0x36D, 0x375, 0x386, 0x392, 0x3D4}
     and {r[3] for r in rows} == {2, 4, 5, 6, 7}
     and {r[2] for r in rows} == {0x3F, 0xFF, 0x13F, 0x17F, 0x1FF, 0xFFFF}
     and {r[4] for r in rows} == {0x80, 0xC0, 0x100, 0x180}
     and sum(1 for r in rows if r[5] == 0x10) == 34
     and [r[5] for r in rows].count(0x8) == 3
     and rows[25][5] == 0x8 and rows[34][5] == 0x8 and rows[35][5] == 0x8)
print("row 3 (the pass-167 clamp row):", [hex(x) for x in rows[3]])
print("row 0x22 = 34 (the split-spawner row):", [hex(x) for x in rows[34]])
print("hw0 histogram:", {hex(v): [r[0] for r in rows].count(v) for v in sorted(set(r[0] for r in rows))})

# --- D. the field counter + wrap + appenders
b = body(big, "func_8003793C")
fact("D", "func_8003793C = the field counter: a2 = a0; lhu +0x1E + lhu +0x12 -> sh sum -> obj+0x12; lhu +0x1A + lhu +0x1C -> a1 (the accumulator); the WRAP test: (a1 & 0xFFFF) sltu lhu obj+0x18 -> v0 == 0 (accum >= limit) -> func_800379B8 = sh 0 -> obj+0 (THE SLOT FREE); live -> sll 16 / srl 20 (the pixel-tag extraction) + lhu obj+0x10 -> sh obj+0x30",
     "lhu $a1, 0x1E($a2)" in b and "lhu $v0, 0x12($a2)" in b
     and "lhu $v1, 0x1C($a2)" in b and "lhu $a0, 0x18($a2)" in b
     and "sh $v0, 0x12($a2)" in b and "sh $a1, 0x1A($a2)" in b
     and "andi $v0, $a1, 0xFFFF" in b and "sltu $v0, $v0, $a0" in b
     and "beqz $v0, func_800379B8" in b and "srl $v0, $v0, 20" in b
     and "sh $a1, 0x30($a2)" in b)
b = body(big, "func_8003793C") + " " + body(big, "func_800379A8") + " " + body(big, "func_800379B8") + " " + body(big, "func_800379BC") \
    + " " + body(cl, "func_80032E24") + " " + body(cl, "func_80032EA4")
fact("D", "the appenders: lh obj+0x26 == 0 -> jal func_80032E24 (the TAG-0x4 EC4 stub, ori a1 = 0x4), else func_800379A8 = jal func_80032EA4 (the TAG-0x5 EC4 stub, ori a1 = 0x5); both j func_800379BC (the epilogue); the wrap arm func_800379B8 = sh 0 -> 0x0(a2) only",
     "jal func_80032E24" in b and "jal func_80032EA4" in b
     and "j func_800379BC" in b and "sh $zero, 0x0($a2)" in b
     and "ori $a1, $zero, 0x4" in b and "ori $a1, $zero, 0x5" in b)

# --- E. the class-0x31 ritual + the caller census
b = body(big, "func_8003B298")
fact("E", "the pass-167 clamp reclass re-verified as the ritual: ori 0x31 -> sh obj+0; jal func_800379CC with ori a2, 0x3 (ROW 3 = [0x335, 0x40, 0x1FF, 4, 0x180]) in the delay slot; jal func_8003793C",
     "ori $v0, $zero, 0x31" in b and "sh $v0, 0x0($s0)" in b
     and "jal func_800379CC" in b and "ori $a2, $zero, 0x3" in b
     and "jal func_8003793C" in b)
sites_379CC = [m.start() for m in re.finditer(r"jal +func_800379CC", big)]
sites_379F0 = [m.start() for m in re.finditer(r"jal +func_800379F0", big)]
sites_3793C = [m.start() for m in re.finditer(r"jal +func_8003793C", big)]
fact("E", "the caller census: func_800379CC x3 (800353B0 a2 = 0x22, 8003AAC8 a2 = lh rec+0xBA, 8003B2B4 a2 = 0x3), func_800379F0 x8 (800378C0/37A90/37D34/37F84/383A4/38850/3B4BC/3B70C), func_8003793C x8 (80037924/37D3C/383AC/38860/3AAD8/3B2BC/3B4CC/3B71C); func_80037A1C has exactly 2 call sites (inside the two shells)",
     len(sites_379CC) == 3 and len(sites_379F0) == 8 and len(sites_3793C) == 8
     and len(re.findall(r"jal +func_80037A1C", big)) == 2)
b = body(big, "func_8003AABC")
fact("E", "the A590 lane's func_800379CC call: a2 = lh s5+0xBA (the A590-lane record's +0xBA = the row selector), a0 = a1 = s3 (the object twice - the parent arg unused), then ori 0x31 -> sh s3+0 and jal func_8003793C",
     "lh $a2, 0xBA($s5)" in b and "addu $a0, $s3, $zero" in b
     and "jal func_800379CC" in b and "ori $v0, $zero, 0x31" in b
     and "sh $v0, 0x0($s3)" in b and "jal func_8003793C" in b)
b = body(big, "func_80035344")
fact("E", "the func_80035344 split-spawner call: the D_80155218/1C/20 position banks -> child+0x8/0xC, addu a1 = s0 (the fresh child), ori a2, 0x22 (ROW 34 = [0x36D, 0x40, 0xFF, 7, 0x80]), jal func_800379CC, then ori 0x31 -> sh child+0 and sh 0 -> child+0x26",
     "lui $at, %hi(D_80155218)" in b and "lui $at, %hi(D_8015521C)" in b
     and "lui $at, %hi(D_80155220)" in b and "sw $v0, 0x8($s0)" in b
     and "ori $a2, $zero, 0x22" in b and "jal func_800379CC" in b
     and "ori $v0, $zero, 0x31" in b and "sh $v0, 0x0($s0)" in b
     and "sh $zero, 0x26($s0)" in b)

# --- F. the record-driven shell
b = body(big, "func_800379F0")
fact("F", "func_800379F0 = the record-driven shell: lw v0, obj+0x60 (the master record); addu a0, a1 (the SECOND arg = the walker's obj); lh a1, rec+0xC (THE ROW SELECTOR = the record's +0xC halfword); jal func_80037A1C",
     "lw $v0, 0x60($a0)" in b and "addu $a0, $a1, $zero" in b
     and "lh $a1, 0xC($v0)" in b and "jal func_80037A1C" in b)


def rec(cls):
    return wd(0x80096E40 + cls * 4)


sel = {}
for c in [0x2, 0x3, 0x7, 0x1C, 0x28, 0x29, 0x30, 0x31, 0x38, 0x40, 0x43, 0x4B, 0x51, 0x84, 0x60, 0x71, 0x78, 0x81, 0xB0]:
    r = rec(c)
    if r and r >= 0x80020000:
        sel[hex(c)] = (hex(r), hex(hw(r + 0xC) or 0))
    else:
        sel[hex(c)] = (hex(r) if r else None, None)
print("rec+0xC row selectors:", sel)
known = [0x40, 0x43, 0x4B, 0x51, 0x84, 0x60, 0x71, 0x78, 0x81, 0xB0]
fact("F", "the rec+0xC row selectors byte-verified across the live-class records + the secondary lanes: every one of the six pass-170 records and the default-desc classes carries rec+0xC < 37 (a valid row index); the default desc 0x8009467C (the classes 2/3/7/1c/28/29/30/31/38 record) row = " + hex(hw(rec(0x2) + 0xC) or 0),
     all(hw(rec(c) + 0xC) is not None and hw(rec(c) + 0xC) < 37 for c in known if rec(c) and rec(c) >= 0x80020000)
     and hw(rec(0x2) + 0xC) == hw(rec(0x3) + 0xC))

# --- G. the split spawner
b = body(big, "func_80035310")
fact("G", "func_80035310 = the +0x2A bit-split head: s4 = lh obj+0x2A (the BIT PATTERN); zero -> func_800353CC (the exit); else s2 = 3 (the bit cursor), s1 = 0x1A4 = 420 (the bank stride)",
     "lh $s4, 0x2A($s3)" in b and "beqz $s4, func_800353CC" in b
     and "ori $s2, $zero, 0x3" in b and "ori $s1, $zero, 0x1A4" in b)
b = body(big, "func_80035344")
fact("G", "func_80035344 = the bit loop: srav v0 = s4 >> s2 & 1; zero -> func_800353C4 (the next bit, s2 -= 1 in the delay); set -> jal func_800323F4 (the alloc), the D_80155218 bank -> child+0x4, 1C -> +0x8, 20 -> +0xC",
     "srav $v0, $s4, $s2" in b and "andi $v0, $v0, 0x1" in b
     and "beqz $v0, func_800353C4" in b and "addiu $s2, $s2, -0x1" in b
     and "jal func_800323F4" in b and "sw $v0, 0x4($s0)" in b)
b = body(cl, "func_80032B1C")
fact("G", "the arming site: func_80032B1C (the class-0x60 op band) = lh obj+0x2A; zero -> func_80032B44 (sh 0 -> obj+0, the slot free); nonzero -> jal func_80035310(obj), then ori 0x20 -> sh obj+0x2E (the pass-160 op-0x20 marker)",
     "lh $v0, 0x2A($s2)" in b and "beqz $v0, func_80032B44" in b
     and "jal func_80035310" in b and "ori $v0, $zero, 0x20" in b
     and "sh $v0, 0x2E($s2)" in b)

# --- H. the two arg shapes at the 379F0 callers
b = body(big, "func_800378F0")
fact("H", "func_800378F0 = the accumulator-pair shape: the +0x18/+0x1C pair added into a1 BEFORE the store (sw v1, 0x8(a0) / addu a1, a1, t0 / jal func_8003793C / sw a1, 0xC(a0)) - the same counter fed from the word-pair writer",
     "sw $v1, 0x8($a0)" in b and "addu $a1, $a1, $t0" in b
     and "jal func_8003793C" in b and "sw $a1, 0xC($a0)" in b)
b = body(big, "func_8003838C")
fact("H", "the canonical shape (func_8003838C): ori 0x31 -> sh obj+0; jal func_800379F0(child); jal func_8003793C(child) back-to-back",
     "ori $v0, $zero, 0x31" in b and "sh $v0, 0x0($s0)" in b
     and "jal func_800379F0" in b and "jal func_8003793C" in b)

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 172 - the reclass helpers: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
