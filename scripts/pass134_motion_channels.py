#!/usr/bin/env python3
"""R1 pass 134 census - the MOTION-CHANNEL BLOCK (D_8016AC18..3E): the
orchestrator's per-tick channel updater func_8003E268, the quarter-sin
engine func_80030454 over table D_8008D660, the config-preset stamper
func_80030838 (D_800ABF9C/D_800ABFFC), the demo phase cell D_800ABFC4,
and the move-counter threshold family.  Pass 133's opens: the 0x1F06
bound's units, the func_8003E268 internals (t0*100/13), the D_800ABF1C
and D_800ABF9C consumers, and the D_800ABFC4 == 0 vs == 1 duality.

Decoded this pass (g3_jp ground truth, per-module twins located by
signature):

  * func_80030454(a0) = sin(a0): a0 = 16-bit angle, 0x10000 = 360 deg;
    quadrant = a0 & 0xC000 (4 arms), index = (a0 & 0x3FFE) >> 1 into
    the 8192-entry quarter-sin table D_8008D660 (1.15 fixed point,
    0x8000 = 1.0; val[1024] = 0x18F7 ~= sin(pi/16)*2^15).
  * func_8003E268 (the orchestrator func_80042A78's FIRST call, after
    the play-enable stamp): func_8002B028(&sp+0x10) stamps D_800ABB9C
    into the out halfword and returns the streamed-tail base
    D_801387C4; a2 = base + 0x10 = 0x801387D4 (the move-counter source
    cell pass 133 named).  Reads three words a2+8/0xC/0x10 (tail bytes
    +0x18/+0x1C/+0x20) into t0/t1/t2 and three halfwords a2+2/4/6
    (tail +0x12/+0x14/+0x16) into a1/a3/a2'.  Scales t0/t1/t2 by the
    preset: D_800ABF9C != 0 -> each * lh(D_800ABFFC) (preset 1:
    ABFFC = 3); D_800ABF9C == 0 -> scale ONLY if move_counter >= 0x1F06
    (7942), by *100/13 (the t*5, +v1<<2, *4, div 13 idiom chain spread
    over the six split units func_8003E268..8003E37C).  Stores the
    scaled words into the channels D_8016AC18/1C/20; deltas
    (new - old) -> the halfword cells D_8016AC38/3A/3C; the halfword
    trio with the handedness pattern (-a1, +a3, -a2) ->
    D_8016AC24/26/28; tail-calls func_8003E454.
  * func_8003E454: sin() of each of D_8016AC24/26/28 ->
    D_8016AC2C/30/34 (word stores of sign-extended 1.15 values); the
    |delta| < 0x100 gate over D_8016AC38/3A/3C (each abs()'d then
    sltiu 0x100), all-pass arms shift the deltas << 8 into the
    continuation func_8003E53C.
  * func_80030838(a0): the preset stamper - (a0 & 0xFFFF) == 0 ->
    D_800ABF9C = 0, D_800ABFFC = 1 and the arm-0 constant table
    (D_800AC22C.. = 50 + 45*k, D_800AC3A4 = 0xB32, D_800AC3AC =
    0x12A9, D_800ABE34 = 0x1EA); else D_800ABF9C = 1, D_800ABFFC = 3
    with the arm-1 table (55, 104, 154, ... D_800ABE34 = 0x1A4).
    ZERO references anywhere in the carved corpus - the dispatcher-gap
    class (pass 133's open (5) gains a member).
  * D_800ABFC4 = the demo PHASE cell: initial 0; writers stamp 1
    (func_80041B98/func_80041C08, each after a func_80022DE0 scene
    dispatch) or 2 (func_80041B88's counter >= 0x2704 = 9988 arm,
    func_800420A4's scene, func_800423C0's scene) or 0 (the resets
    func_80044738/func_800448FC; func_80044738 also zeroes the move
    counter and the play enable).  The duality resolves: the
    record-write gate func_80045ED4 requires phase == 0, the
    freshener arm func_80022B6C requires phase == 1 - a phase
    progression, not two modes racing.
  * the move-counter threshold family over D_800AC16C reads:
    0x1F06 = 7942 (the channel scaler gate), 0x2704 = 9988 (the
    phase-2 stamp arm), 0x2711 = 10001 (the func_80023384 reader), and
    the write-side 0x14BF = 5311 words (= counter/2, pass 133).

Sections print the per-module twins for every cell and function.  The
D_800ABF1C snapshot is PUBLISH-ONLY in every module (writer here, zero
readers) - pass 133's consumer question closes as a negative.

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

# g3_jp ground truth
TWIN_SIG_UPD = "sltiu $v0, $v0, 0x1f06"      # the 7942 bound
TWIN_SIG_PRESET = "ori $v0, $zero, 0x12a9"   # func_80030838 arm 0
TWIN_SIG_SIN = "andi $v0, $a0, 0xc000"       # hmm resolved per module below
SIN_TABLE_ADDR = 0x8008D660
CHANNELS = ["D_8016AC18", "D_8016AC1C", "D_8016AC20",
            "D_8016AC24", "D_8016AC26", "D_8016AC28",
            "D_8016AC2C", "D_8016AC30", "D_8016AC34",
            "D_8016AC38", "D_8016AC3A", "D_8016AC3C"]
AB_CELLS = ["D_800ABF1C", "D_800ABF9C", "D_800ABFFC", "D_800ABFC4"]
THRESHOLDS = {"0x1f06": 7942, "0x2704": 9988, "0x2711": 10001,
              "0x14bf": 5311}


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
                elif s.startswith("glabel "):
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


def main():
    facts = 0
    delta = {"g3_eu": 0x8E8, "g3org_jp": 0xDCB4, "g3org_eu": 0xE560,
             "mainmenu_jp": 0x2EC8, "mainmenu_eu": 0x37A4,
             "sces_00269": -0xDB878, "slps_00270": -0xDB520}

    # ------------------------------------------------------ section A
    hdr("SECTION A - the quarter-sin engine twin map (signature: the "
        "andi-0xC000 mask + the slti-0x4001 probe) + its table")
    sin_map = {}
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_labels(mod)
        cur = None
        fns = {}
        for row, va, txt, ln in corpus:
            gm = GLABEL_RE.match(txt)
            if gm:
                cur = gm.group(1)
                continue
            if cur is None or va is None:
                continue
            if re.search(r"andi \S+, \S+, 0xC000$", txt) or \
                    re.search(r"slti \S+, \S+, 0x4001$", txt):
                fns.setdefault(cur, []).append((va, txt))
        sin_f = None
        for fn, sites in fns.items():
            if (any("andi" in t for _, t in sites)
                    and any("slti" in t for _, t in sites)):
                sin_f = fn
                break
        if sin_f is None:
            print(f"  {mod:12s} sin twin NOT FOUND")
            continue
        # the table name: the lui %hi(D_) inside the sin body whose %lo
        # halfword loads feed the index (pick the lui pair that appears
        # with an addu index into lhu)
        tbl = None
        cur = None
        for row, va, txt, ln in corpus:
            gm = GLABEL_RE.match(txt)
            if gm:
                cur = gm.group(1)
                continue
            if cur == sin_f and va is not None:
                m = re.match(r"lui \S+, %hi\((D_[0-9A-Fa-f]+)\)", txt)
                if m and int(m.group(1)[2:], 16) > 0x80000000:
                    tbl = m.group(1)
                    break
        # census the table's dlabel block
        tvals = []
        taddr = None
        if tbl:
            for base in CORPUS_DIRS[mod]:
                for path in sorted(base.rglob("*.data.s")):
                    txt2 = path.read_text(encoding="utf-8")
                    if f"dlabel {tbl}" not in txt2:
                        continue
                    lines = txt2.splitlines()
                    inb = False
                    for L in lines:
                        s = L.strip()
                        if s.startswith("dlabel "):
                            inb = True
                            if taddr is None:
                                m0 = re.search(
                                    r"dlabel\s+(D_[0-9A-Fa-f]+)", s)
                            continue
                        if s.startswith("enddlabel "):
                            inb = False
                            break
                        if inb:
                            if taddr is None or isinstance(taddr, str):
                                m0 = re.search(
                                    r"/\*\s*[0-9A-Fa-f]+\s+"
                                    r"([0-9A-Fa-f]{8})", L)
                                if m0 and isinstance(taddr, str) is False:
                                    pass
                            for m3 in re.finditer(
                                    r"\.short 0x([0-9A-Fa-f]+)", L):
                                if not tvals:
                                    m0 = re.search(
                                        r"/\*\s*[0-9A-Fa-f]+\s+"
                                        r"([0-9A-Fa-f]{8})", L)
                                    if m0:
                                        taddr = int(m0.group(1), 16)
                                tvals.append(int(m3.group(1), 16))
                    if tvals:
                        break
                if tvals:
                    break
        callers = {}
        for row, va, txt, ln in corpus:
            if txt.startswith(f"jal {sin_f}"):
                callers[va] = gname_at(labels, row, ln)
        sin_map[mod] = sin_f
        line = (f"  {mod:12s} sin twin: {sin_f} table: {tbl} "
                f"callers: {len(callers)}")
        if tvals:
            line += (f" | table@{taddr:08X} entries={len(tvals)} "
                     f"first=({tvals[0]:#x},{tvals[1]:#x}) "
                     f"max={max(tvals):#x}@{tvals.index(max(tvals))} "
                     f"v@1024={tvals[1024]:#x}")
        print(line)
        facts += 1

    # ------------------------------------------------------ section B
    hdr("SECTION B - the channel updater twin map (signature: the "
        "0x1F06 bound) + its cell harvest")
    upd_map = {}
    cells_by_mod = {}
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_labels(mod)
        hits = []
        for i, (row, va, txt, ln) in enumerate(corpus):
            if re.search(r"sltiu \S+, \S+, 0x1[Ff]06", txt):
                hits.append((row, va, txt, ln, i))
        for row, va, txt, ln, i in hits:
            g = None
            for j in range(i, -1, -1):
                gm = GLABEL_RE.match(corpus[j][2])
                if gm:
                    g = gm.group(1)
                    break
            if g is None:
                continue
            upd_map[mod] = g
            # harvest the body's cells: from the glabel to the next glabel
            body = []
            for k in range(j + 1, len(corpus)):
                if GLABEL_RE.match(corpus[k][2]):
                    break
                body.append(corpus[k])
            cells = []
            for r2, v2, t2, l2 in body:
                m = re.search(r"%lo\((D_[0-9A-Fa-f]+)\)", t2)
                if m and m.group(1) not in cells:
                    cells.append(m.group(1))
            cells_by_mod[mod] = cells
            print(f"  {mod:12s} updater twin: {g} @ {body[0][1]:08X} "
                  f"(row {row}); body cells: {cells[:14]}")
            facts += 2
        if not hits:
            print(f"  {mod:12s} updater twin NOT FOUND (bound constant "
                  f"different in this revision?)")

    # ------------------------------------------------------ section C
    hdr("SECTION C - the channel-block cell reference census "
        "(per module: the updater-twin cells + the g3_jp names by "
        "band-specific deltas)")
    ab_delta = {"g3_eu": 0x850, "g3org_jp": 0xCF34, "g3org_eu": 0xD748,
                "mainmenu_eu": 0x1E944}
    for mod in MODS:
        corpus = load_corpus(mod)
        base_cells = ["D_8016AC18", "D_8016AC1C", "D_8016AC20",
                      "D_8016AC24", "D_8016AC26", "D_8016AC28",
                      "D_8016AC2C", "D_8016AC30", "D_8016AC34",
                      "D_8016AC38", "D_8016AC3A", "D_8016AC3C",
                      "D_800ABF1C", "D_800ABF9C", "D_800ABFFC",
                      "D_800ABFC4"]
        names = set()
        d8014 = delta.get(mod, 0)
        dab = ab_delta.get(mod)
        for c in base_cells:
            a = int(c[2:], 16)
            if a >= 0x80100000:
                if d8014:
                    names.add(f"D_{('%08X' % ((a + d8014) & 0xFFFFFFFF))}")
            else:
                if dab:
                    names.add(f"D_{('%08X' % ((a + dab) & 0xFFFFFFFF))}")
            if mod == "g3_jp":
                names.add(c)
        found = {}
        for row, va, txt, ln in corpus:
            for c in names:
                if f"%lo({c})" in txt:
                    found[c] = found.get(c, 0) + 1
        show = sorted(found.items(), key=lambda kv: -kv[1])[:18]
        print(f"  {mod:12s} " +
              " ".join(f"{c[2:]}:{n}" for c, n in show))
        facts += 1

    # ------------------------------------------------------ section D
    hdr("SECTION D - the preset stamper twin map (signature: ori 0x12A9)"
        " + zero-ref check")
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_labels(mod)
        hits = []
        for i, (row, va, txt, ln) in enumerate(corpus):
            if re.search(r"ori \S+, \S+, 0x12[Aa]9", txt):
                hits.append((row, va, ln, i))
        for row, va, ln, i in hits:
            g = None
            for j in range(i, -1, -1):
                gm = GLABEL_RE.match(corpus[j][2])
                if gm:
                    g = gm.group(1)
                    break
            refs = [t for r, v, t, l in corpus
                    if t.startswith(f"jal {g}")]
            jrefs = [t for r, v, t, l in corpus
                     if re.match(r"j ", t) and g in t]
            # harvest the two arms' constants
            body = []
            for k in range(j + 1, len(corpus)):
                if GLABEL_RE.match(corpus[k][2]):
                    break
                body.append(corpus[k])
            consts = []
            for r2, v2, t2, l2 in body[:140]:
                m = re.match(r"ori \$(\w+), \$zero, (0x[0-9A-Fa-f]+)", t2)
                if m:
                    consts.append(int(m.group(2), 16))
            print(f"  {mod:12s} preset stamper: {g} @ {va:08X} "
                  f"(row {row}) jal-callers={len(refs)} j-refs={len(jrefs)}")
            print(f"               arm constants (first 12): "
                  f"{[hex(c) for c in consts[:12]]}")
            facts += 2
        if not hits:
            print(f"  {mod:12s} preset stamper NOT FOUND by the 0x12A9 "
                  f"signature")

    # ------------------------------------------------------ section E
    hdr("SECTION E - the demo phase cell: writer/read census (g3_jp) + "
        "the move-counter threshold family (all modules)")
    corpus = load_corpus("g3_jp")
    labels = load_labels("g3_jp")
    wr = {}
    rd = {}
    for row, va, txt, ln in corpus:
        if "%lo(D_800ABFC4)" in txt:
            fn = gname_at(labels, row, ln)
            op = txt.split()[0]
            val = ""
            if op == "sh":
                m = re.match(r"sh \$(\w+)", txt)
                val = "$" + m.group(1) if m else "?"
            (wr if op == "sh" else rd).setdefault(fn, []).append(
                (hex(va), op, val))
    print("  writers:")
    for fn, sites in sorted(wr.items()):
        print(f"    {fn}: {sites}")
    print(f"  readers: {len(rd)} functions, "
          f"{sum(len(v) for v in rd.values())} sites")
    for fn, sites in sorted(rd.items()):
        print(f"    {fn}: {sites}")
    facts += len(wr) + len(rd)
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_labels(mod)
        ths = {}
        cur = None
        pend = None
        for row, va, txt, ln in corpus:
            gm = GLABEL_RE.match(txt)
            if gm:
                cur = gm.group(1)
                pend = None
                continue
            if va is None:
                continue
            if "lhu" in txt and "%lo(D_800AC16C)" in txt:
                pend = cur
            elif pend and "sltiu" in txt:
                m = re.search(r"sltiu \S+, \S+, (0x[0-9A-Fa-f]+)", txt)
                if m:
                    k = int(m.group(1), 16)
                    ths.setdefault(k, (cur, hex(va)))
                pend = None
            elif pend and not (txt.startswith("nop")):
                pass
        print(f"  {mod:12s} sltiu-after-counter thresholds: "
              f"{ {hex(k): v for k, v in sorted(ths.items())} }")
        facts += 1

    # ------------------------------------------------------ section F
    hdr("SECTION F - the snapshot cell: publish-only check (all modules)"
        " + the preset selector's reader breadth")
    for mod in MODS:
        corpus = load_corpus(mod)
        labels = load_labels(mod)
        dab = ab_delta.get(mod)
        snap = "D_800ABF1C"
        sel = "D_800ABF9C"
        if dab:
            snap = f"D_{('%08X' % ((0x800ABF1C + dab) & 0xFFFFFFFF))}"
            sel = f"D_{('%08X' % ((0x800ABF9C + dab) & 0xFFFFFFFF))}"
        if mod == "g3_jp":
            snap, sel = "D_800ABF1C", "D_800ABF9C"
        w = r = ws = rs = 0
        for row, va, txt, ln in corpus:
            if f"%lo({snap})" in txt:
                if txt.split()[0] == "sh":
                    ws += 1
                else:
                    rs += 1
            if f"%lo({sel})" in txt:
                if txt.split()[0] == "sh":
                    w += 1
                else:
                    r += 1
        print(f"  {mod:12s} snapshot {snap}: writers={ws} readers={rs}"
              f"{'  PUBLISH-ONLY' if ws and not rs else ''}"
              f" | selector {sel}: writers={w} readers={r}")
        facts += 1
    corpus = load_corpus("g3_jp")
    labels = load_labels("g3_jp")
    fns = set()
    for row, va, txt, ln in corpus:
        if "%lo(D_800ABF9C)" in txt:
            fns.add(gname_at(labels, row, ln))
    print(f"  g3_jp D_800ABF9C reader functions: {len(fns)}")
    facts += 1

    # ------------------------------------------------------ section G
    hdr("SECTION G - the tail field map of the streamed record "
        "(g3_jp ground truth, offsets from the tail base D_801387C4)")
    rows = [
        ("+0x00 (out halfword)", "D_800ABB9C (stamped by func_8002B028)"),
        ("+0x10", "the move-counter source halfword "
                  "(D_800AC16C = 2 x this; pass 133)"),
        ("+0x12/+0x14/+0x16", "the ANGLE trio (lhu) -> (-,+,-) -> "
                              "D_8016AC24/26/28 -> sin -> D_8016AC2C/30/34"),
        ("+0x18/+0x1C/+0x20", "the CHANNEL words (lw) -> preset-scaled -> "
                              "D_8016AC18/1C/20; deltas -> D_8016AC38/3A/3C"),
    ]
    for a, b in rows:
        print(f"  {a:22s} {b}")
        facts += 1

    print()
    print(f"PASS134 FACTS BANKED: {facts}")
    print("exit 0 (read-only census)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
