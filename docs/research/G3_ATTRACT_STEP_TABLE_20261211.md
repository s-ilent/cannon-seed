# R1 pass 47 — the attract step table decoded: D_8008AEDC is a
# 12-scene x 62-step 2-D jump table whose every step names its own
# script (the nine stage families in INIT/BEFORE/FAIL/SUCS grammar,
# then VICTORY/DEFEAT/DEAD rows), reached through the mode-handler
# vector D_8008AF1C slot 4 -> func_80042A20 ("MAIN_SEQUENCE" build,
# hold gate D_800ABF9C) -> func_80040460 (+2 tick, three-way gate) ->
# func_800404D8's jalr; D_8008AF0C is the paired per-mode halfword
# table

Date: 2026-12-11 (window cron-202612110610, job 540513's twenty-seventh
fire). Scope: g3_jp data row data_80080048.data.s (D_8008ADE4..D_8008AF3C)
and data_80020000.data.s (the step script strings), the dispatcher row
func_80033C44.s (chunks func_80040460/func_800404D8/func_80042A20 and the
62 step chunks func_8004053C..func_8004293C), and the mode-handler vector
banked in the 2026-11-25 absent-commands note. Docs only; zero source,
YAML, asm or oracle change; zero renames; zero curated banks. EU
untouched this pass (residue).

## The question this pass closes

Worklog next-question (1) of window cron-202612102210 — **the
D_8008AEDC step table's shape (scenes x steps) and func_800404D8's
caller**.

**Verdict: D_8008AEDC is a 12-entry table of per-scene step-row
pointers covering 62 step chunks total, and the timeline is ticked by
a four-link chain rooted in the banked mode-handler vector.** The
scene axis is pass 40's D_800ABE94 checkpoint counter, the step axis
is pass 46's D_800AC43C per-scene step index.

## 1. The table (all rows read from the data row)

`D_8008AEDC` (12 words, 0x8008AEDC..0x8008AEB8) points at 12 adjacent
row spans; row k spans [row[k], row[k+1]) with the last ending at the
table itself:

| scene | row base | steps | step chunks (in order) |
| --- | --- | --- | --- |
| 0 | D_8008ADE4 | 5 | func_8004053C, func_800405F0, func_80040668, func_80040704, func_80040798 |
| 1 | D_8008ADF8 | 3 | 0x80040840, func_800408A8, func_80040934 |
| 2 | D_8008AE04 | 7 | func_800409A0, func_800409FC, func_80040A88, func_80040B64, func_80040C04, func_80040CE8, func_80040D60 |
| 3 | D_8008AE20 | 7 | func_80040DCC, func_80040E28, func_80040EB4, func_80040F80, func_80041024, func_8004110C, func_80041184 |
| 4 | D_8008AE3C | 6 | func_800411F0, func_8004124C, func_800412D8, func_800413A4, func_800414A0, func_80041510 |
| 5 | D_8008AE54 | 3 | func_8004157C, func_800415D8, func_8004165C |
| 6 | D_8008AE60 | 3 | func_800416C8, func_80041724, func_800417B0 |
| 7 | D_8008AE6C | 3 | func_8004181C, func_80041878, func_80041904 |
| 8 | D_8008AE78 | 4 | func_80041968, func_800419D0, func_80041A50, func_80041AB0 |
| 9 | D_8008AE88 | 6 | func_80041C08, func_80041C88, func_80041D0C, func_80041DA0, func_80041E10, 0x80041EE0 |
| 10 | D_8008AEA0 | 6 | 0x80042064, func_800420EC, func_8004217C, func_8004221C, func_80042288, func_8004235C |
| 11 | D_8008AEB8 | 9 | func_80042414, func_80042470, func_80042594, func_80042610, func_800426C4, func_80042770, func_800427E0, func_80042858, func_8004293C |

