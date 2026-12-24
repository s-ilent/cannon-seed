#!/usr/bin/env python3
"""R1 pass 138 census - THE THIRD CHANNEL'S TWIN REQUEST QUEUES ACROSS
THE GAME MODULES.

Closes pass 137's Next (1): the third channel's twin request queues in
the other game modules - per module (g3_jp re-derived as the baseline
+ g3_eu, g3org_jp, g3org_eu, mainmenu_jp, mainmenu_eu):
  - the builder (D_800CCFE4-class queue writer) jal sites with their
    a0 string constants (module-scoped dlabel resolution)
  - the band sender functions, their full jal bodies (side sends),
    and their callers (arm rows vs external)
  - the 12-way dispatcher twin: the key byte cell (the ABFEC-mirror
    twin), the bound tail, the jtbl, per-key arm -> sender -> string
  - the dispatcher's single INIT caller (the scene-INIT twin)
  - the conditional gate arm (lh + ori 4 + bne) and its phase-counter
    cell (the AC5AC twin)
  - the request-queue buffer twin (the builder's destination)
  - the mirror publisher chain (writers of the key byte cell + their
    callers, expect the master-loop twin shape)
  - the INIT twin's ordered jal program (first cut of pass 137 Next
    (3): what runs around the dispatcher call)

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASM = REPO / "asm"
MODULES = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
           "mainmenu_jp", "mainmenu_eu"]
BOOT_MODULES = ["sces_00269", "slps_00270"]
BUILDERS = {
    "g3_jp": "func_80022D58", "g3_eu": "func_80022DB8",
    "g3org_jp": "func_800236CC", "g3org_eu": "func_800236E4",
    "mainmenu_jp": "func_80037388", "mainmenu_eu": "func_8003732C",
}
# pass 137's verified g3_jp request table (the comparison baseline)
G3_JP_TABLE = {
    1: "SLAVE_CLR_MSG_BOARD", 2: "SLAVE_TAKEOFF", 3: "SLAVE_ENTRY",
    4: "SLAVE_MISSION", 5: "SLAVE_MISSION", 6: "SLAVE_TITLE",
    7: "SLAVE_ENDING", 8: "SLAVE_DEAD", 9: "SLAVE_ENDING",
    10: "SLAVE_DEAD", 11: "SLAVE_TITLE",
}

INSN_RE = re.compile(
    r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*(.*)$")
GLABEL_RE = re.compile(r"^glabel\s+(\S+)")
DLABEL_RE = re.compile(r"^(?:dlabel|glabel)\s+(\S+)")
ASCIZ_RE = re.compile(r"\.asciz?\s+\"(.*)\"")
WORD_RE = re.compile(r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+"
                     r"[0-9A-Fa-f]{8}\s*\*/\s*\.word\s+(0x[0-9A-Fa-f]{8}|"
                     r"func_\S+|jtbl_\S+|D_\S+)")

facts = []


def fact(s):
    facts.append(s)
    print(s)


def mod_dirs(mod):
    return [ASM / "nonmatchings"] if mod == "slps_00270" \
        else [ASM / mod / "nonmatchings"]


def load_code(mod):
    """[(glabel, va, text, path, lineno)] skipping data rows."""
    out = []
    for base in mod_dirs(mod):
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
                    out.append((cur, int(m.group(1), 16), m.group(2),
                                path.name, ln))
    return out


def load_strings(mod):
    """module-scoped {dlabel: (str, path, lineno)}."""
    out = {}
    for base in mod_dirs(mod):
        for path in sorted(base.rglob("*.data.s")):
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


def load_jtbl(mod, jtbl_name):
    """the jump-table word rows: [(index, va_or_sym)] or None."""
    for base in mod_dirs(mod):
        for path in sorted(base.rglob("*.data.s")):
            txt = path.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(txt):
                if line.strip() in ("glabel " + jtbl_name,
                                    "dlabel " + jtbl_name):
                    rows = []
                    for ln2 in range(i + 1, min(i + 24, len(txt))):
                        m = WORD_RE.match(txt[ln2].strip())
                        if m:
                            w = m.group(2)
                            rows.append(int(w, 16) if w.startswith("0x")
                                        else ("sym", w))
                        elif ".word" in txt[ln2] or rows:
                            break
                    return rows
    return None


def group_bodies(rows):
    """{glabel: [(va, text)]} preserving order."""
    bodies = {}
    order = []
    cur = None
    for gl, va, t, path, ln in rows:
        if gl != cur:
            cur = gl
            bodies.setdefault(gl, [])
            order.append(gl)
        bodies[gl].append((va, t))
    return bodies, order


def resolve_a0(body, idx):
    """a0 dlabel formed before the builder call at body[idx]."""
    lo = None
    for k in range(idx - 1, max(-1, idx - 8), -1):
        t = body[k][1]
        m = re.search(r"addiu\s+\$a0,\s*\$\w+,\s*%lo\((\S+)\)", t)
        if m:
            lo = m.group(1)
            break
        m = re.search(r"lui\s+\$a0,\s*%hi\((\S+)\)", t)
        if m:
            return m.group(1)
    return lo


def jal_list(body):
    """[(va, target)] ordered jals in a body."""
    return [(va, t.split()[-1]) for va, t in body
            if t.split()[0] == "jal"]


def func_of(rows, va):
    best = None
    for gl, v, *_ in rows:
        if v <= va and (best is None or v > best[1]):
            best = (gl, v)
    return best[0] if best else "?"


# ============================================================
print("=" * 72)
print("PASS 138 - the third channel's twin request queues, per module")
print("=" * 72)

summary = {}
MOD_STATE = {}
for mod in MODULES:
    rows = load_code(mod)
    strings = load_strings(mod)
    bodies, order = group_bodies(rows)
    MOD_STATE[mod] = (rows, bodies)
    builder = BUILDERS[mod]
    print("-" * 72)
    fact("[%s] module open: code rows %d, functions %d, module-scoped "
         "string dlabels %d" % (mod, len(rows), len(order), len(strings)))

    # --- builder sites ---
    sites = []
    for gl, va, t, path, ln in rows:
        if t.startswith("jal ") and t.split()[-1] == builder:
            body = bodies[gl]
            idx = next(k for k, (v, _) in enumerate(body) if v == va)
            a0 = resolve_a0(body, idx)
            s = strings.get(a0, ("<unresolved:%s>" % a0,))[0] if a0 \
                else ("<no-a0>",)[0]
            sites.append((gl, va, a0, s))
    fact("[%s] B1 builder %s jal sites: %d" % (mod, builder, len(sites)))

    senders = {}
    for gl, va, a0, s in sites:
        senders.setdefault(gl, []).append((va, a0, s))
    for gl in sorted(senders, key=lambda g: min(v for v, _, _ in
                                                senders[g])):
        lst = senders[gl]
        v0 = min(v for v, _, _ in lst)
        # the sender's full jal body (side sends) + its own callers
        body = bodies[gl]
        extra = [(hex(v), t) for v, t in jal_list(body)
                 if t != builder]
        callers = [(hex(v), f) for f, v, t in
                   [(r[0], r[1], r[2]) for r in rows
                    if r[2].startswith("jal ") and
                    r[2].split()[-1] == gl]]
        for va, a0, s in lst:
            fact("[%s] B2 sender %s jal 0x%08X a0=%s -> %r"
                 % (mod, gl, va, a0, s))
        if extra:
            fact("[%s] B2   sender %s side jals: %s"
                 % (mod, gl, extra))
        fact("[%s] B3 sender %s jal callers: %d -> %s"
             % (mod, gl, len(callers), callers))

    # --- the dispatcher twin: enclosing fn of the arm rows ---
    # arm rows = the jal sites' callers' enclosing functions
    arm_sites = []
    for gl in senders:
        for f, v, t in [(r[0], r[1], r[2]) for r in rows
                        if r[2].startswith("jal ") and
                        r[2].split()[-1] == gl]:
            arm_sites.append((v, f, gl))
    arm_sites.sort()
    disp_names = {}
    for va, f, sender in arm_sites:
        disp_names.setdefault(f, []).append((va, sender))
    fact("[%s] B4 arm-row enclosing functions (dispatcher candidates):"
         " %s" % (mod, {k: len(v) for k, v in disp_names.items()}))

    disp = None
    for cand, lst in disp_names.items():
        if len(lst) >= 4:
            disp = cand
    if disp is None and disp_names:
        disp = sorted(disp_names.items(),
                      key=lambda kv: -len(kv[1]))[0][0]
    if disp is None:
        fact("[%s] B4 NO dispatcher candidate found" % mod)
        summary[mod] = dict(sites=len(sites), senders=sorted(senders),
                            disp=None, key_cell=None, jtbl=None,
                            vocab={}, gates=[], callers=[], buf=None)
        continue

    dbody = bodies[disp]
    dva0 = min(v for v, _ in dbody)
    dva1 = max(v for v, _ in dbody)
    fact("[%s] B5 dispatcher twin %s: 0x%08X..0x%08X (%d rows)"
         % (mod, disp, dva0, dva1, len(dbody)))

    # the key byte: the lbu before the bound check
    key_cell = None
    bound_tail = None
    for va, t in dbody[:8]:
        m = re.search(r"lbu\s+\$\w+,\s*%lo\((\w+)\)", t)
        if m:
            key_cell = m.group(1)
        if t.startswith("jal "):
            bound_tail = t.split()[-1]
    fact("[%s] B6 key byte cell: %s (lbu); bound tail: %s"
         % (mod, key_cell, bound_tail))

    # the jtbl + per-key vocabulary
    jtbl_name = None
    for va, t in dbody:
        m = re.search(r"%lo\((jtbl_\S+)\)", t)
        if m:
            jtbl_name = m.group(1)
            break
    entries = load_jtbl(mod, jtbl_name) if jtbl_name else None
    fact("[%s] B7 jtbl: %s entries: %s"
         % (mod, jtbl_name,
            len(entries) if entries else "NOT FOUND"))
    vocab = {}
    if entries:
        tail_names = set()
        for v, t in dbody:
            if t.startswith("j "):
                tail_names.add(t.split()[-1])
        for key, e in enumerate(entries):
            if isinstance(e, tuple):
                target = e[1]
                fn = target
            else:
                fn = func_of(rows, e)
            # the arm body between this entry's VA and the next
            if isinstance(e, tuple):
                a0 = None
            else:
                arm = [(v, t) for v, t in dbody
                       if e <= v < (entries[key + 1] if key + 1 <
                                    len(entries) and not
                                    isinstance(entries[key + 1], tuple)
                                    else dva1 + 1)]
                jals = [(v, t.split()[-1]) for v, t in arm
                        if t.split()[0] == "jal"]
                if jals:
                    sender = jals[0][1]
                    ssite = senders.get(sender)
                    a0 = ssite[0][2] if ssite else "?"
                    if len(jals) > 1:
                        fact("[%s] B8 key %d arm @0x%08X: %d jals %s"
                             % (mod, key, e, len(jals),
                                [(hex(v), t) for v, t in jals]))
                else:
                    a0 = "(no send: %s)" % (
                        "common tail" if fn in tail_names or
                        fn == bound_tail else fn)
            vocab[key] = a0 if a0 else fn
        for key in sorted(vocab):
            base = G3_JP_TABLE.get(key)
            mark = ""
            if isinstance(vocab[key], str) and base:
                mark = " =g3_jp" if vocab[key].rstrip("0123456789") \
                    in base or vocab[key] == base else \
                    (" DIFFERS g3_jp=%s" % base)
            fact("[%s] B8 key %2d -> %s%s"
                 % (mod, key, vocab[key], mark))

    # the conditional gate arm (lh + ori 4 + bne)
    gates = []
    for i, (va, t) in enumerate(dbody):
        if t.startswith("lh ") and "%lo(" in t:
            for k in range(i + 1, min(i + 4, len(dbody))):
                t2 = dbody[k][1]
                if re.match(r"ori\s+\$\w+,\s*\$zero,\s*0x4\b", t2):
                    for k2 in range(k + 1, min(k + 3, len(dbody))):
                        if dbody[k2][1].startswith("bne"):
                            m = re.search(r"%lo\((\w+)\)", t)
                            gates.append((hex(va), m.group(1) if m
                                          else "?"))
                            break
                    break
    fact("[%s] B9 conditional gate arms (lh + ori 4 + bne): %s"
         % (mod, gates or "NONE"))

    # the dispatcher's callers (the INIT twin)
    dcallers = [(f, hex(v)) for f, v, t in
                [(r[0], r[1], r[2]) for r in rows
                 if r[2].startswith("jal ") and
                 r[2].split()[-1] == disp]]
    fact("[%s] B10 dispatcher jal callers: %d -> %s"
         % (mod, len(dcallers), dcallers))

    # the request-queue buffer twin (the builder's destination)
    bbody = bodies.get(builder, [])
    drefs = []
    for va, t in bbody:
        for m in re.finditer(r"%lo\((D_\S+)\)", t):
            drefs.append((hex(va), m.group(1)))
    # dedupe preserving order
    seen = set()
    drefs = [x for x in drefs if not (x[1] in seen or
                                      seen.add(x[1]))]
    fact("[%s] B11 builder %s body D_ refs (queue buffer first): %s"
         % (mod, builder, drefs[:6]))

    summary[mod] = dict(sites=len(sites), senders=sorted(senders),
                        disp=disp, key_cell=key_cell,
                        jtbl=jtbl_name, vocab=vocab,
                        gates=gates, callers=dcallers,
                        buf=drefs[0][1] if drefs else None)

# the boots: no builders (pass 137) - restate for the record
for mod in BOOT_MODULES:
    dirs = mod_dirs(mod)
    hits = 0
    pat = re.compile(r"jal\s+(%s)" % "|".join(
        re.escape(b) for b in BUILDERS.values()))
    for base in dirs:
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            hits += len(pat.findall(
                path.read_text(encoding="utf-8")))
    fact("[%s] B12 builder jals in this boot module: %d" %
         (mod, hits))

# ============================================================
print("=" * 72)
print("SECTION C - the cross-module vocabulary verdict")
print("=" * 72)
for mod in MODULES:
    s = summary.get(mod)
    if not s:
        continue
    vocab = s["vocab"]
    wired = {k: v for k, v in vocab.items() if isinstance(v, str)
             and v.startswith("SLAVE_")}
    dead = [k for k, v in vocab.items() if isinstance(v, str)
            and v.startswith("(no send")]
    names = sorted(set(wired.values()))
    fact("C1 [%s] wired keys %d %s; no-send keys %s; distinct names "
         "%d %s" % (mod, len(wired), sorted(wired), dead, len(names),
                    names))
gj = summary["g3_jp"]["vocab"] if summary.get("g3_jp") else {}
same = []
diff = []
for mod in MODULES[1:]:
    s = summary.get(mod)
    if not s:
        continue
    for k, v in s["vocab"].items():
        b = gj.get(k)
        if isinstance(v, str) and v.startswith("SLAVE_"):
            (same if v == b else diff).append("%s key%d %s vs %s"
                                              % (mod, k, v, b))
fact("C2 key-for-key vs g3_jp: %d identical sends, %d differences %s"
     % (len(same), len(diff), diff or ""))

# ============================================================
print("=" * 72)
print("SECTION D - the mirror publisher chain per module")
print("=" * 72)
for mod in MODULES:
    s = summary.get(mod)
    if not s or not s["key_cell"]:
        continue
    cell = s["key_cell"]
    pat = re.compile("%lo\\(" + re.escape(cell) + "\\)")
    refs = []
    for base in mod_dirs(mod):
        for path in sorted(base.rglob("*.s")):
            if path.stem.endswith(".data"):
                continue
            cur = None
            for ln, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), 1):
                t = line.strip()
                m = GLABEL_RE.match(t)
                if m:
                    cur = m.group(1)
                    continue
                m = INSN_RE.match(t)
                if m and pat.search(m.group(2)):
                    refs.append((cur, int(m.group(1), 16),
                                 m.group(2).strip()))
    stores = [(f, hex(v), t) for f, v, t in refs
              if t.split()[0] in ("sb", "sh", "sw")]
    loads = [(f, hex(v), t) for f, v, t in refs
             if t.split()[0] in ("lbu", "lb", "lhu", "lh", "lw")]
    fact("D1 [%s] mirror cell %s: %d stores, %d loads"
         % (mod, cell, len(stores), len(loads)))
    mrows, mbodies = MOD_STATE[mod]
    for f, v, t in stores:
        callers = [(hex(r[1]), r[0]) for r in mrows
                   if r[2].startswith("jal ") and
                   r[2].split()[-1] == f]
        fact("D2 [%s] store 0x%s in %s (%d jal callers: %s): %s"
             % (mod, v, f, len(callers), callers[:4], t))
    for f, v, t in loads:
        fact("D3 [%s] load  0x%s in %s: %s" % (mod, v, f, t))

# ============================================================
print("=" * 72)
print("SECTION E - the INIT twins' ordered jal programs (first cut)")
print("=" * 72)
for mod in MODULES:
    s = summary.get(mod)
    if not s or not s["callers"]:
        continue
    init = s["callers"][0][0]
    mrows, mbodies = MOD_STATE[mod]
    body = mbodies.get(init, [])
    if not body:
        fact("E0 [%s] INIT twin %s body not found" % (mod, init))
        continue
    prog = jal_list(body)
    disp_site = next((hex(v) for v, t in body
                      if t.startswith("jal ") and
                      t.split()[-1] == s["disp"]), "?")
    fact("E1 [%s] INIT twin %s: %d jals; dispatcher site %s"
         % (mod, init, len(prog), disp_site))
    for v, t in prog:
        mark = "  <== THE DISPATCHER" if t == s["disp"] else ""
        fact("E2 [%s] %s  jal %s%s" % (mod, hex(v), t, mark))

# ============================================================
print("=" * 72)
print("SECTION F - sender reachability census (jal / j / raw-VA ptr)")
print("=" * 72)
for mod in MODULES:
    s = summary.get(mod)
    if not s:
        continue
    mrows, mbodies = MOD_STATE[mod]
    for sender in s["senders"]:
        jaln = sum(1 for r in mrows if r[2].startswith("jal ")
                   and r[2].split()[-1] == sender)
        jn = sum(1 for r in mrows if r[2].startswith("j ")
                 and r[2].split()[-1] == sender)
        va_hex = sender.replace("func_", "")
        ptr = 0
        for base in mod_dirs(mod):
            for path in sorted(base.rglob("*.data.s")):
                txt = path.read_text(encoding="utf-8")
                ptr += len(re.findall(r"\.word\s+0x" + va_hex + r"\b",
                                      txt))
        state = ("arm-reachable" if jaln else
                 ("dead (zero refs)" if (jn == 0 and ptr == 0)
                  else "indirect"))
        fact("F1 [%s] sender %s: jal %d, j %d, .word ptrs %d -> %s"
             % (mod, sender, jaln, jn, ptr, state))

# ============================================================
print("=" * 72)
print("PASS 138 FACTS: %d" % len(facts))
print("exit 0 (read-only census, baseline_audit convention)")
# ============================================================
