#!/usr/bin/env python3
"""pass 144 - the hidden module mains and the theater-lane rewiring.

Closes worklog fire 64's Next (1): the jp theater-bank fill lead - the
four-bank walker program func_8002E7F8..8002EA84 end to end.

HEADLINE: the g3org_jp module main (0x80022DF8..0x80023100 plus the
0x80023000 band) is misclassified as DATA by splat (it sits after
jtbl_80022DCC and before func_80023100, and the address 0x80022DF8 has
no symbol, so spimdisasm emitted raw .word lines).  The labeled-symbol
census used by pass 141/142/143 therefore could not see the module
main's call list, and several "entry-less / dead" verdicts were census
artifacts.  Decoding the raw words re-wires everything (tag A facts).

eu's main is the LABELED func_80022E2C (its crt0 call had a symbol, so
the same census DID see it) - the eu/jp asymmetry was a symbol accident,
not a structural one (tag D).

Read-only; asserts address+encoding pairs from the tracked .s files.
No file written.  Exit 0 = all facts held.
"""

import re
import sys

FACTS = []


def fact(tag, cond, detail):
    FACTS.append((tag, bool(cond), detail))


def read(path):
    with open(path, "r", errors="replace") as f:
        return f.read()


WORD = re.compile(r"/\* (\w+) (8\w+) (\w{8}) \*/ \.word (0x\w+)")
INSN = re.compile(r"/\* (\w+) (8\w+) (\w{8}) \*/\s+(\w+)\s+(.*)")


def words_from(path, start, end=None):
    out = []
    for line in read(path).splitlines():
        m = WORD.search(line)
        if m:
            a = int(m.group(2), 16)
            if a >= start and (end is None or a < end):
                out.append((a, int(m.group(4), 16)))
    return out


def find_insn(path, addr, mnemonic, needle):
    for line in read(path).splitlines():
        m = INSN.search(line)
        if not m:
            continue
        if int(m.group(2), 16) != addr:
            continue
        if m.group(4) != mnemonic:
            return False, "%#x is %s %s" % (addr, m.group(4), m.group(5))
        if needle not in m.group(5):
            return False, "%#x: %s %s lacks %s" % (addr, m.group(4), m.group(5), needle)
        return True, "%#x %s %s" % (addr, m.group(4), m.group(5))
    return False, "%#x not found in %s" % (addr, path)


# ---------------------------------------------------------------------------
# tag A: the jp hidden main band decodes as code
JP_MAIN_A = "asm/g3org_jp/nonmatchings/data/data_8002332C.data.s"
JP_MAIN_B = "asm/g3org_jp/nonmatchings/data/data_80023000.data.s"


def decode_jumps(path, start, end):
    out = []
    for a, w in words_from(path, start, end):
        op = w >> 26
        if op in (2, 3):
            out.append((a, w & 1, ((w & 0x3FFFFFF) << 2) | 0x80000000))
    return out


JP_MAIN_CALLS = [
    (0x80022DF8, 0x27BDFFB8),  # addiu sp, -0x48 (prologue)
    (0x80022E2C, 0x80024C00),  # the graphics init (GsDefDispBuff family)
    (0x80022E44, 0x80025124),  # resource retry wrapper #1
    (0x80022E4C, 0x8002549C),  # THE "DEAD" JP BUILDER - LIVE
    (0x80022E54, 0x80025D58),
    (0x80022E64, 0x8002EB74),  # SETTER 2 (D_800B8AD0) - LIVE
    (0x80022E70, 0x8002EB84),  # TMD walker 2 (a1 = 0xBD)
    (0x80022E8C, 0x8002EB84),  # TMD walker 2 again (a1 = -1)
    (0x80022EEC, 0x8002EAD4),  # SETTER 1 (D_800B8AC8) - LIVE
    (0x80022EF4, 0x8002EAE4),  # TMD walker 1 - LIVE
    (0x80022EFC, 0x8002E700),  # the coordinate initializer - LIVE
    (0x80022F04, 0x80023100),  # THE "ENTRY-LESS" DISPATCHER - LIVE
    (0x80023004, 0x8002B3C8),
    (0x80023068, 0x80040108),
    (0x80023070, 0x800234E0),
]
for addr, tgt in JP_MAIN_CALLS:
    if addr == 0x80022DF8:
        ok, det = find_insn(JP_MAIN_A, 0x80022DF8, "dlabel", "D_80022DF8")
        # the prologue word itself:
        w = dict(words_from(JP_MAIN_A, 0x80022DF8, 0x80022DFC)).get(0x80022DF8)
        fact("A", w == 0x27BDFFB8, "main prologue word @80022DF8 = %08x (addiu sp,-0x48)" % (w or 0))
        continue
    j = dict((a, t) for a, _i, t in decode_jumps(JP_MAIN_A, addr, addr + 4))
    j.update(dict((a, t) for a, _i, t in decode_jumps(JP_MAIN_B, addr, addr + 4)))
    fact("A", j.get(addr) == tgt, "hidden main jal @%#x -> %#x (found %#x)" % (addr, tgt, j.get(addr)))

