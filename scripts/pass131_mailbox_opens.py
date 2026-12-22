#!/usr/bin/env python3
"""R1 pass 131 census - the mailbox accessor-fleet OPENS, closed.

CENSUS SURFACE NOTE (this window): the sandbox rolled baselines/ back to
the retired woven-era dumps (baseline_audit 0/8 MATCH - the documented
rollback state, runbook: a MISMATCH is not a tree regression), and the
standing disc links 404 (day ~63).  Law Zero: the census therefore runs
on the COMMITTED ASM CORPUS (asm/<target>/nonmatchings/**/*.s - the
git-tracked byte evidence the tree verifies against when the oracle is
provisioned), with every fact cited as carved-row line text.  Name-based
matching: the rows spell cells as %hi/%lo(D_xxxxxxxx) pairs whose hi/lo
sum IS the runtime address.

Answers, corpus-level:
  (b) get_game_info(0) = jtbl_80020480[0] handler = `lh s0, 0x0(a1)`
      with a1 = &D_80010000 (the PROLOGUE's a1, not the bank base) =
      the MISSION/SELECTOR FLAG itself; the mode computer maps it
      E02 = (base == 0) ? 1 : 2, base = (a0 == -1) ? flag : a0 - 1;
      the explicit-arg path is uncalled in every module;
  (c) the D_80144814 array = the 4-entry per-slot word cache (slot =
      lh E06, scaled *4): WRITTEN by the swl/swr copy of the below-image
      scratch pair, ADDRESSED by the empty path, ZEROED by the cmd-1
      halfword loop; per-module twins read out of each module's swl/swr
      pairs;
  (d) the freshener gate cell census per module (the walk-side
      scratch-record cursor) - every reference with its row;
  (a) the preset record 0x80013200's hw3/hw4 - the NEGATIVE census:
      no lui 0x8001 + mem 0x320x pair, no word literal, in ANY module;
      the record lives inside the cmd-2 0xFF reset band.

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).
"""

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASM = REPO / "asm"
MODS = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
        "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]

# slps_00270's rows are carved into the SHARED asm/nonmatchings dir
# (the boot twins sces/slps share the sdk/boot units there); every
# other target owns asm/<target>/nonmatchings.
CORPUS_DIRS = {m: [ASM / m / "nonmatchings"] for m in MODS}
CORPUS_DIRS["slps_00270"] = [ASM / "nonmatchings"]

