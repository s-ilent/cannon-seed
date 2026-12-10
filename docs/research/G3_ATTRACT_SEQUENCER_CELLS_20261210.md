# R1 pass 46 — the attract-timeline sequencer cells: D_800AC43C is the
# per-scene step index (jalr'd through the 2-D table
# D_8008AEDC[scene][step] by func_800404D8, incremented per step by the
# timer chunks, reset by the launcher), D_800AC494 is the attract
# gate the same steps arm to 1 / clear to 0 (it gates the script
# clock's tick and the fire-control path); EU twins uniform at +0x850

Date: 2026-12-10 (window cron-202612102210, job 540513's twenty-sixth
fire, second item). Scope: g3_jp cells D_800AC43C / D_800AC494 (pass
42's bss-band residue) with EU twins D_800ACC8C / D_800ACCE4; rows
func_80022AFC.s (launcher), func_80033C44.s (dispatcher),
func_8002A2DC.s (audio); EU rows func_80022B5C / func_800338AC /
func_8002A2CC. Docs only; zero source, YAML, asm or oracle change;
zero renames; zero curated banks.

## The question this pass closes

Worklog next-question (2) of window cron-202612101410 and pass 42's
per-cell residue — **the bss-band per-cell semantics for AC43C/ACC8C
(216 events) and AC494/ACCE4 (84 events)**.

**Verdict: the two cells are the attract timeline's sequencer state.**
D_800AC43C = the step index within the current attract scene's
function-pointer row of the 2-D step table D_8008AEDC; D_800AC494 =
the attract-active gate (1 = armed, 0 = cleared) that gates the
script-clock family's tick and the fire-control path. Both are
maintained by the SAME attract timer chunks — pass 43's named
defeat/dead-end/STAR_MODE chunk region — and the EU twins are
event-shape identical at the uniform +0x850 band shift.

## 1. Event census (JP; EU identical modulo the +0x850 shift)

| Cell | events | stores | loads | rows |
| --- | --- | --- | --- | --- |
| D_800AC43C | 216 | 68 sh | 39 lhu + 1 lh | launcher 2 sites, dispatcher 214 |
| D_800ACC8C | 216 | 68 sh | 39 lhu + 1 lh | EU launcher 2, EU dispatcher 214 |
| D_800AC494 | 84 | 37 sh | 5 lh | launcher 2, dispatcher 10, audio 2 |
| D_800ACCE4 | 84 | 37 sh | 5 lh | EU launcher 2, EU dispatcher 10, EU audio 2 |

Every load is label-form %hi/%lo; zero raw or gp-relative forms —
pass 42's band-wide finding holds per-cell.

## 2. D_800AC43C — the per-scene step index

**The dispatcher** `func_800404D8` (0x800404D8, the cell's only signed
reader) closes the mechanism:

```
lh v1, D_800ABE94          ; the attract scene checkpoint counter (pass 40)
lh v0, D_800AC43C          ; the step index (signed read)
v1 = D_8008AEDC[scene]     ; the scene's row in the 2-D step table
v0 = v1 + 4*step           ; the row entry for this step
jalr lw(v0)                ; run the step chunk
```

So D_8008AEDC[scene][step] is a function pointer: the attract timeline
is a 2-D sequencer (scene x step), the scene axis is pass 40's
D_800ABE94 checkpoint counter, and the step axis is D_800AC43C.

**The step chunks** maintain the axis: 31 chunks run the exact
`lhu D_800AC43C -> addiu 1 -> sh D_800AC43C` increment shape (of 39
lhu readers), each also arming its per-step timer
(func_80040628: `sh 0x12C, D_800ABE7C` — pass 40's attract state
timer — and publishing its selector word to D_800ABFAC before jumping
to the chunk's own worker, e.g. `jal func_80040668`).

**The resets**: the launcher row zeroes the cell at attract restart
(func_800235E0 / func_80024580 `sh zero` — pass 40's "scene index
zeroed on attract restart in the launcher row" extends to the step
axis), plus the reset-shape chunks func_800413F0/func_80041444 and
func_80042F18/func_80044738/func_800448E0 (the pass-39 kill-all
family region).

## 3. D_800AC494 — the attract gate

The same step chunks store the cell as a boolean: 37 stores split into
**arm shapes (`sh 1` — 11 chunks: func_80040758, func_800408E0,
func_80040A34, func_80040E60, func_80041284, func_80041610,
func_8004175C, func_800418B0, func_80041A08, func_80041CC0,
func_80042124) and clear shapes (`sh zero` — the remaining reset
chunks: func_80040590, func_80040830, func_800409A0, func_80040BB0,
func_80040C90, func_80040DCC, func_80040FCC, func_800410B0,
func_800411F0, func_800413F0, func_80041444, func_8004157C,
func_800416C8, func_8004181C, func_80041968, func_80041C08,
func_80042054, func_80042984, func_80042F18, func_80044738,
func_800448E0)**, interleaved along the chunk address order.

The five readers:

1. **func_8002334C** (the script-clock family head, banked pass 25 as
   the shared counter's clock): `lh D_800AC494`; zero -> skip the
   tick path entirely — **the script clock ticks only while the
   attract gate is armed**; the armed path then compares the gp-base
   word against 1 and reads D_800ABFC4 before continuing to the
   family's timer arithmetic (the 10001-window / start-offset
   machinery of the banked note).
2. **func_8003F658** (the fire-control dispatch, banked: the four
   func_8003F79C fire sites): `lh D_800AC494 == 1` -> `jal
   func_80045B9C`; on its == 2 result the object's +0x2E/+0x30 and the
   0x74C($gp) flag are published into D_800ABC04/D_800ABC06/D_800ABC08
   — the laser-fire pending gate.
3. **func_80022EC8** (the launcher's count-doubler, pass 39's card
   count consumer) reads it below the D_800AC294 doubling head.
4. **func_8003F1E0** (the dispatcher row's gameplay handler touching
   0x74C($gp) and the D_80165E4C record array) reads it below its
   prologue.
5. **func_8002DABC** (audio row, 0x90-byte frame) reads it as its
   first instruction — an early gate on a large audio-row body.

## 4. EU twins

D_800ACC8C/D_800ACCE4 carry identical census (216/84 events, same
op mix, same owner-function sets: the EU launcher func_80022B5C's two
reset sites, the EU dispatcher func_800338AC's chunk region with the
same arm/clear split, the EU audio reader func_8002D88C) at the
uniform +0x850 band shift — pass 42's twin-uniformity holds for both
cells at full event granularity.

## 5. Verified vs inferred

Verified (read from the split rows): both cells' complete event census
by op and owner; the func_800404D8 2-D jalr dispatch; the 31 exact
increment shapes; the arm/clear store split with the chunk list; the
five readers' gate behaviors at their read sites; the launcher resets;
the EU census identity. Inferred (flagged): the name "attract gate"
for AC494 is a behavioral reading of the arm/clear alternation plus
the gate-shaped readers — the cell's true product semantics (which
attract states should run scripts/fire lasers) is not named by any
string; func_80022EC8/func_8003F1E0/func_8002DABC are read-site-only
this pass (their full bodies' use of the gate is residue).

## 6. Next specific questions

1. The D_8008AEDC step table's shape: how many scenes x steps per row
   (the pass-43 STAR_MODE0..7 script names suggest 8 rows), and which
   step chunk maps to which named script file.
2. func_800404D8's caller (who ticks the step dispatcher — the attract
   mode-sequence controller family of the 2026-11-22 atlas).
3. The three read-site-only readers (func_80022EC8, func_8003F1E0,
   func_8002DABC) — full-body gate semantics.
4. The D_800ABC04/06/08 triple func_8003F658 publishes on the fire
   gate — consumers.
5. The 0x74C($gp) flag's role in the gate path (banked as the fire
   success flag; its comparison against the gp-base word in
   func_8002334C is unresolved).