# the two setter arguments (lui/addiu pairs in the hidden band)
def lui_addiu(path, addr):
    ws = dict(words_from(path, addr - 8, addr))
    hi = ws.get(addr - 8)
    lo = ws.get(addr - 4)
    if hi is None or lo is None:
        return None
    hi_v = hi & 0xFFFF
    lo_v = lo & 0xFFFF
    if lo_v >= 0x8000:
        lo_v -= 0x10000
    return ((hi_v << 16) + lo_v) & 0xFFFFFFFF


v = lui_addiu(JP_MAIN_A, 0x80022E64)
fact("A", v == 0x80070A38, "setter2 arg @80022E64 region = %#x (D_800B8AD0 = 0x80070A38)" % (v or 0))
v = lui_addiu(JP_MAIN_A, 0x80022EEC)
fact("A", v == 0x8006EC60, "setter1 arg @80022EEC region = %#x (D_800B8AC8 = 0x8006EC60)" % (v or 0))

# ---------------------------------------------------------------------------
# tag B: the four-bank walker program (g3org_jp, func_8002AF84.s)
W = "asm/g3org_jp/nonmatchings/func_8002AF84.s"
pins_b = [
    (0x8002E764, "lui", "%hi(D_800B93C8)"),   # the outer gate
    (0x8002E7A0, "lui", "%hi(D_800B8DA8)"),   # the mode gate
    (0x8002E7D4, "addiu", "$fp, $sp, 0x50"),
    (0x8002E7E0, "lui", "%hi(D_80151678)"),
    (0x8002E7EC, "ori", "$s4, $zero, 0x90"),
    (0x8002E7F8, "lui", "%hi(D_800B90B0)"),   # the bank mask
    (0x8002E804, "srav", "$v0, $v0, $s3"),
    (0x8002E81C, "addiu", "%lo(D_801551B6)"),
    (0x8002E82C, "addiu", "%lo(D_801551BA)"),
    (0x8002E83C, "addiu", "%lo(D_801551BE)"),
    (0x8002E854, "jal", "func_8003360C"),
    (0x8002E864, "jal", "func_8004523C"),
    (0x8002E874, "sw", "0xA8($s0)"),
    (0x8002E884, "sw", "$zero, 0x90($s0)"),
    (0x8002E88C, "sw", "$v0, 0xAC($s0)"),
    (0x8002E890, "sw", "$v1, 0xB0($s0)"),
    (0x8002E8B4, "jal", "GsGetLs"),
    (0x8002E8CC, "jal", "func_8004757C"),
    (0x8002E994, "div", "$zero, $v0, $a0"),  # the perspective divide
    (0x8002EA14, "ori", "$a1, $zero, 0xF5"), # the x clamp
    (0x8002EA40, "ori", "$v1, $zero, 0x55"),  # the y clamp
    (0x8002EA5C, "sh", "$a1, 0x4($s1)"),
    (0x8002EA60, "sh", "$v1, 0x6($s1)"),
    (0x8002EA68, "sw", "%lo(D_800B8EA8)"),
    (0x8002EA70, "sw", "%lo(D_800B8EB0)"),
    (0x8002EA7C, "jal", "GsSortSprite"),
    (0x8002EA98, "slti", "$v0, $s3, 0x4"),
    (0x8002EAA0, "addiu", "$s2, $s2, 0x8C"),
]
for addr, mnem, needle in pins_b:
    ok, det = find_insn(W, addr, mnem, needle)
    fact("B", ok, det)

# the OT-layer select and the 8-tick phase counter
for addr, mnem, needle in [
    (0x8002E8E0, "sll", "$a1, $s3, 2"),
    (0x8002E8EC, "addiu", "$a0, $a1, 0x100"),
    (0x8002E90C, "addiu", "$a0, $a1, 0x101"),
    (0x8002E910, "jal", "func_8003007C"),
    (0x8002EA9C, "bnez", "func_8002E7F8"),
]:
    ok, det = find_insn(W, addr, mnem, needle)
    fact("B", ok, det)
ok, det = find_insn(W, 0x8002E7C0, "sw", "0x10C($gp)")
fact("B", ok, det)

