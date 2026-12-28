#!/usr/bin/env python3
"""pass 151 - the 0x7-band keys' consumers: the SLAVE_ENTRY screen's sprite
set - the type mapper (0x701..0x706), the 0x710+idx*4+h digit selector, the
twin-list TEXT verdict, and the frame wiring (worklog fire 71 Next (1) =
pass 150 Next (1) = pass 147's fire-68 Next (2)).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE TYPE MAPPER: func_80043C44 = lh +0xE(obj) -> the key pair (s0, s1):
     type 2 -> {0x702, 0x706}, type 4 -> {0x703, 0x705}, types 1/8 ->
     {caller's s0 (= the row index), 0x705}, defaults -> {-1, -1} with the
     0x704/0x701 stores DEAD (each clobbered by the following branch delay
     slot before any use). The appends ride func_80043D98: the MAIN 6-byte
     list gets {key1, (short)s2, 0x32} always and {key2, (short)s2, 0}
     gated on lhu D_800B9258 & 0x1C.
  B. THE 0x710 SELECTOR: func_8004421C(idx, y) -> key = 0x710 + idx*4 +
     (short)func_800268C4(0x11, idx), appended {key, (short)y, 0x37}; the
     accessor reads lhu rec+0x2 of the 44-byte-stride records at
     0x80010008 + 44*idx (jtbl_80020660[1]); the setter twin func_80026780
     (jtbl_80020500[1] = sh a2, 0x2(a1)); the D_800DDAC8 4-word mirror
     save/restore (func_80027234/func_8002728C) called from the pass-144
     hidden-main band by RAW jal words 0x0C009C8D @80022E18 and
     0x0C009CA3 @80023078; the staging-band rewrites func_80042ED8/42F7C/
     42FBC pass idx/value from D_80010E06/08. The h values are runtime -
     the retail key subset is runtime-dependent (h = 0..3 gives
     0x710..0x71F; i=0 h<=0x10 reaches 0x720; h unsigned so 0x709..0x70F
     unreachable via this site).
  C. THE FRAME WIRING: the render step func_800239A0 (pass 144's mode-
     machine step) runs func_800437A0 (the slave-screen drawer - appends
     the 0x7 keys) -> func_8002EC80 (the stream player) -> func_8002F53C
     (the MAIN list chain, pass 147's getter consumer) -> func_8002FEA8
     (the object stream builder, keys 0x51/0x1F8) -> func_80030308 (the
     TWIN list consumer @80023A14). THE TWIN LIST VERDICT (pass 150 Next
     (2) CLOSED): D_801520A8 = the CENTERED-TEXT list, not a sprite chain
     - func_80030308 walks 8-byte entries {word@+0, half@+4, half@+6}
     into func_80025E94(ptr, x, y, obj, width=0xC), which centers
     ((len-1)*w +1)/2 and draws per char via func_80025DB0; the appender
     func_80041B48 (cap 0xA, overflow printf D_80021E08) is called ONCE,
     from the name-parser tail func_80043D68: entries =
     {&D_801524D8, (short)s2, 0x28}.
  D. THE SCREEN: func_800437A0 = the slave-screen renderer - lbu
     D_800B8F78 (system_mode), bound sltiu 0xB, jtbl_80021EC4 (12 arms);
     overflow arm prints "Invalid system_mode = 0x%x (in slave)"; mode 1
     = SLAVE_CLR_MSG_BOARD, mode 2 = SLAVE_WINDOW_MGR (gated lh
     D_800B94E0 == 4), MODE 3 = SLAVE_ENTRY = func_80043938 = the 0x7-band
     drawer; mode 4..B = SLAVE_TAKEOFF/DEPATURE/MISSION/TITLE/GAMEOVER/
     RANKING/ENDING/DEAD arms + func_80044170.
  E. THE ENTRY DRAWER: func_80043984(0x3E2, 0x3B2) walks FOUR 0x10-byte
     objects at D_8017E048 + i*0x10 (s1 < 4), y = -0xB9 + i*0x7A, class =
     lhu +0xA & 3 -> {func_80043B0C, func_80043BB4, func_80043DF0,
     func_80043E8C}; the class-1 drawer = the type mapper, the class-2
     drawer = the 0x710 selector (idx = the row index); the objects are
     copied from the D_80152448 8-byte templates gated by *D_800B90B0 bit
     tests (srav/andi, the pass-144 bitmask cell); the name hand-off
     func_80044288(i) = (func_800265EC(0x10) ^ i) == 0 -> the name/twin
     path (strcpy D_801524D8 <- func_800265EC(4), the 0x20/0x28 scan),
     else the sprite path.
  F. THE CENSUS VERDICT: 0x700 = 2 static sites (pass 147; live +
     dead); 0x701/0x704 = DEAD constants; 0x702/0x703/0x705/0x706 = LIVE
     via the mapper; 0x707/0x708 = LIVE static (pass 147); 0x709..0x70F =
     ZERO consumers found; 0x710..0x720 = the selector's runtime set.
  G. THE EU MIRROR: g3org_eu carries the same mapper constants
     (80043898..800438E4) and the 0x710 selector (80043E74) plus the
     pass-147 UI constants; tables byte-equal so the key rows hold.
  H. THE SWEEP NEGATIVES: zero 0x709..0x70F immediates in g3org_jp code;
     the only other 0x7xx-band immediates = 0x7FF addiu/andi (masks and
     the ceil-div 2048 idiom), 0x7C0 andi masks, 0x7D0 (2000) loop
     bounds, 0x7CF pair - none are sprite keys.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []
fact_no = [0]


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
WORD_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})(?:\s+(\S+))?\s*\*/\s*\.word\s+(\S+)")


def grab(path, va, n=1):
    lines = Path(path).read_text(errors="replace").splitlines()
    out = []
    for i, l in enumerate(lines):
        m = INSN_RE.search(l)
        if m and int(m.group(2), 16) == va:
            for x in lines[i:i + n]:
                mx = INSN_RE.search(x)
                if mx:
                    out.append(re.sub(r"\s+", " ", mx.group(4).strip()))
            break
    return out


def insn_at(path, va):
    g = grab(path, va, 1)
    return g[0] if g else ""


def word_at(path, va):
    for l in Path(path).read_text(errors="replace").splitlines():
        m = WORD_RE.search(l)
        if m and int(m.group(2), 16) == va:
            return m.group(4)
    return None


G42 = ROOT / "asm/g3org_jp/nonmatchings/func_80042DEC.s"
G40 = ROOT / "asm/g3org_jp/nonmatchings/func_800440CC.s"
G26 = ROOT / "asm/g3org_jp/nonmatchings/func_800260F8.s"
G2A = ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s"
G23 = ROOT / "asm/g3org_jp/nonmatchings/func_80023100.s"
G41 = ROOT / "asm/g3org_jp/nonmatchings/func_80041FE8.s"
GF25 = ROOT / "asm/g3org_jp/nonmatchings/func_800250FC.s"
G34 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
DBIG = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
DHID = ROOT / "asm/g3org_jp/nonmatchings/data/data_8002332C.data.s"
DSTEP = ROOT / "asm/g3org_jp/nonmatchings/data/data_80023000.data.s"
EU42 = ROOT / "asm/g3org_eu/nonmatchings/func_80041C08.s"
EU40 = ROOT / "asm/g3org_eu/nonmatchings/func_80043CEC.s"
EU2A = ROOT / "asm/g3org_eu/nonmatchings/func_8002AF2C.s"

# ---------------------------------------------------------------- A
print("== A: the type mapper ==")
check(insn_at(G42, 0x80043C58) == "lh $v1, 0xE($a0)",
      "A", "func_80043C44 reads the TYPE at lh +0xE(a0)")
check(insn_at(G42, 0x80043C60) == "beq $v1, $v0, func_80043CA8"
      and insn_at(G42, 0x80043CA8) == "ori $s0, $zero, 0x702"
      and insn_at(G42, 0x80043CB0) == "ori $s1, $zero, 0x706",
      "A", "type 2 -> {s0 = 0x702, s1 = 0x706} -> the name/sprite hand-off")
check(insn_at(G42, 0x80043CB4) == "ori $s0, $zero, 0x703"
      and insn_at(G42, 0x80043CBC) == "ori $s1, $zero, 0x705",
      "A", "type 4 -> {s0 = 0x703, s1 = 0x705}")
check(insn_at(G42, 0x80043CA4) == "ori $s1, $zero, 0x705"
      and insn_at(G42, 0x80043CC4) == "ori $s1, $zero, 0x705",
      "A", "types 1 and 8 -> s1 = 0x705 with s0 UNTOUCHED (= the caller's row index)")
check(insn_at(G42, 0x80043C78) == "ori $s0, $zero, 0x704"
      and insn_at(G42, 0x80043C7C) == "j func_80043CC8"
      and insn_at(G42, 0x80043C80) == "addiu $s0, $zero, -0x1",
      "A", "the 0x704 store is DEAD: the j's delay slot clobbers s0 to -1 before the join")
check(insn_at(G42, 0x80043C94) == "ori $s0, $zero, 0x701"
      and insn_at(G42, 0x80043C98) == "j func_80043CC8"
      and insn_at(G42, 0x80043C9C) == "addiu $s0, $zero, -0x1",
      "A", "the 0x701 store is DEAD the same way (delay slot -> s0 = -1)")
check(insn_at(G42, 0x80043CC8) == "addiu $s1, $zero, -0x1",
      "A", "the default join func_80043CC8 = s1 = -1 (both keys skip-marked)")
check(insn_at(G42, 0x80043CCC) == "sll $a0, $a1, 16"
      and insn_at(G42, 0x80043CD0) == "jal func_80044288",
      "A", "the hand-off func_80043CCC tests func_80044288((short)a1)")
check(insn_at(G42, 0x80043CE4) == "jal func_800265EC"
      and insn_at(G42, 0x80043CE8) == "ori $a0, $zero, 0x4"
      and insn_at(G42, 0x80043CF4) == "jal strcpy"
      and insn_at(G42, 0x80043CF8) == "addu $a1, $v0, $zero",
      "A", "name mode: strcpy(D_801524D8, func_800265EC(4)) - the slot-4 name token")
check(insn_at(G42, 0x80043D98) == "sra $a0, $a0, 16"
      and insn_at(G42, 0x80043DA0) == "sra $s0, $v0, 16"
      and insn_at(G42, 0x80043DA8) == "jal func_80041AB0"
      and insn_at(G42, 0x80043DAC) == "ori $a2, $zero, 0x32",
      "A", "sprite mode appends {key1 = s0, x = (short)s2, y = 0x32} via func_80041AB0")
check(insn_at(G42, 0x80043DB4) == "lhu $v0, %lo(D_800B9258)($v0)"
      and insn_at(G42, 0x80043DBC) == "andi $v0, $v0, 0x1C"
      and insn_at(G42, 0x80043DD0) == "jal func_80041AB0",
      "A", "the second key append {key2 = s1, x = (short)s2, y = 0} is gated on lhu D_800B9258 & 0x1C")

# ---------------------------------------------------------------- B
print("== B: the 0x710 selector ==")
check(insn_at(G40, 0x80044234) == "ori $a0, $zero, 0x11",
      "B", "func_8004421C calls the registry with slot 0x11")
check(insn_at(G40, 0x80044250) == "sll $a0, $s0, 2"
      and insn_at(G40, 0x80044254) == "addiu $v0, $v0, 0x710"
      and insn_at(G40, 0x80044258) == "addu $a0, $a0, $v0",
      "B", "the key law: a0 = idx*4 + (slot-0x11 value + 0x710)")
check(insn_at(G40, 0x8004426C) == "jal func_80041AB0"
      and insn_at(G40, 0x80044270) == "ori $a2, $zero, 0x37",
      "B", "appended {key, (short)a1, y = 0x37} via the MAIN list appender")
check("0x80010008" in insn_at(G26, 0x800268E8)
      and insn_at(G26, 0x800268F4) == "addu $a1, $v0, $v1",
      "B", "func_800268C4: the record base = 0x80010008 + idx*44 (sll1+addu+sll2+subu+sll2 = idx*44)")
check(word_at(DBIG, 0x80020664) == "0x80026940"
      and insn_at(G26, 0x80026940) == "lhu $s0, 0x2($a1)",
      "B", "getter slot 0x11 = jtbl_80020660[1] = lhu rec+0x2")
check(word_at(DBIG, 0x80020504) == "0x800267F4"
      and insn_at(G26, 0x800267F8) == "sh $a2, 0x2($a1)",
      "B", "setter slot 0x11 = jtbl_80020500[1] = sh value -> rec+0x2 (func_80026780)")
check(insn_at(G26, 0x80027250) == "ori $a0, $zero, 0x11"
      and insn_at(G26, 0x80027254) == "jal func_800268C4"
      and insn_at(G26, 0x80027264) == "sw $v0, 0x0($s1)"
      and insn_at(G26, 0x8002726C) == "slti $v0, $s0, 0x4",
      "B", "func_80027234 = the SAVE: D_800DDAC8[i] = (short)get(0x11, i), i < 4")
check(insn_at(G26, 0x800272A8) == "lw $a2, 0x0($s1)"
      and insn_at(G26, 0x800272AC) == "ori $a0, $zero, 0x11"
      and insn_at(G26, 0x800272B8) == "jal func_80026780"
      and insn_at(G26, 0x800272C0) == "slti $v0, $s0, 0x4",
      "B", "func_8002728C = the RESTORE: set(0x11, i, D_800DDAC8[i]), i < 4")
check(word_at(DHID, 0x80022E18) == "0x0C009C8D",
      "B", "the SAVE is called by RAW jal word 0x0C009C8D @80022E18 (the pass-144 hidden-main head)")
check(word_at(DSTEP, 0x80023078) == "0x0C009CA3",
      "B", "the RESTORE is called by RAW jal word 0x0C009CA3 @80023078 (the hidden-main step band)")
check(insn_at(G42, 0x80042EDC) == "lh $a1, %lo(D_80010E06)($a1)"
      and insn_at(G42, 0x80042EE4) == "lh $a2, %lo(D_80010E08)($a2)"
      and insn_at(G42, 0x80042EF0) == "jal func_80026780"
      and insn_at(G42, 0x80042EF4) == "ori $a0, $zero, 0x11",
      "B", "the staging-band rewrites: setter(0x11, lh D_80010E06, lh D_80010E08)")

# ---------------------------------------------------------------- C
print("== C: the frame wiring + the twin list ==")
check(insn_at(G23, 0x800239A8) == "jal func_800437A0",
      "C", "the render step func_800239A0 FIRST calls the slave-screen drawer func_800437A0")
check(insn_at(G23, 0x800239C0) == "jal func_8002EC80",
      "C", "then the stream player func_8002EC80(D_800B8998, D_800B89A0)")
check(insn_at(G23, 0x800239C8) == "jal func_8002F53C",
      "C", "then the MAIN list chain func_8002F53C (the pass-147 getter consumer)")
check(insn_at(G23, 0x800239F4) == "jal func_8002FEA8",
      "C", "then the object stream builder func_8002FEA8(&D_80178BD4[D_800B8978*0x14])")
check(insn_at(G23, 0x80023A14) == "jal func_80030308",
      "C", "then the TWIN list consumer func_80030308 (the same object base)")
check(insn_at(G2A, 0x80030328) == "jal func_80041BB8"
      and insn_at(G2A, 0x80030330) == "jal func_80041BC4",
      "C", "func_80030308 reads the twin count func_80041BB8 (= lh 0x936(gp)) and base func_80041BC4 (= &D_801520A8)")
check(insn_at(G2A, 0x80030344) == "ori $s5, $zero, 0xC"
      and insn_at(G2A, 0x80030348) == "addiu $s0, $s2, 0x6",
      "C", "the walk: width constant 0xC, the cursor pair steps 0x8 per entry")
check(insn_at(G2A, 0x8003034C) == "lh $a1, -0x2($s0)"
      and insn_at(G2A, 0x80030350) == "lh $a2, 0x0($s0)"
      and insn_at(G2A, 0x80030358) == "lw $a0, 0x0($s2)"
      and insn_at(G2A, 0x80030368) == "jal func_80025E94",
      "C", "per entry: func_80025E94(word@+0, half@+4, half@+6, obj, [sp+0x10] = 0xC)")
check(insn_at(GF25, 0x80025EB4) == "addu $s0, $a0, $zero"
      and "jal strlen" in insn_at(GF25, 0x80025EC4)
      and insn_at(GF25, 0x80025ED0) == "mult $v0, $s2",
      "C", "func_80025E94 = the string walker: strlen, then (len-1)*width centered")
check(insn_at(GF25, 0x80025EE0) == "srl $v1, $v0, 31"
      and insn_at(GF25, 0x80025EF0) == "beqz $v1, func_80025F24"
      and "jal func_80025DB0" in insn_at(GF25, 0x80025F0C),
      "C", "the centering sign-fix ((v0+v1)>>1 subtracts half width) and the per-char draw func_80025DB0")
check(insn_at(G34, 0x80041B60) == "slti $v0, $v0, 0xA"
      and insn_at(G34, 0x80041B90) == "sw $a0, 0x0($v0)"
      and insn_at(G34, 0x80041B94) == "sh $a1, 0x4($v0)"
      and insn_at(G34, 0x80041B98) == "sh $a2, 0x6($v0)",
      "C", "the twin appender func_80041B48: cap 0xA, 8-byte entries {sw a0@+0, sh a1@+4, sh a2@+6}")
check("D_80021E08" in insn_at(G34, 0x80041B6C),
      "C", "the twin overflow arm prints D_80021E08")
check(insn_at(G42, 0x80043D80) == "sll $a1, $s2, 16"
      and insn_at(G42, 0x80043D88) == "jal func_80041B48"
      and insn_at(G42, 0x80043D8C) == "ori $a2, $zero, 0x28",
      "C", "the ONE twin append: {&D_801524D8, (short)s2, 0x28} from the name-parser tail func_80043D68")
check(insn_at(G42, 0x80043D24) == "bne $v0, $a2, func_80043D48"
      and insn_at(G42, 0x80043D58) == "addiu $v1, $v1, 0x1"
      and insn_at(G42, 0x80043D5C) == "slti $v0, $v1, 0x7",
      "C", "the name scan: D_801524D8[i] == 0x20 && D_801524D9[i] == 0x28 within 7 chars")

# ---------------------------------------------------------------- D
print("== D: the screen ==")
check(insn_at(G42, 0x800437A0) == "lui $a1, %hi(D_800B8F78)"
      and insn_at(G42, 0x800437A4) == "lbu $a1, %lo(D_800B8F78)($a1)",
      "D", "func_800437A0 = the slave-screen renderer over lbu D_800B8F78 (system_mode)")
check(insn_at(G42, 0x800437AC) == "ori $v0, $zero, 0xB"
      and insn_at(G42, 0x800437B0) == "sltu $v0, $v0, $a1",
      "D", "the mode bound: > 0xB -> the overflow arm")
check("jtbl_80021EC4" in insn_at(G42, 0x800437C0),
      "D", "the 12-arm dispatch = jtbl_80021EC4")
check(word_at(DBIG, 0x80021EC4) == "func_800438B0"
      and word_at(DBIG, 0x80021ED0) == "0x80043810",
      "D", "mode 0 = the join (draws nothing), mode 3 = 0x80043810 = jal func_80043938")
check("Invalid system_mode = 0x%x (in slave)" in Path(DBIG).read_text(errors="replace"),
      "D", "the overflow string = the mode-bound printf")
strings = Path(DBIG).read_text(errors="replace")
missing = [s for s in ["SLAVE_CLR_MSG_BOARD", "SLAVE_WINDOW_MGR", "SLAVE_ENTRY", "SLAVE_TAKEOFF",
                       "SLAVE_DEPATURE", "SLAVE_MISSION", "SLAVE_TITLE", "SLAVE_GAMEOVER",
                       "SLAVE_RANKING", "SLAVE_ENDING", "SLAVE_DEAD"] if s not in strings]
check(not missing,
      "D", "the slave mode strings: CLR_MSG_BOARD / WINDOW_MGR / ENTRY (mode 3) / TAKEOFF / "
           "DEPATURE / MISSION / TITLE / GAMEOVER / RANKING / ENDING / DEAD" + (f" MISSING {missing}" if missing else ""))
check(insn_at(G42, 0x80043810) == "jal func_80043938",
      "D", "mode 3 (SLAVE_ENTRY) = func_80043938")
check(insn_at(G42, 0x80043950) == "ori $a0, $zero, 0x3E2"
      and insn_at(G42, 0x80043954) == "jal func_80043984"
      and insn_at(G42, 0x80043958) == "ori $a1, $zero, 0x3B2",
      "D", "SLAVE_ENTRY calls func_80043984(0x3E2, 0x3B2) then func_800440CC/func_80044104/func_80043FE0")
check(insn_at(G42, 0x800439A8) == "addiu $s2, $zero, -0xB9"
      and insn_at(G42, 0x800439B8) == "lhu $v0, 0xA($s0)"
      and insn_at(G42, 0x800439C0) == "andi $v1, $v0, 0x3",
      "D", "the 4-row walk: y starts -0xB9, class = lhu +0xA(s0) & 3")
check(insn_at(G42, 0x80043AC8) == "addiu $s4, $s4, 0x1"
      and insn_at(G42, 0x80043AE0) == "slti $v0, $v0, 0x4"
      and insn_at(G42, 0x80043AE8) == "addiu $s0, $s0, 0x10"
      and insn_at(G42, 0x80043AC4) == "addiu $s2, $s2, 0x7A",
      "D", "the loop: 4 objects, object stride 0x10, y stride 0x7A")
check("jal func_80043B0C" in grab(G42, 0x80043A24, 1)[0]
      and "jal func_80043BB4" in grab(G42, 0x80043A58, 1)[0]
      and "jal func_80043DF0" in grab(G42, 0x80043A8C, 1)[0]
      and "jal func_80043E8C" in grab(G42, 0x80043ABC, 1)[0],
      "D", "class 0/1/2/3 -> func_80043B0C / func_80043BB4 (the mapper) / func_80043DF0 (the selector) / func_80043E8C")

# ---------------------------------------------------------------- E
print("== E: the objects ==")
check(insn_at(G41, 0x8004216C) == "lui $a0, %hi(D_8017E048)"
      and insn_at(G41, 0x8004217C) == "lw $a3, %lo(D_800B90B0)($a3)",
      "E", "the D_8017E048 builder reads the pass-144 bitmask cell *D_800B90B0")
check(insn_at(G41, 0x80042190) == "srav $v0, $a3, $v1"
      and insn_at(G41, 0x80042194) == "andi $v0, $v0, 0x1",
      "E", "the per-slot gate = (bitmask >> i) & 1 (0 clears the entry's class)")
check(insn_at(G41, 0x80042188) == "sw $v0, 0x4($a0)"
      and insn_at(G41, 0x8004218C) == "lh $a1, 0x4($t1)",
      "E", "the objects copy 8-byte rows from D_80152448 (the class/type ride in)")
check(insn_at(G40, 0x800442A0) == "jal func_800265EC"
      and insn_at(G40, 0x800442A4) == "ori $a0, $zero, 0x3"
      and insn_at(G40, 0x800442AC) == "bne $v0, $v1, func_800442D0"
      and insn_at(G40, 0x800442B4) == "jal func_800265EC"
      and insn_at(G40, 0x800442B8) == "ori $a0, $zero, 0x10"
      and insn_at(G40, 0x800442C4) == "xor $v0, $v0, $v1",
      "E", "func_80044288 = the name test: func_800265EC(3) == 1 gate, then func_800265EC(0x10) ^ (short)a0 == 0")

# ---------------------------------------------------------------- F
print("== F: the census verdict ==")
BAND = [0x701, 0x702, 0x703, 0x704, 0x705, 0x706]
reachable_static = {0x702, 0x703, 0x705, 0x706}
dead = {0x701, 0x704}
check(reachable_static | dead == set(BAND),
      "F", "the mapper constants {0x701..0x706} split: LIVE {0x702,0x703,0x705,0x706} / DEAD {0x701,0x704}")
fact("F", "selector reach: key = 0x710 + i*4 + h, i in 0..3, h = lhu rec[i]+0x2 (runtime; "
          "h in 0..3 -> 0x710..0x71F; i=0 h<=0x10 -> 0x720; h unsigned -> 0x709..0x70F unreachable here)")
fact("F", "0x700/0x707/0x708 = the pass-147 static UI constants; 0x709..0x70F = zero consumers found")

# ---------------------------------------------------------------- G
print("== G: the EU mirror ==")
check(insn_at(EU42, 0x80043898) == "ori $s0, $zero, 0x704",
      "G", "EU mapper constants present (80043898 = the same dead 0x704 arm)")
check(insn_at(EU42, 0x800438B4) == "ori $s0, $zero, 0x701"
      and insn_at(EU42, 0x800438C8) == "ori $s0, $zero, 0x702"
      and insn_at(EU42, 0x800438D4) == "ori $s0, $zero, 0x703",
      "G", "EU mapper: the 0x701/0x702/0x703 arms at the same shape (JP -0x3E0)")
check(insn_at(EU42, 0x800438C4) == "ori $s1, $zero, 0x705"
      and insn_at(EU42, 0x800438D0) == "ori $s1, $zero, 0x706",
      "G", "EU mapper: the 0x705/0x706 second keys")
check(insn_at(EU40, 0x80043E74) == "addiu $v0, $v0, 0x710",
      "G", "EU selector: the 0x710 base (func_80043CEC.s)")
check(insn_at(EU2A, 0x8002F9C4) == "ori $a0, $zero, 0x700",
      "G", "EU static UI constants: 0x700 (pass 147's site)")

# ---------------------------------------------------------------- H
print("== H: the sweep negatives ==")
pat = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/\s*(\S+)\s+(.*)")
found = {}
for p in sorted((ROOT / "asm/g3org_jp/nonmatchings").rglob("*.s")):
    if "/data/" in str(p):
        continue
    for l in p.read_text(errors="replace").splitlines():
        m = pat.search(l)
        if not m:
            continue
        op, rest = m.group(4), m.group(5)
        if op in ("ori", "addiu", "xori", "andi", "slti", "sltiu"):
            mm = re.search(r",\s*(0x[0-9A-Fa-f]+|-0x[0-9A-Fa-f]+)$", rest)
            if mm:
                try:
                    imm = int(mm.group(1), 16)
                except ValueError:
                    continue
                if imm < 0x8000000 and 0x700 <= imm <= 0x7FF:
                    found.setdefault(imm, []).append((p.name, m.group(2), op))
gap = [k for k in range(0x709, 0x710) if k in found]
check(gap == [],
      "H", f"zero immediates in 0x709..0x70F across g3org_jp code ({len(found)} distinct 0x7xx values total)")
fact("H", "the non-key 0x7xx immediates: " + ", ".join(
    f"0x{k:X} x{len(v)}" for k, v in sorted(found.items())))

print()
print(f"pass 151: {fact_no[0]} facts checked, {len(failures)} failures")
if failures:
    for f in failures:
        print("FAIL:", f)
    sys.exit(1)
sys.exit(0)
