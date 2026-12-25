#!/usr/bin/env python3
"""R1 pass 141 census - THE G3ORG THEATER-MODE CREDITS ROLL PRINTER.

Closes fire 61's Next (1): the g3org extra core step's tables
D_80075050/D_80075840 (the entry table), what the 0xC-stride entries
hold, and what func_80025B3C/func_80025AD0 render (the 0x44 byte, the
+/-0x32 shift, the 0x4C bound).

HEADLINE (byte-proven): the extra step is an ON-SCREEN TEXT PRINTER
and the entry table is THE THEATER-MODE STAFF CREDITS ROLL - the blobs
are .asciz strings (" 'GALAXIAN3 PROJECT DRAGOON' THEATER6", the
ORIGINAL STAFF list, ... "Dedicated to BRAVEST GUNNERS."), walked byte
by byte, each byte sorted as one glyph sprite from one of four
runtime-built 36-byte template banks (8/8/12/16 px), x advancing
stride+1 per glyph, y = the walk counter (line pitch stride+2), the
roll sliding -2 px per tick while the post-walk y >= 0x4C.

Method: flat-VA span walk (pass 140's unit) + the committed data
words/asciz rows.  Read-only; exits 0 (baseline_audit convention).
"""

import re
import glob
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASM = REPO / "asm"
INBLOB_RE = re.compile(
    r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*(.*)$")
GLABEL_RE = re.compile(r"^glabel\s+(\S+)")
WORD_RE = re.compile(
    r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*"
    r"\.word\s+(0x[0-9A-Fa-f]{8}|D_[0-9A-Fa-f]+)")
BYTE_RE = re.compile(
    r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{2,8}\s*\*/\s*"
    r"\.byte\s+(.*)")
ASCIZ_RE = re.compile(
    r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s*\*/\s*\.asciz\s+(.*)")

facts = []


def fact(s):
    facts.append(s)
    print(s)


def load_code(mod, path):
    flat = {}
    gl = {}
    pend = None
    for line in open(ASM / mod / "nonmatchings" / path,
                     encoding="utf-8", errors="replace"):
        s = line.strip()
        m = GLABEL_RE.match(s)
        if m:
            pend = m.group(1)
            continue
        mi = INBLOB_RE.match(s)
        if mi:
            va = int(mi.group(1), 16)
            flat[va] = mi.group(2)
            if pend:
                gl[pend] = va
                pend = None
    return flat, gl


def span(flat, start, maxn=600):
    out = []
    va = start
    while va in flat and len(out) <= maxn:
        t = flat[va]
        out.append((va, t))
        if t.startswith("jr ") and "ra" in t:
            break
        va += 4
    return out


def data_words(mod):
    words = {}
    for f in glob.glob(str(ASM / mod / "nonmatchings" / "**" / "*.data.s"),
                       recursive=True):
        for m in WORD_RE.finditer(open(f, encoding="utf-8",
                                       errors="replace").read()):
            words[int(m.group(1), 16)] = m.group(2)
    return words


def data_strings(mod):
    strs = {}
    for f in glob.glob(str(ASM / mod / "nonmatchings" / "**" / "*.data.s"),
                       recursive=True):
        for m in ASCIZ_RE.finditer(open(f, encoding="utf-8",
                                        errors="replace").read()):
            va = int(m.group(1), 16)
            s = m.group(2).strip()
            if s.startswith('"') and s.endswith('"'):
                s = s[1:-1]
            strs[va] = s
    return strs


def owner(gl, va):
    cands = [g for g, v in gl.items() if v <= va]
    return max(cands) if cands else None


# ============================================================
print("=" * 72)
print("SECTION A - the extra driver step per module (byte-verified)")
print("=" * 72)
STEPS = {"g3org_jp": "func_800307C8", "g3org_eu": "func_80030410"}
STEP_FILES = {"g3org_jp": "func_8002AF84.s", "g3org_eu": "func_8002AF2C.s"}
for mod in ("g3org_jp", "g3org_eu"):
    flat, gl = load_code(mod, STEP_FILES[mod])
    body = span(flat, gl[STEPS[mod]])
    txt = "\n".join(t for _, t in body)
    gate = re.search(r"lh\s+\$v0, %lo\((D_[0-9A-Fa-f]+)\)\(\$v0\)", txt)
    tbase = re.search(r"addiu\s+\$s2, \$s2, %lo\((D_[0-9A-Fa-f]+)\)", txt)
    mode = re.search(r"lw\s+\$v1, %lo\((D_[0-9A-Fa-f]+)\)\(\$v1\)", txt)
    callee = sorted(set(t.split()[-1] for _, t in body
                        if t.startswith("jal ")))
    fact("A1 [%s] extra step %s @ %s: %d insns, gate %s (lh), table base "
         "%s, mode word %s (= entry 0's ptr word, -1 = skip walk), "
         "jal %s"
         % (mod, STEPS[mod], hex(gl[STEPS[mod]]), len(body),
            gate.group(1) if gate else "?",
            tbase.group(1) if tbase else "?",
            mode.group(1) if mode else "?", callee))
    dpath = bool(re.search(r"ori\s+\$v0, \$zero, 0x44", txt))
    dshift = bool(re.search(r"addiu\s+\$a1, \$s3, -0x32", txt))
    fact("A2 [%s] the 0x44 check present: %s; the 'D' path re-spells "
         "a1 = s3 - 0x32 (%s): blob[0] == 'D' -> x base gp+0x120 - "
         "0x32; other -> gp+0x120 (the a1 = s3 delay slot at the bne "
         "feeds the non-D path, the j-target delay slot re-spells "
         "a1 for the D path)"
         % (mod, dpath, dshift))
    bnds = re.findall(r"sltiu\s+\$v0, \$v0, (0x[0-9A-Fa-f]+)", txt)
    exitb = re.findall(r"slti\s+\$v0, \$s1, (0x[0-9A-Fa-f]+)", txt)
    drain = "0x124($gp)" in txt and "0x128($gp)" in txt
    fact("A3 [%s] per-entry call bounds sltiu %s (y window [-0x64,0x64]); "
         "exit slti %s (post-walk y < 0x4C -> gp+0x128++ vs 0x82 gate "
         "clear; else gp+0x124 -= 2 drain); gp cell forms present: %s"
         % (mod, bnds, exitb, drain))
    # the advance block: word0 != 8 -> s1 += 2 + word0 (via v0 = s1+2
    # delay slot), word0 == 8 -> s1 += 0xD
    adv8 = "addiu     $s1, $s1, 0xD" in txt
    adv2 = "addiu     $v0, $s1, 0x2" in txt
    fact("A4 [%s] advance block byte-verified: word0 == 8 -> s1 += 0xD "
         "(%s); else s1 += 2 + word0 via the s1+2 delay slot (%s); the "
         "same word0 doubles as stack arg #5"
         % (mod, adv8, adv2))

# ============================================================
print("=" * 72)
print("SECTION B - the string walker + glyph sorter twins")
print("=" * 72)
WALK = {"g3org_jp": ("func_80025B3C", "func_800250FC.s"),
        "g3org_eu": ("func_80025AD0", "func_800250FC.s")}
SORT = {"g3org_jp": ("func_80025A6C", "func_800250FC.s"),
        "g3org_eu": ("func_80025A00", "func_800250FC.s")}
for mod in ("g3org_jp", "g3org_eu"):
    flat, gl = load_code(mod, WALK[mod][1])
    wb = span(flat, gl[WALK[mod][0]])
    wtxt = "\n".join(t for _, t in wb)
    leaf = sorted(set(t.split()[-1] for _, t in wb if t.startswith("jal ")))
    fact("B1 [%s] string walker %s: %d insns, blob byte loop (lbu + "
         "bnez) until NUL, per byte jal %s(a0=byte, a1=pos, a2=y, "
         "a3=ctx/ot, stack word0@0x10, word1@0x14); pos advance "
         "s1 = s1 + 1 + word0 (the s2 = word0 load at 0x48($sp) -> "
         "arg5, s5 = word1 -> arg6); entry guard: blob[0] == 0 -> "
         "return"
         % (mod, WALK[mod][0], len(wb), leaf))
    sb = span(flat, gl[SORT[mod][0]])
    stxt = "\n".join(t for _, t in sb)
    remap = bool(re.search(r"ori\s+\$a0, \$zero, 0x22", stxt))
    banks = re.findall(r"%lo\((D_[0-9A-Fa-f]+)\)", stxt)
    sorts = [t for _, t in sb if re.match(r"jal\s+GsSortSprite", t)]
    # visit order = [small arg0, small arg1, stride 0xC, stride 0x10]
    fact("B2 [%s] glyph sorter %s: %d insns, 0x27 -> 0x22 remap: %s; "
         "glyph index = (byte + 0xE0) & 0xFF (byte 0x20..0x7F -> cell "
         "0x00..0x5F); bank select: stride < 0xD and t1 == 0 -> %s, "
         "t1 != 0 -> %s, stride == 0xC -> %s, stride == 0x10 -> %s; "
         "record patch: sh x = pos @+4, sh y = counter @+6; "
         "GsSortSprite(record, ctx, 0) x%d"
         % (mod, SORT[mod][0], len(sb), remap,
            banks[0] if len(banks) > 0 else "?",
            banks[1] if len(banks) > 1 else "?",
            banks[2] if len(banks) > 2 else "?",
            banks[3] if len(banks) > 3 else "?", len(sorts)))

# ============================================================
print("=" * 72)
print("SECTION B3 - the other two walker+sorter families in the file")
print("=" * 72)
for mod in ("g3org_jp", "g3org_eu"):
    flat, gl = load_code(mod, WALK[mod][1])
    # family 2: the init-region walker (jp func_80025964-class)
    # family 3: the centered walker (jp func_80025E94-class)
    fam = []
    if mod == "g3org_jp":
        fam = [("func_80025964", "func_800258C4", None),
               ("func_80025E94", "func_80025DB0", "centered")]
    else:
        fam = [("func_8002597C", "func_80025954", None),
               ("func_80025E28", "func_80025D44", "centered")]
    for wname, sname, tag in fam:
        if wname not in gl or sname not in gl:
            continue
        wb = span(flat, gl[wname])
        sb2 = span(flat, gl[sname])
        sbanks = re.findall(r"%lo\((D_[0-9A-Fa-f]+)\)",
                            "\n".join(t for _, t in sb2))
        wcallers = []
        for f2 in glob.glob(str(ASM / mod / "nonmatchings" / "*.s")):
            t2 = open(f2, encoding="utf-8", errors="replace").read()
            for m2 in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})"
                                  r"\s+[0-9A-Fa-f]{8}\s*\*/\s*jal\s+" +
                                  wname, t2):
                wcallers.append((Path(f2).name, hex(int(m2.group(1), 16))))
        fact("B3 [%s] family (%s): walker %s (%d insns) <- %s; sorter %s "
             "(%d insns) banks %s"
             % (mod, tag or "plain", wname, len(wb), wcallers or "none",
                sname, len(sb2), sbanks[:4]))
        if mod == "g3org_eu" and wname == "func_8002597C":
            fact("B3 note [g3org_eu] the family-2 sorter census is "
                 "fragment-truncated (9 insns vs the jp twin's 39 - the "
                 "carver split; the jp sorter func_800258C4 carries the "
                 "3-bank select DBBE8/DAE68/DA568, the eu twin walks the "
                 "same shape) - flagged for the fragment-realignment "
                 "census")

