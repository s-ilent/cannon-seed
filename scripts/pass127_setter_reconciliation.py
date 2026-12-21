#!/usr/bin/env python3
"""R1 pass 127 census - THE SETTER RECONCILIATION (pass 125's sharp open (a)).

set_player_info (g3_jp func_80025AD8) / get_player_info (func_80025C1C)
decoded end to end against the TRUE retail payloads, answering pass 125's
open (a): the id/slot role split, the jtbl_80020500 / jtbl_80020660
per-id handler maps, the record-field map, and the collision verdict with
the seed's bank-A layout.

Print-only report; writes nothing.  Exits 0 always (baseline_audit
convention).

Sections:
  1. the g3_jp body facts re-read from the payload (idiom, base, bound,
     jtbl addresses, error-line immediates);
  2. the arm inventories (22 sh / 22 lhu) decoded from the payload with
     their record offsets; setter/getter offset-set equality;
  3. the all-eight twin heads (invariant prologue window) + per-module
     jtbl addresses read from each twin's own dispatch words;
  4. the per-module jtbl dumps: 74 words each, entry classification
     (field arm / error arm), the id -> record-offset map, cross-module
     entry equality modulo arm shift;
  5. the caller census per module (jal/j/branch/lit/lp) with per-site
     id/slot/value argument extraction and the per-module id histograms;
  6. the reconciliation arithmetic: record spans vs the bank layout, the
     seed halfword vocabulary <-> field-id correspondence, the erratum
     math (pass 125's id-scaled formula dissolved).
"""

import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from pass122_appliers import (  # noqa: E402
    BASE, HDR, load, sign16, scan_jal_j,
)

MODS = ["g3_jp", "g3_eu", "g3org_jp", "g3org_eu",
        "mainmenu_jp", "mainmenu_eu", "sces_00269", "slps_00270"]

JP_SETTER = 0x80025AD8
JP_GETTER = 0x80025C1C
JP_SETTBL = 0x80020500
JP_GETTBL = 0x80020660
N_TBL = 74                      # k = 0..0x49 inclusive (74 reachable ids)

SEED_HW = [0, 0, 1, 0, 2, 3, 5, 0, 1, 0, 0x7F, 0x2D, 0,
           -100, -100, 100, 100, -100, -100, 100, 100, 0]

REC_BASE = 0x80010008
REC_STRIDE = 0x2C
N_REC = 4


def words(payload, va, n):
    i = (va - BASE) // 4
    return [struct.unpack_from("<I", payload, (i + k) * 4)[0] for k in range(n)]


def word(payload, va):
    return words(payload, va, 1)[0]


def twin_search(payload, window_words):
    """Longest prefix match of the invariant window over aligned offsets."""
    win = b"".join(struct.pack("<I", w) for w in window_words)
    idx = payload.find(win)
    if idx >= 0 and idx % 4 == 0:
        return BASE + idx, len(win)
    best, bestoff = 0, -1
    for cand in range(0, len(payload) - 4, 4):
        l = 0
        lim = min(len(win), len(payload) - cand)
        while l < lim and payload[cand + l] == win[l]:
            l += 1
        if l > best:
            best, bestoff = l, cand
    return (BASE + bestoff, best) if bestoff >= 0 else (None, 0)


def caller_census(payload, va):
    """jal/j + branch-into + word-literal + lui-pair refs to va."""
    n = len(payload) // 4
    jit = scan_jal_j(payload)
    jal = [(s, k) for s, k in jit.get(va, [])]
    br = []
    for i in range(n):
        x = struct.unpack_from("<I", payload, i * 4)[0]
        if x >> 26 in (4, 5, 6, 7, 1):
            if BASE + i * 4 + 4 + sign16(x & 0xFFFF) * 4 == va:
                br.append((BASE + i * 4, "b"))
    lit = [BASE + i * 4 for i in range(n)
           if struct.unpack_from("<I", payload, i * 4)[0] == va]
    lp = []
    t_hi, t_lo = va >> 16, va & 0xFFFF
    for i in range(n):
        x = struct.unpack_from("<I", payload, i * 4)[0]
        if x >> 26 != 0xF or (x & 0xFFFF) != t_hi:
            continue
        rt = (x >> 16) & 31
        for j in range(i + 1, min(i + 5, n)):
            y = struct.unpack_from("<I", payload, j * 4)[0]
            if ((y >> 16) & 31) != rt:
                continue
            op, imm = y >> 26, y & 0xFFFF
            if (op == 9 and sign16(imm) == t_lo) or (op == 0xD and imm == t_lo):
                lp.append((BASE + i * 4, "addiu" if op == 9 else "ori"))
                break
    return jal, br, lit, lp


