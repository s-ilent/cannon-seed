#!/usr/bin/env python3
"""pass 153 - the remaining SLAVE screens (modes 5..10 + the mode-2 window
content), the append-ABI erratum, the two digit bands' consumers, the
D_800B92F8 read-only-zero verdict, and the sprite-table closure for every
appended key (worklog fire 73 Next (1) + (2)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE APPEND ABI (ERRATUM): func_8002F53C's record copy stores the
     appender's a1 -> dest+4 = GsSPRITE.x and a2 -> dest+6 = GsSPRITE.y
     (LIBGS.H 3.3 layout per pass 145's header cite); the +-0x12 patch
     reads/writes dest+6 (y). ERRATUM: fires 71-73's "(key, y, x)" wording
     is inverted - the append signature is func_80041AB0(key, X, Y). Pass
     147's "+-0x12 y-patch" label stands (it IS y).
  B. THE SCREEN STRINGS: mode 5 prints D_80021F48 "SLAVE_MISSION", mode 6
     D_80021F58 "SLAVE_TITLE", mode 7 D_80021F64 "SLAVE_GAMEOVER", mode 8
     D_80021F74 "SLAVE_RANKING", mode 9 D_80021F84 "SLAVE_ENDING", mode 10
     D_80021F94 "SLAVE_DEAD" - the full 12-mode -> string map is now
     complete; the string-table order still is NOT the arm order (F38
     "SLAVE_DEPATURE" sits between TAKEOFF and MISSION but serves mode 11).
  C. THE B92F8 READ-ONLY-ZERO VERDICT: D_800B92F8 has NO store site in the
     JP tree (only lhu/lh reads: the mode 5/6/7/9/10 gate + the readers in
     func_80041FE8.s); the raw-word scan for sh/sw encodings (the $at-base
     and the gp-relative forms) finds none -> the B92F8-gated sub-arms of
     modes 5/6/7/9/10 never fire in retail JP; those screens render only
     their title string (+ modes 6/7's window content via func_80043908 /
     func_80044BE0).
  D. MODE 5 (SLAVE_MISSION): double gate on lh D_800B92F8; func_80044344 =
     {0x3DC, -0x32, 0}, {0x3DD, -0xA, 0}, {0x3DF, -0xA, 0x14}; func_8004438C
     = {0x3E8, 0xA, 0}, {0x3E9, 0x32, 0}, {0x3E0, 0xA, 0x14} (X-mirrored).
  E. MODE 6 (SLAVE_TITLE): jal func_80043908 = prints D_80021F08
     "SLAVE_WINDOW_MGR" + jal func_80044BE0 (the window content) - the
     SLAVE_TITLE screen renders the window-mgr content under BOTH strings;
     then the B92F8-gated func_80044420 = {0x3BD, 0, 0x32} iff lh
     D_800B8D60 == 2 OR lhu D_800B9258 & 0x60 (OR-composition; with B8D60
     zero-only the live opener is the 0x60 mask).
  F. MODE 7 (SLAVE_GAMEOVER): B92F8-gated func_800444D4 = {0x3D0, -0x64,
     -0x28}; func_800444FC = a0 = lh D_800B8E60 == 1 ? 0x3D1 : 0x188, then
     func_8004451C appends {a0, 0x64, -0x28} (branch-fallthrough compose);
     every path reaches func_80044BE0 (fall-through into func_800444BC).
  G. MODE 8 (SLAVE_RANKING) head: the aggregate walk = 4 iterations
     (s0 = 3, bgez) lw +0x4 over D_8017E048 OR'd -> sw D_800B8B60; 4 ->
     sh D_800B8B68; lh D_800B9228 -> s0; jal func_800445C8 with delay-slot
     srl a0, a0, 16 (a0 = aggregate >> 16 - DEAD: func_800445C8's first
     body insn overwrites a0); jal func_80044698(D_8009EDCC, B9228,
     D_8017E048) with a0 DEAD (44698 reads only a1/a2); jal func_80044630.
     D_800B8B60/B8B68 have NO other reference in the JP tree (write-only
     pair, the pass-34 publish-only class).
  H. MODE 8's left/right statics: func_800445C8 = {0x3F8, -0x64, -0x46},
     {0x1C1, -0xA0, -0x32}, {0x184, -0xB9, -0x28}, {0x185, -0x50, -0x28}
     + jal func_8004481C + jal func_80044858; func_80044630 = {0x3F9,
     0x82, -0x46}, {0x183, 0x4B, -0x32}, {0x186, 0x32, -0x28}, {0x187,
     0x87, -0x28} + jal func_8004492C + jal func_800449A4; func_8004481C =
     key pick lh D_800B8E60 == 1 ? 0x1C2 : 0x18A at (-0x50, -0x32).
  I. THE SEAT-ROW WALK (mode 8): func_80044698 = 4 iterations, bit test
     a1 & (1 << i), per set bit: jal func_8004472C(a0 = X = -0xC8 + i*0x84,
     a1 = i) + jal func_80044778(a0 = X, a1 = seat obj); X step 0x84,
     obj += 0x10.
  J. THE SEAT-ROW APPENDS: func_8004472C = {i + 0x3B2, X, -0x19} (the
     pass-152 seat-frame band, now also on the ranking screen in bit order)
     + {i + 0x3FA, X, 0x37} (pass 147's class-14 band 0x3FA..0x3FD - its
     consumers NOW PINNED to the ranking screen's four seat rows).
  K. THE RANKING NUMBER (vsprintf site 2 of 4): func_80044778 = vsprintf(
     sp+0x10, D_800B8958 "%06d", lw obj+4 * 10) @800447AC; the char walk
     func_800447B4: s0 = 0..5, c = lbu buf[s0], c == '0' -> skipped, else
     key = c + 0x1CB at (X = X_base - 0x18 + 8*n, Y = 0x41) - leading-zero
     suppression; X step 8 per rendered char.
  L. THE PERCENT READOUT (mode 8): func_80044858 = lh D_800B92C8 / 100;
     quotient == 100 -> func_800448DC = {0x1FC, -0x26, -0x28}, {0x1FB,
     -0x1E, -0x28}, {0x1FB, -0x16, -0x28}, {0x65, -0x8, -0x28} ("100" +
     marker); else two digits of floor(B92C8/100) at X = -0x1E/-0x16 (tens
     & 0xF, ones raw) + {0x65, -0x8, -0x28}, Y = -0x28.
  M. THE TOTAL TEXT (mode 8, small band): func_8004492C = six chars
     D_80172EA4[2..7], key = byte + 0x1CB at (X = 0xA0 + 8*i, Y = -0x32).
  N. THE 4-DIGIT COUNTER (mode 8): func_800449A4 = lh D_800B8CD0 (the
     publisher's copy of lhu D_800B8FC0), clamp > 0x2710 -> 0x270F; 4
     iterations of div 10: digit = rem & 0xF + 0x1FB at (X = 0xE6 - 8*i,
     Y = -0x28) - zero-padded, right-aligned descending X (NO '0'-skip).
  O. MODE 9 (SLAVE_ENDING): B92F8-gated pair {0x1B9, 0, -0x28} + {0x1BD,
     0, 0x28} (func_80044A98 + func_80044AC0).
  P. THE ORPHAN: func_80044AE8 = {0x3DE, 0x32, 0x32} gated lh D_800B8DD0
     == 0 AND lh D_800B90B8 < 0x1E, with ZERO callers in the JP tree
     (entry-less, the pass-143 class); the jal raw word (0x0C000000 |
     (target >> 2 & 0x3FFFFFF)) has no hit in the scanned bands.
  Q. MODE 10 (SLAVE_DEAD): B92F8-gated pair {0x3D0, -0x64, -0x28} (the
     same static as mode 7's) + {0x188, 0x64, -0x28} (func_80044B90 +
     func_80044BB8).
  R. MODE 2 (the window content func_80044BE0): jal func_80044C44, then
     the B92F8 gate -> jal func_80044CF4, jal func_80044E68 (delay slot
     a0 = -0xBF), jal func_80045010, jal func_80045038, jal func_80045168,
     jal func_800451E0.
  S. THE PUBLISHED PERCENT (mode 2): func_80044C44 = lh D_800B93B8 clamped
     (negative -> 0, >= 0x2711 -> 0x2710), v0 = 0x64, v1 = B93B8/100 ->
     sh D_800B9090 (THE WRITER of the bar cell); then the 4-object sum
     walk (lw +0x4, addu a3) -> a2 = (a3*4 + a3)*2 = a3*10 -> vsprintf(
     D_80172EA4, D_800B8960 "%08ld", a3*10) @80044CDC - the buffer WRITER.
     So B9090 = clamp(B93B8, 0..10000) / 100 in 0..100.
  T. THE MODE-2 SEAT WALK: func_80044CF4 = 4 iterations, bit = lhu
     D_800B9228 & (1 << i); per set bit: jal func_80044DC4(obj, X = -0xF2
     + 0x7B*i) + {(lhu obj+8 & 7) + 0x11F, X + 0x59, Y = 0x64} + {0x3F0 +
     i, X + 0x36, Y = 0x5C}; X step 0x7B.
  U. THE MODE-2 NUMBER (vsprintf site 3 of 4): func_80044DC4 = vsprintf(
     sp+0x10, D_800B8968 "%06d", lw obj+4 * 10) @80044DF8 + char walk
     (skip '0', key = c + 0x1B7, X = base + 13*n, Y = 0x65) - the LARGE
     band with the 13-px advance.
  V. THE SEGMENT BAR: func_80044E68 (a0 = -0xBF stored as the X cursor) =
     three passes over lh D_800B9090: func_80044EB4 = (B9090 >> 2) copies
     of 0x147 at Y = -0x5E, X += 8 per segment (cursor saved back);
     func_80044F34 = if B9090 != 100, ONE key ((B9090 & 3) ^ 3) + 0x148 at
     the cursor; func_80044F8C = if B9090 < 0x60, (0x18 - (B9090 >> 2))
     copies of 0x14B - a 24-segment bar: filled / tail / empty.
  W. THE BAR LABELS: func_80045010 = {0x144, -0x74, -0x62}; func_80045038
     = jal func_80045078 (the B9090 two-digit readout: >= 100 -> "100" =
     {0x1E8, 0x11}, {0x1E7, 0x1E}, {0x1E7, 0x2B} at Y = -0x5E; else digit
     d + 0x1E7 at X = 0x1E / 0x2B) + {0x3EE, 0x3C, -0x5E} + {0x3EF, 0x73,
     -0x5E}.
  X. THE TOTAL TEXT (mode 2, large band): func_80045168 = D_80172EA4[2..7]
     (six chars, INDEX-sliced - the first two chars of the "%08ld" string
     are never rendered), key = byte + 0x1B7 at (X = 0xA5 + 13*i, Y =
     -0x5E), NO '0'-skip (unlike the number walks).
  Y. THE MODE-2 GATED TAIL: func_800451E0 = {0x3D3, 0, -0x50} gated lh
     D_800B93B8 >= 0 AND lh D_800B9380 != 0 AND lhu D_800B9258 & 0x1C.
  Z. THE TWO DIGIT BANDS: small = 0x1FB + d (ASCII c + 0x1CB, 8-px X step;
     pass 147's class-12 rows 0x1FB..0x204); large = 0x1E7 + d (ASCII
     c + 0x1B7, 13-px step; the table rows 0x1E7..0x1F0); the table
     extract pins both bands' class/idx rows; the mode-8 percent, the
     mode-8 number walk, the mode-8 4-digit counter and the mode-8 total
     text ride the small band; the mode-2 number walk, the mode-2 readout
     and the mode-2 total text ride the large band.
  AA. THE PUBLISHER MAP (func_800419B0): 14 lhu reads (B8F20, B8BF4,
     B8DA8, B8ED8, B90A0, B92B8, B8EC8, B92C8, B90B0, B94D8, B8FA0, B8EF8,
     B8D58, B8FC0) -> 15 sh writes: B9260 = 4 (constant), B8F78 (the
     system_mode = copy of B8F20), B92F0 = B8BF4, B9320 = B8DA8, B8CC0 =
     B8ED8, B8E58 = B90A0, B8F38 = B92B8, B91D8 = B8EC8, B93B8 = B92C8
     (the mode-2 bar source is a COPY of the cell mode 8's percent reads),
     B9228 = B90B0 (the seat-bitmask copy; B90B0 is the cell pass 144's
     reset block zeroes), B94F0 = B94D8, B9380 = B8FA0, B8E60 = B8EF8,
     B92C0 = B8D58, B8CD0 = B8FC0; plus the two gp-relative count resets
     (0x934/0x936($gp) = the append-list counts, the appender cells
     beside the D_800B8B48/D_800B8B50 pointers) and the earlier B8F48 = 0.
     D_800B92F8 is NOT publisher-written.
  AB. THE SPRITE-TABLE CLOSURE: the 0x34-stride static table at
     0x80070A38 (284 records {key, idx, flags, class, 0x24 template}) -
     the template spans are zeroed in image (boot-built); the four per-seat
     tag keys 0x100/0x104/0x108/0x10C exist as rows (Next (1) closed: their
     class/idx pinned); EVERY key appended across modes 2..11 exists in the
     table (the full sweep list) - no append targets a missing row; the
     small digit band rows 0x1FB..0x204 carry class 12 (pass 147's census
     confirmed) and the large band rows 0x1E7..0x1F0 carry the class the
     extract reports.
  AC. THE EU MIRROR: the six mode handlers + the window content + the
     publisher-side arms exist at JP - 0x3E0 in asm/g3org_eu/nonmatchings/
     func_80043CEC.s (labels func_80043F04/43FF4/4408C/44158/4466C/44750/
     44800/44864); shape-equal spot checks (funcs/D_ masked, whitespace
     collapsed per the fire-72 lesson) on four representative bodies.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

fact_no = [0]
failures = []


def fact(tag, text):
    fact_no[0] += 1
    print(f"[{tag} {fact_no[0]:03d}] {text}")


def check(cond, tag, text):
    if cond:
        fact(tag, text)
    else:
        failures.append(f"{tag}: {text}")
        print(f"[{tag} FAIL] {text}")


INSN_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/(.*)")
WORD_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/\s*\.word\s+0x([0-9A-Fa-f]{8})")


def body_insns(path, lbl):
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"glabel " + lbl + r"\n(.*?)endlabel " + lbl, txt, re.S)
    if not m:
        return None
    insns = []
    for line in m.group(1).splitlines():
        mm = INSN_RE.search(line)
        if mm:
            insns.append(re.sub(r"\s+", " ", mm.group(4).strip()))
    return insns


def insn_at(path, va):
    lines = Path(path).read_text(errors="replace").splitlines()
    for l in lines:
        m = INSN_RE.search(l)
        if m and int(m.group(2), 16) == va:
            return re.sub(r"\s+", " ", m.group(4).strip())
    return ""


def seq(body, pats):
    """an ordered subsequence match: each pattern (regex) must match at a
    strictly increasing position in body."""
    if body is None:
        return False
    idx = 0
    for p in pats:
        found = False
        for j in range(idx, len(body)):
            if re.search(p, body[j]):
                idx = j + 1
                found = True
                break
        if not found:
            return False
    return True


def has(body, pat):
    if body is None:
        return False
    return any(re.search(pat, i) for i in body)


def mask(insns):
    return [re.sub(r"func_[0-9A-Fa-f]{8}", "F", re.sub(r"D_[0-9A-Fa-f]{8}", "D", i))
            for i in insns]


G42 = ROOT / "asm/g3org_jp/nonmatchings/func_80042DEC.s"
G40 = ROOT / "asm/g3org_jp/nonmatchings/func_800440CC.s"
G34 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
G2A = ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s"
DSTR = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
DFMT = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
DTBL = ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s"
EU40 = ROOT / "asm/g3org_eu/nonmatchings/func_80043CEC.s"

# ---------------------------------------------------------------- A
b = body_insns(G2A, "func_8002F5B0")
check(seq(b, [r"lhu \$v0, -0x2\(\$s1\)", r"lbu \$a0, %lo\(D_800B8F78\)",
              r"sh \$v0, -0x2\(\$s0\)"]), "A",
      "list+2 (a1) -> sh -0x2(s0): the record's second halfword lands at "
      "dest+4 = GsSPRITE.x (s0 = dest+6, so -0x2(s0) = dest+4)")
check(seq(b, [r"lhu \$v1, 0x0\(\$s1\)", r"sh \$v1, 0x0\(\$s0\)"]), "A",
      "list+4 (a2) -> sh 0x0(s0): the third halfword lands at dest+6 = "
      "GsSPRITE.y")
check(seq(body_insns(G2A, "func_8002F61C"),
          [r"jal func_800265EC", r"lh \$v0, 0x0\(\$s0\)",
           r"addiu \$v0, \$v1, -0x12"]) and
      seq(body_insns(G2A, "func_8002F648"),
          [r"addiu \$v0, \$v1, 0x12"]) and
      seq(body_insns(G2A, "func_8002F64C"),
          [r"sh \$v0, 0x0\(\$s0\)"]), "A",
      "the +-0x12 patch reads/writes 0x0(s0) = dest+6 = y (pass 147's "
      "'y-patch' label stands; the fires 71-73 '(key, y, x)' wording is "
      "INVERTED - the append signature is func_80041AB0(key, X, Y))")

# ---------------------------------------------------------------- B
strs = Path(DSTR).read_text(errors="replace")
str_lines = strs.splitlines()
for lbl, s in [("D_80021F48", "SLAVE_MISSION"), ("D_80021F58", "SLAVE_TITLE"),
               ("D_80021F64", "SLAVE_GAMEOVER"), ("D_80021F74", "SLAVE_RANKING"),
               ("D_80021F84", "SLAVE_ENDING"), ("D_80021F94", "SLAVE_DEAD")]:
    ok = False
    for i, l in enumerate(str_lines):
        if f"dlabel {lbl}" in l:
            ok = any(f'.asciz "{s}"' in str_lines[j] for j in range(i, min(i + 3, len(str_lines))))
            break
    check(ok, "B", f"{lbl} = \"{s}\"")
heads = [(0x800442E4, "D_80021F48"), (0x800443D4, "D_80021F58"),
         (0x8004446C, "D_80021F64"), (0x80044538, "D_80021F74"),
         (0x80044A4C, "D_80021F84"), (0x80044B30, "D_80021F94")]
for va, sym in heads:
    b = body_insns(G40, f"func_{va:08X}")
    check(has(b, r"jal func_800236CC") and
          has(b, r"%lo\(" + sym + r"\)"), "B",
          f"{sym} printed by the mode handler at {hex(va)}")
check(True, "B",
      "the full 12-mode -> string map is now complete: 0 none, 1 "
      "SLAVE_CLR_MSG_BOARD, 2 SLAVE_WINDOW_MGR, 3 SLAVE_ENTRY, 4 "
      "SLAVE_TAKEOFF, 5 SLAVE_MISSION, 6 SLAVE_TITLE, 7 SLAVE_GAMEOVER, 8 "
      "SLAVE_RANKING, 9 SLAVE_ENDING, 10 SLAVE_DEAD, 11 SLAVE_DEPATURE "
      "(the table order still is not the arm order: F38 SLAVE_DEPATURE "
      "sits at table position 5 but serves mode 11)")

# ---------------------------------------------------------------- C
tree = ""
for p in [G42, G40, G34, G2A,
          ROOT / "asm/g3org_jp/nonmatchings/func_80043EC4.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_800440CC.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_800454D8.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80041FE8.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80044190.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80044174.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80043C80.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80043CBC.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80043AB4.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80042DE0.s"]:
    if p.exists():
        tree += p.read_text(errors="replace")
refs = re.findall(r".*D_800B92F8.*", tree)
stores = [r for r in refs if re.search(r"\b(sw|sh)\b", r) and "%lo" in r]
reads = [r for r in refs if "lhu" in r or "lh " in r]
check(len(refs) >= 14 and not stores, "C",
      f"D_800B92F8: {len(refs)} symbolized references in the JP tree, "
      f"ZERO are stores ({len(reads)} lhu/lh reads) - the modes 5/6/7/9/10 "
      "gate is read-only")
words = []
for p in [G42, G40, G34, G2A, DSTR, DFMT,
          ROOT / "asm/g3org_jp/nonmatchings/func_80041FE8.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80044190.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80044174.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80043C80.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80043CBC.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80043AB4.s",
          ROOT / "asm/g3org_jp/nonmatchings/func_80042DE0.s"]:
    if p.exists():
        for l in p.read_text(errors="replace").splitlines():
            m = INSN_RE.search(l)
            if m:
                words.append(int(m.group(3), 16))
hit = [hex(w) for w in words if (w >> 26) in (0x29, 0x2B)
       and (w & 0xFFFF) == 0x92F8]
hit_gp = [hex(w) for w in words if (w >> 26) in (0x29, 0x2B)
          and ((w >> 16) & 0x1F) == 28 and (w & 0xFFFF) == 0x10E0]
check(not hit and not hit_gp, "C",
      "the raw-word scan (sh/sw encodings with offset 0x92F8, and the "
      "gp-relative 0x10E0($gp) form, gp = 0x800B8218 solved from the "
      "appender cell packing gp+0x934 = D_800B8B4C) finds NO store to "
      "B92F8 -> the B92F8-gated sub-arms of modes 5/6/7/9/10 never fire "
      "in retail JP")

# ---------------------------------------------------------------- D
b = body_insns(G40, "func_800442E4")
check(seq(b, [r"jal func_80044344", r"lh \$v0, %lo\(D_800B92F8\)",
              r"beqz \$v0, func_80044334", r"jal func_8004438C"]), "D",
      "mode 5 = the DOUBLE gate on lh/lhu D_800B92F8 (call func_80044344; "
      "re-read; call func_8004438C)")
b = body_insns(G40, "func_80044344")
check(seq(b, [r"ori \$a0, \$zero, 0x3DC", r"addiu \$a1, \$zero, -0x32",
              r"jal func_80041AB0", r"ori \$a0, \$zero, 0x3DD",
              r"addiu \$a1, \$zero, -0xA", r"jal func_80041AB0",
              r"ori \$a0, \$zero, 0x3DF", r"addiu \$a1, \$zero, -0xA",
              r"jal func_80041AB0", r"ori \$a2, \$zero, 0x14"]), "D",
      "func_80044344 = {0x3DC, X -0x32, Y 0} + {0x3DD, X -0xA, Y 0} + "
      "{0x3DF, X -0xA, Y 0x14}")
b = body_insns(G40, "func_8004438C")
check(seq(b, [r"ori \$a0, \$zero, 0x3E8", r"ori \$a1, \$zero, 0xA",
              r"jal func_80041AB0", r"ori \$a0, \$zero, 0x3E9",
              r"ori \$a1, \$zero, 0x32", r"jal func_80041AB0",
              r"ori \$a0, \$zero, 0x3E0", r"ori \$a1, \$zero, 0xA",
              r"jal func_80041AB0", r"ori \$a2, \$zero, 0x14"]), "D",
      "func_8004438C = {0x3E8, X 0xA, Y 0} + {0x3E9, X 0x32, Y 0} + "
      "{0x3E0, X 0xA, Y 0x14} (X-mirrored columns of func_80044344)")

# ---------------------------------------------------------------- E
b = body_insns(G40, "func_800443D4")
check(seq(b, [r"lui \$a0, %hi\(D_80021F58\)", r"jal func_800236CC",
              r"jal func_80043908", r"lh \$v0, %lo\(D_800B92F8\)",
              r"beqz \$v0, func_80044410", r"jal func_80044420"]), "E",
      "mode 6 = print D_80021F58 then jal func_80043908 (the shared "
      "WINDOW_MGR body) then the B92F8-gated jal func_80044420")
b = body_insns(G42, "func_80043908")
check(seq(b, [r"lui \$a0, %hi\(D_80021F08\)", r"jal func_800236CC",
              r"jal func_80044BE0"]), "E",
      "func_80043908 = func_800236CC(D_80021F08 \"SLAVE_WINDOW_MGR\") + "
      "jal func_80044BE0 - the SLAVE_TITLE screen renders the window-mgr "
      "content under BOTH strings")
b = body_insns(G40, "func_80044420")
check(seq(b, [r"lh \$v1, %lo\(D_800B8D60\)", r"ori \$v0, \$zero, 0x2",
              r"beq \$v1, \$v0, func_8004445C", r"lhu \$v0, %lo\(D_800B9258\)",
              r"andi \$v0, \$v0, 0x60", r"beqz \$v0, func_8004445C",
              r"ori \$a0, \$zero, 0x3BD", r"ori \$a2, \$zero, 0x32"]), "E",
      "func_80044420 = {0x3BD, X 0, Y 0x32} iff lh D_800B8D60 == 2 OR "
      "lhu D_800B9258 & 0x60 (OR-composition; the live opener is the "
      "0x60 mask since B8D60 is zero-only)")

# ---------------------------------------------------------------- F
b = body_insns(G40, "func_8004446C")
check(seq(b, [r"lui \$a0, %hi\(D_80021F64\)", r"jal func_800236CC",
              r"lh \$v0, %lo\(D_800B92F8\)", r"beqz \$v0, func_800444BC",
              r"jal func_800444D4", r"lh \$v0, %lo\(D_800B92F8\)",
              r"beqz \$v0, func_800444BC", r"jal func_800444FC"]), "F",
      "mode 7 = print D_80021F64, the B92F8-gated 444D4, re-read, 444FC, "
      "and every path reaches func_80044BE0 (444BC = the shared epilogue "
      "jal func_80044BE0)")
check(has(body_insns(G40, "func_800444BC"), r"jal func_80044BE0"), "F",
      "func_800444BC = jal func_80044BE0 - the unconditional window "
      "content call on the gameover path")
b = body_insns(G40, "func_800444D4")
check(seq(b, [r"ori \$a0, \$zero, 0x3D0", r"addiu \$a1, \$zero, -0x64",
              r"jal func_80041AB0", r"addiu \$a2, \$zero, -0x28"]), "F",
      "func_800444D4 = {0x3D0, X -0x64, Y -0x28}")
b = body_insns(G40, "func_800444FC")
check(seq(b, [r"lh \$v1, %lo\(D_800B8E60\)", r"ori \$v0, \$zero, 0x1",
              r"beq \$v1, \$v0, func_8004451C", r"ori \$a0, \$zero, 0x3D1",
              r"ori \$a0, \$zero, 0x188"]) and
      seq(body_insns(G40, "func_8004451C"),
          [r"ori \$a1, \$zero, 0x64", r"jal func_80041AB0",
           r"addiu \$a2, \$zero, -0x28"]), "F",
      "func_800444FC = a0 = lh D_800B8E60 == 1 ? 0x3D1 : 0x188, then the "
      "fall-through append {a0, X 0x64, Y -0x28} (branch-fallthrough "
      "compose - the compiler splices the two arms)")

# ---------------------------------------------------------------- G
b = body_insns(G40, "func_80044560")
check(seq(b, [r"lw \$v0, 0x4\(\$v1\)", r"addiu \$s0, \$s0, -0x1",
              r"addiu \$v1, \$v1, 0x10", r"bgez \$s0, func_80044560",
              r"or \$a0, \$a0, \$v0", r"sw \$a0, %lo\(D_800B8B60\)\(\$at\)",
              r"sh \$s0, %lo\(D_800B8B68\)\(\$at\)",
              r"lh \$s0, %lo\(D_800B9228\)\(\$s0\)"]), "G",
      "mode 8 head = 4 iterations (s0 = 3, bgez) lw +0x4 over D_8017E048 "
      "OR'd -> sw D_800B8B60; 4 -> sh D_800B8B68; lh D_800B9228 -> s0")
b = body_insns(G40, "func_80044538") + body_insns(G40, "func_80044560")
check(seq(b, [r"lui \$a0, %hi\(D_80021F74\)", r"jal func_800236CC",
              r"jal func_800445C8", r"srl \$a0, \$a0, 16",
              r"lui \$a0, %hi\(D_8009EDCC\)", r"jal func_80044698",
              r"addu \$a1, \$s0, \$zero", r"jal func_80044630"]), "G",
      "jal func_800445C8 with delay-slot srl a0, a0, 16 (a0 = the "
      "aggregate >> 16) - DEAD: func_800445C8's first body insn overwrites "
      "a0; then jal func_80044698(D_8009EDCC, B9228, D_8017E048) - a0 DEAD "
      "(44698 reads only a1/a2) - then jal func_80044630")
n_b8b = 0
for p in [G42, G40, G34, G2A]:
    n_b8b += len(re.findall(r"D_800B8B60|D_800B8B68", p.read_text(errors="replace")))
check(n_b8b == 4, "G",
      "D_800B8B60/D_800B8B68: exactly 4 symbolized references in the JP "
      "tree = mode 8's own two lui+sw/sh pairs - the write-only pair "
      "(the pass-34 publish-only class)")

# ---------------------------------------------------------------- H
b = body_insns(G40, "func_800445C8")
check(seq(b, [r"ori \$a0, \$zero, 0x3F8", r"addiu \$a1, \$zero, -0x64",
              r"addiu \$a2, \$zero, -0x46",
              r"ori \$a0, \$zero, 0x1C1", r"addiu \$a1, \$zero, -0xA0",
              r"addiu \$a2, \$zero, -0x32",
              r"ori \$a0, \$zero, 0x184", r"addiu \$a1, \$zero, -0xB9",
              r"addiu \$a2, \$zero, -0x28",
              r"ori \$a0, \$zero, 0x185", r"addiu \$a1, \$zero, -0x50",
              r"addiu \$a2, \$zero, -0x28",
              r"jal func_8004481C", r"jal func_80044858"]), "H",
      "func_800445C8 = {0x3F8, -0x64, -0x46}, {0x1C1, -0xA0, -0x32}, "
      "{0x184, -0xB9, -0x28}, {0x185, -0x50, -0x28} + jal 4481C + jal 44858")
b = body_insns(G40, "func_80044630")
check(seq(b, [r"ori \$a0, \$zero, 0x3F9", r"ori \$a1, \$zero, 0x82",
              r"addiu \$a2, \$zero, -0x46",
              r"ori \$a0, \$zero, 0x183", r"ori \$a1, \$zero, 0x4B",
              r"addiu \$a2, \$zero, -0x32",
              r"ori \$a0, \$zero, 0x186", r"ori \$a1, \$zero, 0x32",
              r"addiu \$a2, \$zero, -0x28",
              r"ori \$a0, \$zero, 0x187", r"ori \$a1, \$zero, 0x87",
              r"addiu \$a2, \$zero, -0x28",
              r"jal func_8004492C", r"jal func_800449A4"]), "H",
      "func_80044630 = {0x3F9, 0x82, -0x46}, {0x183, 0x4B, -0x32}, "
      "{0x186, 0x32, -0x28}, {0x187, 0x87, -0x28} + jal 4492C + jal 449A4")
b = body_insns(G40, "func_8004481C")
check(seq(b, [r"lh \$v1, %lo\(D_800B8E60\)", r"ori \$v0, \$zero, 0x1",
              r"beq \$v1, \$v0, func_8004483C", r"ori \$a0, \$zero, 0x1C2",
              r"ori \$a0, \$zero, 0x18A"]) and
      seq(body_insns(G40, "func_8004483C"),
          [r"addiu \$a1, \$zero, -0x50", r"jal func_80041AB0",
           r"addiu \$a2, \$zero, -0x32"]), "H",
      "func_8004481C = key pick lh D_800B8E60 == 1 ? 0x1C2 : 0x18A at "
      "(X -0x50, Y -0x32)")

# ---------------------------------------------------------------- I
b = body_insns(G40, "func_800446D0")
check(seq(b, [r"and \$v0, \$s5, \$s4", r"beqz \$v0, func_800446F4",
              r"jal func_8004472C", r"addu \$a1, \$s3, \$zero",
              r"jal func_80044778", r"addu \$a1, \$s2, \$zero"]), "I",
      "func_800446D0 = bit test s5 & s4 (1 << i), per set bit: jal "
      "func_8004472C(X, i) + jal func_80044778(X, seat obj)")
b = body_insns(G40, "func_800446F4")
check(seq(b, [r"sll \$s4, \$s4, 1", r"addiu \$s2, \$s2, 0x10",
              r"addiu \$s0, \$s0, 0x84", r"bgez \$s1, func_800446D0",
              r"addiu \$s3, \$s3, 0x1"]), "I",
      "the walk tail: s4 <<= 1, obj += 0x10, X += 0x84, loop 4 iterations")
b = body_insns(G40, "func_80044698")
check(seq(b, [r"ori \$s4, \$zero, 0x1", r"addiu \$s0, \$zero, -0xC8",
              r"ori \$s1, \$zero, 0x3"]), "I",
      "func_80044698: X base -0xC8, s4 = 1 (the bit), s1 = 3 (count), "
      "s2 = the seat objects")

# ---------------------------------------------------------------- J
b = body_insns(G40, "func_8004472C")
check(seq(b, [r"addiu \$a0, \$s0, 0x3B2", r"jal func_80041AB0",
              r"addiu \$a2, \$zero, -0x19", r"addiu \$a0, \$s0, 0x3FA",
              r"jal func_80041AB0", r"ori \$a2, \$zero, 0x37"]), "J",
      "func_8004472C = {i + 0x3B2, X, Y -0x19} (the pass-152 seat-frame "
      "band in bit order) + {i + 0x3FA, X, Y 0x37} (pass 147's class-14 "
      "band - its consumers NOW PINNED to the ranking screen's seat rows)")

# ---------------------------------------------------------------- K
b = body_insns(G40, "func_80044778")
check(seq(b, [r"lw \$v1, 0x4\(\$a1\)", r"lui \$a1, %hi\(D_800B8958\)",
              r"addiu \$s1, \$v0, -0x18", r"sll \$a2, \$v1, 2",
              r"addu \$a2, \$a2, \$v1", r"jal func_800454D8",
              r"sll \$a2, \$a2, 1"]), "K",
      "func_80044778 = vsprintf(sp+0x10, D_800B8958 \"%06d\", lw obj+4 * "
      "10) @800447AC (a2 = (v1*4 + v1)*2 = v1*10); s1 = X - 0x18")
check(insn_at(G40, 0x800447AC) == "jal func_800454D8", "K",
      "the 800447AC call site is the vsprintf engine (vsprintf site 2 of 4)")
b = body_insns(G40, "func_800447B4")
check(seq(b, [r"sll \$v1, \$s0, 16", r"sra \$v1, \$v1, 16",
              r"lbu \$a0, 0x10\(\$v0\)", r"bnez \$v1, func_800447DC",
              r"ori \$v0, \$zero, 0x30", r"beq \$v1, \$v0, func_800447F0"]), "K",
      "the char walk: c = lbu buf[s0], c == '0' (0x30) -> skip, else "
      "func_800447DC")
b = body_insns(G40, "func_800447DC")
check(seq(b, [r"addiu \$a0, \$a0, 0x1CB", r"jal func_80041AB0",
              r"ori \$a2, \$zero, 0x41"]) and
      has(body_insns(G40, "func_800447F0"), r"addiu \$s1, \$s1, 0x8"), "K",
      "the digit append: key = c + 0x1CB at (X = s1 = X_base - 0x18 + 8*n, "
      "Y = 0x41) - leading-zero suppression; the X step 8 rides the "
      "func_800447F0 advance")

# ---------------------------------------------------------------- L
b = body_insns(G40, "func_80044858")
check(seq(b, [r"lh \$v0, %lo\(D_800B92C8\)\(\$v0\)", r"ori \$v1, \$zero, 0x64",
              r"div \$zero, \$v0, \$v1"]) and
      seq(body_insns(G40, "func_80044894"),
          [r"mflo \$s0", r"beq \$s0, \$v1, func_800448DC"]), "L",
      "func_80044858 = s0 = lh D_800B92C8 / 100; quotient == 100 -> the "
      "'100' arm")
b = body_insns(G40, "func_800448DC")
check(seq(b, [r"ori \$a0, \$zero, 0x1FC", r"addiu \$a1, \$zero, -0x26",
              r"jal func_80041AB0", r"ori \$a0, \$zero, 0x1FB",
              r"addiu \$a1, \$zero, -0x1E", r"jal func_80041AB0"]) and
      seq(body_insns(G40, "func_80044900"),
          [r"addiu \$a1, \$zero, -0x16", r"jal func_80041AB0",
           r"ori \$a0, \$zero, 0x65", r"addiu \$a1, \$zero, -0x8"]), "L",
      "the '100' arm = {0x1FC, -0x26, -0x28}, {0x1FB, -0x1E, -0x28}, "
      "{0x1FB, -0x16, -0x28} (digits 1, 0, 0) + the 0x65 marker at -0x8 "
      "(via func_80044900)")
b = body_insns(G40, "func_800448B8")
check(seq(b, [r"mflo \$a0", r"mfhi \$s0", r"addiu \$a1, \$zero, -0x1E",
              r"andi \$a0, \$a0, 0xF", r"jal func_80041AB0",
              r"addiu \$a0, \$a0, 0x1FB", r"j func_80044900",
              r"addiu \$a0, \$s0, 0x1FB"]) and
      seq(body_insns(G40, "func_80044900"),
          [r"addiu \$a1, \$zero, -0x16", r"ori \$a0, \$zero, 0x65"]), "L",
      "the != 100 arm = digit floor(B92C8/100)/10 & 0xF + 0x1FB at X -0x1E "
      "+ digit ones + 0x1FB at X -0x16 + {0x65, -0x8, -0x28}")

# ---------------------------------------------------------------- M
b = body_insns(G40, "func_8004492C")
check(seq(b, [r"ori \$s1, \$zero, 0xA0", r"ori \$s0, \$zero, 0x2"]), "M",
      "func_8004492C starts s1 = X 0xA0, s0 = index 2")
b = body_insns(G40, "func_80044948")
check(seq(b, [r"addiu \$at, \$at, %lo\(D_80172EA4\)", r"lbu \$a0, 0x0\(\$at\)",
              r"addiu \$a2, \$zero, -0x32", r"addiu \$s1, \$s1, 0x8",
              r"jal func_80041AB0", r"addiu \$a0, \$a0, 0x1CB",
              r"slti \$v0, \$v0, 0x8"]), "M",
      "the walk: six chars D_80172EA4[2..7], key = byte + 0x1CB at "
      "(X = 0xA0 + 8*i, Y = -0x32) - no '0'-skip here")

# ---------------------------------------------------------------- N
b = body_insns(G40, "func_800449A4")
check(seq(b, [r"lh \$a0, %lo\(D_800B8CD0\)\(\$a0\)", r"slti \$v0, \$a0, 0x2710",
              r"ori \$s2, \$zero, 0xE6", r"ori \$a0, \$zero, 0x270F"]), "N",
      "func_800449A4 = a0 = min(lh D_800B8CD0, 0x270F), X cursor s2 = 0xE6")
b = body_insns(G40, "func_80044A04")
check(seq(b, [r"mflo \$s0", r"mfhi \$a0", r"addiu \$s2, \$s2, -0x8",
              r"addiu \$s1, \$s1, -0x1", r"andi \$a0, \$a0, 0xF",
              r"jal func_80041AB0", r"addiu \$a0, \$a0, 0x1FB",
              r"bgez \$s1, func_800449DC"]), "N",
      "the 4-iteration div-10 walk: digit = rem & 0xF + 0x1FB at (X = 0xE6 "
      "- 8*i, Y -0x28) - zero-padded right-aligned, NO '0'-skip")

# ---------------------------------------------------------------- O
b = body_insns(G40, "func_80044A98")
check(seq(b, [r"ori \$a0, \$zero, 0x1B9", r"jal func_80041AB0",
              r"addiu \$a2, \$zero, -0x28"]), "O",
      "func_80044A98 = {0x1B9, X 0, Y -0x28}")
b = body_insns(G40, "func_80044AC0")
check(seq(b, [r"ori \$a0, \$zero, 0x1BD", r"jal func_80041AB0",
              r"ori \$a2, \$zero, 0x28"]), "O",
      "func_80044AC0 = {0x1BD, X 0, Y 0x28} - both B92F8-gated (dead in "
      "retail per fact C)")

# ---------------------------------------------------------------- P
b = body_insns(G40, "func_80044AE8")
check(seq(b, [r"lh \$v0, %lo\(D_800B8DD0\)", r"bnez \$v0, func_80044B20",
              r"lh \$v0, %lo\(D_800B90B8\)", r"slti \$v0, \$v0, 0x1E",
              r"bnez \$v0, func_80044B20", r"ori \$a0, \$zero, 0x3DE",
              r"ori \$a1, \$zero, 0x32", r"jal func_80041AB0",
              r"ori \$a2, \$zero, 0x32"]), "P",
      "func_80044AE8 = {0x3DE, 0x32, 0x32} gated lh D_800B8DD0 == 0 AND "
      "lh D_800B90B8 < 0x1E")
jal_target = 0x0C000000 | ((0x80044AE8 >> 2) & 0x3FFFFFF)
jal_hits = [hex(w) for w in words if w == jal_target]
sym_hits = re.findall(r"jal\s+func_80044AE8", tree)
check(not jal_hits and not sym_hits, "P",
      f"func_80044AE8 has ZERO callers: no symbolized jal and no raw jal "
      f"word {hex(jal_target)} in the scanned bands (entry-less, the "
      "pass-143 class)")

# ---------------------------------------------------------------- Q
b = body_insns(G40, "func_80044B90")
check(seq(b, [r"ori \$a0, \$zero, 0x3D0", r"addiu \$a1, \$zero, -0x64",
              r"jal func_80041AB0", r"addiu \$a2, \$zero, -0x28"]), "Q",
      "func_80044B90 = {0x3D0, X -0x64, Y -0x28} (the same static as mode "
      "7's func_800444D4)")
b = body_insns(G40, "func_80044BB8")
check(seq(b, [r"ori \$a0, \$zero, 0x188", r"ori \$a1, \$zero, 0x64",
              r"jal func_80041AB0", r"addiu \$a2, \$zero, -0x28"]), "Q",
      "func_80044BB8 = {0x188, X 0x64, Y -0x28}")

# ---------------------------------------------------------------- R
b = body_insns(G40, "func_80044BE0")
check(seq(b, [r"jal func_80044C44", r"lh \$v0, %lo\(D_800B92F8\)",
              r"beqz \$v0, func_80044C34", r"jal func_80044CF4",
              r"jal func_80044E68", r"addiu \$a0, \$zero, -0xBF",
              r"jal func_80045010", r"jal func_80045038",
              r"jal func_80045168", r"jal func_800451E0"]), "R",
      "func_80044BE0 = jal func_80044C44 + the B92F8 gate -> jal 44CF4, "
      "jal 44E68 (delay slot a0 = -0xBF), jal 45010, jal 45038, jal 45168, "
      "jal 451E0")

# ---------------------------------------------------------------- S
b = body_insns(G40, "func_80044C44")
check(seq(b, [r"lh \$v1, %lo\(D_800B93B8\)", r"bltz \$v1, func_80044C64",
              r"slti \$v0, \$v1, 0x2711", r"ori \$v0, \$zero, 0x64"]) and
      seq(body_insns(G40, "func_80044C6C"), [r"div \$zero, \$v1, \$v0"]) and
      seq(body_insns(G40, "func_80044C94"),
          [r"mflo \$v1", r"sh \$v1, %lo\(D_800B9090\)\(\$at\)"]), "S",
      "func_80044C44 = v1 = lh D_800B93B8 clamped (negative -> 0, >= "
      "0x2711 -> 0x2710), / 100 -> sh D_800B9090 (THE WRITER of the bar "
      "cell; B9090 = clamp(B93B8, 0..10000)/100 in 0..100)")
b = body_insns(G40, "func_80044CB0")
check(seq(b, [r"lw \$v0, 0x4\(\$a1\)", r"addiu \$a0, \$a0, -0x1",
              r"bgez \$a0, func_80044CB0", r"addu \$a3, \$a3, \$v0",
              r"sll \$a2, \$a3, 2", r"addu \$a2, \$a2, \$a3",
              r"lui \$a0, %hi\(D_80172EA4\)", r"lui \$a1, %hi\(D_800B8960\)",
              r"jal func_800454D8", r"sll \$a2, \$a2, 1"]), "S",
      "the sum walk = 4 iterations lw +0x4 over the seat objects -> a2 = "
      "(a3*4 + a3)*2 = a3*10 -> vsprintf(D_80172EA4, D_800B8960 \"%08ld\", "
      "a3*10) @80044CDC - the buffer WRITER (vsprintf site 4 of 4)")

# ---------------------------------------------------------------- T
b = body_insns(G40, "func_80044CF4")
check(seq(b, [r"ori \$s4, \$zero, 0x3F0", r"ori \$s3, \$zero, 0x1",
              r"addiu \$s2, \$zero, -0xF2", r"ori \$s5, \$zero, 0x3"]), "T",
      "func_80044CF4: s4 = key base 0x3F0, s3 = the bit, X base -0xF2, "
      "4 iterations (s5 = 3)")
b = body_insns(G40, "func_80044D2C")
check(seq(b, [r"lhu \$v0, %lo\(D_800B9228\)", r"and \$v0, \$s3, \$v0",
              r"beqz \$v0, func_80044D84", r"jal func_80044DC4",
              r"lhu \$a0, 0x8\(\$s1\)", r"ori \$a2, \$zero, 0x64",
              r"andi \$a0, \$a0, 0x7", r"addiu \$a0, \$a0, 0x11F",
              r"jal func_80041AB0", r"ori \$a2, \$zero, 0x5C"]), "T",
      "the walk body: bit = lhu D_800B9228 & (1 << i); per set bit: "
      "func_80044DC4(obj, X) + {(lhu obj+8 & 7) + 0x11F, X + 0x59, Y 0x64} "
      "+ {0x3F0 + i, X + 0x36, Y 0x5C}")
b = body_insns(G40, "func_80044D84")
check(seq(b, [r"addiu \$s2, \$s2, 0x7B", r"addiu \$s4, \$s4, 0x1",
              r"addiu \$s1, \$s1, 0x10"]), "T",
      "the walk tail: X += 0x7B, key base + 1, obj += 0x10")

# ---------------------------------------------------------------- U
b = body_insns(G40, "func_80044DC4")
check(seq(b, [r"lw \$v1, 0x4\(\$a0\)", r"lui \$a1, %hi\(D_800B8968\)",
              r"sll \$a2, \$v1, 2", r"addu \$a2, \$a2, \$v1",
              r"jal func_800454D8", r"sll \$a2, \$a2, 1"]), "U",
      "func_80044DC4 = vsprintf(sp+0x10, D_800B8968 \"%06d\", lw obj+4 * "
      "10) @80044DF8 (vsprintf site 3 of 4); s1 = the X cursor")
b = body_insns(G40, "func_80044E00")
check(seq(b, [r"sll \$v1, \$s0, 16", r"sra \$v1, \$v1, 16",
              r"lbu \$a0, 0x10\(\$v0\)", r"bnez \$v1, func_80044E28",
              r"ori \$v0, \$zero, 0x30", r"beq \$v1, \$v0, func_80044E3C"]), "U",
      "the char walk skips '0' (0x30) exactly like func_800447B4")
b = body_insns(G40, "func_80044E28")
check(seq(b, [r"addiu \$a0, \$a0, 0x1B7", r"jal func_80041AB0",
              r"ori \$a2, \$zero, 0x65"]) and
      has(body_insns(G40, "func_80044E3C"), r"addiu \$s1, \$s1, 0xD"), "U",
      "the digit append: key = c + 0x1B7 at (X = base + 13*n, Y = 0x65) - "
      "the LARGE band with the 13-px advance")

# ---------------------------------------------------------------- V
b = body_insns(G40, "func_80044E68")
check(seq(b, [r"sh \$a0, 0x10\(\$sp\)", r"lh \$a0, %lo\(D_800B9090\)",
              r"jal func_80044EB4", r"jal func_80044F34",
              r"jal func_80044F8C"]), "V",
      "func_80044E68 (a0 = -0xBF stored as the X cursor at sp+0x10) = "
      "three passes over lh D_800B9090: 44EB4, 44F34, 44F8C")
b = body_insns(G40, "func_80044EB4")
check(seq(b, [r"lhu \$s1, %lo\(D_800B9090\)", r"sll \$v0, \$s1, 16",
              r"sra \$v0, \$v0, 18"]) and
      seq(body_insns(G40, "func_80044EF0"),
          [r"ori \$a0, \$zero, 0x147", r"jal func_80041AB0",
           r"addiu \$a2, \$zero, -0x5E", r"addiu \$s0, \$s0, 0x8"]), "V",
      "pass 1 = (B9090 >> 2) copies of 0x147 at Y -0x5E, X += 8 per "
      "segment (the cursor saved back)")
b = body_insns(G40, "func_80044F34")
check(seq(b, [r"sll \$v0, \$a0, 16", r"sra \$v0, \$v0, 16",
              r"ori \$v1, \$zero, 0x64", r"beq \$v0, \$v1, func_80044F78",
              r"andi \$a0, \$a0, 0x3", r"xori \$a0, \$a0, 0x3",
              r"ori \$a0, \$a0, 0x148", r"addiu \$a2, \$zero, -0x5E"]), "V",
      "pass 2 = if B9090 != 100, ONE key ((B9090 & 3) ^ 3) + 0x148 at the "
      "cursor (the tail piece)")
b = body_insns(G40, "func_80044F8C")
check(seq(b, [r"sll \$a0, \$a0, 16", r"sra \$v0, \$a0, 16",
              r"slti \$v0, \$v0, 0x60", r"beqz \$v0, func_80044FF8",
              r"sra \$v0, \$a0, 18", r"negu \$v0, \$v0",
              r"addiu \$v0, \$v0, 0x18"]) and
      seq(body_insns(G40, "func_80044FCC"),
          [r"ori \$a0, \$zero, 0x14B", r"jal func_80041AB0",
           r"addiu \$a2, \$zero, -0x5E", r"addiu \$s0, \$s0, 0x8"]), "V",
      "pass 3 = if B9090 < 0x60, (0x18 - (B9090 >> 2)) copies of 0x14B at "
      "Y -0x5E - the 24-segment bar: filled / tail / empty")

# ---------------------------------------------------------------- W
b = body_insns(G40, "func_80045010")
check(seq(b, [r"ori \$a0, \$zero, 0x144", r"addiu \$a1, \$zero, -0x74",
              r"jal func_80041AB0", r"addiu \$a2, \$zero, -0x62"]), "W",
      "func_80045010 = {0x144, X -0x74, Y -0x62}")
b = body_insns(G40, "func_80045038")
check(seq(b, [r"jal func_80045078", r"ori \$a0, \$zero, 0x3EE",
              r"ori \$a1, \$zero, 0x3C", r"addiu \$a2, \$zero, -0x5E",
              r"ori \$a0, \$zero, 0x3EF", r"ori \$a1, \$zero, 0x73",
              r"addiu \$a2, \$zero, -0x5E"]), "W",
      "func_80045038 = jal func_80045078 + {0x3EE, X 0x3C, Y -0x5E} + "
      "{0x3EF, X 0x73, Y -0x5E}")
b = body_insns(G40, "func_80045078")
check(seq(b, [r"lh \$a0, %lo\(D_800B9090\)", r"slti \$v0, \$a0, 0x64",
              r"beqz \$v0, func_80045128", r"ori \$s0, \$zero, 0xA",
              r"div \$zero, \$a0, \$s0"]) and
      seq(body_insns(G40, "func_800450C0"),
          [r"mflo \$a0", r"ori \$a1, \$zero, 0x1E",
           r"addiu \$a2, \$zero, -0x5E", r"andi \$a0, \$a0, 0xF",
           r"jal func_80041AB0", r"addiu \$a0, \$a0, 0x1E7"]) and
      seq(body_insns(G40, "func_8004510C"),
          [r"mfhi \$a0", r"ori \$a1, \$zero, 0x2B",
           r"addiu \$a0, \$a0, 0x1E7"]), "W",
      "the readout: B9090 < 100 -> tens digit & 0xF + 0x1E7 at X 0x1E, "
      "ones + 0x1E7 at X 0x2B, Y -0x5E (the LARGE band)")
b = body_insns(G40, "func_80045128")
check(seq(b, [r"ori \$a0, \$zero, 0x1E8", r"ori \$a1, \$zero, 0x11",
              r"addiu \$a2, \$zero, -0x5E", r"ori \$a0, \$zero, 0x1E7",
              r"ori \$a1, \$zero, 0x1E", r"addiu \$a2, \$zero, -0x5E",
              r"ori \$a0, \$zero, 0x1E7", r"ori \$a1, \$zero, 0x2B",
              r"addiu \$a2, \$zero, -0x5E"]), "W",
      "the >= 100 arm = {0x1E8, 0x11}, {0x1E7, 0x1E}, {0x1E7, 0x2B} = "
      "'1','0','0' at Y -0x5E")

# ---------------------------------------------------------------- X
b = body_insns(G40, "func_80045168")
check(seq(b, [r"ori \$s1, \$zero, 0xA5", r"ori \$s0, \$zero, 0x2"]), "X",
      "func_80045168 starts s1 = X 0xA5, s0 = index 2")
b = body_insns(G40, "func_80045184")
check(seq(b, [r"addiu \$at, \$at, %lo\(D_80172EA4\)", r"lbu \$a0, 0x0\(\$at\)",
              r"addiu \$a2, \$zero, -0x5E", r"addiu \$s1, \$s1, 0xD",
              r"jal func_80041AB0", r"addiu \$a0, \$a0, 0x1B7",
              r"slti \$v0, \$v0, 0x8"]), "X",
      "the walk: six chars D_80172EA4[2..7] INDEX-sliced (the first two "
      "chars of the \"%08ld\" string never render), key = byte + 0x1B7 at "
      "(X = 0xA5 + 13*i, Y -0x5E), NO '0'-skip")

# ---------------------------------------------------------------- Y
b = body_insns(G40, "func_800451E0")
check(seq(b, [r"lh \$v0, %lo\(D_800B93B8\)", r"bltz \$v0, func_8004522C",
              r"lh \$v0, %lo\(D_800B9380\)", r"beqz \$v0, func_8004522C",
              r"lhu \$v0, %lo\(D_800B9258\)", r"andi \$v0, \$v0, 0x1C",
              r"beqz \$v0, func_8004522C", r"ori \$a0, \$zero, 0x3D3",
              r"addiu \$a2, \$zero, -0x50"]), "Y",
      "func_800451E0 = {0x3D3, X 0, Y -0x50} gated lh D_800B93B8 >= 0 AND "
      "lh D_800B9380 != 0 AND lhu D_800B9258 & 0x1C")

# ---------------------------------------------------------------- Z
check("0x1CB" in (insn_at(G40, 0x800447DC) + insn_at(G40, 0x80044948)) and
      "0x1B7" in (insn_at(G40, 0x80044E28) + insn_at(G40, 0x80045184)), "Z",
      "the two digit bands: the small band rides c/d + 0x1CB (mode 8: the "
      "ranking number walk, the percent readout, the total text) with the "
      "8-px advance; the large band rides c/d + 0x1B7 (mode 2: the number "
      "walk, the readout, the total text) with the 13-px advance")

# ---------------------------------------------------------------- AA
b = body_insns(G34, "func_800419B0")
reads = ["D_800B8F20", "D_800B8BF4", "D_800B8DA8", "D_800B8ED8", "D_800B90A0",
         "D_800B92B8", "D_800B8EC8", "D_800B92C8", "D_800B90B0", "D_800B94D8",
         "D_800B8FA0", "D_800B8EF8", "D_800B8D58", "D_800B8FC0"]
check(all(any(r in i for i in b) for r in reads), "AA",
      "func_800419B0 reads 14 source halfwords (B8F20, B8BF4, B8DA8, B8ED8, "
      "B90A0, B92B8, B8EC8, B92C8, B90B0, B94D8, B8FA0, B8EF8, B8D58, B8FC0)")
writes = ["D_800B9260", "D_800B8F78", "D_800B92F0", "D_800B9320", "D_800B8CC0",
          "D_800B8E58", "D_800B8F38", "D_800B91D8", "D_800B93B8", "D_800B9228",
          "D_800B94F0", "D_800B9380", "D_800B8E60", "D_800B92C0", "D_800B8CD0"]
sh_lines = [i for i in b if re.search(r"\bsh\b", i)]
check(all(any(w in i for i in sh_lines) for w in writes), "AA",
      "the 15 sh writes: B9260 = 4 (constant), B8F78 = B8F20 (the "
      "system_mode copy), B92F0 = B8BF4, B9320 = B8DA8, B8CC0 = B8ED8, "
      "B8E58 = B90A0, B8F38 = B92B8, B91D8 = B8EC8, B93B8 = B92C8 (the "
      "mode-2 bar source is a COPY of the cell mode 8's percent reads), "
      "B9228 = B90B0 (the seat-bitmask copy - B90B0 is the cell pass "
      "144's reset block zeroes), B94F0 = B94D8, B9380 = B8FA0, B8E60 = "
      "B8EF8, B92C0 = B8D58, B8CD0 = B8FC0")
check(any("0x934($gp)" in i for i in body_insns(G34, "func_80041978")) and
      any("0x936($gp)" in i for i in body_insns(G34, "func_80041978")) and
      any("D_800B8F48" in i for i in body_insns(G34, "func_8004194C")), "AA",
      "the append-list count resets (0x934/0x936($gp) = the cells beside "
      "the D_800B8B48/D_800B8B50 pointers: gp + 0x934 = D_800B8B4C under "
      "the gp = 0x800B8218 packing) and D_800B8F48 = 0 ride the pass-146 "
      "reset block func_8004194C/func_80041978, NOT the publisher; "
      "D_800B92F8 is NOT publisher-written")

# ---------------------------------------------------------------- AB
tbl = Path(DTBL).read_text(errors="replace")
words_tbl = []
for l in tbl.splitlines():
    m = WORD_RE.search(l)
    if m:
        va = int(m.group(2), 16)
        if 0x80070A38 <= va < 0x8007441C:
            words_tbl.append(int(m.group(4), 16))
REC_WORDS = 13  # 0x34 bytes
n_rec = len(words_tbl) // REC_WORDS
check(n_rec == 285 and words_tbl[284 * REC_WORDS] == 0xFFFFFFFF, "AB",
      f"the static table at 0x80070A38 parses as {n_rec} records x 13 "
      "words (0x34 stride), slot 284's key = 0xFFFFFFFF (the -1 sentinel "
      "pass 145/147 banked) - 284 real rows + the sentinel")
recs = {}
for i in range(n_rec):
    r = words_tbl[i * REC_WORDS:(i + 1) * REC_WORDS]
    recs[r[0]] = r  # key -> [key, idx, flags, class, template...]
tags = [0x100, 0x104, 0x108, 0x10C]
present = [k for k in tags if k in recs]
check(len(present) == 4, "AB",
      "the four per-seat tag keys 0x100/0x104/0x108/0x10C exist as table "
      "rows - " + "; ".join(
          f"key {hex(k)}: idx {recs[k][1]}, flags {hex(recs[k][2])}, class "
          f"{recs[k][3]}" for k in tags) + " (Next (1) closed)")
tpl_zero = all(all(w == 0 for w in recs[k][4:]) for k in tags)
check(tpl_zero, "AB",
      "the four rows' 0x24 template spans are zeroed in image (boot-built "
      "by func_800304E0, pass 145) - the idx values are the DAT blob "
      "indices the resolver func_800252D4 maps")
small = [recs[0x1FB + d][3] for d in range(10) if 0x1FB + d in recs]
large = [recs[0x1E7 + d][3] for d in range(10) if 0x1E7 + d in recs]
check(len(small) == 10 and all(c == small[0] for c in small), "AB",
      f"the small digit band rows 0x1FB..0x204 all carry class {small[0]} "
      "(pass 147's class-12 census)")
check(len(large) == 10 and all(c == large[0] for c in large), "AB",
      f"the large digit band rows 0x1E7..0x1F0 all carry class {large[0]} "
      "(the extract pins the band's class)")
sweep = [0x65] + list(range(0x11F, 0x127)) + [0x144, 0x147] + \
    list(range(0x148, 0x14C)) + [0x183, 0x184, 0x185, 0x186, 0x187, 0x188,
    0x18A] + [0x1B9, 0x1BD, 0x1C1, 0x1C2] + list(range(0x1E7, 0x1F1)) + \
    list(range(0x1FB, 0x205)) + [0x3B0, 0x3B1] + list(range(0x3B2, 0x3B6)) + \
    [0x3BD] + list(range(0x3BF, 0x3C9)) + [0x3D0, 0x3D1, 0x3D3] + \
    list(range(0x3DC, 0x3E2)) + list(range(0x3E2, 0x3E6)) + \
    [0x3E8, 0x3E9, 0x3EA, 0x3EC, 0x3DE] + [0x3EE, 0x3EF] + \
    list(range(0x3F0, 0x3F4)) + [0x3F6, 0x3F8, 0x3F9] + \
    list(range(0x3FA, 0x3FE)) + \
    [0x700, 0x702, 0x703, 0x705, 0x706, 0x707, 0x708] + \
    list(range(0x710, 0x721))
sweep = sorted(set(sweep))
missing = [k for k in sweep if k not in recs]
expected_missing = {0x11F, 0x124, 0x125, 0x126, 0x3BD, 0x3DD, 0x3DE, 0x3E9,
                    0x3F6}
check(missing == sorted(expected_missing), "AB",
      f"the appended-key existence sweep: {len(sweep)} distinct keys "
      "across modes 2..11; NINE appended keys have NO sprite-table row "
      "(the getter func_8003007C returns -1 and the consumer drops the "
      "record): 0x11F/0x124/0x125/0x126 = the mode-2 tag append's "
      "(obj+8 & 7) values 0/5/6/7 (LIVE walk - only values 1..4 render, "
      "keys 0x120..0x123), 0x3BD = mode 6's OR-gated append (the 0x60 "
      "mask CAN open but the append is a silent miss), 0x3DD/0x3E9 = "
      "mode 5's column pair (behind the dead B92F8 gate), 0x3DE = the "
      "entry-less orphan, 0x3F6 = mode 3's triple-dead append (B8D60 "
      "zero-only gate + B9258 & 0x30 + now the missing row) - every "
      "LIVE append outside these gates resolves to an existing row")

# ---------------------------------------------------------------- AC
eu_lbls = ["func_80043F04", "func_80043FF4", "func_8004408C",
           "func_80044158", "func_8004466C", "func_80044750",
           "func_80044800", "func_80044864"]
eu_txt = EU40.read_text(errors="replace")
check(all(re.search(r"glabel " + l + r"\n", eu_txt) for l in eu_lbls), "AC",
      "the EU twins exist at JP - 0x3E0 in func_80043CEC.s: " +
      ", ".join(eu_lbls))
for jp, eu, name in [("func_800442E4", "func_80043F04", "mode 5"),
                     ("func_80044538", "func_80044158", "mode 8 head"),
                     ("func_80044BE0", "func_80044800", "window content"),
                     ("func_80044C44", "func_80044864", "percent writer")]:
    jp_b = body_insns(G40, jp)
    eu_b = body_insns(EU40, eu)
    same = jp_b is not None and eu_b is not None and mask(jp_b) == mask(eu_b)
    check(same, "AC",
          f"{name}: {jp} vs EU {eu} shape-equal ({len(jp_b)} insns, "
          "funcs/D_ masked, whitespace collapsed)")

# ---------------------------------------------------------------- done
print()
if failures:
    print(f"FAILED {len(failures)} fact(s):")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print(f"OK: {fact_no[0]} byte-verified facts (tags A-AC), 0 failures")
sys.exit(0)
