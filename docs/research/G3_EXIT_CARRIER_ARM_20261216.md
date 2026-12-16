# R1 pass 91 — D_800AC1DC: the module-exit carrier arm, and the reset
# cluster that disarms it

Closes pass 89 open (b) (D_800AC1DC's writer — "the hand-off arm
cell"). The cell is the MAIN-SEQUENCE ARM: written = 1 once per
MAIN_SEQUENCE tick of the pass-90 outer machine, cleared by the two
reset paths, and read as the gate of the module-exit player-carry
snapshot. The census is exactly four sites, all g3_jp (the symbol
exists in no other target). All addresses g3_jp; docs only, zero tree
change.

## 1. The census

- **Writer** (the only non-zero store): 0x80042AA4 inside
  func_80042A20 (the MAIN_SEQUENCE state, AC5AC & 7 == 4, pass 90 §3):
  `D_800AC1DC = s0` with s0 = 1 — the value both of the state's arms
  set (func_80040460 on ABF9C == 0, func_80024730 otherwise, each
  followed by ori s0 = 1). The store sits after the
  func_80044F60/func_80044D2C/func_800451B4 sub-pipeline and before
  the func_8003F198/func_8003E784/func_80044B7C tail — the arm is
  re-asserted every MAIN_SEQUENCE tick.
- **Clear 1**: 0x800448B8 inside func_800447A8 (0x800447A8..0x800448E0,
  0x138) — THE SEQUENCE-STATE RESET: a ~25-cell zero family
  (AC144/ABDDC/AC08C/AC47C/ABEB4/AC44C/ABE74/AC3EC/AC1CC/...),
  D_800ABE24 = D_800AC38C = -1, D_800ABFC4 = 0, D_800AC494 = 0,
  D_800AC16C = 0, D_800ABE7C = 0, D_800AC01C = 0x7FFF, then
  func_80025944(0xE) with conditional clears; the AC1DC = 0 store sits
  in the block that also does D_800ABDD4 = 0, D_800ABDF4 = 0,
  D_800ABE4C = 0x3C (60 — the same 60-tick timer constant as the other
  reset), D_800AC59C = 0, D_800ABE84++ and D_800AC154 = AC164.
- **Clear 2**: 0x80044A58 inside func_80044A18 (0x80044A18..0x80044A6C,
  0x54) — the record-area reset: a 4-row walk over D_801474FC
  (stride 0x8C) doing `sw zero, 0x34(row)` (a WORD store — rows'
  +0x34..+0x37 cleared), then D_800ABDF4 = 0, D_800ABE4C = 0x3C (60),
  D_800AC59C = 0, **D_800AC1DC = 0**.
- **Reader**: 0x80045C24 inside func_80045C20 (0x80045C20..0x80045C9C,
  0x7C) — THE MODULE-EXIT SNAPSHOT (pass 89's carrier cycle; the
  label correction: pass 89 cited the function by its mid-address
  func_80045C60, the labeled function is func_80045C20): the prologue
  loads lh D_800AC1DC FIRST (beqz → skip the whole snapshot), then
  a1 = lh D_80010E06 (the player index), v0 = func_80025C1C(0x11, a1)
  (get_player_info), `sh v0 → D_80010E08` (the restart-block carrier
  cell at 0x80045C60), and lh D_80010E04 == 2 → func_80045BCC(-1).

## 2. The semantics

AC1DC is armed exactly while the outer machine is running
MAIN_SEQUENCE ticks and disarmed by the two reset paths — so the
module-exit carrier snapshot (head+0x2 of the indexed player-record →
D_80010E08) fires only when the module is LEFT during or after the
main sequence, never from the WAIT_FOR_START/INIT_SEQUENCE phases or
after a reset. This closes pass 89 open (b): the "hand-off arm cell"
gating lh D_800AC1DC != 0 is the main-sequence-run flag. Pass 89
open (a) (the head+0x2 non-zero origin) stands as recorded — the
honest gap (the value enters through a setter-twin call outside the
extracted census or another setter-jtbl id) is untouched by this
pass.

## 3. The reset cluster around the clears

Both clearing functions are function-pointer-dispatched (no direct
jal/j caller in the extracted surfaces — the same honest-open shape as
pass 90's master loop). The cluster they belong to:

- func_800447A8 = the full sequence-state wipe (see the census) —
  the reset that accompanies a fresh round/sequence start.
- func_80044A18 = the light reset (record +0x34 words + the 60-tick
  timer ABE4C + AC59C + the arm) — the tail piece of the reset run
  that starts at func_80044950 (0x80044950..0x80044A18, 0xC8): v1 =
  lhu D_800AC49C (a carried value), zeros
  AC144/ABDDC/AC08C/AC47C/ABEB4/AC44C/AC1CC, sets
  **D_800ABE74 = D_800AC3EC = 1** (the big wipe's counterparts stay 0
  — the two resets differ exactly here), **D_800ABE24 = D_800AC38C =
  -1**, D_800AC4DC = 0, D_800ABE2C = 0, D_800AC2B4 = D_800AC394 =
  0x2710 (10000), D_800AC094 = v1, then calls func_80044A6C (the
  pass-90 123-row work-table zero at D_8016B014), func_8003E648,
  func_8003E734, func_80044A90, func_80044B4C, and falls into
  func_80044A18's walk.
- func_80044A90 = D_800AC384 = 0, D_800ABEAC = 0,
  D_800AC3B4 = &D_800ABA08, then the D_800ABE14 family — the
  TEXT/FOBJ queue-cursor side of the same reset.
- func_80044108 (pass 90 §2) is the third member: the loop-entry
  reset with its own 4-row walk zeroing row[0x3C].

The 60-tick constant 0x3C appears in both func_800447A8 and
func_80044A18 (D_800ABE4C) — the standard post-reset grace timer.

## 4. What stays open

(a) the dispatch homes of func_800447A8/func_80044A18/func_80044A90/
func_80044108 (function-pointer words outside the extracted tables);
(b) which game events route to the big wipe vs the light reset (the
two paths share the 0x3C timer and differ in the record fields they
clear); (c) pass 89 open (a) (the head+0x2 non-zero origin) —
unchanged; (d) the EU/JP twin cells of the module-exit gate (the EU
module's snapshot twin func_80041C08-family uses its own addresses —
not censused here).
