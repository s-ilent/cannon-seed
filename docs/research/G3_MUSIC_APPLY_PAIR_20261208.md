# R1 pass 30 — the mixer hand-off's two halfwords are the per-lane L/R
# position pair: the apply step func_80027C28, the mode-2 ramp over the
# GsSetOrign full-scale pair, and the per-lane record's field map extended

Date: 2026-12-08 (window cron-20261208-1410, job 540513's twenty-first
fire). Scope: g3_jp static decode, docs only; zero source, YAML, asm
or oracle change; zero renames; zero curated banks (the pass-27/29
convention — the work-base data-word bank stays a follow-up lane item).

## The question this pass closes

Pass 29's open (a), carried from the stride-12 verdict: **what the two
sp+0x10/sp+0x12 mixer hand-off halfwords mean (the volume/pan
candidates), and what the apply call func_80027C28 does.**

**Verdict: the two halfwords are the lane's current LEFT/RIGHT position
pair on the signed +/-full-scale axis — not volumes. The mode-2 tick
handler ramps them per tick by (record signed byte x full-scale) /
divisor, clamped to the GsSetOrign words (0x1F4 = 500 after the scene
reset) as the mechanical limit; tick 2 reads them back against the same
full-scale pair to publish the "at full scale" return bit; the
orchestrator persists them (L negated) into D_8016B004/D_8016AFF4 and
re-applies them to the per-lane record cells +0x00/+0x02 via
func_80027C28, which is a raw two-halfword store into the per-lane
record (base D_80165200, stride 0x44) — no clamping, no scaling, pure
state. The record's remaining fields decode as per-mode parameter cells
fed from the gameinfo player record (get_player_info ids 0x20/0x21/
0x22/0x23/0x40/0x50/0x55 per lane).**

## Part 1 — func_80027C28: the apply step is a raw pair store

`func_80027C28(a0, a1, a2 = lane)` (`func_80027B04.s`, 0x80027C28):
validates `lane < 4` (andi 0xFFFF / sltiu 0x4, else return via
func_80027C70 with v1 = 0), computes the record offset
`lane*0x44 = ((lane<<4)+lane)<<2`, and stores `sh a0 -> D_80165200 +
lane*0x44` (record +0x00) and `sh a1 -> D_80165202 + lane*0x44` (record
+0x02). Return 0. Nothing else — no clamp, no scale, no side effects.

The three call sites, all machine-read:

| site | caller | args | role |
|---|---|---|---|
| 0x80026B90 | the initializer per-lane loop func_80026B64 | (0, 0, lane) | cold reset: pair = (0, 0) |
| 0x80023B68 | orchestrator chunk func_80023B30 (the `*(gp+0) != 0` path) | a0 = -D_8016B004[lane], a1 = D_8016AFF4[lane] | re-apply the persisted pair (un-negating the L half the persistence negated) |
| 0x80023DA4 | chunk func_80023D94 (inside func_80023D78, called at 0x800241F8 from the per-lane re-config chunk func_80023F40 after its lane loop) | a0 = 0, a1 = low-half of the word D_800717B4[lane] | config slam: L = 0, R = the config table's preset per lane (0xF0C4/0xF9C0/0x04B0/0x0DAC = -3868/-1600/1200/3500 for lanes 0..3 — raw halfword values, beyond the +/-500 clamp; the pair store does no clamping) |

The persistence pair itself (pass 29, re-confirmed at instruction
level): chunk func_80023AD4 (`*(gp+0) == 0` path) stores
`lhu 0x12(sp) -> D_8016AFF4[lane]` (R) and `lhu 0x10(sp)` NEGATED
`-> D_8016B004[lane]` (L stored negated), then `jal func_800279CC ->
D_801474E4[lane]`. The downstream consumer exists and is new: chunk
func_800442D4 (0x800442D4, in the dispatcher-adjacent band) copies
`D_801474E4[lane] -> 0x5E(rec)`, `D_8016AFF4[lane] -> 0x8(rec)`,
`D_8016B004[lane] -> 0x6(rec)` into the record at D_80147524 and reads
D_8014772C[lane] at 0x80044330 — the persisted trio feeds the mode
dispatcher's record, closing the "persisted arrays are write-only" gap
pass 29 left open for them (the poller's own mirror band stays
static-dead as banked).

