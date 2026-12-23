# R1 pass 134 — the motion channels: the orchestrator's per-tick
# channel updater, the quarter-sin engine, the config presets, the
# demo phase cell, and the move-counter milestone ladder.

Follows pass 133 (the playrec payload).  This pass answers Next (2)
("the 0x1F06 = 7942 bound's units + func_8003E268's t0*100/13
computation + D_800ABF1C/D_800ABF9C's consumers") and Next (3) ("the
D_800ABFC4 == 0 vs == 1 duality into the mailbox-mode atlas") from the
pass-133 worklog.

CENSUS SURFACE NOTE (this window): the sandbox baselines/ remain the
retired woven-era dumps (baseline_audit 0/8 MATCH — the documented
rollback state; a MISMATCH is not a tree regression) and the standing
disc links 404 (day ~67).  Law Zero: the census runs on the COMMITTED
ASM CORPUS (asm/<target>/nonmatchings/**/*.s), name-based matching.
Banked tool: scripts/pass134_motion_channels.py (read-only, exit 0,
~90 facts; sections A sin-engine twins + tables, B updater twins +
cell harvest, C channel-cell reference census, D preset-stamper twins,
E phase-cell writer/read census + the threshold family, F the
snapshot-cell publish-only check, G the tail field map).

## 1. The quarter-sin engine — func_80030454 = sin(a0)

The function the pass-133 tail consumers call is a fixed-point sine:

- **Input law**: a0 = 16-bit angle, 0x10000 = a full turn (360 deg).
  Quadrant = `a0 & 0xC000` (four arms: 0x0000/0x4000/0x8000/0xC000,
  selected by the head's `andi $v1, $a0, 0xC000` + the `ori 0x4000 /
  slti 0x4001` probes); the within-quadrant index =
  `(a0 & 0x3FFE) >> 1` — 8192 entries per quarter turn.
- **Table D_8008D660** (g3_jp): 8208 halfwords = 8192 quarter-sin
  entries + a 0x7FFF plateau tail (16 words), values 0x0000 rising to
  0x8000 — **1.15 fixed point, 0x8000 = 1.0**.  Spot checks:
  v[1024] = 0x18F7 = 6391 ≈ sin(pi/16)·2^15 = 6393,
  v[2048] = 0x30FA = 12538 ≈ sin(pi/8)·2^15 = 12540,
  v[4096] = 0x5A80 = 23168 ≈ sin(pi/4)·2^15 = 23170 — the table is a
  true quarter-sine (within 2 LSB over the quarter turn), not a
  polynomial approximation.
- **Scale of use**: 91 jal callers in g3_jp (the corpus-wide motion/
  rotation helper); every caller passes an angle halfword.

Per-module twins (all six game/menu modules carry the engine):

| module | sin twin | table | jal callers |
|---|---|---|---|
| g3_jp | func_80030454 | D_8008D660 | 91 |
| g3_eu | func_800300BC | D_8008DE78 | 91 |
| g3org_jp | func_8003158C | D_8009A3A8 | 0 (code-as-data call sites — the pass-131/132 pattern) |
| g3org_eu | func_800311B4 | D_8009AB84 | 72 |
| mainmenu_jp | func_80042574 | (body-harvest unverified; content census found NO 8192-entry 1.15 table — its table differs, unverified) | 0 |
| mainmenu_eu | func_800421E4 | D_800AB6E4 | 91 |
| sces_00269 / slps_00270 | not found (the boots carry neither the mask+probe signature nor the table) | — | — |

The table addresses shift per module (g3_eu +0x818, g3org_jp +0xCD48,
g3org_eu +0xD524, mainmenu_eu +0x1E084 from g3_jp) — data-band shifts
are NOT uniform across bands; per-item addresses only.

## 2. The channel updater func_8003E268 (the orchestrator's first call)

Caller map: exactly ONE named caller in g3_jp — `jal func_8003E268` at
0x80042A80, the first body line of the per-tick orchestrator
func_80042A78 immediately after it stamps the play-enable cell
D_800AC29C = 1 (pass 131/132's orchestrator).  The channel update is
the FIRST work the orchestrator does each tick.

Body decode (g3_jp; the six split units func_8003E268 / 8003E2E4 /
8003E2FC / 8003E324 / 8003E33C / 8003E364 / 8003E37C / 8003E388 /
8003E3BC are one logical function broken by the div-zero guard
convention):

1. `lhu D_800AC16C` (the move counter) → `sh D_800ABF1C` — the
   SNAPSHOT store.
2. `jal func_8002B028` with a0 = &sp+0x10: the helper stamps
   D_800ABB9C into the out halfword and returns the streamed-tail base
   **D_801387C4** (pass 133's fixed tail-copy destination).  Then
   `a2 = v0 + 0x10 = 0x801387D4` — the very cell pass 133 named as
   the counter source (D_800AC16C = 2 x lhu[0x801387D4]).
3. Three words `lw 0x8/0xC/0x10(a2)` = tail bytes **+0x18/+0x1C/+0x20**
   → t0/t1/t2 (the CHANNEL values); three halfwords
   `lhu 0x2/0x4/0x6(a2)` = tail **+0x12/+0x14/+0x16** → a1/a3/a2'
   (the ANGLE values).
4. **The preset scaler arm**: `lh D_800ABF9C`; nonzero →
   func_8003E388 multiplies t0/t1/t2 each by `lh D_800ABFFC`
   (preset 1 stamps ABFFC = 3).  Zero → the counter check
   `sltiu v0, D_800AC16C, 0x1F06` (7942): counter < 7942 SKIPS the
   scaling and jumps straight to func_8003E3BC; counter >= 7942 runs
   the **t0*100/13** idiom — `v = t*5; v += v*4 (= t*25); v <<= 2
   (= t*100); div 13; mflo` — spread across the guard-split units for
   each of t0/t1/t2 in turn.  **The 0x1F06 value is NOT a buffer
   bound: it is the preset-0 SCALER MILESTONE.**  (Pass 133's "second
   bound 0x1F06 = 7942, units open" closes as this; the record-area
   bound remains counter/2 < 5311 from pass 133's gate decode.)
5. Stores: scaled t0/t1/t2 → the channel words
   **D_8016AC18/1C/20**; the deltas (new − old) → the halfword cells
   **D_8016AC38/3A/3C**; the angle trio with the handedness pattern
   **(−a1, +a3, −a2)** → **D_8016AC24/26/28** (the classic −X+Y−Z
   coordinate-convention flip); tail-continues into func_8003E454.

### func_8003E454 — the sin triple and the delta gate

- sin() of each of D_8016AC24/26/28 → the word cells
  **D_8016AC2C/30/34** (sign-extended 1.15 values).
- The |delta| < 0x100 gate over D_8016AC38/3A/3C: each delta is
  abs()'d (sll16/sra16 + bgez/negu) then `sltiu 0x100`; if ALL THREE
  pass, the continuation (func_8003E53C) receives the deltas shifted
  `<< 8`; any failure skips that shift.  The continuation's 0x10C
  bytes (what the scaled deltas drive) stay OPEN — a runbook/
  disc-return item, likely the per-tick motion interpolation step.

## 3. The config presets — func_80030838 and the selector

`func_80030838(a0)` is a BINARY preset stamper:

- `(a0 & 0xFFFF) == 0` → `D_800ABF9C = 0`, `D_800ABFFC = 1`, then the
  arm-0 constant table: D_800AC22C = 0x32 (50), D_800AC234 = 0x5F,
  D_800AC24C = 0x8C, D_800AC254 = 0xB9, D_800AC25C = 0xE6,
  D_800AC264 = 0x113, D_800AC26C = 0x140, D_800AC27C = 0x16D,
  D_800AC284 = 0x19A — **50 + 45·k, an exact +45-degree step series**
  (45 = 360/8 in 0x10000-units terms: an evenly spaced 8-position
  angular pattern, offset 50); D_800AC3A4 = 0xB32, D_800AC3AC =
  0x12A9, and the tail `func_8003097C` stores 0x1EA into D_800ABE34.
- else → `D_800ABF9C = 1`, `D_800ABFFC = 3`, the arm-1 table:
  0x37 (55), 0x68, 0x9A, 0xCB, 0xFD, 0x12E, 0x160, 0x191, 0x1C3
  (steps +49/+50 alternating), D_800AC3A4 = 0xC44, D_800AC3AC =
  0x1471, D_800ABE34 = 0x1A4.

The constants are **revision-uniform** — every carrying module's
stamper stamps the same two sets (script section D).

- The **multiplier D_800ABFFC is a 3D motion-vector scale**: the other
  named read site (func_8002A2DC.s 0x8002E5EC) loads it and passes
  `a1 = value << 12` into func_8002F62C, which stores the scaled word
  three times (a 3-component vector) and calls func_8004A1B0 — a
  fixed-point (1.12.12-style) vector scale feeding the transform
  helper.  Preset 0 scales motion vectors by 1; preset 1 by 3.
- The **selector D_800ABF9C is globally read**: 46 reader functions in
  g3_jp (43-53 in the other carriers — script sections C/F) spanning
  both asm rows func_8002A2DC and func_80033C44 plus the accessor row
  func_80044B4C.
- **Caller census (the asymmetry)**: the stamper has jal callers ONLY
  in g3org_eu (1: 0x80022E60, row func_80022E2C) and mainmenu_eu (4:
  0x80036F00/0x800370B0/0x80037270 in row func_80034EBC +
  0x80023ADC in row func_80023A94).  In g3_jp, g3_eu and g3org_jp the
  stamper is ZERO-REFERENCED in the carved corpus — it joins the
  dispatcher-gap class (pass 133's open (5) gains a member): the
  preset is presumably armed from the un-materialized scene/dispatcher
  band, exactly like the phase-cell stamps below.

Updater/stamper twin map (per module, from the script's signature
walks):

| module | updater twin | stamper twin |
|---|---|---|
| g3_jp | func_8003E268 (row func_80033C44) | func_80030838 (0 refs) |
| g3_eu | func_8003DED0 (row func_800338AC) | func_800304A0 (0 refs) |
| g3org_jp | func_8003B77C (row func_80034BA8) | func_80031978 (0 refs) |
| g3org_eu | func_8003B39C (row func_800347C8) | func_80031598 (1 ref) |
| mainmenu_eu | func_8004FFF8 (row func_800459D4) | func_800425C8 (4 refs) |
| mainmenu_jp / sces / slps | not found by the 0x1F06 signature | not found by the 0x12A9 signature |

Updater body cell triple (counter / snapshot / selector, in body
order): g3_jp D_800AC16C / D_800ABF1C / D_800ABF9C; g3_eu
D_800AC9BC / D_800AC76C / D_800AC7EC; g3org_jp D_800B90A0 /
D_800B8E50 / D_800B8ED0; g3org_eu D_800B98B4 / D_800B9664 /
D_800B96E4; mainmenu_eu D_800CAAB0 / D_800CA860 / D_800CA8E0.

## 4. The demo phase cell D_800ABFC4 — the duality resolves

Writers (g3_jp census, script section E — 7 named writers):

| writer | value | context |
|---|---|---|
| func_80044738 | 0 | the SYSTEM RESET: also zeroes D_800AC43C, D_800ABD7C, the play enable D_800AC494, the move counter D_800AC16C, D_800ABE7C; reloads D_800AC01C = 0x7FFF; then calls func_80025944(5) |
| func_800448E0 | 0 | the second reset (the pass-131/132 state-reset cluster) |
| func_80041B98 | 1 | after `jal func_80022DE0(D_800211F8)` — a SCENE DISPATCH; also stamps D_800ABE74 = 1, D_800ABE94 = 9, D_800AC43C = 2, D_800AC19C++ |
| func_80041C08 | 1 | after `jal func_80022DE0(D_80021208)`; also D_800ABFEC = 0x302, the play enable CLEARED (D_800AC494 = 0), D_800ABDDC = 1, D_800ABFAC = 0x38 |
| func_80041AEC | 2 | the counter arm: `sltiu a0, D_800AC16C, 0x2704` (9988) — falls through at counter >= 9988; stamps D_800ABFC4 = 2, D_800AC2B4 = −1, D_800ABE7C = 0x2C, D_800ABE94 = 0xA |
| func_80042054 | 2 | after `jal func_80022DE0(D_80021268)`; also D_800ABFEC = 0x302, D_800AC2B4 = −1, the play enable CLEARED, D_800ABFAC = 0x38, D_800ABF4C++ |
| func_800423C0 | 2 | after `jal func_80022DE0(D_800212B0)`; also D_800ABE94 = 0xB, D_800AC2B4 = −1 |

Readers: 13 functions / 13 sites (script section E lists all), of
which the two that produced pass 133's "duality":

- **func_80045ED4 (0x80045ED8) requires phase == 0** — the record-write
  gate (pass 133);
- **func_80022B6C (0x80022B80) requires phase == 1** — the freshener
  arm: phase 1 enables the func_80025944(2)/(6) gameinfo comparison +
  func_80025590 commit.

**The duality resolves as a PHASE PROGRESSION, not two modes racing**:
0 = the idle/reset phase (the record-write path is allowed), 1 = the
scene-active phase entered by scene dispatches (the freshener runs),
2 = the late phase (counter >= 9988 or two more scene transitions;
the play enable cleared by two of its stampers).  The orchestrator's
own reader (0x80042B20, in func_80042A78) skips a sub-block when
phase ∈ {1, 2}; func_8003EAB4 branches on phase != 0 before reading
the selector — at least three consumers key on the phase VALUE, not
just its zero-ness.  Every mode stamp rides a func_80022DE0 scene
dispatch (the four D_800211xx/212xx argument cells are scene ids) —
the cell is the attract/demo SEQUENCE PHASE.

## 5. The move-counter milestone ladder

Script section E sweeps every `sltiu` that follows a
`lhu D_800AC16C` read.  g3_jp carries **25 counter thresholds** — a
milestone schedule over the demo playthrough (338 → 10001):

0x152 (338), 0x299 (665), 0x483 (1155), 0x486 (1158), 0x4AF (1199),
0x4C1 (1217), 0x4C4 (1220), 0x87B (2171), 0x87E (2174), 0x897 (2199),
0x8EA (2282), 0x8FD (2301), 0x900 (2304), 0xFF5 (4085), 0xFF8 (4088),
0x1200 (4608), 0x1211 (4625), 0x1214 (4628), 0x16C6 (5830),
0x1EAE (7854), **0x1F06 (7942)**, 0x21AA (8618), 0x21C0 (8640),
**0x2704 (9988)**, **0x2711 (10001)**.

The schedule functions (func_80040798..func_80041904, the row block
above the updater) each: `jal func_80022DE0(D_80021xxx)` — dispatch a
scene — then test one threshold and stamp a state cell (sampled:
func_80040798 dispatches D_80021004 then stamps D_800ABE74 = 2 when
counter < 338).  The pairs two-apart (0x483/0x486, 0x4C1/0x4C4,
0x87B/0x87E, 0x8FD/0x900, 0xFF5/0xFF8, 0x1211/0x1214) repeat a +3
pattern — each milestone has a +3 twin (the dispatch-then-check vs
check-then-dispatch ordering pair, or a hysteresis pair; sampled once,
not exhaustively decoded).  **The counter is the attract sequence's
SCRIPT CLOCK.**  The other carriers' threshold census came back EMPTY
by the same sweep — their milestone rows use different constants or
the corpus-spelled counter cell differs; the mainmenu_jp/sces/slps
systems stay unopened here.

## 6. The snapshot cell D_800ABF1C is PUBLISH-ONLY

Script section F, all carriers: the snapshot cell (the counter store
at the updater's head) has exactly ONE writer (the updater twin) and
**ZERO readers** in every module that carries the system (g3_jp,
g3_eu, g3org_jp, g3org_eu, mainmenu_eu).  Pass 133's "snapshots the
counter into D_800ABF1C" closes as a publish-only debug/telemetry
store — nothing in the carved corpus consumes it.  (The twins:
g3_eu D_800AC76C, g3org_jp D_800B8E50, g3org_eu D_800B9664,
mainmenu_eu D_800CA860.)

## 7. The channel-block twin map (script section C)

The D_8016AC18 channel block exists in the five carriers with the
D_8014-band shifts (g3_eu +0x8E8, g3org_jp +0xDCB4, g3org_eu +0xE560,
mainmenu_jp +0x2EC8, mainmenu_eu +0x37A4); the AB-band cells shift
differently (g3_eu +0x850, g3org_jp +0xCF34, g3org_eu +0xD748,
mainmenu_eu +0x1E944 — derived from the counter-cell twins).  The
boots and mainmenu_jp carry neither.  Reference counts per cell are
in the script output; the phase cell's per-module counts (g3_eu
D_800AC814 = 20, g3org_jp D_800B8EF8 = 20, g3org_eu D_800B970C = 20,
mainmenu_eu D_800CA908 = 22) mirror g3_jp's 20 — the phase program is
revision-uniform where present.

## 8. Errata

- Pass 133's "second bound 0x1F06 = 7942 (units open)": NOT a bound on
  any record area — it is the preset-0 scaler milestone of section 2.
  The record-area bound is unchanged (counter/2 < 0x14BF = 5311).
- Pass 133's "the 0x801387D4 tail halfword doubles into the move
  counter" is corroborated here: the updater re-derives a2 from the
  SAME base + 0x10 before reading its fields, so the tail layout
  (+0x10 counter source, +0x12..16 angles, +0x18..20 channels) is now
  structurally anchored (script section G).

## 9. Opens / Next

1. func_8003E53C (the post-bound continuation, 0x10C bytes): what the
   `<< 8`-scaled deltas drive (the per-tick interpolation step).
2. The milestone ladder's full program: the 25 thresholds' per-site
   semantics (which cell each stamps, which scene each dispatches) —
   the attract sequence's script, readable offline.
3. The stamper's dispatcher-gap arming in g3_jp/g3_eu/g3org_jp (who
   calls func_80030838 there — same class as the pass-133 open (5)
   dispatcher sweep; disc-return item for the code-as-data bands).
4. The angle trio's coordinate frame (the −X+Y−Z flip's consumer side:
   what D_8016AC2C/30/34 sines feed — the readers at func_8002A2DC.s
   0x800324B4/0x80032720 and func_80033C44.s 0x8003EED4 are the entry
   points).
5. mainmenu_jp's sin-table identity (its twin exists but the 8192 x
   1.15 table signature misses — LANE-OWNED, not grabbed this window).
6. When disc links return: fresh-set FIRST, then runbook Phase A/B,
   then Phase D (func_8006AF70 owner-gated SKIP; func_8006AC04
   landing, then func_80067690 svm init, then the func_80084924
   cluster steps 1+6); the wave-pool re-rank and the psyq-symbol
   curation pass remain post-disc-return.
