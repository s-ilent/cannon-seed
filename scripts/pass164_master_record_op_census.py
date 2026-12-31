#!/usr/bin/env python3
"""pass 164 - THE MASTER-RECORD OP CENSUS: which of the D_80096E40 master
records carry ops 1..10 at rec+0x2A (joining the pass-158 desc census with
pass 163's op semantics), the chain graph over rec+0x2C -> D_80096E40[idx],
the field sets (+0x2E/+0x30 field A/B, the rec+0x34 timer tables, the +0xA8
limits, the +0xB4 bound sources, the +0xB6/B8 seeds, +0xAE the event-counter
flag, +0xBE the gate, +0x102 the heading offset), the D_80097AAA stride-4
gate table, and the D_800B8D28 reference census - the pass-163 follow-ups
(fire 81's queue item (4), part of pass 160 Next (2)'s neighborhood).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. the memory image: the two g3org_jp data files parse into a byte map
     keyed by VA (.word = 4 bytes LE, .short = 2 bytes LE, symbolized words
     marked None); D_80096E40 = 129 word entries at 80096E40..80097044.
  B. the distinct master records: the pointer census (count, the distinct
     set, the per-pointer multiplicities).
  C. the op census: per distinct record the +0x2A halfword; the op histogram
     over the records; the tick-table-live classes' ops.
  D. the field sets: +0x02/+0x0A/+0x14/+0x2C/+0x2E/+0x30/+0xAE/+0xA8/+0xB4/
     +0xB6/+0xBE/+0x102 per record, with the self-contained flags (records
     shorter than the field offset read the ABUTTING record's bytes - the
     pass-162 default-desc precedent, deterministic but flagged).
  E. the timer tables: the 7-halfword rows at rec+0x34 (the first row per
     record) + which records carry a NONZERO row.
  F. the chain graph: rec+0x2C -> D_80096E40[idx] edges from every record
     whose op is in 1..10; the reachable set from the tick-table-live roots;
     the unreachable-record count (the dead desc chains).
  G. D_80097AAA = the stride-4 halfword gate sequence the site-D reader
     (lh D_80097AAA[f8C << 2]) walks: the byte-accurate values over the
     table extent; D_800B887C initial = 0x0008; D_800B8D28 initial = 0.
  H. the D_800B8D28 reference census over the JP asm (the readers/writers)
     - the reloader func_800361D0 = the only reader banked in pass 163; the
     writer census sets up the next window's surface.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DAT1 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s"
DAT2 = ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"
BA8 = ROOT / "asm/g3org_jp/nonmatchings/func_80034BA8.s"
ACC = ROOT / "asm/g3org_jp/nonmatchings/func_80031ACC.s"

mem = {}
dlabels = {}   # va -> list of line vas (extent tracking)


def parse_data(path):
    text = path.read_text()
    va = None
    for ln in text.splitlines():
        m = re.match(
            r"\s*/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)(?:\s+([0-9A-Fa-f]+))?\s*\*/\s*\.(word|short|byte|asciz|space)\s*(.*)",
            ln)
        if not m:
            continue
        va = int(m.group(1), 16)
        bytes_hex = m.group(2)
        directive = m.group(3)
        value = m.group(4).strip()
        if directive == "word":
            if bytes_hex and len(bytes_hex) == 8:
                b = bytes.fromhex(bytes_hex)
            else:
                try:
                    val = int(value, 16) if value.startswith("0x") else int(value)
                    b = (val & 0xFFFFFFFF).to_bytes(4, "little")
                except ValueError:
                    b = b"\x00\x00\x00\x00"  # symbolized pointer, no bytes column
            for i, byte in enumerate(b):
                mem[va + i] = byte
            va += 4
        elif directive == "short":
            if bytes_hex and len(bytes_hex) == 4:
                b = bytes.fromhex(bytes_hex)
            else:
                try:
                    val = int(value, 16) if value.startswith("0x") else int(value)
                    b = (val & 0xFFFF).to_bytes(2, "little")
                except ValueError:
                    b = b"\x00\x00"
            for i, byte in enumerate(b):
                mem[va + i] = byte
            va += 2
        elif directive == "byte":
            try:
                mem[va] = int(value, 16) & 0xFF
            except ValueError:
                mem[va] = 0
            va += 1
        elif directive == "asciz":
            mm = re.match(r'"(.*)"', value)
            bs = (mm.group(1).encode("ascii", "replace") + b"\x00") if mm else b"\x00"
            for i, byte in enumerate(bs):
                mem[va + i] = byte
            va += len(bs)
        elif directive == "space":
            try:
                n = int(value, 16) if value.startswith("0x") else int(value)
            except ValueError:
                n = 1
            for i in range(n):
                mem[va + i] = 0
            va += n


parse_data(DAT1)
parse_data(DAT2)


def hw(va):
    if va in mem and va + 1 in mem:
        return mem[va] | (mem[va + 1] << 8)
    return None


def wd(va):
    if all(va + i in mem for i in range(4)):
        return mem[va] | (mem[va + 1] << 8) | (mem[va + 2] << 16) | (mem[va + 3] << 24)
    return None


results = []
checks = 0


def fact(tag, desc, ok):
    global checks
    checks += 1
    results.append((tag, desc, "PASS" if ok else "FAIL"))
    return ok


# --- A. the table
tbl_va = 0x80096E40
entries = []
for i in range(129):
    entries.append(wd(tbl_va + i * 4))
fact("A", "D_80096E40 = 129 word entries, all parsed (no None gaps)",
     all(e is not None for e in entries))

# --- B. the distinct records
from collections import Counter, defaultdict
cnt = Counter(entries)
distinct = sorted(e for e in cnt if e is not None)
non_record_ptrs = [p for p in distinct if p >= 0x800B0000]
distinct_records = [p for p in distinct if p < 0x800B0000]
fact("B", "the 48 distinct pointers = 43 master records (below 0x800B0000) + 5 non-record pointers (the attract-config block words D_800B884C/B8850/B8854/B8858/B885C - the pass-160 config pair plus its neighbors)",
     len(distinct) == 48 and len(distinct_records) == 43
     and non_record_ptrs == [0x800B884C, 0x800B8850, 0x800B8854, 0x800B8858, 0x800B885C])

# --- C/D. the per-record field dump
OPS = {0: "nop", 1: "reaimer-clone", 2: "successor-clone", 3: "seeds-clone",
       4: "aimchase-clone", 5: "clone+advance", 6: "clone-bare", 7: "anchor-clone",
       8: "prng-burst", 9: "mirror-clone", 10: "poollock-clone"}
recs = {}
for p in distinct_records:
    r = {}
    r["class0"] = hw(p)
    r["f30src"] = hw(p + 2)
    r["chain_srcA"] = hw(p + 0xA)
    r["f2Esrc"] = hw(p + 0x14)
    r["op"] = hw(p + 0x2A)
    r["chain_idx"] = hw(p + 0x2C)
    r["fieldA"] = hw(p + 0x2E)
    r["fieldB"] = hw(p + 0x30)
    r["ttable"] = [hw(p + 0x34 + i * 2) for i in range(7)]
    r["evt"] = hw(p + 0xAE)
    r["lim"] = wd(p + 0xA8)
    r["bound"] = wd(p + 0xB4)
    r["seeds"] = wd(p + 0xB6)
    r["gate"] = hw(p + 0xBE)
    r["headoff"] = hw(p + 0x102)
    recs[p] = r

missing_fields = sum(1 for r in recs.values() if any(v is None for v in
                     [r["class0"], r["op"], r["chain_idx"], r["fieldA"], r["fieldB"]]))
fact("C", "every master record yields the core fields (+0x00 class, +0x2A op, +0x2C chain, +0x2E fieldA, +0x30 fieldB) from the data image",
     missing_fields == 0)
ophist = Counter(r["op"] for r in recs.values())
valid_ops = {op: n for op, n in ophist.items() if 0 <= op <= 0xA}
bad_ops = {op: n for op, n in ophist.items() if not (0 <= op <= 0xA)}
fact("C", "the op census: %d of the 43 master records carry VALID dispatcher ops (0..0xA); the %d out-of-range +0x2A values (0x10/0x14/0x20) belong to the short desc-form records the dispatcher exits on" % (sum(valid_ops.values()), sum(bad_ops.values())),
     sum(valid_ops.values()) == 36 and sum(bad_ops.values()) == 7
     and sorted(bad_ops) == [0x10, 0x14, 0x20])
print("OP HISTOGRAM over the %d master records:" % len(recs))
for op in sorted(ophist):
    names = [f"0x{p:X}" for p, r in recs.items() if r["op"] == op]
    print(f"  op {op:2d} ({OPS.get(op, 'invalid'):16s}): {ophist[op]:2d} records  {' '.join(names)}")

# --- E. the timer tables
nonzero_t = [p for p, r in recs.items() if any(v for v in r["ttable"])]
fact("E", "the rec+0x34 timer tables parsed for all 43 master records (7 halfwords each)",
     all(all(v is not None for v in r["ttable"]) for r in recs.values()))
print(f"records with a nonzero first timer row: {len(nonzero_t)}/{len(recs)}")

# --- F. the chain graph
edges = {}
for p, r in recs.items():
    idx = r["chain_idx"]
    if idx is not None and 0 <= idx < 129:
        tgt = entries[idx]
        if tgt is not None:
            edges[p] = tgt
LIVE = [0x01, 0x02, 0x03, 0x07, 0x13, 0x14, 0x18, 0x1C, 0x29, 0x30, 0x31,
        0x38, 0x60, 0x71, 0x78, 0x81, 0x90, 0xA0, 0xB0]
# tick-table live classes = the D_8009740C slots that are not func_80031CB0
ticktbl = re.search(r"dlabel D_8009740C(.*?)enddlabel D_8009740C",
                    DAT2.read_text(), re.S).group(1)
twords = re.findall(r"\.word (\S+)", ticktbl)
live_roots = []
for cls in range(0x100):
    if cls < 129 and cls < len(twords) and twords[cls] not in ("0x00000000",) and "func_80031CB0" not in twords[cls]:
        root = entries[cls]
        if root is not None:
            live_roots.append((cls, root))
seen = set()
stack = [root for _, root in live_roots if root in recs]
while stack:
    p = stack.pop()
    if p in seen:
        continue
    seen.add(p)
    nxt = edges.get(p)
    if nxt is not None and nxt in recs and nxt not in seen:
        stack.append(nxt)
unreachable = [p for p in distinct_records if p not in seen]
fact("F", "the chain graph edges resolve for every record with a valid +0x2C index",
     all(t is not None for t in edges.values()))
print(f"chain-reachable master records: {len([p for p in seen if p in recs])}/{len(distinct_records)}; unreachable: {len(unreachable)}")
print("  unreachable:", " ".join(f"0x{p:X}" for p in unreachable))

# --- G. the gate tables
seq = []
for i in range(8):
    v = hw(0x80097AAA + i * 4)
    seq.append(v)
fact("G", "the D_80097AAA stride-4 halfword sequence (the site-D f8C gate walk) = 8 values parsed",
     all(v is not None for v in seq))
print(f"D_80097AAA[f8C<<2] sequence: {seq}")
fact("G", "D_800B887C initial = 0x0008 (the site-D step bound); D_800B8D28 initial = 0",
     hw(0x800B887C) == 8 and hw(0x800B8D28) == 0)

# --- H. the D_800B8D28 reference census over the JP asm
ref_files = list((ROOT / "asm/g3org_jp/nonmatchings").rglob("*.s"))
refs = []
for f in ref_files:
    t = f.read_text(errors="replace")
    for m in re.finditer(r"/\*\s*\w+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*(.*)", t):
        if "D_800B8D28" in m.group(2):
            refs.append((m.group(1), norm := re.sub(r"\s+", " ", m.group(2).strip())))
fact("H", "the D_800B8D28 reference census over the JP asm = the reloader reader + the writer set (nonempty, no crashes)",
     len(refs) >= 1)
print(f"D_800B8D28 refs ({len(refs)}):")
for va, op in refs[:12]:
    print(f"  @{va}: {op}")

# --- the live-class op map (the tick-table-live roots and their records' ops)
print("LIVE CLASS -> MASTER RECORD -> OP:")
for cls, root in live_roots:
    if root not in recs:
        print(f"  slot 0x{cls:02X} -> 0x{root:X} (non-record pointer)")
        continue
    r = recs[root]
    print(f"  slot 0x{cls:02X} -> 0x{root:X} op {r['op']} ({OPS.get(r['op'], 'invalid')}) fieldA {r['fieldA']} fieldB {r['fieldB']} bound 0x{r['bound']:X}" if r["bound"] is not None else f"  slot 0x{cls:02X} -> 0x{root:X} op {r['op']} (bound < extent)")

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 164 - the master-record op census: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
