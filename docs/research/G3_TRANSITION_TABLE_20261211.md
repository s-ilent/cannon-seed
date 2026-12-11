# R1 pass 50 — the transition table in full: all eight row transitions
# wait on D_800AC16C marks (0x152/0x299/0x4AF/0x8EA/0x1200/0x16C6/0x1EAE/
# 0x21AA) and every one writes step offset 2 (pass 49's "row-specific
# offsets" inference refuted); the wait paths are plain returns (seven
# identical epilogue-only stubs, no spin); the clock cell is corrected —
# D_800AC16C has NO per-tick increment site, it is a launcher-mirrored
# 2x-scaled clock (func_80022EC8 stores 2 * lhu(D_801387C4+0x10) only
# while the attract gate is armed) with three zero-resets; the dispatcher
# is unclamped so scene 0's timeline overruns its own row into row 1's
# three entries (the flattened-table walk); WARP_CHU's tail is the only
# non-direct advance (damper-on store + the D_800AC17C demo-bit scan +
# the 4-attempt gate); DUCT's tail omits the script-stream selector call

Date: 2026-12-11 (window cron-202612112210, job 540513's twenty-eighth
fire, first item). Scope: g3_jp dispatcher-row chunks — the seven
row-final tails read in full, the step table rows D_8008ADE4..D_8008AEB8
re-dumped, the dispatcher func_800404D8, the scene-0 advance machine
func_80040798/func_800407D4/func_800407F8, the wait stubs, the selector
tie, and the D_800AC16C writer/reader census. Docs only; zero source,
YAML, asm or oracle change; zero renames; zero curated banks. EU
untouched this pass (residue).

## The question this pass closes

Pass 49's next-questions (1) the full transition table, (2) the wait
chunks' bodies, (3) func_80044AC0's role in the tail, (4) D_800AC16C's
writer; plus (5) answered en route (the fail-path chunks do NOT jump to
their own row's FAIL steps — they are alternate advance routes that
skip to the NEXT row directly).

## 1. The transition table

All eight linear scene transitions, read from the split rows (marks =
the sltiu bound tested against D_800AC16C; the delay-slot `ori v1, 2`
is the step offset stored into D_800AC43C on the advance path; the
target = the chunk the tail jals directly after the scene increment):

| from -> to | final step (row index) | script site | mark | offset | target chunk (next row, step 2) | selector call |
|---|---|---|---|---|---|---|
| 0 -> 1 | func_80040798 WARP_CHU (r0 s4) | D_80021004 | 0x152 (338) | 2 | func_80040934 WARP_AFTER2 (r1 s2) | yes (via func_800407F8) |
| 1 -> 2 | func_80040934 WARP_AFTER2 (r1 s2) | D_8002102C | 0x299 (665) | 2 | func_80040A88 KICHIKUN (r2 s2) | yes |
| 2 -> 3 | func_80040D60 KICHI_SUCS2 (r2 s6) | D_80021098 | 0x4AF (1199) | 2 | func_80040EB4 HAMMERHEAD (r3 s2) | yes |
| 3 -> 4 | func_80041184 HAMM_SUCS2 (r3 s6) | D_80021100 | 0x8EA (2282) | 2 | func_800412D8 DOLDOVA (r4 s2) | yes |
| 4 -> 5 | func_80041510 DOL_SUCS2 (r4 s5) | D_8002114C | 0x1200 (4608) | 2 | func_8004165C CHIJOU (r5 s2) | yes |
| 5 -> 6 | func_8004165C CHIJOU (r5 s2) | D_800AB9D4 (RAM stage string) | 0x16C6 (5830) | 2 | func_800417B0 HOUDAI (r6 s2) | yes |
| 6 -> 7 | func_800417B0 HOUDAI (r6 s2) | D_800AB9DC (RAM) | 0x1EAE (7886) | 2 | func_80041904 DUCT (r7 s2) | yes |
| 7 -> 8 | func_80041904 DUCT (r7 s2) | D_800AB9E4 (RAM) | 0x21AA (8618) | 2 | func_80041A50 SPARKBIT_INIT (r8 s2) | **NO** |

