#!/usr/bin/env python3
"""pass-110 census: the intr-family caller map, the VBlank slot table,
and the guard cells. Read-only against baselines/<TARGET>.bin.

Channels per target: lui+lo (%hi round-up), lui+ori (unsigned), raw
word, gp-relative (module gp), jal/j, branch targets.
Caller a0-formation: scan back <=6 ins from each jal site.
"""
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASE = 0x80020000
HDR = 0x800

MODULES = {
    "g3_jp":    dict(gp=0x800AB26C, pcell=0x80097474),
    "g3_eu":    dict(gp=0x800ABAB0, pcell=0x80097C90),
    "g3org_jp": dict(gp=0x800B7FB4, pcell=0x800A41BC),
    "g3org_eu": dict(gp=0x800B87BC, pcell=0x800A499C),
}
MEMBERS = {0x4: "DMACallback", 0x8: "InterruptCallback", 0xC: "ResetCallback",
           0x10: "StopCallback", 0x14: "VSync*"}
REGS = ['zero', 'at', 'v0', 'v1', 'a0', 'a1', 'a2', 'a3', 't0', 't1', 't2', 't3',
        't4', 't5', 't6', 't7', 's0', 's1', 's2', 's3', 's4', 's5', 's6', 's7',
        't8', 't9', 'k0', 'k1', 'gp', 'sp', 'fp', 'ra']


def sext(v):
    return v - 0x10000 if v & 0x8000 else v


def load_words(t):
    img = (REPO / "baselines" / f"{t}.bin").read_bytes()
    n = (len(img) - HDR) // 4
    return struct.unpack_from(f"<{n}I", img, HDR)


def va2i(va):
    return (va - BASE) // 4


def i2va(i):
    return BASE + 4 * i


def opname(w):
    op = w >> 26
    rs, rt, rd = (w >> 21) & 31, (w >> 16) & 31, (w >> 11) & 31
    fn = w & 0x3F
    imm = w & 0xFFFF
    if w == 0:
        return "nop"
    if op == 0x02:
        return f"j 0x{0x80000000 | ((w & 0x3FFFFFF) << 2):08x}"
    if op == 0x03:
        return f"jal 0x{0x80000000 | ((w & 0x3FFFFFF) << 2):08x}"
    if op == 0x09:
        return f"addiu {REGS[rt]},{REGS[rs]},0x{imm:04x} ({sext(imm)})"
    if op == 0x0F:
        return f"lui {REGS[rt]},0x{imm:04x}"
    if op == 0x0D:
        return f"ori {REGS[rt]},{REGS[rs]},0x{imm:04x}"
    if op == 0x0C:
        return f"andi {REGS[rt]},{REGS[rs]},0x{imm:04x}"
    if op in (0x20, 0x21, 0x23, 0x24, 0x25):
        nm = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu"}[op]
        return f"{nm} {REGS[rt]},0x{imm:04x}({REGS[rs]})"
    if op in (0x28, 0x29, 0x2B):
        nm = {0x28: "sb", 0x29: "sh", 0x2B: "sw"}[op]
        return f"{nm} {REGS[rt]},0x{imm:04x}({REGS[rs]})"
    if op == 0x04:
        return f"beq {REGS[rs]},{REGS[rt]},+{(sext(imm)) * 4 + 4:#x}"
    if op == 0x05:
        return f"bne {REGS[rs]},{REGS[rt]},+{(sext(imm)) * 4 + 4:#x}"
    if op == 0x01:
        return f"REGIMM rt={REGS[rt]},+{(sext(imm)) * 4 + 4:#x}"
    if op == 0x06:
        return f"blez {REGS[rs]},+{(sext(imm)) * 4 + 4:#x}"
    if op == 0x07:
        return f"bgtz {REGS[rs]},+{(sext(imm)) * 4 + 4:#x}"
    if op == 0:
        nm = {0x21: "addu", 0x20: "add", 0x24: "and", 0x25: "or",
              0x2A: "slt", 0x2B: "sltu", 0x00: "sll", 0x02: "srl",
              0x03: "sra", 0x08: "jr", 0x09: "jalr", 0x23: "subu"}.get(fn)
        if nm == "sll" and rd == 0 and rt == 0:
            return "nop"
        if nm == "sll":
            return f"sll {REGS[rd]},{REGS[rt]},{(w >> 6) & 31}"
        if nm == "sra":
            return f"sra {REGS[rd]},{REGS[rt]},{(w >> 6) & 31}"
        if nm == "srl":
            return f"srl {REGS[rd]},{REGS[rt]},{(w >> 6) & 31}"
        if nm == "jr":
            return f"jr {REGS[rs]}"
        if nm == "jalr":
            return f"jalr {REGS[rd]},{REGS[rs]}"
        if nm:
            return f"{nm} {REGS[rd]},{REGS[rs]},{REGS[rt]}"
    return f".word 0x{w:08x}"


