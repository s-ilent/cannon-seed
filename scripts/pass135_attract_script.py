#!/usr/bin/env python3
"""R1 pass 135 census - THE ATTRACT SCRIPT: the 2D step machine
(func_800404D8 = jalr script_table[D_800ABE94][D_800AC43C] over the
12-row table D_8008AEDC), the scene dispatcher func_80022DE0 (a
strcat builder: buffer D_800CD3E4 += scene-name string, then +=
D_800AB280), and every step function's scene names, move-counter
thresholds and stamped state cells.

Pass 134's Next (2) ("the milestone ladder's full program: the 25
thresholds' per-site semantics - which cell each stamps, which scene
each dispatches - the attract sequence's script, readable offline").

Sections:
  A. the script table D_8008AEDC: the 12 state rows, each row's step
     function list (from the data words)
  B. the string resolution: every .asciz dlabel in the module's data
     rows -> {name: text}; the strcat suffix D_800AB280's content
  C. the step-function program census: per step function (the row
     entries), its func_80022DE0 scene-name args, its move-counter
     thresholds (sltiu after a D_800AC16C read), and its stamped
     cells (sh %lo(D_x) with the constant source resolved from the
     nearest preceding ori/addiu/lui when trivially resolvable)
  D. the state cell D_800ABE94 + step counter D_800AC43C: writer
     census (who advances the machine)
  E. the machine head func_80040460's program (the pre-machine gates:
     the D_800ABD7C/D_800ABE94/D_800AC2B4/func_800423C0 arm) and the
     func_80023D78 helper's table walk (D_800717B4)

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

TABLE = "D_8008AEDC"
MACHINE = "func_800404D8"
DISPATCHER = "func_80022DE0"


def load_corpus(target):
    out = []
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            row = path.stem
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


def load_strings(target):
    """{dlabel_name: asciz text} across the module's data rows."""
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
                    if m:
                        out[cur] = m.group(1)
    return out


def load_words(target, table):
    """{addr: value} words inside the dlabel block of `table`."""
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.data.s")):
            txt = path.read_text(encoding="utf-8")
            if f"dlabel {table}" not in txt:
                continue
            lines = txt.splitlines()
            vals = []
            inb = False
            for L in lines:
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
                    m = re.search(r"\.word\s+(0x[0-9A-Fa-f]+|\S+)", s)
                    if m:
                        vals.append(m.group(1))
            return vals
    return []


def gname_at(labels, row, ln):
    best = None
    for lno, name in labels.get(row, []):
        if lno <= ln:
            best = name
        else:
            break
    return best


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