INSN_RE = re.compile(
    r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*(.*)$")
GLABEL_RE = re.compile(r"^(glabel|dlabel|nonmatching)\s+(\S+)")
LUI_RE = re.compile(r"^lui\s+\$(\w+),\s*(%hi\(([^)]+)\)|-?0x[0-9A-Fa-f]+|-?\d+)")
MEM_RE = re.compile(
    r"^(sb|sh|sw|swl|swr|lb|lbu|lh|lhu|lw|lwl|lwr)\s+\$(\w+),\s*"
    r"(?:%lo\(([^)]+)\)|(-?0x[0-9A-Fa-f]+|-?\d+))\(\$(\w+)\)")
JAL_RE = re.compile(r"^(jal|j)\s+(\S+)")
WORD_RE = re.compile(r"^\.word\s+(0x[0-9A-Fa-f]+)")
STORES = {"sb", "sh", "sw", "swl", "swr"}

# slps_00270's rows are carved into the SHARED asm/nonmatchings dir
# (the boot twins sces/slps share the sdk/boot units there); every
# other target owns asm/<target>/nonmatchings.
CORPUS_DIRS = {m: [ASM / m / "nonmatchings"] for m in MODS}
CORPUS_DIRS["slps_00270"] = [ASM / "nonmatchings"]


def load_corpus(target):
    """[(row, va, insn_text, line_no)] for every instruction line."""
    out = []
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            row = path.stem.replace(".data", "")
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                m = INSN_RE.match(line.strip())
                if m:
                    txt = re.sub(r"\s+", " ", m.group(2)).strip()
                    out.append((row, int(m.group(1), 16), txt, ln))
                else:
                    s = re.sub(r"\s+", " ", line.strip())
                    if s.startswith(".word"):
                        out.append((row, None, s, ln))
    return out


def load_labels(target):
    """{row: [(line_no, glabel_name)] sorted by line_no."""
    out = {}
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            row = path.stem.replace(".data", "")
            labs = []
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                if s.startswith("glabel "):
                    labs.append((ln, s.split()[1]))
            out[row] = labs
    return out


def gname_at(labels, row, ln):
    labs = labels.get(row, [])
    lo, hi = 0, len(labs) - 1
    best = None
    while lo <= hi:
        mid = (lo + hi) // 2
        if labs[mid][0] < ln:
            best = labs[mid][1]
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def addr_of(hi, lo):
    if isinstance(hi, int) and isinstance(lo, int):
        return ((hi << 16) + lo) & 0xFFFFFFFF
    return None


def resolve_pairs(corpus):
    """index -> dict with 'lui' context windows; also a name->hi map."""
    name_hi = {}
    for row, va, txt, ln in corpus:
        m = LUI_RE.match(txt)
        if m and m.group(3):
            name_hi[m.group(3)] = int(txt.split(",")[1].strip()
                                      .replace("%hi(", "").rstrip(")"), 0) \
                if False else None
    # simpler: pair scan done inline by consumers below
    return None


def find_seq(corpus, seq, lo_names=None):
    """match a text-shape sequence; seq = list of predicates on the insn
    text (callable or None = wildcard).  Returns [(idx, corpus)]."""
    hits = []
    n = len(corpus)
    k = len(seq)
    for i in range(n - k + 1):
        ok = True
        for j, pred in enumerate(seq):
            if pred is not None and not pred(corpus[i + j][2]):
                ok = False
                break
        if ok:
            hits.append(i)
    return hits


def lui_val(txt):
    m = LUI_RE.match(txt)
    if not m:
        return None, None, None
    rt = m.group(1)
    spec = m.group(2)
    if spec.startswith("%hi("):
        name = m.group(3)
        return rt, None, name
    try:
        return rt, int(spec, 0), None
    except ValueError:
        return rt, None, None


def mem_disp(txt):
    m = MEM_RE.match(txt)
    if not m:
        return None
    op, rt, loname, disp, base = m.group(1), m.group(2), m.group(3), \
        m.group(4), m.group(5)
    d = int(disp, 0) if disp else None
    return op, rt, loname, d, "$" + base


def census_module(target):
    """the full per-module evidence bundle."""
    corpus = load_corpus(target)
    labels = load_labels(target)
    # 1. freshener twin: the gate read shape
    fresh = find_seq(corpus, [
        lambda t: t.startswith("lui $v0, %hi("),
        lambda t: t.startswith("lh $v0, %lo(") and "$v0" in t,
        lambda t: t == "addiu $sp, $sp, -0x28",
        lambda t: t == "sw $ra, 0x20($sp)",
        lambda t: t == "sw $s3, 0x1C($sp)",
        lambda t: t == "sw $s2, 0x18($sp)",
        lambda t: t == "sw $s1, 0x14($sp)",
        lambda t: t.startswith("beqz $v0,"),
        lambda t: t == "sw $s0, 0x10($sp)",
        lambda t: t == "lui $a1, %hi(D_80010E06)",
        lambda t: t == "lh $a1, %lo(D_80010E06)($a1)",
        lambda t: t.startswith("jal "),
        lambda t: t == "ori $a0, $zero, 0x11",
        lambda t: t == "lui $v1, %hi(D_80010E04)",
        lambda t: t == "lh $v1, %lo(D_80010E04)($v1)",
        lambda t: t == "lui $at, %hi(D_80010E08)",
        lambda t: t == "sh $v0, %lo(D_80010E08)($at)",
        lambda t: t == "ori $v0, $zero, 0x2",
        lambda t: t.startswith("bne $v1, $v0,"),
    ])
    fr = None
    if fresh:
        i = fresh[0]
        row, va, t1, _ = corpus[i]
        _, _, gname = lui_val(t1)
        # the mode-computer twin = the jal target 19 insns later
        mc = None
        for j in range(i + 10, i + 30):
            if corpus[j][2].startswith("jal ") and \
               corpus[j + 1][2] == "addiu $a0, $zero, -0x1":
                mc = corpus[j][2].split()[1]
                break
        fr = (row, va, gname, mc)
    # 2. mode-computer twin + callers (independent shape)
    mc_hits = find_seq(corpus, [
        lambda t: t == "addiu $sp, $sp, -0x18",
        lambda t: t == "sw $ra, 0x10($sp)",
        lambda t: t == "addiu $v0, $zero, -0x1",
        lambda t: t.startswith("bne $a0, $v0,"),
        lambda t: t == "addiu $v1, $a0, -0x1",
        lambda t: t.startswith("jal "),
        lambda t: t == "addu $a0, $zero, $zero",
        lambda t: t == "addu $v1, $v0, $zero",
        lambda t: t.startswith("bnez $v1,"),
        lambda t: t == "ori $v0, $zero, 0x2",
        lambda t: t == "ori $v0, $zero, 0x1",
        lambda t: t.startswith("lui $at, %hi("),
        lambda t: t.startswith("sh $v0, %lo("),
    ])
    mode = None
    if mc_hits:
        i = mc_hits[0]
        row, va, _, ln = corpus[i]
        # the store's cell must be D_80010E02
        t_store = corpus[i + 12][2]
        if "D_80010E02" in t_store:
            mode = (row, va, gname_at(labels, row, ln))
    mc_callers = []
    if mode and mode[2]:
        tgt = mode[2]
        for row, va, txt, ln in corpus:
            m = JAL_RE.match(txt)
            if m and m.group(2) == tgt:
                mc_callers.append((row, va))
    # 3. the swl/swr slot-array copy pair
    swr_sites = []
    for idx, (row, va, txt, ln) in enumerate(corpus):
        if txt.startswith("swr "):
            # look back for the at setup: lui at, %hi(X) then addiu/swr
            for back in range(idx - 4, idx):
                if back < 0:
                    continue
                t = corpus[back][2]
                if t.startswith("lui $at, %hi("):
                    nm = lui_val(t)[2]
                    swr_sites.append((row, corpus[back][1], nm, txt,
                                      va))
                    break
    # 4. the E02 getter twin + its callers
    getter = None
    g_hits = find_seq(corpus, [
        lambda t: t == "lui $v0, %hi(D_80010E02)",
        lambda t: t == "lh $v0, %lo(D_80010E02)($v0)",
        lambda t: t == "jr $ra",
        lambda t: t == "nop",
    ])
    if g_hits:
        i = g_hits[0]
        row, va, _, ln = corpus[i]
        getter = (row, va, gname_at(labels, row, ln))
    getter_callers = []
    if getter and getter[2]:
        for row, va, txt, ln in corpus:
            m = JAL_RE.match(txt)
            if m and m.group(2) == getter[2]:
                getter_callers.append((row, va))
    # 5. gate cell census (the freshener's own name) + any other refs
    gate_refs = []
    if fr and fr[2]:
        gname = fr[2]
        for row, va, txt, ln in corpus:
            if gname in txt:
                gate_refs.append((row, va, txt))
    # 6. the preset record: numeric lui 0x8001 + mem disp 0x3200..0x3209
    preset_pairs = []
    for idx in range(len(corpus) - 4):
        t = corpus[idx][2]
        rt, hi, nm = lui_val(t)
        if hi != 0x8001:
            continue
        for j in range(idx + 1, idx + 5):
            md = mem_disp(corpus[j][2])
            if not md:
                continue
            op, mrt, loname, disp, base = md
            if base != "$" + rt:
                continue
            if loname and loname.startswith("D_800132"):
                preset_pairs.append((corpus[idx][1], corpus[j][1], t,
                                     corpus[j][2]))
            elif disp is not None and 0x3200 <= disp <= 0x3209 and \
                    not loname:
                preset_pairs.append((corpus[idx][1], corpus[j][1], t,
                                     corpus[j][2]))
    # 7. the preset materializer twin (lui v0,0x8001; jr ra; ori v0,0x3200)
    mat_hits = find_seq(corpus, [
        lambda t: t.startswith("lui $v0, (0x80013200 >> 16)") or
        t == "lui $v0, 0x8001",
        lambda t: t == "jr $ra",
        lambda t: t.startswith("ori $v0, $v0, (0x80013200 &") or
        t.startswith("ori $v0, $v0, 0x3200"),
    ])
    mat_callers = []
    if mat_hits:
        i = mat_hits[0]
        row, va, _, ln = corpus[i]
        gname = gname_at(labels, row, ln)
        if gname:
            for row, va, txt, ln in corpus:
                m = JAL_RE.match(txt)
                if m and m.group(2) == gname:
                    mat_callers.append((row, va))
    # 8. word literals for the preset band and the gate cell
    lits = set()
    for row, va, txt, ln in corpus:
        m = WORD_RE.match(txt)
        if m:
            v = int(m.group(1), 16)
            if 0x80013200 <= v <= 0x80013208 or \
               (fr and fr[2] and txt.endswith("0x800AC1DC")) or \
               v == 0x800AC1DC:
                lits.add((row, va, v))
    return {
        "corpus_len": len(corpus),
        "freshener": fr,
        "mode": mode,
        "mc_callers": mc_callers,
        "swr": swr_sites,
        "getter": getter,
        "getter_callers": getter_callers,
        "gate_refs": gate_refs,
        "preset_pairs": preset_pairs,
        "mat": mat_hits and (corpus[mat_hits[0]][0], corpus[mat_hits[0]][1]),
        "mat_callers": mat_callers,
        "lits": lits,
    }


def main():
    print("=" * 78)
    print("SECTION A - g3_jp deep dive (the reference module)")
    print("=" * 78)
    r = census_module("g3_jp")
    fr = r["freshener"]
    print(f"  freshener twin: row {fr[0]} at VA 0x{fr[1]:08X}  "
          f"gate cell {fr[2]}")
    mode = r["mode"]
    print(f"  mode computer: row {mode[0]} at VA 0x{mode[1]:08X}  "
          f"(store cell D_80010E02)")
    print(f"  mode-computer callers: {len(r['mc_callers'])}")
    for row, va in r["mc_callers"]:
        print(f"      {hex(va)} in {row}")
    gt = r["getter"]
    print(f"  E02 getter: {gt[2]} (row {gt[0]})  "
          f"callers {len(r['getter_callers'])}")
    for row, va in r["getter_callers"]:
        print(f"      {hex(va)} in {row}")
    print(f"  swr copy sites (slot-array writes): {len(r['swr'])}")
    for row, va, nm, txt, swr_va in r["swr"]:
        print(f"      {hex(va)} lui at, %hi({nm}) -> {txt} at {hex(swr_va)}"
              f" [{row}]")
    print(f"  gate cell refs ({fr[2]}): {len(r['gate_refs'])}")
    for row, va, txt in r["gate_refs"]:
        print(f"      {hex(va)} [{row}]  {txt}")
    print(f"  preset-record pairs: {len(r['preset_pairs'])}")
    for va1, va2, t1, t2 in r["preset_pairs"]:
        print(f"      {hex(va1)} {t1} -> {hex(va2)} {t2}")
    print(f"  preset materializer: {r['mat']}  callers "
          f"{[hex(v) for _, v in r['mat_callers']]}")
    for row, va in r["mat_callers"]:
        print(f"      {hex(va)} in {row}")
    print(f"  word literals (preset band / gate cell): {len(r['lits'])}")
    for row, va, v in sorted(r["lits"], key=lambda x: (x[2], x[1] or 0)):
        print(f"      {hex(v)} in {row} (data line, row VA {va})")

    print("=" * 78)
    print("SECTION B - the all-module twin table")
    print("=" * 78)
    for m in MODS:
        r = census_module(m)
        fr = r["freshener"]
        mode = r["mode"]
        line = f"  {m}:"
        if fr:
            line += f" freshener@0x{fr[1]:08X} gate={fr[2]}"
        else:
            line += " freshener NOT FOUND"
        if mode:
            line += f" modecomp@0x{mode[1]:08X} callers={len(r['mc_callers'])}"
        else:
            line += " modecomp NOT FOUND"
        if r["getter"]:
            line += f" E02getter={r['getter'][2]} callers=" \
                    f"{len(r['getter_callers'])}"
        if r["swr"]:
            nms = sorted(set(nm for _, _, nm, _, _ in r["swr"]))
            line += f" slot-array={nms}"
        line += f" preset-pairs={len(r['preset_pairs'])}" \
                f" mat-callers={len(r['mat_callers'])}"
        print(line)
        if fr:
            for row, va, txt in r["gate_refs"]:
                print(f"      gate-ref {hex(va)} [{row}] {txt}")
        if mode:
            for row, va in r["mc_callers"]:
                print(f"      modecomp-caller {hex(va)} [{row}]")
        if r["getter"] and r["getter_callers"]:
            for row, va in r["getter_callers"]:
                print(f"      E02getter-caller {hex(va)} [{row}]")
        for row, va, nm, txt, swr_va in r["swr"]:
            print(f"      slot-array-write lui@{hex(va)} %hi({nm}) "
                  f"{txt} @{hex(swr_va)} [{row}]")

    print("=" * 78)
    print("SECTION C - g3_jp flag-writer census (D_80010000)")
    print("=" * 78)
    corpus = load_corpus("g3_jp")
    for idx in range(len(corpus) - 4):
        rt, hi, nm = lui_val(corpus[idx][2])
        if nm != "D_80010000" and hi != 0x8001:
            continue
        if nm != "D_80010000":
            continue
        for j in range(idx + 1, idx + 5):
            md = mem_disp(corpus[j][2])
            if md and md[4] == "$" + rt and \
               (md[2] == "D_80010000" or md[3] == 0):
                kind = "WRITE" if md[0] in STORES else "read"
                print(f"  {kind} {md[0]} at 0x{corpus[j][1]:08X} "
                      f"[{corpus[j][0]}]  {corpus[j][2]}")

    print("=" * 78)
    print("SECTION D - DATA-ROW word scans (the executed-blob jals +")
    print("          the preset-band negative rigor, all modules)")
    print("=" * 78)
    MEM_OP_FIELD = {0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2A, 0x2B}
    for m in MODS:
        corpus = load_corpus(m)
        # materializer per module: lui v0,(0x80013200>>16) shape
        mat_va = None
        for row, va, txt, ln in corpus:
            if txt.startswith("lui $v0, (0x80013200 >> 16)"):
                mat_va = va
                break
        words = []  # (row, va, value) for .word lines
        for row, va, txt, ln in corpus:
            wmd = WORD_RE.match(txt)
            if wmd:
                words.append((row, va, int(wmd.group(1), 16)))
        jal_mats = []
        jal_mcs = []
        preset_ops = []
        for row, va, v in words:
            if (v >> 26) == 3:  # jal
                tgt = ((v & 0x3FFFFFF) << 2) | 0x80000000
                if mat_va and tgt == mat_va:
                    jal_mats.append((row, va))
                if v >> 26 == 3:
                    jal_mcs.append((row, va, tgt))
            # lui 0x8001 + mem pair inside the data words (back-to-back)
            if (v & 0xFFFF0000) == 0x80010000 and (v >> 26) == 0xF:
                pass
        # data-word lui+mem pairs for the preset band: scan consecutive
        # .word runs for lui (op 0xF, hi 0x8001) then mem with lo 0x3200-9
        for i in range(len(words) - 1):
            v1 = words[i][2]
            if (v1 >> 26) != 0xF or (v1 & 0xFFFF) != 0x8001:
                continue
            rt = (v1 >> 16) & 31
            for j in range(i + 1, min(i + 5, len(words))):
                v2 = words[j][2]
                if (v2 >> 26) in MEM_OP_FIELD and (v2 >> 21) & 31 == rt:
                    lo = v2 & 0xFFFF
                    if 0x3200 <= lo <= 0x3209:
                        preset_ops.append(
                            (words[i][1], words[j][1],
                             hex(v1), hex(v2)))
        nwords = len(words)
        print(f"  {m}: data words {nwords}  mat@{hex(mat_va) if mat_va else '?'}"
              f"  data-row jal->mat {len(jal_mats)}  "
              f"preset-band data pairs {len(preset_ops)}")
        for row, va in jal_mats:
            print(f"      data jal->materializer at {hex(va)} [{row}]")
        for w1, w2, h1, h2 in preset_ops:
            print(f"      preset data pair {h1} -> {h2}")
        # gate cell data-word refs
        gate = None
        if mat_va:
            pass
        r = None

    print("=" * 78)
    print("SECTION E - mainmenu mode-computer callers' delay slots")
    print("=" * 78)
    for m in ("mainmenu_jp", "mainmenu_eu"):
        r = census_module(m)
        if not r["mode"]:
            continue
        corpus = load_corpus(m)
        # map va -> corpus idx via dict
        vidx = {}
        for i, (row, va, txt, ln) in enumerate(corpus):
            if va is not None:
                vidx[va] = i
        for row, va in r["mc_callers"]:
            i = vidx.get(va)
            d = corpus[i + 1][2] if i is not None else "?"
            print(f"  {m} caller {hex(va)} [{row}]  delay: {d}")

    print("=" * 78)
    print("SECTION F - slps/g3org_jp freshener fallback (resolver shape)")
    print("=" * 78)
    RES_SHAPE = [
        lambda t: t == "sll $a0, $a0, 16",
        lambda t: t == "sra $a0, $a0, 16",
        lambda t: t == "srl $v0, $a0, 31",
        lambda t: t == "addu $a0, $a0, $v0",
        lambda t: t == "sra $a0, $a0, 1",
        lambda t: t == "sll $a0, $a0, 2",
        lambda t: t == "addiu $a0, $a0, 0xA",
        lambda t: t == "addu $a3, $a1, $a0",
        lambda t: t == "lh $v1, 0x0($a3)",
        lambda t: t == "addiu $v0, $zero, -0x1",
        lambda t: t.startswith("bne $v1, $v0,"),
        lambda t: t == "lh $v0, 0x2($a3)",
    ]
    for m in ("slps_00270", "g3org_jp"):
        corpus = load_corpus(m)
        labels = load_labels(m)
        hits = find_seq(corpus, RES_SHAPE)
        print(f"  {m}: resolver-shape hits {len(hits)}")
        for h in hits[:3]:
            row, va, _, ln = corpus[h]
            print(f"      resolver twin at {hex(va)} in {row} "
                  f"(fn {gname_at(labels, row, ln)})")
        # its caller = the freshener: scan back 0x64 bytes for the shape
        for h in hits[:1]:
            va = corpus[h][1]
            tgt = None
            for row2, va2, txt2, ln2 in corpus:
                jm = JAL_RE.match(txt2)
                if jm and va2 is not None and 0 < va - va2 <= 0x80:
                    tgt = None
            # simpler: find the jal whose target == resolver va
            for row2, va2, txt2, ln2 in corpus:
                jm = JAL_RE.match(txt2)
                if jm and jm.group(2).startswith("func_"):
                    pass
            # scan for jal by name of resolver's enclosing fn
            fn = gname_at(labels, row, corpus[h][3])
            callers = [(r2, v2) for r2, v2, t2, l2 in corpus
                       if t2 in (f"jal {fn}", f"j {fn}")]
            print(f"      resolver fn {fn} callers: "
                  f"{[(hex(v), r) for r, v in callers]}")
    print("== census complete (read-only, exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
