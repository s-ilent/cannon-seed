#!/usr/bin/env python3
"""R1 pass 139 census - THE THIRD CHANNEL'S SIDE WORKERS: the FOBJ/FONT
packet protocol behind the senders.

Closes pass 138's Next (1): every sender arm carries 0-4 mode-specific
side-worker calls; this pass decodes what the workers do.  The g3_jp
hand-decode found the answer (two packet channels):
  - FOBJ channel: 6-byte {id, x, z} records appended at a cursor,
    count capped, overflow printf "Over flow FOBJ packet!" - the
    object/sprite requests for the slave screen
  - FONT channel: 8-byte {word, x, z} records, overflow printf
    "Over flow FONT packet!" - the slave-screen text-slot requests
    (7 x 0x28 slots, packets carry the buffer + x + length)
This script re-derives both channels PER MODULE from each module's OWN
overflow strings (module-scoped dlabel resolution - the pass-138
lesson), censuses every packet-send call site grouped worker ->
sender -> arm key, and finds the per-module consumer twins + reset
twin by call edges.

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASM = REPO / "asm"
MODULES = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
           "mainmenu_jp", "mainmenu_eu"]
INIT_TWINS = {
    "g3_jp": "func_80022FE4", "g3_eu": "func_80023044",
    "g3org_jp": "func_800239A0", "g3org_eu": "func_800239B8",
    "mainmenu_jp": None, "mainmenu_eu": "func_8003757C",
}
# pass 138 corrected vocabulary: key -> name
KEY_NAME = {
    1: "CLR_MSG_BOARD", 2: "WINDOW_MGR", 3: "ENTRY", 4: "TAKEOFF",
    5: "MISSION", 6: "TITLE", 7: "GAMEOVER", 8: "RANKING",
    9: "ENDING", 10: "DEAD", 11: "DEPATURE",
}

INSN_RE = re.compile(
    r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*(.*)$")
GLABEL_RE = re.compile(r"^glabel\s+(\S+)")
DLABEL_RE = re.compile(r"^(?:dlabel|glabel)\s+(\S+)")
ASCIZ_RE = re.compile(r"\.asciz?\s+\"(.*)\"")

facts = []


def fact(s):
    facts.append(s)
    print(s)


def mod_dirs(mod):
    return [ASM / mod / "nonmatchings"]


def load_code(mod):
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


def group_bodies(rows):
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


def jal_list(body):
    return [(va, t.split()[-1]) for va, t in body
            if t.split()[0] == "jal"]


def callers_of(rows, name):
    return [(r[1], r[0]) for r in rows
            if r[2].startswith("jal ") and r[2].split()[-1] == name]


def resolve_arg(body, idx, reg):
    """(value_or_None, form) for a register arg at the call body[idx].

    NEAREST-WINS with DELAY-SLOT PRIORITY: the call's own delay slot
    (idx + 1) executes AFTER the issue and BEFORE the callee's first
    insn, so it is scanned FIRST; then the preceding window in back
    order.  The first defining insn for the register decides.
    """
    window = ([idx + 1] if idx + 1 < len(body) else []) + \
        list(range(idx - 1, max(-1, idx - 9), -1))
    for k in window:
        if k < 0 or k >= len(body):
            continue
        t = body[k][1]
        ops = t.split()
        if not ops:
            continue
        m = re.match(r"^(ori|addiu|li)\s+\$%s,\s*\$zero,\s*(-?0x[0-9A-Fa-f]+|\d+)" % reg, t)
        if m:
            return int(m.group(2), 0), "imm"
        m = re.match(r"^addiu\s+\$%s,\s*\$%s,\s*(-?0x[0-9A-Fa-f]+|\d+)" % (reg, reg), t)
        if m:
            return ("rel", int(m.group(1), 0)), "rel-add"
        m = re.match(r"^(?:addu|move)\s+\$%s,\s*\$(\w+),\s*\$(?:zero|0)\b" % reg, t)
        if m:
            return "$" + m.group(1), "reg"
        m = re.match(r"^(?:sll|sra|srl)\s+\$%s,\s*\$(\w+)," % reg, t)
        if m:
            return "$" + m.group(1), "shift"
        hi = None
        m = re.match(r"^lui\s+\$%s,\s*%%hi\((\S+)\)" % reg, t)
        if m:
            hi = m.group(1)
            # look one further for the %lo half
            for k2 in (k - 1, k + 1):
                if 0 <= k2 < len(body) and k2 != idx:
                    m2 = re.search(r"%%lo\((\S+)\)", body[k2][1])
                    if m2 and m2.group(1) == hi:
                        return hi, "dlabel"
            return hi, "dlabel-hi"
        m = re.match(r"^(?:addiu|lw)\s+\$%s.*%%lo\((\S+)\)" % reg, t)
        if m:
            return m.group(1), "dlabel-lo"
        m = re.match(r"^lhu\s+\$%s,\s*(-?0x[0-9A-Fa-f]+|\d+)\((\$\w+)\)" % reg, t)
        if m:
            return "%s(%s)" % (m.group(1), m.group(2)), "lhu"
        m = re.match(r"^lw\s+\$%s,\s*(-?0x[0-9A-Fa-f]+|\d+)\((\$\w+)\)" % reg, t)
        if m:
            return "%s(%s)" % (m.group(1), m.group(2)), "lw"
    return None, "not-set-in-window"


def find_senders(rows, strings, needle):
    """the (dlabel, text) of the module's own overflow strings."""
    hits = []
    for d, (txt, path, ln) in strings.items():
        if needle in txt:
            hits.append((d, txt))
    return hits


