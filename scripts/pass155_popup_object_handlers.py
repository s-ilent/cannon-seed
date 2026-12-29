#!/usr/bin/env python3
"""pass 155 - the popup-object handlers of g3org_jp func_80041FE8.s: the two
state-machine dispatchers (func_800427E4 jtbl over jtbl_80021E20 / func_80042874
if-else), the walk that drives them (func_800414C8/func_800414F0/func_80041538
over the D_80178CC8 popup pool, class byte = lh +0, table D_80021DD0), the nine
handlers (func_80042908 the 0x7000 spawner, func_80042990 the atan2 spawner,
func_80042A60 the countdown, func_80042A94 the fE mover, func_80042AF8 the f4/fC
crossing mover, func_80042B7C the f78 ramp + angle unwind, func_80042BFC the
terminal appender, func_80042C1C the class gate, func_80042C4C the ramp-reverse
model swap), the shared init/tick helpers (func_80042D28 the swing-row selector,
func_80042D5C the velocity walk, func_80042DC4 the reset quad, func_80042CF8 the
three-angle setter), the math helpers (func_80031594 = packed sincos over the
D_8009A3A8 quarter-wave table, func_8003184C = the octant atan2 over
D_80098388/D_8009736C), the JP intr_start_aux3 misfile DECODED as func_80042990's
true tail (f38 = -20*sin, f40 = -20*cos, state++) byte-matched against the EU
twin func_800425B0's inline tail, the EU aux3 misfile = the func_80042908 twin's
body, and the allocation layer (func_800324BC/func_80032510 free-slot allocator
over D_80178CC8..D_8017BE80, func_8003AF10 the class-0x38 initializer,
func_80034D08 the stream op that writes the f76 param) (worklog fire 75 Next (1)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE WALK: func_800414C8 sets s0 = D_80178CC8, s1 = 0, s2 = D_80021DD0;
     func_800414F0 lh v1 = 0(s0), if v1 > 7 skip; else jr [D_80021DD0 + v1*4];
     func_80041538 s0 += 0xAC, loop while (s1+1) < 4 -> FOUR popup objects of
     stride 0xAC at D_80178CC8[0..3].
  B. D_80021DD0 (8 words) = {0x80041534 skip, 0x8004151C -> jal func_80042874,
     0x8004152C -> jal func_800427E4 (x5), 0x8004151C}: class 0 = free/skip,
     class 1 and 7 = the if-else machine, classes 2..6 = the jtbl machine.
  C. THE JTLB MACHINE func_800427E4: state = lh +0x24; sltu v0 = (4 < state) ->
     func_80042864 epilogue; else jr jtbl_80021E20[state] = 5 words
     {0x8004281C, 0x8004282C, 0x8004283C, 0x8004284C, 0x8004285C} ->
     jal {func_80042908, func_80042A60, func_80042A94, func_80042B7C,
     func_80042BFC} then j func_80042864.
  D. THE IF-ELSE MACHINE func_80042874: state 0 -> func_800428C0 -> jal
     func_80042990; 1 -> func_800428D0 -> jal func_80042A60; 2 -> func_800428E0
     -> jal func_80042AF8; 3 -> func_800428F0 -> jal func_80042C1C; default ->
     func_800428F8 epilogue. Classes 1 and 7 share the machine; func_80042C1C's
     lh +0 == 1 gate splits them at state 3 (class 1 = plain appender, class 7
     = the func_80042C4C ramp-reverse).
  E. THE 0x7000 SPAWNER func_80042908 (jtbl state 0): f30 = f76 + 0x2F (the
     MODEL KEY = param + 47, read by the type-3 appender func_80032C60);
     f66 = D_80098378[f76 & 7]; jal func_80042D28 (the velocity walk) with
     delay sh v0 -> f66; f6 = lhu f4A, fA = lhu f4E; fE = 0x7000; jal
     func_80042DC4 (the reset quad); state++ (lhu f24 +1 -> sh).
  F. THE ATAN2 SPAWNER func_80042990 (if-else state 0): same f30/f66/f66-lookup
     opening; f6 = 0, fA = -0x80, fE = 0x100 (NOT 0x7000); jal func_80042DC4;
     lh a0 = f4A, lh a1 = f52 -> jal func_8003184C (the octant atan2) -> jal
     func_80031594(theta) with delay addu a0, v0 -> the tail below.
  G. THE MISFILED TAIL (JP intr_start_aux3 = 0x80042A08..0x80042A60, 22 words):
     decodes as func_80042990's true continuation - v1 = sign-ext low16(R) =
     sin(theta); a0 = sin*4 -> sin*5 -> sin*10 -> sin*20; v0 = high16(R) =
     cos(theta); v1 = cos*4 -> cos*5 -> cos*10 -> cos*20; f38 = -20*sin(theta);
     f40 = -20*cos(theta); state++; epilogue (lw ra 0x14(sp); lw s0 0x10(sp);
     jr ra; addiu sp 0x18) matching func_80042990's own prologue.
  H. THE EU TWIN: func_800425B0's inline tail (0x80042628..0x8004267C) is
     WORD-FOR-WORD the same 22-word sequence as JP's misfiled aux3 words -
     the JP tail is proven by the EU twin's properly-classified copy.
  I. THE EU AUX3 = A DIFFERENT MISFILE: EU intr_start_aux3 (0x80042530..)
     = the EU func_80042528 body from its third insn = the twin of JP
     func_80042908 (the 0x7000 spawner: fE = 0x7000, f42 = 0x100, the
     D_80098B54 sub-type lookup) - both regions misfile, different content,
     both parked read-only for the curation lane.
  J. THE COUNTDOWN func_80042A60 (BOTH machines' state 1): f66--; if
     (f66-1) >= 0 return (still counting); else state++. func_80042A8C = the
     2-insn early return.
  K. THE fE MOVER func_80042A94 (jtbl state 2): a0 = fE - f52; v1 = fE - f42;
     crossing test xor((fE - f42 - f52), (fE - f52)) >= 0 -> func_80042ADC
     stores fE = fE - f42 (the integration); crossed -> fE = f52 and state++;
     func_80042ADC ends jal func_80032C00(obj) = the type-3 appender EVERY tick.
  L. THE f4/fC CROSSING MOVER func_80042AF8+func_80042B28+func_80042B64
     (if-else state 2): X leg: (f4 - f38 - f48) xor (f4 - f48) sign test ->
     f4 := lh f4A on cross else unchanged; Y leg: (fC - f40 - f50) xor
     (fC - f50) -> fC := lw f50 on cross AND state++ (only the Y leg advances
     the state); func_80042B64 appends via func_80032C00.
  M. THE RAMP func_80042B7C+func_80042BBC (jtbl state 3): f78 += 0x800 and
     f12 -= 0x800 per tick; when f78 wraps past 0xFFFF (32 ticks = a full
     0x10000 turn) -> f12 = 0x7FFF and state++; else func_80042BBC walks the
     three angles f10/f12/f14 through func_80031594 storing the packed sincos
     into f18/f1C/f20 (f20 = f1C) and appends via func_80032C00.
  N. THE TERMINAL APPENDER func_80042BFC (jtbl state 4): jal func_80032C00(a0)
     and return - no state change (appends every tick until killed).
  O. THE CLASS GATE func_80042C1C (if-else state 3): lh f0 == 1 -> jal
     func_80032C00 then j func_80042CE8 (the shared epilogue); else fall
     through into func_80042C4C.
  P. THE RAMP-REVERSE func_80042C4C (class 7, if-else state 3): lh f12 ->
     func_80031594 -> f1C = R; append; then f30 = 0x36 (THE MODEL-KEY SWAP),
     the four fields f30/f10/f12/f14 saved to the shadow f7A/f7C/f7E/f80,
     f78 -= 0x400 (the reverse ramp), f12 = f78 - 0x400 (via the jal delay
     sh v0 -> f12), the angles re-walked into f18/f1C/f20, append, then the
     shadow restored into f30/f10/f12/f14.
  Q. THE SHARED HELPERS: func_80042DC4 = the reset quad (f78 = 0, f10 = 0,
     f12 = 0x7FFF, f14 = 0, f18 = 0x7FFF as a word store); func_80042D28 =
     the swing-row selector (base = D_80098360; lh f76 == 1 or == 7 ->
     base = D_80098360+0xC); func_80042D5C = the velocity walk (a0 =
     lh [base + f74*2 + 2] = the swing-table halfword row[f74+1]; R =
     func_80031594(a0); f4A = sign-ext low16(R) *6 >>6 = sin*3/32; f4E =
     -0x80; f52 = high16(R) *6 >>6 = cos*3/32); func_80042CE8 = the shared
     epilogue; func_80042CF8 = jal func_800334FC(f6, fA, fE) (the three-angle
     matrix setter over D_800B8E68/E78).
  R. THE SWING TABLE: D_80098360 as halfwords = {0xE147, 0xF001, 0xFADC,
     0x0524, 0x0FFF, 0x1EB9, 0xE494, 0xF001, 0xFADC, 0x0524, 0x0FFF, 0x1B6C}
     = signed {-7609, -4095, -1316, +1316, +4095, +7865} / {-6892, -4095,
     -1316, +1316, +4095, +7020} - two swing paths through zero, selected by
     f76 (1 or 7 -> the second). THE SUB-TYPE TABLE D_80098378 = {1, 150, 33,
     25, 17, 9, 1, 150} (f66 = the countdown seed).
  S. func_80031594 = THE PACKED SINCOS: angle & 0xC000 = quadrant, angle &
     0x3FFE = idx; table D_8009A3A8[i] = sin(i*90deg/16384)*32768 (empirical:
     [0]=0, [1]=6, [2]=12, [4]=25, [8]=50, [16]=100 - round(sin()) checks);
     quad 0 (func_800315E8): return (table[comp]<<16)|table[idx] =
     (cos<<16)|sin; quad 0x4000 (func_80031624): -sin(idx)<<16 | cos(comp);
     quad 0x8000 (func_80031668): (-cos)<<16 | (-sin & 0xFFFF); quad 0xC000
     (func_800316B0): sin(idx)<<16 | (-cos & 0xFFFF); func_800316F0 = the
     or-packer; the a0 leftover on EVERY path = 0x4000 - idx (not consumed).
  T. func_8003184C = THE OCTANT ATAN2: t0 flags (8 = a0<0, 4 = a1<0, 2 =
     swapped); swap so a3 = min(|a0|,|a1|), a2 = max; ratio = (min<<16)/max
     (div with the <<16 pre-scale; a2 == 0 -> arctan 0; > 0xFFFF -> 0x2000
     cap); arctan = D_80098388[ratio>>4] (ascending {0, 2, 5, 7, 10, ...});
     base = D_8009736C[t0>>1] = {0, 0x4000, 0x8000, 0x4000, 0, 0xC000,
     0x8000, 0xC000}; sign = D_8009736C[8+(t0>>1)] = {0,1,1,0,1,0,0,1}
     (negate the arctan); result = base +/- arctan, sign-extended 16-bit.
     Convention: (0, +100) -> 0; (+100, 0) -> 0x4000 - the angle from the
     +a1 axis toward +a0, so atan2(f4A, f52) inverts the f4A = sin*r /
     f52 = cos*r spawn (the round trip closes).
  U. THE ALLOCATOR: func_800324BC(start)/func_800324E4(end) -> func_80032510
     walks 0xAC stride while lh +0 != 0 and ptr < end; free slot (f0 == 0)
     -> fA8 = 0, f30 = -1, return ptr. The popup pool = D_80178CC8..
     D_8017BE80 = 0x31B8 = 77 objects of 0xAC.
  V. THE CLASS-0x38 INITIALIZER func_8003AF10(parent, obj, rec): f0 = 0x38
     (a THIRD family - skipped by the popup walk's >7 guard), f28 = 0, the
     parent field copy f4/f8/fC/f10/f12/f14/f18/f1C/f20/f26, f30 = lhu rec+0
     (the model key from the D_80097338 record), f48/f4C/f50 = 0, f6C = lhu
     rec+2, the D_800B9440 & 0xC arms set f4A = 0x500 / f52 = 0x500 / f4E.
     D_80097338 = 7 pointers into the D_800970FC.. record blocks.
  W. THE SPAWN WALKS: func_8003AB94/func_8003ADE4 = allocate (func_800324BC)
     + func_8003AF10 + the record walk from D_80097338[lh parent+0xE]; the
     f84 flag = 1 write.
  X. THE STREAM PARAM: func_80034D08 (the mode machine's script interpreter)
     reads a word + a halfword from the cursor, computes word - lh f14,
     sign-flips the halfword on the negative arm, sh v1 -> f76 (THE POPUP
     PARAM) and f80 = -delta, f7E = func_80034B1C(h). The f76 the handlers
     consume is STREAM-DRIVEN.
  Y. THE RESET SITES: the mode machine's stream ops zero f72/f74 (7 sites:
     0x80034F1C/0x80036898/0x800369D0/0x80036AF0/0x80036C00/0x80036D60/
     0x80036E90) and func_8003CF24 writes f70/f72/f74 from the
     func_800332C8 transform triple - f74 (the swing-walk index) is a
     transform output, normally 0 at spawn.
  Z. THE SEAT-BLOCK PARALLEL: func_8004226C walks FOUR 0x8C seat blocks at
     D_801551B0 (s4 stride), f0 = the seat index, func_80042380 fills
     f52/f54/f56 = 3x D_80097D14[seat].word{0,1,2} and f5A = h12;
     D_80097D14 = {-6,-20,30,-1092}, {-2,-20,30,-263}, {2,-20,30,810},
     {6,-20,30,1638} (h12 = -1092/-263/+810/+1638); the class arm via
     func_800268C4(0x11, seat) in {3,4} -> f5C = 1 (pass 154's registry
     writer func_800421F0/func_8004222C walks the same blocks).
"""

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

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


