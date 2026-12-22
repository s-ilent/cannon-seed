#!/usr/bin/env python3
"""R1 pass 133 census - the below-image pair arena PAYLOAD: the walk-side
producers.  The arena is identified as the PLAY-RECORD buffer from its own
debug strings (playrec.c): init_play_record(), the move_counter overflow
guard over "the record area", the per-slot record cache.  Pass 132's open
(e) (what the pair words contain) narrows to: the pair words = play
records; the write-side cursor D_800AC16C = the MOVE COUNTER named by the
code's own printf; the record cache D_80144814 = zeroed by
init_play_record(); the payload producers = the stream loader tail-copy
chain on the walk side.

Sections:
  A. the playrec.c naming ground truth (strings + printf sites, all 8
     modules; the line numbers 0x71 / 0xFF pin the source file's shape)
  B. init_play_record() decode + its cmd-1/cmd-3 attach points + the
     invalid-mode arm
  C. the MOVE COUNTER chain: func_80022EC8's 2x tail-copy decode, the
     D_800AC494 enable census, the func_8002B028/func_8002B20C helpers
  D. the stream loader: func_8002AEF4 record consume + the 0x50-byte tail
     copy -> D_801387C4; the func_8002AFB8 gate (gp+0xB8/gp+0xBC vs the
     live struct +0x10/+0x12)
  E. the guard + consumer: the 0x14BF = 5311 bound, the E06 slot check,
     the E04==3 gate, the out struct {hw0, hw1, probe result}; caller
     census
  F. the record-area DIRECT-writer scan (named-form stores into
     [0x80010E0A, 0x80016106), all 8 modules)
  G. the record-cache D_80144814 writer census (all 8 modules)
  H. open hunts: func_80045F54's caller; the search-machine cursor twins
     (open d); the freshener caller's caller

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
NAMED_LUI_RE = re.compile(r"^lui\s+\$(\w+),\s*%hi\((D_[0-9A-Fa-f]+)\)")
NAMED_ACC_RE = re.compile(
    r"^(lh|lhu|sh|sw|sb)\s+\$(\w+),\s*%lo\((D_[0-9A-Fa-f]+)\)\(\$(\w+)\)")
JAL_RE = re.compile(r"^jal\s+(\S+)")

# g3_jp ground truth (this window's decode; all other modules are the
# revision twins and are located by their own strings in section A)
STR_INIT_ERR = "init_play_record()"
STR_FILE = "playrec.c"
STR_OVERFLOW = "move_counter over the record area"
RECORD_BAND = (0x80010E0A, 0x80016106)   # the pair band (pass 132)
CACHE_BASE = 0x80144814                  # the per-slot record cache


def load_corpus(target):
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
                elif s.startswith(".word"):
                    out.append((row, None, s, ln))
    return out


def load_labels(target):
    out = {}
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            row = path.stem.replace(".data", "")
            labs = []
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                if s.startswith("glabel ") or s.startswith("dlabel "):
                    labs.append((ln, s.split()[1]))
            out[row] = labs
    return out


def gname_at(labels, row, ln):
    best = None
    for lno, name in labels.get(row, []):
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


def find_string_addr(target, needle):
    """(addr, data_row) of the .asciz carrying needle."""
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            txt = path.read_text(encoding="utf-8")
            if needle not in txt:
                continue
            for ln, line in enumerate(txt.splitlines(), 1):
                if needle in line and ".asciz" in line:
                    m = re.search(
                        r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s*\*/",
                        line)
                    if m:
                        return (int(m.group(1), 16),
                                path.stem.replace(".data", ""))
    return (None, None)


def main():
    facts = 0

    # ------------------------------------------------------ section A
    hdr("SECTION A - the playrec.c naming ground truth (strings + "
        "printf sites, all 8 modules)")
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_labels(mod)
        a_init, r_init = find_string_addr(mod, STR_INIT_ERR)
        a_file, r_file = find_string_addr(mod, STR_FILE)
        a_over, r_over = find_string_addr(mod, STR_OVERFLOW)
        if a_init is None:
            print(f"  {mod:12s} strings NOT FOUND (row split differs?)")
            continue
        # printf sites: the two error tails name the strings
        sites = []
        for i, (row, va, txt, ln) in enumerate(corpus):
            if va is None or not txt.startswith("lui"):
                continue
            m = NAMED_LUI_RE.match(txt)
            if not m:
                continue
            name = m.group(2)
            if int(name[2:], 16) in (a_init, a_over):
                owner = gname_at(labels, row, ln)
                sites.append((va, name, owner, row))
        print(f"  {mod:12s} init_err 0x{a_init:08X} [{r_init}]  file "
              f"0x{a_file:08X}  overflow 0x{a_over:08X} [{r_over}]")
        for va, name, owner, row in sites[:4]:
            print(f"      printf-string user 0x{va:08X} [{owner}] {name}")
        facts += len(sites) + 1

    # ------------------------------------------------------ section B
    hdr("SECTION B - init_play_record() (g3_jp decode; the twins carry the "
        "same shape)")
    corpus = load_corpus("g3_jp")
    labels = load_labels("g3_jp")
    # the invalid-mode arm: who jumps to the error tail func_80045B6C
    inits = [c for c in corpus if c[1] is not None
             and 0x80045A60 <= c[1] < 0x80045B90]
    print(f"  init_play_record span 0x80045A60..0x80045B90 "
          f"({len(inits)} insns): two zero loops (v1 += 4 while < 0x10 "
          "= the 4-slot x 4-byte cache D_80144814) + the cmd-3 stamps "
          "gp+0x7F0 = 0 / gp+0x7F2 = 2 + the invalid-mode printf (line "
          "0x71 = 113) + the j func_80045B8C return tail")
    err_jumps = [(c[1], c[2]) for c in corpus
                 if c[2] in ("j func_80045B6C",) or
                 (c[2].startswith("beqz") and "func_80045B6C" in c[2])]
    for va, txt in err_jumps:
        print(f"      -> error-tail entry 0x{va:08X} {txt}")
    facts += 1
    # callers of the two zero loops (the cmd-1/cmd-3 attach points)
    for tgt in ("func_80045A60", "func_80045B2C"):
        callers = [(c[1], c[0]) for c in corpus
                   if c[2] == f"jal {tgt}"]
        print(f"  {tgt}: {len(callers)} jal callers"
              + ("" if callers else " (entered by fall-through/j from the "
                                    "command ladder - see pass 130)"))
        for va, row in callers[:6]:
            print(f"      0x{va:08X} ({row})")
        facts += len(callers)

    # ------------------------------------------------------ section C
    hdr("SECTION C - the MOVE COUNTER chain (D_800AC16C = the code's own "
        "'move_counter')")
    print("  writer func_80022EC8 @0x80022F1C (g3_jp, row func_80022AFC.s):")
    print("    jal func_8002B20C(&D_800AC294) -> D_800AC294 = "
          "[[D_800ABB74]+8]; lw/sll 1/sw -> D_800AC294 *= 2")
    print("    jal func_8002B028(sp+0x10) -> returns v0 = 0x801387C4 (FIXED);"
          " a0 = lh [v0+0x10] = lhu 0x801387D4")
    print("    gate a0 != -1 AND lh D_800AC494 == 1 -> D_800AC16C = a0 * 2")
    print("    => move_counter = 2 x (the streamed record tail's +0x10 "
          "halfword), armed by the D_800AC494 play-enable")
    facts += 1
    # D_800AC494 enable census (g3_jp)
    corpus_c = [(c[1], c[2], c[0], c[3]) for c in corpus
                if c[1] is not None]
    en_stores = [(va, txt, gname_at(labels, row, ln))
                 for va, txt, row, ln in corpus_c
                 if "D_800AC494" in txt and txt.startswith(("sh", "sw", "sb"))]
    ones = [x for x in en_stores if "zero" not in x[1]]
    zeros = [x for x in en_stores if "zero" in x[1]]
    readers = sum(1 for va, txt, row, ln in corpus_c
                  if "D_800AC494" in txt
                  and txt.startswith(("lh", "lhu", "lw")))
    print(f"  D_800AC494 (the play-enable): {len(ones)} nonzero stores / "
          f"{len(zeros)} zero stores / {readers} loads")
    for va, txt, owner in (ones + zeros)[:6]:
        print(f"      0x{va:08X} [{owner}] {txt}")
    facts += len(en_stores) + 1

    hdr("SECTION C2 - the helpers (g3_jp)")
    b028 = [(c[0], c[1]) for c in corpus_c if 0x8002B028 <= c[0] < 0x8002B048]
    b20c = [(c[0], c[1]) for c in corpus_c if 0x8002B20C <= c[0] < 0x8002B224]
    print(f"  func_8002B028 ({len(b028)} insns): [a0] = lhu D_800ABB9C; "
          "return v0 = 0x801387C4 (the 0x50-byte record-tail copy base)")
    print(f"  func_8002B20C ({len(b20c)} insns): [a0] = [[D_800ABB74]+8] "
          "(the live record struct's word at +8)")
    callers028 = [c[0] for c in corpus_c if c[1] == "jal func_8002B028"]
    callers20c = [c[0] for c in corpus_c if c[1] == "jal func_8002B20C"]
    print(f"  callers: func_8002B028 <- {[hex(v) for v in callers028]}; "
          f"func_8002B20C <- {[hex(v) for v in callers20c]}")
    facts += 2

    # ------------------------------------------------------ section D
    hdr("SECTION D - the stream loader (g3_jp row func_8002A2DC.s)")
    print("  func_8002AEF4 (the record consumer tail): bne s3, v0 -> "
          "func_8002AFB8 gate; pop [sp+0x10] = the stream cursor;")
    print("    a0 = lh [ptr] (the record length), v1 = lhu [ptr+2] -> "
          "D_800ABB9C; ptr += 4; a2 = ptr + a0 (the record end);")
    print("    copy 0x50 bytes from a2 - 0x50 ... a2 -> a3 = D_801387C4 "
          "(the aligned func_8002AF8C / unaligned func_8002AF38 lwl/lwr "
          "loops)")
    print("  => D_801387C4..+0x4F = the LAST 0x50 bytes of the current "
          "record; +0x10 halfword = the record's own arena word index "
          "(x2 = the move_counter stamp)")
    print("  func_8002AFB8 (the gate): a0 = [D_800ABB74]; lhu [a0+0x10] vs "
          "lw gp+0xB8, lhu [a0+0x12] vs lw gp+0xBC; equal -> func_8002AFF4")
    facts += 1
    # who calls the loader / the gate tail
    for tgt in ("func_8002AEF4", "func_8002AFB8", "func_8002AFF4"):
        callers = [c[0] for c in corpus_c if c[1] == f"jal {tgt}"]
        print(f"  {tgt}: {len(callers)} jal callers "
              + ([hex(v) for v in callers[:4]].__str__()
                 if callers else "(no jal in the corpus - fall-through "
                                 "chain / outside corpus)"))
        facts += 1

    # ------------------------------------------------------ section E
    hdr("SECTION E - the guard + consumer (the move_counter bound and the "
        "record read-out)")
    print("  func_80045D68 (the guard): v1 = lh [s0+6] = E06; s2 (the "
          "halved cursor) must == E06 (the slot check);")
    print("    a0 = lhu D_800AC16C; srl 1; slti v0, 0x14BF (= 5311 = the "
          "record-area word count) -> ok: func_80045DB8;")
    print("    overflow: printf(\"%s(%d):move_counter over the record area "
          "!\\n\", \"playrec.c\", 0xFF) -> func_80045EB8")
    print("  func_80045DB8 (the consumer): s0 = 0x80010E00 = THE MAILBOX "
          "BASE; resolver(s2, base) -> record;")
    print("    out[s1+0] = lhu [rec] (hw0); out[s1+2] = lhu [rec+2] (hw1);"
          " a0 = lhu D_800AC16C; jal func_800460D4 (the search machine);")
    print("    out[s1+4] = the probe result; v1 = lh [s0+4] = E04; "
          "E04 == 3 gate -> the countdown family (pass 132 sec 4)")
    print("  => the out struct = {record hw0, record hw1, free-run probe "
          "result}; the hw2 gate = E04 == 3")
    facts += 1
    # who enters the guard block
    guard_callers = [c[0] for c in corpus_c if c[1] == "jal func_80045D68"]
    branch_in = [(c[0], c[1]) for c in corpus_c
                 if "func_80045D68" in c[1]
                 and c[1].startswith(("b", "j"))]
    print(f"  guard entries: {len(guard_callers)} jal + "
          f"{[(hex(v), t) for v, t in branch_in[:4]]}")

    # ------------------------------------------------------ section F
    hdr("SECTION F - the record-area DIRECT-writer scan (named-form stores "
        "into [0x80010E0A, 0x80016106), all 8 modules)")
    lo, hi = RECORD_BAND
    for mod in MODS:
        corpus_m = load_corpus(mod)
        labels_m = load_labels(mod)
        idx = {c[1]: i for i, c in enumerate(corpus_m) if c[1] is not None}
        hits = []
        for i, (row, va, txt, ln) in enumerate(corpus_m):
            if va is None:
                continue
            m = NAMED_LUI_RE.match(txt)
            if not m:
                continue
            addr = int(m.group(2)[2:], 16)
            if not (lo <= addr < hi):
                continue
            for k in range(i, min(i + 3, len(corpus_m))):
                m2 = NAMED_ACC_RE.match(corpus_m[k][2])
                if m2 and m2.group(1) in ("sh", "sw", "sb"):
                    hits.append((corpus_m[k][1], corpus_m[k][2],
                                 gname_at(labels_m, corpus_m[k][0],
                                          corpus_m[k][3]), row))
                    break
        stores = [h for h in hits]
        print(f"  {mod:12s} {len(stores)} named-form store(s) into the "
              "record band")
        for va, txt, owner, row in stores[:8]:
            print(f"      0x{va:08X} [{owner}] {txt} ({row})")
        facts += len(stores) + 1

    # ------------------------------------------------------ section G
    hdr("SECTION G - the record-cache twins (the init_play_record zero-loop "
        "signature, all 8 modules)")
    # g3_jp ground truth: cache = D_80144814, 4 slots x 4 bytes, zeroed by
    # the two loops (lui %hi + addiu %lo + addu $at,$at,$v1 + sh $zero +
    # slti $v0,$v1,0x10).  The per-module twin = the cell zeroed by the
    # same shape inside the module's own init_play_record (the row owning
    # the init-error printf).
    for mod in MODS:
        corpus_m = load_corpus(mod)
        labels_m = load_labels(mod)
        a_init, _ = find_string_addr(mod, STR_INIT_ERR)
        init_name = "D_%08X" % a_init if a_init else None
        # find the row owning the init-error printf user
        prow = None
        for i, (row, va, txt, ln) in enumerate(corpus_m):
            if va is not None and init_name and f"%hi({init_name})" in txt:
                prow = row
                break
        if prow is None:
            print(f"  {mod:12s} init printf row not found; skip")
            continue
        row_corp = [(c[1], c[2], c[3]) for c in corpus_m
                    if c[1] is not None and c[0] == prow]
        cells = set()
        for i, (va, txt, ln) in enumerate(row_corp):
            m = NAMED_LUI_RE.match(txt)
            if not m:
                continue
            # zero-loop shape: lui %hi(D_x) ... addiu %lo ... addu at,at,v1
            # ... sh $zero ... slti v0, v1, 0x10 within 8 insns
            window = [t for _, t, _ in row_corp[i:i + 9]]
            joined = " | ".join(window)
            if ("addu $at, $at, $v1" in joined and "sh $zero" in joined
                    and "slti $v0, $v1, 0x10" in joined):
                cells.add(m.group(2))
        print(f"  {mod:12s} playrec row {prow}: zero-loop cache cell(s): "
              + (", ".join(sorted(cells)) if cells else "none found "
                 "(symbolic/other spelling)"))
        # the named refs to those cells across the whole module
        for cell in sorted(cells)[:2]:
            refs = [(c[1], c[2], gname_at(labels_m, c[0], c[3]))
                    for c in corpus_m
                    if c[1] is not None and cell in c[2]]
            print(f"      {cell}: {len(refs)} named refs:")
            for va, txt, owner in refs[:8]:
                print(f"          0x{va:08X} [{owner}] {txt}")
        facts += len(cells) + 1

    # ------------------------------------------------------ section H
    hdr("SECTION H - open hunts")
    corpus = load_corpus("g3_jp")
    corpus_c = [(c[1], c[2], c[0], c[3]) for c in corpus if c[1] is not None]
    j54 = [c[0] for c in corpus_c if c[1] == "jal func_80045F54"]
    w54 = [c for c in corpus
           if c[1] is None and c[2] == f".word 0x{0x80045F54:08X}"]
    print(f"  (c) func_80045F54 (the single-record writer): {len(j54)} jal "
          f"callers, {len(w54)} raw-word refs in g3_jp - the caller stays "
          "OUTSIDE the carved corpus (OPEN, runbook item)")
    # the freshener caller's caller
    j22 = [c[0] for c in corpus_c if c[1] == "jal func_80022B6C"]
    w22 = [c for c in corpus
           if c[1] is None and c[2] == f".word 0x{0x80022B6C:08X}"]
    print(f"  the freshener caller func_80022B6C: {len(j22)} jal callers, "
          f"{len(w22)} raw-word refs in g3_jp - the walk tick's dispatcher "
          "is OUTSIDE the carved corpus (OPEN, runbook item)")
    # (d) the search-machine cursor twins (open d): per module, the
    # playrec row's named cells with exactly 1 named load + 1 named store
    # (g3_jp ground truth: D_800ABC24 - load 0x80046124 in the search
    # machine head, store 0x80046180 in its exit tail).  Mailbox cells
    # (D_80010E0x) excluded.
    print("  (d) the search-machine cursor twins (open d):")
    for mod in MODS:
        corpus_m = load_corpus(mod)
        labels_m = load_labels(mod)
        # find the overflow string address in this module
        a_over, _ = find_string_addr(mod, STR_OVERFLOW)
        if a_over is None:
            print(f"      {mod:12s} overflow string not found; skip")
            continue
        over_name = "D_%08X" % a_over
        # the guard = the function containing the printf with this string
        row_hits = [(c[0], c[1]) for c in corpus_m
                    if c[1] is not None and f"%hi({over_name})" in c[2]]
        if not row_hits:
            print(f"      {mod:12s} no printf site found for {over_name}")
            continue
        prow = row_hits[0][0]
        row_corp = [(c[1], c[2], gname_at(labels_m, c[0], c[3]))
                    for c in corpus_m if c[1] is not None and c[0] == prow]
        stats = {}
        for va, txt, owner in row_corp:
            nm = NAMED_ACC_RE.match(txt)
            if nm:
                cell = nm.group(3)
                op = nm.group(1)
                s = stats.setdefault(cell, {"L": [], "S": []})
                s["S" if op in ("sh", "sw", "sb") else "L"].append(
                    (va, owner))
        cand = []
        for cell, s in stats.items():
            if cell.startswith("D_80010E") or cell == over_name:
                continue
            if len(s["L"]) == 1 and len(s["S"]) == 1:
                cand.append((cell, s))
        if cand:
            for cell, s in sorted(cand)[:4]:
                (lva, lown), = s["L"]
                (sva, sown), = s["S"]
                print(f"      {mod:12s} {cell}: load 0x{lva:08X} [{lown}] "
                      f"/ store 0x{sva:08X} [{sown}]")
        else:
            print(f"      {mod:12s} no 1L/1S cell in the playrec row "
                  "(spelling differs - check manually)")
        facts += 1

    # ------------------------------------------------------ section I
    hdr("SECTION I - the record-WRITE chain (closes pass 132 open (c): "
        "func_80045F54's caller)")
    corpus = load_corpus("g3_jp")
    corpus_c = [(c[1], c[2], c[0], c[3]) for c in corpus if c[1] is not None]
    f_ed4 = [(c[0], c[1], gname_at(labels, c[2], c[3]))
             for c in corpus_c if 0x80045ED4 <= c[0] < 0x80045F54]
    print(f"  func_80045ED4 ({len(f_ed4)} insns): gates lh D_800ABFC4 == 0 "
          "(the freshener caller checks the SAME cell == 1), E04 == 2, "
          "a1 == E06 (the slot); a0 = lhu D_800AC16C; counter/2 < 0x14BF "
          "(5311) -> jal func_80045F54; else printf overflow (line "
          "0x149 = 329)")
    ed4_callers = [c[0] for c in corpus_c if c[1] == "jal func_80045ED4"]
    ed4_words = [c for c in corpus
                 if c[1] is None and c[2] == f".word 0x{0x80045ED4:08X}"]
    print(f"  func_80045ED4 callers: {len(ed4_callers)} jal + "
          f"{len(ed4_words)} raw-word refs (the walk side reaches it "
          "outside the carved corpus - OPEN with the runbook)")
    print("  func_80045F54 (with s0 = func_80045ED4's a0 = the record "
          "pointer): pair write func_80046020(move_counter, lh[s0+0], "
          "lh[s0+2]) - the record's {hw0, hw1} land in the band word at "
          "move_counter/2; commit func_800461A8(lhu D_800AC16C, lh[s0+4])"
          " - flag = the record's hw2")
    print("  => THE PAYLOAD (open (e) narrows to a verified form): each "
          "streamed play record = {hw0, hw1, flag hw2, ...} + a tail "
          "carrying the record's own arena word index (+0x10 halfword of "
          "the 0x50-byte tail copy); the walk side stamps the pair into "
          "the band word at the record's index (the move_counter), the "
          "freshener echoes the current record across the 10-word run at "
          "the gate cursor, the consumer reads the record at the "
          "move-counter position + the probe result")
    print("  the second overflow printf user func_80045ED4 (line 0x149 = "
          "329) + the guard func_80045D68 (line 0xFF = 255): TWO bound "
          "checks over the same record area; func_8003E268's third check "
          "uses sltiu 0x1F06 (7942, different units - OPEN nuance)")
    facts += 2

    print()
    print("=" * 78)
    print(f"TOTAL census facts: {facts}")
    print("census complete (read-only, exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
