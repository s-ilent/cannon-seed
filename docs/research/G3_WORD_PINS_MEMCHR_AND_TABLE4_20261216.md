# R1 pass 92 — two word-level pins: the sprintf memchr-NULL fallback
# (pass 86 open (a)) and the boot initializer's fourth 0x140 table
# (pass 87 open (d))

Both items were "one word short of pinned"; both close here. All
addresses g3_jp for §1 and sces_00269 for §2; docs only, zero tree
change.

## 1. The memchr-precision path's NULL fallback = THE PRECISION

The sprintf engine's precision-set string arm (func_80048ACC,
0x80048ACC..0x80048B04, 0x38 — pass 86's string family):

- `a2 = 0x34(sp)` (the precision), `jal memchr` with a0 = the string
  (0x240(sp)), a1 = 0 (NUL); the result saved at 0x38(sp).
- **THE WORD IN QUESTION**: the `beqz t6, func_80048B04` at 0x80048AE4
  carries the delay-slot load `lw t7, 0x34(sp)` at **0x80048AE8** —
  the precision is loaded into t7 REGARDLESS of the branch outcome.
- Found path (t6 != 0): t3 = the string pointer, len = t6 - t3 (bytes
  up to the NUL), saved to 0x250(sp) via the delay slot of the
  unconditional `b func_80048C9C` at 0x80048AF8.
- NULL path (func_80048B04): `sw t7, 0x250(sp)` — **len = THE
  PRECISION, not 0**.

So: memchr(str, 0, precision) == NULL (no NUL inside the precision
window) → the engine emits exactly `precision` bytes (strnlen
semantics); a found NUL → the bytes up to it. Pinned by the
delay-slot load + the fallback store pair (0x80048AE8 → 0x80048B08).

Side observation: the second `lw t7, 0x34(sp)` at **0x80048B00 is
DEAD** — unreachable from both paths (the unconditional branch at
0x80048AF8 shadows it on the found path, the beqz jumps over it on
the NULL path). It is the compiler's duplicate of the delay-slot
load; not a behavior difference.

The '#' length-prefixed arm (func_80048A3C) is untouched by this pin
— its min(len, precision) check at 0x80048A88 (`slt at, t9, t1`:
precision < prefix-len → take precision) was already byte-read in
pass 86; the arm remains string-dead per the pass-86 vocabulary
census.

## 2. The boot initializer's fourth 0x140 table — D_8004B9E0 → +0x3D4

Pass 87 open (d) asked for the fourth copy implied by pass 79's
"four 0x140 tables" (only three were byte-read). It is in the sces
boot initializer func_80023AD8, immediately after the third:

- 4th copy: 0x80023D2C `addiu a3, t2, 0x3D4` (destination =
  record + 0x3D4), source `lui/addiu a2 = D_8004B9E0`
  (0x80023D30/34), loop .L80023D38 — the SAME unrolled shape as the
  other three: per row 8 lw/sw pairs (0x00..0x1C), 10 rows × 0x20
  stride, `slti v0, t0, 0xA` bound.
- The full map is therefore: D_8004B620 → record+0x14,
  D_8004B760 → +0x154, D_8004B8A0 → +0x294, **D_8004B9E0 → +0x3D4**.
- The four SOURCES are consecutive 0x140 blocks (0xB760-0xB620 =
  0xB8A0-0xB760 = 0xB9E0-0xB8A0 = 0x140 — 10 rows × 0x20 = 0x140
  exactly), and the four DESTINATIONS tile the record contiguously
  (+0x14, +0x154, +0x294, +0x3D4 — stride 0x140 each), covering the
  record's +0x14..+0x514 span inside the 0x538 record. The pass-79
  "four tables" reading is confirmed as four contiguous in-record
  copies of four consecutive ROM blocks.

## 3. What stays open

(a) pass 86 open (b) (the octal '#' arm's zero-value byte path) and
(c) (runtime-built formats) — unchanged; (b) the four 0x140 tables'
field semantics (the per-row 0x20 records' meaning inside the pilot
records — shape only so far); (c) whether the EU boot initializer
func_80023AD8's twin (the EU own-addresses of pass 85) carries the
same four-copy map with its own ROM blocks (expected — not read).