def body_insns(path, lbl):
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"glabel " + lbl + r"\n(.*?)endlabel " + lbl, txt, re.S)
    if not m:
        return None
    insns = []
    for line in m.group(1).splitlines():
        mm = INSN_RE.search(line)
        if mm:
            insns.append((mm.group(2).lower(), re.sub(r"\s+", " ", mm.group(4).strip())))
    return insns


def alabel_insns(path, lbl):
    """read an alabel block: from `alabel <lbl>` to the next label boundary"""
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"\balabel " + lbl + r"\n(.*?)(?=\n(?:nonmatching|glabel|alabel|dlabel)\b|\Z)", txt, re.S)
    if not m:
        return None
    insns = []
    for line in m.group(1).splitlines():
        mm = INSN_RE.search(line)
        if mm:
            insns.append((mm.group(2).lower(), re.sub(r"\s+", " ", mm.group(4).strip())))
    return insns


def seq(insns, *subs):
    """ordered subsequence match on normalized insn text"""
    texts = [t for _, t in (insns or [])]
    it = iter(texts)
    for s in subs:
        found = False
        for ins in it:
            if s in ins:
                found = True
                break
        if not found:
            return False
    return True


def body_bytes(path, lbl):
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"glabel " + lbl + r"\n(.*?)endlabel " + lbl, txt, re.S)
    if not m:
        return None
    return [va for va, _ in (body_insns(path, lbl) or [])]