## Part 2 — the mode-2 tick handler: the ramp and the full-scale pair

`func_80029028(a0 = buf L ptr, a1 = buf R ptr, a2 = lane)` — the
mode-2 branch of tick 2's handler select (0x80027430-8C):

1. `deltaL = (lh D_800AC596 * lh D_800ABAEC) / lh D_800ABAFC` (signed
   div, break-guarded); `deltaR = (lh D_800AC594 * lh D_800ABAF4) /
   lh D_800ABB04` (divisor D_800ABB04, not D_800ABAFC).
2. Load the record pair: `t1 = lhu +0x00`, `t0 = lhu +0x02`.
3. `newL = clamp(t1 + deltaL, -D_800ABAEC, +D_800ABAEC)` — the
   bgez/negu clamp pair at func_800290EC; `newR = clamp(t0 + deltaR,
   -D_800ABAF4, +D_800ABAF4)` likewise.
4. Store BOTH destinations: `sh newL -> record+0x00` AND `sh newL ->
   0(a0)` (the sp+0x10 buffer); `sh newR -> record+0x02` AND
   `sh newR -> 0(a1)` (sp+0x12). Return flag: 1 iff the L halfword
   changed (the func_80029194 compare chain sets t4 only on the L
   difference; an R-only change returns 0 — machine behavior,
   recorded as-is).

The four constants resolve:

- **D_800ABAEC / D_800ABAF4 = the clamp limits = the GsSetOrign
  words** (pass 29's 0x80027A64/6C `sh a0/sh a1` inside the real
  GsSetOrign; the initializer's `GsSetOrign(0x1F4, 0x1F4)` at
  0x80026B34 sets 500/500). The position axis is therefore
  +/-500 with the GTE origin double as the audio full scale.
- **D_800AC596 (L) / D_800AC594 (R) = the ramp numerators** — signed
  bytes copied from the bound record by the dispatcher's mode-2
  handler func_800293FC (`rec[5] -> D_800AC596`, `rec[4] ->
  D_800AC594`, pass 17's "position/pan pair"; the same handler returns
  the inverted-bit mask built from rec[3] bits 2/3). So the record's
  signed bytes are the per-tick travel amount (speed/direction), and
  the mode-2 ramp always travels until the clamp.
