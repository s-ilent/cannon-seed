#!/usr/bin/env python3
"""walk_liveness_scan.py - the pass-108 launcher-walk liveness scan.

Five reference channels per module baseline against the walk span
(every instruction VA inside [entry, epilogue-delay] is a target):
  jal/j  - encoded jump/call words
  branch - I-type branch targets (beq/bne/blez/bgtz + REGIMM arm)
  word   - raw data words (pointer/jump-table entries)
  lui    - lui+lo compositions (addiu pointer formation + load/store)
  gp     - $gp-based load/store/addiu absoluted through the module gp

Each hit is classified LIVE INBOUND (referencing VA outside the span =
the walk is referenced by live code) or INTERNAL (referencing VA inside
the span = the walk's own plumbing). The liveness verdict is the count
of LIVE INBOUND edges.
"""
import re
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BASE = 0x80020000
HDR = 0x800
LOADSTORE = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu",
             0x28: "sb", 0x29: "sh", 0x2B: "sw"}
BRANCH_OPS = {0x01, 0x04, 0x05, 0x06, 0x07}

MODULES = {
    "g3_jp": dict(gp=0x800AB26C, span=(0x8002370C, 0x80023D74),
                  row="asm/g3_jp/nonmatchings/func_80022AFC.s"),
    "g3_eu": dict(gp=0x800ABAB0, span=(0x8002376C, 0x80023DD4),
                  row="asm/g3_eu/nonmatchings/func_80022B5C.s"),
    "g3org_jp": dict(gp=0x800B7FB4, span=(0x800240E8, 0x80024750),
                     row="asm/g3org_jp/nonmatchings/func_80023100.s"),
    "g3org_eu": dict(gp=0x800B87BC, span=(0x80024100, 0x80024768),
                     row="asm/g3org_eu/nonmatchings/func_80022E2C.s"),
}

GLB = re.compile(r"^\s*(?:g|a)label\s+(\S+)")
INS = re.compile(r"/\*\s*[0-9A-Fa-f]{3,4}\s+([0-9A-Fa-f]{8})\s+")


def labels_in_span(row_path, span):
    lo, hi = span
    out = {}
    for line in row_path.read_text(errors="replace").splitlines():
        m = GLB.match(line)
        if m:
            name = m.group(1)
            mm = re.search(r"(?:func|D)_([0-9A-Fa-f]{8})", name)
            if mm:
                a = int(mm.group(1), 16)
                if lo <= a <= hi:
                    out[a] = name
    return out


def scan(target, cfg):
    img = (REPO / "baselines" / f"{target}.bin").read_bytes()
    n = (len(img) - HDR) // 4
    words = struct.unpack_from(f"<{n}I", img, HDR)
    gp, (lo, hi) = cfg["gp"], cfg["span"]
    span = set(range(lo, hi + 1, 4))
    labels = labels_in_span(REPO / cfg["row"], cfg["span"])
    hits = []  # (channel, ref_va, target_va)
    for i, w in enumerate(words):
        va = BASE + i * 4
        op = w >> 26
        # jal / j channel
        if op in (0x02, 0x03):
            t = 0x80000000 | ((w & 0x3FFFFFF) << 2)
            if t in span:
                hits.append(("jal/j", va, t))
        # branch-target channel
        if op in BRANCH_OPS:
            t = (va + 4 + (struct.unpack("<h", struct.pack("<H", w & 0xFFFF))[0] << 2)) & 0xFFFFFFFF
            if t in span:
                hits.append(("branch", va, t))
        # raw word channel
        if lo <= w <= hi and (w & 3) == 0:
            hits.append(("word", va, w))
        # lui + lo composition channel
        if op == 0x0F:
            rt = (w >> 16) & 31
            base = (w & 0xFFFF) << 16
            for j in range(i + 1, min(i + 7, n)):
                w2 = words[j]
                op2 = w2 >> 26
                if op2 == 0x0F:
                    break
                if ((w2 >> 21) & 31) != rt:
                    continue
                if op2 == 0x09 or op2 in LOADSTORE:
                    a = (base + struct.unpack("<h", struct.pack("<H", w2 & 0xFFFF))[0]) & 0xFFFFFFFF
                    if a in span:
                        hits.append(("lui", va, a))
                    break
        # gp channel
        if op in LOADSTORE and ((w >> 21) & 31) == 28:
            a = (gp + struct.unpack("<h", struct.pack("<H", w & 0xFFFF))[0]) & 0xFFFFFFFF
            if a in span:
                hits.append(("gp", va, a))
        elif op == 0x09 and ((w >> 21) & 31) == 28:
            a = (gp + struct.unpack("<h", struct.pack("<H", w & 0xFFFF))[0]) & 0xFFFFFFFF
            if a in span:
                hits.append(("gp", va, a))
    live = [h for h in hits if h[1] < lo or h[1] > hi]
    internal = [h for h in hits if lo <= h[1] <= hi]
    print(f"== {target}: walk span {lo:#x}..{hi:#x}, gp {gp:#x} ==")
    print(f"   labels parsed in span: {len(labels)}")
    live_inbound = [h for h in live if h[2] >= lo]  # exclude word-channel below-span noise
    print(f"   LIVE INBOUND edges: {len(live_inbound)}")
    for ch, ref, tgt in live_inbound:
        print(f"     {ch:7s} {ref:#010x} -> {tgt:#010x} ({labels.get(tgt, 'mid-span/entry')})")
    # word-channel refs strictly below the span: raw words can't target code
    # mid-span unless they are pointers; report any inside-span word hits too
    word_hits = [h for h in hits if h[0] == "word"]
    print(f"   word-channel hits (all): {len(word_hits)}")
    for ch, ref, tgt in word_hits[:8]:
        where = "INTERNAL" if lo <= ref <= hi else "OUTSIDE"
        print(f"     word {ref:#010x} = {tgt:#010x} ({where} ref)")
    print(f"   internal edges: {len(internal)} (channels: "
          f"{sorted(set(h[0] for h in internal))})")
    return len(live_inbound)


def main():
    total = {}
    for target, cfg in MODULES.items():
        total[target] = scan(target, cfg)
    print("\n== VERDICT ==")
    for target, n in total.items():
        verdict = "LIVE" if n else "DEAD (unreferenced)"
        print(f"   {target:10s} live-inbound edges {n}: walk {verdict}")


if __name__ == "__main__":
    main()
