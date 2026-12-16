# R1 pass 90 — the results master loop, the AC5AC&7 state machine, and
# the full STAR sequence (WAIT_FOR_RESTART, STAR_MODE0..7)

Closes pass 87 open (b) (the WAIT_FOR_RESTART modes 1-6 handlers) and
pass 88 open (a) (AC02C's decrement site). The intermission/results
surface is a two-level machine: an outer 8-state loop dispatched over
D_800AC5AC & 7 through the function-pointer list D_8008AF1C, whose
state 5 is itself the eight-mode STAR sequence dispatched over
D_800ABE94 through jtbl_80021418 (the machine pass 87 opened). All
addresses g3_jp unless stated; docs only, zero tree change.

## 1. The trace channels first

Two append helpers feed two log strings (both call strcat twice —
label, then the separator D_800AB280 = " "):

- func_80022D9C(str) → strcat(D_800CD1E4, str) + strcat(D_800CD1E4,
  D_800AB280) — the OUTER-machine channel (used by the dispatcher and
  states 2/3/4).
- func_80022DE0(str) → strcat(D_800CD3E4, str) + the same suffix —
  the STAR-sequence channel (every STAR_MODE handler).

The consumers of D_800CD1E4/D_800CD3E4 are not in this pass (open);
the labels themselves pin the machine's own vocabulary: the outer
states print "WAIT_FOR_START" (D_80021360), "INIT_SEQUENCE"
(D_80021340), "MAIN_SEQUENCE" (D_80021350); the STAR dispatcher prints
"WAIT_FOR_RESTART" (D_80021400) and its modes print "STAR_MODE0"
through "STAR_MODE7" (D_80021438..D_8002148C). A separate timer-state
family exists in the same TU with the label "DEFEAT_SET6"
(D_800212A4) — see §5.

## 2. The master loop — func_80042C90 and its entry arms

func_80042C90 (0x80042C90..0x80042D4C, 0xBC) is the results/intermission
frame loop:

- head pipeline: func_80022E24, func_80024718, func_80044294,
  func_800444B0, func_80044514 (the pass-88 state-snapshot function),
  func_8004515C, func_800450C4;
- THE DISPATCH: v0 = lhu D_800AC5AC; v0 &= 7; fn = D_8008AF1C[v0];
  jalr fn — the eight-entry list D_8008AF1C (§3);
- tail pipeline: func_8004450C, func_800450EC, func_80042D4C,
  func_80024720, func_80024728, func_80022FE4;
- loop while lh D_800AC4F4 != 1; on exit func_8002AD24 once, return.

Entry arm func_80042C64 (0x80042C64..0x80042C90, 0x2C): jal
func_80044108, then D_800ABEDC = 0xFFFF (all service bits requested),
then s0 = D_8008AF1C (the loop's table base register is set HERE, in
the previous function — s0 survives into the loop body). The
func_80044108 reset (0x80044108..0x80044194, 0x8C): jal func_800441C4
(the deeper reset), then AC5AC = 0, ABE94 = 0, ABFEC = 0, and the
eleven-cell zero family AC194/AC0AC/AC0EC/ABE64/ABCC0/ABE74/ABE84/
AC154/AC19C/ABF4C/ABF94 = 0, then the 4-row walk func_80044194 zeroes
row[0x3C] of each D_801474FC record (stride 0x8C).

HONEST GAP: func_80042C90 has no jal/j reference in the extracted
g3_jp surfaces (raw-word sweep for the jal and j encodings empty; no
data-table entry). The loop is entered through a function pointer that
lives in a not-yet-symbolized word — recorded as open.

## 3. The outer machine — D_800AC5AC & 7 → D_8008AF1C

- [0] func_800246B0 (0x20): AC5AC++ — a pure advance.
- [1] func_800246D0 (0x48): func_80044738 + func_80044DD0 +
  func_80030B68, then AC5AC++ (→ 2).
- [2] func_80042E10 (0x7C) = **THE WAIT_FOR_START tick**: trace
  "WAIT_FOR_START" via func_80022D9C; D_800ABEDC &= ~0x4;
  D_800ABE7C--; then the gate: if D_800AC4DC == 0 AND lh D_800AC164
  != 0 → **D_800AC02C--**. THIS IS PASS 88 OPEN (a)'S DECREMENT SITE:
  the packed base-15 sequence counter ticks DOWN once per
  WAIT_FOR_START tick under the (AC4DC == 0 && AC164 != 0) gate —
  AC02C is not decremented by the STAR machine or the snapshot
  family at all. The pass-88 reading (AC02C as the packed
  section/sequence counter whose nibble = AC02C / 15) now has its
  runtime direction: the counter runs DOWNWARD during the
  WAIT_FOR_START phase. The other five sh writers of AC02C (the
  presets/reset arms of pass 88 + the 0x800435D8 arm) remain the
  write-side census; the 0x800435D8 arm stays open.
- [3] func_800429B8 (0x68) = **INIT_SEQUENCE**: trace via
  func_80022D9C; ABEDC &= ~0x8; func_80030B68; func_80046220;
  AC5AC++ (→ 4).
- [4] func_80042A20 (0x50 head, the body continues as
  func_80042A70/78...) = **MAIN_SEQUENCE**: trace via func_80022D9C;
  ABEDC &= ~0x10; reads lh D_800ABF9C: zero → func_80040460,
  nonzero → func_80024730 (both arms then ori s0 = 1); AC29C = s0;
  then the tick pipeline func_8003E268/func_80044F60/func_80044D2C/
  func_800451B4, then **D_800AC1DC = s0 (= 1)** (the module-exit
  carrier arm — pass 91 re-reads this cell in full), then
  func_8003F198/func_8003E784/func_80044B7C and the rest.
- [5] func_80043828 = THE STAR/WAIT_FOR_RESTART DISPATCHER (§4).
- [6], [7] func_80042E08: `jr ra` — no-op parking states.

The ABEDC bit-clears line up per state (~0x4 state 2, ~0x8 state 3,
~0x10 state 4, ~0x20 the STAR dispatcher) and the entry arm sets
ABEDC = 0xFFFF — ABEDC is the per-state service-request mask consumed
elsewhere. The boot/init function func_800235E0 (0x80023614 block)
primes the machine straight INTO state 3: ABE94 = 0, ABFEC = 0x304,
AC43C = 0, AC5AC = 3, then the func_80045C10/func_80045B9C/
func_800459D4 chain (the pass-85 restart-mode setter family). The
state-setter func_80043800 (right before the STAR dispatcher):
ABFEC = 0x201, AC5AC = 1, ABE94 = 0 — parks the machine in state 1
with phase 0. ABFEC's observed constants (0x201/0x304/0x308/0x309)
read as packed step ids written by each phase (a dozen-plus sh sites
through the 0x80040xxx-0x80042xxx row functions); the full census is
open.

## 4. The STAR sequence — dispatcher func_80043828, modes 0..7

The dispatcher (0x80043828..0x80043920, 0xF8): trace
"WAIT_FOR_RESTART" via func_80022D9C; the pass-87 snapshot preamble
(ABEDC &= ~0x20; ABEA4 → ABE9C; AC56C → ABFBC); then sltu-bounded
dispatch over lh D_800ABE94: modes 0..7 → jtbl_80021418 (eight words,
0x800438A8..0x80043918 — mode 7's entry IS the in-body jal at
0x80043918); modes > 7 → bare return. Each mode handler traces its
"STAR_MODEn" label via func_80022DE0 and works the shared countdown
D_800ABE7C (u16, compared sign-extended).

- **mode 0** func_80043930 (0x84): D_800ABE44 = -1, D_800ABFEC =
  0x308, the D_8016AC18/1C/20 (sw) + AC24/26/28 (sh) zero family, and
  the pass-87 record walk over the four D_801474FC rows (stride 0x8C):
  per row copy +0x38 → +0x3A; qualify rows with +0x38 == 1 (a2 counts
  them starting from -1, s0 ends as the LAST qualifying row); the
  first qualifying row while D_800ABE44 == -1 and D_800ABFC4 == the
  row's +0x38 stamps D_800ABE44 = row[0]. Post-loop (func_80043A00):
  exactly one qualifying row (a2 == 0 — the counter started at -1) and
  D_800ABFC4 == 1 → s0[0x3A] = 7 (the pass-87 arm, now with the
  counter semantics pinned). Tail (func_80043A38): jal func_80044A6C
  (zeroes the 123-row work table, §4.1); if s0 != 0 the selected row's
  fields copy into work row 3 (D_8016B218 = row[0x3A],
  D_8016B28C = row[0x0], D_8016B23C = 0, D_8016B28E = row[0x38],
  D_800AC57C = row[0x34]); then the generic fill walks the four rows
  (func_80043AA8: work[i] fields +0/+0x24/+0x74/+0x76 from row[0x3A]/
  0/row[0x0]/row[0x38]) and BREAKS at the selected row
  (row[0x3A] == 7) — the selected record is excluded from the generic
  fill, its data lives in work row 3 + D_800AC57C. Finally the
  six-cell zero (AC4BC/AC5B4/ABE24/AC0D4/AC184/AC38C), **D_800ABE7C =
  0xEF (239)**, ABE94++ (→ 1).
- **mode 1** func_80043B5C (0x4C): ABE7C--; while >= 0 → func_800440CC
  (the two-pass star-panel draw: AC29C = 0; func_8004402C; AC29C = 1;
  func_8004402C — func_8004402C walks the D_8016B014 work rows and
  dispatches per row through the D_80021498 pointer table); on expiry
  → D_800ABE7C = 0x1A4 (420), ABE94++ (→ 2).
- **mode 2** func_80043BDC (0x4C): same countdown shape; on expiry →
  D_800ABFEC = 0x309, D_800ABE7C = 0xF (15), ABE94++ (→ 3).
- **mode 3** func_80043C68 (0x84): D_800AC4BC += 4 and the mirror
  store D_800AC0D4 = AC4BC (a live↔mirror pair in the pass-88
  pattern); ABE7C--; on expiry → AC0D4 = 0x80 (128), ABE7C = 0xF,
  ABE94++ (→ 4). So mode 3 advances a counter by 4/tick for 15 ticks.
- **mode 4** func_80043CFC (0x84): D_800AC5B4++ with mirror
  D_800AC184 = AC5B4; on expiry → AC184 = 0x1E (30), ABE7C = 0xF,
  ABE94++ (→ 5).
- **mode 5** func_80043D90 (0x8C): D_800ABE24++ with mirror
  D_800AC38C = ABE24 (AC38C is in the pass-88 enqueuer-side family);
  on expiry → ABE24 = AC38C = 0x20 (32), ABE7C = 0x4A (74), ABE94++
  (→ 6).
- **mode 6** func_80043E2C (0x58): ABE7C--; on expiry → arm 0xA9 (169)
  adjusted by lh D_800ABF9C (nonzero → 0x86 (134), zero → 0xAF (175));
  then if lh D_800ABFC4 == 2 → ABE94++ (→ 7, the armed value stays);
  else re-arm 0x59 (89) adjusted by ABF9C (nonzero → 0x72 (114), zero
  → 0x68 (104)) and STAY in mode 6. The first store is always
  executed and overwritten on the stay path — the nested-if shape of
  the C source; the runtime effect is: ABFC4 == 2 ends the loop
  (arming 0x86/0xAF for mode 7), ABFC4 != 2 cycles 0x72/0x68.
- **mode 7** func_80043EEC (0x50) = the exit watcher: trace
  "STAR_MODE7"; four thresholds on lw D_800AC294 selected by
  (D_800ABF9C, D_800ABFC4): (0, 2) → 0x16F8 (5880); (0, ≠2) → 0xC78
  (3192); (≠0, 2) → 0x1E76 (7798); (≠0, ≠2) → 0x141E (5150); AC294's
  only writer is 0x80022EEC (`AC294 = AC294 << 1` — a doubling
  accumulator). Exit when AC294 >= threshold OR the ABE7C timer
  expires (both paths converge on func_80043FAC): **D_800AC5AC = 1,
  D_800ABE94 = 0, D_800AC4F4 = 1** — AC4F4 = 1 ends the master loop
  THIS tick; AC5AC = 1 + ABE94 = 0 pre-stage the machine for the NEXT
  invocation (the persistent below-image pattern of pass 79).

### 4.1 The 123-row work table

func_80044A6C/func_80044A78: v1 = D_8016B014, 123 iterations of
row[0] = 0 with stride 0xAC (D_8016B014 .. +0x52A4) — the star-panel
work table, zeroed at every mode-0 entry, refilled from the four
D_801474FC records (rows 0..k-1 plus the selected record's cells in
row 3), consumed by func_8004402C's row walk in modes 1/2. The 0xAC
stride matches the pass-87/88 D_8016B218 family.

## 5. What stays open

(a) the master loop's own entry point (function-pointer word not in
the extracted surfaces); (b) the consumers of the two trace buffers
D_800CD1E4/D_800CD3E4; (c) the state-2 → state-3 advance edge —
func_8004235C (a timer state printing "DEFEAT_SET6", D_800212A4:
ABE7C--; on the pre-decrement zero → ABE94 = 0 + AC5AC++) has no
found caller/table home; the DEFEAT_SET label family (D_800212A4 is
the first of a run) is its own sub-inventory; (d) AC294's producers
beyond the doubling write; (e) func_8004402C's per-row dispatch
semantics (the D_80021498 pointer table's five targets
0x80044080/90/98... are the per-row-type draw arms, decoded
row-by-row later); (f) AC02C's remaining writers (the 0x800435D8 arm
of pass 88 open (a) is unchanged).