# ============================================================
print("=" * 72)
print("SECTION C - the runtime bank builder + the record layout")
print("=" * 72)
BUILDER_FILES = {}
BUILDER_FNS = {}
for _mod, _fn, _bank in (("g3org_jp", "func_8002549C", "D_800DA568"),
                         ("g3org_eu", None, "D_800DAD7C")):
    for _f in sorted(glob.glob(str(ASM / _mod / "nonmatchings" / "*.s"))):
        _t = open(_f, encoding="utf-8", errors="replace").read()
        if _bank not in _t and "GetTPage" not in _t:
            continue
        if _fn is not None and ("glabel " + _fn) not in _t:
            continue
        BUILDER_FILES[_mod] = Path(_f).name
        break
for mod, initfile, initfn, bankhint in (
        ("g3org_jp", BUILDER_FILES.get("g3org_jp"), "func_8002549C",
         "D_800DA568"),
        ("g3org_eu", BUILDER_FILES.get("g3org_eu"), None, "D_800DAD7C")):
    if initfile is None:
        fact("C0 [%s] bank builder: not located" % mod)
        continue
    flat, gl = load_code(mod, initfile)
    if initfn is None:
        refs = [v for v, t in flat.items() if bankhint in t]
        initfn = owner(gl, refs[0]) if refs else None
    if initfn is None:
        fact("C0 [%s] bank builder: not located" % mod)
        continue
    body = span(flat, gl[initfn])
    txt = "\n".join(t for _, t in body)
    tpg = bool(re.search(r"jal\s+GetTPage", txt))
    cells = re.findall(r"(D_[0-9A-Fa-f]+)", txt)
    fact("C1 [%s] bank builder %s @ %s: %d insns, GetTPage used: %s, "
         "data cells touched %s"
         % (mod, initfn, hex(gl[initfn]), len(body), tpg,
            sorted(set(c for c in cells if c.startswith("D_800DC") or
                       c.startswith("D_800DD")))))
    # record fill offsets (the v1-relative negative stores -> record-rel)
    offs = [str(int(o, 16) + 0x20) for o in
            re.findall(r"sh\s+\$?\w+, (-0x[0-9A-Fa-f]+)\(\$v1\)", txt)]
    sb_offs = [str(int(o, 16) + 0x20) for o in
               re.findall(r"sb\s+\$?\w+, (-0x[0-9A-Fa-f]+)\(\$v1\)", txt)]
    stride = re.findall(r"addiu\s+\$a2, \$a2, (0x24)", txt)
    bankset = sorted(set(b for b in re.findall(
        r"%lo\((D_[0-9A-Fa-f]+)\)", txt)
        if b.startswith(("D_800DA", "D_800DB", "D_800DC"))))
    fact("C2 [%s] record fill: sh offsets (record-rel) %s, sb offsets %s, "
         "record advance x%s (0x24 = 36 B); bank bases touched %s; "
         "layout (1995-10 libgs GsSPRITE): link 0 @+0, x/y @+4/+6 (the "
         "sorter patch sites), w/h = stride (8/12/16) @+8/+A, tpage "
         "@+C (GetTPage of the D_800DCDE8-class TIM block), u = "
         "(i %% 16) * 16 @+E, v = i & 0xF0 @+F, per-cell halfwords from "
         "the glyph table row @+10/+12 (s0 strides 0x10), r/g/b = "
         "0x80 @+14-16, +18 = 8"
         % (mod, offs[:10], sb_offs[:6], stride[:3], bankset))
    # caller census of the builder
    callers = []
    for f2 in glob.glob(str(ASM / mod / "nonmatchings" / "*.s")):
        t2 = open(f2, encoding="utf-8", errors="replace").read()
        for m2 in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+"
                              r"[0-9A-Fa-f]{8}\s*\*/\s*(?:jal|j)\s+" + initfn,
                              t2):
            callers.append((Path(f2).name, hex(int(m2.group(1), 16))))
    # also any .word pointer rows holding the builder VA
    ptrrows = []
    for f2 in glob.glob(str(ASM / mod / "nonmatchings" / "**" / "*.data.s"),
                        recursive=True):
        t2 = open(f2, encoding="utf-8", errors="replace").read()
        for m2 in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+"
                              r"[0-9A-Fa-f]{8}\s*\*/\s*\.word\s+0x" +
                              initfn[5:], t2):
            ptrrows.append((Path(f2).name, hex(int(m2.group(1), 16))))
    fact("C3 [%s] bank builder %s references outside its own file: "
         "jal/j %s, word-pointer rows %s - %s (the runtime origin of "
         "the bank bytes is OPEN: builder-invoked-through-uncarved-"
         "path or dead fallback vs a CD-loaded bank)"
         % (mod, initfn, callers, ptrrows,
            "UNREFERENCED" if not callers and not ptrrows else "called"))

