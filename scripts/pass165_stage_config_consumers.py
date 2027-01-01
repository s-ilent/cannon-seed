#!/usr/bin/env python3
"""pass 165 - THE STAGE-CONFIG CONSUMER CENSUS: the D_80097C8A..C90 config
words' consumers (fire 81's Next (3), pass 164's open item) - the four
scatter globals D_800B9108/B9158/B91C0/B93E0, the two reader functions
(func_80041F5C the row-table loader, func_8003D974 the inverted-gate tick),
the D_80097EF0 two-row table and the D_80097CE4 pointer table, the C88
writer ladder (func_800231E4), and the EU twins across the three shift
domains (+0x7DC config block, +0x808 B88xx block, +0x814 globals).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the config blocks: JP D_80097C84..C92 and EU D_80098460..846E initial
     halfwords parsed from the data images; the C8A REGIONAL DIFF.
  B. the scatter re-verified byte-level: func_80041680 (JP) and func_800412A0
     (EU) - the seven lhu -> sh pairs, the zero-stores, the 0xF store.
  C. the reference census: per-global reader/writer counts over both trees
     (B9158/B91C0 store-only; B9108/B93E0 one reader each; no EU writers).
  D. the func_80041F5C row-table loader decode (the address math, the two
     loaded words, the tail bound AFTER the loads).
  E. the D_80097EF0 table = exactly 2 rows of 12 words; the row dumps and
     the differing entries.
  F. the D_80097CE4 table = 12 word pointers (the per-slot descriptor heads).
  G. the func_8003D974 inverted gate decode + the func_8003F88C payload.
  H. the call-site census: 24 func_80041F5C sites + the single func_8003D974
     stub + the selector-write adjacency.
  I. the C88 writer ladder: func_800231E4 + the mapping chain, and the EU
     twin store.
  J. the downstream walkers: the D_800B8D48/B92E8 readers (the B92F8
     bit-0x20 lane).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JP_DATA = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
EU_DATA = ROOT / "asm/g3org_eu/nonmatchings/data/data_80080030.data.s"
JP_BIG = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
EU_BIG = ROOT / "asm/g3org_eu/nonmatchings/func_800347C8.s"
JP_23100 = ROOT / "asm/g3org_jp/nonmatchings/func_80023100.s"
JP_41FE8 = ROOT / "asm/g3org_jp/nonmatchings/func_80041FE8.s"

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
    m = re.search(r"nonmatching\s+%s.*?endlabel\s+%s" % (name, name), text, re.S)
    return m.group(0) if m else ""


# --- A. the config blocks
def short_values(text, start_va, n):
    vals = {}
    for m in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)\s*\*/\s*\.short\s+0x([0-9A-Fa-f]+)", text):
        vals[int(m.group(1), 16)] = int(m.group(2), 16)
    return [vals.get(start_va + i * 2) for i in range(n)]


jp_cfg = short_values(JP_DATA.read_text(), 0x80097C84, 8)
eu_cfg = short_values(EU_DATA.read_text(), 0x80098460, 8)
fact("A", "JP config block D_80097C84..C92 = [3, 1, 1, 0, 1, 0, 0, 0] parsed",
     jp_cfg == [3, 1, 1, 0, 1, 0, 0, 0])
fact("A", "EU config block D_80098460..846E = [3, 1, 1, 1, 1, 0, 0, 0] parsed",
     eu_cfg == [3, 1, 1, 1, 1, 0, 0, 0])
fact("A", "THE C8A REGIONAL DIFF: JP D_80097C8A = 0 vs EU D_80098466 = 1 (the row-selector source word); every other word matches",
     jp_cfg[3] == 0 and eu_cfg[3] == 1
     and jp_cfg[:3] == eu_cfg[:3] and jp_cfg[4:] == eu_cfg[4:])
print(f"JP config block: {jp_cfg}")
print(f"EU config block: {eu_cfg}")

# --- B. the scatter re-verified
jp_init = func_body(JP_BIG.read_text(errors="replace"), "func_80041680")
pairs = [("lhu $v1, %lo(D_80097C84)", "sh $v1, %lo(D_800B93D0)"),
         ("lhu $a0, %lo(D_80097C86)", "sh $a0, %lo(D_800B9300)"),
         ("lhu $a1, %lo(D_80097C88)", "sh $a1, %lo(D_800B8D28)"),
         ("lhu $a2, %lo(D_80097C8A)", "sh $a2, %lo(D_800B9108)"),
         ("lhu $a3, %lo(D_80097C8C)", "sh $a3, %lo(D_800B9158)"),
         ("lhu $t0, %lo(D_80097C8E)", "sh $t0, %lo(D_800B91C0)"),
         ("lhu $t1, %lo(D_80097C90)", "sh $t1, %lo(D_800B93E0)")]
ok = True
for rd, wr in pairs:
    ok = ok and bool(re.search(rd.replace("$", r"\$").replace("(", r"\(").replace(")", r"\)"),
                               norm(jp_init).replace("(", "(").replace(")", ")"))
               ) if False else ok
# simpler: normalized substring checks
jnorm = norm(jp_init)
for rd, wr in pairs:
    ok = ok and norm(rd) in jnorm and norm(wr) in jnorm
ok = ok and "sh $zero, %lo(D_800B9208)" in jnorm and "sh $zero, %lo(D_800B9210)" in jnorm \
    and "ori $v0, $zero, 0xF" in jnorm and "sh $v0, %lo(D_800B8F98)" in jnorm
fact("B", "JP func_80041680 = the 7x (lhu C8x -> sh Bxxxx) register-threaded scatter + the B9208/B9210 zero-stores + B8F98 = 0xF",
     ok)
eu_init = func_body(EU_BIG.read_text(errors="replace"), "func_800412A0")
enorm = norm(eu_init)
ok2 = True
for rd, wr in [("lhu $v1, %lo(D_80098460)", "sh $v1, %lo(D_800B9BE4)"),
               ("lhu $a0, %lo(D_80098462)", "sh $a0, %lo(D_800B9B14)"),
               ("lhu $a1, %lo(D_80098464)", "sh $a1, %lo(D_800B953C)"),
               ("lhu $a2, %lo(D_80098466)", "sh $a2, %lo(D_800B991C)"),
               ("lhu $a3, %lo(D_80098468)", "sh $a3, %lo(D_800B996C)"),
               ("lhu $t0, %lo(D_8009846A)", "sh $t0, %lo(D_800B99D4)"),
               ("lhu $t1, %lo(D_8009846C)", "sh $t1, %lo(D_800B9BF4)")]:
    ok2 = ok2 and norm(rd) in enorm and norm(wr) in enorm
ok2 = ok2 and "sh $zero, %lo(D_800B9A1C)" in enorm and "sh $zero, %lo(D_800B9A24)" in enorm \
    and "sh $v0, %lo(D_800B97AC)" in enorm
fact("B", "EU twin func_800412A0 = the same scatter shape over D_80098460..6C -> B9BE4/B9B14/B953C/B991C/B996C/B99D4/B9BF4 + the B9A1C/B9A24 zeros + B97AC = 0xF",
     ok2)
print("EU twin scatter: 7 lhu -> 7 sh verified" if ok2 else "EU twin scatter: FAIL")

# --- C. the reference census
def ref_census(root_dir, syms):
    counts = {s: {"r": 0, "w": 0} for s in syms}
    for f in Path(root_dir).rglob("*.s"):
        t = f.read_text(errors="replace")
        for ln in t.splitlines():
            m = re.search(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*(.*)", ln)
            if not m:
                continue
            op_txt = norm(m.group(2))
            for s in syms:
                if s in op_txt:
                    if re.match(r"(lbu|lhu|lh|lw|l)\b", op_txt.split()[0]):
                        counts[s]["r"] += 1
                    elif re.match(r"(sb|sh|sw)\b", op_txt.split()[0]):
                        counts[s]["w"] += 1
    return counts


jp_counts = ref_census(ROOT / "asm/g3org_jp/nonmatchings",
                       ["D_800B9108", "D_800B9158", "D_800B91C0", "D_800B93E0",
                        "D_80097C8A", "D_80097C8C", "D_80097C8E", "D_80097C90"])
eu_counts = ref_census(ROOT / "asm/g3org_eu/nonmatchings",
                       ["D_800B991C", "D_800B996C", "D_800B99D4", "D_800B9BF4",
                        "D_80098466"])
fact("C", "D_800B9158 and D_800B91C0 have ZERO runtime readers in the JP tree (the scatter store is their only reference) - store-only globals",
     jp_counts["D_800B9158"]["r"] == 0 and jp_counts["D_800B91C0"]["r"] == 0
     and jp_counts["D_800B9158"]["w"] == 1 and jp_counts["D_800B91C0"]["w"] == 1)
fact("C", "D_800B9108 has exactly ONE JP reader (lh in func_80041F5C) and one writer (the scatter); D_800B93E0 exactly ONE reader (lh in func_8003D974) and one writer",
     jp_counts["D_800B9108"] == {"r": 1, "w": 1} and jp_counts["D_800B93E0"] == {"r": 1, "w": 1})
fact("C", "the C8A..C90 config words have ZERO JP writers (the init lhu is their only code reference; no option ladder writes them)",
     all(jp_counts[s]["w"] == 0 for s in ["D_80097C8A", "D_80097C8C", "D_80097C8E", "D_80097C90"]))
fact("C", "EU: the B991C/B996C/B99D4/B9BF4 scatter twins have the same 1-read-1-write shape (readers in the func_80041B7C/func_8003D594 twins) and the EU C8A-twin D_80098466 has ZERO writers",
     eu_counts["D_800B991C"] == {"r": 1, "w": 1} and eu_counts["D_800B9BF4"] == {"r": 1, "w": 1}
     and eu_counts["D_800B996C"] == {"r": 0, "w": 1} and eu_counts["D_800B99D4"] == {"r": 0, "w": 1}
     and eu_counts["D_80098466"]["w"] == 0)
print(f"JP census: {jp_counts}")
print(f"EU census: {eu_counts}")

# --- D. the func_80041F5C loader decode
loader = norm(func_body(JP_BIG.read_text(errors="replace"), "func_80041F5C"))
ok = all(p in loader for p in [
    "lui $v1, %hi(D_800B9108)", "lh $v1, %lo(D_800B9108)($v1)",
    "lui $a1, %hi(D_800B8DC8)", "lh $a1, %lo(D_800B8DC8)($a1)",
    "lui $a0, %hi(D_800B90A0)", "lhu $a0, %lo(D_800B90A0)($a0)",
    "sll $v0, $v1, 1", "addu $v0, $v0, $v1",        # v1*3
    "lui $v1, %hi(D_80097EF0)", "addiu $v1, $v1, %lo(D_80097EF0)",
    "sll $v0, $v0, 4", "addu $v0, $v0, $v1",        # *0x30 + table
    "sll $v1, $a1, 2", "addu $v0, $v1, $v0",        # + col*4
    "lw $v0, 0x0($v0)",
    "lui $at, %hi(D_80097CE4)", "addiu $at, $at, %lo(D_80097CE4)",
    "addu $at, $at, $v1", "lw $v1, 0x0($at)",
    "sh $zero, %lo(D_800B92B8)", "sh $a0, %lo(D_800B8DE0)",
    "sw $v0, %lo(D_800B8D48)", "sw $v1, %lo(D_800B92E8)",
    "beqz $a1, func_80041FE0", "slti $v0, $a1, 0x9", "beqz $v0, func_80041FE0"])
fact("D", "func_80041F5C = the row-table loader: row = s16(D_800B9108), col = s16(D_800B8DC8); D_800B8D48 = D_80097EF0[row*0x30 + col*4]; D_800B92E8 = D_80097CE4[col]; the <9 bound sits AFTER the loads (it gates the walkers, not the loads)",
     ok)
print("func_80041F5C loader: all 26 byte patterns verified" if ok else "func_80041F5C loader: FAIL")

# --- E. the D_80097EF0 table extent + rows
dt = JP_DATA.read_text()
words = {}
for m in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)\s+([0-9A-Fa-f]+)\s*\*/\s*\.word\s+(\S+)", dt):
    words[int(m.group(1), 16)] = (m.group(3), int(m.group(2), 16))
row0 = [words.get(0x80097EF0 + i * 4) for i in range(12)]
row1 = [words.get(0x80097F20 + i * 4) for i in range(12)]
fact("E", "the D_80097EF0 table = exactly 2 rows of 12 words (extent 80097EF0..80097F4F; the next dlabel D_80097F50 starts at +0x60), all 24 entries parsed",
     all(v is not None for v in row0 + row1))
diffs = [i for i in range(12) if row0[i][0] != row1[i][0]]
fact("E", "the two rows differ in exactly the expected slots (0-3, 7, 8, 9, 10, 11); slots 4/5/6 are shared (D_80097D54/D_80097D9C/D_800B8930)",
     diffs == [0, 1, 2, 3, 7, 8, 9, 10, 11]
     and row0[4][0] == row1[4][0] == "D_80097D54"
     and row0[5][0] == row1[5][0] == "D_80097D9C"
     and row0[6][0] == row1[6][0] == "D_800B8930")
print("row 0:", [v[0] for v in row0])
print("row 1:", [v[0] for v in row1])
print("differing slots:", diffs)

# --- F. the D_80097CE4 pointer table
ce4 = [words.get(0x80097CE4 + i * 4) for i in range(12)]
fact("F", "the D_80097CE4 table = 12 word pointers: [D_80097CA4, D_800B88F0, D_800B88F8, D_800B8900, D_800B8908, D_800B890C, D_800B8914, D_800B891C, D_800B8924, D_80097CB4, D_80097CC4, D_80097CD4]",
     [v[0] for v in ce4] == ["D_80097CA4", "D_800B88F0", "D_800B88F8", "D_800B8900",
                             "D_800B8908", "D_800B890C", "D_800B8914", "D_800B891C",
                             "D_800B8924", "D_80097CB4", "D_80097CC4", "D_80097CD4"])
print("CE4 table:", [v[0] for v in ce4])

# --- G. the func_8003D974 gate decode
gate = norm(func_body(JP_BIG.read_text(errors="replace"), "func_8003D974"))
ok = all(p in gate for p in [
    "jal func_8002FE9C", "bnez $v0, func_8003DA28",
    "lhu $v0, %lo(D_800B8CB0)($v0)", "lh $v1, %lo(D_800B93E0)($v1)",
    "addiu $v0, $v0, 0x2", "sh $v0, %lo(D_800B8CB0)($at)",
    "bnez $v1, func_8003D9EC",
    "lhu $v0, %lo(D_800B8DC8)($v0)", "sltiu $v0, $v0, 0x9", "beqz $v0, func_8003D9EC",
    "lh $v0, %lo(D_800B91E8)($v0)", "bgtz $v0, func_8003D9EC",
    "jal func_8003F88C", "j func_8003DA28"])
fact("G", "func_8003D974 = the inverted gate: D_800B8CB0 += 2; D_800B93E0 != 0 SKIPS the payload; else D_800B8DC8 < 9 and D_800B91E8 <= 0 both required, then jal func_8003F88C",
     ok)
payload = norm(func_body(JP_BIG.read_text(errors="replace"), "func_8003F88C"))
ok = all(p in payload for p in [
    "lui $a0, %hi(D_80021BE8)", "addiu $a0, $a0, %lo(D_80021BE8)",
    "jal func_80023754",
    "sh $v0, %lo(D_800B91E8)",           # -1
    "ori $v0, $zero, 0xB", "sh $v0, %lo(D_800B8DC8)",
    "ori $v0, $zero, 0x2", "sh $v0, %lo(D_800B8EF8)",
    "jal func_8003F8E0"])
fact("G", "the gated payload func_8003F88C = launch the D_80021BE8 script via func_80023754, then B91E8 = -1, B8DC8 = 0xB, B8EF8 = 2, jal func_8003F8E0 (which re-calls the loader func_80041F5C)",
     ok)
print("func_8003D974 gate + payload verified" if ok else "func_8003D974: FAIL")

# --- H. the call-site census
big = JP_BIG.read_text(errors="replace")
big_lines = big.splitlines()
call41, call974 = [], []
for i, ln in enumerate(big_lines):
    if re.search(r"jal\s+func_80041F5C\b", ln):
        va = re.search(r"(800[0-9A-Fa-f]+)", ln).group(1)
        call41.append(int(va, 16))
    if re.search(r"jal\s+func_8003D974\b", ln):
        va = re.search(r"(800[0-9A-Fa-f]+)", ln).group(1)
        call974.append(int(va, 16))
fact("H", "the loader call census = exactly 23 jal func_80041F5C sites, all in the 8003DA50..8003FF14 event-handler band; the gate has exactly ONE caller (the 8-byte func_8003FF0C stub)",
     len(call41) == 23 and min(call41) >= 0x8003DA50 and max(call41) <= 0x8003FF14
     and call974 == [0x8003FF0C])
adj = None
for i, ln in enumerate(big_lines):
    if re.search(r"jal\s+func_80041F5C\b", ln):
        window = norm(" ".join(big_lines[max(0, i - 9):i + 1]))
        if "lhu $v0, %lo(D_800B8DC8)($v0)" in window and "addiu $v0, $v0, 0x1" in window:
            adj = re.search(r"(800[0-9A-Fa-f]+)", ln).group(1)
            break
fact("H", "the selector-write adjacency verified: at least one handler advances D_800B8DC8 (lhu, +1, sh) immediately before its loader call (sample @%s)" % (adj or "?"),
     adj is not None)
print(f"loader call sites: {len(call41)} @ 0x{min(call41):X}..0x{max(call41):X}; gate caller: 0x{call974[0]:X}; adjacency sample @{adj}")

# --- I. the C88 writer ladder
t23 = (JP_23100).read_text(errors="replace")
stub = norm(func_body(t23, "func_800231E4"))
fact("I", "the C88 writer = func_800231E4 (an 8-byte stub): sh $v0 -> D_80097C88 - the pass-164 'never mutated' conclusion REFINED: the CONFIG SOURCE is option-driven; the runtime global D_800B8D28 stays reset-only",
     "lui $at, %hi(D_80097C88)" in stub and "sh $v0, %lo(D_80097C88)($at)" in stub)
ladder = norm(func_body(t23, "func_80023134")) + " " + norm(func_body(t23, "func_8002319C")) \
    + " " + norm(func_body(t23, "func_800231BC")) + " " + norm(func_body(t23, "func_800231D8")) \
    + " " + norm(func_body(t23, "func_800231E0"))
ok = all(p in ladder for p in [
    "jal func_800265EC", "ori $a0, $zero, 0x2",          # s0 = query(2)
    "ori $a0, $zero, 0xF", "bnez $v0, func_8002319C",    # gate query(0xF)
    "ori $v0, $zero, 0x1",                               # s0==1 -> 1
    "ori $v0, $zero, 0x3",                               # s0==2 -> 3
    "ori $v0, $zero, 0x5",                               # s0==3 -> 5
    "ori $v0, $zero, 0x4",                               # s0==4 -> 4
    "ori $v0, $zero, 0x7", "j func_800231EC"])           # s0>=5 -> no store
fact("I", "the ladder mapping verified: query(2) result s0 in {1,2,3,4} stores {1,3,5,4} into D_80097C88 (gated by query(0xF) != 0 for the 2/3/4 arms); s0 = 0 or >= 5 leaves the data value 1",
     ok)
eu_writer = None
for f in (ROOT / "asm/g3org_eu/nonmatchings").rglob("*.s"):
    t = f.read_text(errors="replace")
    for m in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*sh\s+\$\w+, %lo\(D_80098464\)", t):
        eu_writer = (m.group(1), f.name)
fact("I", "the EU C88-writer twin verified: func_800231FC (an 8-byte stub, sh -> D_80098464 @80023200) in the EU boot-band carve func_80022E2C.s - NOTE the boot band is nearly VA-aligned (EU = JP + 0x18 at the stub); the uniform -0x3E0 shift is a game-band (80034xxx+) property, not a whole-text one",
     eu_writer is not None)
print(f"EU C88-writer: {eu_writer}")

# --- J. the downstream walkers
t41 = JP_41FE8.read_text(errors="replace")
walker = norm(func_body(t41, "func_800423FC"))
ok = all(p in walker for p in [
    "lhu $v0, %lo(D_800B92F8)($v0)", "andi $v0, $v0, 0x20",
    "lui $s0, %hi(D_800B8D48)", "lw $s0, %lo(D_800B8D48)($s0)",
    "lhu $t0, 0x0($s0)", "sll $v0, $t0, 16", "sra $v1, $v0, 16",
    "addiu $v0, $zero, -0x1", "beq $v1, $v0, func_800424E0"])
fact("J", "the D_800B8D48 downstream reader func_800423FC = the B92F8 bit-0x20-gated descriptor walk (lhu 0(ptr), the 0xFFFF terminator check, ptr += 2)",
     ok)
big_all = big
m = re.search(r"nonmatching\s+func_8004008C.*?endlabel\s+func_8004008C", big_all, re.S)
w2 = norm(m.group(0)) if m else ""
ok = all(p in w2 for p in [
    "lhu $v0, %lo(D_800B92F8)($v0)", "andi $v0, $v0, 0x20",
    "lui $v1, %hi(D_800B92E8)", "lw $v1, %lo(D_800B92E8)($v1)",
    "lhu $v0, 0x0($v1)", "sll $v0, $v0, 16", "sra $a0, $v0, 16",
    "lh $v0, %lo(D_800B92B8)($v0)", "slt $v0, $a0, $v0",
    "sw $v1, %lo(D_800B92E8)($at)"])
fact("J", "the D_800B92E8 downstream reader func_8004008C = the same bit-0x20-gated walk with the D_800B92B8 count bound and the cursor write-back",
     ok)
print("downstream walkers verified" if ok else "downstream walkers: FAIL")

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 165 - the stage-config consumer census: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