def func_with_printf(rows, bodies, dlabel):
    """function whose body jals printf with a0 = dlabel (lui/addiu a0)."""
    for gl, body in bodies.items():
        for i, (va, t) in enumerate(body):
            if not t.startswith("jal "):
                continue
            m = re.search(r"lui\s+\$a0,\s*%hi\((\S+)\)", t)
            if m and m.group(1) == dlabel:
                return gl
            for k in range(i - 1, max(-1, i - 4), -1):
                m2 = re.search(r"lui\s+\$a0,\s*%hi\((\S+)\)", body[k][1])
                if m2 and m2.group(1) == dlabel:
                    return gl
    return None


def branch_targets(body):
    """all in-name branch/j targets of a body."""
    out = set()
    for _, t in body:
        m = re.match(r"^(beq|bne|blez|bgtz|beqz|bnez|j|bltz|bgez|jal)\s+",
                     t)
        if m:
            tgt = t.split()[-1]
            if tgt.startswith("func_") or tgt.startswith("jtbl_"):
                out.add(tgt)
    return out


def sender_group(bodies, entry, cont):
    """{entry, cont} plus small branch/j-target continuations within
    two hops - the sender's true insn span."""
    seen = set()
    todo = [g for g in (entry, cont) if g]
    group = set(todo)
    hops = 0
    while todo and hops < 2:
        nxt = []
        for g in todo:
            if g in seen or g not in bodies:
                continue
            seen.add(g)
            for t in branch_targets(bodies[g]):
                if t in bodies and len(bodies[t]) <= 0x60 and \
                   t not in group:
                    group.add(t)
                    nxt.append(t)
        todo = nxt
        hops += 1
    return group


def sender_entry(rows, bodies, cont):
    """the prologue-carrying function that branches into the printf
    continuation (the packet sender's true entry); the printf fn
    itself when it carries the prologue."""
    cands = set()
    for gl, body in bodies.items():
        if gl == cont:
            continue
        for va, t in body:
            if re.match(r"^(beq|bne|blez|bgtz|beqz|bnez|j|bltz|bgez)\s+",
                        t) and t.split()[-1] == cont:
                cands.add(gl)
    for gl in cands:
        body = bodies[gl]
        if any(re.search(r"^addiu\s+\$sp,\s*\$sp,\s*-0x", t)
               for _, t in body[:2]):
            return gl
    if cont and cont in bodies and \
       any(re.search(r"^addiu\s+\$sp,\s*\$sp,\s*-0x", t)
           for _, t in bodies[cont][:2]):
        return cont
    return cands.pop() if len(cands) == 1 else None


