# G3 the movement program band (pass 167, 2027-01-01)

Window cron-agent-loop-202701012210 (job 540513 fire 83, first item).
Pass-166 follow-up: the D_800B8E90/D_800B8D70 pair's reader-side decode
(fire 82's Next (1)) — the secondary table's (mode, threshold) semantics,
the class-0x38 tick chain, the mode engine, the clamp → reclass
transition, and the descriptor → master-record → object-class census.

HEADLINE: **D_800B8E90 and D_800B8D70 are not a flag pair — they are THE
PER-PHASE MOVEMENT PROGRAM: func_80031BE0's stride-8 secondary-table walk
(pass 166) loads each entry's {h time, h param, w word} into the phase
window, and the param = the MOVEMENT MODE (0/1) while the word = the
SIGNED THRESHOLD (the game table's 0xFFFFF300 = −3328; the demo table's
0xFFFFFA00 = −1536). The consumer = the CLASS-0x38 TICK: D_8009740C[0x38]
= func_8003B020 (exactly one slot), a lifetime countdown (+0x6C; the slot
frees at expiry) into func_8003B054's velocity-format dispatch (the 0x26
flag over the +0x38/3C/40 velocities) into func_8003B078's mode engine.
MODE 0 = THE ANGLE INTEGRATOR (func_8003B0F0: +0x10/12/14 += the
+0x4A/4E/52 angular velocities — the pass-166 mode-1 seeder's halfword
"coordinates" are ANGLES + angular velocities — each through
func_80031594 = THE PACKED SINCOS, results → +0x18/1C/20). MODES 1+ =
THE WORD-ARM PATH (func_8003B170: sra 16 + the anchors D_801788CC/D0/D4;
the halfword arm clamps the raw +8 accumulator UP to the D_800B8D70
signed floor). The escalating clamp windows gate on the mode (≥2: the a3
0x324C3/0x322CF window; ≥3: the a2 0xF5A8/0xF47C window); a clamp hit
returns 1, writes the accumulators back, CLEARS the 0x26 flag, and
RECLASSES the object to 0x31 (func_8003B298: sh 0x31 → obj+0,
func_800379CC(obj, obj, 3), func_8003793C(obj)) — the class-0x38 → 0x31
transition. AND THE CENSUS: both demo lanes' descriptors resolve through
D_80096E40 to obj class 0x60 (the pass-160 wave class; one lane-1 entry
to 0xA0) — the class-0x38 movement-program tick serves the NON-demo
spawn path (the game lanes' runtime-written config-block entries).**

## 1. The (mode, threshold) tables

| table | entries {h time, h mode, signed word} |
|-------|----------------------------------------|
| game D_8009738C | {0, 0, 0}, {0x1200, 1, 0}, {0x1AC0, 1, **−3328**}, {0x1D00, 0, 0} |
| demo D_800973D4 | {0, 0, 0}, {0x13C7, 1, 0}, {0x189F, 0, 0}, {0x1E46, 1, **−1536**}, {0x206C, 0, 0}, {0x231E, 0, 0} |

- The writer (re-verified): func_80031BE0 stores the entry's param
  halfword → D_800B8E90 and pointer word → D_800B8D70 per phase window.
- The word field is consumed as a SIGNED threshold (func_8003B1C0's
  `slt t1, threshold`), not as a pointer — the pass-166 "pointer word"
  reading is corrected.

## 2. The class-0x38 tick chain

- **D_8009740C[0x38] (VA 800974EC) = func_8003B020** — exactly one slot
  (the full-table census). Class 0x38 = one of the pass-164 live classes.
- **func_8003B020** = the tick entry: `lhu 0x6C; −1; sh` (the lifetime
  countdown), the sign-extended `bgez` → func_8003B054; the negative arm
  = **`sh zero → obj+0` (THE SLOT FREE — the allocator's lh0 == 0
  marker)** and return.
- **func_8003B054** = the velocity-format dispatch: `lh 0x26` +
  `lw 0x38/3C/40` (the velocities — the pass-162 applier's fields);
  0x26 != 0 → func_8003B078 with the RAW words; 0x26 == 0 → `sra 16` on
  all three, then FALLS THROUGH into func_8003B078.
- **func_8003B078** = the accumulator integration (`+4/8/0xC += the
  velocities`) + the mode engine: D_800B8E90 == 0 → func_8003B0F0; else
  `+0x3C += 0xFFFEDE78` (the per-tick decay constant), `jal
  func_8003B170`, the return-0 arm → func_8003B0DC (the 0x84 gate: `sh 1
  → 0x6C`; falls into the integrator anyway), the return-1 arm →
  func_8003B298 (the reclass).

## 3. The two movement modes

**Mode 0 — THE ANGLE INTEGRATOR (func_8003B0F0)**: `+0x10 += +0x4A`,
`+0x12 += +0x4E`, `+0x14 += +0x52` — the three angles integrate their
angular velocities (the pass-166 mode-1 seeder's halfword fields at
+0x4A/4E/52 are the VELOCITIES; the +0x6/A/E copies are the angle
initializers), each through **func_80031594 = the packed sincos** (pass
155/158's identity), the packed results → `+0x18/0x1C/0x20`; then the
`lh 0x26 == 0` gate → `jal func_80032BC0(obj)`; falls into the return
(func_8003B160).

**Modes 1+ — THE WORD-ARM PATH (func_8003B170)**: `0x26 == 0` →
func_8003B1C0: **the D_800B8D70 SIGNED FLOOR CLAMP on the raw +8
accumulator** (`slt t1, threshold`; below → t1 = threshold, a1 = 1).
`0x26 != 0` → `sra 16` on all three accumulators + the anchor additions
**D_801788CC/D0/D4** (the pass-160 anchor targets), then the clamps:

- **D_800B8E90 ≥ 2** gates the a3 window: `a3 > 0x324C2` → the 0x322CE
  test → `a3 = 0x322CF` or continue (func_8003B1E0/214);
- **D_800B8E90 ≥ 3** gates the a2 window: `0xF5A7 < a2` → `a2 = 0xF5A8`;
  else `a2 ≤ 0xF47B` → `a2 = 0xF47C` (func_8003B230/25C);
- each clamp arm bumps a1 (`addiu a1, 1` — func_8003B22C/26C);
- the return func_8003B270: a1 != 0 → func_8003B280 (**write-back sw
  a2/t1/a3 → 4/8/0xC, `sh zero → 0x26` — the flag CLEARS**, v0 = 1);
  a1 == 0 → v0 = 0 with NO write-back.

## 4. The clamp → reclass transition

**func_8003B298**: `sh 0x31 → obj+0` (the class-0x38 → 0x31 transition —
both live classes in the pass-164 census, sharing the default desc
0x8009467C op 1), `jal func_800379CC(obj, obj, 3)`,
`jal func_8003793C(obj)`. The word-arm objects reclass to 0x31 when the
clamp window fires; the mode-0 angle objects keep integrating.

## 5. The descriptor → master-record → object-class census

| lane | desc classes | → obj classes |
|------|--------------|---------------|
| lane 1 (761) | 0x11 ×523, 0x12 ×64, 0x15 ×28, 0x17 ×145, 0x80 ×1 | 0x60 (all four), 0xA0 (the 0x80) |
| lane 2 (400) | 0x11 ×68, 0x12 ×22, 0x13 ×154, 0x14 ×38, 0x15 ×62, 0x17 ×55, 0x18 ×1 | **0x60 (all seven)** |

- The two-level indirection: desc class → D_80096E40[class] → the
  record's +0 class0 = the object's class. The demo waves = **class-0x60
  objects** (the pass-160 op-row sequencer class) plus one 0xA0.
- The class-0x38 movement-program tick therefore serves the NON-demo
  spawn path — the game lanes are the config-block words
  (D_800B884C/D_800B8200, runtime-written by the config applier), whose
  runtime contents the static image cannot show (the baked defaults =
  the 0x90/0x019A0098 placeholders).

## 6. What this closes and what stays open

- CLOSED: fire 82's Next (1) — the D_800B8E90/B8D70 reader side. The
  pair = the per-phase (mode, threshold) movement program; the reader
  chain = the class-0x38 tick; the mode semantics; the reclass.
- CORRECTED: pass 166's "D_800B8D70 = the entry's pointer word" — it is
  the signed threshold.
- OPEN: (1) func_80032BC0 (the mode-0 tail call) and the +0x84/0x6C
  lifetime seeding; (2) func_80032134 (the mode-2 seeder) + func_8003229C
  (the secondary seeder) bodies (fire 82's Next (2)); (3) the descriptor
  wave-template census (the 1161 blobs' class/mode/coordinate
  distribution); (4) func_800379CC/func_8003793C (the reclass helpers);
  (5) func_800265EC's query table; (6) the game lanes' runtime lane data
  (owner/runtime evidence — static image can't show the written values).
