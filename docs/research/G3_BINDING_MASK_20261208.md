# R1 pass 31 — the binding-mask composition: the two record banks, the
# container/sub-record pool, the four-slot walk, and the steal machinery
# is statically dead (the music lane's third dead cluster)

Date: 2026-12-08 (window cron-20261208-1410, job 540513's twenty-first
fire). Scope: g3_jp static decode, docs only; zero source, YAML, asm
or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 29's open (b), standing since the stride-12 note: **the
binding-mask composition inside func_80026D6C — which tag combinations
set which lane bits.**

**Verdict: the lane bits are NOT tag-driven — the tag (record byte +1)
only maps to the MODE after a slot is bound. The mask t1 is composed by
the pool structure: two record banks (D_800CFE94/D_800CFEBC), each byte
+0 = trigger and byte +1 = tag; tag 0x80 with trigger 0 marks a
CONTAINER holding four 8-byte sub-records at +2/+0xA/+0x12/+0x1A. With
no container active, slot 1/2 bind the bank bases (trigger 0 + guard
nonzero) and slots 3/4 stay empty; with a container active, all four
slots pull its sub-records (sub-record trigger byte 0 + the slot's
guard word nonzero). The steal path (func_8002704C, lane 3 taking lane
0's mode-8 fader state) is statically UNREACHABLE: its request API
(func_800299B0/299BC/299CC) and the pan predicate func_80029984 hold
zero references of any static form, so gp+0xA8 is only ever 0 — the
music lane's third dead cluster.**

## Part 1 — the two banks and the pool mask

The layer spans func_80026D6C..func_800270D4 inside func_80022AFC.s.
Entry: `sw zero, 0x94($gp)` — gp+0x94 = D_800AB300, the POOL MASK
accumulator:

- bit 0x1 = (`lb D_800CFE94` == 0) AND (`lb D_800CFE95` == 0x80)
  (0x80026D78 bnez skips on trigger != 0; 0x80026D8C bne skips on
  tag != 0x80; the fall-through stores 1).
- bit 0x2 = (`lb D_800CFEBC` == 0) AND (`lb D_800CFEBD` == 0x80)
  (0x80026DA4/26DB8; the fall-through ORs 2 into gp+0x94).

**Pass-17 erratum (minor):** pass 17 wrote "base+0 != 0 with base+1 ==
0x80 for the CFE94 path" — the machine test is trigger == 0 (the bnez
at 0x80026D78 branches AWAY on nonzero). The CFEBC path's shape is
identical.