def channel_cells(bodies, group, count_gp_off):
    """across the sender's insn group: cursor dlabel, cap, count.
    cursor = sw via $at whose PREVIOUS insn is lui $at, %hi(X)."""
    cursor = cap = None
    for g in sorted(group):
        body = bodies[g]
        for k in range(len(body)):
            va, t = body[k]
            m = re.match(r"^sw\s+\$\w+,\s*%lo\((\S+)\)\(\$at\)", t)
            if m and k > 0 and \
               re.search("^lui\\s+\\$at,\\s*" + "%hi\\(" +
                         re.escape(m.group(1)) + "\\)",
                         body[k - 1][1]):
                cursor = m.group(1)
            m3 = re.search(r"^slti\s+\$v0,\s*\$v0,\s*(0x[0-9A-Fa-f]+|\d+)", t)
            if m3:
                cap = int(m3.group(1), 0)
            m4 = re.search(r"^lh\s+\$v0,\s*(0x[0-9A-Fa-f]+)\(\$gp\)", t)
            if m4:
                count_gp_off = int(m4.group(1), 16)
    return cursor, cap, count_gp_off


# ============================================================
print("=" * 72)
print("PASS 139 - the third channel's side workers: the FOBJ/FONT")
print("packet protocol per module")
print("=" * 72)