def refs_to(words, target, gp=None):
    """five-channel census; returns dict channel -> list of VA."""
    out = {"lui": [], "word": [], "gp": [], "jal": [], "branch": []}
    hi_round = ((target + 0x8000) >> 16) & 0xFFFF
    lo_s = sext(target & 0xFFFF)
    n = len(words)
    for i, w in enumerate(words):
        va = i2va(i)
        op = w >> 26
        if op in (0x02, 0x03):
            t = 0x80000000 | ((w & 0x3FFFFFF) << 2)
            if t == target:
                out["jal"].append(va)
            continue
        if op == 0x04 or op == 0x05 or op == 0x06 or op == 0x07 or op == 0x01:
            t = va + 4 + sext(w & 0xFFFF) * 4
            if t == target:
                out["branch"].append(va)
            continue
        if op == 0x0F:
            rt = (w >> 16) & 31
            base = (w & 0xFFFF) << 16
            for j in range(i + 1, min(i + 7, n)):
                w2 = words[j]
                op2 = w2 >> 26
                if op2 == 0x0F:
                    break
                rs = (w2 >> 21) & 31
                rt2 = (w2 >> 16) & 31
                if rs != rt and not (op2 == 0x09 and rs == rt):
                    continue
                if op2 == 0x09 and rs == rt and rt2 == rt:
                    if base + sext(w2 & 0xFFFF) == target:
                        out["lui"].append(i2va(j))
                    continue
                if op2 in (0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B) and rs == rt:
                    if base + sext(w2 & 0xFFFF) == target:
                        out["lui"].append(va)
                if op2 == 0x0D and rs == rt:
                    if base | (w2 & 0xFFFF) == target:
                        out["lui"].append(va)
                if op2 == 0x09 and rs == rt:
                    if base + sext(w2 & 0xFFFF) == target:
                        out["lui"].append(va)
                # hi-round check marker (any load/store/addiu through rt)
                if base == (hi_round << 16) and target & 0xFFFF >= 0x8000 and \
                   op2 in (0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B) and rs == rt:
                    if base + sext(w2 & 0xFFFF) == target and va not in out["lui"]:
                        out["lui"].append(va)
        elif op in (0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B) and (w >> 21) & 31 == 28 and gp:
            if gp + sext(w & 0xFFFF) == target:
                out["gp"].append(va)
        elif op == 0x09 and (w >> 21) & 31 == 28 and (w >> 16) & 31 == 28 and gp:
            if gp + sext(w & 0xFFFF) == target:
                out["gp"].append(va)
        if w == target:
            out["word"].append(va)
    return out


