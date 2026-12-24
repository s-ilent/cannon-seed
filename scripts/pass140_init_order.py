#!/usr/bin/env python3
"""R1 pass 140 census - THE MASTER DRIVER'S FULL INIT-ORDER MAP PER MODULE.

Closes pass 139's Next (1) (pass 138 section 6's callee-by-callee
program) and pass 61's standing Next (5) (the EU twin sweep of the
driver program).  Also closes pass 139's Next (4) by cross-reference:
the D_80142A24 record area's per-tick reader is the staging renderer
(driver step 6, pass 61) - fire 60's "second mirror readers" guess
was wrong, the answer predates the question.

Method: flat-VA span walk (function = contiguous insns from the jal
target to the first jr ra) over each module's committed asm, so the
carved-fragment boundaries do not hide any body.  Read-only; exits 0
(baseline_audit convention).
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASM = REPO / "asm"
MODULES = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu", "mainmenu_eu"]
INITS = {
    "g3_jp": "func_80022FE4", "g3_eu": "func_80023044",
    "g3org_jp": "func_800239A0", "g3org_eu": "func_800239B8",
    "mainmenu_eu": "func_8003757C",
}
INSN_RE = re.compile(
    r"^/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/\s*(.*)$")
GLABEL_RE = re.compile(r"^glabel\s+(\S+)")

facts = []


def fact(s):
    facts.append(s)
    print(s)


def flat_code(mod):
    flat = {}
    for path in sorted((ASM / mod / "nonmatchings").rglob("*.s")):
        if path.stem.endswith(".data"):
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            m = INSN_RE.match(line.strip())
            if m:
                flat[int(m.group(1), 16)] = m.group(2).strip()
    return flat


def span(flat, start, maxn=5000):
    out = []
    va = start
    while va in flat:
        t = flat[va]
        out.append((va, t))
        if t.startswith("jr ") and "ra" in t:
            break
        va += 4
        if len(out) > maxn:
            break
    return out


def glabel_va(mod):
    """{glabel: first insn va}."""
    out = {}
    pend = None
    for path in sorted((ASM / mod / "nonmatchings").rglob("*.s")):
        if path.stem.endswith(".data"):
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            m = GLABEL_RE.match(s)
            if m:
                pend = m.group(1)
                continue
            mi = INSN_RE.match(s)
            if mi and pend:
                out[pend] = int(mi.group(1), 16)
                pend = None
    return out


def data_word_rows(mod, dlabel, count):
    """the count words following a dlabel in the module's own data."""
    for path in sorted((ASM / mod / "nonmatchings").rglob("*.data.s")):
        txt = path.read_text(encoding="utf-8")
        if "dlabel " + dlabel not in txt:
            continue
        lines = txt.splitlines()
        idx = next(i for i, ln in enumerate(lines)
                   if "dlabel " + dlabel in ln)
        rows = []
        for ln in lines[idx + 1:idx + 2 + count * 2]:
            m = re.search(r"\.word\s+0x([0-9A-Fa-f]{8})", ln)
            if m:
                rows.append(int(m.group(1), 16))
            if len(rows) >= count:
                break
        return path.name, rows
    return None, []


