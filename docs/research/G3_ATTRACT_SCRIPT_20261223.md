# R1 pass 135 — THE ATTRACT SCRIPT: the 2D step machine, the scene
# queue by name, and the milestone ladder's full program.

Follows pass 134 (the motion channels).  This pass closes pass 134's
Next (2) — "the milestone ladder's full program: the 25 thresholds'
per-site semantics (which cell each stamps, which scene each
dispatches) — the attract sequence's script, readable offline" — and
it is: the whole attract sequence is a NAMED-SCENE SCRIPT readable
from the committed corpus, no disc needed.

CENSUS SURFACE NOTE: unchanged (baselines woven-era 0/8 MATCH — the
documented rollback; links 404 day ~67).  Banked tool:
scripts/pass135_attract_script.py (read-only, exit 0, 78 facts;
sections A the 12-row script table, B the scene-name strings, C the
59 step-function programs, D the state/step cell writer census,
E the machine head + the walk table).

## 1. The step machine — script_table[state][step]()

**func_800404D8 is the machine**: `v1 = D_8008AEDC[D_800ABE94]` (the
state row pointer), `v0 = row[D_800AC43C]` (the step function
pointer), `jalr $v0`.  A double-indexed jump table — the attract
sequence is a STATE x STEP program:

- **D_800ABE94** = the STATE cell (36 writers / 27 readers in g3_jp);
- **D_800AC43C** = the STEP cell (68 writers / 40 readers).

The machine head **func_80040460** gates the advance: it bumps
D_800ABD7C (+2), and when the state >= 9 (`sltiu 0x9`) and
D_800AC2B4 > 0 it calls **func_800423C0** — the DEFEAT→DEAD arm (the
same function pass 134 found stamping phase 2 + state 0xB).  Its
other callee is func_8002F1F4.  func_800404D8 itself has no named jal
callers — reached through the walk-tick chain (the same dispatcher-gap
class; the machine runs inside the per-tick walk).

## 2. The script table D_8008AEDC — 12 states, 59 steps

| state row | steps | step functions (in order) |
|---|---|---|
| D_8008ADE4 (0) | 5 | func_8004053C, func_800405F0, func_80040668, func_80040704, func_80040798 |
| D_8008ADF8 (1) | 2 | func_800408A8, func_80040934 |
| D_8008AE04 (2) | 7 | func_800409A0, func_800409FC, func_80040A88, func_80040B64, func_80040C04, func_80040CE8, func_80040D60 |
| D_8008AE20 (3) | 7 | func_80040DCC, func_80040E28, func_80040EB4, func_80040F80, func_80041024, func_8004110C, func_80041184 |
| D_8008AE3C (4) | 6 | func_800411F0, func_8004124C, func_800412D8, func_800413A4, func_800414A0, func_80041510 |
| D_8008AE54 (5) | 3 | func_8004157C, func_800415D8, func_8004165C |
| D_8008AE60 (6) | 3 | func_800416C8, func_80041724, func_800417B0 |
| D_8008AE6C (7) | 3 | func_8004181C, func_80041878, func_80041904 |
| D_8008AE78 (8) | 4 | func_80041968, func_800419D0, func_80041A50, func_80041AB0 |
| D_8008AE88 (9) | 5 | func_80041C08, func_80041C88, func_80041D0C, func_80041DA0, func_80041E10 |
| D_8008AEA0 (10) | 5 | func_800420EC, func_8004217C, func_8004221C, func_80042288, func_8004235C |
| D_8008AEB8 (11) | 9 | func_80042414, func_80042470, func_80042594, func_80042610, func_800426C4, func_80042770, func_800427E0, func_80042858, func_8004293C |

## 3. The scene dispatcher — func_80022DE0 builds a scene QUEUE BY NAME

func_80022DE0(a0) is two strcat calls: `strcat(D_800CD3E4, a0)` then
`strcat(D_800CD3E4, D_800AB280)` where **D_800AB280 = " " (a single
space)**.  Every step dispatches a named scene by appending
`"SCENE_NAME "` into the buffer D_800CD3E4 — a space-separated scene
REQUEST QUEUE, consumed by whatever drains D_800CD3E4 (behind the
handoff, like pass 133's receiver hunt; the drain consumer stays
OPEN).

The scene names are the attract sequence's actual program (script
section C; the names are .asciz dlabels in the data row — g3_jp
D_80021004 = "WARP_CHU" etc.):

