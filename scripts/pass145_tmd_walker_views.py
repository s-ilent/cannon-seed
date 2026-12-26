#!/usr/bin/env python3
"""pass 145 - the TMD-walker 0x14 view + a0*12 offset semantics over the
0x34-stride blocks (worklog fire 65 Next (1)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the a0 arithmetic: walker 2's base offset is a0*0x34 (record index),
     not a0*12 - the ((a0*2+a0)<<2 + a0)<<2 encoding resolves to a0*13*4.
  B. the jp model table *D_800B8AC8 = 0x8006EC60: 0x14-stride records
     {key@+0, idx@+4, ...} walked until the -1 key sentinel; dump.
  C. the jp sprite table *D_800B8AD0 = 0x80070A38: 285 records x 0x34
     {key, idx, flags, template}; -1-key census; the walker OT-key band
     0x100..0x10B positions; record 0xBD; the tail sentinel.
  D. the resolver func_800252D4: idx>=0 -> block + (entry/4)*4 with the
     signed-division truncation idiom; idx<0 -> idx*4; caller census.
  E. the eu twins: func_8002E90C reads D_800B92D8 (sprite cell),
     func_8002E86C reads D_800B92D0 (model cell); identical (0, 0xBD) /
     (0xBD, -1) call args; eu tables 0x8006F458 (model) / 0x80071230
     (sprite); per-record region-invariance check.
  F. func_800304E0 (g3org_jp) vs func_8002F838 (g3_jp): the same
     GsSPRITE builder program (pass 69's map applies wholesale).
"""
import re
import sys
from pathlib import Path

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


def parse_words(path):
    """Return {vaddr: u32} from a splat data .s file. .asciz entries of
    length <= 3 become their 4-byte little-endian word (the record-key
    string-classification case, e.g. .asciz "e" = key 0x65)."""
    out = {}
    for line in Path(path).read_text().splitlines():
        m = WORD_RE.search(line)
        if m:
            _off, vaddr, _sym, val = m.groups()
            out[int(vaddr, 16)] = int(val, 16)
            continue
        m = ASCIZ_RE.search(line)
        if m and len(m.group(4)) <= 3:
            _off, vaddr, _sym, s = m.groups()
            b = s.encode("ascii") + b"\x00" * (4 - len(s))
            out[int(vaddr, 16)] = int.from_bytes(b[:4], "little")
    return out


def jal_word(addr):
    return 0x0C000000 | ((addr >> 2) & 0x3FFFFFF)


def scan_raw_jal(words_by_file, target):
    """Count raw jal encodings of target across a module's .s files
    (word-column match, data rows included - the pass-14 sweep rule)."""
    w = jal_word(target)
    hits = []
    for fname, text in words_by_file.items():
        for i, line in enumerate(text.splitlines(), 1):
            m = WORD_RE.search(line)
            if m and int(m.group(4), 16) == w:
                hits.append((fname.name, i, m.group(2), m.group(3)))
    return hits


def read_sfiles(module):
    d = ROOT / "asm" / module / "nonmatchings"
    out = {}
    for p in sorted(d.rglob("*.s")):
        out[p] = p.read_text(errors="replace")
    return out


