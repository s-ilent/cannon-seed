# R1 pass 136 — THE BEAT CELLS AND THE SCENE-QUEUE TRIPLE: the
# attract machine's run gate, the walk-side beat interface, and the
# sequence.c command layer.

Follows pass 135 (the attract script).  This pass closes pass 135's
Next (2) — "the KICHIKUN/HAMMERHEAD/DOLDOVA beat bodies: what the
per-stage steps stage; the per-step sub-gates D_800AC40C/D_800AC0B4/
D_800AC59C" — and Next (3) — "the func_8002F1F4 callee of the
machine head" — and adds one structural find pass 135 did not
predict: every game module runs THREE twin strcat scene queues, not
one.

CENSUS SURFACE NOTE: unchanged (baselines woven-era 0/8 MATCH — the
documented rollback; links 404 day ~67; corpus census,
rollback-proof).  Banked tool: scripts/pass136_beat_cells.py
(read-only, exit 0, 76 facts; sections A the machine gate, B the
per-module dispatcher twins, C the first-queue command protocol, D
the beat-cell twins per module, E the beat-cell data-record scan, F
the walk-side actor census).

## 1. The machine gate — func_8002F1F4 = lw 0x108($gp)  (Next (3))

func_8002F1F4 (g3_jp 0x8002F1F4) is a pure getter: `lw $v0,
0x108($gp)` and return.  With the g3_jp gp anchor 0x800AB9E8 (pass
131: D_800AC1DC = gp+0x7F4) the cell is **0x800ABAF0**, which has
ZERO spelled references in the whole g3_jp corpus — a
gp-relative-only cell.  Its accessor family (all in the
func_8002A2DC row, four 3-insn fragments):

| function | body | jal callers (g3_jp) |
|---|---|---|
| func_8002F1D8 | `ori v0,1; sw v0,0x108(gp)` | func_80023460 @ 0x80023480 |
| func_8002F1E8 | `sw zero,0x108(gp)` | func_80023490 @ 0x800234B8, func_800235B0 @ 0x800235C4, func_800235E0 @ 0x800235F4 |
| func_8002F1F4 | `lw v0,0x108(gp)` | func_80040460 @ 0x80040468 (the machine head) |
| func_8002F200 | `lw v0,0x108(gp)` + a 0x58-frame body (the D_8016AF20 record-array walker) | func_80022FE4 @ 0x80023038 (the scene/level INIT) |

