# R1 pass 33 — the mode-4 fader machine and the mode-8 delta-chain: the dual
# dispatch, the D_800ABDCC shadows and the per-lane step cell, the arm toggle,
# and the 127-centering with the slot-window clamps

Date: 2026-12-09 (window cron-20261208-2210, job 540513's twenty-second
fire). Scope: g3_jp static decode, docs only; zero source, YAML, asm
or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 30's opens (a)/(b), standing since the apply-pair note: **the
mode-4 fader machine's complete decode (the A/B/C arrays' per-sel
walk, the D_800ABDCC shadow products, the D_800AB30C arm) and the
mode-8 handler's delta-chain tail after the 127-centering.**

**Verdict: the lane runs TWO parallel dispatches per tick-2 call. The
STAGING dispatcher func_80029840 selects on the lane's mode word
(record +0x42) and stages the bound record's bytes into the global
cells per mode (2 -> func_800293FC publishes the ramp numerators
D_800AC594/96; 4 -> func_800292E8 publishes the four shadow halfwords
D_800ABDCC/CE/D0/D2 = rec[4..7] and mirrors rec[4] into record +0x24;
8 -> func_80029200 publishes the staging quad D_800ABDA4/A6/A8/AA and
mirrors rec[4..7] into record +0x3A/+0x3C/+0x3E/+0x40; default ->
func_800293C4), publishing each handler's flag composite into
D_800CFF14[lane]. The TICK-MACHINE select func_80027418 then selects
on the same mode word and runs the per-tick machine (2 -> the ramp
func_80029028; 4 -> the fader func_800289D8; 8 -> the delta-chain
func_800286A4; default -> the A/B-array walk func_80028D3C), each
machine committing the new L/R position pair to record +0x00/+0x02
AND to the two hand-off pointers, and returning a saturation/changed
flag. The fader machine's arm cell D_800AB30C[lane] is a mode-4-only
per-tick TOGGLE (events 0xA/5), alternating the step cell
D_800AB304[lane] between refresh-from-delta and hold. The mode-8
machine centers its staged byte by -127, scales it with the record's
+0x26 flag, clamps the product into a window taken from two of the
eight +/-100 fader slots (+0x28..+0x36, the +0x38 pair-selector
picking interleaved groups), and converts it against the +/-500
full-scale words into an ABSOLUTE position.**

## Part 1 — the dual dispatch (staging vs machines)

Both dispatches live in the tick-2 span (func_800270E8's continuation
chunks in func_80022AFC.s and the callee row func_800280A4.s):

- The staging dispatcher func_80029840 (0x80029840..0x8002989C) takes
  a0 = lane, loads the per-lane BOUND RECORD pointer D_800CFEE4[lane]
  (0x80029864) and the lane's mode halfword at D_80165242 + lane*0x44
  (record +0x42, 0x8002987C), then selects: mode 2 -> jal
  func_800293FC (0x8002988C); mode 4 -> jal func_800292E8
  (0x800298A4); mode 8 -> jal func_80029200 (0x800298BC); default ->
  jal func_800293C4 (0x800298CC). The caller func_80027178 publishes
  the handler's return into D_800CFF14[lane] (0x8002718C) — the
  request mask the machine legs and the event tests then consume.
- The tick-machine select func_80027418 (0x80027418..0x80027454)
  re-reads the mode word (0x80027430) and selects: mode 2 -> jal
  func_80029028 (0x80027444); mode 4 -> jal func_800289D8
  (0x80027460); mode 8 -> jal func_800286A4 (0x80027478); default ->
  jal func_80028D3C (0x80027488). All four machines take a0/a1 = the
  two hand-off buffer pointers held in tick 2's frame (s5/s6 — the
  frame function passes a1 = sp+0x12 at both call sites 0x8002FF70 /
  0x8002FFD8) and a2 = the lane.