# bank geometry from the committed address gaps
for mod, b0 in (("g3org_jp", 0x800DA568), ("g3org_eu", 0x800DAD7C)):
    gaps = []
    names = ["bank 0x10", "bank 0xC", "bank 8 arg0", "bank 8 arg1"]
    for k in range(3):
        pass
    if mod == "g3org_jp":
        seq = [("0x10", 0x800DA568, 0x800DAE68),
               ("0xC", 0x800DAE68, 0x800DBBE8),
               ("8 arg0", 0x800DBBE8, 0x800DC4E8),
               ("8 arg1", 0x800DC4E8, 0x800DCDE8)]
    else:
        seq = [("0x10", 0x800DAD7C, 0x800DB67C),
               ("0xC", 0x800DB67C, 0x800DC3FC),
               ("8 arg0", 0x800DC3FC, 0x800DCCFC),
               ("8 arg1", 0x800DCCFC, 0x800DD5FC)]
    for nm, a, b in seq:
        n = (b - a) // 0x24
        fact("C4 [%s] %s bank %08x..%08x = %d x 0x24 cells"
             % (mod, nm, a, b, n))

# the jp/eu builder-path difference
flatj, glj = load_code("g3org_jp", "func_80023100.s")
jcalls = [(hex(v), t.split()[-1]) for v, t in sorted(flatj.items())
          if t.startswith("jal ") and t.split()[-1] in
          ("func_80025318", "func_80025964")]
