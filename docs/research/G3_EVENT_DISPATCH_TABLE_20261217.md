# R1 pass 96 — the DEFEAT_SET family closes: the label corpus's home, the
# two-level event dispatch table, and the game-over entry circuit

Fire-41's Next (1) head item: the DEFEAT_SET label family's table home
(func_8004235C — pass 94 proved it entry-instrumented through channel 2,
its label STRING's home still open). This pass closes both homes and the
whole circuit around them. All addresses g3_jp unless marked; docs only,
zero tree change.

## 1. The answer in one line

The label strings live as individual aligned `.asciz` rows in the data unit
`data_80020000.data.s` (0x800211xx..0x800214xx), and the DEFEAT family's
TABLE home is **D_8008AEA0 — group 10 of the two-level event dispatch
structure `D_8008AEDC[D_800ABE94][D_800AC43C]`** — read per tick by the
dispatcher func_800404D8 (`handler = outer[ABE94][stage]; jalr handler`).
Pass 91's "function-pointer-dispatched (no direct caller — honest open)"
shape for this whole region resolves mechanically: the DEFEAT stages are
group 10 of a 12-group event-script table, indexed by the group selector
D_800ABE94 and the step selector D_800AC43C that the stages themselves
advance.

## 2. The label corpus — the sequence.c unit's rodata block

The contiguous label block 0x800210xx..0x800214xx (the work+sequence unit's
rodata; the unit's own sprintf format names it: "Invalid entry_mode %d (in
sequence.c)" at 0x800213D8). Inventory (each its own 2-aligned `.asciz`
dlabel row in data_80020000.data.s):

- 0x8002105C KICHIKUN, 0x80021068 KICHI_FAIL1, 0x80021074 KICHI_FAIL2,
  0x80021080 KICHI_HAKAI, 0x8002108C KICHI_SUCS, 0x80021098 KICHI_SUCS2
- 0x800210A4 HAMM_BEFORE_INIT, 0x800210B8 HAMM_BEFORE,
  0x800210C4 HAMMERHEAD, 0x800210D0 HAMM_FAIL1, 0x800210DC HAMM_FAIL2,
  0x800210E8 HAMM_HAKAI, 0x800210F4 HAMM_SUCS
- 0x8002111C DOL_BEFORE, 0x80021128 DOL_FAIL1, 0x80021134 KUUBO_DIED,
  0x80021140 DOL_SUCS, 0x8002114C DOL_SUCS2, 0x80021158 INIT_CHIJOU,
  0x80021164 INIT_CHIJOU2, 0x80021174 HOUDAI_BEFORE_INIT,
  0x80021188 HOUDAI_BEFORE
- 0x80021198 DUCT_BEFORE_INIT, 0x800211AC DUCT_BEFORE,
  0x800211B8 SPARK_BEFORE_INIT, 0x800211CC SPARK_BEFORE,
  0x800211DC SPARKBIT_INIT, 0x800211EC SPARKBIT,
  0x800211F8 SPARKBIT_HAKAI
- 0x80021208 VICTORY_INIT, 0x80021218 VICTORY_SET2..0x80021258 VICTORY_SET6
- 0x80021268 DEFEAT_INIT, 0x80021274 DEFEAT_SET2, 0x80021280 DEFEAT_SET3,
  0x8002128C DEFEAT_SET4, 0x80021298 DEFEAT_SET5, 0x800212A4 DEFEAT_SET6
- 0x800212B0 DEAD_END, 0x800212BC DEAD_INIT, 0x800212C8 DEAD_SET2,
  0x800212D4 DEAD_FLASH, 0x800212E0 DEAD_FLASH2, 0x800212EC DEAD_SET3..
  0x80021334 DEAD_SET9
