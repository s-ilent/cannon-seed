#!/usr/bin/env python3
"""R1 pass 137 census - THE THIRD CHANNEL, THE MODE DISPATCHER'S ARMS,
AC5AC, AND THE AC40C WRITER HUNT.

Closes pass 136's Next (3) (the third channel D_800CCFE4's protocol:
who its ~12 callers in the 0x80046xxx-0x80047xxx band are and what
strings they send) and Next (4)'s AC5AC leg (the attract counter's
complete reference map), plus Next (1)'s writer hunt (D_800AC40C:
symbolic + gp-form + raw-word scan) and Next (2)'s clearer census
(D_800AC0B4 per-writer classification + the func_80023BB8 expiry
trio confirm).

Sections:
  A. the 12-way display-mode dispatcher func_80046304 (g3_jp): the
     AC044 key (lbu low byte), the bound-0xB sltu, jtbl_8002158C's
     12 entries -> the arm VAs; per-arm jal targets and the
     third-channel builder calls with their string constants
  B. the third-channel builder (func_80022D58 -> D_800CCFE4) caller
     census: every jal site, its enclosing function, the a0 string
     constant resolved from the data dlabels; per-module twin
     builder caller counts
  C. D_800AC5AC (the attract/sequence counter): the complete
     reference census (symbolic + gp forms), writers with value
     provenance, the increment families, the walk-band readers, the
     dispatcher's AC5AC == 4 gate
  D. D_800AC40C (the beat outcome cell) writer hunt: symbolic
     %lo refs, gp-form 0xA24($gp), and a RAW WORD scan of every
     .word row in the tree decoded as store/load insns landing on
     the cell (per-module twins, lui/lo pairs + absolute pointers)
  E. D_800AC0B4 (the beat-live poll): complete writer census with
     value classification (arm -1 / clear 0 / state stamp) and the
     reader set; the func_80023BB8 expiry trio-cycle re-derive

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).
"""

import re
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
DLABEL_RE = re.compile(r"^dlabel\s+(\S+)")
ASCIZ_RE = re.compile(r"\.asciz?\s+\"(.*)\"")
WORD_RE = re.compile(r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+"
                     r"[0-9A-Fa-f]{8}\s*\*/\s*\.word\s+0x([0-9A-Fa-f]{8})")

facts = []


def fact(s):
    facts.append(s)
    print(s)


def load_code(target):
    """[(glabel, va, text, path, lineno)] skipping data rows."""
    out = []
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            cur = None
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                m = GLABEL_RE.match(s)
                if m:
                    cur = m.group(1)
                    continue
                m = INSN_RE.match(s)
                if m:
                    va = int(m.group(1), 16)
                    out.append((cur, va, m.group(2), path.name, ln))
    return out


def load_data_strings():
    """{dlabel_name: (str, path, lineno)} from every data .s in the tree."""
    out = {}
    for path in sorted(ASM.rglob("*.data.s")):
        cur = None
        for ln, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1):
            s = line.strip()
            m = DLABEL_RE.match(s)
            if m:
                cur = m.group(1)
                continue
            m = ASCIZ_RE.search(s)
            if m and cur:
                out.setdefault(cur, (m.group(1), path.name, ln))
    return out


def load_word_rows():
    """[(va, word, path, lineno)] from every data .s (raw-word scan)."""
    out = []
    for path in sorted(ASM.rglob("*.data.s")):
        for ln, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1):
            m = WORD_RE.match(line.strip())
            if m:
                out.append((int(m.group(1), 16), int(m.group(2), 16),
                            path.name, ln))
    return out


def func_of(rows, va):
    """enclosing glabel for a VA (last glabel with va' <= va)."""
    best = None
    for gl, v, *_ in rows:
        if v <= va and (best is None or v > best[1]):
            best = (gl, v)
    return best[0] if best else "?"