Semantics (verified from the arms): **0x800ABAF0 = the attract
machine's SUSPEND flag**.  func_80023460 (the walk-side mode arm)
parks it (`jal func_8002AD24; gp+0x0 = 1; gp+0xC = 0; set 1`) and
func_80023490/func_800235B0/func_800235E0 resume it (`jal
func_8002ACD4(D_800ABAA4)` / reset arms; clear 0).  The machine head
func_80040460's full gate order, recomputed from the asm: `jal
func_8002F1F4` → if nonzero SKIP the machine this tick (return via
func_80040514); else D_800ABD7C += 2; then run the machine
func_800404D8 only when D_800AC4AC != 0 OR state >= 9 OR
D_800AC2B4 > 0; otherwise (state < 9, AC2B4 <= 0) fire func_800423C0
(the DEFEAT→DEAD arm) and return.

## 2. THE SCENE-QUEUE TRIPLE — three strcat channels per game module

func_80022D9C (pass 135's "second dispatcher") is not a variant of
func_80022DE0 — it is one of THREE byte-identical twin builders
(two `strcat(buf, a0)` + `strcat(buf, D_800AB280)` each, D_800AB280
= the shared single-space cell).  The per-module census (section B;
the shape is compiler-deterministic, found by body shape):

| module | builders → buffers |
|---|---|
| g3_jp | func_80022D58 → D_800CCFE4; func_80022D9C → D_800CD1E4; func_80022DE0 → D_800CD3E4 |
| g3_eu | func_80022DB8 → D_800CD834; func_80022DFC → D_800CDA34; func_80022E40 → D_800CDC34 |
| g3org_jp | func_800236CC → D_800D9F18; func_80023710 → D_800DA118; func_80023754 → D_800DA318 |
| g3org_eu | func_800236E4 → D_800DA72C; func_80023728 → D_800DA92C; func_8002376C → D_800DAB2C |
| mainmenu_jp | func_80037388 → D_800D2704; func_800373CC → D_800D2904 (TWO only) |
| mainmenu_eu | func_8003732C → D_800D2F48; func_80037370 → D_800D3148; func_800373B4 → D_800D3348 |
| sces_00269 / slps_00270 | NONE (no twin-builder shape in the boots) |

Each buffer is 0x200 apart from its neighbours (0x800CCFE4/CD1E4/
CD3E4 in g3_jp).  pass 135's D_800CD3E4 drain-negative extends to
the whole family: three parallel request channels whose consumers
sit behind the handoff.  Channel roles by content (g3_jp):

- **D_800CD3E4** = the SCENE queue (pass 135: the 31 attract scene
  names; 78 jal sites).
- **D_800CD1E4** = the SEQUENCE-COMMAND queue (section 3; ten
  commands).
- **D_800CCFE4** = the THIRD channel: ~12 callers in the
  0x80046424..0x80047694 band (func_80046424/func_8004646C/
  func_8004649C/func_80046CA0/func_80046CD4/func_80046E48/
  func_80046F38/func_80046FD0/func_8004709C/func_800475B0/
  func_80047694) — the profile/record-fleet region; its protocol
  strings are not yet resolved (Next (3)).

## 3. The sequence.c command layer (the D_800CD1E4 protocol)

The ten functions feeding D_800CD1E4 (all in the
func_800429B8..func_80043828 band, AFTER the 12 script rows) each
append one command string (g3_jp names; leading space = the
WAIT/NEXT sub-commands):

| builder | command | its own side effects |
|---|---|---|
| func_800429B8 | "INIT_SEQUENCE" | clears ABEDC bit 0x8; jal func_80030B68 + func_80046220; AC5AC += 1 |
| func_80042A20 | "MAIN_SEQUENCE" | clears ABEDC bit 0x10; if the ABF9C preset == 0, jal func_80040460 (runs the machine head DIRECTLY) |
| func_80042E10 | "WAIT_FOR_START" | clears ABEDC bit 0x4; ABE7C -= 1; tests AC4DC/AC164 |
| func_80042F18 | " WAIT_STEP0" | stamps ABFEC = 0x201; jal func_80044738 (an AC0B4 clearer); clears AC17C/AC164; AC02C = 0x1D0; AC5A4 = 0x30; ABE7C = 0 |
| func_80043040 | " WAIT_STEP1" | jal func_8004528C + func_8004525C |
| func_800430A4 | " WAIT_STEP2" | stamps ABFEC; jal func_8004528C + func_8004525C |
| func_80043130 | " WAIT_START_SW" | — |
| func_8004323C | " WAIT_DEPARTURE" | jal func_80043354 |
| func_80043290 | " NEXT_SEQUENCE" | AC59C = 8; clears AC02C/AC5A4; ABFEC = 0x304; primes the D_80147540 record with a0=0, a1=2, a2=1, a3=3 |
| func_80043828 | "WAIT_FOR_RESTART" | jal func_80043930/func_80043B5C/func_80043BDC/func_80043C68/func_80043CFC/func_80043D90/func_80043E2C |

The layer NAMES ITSELF: D_800213D8 = `"Invalid entry_mode %d (in
sequence.c)\n"` — the same debug-string provenance pattern as pass
133's playrec.c.  The attract sequence = a sequence.c WAIT-state
machine (INIT_SEQUENCE → MAIN_SEQUENCE → WAIT_FOR_START →
WAIT_START_SW → WAIT_DEPARTURE → WAIT_STEP0/1/2 → NEXT_SEQUENCE →
WAIT_FOR_RESTART) driving the scene queue.

