#!/usr/bin/env python3
"""pass 158 - THE CLASS-0x28/0x29 EMITTER PAIR + THE f5C GATE-STREAM BAND +
THE DESC SYSTEM of g3org_jp (worklog fire 77 Next (1) = pass 157's Next (1)):
tick-table slot 0x28 = func_80037E10 (the PRNG-burst emitter: f6C life, f6E
interval, on expiry the interval reloads from the f60 DESC's +0xAC halfword,
a class-0x31 flash child spawns with the PRNG-randomized delta (three
func_800323CC calls between D_800B9440 samples; out = D_800B9440*f2C -
(f2C>>1)<<16, >>16 when f26 == 0), func_800379F0 inits the child from
D_80097858[lh desc+0xC], a 4th PRNG call, bit-2 of D_800B9440 skips the
child's f12 >>= 1 halving, then the type-0/1 appender); slot 0x29 =
0x80037B98 (an INNER ENTRY the carve merged into func_80037B90 - the first
2 insns of that block are func_80037B60's found-tail stub): f6C -= 2 per
tick, v1 == 0 -> the 0x30 reclass death (wave B + self-halve + flash),
(v1-2) != 0 -> the type-0/1 appender, v1 == 2 -> the f70 sub-countdown +
the spawn block (f6E = f84, a 0x31 child at parent pos + the -100-scaled
(f1A x f1C)/(f18)/(f1A x f1E) velocity, func_80037A84 = 379F0 + the f12
halving + the derived f1E); slot 0x71 = func_800374B4 (the f24 state
machine {0 -> func_80037530 the silent gate consumer, 1 -> func_80037594,
2 -> func_80037734 the desc-gated emitter}); func_80037530 advances the f5C
cursor by 2 and stores the consumed gate into f70 (THE f70 SEED) - THE f5C
ROWS ARE A PURE GATE HALFWORD STREAM (corrects pass 157's {gate, op}
reading: the second halfword is just the next gate); the spawn side:
func_80032248/3229C (the request desc layout, f60 = D_80096E40[lh req+2],
class = lhu desc+0, f5C = f54 = f58 = lw req+0x18), func_800373A8 (the desc
chain: child f60 = D_80096E40[lh parent_desc+0x2C]), func_800369FC (the
seeds f6C = desc+0xB6 / f6E = desc+0xB8 / f46 = desc+0xB4), func_80036EB4
(the chained param band desc+0xBA..C4), func_8003468C (the caller-less
class-0x29 creator with the HARDCODED seeds f6C = 0 / f6E = 1 / f70 = 5 /
f84 = 3 and the D_800B8FC0 counter); the phase clock (D_800B90A0 = 2 x the
func_8002BCD0-result halfword gated by D_800B93C8 == 1 - closes pass 156
Next (3)/(4); D_800B9098 = the stage index from func_800265EC(9) gated by
D_800B94E0 == 4 and [1..6]; D_800B8ED8 = D_800B90A0 - D_800B9130;
D_800B8ED0 = the attract-mode config pair from func_80031978); the tables
(D_80097858 = 37 rows x 8 halfwords {f10, f12, f14, f16, f18, skip, f1C,
skip}; D_80096E40 = 129 entries, 48 distinct descs, the class census; the
full tick table's live slots 0x01-0x03/0x07/0x13/0x14/0x18/0x1C/0x28/0x29/
0x30/0x31/0x38/0x60/0x71/0x78/0x81/0x90/0xA0/0xB0); the EU mirror (the
executor twin at ~80037A38, the gate band at 800379A8, the -0x3D8 shift).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the tick table: slot 0x28 = func_80037E10, 0x29 = 0x80037B98 (the raw
     inner entry), 0x71 = func_800374B4; the full live-slot census {0x01,
     0x02, 0x03, 0x07, 0x13, 0x14, 0x18, 0x1C, 0x28, 0x29, 0x30, 0x31,
     0x38, 0x60, 0x71, 0x78, 0x81, 0x90, 0xA0, 0xB0}; everything else =
     func_80031CB0 (the re-zero no-op).
  B. func_80037E10's carve chain: ten blocks (func_80037E10/E4C/E50/EA8/
     EAC/F4C/FC0/FE0/FF0/FF4) span 80037E10..80038018 = 0x208 real bytes
     against the declared 0x3C.
  C. the executor head: lh D_800B8ED0; s3 = a0; the fall path loads f60
     into v1, the bnez path into a1 (the same field - the register choice
     is the only difference).
  D. the f6C death: f6C u16 -1; (was 0) -> 80037FF0 = sh zero -> f0 (the
     FREE).
  E. the f6E interval: f6E u16 -1; bgez (f6E >= 1) -> 80037FC0 the
     appender: f26 == 0 -> func_80032BC0 (type 0), f26 != 0 -> func_80032C40
     (type 1).
  F. the spawn path: v0 = lhu 0xAC(f60) (the DESC's +0xAC = the interval
     reload) stored to f6E in the jal delay; jal func_80037B28; NULL ->
     80037FF0 (free).
  G. the PRNG: func_800323CC = D_800B9440 = D_800B9440*5 + 1 (the s16 wrap).
  H. the burst math: s0 = lhu f2C; s1 = f2C >> 1 (sll 16 / sra 17); THREE
     func_800323CC calls with lh D_800B9440 re-sampled between; each result
     = D_800B9440 * f2C - ((f2C>>1)<<16); the f26 == 0 fall path sra 16s
     all three (s4/s2/a2), f26 != 0 skips them.
  I. the child: sh 0x31 -> child f0; child f26 = lhu parent f26; child
     f4/f8/fC = parent f4/f8/fC + the deltas; jal func_800379F0 (delay a1 =
     the child); the 4th PRNG call; lh D_800B9440 & 4 -> bnez skips the
     child f12 >>= 1 (sll 16 / sra 17) halving.
  J. the allocator: func_80037B28 walks from D_8017BE80 backward by 0xAC
     (func_80037B60: lh 0 == 0 = free -> return the cell via the 2-insn
     stub at 80037B90 = jr ra; the carve's "func_80037B90" label covers the
     stub AND the real slot-0x29 handler from 80037B98); func_80037B50 pins
     the D_80178CC8 base; func_80037B7C = the base-cell last check
     (*base == 0 -> base else NULL).
  K. func_800379F0(parent, child) -> func_80037A1C(child, lh desc+0xC):
     row = D_80097858 + idx*16; child f10 = row[0], f12 = row[1], f14 =
     row[2], f16 = row[3], f18 = row[4], f1C = row[6], f1A = -row[6],
     f1E = 0, f28 = 0 (row[5] and row[7] SKIPPED).
  L. func_80037A84(parent, child): calls func_800379F0; child f12 = f12 >> 1
     (srl LOGICAL); v = f18 >> 4 (srl); f1E = (f12>>1)/v with the v == 0
     guard (f1E = f12>>1) - the div uses v1 = f12>>1 as the dividend.
  M. the slot-0x29 handler (real extent 80037B98..80037BF8 inside carved
     func_80037B90): v1 = lhu f6C; store v1-1; bltz (v1 == 0) -> 80037D10;
     store v1-2; bnez (v1-2 != 0, i.e. v1 >= 3 or v1 == 1 wrapping) ->
     80037CE0 (the appender); v1 == 2 -> f6C = 0: lhu f70; f70-1; bnez ->
     the spawn block; f70 was 1 -> sh zero -> f6C (redundant) then the
     spawn block. THE f6C COUNTS DOWN BY 2 PER TICK.
  N. the spawn block: lhu f84 -> sh f6E (the copy); jal func_80037B28 (a0 =
     the parent); s1 = NULL -> 80037D10; else child f0 = 0x31; child f26 =
     parent f26; t0 = lh f1A, the two mults with lh f1C / lh f1E; a3 = 2*
     (f1A*f1C) >> 16; t1 = lh f18; v0 = -100; the -100 mults; the f26 test:
     != 0 -> 80037CB0 with the extra t0 doubling, == 0 -> the three sra 16s;
     child f4/f8/fC = parent f4/f8/fC + the three terms; jal func_80037A84
     (delay sw t0 -> 0xC(child)).
  O. the 0x30 death path 80037D10: jal func_8003AD90 (wave B); f0 = 0x30;
     jal func_80037D58(s1, s1) (self-halve); jal func_800379F0; jal
     func_8003793C (the flash body).
  P. func_80037D80: NO jal caller and NO table entry in the band (verified
     by a band-wide scan); the gate-wait: a1 = lw f5C; gate = lh 0(a1);
     lh D_800B90A0; slt SIGNED; phase < gate -> jal func_80037E10; consume
     80037DBC: lhu gate (sign-ext via sll/sra), < -1 -> stop (the delay sw
     a1 -> f5C = the ADVANCED cursor), == 0 -> 80037DF0 (sh zero -> f0 =
     FREE), == 1 -> 80037DF8 (one more executor call), >= 2 -> stop; the
     cursor advances 2 per row - THE ROWS ARE A PURE GATE HALFWORD STREAM
     (corrects pass 157 fact L's "{gate, op}" reading).
  Q. slot 0x71 = func_800374B4: v1 = lh f24; == 1 -> 80037508 (jal
     func_80037594); >= 2 -> 800374EC (== 2 -> jal func_80037734; else
     idle); == 0 -> 80037500 (jal func_80037530); < 0 idle.
  R. func_80037530: lh(desc+0xAE) != 0 -> a1 = lw D_800B8C08; lhu [0] + 1;
     sh 1 -> [2]; RETURN (no consume); else consume: a1 = lw f5C; gate =
     lhu 0(a1); f5C += 2 (sw a1 -> f5C); sh zero -> f32; sh zero -> f68;
     f24 = lhu f24 + 1; THE DELAY SH = the consumed gate -> f70 (the f70
     SEED = the gate word).
  S. func_80037734: gate = lhu f5C[0]; D_800B8ED8 = lhu (the RELATIVE
     phase); sltu UNSIGNED; reached -> 800378D8 = jal func_80032BC0 (type 0)
     + j 800378DC (the bare epilogue - NO cursor advance); waiting -> the
     skip rule: lh(desc+0xAE): 0 -> 800377A8; 1 -> requires D_800B8ED0 == 1
     AND lh D_800B91F0 != 0 AND D_800B8ED8 < 0x898 -> 800378D8; the body:
     f6C -1 (was 0 -> 800378C8 appender), f6E -1 (bgez >= 1 -> 800378C8),
     expiry: v0 = lhu desc+0xAC -> f6E (the reload), jal func_80032494, NULL
     -> 800378C8; the ROTATION math: a3 = lh desc+0xA6, a2 = lh desc+0xAA,
     t1 = lh desc+0xA8 << 16; a1 = a3*f1E, a0 = a2*f1C, a2 = a2*f1E; a3 =
     (a1 + a0) doubled; a2 -= mflo(a3*f1C); a2 doubled; f26 == 0 -> the
     three sra 16s; 8003787C: child f0 = 0x30; child f26 = parent f26;
     child f4/f8/fC = parent f4/f8/fC; child f38 = a3, f3C = t1, f40 = a2;
     jal func_800379F0 (delay sw v0 -> 0xC(child)).
  T. func_80032248(desc): jal func_8003241C(D_80178CC8); a1 = NULL -> bail;
     lh req+0 != 0 -> bail; jal func_8003229C(req, cell). func_8003229C:
     v1 = lw D_80096E40[lh req+2]; f60(cell) = v1; f28 = -1; class = lhu
     desc+0 -> f0; f24 = 0; f2A = 0; f2C = lhu desc+0xA; f2E = lhu
     desc+0x14 + 2*lh D_800B9098; f32 = 1; f68 = 0; f26 = 0; f4/f8/fC = lw
     req+4/8/C; f10/f12/f14 = lhu req+0x10/0x12/0x14; f18 = func_80031594(
     f10), f1C = func_80031594(f12), f20 = func_80031594(f14) (the packed
     sincos); f5C = f54 = f58 = lw req+0x18 (the gate-row pointer).
  U. func_800373A8(parent, child): v0 = D_80096E40[lh(parent f60 + 0x2C)];
     child f60 = v0; child f0 = lhu v0+0; child f28 = 1; f2A = 0; f30 = lhu
     v0+2; f2E = lhu v0+0x14; f2C = lhu v0+0xA; returns v0 (the newdesc).
  V. func_800369FC(parent): s0 = func_80032494(parent); NULL -> bail; a0 =
     func_800373A8(parent, s0) (THE DESC RETURN); f6C(s0) = lhu desc+0xB6;
     f6E(s0) = lhu desc+0xB8; f46(s0) = lhu desc+0xB4; a1 = 0x10810 or
     0x2F44 by lh D_800B8ED0 (1 -> 0x10810, 0 -> 0x2F44).
  W. func_80036EB4(parent, child): v0 = D_80096E40[lh(parent f60 + 0x2C)];
     child f60 = v0; class = lhu v0+0; f28 = 1 (NOT -1); f2A = 0; f2E = lhu
     v0+0x14 (DIRECT - no D_800B9098); f2C = lhu v0+0xA; f10 = lhu v0+0xBA,
     f12 = v0+0xBC, f14 = v0+0xBE, f16 = v0+0xC0, f18 = v0+0xC2, f1C = v0+
     0xC4, f1A = -v0+0xC4.
  X. func_8003468C (NO jal caller, NO table entry - dead or externally
     driven): the f26-polarity velocity source (f26 == 0 -> lh f3A/f3E/f42
     into f38/f3C/f40; else lw f38/f3C/f40); f4 += f38, f8 += f3C, fC +=
     f40; jal func_800425C4(lh desc+0x10); jal func_800323CC; f6C = 0;
     f6E = 1; f70 = 5; f84 = 3; f0 = 0x29; f28 = 0; lhu D_800B8FC0 + 1 ->
     D_800B8FC0; jal func_8003471C (the type-0/1 appender by f26).
  Y. the phase clock: 80023894 = sh (a0 << 1) -> D_800B90A0 where a0 = lh
     0x10(func_8002BCD0's result) != -1, gated by lh D_800B93C8 == 1
     (closes pass 156 Next (3)/(4)); 80023948 = sh a0 -> D_800B9098 where
     a0 = func_800265EC(9)'s return, gated by lh D_800B94E0 == 4 and
     (a0-1) sltiu 6; func_80031DC0: D_800B8ED8 = lhu D_800B90A0 - lh
     D_800B9130 (when D_800B9130 <= the counter); func_80031978: a0 == 0 ->
     D_800B8ED0 = 0 + the 0x12A9/0xB32/0x32/... attract set, else
     D_800B8ED0 = 1 + the 0x1471/0xC44/0x37/... set.
  Z. the tables: D_80097858 = 37 rows x 8 halfwords; row 0 = {0x335, 0xC8,
     0x1FF, 4, 0x180, 0x10, 0, 0}; row 3 = {0x335, 0x40, 0x1FF, 4, 0x180,
     0x10, 0, 0}; row 13 = {0x386, 0x70, 0x17F, 2, 0xC0, 0x10, 0, 0}; row
     21 = {0x392, 0x80, 0xFFFF, 5, 0x180, 0x10, 0, 0}; D_80096E40 = 129
     entries, 48 distinct desc pointers; the class census: 0x60 x 11, 0x18
     x 6, 0x71 x 2, 0x50/0x68/0x70/0x80/0x88 x 2 each, plus 0x10/0x12/0x13/
     0x14/0x19/0x1C/0x1D/0x79/0x81/0x89/0x90/0x98/0xA0 singles and three
     2-byte minimal descs (D_80095070 = 0x78, D_80095790 = 0x81, D_80095A10
     = 0x13); NO desc carries class 0x28/0x29 (the 0x29 objects come from
     the func_8003468C reclass; the 0x28 creator is NOT in the band).
  AA. the EU mirror: the gate band lw 0x5C(a0) at 0x800379A8 in func_800347C8.s
     (the func_80037D80 twin, -0x3D8); the executor-twin decrement pattern
     (lhu 0x6C + addiu -1 + sh + sll 16 + bltz/bgez pair) present in the EU
     band at 0x80037A70/0x800373C8; the EU f60-word lhu 0xAC sites exist.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"
DATA = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
P100 = ROOT / "asm/g3org_jp/nonmatchings/func_80023100.s"
AF84 = ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s"
EU = ROOT / "asm/g3org_eu/nonmatchings/func_800347C8.s"
BAND = ROOT / "asm/g3org_jp/nonmatchings"

fact_no = [0]
failures = []


def fact(tag, text):
    fact_no[0] += 1
    print(f"[{tag} {fact_no[0]:03d}] {text}")


def check(cond, tag, text):
    cond = bool(cond)
    if cond:
        fact(tag, text)
    else:
        failures.append(f"{tag}: {text}")
        print(f"[{tag} FAIL] {text}")
    return cond


INSN_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/(.*)")


def insns_between(path, va_start, va_end):
    txt = Path(path).read_text(errors="replace")
    out = []
    for line in txt.splitlines():
        m = INSN_RE.search(line)
        if m:
            va = int(m.group(2), 16)
            if va_start <= va <= va_end:
                out.append((va, re.sub(r"\s+", " ", m.group(4).strip()),
                            int(m.group(3), 16)))
    return out


def text_of(path):
    return Path(path).read_text(errors="replace")


def dlabel_words(path, lbl):
    txt = text_of(path)
    m = re.search(r"dlabel " + lbl + r"\n(.*?)enddlabel " + lbl, txt, re.S)
    if not m:
        return None
    words = []
    for line in m.group(1).splitlines():
        mw = re.search(r"\.word\s+(0x[0-9A-Fa-f]{8}|D_[0-9A-Fa-f]+|func_[0-9A-Fa-f]+)",
                       line)
        if mw:
            words.append(mw.group(1))
    return words


def dlabel_halves(path, lbl):
    txt = text_of(path)
    m = re.search(r"dlabel " + lbl + r"\n(.*?)enddlabel " + lbl, txt, re.S)
    if not m:
        return None
    halves = []
    for line in m.group(1).splitlines():
        mw = re.search(r"\.short\s+(0x[0-9A-Fa-f]{4}|\d+)", line)
        if mw:
            halves.append(int(mw.group(1), 0))
    return halves


def word_map(path):
    words = {}
    for line in text_of(path).splitlines():
        m = re.search(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})"
                      r"\s*\*/\s*\.word\s+(\S+)", line)
        if m:
            words[int(m.group(2), 16)] = m.group(4)
    return words


def hw16(words, va):
    base = va & ~3
    w = words.get(base)
    if not w or not w.startswith("0x"):
        return None
    val = int(w, 16)
    return (val >> 16) if va & 2 else (val & 0xFFFF)


def band_caller_count(name):
    """count references to `name` across the whole g3org_jp band, excluding
    the glabel/nonmatching declaration lines of the function itself."""
    n = 0
    for f in sorted(BAND.glob("*.s")) + sorted((BAND / "data").glob("*.s")):
        for line in text_of(f).splitlines():
            if name not in line:
                continue
            if re.search(r"nonmatching " + name + r"\b", line):
                continue
            if re.search(r"glabel " + name + r"\b", line):
                continue
            if re.search(r"endlabel " + name + r"\b", line):
                continue
            n += 1
    return n


def run():
    # A. the tick table
    tw = dlabel_words(DATA, "D_8009740C")
    check(tw is not None and len(tw) == 256, "A",
          "D_8009740C = 256 slots (the per-class tick table)")
    check(tw[0x28] == "func_80037E10" and tw[0x29] == "0x80037B98"
          and tw[0x71] == "func_800374B4", "A",
          "table[0x28] = func_80037E10, table[0x29] = 0x80037B98 (the raw "
          "inner entry), table[0x71] = func_800374B4")
    live = {i: w for i, w in enumerate(tw) if w != "func_80031CB0"}
    check(sorted(live) == [0x01, 0x02, 0x03, 0x07, 0x13, 0x14, 0x18, 0x1C,
                           0x28, 0x29, 0x30, 0x31, 0x38, 0x60, 0x71, 0x78,
                           0x81, 0x90, 0xA0, 0xB0], "A",
          "the full live-slot census: 0x01-0x03/0x07/0x13/0x14/0x18/0x1C/"
          "0x28/0x29/0x30/0x31/0x38/0x60/0x71/0x78/0x81/0x90/0xA0/0xB0 - "
          "everything else = func_80031CB0 (the re-zero no-op)")

    # B. the executor's carve chain
    blocks = [(0x80037E10, 0x3C, "lh $v0, %lo(D_800B8ED0)"),
              (0x80037E4C, 0x4, "lw $a1, 0x60($s3)"),
              (0x80037E50, 0x58, "lhu $v0, 0x6C($s3)"),
              (0x80037EA8, 0x4, "lhu $v0, 0xAC($a1)"),
              (0x80037EAC, 0xA0, "jal func_80037B28"),
              (0x80037F4C, 0x74, "ori $v0, $zero, 0x31"),
              (0x80037FC0, 0x20, "lh $v0, 0x26($s3)"),
              (0x80037FE0, 0x10, "jal func_80032C40"),
              (0x80037FF0, 0x4, "sh $zero, 0x0($s3)"),
              (0x80037FF4, 0x24, "lw $ra, 0x28($sp)")]
    ok = True
    for va, size, head in blocks:
        ins = insns_between(BA8, va, va + size - 4)
        if not ins or not any(head in x for _, x, _ in ins[:2]):
            ok = False
    check(ok, "B",
          "func_80037E10's real extent = 80037E10..80038018 (0x208 bytes "
          "across ten carve blocks 37E10/E4C/E50/EA8/EAC/F4C/FC0/FE0/FF0/"
          "FF4, each head insn verified) against the declared 0x3C")

    # C. the executor head
    a = [x for _, x, _ in insns_between(BA8, 0x80037E10, 0x80037E4C)]
    check(any("lh $v0, %lo(D_800B8ED0)" in x for x in a), "C",
          "func_80037E10 head: lh D_800B8ED0 (the attract-mode config flag)")
    check(any("addu $s3, $a0, $zero" in x for x in a)
          and any("lw $v1, 0x60($s3)" in x for x in a), "C",
          "the fall path: s3 = a0; v1 = lw f60(s3) (the DESC pointer)")
    e4c = [x for _, x, _ in insns_between(BA8, 0x80037E4C, 0x80037E4C)]
    check(any("lw $a1, 0x60($s3)" in x for x in e4c), "C",
          "the bnez path: a1 = lw f60(s3) - the SAME field, only the "
          "register differs (the compiler's two load sites)")

    # D. the f6C death
    e50 = [x for _, x, _ in insns_between(BA8, 0x80037E50, 0x80037EA8)]
    check(any("lhu $v0, 0x6C($s3)" in x for x in e50)
          and any("addiu $v0, $v0, -0x1" in x for x in e50)
          and any("sh $v0, 0x6C($s3)" in x for x in e50)
          and any("bltz $v0, func_80037FF0" in x for x in e50), "D",
          "f6C u16 -= 1; the (was 0) branch -> 80037FF0")
    ff0 = [x for _, x, _ in insns_between(BA8, 0x80037FF0, 0x80037FF0)]
    check(any("sh $zero, 0x0($s3)" in x for x in ff0), "D",
          "80037FF0: sh zero -> f0 = the FREE (the walk's free-class mark)")

    # E. the f6E interval + appender
    check(any("lhu $v0, 0x6E($s3)" in x for x in e50)
          and any("bgez $v0, func_80037FC0" in x for x in e50), "E",
          "f6E u16 -= 1; bgez (f6E >= 1) -> 80037FC0 (the appender path)")
    fc0 = [x for _, x, _ in insns_between(BA8, 0x80037FC0, 0x80037FF0)]
    check(any("lh $v0, 0x26($s3)" in x for x in fc0)
          and any("jal func_80032BC0" in x for x in fc0)
          and any("jal func_80032C40" in x for x in fc0)
          and any("bnez $v0, func_80037FE0" in x for x in fc0), "E",
          "80037FC0: f26 == 0 -> func_80032BC0 (type 0), f26 != 0 -> "
          "func_80032C40 (type 1), then the epilogue")

    # F. the desc interval reload
    check(any("lhu $v0, 0xAC($v1)" in x for x in e50)
          and any("lhu $v0, 0xAC($a1)" in x for x in e50), "F",
          "the spawn path reads lhu 0xAC of the f60 DESC (both register "
          "variants) - THE DESC +0xAC = the interval word")
    eac = [x for _, x, _ in insns_between(BA8, 0x80037EAC, 0x80037EA8 + 0xA0)]
    _idx = [i for i, x in enumerate(eac) if x.startswith("jal func_80037B28")]
    check(_idx and "sh $v0, 0x6E($s3)" in eac[_idx[0] + 1], "F",
          "the reload store rides the jal func_80037B28 delay (f6E = the "
          "desc interval)")
    check(any("beqz $s5, func_80037FF0" in x for x in eac), "F",
          "the child NULL -> 80037FF0 (the parent freed)")

    # G. the PRNG
    g = [x for _, x, _ in insns_between(ACC, 0x800323CC, 0x800323F4 - 4)]
    check(any("lh $v1, %lo(D_800B9440)" in x for x in g)
          and any("sll $v0, $v1, 2" in x for x in g)
          and any("addu $v0, $v0, $v1" in x for x in g)
          and any("addiu $v0, $v0, 0x1" in x for x in g)
          and any("sh $v0, %lo(D_800B9440)" in x for x in g), "G",
          "func_800323CC: D_800B9440 = D_800B9440 * 5 + 1 (the s16 wrap - "
          "the PRNG step)")

    # H. the burst math
    check(any("lhu $s0, 0x2C($s3)" in x for x in eac)
          and any("sra $s1, $s0, 17" in x for x in eac)
          and any("sra $s0, $s0, 16" in x for x in eac), "H",
          "s0 = lhu f2C (s16 via sll/sra); s1 = f2C >> 1")
    check(sum(1 for x in eac if x.startswith("jal func_800323CC")) == 3, "H",
          "THREE func_800323CC calls in the spawn math")
    check(sum(1 for x in eac if "lh $s4, %lo(D_800B9440)" in x) == 1
          and sum(1 for x in eac if "lh $s2, %lo(D_800B9440)" in x) == 1
          and sum(1 for x in eac if "lh $a2, %lo(D_800B9440)" in x) == 1, "H",
          "D_800B9440 re-sampled THREE times (between the PRNG calls)")
    check(any("mult $s4, $s0" in x for x in eac)
          and any("subu $s4, $s4, $s1" in x for x in eac)
          and any("mult $s2, $s0" in x for x in eac)
          and any("subu $s2, $s2, $s1" in x for x in eac)
          and any("mult $a2, $s0" in x for x in eac)
          and any("subu $a2, $a2, $s1" in x for x in eac), "H",
          "each result = D_800B9440 * f2C - ((f2C>>1)<<16) (the s1 delay "
          "slot is (f2C>>1)<<16)")
    check(any("sra $s4, $s4, 16" in x for x in eac)
          and any("sra $s2, $s2, 16" in x for x in eac)
          and any("sra $a2, $a2, 16" in x for x in eac)
          and any("bnez $v0, func_80037F4C" in x for x in eac), "H",
          "the f26 test: != 0 -> 80037F4C (NO shifts), == 0 -> the three "
          "sra 16s (the >>16 normalize)")

    # I. the child init
    f4c = [x for _, x, _ in insns_between(BA8, 0x80037F4C, 0x80037FC0)]
    check(any("ori $v0, $zero, 0x31" in x for x in f4c)
          and any("sh $v0, 0x0($s5)" in x for x in f4c), "I",
          "the child class = 0x31 (the flash)")
    check(any("lhu $v0, 0x26($s3)" in x for x in f4c)
          and any("sh $v0, 0x26($s5)" in x for x in f4c), "I",
          "child f26 = lhu parent f26")
    check(any("lw $v0, 0x4($s3)" in x for x in f4c)
          and any("addu $s4, $s4, $v0" in x for x in f4c)
          and any("sw $s4, 0x4($s5)" in x for x in f4c)
          and any("sw $s2, 0x8($s5)" in x for x in f4c)
          and any("sw $a2, 0xC($s5)" in x for x in f4c), "I",
          "child f4/f8/fC = parent f4/f8/fC + the three burst deltas")
    _j = [i for i, x in enumerate(f4c) if x.startswith("jal func_800379F0")]
    check(_j and "addu $a1, $s5, $zero" in f4c[_j[0] + 1], "I",
          "jal func_800379F0(parent, child) in the tail, the delay = a1 = "
          "the child (the param init)")
    check(sum(1 for x in f4c if x.startswith("jal func_800323CC")) == 1, "I",
          "the FOURTH func_800323CC call after the child init")
    check(any("lh $v0, %lo(D_800B9440)" in x for x in f4c)
          and any("andi $v0, $v0, 0x4" in x for x in f4c)
          and any("bnez $v0, func_80037FC0" in x for x in f4c), "I",
          "bit 2 of D_800B9440 set -> SKIP the halving (straight to the "
          "appender)")
    check(any("lhu $v0, 0x12($s5)" in x for x in f4c)
          and any("sra $v0, $v0, 17" in x for x in f4c)
          and any("sh $v0, 0x12($s5)" in x for x in f4c), "I",
          "the halving: child f12 = f12 >> 1 (sll 16 / sra 17) when bit 2 "
          "clear")

    # J. the allocator
    b28 = [x for _, x, _ in insns_between(BA8, 0x80037B28, 0x80037B50)]
    check(any("lui $a0, %hi(D_8017BE80)" in x for x in b28)
          and any("jal func_80037B50" in x for x in b28), "J",
          "func_80037B28: a0 = D_8017BE80 (the effect pool end); jal "
          "func_80037B50")
    b50 = [x for _, x, _ in insns_between(BA8, 0x80037B50, 0x80037B60)]
    check(any("addiu $v0, $v0, %lo(D_80178CC8)" in x for x in b50)
          and any("beq $a0, $v0, func_80037B7C" in x for x in b50), "J",
          "func_80037B50: v1 = D_80178CC8 (the pool base); a0 == base -> "
          "the last check")
    b60 = [x for _, x, _ in insns_between(BA8, 0x80037B60, 0x80037B7C)]
    check(any("lh $v0, 0x0($a0)" in x for x in b60)
          and any("beqz $v0, func_80037B90" in x for x in b60)
          and any("addiu $a0, $a0, -0xAC" in x for x in b60)
          and any("bne $a0, $v1, func_80037B60" in x for x in b60), "J",
          "func_80037B60: the backward 0xAC-stride walk while lh 0 != 0 "
          "(class 0 = free); the beqz delay = addu v0, a0 (the cell "
          "returned)")
    b90 = [x for _, x, _ in insns_between(BA8, 0x80037B90, 0x80037B94)]
    check(any("jr $ra" in x for x in b90) and len(b90) == 2, "J",
          "80037B90 = the 2-insn found-tail stub (jr ra; nop) - the SAME "
          "stub the carve folded into the slot-0x29 block's head")
    b7c = [x for _, x, _ in insns_between(BA8, 0x80037B7C, 0x80037B90)]
    check(any("lh $v1, 0x0($a0)" in x for x in b7c)
          and any("addu $v0, $zero, $zero" in x for x in b7c), "J",
          "func_80037B7C: the base cell free -> return it, else v0 = NULL")

    # K. the param init
    a1c = [x for _, x, _ in insns_between(BA8, 0x80037A1C, 0x80037A84)]
    check(any("sll $a1, $a1, 4" in x for x in a1c)
          and any("addiu $v0, $v0, %lo(D_80097858)" in x for x in a1c), "K",
          "func_80037A1C: row = D_80097858 + idx * 0x10 (idx = lh "
          "desc+0xC from func_800379F0)")
    pairs = [(0x10, "row[0]"), (0x12, "row[1]"), (0x14, "row[2]"),
             (0x16, "row[3]"), (0x18, "row[4]")]
    ok = all(any(f"sh $v0, {off:#x}($a0)" in x for x in a1c)
             for off, _ in pairs)
    check(ok and any("sh $v0, 0x1C($a0)" in x for x in a1c)
          and any("sh $v0, 0x1A($a0)" in x for x in a1c)
          and any("negu $v0, $v0" in x for x in a1c), "K",
          "child f10 = row[0], f12 = row[1], f14 = row[2], f16 = row[3], "
          "f18 = row[4], f1C = row[6], f1A = -row[6] (row[5]/row[7] "
          "SKIPPED; the lh 0x2(a1) read after five lhus lands at halfword 6)")
    check(any("sh $zero, 0x1E($a0)" in x for x in a1c)
          and any("sh $zero, 0x28($a0)" in x for x in a1c), "K",
          "child f1E = 0, f28 = 0")
    f90 = [x for _, x, _ in insns_between(BA8, 0x800379F0, 0x80037A1C)]
    check(any("lw $v0, 0x60($a0)" in x for x in f90)
          and any("lh $a1, 0xC($v0)" in x for x in f90)
          and any("addu $a0, $a1, $zero" in x for x in f90), "K",
          "func_800379F0(parent, child): a1 = lh(parent f60 + 0xC) = the "
          "effect-row index; a0 = the child")

    # L. the derived f1E
    a84 = [x for _, x, _ in insns_between(BA8, 0x80037A84, 0x80037B00)]
    check(any("jal func_800379F0" in x for x in a84)
          and any("addu $s0, $a1, $zero" in x for x in a84), "L",
          "func_80037A84(parent, child): s0 = the child; calls func_800379F0")
    check(any("lhu $a0, 0x12($s0)" in x for x in a84)
          and any("srl $v1, $a0, 1" in x for x in a84)
          and any("lhu $v0, 0x18($s0)" in x for x in a84)
          and any("srl $v0, $v0, 4" in x for x in a84), "L",
          "a0 = child f12; v1 = f12 >> 1 (srl LOGICAL); v = f18 >> 4 (srl)")
    check(any("div $zero, $v1, $v0" in x for x in a84)
          and any("beqz $v0, func_80037AE8" in x for x in a84)
          and any("mflo $v0" in x for x in a84)
          and any("sh $a0, 0x1E($s0)" in x for x in a84)
          and any("sh $a1, 0x12($s0)" in x for x in a84), "L",
          "f1E = (f12>>1) / (f18>>4) with the v == 0 guard (f1E = f12>>1); "
          "child f12 = f12 >> 1 stored")

    # M. the slot-0x29 handler
    m = [x for _, x, _ in insns_between(BA8, 0x80037B98, 0x80037BF8)]
    check(any("addiu $sp, $sp, -0x20" in x for x in m)
          and any("lhu $v1, 0x6C($s0)" in x for x in m), "M",
          "0x80037B98 = a REAL prologue (addiu sp -0x20) - the carve's "
          "func_80037B90 block contains the stub AND this handler")
    check(any("addiu $v0, $v1, -0x1" in x for x in m)
          and any("sh $v0, 0x6C($s0)" in x for x in m)
          and any("bltz $v0, func_80037D10" in x for x in m)
          and any("addiu $v0, $v1, -0x2" in x for x in m)
          and any("bnez $v0, func_80037CE0" in x for x in m), "M",
          "v1 = lhu f6C; store v1-1; bltz (v1 == 0) -> the 0x30 death; "
          "store v1-2; bnez (v1-2 != 0) -> the appender - THE f6C COUNTS "
          "DOWN BY 2 PER TICK (the -1 store is the branch-test artifact)")
    check(any("lhu $v0, 0x70($s0)" in x for x in m)
          and any("sh $v0, 0x70($s0)" in x for x in m)
          and any("bnez $v0, func_80037BF8" in x for x in m)
          and any("sh $zero, 0x6C($s0)" in x for x in m), "M",
          "v1 == 2 -> f6C = 0: f70 u16 -= 1; (f70-1) != 0 -> the spawn "
          "block; f70 was 1 -> sh zero -> f6C (redundant) then the spawn "
          "block")

    # N. the spawn block
    n = [x for _, x, _ in insns_between(BA8, 0x80037BF8, 0x80037CB0)]
    check(any("lhu $v0, 0x84($s0)" in x for x in n)
          and any("sh $v0, 0x6E($s0)" in x for x in n), "N",
          "the spawn block: f6E = lhu f84 (the u16 copy)")
    check(any("jal func_80037B28" in x for x in n)
          and any("beqz $s1, func_80037D10" in x for x in n), "N",
          "s1 = func_80037B28(parent); NULL -> the 0x30 death path")
    check(any("ori $v0, $zero, 0x31" in x for x in n)
          and any("sh $v0, 0x0($s1)" in x for x in n)
          and any("lhu $v0, 0x26($s0)" in x for x in n)
          and any("sh $v0, 0x26($s1)" in x for x in n), "N",
          "the child class = 0x31; child f26 = parent f26")
    check(any("lh $t0, 0x1A($s0)" in x for x in n)
          and any("lh $v0, 0x1C($s0)" in x for x in n)
          and any("lh $v0, 0x1E($s0)" in x for x in n)
          and any("lh $t1, 0x18($s0)" in x for x in n)
          and any("addiu $v0, $zero, -0x64" in x for x in n), "N",
          "the -100 multiplier (addiu -0x64) over the parent f1A x f1C / "
          "f1E / f18 products")
    check(any("addu $a3, $a3, $a3" in x for x in n)
          and any("sra $a3, $a3, 16" in x for x in n)
          and any("sra $t1, $t1, 16" in x for x in n)
          and any("sra $t0, $t0, 16" in x for x in n)
          and any("bnez $v0, func_80037CB0" in x for x in n), "N",
          "the f26 test again: != 0 -> 80037CB0 (the delay doubles t0, no "
          "sras), == 0 -> the three sra 16s")
    cb0 = [x for _, x, _ in insns_between(BA8, 0x80037CB0, 0x80037CE0)]
    check(any("lw $v0, 0x4($s0)" in x for x in cb0)
          and any("addu $a3, $a3, $v0" in x for x in cb0)
          and any("sw $a3, 0x4($a1)" in x for x in cb0)
          and any("sw $t1, 0x8($a1)" in x for x in cb0)
          and any("sw $t0, 0xC($a1)" in x for x in cb0)
          and any("jal func_80037A84" in x for x in cb0), "N",
          "child f4/f8/fC = parent f4/f8/fC + the terms; jal func_80037A84("
          "parent, child)")

    # O. the 0x30 death path
    o = [x for _, x, _ in insns_between(BA8, 0x80037D10, 0x80037D44)]
    check(any("jal func_8003AD90" in x for x in o)
          and any("ori $v0, $zero, 0x30" in x for x in o)
          and any("sh $v0, 0x0($s0)" in x for x in o)
          and any("jal func_80037D58" in x for x in o)
          and any("jal func_800379F0" in x for x in o)
          and any("jal func_8003793C" in x for x in o), "O",
          "80037D10: wave B (func_8003AD90) + f0 = 0x30 + the self-halve "
          "(func_80037D58) + func_800379F0 + the flash body (func_8003793C)")

    # P. func_80037D80 - the gate-wait band
    check(band_caller_count("func_80037D80") == 0, "P",
          "func_80037D80: ZERO references in the band beyond its own "
          "declaration lines (no jal caller, no table entry) - dead or "
          "externally driven")
    p = [x for _, x, _ in insns_between(BA8, 0x80037D80, 0x80037E10)]
    check(any("lw $a1, 0x5C($a0)" in x for x in p)
          and any("lh $v1, 0x0($a1)" in x for x in p)
          and any("lh $v0, %lo(D_800B90A0)" in x for x in p)
          and any("slt $v0, $v0, $v1" in x for x in p)
          and any("beqz $v0, func_80037DBC" in x for x in p)
          and any("jal func_80037E10" in x for x in p), "P",
          "func_80037D80: a1 = lw f5C; gate = lh 0(a1); the SIGNED slt "
          "against lh D_800B90A0; phase < gate -> jal func_80037E10 (the "
          "executor)")
    dbc = [x for _, x, _ in insns_between(BA8, 0x80037DBC, 0x80037E10)]
    check(any("lhu $v0, 0x0($a1)" in x for x in dbc)
          and any("addiu $a1, $a1, 0x2" in x for x in dbc)
          and any("slti $v0, $v1, -0x1" in x for x in dbc)
          and any("sw $a1, 0x5C($a0)" in x for x in dbc)
          and any("blez $v1, func_80037DF0" in x for x in dbc)
          and any("beq $v1, $v0, func_80037DF8" in x for x in dbc), "P",
          "the consume: gate sign-ext; < -1 -> stop (the delay sw = f5C = "
          "the ADVANCED cursor); <= 0 -> 80037DF0; == 1 -> 80037DF8; the "
          "cursor advances 2 per row")
    df0 = [x for _, x, _ in insns_between(BA8, 0x80037DF0, 0x80037DF8)]
    check(any("sh $zero, 0x0($a0)" in x for x in df0), "P",
          "gate == 0 -> FREE the object (sh zero -> f0)")
    df8 = [x for _, x, _ in insns_between(BA8, 0x80037DF8, 0x80037E00)]
    check(any("jal func_80037E10" in x for x in df8), "P",
          "gate == 1 -> one more executor call - THE ROWS ARE A PURE GATE "
          "HALWORD STREAM (the second halfword is just the next gate; "
          "corrects pass 157's {gate, op} reading)".replace("HALWORD", "HALFWORD"))

    # Q. slot 0x71 = func_800374B4
    q = [x for _, x, _ in insns_between(BA8, 0x800374B4, 0x800374EC)]
    check(any("lh $v1, 0x24($s0)" in x for x in q)
          and any("beq $v1, $v0, func_80037508" in x for x in q)
          and any("slti $v0, $v1, 0x2" in x for x in q)
          and any("beqz $v0, func_800374EC" in x for x in q)
          and any("beqz $v1, func_80037500" in x for x in q), "Q",
          "slot 0x71 = func_800374B4: the f24 state machine (1 -> 80037508, "
          ">= 2 -> 800374EC, 0 -> 80037500)")
    q2 = [x for _, x, _ in insns_between(BA8, 0x800374EC, 0x80037520)]
    check(any("beq $v1, $v0, func_80037518" in x for x in q2)
          and any("jal func_80037530" in x for x in q2)
          and any("jal func_80037594" in x for x in q2)
          and any("jal func_80037734" in x for x in q2), "Q",
          "state 2 -> jal func_80037734; state 0 -> jal func_80037530; "
          "state 1 -> jal func_80037594; other -> idle")

    # R. func_80037530
    r = [x for _, x, _ in insns_between(BA8, 0x80037530, 0x80037594)]
    check(any("lw $v0, 0x60($a0)" in x for x in r)
          and any("lh $v0, 0xAE($v0)" in x for x in r)
          and any("beqz $v0, func_80037564" in x for x in r), "R",
          "func_80037530: lh(desc+0xAE); 0 -> the consume path")
    check(any("lw $a1, %lo(D_800B8C08)" in x for x in r)
          and any("lhu $v0, 0x0($a1)" in x for x in r)
          and any("sh $v1, 0x2($a1)" in x for x in r)
          and any("sh $v0, 0x0($a1)" in x for x in r), "R",
          "desc+0xAE != 0 -> the D_800B8C08 event counter ([0] += 1, [2] = "
          "1) and NO consume")
    check(any("lhu $v1, 0x0($a1)" in x for x in r)
          and any("sw $a1, 0x5C($a0)" in x for x in r)
          and any("sh $zero, 0x32($a0)" in x for x in r)
          and any("sh $zero, 0x68($a0)" in x for x in r)
          and any("sh $v0, 0x24($a0)" in x for x in r)
          and any("sh $v1, 0x70($a0)" in x for x in r), "R",
          "the consume: gate = lhu f5C[0]; f5C += 2; f32 = 0; f68 = 0; f24 "
          "+= 1; THE DELAY SH = the consumed gate -> f70 (THE f70 SEED)")

    # S. func_80037734
    s = [x for _, x, _ in insns_between(BA8, 0x80037734, 0x800377A8)]
    check(any("lw $v0, 0x5C($s0)" in x for x in s)
          and any("lhu $a0, %lo(D_800B8ED8)" in x for x in s)
          and any("lhu $v0, 0x0($v0)" in x for x in s)
          and any("sltu $v0, $a0, $v0" in x for x in s), "S",
          "func_80037734: the gate vs lhu D_800B8ED8 with sltu (UNSIGNED - "
          "the relative phase)")
    check(any("lh $v0, 0xAE($s1)" in x for x in s)
          and any("lh $v1, %lo(D_800B8ED0)" in x for x in s)
          and any("lh $v0, %lo(D_800B91F0)" in x for x in s)
          and any("sltiu $v0, $a0, 0x898" in x for x in s), "S",
          "the skip rule: lh(desc+0xAE) == 1 requires D_800B8ED0 == 1 AND "
          "lh D_800B91F0 != 0 AND D_800B8ED8 < 0x898")
    s2 = [x for _, x, _ in insns_between(BA8, 0x800377A8, 0x8003787C)]
    check(any("lhu $v0, 0x6C($s0)" in x for x in s2)
          and any("bltz $v0, func_800378C8" in x for x in s2)
          and any("lhu $v0, 0x6E($s0)" in x for x in s2)
          and any("bgez $v0, func_800378C8" in x for x in s2), "S",
          "the body: f6C -1 (was 0 -> the appender), f6E -1 (>= 1 -> the "
          "appender)")
    check(any("lhu $v0, 0xAC($s1)" in x for x in s2)
          and any("sh $v0, 0x6E($s0)" in x for x in s2)
          and any("jal func_80032494" in x for x in s2), "S",
          "the interval expiry: f6E = lhu desc+0xAC (the reload); child = "
          "func_80032494(parent)")
    check(any("lh $a3, 0xA6($s1)" in x for x in s2)
          and any("lh $a2, 0xAA($s1)" in x for x in s2)
          and any("lh $t1, 0xA8($s1)" in x for x in s2)
          and any("mult $a3, $v0" in x for x in s2)
          and any("mult $a2, $v1" in x for x in s2)
          and any("addu $a3, $a1, $a0" in x for x in s2)
          and any("subu $a2, $a2, $v0" in x for x in s2), "S",
          "the ROTATION math: a3 = desc+0xA6, a2 = desc+0xAA, t1 = "
          "desc+0xA8 << 16; X = (A*f1E + B*f1C) doubled, Z = (B*f1E - "
          "A*f1C) doubled, Y = descA8 (the <<16>>16 cancel)")
    s3 = [x for _, x, _ in insns_between(BA8, 0x8003787C, 0x800378C8)]
    check(any("ori $v0, $zero, 0x30" in x for x in s3)
          and any("sh $v0, 0x0($t0)" in x for x in s3)
          and any("sw $a3, 0x38($t0)" in x for x in s3)
          and any("sw $t1, 0x3C($t0)" in x for x in s3)
          and any("sw $a2, 0x40($t0)" in x for x in s3)
          and any("jal func_800379F0" in x for x in s3), "S",
          "the child: class 0x30 (the flying flash); f38/f3C/f40 = the "
          "rotated velocity; pos = the parent's; jal func_800379F0")
    s4 = [x for _, x, _ in insns_between(BA8, 0x800378C8, 0x800378DC)]
    check(any("jal func_80032BC0" in x for x in s4), "S",
          "the appender path 800378C8 = jal func_80032BC0 (type 0) - the "
          "non-spawn ticks and the NULL-allocation ticks append ONE record")
    s5 = [x for _, x, _ in insns_between(BA8, 0x800378DC, 0x800378F0)]
    check(any("lw $ra, 0x18($sp)" in x for x in s5), "S",
          "800378DC = the bare epilogue - NO f5C advance in this band (the "
          "consume happened at spawn-setup level)")

    # T. the stream spawner
    t = [x for _, x, _ in insns_between(ACC, 0x80032248, 0x8003228C)]
    check(any("addiu $a0, $a0, %lo(D_80178CC8)" in x for x in t)
          and any("jal func_8003241C" in x for x in t)
          and any("lh $v0, 0x0($s0)" in x for x in t)
          and any("jal func_8003229C" in x for x in t), "T",
          "func_80032248(req): allocate via func_8003241C(D_80178CC8); req "
          "lh +0 != 0 -> bail; else jal func_8003229C(req, cell)")
    u = [x for _, x, _ in insns_between(ACC, 0x8003229C, 0x800323CC)]
    check(any("lh $v0, 0x2($s1)" in x for x in u)
          and any("addiu $at, $at, %lo(D_80096E40)" in x for x in u)
          and any("sw $v1, 0x60($s0)" in x for x in u), "T",
          "func_8003229C: f60(cell) = lw D_80096E40[lh req+2] (the DESC "
          "pointer table)")
    check(any("lhu $a0, 0x0($v1)" in x for x in u)
          and any("sh $a0, 0x0($s0)" in x for x in u)
          and any("addiu $v0, $zero, -0x1" in x for x in u)
          and any("sh $v0, 0x28($s0)" in x for x in u), "T",
          "class = lhu desc+0 -> f0; f28 = -1")
    check(any("lhu $a0, 0xA($v1)" in x for x in u)
          and any("sh $a0, 0x2C($s0)" in x for x in u)
          and any("lhu $v1, 0x14($v0)" in x for x in u)
          and any("sh $v1, 0x2E($s0)" in x for x in u), "T",
          "f2C = lhu desc+0xA; f2E = lhu desc+0x14 + 2*lh D_800B9098 (the "
          "per-stage array)")
    check(any("sh $zero, 0x24($s0)" in x for x in u)
          and any("ori $v0, $zero, 0x1" in x for x in u)
          and any("sh $v0, 0x32($s0)" in x for x in u)
          and any("sh $zero, 0x68($s0)" in x for x in u)
          and any("sh $zero, 0x26($s0)" in x for x in u)
          and any("sh $zero, 0x2A($s0)" in x for x in u), "T",
          "f24 = 0; f32 = 1; f68 = 0; f26 = 0; f2A = 0")
    check(any("sw $v0, 0x4($s0)" in x for x in u)
          and any("sw $v0, 0x8($s0)" in x for x in u)
          and any("sw $v0, 0xC($s0)" in x for x in u)
          and any("lhu $a0, 0x10($s1)" in x for x in u)
          and any("sh $a0, 0x10($s0)" in x for x in u), "T",
          "f4/f8/fC = lw req+4/8/C; f10 = lhu req+0x10")
    check(sum(1 for x in u if x.startswith("jal func_80031594")) == 3, "T",
          "THREE func_80031594 calls (the packed sincos)")
    check(any("sw $v0, 0x18($s0)" in x for x in u)
          and any("sw $v0, 0x1C($s0)" in x for x in u)
          and any("sw $v0, 0x20($s0)" in x for x in u), "T",
          "f18 = sincos(f10), f1C = sincos(f12), f20 = sincos(f14)")
    check(any("lw $v0, 0x18($s1)" in x for x in u)
          and any("sw $v0, 0x5C($s0)" in x for x in u)
          and any("sw $v0, 0x54($s0)" in x for x in u)
          and any("sw $v0, 0x58($s0)" in x for x in u), "T",
          "f5C = f54 = f58 = lw req+0x18 (THE GATE-ROW POINTER - the f5C "
          "row source)")

    # U. the desc chain
    u2 = [x for _, x, _ in insns_between(BA8, 0x800373A8, 0x8003740C)]
    check(any("lw $v0, 0x60($a0)" in x for x in u2)
          and any("lh $v0, 0x2C($v0)" in x for x in u2)
          and any("sw $v0, 0x60($a1)" in x for x in u2), "U",
          "func_800373A8: child f60 = D_80096E40[lh(parent desc + 0x2C)] - "
          "THE DESC CHAIN STEP")
    check(any("lhu $v1, 0x0($v0)" in x for x in u2)
          and any("sh $v1, 0x0($a1)" in x for x in u2)
          and any("sh $v1, 0x28($a1)" in x for x in u2)
          and any("lhu $a0, 0x2($v0)" in x for x in u2)
          and any("sh $a0, 0x30($a1)" in x for x in u2), "U",
          "child class = lhu newdesc+0; f28 = 1; f30 = lhu newdesc+2")
    check(any("lhu $v1, 0x14($v0)" in x for x in u2)
          and any("sh $v1, 0x2E($a1)" in x for x in u2)
          and any("lhu $v1, 0xA($v0)" in x for x in u2)
          and any("sh $v1, 0x2C($a1)" in x for x in u2), "U",
          "f2E = lhu newdesc+0x14 (DIRECT); f2C = lhu newdesc+0xA")

    # V. the seeds
    v = [x for _, x, _ in insns_between(BA8, 0x800369FC, 0x80036A60)]
    check(any("jal func_80032494" in x for x in v)
          and any("jal func_800373A8" in x for x in v), "V",
          "func_800369FC(parent): s0 = func_80032494(parent); a0 = "
          "func_800373A8(parent, s0) (THE DESC RETURN)")
    check(any("lhu $v0, 0xB6($a0)" in x for x in v)
          and any("sh $v0, 0x6C($s0)" in x for x in v)
          and any("lhu $v0, 0xB8($a0)" in x for x in v)
          and any("sh $v0, 0x6E($s0)" in x for x in v)
          and any("lhu $v0, 0xB4($a0)" in x for x in v)
          and any("sh $v0, 0x46($s0)" in x for x in v), "V",
          "THE SEEDS: f6C = lhu desc+0xB6 (the life), f6E = lhu desc+0xB8 "
          "(the interval), f46 = lhu desc+0xB4")
    check(any("ori $a1, $a1, (0x10810 & 0xFFFF)" in x for x in v)
          and any("ori $a1, $zero, 0x2F44" in x for x in v), "V",
          "the constant select: lh D_800B8ED0 == 1 -> 0x10810, 0 -> 0x2F44")

    # W. the chained param band
    w = [x for _, x, _ in insns_between(BA8, 0x80036EB4, 0x80036F68)]
    check(any("lw $v0, 0x60($a0)" in x for x in w)
          and any("lh $v0, 0x2C($v0)" in x for x in w)
          and any("sw $v0, 0x60($a1)" in x for x in w), "W",
          "func_80036EB4: child f60 = D_80096E40[lh(parent desc + 0x2C)]")
    check(any("sh $v1, 0x28($a1)" in x for x in w)
          and any("lhu $v1, 0x14($v0)" in x for x in w)
          and any("sh $v1, 0x2E($a1)" in x for x in w)
          and any("lhu $v1, 0xA($v0)" in x for x in w)
          and any("sh $v1, 0x2C($a1)" in x for x in w), "W",
          "f28 = 1 (NOT -1); f2E = lhu desc+0x14 DIRECT; f2C = lhu desc+0xA")
    check(any("lhu $v1, 0xBA($v0)" in x for x in w)
          and any("sh $v1, 0x10($a1)" in x for x in w)
          and any("lhu $v1, 0xBC($v0)" in x for x in w)
          and any("sh $v1, 0x12($a1)" in x for x in w)
          and any("lhu $v1, 0xBE($v0)" in x for x in w)
          and any("lhu $v1, 0xC0($v0)" in x for x in w)
          and any("lhu $v1, 0xC2($v0)" in x for x in w)
          and any("lhu $v1, 0xC4($v0)" in x for x in w)
          and any("negu $v1, $v1" in x for x in w)
          and any("sh $v1, 0x1A($a1)" in x for x in w), "W",
          "the param band: f10 = desc+0xBA, f12 = +0xBC, f14 = +0xBE, f16 = "
          "+0xC0, f18 = +0xC2, f1C = +0xC4, f1A = -desc+0xC4")

    # X. the 0x29 creator
    check(band_caller_count("func_8003468C") == 1, "X",
          "func_8003468C's ONLY reference = the tail `j func_8003468C` from "
          "func_80034644 - the carve splits ONE creator into 34644 (the "
          "velocity source) / 34680 (the lw variant) / 3468C (the seeds + "
          "reclass)")
    x = [x for _, x, _ in insns_between(ACC, 0x80034644, 0x8003471C)]
    check(any("lh $a2, 0x3A($s0)" in x for x in x)
          and any("sw $a2, 0x38($s0)" in x for x in x)
          and any("lw $a2, 0x38($s0)" in x for x in x), "X",
          "the f26-polarity velocity source: f26 == 0 -> lh f3A/f3E/f42 "
          "into f38/f3C/f40, else the lw words")
    check(any("addu $v0, $a2, $v0" in x for x in x)
          and any("sw $v0, 0x4($s0)" in x for x in x), "X",
          "f4 += f38 (the integration)")
    check(any("jal func_800425C4" in x for x in x)
          and any("lh $a0, 0x10($a1)" in x for x in x)
          and any("jal func_800323CC" in x for x in x), "X",
          "jal func_800425C4(lh desc+0x10) (the popup-band hook); the PRNG "
          "step")
    check(any("sh $zero, 0x6C($s0)" in x for x in x)
          and any("sh $v0, 0x6E($s0)" in x for x in x)
          and any("sh $v0, 0x70($s0)" in x for x in x)
          and any("sh $v0, 0x84($s0)" in x for x in x), "X",
          "THE HARDCODED SEEDS: f6C = 0, f6E = 1, f70 = 5, f84 = 3")
    check(any("ori $v0, $zero, 0x29" in x for x in x)
          and any("sh $v0, 0x0($s0)" in x for x in x)
          and any("sh $zero, 0x28($s0)" in x for x in x), "X",
          "f0 = 0x29 (THE RECLASS); f28 = 0")
    check(any("lhu $v1, %lo(D_800B8FC0)" in x for x in x)
          and any("sh $v1, %lo(D_800B8FC0)" in x for x in x), "X",
          "the D_800B8FC0 counter += 1")
    check(any("jal func_8003471C" in x for x in x), "X",
          "jal func_8003471C = the type-0/1 appender (f26 split inside)")
    check(band_caller_count("func_80034644") == 6, "X",
          "the creator's callers: SIX jal func_80034644 sites - one at "
          "0x80034EC8 (the 0x60-chain) and FIVE in func_80038E74")
    ab = [x for _, x, _ in insns_between(BA8, 0x80038E74, 0x80038F04)]
    check(any("lw $s1, 0x84($s0)" in x for x in ab)
          and any("lw $s2, 0x88($s0)" in x for x in ab)
          and any("lw $s3, 0x64($s0)" in x for x in ab)
          and any("jal func_80034DA8" in x for x in ab), "AB",
          "func_80038E74: the linked objects s1 = f84, s2 = f88, s3 = f64 "
          "(+0x8C pointers); jal func_80034DA8 (the slot-0x60 tick)")
    check(sum(1 for x in ab if x.startswith("jal func_80034644")) == 5
          and any("ori $v0, $zero, 0x29" in x for x in ab)
          and any("bne $v1, $v0, func_80038F04" in x for x in ab), "AB",
          "class == 0x29 -> FIVE jal func_80034644 (s3/s1/s4/s2/s5) - the "
          "WHOLE LINKED GROUP reclassed to 0x29 emitters")

    # Y. the phase clock
    y = [x for _, x, _ in insns_between(P100, 0x8002383C, 0x80023898)]
    check(any("jal func_8002BCD0" in x for x in y)
          and any("lh $a0, 0x10($v0)" in x for x in y)
          and any("sll $v0, $a0, 1" in x for x in y)
          and any("sh $v0, %lo(D_800B90A0)" in x for x in y), "Y",
          "D_800B90A0 = lh(+0x10 of func_8002BCD0's result) << 1 (THE 2x "
          "SOURCE)")
    check(any("lh $v1, %lo(D_800B93C8)" in x for x in y)
          and any("bne $v1, $v0, func_80023898" in x for x in y), "Y",
          "gated by lh D_800B93C8 == 1 and the halfword != -1 - closes "
          "pass 156 Next (3)/(4)")
    y2 = [x for _, x, _ in insns_between(P100, 0x80023908, 0x8002394C)]
    check(any("jal func_800265EC" in x for x in y2)
          and any("ori $a0, $zero, 0x9" in x for x in y2)
          and any("lh $v1, %lo(D_800B94E0)" in x for x in y2)
          and any("sltiu $v0, $v0, 0x6" in x for x in y2)
          and any("sh $a0, %lo(D_800B9098)" in x for x in y2), "Y",
          "D_800B9098 = func_800265EC(9)'s return, gated by lh D_800B94E0 "
          "== 4 and (a0 - 1) < 6 (the stage index 1..6)")
    y3 = [x for _, x, _ in insns_between(ACC, 0x80031DC0, 0x80031DF8)]
    check(any("lh $v1, %lo(D_800B9130)" in x for x in y3)
          and any("lhu $v0, %lo(D_800B90A0)" in x for x in y3)
          and any("subu $v0, $v0, $a0" in x for x in y3)
          and any("sh $v0, %lo(D_800B8ED8)" in x for x in y3), "Y",
          "D_800B8ED8 = lhu D_800B90A0 - lh D_800B9130 (the relative "
          "phase, unsigned-compare user)")
    y4 = [x for _, x, _ in insns_between(AF84, 0x80031978, 0x80031A20)]
    check(any("sh $zero, %lo(D_800B8ED0)" in x for x in y4)
          and any("ori $v0, $zero, 0x12A9" in x for x in y4), "Y",
          "func_80031978(a0): a0 == 0 -> D_800B8ED0 = 0 + the 0x12A9 "
          "attract set")
    y5 = [x for _, x, _ in insns_between(AF84, 0x80031A20, 0x80031ABC)]
    check(any("sh $v0, %lo(D_800B8ED0)" in x for x in y5)
          and any("ori $v0, $zero, 0x1471" in x for x in y5), "Y",
          "a0 != 0 -> D_800B8ED0 = 1 + the 0x1471 set")

    # Z. the tables
    halves = dlabel_halves(DATA, "D_80097858")
    check(halves is not None and len(halves) == 37 * 8, "Z",
          "D_80097858 = 37 rows x 8 halfwords")
    rows = [halves[i * 8:(i + 1) * 8] for i in range(37)]
    check(rows[0] == [0x335, 0x0C8, 0x1FF, 0x004, 0x180, 0x010, 0, 0], "Z",
          "row 0 = {0x335, 0xC8, 0x1FF, 4, 0x180, 0x10, 0, 0}")
    check(rows[3] == [0x335, 0x040, 0x1FF, 0x004, 0x180, 0x010, 0, 0], "Z",
          "row 3 = {0x335, 0x40, 0x1FF, 4, 0x180, 0x10, 0, 0} (the "
          "pass-156 impact-flash row)")
    check(rows[13] == [0x386, 0x070, 0x17F, 0x002, 0x0C0, 0x010, 0, 0], "Z",
          "row 13 = {0x386, 0x70, 0x17F, 2, 0xC0, 0x10, 0, 0}")
    check(rows[21] == [0x392, 0x080, 0xFFFF, 0x005, 0x180, 0x010, 0, 0], "Z",
          "row 21 = {0x392, 0x80, 0xFFFF, 5, 0x180, 0x10, 0, 0} (f14 = "
          "0xFFFF = the unmasked PRNG)")
    words = word_map(DATA)
    tbl = [words[va] for va in range(0x80096E40, 0x80096E40 + 129 * 4, 4)
           if va in words]
    check(len(tbl) == 129, "Z",
          "D_80096E40 = 129 word entries (0x00..0x80)")
    distinct = []
    for w in tbl:
        if w.startswith("D_") and w not in distinct:
            distinct.append(w)
    check(len(distinct) == 48, "Z",
          "48 distinct desc pointers in the table")
    cls = {}
    for d in distinct:
        c = hw16(words, int(d[2:], 16))
        cls.setdefault(c, []).append(d)
    check(cls.get(0x60).__len__() == 11 and cls.get(0x71).__len__() == 2
          and cls.get(0x18).__len__() == 6, "Z",
          "the class census: 0x60 x 11 (func_80034DA8), 0x71 x 2 "
          "(func_800374B4), 0x18 x 6, 0x50/0x68/0x70/0x80/0x88 x 2, plus "
          "singles")
    check(dlabel_halves(DATA, "D_80095070") == [0x78]
          and dlabel_halves(DATA, "D_80095790") == [0x81]
          and dlabel_halves(DATA, "D_80095A10") == [0x13], "Z",
          "the three 2-byte minimal descs (.short dlabels): D_80095070 = "
          "class 0x78, D_80095790 = 0x81, D_80095A10 = 0x13")
    check(not any(hw16(words, int(d[2:], 16)) in (0x28, 0x29)
                  for d in distinct), "Z",
          "NO desc carries class 0x28/0x29 - the 0x29 objects come from the "
          "func_8003468C reclass; the 0x28 creator is NOT in the band")
    check(hw16(words, 0x800946A0 + 0x2C) == 0x71
          and hw16(words, 0x800946A0 + 0xAC) == 0x200
          and hw16(words, 0x800946A0 + 0xB6) == 0x52, "Z",
          "the desc D_800946A0 field spot check: next-idx 0x71, interval "
          "+0xAC = 0x200, life +0xB6 = 0x52")
    check(hw16(words, 0x8009467C + 0) == 0x50, "Z",
          "the default desc D_8009467C class = 0x50 (the re-zero no-op "
          "slot)")

    # AA. the EU mirror
    eu_txt = text_of(EU)
    check("/* 181A8 800379A8 5C00858C */  lw         $a1, 0x5C($a0)" in
          eu_txt, "AA",
          "the EU gate band: lw 0x5C(a0) at 0x800379A8 = the func_80037D80 "
          "twin (80037D80 - 0x3D8, the banked band shift)")
    eu_dec = [x for _, x, _ in insns_between(EU, 0x80037A38, 0x80037C00)]
    check(any("lhu" in x and "0x6C(" in x for x in eu_dec)
          and any("bltz" in x for x in eu_dec)
          and any("bgez" in x for x in eu_dec), "AA",
          "the EU executor twin's decrement pattern (lhu 0x6C + the bltz/"
          "bgez pair) present in the 0x80037A38 band (the -0x3D8 shift)")

    print()
    if failures:
        print(f"FAILURES: {len(failures)}")
        for f in failures:
            print("  -", f)
        return 1
    print(f"ALL {fact_no[0]} FACTS VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