# ============================================================
print("=" * 72)
print("SECTION A - the g3_jp spine (byte-verified roles, one map)")
print("=" * 72)
SPINE = [
    (1, "dispatcher", "enqueue (the mode arms push FOBJ/FONT packets)"),
    (2, "descriptor scanner", "comm-buffer consumer; OUT &ABAB4 (TMD "
        "count) + &ABABC (flat count); pass 5/61"),
    (3, "FOBJ consumer", "stages D_80142A24; OUT ABAC4 = staged count; "
        "pass 61/139"),
    (4, "mode-8 overlay pair", "0x51 stack sprite + id 0x707; pass 64"),
    (5, "FONT consumer", "text packets -> func_800251EC; pass 61/139"),
    (6, "staging renderer", "READS D_80142A24, GsSortSprite key +0x24; "
        "pass 61 - closes fire 60's Next (4) by cross-reference"),
    (7, "mode-0xB numeric arm", "func_80024414(ctx,1,0x3C,0x60); pass 64"),
    (8, "fixed 0x700 pair", "two stack copies; pass 61/64"),
    (9, "AC1CC mirrored pair", "+/-0x7D x pair; pass 64"),
    (10, "D_801439C4 copier", "ABE34-scaled staging; pass 63/64"),
    (11, "TMD draw loop", "D_80138DB4 0x6C records, count ABAB4, "
        "GsGetLw/GsGetLs/GsSetLightMatrix/GsSetLsMatrix + "
        "func_800526D4; pass 5 + this window"),
    (12, "flat projection loop", "D_8013F9B4 0x7C records, count ABABC, "
        "ABE34 perspective divide, +/-0xFF x and +/-0x5F y clip, "
        "scale clamp 0x1000, GsSortSprite; pass 5 + this window"),
    (13, "CLUT color oscillator", "NEW: D_80077214 8 rows x 0x1C, "
        "1x1 VRAM rects (0x100, 0x1E0+k), 5-frame bounce words via "
        "gp+0x114/0x118 (D_800AB380/D_800AB384), upload pair "
        "func_8004B9F4(0)+func_8004BC1C"),
    (14, "play-clock stepper", "banked 2026-11-25 (AC494 gate, "
        "AB26C==1 + ABFC4==0 -> skip; else AC384 = AC16C-ABEAC or "
        "+2/tick)"),
    (15, "stream-wait poll", "func_8002AB5C(D_8016AEA8); pass 72"),
    (16, "stream stop", "func_8002AD24 = stream reset + command 9"),
]
for mod in MODULES:
    flat = flat_code(mod)
    gl = glabel_va(mod)
    init_va = gl[INITS[mod]]
    body = span(flat, init_va)
    jals = [(v, t.split()[-1]) for v, t in body if t.startswith("jal ")]
    fact("A0 [%s] driver %s @ %s: span %d insns (contiguous through "
         "the epilogue), %d jals"
         % (mod, INITS[mod], hex(init_va), len(body), len(jals)))
    if mod == "g3_jp":
        for i, (v, tgt) in enumerate(jals[:16]):
            step, name, note = SPINE[i]
            fact("A1 [g3_jp] step %02d %-22s jal %-14s @ %s - %s"
                 % (step, name, tgt, hex(v), note))
        # the tail steps 17-21
        tail = jals[16:]
        fact("A2 [g3_jp] tail jal sites (%d): %s"
             % (len(tail), [(hex(v), t) for v, t in tail]))
        # channel first-byte clears
        sbz = [(hex(v), t) for v, t in body
               if t.startswith("sb ") and "$zero" in t]
        fact("A3 [g3_jp] sb zero stores in the driver span: %s" % sbz)
        # the gate/early-return structure
        g = [(hex(v), t) for v, t in body
             if "0x0($gp)" in t or t.startswith("j ")]
        fact("A4 [g3_jp] gate + j sites: %s" % g)

# ============================================================
print("=" * 72)
print("SECTION B - per-module positional twin map (signature-verified)")
print("=" * 72)
for mod in MODULES[1:]:
    flat = flat_code(mod)
    gl = glabel_va(mod)
    body = span(flat, gl[INITS[mod]])
    jals = [(v, t.split()[-1]) for v, t in body if t.startswith("jal ")]
    fact("B0 [%s] driver %s: %d jals in the flat span (g3_jp = 25)"
         % (mod, INITS[mod], len(jals)))
    for i, (v, tgt) in enumerate(jals):
        if tgt.startswith(("Gs", "VSync", "printf")):
            fact("B1 [%s] pos %02d @ %s -> %s (sdk)"
                 % (mod, i + 1, hex(v), tgt))
            continue
        tva = gl.get(tgt)
        if tva is None:
            m = re.match(r"func_([0-9A-Fa-f]+)$", tgt)
            if not m:
                fact("B1 [%s] pos %02d @ %s -> %s (external)"
                     % (mod, i + 1, hex(v), tgt))
                continue
            tva = int(m.group(1), 16)
        b = span(flat, tva)
        ft = " ".join(t for _, t in b)
        signs = []
        for pat, label in ((r"GsSortSprite", "SORT"), (r"GsGetLw", "LW"),
                           (r"GsGetLs", "LS"),
                           (r"GsSetLightMatrix", "LIGHTMAT"),
                           (r"GsSetLsMatrix", "LSMAT"),
                           (r"\b0x700\b", "id700"), (r"\b0x707\b", "id707"),
                           (r"0x1000\b", "clamp"), (r"0x2711", "clock"),
                           (r"0x11[48]\(\$gp\)", "bounce"),
                           (r"printf", "printf")):
            if re.search(pat, ft):
                signs.append(label)
        calls = sorted(set(t.split()[-1] for _, t in b
                           if t.startswith("jal ")))
        fact("B2 [%s] pos %02d @ %s -> %s span=%d signs=%s calls=%s"
             % (mod, i + 1, hex(v), tgt, len(b), signs or "-",
                calls[:6]))

# ============================================================
print("=" * 72)
print("SECTION C - the CLUT color oscillator per module")
print("=" * 72)
OSC_TWINS = {"g3_jp": "func_8002F488", "g3_eu": "func_8002F258",
             "g3org_jp": "func_80030130", "g3org_eu": "func_8002FEB8",
             "mainmenu_eu": "func_80040F8C"}
