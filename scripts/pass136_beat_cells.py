#!/usr/bin/env python3
"""R1 pass 136 census - THE BEAT CELLS AND THE SECOND QUEUE.

Closes pass 135's Next (2) (the per-stage beat bodies: what the
KICHIKUN/HAMMERHEAD/DOLDOVA per-stage steps stage; the per-step
sub-gates D_800AC40C/D_800AC0B4/D_800AC59C) and Next (3) (the
machine head's other callee func_8002F1F4).

Sections:
  A. the machine gate: func_8002F1F4 = lw 0x108($gp) (g3_jp
     0x800ABAF0); the accessor family func_8002F1D8 (set 1) /
     func_8002F1E8 (clear) / func_8002F200 (get + walk); the caller
     arms; the machine head func_80040460's gate order
  B. the twin scene queues: func_80022D9C (buffer D_800CD1E4) vs
     func_80022DE0 (buffer D_800CD3E4); per-module twins + caller
     counts (both queues)
  C. the first-queue command protocol (g3_jp strings): the ten
     commands of the sequence.c layer + the "Invalid entry_mode
     %d (in sequence.c)" debug string
  D. the beat-cell twins per module: the stamp-8 shape, the BUNKI
     gate shape, the tickdown shape -> per-module cell names +
     writer/reader counts
  E. the descriptor records {code ptr, cell, cell} in every
     module's data rows (the g3_eu D_800837EC/D_8008380C shape)
  F. the walk-side actor census (g3_jp): the tickdown fragment
     func_800231D8, the expiry consumer func_80023BB8, the trio
     init func_8002451C/func_80024558, the reset clears, the beat
     starter func_80043290, the AC40C==4 arm func_80040C90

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


def load_corpus(target):
    """(glabel, va, text, lineno) instruction rows, skipping data rows."""
    out = []
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                m = INSN_RE.match(s)
                if m:
                    out.append((path.stem, int(m.group(1), 16),
                                re.sub(r"\s+", " ", m.group(2)).strip(),
                                ln))
                elif s.startswith("glabel "):
                    out.append((path.stem, None, s, ln))
    return out


def load_labels(target):
    out = {}
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            labs = []
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                if s.startswith("glabel ") or s.startswith("dlabel "):
                    labs.append((ln, s.split()[1]))
            out[path.stem.replace(".data", "")] = labs
    return out


def callers_of(corpus, labels, names):
    """{(target fn): [(enclosing glabel, va), ...]} via jal sites."""
    out = {}
    for row, va, txt, ln in corpus:
        m = re.match(r"jal (\S+)", txt)
        if m and m.group(1) in names:
            out.setdefault(m.group(1), []).append(
                (gname_at(labels, row, ln) or row, hex(va)))
    return out


def find_dispatchers(corpus, labels):
    """Per-module scene-dispatcher twins: functions whose body makes
    two jal strcat calls writing the SAME a0 buffer; return
    {(fn, buffer): None} plus caller counts."""
    disp = {}
    cur_fn = None
    cat_sites = []   # (fn, buf, va)
    pend = {}
    for row, va, txt, ln in corpus:
        gm = GLABEL_RE.match(txt)
        if gm:
            cur_fn = gm.group(1)
            pend = {}
            continue
        m = re.match(r"lui \$(a0|a1), %hi\((D_[0-9A-Fa-f]+)\)", txt)
        if m:
            pend[m.group(1)] = m.group(2)
            continue
        m = re.match(r"addiu \$(a0|a1), \$(?:a0|a1), %lo\((D_[0-9A-Fa-f]+)\)",
                     txt)
        if m and m.group(1) in pend:
            pend[m.group(1)] = m.group(2)
            continue
        if txt.startswith("jal strcat"):
            buf = pend.get("a0")
            cat_sites.append((cur_fn, buf, hex(va)))
    for fn, buf, va in cat_sites:
        pass
    # group per function: dispatchers = fns with >= 2 strcat sites
    from collections import defaultdict
    per = defaultdict(list)
    for fn, buf, va in cat_sites:
        if fn:
            per[fn].append(buf)
    for fn, bufs in per.items():
        real = [b for b in bufs if b]
        if len(real) >= 2 and len(set(real)) == 1:
            disp[(fn, real[0])] = len(real)
    return disp


def gname_at(labels, row, ln):
    best = None
    for lno, name in labels.get(row, []):
        if lno <= ln:
            best = name
        else:
            break
    return best


def load_strings(target):
    out = {}
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.data.s")):
            cur = None
            for line in path.read_text(encoding="utf-8").splitlines():
                s = line.strip()
                if s.startswith("dlabel "):
                    cur = s.split()[1]
                elif s.startswith("enddlabel "):
                    cur = None
                elif cur and ".asciz" in s:
                    m = re.search(r'\.asciz\s+"(.*)"', s)
                    if m and cur not in out:
                        out[cur] = m.group(1)
    return out


def load_words(target, table):
    """{addr-word values} inside the dlabel block of `table`."""
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.data.s")):
            txt = path.read_text(encoding="utf-8")
            if f"dlabel {table}" not in txt:
                continue
            vals = []
            inb = False
            for L in txt.splitlines():
                s = L.strip()
                if s.startswith("dlabel "):
                    inb = (s.split()[1] == table)
                    continue
                if s.startswith("enddlabel "):
                    if inb:
                        return vals
                    inb = False
                    continue
                if inb:
                    m = re.search(r"\.word\s+(\S+)", s)
                    if m:
                        vals.append(m.group(1))
            return vals
    return []


def data_word_lines(target):
    """[(dlabel, word, lineno, path)] for every .word in data rows."""
    out = []
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.data.s")):
            cur = None
            for ln, L in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = L.strip()
                if s.startswith("dlabel "):
                    cur = s.split()[1]
                elif s.startswith("enddlabel "):
                    cur = None
                m = re.search(r"\.word\s+(\S+)", s)
                if m:
                    out.append((cur, m.group(1), ln))
    return out


def hdr(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def find_fn_idx(corpus, fname):
    for i, (row, va, txt, ln) in enumerate(corpus):
        if txt == f"glabel {fname}":
            return i
    return None


def fn_body(corpus, fname):
    idx = find_fn_idx(corpus, fname)
    if idx is None:
        return None
    body = []
    for k in range(idx + 1, len(corpus)):
        if GLABEL_RE.match(corpus[k][2]):
            break
        body.append(corpus[k])
    return body


def body_fn_of(labels, row, ln):
    return gname_at(labels, row, ln)


def main():
    facts = 0

    # ------------------------------------------------------ section A
    hdr("SECTION A - the machine gate: func_8002F1F4 = lw 0x108($gp)"
        " (g3_jp 0x800ABAF0)")
    corpus = load_corpus("g3_jp")
    labels = load_labels("g3_jp")
    strings = load_strings("g3_jp")
    for fn in ("func_8002F1D8", "func_8002F1E8", "func_8002F1F4"):
        body = fn_body(corpus, fn)
        ops = [t.split(" */")[-1] for t in
               (b[2] for b in body)][:3]
        print(f"  {fn}: {ops}")
        facts += 1
    callers = callers_of(
        corpus, labels,
        {"func_8002F1D8", "func_8002F1E8", "func_8002F1F4",
         "func_8002F200"})
    for k, v in sorted(callers.items()):
        print(f"  {k}: {len(v)} jal site(s): {v[:8]}")
        facts += 1
    # the machine head's gate order (recomputed from the asm)
    body = fn_body(corpus, "func_80040460")
    gate = [t for _, _, t, _ in body if t.startswith(
        ("jal", "bnez", "beqz", "lhu", "lh", "sltiu", "bgtz"))]
    print(f"  func_80040460 gate insns: {gate}")
    facts += 1

    # ------------------------------------------------------ section B
    hdr("SECTION B - the twin scene queues: func_80022D9C (D_800CD1E4)"
        " vs func_80022DE0 (D_800CD3E4)")
    for fn in ("func_80022D9C", "func_80022DE0"):
        body = fn_body(corpus, fn)
        bufs = re.findall(r"%lo\((D_[0-9A-Fa-f]+)\)",
                          " ".join(t for _, _, t, _ in body))
        print(f"  {fn}: strcat buffer(s): "
              f"{sorted(set(bufs))}; body insns: {len(body)}")
        facts += 1
    for mod in MODS:
        c = load_corpus(mod)
        labs_m = load_labels(mod)
        disp = find_dispatchers(c, labs_m)
        print(f"  {mod}: dispatcher twins (fn -> buffer, strcat sites): "
              f"{{{', '.join(f'{fn}->{buf} x{n}' for (fn, buf), n in
                             sorted(disp.items())) or 'NONE'}}}")
        facts += 1

    # ------------------------------------------------------ section C
    hdr("SECTION C - the first-queue command protocol (g3_jp strings)")
    cmds = [("func_800429B8", "D_80021340"),
            ("func_80042A20", "D_80021350"),
            ("func_80042E10", "D_80021360"),
            ("func_80042F18", "D_80021384"),
            ("func_80043040", "D_80021390"),
            ("func_800430A4", "D_8002139C"),
            ("func_80043130", "D_800213A8"),
            ("func_8004323C", "D_800213B8"),
            ("func_80043290", "D_800213C8"),
            ("func_80043828", "D_80021400")]
    for fn, cell in cmds:
        print(f"  {fn}: {cell} = {strings.get(cell)!r}")
        facts += 1
    print(f"  D_800213D8 = {strings.get('D_800213D8')!r}"
          f"  (the layer's own name: sequence.c)")
    facts += 1

    # ------------------------------------------------------ section D
    hdr("SECTION D - the beat-cell twins per module (stamp-8 shape,"
        " BUNKI gate, tickdown)")
    beat = {}
    for mod in MODS:
        c = load_corpus(mod)
        labs_m = load_labels(mod)
        stamps = set()   # stamp-8 cell
        gates = set()    # lw-tested ==4 cell (AC40C class)
        polls = set()    # beqz-polled cell (AC0B4 class)
        downs = set()    # tickdown cell (AC59C class)
        down_actors = set()
        gate_actors = set()
        stamp_actors = set()

        def keep(cell):
            return cell.startswith("D_800") or cell.startswith("D_8008")

        for i, (row, va, t, ln) in enumerate(c):
            m = re.match(r"sh \$v0, %lo\((D_[0-9A-Fa-f]+)\)", t)
            if m:
                for k in range(max(0, i - 3), i):
                    if re.match(r"ori \$v0, \$zero, 0x8$", c[k][2]):
                        if keep(m.group(1)):
                            stamps.add(m.group(1))
                            stamp_actors.add(gname_at(labs_m, row, ln))
            m = re.match(r"lw \$v[0-9a-z]+, %lo\((D_[0-9A-Fa-f]+)\)", t)
            if m:
                for k in range(i + 1, min(len(c), i + 3)):
                    if re.match(r"ori \$v0, \$zero, 0x4$", c[k][2]):
                        if keep(m.group(1)):
                            gates.add(m.group(1))
                            gate_actors.add(gname_at(labs_m, row, ln))
            m = re.match(r"addiu \$v0, \$v1, -0x1$", t)
            if m:
                for k in range(i + 1, min(len(c), i + 3)):
                    mm = re.match(r"sh \$v0, %lo\((D_[0-9A-Fa-f]+)\)",
                                  c[k][2])
                    if mm and keep(mm.group(1)):
                        downs.add(mm.group(1))
                        down_actors.add(gname_at(labs_m, row, ln))
            m = re.match(r"lh \$v0, %lo\((D_[0-9A-Fa-f]+)\)", t)
            if m and i + 1 < len(c) and \
                    re.match(r"beqz \$v0", c[i + 1][2]):
                if keep(m.group(1)):
                    polls.add(m.group(1))
        beat[mod] = (stamps, gates, polls, downs)
        print(f"  {mod}:")
        print(f"    stamp-8 cells: {sorted(stamps)} (actors: "
              f"{sorted(a for a in stamp_actors if a)})")
        print(f"    lw==4 gate cells: {sorted(gates)} (actors: "
              f"{sorted(a for a in gate_actors if a)})")
        print(f"    tickdown cells: {sorted(downs)} (actors: "
              f"{sorted(a for a in down_actors if a)})")
        facts += 3

    # ------------------------------------------------------ section E
    hdr("SECTION E - data records driving the beat cells"
        " (2nd/3rd word == a beat cell of the module)")
    for mod in MODS:
        stamps, gates, polls, downs = beat[mod]
        cells = stamps | gates | polls | downs
        recs = []
        win = []
        for cur, w, ln in data_word_lines(mod):
            win.append((w, cur, ln))
            if len(win) > 3:
                win.pop(0)
            if len(win) == 3:
                ws = [x[0] for x in win]
                if any(x in cells for x in ws[1:]):
                    recs.append((win[0][1], win[0][2], ws))
                    win = []
        for d, ln, ws in recs[:12]:
            print(f"  {mod}:{ln} dlabel={d} words={ws}")
        print(f"  {mod}: {len(recs)} beat-cell record(s)")
        facts += 1

    # ------------------------------------------------------ section F
    hdr("SECTION F - the walk-side actor census (g3_jp)")
    for fn in ("func_800231D8", "func_80023BB8", "func_8002451C",
               "func_80024558", "func_80043290", "func_80040C90",
               "func_80040A88", "func_80040AD4", "func_80040B64",
               "func_80040BB0", "func_80040CE8", "func_80040D20"):
        body = fn_body(corpus, fn)
        n = len(body) if body else -1
        print(f"  {fn}: body insns = {n}")
        facts += 1
    # the writer/reader census for the JP beat cells
    for cell in ("D_800AC59C", "D_800AC0B4", "D_800AC40C"):
        wr = rd = 0
        for row, va, t, _ln in corpus:
            if f"%lo({cell})" in t:
                op = t.split()[0]
                if op in ("sh", "sw"):
                    wr += 1
                else:
                    rd += 1
        print(f"  {cell} (g3_jp): sh/sw writers={wr} readers={rd}")
        facts += 1

    print()
    print(f"PASS136 FACTS BANKED: {facts}")
    print("exit 0 (read-only census)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
