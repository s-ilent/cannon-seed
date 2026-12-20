#!/usr/bin/env python3
"""R1 pass 123 census - the walk-lane cells the pass-122 note left open.

Extends the pass-122 sweep with a gp-relative channel (base-$gp loads and
stores, effective address = gp value + signed offset) and a register-honest
site classifier (the follower mem-op is searched within 4 instructions of
its lui, matching the base register, not just position +4).

Answers, per module (default g3_jp; the AB304/AB30C writer question runs
over all eight):
  - rec+0x42 (D_80165242) whole-image sites: channel + op + enclosing row;
  - D_800CFF14 / D_800CFF24 sites: channel + op + enclosing row;
  - D_800AB304 / D_800AB30C: lui-pair AND gp-relative channels, writer
    search across all eight modules (the permanent-zero proof);
  - D_800ABDCC: same channels + the 0x800292F0 store's window;
  - func_800279CC: jal/j caller list + head sanity.

Print-only report; writes nothing.
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from pass122_appliers import (  # noqa: E402
    BASE, HDR, load, sign16, scan_jal_j, scan_word_literals, scan_hi_lo,
)

MEMOPS = {0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x28, 0x29, 0x2A,
          0x2B, 0x2E, 0x31, 0x32, 0x39, 0x3A}
OPNAMES = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu",
           0x26: "lwl", 0x28: "sb", 0x29: "sh", 0x2A: "swl", 0x2B: "sw",
           0x2E: "swr", 0x31: "lwc2", 0x32: "lwc2b", 0x39: "swc2",
           0x3A: "swc2b"}

MODULES = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
           "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]


def gp_sites(payload):
    """All lui $gp / addiu-or-ori $gp setup sites -> [(site, gpval)]."""
    n = len(payload) // 4
    out = []
    for i in range(n):
        w = struct.unpack_from("<I", payload, i * 4)[0]
        if (w >> 26) != 0xF or ((w >> 16) & 0x1F) != 0x1C:
            continue  # lui, dest $gp
        hi = w & 0xFFFF
        for j in (i + 1, i + 2):
            if j >= n:
                break
            w2 = struct.unpack_from("<I", payload, j * 4)[0]
            op = w2 >> 26
            rs = (w2 >> 21) & 0x1F
            rt = (w2 >> 16) & 0x1F
            imm = w2 & 0xFFFF
            if rs == 0x1C and rt == 0x1C and op == 9:
                out.append((BASE + i * 4, ((hi << 16) + sign16(imm)) & 0xFFFFFFFF))
                break
            if rs == 0x1C and rt == 0x1C and op == 0xD:
                out.append((BASE + i * 4, ((hi << 16) | imm) & 0xFFFFFFFF))
                break
    return out


def gp_refs(payload, gpval):
    """Every load/store with base $gp -> [(site, op, effaddr)]."""
    n = len(payload) // 4
    out = []
    for i in range(n):
        w = struct.unpack_from("<I", payload, i * 4)[0]
        op = w >> 26
        if op not in MEMOPS:
            continue
        rs = (w >> 21) & 0x1F
        if rs != 0x1C:
            continue
        imm = sign16(w & 0xFFFF)
        out.append((BASE + i * 4, op, (gpval + imm) & 0xFFFFFFFF))
    return out


def classify(payload, sites_for):
    """For each site (lui form), find the follower mem-op within 4 instrs
    whose base register == the lui's rt; return [(site, opname, hitpos)]."""
    n = len(payload) // 4
    out = []
    for site, form in sites_for:
        i = (site - BASE) // 4
        wlui = struct.unpack_from("<I", payload, i * 4)[0]
        rt = (wlui >> 16) & 0x1F
        found = None
        for j in range(i + 1, min(i + 5, n)):
            w2 = struct.unpack_from("<I", payload, j * 4)[0]
            op = w2 >> 26
            if op in MEMOPS and ((w2 >> 21) & 0x1F) == rt:
                found = (site, OPNAMES.get(op, f"op{op:02X}"), j - i)
                break
        out.append(found if found else (site, "?", None))
    return out


def enclosing_map():
    """[(label, filename)] sorted, across every asm/<mod> row file."""
    import re
    out = []
    asm = REPO / "asm" / "g3_jp" / "nonmatchings"
    for f in sorted(asm.glob("*.s")):
        for m in re.findall(r"glabel func_([0-9A-F]+)", f.read_text()):
            out.append((int(m, 16), f.name))
    return sorted(out)