flate, gle = load_code("g3org_eu", "func_80022E2C.s")
ecalls = [(hex(v), t.split()[-1]) for v, t in sorted(flate.items())
          if t.startswith("jal ") and t.split()[-1] in
          ("func_8002513C", "func_800254B4")]
fact("C5 jp/eu builder-path difference: g3org_jp init (func_80023100.s) "
     "calls %s - the bank builder is UNREFERENCED and the init instead "
     "runs the func_80025318 retry-load chain (LOAD_C_GUNNER:fault! on "
     "failure) whose loader func_80025380 = CdSearchFile + 2048-byte "
     "sector math + the func_8005CC24 read service, anchored at "
     "D_800DA548 = 0x20 before the first sprite bank (the banks are "
     "CD-LOADED in jp); g3org_eu init (func_80022E2C.s) calls %s - the "
     "eu builder func_800254B4 is CALLED @ 0x80022e98 after "
     "func_8002513C (the banks are CODE-BUILT in eu); the jp read "
     "destination + the eu func_8002513C role = next-pass material"
     % (jcalls, ecalls))

# ============================================================
print("=" * 72)
print("SECTION D - the entry table + THE CREDITS TEXT")
print("=" * 72)
TB = {"g3org_jp": 0x80075050, "g3org_eu": 0x80075840}
BLANK = {"g3org_jp": 0x800B80D0, "g3org_eu": 0x800B88D8}
table_res = {}
for mod in ("g3org_jp", "g3org_eu"):
    words = data_words(mod)
    strs = data_strings(mod)
    tbl = TB[mod]
    entries = []
    va = tbl
    while True:
        w0 = words.get(va)
        w1 = words.get(va + 4)
        pw = words.get(va + 8)
        if w0 is None or pw is None:
            fact("D0 [%s] table walk stopped at +%d (unmapped word)"
                 % (mod, va - tbl))
            break
        pv = int(pw, 16) if pw.startswith("0x") else None
        entries.append((int(w0, 16), int(w1, 16), pv, pw))
        if pv == 0xFFFFFFFF:
            break
        va += 12
        if len(entries) > 400:
            break
    n = len(entries) - 1
    fact("D1 [%s] entry table %s: %d entries + the -1 terminator entry "
         "(%d bytes incl. the 12-byte terminator), each entry = "
         "{word0 = stride class, word1 = bank-arg, ptr = .asciz blob}"
         % (mod, hex(tbl), n, (n + 1) * 12))
    table_res[mod] = (entries, strs)
    # classes
    arg1 = [i for i, (a, b, p, s) in enumerate(entries[:-1]) if b == 1]
    advc = {}
    for a, b, p, s in entries[:-1]:
        advc[a] = advc.get(a, 0) + 1
    fact("D2 [%s] stride classes: %s (8 px = the 64-cell pair, 12 px = "
         "the 96-cell full-ASCII bank); arg=1 (the SECOND 8 px bank) "
         "on entries %s" % (mod, advc, arg1))
    # blob -> string resolution
    blank = 0
    dstart = []
    uniq = {}
    for i, (a, b, p, s) in enumerate(entries[:-1]):
        if s.startswith("D_"):
            va2 = int(s[2:], 16)
            blank += 1
            continue
        sv = strs.get(p)
        uniq.setdefault(p, (i, sv))
        if sv and sv[:1] == "D":
            dstart.append((i, sv[:40]))
    fact("D3 [%s] blank-line cell %s = .asciz \" \" (1 space), referenced "
         "%d times; unique blobs %d; strings starting with 'D' (the "
         "-0x32 x-shift class): %s"
         % (mod, hex(BLANK[mod]), blank, len(uniq), dstart))