Row extents: 5+3+7+7+6+3+3+3+4+6+6+9 = **62 steps**. The three raw
hex entries are real chunk prologues (`addiu sp, -0x18` at
0x80040840 / 0x80041EE0 / 0x80042064) — unnamed nonmatching blocks
inside the giant dispatcher row, not mid-function entries.

Landmarks against the banked corpus: row 8 carries the SPARKBIT pair
(func_80041A50 = pass 43's DEFEAT-block opener per its erratum
neighbourhood; the note's func_80041A50..func_8004293C block = rows
8..11 exactly), row 9 opens with func_80041C08 (the sole VICTORY_INIT
caller per pass 43's erratum), row 11 ends with func_80042858 (the
banked script ticker) and func_8004293C (pass 43's defeat-block end).

## 2. Every step names its script (the pass-43 grammar generalized)

All 62 step chunks call the filename builder `func_80022DE0` with a
literal name (data_80020000.data.s), the pass-43 corpus grammar now
covering the WHOLE timeline:

- **Row 0 (HASSHIN/WARP)**: INIT_HASSHIN, [D_800AB9BC], HASSHIN2,
  HASSHIN3, WARP_CHU.
- **Row 1 (WARP_AFTER)**: WARP_AFTER_INIT, WARP_AFTER, WARP_AFTER2.
- **Row 2 (KICHI)**: KICHI_BEFORE_INIT, KICHI_BEFORE, KICHIKUN,
  KICHI_FAIL1, KICHI_FAIL2, KICHI_SUCS, KICHI_SUCS2.
- **Row 3 (HAMM)**: HAMM_BEFORE_INIT, HAMM_BEFORE, HAMMERHEAD,
  HAMM_FAIL1, HAMM_FAIL2, HAMM_SUCS, HAMM_SUCS2.
- **Row 4 (DOL)**: DOL_BEFORE_INIT, DOL_BEFORE, [D_800AB9CC],
  DOL_FAIL1, DOL_SUCS, DOL_SUCS2.
- **Row 5 (CHIJOU)**: INIT_CHIJOU, INIT_CHIJOU2, [D_800AB9D4].
- **Row 6 (HOUDAI)**: HOUDAI_BEFORE_INIT, HOUDAI_BEFORE,
  [D_800AB9DC].
- **Row 7 (DUCT)**: DUCT_BEFORE_INIT, DUCT_BEFORE, [D_800AB9E4].
- **Row 8 (SPARK)**: SPARK_BEFORE_INIT, SPARK_BEFORE, SPARKBIT_INIT,
  SPARKBIT.
- **Row 9 (VICTORY)**: VICTORY_INIT, VICTORY_SET2..6.
- **Row 10 (DEFEAT)**: DEFEAT_INIT, DEFEAT_SET2..6.
- **Row 11 (DEAD)**: DEAD_INIT, DEAD_SET2..9.

The bracketed steps build their names from five adjacent literal
strings at the band edge (data row 78869..78915): D_800AB9BC =
"HASSHIN", D_800AB9C4 = " BUNKI", D_800AB9CC = "DOLDOVA",
D_800AB9D4 = "CHIJOU", D_800AB9DC = "HOUDAI", D_800AB9E4 = "DUCT" —
the bare stage-name scripts for the rows' middle steps. This RESOLVES
pass 43's residue (b) ("the AB-page stage-name site contexts"): those
sites are the middle steps' script names, not a separate corpus.

## 3. The tick chain (mode vector slot 4 -> the timeline)

`func_800404D8` (the pass-46 step dispatcher) has zero direct callers
— it is reached through a three-branch gate inside **func_80040460**
(0x80040460, the tick driver):

1. `jal func_8002F1F4`; nonzero -> exit (func_80040514 tail).
2. `D_800ABD7C += 2` every tick (the +2 free-run shape of the banked
   script-clock family).
3. Three-way gate into the dispatcher: `lh D_800AC4AC != 0` (the
   attract-run active flag) OR scene counter `D_800ABE94 >= 9`
   (`sltiu` against 9 — **the outcome rows 9/10/11 run ungated**) OR
   `lh D_800AC2B4 > 0`; else `jal func_800423C0` (the alternate path)
   and exit.

`func_80040460` is jal'd from **func_80042A20** (0x80042A60, delay slot
`s0 = 1`) — and func_80042A20 is reached through the DATA side:
`.word func_80042A20` sits at **D_8008AF2C = the banked 8-slot
mode-handler vector D_8008AF1C's SLOT 4** (the func_80042C90
dispatcher's vector: slot 0 func_800246B0, slot 1 func_800246D0,
slot 2 func_80042E10, slot 3 func_800429B8, slot 4 func_80042A20,
slot 5 func_80043828, slots 6/7 the empty func_80042E08). The 2026-11-22
mode-sequence atlas's 8-slot dispatch and the 2026-11-25 absent-commands
note's vector are the same table: **the attract/main-sequence mode is
slot 4**.