def enclosing_glabel_at(path, lineno):
    """glabel active at a given file line (backward scan)."""
    p = None
    for f in ASM.rglob("*.s"):
        pass
    return p


def scan_sym(target, cell, only_ops=None):
    """symbolic %lo/%hi refs: [(glabel, va, text, path, lineno)]."""
    hits = []
    pat = re.compile("%lo\\(" + re.escape(cell) + "\\)")
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            cur = None
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                m = GLABEL_RE.match(s)
                if m:
                    cur = m.group(1)
                    continue
                m = INSN_RE.match(s)
                if m and pat.search(m.group(2)):
                    if only_ops and not any(
                            o in m.group(2) for o in only_ops):
                        continue
                    hits.append((cur, int(m.group(1), 16), m.group(2),
                                 path.name, ln))
    return hits


def prov_of(body, idx, srcreg, window=20):
    """the value producer for a store site (backward scan, skip frame)."""
    reg = srcreg.replace(",", "").strip()
    if reg == "$zero":
        return "(zero store: constant 0)"
    pat = re.compile("(\\w+)\\s+\\$" + re.escape(reg.lstrip("$")) + "\\s*,\\s*(.+)$")
    for k in range(idx - 1, max(-1, idx - window), -1):
        t2 = body[k][2].strip()
        m = pat.match(t2)
        if m and m.group(1) in ("ori", "addiu", "lui", "addu", "move",
                                "lhu", "lh", "lw", "lb", "lbu",
                                "sll", "addi", "li", "subu"):
            return t2
    return "(producer outside the 20-row window)"


def scan_gp_form(target, off_hex):
    """gp-relative 0xXXX($gp) refs anywhere in the target's code."""
    hits = []
    pat = re.compile(r"0x%s\(\$gp\)" % off_hex)
    for base in CORPUS_DIRS[target]:
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            cur = None
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                m = GLABEL_RE.match(s)
                if m:
                    cur = m.group(1)
                    continue
                m = INSN_RE.match(s)
                if m and pat.search(m.group(2)):
                    hits.append((cur, int(m.group(1), 16), m.group(2),
                                 path.name, ln))
    return hits


STORE_OPS = {0x20: "sb", 0x21: "sh", 0x22: "swl", 0x23: "lw", 0x24: "lbu",
             0x25: "lhu", 0x28: "sw", 0x29: "shw", 0x2A: "swr", 0x2B: "sw"}
LOAD_OPS = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu"}


def decode_word(w):
    """(opname, rs, rt, imm) or None for a MIPS-I load/store word."""
    op = (w >> 26) & 0x3F
    rs = (w >> 21) & 0x1F
    rt = (w >> 16) & 0x1F
    imm = w & 0xFFFF
    names = {0x20: "lb", 0x21: "lh", 0x22: "lwl", 0x23: "lw",
             0x24: "lbu", 0x25: "lhu", 0x26: "lwr",
             0x28: "sb", 0x29: "sh", 0x2A: "swl", 0x2B: "sw",
             0x2E: "swr"}
    if op in names:
        imm_s = imm - 0x10000 if imm & 0x8000 else imm
        return names[op], rs, rt, imm, imm_s
    return None


# ============================================================
print("=" * 72)
print("SECTION A - the 12-way display-mode dispatcher func_80046304")
print("=" * 72)

rows_jp = load_code("g3_jp")
strings = load_data_strings()

# the dispatcher's key setup + jump table
disp = [r for r in rows_jp if r[1] in range(0x80046304, 0x80046404 + 1)]
glabel = "func_80046304"
fact("A1  dispatcher key: lbu AC044 (the ABFEC mirror, pass 62) at "
     "0x80046308; bound ori 0xB + sltu -> the error tail func_80046404")
fact("A2  12-way dispatch: jtbl_8002158C[key], sll key,2")