| state | scenes in step order (g3_jp names) |
|---|---|
| 0 | INIT_HASSHIN, HASSHIN, HASSHIN2, HASSHIN3, WARP_CHU |
| 1 | WARP_AFTER, WARP_AFTER2 |
| 2 | KICHI_BEFORE_INIT, KICHI_BEFORE, KICHIKUN, KICHI_FAIL1, KICHI_FAIL2, KICHI_SUCS, KICHI_SUCS2 |
| 3 | HAMM_BEFORE_INIT, HAMM_BEFORE, HAMMERHEAD, HAMM_FAIL1, HAMM_FAIL2, HAMM_SUCS, HAMM_SUCS2 |
| 4 | DOL_BEFORE_INIT, DOL_BEFORE, DOLDOVA, DOL_FAIL1, DOL_SUCS, DOL_SUCS2 |
| 5 | INIT_CHIJOU, INIT_CHIJOU2, CHIJOU |
| 6 | HOUDAI_BEFORE_INIT, HOUDAI_BEFORE, HOUDAI |
| 7 | DUCT_BEFORE_INIT, DUCT_BEFORE, (empty-name dispatch at func_80041904) |
| 8 | SPARK_BEFORE_INIT, SPARK_BEFORE, SPARKBIT_INIT, SPARKBIT |
| 9 | VICTORY_INIT, VICTORY_SET2..5 |
| 10 | DEFEAT_SET2..6 |
| 11 | DEAD_INIT, DEAD_SET2..9 |

(HASSHIN = 発進 launch; KICHIKUN the mascot segment; HAMMERHEAD/
DOLDOVA = the stage names; CHIJOU = 地上 ground; HOUDAI = 砲台 gun
battery; the VICTORY/DEFEAT/DEAD rows are the ending reels.  The
attract mode PLAYS THE GAME: a scripted demo campaign with per-stage
intro/play/fail/success beats and three endings.)

Cross-reference with pass 134's phase cell: **state 9 step 0
(func_80041C08) IS the phase-1 stamper** pass 134 tabled
("func_80041C08 stamps D_800ABFC4 = 1") — the phase cell advances
when the script reaches the VICTORY row.  func_800423C0 (the
DEFEAT→DEAD arm, called by the machine head) stamps phase 2 + state
0xB.  The machine IS the writer behind pass 134's phase stamps.

## 4. The move counter is the script clock — the milestone ladder's semantics