- **D_800ABAFC (L) / D_800ABB04 (R) = the divisors**, set only by
  func_80027B8C(a0, a1, lane) at 0x8008008C: `D_800ABAFC = (a0/2) *
  lhu record+0x1C` and `D_800ABB04 = (a1/2) * lhu record+0x1C` (the
  rounded signed halving idiom; the first raw stores are overwritten
  by the product stores). The initializer calls it once per lane with
  (0x2C0, 0x400) and record+0x1C = 1, leaving the global cells at
  352/512 (record+0x1C is per-lane but the divisor cells are global —
  the last lane's product wins; all four lanes init the scale to 1).
  The divisors are the ramp's speed denominator.

So the mode-2 semantics: **per tick, the lane's L/R position moves by
(speed_byte x full_scale) / divisor toward the +/-500 clamp; the
record pair +0x00/+0x02 is the persistent ramp state; the two stack
buffers are the same values handed to tick 2's read-back and the
orchestrator's persistence.** The pass-29 "volume/pan candidates"
question resolves to the pan/position reading (mode 2 = the binding
tag 0x12, pass 17's "the position/pan pair").

## Part 3 — tick 2's complete flow and the return-mask bits

`func_800270E8(a0 = bufL, a1 = bufR, a2 = lane, a3 = tick id)` —
machine-read end to end:

1. mode = `lhu record+0x42`; mirror `sw -> D_800CFF04[lane]`. mode 0
   -> return -1 (the drivers' skip).
2. `jal func_80029840(lane)` — the dispatcher — result `sw ->
   D_800CFF14[lane]` (the per-frame request mask, pass 17's block C).
3. **tick id == 1** (the poller's call through func_800276B8): test
   func_8002945C(0x20, 1, lane) for mode 2 / (0x800, 1, lane)
   otherwise -> bit 0x4; then the second gate (mode 8 + record+0x38
   selector == 1 -> (8, 1) else (0x40, 1)) -> bit 0x10 and RETURN.
   **Tick 1 never reaches the handler dispatch — it publishes the
   request mask and tests events only.**
4. **tick id != 1** (the drivers' a3 = 2, the orchestrator's a3):
   mode 1 -> the fade-counter path on record+0x04 (init 1: +1 capped
   at 2 when (0xC or 0xA, 1) fires depending on record+0x1A; -1
   floored at 0 when (3 or 5, 1) fires; the 0xA/5 arm toggles the
   per-lane halfword D_800AB30C[lane]); mode 4 -> the 0xA/5 toggle
   arm; other modes fall straight through to the dispatch.
5. **Handler select** (0x80027418-8C): mode 2 -> func_80029028, 4 ->
   func_800289D8, 8 -> func_800286A4, else func_80028D3C — each with
   (bufL, bufR, lane). The handler's return seeds the mask
   accumulator.
6. **Event fold** (func_80027494..func_80027568, gated by the global
   D_800ABADC == 0): mode 8 + selector 1 -> (0xF, 0); tick id == 2 ->
   (0xB0, 0) -> bit 0x2, then (0x40, 0) -> bit 0x10; tick id != 2 ->
   (0xF0, 0) -> bit 0x2.
7. **Mode-2 read-back** (func_80027570..func_80027670): with
   D_800ABADC == 0 the gates (0x20, 0) and (0x40, 1) must both fire,
   then `lh 0(s5)` / `lh 0(s6)` are read back, |value| compared
   against D_800ABAEC / D_800ABAF4 — **both at full scale -> return
   (mask & 0xFD) | 0x4** (bit 0x1 cleared, bit 0x2 set). With
   D_800ABADC != 0 the same gates fire straight to the 0x4 set
   without reading the buffers. Not both -> the (0x100, 1) test ->
   bit 0x8 on fire. mode != 2 -> the (0x800, 1) test -> bit 0x4 /
   the 0x100 re-test -> bit 0x8.

The D_800ABADC gate is the initializer-cleared global
(`sh zero -> D_800ABADC` at 0x80026B1C, alongside D_800ABAE4 = 0 and
the D_800ABB4C state = 0): a music-system-wide "bypass" switch that
short-circuits the buffer comparison.

## Part 4 — the per-lane record's field map, extended

Base D_80165200, stride 0x44 (pass 17's records, offsets relative to
the mode word at +0x42; the pass-17 rows are kept, new rows marked):

| offset | field | writers / init | semantics this pass |
|---|---|---|---|
| +0x00 | L position halfword | func_80027C28; the mode-2 handler; init (0,0) | the ramp state, Part 2 |
| +0x02 | R position halfword | same | the ramp state, Part 2 |
| +0x04 | fade counter (pass 17: init 1, mode-1 machine) | tick 2's mode-1 path | unchanged |
| +0x06 | mode-1 param | func_80027C78(a2=1); init 0; re-config sets +/-1 from get_player_info(0x20, lane) | the mode-1 enable/flag cell |
| +0x08..+0x0C | A[3] | func_80027B04 (a3 = sel 0..2); init 15/30/45; re-config sets A[0]=A[1]=transform(get_player_info(0x22/0x23)), A[2]=0 | the per-sel parameter array A, read by the mode-4 machine's sub-chunks (func_80028DCC/28E50 pass &D_80165208) |
| +0x0E..+0x12 | B[3] | same motion; init 15/30/45 | array B (&D_8016520E) |
| +0x14..+0x18 | C[3] | same motion; init 3/5/7 (the fifth stack arg); re-config stores 0 | array C (the stack-arg row) |
| +0x1A | mode-4 arm select | func_80027DC4; runtime at 0x80024038 | selects the 0xC/0xA vs 3/5 arm bits (tick 2's mode-1 path) |
| +0x1C | scale factor | init 1 (all lanes) | the divisor multiplier in func_80027B8C |
| +0x1E | mode-4 param | func_80027C78(a2=4); init 0; re-config +/-1 from get_player_info(0x40, lane) | the mode-4 flag cell |
| +0x20 | param (init 0x1E) | func_80027E80; init 0x1E | read by the mode-4 handler head (0x1E/0xF comparisons) |
| +0x22 | param (init 0x7F) | func_80027E04; init 0x7F | read by the mode-4 handler head (against D_800ABDCC) |
| +0x24 | (getter-only) | func_80027E3C `lh -> return` | zero jal callers in g3_jp — dead as carved |
| +0x26 | mode-8 param | func_80027C78(a2=8); init 0; re-config +/-1 from get_player_info(0x50, lane) | the mode-8 flag cell; the mode-8 tick handler multiplies it by the 127-centered deltas |
| +0x28..+0x36 | the jtbl eight | func_80028144(a0, lane, sel 0..7) via jtbl_800207E8; init +0x34=+100, +0x28=-100, +0x30=-100, +0x2C=+100, +0x36=+100, +0x2A=-100, +0x32=-100, +0x2E=+100 | the +/-100 per-slot fader values; the mode-8 handler reads the bank selected by record+0x38 (sel 0 bank: +0x28/+0x2C/+0x30/+0x34; sel 1 bank: +0x2A/+0x2E/+0x32/+0x36) |
| +0x38 | current-pair selector | func_80027D84; init 0; re-config sets it from get_player_info(0x55, lane) | selects the pending/record pair banks (pass 17's "0 = pending pair") |
| +0x3A..+0x40 | mode-8 shadow halves (pass 17) | func_80029200 | unchanged |
| +0x42 | the mode word | the binding layer | 0 idle / 1 / 2 / 4 / 8 / 0x100 |

The re-config chunk (func_80023EC0/func_80023F40, the per-lane loop
over s5 = lane 0..3, called before the initializer's per-lane reset in
the same region) is the gameinfo cross-link: **get_player_info ids
0x20/0x40/0x50 -> the +/-1 mode-flag cells, 0x21/0x22/0x23 -> through
the two-bank lookup func_80028330 (D_800CFF32 / D_800CFF4A halfword
tables, stride 2) -> A[0]/A[1], 0x55 -> the record+0x38 selector** —
the player record's per-lane music configuration feeds the ramp and
fader parameters directly. (The first func_80028330 call's return is
discarded — machine behavior, recorded as-is.)

## Part 5 — the global ramp-prep family D_800ABB0C..4C

The two-state machine around D_800ABB4C (state 1/2), driven by
func_80027EC0(a0, a1) and func_80027FB0(a0, a1), both called only from
func_80022AFC.s (the initializer 0x80026B40/4C + the per-lane reset
0x80026C40/4C + the runtime config chunk 0x80024088/98):

- func_80027EC0 stores (a0 -> D_800ABB0C, a1 -> D_800ABB14); in state
  2 it computes `D_800ABB2C = 2*a0 - D_800ABB1C`, `D_800ABB34 = 2*a1 -
  D_800ABB24`, `D_800ABB3C = (D_800ABB1C - a0)/4`, `D_800ABB44 =
  (D_800ABB24 - a1)/4` (rounded signed /4) and leaves the state word.
- func_80027FB0 stores (a0 -> D_800ABB1C, a1 -> D_800ABB24); in state
  1 it computes the mirrored products from D_800ABB0C/14 (the same /4
  deltas and reflections) and advances the state.
- The initializer seeds (0x1E, 0x1E) into 0C/14, then (0x2D, 0x2D)
  into 1C/24 — the 30/45 pair mirrors the A/B init values.

This is the GLOBAL companion of the per-lane record parameters: the
same 0x1E/0x2D magnitudes, /4 step sizes, and the "reflection" cells
the mode-4 handler reads (D_800ABB2C at its head). The mode-4 machine
consumes both banks; its complete branch decode stays open (Part 7).

## Evidence table (verified vs open)

| Claim | Level | Backing |
|---|---|---|
| func_80027C28 = raw pair store, record+0x00/+0x02 | verified | full chunk read + all 3 call sites machine-read |
| init (0,0), re-apply un-negated persisted pair, config slam (0, D_800717B4[lane]) | verified | 0x80026B8C/0x80023B30/0x80023D94 chunks |
| mode-2 handler = clamp(old + (byte x full)/div) both channels | verified | func_80029028..func_800291C8 instruction-level |
| full-scale pair = the GsSetOrign words 500/500 | verified | pass 29 cross-link + the initializer's GsSetOrign(0x1F4, 0x1F4) at 0x80026B34 |
| numerators = rec[5]/rec[4] via func_800293FC | verified | pass 17's mode-2 handler + the sh sites at 0x8002940C-28 |
| divisors = (a0/2) x record+0x1C via func_80027B8C, init 352/512 | verified | func_80027B8C + the initializer's (0x2C0, 0x400) call |
| tick 2's flow: publish, tick-1 early exit, mode-1 counter, dispatch, fold, read-back | verified | func_800270E8..func_8002768C end to end |
| the return bits 0x2/0x4/0x8/0x10 and the 0xFD clear | verified | the fold/read-back chunk reads |
| record field map +0x00..+0x42 incl. the jtbl eight (jtbl_800207E8 order machine-read) | verified | per-chunk reads + the jtbl dump |
| the gameinfo cross-link (ids 0x20/0x21/0x22/0x23/0x40/0x50/0x55) | verified | func_80023EC0/F40 jal func_80025C1C sites |
| the persisted trio feeds the dispatcher record via func_800442D4 | verified | the 0x800442D4 chunk reads/writes |
| the L-only changed flag (R-only change returns 0) | verified | func_80029194/C0 branch shape |
| the mode-4 machine's complete branch decode | open | head mapped (D_800AB30C toggle, +0x20/+0x22, D_800ABDCC/ABB2C, A/B bases); the tail is a multi-step fader left for the next pass |
| func_800279CC's snapshot internals | open | pass 29's caller-level facts stand; the body decode stays open |
| the mode-8 handler's full delta chain after the 127-centering | open | head mapped (selector banks, +0x26 products, fullL products at func_80028898); tail open |
| what consumes the position pair downstream of the record (the actual audio output path) | open | the pair's readers are tick 2's read-back, func_80028588's predicate and the mode-4/8 handlers — the SPU-side hand-off is the next question |

## What this closes and what it opens

Closed: pass 29's open (a) — the two halfwords are the lane's L/R
position pair (pan axis +/-500 = the GsSetOrign full-scale pair), the
apply step func_80027C28 is the raw record-pair store with three
machine-read call sites, and the per-lane record's field map is
complete from +0x00 through +0x42 with the mode-flag cells fed from
the gameinfo player record.

Opens: (a) the mode-4 fader machine's complete decode (the A/B/C
arrays' per-sel walk, D_800ABDCC shadow products, the D_800AB30C arm);
(b) the mode-8 handler's delta chain tail; (c) the audio output path —
who translates the position pair / fader banks into the SPU channel
state (the pass-31 candidate); (d) the binding-mask composition inside
func_80026D6C (pass 29's open (b), still standing); (e) when disc
links return, runbook Phase A/B; the fresh-set request rides every
report.