# the resolver func_8003007C: 0x34-stride records {key@+0, value@+0xC}
for addr, mnem, needle in [
    (0x80030080, "lw", "%lo(D_800B8AD0)"),
    (0x800300B4, "addiu", "$v1, $v1, 0x34"),
    (0x8003009C, "bne", "func_800300B4"),
    (0x800300A4, "lw", "0xC($v1)"),
]:
    ok, det = find_insn(W, addr, mnem, needle)
    fact("B", ok, det)

# ---------------------------------------------------------------------------
# tag C: the setters and the model-list cells (jp)
for addr, mnem, needle in [
    (0x8002EAD8, "sw", "%lo(D_800B8AC8)"),
    (0x8002EB78, "sw", "%lo(D_800B8AD0)"),
    (0x8002EB14, "lw", "-0xC($s0)"),
    (0x8002EB24, "jal", "func_800252D4"),
    (0x8002EB40, "jal", "GsMapModelingData"),
]:
    ok, det = find_insn(W, addr, mnem, needle)
    fact("C", ok, det)

D = "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
w = dict(words_from(D, 0x800B8AC8, 0x800B8AD2)).get(0x800B8AC8)
fact("C", w == 0, "image init D_800B8AC8 = %08x (zero)" % (w or 0))
w = dict(words_from(D, 0x800B8AD0, 0x800B8ADA)).get(0x800B8AD0)
fact("C", w == 0, "image init D_800B8AD0 = %08x (zero)" % (w or 0))

# the static lists
L1 = dict(words_from("asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s", 0x80070A38, 0x80070AB8))
fact("C", L1.get(0x80070A38) == 0x65, "static list D_800B8AD0 base word = %#x (0x65)" % L1.get(0x80070A38, 0))
fact("C", L1.get(0x80070A3C) == 2, "static list record idx[0] = %#x" % L1.get(0x80070A3C, 0))
fact("C", L1.get(0x80070A6C) == 0x100, "static list holds key 0x100 at +0x34: %#x" % L1.get(0x80070A6C, 0))

# ---------------------------------------------------------------------------
# tag D: the eu twins
E = "asm/g3org_eu/nonmatchings/func_8002AF2C.s"
pins_d = [
    (0x8002E584, "lw", "D_800B98C4"),   # the eu bank mask
    (0x8002E5A4, "addiu", "%lo(D_80155AA6)"),
    (0x8002E5B4, "addiu", "%lo(D_80155AAA)"),
    (0x8002E5C4, "addiu", "%lo(D_80155AAE)"),
    (0x8002E5DC, "jal", "func_8003322C"),
    (0x8002E5EC, "jal", "func_80044E5C"),
    (0x8002E810, "addiu", "$s5, $s5, 0x24"),
    (0x8002E824, "bnez", "func_8002E580"),
    (0x8002E828, "addiu", "$s2, $s2, 0x8C"),
    (0x8002E860, "sw", "%lo(D_800B92D0)"),  # the eu setter -> the eu list cell
    (0x8002E878, "lw", "%lo(D_800B92D0)"),  # the eu TMD walker 1 twin
    (0x8002E804, "jal", "GsSortSprite"),
]
for addr, mnem, needle in pins_d:
    ok, det = find_insn(E, addr, mnem, needle)
    fact("D", ok, det)

# eu main = func_80022E2C; its crt0 call lives in eu data (labeled)
EU_DATA = "asm/g3org_eu/nonmatchings/data/data_80044FD8.data.s"
found_eu_main_call = False
for a, wv in words_from(EU_DATA, 0x80045030, 0x80045060):
    if (wv >> 26) == 3 and ((wv & 0x3FFFFFF) << 2 | 0x80000000) == 0x80022E2C:
        found_eu_main_call = True
fact("D", found_eu_main_call, "eu crt0 data band holds jal -> 0x80022E2C (eu main, labeled)")

# eu main call list (labeled jals in func_80022E2C.s)
eu_calls = dict()
for line in read("asm/g3org_eu/nonmatchings/func_80022E2C.s").splitlines():
    m = INSN.search(line)
    if not m:
        continue
    a = int(m.group(2), 16)
    if m.group(4) == "jal" and a <= 0x80024C00:
        t = m.group(5).split()[-1]
        eu_calls.setdefault(a, t)
for addr, tgt in [
    (0x80022E90, "func_8002513C"),   # the eu retry wrapper
    (0x80022E98, "func_800254B4"),   # the eu builder
    (0x80022EAC, "func_8002E90C"),   # the eu TMD walker 2 twin
    (0x80022EC8, "func_8002E90C"),
    (0x80022F04, "func_8002E85C"),   # the eu setter (D_800B92D0)
    (0x80022F0C, "func_8002E86C"),   # the eu TMD walker 1 twin
    (0x80022F1C, "func_80023118"),   # the eu dispatcher twin
]:
    fact("D", eu_calls.get(addr) == tgt,
         "eu main jal @%#x -> %s (found %s)" % (addr, tgt, eu_calls.get(addr)))