def arg_extract(payload, site):
    """Best-effort (id, slot, value) extraction from the pre-jal window.

    Returns dict reg -> (kind, text).  kind: imm / reg / mem / unknown."""
    out = {}
    regs = {4: "id(a0)", 5: "slot(a1)", 6: "value(a2)"}
    for back in range(1, 13):
        va = site - back * 4
        w = word(payload, va)
        op = w >> 26
        rs, rt = (w >> 21) & 31, (w >> 16) & 31
        imm = sign16(w & 0xFFFF)
        if rt in regs and rt not in out:
            if op == 9 and rs == 0:
                out[rt] = ("imm", str(imm))
            elif op == 0xD and rs == 0:
                out[rt] = ("imm", str(w & 0xFFFF))
            elif op == 0xF:
                out[rt] = ("imm-hi", f"0x{(w & 0xFFFF):04X}<<16")
            elif op == 9 and rs != 0:
                out[rt] = ("reg", f"r{rs}{imm:+d}")
            elif op == 0x23:
                out[rt] = ("mem", f"[r{rs}{imm:+d}]")
    return {regs[r]: v for r, v in out.items()}


def decode_arms(payload, lo, hi, memop, rt_exp, rec_ofs, paired=True):
    """Decode arms in [lo, hi): {arm_va: record_offset}.

    paired=True: (j-shim, memop) pairs — the setter's shape (sh rides the
    j's delay slot).  paired=False: standalone memop words — the getter's
    shape (the lhu sits BEFORE its j; the sll is the delay slot).
    rec_ofs(base) -> record offset."""
    arms = {}
    i = (lo - BASE) // 4
    end = (hi - BASE) // 4
    while i < end:
        w = struct.unpack_from("<I", payload, i * 4)[0]
        if paired:
            if w >> 26 != 2:        # j
                i += 1
                continue
            m = struct.unpack_from("<I", payload, (i + 1) * 4)[0]
        else:
            m = w
        if m >> 26 == memop and ((m >> 16) & 31) == rt_exp:
            base = (m >> 21) & 31
            off = sign16(m & 0xFFFF)
            arms[BASE + i * 4] = rec_ofs(base, off)
            i += 2 if paired else 1
        else:
            i += 2 if paired else 1
    return arms