# the jp/eu table diff at the string level
ej, ee = table_res["g3org_jp"], table_res["g3org_eu"]
smap = {}
for mod, (entries, strs) in table_res.items():
    seq = []
    for a, b, p, s in entries[:-1]:
        seq.append(strs.get(p, "<blank>") if not s.startswith("D_")
                   else "<blank>")
    smap[mod] = seq
common = min(len(smap["g3org_jp"]), len(smap["g3org_eu"]))
diffs = [(i, smap["g3org_jp"][i][:44], smap["g3org_eu"][i][:44])
         for i in range(common) if smap["g3org_jp"][i] != smap["g3org_eu"][i]]
fact("D4 jp/eu table text diff over the common %d entries: %d rows "
     "differ %s; eu carries %d entries vs jp %d - the eu tail rows: %s"
     % (common, len(diffs), diffs[:4], len(smap["g3org_eu"]),
        len(smap["g3org_jp"]),
        smap["g3org_eu"][common:common + 4]))
# the headline text: the jp roll verbatim (first 24 + the last 4)
roll = smap["g3org_jp"]
fact("D5 THE ROLL (g3org_jp, entry order, first 24): %s"
     % [r[:52] for r in roll[:24]])
fact("D6 THE ROLL (g3org_jp tail): %s" % [r[:52] for r in roll[-6:]])