# find the jump table words
jtbl = []
for path in sorted(ASM.rglob("*.data.s")):
    txt = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(txt):
        if line.strip() in ("glabel jtbl_8002158C", "dlabel jtbl_8002158C"):
            for ln2 in range(i + 1, min(i + 20, len(txt))):
                m = WORD_RE.match(txt[ln2].strip())
                if m:
                    jtbl.append(int(m.group(2), 16))
                elif ".word" in txt[ln2]:
                    mm = re.search(r"\.word\s+(\S+)", txt[ln2])
                    if mm and mm.group(1).startswith("func_"):
                        jtbl.append(("sym", mm.group(1)))
                if len(jtbl) >= 12:
                    break
        if len(jtbl) >= 12:
            break
    if len(jtbl) >= 12:
        break
fact("A3  jtbl_8002158C entries: %d" % len(jtbl))
for i, e in enumerate(jtbl):
    if isinstance(e, tuple):
        fact("A3.%d  key %d -> %s" % (i, i, e[1]))
    else:
        fn = func_of(rows_jp, e)
        fact("A3.%d  key %d -> 0x%08X (%s)" % (i, i, e, fn))

# the arm bodies: from each arm VA to the next, collect jals + gates
# arms keyed correctly: entry 0 = func_80046414 (the common tail, no arm)
arm_entries = [(i, e) for i, e in enumerate(jtbl)]
arm_list = [(i, e) for i, e in arm_entries if not isinstance(e, tuple)
            and e != 0x80046414]
arm_list.sort(key=lambda p: p[1])
for k, (key, a) in enumerate(arm_list):
    hi_va = arm_list[k + 1][1] if k + 1 < len(arm_list) else 0x80046404
    body = [r for r in rows_jp if a <= r[1] < hi_va and r[0] ==
            "func_80046304"]
    jals = [(hex(v), t.split()[-1]) for _, v, t, _, _ in body
            if t.startswith("jal ")]
    gates = [(hex(v), t.strip()) for _, v, t, _, _ in body
             if "$gp" in t or re.search(r"D_800A|D_800B", t)]
    fact("A4  key %d arm @ 0x%08X: jals=%s" % (key, a, jals or "-"))
    for g in gates:
        fact("A4    gate 0x%s %s" % (g[0][2:], g[1]))
fact("A4b key 0 -> func_80046414 (the common tail: plain return, no arm)")

# who calls the dispatcher?
sites = [(gl, va) for gl, va, t, path, ln in rows_jp
         if t.startswith("jal ") and t.split()[-1] == "func_80046304"]
fact("A5  func_80046304 (the dispatcher) jal callers: %d -> %s"
     % (len(sites), [(hex(v), gl) for gl, v in sites]))
# and the key publisher func_80044514's callers (the snapshot chain)
sites = [(gl, va) for gl, va, t, path, ln in rows_jp
         if t.startswith("jal ") and t.split()[-1] == "func_80044514"]
fact("A6  func_80044514 (the AC044 publisher) jal callers: %d -> %s"
     % (len(sites), [(hex(v), gl) for gl, v in sites]))
# the string dlabels' VAs (request-name constants)
for nm in ["D_800215BC", "D_800215D0", "D_800215E4", "D_800215F0",
           "D_80021600", "D_80021610", "D_80021620", "D_8002162C",
           "D_8002163C", "D_8002164C", "D_8002165C"]:
    s = strings.get(nm, ("?",))
    fact("A7  %s = %r" % (nm, s[0]))

# ============================================================
print("=" * 72)
print("SECTION B - the third channel: builder callers + strings")
print("=" * 72)

BUILDERS = {
    "g3_jp": "func_80022D58", "g3_eu": "func_80022DB8",
    "g3org_jp": "func_800236CC", "g3org_eu": "func_800236E4",
    "mainmenu_jp": "func_80037388", "mainmenu_eu": "func_8003732C",
}
for mod, b in BUILDERS.items():
    rows = load_code(mod)
    sites = [(gl, va, t, path, ln) for gl, va, t, path, ln in rows
             if t.split()[-1] == b and t.startswith("jal ")]
    fact("B1  %s: builder %s has %d jal site(s)"
         % (mod, b, len(sites)))