def a0_at_call(words, call_i):
    """a0 formation: walk BACKWARD from the call, nearest a0-writer wins;
    for lui a0, resolve the following addiu a0,a0 within 3 ins."""
    n = len(words)
    for j in range(call_i - 1, max(0, call_i - 7), -1):
        w = words[j]
        op, rt, rs = w >> 26, (w >> 16) & 31, (w >> 21) & 31
        if op == 0x0F and rt == 4:  # lui a0
            base = (w & 0xFFFF) << 16
            for k in range(j + 1, min(j + 4, call_i + 1)):
                w2 = words[k]
                if w2 >> 26 == 0x09 and (w2 >> 21) & 31 == 4 and (w2 >> 16) & 31 == 4:
                    return f"const 0x{base + sext(w2 & 0xFFFF):08x}"
                if w2 >> 26 == 0x0F and (w2 >> 16) & 31 == 4:
                    break
            return f"a0=*(0x{base:08x})-shaped (lui + load?)"
        if op == 0x0D and rt == 4 and rs == 0:
            return f"const 0x{w & 0xFFFF:04x}"
        if op == 0x09 and rt == 4 and rs == 0:
            return f"const 0x{sext(w & 0xFFFF) & 0xFFFFFFFF:08x}"
        if w == 0x00002021:  # addu a0,zero,zero
            return "const 0"
        if op == 0x23 and rs == 29 and rt == 4:
            return "stack (lw a0,sp)"
        if op == 0 and (w & 0x3F) == 0x21 and (w >> 11) & 31 == 4 \
           and ((w >> 21) & 31) not in (0,):
            return f"reg {REGS[(w >> 21) & 31]} (addu a0,{REGS[(w >> 21) & 31]},zero)"
        if op == 0x23 and rs == 4 and rt == 4:
            return f"a0 = *(a0+0x{sext(w & 0xFFFF)&0xFFFF:04x}) (reload)"
        if op == 0x09 and rt == 4 and rs == 4:
            continue  # addiu a0,a0 (mid-formation; lui handled above)
    return "dynamic/unformed"


def find_thunks(words, pcell):
    """windows: lui v0,P-hi; lw v0,P-lo; lw v0,MOFF(v0); jalr v0."""
    n = len(words)
    hi_round = ((pcell + 0x8000) >> 16) & 0xFFFF
    lo_s = sext(pcell & 0xFFFF)
    found = []
    for i, w in enumerate(words):
        op = w >> 26
        if op == 0x0F and (w >> 16) & 31 == 2:
            base = (w & 0xFFFF) << 16
            if i + 1 < n:
                w2 = words[i + 1]
                if w2 >> 26 == 0x23 and (w2 >> 21) & 31 == 2 and (w2 >> 16) & 31 == 2 \
                   and base + sext(w2 & 0xFFFF) == pcell:
                    # look ahead for member load + jalr
                    for j in range(i + 2, min(i + 10, n)):
                        wj = words[j]
                        if wj >> 26 == 0x0F:
                            break
                        if wj >> 26 == 0x23 and (wj >> 21) & 31 == 2 and \
                           ((wj >> 16) & 31 == 2) and sext(wj & 0xFFFF) in MEMBERS:
                            moff = sext(wj & 0xFFFF)
                            for k in range(j + 1, min(j + 6, n)):
                                if words[k] == 0x0040F809:  # jalr v0
                                    a0hand = "forced0" if any(
                                        words[kk] == 0x00002021 for kk in (k + 1,)) else (
                                        "a0->a1 shuffle" if any(words[kk] == 0x00802821 for kk in range(i, k)) else "passthrough")
                                    found.append((i2va(i), MEMBERS[moff], a0hand, moff))
                                    break
                            break
    return found


def find_registrar(words):
    """lui rt,HI; addiu rt,rt,LO (= table base); sll a0,2; addu; lw; beq; sw."""
    n = len(words)
    out = []
    for i, w in enumerate(words):
        if w >> 26 == 0x0F and (w >> 16) & 31 == 2:
            base = (w & 0xFFFF) << 16
            if i + 1 < n and words[i + 1] >> 26 == 0x09 and (words[i + 1] >> 21) & 31 == 2 \
               and (words[i + 1] >> 16) & 31 == 2:
                tbase = base + sext(words[i + 1] & 0xFFFF)
                if i + 4 < n and words[i + 2] == 0x00042080 and words[i + 3] == 0x00822021 \
                   and words[i + 4] == 0x8C820000:
                    out.append((i2va(i), tbase))
    return out