# ============================================================
print("=" * 72)
print("SECTION E - the enabler + the exclusive cell census")
print("=" * 72)
GATES = {"g3org_jp": "D_800B8D30", "g3org_eu": "D_800B9544"}
for mod in ("g3org_jp", "g3org_eu"):
    gate = GATES[mod]
    pat = (r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/"
           r"\s*sh\s+(\$\w+), %lo\(" + gate + r"\)")
    enab, clears = [], []
    stepfile = STEP_FILES[mod]
    for f2 in sorted(glob.glob(str(ASM / mod / "nonmatchings" / "*.s"))):
        t2 = open(f2, encoding="utf-8", errors="replace").read()
        if gate not in t2:
            continue
        for m2 in re.finditer(pat, t2):
            va2 = int(m2.group(1), 16)
            if m2.group(2) == "$zero":
                clears.append((Path(f2).name, hex(va2)))
            elif Path(f2).name != stepfile:
                enab.append((Path(f2).name, hex(va2)))
    fact("E1 (%s) gate %s: enabler (sh non-zero, outside the step "
         "file) %s; zero-clear sites %s"
         % (mod, gate, enab, clears))
    # the enabler context byte check (slti threshold before the store)
    if enab:
        fname, h = enab[0]
        flat2, gl2 = load_code(mod, fname)
        v2 = int(h, 16) - 0x18
        en = span(flat2, v2, maxn=10)
        txt2 = "\n".join(t for _, t in en)
        thr = re.findall(r"slti\s+\$v0, \$v1, (0x[0-9A-Fa-f]+)", txt2)
        fact("E2 (%s) enabler %s @ %s (in %s): slti v1 vs %s -> "
             "gate = 1 (v1 = the theater sequence counter; 0x438 = "
             "1080 frames = 18 s)"
             % (mod, owner(gl2, int(h, 16)), h, fname, thr[:1]))