Each state-advance step carries a threshold on D_800AC16C and stamps
the state/step pair (script section C: `stamps=[('D_800AC43C',
'$v1'), ('D_800ABE94', '$v0')]` — the two cells pass 134 census'd).
The pass-134 threshold list resolves per scene:

| counter threshold | step function | scene beat |
|---|---|---|
| 338 (0x152) | func_80040798 | WARP_CHU (state 0's last step; D_800ABE74 = 2) |
| 665 (0x299) | func_80040934 | WARP_AFTER2 → advance to state 2 |
| 1155 (0x483) | func_80040A88 | KICHIKUN |
| 1217 (0x4C1) | func_80040B64 | KICHI_FAIL1 |
| 1199 (0x4AF) | func_80040D60 | KICHI_SUCS2 → advance to state 3 |
| 2171 (0x87B) | func_80040EB4 | HAMMERHEAD |
| 2301 (0x8FD) | func_80040F80 | HAMM_FAIL1 |
| 2282 (0x8EA) | func_80041184 | HAMM_SUCS2 → advance to state 4 |
| 4085 (0xFF5) | func_800412D8 | DOLDOVA |
| 4625 (0x1211) | func_800413A4 | DOL_FAIL1 |
| 4608 (0x1200) | func_80041510 | DOL_SUCS2 → advance to state 5 |
| 5830 (0x16C6) | func_8004165C | CHIJOU → advance to state 6 |
| 7854 (0x1EAE) | func_800417B0 | HOUDAI → advance to state 7 |
| 8618 (0x21AA) | func_80041904 | (empty-name dispatch) → advance to state 8 |
| 9988 (0x2704) | func_80041AEC | the phase-2 stamp arm (pass 134) |
| 10001 (0x2711) | func_80023384 | the pass-134 reader (mid-VICTORY gate) |

The remaining pass-134 thresholds are the **+3 twins**: func_80040AD4
(1158 = 1155+3), func_80040BB0 (1220), func_80040F00 (2174),
func_80040FCC (2304), func_80041324 (4088), func_800413F0 (4628) —
each dispatches the extra scene **" BUNKI"** (分岐, branch; g3_jp
D_800AB9C4) past its milestone and checks a per-step gate (sampled:
func_80040AD4 also tests D_800AC40C == 4 and D_800AC0B4 == 0).  The
stray 0x897 (2199, func_80031704) sits outside the script rows.  The
0x21C0 (8640) site in func_80031D44 — the spawn-API emitter pass 6
glossed as "the secondary byte budget D_800AC16C < 0x21C0" — is now
RE-ATTRIBUTED: pass 133's playrec.c ground truth names D_800AC16C
the MOVE COUNTER, so the emitter gate is a move-counter threshold
(spawns refuse past move 8640), not a byte budget — an erratum
against pass 6's gloss.  The pass-134 0x1F06 (7942) is the motion
scaler milestone — NOT a script step (the HOUDAI advance at 7854 and
the scaler at 7942 are 88 moves apart).

The ladder's shape: each stage beat plays for ~500-1600 counter
ticks; the whole scripted campaign runs counter 0 → 10001, at which
point the ending rows (VICTORY 9 / DEFEAT 10 / DEAD 11) play.

## 5. The step-advance bookkeeping

- **D_800AC43C (step)**: 68 writers — every step function's tail
  resets it (the row transitions stamp the NEXT state's step 0), the
  sub-steps advance it (func_80040590/func_80040628/func_800406C4/
  func_80040758...), and the INIT steps zero it (func_800409A0,
  func_80040DCC, func_800411F0, func_8004157C, func_800416C8,
  func_8004181C, func_80041968 — all stamp AC43C = 0 after clearing
  the play enable D_800AC494 = 0 and stamping D_800ABFEC/D_800ABFAC).
- **D_800ABE94 (state)**: 36 writers — the row-advance tails
  (func_80040934 → 2, func_80040D60 → 3, func_80041184 → 4,
  func_80041510 → 5, func_8004165C → 6, func_800417B0 → 7,
  func_80041904 → 8, func_80041B98/func_80041C08 → 9,
  func_80042054/func_800423C0 → 0xA/0xB) plus the reset paths
  (func_800235E0/func_80024580/func_8002465C outside the script row —
  the game-start/reset writers).
- The func_80023D78 helper (called around every scene switch) walks
  the D_800717B4 table (5106 words of path/coordinate data) — the
  attract camera/fleet path feeder.

## 6. Errata

- Pass 134's "the remaining pass-134 thresholds are the +3 twins
  (the dispatch-then-check vs check-then-dispatch ordering pair, or a
  hysteresis pair; sampled once)" — corrected: they are the BUNKI
  branch markers, a distinct program element (each dispatches
  " BUNKI" past its milestone).
- Pass 134's "the stamper func_80030838 joins the dispatcher-gap
  class" stands, but the phase-cell stamps it sat next to are now
  attributable to the script machine (func_80041B98 = row 9-adjacent,
  func_80041C08 = row 9 step 0, func_800423C0 = the machine head's
  DEAD arm) — the gap class shrinks to func_80030838 itself and the
  walk-side dispatcher chain.

## 7. Opens / Next

1. The scene-queue DRAIN: CLOSED AS A NEGATIVE (same-window
   addendum): D_800CD3E4 carries exactly THREE named sites in g3_jp —
   the two strcat writes inside func_80022DE0 and the
   `sb $zero` CLEAR that opens func_80022FE4 (the scene/level INIT
   function, which also calls func_8002DFD8 — the pass-6 comm-buffer
   consumer — and func_8002F200 over the D_8016AF20 record array) —
   and ZERO readers in the carved corpus.  The drain consumer sits
   behind the handoff (the dispatcher-gap class), same as pass 133's
   band receiver; a runbook/disc-return sweep item.  The other
   modules' twin buffers are at different addresses (no D_800CD3E4
   spelling outside g3_jp).
2. The KICHIKUN/HAMMERHEAD/DOLDOVA beat bodies: what the per-stage
   steps stage (the scene names map to the stage sequence; the
   per-step sub-gates D_800AC40C/D_800AC0B4/D_800AC59C are the
   per-beat state cells — decode on demand).
3. The func_8002F1F4 callee of the machine head (one jal, unopened).
4. The boot/menu twins of the script table (mainmenu_jp is LANE-OWNED;
   the g3_eu/g3org/mainmenu_eu twins of D_8008AEDC are located by the
   same 12-row shape if needed).
5. When disc links return: fresh-set FIRST, then runbook Phase A/B,
   then Phase D (func_8006AF70 owner-gated SKIP; func_8006AC04
   landing, then func_80067690 svm init, then the func_80084924
   cluster steps 1+6); the wave-pool re-rank and the psyq-symbol
   curation pass remain post-disc-return.