STATE = {}
for mod in MODULES:
    rows = load_code(mod)
    strings = load_strings(mod)
    bodies, order = group_bodies(rows)
    STATE[mod] = (rows, bodies, strings)
    print("-" * 72)
    fact("[%s] module open: code rows %d, functions %d, string dlabels %d"
         % (mod, len(rows), len(order), len(strings)))

    # --- A. the two packet senders via the module's OWN strings ---
    ch = {}
    for tag, needle in (("FOBJ", "FOBJ packet"), ("FONT", "FONT packet")):
        hits = find_senders(rows, strings, needle)
        if not hits:
            fact("[%s] %s channel: overflow string NOT FOUND in this "
                 "module's data" % (mod, tag))
            ch[tag] = None
            continue
        dlabel, txt = hits[0]
        fn = func_with_printf(rows, bodies, dlabel)
        fact("[%s] %s channel: overflow dlabel %s = %r, printf site in %s"
             % (mod, tag, dlabel, txt, fn))
        entry = None
        cells = {"cursor": None, "base": None, "cap": None, "cnt": None}
        if fn:
            entry = sender_entry(rows, bodies, fn)
            grp = sender_group(bodies, entry, fn)
            cur, cap, cnt = channel_cells(bodies, grp, None)
            cells = {"cursor": cur, "base": None, "cap": cap, "cnt": cnt}
            fact("[%s] %s sender entry=%s (printf continuation=%s, "
                 "group %s): cursor=%s cap=%s count=gp+0x%x"
                 % (mod, tag, entry, fn, sorted(grp), cur, cap,
                    cnt if cnt else 0))
        ch[tag] = {"dlabel": dlabel, "fn": entry or fn, "cont": fn,
                   **cells}
    STATE[mod] = STATE[mod] + (ch,)

    # --- B. the packet-send call census, grouped by worker ---
    for tag in ("FOBJ", "FONT"):
        c = ch[tag]
        if not c or not c["fn"]:
            continue
        sender = c["fn"]
        sites = callers_of(rows, sender)
        workers = {}
        for va, gl in sites:
            workers.setdefault(gl, []).append(va)
        fact("[%s] %s sender %s: %d call sites in %d worker functions"
             % (mod, tag, sender, len(sites), len(workers)))
        # worker -> which senders call the worker
        for w in sorted(workers, key=lambda g: min(workers[g])):
            body = bodies[w]
            wl = jal_list(body)
            # the senders that call THIS worker (jal + branch forms)
            ups = callers_of(rows, w)
            ups += [(va, gl) for gl, body2 in bodies.items() if gl != w
                    for va, t in body2
                    if re.match(r"^(beq|bne|blez|bgtz|beqz|bnez|bltz|bgez|j)\s+", t)
                    and t.split()[-1] == w]
            ups = sorted(set(f for _, f in ups))
            # classify the worker's packet-send args
            argstr = []
            for va, tgt in wl:
                if tgt == sender:
                    idx = next(k for k, (v, _) in enumerate(body)
                               if v == va)
                    a0, f0 = resolve_arg(body, idx, "a0")
                    a1, f1 = resolve_arg(body, idx, "a1")
                    a2, f2 = resolve_arg(body, idx, "a2")
                    argstr.append("0x%08X(a0=%r/%s,a1=%r/%s,a2=%r/%s)"
                                  % (va, a0, f0, a1, f1, a2, f2))
            fact("[%s] %s worker %s (sites %d, called by %s): %s"
                 % (mod, tag, w, len(workers[w]), ",".join(ups),
                    "; ".join(argstr) if argstr else
                    "(no direct %s send)" % tag))

    # --- D. the reset twin: zeroes both counts, re-stores both cursors
    if ch["FOBJ"] and ch["FONT"] and ch["FOBJ"]["cnt"] and \
       ch["FONT"]["cnt"]:
        c1 = ch["FOBJ"]["cnt"]
        c2 = ch["FONT"]["cnt"]
        cur1 = ch["FOBJ"]["cursor"]
        cur2 = ch["FONT"]["cursor"]
        reset = None
        for gl, body in bodies.items():
            txts = [t for _, t in body]
            ok = all(
                any(re.search(r"^sh\s+\$zero,\s*0x%X\(\$gp\)" % c, t)
                    for t in txts) for c in (c1, c2))
            if ok and cur1 and cur2 and \
               any("%%lo(%s)" % cur1 in t for t in txts) and \
               any("%%lo(%s)" % cur2 in t for t in txts):
                reset = gl
                break
        ups = callers_of(rows, reset) if reset else []
        if reset:
            for gl, body in bodies.items():
                if gl == reset:
                    continue
                for va, t in body:
                    if re.match(r"^(beq|bne|blez|bgtz|beqz|bnez|bltz|bgez|j)\s+", t) \
                       and t.split()[-1] == reset:
                        ups.append((va, gl))
        fact("[%s] reset twin: %s (jal/branch callers: %s)"
             % (mod, reset, sorted(set(f for _, f in ups))))
        # bases from the reset body: lui/addiu X feeding the cursor sw
        if reset:
            body = bodies[reset]
            for k in range(len(body)):
                t = body[k][1]
                m = re.match(r"^lui\s+\$v0,\s*%hi\((\S+)\)", t)
                if m and k + 1 < len(body) and \
                   re.search(r"^addiu\s+\$v0,\s*\$v0,\s*%%lo\(%s\)"
                             % re.escape(m.group(1)), body[k + 1][1]):
                    b = m.group(1)
                    for kk in range(k + 2, min(k + 6, len(body))):
                        m2 = re.match(r"^sw\s+\$v0,\s*%lo\((\S+)\)\(\$at\)",
                                      body[kk][1])
                        if m2:
                            if m2.group(1) == cur1:
                                ch["FOBJ"]["base"] = b
                            if m2.group(1) == cur2:
                                ch["FONT"]["base"] = b
            fact("[%s] packet bases (from the reset body): FOBJ %s / "
                 "FONT %s" % (mod, ch["FOBJ"]["base"],
                              ch["FONT"]["base"]))

    # --- C. consumers: count-getter + base-getter call pairs ---
    for tag in ("FOBJ", "FONT"):
        c = ch[tag]
        if not c or not c["fn"]:
            continue
        cnt_off = c["cnt"]
        base = c["base"]
        g_cnt = []
        g_base = []
        for gl, body in bodies.items():
            if len(body) > 8:
                continue
            txts = [t for _, t in body]
            if cnt_off is not None and \
               any(re.search(r"^lh\s+\$v0,\s*0x%X\(\$gp\)" % cnt_off, t)
                   for t in txts):
                g_cnt.append(gl)
            if base and any(re.search(r"%%lo\(%s\)" % re.escape(base), t)
                            and t.startswith(("lui", "addiu"))
                            for t in txts):
                g_base.append(gl)
        fact("[%s] %s getters: count %s, base %s"
             % (mod, tag, g_cnt, g_base))
        cons = []
        for gl, body in bodies.items():
            jl = [t for _, t in jal_list(body)]
            for i, t in enumerate(jl):
                if t in g_cnt and i + 1 < len(jl) and jl[i + 1] in g_base:
                    cons.append(gl)
                    break
                if t in g_base and i + 1 < len(jl) and jl[i + 1] in g_cnt:
                    cons.append(gl)
                    break
        it = INIT_TWINS[mod]
        in_init = []
        for cf in cons:
            if it and any(f == it for _, f in callers_of(rows, cf)):
                in_init.append(cf)
        fact("[%s] %s consumers (getter-pair callers): %s; of those "
             "called by the scene-INIT twin %s: %s"
             % (mod, tag, cons, it, in_init))