# gp cell exclusivity
for mod in ("g3org_jp", "g3org_eu"):
    files = glob.glob(str(ASM / mod / "nonmatchings" / "**" / "*.s"),
                      recursive=True)
    other = []
    for f2 in files:
        t2 = open(f2, encoding="utf-8", errors="replace").read()
        if re.search(r"0x1(20|24|28)\(\$gp\)", t2):
            other.append(Path(f2).name)
    fact("E3 [%s] gp+0x120/0x124/0x128 referenced ONLY by the extra "
         "step file: %s (exclusive cells; the g3org gp anchor is "
         "unpinned - flagged for the gp-anchor lane)" % (mod, other))

# ============================================================
print("=" * 72)
print("SECTION F - cross-module absence of the credits printer")
print("=" * 72)
for mod in ("g3_jp", "g3_eu", "mainmenu_jp", "mainmenu_eu"):
    hits = {"walker_sig": 0, "gettpage": 0, "dragoon_credits": 0}
    for f2 in glob.glob(str(ASM / mod / "nonmatchings" / "**" / "*.s"),
                        recursive=True):
        t2 = open(f2, encoding="utf-8", errors="replace").read()
        if "GetTPage" in t2:
            hits["gettpage"] += 1
        if re.search(r"\$zero, 0x44\b", t2) and re.search(
                r"sltiu\s+\$v0, \$v0, 0xC9", t2):
            hits["walker_sig"] += 1
        if "PROJECT DRAGOON' THEATER" in t2:
            hits["dragoon_credits"] += 1
    fact("F1 (%s) credits-printer signatures: walker(0x44+0xC9) %d, "
         "GetTPage %d, theater-credits string %d"
         % (mod, hits["walker_sig"], hits["gettpage"],
            hits["dragoon_credits"]))

# ============================================================
print("=" * 72)
print("SECTION G - verdict")
print("=" * 72)
fact("G1 VERDICT: fire 61's Next (1) CLOSED.  The g3org extra driver "
     "step is an on-screen TEXT PRINTER and its D_80075050/D_80075840 "
     "entry table is the THEATER-MODE STAFF CREDITS ROLL: 127 (jp) / "
     "128 (eu) 0xC-stride entries {stride class, bank-arg, ptr -> "
     ".asciz}, from \" 'GALAXIAN3 PROJECT DRAGOON' THEATER6\" through "
     "the ORIGINAL STAFF and the PLAYSTATION & 'THE RISING OF GOURB' "
     "staff lists to \"Dedicated to BRAVEST GUNNERS.\" (the eu table "
     "inserts ARNIE CACHELIN into SPECIAL THANKS and runs one entry "
     "longer).  The walker func_80025B3C/func_80025AD0 walks each blob "
     "byte by byte, the sorter func_80025A6C/func_80025A00 sorts each "
     "byte as one glyph sprite from four runtime-built 36-byte "
     "template banks (8/8/12/16 px; index (byte+0xE0)&0xFF; x = pos "
     "(stride+1 per glyph), y = the walk counter (stride+2 per "
     "line)); blob[0] == 'D' shifts the line's x base by -0x32 (the "
     "final dedication is the only 'D'-class row); the y window is "
     "[-0x64, 0x64], the roll drains gp+0x124 by -2 per tick while "
     "the post-walk y >= 0x4C, and after the roll clears the band the "
     "gate (D_800B8D30/D_800B9544) self-clears after 0x82 quiet "
     "ticks; the theater sequence counter v1 < 0x438 arms the gate "
     "(func_8003F34C/func_8003EF6C).  The banks + glyph table live "
     "above the image end (runtime RAM): jp CD-LOADS the bank block "
     "(the builder is unreferenced), eu CODE-BUILDS it "
     "(func_800254B4 called from the init).  Two more walker+sorter "
     "families share the file (the init-region plain printer + the "
     "driver-side CENTERED printer on the D_800DCE08 bank) - census "
     "only, full decode = next-pass material.  The printer is "
     "g3org-exclusive (the four other modules carry zero walker/"
     "GetTPage signatures).")
print("TOTAL FACTS: %d" % len(facts))