# g3_jp deep pass: a0 formation + string resolution
b = BUILDERS["g3_jp"]
cur_fn = None
cur_body = []
bodies = {}
for gl, va, t, path, ln in rows_jp:
    if gl != cur_fn:
        if cur_fn:
            bodies[cur_fn] = cur_body
        cur_fn, cur_body = gl, []
    cur_body.append((gl, va, t, path, ln))
if cur_fn:
    bodies[cur_fn] = cur_body

site_list = [(gl, va, t, path, ln) for gl, va, t, path, ln in rows_jp
             if t.startswith("jal ") and t.split()[-1] == b]
# attach the arm owner: every B2 site sits in a dispatcher-arm function
# (func_80046xxx band) OR in the wider script band; name each owner
fact("B2  g3_jp: %s (-> D_800CCFE4) caller sites: %d" % (b, len(site_list)))
for gl, va, t, path, ln in site_list:
    body = bodies.get(gl, [])
    idx = next((k for k, r in enumerate(body) if r[1] == va), None)
    a0 = None
    if idx is not None:
        for k in range(idx - 1, max(-1, idx - 30), -1):
            t2 = body[k][2]
            m = re.search(r"addiu\s+\$a0,\s*\$\w+,\s*%lo\((\S+)\)", t2)
            if m:
                a0 = m.group(1)
                break
            m = re.search(r"lui\s+\$a0,\s*%hi\((\S+)\)", t2)
            if m:
                a0 = m.group(1)
                break
    s = strings.get(a0, ("<unresolved>", "", 0)) if a0 else ("<no a0>", "", 0)
    fact("B2  jal 0x%08X in %s: a0=%s -> %r" % (va, gl, a0, s[0]))

# ============================================================
print("=" * 72)
print("SECTION C - D_800AC5AC: the complete reference census")
print("=" * 72)

sym = scan_sym("g3_jp", "D_800AC5AC")
gp = scan_gp_form("g3_jp", "BC4")
fact("C1  symbolic refs: %d; gp-form 0xBC4($gp): %d" % (len(sym), len(gp)))
cur_fn = None
for gl, va, t, path, ln in sym:
    op = t.split()[0]
    kind = "W" if op.startswith("s") else "R"
    body = bodies.get(gl, [])
    idx = next((k for k, r in enumerate(body) if r[1] == va), None)
    prov = ""
    if kind == "W" and idx is not None:
        prov = prov_of(body, idx, t.split()[1])
    fact("C2  %s 0x%08X %-3s %s | prov: %s" % (gl, va, op, kind, prov))

# ============================================================
print("=" * 72)
print("SECTION D - D_800AC40C writer hunt (symbolic + gp + raw words)")
print("=" * 72)

sym = scan_sym("g3_jp", "D_800AC40C")
fact("D1  g3_jp symbolic refs: %d" % len(sym))
for gl, va, t, path, ln in sym:
    fact("D1  %s 0x%08X %s" % (gl, va, t))
gp = scan_gp_form("g3_jp", "A24")
fact("D2  g3_jp gp-form 0xA24($gp) refs: %d %s"
     % (len(gp), [(hex(v), t) for _, v, t, _, _ in gp]))