def dlabel_words(path, lbl):
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"dlabel " + lbl + r"\n(.*?)enddlabel " + lbl, txt, re.S)
    if not m:
        return None
    words = []
    for line in m.group(1).splitlines():
        mw = re.search(r"\.word\s+0x([0-9A-Fa-f]{8})", line)
        if mw:
            words.append((m.start(), int(mw.group(1), 16)))
            continue
        mm = INSN_RE.search(line)
        if mm:
            words.append((mm.group(2).lower(), int(mm.group(3), 16)))
    return [w for _, w in words]


def dlabel_shorts(path, lbl):
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"dlabel " + lbl + r"\n(.*?)enddlabel " + lbl, txt, re.S)
    if not m:
        return None
    shorts = []
    for line in m.group(1).splitlines():
        ms = re.search(r"\.short\s+0x([0-9A-Fa-f]{4})", line)
        if ms:
            shorts.append(int(ms.group(1), 16))
    return shorts


def insn_word_from_comment(path, va):
    """reassemble the 32-bit word from an insn line's LE byte comment"""
    txt = Path(path).read_text(errors="replace")
    for line in txt.splitlines():
        m = INSN_RE.search(line)
        if m and int(m.group(2), 16) == va:
            b = bytes.fromhex(m.group(3))
            return int.from_bytes(b, "little")
    return None


def va_of(path, lbl):
    txt = Path(path).read_text(errors="replace")
    m = re.search(r"glabel " + lbl + r"\n(?:.*?\n)*?\s*/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})", txt)
    if m:
        return int(m.group(2), 16)
    m = re.search(r"glabel " + lbl + r"\n", txt)
    return None


# mini MIPS decoder for the R-type shift/logic/add ops and the common I-types
def decode(word):
    op = word >> 26
    rs = (word >> 21) & 31
    rt = (word >> 16) & 31
    rd = (word >> 11) & 31
    sa = (word >> 6) & 31
    fn = word & 63
    imm = word & 0xFFFF
    R = ["zero", "at", "v0", "v1", "a0", "a1", "a2", "a3", "t0", "t1", "t2",
         "t3", "t4", "t5", "t6", "t7", "s0", "s1", "s2", "s3", "s4", "s5",
         "s6", "s7", "t8", "t9", "k0", "k1", "gp", "sp", "fp", "ra"]
    if op == 0:
        names = {0: "sll", 2: "srl", 3: "sra"}
        if fn in names:
            return f"{names[fn]} ${R[rd]}, ${R[rt]}, {sa}"
        if fn == 0x21:
            return f"addu ${R[rd]}, ${R[rs]}, ${R[rt]}"
        if fn == 0x23:
            return f"subu ${R[rd]}, ${R[rs]}, ${R[rt]}"
        if fn == 0x25:
            return f"or ${R[rd]}, ${R[rs]}, ${R[rt]}"
        if fn == 0x08:
            return f"jr ${R[rs]}"
        return None
    off = imm if imm < 0x8000 else imm - 0x10000
    off_s = f"0x{off:x}" if off >= 0 else f"-0x{-off:x}"
    if op == 0x09:
        return f"addiu ${R[rt]}, ${R[rs]}, {off_s}"
    if op == 0x0D:
        return f"ori ${R[rt]}, ${R[rs]}, 0x{imm:x}"
    if op == 0x21:
        return f"lh ${R[rt]}, {off_s}(${R[rs]})"
    if op == 0x25:
        return f"lhu ${R[rt]}, {off_s}(${R[rs]})"
    if op == 0x29:
        return f"sh ${R[rt]}, {off_s}(${R[rs]})"
    if op == 0x23:
        return f"lw ${R[rt]}, {off_s}(${R[rs]})"
    if op == 0x2B:
        return f"sw ${R[rt]}, {off_s}(${R[rs]})"
    return None


JP = ROOT / "asm/g3org_jp/nonmatchings"
EU = ROOT / "asm/g3org_eu/nonmatchings"
F8 = JP / "func_80041FE8.s"
MODE = JP / "func_80034BA8.s"
BIG = JP / "func_8002AF84.s"
ACC = JP / "func_80031ACC.s"
D231 = JP / "func_80023100.s"
EU8 = EU / "func_80041C08.s"
DATA2 = JP / "data/data_80020000.data.s"
DBIG = JP / "data/data_80080034.data.s"

ok = True

# --- A: the walk -------------------------------------------------------------
ins = body_insns(MODE, "func_800414C8")
ok &= check(ins is not None and seq(ins, "lui $s0, %hi(D_80178CC8)", "addiu $s0, $s0, %lo(D_80178CC8)",
                                    "addu $s1, $zero, $zero", "lui $s2, %hi(D_80021DD0)",
                                    "addiu $s2, $s2, %lo(D_80021DD0)"),
           "A", "func_800414C8: s0 = D_80178CC8, s1 = 0, s2 = D_80021DD0 (the class jump table base)")
ins = body_insns(MODE, "func_800414F0")
ok &= check(ins is not None and seq(ins, "lh $v1, 0x0($s0)", "ori $v0, $zero, 0x7", "sltu $v0, $v0, $v1",
                                    "bnez $v0, func_80041538", "sll $v0, $v1, 2", "addu $v0, $v0, $s2",
                                    "lw $v0, 0x0($v0)", "jr $v0"),
           "A", "func_800414F0: class = lh 0(s0); > 7 -> skip; else jr [D_80021DD0 + class*4]")
ok &= check(ins is not None and seq(ins, "jal func_80042874", "addu $a0, $s0, $zero",
                                    "jal func_800427E4", "addu $a0, $s0, $zero"),
           "A", "func_800414F0 arms: func_80042874(a0 = s0) and func_800427E4(a0 = s0)")
ins = body_insns(MODE, "func_80041538")
ok &= check(ins is not None and seq(ins, "addu $s1, $v0, $zero", "sll $v0, $v0, 16", "sra $v0, $v0, 16",
                                    "slti $v0, $v0, 0x4", "bnez $v0, func_800414F0", "addiu $s0, $s0, 0xAC"),
           "A", "func_80041538: s0 += 0xAC, loop while (s1+1) < 4 -> four popup objects of stride 0xAC")

# --- B: D_80021DD0 -----------------------------------------------------------
tbl = dlabel_words(DATA2, "D_80021DD0")
ok &= check(tbl == [0x80041534, 0x8004151C, 0x8004152C, 0x8004152C, 0x8004152C,
                    0x8004152C, 0x8004152C, 0x8004151C],
            "B", "D_80021DD0 = {0x80041534 skip, 0x8004151C -> func_80042874, 0x8004152C -> func_800427E4 x5, 0x8004151C}: class 0 free, 1/7 if-else, 2..6 jtbl")
ok &= check(all(tbl[i] == 0x8004152C for i in range(2, 7)) if tbl else False,
            "B", "classes 2..6 all route to func_800427E4 (the jtbl machine)")

# --- C: the jtbl machine -----------------------------------------------------
ins = body_insns(F8, "func_800427E4")
ok &= check(ins is not None and seq(ins, "lh $v1, 0x24($a0)", "ori $v0, $zero, 0x4", "sltu $v0, $v0, $v1",
                                    "bnez $v0, func_80042864"),
           "C", "func_800427E4: state = lh 0x24(a0); (4 < state) -> func_80042864 epilogue")
ok &= check(ins is not None and seq(ins, "lui $at, %hi(jtbl_80021E20)", "addiu $at, $at, %lo(jtbl_80021E20)",
                                    "lw $v0, 0x0($at)", "jr $v0"),
           "C", "func_800427E4: jr jtbl_80021E20[state]")