def where(site, emap):
    enc = None
    for lab, fname in emap:
        if lab <= site:
            enc = (lab, fname)
    return f"func_{enc[0]:08X} ({enc[1]})" if enc else "(data row)"


def kind_of(op):
    return "WRITE" if op in ("sb", "sh", "sw", "swl", "swr") else "read"


def cell_report(payload, jit, lit, hil, gpr, emap, name, addr):
    """All four channels for one cell, classified."""
    print(f"\n== {name} @ 0x{addr:08X}")
    rows = []
    for site, k in jit.get(addr, []):
        rows.append((site, f"{k} (call channel)"))
    for a in lit.get(addr, []):
        rows.append((a, "word-literal"))
    for site, op, hp in classify(payload, hil.get(addr, [])):
        rows.append((site, f"lui-pair {op} {kind_of(op)}"))
    for site, op, eff in gpr:
        if eff == addr:
            rows.append((site, f"gp-rel {OPNAMES.get(op, '?')} {kind_of(op)}"))
    rows.sort()
    print(f"   {len(rows)} ref(s)")
    for site, desc in rows:
        print(f"   0x{site:08X}  {desc}  in {where(site, emap)}")
    return rows


def disasm_window(payload, site, before=3, after=5):
    """Instruction words around site, tagged, for inline evidence."""
    i = (site - BASE) // 4
    n = len(payload) // 4
    out = []
    for j in range(max(0, i - before), min(n, i + after + 1)):
        w = struct.unpack_from("<I", payload, j * 4)[0]
        mark = ">>" if j == i else "  "
        op = w >> 26
        nm = OPNAMES.get(op, f"op{op:02X}")
        out.append(f"     {mark} 0x{BASE + j * 4:08X}: 0x{w:08X} ({nm})")
    return "\n".join(out)


def main():
    mod = sys.argv[1] if len(sys.argv) > 1 else "g3_jp"
    emap = enclosing_map()
    payload = load(mod)
    jit = scan_jal_j(payload)
    lit = scan_word_literals(payload)
    hil = scan_hi_lo(payload)
    gps = gp_sites(payload)
    print(f"########## {mod}: payload 0x{len(payload):X}, "
          f"image end 0x{BASE + len(payload):08X} ##########")
    for site, gv in gps:
        print(f"gp setup: site 0x{site:08X} -> gp 0x{gv:08X}")
    gpval = gps[0][1] if gps else None
    gpr = gp_refs(payload, gpval) if gpval else []

    # sanity
    def word(addr):
        return struct.unpack_from("<I", payload, addr - BASE)[0]
    checks = [("func_80027B04 head", 0x80027B04, 0x2408FFFF),
              ("func_800292E8 head", 0x800292E8, None),
              ("func_800279CC head", 0x800279CC, None)]
    for nm, a, e in checks:
        got = word(a)
        print(f"sanity {nm} @ 0x{a:08X}: 0x{got:08X}"
              + (f" OK" if e is not None and got == e else
                 " MISMATCH" if e is not None else ""))

    # --- the five opens ---
    cell_report(payload, jit, lit, hil, gpr, emap,
                "rec+0x42 (D_80165242) armed-effect word", 0x80165242)
    cell_report(payload, jit, lit, hil, gpr, emap,
                "D_800CFF14 walk word array", 0x800CFF14)
    cell_report(payload, jit, lit, hil, gpr, emap,
                "D_800CFF24 walk word array", 0x800CFF24)
    cell_report(payload, jit, lit, hil, gpr, emap,
                "D_800AB304 per-slot gain table", 0x800AB304)
    cell_report(payload, jit, lit, hil, gpr, emap,
                "D_800AB30C per-slot flag table", 0x800AB30C)
    cell_report(payload, jit, lit, hil, gpr, emap,
                "D_800ABDCC", 0x800ABDCC)

    # func_800279CC callers
    hits = jit.get(0x800279CC, [])
    print(f"\n== func_800279CC callers: {len(hits)}")
    for site, k in hits:
        print(f"   {k} site 0x{site:08X}  in {where(site, emap)}")

    # the D_800ABDCC store window (the sh at 0x800292F0)
    print(f"\n== window at 0x800292F0 (the known ABDCC store):")
    print(disasm_window(payload, 0x800292F0))


if __name__ == "__main__":
    main()