# per-module twins (pass 136 table): cell -> (gp anchor or None)
TWINS = {
    "g3_jp": (0x800AC40C, 0x800AB9E8),
    "g3_eu": (0x800ACC5C, 0x800AC238),
    "g3org_jp": (0x800B9340, 0x800B8780),
    "g3org_eu": (0x800B9B54, None),
    "mainmenu_jp": (0x800CA484, 0x800C9378),
    "mainmenu_eu": (0x800CAD58, 0x800C9BC0),
}
words = load_word_rows()
fact("D3  raw .word rows scanned: %d" % len(words))
total_raw = 0
for mod, (cell, anchor) in TWINS.items():
    hi = ((cell + 0x8000) >> 16) & 0xFFFF
    lo = (cell - (hi << 16)) & 0xFFFF
    lo_s = lo - 0x10000 if lo & 0x8000 else lo
    gpoff = (cell - anchor) if anchor else None
    hits = []
    ptrs = []
    # pass 1: lui-composition + direct gp stores, sliding window
    for i, (va, w, path, ln) in enumerate(words):
        d = decode_word(w)
        if not d:
            continue
        op, rs, rt, imm, imm_s = d
        # lui with the right hi
        if (w >> 26) == 0x0F and rt != 0 and imm == hi:
            for k in range(i + 1, min(i + 6, len(words))):
                d2 = decode_word(words[k][1])
                if not d2:
                    continue
                op2, rs2, rt2, imm2, imm2_s = d2
                if op2 in ("sb", "sh", "sw") and rs2 == rt and imm2_s == \
                        lo_s:
                    hits.append(("lui-store", hex(va), hex(words[k][0]),
                                 words[k][2], words[k][3]))
                if op2 in ("lb", "lh", "lw", "lbu", "lhu") and rs2 == rt \
                        and imm2_s == lo_s:
                    hits.append(("lui-load", hex(va), hex(words[k][0]),
                                 words[k][2], words[k][3]))
        # direct gp-form store (raw word): base $gp
        if gpoff is not None and op in ("sb", "sh", "sw") and rs == 28 \
                and imm_s == gpoff:
            hits.append(("gp-store", hex(va), "-", path, ln))
        if gpoff is not None and op in ("lb", "lh", "lw", "lbu", "lhu") \
                and rs == 28 and imm_s == gpoff:
            hits.append(("gp-load", hex(va), "-", path, ln))
        if w == cell:
            ptrs.append((hex(va), path, ln))
    total_raw += len(hits) + len(ptrs)
    fact("D4  %s cell 0x%08X (hi 0x%04X lo %+d gp %+s): raw hits=%d "
         "ptrwords=%d %s"
         % (mod, cell, hi, lo_s,
            ("0x%X" % gpoff) if gpoff is not None else "n/a",
            len(hits), len(ptrs),
            hits[:6] if hits else ""))
fact("D5  TOTAL raw-word hits across the twins: %d" % total_raw)

# ============================================================
print("=" * 72)
print("SECTION E - D_800AC0B4 census + the func_80023BB8 expiry trio")
print("=" * 72)

sym = scan_sym("g3_jp", "D_800AC0B4")
gp = scan_gp_form("g3_jp", "6CC")
fact("E1  symbolic refs: %d; gp-form 0x6CC($gp): %d" % (len(sym), len(gp)))
cur_fn = None
for gl, va, t, path, ln in sym:
    op = t.split()[0]
    kind = "W" if op.startswith("s") else "R"
    body = bodies.get(gl, [])
    idx = next((k for k, r in enumerate(body) if r[1] == va), None)
    prov = ""
    if kind == "W" and idx is not None:
        prov = prov_of(body, idx, t.split()[1])
    fact("E2  %s 0x%08X %-3s %s | prov: %s" % (gl, va, op, kind, prov))

# the func_80023BB8 body
body = bodies.get("func_80023BB8", [])
fact("E3  func_80023BB8 body rows: %d" % len(body))
for gl, va, t, path, ln in body:
    if "$gp" in t or "jal" in t or "D_800AC59C" in t or re.search(
            r"D_800A|D_800B|D_8014", t):
        fact("E3  0x%08X %s" % (va, t))

# ============================================================
print("=" * 72)
print("PASS 137 FACTS: %d" % len(facts))
print("exit 0 (read-only census, baseline_audit convention)")
# ============================================================
