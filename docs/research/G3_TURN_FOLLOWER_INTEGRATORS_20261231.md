# G3 the turn follower: func_80034228's band + the f72/f74 accumulator integrators (pass 162, 2026-12-31)

Window cron-agent-loop-202612312210 (job 540513 fire 80, first item).
Closes pass 161's Next (1): *func_80034260's band + the f72/f74 accumulator
integrators (who integrates them)*.

HEADLINE: **func_80034228's band is THE TURN FOLLOWER — a rate-limited aim
chaser over the 0xAC-stride pool objects. Each call it re-aims the object
toward its target (the word arm +0x48/+0x4C/+0x50 or the halfword arm
+0x4A/+0x4E/+0x52, transform-gated by +0x24 bit 0x4000 through the
pass-159 type-3/7 transform func_8003360C), computes the aim's pitch/
heading through the pass-161 computor func_800334FC into D_800B8E68/E78,
diffs the aim against the object's follower state f78/f7A, unwinds the
f72/f74 accumulators when the aim flips polarity (the sign-cancellation
zeroing), clamps each per-tick step to the class master record's turn
limits (rec+0xA8 = the pitch limit, rec+0xAA = the heading limit, read
through the object's +0x60 = D_80096E40[class] pointer), and integrates
TWICE: f72 += pitch_step; f78 += f72; f74 += heading_step; f7A += f74.
f78/f7A are the follower state (the object's current facing), f72/f74 are
the applied step. The companion applier func_80034410 turns (f78, f7A) ×
speed(+0x36) into the 2-scaled velocity components +0x38/+0x3C/+0x40,
which the slot-0x13/0x14 ticks add into the position — the turn → move
loop closes end to end.**

## 1. The band entry func_80034228 (the two target arms)

- Prologue `addiu sp, -0x28`; s0 = a0 (the pool object).
- Gate `lh v0, 0x26(s0)`: **the +0x26 halfword picks the coordinate
  mode** (the same f26 word/halfword polarity the pass-156/159 decode
  pinned for the fragment family).
- **The WORD arm** (+0x26 == 0): target = lw +0x48/+0x4C/+0x50, position
  = lw +0x4/+0x8/+0xC; `j func_800342B8` with the first `subu` riding the
  delay slot — the tail-j into the shared consumer.
- **The HALFWORD arm** (+0x26 != 0): lh +0x4A/+0x4E/+0x52 parked to
  sp+0x10/14/18; `lhu +0x24 & 0x4000` — when the bit is set the target
  triple goes through **jal func_8003360C(sp+0x10, sp+0x14, sp+0x18)**,
  the pass-159 type-3/7 transform, in place; then position = lh +0x6/
  +0xA/+0xE minus the (transformed) triple; the sp round-trip through
  halfwords; jal **func_800334FC** (the pass-161 heading computor).

## 2. The diff block + the sign-cancellation (0x800342E0..0x80034338)

- a2 = lhu D_800B8E68 (the aim pitch), a3 = lhu D_800B8E78 (the aim
  heading); headingdiff t0 = a3 − lhu f7A; pitchdiff a0 = a2 − lhu f78.
- **The f72 zero**: `xor v0 = f72 ^ pitchdiff; sll 16; bgez keep; else
  sh zero → f72` — the accumulator is wiped when the stored step and the
  fresh error disagree in sign (the aim flipped past the follower).
- **The f74 zero**: the same shape against t0 (headingdiff).

## 3. THE INTEGRATORS (0x80034338..0x8003440C)

- parent = `lw v1, 0x60(s0)` — the class master record pointer.
- **The pitch integrand** = s16-clamp(pitchdiff, ±s16(lhu rec+0xA8)):
  `bltz a0 → negu v0 = −lim; slt a0 < −lim → a2 = −lim`, the fall tests
  `slt lim < a0 → a2 = +lim`, otherwise the raw diff passes.
- **The heading integrand** = s16-clamp(headingdiff, ±s16(lhu rec+0xAA)),
  the identical bltz/negu/slt shape over the parent's +0xAA halfword.
- **The double integration**: a0 = lhu f72 + a2 (pitch step); v0 = a0 +
  lhu f78 → `sh → f78`; `sh a0 → f72`; a1 = lhu f74 + a3; v1 = a1 + lhu
  f7A → `sh → f7A`; `sh a1 → f74`. **f78/f7A = the follower state,
  f72/f74 = the applied per-tick step** — the object's facing chases the
  aim at a rate bounded by the record's limits, and the sign
  cancellation above keeps the step from winding up against a flipping
  aim.

## 4. The limit source: +0x60 = D_80096E40[class]

- Both spawn paths index the master-record table the same way: the
  attract spawn path `sll v0, 2; lw D_80096E40[...]` → `sw a0, 0x60(s0)`
  @80031F90; the desc spawn func_8003229C `lh v0, 0x2(req); sll 2; lw`
  → `sw v1, 0x60(s0)` @800322D0. **+0x60 = D_80096E40[class]** — the
  per-class master record (pass 158's 48 descs over the 129-entry
  pointer table).
- The band reads rec+0xA8/rec+0xAA as the two turn limits. The data:
  class 0x13 → desc **D_80096084**, class 0x14 → desc **D_80096138**,
  each carrying the word 0x00C800C8 at +0xA8 → **limits ±200 / ±200 per
  tick**; class 0x1c → the default desc **D_8009467C** (a 0x24-byte
  record) whose +0xA8 read lands at 0x80094724 = the word 0x001E001E →
  **limits ±30 / ±30** (the read crosses into the D_800946A0 data —
  deterministic, but the default desc is NOT self-contained).
- The tick table D_8009740C: [0x13] = func_8003B2D4, [0x14] =
  func_8003B574, [0x1c] = func_80038018.

## 5. The tick wiring — all four call sites

- **Slot 0x13** (LIVE): tick func_8003B2D4 → jal func_8003B4F8
  @8003B338 → the **f6E interval countdown**; on expiry the +0x26-gated
  **ANCHOR TARGET store** (D_801788CC/D0/D4 → +0x48/+0x4C/+0x50 — the
  target = the pass-159 anchor globals) then jal func_80034228 @8003B55C.
- **Slot 0x14** (LIVE): tick func_8003B574 → the same anchor store
  inline → jal func_800341D8 → jal func_8003B740 @8003B610 → the f6E
  countdown; on expiry jal func_80034228 @8003B764 with the sh zero
  reload in the delay.
- **Slot 0x1c** (LIVE): tick func_80038018 → jal func_80038158 @800380A4
  → bnez → func_800381A8 (the 5-jal chain: func_800341D8, **the band**
  @800381B0, func_80034410, func_80038410, func_800381E0).
- **THE DEAD FOURTH ARM**: func_80034E4C has ZERO external references;
  its internal chain func_80034E4C → (bnez @80034E68) func_80034E94 →
  (beqz/bgez) func_80034ED8 → jal func_80034228 @80034ED8 is statically
  unreached from the tick walk — the same statically-dead class as the
  pass-160 slot-0x28 defensive entry. Its tail keeps the accumulator
  hygiene though: the −1 sentinel test, jal func_800339A4, and the s16
  >= 0 case zeroes f72/f74 @80034F18/F1C.

## 6. THE APPLIER — the turn → move loop closes

- func_80034410: a0 = lh f78 (the follower heading), s0 = lh +0x36 (the
  per-object speed) → jal func_80031594 (the packed sincos) → the
  products, then the second round on lh f7A (the follower pitch) → the
  2-scaled components → **+0x3C / +0x40 / +0x38**.
- The slot-0x13 tick integrates the position: lw +0x4/+0x8/+0xC +=
  (+0x38/+0x3C/+0x40), with the +0x26 sra-16 mode when the gate is zero
  — the follower state becomes physical motion.

## 7. The lifecycle

- **The allocator func_80032510**: the 0xAC-stride walk over the
  D_80178CC8 pool while lh +0 != 0; on the first class-0 block **sh 0x64
  → fA8 and sh −1 → f30**; pool exhausted → 0. **THE PASS-155 ERRATUM**:
  G3_POPUP_OBJECT_HANDLERS_20261230.md says "a free slot gets fA8 = 0"
  (lines 37/73/202) — the code seeds **fA8 = 100 (0x64)**, the beqz
  delay slot's `ori v0, $zero, 0x64`. Corrected in that doc in this
  window's commit.
- The desc spawn func_8003229C: class = lhu rec+0 → +0x0, f28 = −1,
  f2A = 0, f2C = lhu rec+0xA, f2E = the req chain, f32 = 1, f68 = 0,
  f26 = 0, position words +0x4/+0x8/+0xC from req.
- The 0x60-band per-tick reset func_8003379C: zeroes the velocity words
  +0x34..+0x40 and f72/f74/f76 every call, then chains 337E4 → 338E8 —
  class-0x60 objects keep the accumulators pinned at zero and take their
  aim DIRECTLY (func_80033898's f78/f7A = lhu E68/E78, pass 161 fact E);
  the rate-limited follower belongs to the tick classes 0x13/0x14/0x1c.

## 8. The EU twins at the uniform −0x3E0 shift

- The band = **func_80033E48** (g3org_eu func_8002AF2C.s): the same
  +0x26 gate, the word arm, tail `j func_80033ED8` (= func_800342B8 −
  0x3E0); the diff+integrator block 0x80033F10..0x8003401C byte-shapes
  the same zeroing and double integration.
- The arm = 0x80034AF8 (func_800347C8.s) = func_80034ED8 − 0x3E0 with
  the identical zero tail at 0x80034B38/B3C; the applier = func_80034030
  = func_80034410 − 0x3E0; the reset = 0x800333DC. Every EU jal target
  in the chain = its JP counterpart − 0x3E0 (33E48 = 34228−3E0, 33DF8 =
  341D8−3E0, 34030 = 34410−3E0, 33C48 = 34028−3E0, 335C4 = 339A4−3E0,
  3500C = 353EC−3E0).

## 9. The writer census

- **f78/f7A** (the follower state): the 0x60-band direct copy
  {800338D0/D4}, eight state-clone pairs in func_80034BA8.s {80036864/70,
  8003699C/A8, 80036AB8/C4, 80036BF0/C0C, 80036CA4/CAC, 80036CB8/CC4,
  80036E10/E20, 8003706C/708C}, and the band's rate-limited pair
  {800343E8/800343F4} — **the band is the ONLY rate-limited writer**.
- **f72/f74** (the accumulators): the reset {800337BC/C0}, the
  sign-cancellation {8003431C/34334}, the integration {800343F8/343FC},
  the dead-arm zero {80034F18/F1C}, and the six STATE-CLONE clears
  {80036894/98, 800369CC/D0, 80036AEC/F0, 80036BFC/00, 80036D5C/60,
  80036E8C/90} — the clone quartets copy the aim f78/f7A into the fresh
  object and start its accumulators at zero.

## 10. Next

1. func_80036630/366A4/36C24's bands — the facing-store/clone callers
   per tick class (pass 161 Next (2), open).
2. func_80031E78 + func_80031F5C's full body + the 0x80092224/0x800939F4
   lists (pass 160 Next (2), open).
3. D_800B8D70/D_800B8E90 (pass 160 Next (3), open — the pass-156
   mode-timeline close).
4. The slot-0x13/0x14 ticks' remaining bodies (func_8003B2D4's tail
   after func_80034410: the +0xA4 bound, func_80035E74, func_80033314,
   the D_800B9440 jitter, func_8003471C) + the live-census cross-check
   (pass 160 Next (4), open).
5. The SsGetNck/func_80034B74 carve oddities → the curation lane (pass
   160's parked items).
6. THE STALE SWEEP: re-adjudicated this window — **fair = 0** outside
   the lane (the two tool-OPEN rows re-validated as hand-PARKED: g3_jp
   func_800629A0 = the scan duplicate-name name-holder, test-pinned;
   slps_00270 func_80036CFC = the cross-target adopted name, the g3_eu
   jal @asm/g3_eu/nonmatchings/func_800338AC.s:4431 still live). The
   standing surface stays the research lane; the fresh-set request rides
   the report (day ~85).