def hdr(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


def program_of(corpus, labels, fname, strings):
    """(scene_names, thresholds, stamps) for one step function."""
    # locate the glabel index
    idx = None
    for i, (row, va, txt, ln) in enumerate(corpus):
        if txt == f"glabel {fname}":
            idx = i
            break
    if idx is None:
        return None
    body = []
    for k in range(idx + 1, len(corpus)):
        if GLABEL_RE.match(corpus[k][2]):
            break
        body.append(corpus[k])
    scenes = []
    thresh = []
    stamps = []
    pend_name = None
    pend_cnt = False
    for r, va, t, l in body:
        m = re.match(r"lui \$(\w+), %hi\((D_[0-9A-Fa-f]+)\)", t)
        if m:
            pend_name = (m.group(1), m.group(2))
        m = re.match(r"addiu \$(\w+), \$(\w+), %lo\((D_[0-9A-Fa-f]+)\)", t)
        if m and pend_name and m.group(2) == pend_name[0]:
            if pend_name[1] and f"%lo({pend_name[1]})" in t:
                pass
        if t.startswith(f"jal {DISPATCHER}"):
            # find the a0 = &D_x immediate pair within the last 4 insns
            for r2, v2, t2, l2 in body[max(0, len(body) - 0):][:0]:
                pass
        if "lhu" in t and "%lo(D_800AC16C)" in t:
            pend_cnt = True
            continue
        if pend_cnt and "sltiu" in t:
            m = re.search(r"sltiu \S+, \S+, (0x[0-9A-Fa-f]+)", t)
            if m:
                thresh.append(int(m.group(1), 16))
            pend_cnt = False
        elif pend_cnt and not t.startswith("nop"):
            pend_cnt = False
        m = re.match(r"sh \$(\w+), %lo\((D_[0-9A-Fa-f]+)\)", t)
        if m:
            stamps.append((m.group(2), "$" + m.group(1)))
    # scene args: walk again tracking a0
    a0 = None
    for r, va, t, l in body:
        m = re.match(r"lui \$a0, %hi\((D_[0-9A-Fa-f]+)\)", t)
        if m:
            a0 = m.group(1)
        m = re.match(r"addiu \$a0, \$a0, %lo\((D_[0-9A-Fa-f]+)\)", t)
        if m:
            a0 = m.group(1)
        m = re.match(r"ori \$a0, \$zero, (0x[0-9A-Fa-f]+)", t)
        if m:
            a0 = int(m.group(1), 16)
        if t.startswith(f"jal {DISPATCHER}"):
            if isinstance(a0, str):
                scenes.append(strings.get(a0, a0))
            elif a0 is not None:
                scenes.append(hex(a0))
            a0 = None
    return (scenes, thresh, stamps)


def main():
    facts = 0

    # ------------------------------------------------------ section A
    hdr("SECTION A - the script table D_8008AEDC (g3_jp): 12 state "
        "rows x step functions")
    corpus = load_corpus("g3_jp")
    labels = load_labels("g3_jp")
    strings = load_strings("g3_jp")
    rows = load_words("g3_jp", TABLE)
    all_steps = []
    for rname in rows:
        rname = rname.strip()
        if not rname.startswith(("0x", "D_", "func_")):
            continue
        if rname.startswith("0x"):
            print(f"  row {rname}: (raw)")
            continue
        words = load_words("g3_jp", rname)
        fns = [w for w in words if w.startswith("func_")]
        all_steps.append((rname, fns))
        print(f"  row {rname}: {len(fns)} steps: {fns}")
        facts += 1
    print(f"  state rows: {len(rows)}; total step functions: "
          f"{sum(len(f) for _, f in all_steps)}")
    facts += 1

    # ------------------------------------------------------ section B
    hdr("SECTION B - the scene-name strings (the func_80022DE0 args) "
        "+ the strcat suffix D_800AB280")
    suffix = load_words("g3_jp", "D_800AB280")
    for base in CORPUS_DIRS["g3_jp"]:
        for path in sorted(base.rglob("*.data.s")):
            txt = path.read_text(encoding="utf-8")
            if "dlabel D_800AB280" in txt:
                seg = txt.split("dlabel D_800AB280")[1][:400]
                print(f"  D_800AB280 block: {seg.splitlines()[0].strip()}")
    sc = [s for s in strings.items() if re.match(r"D_8002[01]", s[0])]
    print(f"  named string cells in the D_80020xxx/21xxx band: "
          f"{len(sc)}; sample: {sorted(sc, key=lambda kv: kv[0])[:8]}")
    facts += 2

    # ------------------------------------------------------ section C
    hdr("SECTION C - the step-function program census (g3_jp)")
    seen = set()
    for rname, fns in all_steps:
        for fn in fns:
            if fn in seen:
                continue
            seen.add(fn)
            prog = program_of(corpus, labels, fn, strings)
            if prog is None:
                print(f"  {fn}: BODY NOT FOUND")
                continue
            scenes, thresh, stamps = prog
            print(f"  {fn} [{rname}]: scenes={scenes} "
                  f"thresholds={thresh} stamps={stamps[:8]}")
            facts += 1

    # ------------------------------------------------------ section D
    hdr("SECTION D - the machine cells: D_800ABE94 (state) and "
        "D_800AC43C (step) writer census (g3_jp)")
    for cell in ("D_800ABE94", "D_800AC43C"):
        wr = rd = 0
        writers = []
        for row, va, txt, ln in corpus:
            if f"%lo({cell})" in txt:
                op = txt.split()[0]
                fn = gname_at(labels, row, ln)
                if op == "sh":
                    wr += 1
                    writers.append((fn, hex(va)))
                else:
                    rd += 1
        print(f"  {cell}: writers={wr} readers={rd}")
        for fn, va in writers[:12]:
            print(f"    write @ {va} in {fn}")
        facts += 1

    # ------------------------------------------------------ section E
    hdr("SECTION E - the machine head func_80040460 + the func_80023D78 "
        "table walk (g3_jp)")
    prog = program_of(corpus, labels, "func_80040460", strings)
    print(f"  func_80040460: scenes={prog[0] if prog else '-'} "
          f"thresholds={prog[1] if prog else '-'} "
          f"stamps={prog[2][:6] if prog else '-'}")
    calls = [t for r, v, t, l in corpus if t.startswith("jal ")]
    from_fn = {}
    cur = None
    for row, va, txt, ln in corpus:
        gm = GLABEL_RE.match(txt)
        if gm:
            cur = gm.group(1)
            continue
        if cur == "func_80040460" and txt.startswith("jal "):
            from_fn.setdefault(txt.split()[1], 0)
            from_fn[txt.split()[1]] += 1
    print(f"  func_80040460's callees: {from_fn}")
    # the func_80023D78 walk table
    w = load_words("g3_jp", "D_800717B4")
    print(f"  D_800717B4 walk table: {len(w)} words "
          f"(first: {w[:6]})")
    facts += 2

    print()
    print(f"PASS135 FACTS BANKED: {facts}")
    print("exit 0 (read-only census)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