## 4. The beat cells — per-module twins and the interface semantics

Section D finds the twins by three compiler-deterministic shapes
(stamp-8: `ori v0,8` then `sh` to the cell; the BUNKI gate: `lw`
then `ori v0,4` then `beq`; the tickdown: `addiu v0,v1,-1` then `sh`
back).  Per module (game modules only; the boots have no beat
machinery — sces/slps show none of the three shapes):

| module | beat timer (stamp-8 + tickdown) | outcome cell (lw==4) | timer actors (tickdown) |
|---|---|---|---|
| g3_jp | D_800AC59C | D_800AC40C (+ D_800AC37C by func_8003F2D8; 0x80097604 by func_8004E07C — a different subsystem) | func_800231D8 (the beat tick) |
| g3_eu | D_800ACDEC | D_800ACC5C (gate actor func_8004073C = the EU BUNKI twin) | func_80023238 |
| g3org_jp | D_800B94D0 | D_800B9340 (gate actor func_8003DFE8) | func_80023BB4 |
| g3org_eu | D_800B9CE4 | D_800B9B54 (gate actor func_8003DC08) | func_80023BCC |
| mainmenu_jp | D_800CA6AC (stamps) / D_800C9F7C (tickdowns) | D_800CA484 / D_800CA514 | (the menu's own countdown families) |
| mainmenu_eu | D_800CAEF0 / D_800CA7C0 | D_800CAD58 | |

Stamp-8 actors (g3_jp): the six stage steps func_80040A88
(KICHIKUN), func_80040B64 (KICHI_FAIL1), func_80040EB4
(HAMMERHEAD), func_80040F80 (HAMM_FAIL1), func_800412D8 (DOLDOVA),
func_800413A4 (DOL_FAIL1) + the starter func_80043290.  Ending-row
countdowns are separate cells (g3_jp D_800ABE7C ticked by the
state-9/10/11 step twins func_8004217C..func_8004293C; D_800ABE4C by
func_800236F8).

Interface semantics (g3_jp, verified at insn level):

1. **D_800AC59C = the beat grace timer.**  The script stamps it to 8
   when a stage milestone passes and it was zero
   (`lh; bnez skip; ori v0,8; sh`), and the beat starter stamps 8
   unconditionally.  The walk-side fragment func_800231D8 ticks it
   DOWN once per call (`lh; beqz keep; addiu v0,v1,-1; sh`).
2. **D_800AC40C = the beat OUTCOME cell** (`lw` word, tested == 4).
   ZERO carved writers in all of g3_jp (census: 0 sh/sw, 1 reader) —
   the value is produced behind the handoff (the dispatcher-gap
   class): AC40C == 4 means the demo pilot completed the beat's
   objective.
3. **D_800AC0B4 = the beat-live poll** (lh + beqz in the BUNKI gate;
   6 writers / 1 reader).  The init arms set the TRIO
   AC0B4/AC2BC/AC584: func_8002451C probes get_game_info(0xE)
   (func_80025944) — nonzero arms the trio to -1 (0xFFFF each),
   zero clears all three; func_8004053C (the attract INIT_HASSHIN
   step) clears the same trio (plus D_800AC144) when its own 0xE
   probe returns 0.  The walk-side fragment func_800318EC (a branch
   target in the 0x80031xxx entity band) stamps AC0B4 from its own
   state value and dispatches func_80034E0C((ABF9C preset > 0) * 2).
4. **The reset paths clear the cells**: func_80044738 (AC0B4),
   func_800447A8 (AC59C), func_800448E0 (AC0B4), func_80044A18
   (AC59C) — the same reset blocks pass 131 found stamping the
   freshener gate cell D_800AC1DC.

## 5. The stage program's branch mechanics (the KICHI worked example)

State 2's step chain (KICHIKUN = step 2, row D_8008AE04) resolves
the fail/success fork at the BUNKI twin func_80040AD4 (threshold
1158 = 1155+3):

- **success**: if D_800AC40C == 4 → jal func_80040C90: dispatch
  "KICHI_HAKAI" (D_80021080; 破壊 destruction), stamp ABFAC = 0x16,
  jal func_8004525C(0x16), clear the play enable D_800AC494, step
  += 3 — skipping BOTH fail steps, landing on the SUCS row.
- **fail**: elif D_800AC0B4 == 0 → step += 1 and tail-call
  func_80040B64 ("KICHI_FAIL1", threshold 1217; its own tail stamps
  AC59C = 8 the same way).
- **stall**: else (AC0B4 != 0) return — the beat is still live, the
  script waits a tick.

The fail tail func_80040BB0 stamps ABFAC = 0x17 + jal
func_8004525C(0x17) + step += 1; the SUCS transition func_80040CE8 →
func_80040D20 runs because func_8004528C ALWAYS returns -1 (its
whole body: D_800AC3DC += 1; return -1) — a one-tick transition that
bumps the D_800AC3DC progress counter and arms AC494 = 1 +
ABFAC = 0x21.  The attract "gameplay" of each stage is therefore:
the demo pilot plays the beat (the walk-side entity machine writes
AC0B4/AC40C); the script polls the two cells each tick, grants an
8-tick grace window per milestone, and routes HAKAI-on-success vs
the FAIL1/FAIL2 chain on failure.

## 6. Negatives / errata

- The g3_eu pointer records D_800837EC/D_8008380C (`.word
  0x8007CE4C; .word D_800AC0B4; .word D_800ABE3C`) were probed as a
  possible "beat descriptor table" and REFUTED: under the band's
  +0x850 JP→EU data shift the EU-0x800AC0B4 word does NOT name the
  EU beat-cell twins (EU timer = AC DEC, gate = ACC5C).  Section E
  scans all eight modules for data records whose 2nd/3rd word is a
  beat cell: ZERO in every module — no beat cell is table-driven.
- mainmenu_jp runs only TWO dispatchers (no third channel) and its
  stamp/tickdown cells differ (CA6AC vs C9F7C) — the menu's
  countdown families are its own; mainmenu_jp naming stays
  LANE-OWNED (no re-spell proposed here).
- The stamp-8/gate shapes also fire in unrelated subsystems
  (g3_jp 0x80097604 by func_8004E07C, AC37C by func_8003F2D8; sces
  0x8004E13C / slps 0x8004E4B4) — recorded as separate families, not
  beat twins.

## 7. Opens / Next

1. **Who writes D_800AC40C**: zero carved writers in g3_jp (and the
   census's other modules) — the beat outcome is produced behind the
   handoff; find the walk-side value source (the dispatcher-gap
   class; a runbook/disc-return sweep item, same as the queue
   drains).
2. **The walk-side beat lifecycle**: who CLEARS AC0B4 at beat end
   (the func_800318EC fragment stamps it; the init/reset arms set
   -1/0) and what func_80023BB8's post-expiry gp-writes block
   commits (the AC59C == 0 arm's sw s4 → 0x0/0xC/0x10($gp) sites).
3. **The third channel D_800CCFE4's protocol**: resolve the strings
   its ~12 callers in the 0x80046xxx-0x80047xxx band dispatch (the
   profile/record fleet region).
4. **The ABFAC/ABFEC/AC5AC parameter words** per beat (0x16/0x17/
   0x21; ABFEC = 0x201/0x304; AC5AC += 1 in INIT_SEQUENCE) — map
   them onto pass 124/125's profile banks.
5. When disc links return: fresh-set FIRST, then runbook Phase A/B,
   then Phase D (func_8006AF70 owner-gated SKIP; func_8006AC04
   landing, then func_80067690 svm init, then the func_80084924
   cluster steps 1+6); the wave-pool re-rank and the psyq-symbol
   curation pass remain post-disc-return.