`func_80042A20` per tick: `jal func_80022D9C("MAIN_SEQUENCE")` (the
master script name, D_80021350), clears bit 0x10 of D_800ABEDC, then
`lh D_800ABF9C` — nonzero -> skip the tick driver (a hold flag;
the same cell the banked producer note reads as the destruction-effect
constant selector — a dual-role flag cell) — else tick the timeline
and fall into **func_80042A78**, the pass-45 per-tick orchestrator
(sweeper double-walk + laser walk). The attract timeline and the FOBJ
machinery are one per-tick body: mode slot 4 ->
MAIN_SEQUENCE -> step timeline -> orchestrator.

**D_8008AF0C** = the vector's paired halfword table
{0x0000, 0x003C, 0x001E, 0x0014, 0x000F, 0x000C, 0x000A, 0x0000}
(0/60/30/20/15/12/10/0) — a per-mode numeric parameter (shape matches
tick-rate or delay tables; the consumer is residue).

## 4. Verified vs inferred

Verified (read from the data row and the split chunks): all 12 row
bases and 62 step entries; the three raw entries' prologues; all 62
chunks' func_80022DE0 call sites with their literal names (regex-
captured from the chunk bodies; the five bracketed steps' names from
the D_800AB9xx literals); func_80040460's full body; the three-branch
gate arithmetic; func_800404D8's zero-caller status; the D_8008AF2C
vector slot; func_80042A20's body and its zero-caller status; the
D_8008AF0C halfwords. Inferred (flagged): the scene-row names
(HASSHIN/WARP/KICHI/HAMM/DOL/CHIJOU/HOUDAI/DUCT/SPARK/VICTORY/DEFEAT/
DEAD) are read from the script strings each row's steps build — the
game names no scene axis explicitly; "hold flag" for D_800ABF9C and
"tick-rate table" for D_8008AF0C are behavioral readings; the
scene-advance mechanics (which step advances D_800ABE94 and resets
D_800AC43C — the row-final/reset-shape chunks func_80040830/func_80040BB0/
func_80040C90 and their per-row twins are the candidates) are not
pinned this pass.

## 5. Next specific questions

1. The scene-advance mechanics: which chunk advances D_800ABE94 /
   resets D_800AC43C per row (the reset-shape chunks at row ends are
   the candidates; the launcher's attract-restart zero already banked).
2. func_800423C0's alternate path (what runs when the timeline is not
   gated on: scene < 9 and D_800AC2B4 <= 0 and D_800AC4AC == 0).
3. D_800AC2B4's writer (the gate cell's producer) and D_800AC4AC's
   writers (the attract-run flag's set/clear sites).
4. D_8008AF0C's consumer (which of the mode-vector slots reads its
   halfword).
5. The EU twin of the whole chain (vector, step table, tick driver)
   at the shifted VAs.
6. " BUNKI"'s consumer (the six-letter suffix at D_800AB9C4 — branch
   marker; which builder concatenates it).