- 0x80021340 INIT_SEQUENCE, 0x80021350 MAIN_SEQUENCE,
  0x80021360 WAIT_FOR_START (pass 90's sanity anchor), then the
  SPACE-PREFIXED phase-arm labels 0x80021384 " WAIT_STEP0",
  0x80021390 " WAIT_STEP1", 0x8002139C " WAIT_STEP2",
  0x800213A8 " WAIT_START_SW", 0x800213B8 " WAIT_DEPARTURE",
  0x800213C8 " NEXT_SEQUENCE" (the leading space = the phase arms
  continue the state label's line in the scraped trace),
  0x800213D8 the entry_mode format, 0x80021400 WAIT_FOR_RESTART,
  0x80021438..0x8002148C STAR_MODE0..7, 0x800214B8 "Over flow FOBJ packet!"

The beacon census: every label carries EXACTLY two code references — the
`lui %hi` + `addiu %lo` pair feeding its one append site — all inside the
single unit file asm/g3_jp/nonmatchings/func_80033C44.s, one enclosing
function per label (the pass-94 one-beacon pattern extends to the whole
corpus, 48+ labels, including every enemy-event label). The decisive
table-home negative: scanning the ENTIRE retail image for each label VA as
a 4-byte word finds **0 hits across 81 string starts** — no pointer table
holds any label; the strings are composed exclusively at their beacon
sites. So the DEFEAT family's "table home" question was really two
questions: the STRING home (the data_80020000 rows, closed above) and the
DISPATCH home (the function-pointer table below — the labels never appear
in it; only the emitter ADDRESSES do).

## 3. The two-level event dispatch table

- **Outer index D_8008AEDC** (12 word entries): pointers to the 12 group
  lists. Span 12 x 4 = 0x30 bytes, ending exactly at D_8008AF0C.
- **Inner lists** (all inside data_80080048.data.s): group 0 D_8008ADE4
  (5), group 1 D_8008ADF8 (3), group 2 D_8008AE04 (7), group 3
  D_8008AE20 (7), group 4 D_8008AE3C (6), group 5 D_8008AE54 (3), group 6
  D_8008AE60 (3), group 7 D_8008AE6C (3), group 8 D_8008AE78 (4), group 9
  D_8008AE88 (6, the VICTORY chain), group 10 D_8008AEA0 (6, the DEFEAT
  chain), group 11 D_8008AEB8 (9, the DEAD chain) — 62 stage handlers in
  all. Groups 0-8 are the enemy-event script chains (their stage handlers
  are the work functions beaconing the KICHI/HAMM/DOL/HOUDAI/DUCT/SPARK
  labels); groups 9/10/11 are the end-of-mission chains.
- **True-entry artifact**: three slots hold raw words aimed INSIDE a census
  row, +0x10 past the row start — group 1 entry 0 = 0x80040840, group 9
  entry 5 = 0x80041EE0 (VICTORY_SET6), group 10 entry 0 = 0x80042064
  (DEFEAT_INIT). The census rows func_80041ED0/func_80042054 each open
  with a four-instruction `lw ra; nop; jr ra; addiu sp, 0x18` stub (the
  previous row's epilogue absorbed by the extractor's row boundary); the
  table points at the compiler's true function entry, +0x10 in. Relevant
  to the 43-swarm lane's row-boundary questions: the pointer table is the
  ground truth for true entry points.
- **The dispatcher func_800404D8 (0x3C)**: `v1 = lh D_800ABE94; v0 = lh
  D_800AC43C; at = D_8008AEDC + (v1 << 2); v1 = *at; v0 = v1 + (v0 << 2);
  jalr *(v0)` — exactly `outer[ABE94][AC43C]()`. Its only static entrant
  is func_80040460's gate (three guard branches).

## 4. The gate — func_80040460 and the game-over trigger

func_80040460 (0x78; jal func_80040460 at 0x80042A60 inside MAIN_SEQUENCE
func_80042A20, confirming pass 90's work-arm reading):
1. `jal func_8002F1F4` (probe); non-zero -> return (the epilogue tail
   func_80040514).
2. `ABD7C += 2` (a per-tick counter the arm ticks).
3. The gate: `AC4AC != 0` -> dispatcher; else `ABE94 >= 9` -> dispatcher;
   else `AC2B4 > 0` -> dispatcher; **else `jal func_800423C0` (DEAD_END)
   and return**.
4. Dispatcher call (the normal path).

DEAD_END (func_800423C0, 0x54): beacon "DEAD_END"; `AC2B4 = -1`;
**`ABE94 = 0xB (11)`** (the DEAD group); `ABFC4 = 2`; `jal func_80042414`
(DEAD_INIT, direct). After this the gate's `ABE94 >= 9` branch always
takes the dispatcher — the DEAD chain owns the step selector until its
exit. DEFEAT_INIT also writes `ABFC4 = 2` (pass 90's config cell — both
end-of-mission chains run under config 2).

## 5. The DEFEAT chain, stage by stage (group 10)

DEFEAT_INIT (true entry 0x80042064, row func_80042054 0x98; beacon
"DEFEAT_INIT"): `ABF4C++` (an init counter); `ABFEC = 0x302 (770)`;
`AC2B4 = -1`; `ABFC4 = 2`; `AC494 = 0`; `ABFAC = 0x38 (56)` +
`jal func_8004525C(0x38)`; `AC43C = 1` (hand the step to SET2).

The helpers (both in the func_80044B4C.s unit):
- **func_8004525C(a0)** (0x30) = THE TIMER-ARM: `AC51C = a0; AC3DC = 0;
  jal func_800452AC` — a0 is the duration, AC3DC the elapsed counter,
  AC51C the target. The stages' `ABFAC = N` immediately before the call
  makes D_800ABFAC a mirror of the armed duration.
- **func_8004528C()** (0x20) = NOT a predicate: `AC3DC++; return -1` (the
  -1 rides the delay slot, unconditional). Every `bnez v0` on it is
  ALWAYS TAKEN — DEFEAT_SET2/SET4's fall-through arms (jal func_80040524,
  the `ori 0x4F; addiu -1` 78-leaf) are dead arms under the linked build.

DEFEAT_SET2 (func_800420EC, 0x38): beacon; func_8004528C() (always -1);
the always-taken arm func_80042124 (0x48): `jal func_80044AC0`; `ABFAC =
0x27 (39)` + `func_8004525C(39)`; `ABE7C = 0x2C (44)`; `AC494 = 1`;
`AC43C++`.

DEFEAT_SET3 (func_8004217C, 0x48) = THE WAITING STAGE: beacon; read
`ABE7C`, store `ABE7C - 1`; if the PRE-decrement value was non-zero ->
`jal func_800424EC` (DEAD_FLASH — the flashing effect tick is REUSED as
the defeat wait's per-tick body) and return WITHOUT advancing; on expiry
-> func_800421C4 (0x48): `ABEB4 = 0; AC06C = 0; jal func_80044A6C` (the
123-row x 0xAC work-table zero, pass 90's mode-0 tail); `ABE74 = 0;
AC1CC = 1; AC09C = 0; AC43C++`.

DEFEAT_SET4 (func_8004221C, 0x38): beacon; func_8004528C(); the
always-taken arm func_80042254 (0x24, v1 = 0xF rides the bnez delay
slot): `ABE7C = 0xF (15)`; `AC43C++`; `jal func_80042288` (SET5, direct).

DEFEAT_SET5 (func_80042288, 0x60) = THE DRAIN-WAIT: beacon; `v0 = ABE7C;
sltiu v0, 5`; `v0 = lw 0x784($gp)` (= D_800AB9F0, a gp-reach cell); if
`ABE7C >= 5 || pool != 0` -> func_800422E8 (the countdown tail); else
`ABFAC = 0x35 (53)` + `func_8004525C(53)` + `pool++` (no step advance —
the stage waits).

func_800422E8 (0x64, SET5's shared tail): read `ABE7C`, store
`ABE7C - 1`; while the PRE value is non-zero -> return (delay slot
`v1 = 0x307`); on expiry: `AC1CC = 0; ABFEC = 0x307 (775); ABFAC = 0x25
(37); ABE7C = 0x176 (374); AC43C++; jal func_8004235C` (SET6, direct).

DEFEAT_SET6 (func_8004235C, 0x54; pass 90's emitter): beacon "DEFEAT_SET6";
read `ABE7C`, store `ABE7C - 1`; while running -> return; on expiry:
**`ABE94 = 0` + `AC5AC++`** — pass 90's reading confirmed, now with the
mechanism: the event selector resets to group 0 and the master-loop state
cell (the D_8008AF1C[AC5AC & 7] index, pass 90) bumps to its next state.
The chain is a per-tick SCRIPT: one stage per dispatcher tick, each stage
either passes the step (INIT/SET2/SET4 advance immediately) or WAITS on
its timer (SET3 on ABE7C, SET5 on ABE7C/pool, SET6 on ABE7C) until expiry
advances the step.

## 6. The game-over entry circuit (above the table)

- **func_80041F18 (0x78) = the defeat countdown state.** Per tick:
  `ABE7C--`; while `ABE7C >= 2` -> `beqz` to func_80041F90 (the
  while-running arm). On expiry: `v1 = lhu D_800AC124`; `ABE94 = 0`;
  `ABFEC = 0`; `AC2B4 = AC394 = AC484 = v1`; `AC5AC++`; `jal
  func_800477A8` (shared: the HUD unit's func_80047744 calls the same
  helper — the results-commit side); `j func_80042054` (DEFEAT_INIT,
  direct).
- **func_80041F90 (0x3C)**: `v0 = lh AC47C`; non-zero -> straight to
  DEFEAT_INIT (the re-entry latch); else `AC2B4 > 0` -> func_80041FCC
  (the drain), delay slot computing `AC2B4 - 0x28`; else `AC47C = 1` ->
  DEFEAT_INIT.
- **func_80041FCC (0x58) = the fleet-pool drain.** `v1 = lw 0x780($gp)`
  (= D_800AB9EC, the gp-reach pool); store the caller's `AC2B4 - 0x28
  (40)` into AC2B4 (the drain step); `pool += 0x28`; if
  `pool < 0x64 (100)` -> DEFEAT_INIT; else `pool -= 0x3C (60)` and the
  spawn arm: `a0 = a1 = 0; v0 = lh AC164; a3 = lw AC17C; v1 = D_80147530;
  at = D_8008AF0C + (v0 << 1)` — **D_8008AF0C = the per-difficulty shorts
  table [0x0000, 0x003C, 0x001E, 0x0014, 0x000F, 0x000C, 0x000A, 0x0000]**
  indexed by AC164 (60/30/20/15/12/10 for AC164 = 1..6, zero at 0 and 7).
- The entry arms' reachability closes: func_80041F18's only static
  entrant is VICTORY_SET6's row tail (`beqz $v0, func_80041F18` at
  0x80041F08 — the victory chain's last stage flows into the game-over
  countdown arm); func_80041F90 is func_80041F18's own while-running
  branch; func_80041FCC is func_80041F90's drain branch. No other static
  references, no raw words, no masked jal/j words (the pass-93 masked
  scan class, now applied and empty — these arms are branch/fallthrough
  reached, unlike the master-loop entry).
- The master-loop state table itself pinned while here: **D_8008AF1C** =
  [func_800246B0, func_800246D0, func_80042E10, func_800429B8,
  func_80042A20, func_80043828, func_80042E08, func_80042E08] — pass 90's
  eight states, matching the AC5AC & 7 dispatch.

## 7. What this changes in the books

- Pass 90's DEFEAT_SET6 open ("no table home — open") closes: string home
  = the data_80020000 .asciz rows; dispatch home = D_8008AEA0 group 10 of
  the two-level table; label strings appear in NO pointer table (81
  starts, 0 word hits).
- Pass 91's "function-pointer-dispatched (no direct caller)" open for
  this family closes mechanically: the dispatcher is func_800404D8, the
  selectors ABE94 (group) and AC43C (step). The three reset-cluster
  functions func_800447A8/80044A18/80044950 remain zero-referenced in
  every scanned form — their dispatch is NOT this table (none of the 62
  slots holds them) — that open stays open, now with sharper bounds.
- The fire-40/41 Next (1) head item closes; the remaining opens from that
  list (the func_8004402C per-row draw arms, AC02C's 0x800435D8 arm, the
  trace-buffer gate polarity, the D_800AB26C setters, main()'s body and
  the post-loop calls) are untouched by this pass.
- New pins for the census lanes: the three raw-word true entries
  (0x80040840/0x80041EE0/0x80042064) as the pointer-table ground truth
  for row-boundary work; the DEAD_FLASH/DEAD_FLASH2 helpers are NOT table
  stages (sub-ticks); the pass-94 channel-role map's channel-2 region
  (the work functions) is exactly the 62-stage table's handler body
  (minus the emitters' own beacons, which the map already carried).

## 8. Open (honest)

- Groups 0-8's stage-by-stage semantics (the enemy-event scripts — the
  same one-stage-per-tick model should reproduce; not decoded this pass).
- func_800452AC's body (the timer-start tail), func_80044AC0's body, and
  the exact role split AC2B4 (drained by 40/tick) vs D_800AB9EC (the
  +40/-60 pool) vs AC124 (the countdown-commit copy source).
- The pool's initial value and its full writer set (0x784($gp) =
  D_800AB9F0 and 0x780($gp) = D_800AB9EC both appear here; the gp channel
  census (31 refs) does not yet split them).
- The master-loop timing of the two AC5AC bumps (DEFEAT_SET6's expiry vs
  func_80041F18's commit) relative to the D_8008AF1C states.