# ---------------------------------------------------------------------------
# tag E: the live jp chain (mode machine -> render frame -> walker)
JP231 = "asm/g3org_jp/nonmatchings/func_80023100.s"
for addr, mnem, needle in [
    (0x800238A0, "jal", "GsSetRefView2"),
    (0x800238A8, "jal", "GsGetActiveBuff"),
    (0x800238B4, "sw", "%lo(D_800B8978)"),   # the active-buffer id
    (0x800238D4, "jal", "func_8005B07C"),
    (0x80023900, "jal", "GsClearOt"),
    (0x800239E0, "lui", "%hi(D_80178BD4)"),  # s0 = the OT array base
    (0x80023AD8, "jal", "func_8002E764"),    # THE WALKER CALL
    (0x80023A58, "jal", "func_80023CAC"),
    (0x80023A78, "jal", "func_8002FC2C"),
    (0x80023A98, "jal", "func_800307C8"),    # the credits printer step
    (0x80023AB8, "jal", "func_8002FD44"),
    (0x80023AFC, "jal", "func_8002F69C"),
    (0x80023B20, "jal", "func_8002F924"),
    (0x80023B28, "jal", "func_80030130"),
]:
    ok, det = find_insn(JP231, addr, mnem, needle)
    fact("E", ok, det)

# the mode machine calls the render frame
ok_lines = [l for l in read("asm/g3org_jp/nonmatchings/func_80034BA8.s").splitlines()
            if re.search(r"jal\s+func_800239A0\b", l)]
fact("E", len(ok_lines) >= 1, "func_80034BA8 (mode machine) jals func_800239A0: %d site(s)" % len(ok_lines))

# the four-bank walker's only caller is func_800239A0's chain
refs = [l for l in read(JP231).splitlines() + read(W).splitlines()
        if re.search(r"(jal|j)\s+func_8002E764\b", l)]
fact("E", len(refs) == 1, "func_8002E764 reference count = 1 (the step chain)")

# the eu walker twin has zero chain references
eu_refs = 0
for path in ["asm/g3org_eu/nonmatchings/func_8002AF2C.s",
             "asm/g3org_eu/nonmatchings/func_80022E2C.s"]:
    eu_refs += len([l for l in read(path).splitlines()
                    if re.search(r"(jal|j)\s+func_8002E580\b", l)])
fact("D", eu_refs == 0, "eu walker loop-head func_8002E580 labeled ref count = 0")

# ---------------------------------------------------------------------------
# tag F: BSS bounds from the crt0 entries
ok, det = find_insn("asm/g3org_jp/nonmatchings/func_800440CC.s", 0x8004538C, "lui", "%hi(D_800B8970)")
fact("F", ok, det)
ok, det = find_insn("asm/g3org_jp/nonmatchings/func_800440CC.s", 0x80045394, "lui", "%hi(D_8017FBB8)")
fact("F", ok, det)
ok, det = find_insn("asm/g3org_eu/nonmatchings/func_80043CEC.s", 0x80044FAC, "lui", "%hi(D_800B9178)")
fact("F", ok, det)
ok, det = find_insn("asm/g3org_eu/nonmatchings/func_80043CEC.s", 0x80044FB4, "lui", "%hi(D_8018049C)")
fact("F", ok, det)
fact("F", 0x800B8970 <= 0x80151678 < 0x8017FBB8, "jp D_80151678 inside BSS [0x800B8970,0x8017FBB8)")
fact("F", 0x800B8970 <= 0x801551B6 < 0x8017FBB8, "jp D_801551B6 inside BSS")
fact("F", 0x800B9178 <= 0x80151E04 < 0x8018049C, "eu D_80151E04 inside BSS [0x800B9178,0x8018049C)")

# ---------------------------------------------------------------------------
bad = [f for f in FACTS if not f[1]]
by_tag = {}
for t, ok, det in FACTS:
    by_tag.setdefault(t, [0, 0])
    by_tag[t][0 if ok else 1] += 1
for t in sorted(by_tag):
    ok_n, bad_n = by_tag[t]
    print("tag %s: %d ok, %d failed" % (t, ok_n, bad_n))
print("total: %d facts, %d failed" % (len(FACTS), len(bad)))
for t, _ok, det in bad:
    print("FAIL %s" % det)
sys.exit(1 if bad else 0)