Next, the four slot pointers D_800CFEE4/E8/EC/F0 are zeroed (the
downward clear loop at func_80026DD4/DDC, a1 = 3..0, ends with a1 = -1
— which matters in Part 3's quirk).

## Part 2 — the two binding paths

**Path A — pool mask == 0 (no container active):**

- slot 1: if `lb CFE94` != 0 -> skip; else if guard `lw D_800CFEF4`
  != 0 -> `D_800CFEE4 = &D_800CFE94`, t1 |= 1. (The bank binds its
  BASE — the record behaves as a single record.)
- slot 2: if `lb CFEBC` != 0 -> skip to the walk (a1 = 0);
  else if guard `lw D_800CFEF8` != 0 -> `D_800CFEE8 = &D_800CFEBC`,
  t1 |= 2, then `j func_80026F50` — **with a1 = -1 from the clear
  loop** (the quirk below).
- slots 3/4: no binding at all — the pointers stay zeroed and their
  mask bits unset (both lanes stop in the walk).

**Path B — pool mask != 0 (a container is active):**

- container choice: v1 = &D_800CFEBC by default; **if (pool mask & 1)
  != 0 -> v1 = &D_800CFE94** (0x80026E70-88). **Pass-17 erratum
  (minor):** pass 17's pointer-write list read `D_800CFEE4 ←
  D_800CFEBC+2` unconditionally — the machine reads the container's
  +2 only when the CFEBC bank is the active one; with the CFE94
  container active the sub-records come from CFE94+2.
- slot i (i = 0..3) binds `v1 + {0x2, 0xA, 0x12, 0x1A}[i]` iff the
  sub-record's first byte (`lb v1+2/0xA/0x12/0x1A`) == 0 AND the
  slot's guard word (`D_800CFEF4`/`D_800CFEF8`/`D_800CFEFC`/
  `D_800CFF00`) != 0 -> t1 |= 1/2/4/8.
- The guards are pass 17's slot guard words (init 1, re-armed by the
  tick) — the same four cells in both paths.

So the answer to "which tag combinations set which lane bits": **the
lane bit is set by record AVAILABILITY (trigger/sub-record byte == 0 +
guard != 0), not by the tag; the tag (byte +1 of whatever the slot
bound) then picks the mode: 0x12 -> 2, 0x23 -> 4, 0x41 -> 1, 0x53 -> 8,
anything else -> 0x100 (the invalid mode)** — machine-verified at
func_80026F84..func_80026FD8 (the slti 0x24 split, the 0x41/0x53 pair,
the 0x100 fallbacks in both delay slots). The walk writes the mode
(`sh -> lane mode word`) and snapshots `D_800CFF14[slot] ->
D_800CFF24[slot]` only on the bound path; the unbound path stores mode
0 and skips the snapshot.

**The a1 = -1 quirk (path A's slot-2 bind):** the `j func_80026F50`
re-enters the walk prologue without resetting a1, so the first loop
iteration shifts t1 by -1 -> srav uses the low 5 bits = 31, reads bit
31 of t1 (always 0 for t1 <= 0xF), and takes the unbound path: lane 0's
mode word is zeroed once, then `a1 += 1` makes the next iteration the
real slot-0 pass which re-dispatches lane 0 normally. Harmless,
machine-verified (the mask snapshot is skipped on that pass — the
unbound path never copies).

## Part 3 — the walk tail and the steal machinery is DEAD

Walk tail (func_80026FF8): `lh gp+0xA8`; != 1 -> return t1. == 1 ->
read lane 0's mode word: 8 -> the steal path func_8002704C; 0 -> return
(pending left set); anything else -> `sh zero, gp+0xA8` -> return.

func_8002704C (the steal): copies lane 0's fader state to lane 3's
record (D_80165226/28/2C/30/34 -> D_801652F2/F4/F8/FC/300 — the +0x26
mode-8 param and the jtbl four), zeroes lane 3's +0x38 selector,
forces lane 3's mode = 8 (`sh 8 -> D_8016530E`), REBINDS slot 4 to
&D_800CFE94, t1 |= 8, and copies D_800CFF20 -> D_800CFF30 (slot 4's
mask words).

**The request side is statically dead:** the steal API is a
three-function family — func_800299B0 (`lh gp+0xA8` getter),
func_800299BC (`sh 1` requester), func_800299CC (`sh 0` clearer) —
plus the pan predicate func_80029984 (reads the L ramp numerator
D_800AC596, returns a0 = 1 when it is < -0xA, i.e. panned hard left;
pass 30's numerator word meeting the steal). **All four hold ZERO
references of any static form in g3_jp: the name census is empty and
the raw-word sweep over all 586 row files (jal encodings
0x0C00A661/0x0C00A66C/0x0C00A66F/0x0C00A672, the j twins, and the
data words) is empty.** gp+0xA8 therefore only ever holds the 0 the
binding layer itself stores (0x80026F48 pre-walk, 0x80027040 post-walk)
— **the steal path func_8002704C is statically unreachable**, and the
music lane's third dead cluster is complete: (1) the scheduler +
driver-2 pair (pass 18/19), (2) the request producers + the gp+0x8C
pair (pass 29), (3) the steal machinery (this pass). The EU-side twin
sweep stays an open item (the pass-29 discipline), flagged for the
next window.

## Part 4 — the second entry and the driver-side consumer

The alabel func_800270DC (after func_800270D4's return) is a second
entry: `lw gp+0x94` — the pool-mask getter. Its single caller is chunk
func_8002D0B0 at 0x8002D0C0 in the driver row func_8002A2DC.s, which
branches on it: pool mask == 0 -> the argument (s1 = a0) maps
0/1 -> 0x0/0x10, >= 2 -> -1; pool mask != 0 with bit 1 set (the CFE94
container) -> s1 in 2..5 maps to s1-2 (the four sub-record indexes);
s1 == 1 with the CFEBC container active branches further (0x8002D14C).
**The driver side consumes the same container/sub-record model the
binding layer publishes** — the pool structure is cross-row, not a
local walk detail.

The binding layer's callers are unchanged from the banked census (4
jals: the orchestrator 0x800237A4, the poller 0x80026770, driver 1
0x8002FF54, driver 2 0x8002FFC0 — the drivers rebind before their tick
loops — plus main's data-row word 0x0C009B5B at 0x80022A04).

## Evidence table (verified vs open)

| Claim | Level | Backing |
|---|---|---|
| pool mask bits = trigger==0 && tag==0x80 per bank | verified | 0x80026D6C/26D98 chunk reads |
| pass-17 trigger-polarity erratum (== 0, not != 0) | verified | the bnez at 0x80026D78 |
| path A binds the bank bases to slots 1/2 only; slots 3/4 empty | verified | func_80026DDC..func_80026F50 reads |
| path B pulls four sub-records from the active container; CFE94 wins the tie | verified | func_80026E70/26E88/26EB8/26EE8/26F18 |
| pass-17 container-choice erratum (CFEBC not unconditional) | verified | the (pool & 1) select at 0x80026E70-84 |
| the tag-to-mode map 0x12/0x23/0x41/0x53/else-0x100 | verified | func_80026F84..func_80026FD8 (delay-slot ori values) |
| the mask snapshot CFF14 -> CFF24 only on bound slots | verified | func_80026FDC vs the unbound jump |
| the a1 = -1 walk-entry quirk (lane 0 cleared once, then re-dispatched) | verified | the clear-loop exit value + the srav shift semantics |
| the steal API + pan predicate machine-total unreferenced | verified | name census 0 + raw jal/j/data sweep 0 over all 586 rows |
| func_8002704C statically unreachable | verified | gp+0xA8 only ever 0 (all writers are sh zero or the dead API) |
| the driver row reads the pool mask and maps 2..5 -> 0..3 | verified | func_8002D0B0 at 0x8002D0C0 |
| the EU-side twin sweep of the steal cluster | open | the pass-29 discipline, next window |
| the driver row's own record layout the 0x0/0x10 selectors point into | open | func_8002D0B0's tail branches left unmapped |

## What this closes and what it opens

Closed: pass 29's open (b) — the binding mask's composition is the pool
structure (banks, containers, sub-records, guards), the tag map is
post-bind mode selection, and the steal machinery is the lane's third
statically-dead cluster.

Opens: (a) the EU twin sweep of the steal cluster + the two pass-17
errata (the next window's ready item); (b) the driver row's pool-side
record layout (func_8002D0B0's tail); (c) pass 30's standing opens —
the mode-4 fader machine, the mode-8 delta-chain tail, the audio
output path; (d) when disc links return, runbook Phase A/B; the
fresh-set request rides every report.