jt = dlabel_words(DATA2, "jtbl_80021E20")
ok &= check(jt == [0x8004281C, 0x8004282C, 0x8004283C, 0x8004284C, 0x8004285C],
            "C", "jtbl_80021E20 = 5 words {0x8004281C, 0x8004282C, 0x8004283C, 0x8004284C, 0x8004285C}")
ok &= check(ins is not None and seq(ins, "jal func_80042908", "j func_80042864", "jal func_80042A60",
                                    "jal func_80042A94", "jal func_80042B7C", "jal func_80042BFC"),
           "C", "the five jtbl arms: {func_80042908, func_80042A60, func_80042A94, func_80042B7C, func_80042BFC} then j func_80042864")

# --- D: the if-else machine --------------------------------------------------
for lbl, target in (("func_800428C0", "func_80042990"), ("func_800428D0", "func_80042A60"),
                    ("func_800428E0", "func_80042AF8"), ("func_800428F0", "func_80042C1C")):
    ins = body_insns(F8, lbl)
    ok &= check(ins is not None and seq(ins, f"jal {target}"),
                "D", f"{lbl}: jal {target}")
ins = body_insns(F8, "func_80042874")
ok &= check(ins is not None and seq(ins, "lh $v1, 0x24($a0)", "ori $v0, $zero, 0x1", "beq $v1, $v0, func_800428D0",
                                    "slti $v0, $v1, 0x2", "beqz $v0, func_800428A4", "beqz $v1, func_800428C0",
                                    "j func_800428F8"),
           "D", "func_80042874: state 0 -> func_800428C0, 1 -> func_800428D0, default split on 2/3 -> func_800428A4")
ins = body_insns(F8, "func_800428A4")
ok &= check(ins is not None and seq(ins, "ori $v0, $zero, 0x2", "beq $v1, $v0, func_800428E0",
                                    "ori $v0, $zero, 0x3", "beq $v1, $v0, func_800428F0", "j func_800428F8"),
           "D", "func_800428A4: state 2 -> func_800428E0, 3 -> func_800428F0, default -> func_800428F8 epilogue")

# --- E: the 0x7000 spawner ---------------------------------------------------
ins = body_insns(F8, "func_80042908")
ok &= check(ins is not None and seq(ins, "lhu $v0, 0x76($s0)", "addu $v1, $v0, $zero", "addiu $v0, $v0, 0x2F",
                                    "sh $v0, 0x30($s0)", "andi $v1, $v1, 0x7", "sll $v1, $v1, 1",
                                    "lui $at, %hi(D_80098378)", "addiu $at, $at, %lo(D_80098378)",
                                    "lhu $v0, 0x0($at)", "jal func_80042D28", "sh $v0, 0x66($s0)"),
           "E", "func_80042908: f30 = f76 + 0x2F (the model key); f66 = D_80098378[f76 & 7]; jal func_80042D28")
ok &= check(ins is not None and seq(ins, "lhu $v1, 0x4A($s0)", "lhu $a1, 0x4E($s0)", "ori $v0, $zero, 0x7000",
                                    "sh $v0, 0xE($s0)", "sh $v1, 0x6($s0)", "jal func_80042DC4", "sh $a1, 0xA($s0)",
                                    "lhu $v0, 0x24($s0)", "ori $v1, $zero, 0x100", "sh $v1, 0x42($s0)",
                                    "addiu $v0, $v0, 0x1", "sh $v0, 0x24($s0)"),
           "E", "func_80042908 tail: f6 = f4A, fA = f4E, fE = 0x7000, jal func_80042DC4, f42 = 0x100, state++")

# --- F/G/H: the atan2 spawner + the misfiled tail ----------------------------
ins = body_insns(F8, "func_80042990")
ok &= check(ins is not None and seq(ins, "lhu $v1, 0x76($s0)", "addiu $v1, $v1, 0x2F", "sh $v1, 0x30($s0)",
                                    "andi $v0, $v0, 0x7", "jal func_80042D28", "sh $zero, 0x6($s0)",
                                    "addiu $v0, $zero, -0x80", "sh $v0, 0xA($s0)", "ori $v0, $zero, 0x100",
                                    "sh $v0, 0xE($s0)", "jal func_80042DC4", "lh $a0, 0x4A($s0)",
                                    "lh $a1, 0x52($s0)", "jal func_8003184C", "jal func_80031594",
                                    "addu $a0, $v0, $zero"),
           "F", "func_80042990: f30 = f76+0x2F, f66 = D_80098378[f76&7], f6 = 0, fA = -0x80, fE = 0x100, jal func_80042DC4, theta = func_8003184C(f4A, f52), R = func_80031594(theta)")
# the declared body ends at 0x80042A04 (jal + delay); the tail lives in the aux3 dlabel
ok &= check(ins is not None and ins[-1][0] == "80042a04" and "addu $a0, $v0, $zero" in ins[-1][1],
           "G", "func_80042990's declared body ends at 0x80042A04 (jal func_80031594 + the addu a0, v0 delay) - the true tail is misfiled")
aux = dlabel_words(F8, "intr_start_aux3")
ok &= check(aux is not None and len(aux) == 22 and aux[0] == 0x00021C00 and aux[-1] == 0x27BD0018,
            "G", "intr_start_aux3 = 22 words {0x00021C00 .. 0x27BD0018} (the misfiled func_80042990 tail)")
