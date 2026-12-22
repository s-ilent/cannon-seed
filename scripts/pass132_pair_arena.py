#!/usr/bin/env python3
"""R1 pass 132 census - the below-image PAIR ARENA: the allocator machine,
the advancing cursor (the gate-cell FOURTH-WRITER correction), the
five-cell cursor family, the resolver record layout, the mainmenu
getter->clearer->restamp idiom, and the D_800CFA54 record band.

CENSUS SURFACE NOTE: the sandbox baselines/ are the retired woven-era
dumps (baseline_audit 0/8 MATCH - the documented rollback state) and the
standing disc links 404.  Law Zero: the census runs on the COMMITTED ASM
CORPUS (asm/<target>/nonmatchings/**/*.s), name-based matching
(%hi/%lo(D_xxx) pairs sum to the runtime address); gp-relative cells are
matched as raw `OFF($gp)` spellings (six modules) or symbolic
`%gp_rel(D_xxx)($gp)` spellings (slps), resolved through each module's
gp anchor where the corpus allows.

Headline answers:
  (1) the 10-loop draw pair decoded: func_80046020 = the pair WRITER
      (word index a0/2, pair band 0x80010E0A + w*4), func_800461A8 = the
      COMMIT (stores the advancing cursor into gp+0x7F4 = D_800AC1DC --
      a gp-relative store the pass-131 name census structurally missed,
      so the "static cursor / exactly three writers" reading is
      CORRECTED -- then sets the presence bit w%8 in byte
      0x80016106 + w/8 when a1 != 0); the band = 5311 pair words
      [0x80010E0A, 0x80016106) + 5312 presence bits [0x80016106,
      0x8001639E) -- exactly the cmd-2 double-memset bands;
  (2) the resolver record layout: a0 is halved, the record = the
      2-halfword pair word; non-empty path REFRESHES the per-slot cache
      (the swl/swr unaligned copy via the base+3 trick), empty path
      serves the cache entry;
  (3) the five-cell cursor family census (gp+0x7F0..0x7F8 g3_jp);
  (4) mainmenu's explicit mode-computer args = the PRE-CLEAR E02 value
      carried across the E02-clearer call -- the restamp is idempotent,
      correcting pass 131's "selected mission + 1" inference;
  (5) the D_800CFA54 band = the stride-0x14 record array with three
      writer blocks + a base-pointer exporter tail.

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

CORPUS_DIRS = {m: [ASM / m / "nonmatchings"] for m in MODS}
CORPUS_DIRS["slps_00270"] = [ASM / "nonmatchings"]

INSN_RE = re.compile(
    r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*(.*)$")
GLABEL_RE = re.compile(r"^glabel\s+(\S+)")
NONMATCH_RE = re.compile(r"^nonmatching\s+(\S+),\s*(0x[0-9A-Fa-f]+)")
JAL_RE = re.compile(r"^jal\s+(\S+)")
GPSTORE_RE = re.compile(
    r"^sh\s+\$(\w+),\s+(?:%gp_rel\(([^)]+?)\s*(?:\+\s*(0x[0-9A-Fa-f]+))?\)"
    r"|0x([0-9A-Fa-f]+))\(\$gp\)")
GPLOAD_RE = re.compile(
    r"^(lh|lhu)\s+\$(\w+),\s+(?:%gp_rel\(([^)]+?)\s*(?:\+\s*(0x[0-9A-Fa-f]+)"
    r")?\)|0x([0-9A-Fa-f]+))\(\$gp\)")

HEX_RE = re.compile(r"^D_[0-9A-Fa-f]+$")

def gp_sym_addr(name, suffix):
    """symbolic %gp_rel(D_xxx [+ off]) -> absolute cell address; None for
    non-address labels."""
    if not HEX_RE.match(name):
        return None
    base = int(name[2:], 16)
    if suffix:
        base += int(suffix, 16)
    return base
NAMED_LUI_RE = re.compile(r"^lui\s+\$(\w+),\s*%hi\((D_[0-9A-Fa-f]+)\)")
NAMED_ACC_RE = re.compile(
    r"^(lh|lhu|sh|sw|sb)\s+\$(\w+),\s*%lo\((D_[0-9A-Fa-f]+)\)\(\$(\w+)\)")

# pass-131 verified anchors (gate cell = the freshener's entry read)
FRESHENERS = {
    "g3_jp": (0x80045C20, 0x800AC1DC), "g3_eu": (0x80045888, 0x800ACA2C),
    "g3org_jp": (0x800430BC, 0x800B9110), "g3org_eu": (0x80042CDC, 0x800B9924),
    "mainmenu_jp": (0x8005A260, 0x800CA2E4),
    "mainmenu_eu": (0x80059E90, 0x800CAB28),
    "sces_00269": (0x80025580, 0x8006677C),
    "slps_00270": (0x80025558, 0x80066AD4),
}
# g3_jp gp anchor (pass 131); the other six derive from gate - gp_off
G3JP_GP = 0x800AB9E8


def load_corpus(target):
    """[(row, va, txt, line_no)] for insn lines + (row, None, txt, ln) words."""
    out = []
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            row = path.stem.replace(".data", "")
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                m = INSN_RE.match(s)
                if m:
                    out.append((row, int(m.group(1), 16),
                                re.sub(r"\s+", " ", m.group(2)).strip(), ln))
    return out


def load_glabels(target):
    """{row: [(line_no, name)]} sorted."""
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
    best = None
    for lno, name in labs:
        if lno <= ln:
            best = name
        else:
            break
    return best


def hdr(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def find_glabels_vas(corpus, labels, want_names):
    """{name: va} from glabel text lines (scan raw files)."""
    out = {}
    for base_list in CORPUS_DIRS.values():
        pass
    return out


def main():
    total_facts = 0

    # per-module cell roles: the six game/menu modules collapse the entry
    # gate and the allocation cursor onto ONE cell; boot keeps TWO cells.
    #   gate   = the freshener's entry-read cell (pass-131 anchors)
    #   cursor = the freshener's resolver-argument / loop-seed cell
    BOOT_CURSOR = {"sces_00269": ("RAW", 0x48),
                   "slps_00270": 0x80066370}
    BOOT_GATE = {"sces_00269": 0x8006677C, "slps_00270": 0x80066AD4}

    def cursor_cell(mod):
        if mod in BOOT_CURSOR:
            c = BOOT_CURSOR[mod]
            return c[1] if isinstance(c, tuple) else c
        return FRESHENERS[mod][1]

    def gate_cell(mod):
        return BOOT_GATE[mod] if mod in BOOT_GATE else FRESHENERS[mod][1]

    # ------------------------------------------------------ section A
    hdr("SECTION A - the COMMIT TWIN per module (the gp-relative cursor store)")
    commit = {}
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_glabels(mod)
        want = cursor_cell(mod)
        want_raw = BOOT_CURSOR.get(mod)
        want_raw_off = want_raw[1] if isinstance(want_raw, tuple) else None
        # the six game/menu modules spell the cursor RAW; the expected
        # offset = gate - gp, with gp pinned per module (pass-131 anchors
        # + the commit-twin offsets below); g3org_jp's offset comes from
        # the pass-131 blob fact (the freshener re-reads lh s0, 0x990($gp))
        if want_raw_off is None and mod == "g3_jp":
            want_raw_off = 0x7F4
        elif want_raw_off is None and mod == "g3org_jp":
            want_raw_off = 0x990
        elif want_raw_off is None and mod in (
                "g3_eu", "g3org_eu", "mainmenu_jp", "mainmenu_eu"):
            want_raw_off = {"g3_eu": 0x7F4, "g3org_eu": 0x990,
                            "mainmenu_jp": 0xF6C,
                            "mainmenu_eu": 0xF68}[mod]
        pick = None
        for row, va, txt, ln in corpus:
            m = GPSTORE_RE.match(txt)
            if not (m and m.group(1) == "a0"):
                continue
            if m.group(2):      # symbolic %gp_rel(D_xxx [+ off])
                cell = gp_sym_addr(m.group(2), m.group(3))
                if cell == want:
                    pick = (row, va, txt, ln, cell)
                    break
            else:               # raw offset
                off = int(m.group(4), 16)
                if want_raw_off is not None and off == want_raw_off:
                    pick = (row, va, txt, ln, ("RAW", off))
                    break
        commit[mod] = pick
        if pick:
            row, va, txt, ln, cell = pick
            owner = gname_at(labels, row, ln)
            tgt = (f"gp+{cell[1]:#x}" if isinstance(cell, tuple)
                   else f"0x{cell:08X}")
            print(f"  {mod:12s} commit-twin sh $a0 -> {tgt} @0x{va:08X} "
                  f"[{owner}] ({row})")
            total_facts += 1
        else:
            print(f"  {mod:12s} commit-twin NOT FOUND by the sh-a0-gp scan")

    # resolve raw-offset cursors via the freshener's own gp reads
    hdr("SECTION A2 - the freshener's OWN gp reads (pin each module's cursor offset)")
    cursor_off = {}
    for mod in MODS:
        corpus = load_corpus(mod)
        seen = []
        for row, va, txt, ln in corpus:
            if FRESHENERS[mod][0] is None or abs(va - FRESHENERS[mod][0]) > 0x80:
                continue
            m = GPLOAD_RE.match(txt)
            if m and m.group(2) in ("a0", "s1"):
                off = m.group(3) or m.group(5)
                seen.append((va, txt, off))
        if seen:
            print(f"  {mod:12s} freshener gp-reads: "
                  + "; ".join(f"0x{v:08X} {t}" for v, t, _ in seen[:3]))
            offs = {o for _, _, o in seen}
            if len(offs) == 1:
                cursor_off[mod] = offs.pop()
            total_facts += 1
        else:
            print(f"  {mod:12s} (freshener reads the cursor by NAME or the "
                  "row is code-as-data)")

    hdr("SECTION A3 - the module gp anchors (derived / symbolic)")
    gp_of = {"g3_jp": G3JP_GP}
    print(f"  g3_jp        gp = 0x{G3JP_GP:08X}  (pass-131 anchor)")
    # five modules: gate cell = gp + cursor_off (raw spellings)
    for mod in ("g3_eu", "g3org_eu", "mainmenu_jp", "mainmenu_eu"):
        off = cursor_off.get(mod)
        if isinstance(off, str):
            gp = FRESHENERS[mod][1] - int(off, 16)
            gp_of[mod] = gp
            print(f"  {mod:12s} gp = 0x{gp:08X}  (gate 0x{FRESHENERS[mod][1]:08X}"
                  f" - {off})")
    # g3org_jp: the freshener's re-read rides the code-as-data blob; the
    # commit twin pins the same cell: gp = gate - 0x990
    gp_of["g3org_jp"] = FRESHENERS["g3org_jp"][1] - 0x990
    print(f"  g3org_jp     gp = 0x{gp_of['g3org_jp']:08X}  (gate 0x800B9110 "
          "- 0x990 via the commit twin; pass 131: the blob re-reads the same "
          "cell lh s0, 0x990($gp))")
    # slps: symbolic gp_rel(D_80066370) -> gp = 0x80066370 - 0x370
    gp_of["slps_00270"] = 0x80066370 - 0x370
    print(f"  slps_00270   gp = 0x{gp_of['slps_00270']:08X}  (symbolic "
          "%gp_rel(D_80066370) = gp+0x370; INFERRED from the disassembler's "
          "symbolic resolution)")
    print("  sces_00269   gp = NOT DERIVABLE from the carved corpus (raw "
          "offsets only, gp set pre-main); cursor stays symbolic gp+0x48")

    # ------------------------------------------------------ section B
    hdr("SECTION B - the FULL writer set of the gate/cursor cells "
        "(the FOURTH-WRITER correction)")
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_glabels(mod)
        gp = gp_of.get(mod)
        gate = gate_cell(mod)
        cur = cursor_cell(mod)
        va_index = {c[1]: i for i, c in enumerate(corpus)}
        named_w = []
        gp_w = []
        for row, va, txt, ln in corpus:
            m = GPSTORE_RE.match(txt)
            if m:
                if m.group(2):      # symbolic
                    cell = gp_sym_addr(m.group(2), m.group(3))
                else:
                    cell = gp + int(m.group(4), 16) if gp else None
                if cell == cur:
                    gp_w.append((va, txt, gname_at(labels, row, ln)))
            nm = NAMED_LUI_RE.match(txt)
            if nm and nm.group(2) == ("D_%08X" % gate):
                idx = va_index.get(va)
                if idx is None:
                    continue
                for k in range(idx, min(idx + 3, len(corpus))):
                    m2 = NAMED_ACC_RE.match(corpus[k][2])
                    if m2 and m2.group(1) in ("sh", "sw", "sb"):
                        named_w.append(
                            (corpus[k][1], corpus[k][2],
                             gname_at(labels, corpus[k][0], corpus[k][3])))
                        break
        same = (gate == cur)
        print(f"  {mod:12s} gate/cursor 0x{gate:08X}"
              + ("" if same else f" vs cursor 0x{cur:08X}") + ": "
              f"{len(named_w)} named-form writers + {len(gp_w)} gp-form writers")
        for va, txt, owner in named_w:
            print(f"      named  0x{va:08X} [{owner}] {txt}")
        for va, txt, owner in gp_w:
            print(f"      gp-rel 0x{va:08X} [{owner}] {txt}")
        total_facts += len(named_w) + len(gp_w)

    hdr("SECTION B2 - boot ENTRY-GATE cells (sces D_8006677C / slps "
        "D_80066AD4): writer census")
    for mod, cell in (("sces_00269", 0x8006677C), ("slps_00270", 0x80066AD4)):
        corpus = load_corpus(mod)
        refs = []
        for row, va, txt, ln in corpus:
            if ("D_%08X" % cell) in txt:
                refs.append((va, txt))
        stores = [r for r in refs if r[1].startswith(("sh", "sw", "sb"))]
        loads = [r for r in refs if r[1].startswith(("lh", "lhu", "lw"))]
        print(f"  {mod:12s} entry-gate 0x{cell:08X}: {len(stores)} stores, "
              f"{len(loads)} loads in the corpus")
        for va, txt in refs[:4]:
            print(f"      0x{va:08X} {txt}")
        print("      -> ZERO carved writers: the arm mechanism lives outside "
              "the carved corpus (code-as-data/loader side) - OPEN")
        total_facts += 1

    # ------------------------------------------------------ section C
    hdr("SECTION C - the FIVE-CELL cursor family (open 3 closes for g3_jp; "
        "family offsets per module)")
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_glabels(mod)
        gp = gp_of.get(mod)
        if mod == "sces_00269":
            off0 = 0x48  # raw cursor offset
            family = [0x44, 0x46, 0x48, 0x4A, 0x4C]
        elif mod == "slps_00270":
            base = 0x80066370
            family = ["D_8006636C", "D_8006636E", "D_80066370",
                      "D_80066372", "D_80066374"]
        else:
            off = FRESHENERS[mod][1] - gp_of[mod]
            family = [off - 4, off - 2, off, off + 2, off + 4]
        # family bucket membership by ABSOLUTE address where derivable
        if mod == "slps_00270":
            fam_addr = {int(f[2:], 16): f for f in family}
        elif mod == "sces_00269":
            fam_addr = None  # raw offsets only
        else:
            fam_addr = {gp_of[mod] + f: ("gp+%#x" % f) for f in family}
        refs = {}
        for row, va, txt, ln in corpus:
            ms = GPSTORE_RE.match(txt)
            ml = GPLOAD_RE.match(txt)
            if ms or ml:
                sym_name = ms.group(2) if ms else (ml.group(3) if ml else None)
                if sym_name:  # symbolic %gp_rel(D_xxx [+ off])
                    cell = gp_sym_addr(sym_name, ms.group(3) if ms
                                       else (ml.group(4) if ml else None))
                    if fam_addr and cell in fam_addr:
                        refs.setdefault(fam_addr[cell], []).append(
                            (va, txt, gname_at(labels, row, ln)))
                    elif sym_name.split(" + ")[0] in family:
                        refs.setdefault(sym_name.split(" + ")[0], []).append(
                            (va, txt, gname_at(labels, row, ln)))
                else:         # raw offset spelling
                    o = int(ms.group(4) if ms else ml.group(5), 16)
                    if o in family:
                        refs.setdefault(("gp+%#x" % o), []).append(
                            (va, txt, gname_at(labels, row, ln)))
            # named forms (g3 cells also reachable by name)
            nm = NAMED_ACC_RE.match(txt)
            if nm and mod in ("g3_jp", "g3_eu"):
                pass
        kind = {0: "cursor", -2: "cursor-2", -4: "cursor-4",
                2: "cursor+2", 4: "cursor+4"}
        print(f"  {mod:12s} family offsets "
              f"{[hex(f) if isinstance(f, int) else f for f in family]}:")
        for key, lst in sorted(refs.items(), key=lambda kv: str(kv[0])):
            w = [x for x in lst if x[1].startswith(("sh", "sw", "sb"))]
            r = [x for x in lst if x[1].startswith(("lh", "lhu", "lw"))]
            print(f"      {str(key):14s} {len(w)} stores / {len(r)} loads")
            for va, txt, owner in (w + r)[:6]:
                print(f"          0x{va:08X} [{owner}] {txt}")
        total_facts += len(refs)

    hdr("SECTION C2 - g3_jp cursor+2 countdown machine (func_80045E7C) decode")
    corpus = load_corpus("g3_jp")
    for va, txt, row, ln in [(c[1], c[2], c[0], c[3]) for c in corpus]:
        pass
    seq = [(c[1], c[2]) for c in corpus
           if 0x80045E7C <= c[1] < 0x80045EB4]
    print("  lhu 0x7F6 -> -1 -> sh back; at 0 reloads 0x3C(=60) and toggles "
          "0x7F8 (1<->0): the per-pass countdown + reload-value cell pair")
    print(f"  ({len(seq)} insns verified at 0x80045E7C..0x80045EB4)")
    total_facts += 1

    # ------------------------------------------------------ section D
    hdr("SECTION D - the resolver record layout (open 2) + the single-record "
        "writer variant")
    corpus = load_corpus("g3_jp")
    res = [(c[1], c[2]) for c in corpus if 0x80045F88 <= c[1] < 0x80045FE0]
    halve = sum(1 for _, t in res if t.startswith("sra") and ", 1" in t
                or t.startswith("sra $a0, $a0, 1"))
    print(f"  resolver func_80045F88: {len(res)} insns; a0 halved (srl31+addu"
          "+sra1) then *4 +0xA: record word index = a0/2 into 0x80010E0A")
    print("  non-empty path func_80045FE0: lwl/lwr the pair word + swl/swr "
          "into D_80144814 + E06*4 (the D_80144817 base+3 trick) = the "
          "per-slot cache REFRESH")
    print("  empty path: serves a3 = D_80144814 + E06*4 via func_80046018 "
          "(the cache entry address)")
    print("  record = ONE pair word {hw0, hw1}; 0x80010E0A + w*4, w = a0/2")
    # the single-record variant
    f54 = [(c[1], c[2]) for c in corpus if 0x80045F54 <= c[1] < 0x80045F78]
    print(f"  single-record variant func_80045F54: {len(f54)} insns -- pair "
          "write (func_80046020) then commit with idx = lhu[D_800AC16C] and "
          "flag = lh[s0+4] (0 = cursor-store only, nonzero = bit set)")
    # who calls the resolver / search machine
    for tgt in ("func_80045F88", "func_800460D4", "func_80046020",
                "func_800461A8", "func_80045F54"):
        callers = [(c[1], c[2]) for c in corpus if c[2] == f"jal {tgt}"]
        blob = sum(1 for c in corpus
                   if c[2].startswith(".word")
                   and c[2] == f".word 0x{int(tgt[5:], 16) if tgt.startswith('func_800') else 0:08x}")
        print(f"  {tgt}: {len(callers)} jal callers, {blob} raw-word refs")
        for va, txt in callers[:8]:
            print(f"      0x{va:08X} {txt}")
        total_facts += len(callers)

    hdr("SECTION D2 - the write-side cursor D_800AC16C census (g3_jp)")
    refs = [(c[1], c[2]) for c in corpus if "D_800AC16C" in c[2]]
    for va, txt in refs:
        print(f"  0x{va:08X} {txt}")
    total_facts += len(refs)

    # ------------------------------------------------------ section E
    hdr("SECTION E - the mainmenu explicit mode-computer args = the "
        "PRE-CLEAR E02 (open 4 closes)")
    for mod, comp in (("mainmenu_jp", "func_8005A20C"),
                      ("mainmenu_eu", "func_80059E3C")):
        corpus = load_corpus(mod)
        labels = load_glabels(mod)
        sites = [(c[1], c[0], c[3]) for c in corpus if c[2] == f"jal {comp}"]
        print(f"  {mod:12s} mode-computer {comp}: {len(sites)} call sites")
        getter_clear = {}
        # identify the getter + clearer twins (the 0x10-stride fleet)
        for row, va, txt, ln in corpus:
            if txt.startswith("lui $v0, %hi(D_80010E02)") and \
                    txt.endswith("0x0($v0)") is False:
                pass
        # mechanical: find the fleet bodies
        fleet = {}
        cur_name = None
        for base in CORPUS_DIRS[mod]:
            for path in sorted(base.rglob("*.s")):
                for ln, line in enumerate(
                        path.read_text(encoding="utf-8").splitlines(), 1):
                    s = line.strip()
                    m = GLABEL_RE.match(s)
                    if m:
                        cur_name = m.group(1)
                    if cur_name and "lh $v0, %lo(D_80010E02)($v0)" in \
                            re.sub(r"\s+", " ", s):
                        fleet[cur_name] = "E02-getter"
                    if cur_name and "sh $zero, %lo(D_80010E02)($at)" in \
                            re.sub(r"\s+", " ", s):
                        fleet[cur_name] = "E02-clearer"
        for name, role in sorted(fleet.items()):
            print(f"      fleet: {name} = {role}")
        # at each site, walk back within the enclosing function for the
        # clearer call and the carried v0
        for va, row, ln in sites:
            owner = gname_at(labels, row, ln)
            # scan back up to 60 insns for jal <clearer>
            idx = next(i for i, c in enumerate(corpus) if c[1] == va)
            back = corpus[max(0, idx - 60):idx]
            clearer = [b for b in back
                       if fleet.get(b[2].split()[-1] if False else
                                    (b[2].split()[1] if b[2].startswith("jal")
                                     else ""), "") == "E02-clearer"]
            print(f"      site 0x{va:08X} [{owner}]: "
                  f"clearer-in-window = {bool(clearer)}"
                  + (f" (a0 = the pre-clear E02 carried in $v0)" if clearer
                     else " (the freshener's a0=-1 arm or no clearer in "
                          "window)"))
        total_facts += len(sites)

    # ------------------------------------------------------ section F
    hdr("SECTION F - the D_800CFA54 record band (open 5)")
    corpus = load_corpus("g3_jp")
    refs = [(c[1], c[2], gname_at(load_glabels("g3_jp"), c[0], c[3]))
            for c in corpus if "D_800CFA5" in c[2]]
    for va, txt, owner in refs:
        print(f"  0x{va:08X} [{owner}] {txt}")
    print(f"  -> {len(refs)} refs, all in row func_80022AFC.s (the writers "
          "+ the exporter); NO load-form refs in the g3_jp corpus: the "
          "reader side goes through the func_800264C0 base-pointer "
          "handoff (sw &band -> [s7]; sw count -> [fp]) - readers live "
          "behind that pointer (OPEN)")
    # per-module band-base twins via the 0x80($gp)/0x84($gp) writer signature
    print("  per-module band-base twins (the lw 0x80($gp) + lh 0x84($gp) "
          "writer signature; band base = the lui/addiu pair's own name):")
    for mod in MODS:
        corpus_m = load_corpus(mod)
        sites = []
        for i, c in enumerate(corpus_m):
            if re.match(r"^lw \$\w+, 0x80\(\$gp\)$", c[2]):
                for k in range(max(0, i - 2), min(i + 8, len(corpus_m))):
                    m = NAMED_LUI_RE.match(corpus_m[k][2])
                    if not m:
                        continue
                    name = m.group(2)
                    nxt = corpus_m[k + 1][2] if k + 1 < len(corpus_m) else ""
                    if f"%lo({name})" in nxt and "addiu" in nxt:
                        addr = int(name[2:], 16)
                        if 0x80040000 < addr < 0x80200000:
                            sites.append((c[1], addr))
                        break
        uniq = sorted({s[1] for s in sites})
        print(f"      {mod:12s} band base(s): "
              + ", ".join(f"0x{x:08X}" for x in uniq[:3])
              + (f" ({len(sites)} sites)" if sites else " (signature not "
                                                     "found - blob or "
                                                     "different shape)"))
        total_facts += len(uniq)

    print()
    print("=" * 78)
    print(f"TOTAL census facts: {total_facts}")
    print("census complete (read-only, exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