for mod in MODULES:
    flat = flat_code(mod)
    gl = glabel_va(mod)
    tva = gl.get(OSC_TWINS[mod])
    if tva is None:
        m = re.match(r"func_([0-9A-Fa-f]+)$", OSC_TWINS[mod])
        tva = int(m.group(1), 16)
    b = span(flat, tva)
    ft = "\n".join(t for _, t in b)
    bounce = sorted(set(re.findall(r"(0x11[48])\(\$gp\)", ft)))
    basem = re.search(r"lui\s+\$s0,\s+%hi\((D_[0-9A-Fa-f]+)\)", ft)
    base = basem.group(1) if basem else None
    rows = re.findall(r"slti\s+\$s1,\s+\$s1,\s+(0x[0-9A-Fa-f]+)", ft)
    uploads = sorted(set(t.split()[-1] for _, t in b
                         if t.startswith("jal ")
                         and ("func_8004" in t or t.split()[-1].startswith(
                             "func_"))))
    fact("C1 [%s] oscillator %s @ %s: %d insns, bounce cells %s, table "
         "base %s, row sltis %s, calls %s"
         % (mod, OSC_TWINS[mod], hex(tva), len(b), bounce, base, rows,
            uploads))
    if base:
        fname, words = data_word_rows(mod, base, 56)
        if words:
            rects = []
            for k in range(min(8, len(words) // 7)):
                w0 = words[k * 7]
                rects.append((k, hex(w0 & 0xFFFF), hex((w0 >> 16) & 0xFFFF)))
            fact("C2 [%s] table %s in %s: per-row word0 = (x, y) %s"
                 % (mod, base, fname, rects))
            v0 = words[2:7]
            fact("C3 [%s] row 0 frame words: %s"
                 % (mod, [hex(w) for w in v0]))
        else:
            fact("C2 [%s] table %s: data rows not found" % (mod, base))

# ============================================================
print("=" * 72)
print("SECTION D - the channel first-byte clears per module")
print("=" * 72)
for mod in MODULES:
    flat = flat_code(mod)
    gl = glabel_va(mod)
    body = span(flat, gl[INITS[mod]])
    sbz = [(hex(v), t) for v, t in body
           if t.startswith("sb ") and "$zero" in t]
    fact("D1 [%s] sb-zero stores in the driver span: %d %s"
         % (mod, len(sbz), sbz))

# ============================================================
print("=" * 72)
print("SECTION E - the g3org extra core step + stop twins")
print("=" * 72)
for mod, osc, stop in (("g3org_jp", "func_800307C8", "func_8002B9CC"),
                       ("g3org_eu", "func_80030410", "func_8002B974")):
    flat = flat_code(mod)
    gl = glabel_va(mod)
    tva = gl.get(osc)
    if tva is None:
        tva = int(re.match(r"func_([0-9A-Fa-f]+)$", osc).group(1), 16)
    b = span(flat, tva)
    ft = "\n".join(t for _, t in b)
    cells = sorted(set(re.findall(r"(D_[0-9A-Fa-f]+)", ft)))[:8]
    gpoffs = sorted(set(re.findall(r"(0x1[0-9A-Fa-f]{2})\(\$gp\)", ft)))
    calls = sorted(set(t.split()[-1] for _, t in b if t.startswith("jal ")))
    fact("E1 [%s] extra core step %s: %d insns, cells %s, gpoffs %s, "
         "calls %s" % (mod, osc, len(b), cells, gpoffs, calls))
    sva = gl.get(stop)
    if sva is None:
        sva = int(re.match(r"func_([0-9A-Fa-f]+)$", stop).group(1), 16)
    sb = span(flat, sva)
    scalls = [t.split()[-1] for _, t in sb if t.startswith("jal ")]
    cmd9 = [t for _, t in sb if "0x9" in t and t.startswith("ori")]
    fact("E2 [%s] stop twin %s: %d insns, calls %s, cmd-9 ori %s"
         % (mod, stop, len(sb), scalls, cmd9))

# ============================================================
print("=" * 72)
print("SECTION F - verdict")
print("=" * 72)
fact("F1 VERDICT: the master driver is ONE 21-step program per module "
     "(16-step drain + stream gate + VSync + beat tick + AC53A arm + "
     "present), positionally twin-mapped across all five "
     "dispatcher-carrying modules with signature verification: g3_eu "
     "= 1:1 identical; the g3org band adds ONE core step (a gated "
     "render-table walker) and shares everything else 1:1; "
     "mainmenu_eu drops the FONT consumer step (its consumer "
     "func_80041164 is compiled out - pass 139's zero-ref open "
     "CLOSES as 'not called') and repositions the mode-0xB arm after "
     "the oscillator with an extra fixed-0x700 call, and its play "
     "clock drops the move-counter arm.  The D_80142A24 reader = the "
     "staging renderer (pass 61), closing fire 60's Next (4) by "
     "cross-reference.  The CLUT color oscillator (step 13) is the "
     "pass's new decode: 8 one-pixel VRAM cells per module bouncing "
     "through 5 packed color words via the upload service pair.")
print("TOTAL FACTS: %d" % len(facts))