def func_start(words, va):
    """walk back: prefer the previous jr ra row boundary (start = jr+2);
    fall back to the nearest addiu sp,sp,-imm prologue."""
    i = va2i(va)
    for j in range(i, max(0, i - 40), -1):
        if words[j] == 0x03E00008:  # jr ra
            return i2va(j + 2)
    for j in range(i, max(0, i - 40), -1):
        w = words[j]
        if w >> 26 == 0x09 and (w >> 21) & 31 == 29 and (w >> 16) & 31 == 29 \
           and sext(w & 0xFFFF) < 0:
            return i2va(j)
    return i2va(va2i(va))


def main():
    for mod, cfg in MODULES.items():
        words = load_words(mod)
        gp = cfg["gp"]
        print(f"=== {mod} (gp 0x{gp:08x}, P cell 0x{cfg['pcell']:08x}) ===")
        thunks = find_thunks(words, cfg["pcell"])
        thunk_by_moff = {}
        for va, member, hand, moff in thunks:
            fs = func_start(words, va)
            thunk_by_moff.setdefault(moff, []).append((va, fs, member, hand))
        for moff in sorted(thunk_by_moff):
            for va, fs, member, hand in thunk_by_moff[moff]:
                # census at the lui VA first (the jal target shape), then fs
                refs = refs_to(words, va, gp)
                if not refs["jal"] and fs != va:
                    refs = refs_to(words, fs, gp)
                callers = [(c, a0_at_call(words, va2i(c))) for c in refs["jal"]]
                print(f"  thunk {member:<18} @0x{va:08x} (start 0x{fs:08x}) "
                      f"[{hand}] callers={len(callers)}")
                for c, a0 in callers:
                    print(f"      0x{c:08x}  a0={a0}")
                for c in refs["word"]:
                    print(f"      word-ref @0x{c:08x}")
        # registrar: census the LUI position itself (leaf, no prologue)
        for rva, tbase in find_registrar(words):
            refs = refs_to(words, rva, gp)
            print(f"  slot-registrar @0x{rva:08x} (table base 0x{tbase:08x}) "
                  f"callers={len(refs['jal'])} words={len(refs['word'])}")
            for c in refs["jal"]:
                print(f"      0x{c:08x}  a0={a0_at_call(words, va2i(c))}")
        # slot-table range direct refs (table base .. +0x1C, count cells +0x20/+0x24)
        for rva, tbase in find_registrar(words):
            hit = {}
            for off in range(0, 0x28, 4):
                r = refs_to(words, tbase + off, gp)
                for ch in ("lui", "word", "gp"):
                    for c in r[ch]:
                        hit.setdefault(c, []).append((ch, off))
            print(f"  slot-table 0x{tbase:08x}..+0x27 direct refs: {len(hit)} site(s)")
            for c in sorted(hit):
                print(f"      0x{c:08x}  {hit[c]}")
        print()


def window(mod, lo, hi):
    words = load_words(mod)
    i0, i1 = va2i(lo), va2i(hi)
    for i in range(i0, i1):
        va = i2va(i)
        mark = ""
        print(f"  0x{va:08x}: {words[i]:08x}  {opname(words[i])}")


def bytes_at(mod, lo, hi):
    img = (REPO / "baselines" / f"{mod}.bin").read_bytes()
    off = lo - BASE + HDR
    chunk = img[off:off + (hi - lo)]
    for r in range(0, len(chunk), 16):
        row = chunk[r:r + 16]
        txt = "".join(chr(b) if 32 <= b < 127 else "." for b in row)
        print(f"  0x{lo + r:08x}: " + " ".join(f"{b:02x}" for b in row) + "  |" + txt + "|")


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 4 and sys.argv[1] == "window":
        window(sys.argv[2], int(sys.argv[3], 16), int(sys.argv[4], 16))
    elif len(sys.argv) >= 4 and sys.argv[1] == "bytes":
        bytes_at(sys.argv[2], int(sys.argv[3], 16), int(sys.argv[4], 16))
    else:
        main()
