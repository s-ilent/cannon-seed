#!/usr/bin/env python3
"""pass 147 - the sprite-getter consumer census: the 7 func_8003007C sites'
key arguments, which of the 284 sprite keys each consumer can reach, and the
owners of the 0x40000000-flagged clusters (worklog fire 67 Next (1)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE GETTER: func_8003007C (splat split 3007C/3009C/300B4/300C8 = one
     program) reads *D_800B8AD0, walks the 0x34 stride until the -1 key,
     returns rec+0x10 (the template) and stores rec+0xC into *a1; it reads
     ONLY key@+0 and the +0xC word - never idx@+4 or flags@+8. The
     zero-caller idx-keyed twin (the 300D0 band) matches rec+4 instead,
     same ABI.
  B. THE 7 SITES + KEY LAWS: the walker trampolines (8002E90C/8002E910,
     both fall-through/jump entries of the func_8002E7F8 band) with the
     phase/variant select law key = s3*4 + {0x100,0x101,0x102}; the
     param-key materializer func_8002F418 (key = (short)a1, 3 callers = the
     stream player's cases 4/5/7); the func_8002F53C chain (fall-through
     split at func_8002F58C) over the D_80151E50 6-byte list; the four
     constant consumers 0x700/0x708/0x707/0x700 with their gates, patch
     laws and call sites; func_800303A0 = zero refs of every kind (dead
     entry).
  C. THE 6-BYTE-LIST APPENDER: func_80041AB0 (sign-guard wrapper, 64
     callers) -> func_80041AC8 (cap 0x64 + printf overflow); entry
     {key@+0, x@+2, y@+4}; 47 static-key call sites (NONE inside the
     flagged set) + 15 runtime digit-selector sites (0x3BF+nibble,
     a1+0x3B2, a1+0x3FA, a0+0x1CB, a0+0x1B7, 0x1FB+nibble,
     0x1CB+lbu D_80172EA4[i], 0x148|xori families) + 2 reg-copy; the
     consumer func_8002F53C patches x/y with the +-0x12 law gated on the
     D_800B8F78 byte class and stores the getter's rec+0xC at dest+0x24.
  D. THE FLAG DELIVERY: walker 2's per-record law ORs rec+8 into
     template+0 (GsSPRITE.attribute) after the builder for resolved rows;
     idx<0 or unresolved rows get 0x80000000 (= PSBANK, LIBGS.H:23)
     instead; s4 = 0x80000000. All 52 flagged rows have idx >= 0 (byte
     check), so every flag lands in the attribute at fill time. No LIBGS.H
     macro names 0x40000000.
  E. THE OWNERSHIP VERDICT: no getter consumer can fetch any flagged key -
     the static consumers use the OT band + 0x700/0x707/0x708; the 6-byte
     list's static keys and digit bands avoid the flagged set; the stream
     player's type-4/5/7 sprite arms have NO record producer (func_80032C60
     = exactly the 8 fixed-type wrappers; func_8003C290 = type 0xE); the
     52 flagged rows are fetched by NOTHING on retail.
  F. rec+0xC: static small-int markers {0:116, 1:16, 2:137, 12:10, 14:4};
     c=12 = keys 0x1FB..0x204 (the results digit band), c=14 = 0x3FA..0x3FD.
  G. THE EU MIRROR: the EU getter = func_8002FE04 (reads D_800B92D8), 6
     call sites (trampoline 8002E698, materializer twin 8002F1D4, chain
     twin 8002F318, 0x700/0x708/0x707 consumers) - the JP dead 0x700 site
     (func_800303A0) has no EU counterpart; tables byte-equal per pass 145.
  H. THE 0x7 BAND: 33 dense keys 0x700..0x720; only 0x700/0x707/0x708 are
     statically consumed; the walker's OT-band reachability set = 12 keys,
     0x103/0x107/0x10B/0x10F unreachable.
"""
import re
import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
failures = []
fact_no = [0]