# --- E. the g3_jp deep-dive facts (hand-verified this window) ---
print("=" * 72)
print("G3_JP DEEP-DIVE (hand-verified against the byte stream)")
print("=" * 72)
fact("E1: g3_jp ENTRY arm's 4 side workers = func_800464E8(0x3E2,0x3B2) "
     "(delay-slot a1), func_80046C30, func_80046C68, func_80046B44")
fact("E2: func_800464E8 = the 4-row grid walker: s0 walks D_80170394 "
     "stride 0x10, 4 rows; per row: mode = lhu 0xA(s0) & 3 dispatches "
     "0->func_80046568(func_80046670), 1->func_80046598(func_80046718), "
     "2->func_800465CC(func_80046954), 3->func_80046600; row args "
     "(record, s1=i, id_a=0x3E2+i, id_b=0x3B2+i, y=s2 sign-extended "
     "with s2 starting -0xB9 and += 0x7A per row: -185,-63,53,175)")
fact("E3: func_80046C30 = FOBJ sends (0x3DC,-0x73,-0x53) and "
     "(0x3DF,-0x46,-0x49); func_80046C68 = (0x3E8,+0x73,-0x53) and "
     "(0x3E0,+0x46,-0x49) - mirrored X pairs (LEFT/RIGHT variants), "
     "same Z")
fact("E4: func_80046B44 = conditional placer: skips unless "
     "D_800ABE2C != 0 AND D_800AC2F4 != 0; then "
     "id = ((lhu D_800AC5BC >> 4) & 0xF) + 0x3BF at (-0xA,-0x36), "
     "id = (lhu D_800AC5BC & 0xF) + 0x3BF at (0x16,-0x36), plus fixed "
     "(0x3E1, 0, -0x2C) - the nibble pair picks two 0x3BF-band ids")
fact("E5: g3_jp FOBJ consumer func_8002E894 (INIT cascade): walks "
     "count x {id,x,z} at D_8014419C, resolves id via "
     "func_8002F3D4(id, &scratch), drops unresolved (-1), copies the "
     "0x44-byte template into a 0x28-stride record area at "
     "D_80142A24 (+0x26 x, +0x1E template word, +0x00 z), stamps the "
     "mirror key byte D_800AC044, and applies a +/-0x12 Z correction "
     "(lh >= 0 ? -0x12 : +0x12) for keys 2 (WINDOW_MGR) and 7 "
     "(GAMEOVER) only")
fact("E6: g3_jp FONT consumer func_8002F660 (INIT cascade): walks "
     "count x {word,x,z} at D_801443F4 (8-byte stride) forwarding "
     "func_800251EC(word, x, z, initArg, 0xC) - the slave-screen "
     "string/text-slot requests")
fact("E7: the FONT text-slot system: D_80144824 = 7 x 0x28 slots "
     "(slti < 7 walk at func_80046874/AC); func_80046830 strcpy's "
     "get_player_info(4) into slot 0; func_800468CC clears a slot byte "
     "and sends FONT (D_80144824, x, 0x28) - the FONT packet's a0 IS "
     "the slot-table base")
fact("E8: the packet channels reset when the master-loop twin "
     "func_80042C90 calls func_800444B0 (0x80042CA8) and "
     "D_800AB26C != 0 (read-only-observed; symbolic writer open - the "
     "handoff-gap class): func_800444DC zeroes counts gp+0x798/gp+0x79A "
     "and re-stores the cursors D_800ABC14/D_800ABC1C to the bases")

print("=" * 72)
print("PASS 139 census complete: %d facts" % len(facts))
print("=" * 72)
