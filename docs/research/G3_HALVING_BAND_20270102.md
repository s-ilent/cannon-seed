# G3 — The Halving Band (R1 pass 174)

Window: cron-202701022210 (job 540513's fire 86, 2027-01-02). Working surface:
fire 85's Next (2) — func_80037A84's +0x12/0x18 srl-halving band (pass 158's
open item, first flagged in G3_CLASS_28_29_EMITTERS_AND_GATE_STREAMS). All
facts byte-verified against `asm/g3org_jp/nonmatchings/func_80034BA8.s` plus
the mainmenu_eu census; `scripts/pass174_halving_band.py` re-derives all 11
facts (exit 0). Read-only research: no C/asm/yaml edits, no match claim
changed.

## Headline

**func_80037A84 = THE RE-ARM + ACCUMULATOR-HALVING FORMULA: after the
func_800379F0 row re-seed it halves the +0x12 accumulator (SRL 1), divides
the half by the +0x18 bound >> 4 (SRL 4) through the gcc div pipeline (break
7 zero guard + the break 6 −1/INT_MIN overflow trap), writes the quotient
into +0x1E — the func_8003793C per-tick increment — and the half back into
+0x12. The class-0x31 flash-spawn block (func_80037BF8) feeds it from the
−100-scaled velocity terms integrated into the child's position triple, and
the alloc-fail death path (func_80037D10) halves the PARENT's velocity
triple (+0x38/3C/40, SRA 1) instead. Two distinct halving idioms: SRL on the
+0x12 counter (unsigned), SRA on the velocities (signed).**

## A. The formula

- `jal func_800379F0(a0, a1)` runs first (the row re-seed; the delay slot
  parks s0 = a1 = the object). func_800379F0 re-seeds obj+0x10..0x28 from
  the record's D_80097858 row (pass 172) — the retail rows' +0xC = 0 seed
  +0x1A/+0x1C/+0x1E/+0x28 to zero, THEN func_80037A84 overwrites +0x1E with
  the real quotient. The pair is one atomic re-arm.
- acc = lhu obj+0x12; bound = lhu obj+0x18 (the D_80097858 row's hw4, the
  {0x80, 0xC0, 0x100, 0x180} set from pass 172).
- halved = acc >> 1 (SRL — the counter is treated unsigned); denom = bound
  >> 4 (so 0x80→8, 0xC0→0xC, 0x100→0x10, 0x180→0x18).
- denom == 0 (bound < 0x10) skips the div: a0 = halved. Otherwise
  `div v1, v0` with the break-7 zero guard (dead here — denom ≠ 0 checked)
  and func_80037AC4 = the standard gcc overflow trap (`addiu at, −1; bne
  quotient, at; lui at, 0x80000000>>16; bne divisor, at; break 6` — the
  −1/INT_MIN case); func_80037ADC = `mflo → a0`.
- func_80037AE8 (both paths): `sh a0 → obj+0x1E` (THE NEW INCREMENT) and
  `sh a1 → obj+0x12` (the halved accumulator).
- THE FORMULA: **obj+0x1E := (obj+0x12 >> 1) / (obj+0x18 >> 4), obj+0x12 :=
  obj+0x12 >> 1**. func_8003793C (pass 172) then integrates +0x12 += +0x1E
  per tick toward the +0x18 wrap test. The band is the pacing oscillator
  that keeps the flash-lifetime accumulator away from (or walks it into) the
  wrap death.

## B. The producer — the flash-spawn block

- func_80037BF8 (entered from func_80037B90's tail — the slot-0x29 flash
  spawner's +0x70 sub-countdown: `bnez → 37BF8`, and the +0x70 == 1 fall
  reaches it too after `sh 0 → +0x6C`):
  - `lhu +0x84 → sh +0x6E` in the jal delay slot (pass 158's f6E = lhu f84
    copy); `s1 = jal func_80037B28` — the child alloc from the **D_8017BE80
    pool** (via func_80037B50); s1 == 0 → func_80037D10 (the death).
  - `ori 0x31 → sh child+0`; `lhu +0x26 → sh child+0x26` (the format flag
    copied).
  - THE −100-SCALED VELOCITY TERMS: t0 = lh obj+0x1A (the angle);
    a3 = ((t0 · lh +0x1C) · 2) >> 16, then `mult a3, −0x64 → mflo a3`;
    t1 = lh +0x18 · −100; t0 = ((t0 · lh +0x1E) · 2) >> 16 · −100; the
    +0x26 gate: nonzero → `jal func_80037CB0` with `addu t0, t0, t0` in the
    delay slot (the RAW-WORD path — pass 167's raw-words velocity format),
    zero → the fall path does `sra a3/t1/t0, 16` (the sra-16 format).
- func_80037CB0 = THE POSITION INTEGRATE: v0/v1/a2 = lw child+0x4/8/0xC (the
  child's position triple); the three terms added in; `sw` back to
  child+0x4/8/0xC (the 0xC store rides the jal delay slot);
  `jal func_80037A84(parent, child)` — the re-arm + halving tail.

## C. The death path — the second halving idiom

- func_80037D58(a0, a1) = THE VELOCITY-HALF HELPER: lw a0+0x38/3C/40 (THE
  VELOCITY TRIPLE — the same fields pass 167's +0x26 velocity-format
  dispatch reads), **sra >> 1 each** (signed halves), sw to a1+0x38/3C/40.
  The SRA (arithmetic) vs func_80037A84's SRL (logical) on +0x12 is the
  band's two halving idioms.
- func_80037D10 = THE ALLOC-FAIL DEATH: `jal func_8003AD90(parent)` (pass
  158's wave B), `ori 0x30 → sh parent+0` (THE 0x30 RECLASS), s1 = s0,
  `jal func_80037D58(self, self)` (the self-halve), then the re-arm pair
  `jal func_800379F0(self, self)` + `jal func_8003793C(self)`.

## D. The census

- func_80037A84 has exactly ONE caller: the jal inside func_80037CB0. The
  whole halving band is the flash-spawn path's private machinery.
- func_80037CB0 is entered twice from func_80037BF8 (the +0x26 ≠ 0 bnez and
  the == 0 fall-through).
- The mainmenu_eu twin band: func_80034EBC.s branches to func_80037CB0
  exactly twice (the `beq $v0, $s0` @80037BEC and the `j` @80037CA0) and
  carries its OWN func_80037CB0 block (0x20) — the same band exists in
  mainmenu_eu at the same VAs with its own shape. Census only; any
  cross-target reading stays out of scope here.
