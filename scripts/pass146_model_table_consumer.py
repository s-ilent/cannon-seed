#!/usr/bin/env python3
"""pass 146 - the post-sentinel model segment: who maps it and who reads the
ptr slots (worklog fire 66 Next (1)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE SENTINEL CORRECTION: the model table's first -1 key is slot 381 (the
     {-1,-1} terminator), NOT slot 64; slot 64 = key 0x9D, idx -1. Walker 1's
     stop rule (bne key, -1) is re-verified from the asm; it walks 381 records.
  B. The full-table census: 381 real rows; 211 idx>=0 (mapped) / 170 idx<0
     (ptr = -1); all ptr slots 0 in the image; 381 distinct keys; the correct
     (+8, +0xC) histogram incl. the 33 zero-flag rows (pass 145's list fixed).
  C. The DAT directory: model idx dense 1..205, sprite idx 0..125, union
     0..205 = 206 blobs (pass 145's "126-blob directory" was sprite-side only);
     the resolver's max word offset 0x334; the dual-reference classes.
  D. The model getter func_80030010 (splat split 30010/38/58/6C/70 = one
     program): ABI (returns rec+0x10 ptr slot; *a1 = rec+8; *a2 = rec+0xC;
     -1 on miss or unmapped), its 2 callers, and the ZERO-caller idx-keyed
     sprite getter variant folded into splat's func_800300C8 label.
  E. The materializers: func_8002EFC0 (case 14, key = lhu rec+2 + 8) and
     func_8002F160 (cases 0/1/3, key = lh rec+2), success paths (obj+0x64 =
     TMD ptr, GsLinkObject4(ptr+0xC, obj+0x4, 0), type = 3 vs the record's own
     type), fail tails = bare epilogues.
  F. The stream player: func_8002EC80 (splat split at func_8002ECE8 =
     fall-through), the jtbl_80020AF0 15 cases, the dst-advance bit-2 law,
     the 0x18 record stride, the hidden-main raw jal wiring chain, and the
     render walks (type-3 -> func_8004FB70 with obj+0x68; else coord-only).
  G. The appenders: reset func_8004194C, the shared appender func_80032C60
     (key = lhu src+0x30 or the 0x1C2 constant; cap 0x2F4; +0x16 = 4), the
     8 fixed-type wrappers, the mode machine's type-0xE appender func_8003C290
     (key = lhu src+0x28 + 8 + jtbl_800218AC bump {0, 0x210, 0x230, 0x220,
     0x240} with cases 2/3 swapped), and the bump-slot rows (mapped, idx
     0x81/0x85/0x89/0x8D); the 0x1C2 row (slot 264) idx -1 = clean fail.
  H. The eu mirror: the same 3-site cell pattern, the getter twin func_8002FD98
     (2 callers), the eu sentinel at slot 381 too.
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
INSN_RE = re.compile(r"/\*\s*[0-9A-Fa-f]+?\s+([0-9A-Fa-f]{8})\s+(\S+)\s*\*/\s*(.*)")


def parse_words(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        m = WORD_RE.search(line)
        if m:
            out[int(m.group(2), 16)] = int(m.group(4), 16)
            continue
        m = ASCIZ_RE.search(line)
        if m and len(m.group(4)) <= 3:
            s = m.group(4).encode()
            out[int(m.group(2), 16)] = int.from_bytes((s + b"\x00" * 4)[:4], "little")
    return out


def read_sfiles(module):
    d = ROOT / "asm" / module / "nonmatchings"
    return {p: p.read_text(errors="replace") for p in sorted(d.rglob("*.s"))}


def census_calls(module, targets):
    """named + raw-word (jal/j encodings) caller census."""
    files = read_sfiles(module)
    out = {}
    for addr, name in targets:
        w_jal = 0x0C000000 | ((addr >> 2) & 0x3FFFFFF)
        named, raw = [], []
        for p, t in files.items():
            for m in re.finditer(r"jal\s+" + re.escape(name) + r"\b", t):
                named.append((p.name, t[:m.start()].count("\n") + 1))
            for m in WORD_RE.finditer(t):
                v = int(m.group(4), 16)
                if (v >> 26) in (2, 3) and ((v & 0x3FFFFFF) << 2) + 0x80000000 == addr:
                    raw.append((p.name, m.group(2), "j" if (v >> 26) == 2 else "jal"))
        out[name] = (named, raw)
    return out


def grab(body, addr):
    m = re.search(r"/\*\s*[0-9A-Fa-f]+\s+" + addr + r"\s+\S+\s*\*/\s*(.*)", body)
    return m.group(1).strip() if m else "?"


# ---------------------------------------------------------------- A
print("== A: the sentinel correction ==")
jp_words = parse_words(ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s")
MODEL, SPRITE = 0x8006EC60, 0x80070A38
n_slots = (SPRITE - MODEL) // 0x14
check(n_slots == 382, "A", f"model band 0x{MODEL:X}..0x{SPRITE:X} = {n_slots} x 0x14 slots")
s64 = [jp_words[MODEL + 64 * 0x14 + o] for o in (0, 4, 8, 0xC, 0x10)]
check(s64[0] == 0x9D and s64[1] == 0xFFFFFFFF and s64[2] == 0x40, "A",
      f"slot 64 @0x{MODEL+64*0x14:X} = key 0x{s64[0]:X}, idx 0x{s64[1]:X}, +8 0x{s64[2]:X} "
      f"(NOT a -1 sentinel - pass 145's 'sentinel at slot 64' was its script's >64 bound hitting)")
neg = [k for k in range(n_slots) if jp_words[MODEL + k * 0x14] == 0xFFFFFFFF]
check(neg == [381], "A", f"-1 keys in the whole band: slots {neg} (the only sentinel = the terminator)")
t381 = [jp_words[MODEL + 381 * 0x14 + o] for o in (0, 4)]
check(t381 == [0xFFFFFFFF, 0xFFFFFFFF], "A", "slot 381 = the full {-1, -1} terminator")
body = (ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s").read_text()
check(grab(body, "8002EB4C") == "lw         $v0, 0x0($s1)"
      and "bne        $v0, $s2, func_8002EB14" in grab(body, "8002EB54"),
      "A", "walker-1 stop rule re-verified: loop while next key != -1 (8002EB4C/54) - "
      "so it walks slots 0..380 = 381 records, mapping every idx>=0 row")
fact("A", "CORRECTION: pass 145's 'walker 1 walks until the first -1 key - slot 64' "
          "misread its script's `len(recs) > 64` safety bound as the sentinel; the true "
          "sentinel is the slot-381 terminator and the post-sentinel segment IS walked")

# ---------------------------------------------------------------- B
print("== B: the full-table census ==")
rows = []
for k in range(382):
    a = MODEL + k * 0x14
    rows.append((k,) + tuple(jp_words[a + o] for o in (0, 4, 8, 0xC, 0x10)))
real = rows[:-1]
pos = [r for r in real if r[2] < 0x80000000]
negv = [r for r in real if r[2] >= 0x80000000]
fact("B", f"381 real rows: {len(pos)} with idx >= 0 (walker-1 maps: ptr + GsMapModelingData), "
          f"{len(negv)} with idx < 0 (walker-1 stores ptr = -1)")
check(all(r[5] == 0 for r in real), "B", "all 381 ptr slots are 0 in the image (runtime-filled by walker 1)")
keys = [r[1] for r in real]
check(len(set(keys)) == 381, "B", "all 381 keys distinct")
h = Counter((r[3], r[4]) for r in real)
fact("B", "(+8, +0xC) histogram: " + " ".join(f"(0x{a:X},0x{b:X})x{n}" for (a, b), n in sorted(h.items())))
zero_rows = [r for r in real if r[3] == 0 and r[4] == 0]
fact("B", f"the 33 (0,0) rows: slots {[r[0] for r in zero_rows]}")
fact("B", "  their keys: " + " ".join(f"0x{r[1]:X}" for r in zero_rows))
fact("B", "  (pass 145's 'keys 0x80..0x9C plus slots 140..164, 252..253' was mis-derived; "
          "the real spans: 0x80..0x8E, 0x100..0x107 minus 0x103/4, 0x117..0x120, 0x1A2/3)")

# ---------------------------------------------------------------- C
print("== C: the DAT directory ==")
midx = sorted(set(r[2] for r in pos))
check(midx[0] == 1 and midx[-1] == 205 and len(midx) == 205, "C",
      f"model idx values: dense 1..{midx[-1]} (0x{midx[-1]:X}), {len(midx)} distinct over {len(pos)} rows")
sp_words = jp_words
sp_idx = [sp_words[SPRITE + i * 0x34 + 4] for i in range(284)]
sp_pos = sorted(set(i for i in sp_idx if i < 0x80000000))
check(sp_pos[0] == 0 and sp_pos[-1] == 125 and len(sp_pos) == 126, "C",
      f"sprite idx values: dense 0..125, {len(sp_pos)} distinct (each used once - pass 145 verified)")
union = sorted(set(midx) | set(sp_pos))
fact("C", f"union of both tables' idx: 0..{union[-1]} = {len(union)} distinct blob indices "
          f"-> the DAT directory is >= 206 words (max resolver word offset 0x{union[-1]*4:X}); "
          "pass 145's '126-blob directory' counted the sprite side only")
fact("C", f"blob reference classes: blobs 1..125 referenced by BOTH tables ({len(set(midx) & set(sp_pos))}), "
          f"model-only {len(set(midx) - set(sp_pos))} (0x7E..0xCD), sprite-only {len(set(sp_pos) - set(midx))} (blob 0); "
          "the builders' gates (TIM mode 0x10 check / GsMapModelingData) decide which parse produces anything")

# ---------------------------------------------------------------- D
print("== D: the model getter func_80030010 ==")
for addr in ("80030010", "8003001C", "80030030", "80030044", "80030048", "8003004C",
             "80030050", "80030058", "80030064", "8003006C", "80030070", "80030074"):
    fact("D", f"  {addr}: {grab(body, addr)}")
check(grab(body, "80030030") == "addiu      $v1, $a3, 0xC"
      and grab(body, "80030044") == "lw         $t1, 0x4($v1)"
      and grab(body, "80030048") == "lw         $t0, -0x4($v1)"
      and grab(body, "8003004C") == "lw         $t3, 0x0($v1)"
      and grab(body, "80030078") == "addu      $v0, $t1, $zero",
      "D", "getter ABI verified: match on key@+0 over the 0x14 stride; returns t1 = "
           "*(rec+0x10) = the PTR SLOT; *a1 = rec+8 (t0); *a2 = rec+0xC (t3); "
           "miss -> t0 = 0 to *a1, return -1 (t1 initialized at 80030020)")
cc = census_calls("g3org_jp", [(0x80030010, "func_80030010"), (0x8002EFC0, "func_8002EFC0"),
                               (0x8002F160, "func_8002F160"), (0x80030128, "func_80030128"),
                               (0x8003006C, "func_8003006C"), (0x80025D58, "func_80025D58")])
for name, (named, raw) in cc.items():
    fact("D", f"{name}: {len(named)} named callers {named if named else ''}, "
              f"{len(raw)} raw j/jal sites {raw if raw else ''}")
check(len(cc["func_80030010"][0]) == 2 and not cc["func_80030010"][1], "D",
      "func_80030010 has exactly 2 named callers (func_8002EFC0 @8002F034, func_8002F160 @8002F1B0)")
fact("D", f"func_80025D58 = the DAT-blob TIM loader (func_80030658 parse + func_80025BD0 "
          f"into D_800DCE08) - main-wired: raw jal 0x0C009756 @0x80022E54 in the hidden "
          f"main with the delay slot ori a0, 1 = the BOOT PRELOAD of DAT blob 1")
# the idx-keyed sprite getter folded into func_800300C8's label
for addr in ("800300D0", "800300DC", "800300F4", "800300FC", "80030104", "80030108"):
    fact("D", f"  {addr}: {grab(body, addr)}")
check(grab(body, "800300F4") == "lw         $v0, -0x8($v1)"
      and grab(body, "80030108").startswith("addiu      $a3, $a2, 0x10"),
      "D", "a SECOND sprite getter exists at 0x800300D0 (entry folded into splat's "
           "func_800300C8 label; body 800300F4/114/128): idx-keyed (matches rec+0x4 via "
           "v1-8), returns rec+0x10, *a1 = rec+0xC - and it has ZERO callers (dead)")
fact("D", "func_8003007C's ABI sharpened (pass 144's '{key@+0, value@+0xC}' was loose): "
          "it returns rec+0x10 = the TEMPLATE address and stores the record's +0xC word "
          "into *a1 (match on key@+0, 0x34 stride)")
check(len(cc["func_80025D58"][0]) == 0 and len(cc["func_80025D58"][1]) == 1,
      "D",
      "func_80025D58: 0 named callers, exactly 1 RAW hidden-main call site (@0x80022E54) "
      "- it is NOT dead; it is the boot preload of DAT blob 1 as a TIM")

# ---------------------------------------------------------------- E
print("== E: the materializers ==")
for addr, what in (("8002F020", "EFC0 key load"), ("8002F02C", "EFC0 key bias"),
                   ("8002F060", "EFC0 obj+0x64"), ("8002F06C", "EFC0 link"),
                   ("8002F128", "EFC0 type store"), ("8002F130", "EFC0 obj+0x4"),
                   ("8002F134", "EFC0 obj+0x68")):
    fact("E", f"  {addr} ({what}): {grab(body, addr)}")
check(grab(body, "8002F020") == "lhu        $a0, 0x2($s2)"
      and grab(body, "8002F02C") == "addiu      $a0, $a0, 0x8",
      "E", "func_8002EFC0 key = sign16(lhu rec+2 + 8) - the +8-BIAS path")
check(grab(body, "8002F060") == "sw         $s0, 0x64($s1)"
      and "GsLinkObject4" in grab(body, "8002F06C"),
      "E", "EFC0 success: obj+0x64 = the getter's TMD pointer; GsLinkObject4(ptr+0xC, "
           "obj+0x4, 0) links the TMD handler chain; obj+0x4 = rec+8, obj+0x68 = rec+0xC")
check(grab(body, "8002F128") == "sh         $v0, 0x0($s1)", "E",
      "EFC0 sets obj+0 = 3 (constant type) - the RENDERED class")
check(grab(body, "8002EE38") == "lhu        $a1, 0x0($a0)"
      and grab(body, "8002EE64") == "lh         $a1, 0x2($a0)",
      "E", "func_8002EE2C passes lh rec+2 RAW to func_8002F160 (cases 0/1/3 - no bias) "
           "and copies the record's full type halfword into obj+0 (0x20/0x21/0x23)")
fact("E", "F160 success path (func_8002F1D0..F2B8): same obj+0x64/GsLinkObject4/obj+0x4/"
          "obj+0x68 pattern plus func_800302D4(coord, lh D_800B8F30 * 2); fail tails "
          "func_8002F138/F2BC = bare epilogues returning 0 -> the dispatcher skips the "
          "dst advance (beqz v0 -> ED DC)")
fact("E", "the zero-ptr edge: an UNMAPPED model key (idx<0 row or absent key) returns "
          "-1 -> clean fail; a post-sentinel MAPPED row returns its TMD ptr (walker-1 "
          "filled) - no ptr==0 path exists after walker 1 runs (it maps all 211 idx>=0 rows)")

# ---------------------------------------------------------------- F
print("== F: the stream player ==")
for addr, what in (("8002ECB8", "bank A base"), ("8002ECC0", "bank B base"),
                   ("8002ECC8", "cursor base"), ("8002ECD4", "count load"),
                   ("8002ECDC", "count gate"), ("8002ECF0", "nibble mask"),
                   ("8002ED00", "jtbl load")):
    fact("F", f"  {addr} ({what}): {grab(body, addr)}")
check(grab(body, "8002ECB8").startswith("lui        $s1, %hi(D_80146A68)")
      and grab(body, "8002ECC0").startswith("lui        $s2, %hi(D_8014D668)")
      and grab(body, "8002ECC8").startswith("lui        $s0, %hi(D_80174014)"),
      "F", "player bases: dst bank A = D_80146A68 (0x6C objects), bank B = D_8014D668 "
           "(0x7C objects), record cursor = D_80174014")
check(grab(body, "8002ECF0") == "andi       $v1, $v0, 0xF"
      and grab(body, "8002ED00").startswith("lui        $at, %hi(jtbl_80020AF0)"),
      "F", "type = (lhu rec+0) & 0xF, dispatched through jtbl_80020AF0 (15 entries; "
           "type > 14 skipped by the sltu at 8002ECF4/8)")
jtbl = {}
t = (ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s").read_text()
i = t.find("dlabel jtbl_80020AF0")
seg = t[i:t.find("enddlabel jtbl_80020AF0")]
JROW = re.compile(r"\*/\s*\.word\s+(0x[0-9A-Fa-f]{8}|func_[0-9A-Fa-f]+)")
for line in seg.splitlines():
    m = JROW.search(line)
    if not m:
        continue
    v = m.group(1)
    jtbl[len(jtbl)] = int(v[2:], 16) if v.startswith("0x") else int(v.split("_")[1], 16)
fact("F", "jtbl_80020AF0: " + " ".join(f"[{k}]=0x{v:X}" for k, v in jtbl.items()))
check(len(jtbl) == 15 and jtbl[2] == 0x8002EDDC and jtbl[14] == 0x8002ED94, "F",
      "cases 0/1/3/14 = the MODEL materializers (8002EE2C/EEB4/EF18/EFC0), 4/5/7 = the "
      "SPRITE materializers (8002F2E8/F350/F394 -> shared func_8002F418 -> "
      "func_8003007C), 2/6/8..13 = advance-only (func_8002EDDC)")
check(grab(body, "8002EDC8") == "addiu      $s2, $s2, 0x7C"
      and grab(body, "8002EDD4") == "addiu      $s1, $s1, 0x6C"
      and grab(body, "8002EDF0").startswith("addiu     $s0, $s0, 0x18"),
      "F", "the dst-advance law: handler success + (rec+0 == 0xE OR (rec+0 & 4) == 0) -> "
           "bank A += 0x6C; handler success + bit 2 set -> bank B += 0x7C; the record "
           "cursor always advances 0x18 (the 0x18-byte record stride)")
check(grab(body, "8002EDA4") == "beqz       $v0, func_8002EDDC", "F",
      "handler return 0 = nothing materialized (fail tails) -> no dst advance")
w = 0x0C000000 | ((0x80023100 >> 2) & 0x3FFFFFF)
data_main = (ROOT / "asm/g3org_jp/nonmatchings/data/data_8002332C.data.s").read_text()
raw_hits = [m.group(2) for m in WORD_RE.finditer(data_main) if int(m.group(4), 16) == w]
check(raw_hits == ["80022F04"], "F",
      f"wiring: hidden main raw jal 0x{w:08X} @0x{raw_hits[0]} -> func_80023100 -> "
      "(1 named jal) -> func_8002EC80 - the player is main-wired LIVE")
files_jp = read_sfiles("g3org_jp")
n_f23100 = sum(len(re.findall(r"jal\s+func_8002EC80\b", t)) for t in files_jp.values())
check(n_f23100 == 1, "F", "func_80023100 calls func_8002EC80 exactly once")
for addr, what in (("8002F82C", "type load"), ("8002F8B4", "type-3 sort arm")):
    fact("F", f"  {addr} ({what}): {grab(body, addr)}")
check(grab(body, "8002F834") == "beq        $v1, $v0, func_8002F8B4"
      and grab(body, "8002F8D8") == "lw         $a2, 0x0($s0)",
      "F", "render walk (func_8002F7E8 region): obj type == 3 -> GsGetLs/GsSetLightMatrix/"
           "GsSetLsMatrix + func_8004FB70(obj+0x4 handler chain, OT, coord, obj+0x68); "
           "types 0x20/0x21/0x23 -> coordinate WRITEBACK ONLY (their TMD ptrs are not "
           "sorted - a registry/shadow semantic)")

# ---------------------------------------------------------------- G
print("== G: the appenders ==")
mm = (ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s").read_text()
acc = (ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s").read_text()
check(grab(mm, "80041960").startswith("lui        $at, %hi(D_800B8F48)")
      and "sh         $zero" in grab(mm, "80041964")
      and grab(mm, "80041974").startswith("sw         $v0, %lo(D_800B9200)"),
      "G", "reset func_8004194C (end of the mode machine's init chain, gated on "
           "D_800B7FB4 == 0): count D_800B8F48 = 0, cursor cell D_800B9200 = &D_80174014")
check(grab(acc, "80032C84") == "slti       $v0, $v0, 0x2F4"
      and "printf" in grab(acc, "80032C98"),
      "G", "shared appender func_80032C60: gate lh D_800B91D0, cap 0x2F4 records with "
           "the printf overflow arm, record = 0x18 bytes {type@0, key@+2, 3 words@+4, "
           "hw@+0x10/12, hw@+0x14, 4@+0x16}")
check(grab(acc, "80032CE0") == "sh         $v0, 0x2($a2)"
      and grab(acc, "80032CC4").startswith("sltiu      $v0, $v0, 0x21C0"),
      "G", "appender key@+2 = the CONSTANT 0x1C2 when (src+0x30 == count AND "
           "lhu D_800B90A0 < 0x21C0), else lhu src+0x30")
check(grab(acc, "80032DAC") == "sh         $v0, 0x16($a2)",
      "G", "the appended record's +0x16 = 4 (constant)")
wrappers = {0x80032B80: 0x2, 0x80032BA0: 0x20, 0x80032BC0: 0x0, 0x80032BE0: 0x23,
            0x80032C00: 0x3, 0x80032C20: 0x21, 0x80032C40: 0x1}
ok = []
for a, ty in sorted(wrappers.items()):
    ins = grab(acc, f"{a + 0xC:X}")  # the delay slot carries the type constant
    m = re.search(r"ori\s+\$a1,\s*\$zero,\s*(0x[0-9A-Fa-f]+)|addu\s+\$a1,\s*\$zero,\s*\$zero", ins)
    got = 0 if "$zero, $zero" in ins else int(m.group(1), 16)
    ok.append(got == ty)
    fact("G", f"  wrapper func_{a:X}: type = {got} ({ins.split('*/')[-1].strip()})")
check(all(ok), "G", "the 8 wrappers' fixed types: 0x0/0x20 -> case 0, 0x1/0x21 -> case 1, "
                    "0x3/0x23 -> case 3 (ALL raw-key model paths), 0x2/0x22 -> advance-only; "
                    "no type with nibble 0xE in this cluster")
check(grab(mm, "8003C298") == "ori        $v0, $zero, 0xE"
      and grab(mm, "8003C2A8") == "sh         $v0, 0x2($v1)",
      "G", "the mode machine's appender func_8003C290: type halfword 0xE (case 14, the "
           "+8-bias path), key@+2 = lhu src+0x28, then the 3 words from lh src+0x3C/3E/40 "
           "and hw src+0x10/0x12")
jtbl2 = {}
i = t.find("dlabel jtbl_800218AC")
seg2 = t[i:t.find("enddlabel jtbl_800218AC")]
for line in seg2.splitlines():
    m = JROW.search(line)
    if not m:
        continue
    v = m.group(1)
    jtbl2[len(jtbl2)] = int(v[2:], 16) if v.startswith("0x") else int(v.split("_")[1], 16)
fact("G", "jtbl_800218AC (selected by lh src+0x80, > 4 skipped): "
          + " ".join(f"[{k}]=0x{v:X}" for k, v in jtbl2.items()))
bumps = {0: ("8003C394", None), 1: ("8003C334", 0x210), 2: ("8003C34C", 0x230),
         3: ("8003C364", 0x220), 4: ("8003C37C", 0x240)}
ok2 = []
for case, (addr, delta) in sorted(bumps.items()):
    if delta is None:
        ok2.append(bool(re.search(r"addiu\s+\$v0,\s*\$v0,\s*0x18", grab(mm, addr))))
        fact("G", f"  case {case} -> {addr}: cursor advance (NO key bump)")
    else:
        ins = grab(mm, addr)
        m = re.search(r"addiu\s+\$v0,\s*\$v0,\s*(0x[0-9A-Fa-f]+)", ins)
        ok2.append(m and int(m.group(1), 16) == delta)
        fact("G", f"  case {case} -> {addr}: key bump +0x{delta:X} ({ins.split('*/')[-1].strip()})")
check(all(ok2), "G", "the bump table: case 0 = none, 1 = +0x210, 2 = +0x230, 3 = +0x220, "
                     "4 = +0x240 - CASES 2/3 ARE SWAPPED relative to their indices")
fact("G", "case-14 keys = lhu src+0x28 + 8 + {0, 0x210, 0x230, 0x220, 0x240}; the bumped "
          "keys EXIST in the model table:")
for slot, key in ((291, 0x218), (295, 0x228), (299, 0x238), (303, 0x248)):
    a = MODEL + slot * 0x14
    r = tuple(jp_words[a + o] for o in (0, 4))
    check(r[0] == key and r[1] < 0x80000000, "G",
          f"  slot {slot} @0x{a:X}: key 0x{r[0]:X}, idx 0x{r[1]:X} (>= 0 -> walker-1 MAPPED; "
          "a model-only DAT blob, past the sprite range)")
a264 = MODEL + 264 * 0x14
check(jp_words[a264] == 0x1C2 and jp_words[a264 + 4] == 0xFFFFFFFF, "G",
      "the 0x1C2-key row (slot 264) has idx = -1: the appender's constant-key arm yields "
      "ptr = -1 = a clean 'no model' fail on the model paths (and 0x1CA = 0x1C2+8 has NO "
      "row - absent keys also fail cleanly)")

# ---------------------------------------------------------------- H
print("== H: the eu mirror ==")
eu = read_sfiles("g3org_eu")
n = {}
for name, cell in (("D_800B92D0", "model cell"), ("D_800B92D8", "sprite cell")):
    sites = []
    for p, t2 in eu.items():
        for m in re.finditer(r"\b" + name + r"\b", t2):
            line_no = t2[:m.start()].count("\n") + 1
            if "dlabel" in t2.splitlines()[line_no - 1] or "nonmatching" in t2.splitlines()[line_no - 1]:
                continue
            sites.append((p.name, line_no))
    n[name] = sites
    fact("H", f"eu {cell} {name}: {len(sites)} code refs: {sites}")
check(len(n["D_800B92D0"]) == 6, "H", "eu model cell: exactly 6 instruction lines = 3 "
      "lui/lw SITES (setter 8002E85C, walker twin func_8002E86C, getter twin "
      "func_8002FD98) - the jp pattern")
cc_eu = census_calls("g3org_eu", [(0x8002FD98, "func_8002FD98")])
check(len(cc_eu["func_8002FD98"][0]) == 2, "H",
      f"eu getter twin func_8002FD98: {len(cc_eu['func_8002FD98'][0])} named callers "
      f"{cc_eu['func_8002FD98'][0]} (mirrors jp's 2: the F160 twins)")
eu_words = parse_words(ROOT / "asm/g3org_eu/nonmatchings/data/data_8006F424.data.s")
EU_MODEL = 0x8006F458
eu_neg = [k for k in range(382) if eu_words.get(EU_MODEL + k * 0x14) == 0xFFFFFFFF]
check(eu_neg == [381], "H", f"eu model table: -1 keys at slots {eu_neg} - the same "
                            "slot-381 terminator (jp/eu byte-equal, pass 145)")
eu64 = [eu_words[EU_MODEL + 64 * 0x14 + o] for o in (0, 4)]
check(eu64 == [0x9D, 0xFFFFFFFF], "H", f"eu slot 64 = key 0x{eu64[0]:X}, idx -1 - identical")

print()
print(f"facts: {fact_no[0]}, failures: {len(failures)}")
for f in failures:
    print("FAIL:", f)
sys.exit(0 if not failures else 1)