- The phase split is tick 2's third argument: a3 == 1 runs the
  fade-EVENT phase (the mode-1 fade counter's +1/-1 machinery and the
  per-mode event arms returning the 0x2/0x4/0x8/0x10 bits — pass
  30's return bits); a3 != 1 runs the MACHINE phase (the mode-4 arm
  toggle, then the machine select). The frame function calls with
  a3 = 2 at both sites (0x8002FF74, 0x8002FFDC); the vsync-row call
  passes the phase in a register (a3 = s5, tested against s4 at
  0x800238DC). The staging dispatcher runs on BOTH phases.

## Part 2 — the mode-4 staging (func_800292E8, 0xD4)

Entry: a0 = the bound record pointer, a1 = lane.

- `lbu rec+4 -> sh D_800ABDCC` (0x800292F4); `lbu rec+5 -> sh
  D_800ABDCE` (0x80029304); `lbu rec+6 -> sh D_800ABDD0`
  (0x80029318); `lbu rec+7 -> sh D_800ABDD2` (0x80029330) — the FOUR
  SHADOW HALFWORDS (the "shadow products").
- `sh a2 -> D_80165224 + lane*0x44` (0x80029340) — rec[4] is ALSO
  mirrored into the lane record's field +0x24.
- The return composite (0x80029344..0x800293B8): a0 =
  ((~rec[2]) & 0xF9) << 8 | (~rec[3]) & 0xFF (the byte-inverted
  rec+2/rec+3 composite, xori 0xFF form — semantically identical to
  the default handler's nor form); then three SIGN-FLAG bits from the
  freshly staged shadows: bit 0x40 = (rec[5] >= 0x80) (slti/xori/sll
  6 at 0x80029374..0x80029380), bit 0x80 = (rec[6] >= 0x80) (sll 7 at
  0x80029384..0x80029394), bit 0x4 = (rec[7] >= 0x80) (sll 2 at
  0x8002939C..0x800293A8); the 0x800 bit of the rec[2]/rec[3]
  composite collapses the whole return to 0x800 (0x800293AC..B8).
- Cross-link: because the composite's high byte is (~rec[2]) << 8,
  the machine legs' event bits ride the SAME published mask — bit
  0x1000 = (~rec[2]) bit 4, 0x2000 = bit 5, 0x4000 = bit 6, 0x8000 =
  bit 7. A leg fires when the corresponding rec[2] bit is CLEAR.

## Part 3 — the arm toggle (mode-4-only)

- func_80027280 (0x80027280..0x800272C4): with the phase != 1, mode
  == 1 branches to the fade counter (the rec+0x1A event selector:
  nonzero -> event 0xC / partner event 3; zero -> event 0xA / partner
  event 5, at 0x800272A8..0x800272C0); mode != 1 falls into
  func_800273B0 with v0 = 4 (delay slot 0x80027298).
- func_800273B0 (0x800273B0..0x800273E4): `bne v1(mode), v0(4) ->
  func_80027414` — the toggle block runs ONLY in mode 4. Event 0xA
  (a1 = 1, the snapshot variant) at 0x800273BC; event 5 at
  0x800273D4; either hit falls into the toggle.
- func_800273E4/func_8002740C (0x800273E4..0x80027410): lh
  D_800AB30C[lane]; nonzero -> sh zero (clear); zero -> sh 1 (set).
  THE ARM IS A PER-TICK TOGGLE: every machine-phase tick in mode 4
  where event 0xA or 5 fires flips the arm cell 0 <-> 1.

## Part 4 — the fader machine (func_800289D8, the mode-4 machine)

Entry: a0/a1 = the two hand-off pointers (s7/fp), a2 = lane.

- Head (0x800289D8..0x80028ABC): loads the lane's position pair s0 =
  record +0x00, s1 = record +0x02 (0x80028A34/0x80028A44); s6 = lhu
  D_800ABB2C (0x80028A4C) — the product base; reads the arm cell lh
  D_800AB30C[lane] (0x80028A5C); armed (nonzero) jumps straight to
  func_80028B38 with the PRESET step.
- Unarmed path (0x80028A6C..0x80028B34): delta = lh D_800ABDCC − lh
  record +0x22 (0x80028A78..0x80028A94) — the TARGET MINUS the anchor
  field +0x22; the divisor select on record +0x20 (0x80028A9C..B8):
  == 0x1E (30) -> 4 (func_80028ABC), == 0xF (15) -> 2, anything else
  (including >= 0x1F) -> 6; step = |delta| / divisor (div with the
  break 7/break 6 guards, 0x80028AE0..0x80028B10), clamped to <= 8
  (slti 9, else 8, 0x80028B10..0x80028B1C); a delta within one
  divisor unit yields step 0 (slt at 0x80028AD4); the step stores to
  the per-lane cell sh a1 -> D_800AB304[lane] (0x80028B34) and falls
  through.
- The products (func_80028B38, 0x80028B38..0x80028BBC): a1 = lhu
  D_800AB304[lane] (the step); L product s3 = D_800ABB2C +
  D_800ABB3C * step (mult at 0x80028B60, addu at 0x80028B88); R
  product s6 = D_800ABB2C + D_800ABB44 * step (mult at 0x80028B78,
  addu at 0x80028BAC). The +0x1E gate (lh D_8016521E at 0x80028B98):
  == 1 -> subtract-leg mask a0 = 0x1000 / add-leg mask s4 = 0x4000;
  else a0 = 0x4000 / s4 = 0x1000 (0x80028BA8..0x80028BC0) — the same
  swap shape the A/B walk applies to rec+0x06.
- The four legs, each gated by func_8002945C(mask, 0, lane) — the
  LIVE request-mask test (a3 = lhu D_800CFF14[lane], mode != 0
  required; the snapshot variants are sel 1/2/3, this is sel 0):
  - L− (func_80028BC4): s0 = s0 − s3 (0x80028BD8); if the result is
    below −500 (lh D_800ABAEC, the full-scale 500) the saturation
    flag s5 = 1 and s0 = −500 (0x80028BE0..0x80028C04).
  - L+ (func_80028C08): s0 = s0 + s3; above +500 -> s5 = 1, s0 = 500
    (0x80028C20..0x80028C48).
  - R− (func_80028C4C): s1 = s1 − s6; below −500 (lh D_800ABAF4) ->
    s5 = 1, s1 = −500 (0x80028C64..0x80028C90).
  - R+ (func_80028C94): s1 = s1 + s6; above +500 -> s5 = 1, s1 = 500
    (0x80028CAC..0x80028CD4).
- Commit (func_80028CD8): sh s0 -> record +0x00 AND 0(s7); sh s1 ->
  record +0x02 AND 0(fp) (0x80028CF8..0x80028D04); return v0 = s5 —
  the SATURATION flag (set only when a leg clamps).

## Part 5 — the mode-8 delta-chain machine (func_800286A4, 0xCC + tail)

Entry: a0/a1 = the hand-off pointers, a2 = lane.

- Head (0x800286A4..0x80028770): loads the position pair t7 = record
  +0x00, t8 = record +0x02; a3 = lhu record +0x26 (the id-0x50
  mode-flag cell); the PAIR-SELECTOR lh record +0x38 (the id-0x55
  cell): zero -> selector-0 arm, nonzero -> func_80028770.
- Selector-0 arm: t1 = (+0x26 flag) * (lhu D_800ABDA6 − 0x7F) (the
  127-CENTERING: mult at 0x80028714, mflo at 0x80028760); t3 = lhu
  D_800ABDA4 − 0x7F (0x8002876C, NOT flag-scaled); the slot bounds
  t2 = record +0x30, t0 = record +0x34, t5 = record +0x28, t4 =
  record +0x2C (0x80028724..0x80028754).
- Selector-nonzero arm (func_80028770): t1 = (+0x26 flag) * (lhu
  D_800ABDAA − 0x7F); t3 = lhu D_800ABDA8 − 0x7F; the OTHER slot
  groups t2 = record +0x32, t0 = record +0x36, t5 = record +0x2A, t4
  = record +0x2E — the eight +/-100 fader slots are read as TWO
  INTERLEAVED GROUPS (even halfword offsets +0x28/+0x2C/+0x30/+0x34
  vs odd +0x2A/+0x2E/+0x32/+0x36).
- The scale/swap (func_800287D4): if the +0x26 flag == −1 the bounds
  swap-negate (t2 = −t0, t0 = −orig t2, 0x800287F0..0x80028800);
  then t1 clamps into [t0, t2] (slt pairs at 0x80028818..0x80028834)
  and t3 clamps into [t5, t4] (0x80028850..0x80028864) — the staged
  centered products are clamped into the SLOT WINDOWS.
- The ratio conversion: L — divisor a3 = t1 if t1 >= 0 else −t2
  (0x8002887C..0x80028894); a3 == 0 -> L-step 0 (func_800288F0);
  else L = (t1 * lhu D_800ABAEC) / a3 (mult at 0x800288AC, div at
  0x800288BC, mflo at 0x800288E4) — when t1 >= 0 this is EXACTLY
  +500 (a3 == t1); when t1 < 0 it is the scaled negative
  (t1 * 500) / (−t2). R mirrors with D_800ABAF4 and the −t5 divisor
  (0x800288F4..0x80028960).
- Changed test (func_80028970): t6 = (L != t7) OR (R != t8).
- Commit (func_800289A0): record +0x00 = L, 0(a0) = L, record +0x02
  = R, 0(a1) = R; return t6 — the CHANGED flag. The mode-8 machine
  SETS ABSOLUTE positions (no increment): a non-negative clamped
  target slams the axis to +full-scale; a negative one pulls it down
  proportionally through the slot bound.

## Part 6 — the mode-8 staging (func_80029200, 0xE0)

- `lbu rec+4 -> sh D_800ABDA4` (0x8002920C); rec+5 -> D_800ABDA6
  (0x8002921C); rec+6 -> D_800ABDA8 (0x80029230); rec+7 ->
  D_800ABDAA (0x80029248) — the STAGING QUAD the delta-chain reads.
- Four mirrors into the lane record: rec[4] -> +0x3A (0x80029258),
  lhu D_800ABDA6 -> +0x3C (0x80029274), lhu D_800ABDA8 -> +0x3E
  (0x80029290), lhu D_800ABDAA -> +0x40 (0x800292AC).
- The return composite is the default handler's shape in xori form
  (0x800292B0..0x800292DC): ((~rec[2]) & 0xF9) << 8 | (~rec[3]) &
  0xFF, collapsed to 0x800 on its own 0x800 bit — no sign-flag bits
  here (those are mode 4's addition).

## Part 7 — the control-field setter family (func_80027B04.s)

The record fields the machines consume are written by a guarded
setter family in func_80027B04.s (each: lane < 4 guard, then
`sh a0 -> field + lane*0x44`): func_80027D58 -> +0x26 (0x80027D74);
func_80027D84 -> +0x38 (0x80027DB4); func_80027DC4 -> +0x1A (the
fade-event selector, 0x80027DF4); func_80027E04 -> +0x22 (the fader
delta anchor, 0x80027E34); func_80027E80 -> +0x20 (the fader divisor
selector, 0x80027EB0); func_80027E3C reads +0x24 back (0x80027E74).
WHO CALLS these setters (the initializer / the re-config surface
that programs a lane's fader) is the standing open item — the fields
the mode-4 machine anchors against (+0x20/+0x22) and the mode-8
machine scales by (+0x26/+0x38) are set exclusively through this
family.

## Claims

| Claim | Level | Backing |
|---|---|---|
| the staging dispatcher func_80029840 selects 2/4/8/default and the return publishes to D_800CFF14[lane] | verified | 0x80029884..0x800298D0 + the publish at 0x8002718C |
| the tick-machine select func_80027418 selects 2/4/8/default machines | verified | 0x80027430..0x80027490 |
| tick 2's a3 = the phase selector (1 = fade-event phase, non-1 = machine phase; the frame function passes 2) | verified | 0x8002719C bne + 0x8002FF74/0x8002FFDC ori a3,2 + 0x800238C8 |
| mode-4 staging: rec[4..7] -> D_800ABDCC/CE/D0/D2, rec[4] mirrored to +0x24 | verified | 0x800292E8..0x80029340 |
| the mode-4 sign-flag return bits 0x40/0x80/0x4 = rec[5]/[6]/[7] >= 0x80 | verified | slti 0x80 / xori 1 / sll 6,7,2 at 0x80029374..0x800293A8 |
| the machine legs' event bits 0x1000/0x2000/0x4000/0x8000 = inverted rec[2] bits 4/5/6/7 | verified | the composite form ((~rec2)&0xF9)<<8 at 0x8002934C..0x80029360 + the leg mask tests |
| the arm cell D_800AB30C[lane] toggles per mode-4 tick on events 0xA/5 (snapshot variant) | verified | 0x800273B0..0x80027410 |
| the fader step = clamp8(|D_800ABDCC − rec+0x22| / divisor(rec+0x20: 30->4, 15->2, else->6)), stored to D_800AB304[lane] | verified | 0x80028A6C..0x80028B34 |
| armed path reuses the preset step cell; both paths converge on the product step | verified | the bnez at 0x80028A64 + the fall-through store |
| L/R products = D_800ABB2C + D_800ABB3C/D_800ABB44 * step | verified | 0x80028B48..0x80028BAC |
| the +0x1E flag swaps the L subtract/add leg masks (0x1000 <-> 0x4000) | verified | 0x80028BA8..0x80028BC0 |
| the four legs move s0/s1 by the products with +/-500 clamps (D_800ABAEC/D_800ABAF4) and a saturation-only return | verified | 0x80028BC4..0x80028CD8 |
| the fader commit writes the pair to record +0x00/+0x02 AND the two hand-off pointers | verified | 0x80028CF8..0x80028D04 |
| mode-8 staging: rec[4..7] -> D_800ABDA4/A6/A8/AA + mirrors to +0x3A/+0x3C/+0x3E/+0x40 | verified | 0x80029200..0x800292AC |
| the 127-centering: staged byte − 0x7F before the +0x26 flag scale | verified | the addiu −0x7F pairs at 0x80028710/0x8002876C and 0x8002877C/0x800287CC |
| the +0x38 pair-selector picks interleaved slot groups (+0x28/+0x2C/+0x30/+0x34 vs +0x2A/+0x2E/+0x32/+0x36) | verified | 0x800286F4 bnez + the two slot-read bands |
| the +0x26 flag == −1 swap-negates the bounds before the clamps | verified | 0x800287D4..0x80028800 |
| the centered products clamp into the slot windows then convert against +/-500 into ABSOLUTE positions | verified | 0x8002880C..0x80028960 |
| the mode-8 commit is absolute-set with a changed (not saturation) return | verified | 0x80028970..0x800289D4 |
| the A/B walk (default machine) moves the pair by A/B-array[counter] with the rec+0x06 mask swap | verified | 0x80028D3C..0x80028FC8 |
| the control fields +0x1A/+0x20/+0x22/+0x26/+0x38 are written only via the func_80027B04.s setter family | verified (writers) | the guarded sh sites 0x80027D74..0x80027EB0 |
| who calls the setter family (the lane programmer) | open | next window / the initializer surface |

## What this closes and what it opens

Closed: pass 30's opens (a)/(b) — the mode-4 fader machine is
complete end to end (staging shadows, the mode-4-only arm toggle,
the step cell, the four product legs, the commit), and the mode-8
delta-chain is complete past the 127-centering (the interleaved slot
groups, the flag scale and swap, the window clamps, the absolute-set
ratio conversion, the commit). The record field map extends with the
consumed control fields +0x1A/+0x20/+0x22/+0x24 and the machine-side
reading of +0x26/+0x38.

Opens: (a) WHO CALLS the func_80027B04.s setter family — the lane
programmer that fills +0x20/+0x22/+0x26/+0x38 (the initializer or
the re-config chunk; the natural next decode); (b) the audio output
path — who translates the committed position pair into the SPU
channel state (pass 30's open (c), the pass-15 executor's volume
path is the likely meet); (c) the driver row's pool-side record
layout (pass 31's open); (d) the gameinfo field semantics at runtime
(the PCSX-Redux trace item); (e) the attract timer D_800ABE7C's
per-state value map; (f)-(g) the standing runtime questions.