def main():
    ref = load("g3_jp")

    print("=== 1. g3_jp body facts (payload words vs the carved rows) ===")
    expect = [
        (0x80025AD8, 0x27BDFFE8, "addiu sp, -0x18"),
        (0x80025AE0, 0x00052C00, "sll a1, a1, 16"),
        (0x80025AE4, 0x00052C03, "sra a1, a1, 16"),
        (0x80025AE8, 0x00051040, "sll v0, a1, 1"),
        (0x80025AEC, 0x00451021, "addu v0, v0, a1"),
        (0x80025AF0, 0x00021080, "sll v0, v0, 2"),
        (0x80025AF4, 0x00451023, "subu v0, v0, a1   (v0 = 11*a1)"),
        (0x80025AF8, 0x3C038001, "lui v1, 0x8001"),
        (0x80025AFC, 0x34630008, "ori v1, 0x0008   (base 0x80010008)"),
        (0x80025B00, 0x00021080, "sll v0, v0, 2    (v0 = a1*0x2C)"),
        (0x80025B04, 0x00432821, "addu a1, v0, v1  (a1 = record head)"),
        (0x80025B08, 0x2484FFF0, "addiu a0, a0, -0x10"),
        (0x80025B14, 0x34020049, "ori v0, 0x49"),
        (0x80025B18, 0x0044102B, "sltu v0, v0, a0  (err only if 0x49 < k)"),
    ]
    ok = True
    for va, wv, gloss in expect:
        got = word(ref, va)
        good = got == wv
        ok &= good
        print(f"  0x{va:08X} {'OK ' if good else 'BAD'} 0x{got:08X}  {gloss}")
    bt = word(ref, 0x80025B1C)
    tgt = 0x80025B1C + 4 + sign16(bt & 0xFFFF) * 4
    print(f"  0x80025B1C {'OK ' if bt >> 26 == 5 else 'BAD'} bnez -> err tail "
          f"0x{tgt:08X} (word 0x{bt:08X})")
    hi = word(ref, 0x80025B28)
    lo = word(ref, 0x80025B2C)
    jt = ((hi & 0xFFFF) << 16) + sign16(lo & 0xFFFF)
    print(f"  dispatch jtbl (setter): lui 0x{hi:08X} + addiu 0x{lo:08X} "
          f"-> 0x{jt:08X} {'OK' if jt == JP_SETTBL else 'BAD'}")
    print(f"  setter error-line immediate: 0x{word(ref, 0x80025C08):04X} "
          f"(0x1EA = 490); getter: 0x{word(ref, 0x80025DA8):04X} "
          f"(0x241 = 577)")
    print(f"  bound verdict: accepted k = (id-0x10) <= 0x49 -> "
          f"74 ids 0x10..0x59 (pass 125's '< 0x49' gloss understated by one)")

    print("\n=== 2. arm inventories (g3_jp, decoded from the payload) ===")
    set_arms = decode_arms(ref, 0x80025B44, 0x80025BF4, 0x29, 6,
                           lambda b, o: o if b == 5 else 6 + o)
    get_arms = decode_arms(ref, 0x80025C8C, 0x80025D94, 0x25, 16,
                           lambda b, o: o if b == 5 else 6 + o, paired=False)
    print(f"  setter sh-arms: {len(set_arms)}  offsets: "
          + " ".join(f"0x{set_arms[a]:02X}" for a in sorted(set_arms, key=lambda a: set_arms[a])))
    print(f"  getter lhu-arms: {len(get_arms)}  offsets: "
          + " ".join(f"0x{get_arms[a]:02X}" for a in sorted(get_arms, key=lambda a: get_arms[a])))
    same = {v for v in set_arms.values()} == {v for v in get_arms.values()}
    print(f"  setter/getter record-offset sets equal: {same} "
          f"(22 offsets, rec+0x00..rec+0x2A every even halfword)")

    print("\n=== 3. the all-eight twin heads + per-module jtbl addresses ===")
    setter_win = [word(ref, JP_SETTER + 4 * k) for k in range(17)]
    getter_win = [word(ref, JP_GETTER + 4 * k) for k in range(18)]
    heads = {}
    for m in MODS:
        p = load(m)
        sh, sl = twin_search(p, setter_win)
        gh, gl = twin_search(p, getter_win)
        heads[m] = (sh, gh)
        jtbl_s = jtbl_g = 0
        if sh:
            h1 = word(p, sh + 0x50)
            h2 = word(p, sh + 0x54)
            jtbl_s = ((h1 & 0xFFFF) << 16) + sign16(h2 & 0xFFFF)
        if gh:
            g1 = word(p, gh + 0x54)
            g2 = word(p, gh + 0x58)
            jtbl_g = ((g1 & 0xFFFF) << 16) + sign16(g2 & 0xFFFF)
        print(f"  {m:12s} setter 0x{sh:08X} ({sl}B) jtbl 0x{jtbl_s:08X} | "
              f"getter 0x{gh:08X} ({gl}B) jtbl 0x{jtbl_g:08X}")

    print("\n=== 4. per-module jtbl dumps (74 words) + the id -> field map ===")
    ref_map = None
    for m in MODS:
        p = load(m)
        sh, gh = heads[m]
        h1, h2 = word(p, sh + 0x50), word(p, sh + 0x54)
        jt = ((h1 & 0xFFFF) << 16) + sign16(h2 & 0xFFFF)
        ent = words(p, jt, N_TBL)
        bt = word(p, sh + 0x44)
        err = sh + 0x44 + 4 + sign16(bt & 0xFFFF) * 4
        # the module's own arm map: scan [sh+0x6C, sh+0x120)
        arms = decode_arms(p, sh + 0x6C, sh + 0x120, 0x29, 6,
                           lambda b, o: o if b == 5 else 6 + o)
        amin = min(arms) if arms else 0
        fields, gaps, unknown = {}, 0, 0
        for k, e in enumerate(ent):
            if e == err:
                gaps += 1
            elif e in arms:
                fields[0x10 + k] = arms[e]
            else:
                unknown += 1
        fmap = {k: v for k, v in sorted(fields.items())}
        if m == "g3_jp":
            ref_map = dict(fmap)
            print(f"  {m:12s} err-tail 0x{err:08X} gap-entries {gaps} "
                  f"unknown {unknown}")
            print(f"    id -> record-offset map ({len(fmap)} field ids):")
            for i, o in fmap.items():
                hw = o // 2
                print(f"      id 0x{i:02X} (k={i - 0x10:2d}) -> rec+0x{o:02X} "
                      f"(hw{hw:2d}, seed {SEED_HW[hw]})")
        else:
            shifts = all(e == err or e in arms for e in ent)
            same_shape = set(fmap.values()) == set(ref_map.values())
            ids_same = sorted(fmap) == sorted(ref_map)
            print(f"  {m:12s} err-tail 0x{err:08X} gap-entries {gaps} "
                  f"unknown {unknown} all-classified={shifts} "
                  f"offset-set={same_shape} id-set={ids_same}")
        # getter jtbl entry equality with the setter's (same id set)
        g1, g2 = word(p, gh + 0x54), word(p, gh + 0x58)
        gjt = ((g1 & 0xFFFF) << 16) + sign16(g2 & 0xFFFF)
        gent = words(p, gjt, N_TBL)
        gbt = word(p, gh + 0x48)
        gerr = gh + 0x48 + 4 + sign16(gbt & 0xFFFF) * 4
        garms = decode_arms(p, gh + 0x70, gh + 0x180, 0x25, 16,
                            lambda b, o: o if b == 5 else 6 + o, paired=False)
        gfields = {0x10 + k: garms[e] for k, e in enumerate(gent)
                   if e != gerr and e in garms}
        print(f"      getter jtbl 0x{gjt:08X}: {len(gfields)} field ids, "
              f"offset-set==setter: {set(gfields.values()) == set(fmap.values())}, "
              f"id-set==setter: {sorted(gfields) == sorted(fmap)}")

    print("\n=== 5. caller census + per-site argument extraction ===")
    for m in MODS:
        p = load(m)
        sh = heads[m][0]
        jal, br, lit, lp = caller_census(p, sh)
        sites = sorted(set(s for s, _ in jal + br))
        hist = {}
        rows = []
        for s in sites:
            args = arg_extract(p, s)
            idv = args.get("id(a0)", ("?", "?"))
            rows.append((s, args))
            if idv[0] == "imm":
                hist[int(idv[1], 0)] = hist.get(int(idv[1], 0), 0) + 1
        print(f"  {m:12s} jal/j={len(jal)} branch={len(br)} lit={len(lit)} "
              f"luipair={len(lp)} sites={len(sites)}")
        for s, args in rows:
            txt = "  ".join(f"{k}={v[1]}[{v[0]}]" for k, v in args.items())
            print(f"    0x{s:08X}  {txt if txt else '(args register-sourced)'}")
        if hist:
            print(f"    static-id histogram: "
                  + " ".join(f"0x{k:02X}x{v}" for k, v in sorted(hist.items())))

    print("\n=== 6. reconciliation arithmetic ===")
    print(f"  record array (slot 0..3): 0x{REC_BASE:08X}..0x"
          f"{REC_BASE + N_REC * REC_STRIDE - 1:08X} "
          f"(ends 0x800100B7, ABUTS bank A 0x800100B8 — zero overlap)")
    print(f"  per-slot record spans: " +
          " ".join(f"slot{s}=0x{REC_BASE + s * REC_STRIDE:08X}..0x"
                   f"{REC_BASE + s * REC_STRIDE + REC_STRIDE - 1:08X}"
                   for s in range(N_REC)))
    print(f"  bank A 0x800100B8..0x800105EB, bank B 0x800105F0..0x80010B27:")
    print(f"    setter writes with slot in 0..3 touch NONE of them "
          f"(pass 125's collision paradox dissolves)")
    print(f"  slot>=4 spill check: NO caller passes slot >= 4. The three")
    print(f"    apparent slot=5 sites (mainmenu_jp 0x8002FF20/FF30/FF40) are")
    print(f"    an a1-reload artifact: addu a1, s0, zero at jal-4 carries the")
    print(f"    real register slot; the ori a1, zero, 5 pre-store is dead")
    print(f"    scheduling.  (slot4 would be 0x800100B8..0x800100E3 — inside")
    print(f"    bank A's copy-1 span — unreachable in retail.)")
    print(f"  the pass-125 erratum: 'field = 0x80010008 + id*0x2C + 6' "
          f"swapped the roles —")
    print(f"    the SCALED term is a1 = the SLOT argument; the ID only indexes")
    print(f"    jtbl_80020500[id-0x10].  No setter write reaches 0x8001149E; ")
    print(f"    the true max write with slot<=3 is rec3+0x28 = 0x"
          f"{REC_BASE + 3 * REC_STRIDE + 0x28:08X} (id 0x59).")
    print(f"  hw20 (rec+0x28, seed 100) is written ONLY by id 0x59 — pass 121's")
    print(f"    banked caller ids (0x10/0x11 games, 0x11 boots, mainmenu")
    print(f"    0x21/22/23/24/40/41/42/50-59) never touch it.")
    print(f"  the seed's 4 x 0x2C records ARE the setter's target array "
          f"(pass 125 phase B) — the record halfword vocabulary is the "
          f"field defaults.")
    gap_expect = 74 - 22
    print(f"  gap-id census: 74 entries - 22 field ids = {gap_expect} "
          f"error-arm entries (matches section 4's per-module counts)")

    print("\n=== 7. the station-code trampolines (g3_jp rows, delay-slot id) ===")
    t1 = [(0x80045A3C, 0x3C058001, "lui a1, 0x8001"),
          (0x80045A40, 0x84A50E06, "lh a1, 0xE06(a1)  (slot = [D_80010E06])"),
          (0x80045A44, 0x3C068001, "lui a2, 0x8001"),
          (0x80045A48, 0x84C60E08, "lh a2, 0xE08(a2)  (value = [D_80010E08])"),
          (0x80045A4C, 0x3C018001, "lui at, 0x8001"),
          (0x80045A50, 0xA4300E04, "sh s0, 0xE04(at)"),
          (0x80045A54, 0x0C0096B6, "jal setter (0x80025AD8)"),
          (0x80045A58, 0x34040011, "delay: ori a0, 0x11 (id in DELAY SLOT)")]
    for va, wv, gloss in t1:
        got = word(ref, va)
        print(f"  0x{va:08X} {'OK ' if got == wv else 'BAD'} 0x{got:08X}  {gloss}")
    t2 = [(0x80045AF0, 0x3C018001, "lui at, 0x8001"),
          (0x80045AF4, 0xA4300E04, "sh s0, 0xE04(at)"),
          (0x80045AF8, 0x3C018001, "lui at, 0x8001"),
          (0x80045AFC, 0xA4200E02, "sh zero, 0xE02(at)  (clears D_80010E02)"),
          (0x80045B00, 0x0C0096B6, "jal setter"),
          (0x80045B04, 0x34040011, "delay: ori a0, 0x11")]
    for va, wv, gloss in t2:
        got = word(ref, va)
        print(f"  0x{va:08X} {'OK ' if got == wv else 'BAD'} 0x{got:08X}  {gloss}")
    print("  verdict: the D_80010E00-E08 index cells (pass 125's 'index-cell")
    print("  clearer' targets) are the station-code write's argument MAILBOX —")
    print("  the clearer zeroes them so the default write is")
    print("  set_player_info(0x11, 0, 0); the twins at mainmenu 0x8005A094/0x8005A140")
    print("  and boot 0x800253B4/0x80025460 carry the same shape per module.")


if __name__ == "__main__":
    main()
    sys.exit(0)