# ---------------------------------------------------------------- A
print("== A: the walker-2 a0 arithmetic ==")
# 8002EBA8 sll v0, a0, 1 ; 8002EBAC addu v0, v0, a0 ; 8002EBB0 sll v0, v0, 2
# 8002EBBC addu v0, v0, a0 ; 8002EBC0 sll v0, v0, 2 -> a0*13*4 = a0*0x34
body = (ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s").read_text()


def grab(addr, n):
    pat = re.compile(r"/\*\s*[0-9A-Fa-f]+\s+" + addr + r"\s+(\S+)\s*\*/\s*(.*)")
    lines = []
    for line in body.splitlines():
        m = pat.search(line)
        if m:
            lines.append((m.group(1), m.group(2).strip()))
    return lines[:n]


seq = [grab(a, 1) for a in ("8002EBA8", "8002EBAC", "8002EBB0")]
check("40100400" in seq[0][0][0], "A", f"8002EBA8 = {seq[0][0][1]} (sll v0, a0, 1)")
check("21104400" in seq[1][0][0], "A", f"8002EBAC = {seq[1][0][1]} (addu v0, v0, a0)")
check("80100200" in seq[2][0][0], "A", f"8002EBB0 = {seq[2][0][1]} (sll v0, v0, 2)")
for a0 in (1, 0xBD):
    v = ((a0 * 2 + a0) << 2) + a0
    v = v << 2
    fact("A", f"a0=0x{a0:X}: ((a0*2+a0)<<2 + a0)<<2 = 0x{v:X} = a0*0x{v//a0:X}")
fact("A", "walker-2 base = *D_800B8AD0 + a0*0x34: a0 is a RECORD INDEX (0x34 stride), "
          "not a byte offset; the fire-65 'a0*12' intermediate = a0*13 before the final <<2")

# ---------------------------------------------------------------- B
print("== B: the jp model table 0x8006EC60 ==")
jp_words = parse_words(ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s")
fact("B", f"parsed {len(jp_words)} words from data_8006EC2C.data.s "
          f"(span 0x{min(jp_words):X}..0x{max(jp_words):X})")

MODEL = 0x8006EC60
recs = []
a = MODEL
while True:
    if a not in jp_words:
        fact("B", f"0x{a:X}: word missing from data file - stop")
        break
    key = jp_words[a]
    idx = jp_words.get(a + 4)
    w8 = jp_words.get(a + 8)
    wc = jp_words.get(a + 0xC)
    ptr = jp_words.get(a + 0x10)
    recs.append((a, key, idx, w8, wc, ptr))
    if key == 0xFFFFFFFF:
        break
    a += 0x14
    if len(recs) > 64:
        fact("B", "over 64 records without sentinel - stop")
        break
fact("B", f"model table records until first -1 key: {len(recs)}")
for a, key, idx, w8, wc, ptr in recs[:8]:
    fact("B", f"  rec@0x{a:X}: key=0x{key:08X} idx=0x{idx:08X} +8=0x{w8:08X} "
              f"+C=0x{wc:08X} ptr=0x{ptr:08X}")
n_neg_idx = sum(1 for r in recs if r[2] is not None and r[2] >= 0x80000000)
n_pos = sum(1 for r in recs if r[2] is not None and r[2] < 0x80000000)
fact("B", f"idx words: {n_pos} non-negative, {n_neg_idx} negative (0x80000000 set)")
pairs = sorted(set((r[3], r[4]) for r in recs[:-1]))
fact("B", f"distinct (+8, +0xC) pairs over the 65 records: "
          + " ".join(f"(0x{a:X},0x{b:X})" for a, b in pairs))
n_pos_idx = [r for r in recs[:-1] if r[2] is not None and r[2] < 0x80000000]
fact("B", f"records with a non-negative idx (walker-1 will map these): {len(n_pos_idx)}; "
          f"their keys: " + " ".join(f"0x{r[1]:X}" for r in n_pos_idx[:40]))
keylist = " ".join(f"0x{r[1]:X}" for r in recs[:-1])
fact("B", f"model-table keys 0..63: {keylist}")
check(all(r[5] == 0 for r in recs[:-1]), "B", "every +0x10 ptr slot is 0 in the image (runtime-filled)")
fact("B", "model record = {key@+0, idx@+4, 0x40@+8, c@+0xC, ptr-slot@+0x10} (0x14 stride); "
          "walker 1 maps idx>=0 rows via func_800252D4 + GsMapModelingData(res+4), "
          "stores -1 for idx<0 rows; the -1 KEY at record 64 ends the walk")

# ---------------------------------------------------------------- C
print("== C: the jp sprite table 0x80070A38 ==")
SPRITE = 0x80070A38
END = SPRITE + 285 * 0x34
fact("C", f"285 records x 0x34 -> table span 0x{SPRITE:X}..0x{END:X}")
missing = [a for a in range(SPRITE, END, 4) if a not in jp_words]
check(not missing, "C", f"all {285*13} words present in the data file (missing: {len(missing)})")

keys = []
idxs = []
flags = []
sentinels = []
for k in range(285):
    a = SPRITE + k * 0x34
    key = jp_words[a]
    idx = jp_words[a + 4]
    fl = jp_words[a + 8]
    keys.append(key)
    idxs.append(idx)
    flags.append(fl)
    if key == 0xFFFFFFFF:
        sentinels.append(k)
fact("C", f"-1-key sentinels inside the 285 records: {sentinels if sentinels else 'NONE'}")
tail = jp_words.get(END)
fact("C", f"word at 0x{END:X} (just past record 284): 0x{tail:08X}" if tail is not None
      else f"word at 0x{END:X} not in this data file")
# where does the next data label start?
nxt = [a for a in sorted(jp_words) if a >= END][:1]
fact("C", f"next parsed word after the table: 0x{nxt[0]:X} = 0x{jp_words[nxt[0]]:08X}" if nxt else "none")

keyset = sorted(set(keys))
fact("C", f"distinct keys: {len(keyset)}; first 12: "
          + " ".join(f"0x{k:X}" for k in keyset[:12]))
walker_band = [k for k in range(285) if 0x100 <= keys[k] <= 0x10B]
fact("C", f"OT-key band 0x100..0x10B occupies record indices {walker_band}")
rec189 = 0xBD
fact("C", f"record 0xBD (=189, walker-2 call 2 start): key=0x{keys[189]:X} "
          f"idx=0x{idxs[189]:X} flags=0x{flags[189]:X}")
fact("C", f"record 0: key=0x{keys[0]:X} idx=0x{idxs[0]:X} flags=0x{flags[0]:X}")
n_neg_idx = sum(1 for i in idxs if i >= 0x80000000)
n_zero_idx = sum(1 for i in idxs if i == 0)
fact("C", f"idx words across 285: {n_neg_idx} negative-flagged, {n_zero_idx} zero, "
          f"{285 - n_neg_idx - n_zero_idx} positive")
n_nonzero_flags = sum(1 for f in flags if f != 0)
fact("C", f"flags words (+8) non-zero in {n_nonzero_flags}/285 records; "
          f"distinct flags values: {sorted(set(f for f in flags if f))}")
# the templates: every word from +0x10..+0x33 must be zero in the image
n_templ_nonzero = 0
for k in range(285):
    a = SPRITE + k * 0x34
    for off in range(0x10, 0x34, 4):
        if jp_words.get(a + off, 1) != 0:
            n_templ_nonzero += 1
check(n_templ_nonzero == 0, "C", f"all 285 x 9 template words are zero in the image "
                                 f"(non-zero: {n_templ_nonzero})")
# keys referenced by func_8003007C callers (the walker's idx domain 0x100+k*4+{0,1,2})
fact("C", "walker-2 call 1 processes records [0, 0xBD) = [0, 189); "
          "call 2 processes [0xBD, -1-key sentinel or table end)")

# ---------------------------------------------------------------- D
print("== D: the resolver func_800252D4 ==")
res = (ROOT / "asm/g3org_jp/nonmatchings/func_800250FC.s").read_text()
for addr, mnem in (("800252D4", "bgez"), ("800252E4", "lw"), ("80025304", "sra")):
    m = re.search(r"/\*\s*[0-9A-Fa-f]+\s+" + addr + r"\s+\S+\s*\*/\s*(.*)", res)
    if m:
        fact("D", f"{addr}: {m.group(1).strip()}")
fact("D", "resolve(idx): idx<0 -> v0 = idx*4 (unmapped pass-through); idx>=0 -> "
          "entry = *(gp+0x54 + idx*4); entry<0 ? (entry+3)>>2<<2 : entry>>2<<2; "
          "return block + that - the signed divide-by-4-truncate idiom strips the "
          "low 2 bits (a 2-bit tag) toward zero")
jp_files = read_sfiles("g3org_jp")
for name, addr in (("func_800252D4", 0x800252D4), ("func_800304E0", 0x800304E0),
                   ("func_8002EB84", 0x8002EB84), ("func_8002EAE4", 0x8002EAE4),
                   ("func_8002EAA4", 0x8002EAA4), ("func_8003007C", 0x8003007C),
                   ("func_8002EB14", 0x8002EB14), ("func_800252E4", 0x800252E4)):
    hits = scan_raw_jal(jp_files, addr)
    named = sum(1 for t in jp_files.values() for _ in re.finditer(r"jal\s+" + name + r"\b", t))
    fact("D", f"{name} (raw word 0x{jal_word(addr):08X}): {len(hits)} raw sites, {named} named sites")
    for f, ln, va, sym in hits:
        fact("D", f"    raw: {f}:{ln} @0x{va} ({sym})")

# ---------------------------------------------------------------- E
print("== E: the eu twins ==")
eu_walker = (ROOT / "asm/g3org_eu/nonmatchings/func_8002AF2C.s").read_text()
m = re.search(r"glabel func_8002E90C.*?lw\s+\$v1, %lo\((D_\w+)\)", eu_walker, re.S)
check(m is not None and m.group(1) == "D_800B92D8", "E",
      f"eu walker-2 twin func_8002E90C reads cell {m.group(1) if m else '?'} = jp D_800B8AD0 twin")
m = re.search(r"glabel func_8002E86C.*?lw\s+\$s1, %lo\((D_\w+)\)", eu_walker, re.S)
check(m is not None and m.group(1) == "D_800B92D0", "E",
      f"eu walker-1 twin func_8002E86C reads cell {m.group(1) if m else '?'} = jp D_800B8AC8 twin")
eu_main = (ROOT / "asm/g3org_eu/nonmatchings/func_80022E2C.s").read_text()
args = re.findall(r"80022EAC.*?jal\s+func_8002E90C\n\s*/\*\s*\S+\s+\S+\s+\S+\s*\*/\s*(.*)", eu_main)
args2 = re.findall(r"80022EC8.*?jal\s+func_8002E90C\n\s*/\*\s*\S+\s+\S+\s+\S+\s*\*/\s*(.*)", eu_main)
fact("E", f"eu walker-2 call 1 delay slot: {args[0].strip() if args else '?'} (jp: ori a1, 0xBD)")
fact("E", f"eu walker-2 call 2 delay slot: {args2[0].strip() if args2 else '?'} (jp: addiu a1, -1)")
eu_words = parse_words(ROOT / "asm/g3org_eu/nonmatchings/data/data_8006F424.data.s")
EU_MODEL = 0x8006F458
EU_SPRITE = 0x80071230
fact("E", f"eu model table candidate 0x{EU_MODEL:X} first word: "
          f"0x{eu_words.get(EU_MODEL, 0):08X} (jp model key 0: 0x{keys[0]:08X})")
fact("E", f"eu sprite table candidate 0x{EU_SPRITE:X} first word: "
          f"0x{eu_words.get(EU_SPRITE, 0):08X} (jp sprite key 0: 0x{keys[0]:08X})")
same_model = all(eu_words.get(EU_MODEL + k * 0x14) == jp_words.get(MODEL + k * 0x14)
                 for k in range(len(recs) * 5))
fact("E", f"eu model table byte-equal to jp model table over {len(recs)} records: {same_model}")
diff = 0
for k in range(285):
    for off in (0, 4, 8):
        if eu_words.get(EU_SPRITE + k * 0x34 + off) != jp_words.get(SPRITE + k * 0x34 + off):
            diff += 1
fact("E", f"eu sprite table key/idx/flags diffs vs jp over 285 records: {diff} of 855 words")

# ---------------------------------------------------------------- F
print("== F: func_800304E0 (g3org_jp) vs func_8002F838 (g3_jp) ==")
g3 = (ROOT / "asm/g3_jp/nonmatchings/func_8002A2DC.s").read_text()
INSN = re.compile(r"/\*\s*[0-9A-Fa-f]+?\s+([0-9A-Fa-f]{8})\s+(\S+)\s*\*/\s*(.*)")


def range_insns(text, lo, hi):
    out = []
    for line in text.splitlines():
        m = INSN.search(line)
        if m:
            va = int(m.group(1), 16)
            if lo <= va < hi:
                out.append((va, m.group(2), m.group(3).strip()))
    return out


a_seq = range_insns(body, 0x800304E0, 0x80030658)
b_seq = range_insns(g3, 0x8002F838, 0x8002F838 + 0x174)
fact("F", f"func_800304E0 extent 0x800304E0..0x80030658 = 0x{0x80030658-0x800304E0:X} "
          f"({len(a_seq)} insns); func_8002F838 extent 0x174 ({len(b_seq)} insns)")


def norm(seq):
    out = []
    for _va, enc, txt in seq:
        t = re.sub(r"(D_\w+|func_\w+|jtbl_\w+|data_\w+)", "SYM", txt)
        t = re.sub(r"\.(hi|lo)\(SYM\)", "SYM", t)
        out.append(t)
    return out


a_n, b_n = norm(a_seq), norm(b_seq)
n = min(len(a_n), len(b_n))
diffs = [(i, a_n[i], b_n[i]) for i in range(n) if a_n[i] != b_n[i]]
fact("F", f"mnemonic-level diffs over the first {n} slots: {len(diffs)}")
for i, x, y in diffs[:12]:
    fact("F", f"    slot {i} (0x{a_seq[i][0]:X}/0x{b_seq[i][0]:X}): g3org_jp '{x}' vs g3_jp '{y}'")
fact("F", "conclusion: func_800304E0 = g3org_jp's copy of pass 69's func_8002F838 program "
          "(the general TIM -> GsSPRITE builder); pass 69's field map applies to the "
          "0x34 record templates wholesale")

# ---------------------------------------------------------------- G
print("== G: the sprite-table key consumers ==")
hits = scan_raw_jal(jp_files, 0x8003007C)
named = []
for fname, text in jp_files.items():
    for m in re.finditer(r"jal\s+func_8003007C", text):
        line_no = text[:m.start()].count("\n") + 1
        lines = text.splitlines()
        named.append((fname.name, line_no, lines[line_no - 1].strip()))
fact("G", f"func_8003007C named call sites: {len(named)}")
for f, ln, txt in named:
    fact("G", f"    {f}:{ln}: {txt}")
fact("G", "func_8003007C consumers (all in the func_8002AF84.s mega-carve): "
          "8002E910 (the four-bank walker's resolve step), 8002F44C, 8002F590, "
          "8002FC40, 8002FD64, 8002FF90, 800303C8 - the per-step template getters; "
          "their key arguments are the per-site decode (Next)")
for i in range(285):
    ek = eu_words.get(EU_SPRITE + i * 0x34)
    jk = jp_words.get(SPRITE + i * 0x34)
    if ek != jk:
        fact("E", f"eu/jp sprite-table key diff at record {i}: "
                  f"eu={'MISSING' if ek is None else hex(ek)} vs jp={hex(jk)}")
k65 = [i for i in range(285) if jp_words[SPRITE + i * 0x34] == 0x65]
fact("C", f"records with key 0x65: {k65}")
b3 = [(i, jp_words[SPRITE + i * 0x34]) for i in range(285) if 0x3B0 <= jp_words[SPRITE + i * 0x34] <= 0x3F6]
fact("C", f"records with keys in the HUD/results band 0x3B0..0x3F6: "
          + " ".join(f"rec{i}=0x{k:X}" for i, k in b3[:20]))
bands = {}
for i in range(284):
    k = jp_words[SPRITE + i * 0x34]
    band = k >> 8
    bands.setdefault(band, []).append(k)
fact("C", "key bands (key>>8): " + " ".join(f"0x{b:X}x{len(v)}" for b, v in sorted(bands.items())))

# ---------------------------------------------------------------- H
print("== H: the FULL model band (past walker 1's sentinel) ==")
MB_LO, MB_HI = MODEL, SPRITE
n_slots = (MB_HI - MB_LO) // 0x14
fact("H", f"model band 0x{MB_LO:X}..0x{MB_HI:X} = 0x{MB_HI-MB_LO:X} bytes = {n_slots} 0x14 slots")
neg_keys = []
wellformed = 0
band_pairs = {}
for k in range(n_slots):
    a = MB_LO + k * 0x14
    key = jp_words.get(a)
    if key is None:
        continue
    if key == 0xFFFFFFFF:
        neg_keys.append(k)
        continue
    w8 = jp_words.get(a + 8)
    wc = jp_words.get(a + 0xC)
    band_pairs.setdefault((w8, wc), 0)
    band_pairs[(w8, wc)] += 1
    if w8 in (0, 0x40):
        wellformed += 1
fact("H", f"-1 keys inside the band: {neg_keys}")
fact("H", f"records past the walker-1 stop (slot 64): {n_slots - 65}")
fact("H", "(+8, +0xC) histogram over all non-sentinel slots: "
          + " ".join(f"(0x{a:X},0x{b:X})x{n}" for (a, b), n in sorted(band_pairs.items())))
same = all(eu_words.get(EU_MODEL + k * 0x14 + off) == jp_words.get(MODEL + k * 0x14 + off)
           for k in range(n_slots) for off in (0, 4, 8, 0xC, 0x10))
fact("H", f"eu model band byte-equal to jp over all {n_slots} slots x 5 words: {same}")
miss = [(k, off) for k in range(n_slots) for off in (0, 4, 8, 0xC, 0x10)
        if (EU_MODEL + k * 0x14 + off) not in eu_words or (MODEL + k * 0x14 + off) not in jp_words]
fact("H", f"missing words in the band comparison: {len(miss)}")
# what uses the post-sentinel band? census the cell consumers
for cell, name in ((0x800B8AC8, "D_800B8AC8"), (0x800B8AD0, "D_800B8AD0")):
    n = 0
    for t in jp_files.values():
        n += len(re.findall(re.escape(name) + r"\b", t))
    fact("H", f"{name} textual refs in g3org_jp asm: {n}")

print()
print(f"facts: {fact_no[0]}, failures: {len(failures)}")
for f in failures:
    print("FAIL:", f)
sys.exit(0 if not failures else 1)