**Every offset is 2** — pass 49's inference that "the step offsets are
row-specific (not always 2)" is REFUTED; all eight tails carry `ori
v1, zero, 2`. Offset 2 means the advance lands on the incoming row's
step-2 entry: the named stage chunk (KICHIKUN/HAMMERHEAD/DOLDOVA/
CHIJOU/HOUDAI/DUCT/SPARKBIT_INIT) or, for row 1, WARP_AFTER2 itself —
rows 0 and 1 share their entries through the flattened-table walk
(section 3). The marks rise monotonically 0x152 -> 0x21AA; the gaps
(+0x147/+0x216/+0x43B/+0x316/+0x4C6/+0x1E8/+0x2BC) are the per-stage
dwell times in the clock's unit (section 5).

Two tail variants: func_80041904 (DUCT) is 0x54 vs 0x5C — it OMITS the
`jal func_80044AC0` + nop pair, so entering scene 8 (SPARKBIT row)
does not re-bind the script stream; all seven other tails call the
selector between the scene increment and the target jal. And rows 5-7
build their final script names from the RAM stage-string sites
(D_800AB9D4/DC/E4 — pass 47's bare stage-name literals) while rows 0-4
use ROM sites (D_800210xx).

## 2. The wait stubs

Each tail's below-mark branch target is a dedicated 0x10-byte chunk —
func_80040990 (r1), func_80040DBC (r2), func_800411E0 (r3),
func_8004156C (r4), func_800416B8 (r5), func_8004180C (r6),
func_80041958 (r7) — and all seven are IDENTICAL: `lw ra, 0x10(sp);
nop; jr ra; addiu sp, sp, 0x18`. **The wait is a plain return**: no
spin, no re-run of the final script, no state change. The pacing comes
from the dispatcher itself — the step index is unchanged, so the next
tick re-dispatches the same row-final step, which re-builds its script
name via func_80022DE0 and re-tests the clock; the advance happens on
the first tick at/above the mark.

## 3. The flattened-table overrun (scene 0 walks into row 1)

The dispatcher func_800404D8 re-read verifies there is NO bounds check:
`at = D_8008AEDC + 4*lh(D_800ABE94); row = lw(at); jalr lw(row +
4*lh(D_800AC43C))` — both indices are signed halfwords used raw. The
step-table rows are contiguous ROM arrays (D_8008ADE4[5] ->
D_8008ADF8[3] -> D_8008AE04[7] -> ... -> D_8008AEB8[9], the
pass-47 extents re-confirmed from the pointer deltas), so **a step
index past its own row's end reads the NEXT row's entries**.

Scene 0 exercises this: WARP_CHU's below-0x152 branch jumps INTO
func_80040830 (WARP_AFTER_INIT, row 1's step 0), whose body ends
`lhu D_800AC43C; +1; sh` — the step index advances 4 -> 5. The next
tick dispatches row 0 step 5 = the word at D_8008ADF8 = row 1's step 0
again (WARP_AFTER_INIT re-runs — it was executed once inline from the
branch and once from the table), then step 6 = row 1's WARP_AFTER
(func_800408A8), step 7 = row 1's WARP_AFTER2 (func_80040934), which
holds the timeline below 0x299 and owns the 1 -> 2 transition. Row 0's
runtime walk is therefore eight dispatches long (its own five plus
row 1's three), and row 1 as a scene never dispatches steps 0/1 — the
1 -> 2 advance writes step 2 directly. The advance chains from
func_800407F8 (below) hard-code the same state (step 2, scene+1, jal
func_80040934), so both routes converge on WARP_AFTER2.

## 4. The scene-0 tail: damper-on store + the demo-bit scan

WARP_CHU (func_80040798) is the only row-final step whose advance is
not direct. At/above mark 0x152 it runs, in order:

```
sh 2 -> D_800ABE74            ; the damper-state cell (banked: the same
                              ; cell SpuVmDamperOn/func_80044B38 writes)
s0 = 0
func_800407D4:                ; the demo-bit scan loop
  v0 = (lw D_800AC17C >> s0) & 1
  bit SET  -> jal func_800246A8 (returns into func_800407F8)
  bit CLEAR-> skip the call
  s0++; if s0 < 4 -> func_800407D4
func_800407F8 (s0 >= 4):      ; the advance tail
  step := 2; scene+1; jal func_80044AC0; jal func_80040934
