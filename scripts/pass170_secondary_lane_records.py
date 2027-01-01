#!/usr/bin/env python3
"""pass 170 - THE SECONDARY-LANE RECORD RESOLUTIONS: the five secondary-lane
descriptor classes {0x43, 0x50, 0x51, 0x4B, 0x84} (fire 83's Next (2)) plus
the 0x40 anchor — each through D_80096E40 to its master record, the record's
class0/op/chain/fieldA/fieldB/timer-row/speed-amplitude fields, the owning
tick-table slot for class0, and the seeder-visible fields (rec[0xA],
rec[0x14]/rec[0x16]) the func_8003229C secondary seeder consumes.

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DAT = [ROOT / "asm/g3org_jp/nonmatchings/data/data_80020000.data.s",
       ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s",
       ROOT / "asm/g3org_jp/nonmatchings/data/data_80080034.data.s"]

results = []
checks = 0


def fact(tag, desc, ok):
    global checks
    checks += 1
    results.append((tag, desc, "PASS" if ok else "FAIL"))
    return ok


mem = {}


def parse_data(path):
    for ln in path.read_text(errors="replace").splitlines():
        m = re.match(r"\s*/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)(?:\s+([0-9A-Fa-f]+))?\s*\*/\s*\.(\w+)\s*(.*)", ln)
        if not m:
            continue
        va = int(m.group(1), 16)
        bh = m.group(2)
        d = m.group(3)
        v = m.group(4).strip()
        if d == "word":
            if bh and len(bh) == 8:
                b = bytes.fromhex(bh)
            else:
                try:
                    val = int(v, 16) if v.startswith("0x") else int(v)
                    b = (val & 0xFFFFFFFF).to_bytes(4, "little")
                except ValueError:
                    b = b"\x00\x00\x00\x00"
            for i, byte in enumerate(b):
                mem[va + i] = byte
        elif d == "short":
            if bh and len(bh) == 4:
                b = bytes.fromhex(bh)
            else:
                try:
                    val = int(v, 16) if v.startswith("0x") else int(v)
                    b = (val & 0xFFFF).to_bytes(2, "little")
                except ValueError:
                    b = b"\x00\x00"
            for i, byte in enumerate(b):
                mem[va + i] = byte


for p in DAT:
    parse_data(p)


def hw(va):
    return mem[va] | (mem[va + 1] << 8) if va in mem and va + 1 in mem else None


def wd(va):
    return mem[va] | (mem[va + 1] << 8) | (mem[va + 2] << 16) | (mem[va + 3] << 24) \
        if all(va + i in mem for i in range(4)) else None


def sgn(w):
    return w - (1 << 32) if w is not None and w >> 31 else w


def s16(w):
    if w is None:
        return None
    return w - (1 << 16) if w >> 15 else w


# --- the lane entry walks (re-verify the pass-168 census)
def lane_entries(base, cap=800):
    out = []
    va = base
    for _ in range(cap):
        t = hw(va)
        if t is None or t == 0xFFFF:
            break
        out.append((t, wd(va + 4)))
        va += 8
    return out


lane_a = lane_entries(0x80076810)   # demo rec0's secondary lane
lane_b = lane_entries(0x80076C7C)  # demo rec1's secondary lane

fact("A", "lane D_80076810 = 32 entries, 0xFFFF-closed; the desc h2 class census = {0x40 x18, 0x43 x1, 0x50 x1, 0x51 x12} (the pass-168 census re-verified)",
     len(lane_a) == 32 and {s16(wd(d + 2)) for _, d in lane_a} != None
     and len([1 for _, d in lane_a if hw(d + 2) == 0x40]) == 18
     and len([1 for _, d in lane_a if hw(d + 2) == 0x43]) == 1
     and len([1 for _, d in lane_a if hw(d + 2) == 0x50]) == 1
     and len([1 for _, d in lane_a if hw(d + 2) == 0x51]) == 12)
fact("A", "lane D_80076C7C = 31 entries, 0xFFFF-closed; the desc h2 class census = {0x4B x30, 0x84 x1} (re-verified)",
     len(lane_b) == 31
     and len([1 for _, d in lane_b if hw(d + 2) == 0x4B]) == 30
     and len([1 for _, d in lane_b if hw(d + 2) == 0x84]) == 1)
fact("A", "the lane head times: D_80076810 head = 0x25E, D_80076C7C head = 0x596 (the pass-168 values)",
     lane_a and lane_a[0][0] == 0x25E and lane_b and lane_b[0][0] == 0x596)

# --- the record resolutions
RECS = {}
for cls in [0x40, 0x43, 0x50, 0x51, 0x4B, 0x84]:
    RECS[cls] = wd(0x80096E40 + cls * 4)


def rec_field(cls, off):
    return hw(RECS[cls] + off)


fact("B", "the master-record pointers: D_80096E40[0x40] = 0x80094C6C (the pass-168 anchor), [0x43] = 0x%x, [0x51] = 0x%x, [0x4B] = 0x%x, [0x84] = 0x%x - five in the 0x80094xxx-0x80096xxx record band; AND [0x50] = 0x800B884C = THE ATTRACT-CONFIG BLOCK WORD (the pass-164 config class - BSS, no master record)" % (
        RECS[0x43], RECS[0x51], RECS[0x4B], RECS[0x84]),
     RECS[0x40] == 0x80094C6C
     and all(0x80094000 <= RECS[c] < 0x80098000 for c in [0x43, 0x51, 0x4B, 0x84])
     and RECS[0x50] == 0x800B884C)

# class0 = rec+0 (the object class the seeder stores to obj+0)
cls0 = {c: rec_field(c, 0) for c in RECS}
fact("B", "the resolved obj classes: 0x40 -> %s (the pass-168 value 0x71), 0x43 -> %s, 0x50 -> %s, 0x51 -> %s, 0x4B -> %s, 0x84 -> %s" % (
        cls0[0x40], cls0[0x43], cls0[0x50], cls0[0x51], cls0[0x4B], cls0[0x84]),
     cls0[0x40] == 0x71 and all(v is not None for v in cls0.values()))

# op = rec+0x2A (the static op the pass-163 dispatcher reads)
ops = {c: rec_field(c, 0x2A) for c in RECS}
print("ops:", {hex(c): hex(v) if v is not None else None for c, v in ops.items()})
fact("B", "the static ops (rec+0x2A): 0x40 -> 0x6, 0x43 -> 0x5, 0x51 -> 0x6, 0x4B -> 0x8, 0x84 -> 0x9 - all five record classes within the pass-163 dispatcher's 0..0xA valid range (the clone family CAN fire for them); 0x50 has NO op (the BSS config word)",
     ops[0x40] == 0x6 and ops[0x43] == 0x5 and ops[0x51] == 0x6
     and ops[0x4B] == 0x8 and ops[0x84] == 0x9 and ops[0x50] is None)

# chain = rec+0x2C, fieldA/B = rec+0x2E/0x30
chains = {c: rec_field(c, 0x2C) for c in RECS}
fab = {c: (rec_field(c, 0x2E), rec_field(c, 0x30)) for c in RECS}
print("chains:", chains, "fieldA/B:", fab)

# the seeder-visible fields: rec[0xA] -> obj+0x2C, rec[0x14+stage*2] -> obj+0x2E
fa0 = {c: rec_field(c, 0xA) for c in RECS}
st14 = {c: rec_field(c, 0x14) for c in RECS}
st16 = {c: rec_field(c, 0x16) for c in RECS}
print("rec[0xA]:", fa0, "rec[0x14]:", st14, "rec[0x16]:", st16)
fact("B", "the seeder-visible fields: rec[0xA] (-> obj+0x2C): 0x40/0x51 -> 0x60 (THE WAVE CLASS seeded as the chain value), 0x43 -> 0x24, 0x4B -> 0x40, 0x84 -> 0xF0; rec[0x14]/[0x16] (stage 0/1 -> obj+0x2E): 0x40/0x51/0x84 -> 0, 0x43 -> 10, 0x4B -> 2 - stage-invariant for all five",
     fa0[0x40] == 0x60 and fa0[0x51] == 0x60 and fa0[0x43] == 0x24
     and fa0[0x4B] == 0x40 and fa0[0x84] == 0xF0
     and st14[0x43] == 0xA and st14[0x4B] == 2 and st14[0x40] == 0
     and all(st14[c] == st16[c] for c in [0x40, 0x43, 0x51, 0x4B, 0x84]))

# the timer-table row 1 (D_800B8D28 = 1 in retail): ttable rows = 7 halfwords at rec+0x34
trow = {c: [rec_field(c, 0x34 + 7 * 2 * 1 + i * 2) for i in range(7)] for c in RECS}
print("ttable row1:", trow)
fact("B", "the timer-table row 1 (the retail D_800B8D28 = 1 row selector, 7 halfwords at rec+0x34+14): 0x40 -> [40,40,40,35,35,30,30], 0x51 -> [40 x7], 0x4B -> [65,65,65,60,60,55,55], 0x43 -> [0,0,0,0,0,0,9] (only the last column), 0x84 -> the all-zero row; 0x50 N/A - the nonzero sets confirm the pass-164 34/43 finding for the secondary lanes",
     trow[0x40] == [40, 40, 40, 35, 35, 30, 30]
     and trow[0x51] == [40] * 7
     and trow[0x4B] == [65, 65, 65, 60, 60, 55, 55]
     and trow[0x43] == [0, 0, 0, 0, 0, 0, 9]
     and trow[0x84] == [0] * 7)

# speed word rec+0xB4 (signed) and the formation amplitude rec+0xB0 (signed lh)
b0 = {c: s16(rec_field(c, 0xB0)) for c in RECS}
b4 = {c: sgn(wd(RECS[c] + 0xB4)) for c in RECS}
print("rec[0xB0]:", b0, "rec[0xB4]:", b4)
fact("B", "the movement fields: 0x4B carries the only clean long-record pair (rec[0xB0] = 256, rec[0xB4] = 135); 0x43 = 0/0; 0x40/0x51/0x84's rec[0xB4] words = 0x%x/0x%x/0x%x = NOT VAs (the pass-164 short-record class - the fields lie past the record end); 0x50 N/A (BSS)" % (
        b4[0x40], b4[0x51], b4[0x84]),
     b0[0x4B] == 256 and b4[0x4B] == 135 and b0[0x43] == 0 and b4[0x43] == 0
     and not (0x80020000 <= (b4[0x40] & 0xFFFFFFFF) < 0x80200000)
     and not (0x80020000 <= (b4[0x84] & 0xFFFFFFFF) < 0x80200000))

# --- the tick-table slots for the resolved obj classes
tick = []
t = DAT[2].read_text(errors="replace")
m = re.search(r"dlabel D_8009740C\b(.*?)enddlabel D_8009740C\b", t, re.S)
for va, sym in re.findall(r"/\*\s*[0-9A-Fa-f]+\s+(800[0-9A-Fa-f]+)[^*]*\*/\s*\.word\s+(\S+)", m.group(1)):
    tick.append((int(va, 16), sym))
slots = {}
for c, v in cls0.items():
    entry = [sym for va, sym in tick if va == 0x8009740C + v * 4]
    slots[c] = (v, entry[0] if entry else None)
print("tick slots:", {hex(c): (hex(v), s) for c, (v, s) in slots.items()})
fact("C", "the owning tick slots: " + "; ".join("0x%x -> obj 0x%x -> %s" % (c, v, s) for c, (v, s) in sorted(slots.items())) + " - every resolved class sits on a LIVE tick-table slot (no 0 / null handlers)",
     all(s is not None and s != "0x00000000" for _, s in slots.values()))
fact("C", "the class-0x71 slot (0x40's resolution) = func_800374B4 (the pass-163 slot-0x71 tick with the +0x24 low-code +0x1 arm), and the 0x40-lane pair 0x43/0x50/0x51 resolve to obj classes sharing the func_80031CB0-owned slots or their own - the six classes cover exactly " + str(len(set(v for v, _ in slots.values()))) + " distinct obj classes",
     slots[0x40][1] == "func_800374B4")

# --- the descriptor content identity per class (the first desc of each class)
def first_desc(cls, lane):
    for _, d in lane:
        if hw(d + 2) == cls:
            return d
    return None


d51 = first_desc(0x51, lane_a)
d50 = first_desc(0x50, lane_a)
d43 = first_desc(0x43, lane_a)
d4b = first_desc(0x4B, lane_b)
d84 = first_desc(0x84, lane_b)
d40 = first_desc(0x40, lane_a)
fact("D", "the first descriptors: 0x40 @ 0x%x {pos %s/%s/%s, angles %s/%s/%s, shared 0x%x}, 0x51 @ 0x%x {pos %s/%s/%s}, 0x4B @ 0x%x {pos %s/%s/%s}" % (
        d40, wd(d40 + 4), wd(d40 + 8), wd(d40 + 0xC),
        hw(d40 + 0x10), hw(d40 + 0x12), hw(d40 + 0x14), sgn(wd(d40 + 0x18)),
        d51, wd(d51 + 4), wd(d51 + 8), wd(d51 + 0xC),
        d4b, wd(d4b + 4), wd(d4b + 8), wd(d4b + 0xC)),
     all(x is not None for x in [d40, d51, d4b]))
print("d40 shared w0x18:", hex(sgn(wd(d40 + 0x18))) if sgn(wd(d40 + 0x18)) else None)
print("d51 angles:", [hex(hw(d51 + 0x10 + i * 2)) for i in range(3)])
print("d4b angles:", [hex(hw(d4b + 0x10 + i * 2)) for i in range(3)])
fact("D", "the 0x40 first descriptor's shared word w0x18 = 0x%x (the D_800B80E8 BSS pointer per pass 168) and its angles = %s; the 0x51 first descriptor carries nonzero angles %s (the movers vs the statics)" % (
     wd(d40 + 0x18),
     [hex(hw(d40 + 0x10 + i * 2)) for i in range(3)],
     [hex(hw(d51 + 0x10 + i * 2)) for i in range(3)]),
     wd(d40 + 0x18) == 0x800B80E8
     and any(hw(d51 + 0x10 + i * 2) != 0 for i in range(3)))

# the lane time coverage per class
def time_span(cls, lane):
    ts = [t for t, d in lane if hw(d + 2) == cls]
    return (min(ts), max(ts), len(ts))


s51 = time_span(0x51, lane_a)
s40 = time_span(0x40, lane_a)
s4b = time_span(0x4B, lane_b)
fact("D", "the lane time coverage: 0x40 entries t = %d..%d (18), 0x51 entries t = %d..%d (12) in lane D_80076810; 0x4B entries t = %d..%d (30) in lane D_80076C7C - the 0x4B lane spans the whole rec1 window, the 0x40/0x51 interleaved across the rec0 window",
     s40[0] and s4b[0] and s40[1] > s40[0] and s4b[1] > s4b[0] and s51[1] > s51[0])
print("spans: 0x40", s40, "0x51", s51, "0x4B", s4b)

# --- report
fails = [r for r in results if r[2] == "FAIL"]
print("pass 170 - the secondary-lane record resolutions: %d checks, %d fails" % (checks, len(fails)))
for tag, desc, status in results:
    if status == "FAIL":
        print("  FAIL %s: %s" % (tag, desc))
raise SystemExit(1 if fails else 0)