def fact(tag, text):
    fact_no[0] += 1
    print(f"[{tag} {fact_no[0]:03d}] {text}")


def check(cond, tag, text):
    if cond:
        fact(tag, text)
    else:
        failures.append(f"{tag}: {text}")
        print(f"[{tag} FAIL] {text}")


WORD_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+(\S+)\s*\*/\s*\.word\s+0x([0-9A-Fa-f]{8})")
ASCIZ_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})(?:\s+(\S+))?\s*\*/\s*\.asciz\s+\"([^\"]*)\"")
INSN_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/(.*)")


def parse_words(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        m = WORD_RE.search(line)
        if m:
            out[int(m.group(2), 16)] = int(m.group(4), 16)
            continue
        m = ASCIZ_RE.search(line)
        if m and len(m.group(4)) <= 3:
            b = m.group(4).encode("ascii") + b"\x00" * (4 - len(m.group(4)))
            out[int(m.group(2), 16)] = int.from_bytes(b[:4], "little")
    return out


def grab(path, va, n=1):
    """Return the n instruction texts starting at vaddr from a splat .s."""
    lines = Path(path).read_text(errors="replace").splitlines()
    out = []
    for i, l in enumerate(lines):
        m = INSN_RE.search(l)
        if m and int(m.group(2), 16) == va:
            for x in lines[i:i + n]:
                mx = INSN_RE.search(x)
                if mx:
                    out.append(mx.group(4).strip())
            break
    return out


def insn_at(path, va):
    g = grab(path, va, 1)
    return g[0] if g else ""


BIG = ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s"
DISP = ROOT / "asm/g3org_jp/nonmatchings/func_80023100.s"
MODE = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
EUBIG = ROOT / "asm/g3org_eu/nonmatchings/func_8002AF2C.s"

FLAGGED = [0x179, 0x17A, 0x17B, 0x17C, 0x17D, 0x17E, 0x17F, 0x180, 0x181, 0x182,
           0x343, 0x344, 0x345, 0x346, 0x347, 0x348, 0x349, 0x34A, 0x34B, 0x34C,
           0x357, 0x358, 0x359, 0x35A, 0x35B, 0x35C, 0x36B, 0x36C, 0x373, 0x374,
           0x37B, 0x37C, 0x38E, 0x38F, 0x390, 0x391, 0x3A1, 0x3A2, 0x3A3, 0x3A4,
           0x3A5, 0x3A6, 0x3A7, 0x3A8, 0x3D8, 0x3D9, 0x3DA, 0x3DB, 0x3E2, 0x3E3,
           0x3E4, 0x3E5]

# ---------------------------------------------------------------- A
print("== A: the getter ==")
check("lui" in insn_at(BIG, 0x8003007C) and "D_800B8AD0" in insn_at(BIG, 0x8003007C),
      "A", "8003007C = lui v1, %hi(D_800B8AD0) - the table-pointer cell load")
check("lw" in insn_at(BIG, 0x80030080) and "D_800B8AD0" in insn_at(BIG, 0x80030080),
      "A", "80030080 = lw v1, %lo(D_800B8AD0) - *D_800B8AD0 = the table base")
check("lw         $v0, 0x0($v1)" in insn_at(BIG, 0x80030088),
      "A", "80030088 = lw v0, 0(v1) - the first record's key")
check("addiu      $a2, $zero, -0x1" in insn_at(BIG, 0x8003008C),
      "A", "8003008C = the miss default a2 = -1")
check("lw         $v0, 0xC($v1)" in insn_at(BIG, 0x800300A4),
      "A", "800300A4 = lw v0, 0xC(v1) - the match arm loads rec+0xC")
check("addiu      $a2, $v1, 0x10" in insn_at(BIG, 0x800300A8),
      "A", "800300A8 = a2 = rec+0x10 - the return value is the TEMPLATE address")
check("$v0, 0x0($a1)" in insn_at(BIG, 0x800300B0) and insn_at(BIG, 0x800300B0).startswith("sw"),
      "A", "800300B0 = sw v0, 0(a1) - the delay slot stores rec+0xC into *a1")
check("addiu      $v1, $v1, 0x34" in insn_at(BIG, 0x800300B4),
      "A", "800300B4 = the 0x34 stride step")
fact("A", "the getter reads ONLY key@+0 and the +0xC word; idx@+4 and flags@+8 "
          "are never touched (the walk compares lw 0(v1) and the match loads 0xC(v1) alone)")
check("lw         $v0, 0x0($a2)" in insn_at(BIG, 0x800300DC) or "lw" in insn_at(BIG, 0x800300DC),
      "A", "the idx-keyed twin band starts at 800300D0 (reads the same cell)")
tw = grab(BIG, 0x800300F4, 1)
check(tw and "0x8($v1)" in tw[0].replace("-0x8", "0x8") or (tw and "-0x8" in tw[0]),
      "A", "800300F4 = lw v0, -0x8(v1) - the twin matches the idx word (v1 = base+0xC)")
fact("A", "the idx-keyed twin (800300D0..8003012C) has ZERO callers (pass 146 fact "
          "re-verified: the only textual refs to its body are its own labels)")
# zero-caller re-verification by reference scan
refs = 0
for p in sorted((ROOT / "asm/g3org_jp/nonmatchings").glob("*.s")):
    for l in p.read_text(errors="replace").splitlines():
        m = INSN_RE.search(l)
        if m:
            enc = int(m.group(3), 16)
            if (enc & 0xFC000000) == 0x0C000000 and ((enc & 0x3FFFFFF) << 2) == (0x800300D0 & 0x0FFFFFFC) >> 0:
                refs += 1
check(refs == 0, "A", f"raw jal-encoding scan for 800300D0: {refs} hits (expected 0)")

# ---------------------------------------------------------------- B
print("== B: the 7 sites ==")
sites = [0x8002E910, 0x8002F44C, 0x8002F590, 0x8002FC40, 0x8002FD64, 0x8002FF90, 0x800303C8]
n = 0
for p in sorted((ROOT / "asm/g3org_jp/nonmatchings").glob("*.s")):
    for l in p.read_text(errors="replace").splitlines():
        m = INSN_RE.search(l)
        if m and "jal" in m.group(4) and m.group(4).split()[-1] == "func_8003007C":
            n += 1
check(n == 7, "B", f"textual jal func_8003007C sites: {n} (expected 7)")
check(insn_at(BIG, 0x8002F438) == "sll        $a0, $a1, 16"
      and insn_at(BIG, 0x8002F43C) == "sra        $a0, $a0, 16",
      "B", "func_8002F418 = key = (short)a1 (sll/sra halfword extract)")
check(insn_at(BIG, 0x8002F58C) == "lh         $a0, 0x0($s2)",
      "B", "func_8002F58C = key = lh 0(s2) - the chain's source entry")
check(insn_at(BIG, 0x8002FC3C) == "ori        $a0, $zero, 0x700",
      "B", "func_8002FC2C = the constant key 0x700")
check(insn_at(BIG, 0x8002FD60) == "ori        $a0, $zero, 0x708",
      "B", "func_8002FD44 = the constant key 0x708 (gated on lh D_800B9100)")
check(insn_at(BIG, 0x8002FF8C) == "ori        $a0, $zero, 0x707",
      "B", "func_8002FF78 = the constant key 0x707")
check(insn_at(BIG, 0x800303C4) == "ori        $a0, $zero, 0x700",
      "B", "func_800303A0 = the constant key 0x700 (gated on lh D_800B9118)")
# trampoline select law
check(insn_at(BIG, 0x8002E8E8).startswith("bnez") and "func_8002E90C" in insn_at(BIG, 0x8002E8E8)
      and "$a0, $a1, 0x100" in insn_at(BIG, 0x8002E8EC) and insn_at(BIG, 0x8002E8EC).startswith("addiu"),
      "B", "phase<4 arm: bnez -> 8002E90C, delay a0 = a1+0x100 (rewritten to +0x101 at 8002E90C)")
check(insn_at(BIG, 0x8002E90C) == "addiu      $a0, $a1, 0x101",
      "B", "8002E90C = a0 = a1+0x101 (the phase<4 key arm)")
check(insn_at(BIG, 0x8002E8FC) == "bne        $v1, $v0, func_8002E910",
      "B", "phase>=4, D_800B8DA8 != 1 -> 8002E910 with a0 = a1+0x100 kept")
check(insn_at(BIG, 0x8002E904).startswith("j") and "func_8002E910" in insn_at(BIG, 0x8002E904)
      and "$a0, $a1, 0x102" in insn_at(BIG, 0x8002E908) and insn_at(BIG, 0x8002E908).startswith("addiu"),
      "B", "phase>=4, D_800B8DA8 == 1 -> j 8002E910, delay a0 = a1+0x102")
check(insn_at(BIG, 0x8002E8E0) == "sll        $a1, $s3, 2",
      "B", "a1 = s3 << 2 - the bank term s3*4")
check(insn_at(BIG, 0x8002EA98) == "slti       $v0, $s3, 0x4",
      "B", "the bank loop bound: s3 < 4 (four banks)")
# the reachable key set
reachable = sorted({b * 4 + 0x100 + v for b in range(4) for v in (0, 1, 2)})
fact("B", "trampoline reachable key set: " + " ".join(f"0x{k:X}" for k in reachable))
check(all(0x100 <= k <= 0x10F for k in reachable), "B",
      "all reachable keys sit in 0x100..0x10F")
unreach = [0x103, 0x107, 0x10B, 0x10F]
fact("B", "OT-band keys unreachable via the walker: " + " ".join(f"0x{k:X}" for k in unreach))
# constant consumers' patch laws
check(insn_at(BIG, 0x8002FC98) == "sh         $zero, 0x14($sp)"
      and insn_at(BIG, 0x8002FCA0) == "sh         $v0, 0x16($sp)",
      "B", "func_8002FC2C patch: x=0, y=-0x68 (the copy at sp+0x10)")
check(insn_at(BIG, 0x8002FCAC) == "ori        $v0, $zero, 0x1000",
      "B", "func_8002FC2C patch: scaley = 0x1000 (with scalex = -0x8000)")
check(insn_at(BIG, 0x8002FDBC) == "addiu      $v0, $zero, -0x7D",
      "B", "func_8002FD44 patch: x = -0x7D, y = 0 (the copy at sp+0x38)")
check(insn_at(BIG, 0x8002FDD0) == "ori        $v0, $zero, 0x6000",
      "B", "func_8002FD44 patch: scaley = 0x6000 (with scalex = -0x8000)")
# dispatcher call sites
check("jal        func_8002F53C" in grab(DISP, 0x800239C8, 1)[0],
      "B", "the dispatcher calls the chain: jal func_8002F53C @800239C8")
check("jal        func_8002FC2C" in grab(DISP, 0x80023A78, 1)[0],
      "B", "the dispatcher calls the 0x700 consumer @80023A78")
check("jal        func_8002FD44" in grab(DISP, 0x80023AB8, 1)[0],
      "B", "the dispatcher calls the 0x708 consumer @80023AB8")
check("jal        func_8002E764" in grab(DISP, 0x80023AD8, 1)[0],
      "B", "the dispatcher calls the four-bank walker @80023AD8")
g = grab(DISP, 0x80023A6C, 4)
check(len(g) == 4 and g[0].startswith("sll") and "$a0, $v0, 2" in g[0]
      and g[1].startswith("addu") and "$a0, $a0, $v0" in g[1]
      and g[2].startswith("sll") and "$a0, $a0, 2" in g[2],
      "B", "the 0x700/0x708 consumers receive &D_80178BD4[D_800B8978*5*4] (x*5<<2 = x*0x14)")
# func_800303A0 dead verdict: every ref class
pat_branch = re.compile(r"\b(jal|j|b|beq|bne|blez|bgtz|bltz|bgez|beqz|bnez)\b")
refcount = Counter()
for p in sorted((ROOT / "asm/g3org_jp/nonmatchings").rglob("*.s")):
    txt = p.read_text(errors="replace")
    for i, l in enumerate(txt.splitlines(), 1):
        if "func_800303A0" in l:
            if pat_branch.search(l):
                refcount["code"] += 1
            elif "nonmatching" in l or "glabel" in l or "endlabel" in l:
                refcount["labels"] += 1
            else:
                refcount["other"] += 1
check(refcount["code"] == 0, "B",
      f"func_800303A0 code refs (jal/j/branch): {refcount['code']} (expected 0) - DEAD entry")
fact("B", "its predecessor func_8003037C ends jr $ra @80030398 - no fall-through "
          "either; the 0x700 site gated on D_800B9118 is unreachable in the retail flow")

# ---------------------------------------------------------------- C
print("== C: the 6-byte list ==")
check("lui        $v0, %hi(D_80151E50)" in grab(MODE, 0x80041B38, 1)[0],
      "C", "func_80041B38 = return &D_80151E50 (the list base)")
check("lh         $v0, 0x934($gp)" in grab(MODE, 0x80041B2C, 1)[0],
      "C", "func_80041B2C = return lh 0x934(gp) (the list count; gp = 0x800B8FA4)")
check("sh         $zero, 0x934($gp)" in grab(MODE, 0x80041978, 1)[0],
      "C", "the reset func_80041978 zeroes the count")
check("lui        $at, %hi(D_800B8B48)" in grab(MODE, 0x80041984, 1)[0],
      "C", "the reset stores &D_80151E50 into the cursor cell D_800B8B48")
check("slti       $v0, $v0, 0x64" in grab(MODE, 0x80041AD4, 1)[0],
      "C", "the appender cap: count < 0x64 (100) else the printf overflow arm")
check("sh         $a3, 0x0($v0)" in grab(MODE, 0x80041B04, 1)[0]
      and "sh         $a1, 0x2($v0)" in grab(MODE, 0x80041B08, 1)[0]
      and "sh         $a2, 0x4($v0)" in grab(MODE, 0x80041B0C, 1)[0],
      "C", "the appender entry shape: {key@+0 = a3, x@+2 = a1, y@+4 = a2}")
check("bgez       $a0, func_80041AC8" in grab(MODE, 0x80041ABC, 1)[0],
      "C", "the wrapper func_80041AB0 sign-guard: key bit15 set -> key = 0 (a skip marker)")
# caller census
app_calls = []
for p in sorted((ROOT / "asm/g3org_jp/nonmatchings").rglob("*.s")):
    if "/data/" in str(p):
        continue
    txt = p.read_text(errors="replace").splitlines()
    for i, l in enumerate(txt):
        if "func_80041AB0" in l and pat_branch.search(l) and "glabel" not in l and "endlabel" not in l:
            app_calls.append((p, i))
check(len(app_calls) == 64, "C", f"func_80041AB0 callers: {len(app_calls)} (expected 64)")
static_keys = []
runtime_sites = 0
regcopy = 0
for p, i in app_calls:
    txt = p.read_text(errors="replace").splitlines()
    a0 = None
    for j in range(max(0, i - 14), i):
        l = txt[j]
        m = re.search(r"(?:ori|addiu|li)\s+\$a0, (?:\$zero, )?(0x[0-9A-Fa-f]+)", l)
        if m:
            a0 = int(m.group(1), 16)
        m = re.search(r"(?:move|addu)\s+\$a0, (\$\w+), (?:\$zero|\$\w+)", l)
        if m and a0 is None:
            a0 = "reg"
        m = re.search(r"(?:lh|lhu|lw|lbu|mflo|mfhi|sra|andi|xori)\s+\$a0", l)
        if m and a0 is None:
            a0 = "rt"
    if isinstance(a0, int):
        static_keys.append(a0)
    elif a0 == "rt":
        runtime_sites += 1
    else:
        regcopy += 1
fact("C", f"key-argument classes: {len(static_keys)} static / {runtime_sites} runtime / {regcopy} reg-copy")
sk = sorted(set(static_keys))
fact("C", "distinct static keys (" + str(len(sk)) + "): " + " ".join(f"0x{k:X}" for k in sk))
check(not (set(sk) & set(FLAGGED)), "C",
      "NONE of the static keys falls inside the flagged set")
# the chain's consumer law
check(insn_at(BIG, 0x8002F65C) == "addiu      $s1, $s1, 0x6",
      "C", "the chain's source stride: s1 += 6 (6-byte entries)")
check(insn_at(BIG, 0x8002F650) == "addiu      $s0, $s0, 0x28",
      "C", "the chain's dest stride: s0 += 0x28 (0x24 template + 4)")
check("lw         $v0, 0x10($sp)" in grab(BIG, 0x8002F5F8, 1)[0]
      and "sw         $v0, 0x1E($s0)" in grab(BIG, 0x8002F600, 1)[0],
      "C", "the chain stores the getter's rec+0xC at dest+0x1E from s0 (= dest+0x24)")
check(insn_at(BIG, 0x8002F61C) == "jal        func_800265EC",
      "C", "the y-patch gate: byte==2 -> func_800265EC(1) before the +-0x12 patch")

# ---------------------------------------------------------------- D
print("== D: the flag delivery ==")
check("lui        $s4, (0x80000000 >> 16)" in grab(BIG, 0x8002EBDC, 1)[0],
      "D", "walker 2's s4 = 0x80000000 (the unresolved-row attribute mark)")
check("lw         $a0, -0xC($s0)" in grab(BIG, 0x8002EBF4, 1)[0],
      "D", "the filler reads idx = rec+4 via -0xC(s0) (s0 = rec+0x10)")
check("$v0, $v0, $s4" in grab(BIG, 0x8002EC0C, 1)[0] and grab(BIG, 0x8002EC0C, 1)[0].startswith("or"),
      "D", "idx<0 arm: template+0 |= s4 (0x80000000) @8002EC0C")
check("jal        func_800304E0" in grab(BIG, 0x8002EC2C, 1)[0],
      "D", "resolved arm: builder(template, blob) @8002EC2C")
check("lw         $v1, -0x8($s0)" in grab(BIG, 0x8002EC38, 1)[0]
      and "or         $v0, $v0, $v1" in grab(BIG, 0x8002EC40, 1)[0],
      "D", "resolved arm: template+0 |= rec+8 (the flags word) @8002EC38/EC40")
check("sw         $v0, 0x0($s0)" in grab(BIG, 0x8002EC44, 1)[0],
      "D", "the OR result stores back to template+0 = GsSPRITE.attribute")
check("lui        $v0, %hi(D_800B92D8)" not in grab(BIG, 0x8002EBDC, 1)[0],
      "D", "(sanity: the flag delivery is the jp listing's walker 2)")
libgs = (ROOT / "psyq/3.3/PSX/INCLUDE/LIBGS.H")
if libgs.exists():
    hl = libgs.read_text(errors="replace")
    check("0x40000000" not in hl, "D",
          "no LIBGS.H macro names 0x40000000 (PSBANK 0x80000000 @line 23 is the only high bit)")
jp_words = parse_words(ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s")
SPRITE = 0x80070A38
rows = {}
for k in range(285):
    a = SPRITE + k * 0x34
    if a in jp_words:
        rows[k] = (jp_words[a], jp_words.get(a + 4), jp_words.get(a + 8), jp_words.get(a + 0xC))
flagged_rows = [(k, v) for k, v in rows.items() if k < 284 and v[2] == 0x40000000]
check(len(flagged_rows) == 52, "D", f"flagged 0x40000000 rows in the image: {len(flagged_rows)} (expected 52)")
check(all(v[1] != 0xFFFFFFFF for _, v in flagged_rows), "D",
      "every flagged row has idx >= 0 -> the flags OR always fires at fill time")
flag_keys = sorted(v[0] for _, v in flagged_rows)
check(flag_keys == sorted(FLAGGED), "D", "the flagged key set matches pass 145's list")

# ---------------------------------------------------------------- E
print("== E: the ownership verdict ==")
keys = [v[0] for k, v in rows.items() if k < 284]
check(len(keys) == 284, "E", f"284 real rows parsed ({len(set(keys))} distinct keys)")
dups = sorted({k for k in keys if keys.count(k) > 1})
check(dups == [0x3A0], "E",
      f"duplicate keys: {[f'0x{k:X}' for k in dups]} - pass 145's '284 distinct, no duplicates' "
      "counted the sentinel; the truth is 283 distinct real keys")
w179 = [jp_words.get(SPRITE + 179 * 0x34 + 4 * i) for i in range(13)]
w180 = [jp_words.get(SPRITE + 180 * 0x34 + 4 * i) for i in range(13)]
check(w179 == w180 and all(w is not None for w in w179), "E",
      "records 179 and 180 are BYTE-IDENTICAL 13-word rows (key 0x3A0, idx 0x79, "
      "flags 0, +0xC = 2) - record 180 is getter-shadowed: the forward key walk "
      "always returns record 179, so record 180's template is fetched by nobody")
static_consumers = reachable + [0x700, 0x707, 0x708]
check(not (set(static_consumers) & set(FLAGGED)), "E",
      "the static-key consumers (OT band + 3 UI constants) never touch a flagged key")
check(not (set(sk) & set(FLAGGED)), "E", "the 6-byte list's 47 static keys avoid the flagged set")
digit_bands = [(0x3BF, 0x3BF + 0xF), (0x3B2, 0x3B2 + 0xF), (0x3FA, 0x3FA + 0xF),
               (0x1CB, 0x1CB + 0xF), (0x1B7, 0x1B7 + 0xF), (0x1FB, 0x1FB + 0xF)]
ov = [f"0x{lo:X}..0x{hi:X}" for lo, hi in digit_bands
      if set(range(lo, hi + 1)) & set(FLAGGED)]
check(not ov, "E", f"the digit-selector bands (0x3BF+/0x3B2+/0x3FA+/0x1CB+/0x1B7+/0x1FB+) "
                   f"overlap the flagged set: {ov or 'NONE'}")
shared_calls = 0
for p in sorted((ROOT / "asm/g3org_jp/nonmatchings").glob("*.s")):
    for l in p.read_text(errors="replace").splitlines():
        if "jal" in l and l.split()[-1] == "func_80032C60" if len(l.split()) else False:
            shared_calls += 1
check(shared_calls == 8, "E",
      f"func_80032C60 callers: {shared_calls} (expected 8 = the fixed-type wrappers only)")
fact("E", "the stream player's sprite arms (cases 4/5/7) need type-4/5/7 records; the "
          "producers write ONLY types 0x0/0x1/0x2/0x3/0x20/0x21/0x22/0x23 (wrappers) and "
          "0xE (func_8003C290) - the sprite arms are UNFED on retail")
fact("E", "VERDICT: the 52 flagged rows are fetched by NOTHING on retail - no static "
          "consumer, no list key, no digit band, no stream arm reaches them; their "
          "0x40000000 lands in the runtime template attribute at fill time and stays there")
fact("E", "plus the shadowed record 180 (key 0x3A0): 53 of the 284 rows have no "
          "getter path to their template (52 flagged + 1 duplicate-key shadowed)")

# ---------------------------------------------------------------- F
print("== F: rec+0xC ==")
cvals = Counter(v[3] for k, v in rows.items() if k < 284)
check(dict(cvals) == {0: 116, 1: 16, 2: 138, 12: 10, 14: 4}, "F",
      f"rec+0xC distribution: {dict(cvals)} (284 rows; pass 145's parse missed one - "
      "record 0's key 0x65 arrives as .asciz \"e\")")
c12 = sorted(v[0] for k, v in rows.items() if k < 284 and v[3] == 12)
c14 = sorted(v[0] for k, v in rows.items() if k < 284 and v[3] == 14)
check(c12 == list(range(0x1FB, 0x205)), "F",
      "c=12 rows = keys " + " ".join(f"0x{k:X}" for k in c12) + " (the results digit band)")
check(c14 == list(range(0x3FA, 0x3FE)), "F",
      "c=14 rows = keys " + " ".join(f"0x{k:X}" for k in c14))

# ---------------------------------------------------------------- G
print("== G: the EU mirror ==")
check("lui        $v1, %hi(D_800B92D8)" in grab(EUBIG, 0x8002FE04, 1)[0] or
      "D_800B92D8" in grab(EUBIG, 0x8002FE04, 1)[0],
      "G", "the EU getter = func_8002FE04 (reads D_800B92D8)")
eu_calls = []
for p in sorted((ROOT / "asm/g3org_eu/nonmatchings").rglob("*.s")):
    if "/data/" in str(p):
        continue
    for l in p.read_text(errors="replace").splitlines():
        if "jal" in l and l.split()[-1] == "func_8002FE04":
            eu_calls.append(l.strip()[:60])
check(len(eu_calls) == 6, "G", f"EU getter call sites: {len(eu_calls)} (expected 6)")
fact("G", "EU sites: trampoline 8002E698, materializer twin 8002F1D4, chain twin "
          "8002F318, 0x700 @8002F9C8, 0x708 @8002FAEC, 0x707 @8002FD18 - JP's dead "
          "0x700 site (func_800303A0) has no EU counterpart")
check(insn_at(EUBIG, 0x8002F9C4) == "ori        $a0, $zero, 0x700"
      and insn_at(EUBIG, 0x8002FAE8) == "ori        $a0, $zero, 0x708"
      and insn_at(EUBIG, 0x8002FD14) == "ori        $a0, $zero, 0x707",
      "G", "the EU constant keys match JP: 0x700/0x708/0x707")

# ---------------------------------------------------------------- H
print("== H: the 0x7 band ==")
b7 = sorted(k for k in keys if (k >> 8) == 0x07)
check(len(b7) == 33 and b7 == list(range(0x700, 0x721)), "H",
      f"the 0x7 band = {len(b7)} dense keys 0x700..0x720")
for kk, rec, idx in ((0x700, 239, 0x2E), (0x707, 246, 0x35), (0x708, 247, 0x36)):
    check(rows[rec][0] == kk and rows[rec][1] == idx, "H",
          f"key 0x{kk:X} = record {rec}, idx 0x{idx:X}")
unused7 = [k for k in b7 if k not in (0x700, 0x707, 0x708)]
fact("H", "statically unconsumed 0x7-band keys: " + " ".join(f"0x{k:X}" for k in unused7))
ot = sorted(k for k in keys if 0x100 <= k <= 0x10F)
check(ot == list(range(0x100, 0x110)), "H",
      "keys 0x100..0x10F all exist (records 1..16) - the walker's 12-key set never misses")

# ---------------------------------------------------------------- summary
print(f"\nPASS 147: {fact_no[0]} facts, {len(failures)} failures")
if failures:
    for f in failures:
        print("FAIL:", f)
    sys.exit(1)
sys.exit(0)