```

So D_800AC17C is a 4-bit request word: each SET bit among 0..3
triggers one func_800246A8 call (in bit order, s0 increments through
clear bits too), and after the scan the timeline ALWAYS advances to
scene 1 — the bits modulate what runs during the transition tick, not
whether it happens. Below the mark, WARP_CHU branches to WARP_AFTER_INIT
(section 3), which also clears the attract gate (sh 0 -> D_800AC494),
publishes selector word 0x1D to D_800ABFAC and 0x302 to D_800ABFEC, and
jals func_8004525C(0x1D).

## 5. The clock cell D_800AC16C — corrected mechanism

Pass 49 called D_800AC16C "the global attract frame counter" (flagged
behavioral). **Corrected: there is no per-tick increment site.** The
full JP census (all references swept):

- Writers (4):
  - func_80022EC8 (the launcher count-doubler, func_80022AFC.s): the
    ONLY nonzero writer. After doubling the card count D_800AC294 in
    place (the banked "two entries per file" accounting) it calls
    func_8002B028 (stores lhu(D_800ABB9C) into the caller's sp+0x10 —
    dead in this caller — and returns &D_801387C4), reads
    `lh a0, 0x10(&D_801387C4)`, and **if a0 != -1 AND lh(D_800AC494)
    == 1 stores `a0 * 2` into D_800AC16C**. The cell is a
    launcher-mirrored, 2x-scaled copy of the launcher record's +0x10
    halfword, refreshed only while the attract gate is armed; when the
    gate clears (WARP_AFTER_INIT, func_80040590, the reset chunks) the
    cell freezes at its last mirrored value.
  - func_80040590 (INIT_HASSHIN's fallthrough tail, scene-0 start):
    sh 0 — the timeline-start zero (it also clears D_800ABDDC, the
    gate D_800AC494, D_800AC47C, publishes selector 0x37, jals
    func_80043464, sets step 1 and jals HASSHIN directly).
  - func_80044738 and func_800448E0 (kill-all family members, pass 46's
    reset set): sh 0 each — the attract-restart zeros.
- Readers: the eight transition tails + WARP_CHU; the intra-row stage
  chunks (KICHIKUN 0x80040AA4 / " BUNKI" 0x80040AD8 / KICHI_FAIL1
  0x80040B80 / KICHI_FAIL2 0x80040BB4; HAMM 0x80040ED0/0F04/0F9C/0FD0;
  DOL 0x800412F4/1328/13C0/13F4; SPARKBIT_HAKAI 0x80041B00); the
  script-clock family (func_80023388/func_800233B4 region); the audio
  row (func_80030C88/30DE4/30E68/30E80/31718/31D58 in the banked
  pass-30 lane); func_800381B4; the pre-tick machines func_8003E26C/
  func_8003E2AC (pass 45's orchestrator chain); func_80044540; the
  selector itself (func_80044AC0 — snapshots it to D_800ABEAC as the
  script start offset, banked); func_80045D80/func_80045DC8.

So the marks are thresholds on the launcher record's +0x10 halfword
(x2), whatever that field is — the launcher-side identity of
D_801387C4+0x10 (and of D_800ABB9C, which the func_8002AEF4 stream-copy
chain feeds) is the open residue. The 2x scaling and the -1 bail are
verified instruction-level facts.

## 6. The alternate advance routes (pass 49's "fail-path" chunks)

The four non-tail scene-counter writers between rows are alternate
advance routes, NOT jumps to their own row's FAIL steps:

- func_800407F8 (scene 0): section 4's post-scan advance.
- func_80040C3C (row 2): gate store (v0 as left by the caller), selector
  word 0x21 -> D_800ABFAC, step := 2, scene+1, jal func_80044AC0, jal
  func_80040EB4 — advances 2 -> 3 IMMEDIATELY (no clock gate): the
  fail/skip route that bypasses KICHI_SUCS2's mark wait.
- func_8004105C (row 3): same shape, selector word 0x22, jal
  func_800412D8 — advances 3 -> 4 immediately.
- func_800413F0 (row 4, the KUUBO_DIED route): DIFFERENT — sh 0 -> the
  gate D_800AC494, sh 0 -> D_800AC43C (step := 0!), scene := the
  caller's v0, jal func_8004157C — the only route that enters the next
  row at its STEP 0 (INIT_CHIJOU), so row 5's INIT steps DO run on
  this path.

Intra-row clock marks also exist: KICHIKUN (func_80040A88) tests
`sltiu 0x483` and delegates to " BUNKI" (func_80040AD4) below it;
" BUNKI" tests `sltiu 0x486` and waits (func_80040B54 stub) below that;
between the marks KICHIKUN one-shots `sh 8 -> D_800AC59C` when that
cell is zero. The stage rows' middle steps are paced by the same clock
cell as the transitions.

## 7. The selector call tied to the advance (func_80044AC0)

The tail's helper is fully banked (pass 13/14): the SCRIPT-STREAM
selector — slot = lh(D_800ABE94) (the NEW scene), bounds-checked
1..8 with the tail-merged bail into the SpuVmDamperOn leaf's `jr`;
interp cursor D_800ABE14 := D_8008B1A8[mode*12 + slot] (mode =
lh(D_800AC1D4)); ticker cursor D_800AC3B4 := D_8008AF9C[slot]; the
shared counter D_800AC384 zeroed; lhu(D_800AC16C) snapshotted to
D_800ABEAC (the script start offset). This pass adds the tie-in and
two table maps:

- The advance tails call it AFTER the scene increment, so each linear
  transition re-binds both script-stream cursors to the incoming row's
  streams. The 1..8 slot bound matches the advance range exactly
  (scenes 2..8 entered by the tails; scene 1 by func_800407F8; scenes
  0/9/10/11 never re-bind) — and DUCT's omission (section 1) means the
  SPARKBIT row keeps whatever stream was bound.
- D_8008AF9C re-dumped in full: 12 ticker-stream pointers — slot 0 ->
  ROM D_8008AF5C, slots 1..8 -> RAM D_800ABA0C..D_800ABA40 (the
  gameplay streams, one pointer per scene; note slots 4/5 are only 4
  bytes apart, D_800ABA24/D_800ABA28), slots 9/10/11 -> ROM
  D_8008AF6C/D_8008AF7C/D_8008AF8C — **the outcome rows' ticker
  streams are ROM-resident**, the gameplay rows' are RAM.
- D_8008AF1C re-dumped in full: all 8 mode-handler slots named —
  {func_800246B0, func_800246D0, func_80042E10, func_800429B8,
  func_80042A20 (slot 4 = MAIN_SEQUENCE, pass 47), func_80043828,
  func_80042E08, func_80042E08} (slots 6/7 share one handler).

## 8. Verified vs inferred

Verified (read from the split rows / data files): all eight transition
tails in full (marks, offsets, targets, selector presence); the seven
wait stubs' identical epilogue-only bodies; the dispatcher's unclamped
2-D indexing (func_800404D8 re-read); the step-table row extents from
the pointer deltas; the scene-0 machine (damper store D_800ABE74 = 2,
the D_800AC17C 4-bit scan with func_800246A8 per set bit, the always-
advance tail); WARP_AFTER_INIT's body (gate clear, 0x1D/0x302
publishes, step advance); the D_800AC16C writer census (4 writers) and
the func_80022EC8 store shape (gate-gated, -1-bailed, 2x-scaled); the
three zero-resets' owners; the alternate routes (0x21/0x22 publishes,
func_800413F0's step-0 entry); KICHIKUN/" BUNKI"'s 0x483/0x486 marks
and the D_800AC59C one-shot; the D_8008AF9C/D_8008AF1C full maps; the
name sites' resolution through the pass-43 corpus.

Inferred (flagged): that D_800ABE74's store is a "damper-on" command
(rests on the banked SpuVmDamperOn identity of func_80044B38 — the
VALUE matches, the intent is read through the bank); that D_800AC17C's
bits are "demo request" bits (the scan shape is verified; the semantic
label reads through func_800246A8's unopened body); that
D_801387C4+0x10 is a launcher clock field (the mirror mechanics are
verified; the field's identity is open); the dwell-time reading of the
mark gaps (the unit of the launcher field is unconfirmed); WARP_CHU's
below-mark inline chain into WARP_AFTER_INIT running its publishes
twice per scene-0 pass (the flattened walk is verified; the double-run
consequence is arithmetic on it).

## 9. Next specific questions

1. func_800246A8 (the demo-bit scan's per-bit call) — body + the
   D_800AC17C writers (who sets the 4 bits).
2. D_801387C4's record layout (+0x10's identity, D_800ABB9C's writer
   chain) — the launcher record the clock mirrors.
3. func_800408A8 (WARP_AFTER, row 1 step 1) full body: the
   func_8004528C test, the func_800408E0 advance (selector 0x20 + the
   gate ARM sh 1 -> D_800AC494 at 0x8004090C) vs the func_80040524
   leg — the flattened-overrun steps' own pacing.
4. The remaining stage rows' intra-row marks (HAMM/DOL/SPARK middle
   steps' sltiu bounds) — extend KICHIKUN's 0x483/0x486 pattern to the
   full per-stage pacing table.
5. D_800AC59C (the one-shot cell) readers — what consumes the 8.
6. EU twin of the transition table at the shifted VAs (the tails are
   address-shifted copies per the standing pattern).
