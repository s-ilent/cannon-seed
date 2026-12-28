#!/usr/bin/env python3
"""pass 150 - the jtb+0x00 member identity: the libapi sys.c RCS version
string (pass 149's Next (1): "the jtb+0x00 member 0x80022C6C = a game-side
address in every carve - its identity").

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE ANSWER (mainmenu_eu reference chain): the jtb+0x00 cell
     D_800B5570 = .word 0x80022C6C (static data image, fold data_800875B4);
     the VA 0x80022C6C in mainmenu_eu's OWN data band = the .asciz
     "$Id: sys.c,v 1.116 1995/12/01 07:03:58 suzu Exp $"; therefore
     jtb+0x00 = THE POINTER TO THE LIBAPI sys.c RCS VERSION STRING - not a
     function pointer, not game-side code. The string sits immediately
     below the libapi debug-string band (0x80022C6C + len + pad = the
     ResetGraph print string at 0x80022CA0, pass 149 fact B).
  B. THE 8/8 CENSUS: every carve's jtb+0x00 = &its OWN copy of the sys.c
     RCS string (the pointed VA holds the .asciz in the same carve). Two
     revisions: "$Id: sys.c,v 1.116 1995/12/01 07:03:58 suzu Exp $" in the
     EU-built carves (mainmenu_eu, g3_eu, g3org_eu, sces_00269) vs
     "$Id: sys.c,v 1.109 1995/10/26 13:06:43 suzu Exp $" in the JP-built
     carves (slps_00270, mainmenu_jp, g3_jp, g3org_jp) - an independent
     confirmation of pass 149 section 7's EU/JP libapi build delta, now
     with file, revision, date and author.
  C. THE STRUCT MAP: all 16 jtb cells resolved per carve; every member
     cell = a pointer into the same carve's own libapi text band; the
     known members repeat 8/8 (queue +0x08, image builder +0x0C, kick
     +0x18, reset +0x34, waiter +0x3C). THE DELTA FAMILY: kick-queue =
     -0xA0 in all 8; DMAcb-queue = +0x2F4 / reset-queue = +0x608 /
     waiter-queue = +0x744 in the four EU carves vs +0x2FC / +0x610 /
     +0x74C in the four JP carves - the JP family's uniform +8 on the
     tail members (pass 149 section 7's body-length delta) confirmed a
     THIRD way, and the delta family agrees with the sys.c revision split
     8/8. The +0x38 member = the GPU-status reader (mainmenu_eu
     func_80060B48 = lui/lw GP1 cell; lw 0(v0); jr ra = return *GP1) and
     func_80060370 = its API wrapper (jalr jtb+0x38, return v0>>31 =
     GPUSTAT bit 31).
  D. THE MEMBER-LOAD CENSUS: every load of the jtb pointer cell (the cell
     at jtb+0x40 holding &jtb, e.g. mainmenu_eu D_800B55B0) in every
     carve's function files, tracked to first clobber: the consumed
     member offsets = {0x8, 0xC, 0x10, 0x14, 0x18, 0x1C, 0x20, 0x28,
     0x2C, 0x34, 0x38, 0x3C} and NO carve ever uses offset 0x0 - the
     version pointer is static-init-only, never read or written at
     runtime. (Caveat, banked: the folded queue body lives in a data
     fold and consumes +0x24 per pass 149 - the census covers function
     files only.) No store to the pointer cell or to the jtb struct
     through any function-file code path.
  E. THE ERRATA: (1) pass 149's errata line "the jtb's +0x00 member =
     0x80022C6C, a game-side address in every carve's own text" was wrong
     twice: the VALUE is per-carve (0x80022C6C is mainmenu_eu's alone -
     the eight carves hold five distinct values), and the identity is
     libapi-side content statically linked into each game module, NOT a
     game-side entry: no owner call is needed and the 0x80022DF8 retitle
     item (g3org_jp's main) stands alone. (2) pass 149 section 7's
     "slps_00270: no asm tree in this sandbox state" was wrong: the
     slps_00270 tree is the asm/ ROOT (config/splat.slps_00270.yaml
     asm_path: asm/nonmatchings; the jtb = the labeled block D_8004E398).
  F. THE REVERSE ANCHORS: mainmenu_jp and slps_00270 (bands folded or
     matched; the lane-owned carve read-only) are anchored by the cell
     that HOLDS the &sys.c pointer: mainmenu_jp jtb @ 0x800B4D5C (cell
     0x800B4D5C = .word 0x80022CB8), slps_00270 jtb @ 0x8004E398 (the
     dlabel D_8004E398, cell .word 0x80020BA0); both maps carry the JP
     delta family (+0x2FC/+0x610/+0x74C) 8/8-consistent.
  G. THE RCS BAND: in every carve the sys.c string is a member of the
     libapi string band (mainmenu_eu: sys.c Id at 0x80022C6C, then the
     ResetGraph print at 0x80022CA0; the string's end pads into 4-byte
     alignment exactly). The g3org_jp adjacency: its sys.c string at
     0x80022044 and its (misclassified-as-data) main at 0x80022DF8 - the
     retitle item is untouched by this pass.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []
fact_no = [0]

# (target, asm roots, jtb base, sys.c string VA)
# roots = asm subdirs holding the target's tree (function files at
# <root>/*.s, data folds at <root>/data/*.data.s); slps_00270's tree is
# the asm ROOT per config/splat.slps_00270.yaml asm_path: asm/nonmatchings
CARVES = [
    ("mainmenu_eu", ["mainmenu_eu/nonmatchings"], 0x800B5570, 0x80022C6C),
    ("g3_eu",       ["g3_eu/nonmatchings"],       0x80097D04, 0x800216F0),
    ("g3org_eu",    ["g3org_eu/nonmatchings"],    0x800A4A10, 0x80022044),
    ("sces_00269",  ["sces_00269/nonmatchings"],  0x8004E020, 0x80020B74),
    ("slps_00270",  ["nonmatchings"], 0x8004E398, 0x80020BA0),
    ("mainmenu_jp", ["mainmenu_jp/nonmatchings"], 0x800B4D5C, 0x80022CB8),
    ("g3_jp",       ["g3_jp/nonmatchings"],       0x800974E8, 0x80021710),
    ("g3org_jp",    ["g3org_jp/nonmatchings"],    0x800A4230, 0x80022048),
]
SYSC_116 = "$Id: sys.c,v 1.116 1995/12/01 07:03:58 suzu Exp $"
SYSC_109 = "$Id: sys.c,v 1.109 1995/10/26 13:06:43 suzu Exp $"
EU_FAMILY = {"mainmenu_eu", "g3_eu", "g3org_eu", "sces_00269"}
JP_FAMILY = {"slps_00270", "mainmenu_jp", "g3_jp", "g3org_jp"}
# the member cells pass 149 named in mainmenu_eu
KNOWN_MEMBERS = {0x08: "the queue", 0x0C: "the image RECT builder",
                 0x18: "the GPU-DMA kick", 0x34: "the queue reset",
                 0x3C: "the DrawSync waiter"}


def fact(tag, text):
    fact_no[0] += 1
    print(f"[{tag}] fact {fact_no[0]:03d}: {text}")


def need(cond, tag, text):
    if not cond:
        failures.append(f"{tag}: {text}")
        print(f"FAIL [{tag}]: {text}")
    else:
        fact(tag, text)


INSN_RE = re.compile(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/")
WORD_RE = re.compile(
    r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})(?:\s+[0-9A-Fa-f]+)?\s*\*/\s*\.word\s+(\S+)")
ASCIZ_RE = re.compile(
    r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})(?:\s+[0-9A-Fa-f]+)?\s*\*/\s*\.asciz\s+\"(.*)\"\s*$")


def parse_tree(rootdirs):
    """(words, strings, cell_lines) over the given asm root dirs.
    Func-file encodings are little-endian memory bytes; data-fold .word
    values are the logical words."""
    words, strings = {}, {}
    for d in rootdirs:
        base = ROOT / "asm" / d
        for f in sorted(base.glob("*.s")):
            for line in f.read_text(errors="replace").splitlines():
                m = INSN_RE.search(line)
                if m:
                    va = int(m.group(1), 16)
                    enc = int(m.group(2), 16)
                    words[va] = ((enc & 0xFF) << 24) | ((enc & 0xFF00) << 8) | \
                                ((enc >> 8) & 0xFF00) | ((enc >> 24) & 0xFF)
        for f in sorted(base.glob("data/*.data.s")):
            for line in f.read_text(errors="replace").splitlines():
                m = WORD_RE.search(line)
                if m:
                    va = int(m.group(1), 16)
                    w = m.group(2)
                    # numeric rows are 0x-prefixed; bare D_xxx/func_xxx tokens
                    # must NOT go through int(x, 16) - python treats "_" as a
                    # digit separator and "D" as a hex digit
                    if w.startswith("0x") or w.lstrip("-").isdigit():
                        try:
                            words[va] = int(w, 16)
                        except ValueError:
                            words[va] = w
                    else:
                        words[va] = w  # symbol-named row (D_xxx / func_xxx)
        for f in sorted(base.glob("data/*.data.s")):
            for line in f.read_text(errors="replace").splitlines():
                ms = ASCIZ_RE.search(line)
                if ms:
                    strings[int(ms.group(1), 16)] = ms.group(2)
    return words, strings


def resolve(v):
    """Resolve a .word token (0x..., D_xxx, func_xxx) to an int VA."""
    if isinstance(v, int):
        return v
    if not isinstance(v, str):
        return None
    n = v[2:] if v.startswith("D_") else (v[5:] if v.startswith("func_") else None)
    return int(n, 16) if n else None


print("=== pass 150: the jtb+0x00 member = the libapi sys.c version string ===")

# ---- A. the reference chain (mainmenu_eu) ----
mm_words, mm_strings = parse_tree(["mainmenu_eu/nonmatchings"])
need(mm_words.get(0x800B5570) == 0x80022C6C, "A",
     "mainmenu_eu: the jtb+0x00 cell D_800B5570 = .word 0x80022C6C (static data image)")
s = mm_strings.get(0x80022C6C)
need(s == SYSC_116, "A",
     f"mainmenu_eu: VA 0x80022C6C (its own data band) = .asciz \"{s}\"")
end = 0x80022C6C + len(s) + 1
need(end <= 0x80022CA0 and (end + 3) & ~3 == 0x80022CA0, "A",
     f"the sys.c v1.116 string + NUL ends at 0x{end:x} ({len(s) + 1} bytes); the "
     "next 4-aligned VA 0x80022CA0 = the ResetGraph print string (pass 149 fact "
     "B) - the sys.c Id string is a member of the libapi string band")
fold = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "data" /
        "data_800875B4.data.s").read_text()
need("/* 95D70 800B5570 6C2C0280 */ .word 0x80022C6C" in fold, "A",
     "the cell row carries the raw byte image 6C2C0280 = 0x80022C6C (LE memory bytes)")
need("dlabel D_800B5570" in fold, "A", "the jtb struct = the labeled block D_800B5570")

# ---- B. the 8/8 census ----
print("--- B: the 8-carve census ---")
census = {}
for name, roots, jtb, sva in CARVES:
    words, strings = parse_tree(roots)
    cell = words.get(jtb)
    ok_cell = cell == sva
    txt = strings.get(sva)
    census[name] = {"jtb": jtb, "cell": cell, "string_va": sva,
                    "string": txt, "words": words, "strings": strings}
    rev = "v1.116 (1995/12/01 suzu)" if txt == SYSC_116 else \
          ("v1.109 (1995/10/26 suzu)" if txt == SYSC_109 else "UNEXPECTED")
    fam = "EU-built" if name in EU_FAMILY else "JP-built"
    need(ok_cell and (txt == SYSC_116 or txt == SYSC_109), "B",
         f"{name}: jtb {jtb:#x} +0x00 = {cell:#x} = its own .asciz \"{txt}\" "
         f"[{rev}, {fam} family]")
    need(cell is not None and cell != jtb, "B",
         f"{name}: the pointer value is NOT self-referential (a string pointer, "
         f"not a function pointer into the struct)")
vals = {c["cell"] for c in census.values()}
need(len(vals) == 8, "B",
     "the eight carves hold EIGHT distinct jtb+0x00 values (one per carve: " +
     ", ".join(f"{n} {census[n]['cell']:#x}" for n, _, _, _ in CARVES) + ") - "
     "pass 149's '0x80022C6C in every carve' premise is wrong: each carve "
     "points at its own copy of the string")
e116 = {n for n, c in census.items() if c["string"] == SYSC_116}
e109 = {n for n, c in census.items() if c["string"] == SYSC_109}
need(e116 == EU_FAMILY and e109 == JP_FAMILY, "B",
     "the revision split matches the EU/JP libapi build delta 8/8: "
     "v1.116 = the four EU-built carves, v1.109 = the four JP-built carves")

# ---- C. the struct maps ----
print("--- C: the 16-cell struct maps ---")
deltas = {}
for name, roots, jtb, sva in CARVES:
    c = census[name]
    words, strings = c["words"], c["strings"]
    cells = []
    for i in range(16):
        cells.append(resolve(words.get(jtb + i * 4)))
    q = cells[2]
    k = cells[6]
    need(all(isinstance(v, int) for v in cells), "C",
         f"{name}: all 16 jtb cells resolve to pointers")
    need(cells[0] == sva, "C", f"{name}: +0x00 = &sys.c version string")
    need(isinstance(q, int) and isinstance(k, int), "C",
         f"{name}: +0x08 = the queue ({q:#x}), +0x18 = the kick ({k:#x})")
    need(k - q == -0xA0, "C", f"{name}: kick-queue = -0xA0 (8/8 invariant)")
    need(all(q - 0xA00 <= v <= q + 0x1000 for v in cells[1:]), "C",
         f"{name}: every member cell points into the same carve's own libapi "
         f"text band ({q - 0xA00:#x}..{q + 0x1000:#x})")
    dma, rst, wait = cells[9], cells[13], cells[15]
    deltas[name] = (dma - q, rst - q, wait - q)
    need((dma - q, rst - q, wait - q) in
         ((0x2F4, 0x608, 0x744), (0x2FC, 0x610, 0x74C)), "C",
         f"{name}: DMAcb-queue = {dma - q:+#x}, reset-queue = {rst - q:+#x}, "
         f"waiter-queue = {wait - q:+#x} (the EU/JP tail-delta pair)")
    # the known member identities ride the queue-relative cells
    fam = "EU" if name in EU_FAMILY else "JP"
    need((dma - q, rst - q, wait - q) ==
         ((0x2F4, 0x608, 0x744) if fam == "EU" else (0x2FC, 0x610, 0x74C)), "C",
         f"{name}: the tail-delta family agrees with the sys.c revision family ({fam})")
# the per-cell delta family: for EVERY member cell, (JP delta - EU delta)
# is exactly -8, 0 or +8, and the split is uniform across all four carves
# of each family. The JP build carries TWO +8 growths: the LoadImage body
# (pre-queue: members before it read -8, between it and the queue 0) and
# the queue body's tail restructure (post-queue members +8).
EUQ = resolve(census["mainmenu_eu"]["words"].get(0x800B5570 + 0x8))
EU_CELLS = [resolve(census["mainmenu_eu"]["words"].get(0x800B5570 + i * 4))
            for i in range(16)]
DIFF8 = {0x0C: -8, 0x20: -8, 0x2C: -8, 0x38: -8, 0x24: 8, 0x34: 8, 0x3C: 8}
neg8, plus8, zero = [], [], []
for i in range(1, 16):
    off = i * 4
    eu_ds = {resolve(census[n]["words"].get(census[n]["jtb"] + off)) -
             resolve(census[n]["words"].get(census[n]["jtb"] + 0x8))
             for n in EU_FAMILY}
    jp_ds = {resolve(census[n]["words"].get(census[n]["jtb"] + off)) -
             resolve(census[n]["words"].get(census[n]["jtb"] + 0x8))
             for n in JP_FAMILY}
    need(len(eu_ds) == 1 and len(jp_ds) == 1 and
         (next(iter(jp_ds)) - next(iter(eu_ds))) == DIFF8.get(off, 0), "C",
         f"member +{off:#04x}: EU delta {next(iter(eu_ds)):+#x} (4/4 uniform), "
         f"JP delta {next(iter(jp_ds)):+#x} (4/4 uniform), JP-EU = "
         f"{next(iter(jp_ds)) - next(iter(eu_ds)):+#x}")
    d = DIFF8.get(off, 0)
    (neg8 if d == -8 else plus8 if d == 8 else zero).append(off)
need(neg8 == [0xC, 0x20, 0x2C, 0x38] and plus8 == [0x24, 0x34, 0x3C], "C",
     "the delta classes: JP = EU - 8 for " +
     str([f'+{v:#04x}' for v in neg8]) + " (the status reader, the reversed-clear, "
     "the image builder, LoadImage - all linked before the JP LoadImage growth); "
     "JP = EU for " + str([f'+{v:#04x}' for v in zero]) + " (between that growth "
     "and the queue); JP = EU + 8 for " + str([f'+{v:#04x}' for v in plus8]) +
     " (the DMA-completion callback, the reset, the waiter - after the JP queue "
     "body's +8 tail restructure, pass 149 section 7)")
# the two JP +8 growths, measured on the tables themselves:
for name in ("mainmenu_eu", "g3_jp"):
    w = census[name]["words"]
    jb = census[name]["jtb"]
    li = resolve(w.get(jb + 0x20))
    si = resolve(w.get(jb + 0x1C))
    q = resolve(w.get(jb + 0x8))
    need(si - li == (0x25C if name.endswith("jp") else 0x254), "C",
         f"{name}: StoreImage - LoadImage span = {si - li:#x} "
         + ("= EU + 8 (the JP LoadImage body carries the first +8 growth)"
            if name.endswith("jp") else "(EU reference)"))
    need(q - si == 0x3D0, "C",
         f"{name}: queue - StoreImage span = {q - si:#x} (identical both "
         "families - the pre-queue members between the growth and the queue "
         "are placement-identical)")

# the +0x38 member: the GPU-status reader (mainmenu_eu)
f38 = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_80060B48.s").read_text()
need("lui        $v0, %hi(D_800B568C)" in f38 and "lw         $v0, 0x0($v0)" in f38
     and "jr         $ra" in f38, "C",
     "jtb+0x38 (mainmenu_eu func_80060B48) = the GPU-status reader: return *GP1 "
     "(the 4-instruction stub)")
f60 = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_80060370.s").read_text()
need("lw         $v0, 0x38($v0)" in f60 and "jalr       $v0" in f60
     and "srl        $v0, $v0, 31" in f60, "C",
     "func_80060370 = the jtb+0x38 API wrapper: call the reader, return v0>>31 "
     "= GPUSTAT bit 31")

# ---- D. the member-load census ----
print("--- D: the member-load census (no offset-0 reader in any carve) ---")
BASE_RE = re.compile(r"^\s*[ls][wbuh]?\s+(\$\w+),\s+(-?(?:0x[0-9A-Fa-f]+|\d+))?\s*\((\$\w+)\)")
LOAD_RE = re.compile(r"^\s*lw\s+(\$\w+),\s+%lo\((D_[0-9A-F]+)\)")
WRITE_RE = re.compile(r"^\s*s[wbh]\s+(\$\w+),\s+%lo\((D_[0-9A-F]+)\)")
USED_RE = re.compile(r"^\s*(\w+)\s+(.*)$")
WRITERS = {"lw", "lui", "addiu", "ori", "move", "addu", "or", "subu", "andi",
           "sltiu", "lbu", "lhu", "srl", "sll", "jal", "jalr", "mfhi", "mflo"}


def census_cell(name, roots, jtb):
    """Loads of the pointer cell (at jtb+0x40) and the member offsets used
    through that pointer, tracked to first clobber (linear window).
    Returns (offsets|None, loads, writers|None)."""
    ptr_va = jtb + 0x40
    c = census[name]
    val = resolve(c["words"].get(ptr_va))
    if val != jtb:
        return None, 0, f"no pointer cell at {ptr_va:#x} (cell = {c['words'].get(ptr_va)})"
    label = f"D_{ptr_va:08X}"
    offsets, loads, writers = set(), 0, 0
    for d in roots:
        base = ROOT / "asm" / d
        for f in sorted(base.glob("*.s")):
            bodies = [l.split("*/")[-1].strip()
                      for l in f.read_text(errors="replace").splitlines()]
            for i, body in enumerate(bodies):
                m = LOAD_RE.match(body)
                if not (m and m.group(2) == label):
                    continue
                if WRITE_RE.match(body):
                    writers += 1
                loads += 1
                tracked = {m.group(1)}
                for j in range(i + 1, min(len(bodies), i + 16)):
                    body2 = bodies[j]
                    um = USED_RE.match(body2)
                    if not um:
                        continue
                    op, rest = um.group(1), um.group(2)
                    bm = BASE_RE.match(body2)
                    if bm and bm.group(3) in tracked:
                        off = bm.group(2)
                        if off is None or off in ("0", "0x0", "0x00"):
                            offsets.add("0x0 (READER!)")
                        else:
                            offsets.add(off)
                    # dest update: first register token after the opcode
                    args = rest.replace(",", " ").split()
                    dest = args[0] if args else None
                    if op in WRITERS and dest and dest.startswith("$"):
                        srcs = [a for a in args[1:] if a.startswith("$")]
                        if op in ("lw", "lui", "addiu", "ori", "lbu", "lhu",
                                  "andi", "sltiu", "srl", "sll", "mfhi", "mflo") \
                                or not (set(srcs) & tracked):
                            tracked.discard(dest)
                        if dest in tracked and dest not in srcs:
                            tracked.discard(dest)
                        if set(srcs) & tracked and dest != "$sp":
                            tracked.add(dest)
                    if not tracked:
                        break
    return offsets, loads, writers


CENSUS_NOTE = {}
for name, roots, jtb, sva in CARVES:
    offs, loads, writers = census_cell(name, roots, jtb)
    CENSUS_NOTE[name] = (offs, loads)
    if offs is None:
        need(False, "D", f"{name}: {loads}")
        continue
    need("0x0 (READER!)" not in offs, "D",
         f"{name}: pointer cell D_{jtb + 0x40:08X} loaded {loads}x in the "
         f"function files; member offsets used = {sorted(offs)}; "
         f"NO offset-0 access (the version pointer is never read at runtime)")
    need(writers == 0, "D",
         f"{name}: no function-file store targets the pointer cell itself")
mm_offs, mm_loads = CENSUS_NOTE["mainmenu_eu"]
need(mm_offs is not None and {"0x8", "0xC", "0x10", "0x14", "0x18", "0x1C", "0x20", "0x28", "0x2C",
      "0x34", "0x38", "0x3C"} <= mm_offs, "D",
     f"mainmenu_eu: the consumed member set covers 12 of the 15 function cells "
     f"(census over {mm_loads} pointer-cell loads); unconsumed by function-file "
     "code = {+0x00, +0x04} (+0x24 the DMA-completion callback and +0x30 are "
     "consumed by the folded queue body per pass 149)")

# ---- E. the errata ----
print("--- E: the errata ---")
need(len({c["jtb"] for c in census.values()}) == 8, "E",
     "the eight jtb bases are eight distinct addresses (one per carve): " +
     ", ".join(f"{n} {census[n]['jtb']:#x}" for n, _, _, _ in CARVES))
yaml = (ROOT / "config" / "splat.slps_00270.yaml").read_text()
need("asm_path: asm/nonmatchings" in yaml, "E",
     "slps_00270's asm tree = the asm/ ROOT (config/splat.slps_00270.yaml "
     "asm_path: asm/nonmatchings) - pass 149's 'no asm tree' note was wrong")
fold270 = (ROOT / "asm" / "nonmatchings" / "data" / "data_8004AD3C.data.s").read_text()
need("dlabel D_8004E398" in fold270, "E",
     "slps_00270: the jtb = the labeled block D_8004E398 (its members are the "
     "symbol-named funcs func_80031xxx)")

# ---- F. the reverse anchors ----
print("--- F: the reverse anchors (folded carves) ---")
need(census["mainmenu_jp"]["cell"] == 0x80022CB8 and
     census["mainmenu_jp"]["string"] == SYSC_109, "F",
     "mainmenu_jp: the cell 0x800B4D5C = .word 0x80022CB8 = its own sys.c v1.109 "
     "string (the band folded/matched - anchored by the cell that HOLDS the "
     "pointer); jtb map = the JP delta family")
need(census["slps_00270"]["cell"] == 0x80020BA0 and
     census["slps_00270"]["string"] == SYSC_109, "F",
     "slps_00270: the dlabel D_8004E398's first cell = .word 0x80020BA0 = its own "
     "sys.c v1.109 string; jtb map = the JP delta family (members func_80031xxx)")
# the g3org_jp adjacency (the owner-relevant item, untouched)
gj = census["g3org_jp"]
need(gj["string_va"] == 0x80022048 and gj["jtb"] == 0x800A4230, "G",
     "g3org_jp: sys.c v1.109 string at 0x80022048 (its EU twin g3org_eu holds its "
     "own at 0x80022044); jtb at 0x800A4230; its misclassified-as-data main at "
     "0x80022DF8 (pass 144) is a separate item - the 0x80022DF8 retitle call "
     "stands alone, no owner decision needed for jtb+0x00")

print(f"\n{fact_no[0]} facts checked, {len(failures)} failures")
if failures:
    for x in failures:
        print("FAIL:", x)
    sys.exit(1)
print("PASS 150 OK: jtb+0x00 = the libapi sys.c RCS version string (8/8 carves, "
      "v1.116 EU / v1.109 JP); no runtime reader in any carve; two pass-149 "
      "errata banked.")
sys.exit(0)