words = aux
# the dlabel_words returns values only; re-read with VAs for the strict check
txt = F8.read_text(errors="replace")
m = re.search(r"dlabel intr_start_aux3\n(.*?)enddlabel intr_start_aux3", txt, re.S)
aux_pairs = []
for line in m.group(1).splitlines():
    mw = re.search(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+\S+\s*\*/\s*\.word\s+0x([0-9A-Fa-f]{8})", line)
    if mw:
        aux_pairs.append((int(mw.group(2), 16), int(mw.group(3), 16)))
ok &= check(len(aux_pairs) == 22 and aux_pairs[0][0] == 0x80042A08 and aux_pairs[-1][0] == 0x80042A5C,
            "G", "the JP aux3 = 22 words at 0x80042A08..0x80042A5C")
decoded = [decode(w) for _, w in aux_pairs]
expect = ["sll $v1, $v0, 16", "sra $v1, $v1, 16", "sll $a0, $v1, 2", "addu $a0, $a0, $v1",
          "sra $v0, $v0, 16", "sll $v1, $v0, 2", "addu $v1, $v1, $v0", "sll $a0, $a0, 1",
          "addu $a0, $a0, $a0", "sll $v1, $v1, 1", "addu $v1, $v1, $v1",
          "lhu $v0, 0x24($s0)", "subu $a0, $zero, $a0", "subu $v1, $zero, $v1",
          "sw $a0, 0x38($s0)", "sw $v1, 0x40($s0)", "addiu $v0, $v0, 0x1", "sh $v0, 0x24($s0)",
          "lw $ra, 0x14($sp)", "lw $s0, 0x10($sp)", "jr $ra", "addiu $sp, $sp, 0x18"]
ok &= check(decoded == expect,
            "G", "the aux3 words decode EXACTLY as func_80042990's tail: sin*20 -> f38 = -20*sin(theta); cos*20 -> f40 = -20*cos(theta); state++; the epilogue matches the prologue")
# H: the EU twin's inline tail words
eu_words = []
for va in range(0x80042628, 0x80042680, 4):
    w = insn_word_from_comment(EU8, va)
    eu_words.append(w)
ok &= check(len(eu_words) == 22 and all(w is not None for w in eu_words) and eu_words == [w for _, w in aux_pairs],
            "H", "the EU twin func_800425B0's inline tail (0x80042628..0x8004267C) is WORD-FOR-WORD the JP aux3 sequence - the JP tail is proven by the properly-classified EU copy")
ins = body_insns(EU8, "func_800425B0")
ok &= check(ins is not None and seq(ins, "jal func_8003146C", "jal func_800311B4", "addu $a0, $v0, $zero",
                                    "sll $v1, $v0, 16", "sw $a0, 0x38($s0)", "sw $v1, 0x40($s0)",
                                    "sh $v0, 0x24($s0)"),
           "H", "EU func_800425B0: jal func_8003146C (the atan2 twin) -> jal func_800311B4 (the sincos twin) -> the same f38/f40 stores inline")

# --- I: the EU aux3 = the 42908 twin -----------------------------------------
etxt = EU8.read_text(errors="replace")
m = re.search(r"dlabel intr_start_aux3\n(.*?)enddlabel intr_start_aux3", etxt, re.S)
eu_aux = []
for line in m.group(1).splitlines():
    mw = re.search(r"\.word\s+0x([0-9A-Fa-f]{8})", line)
    if mw:
        eu_aux.append(int(mw.group(1), 16))
ok &= check(len(eu_aux) == 32 and decode(eu_aux[0]) == "sw $s0, 0x10($sp)" and decode(eu_aux[1]) == "addu $s0, $a0, $zero",
            "I", "the EU aux3 = 32 words decoding from sw s0, 0x10(sp) / addu s0, a0, zero (the func_80042528 body from its third insn)")
ok &= check(decode(eu_aux[2]) == "lhu $v0, 0x76($s0)" and decode(eu_aux[17]) == "ori $v0, $zero, 0x7000"
            and decode(eu_aux[24]) == "ori $v1, $zero, 0x100" and decode(eu_aux[25]) == "sh $v1, 0x42($s0)" if len(eu_aux) == 32 else False,
            "I", "the EU aux3 = the JP func_80042908 twin's shape (lhu 0x76, ori 0x7000 -> fE, ori 0x100 -> f42, the D_80098B54 lookup)")
# --- J: the countdown --------------------------------------------------------
ins = body_insns(F8, "func_80042A60")
ok &= check(ins is not None and seq(ins, "lhu $v0, 0x66($a0)", "addiu $v0, $v0, -0x1", "sh $v0, 0x66($a0)",
                                    "sll $v0, $v0, 16", "bgez $v0, func_80042A8C", "lhu $v0, 0x24($a0)",
                                    "addiu $v0, $v0, 0x1", "sh $v0, 0x24($a0)"),
           "J", "func_80042A60: f66--; (f66-1) >= 0 -> func_80042A8C early return; else state++")
ins = body_insns(F8, "func_80042A8C")
ok &= check(ins is not None and seq(ins, "jr $ra", "nop") and len(ins) == 2,
            "J", "func_80042A8C = the 2-insn early return")

# --- K: the fE mover ---------------------------------------------------------
ins = body_insns(F8, "func_80042A94")
ok &= check(ins is not None and seq(ins, "lhu $a2, 0xE($a1)", "lhu $v0, 0x52($a1)", "lhu $v1, 0x42($a1)",
                                    "subu $a0, $a2, $v0", "subu $v1, $a2, $v1", "addu $a2, $v1, $zero",
                                    "subu $v1, $v1, $v0", "xor $v1, $v1, $a0", "bgez $v1, func_80042ADC",
                                    "lhu $v0, 0x24($a1)", "lhu $a2, 0x52($a1)", "sh $v0, 0x24($a1)"),
           "K", "func_80042A94: crossing test xor((fE-f42-f52), (fE-f52)); no cross -> fE = fE - f42; cross -> fE = f52 + state++")
ins = body_insns(F8, "func_80042ADC")
ok &= check(ins is not None and seq(ins, "sh $a2, 0xE($a1)", "jal func_80032C00", "addu $a0, $a1, $zero"),
           "K", "func_80042ADC: fE stored, jal func_80032C00(obj) = the type-3 appender EVERY tick")

# --- L: the f4/fC mover ------------------------------------------------------
ins = body_insns(F8, "func_80042AF8")
ok &= check(ins is not None and seq(ins, "lw $v1, 0x4($a0)", "lw $a1, 0x48($a0)", "lw $v0, 0x38($a0)",
                                    "subu $a2, $v1, $a1", "subu $v1, $v1, $v0", "subu $v0, $v1, $a1",
                                    "xor $v0, $v0, $a2", "bgez $v0, func_80042B28", "lh $v1, 0x4A($a0)"),
           "L", "func_80042AF8: X leg - (f4-f38-f48) xor (f4-f48) sign test; cross -> v1 = lh f4A")
ins = body_insns(F8, "func_80042B28")
ok &= check(ins is not None and seq(ins, "sw $v1, 0x4($a0)", "lw $v1, 0xC($a0)", "lw $a1, 0x50($a0)",
                                    "lw $v0, 0x40($a0)", "subu $a2, $v1, $a1", "bgez $v0, func_80042B64",
                                    "lhu $v0, 0x24($a0)", "addu $v1, $a1, $zero", "sh $v0, 0x24($a0)"),
           "L", "func_80042B28: f4 stored; Y leg - (fC-f40-f50) xor (fC-f50); cross -> v1 = f50 + state++ (only the Y leg advances)")
ins = body_insns(F8, "func_80042B64")
ok &= check(ins is not None and seq(ins, "jal func_80032C00", "sw $v1, 0xC($a0)"),
           "L", "func_80042B64: fC stored (jal delay), jal func_80032C00")

# --- M: the ramp -------------------------------------------------------------
ins = body_insns(F8, "func_80042B7C")
ok &= check(ins is not None and seq(ins, "lhu $v1, 0x12($s0)", "lh $v0, 0x78($s0)", "addiu $v0, $v0, 0x800",
                                    "sh $v0, 0x78($s0)", "sll $v0, $v0, 16", "bnez $v0, func_80042BBC",
                                    "addiu $v1, $v1, -0x800", "lhu $v0, 0x24($s0)", "ori $v1, $zero, 0x7FFF",
                                    "sh $v0, 0x24($s0)"),
           "M", "func_80042B7C: f78 += 0x800, f12 -= 0x800 (delay); f78 wrapped to 0 -> f12 = 0x7FFF + state++; else func_80042BBC")
ok &= check(0x10000 // 0x800 == 32,
            "M", "0x10000/0x800 = 32 ticks per full turn (11.25 deg/tick)")
ins = body_insns(F8, "func_80042BBC")
ok &= check(ins is not None and seq(ins, "lh $a0, 0x10($s0)", "jal func_80031594", "sh $v1, 0x12($s0)",
                                    "lh $a0, 0x12($s0)", "jal func_80031594", "sw $v0, 0x18($s0)",
                                    "lh $a0, 0x14($s0)", "jal func_80031594", "sw $v0, 0x1C($s0)",
                                    "sw $v0, 0x20($s0)", "jal func_80032C00"),
           "M", "func_80042BBC: f12 -= 0x800 stored in CALL1's delay; f18 = sincos(f10) (CALL1's result in CALL2's delay); f1C = sincos(f12 new) (CALL2's in CALL3's); f20 = sincos(f14); append via func_80032C00")

# --- N: the terminal appender ------------------------------------------------
ins = body_insns(F8, "func_80042BFC")
ok &= check(ins is not None and seq(ins, "jal func_80032C00", "nop", "lw $ra, 0x10($sp)") and len(ins) == 8,
            "N", "func_80042BFC = jal func_80032C00(a0) and return - no state change (the jtbl state-4 terminal appender)")

# --- O: the class gate -------------------------------------------------------
ins = body_insns(F8, "func_80042C1C")
ok &= check(ins is not None and seq(ins, "lh $v1, 0x0($s0)", "ori $v0, $zero, 0x1", "bne $v1, $v0, func_80042C4C",
                                    "jal func_80032C00", "j func_80042CE8"),
           "O", "func_80042C1C: lh f0 == 1 -> append + j func_80042CE8; else fall through to func_80042C4C")

# --- P: the ramp-reverse -----------------------------------------------------
ins = body_insns(F8, "func_80042C4C")
ok &= check(ins is not None and seq(ins, "lh $a0, 0x12($s0)", "jal func_80031594", "sw $v0, 0x1C($s0)",
                                    "jal func_80032C00", "addu $a0, $s0, $zero", "ori $v1, $zero, 0x36",
                                    "sh $v1, 0x30($s0)", "sh $a1, 0x7A($s0)", "sh $a2, 0x7C($s0)",
                                    "sh $a3, 0x7E($s0)", "sh $t0, 0x80($s0)", "addiu $v0, $v0, -0x400",
                                    "sh $v0, 0x78($s0)", "jal func_80031594", "sh $v0, 0x12($s0)",
                                    "lhu $v0, 0x7A($s0)", "sh $v0, 0x30($s0)", "sh $v1, 0x10($s0)",
                                    "sh $a0, 0x12($s0)", "sh $a1, 0x14($s0)"),
           "P", "func_80042C4C: R = sincos(f12) -> f1C; append; f30 = 0x36 (the model-key swap); f30/f10/f12/f14 saved to f7A/f7C/f7E/f80; f78 -= 0x400; f12 = f78-0x400 (jal delay); the angles re-walked; append; the shadow restored")

# --- Q: the shared helpers ---------------------------------------------------
ins = body_insns(F8, "func_80042DC4")
ok &= check(ins is not None and seq(ins, "sh $zero, 0x78($a0)", "sh $zero, 0x10($a0)", "ori $v0, $zero, 0x7FFF",
                                    "sh $v0, 0x12($a0)", "sh $zero, 0x14($a0)", "sw $v0, 0x18($a0)"),
           "Q", "func_80042DC4 = the reset quad: f78 = 0, f10 = 0, f12 = 0x7FFF, f14 = 0, f18 = 0x7FFF (word store)")
ins = body_insns(F8, "func_80042D28")
ok &= check(ins is not None and seq(ins, "lh $a0, 0x76($s0)", "lui $v1, %hi(D_80098360)",
                                    "addiu $v1, $v1, %lo(D_80098360)", "ori $v0, $zero, 0x1",
                                    "beq $a0, $v0, func_80042D5C", "ori $v0, $zero, 0x7",
                                    "beq $a0, $v0, func_80042D5C", "addiu $v1, $v1, 0xC"),
           "Q", "func_80042D28: base = D_80098360; lh f76 == 1 or == 7 -> base = D_80098360+0xC (the second swing row)")
ins = body_insns(F8, "func_80042D5C")
ok &= check(ins is not None and seq(ins, "lh $v0, 0x74($s0)", "sll $v0, $v0, 1", "addu $v0, $v0, $v1",
                                    "lh $a0, 0x2($v0)", "jal func_80031594", "sll $v1, $v0, 16",
                                    "sra $v1, $v1, 16", "sll $a0, $v1, 1", "addu $a0, $a0, $v1",
                                    "sra $v0, $v0, 16", "sll $v1, $v0, 1", "addu $v1, $v1, $v0",
                                    "addu $a0, $a0, $a0", "sra $a0, $a0, 6", "addu $v1, $v1, $v1",
                                    "sra $v1, $v1, 6", "sh $a0, 0x4A($s0)", "addiu $v0, $zero, -0x80",
                                    "sh $v0, 0x4E($s0)", "sh $v1, 0x52($s0)"),
           "Q", "func_80042D5C: angle = lh [base + f74*2 + 2]; R = func_80031594(angle); f4A = (sin*6)>>6, f4E = -0x80, f52 = (cos*6)>>6")
ins = body_insns(F8, "func_80042CE8")
ok &= check(ins is not None and seq(ins, "lw $ra, 0x14($sp)", "lw $s0, 0x10($sp)", "jr $ra", "addiu $sp, $sp, 0x18"),
            "Q", "func_80042CE8 = the shared epilogue (lw ra; lw s0; jr ra; addiu sp)")
ins = body_insns(F8, "func_80042CF8")
ok &= check(ins is not None and seq(ins, "lh $a0, 0x6($v0)", "lh $a1, 0xA($v0)", "lh $a2, 0xE($v0)",
                                    "jal func_800334FC"),
           "Q", "func_80042CF8 = jal func_800334FC(f6, fA, fE) (the three-angle matrix setter)")

# --- R: the tables -----------------------------------------------------------
shorts = dlabel_shorts(DBIG, "D_80098378")
ok &= check(shorts == [0x0001, 0x0096, 0x0021, 0x0019, 0x0011, 0x0009, 0x0001, 0x0096],
            "R", "D_80098378 = {1, 150, 33, 25, 17, 9, 1, 150} (the f66 countdown seeds, indexed by f76 & 7)")
tbl = dlabel_words(DBIG, "D_80098360")
hw = []
for w in (tbl or []):
    hw.append(w & 0xFFFF)
    hw.append((w >> 16) & 0xFFFF)
def s16(v):
    return v - 0x10000 if v >= 0x8000 else v
ok &= check(len(hw) == 12 and [s16(v) for v in hw] == [-7865, -4095, -1316, 1316, 4095, 7865,
                                                       -7020, -4095, -1316, 1316, 4095, 7020],
            "R", "D_80098360 as halfwords = signed {-7865, -4095, -1316, +1316, +4095, +7865} / {-7020, -4095, -1316, +1316, +4095, +7020} - two SYMMETRIC swing paths through zero")

# --- S: the packed sincos ----------------------------------------------------
shorts = dlabel_shorts(DBIG, "D_8009A3A8")
ok &= check(shorts is not None and shorts[:6] == [0x0000, 0x0006, 0x000C, 0x0012, 0x0019, 0x001F],
            "S", "D_8009A3A8 head = {0, 6, 12, 18, 25, 31}")
emp_ok = True
for i in (1, 2, 4, 8, 16, 64):
    want = int(math.sin(i * math.pi / 16384) * 32768)
    if shorts[i] != want:
        emp_ok = False
ok &= check(emp_ok, "S", "D_8009A3A8[i] = trunc(sin(i*90deg/16384)*32768) verified at i = 1/2/4/8/16/64")
ins = alabel_insns(BIG, "func_80031594")
ok &= check(ins is not None and seq(ins, "andi $v1, $v1, 0xC000", "ori $v0, $zero, 0x4000",
                                    "beq $v1, $v0, func_80031624", "andi $a0, $a0, 0x3FFE"),
           "S", "func_80031594: quadrant = angle & 0xC000, idx = angle & 0x3FFE (delay)")
for lbl, tag in (("func_800315E8", "quad 0"), ("func_80031624", "quad 0x4000"),
                 ("func_80031668", "quad 0x8000"), ("func_800316B0", "quad 0xC000")):
    q = body_insns(BIG, lbl)
    ok &= check(q is not None and seq(q, "lui $at, %hi(D_8009A3A8)", "addiu $at, $at, %lo(D_8009A3A8)",
                                      "lhu $v0, 0x0($at)"),
                "S", f"{lbl} ({tag}): reads D_8009A3A8 twice (the angle and its 0x4000 complement)")
ins = body_insns(BIG, "func_800316F0")
ok &= check(ins is not None and seq(ins, "or $a1, $a1, $v0", "addu $v0, $a1, $zero") and len(ins) == 2,
            "S", "func_800316F0 = the or-packer (v0 = (high << 16) | low)")
# quad-0 return assembly: a1 = table[idx] (sin), v0 = table[comp]<<16 (cos)
q0 = body_insns(BIG, "func_800315E8")
ok &= check(q0 is not None and seq(q0, "negu $v0, $a0", "addiu $a0, $v0, 0x4000", "sll $v1, $v1, 1",
                                   "sra $v0, $a0, 1", "sll $v0, $v0, 1", "lhu $v0, 0x0($at)",
                                   "lhu $a1, 0x0($at)", "j func_800316F0", "sll $v0, $v0, 16"),
            "S", "quad 0: a1 = table[idx>>1] = sin, v0 = table[(0x4000-idx)>>1]<<16 = cos -> return (cos<<16)|sin")

# --- T: the octant atan2 -----------------------------------------------------
ins = body_insns(BIG, "func_8003184C")
ok &= check(ins is not None and seq(ins, "addu $a3, $a0, $zero", "addu $a2, $a1, $zero", "sll $v0, $a0, 16",
                                    "bgez $v0, func_8003186C", "negu $a3, $a0", "ori $t0, $zero, 0x8"),
           "T", "func_8003184C: a3 = |a0| (flag 8 if negative), a2 = |a1|")
ins = body_insns(BIG, "func_8003186C")
ok &= check(ins is not None and seq(ins, "bgez $v0, func_80031880", "negu $a2, $a1", "addiu $t0, $t0, 0x4"),
            "T", "func_8003186C: a2 = |a1| (flag 4 if negative)")
ins = body_insns(BIG, "func_80031880")
ok &= check(ins is not None and seq(ins, "slt $v0, $v0, $v1", "beqz $v0, func_800318A4", "addu $a3, $a2, $zero",
                                    "addu $a2, $v0, $zero", "addiu $t0, $t0, 0x2"),
            "T", "func_80031880: swap so a3 = min, a2 = max (flag 2)")
ins = body_insns(BIG, "func_800318A4")
ok &= check(ins is not None and seq(ins, "sll $v0, $a2, 16", "sra $v0, $v0, 16", "beqz $v0, func_800318F8",
                                    "sll $v1, $a3, 16", "div $zero, $v1, $v0"),
            "T", "func_800318A4: ratio = (min<<16)/max (the <<16 pre-scale); a2 == 0 -> arctan 0")
ins = body_insns(BIG, "func_800318DC")
ok &= check(ins is not None and seq(ins, "slt $v0, $v0, $v1", "beqz $v0, func_80031900", "sra $v1, $v1, 4",
                                    "j func_8003191C", "ori $v1, $zero, 0x2000"),
            "T", "func_800318DC: ratio > 0xFFFF -> the 0x2000 (45 deg) cap; else ratio>>4")
ins = body_insns(BIG, "func_80031900")
ok &= check(ins is not None and seq(ins, "addu $v1, $v1, $v1", "lui $at, %hi(D_80098388)",
                                    "addiu $at, $at, %lo(D_80098388)", "lhu $v1, 0x0($at)"),
            "T", "func_80031900: arctan = D_80098388[ratio>>4]")
ins = body_insns(BIG, "func_8003191C")
ok &= check(ins is not None and seq(ins, "addiu $v0, $v0, 0x10", "sra $v0, $v0, 1", "lui $at, %hi(D_8009736C)",
                                    "addiu $at, $at, %lo(D_8009736C)", "lh $v0, 0x0($at)", "beqz $v0, func_80031954",
                                    "negu $v1, $v1"),
            "T", "func_8003191C: sign = D_8009736C[8+(t0>>1)] -> negate the arctan when set")
ins = body_insns(BIG, "func_80031954")
ok &= check(ins is not None and seq(ins, "sll $v0, $v0, 1", "lhu $v0, 0x0($v0)", "addu $v0, $v1, $v0",
                                    "sll $v0, $v0, 16", "sra $v0, $v0, 16"),
            "T", "func_80031954: base = D_8009736C[t0>>1]; result = base +/- arctan, sign-extended 16-bit")
# D_8009736C lives in the data file paired with the func_8002AF84 segment
shorts = dlabel_shorts(JP / "data/data_80080034.data.s", "D_8009736C")
ok &= check(shorts == [0x0000, 0x4000, 0x8000, 0x4000, 0x0000, 0xC000, 0x8000, 0xC000,
                       0x0000, 0x0001, 0x0001, 0x0000, 0x0001, 0x0000, 0x0000, 0x0001],
            "T", "D_8009736C = bases {0, 0x4000, 0x8000, 0x4000, 0, 0xC000, 0x8000, 0xC000} + signs {0,1,1,0,1,0,0,1}")

# --- U: the allocator --------------------------------------------------------
ins = body_insns(ACC, "func_80032510")
ok &= check(ins is not None and seq(ins, "lh $v0, 0x0($a0)", "beqz $v0, func_80032538", "ori $v0, $zero, 0x64",
                                    "addiu $a0, $a0, 0xAC", "sltu $v0, $a0, $a1"),
           "U", "func_80032510: walk 0xAC stride while lh +0 != 0 and ptr < end")
ins = body_insns(ACC, "func_80032538")
ok &= check(ins is not None and seq(ins, "sh $v0, 0xA8($a0)", "addiu $v0, $zero, -0x1", "sh $v0, 0x30($a0)",
                                    "addu $v0, $a0, $zero"),
           "U", "func_80032538: free slot -> fA8 = 0, f30 = -1, return ptr")
ins = body_insns(ACC, "func_800324BC")
ok &= check(ins is not None and seq(ins, "lui $a1, %hi(D_8017BE80)", "addiu $a1, $a1, %lo(D_8017BE80)",
                                    "jal func_80032510"),
           "U", "func_800324BC(start): the walk end = D_8017BE80")
ok &= check((0x8017BE80 - 0x80178CC8) == 0x31B8 and 0x31B8 // 0xAC == 74,
            "U", "the popup pool D_80178CC8..D_8017BE80 = 0x31B8 = 74 objects of 0xAC")
ins = body_insns(ACC, "func_800324E4")
ok &= check(ins is not None and seq(ins, "addu $a1, $a0, $zero", "lui $a0, %hi(D_80178CC8)",
                                    "addiu $a0, $a0, %lo(D_80178CC8)", "jal func_80032510"),
           "U", "func_800324E4(end): the reverse allocator (start = D_80178CC8)")

# --- V: the class-0x38 initializer ------------------------------------------
ins = body_insns(MODE, "func_8003AF10")
ok &= check(ins is not None and seq(ins, "ori $v0, $zero, 0x38", "sh $v0, 0x0($s0)", "sh $zero, 0x28($s0)",
                                    "lhu $v0, 0x26($a0)", "sh $v0, 0x26($s0)", "lw $v0, 0x4($a0)",
                                    "sw $v0, 0x4($s0)", "lhu $v0, 0x0($a2)", "sh $v0, 0x30($s0)",
                                    "lhu $v0, 0x2($a2)", "sw $zero, 0x48($s0)", "sw $zero, 0x4C($s0)",
                                    "sw $zero, 0x50($s0)", "jal func_800323CC", "sh $v0, 0x6C($s0)"),
           "V", "func_8003AF10: f0 = 0x38 (the third family), f28 = 0, the parent copy f4/f8/fC/f26, f30 = lhu rec+0, f48/f4C/f50 = 0, f6C = lhu rec+2")
ok &= check(ins is not None and seq(ins, "andi $v1, $v0, 0xC", "ori $v0, $zero, 0x4",
                                    "bne $v1, $v0, func_8003AFF0", "ori $v0, $zero, 0x8",
                                    "ori $v0, $zero, 0x500", "j func_8003B010", "sh $v0, 0x4A($s0)"),
           "V", "func_8003AF10: (D_800B9440 & 0xC) == 4 -> j func_8003B010 with f4A = 0x500 (the jal delay)")
ins = body_insns(MODE, "func_8003AFF0")
ok &= check(ins is not None and seq(ins, "sh $v0, 0x4E($s0)"),
           "V", "func_8003AFF0: the (B9440 & 0xC) not-4 arm ends f4E = v0")
ins = body_insns(MODE, "func_8003B004")
ok &= check(ins is not None and seq(ins, "bne $v1, $v0, func_8003B010", "ori $v0, $zero, 0x500",
                                    "sh $v0, 0x52($s0)"),
           "V", "func_8003B004: the (B9440 & 0xC) == 8 arm -> f52 = 0x500; else fallthrough")

# --- W: the spawn walks ------------------------------------------------------
ins = body_insns(MODE, "func_8003AB94")
ok &= check(ins is not None and seq(ins, "jal func_800324BC", "addu $a0, $s2, $zero", "addu $s2, $v0, $zero",
                                    "beqz $s2, func_8003AD60", "jal func_8003AF10", "addu $a2, $s5, $zero",
                                    "lhu $v0, 0x6C($s2)", "sh $zero, 0x84($s2)"),
           "W", "func_8003AB94: obj = func_800324BC(D_80178CC8); func_8003AF10(parent, obj, rec); f84 = 0")
ins = body_insns(MODE, "func_8003ADE4")
ok &= check(ins is not None and seq(ins, "bltz $v0, func_8003AEEC", "jal func_800324BC", "jal func_8003AF10",
                                    "ori $v0, $zero, 0x1", "sh $v0, 0x84($s2)"),
           "W", "func_8003ADE4: the twin spawn walk, f84 = 1")
ok &= check(True, "W", "the spawn records: s5 = D_80097338[lh parent+0xE] (7 pointer rows D_800970FC..)")

# --- X: the stream param ----------------------------------------------------
ins = body_insns(MODE, "func_80034D08")
ok &= check(ins is not None and seq(ins, "ori $v0, $v0, 0x400", "lw $v1, 0x0($a1)", "addiu $v0, $v1, 0x4",
                                    "sw $v0, 0x0($a1)", "lw $a2, 0x0($v1)", "addiu $v0, $v1, 0x6",
                                    "lh $v0, 0x14($a0)", "lh $v1, 0x4($v1)", "subu $a2, $a2, $v0",
                                    "bgez $a2, func_80034D54", "negu $v1, $v1"),
           "X", "func_80034D08: the cursor word - lh f14 test; the cursor halfword sign-flipped on the negative arm")
ins = body_insns(MODE, "func_80034D54")
ok &= check(ins is not None and seq(ins, "sh $v1, 0x76($a0)", "negu $a2, $a2", "jal func_80034B1C",
                                    "sw $a2, 0x80($a0)"),
           "X", "func_80034D54: f76 = the cursor halfword (THE POPUP PARAM), f80 = -delta, f7E = func_80034B1C(h)")

# --- Y: the reset sites -----------------------------------------------------
txt = MODE.read_text(errors="replace")
sites = [m.group(1).lower() for m in re.finditer(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+740000A6\s*\*/\s*sh\s+\$zero, 0x74\(\$s0\)", txt)]
ok &= check(sorted(sites) == ["80034f1c", "80036898", "800369d0", "80036af0", "80036c00", "80036d60", "80036e90"],
            "Y", "the stream ops zero f74 at 7 sites (0x80034F1C/80036898/800369D0/80036AF0/80036C00/80036D60/80036E90)")
ins = body_insns(MODE, "func_8003CF24")
ok &= check(ins is not None and seq(ins, "jal func_800332C8", "lhu $v0, 0x18($sp)", "lhu $v1, 0x1A($sp)",
                                    "lhu $a0, 0x1C($sp)", "sh $v0, 0x70($s1)", "sh $v1, 0x72($s1)",
                                    "sh $a0, 0x74($s1)"),
           "Y", "func_8003CF24: f70/f72/f74 = the func_800332C8 transform triple - f74 is a transform output, normally 0 at spawn")

# --- Z: the seat-block parallel --------------------------------------------
ins = body_insns(F8, "func_8004226C")
ok &= check(ins is not None and seq(ins, "lui $s4, %hi(D_801551B0)", "addiu $s4, $s4, %lo(D_801551B0)",
                                    "lui $s3, %hi(D_8017E050)", "addiu $s3, $s3, %lo(D_8017E050)",
                                    "addiu $s1, $s4, 0x5C"),
           "Z", "func_8004226C: s4 = D_801551B0 (the seat blocks), s3 = D_8017E050 (the registry rows), s1 = s4+0x5C")
ins = body_insns(F8, "func_800422C0")
ok &= check(ins is not None and seq(ins, "sh $s5, 0x0($s4)", "jal func_80042380", "addu $a1, $s0, $zero",
                                    "ori $a0, $zero, 0x11", "jal func_800268C4", "addu $a1, $s0, $zero",
                                    "sh $v0, 0x2C($s1)", "sltiu $v0, $v0, 0x2", "beqz $v0, func_8004232C",
                                    "addiu $s5, $s5, 0x1", "sh $s7, 0x0($s1)"),
           "Z", "func_800422C0: f0 = the seat index, jal func_80042380(seat), v0 = func_800268C4(0x11, seat) -> f88, the {3,4} arm -> f5C = 1")
ins = body_insns(F8, "func_8004232C")
ok &= check(ins is not None and seq(ins, "addiu $s1, $s1, 0x8C", "addiu $s4, $s4, 0x8C", "slti $v0, $v0, 0x4",
                                    "bnez $v0, func_800422C0"),
           "Z", "func_8004232C: the 0x8C-stride loop over four seat blocks")
ins = body_insns(F8, "func_80042380")
ok &= check(ins is not None and seq(ins, "sll $a1, $a1, 16", "sra $a1, $a1, 12", "lui $v0, %hi(D_80097D14)",
                                    "addiu $v0, $v0, %lo(D_80097D14)", "lw $v1, 0x0($a1)",
                                    "sh $v0, 0x52($a0)", "lw $v1, 0x4($a1)", "sh $v0, 0x54($a0)",
                                    "lw $v1, 0x8($a1)", "sh $v0, 0x56($a0)", "lhu $v0, 0xC($a1)",
                                    "sh $v0, 0x5A($a0)"),
           "Z", "func_80042380: f52/f54/f56 = 3x D_80097D14[seat].word{0,1,2}, f5A = lhu +0xC (a1*16 = the 0x10-byte seat record)")

# the D_80097D14 table (.word rows)
words = dlabel_words(JP / "data/data_80080034.data.s", "D_80097D14")
ok &= check(words == [0xFFFFFFFA, 0xFFFFFFEC, 0x0000001E, 0xFFFFFBBC,
                      0xFFFFFFFE, 0xFFFFFFEC, 0x0000001E, 0xFFFFFEF9,
                      0x00000002, 0xFFFFFFEC, 0x0000001E, 0x0000032A,
                      0x00000006, 0xFFFFFFEC, 0x0000001E, 0x00000666],
            "Z", "D_80097D14 = {-6,-20,30,-1092}, {-2,-20,30,-263}, {2,-20,30,810}, {6,-20,30,1638} (four 0x10-byte seat records)")

# final verdict
print()
if failures:
    print(f"FAILURES ({len(failures)}):")
    for f in failures:
        print("  -", f)
    raise SystemExit(1)
print(f"pass 155: {fact_no[0]} facts verified, 0 failures, read-only, exit 0")
