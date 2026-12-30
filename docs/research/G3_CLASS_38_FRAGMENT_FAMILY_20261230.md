# G3 the class-0x38 fragment family — the tick chain, the arena clamp, the
# gravity, the impact-flash reclass, the script-driven clamp-mode timeline,
# the two spawn waves, and the quad-module mirror (pass 156, 2026-12-30)

Window cron-agent-loop-202612301410 (job 540513 fire 77). Closes fire 75's
Next (1) = pass 155's Next (1): *the class-0x38 family func_8003B020/
func_8003B054/func_8003B078 (the f6C countdown, the f4/f8/fC integration
with the D_800B8E90 gate) and its render path — the popup movers'
integration counterpart*.

HEADLINE: **the class-0x38 objects are the game's physics fragments (debris)
— spawned in two waves from a dying parent's script stream, integrated with
gravity against a script-driven arena clamp, spun through the packed sincos,
rendered as type-0/type-1 stream records, killed by countdown expiry OR
reclassed into the class-0x31 impact flash on ANY bound contact.** The tick
table D_8009740C (indexed by the class byte over the FULL 124-slot walk
func_80031C2C) routes class 0x38 to func_8003B020; the clamp's mode word
D_800B8E90 and Y floor D_800B8D70 are loaded from an 8-byte command
timeline at D_800973D4 gated by the phase counter D_800B90A0; the EU twin
(func_8003AC40, mode word D_800B96A4 = JP + 0x814) confirms the family
module-wide, and the same gravity constant sits in all four game modules.

## 1. The full-pool walk and the tick table

- func_80031C2C (prologue): s0 = D_80178CC8 (THE SAME POOL the popup walk
  reads), s2 = D_8009740C. func_80031C54: v0 = lh 0(s0) (the class byte),
  tick = lw [s2 + class*4], `jalr` with a0 = s0; s0 += 0xAC; then jal
  func_800323CC (the global counter step) after EVERY tick; the loop bound
  = slti (s1+1) < 0x7C — **124 slots, vs the popup walk's 4**.
- D_8009740C = 256 word rows indexed by the class byte (word-verified):
  slot 0x38 = func_8003B020 (the fragment tick), slot 0x31 = func_8003793C
  (the impact-flash tick), slot 0x30 = func_800378F0, slot 7 = func_80031CB8
  (a pure no-op — the popup walk owns class 7), slots 1/2/3 =
  func_80031CC0/31CE0/31D00 (small per-class ticks), and the DEFAULT slot 0
  = func_80031CB0 = `jr ra` with delay `sh zero, 0x0(a0)` — **free cells
  are actively re-zeroed every walk**.
- The popup family (classes 1..7) is therefore walked TWICE: the popup walk
  (pass 155) drives the four slots 0..3's animation machines; this walk
  re-zeroes/leaves-alone the free and popup classes; class 0x38+ objects
  (anywhere in the 124 slots) tick here.

## 2. The tick chain (func_8003B020 .. func_8003B160)

- func_8003B020 (0x34): f6C--; the sign test on the NEW value — non-negative
  falls into func_8003B054; **negative -> the epilogue with delay `sh zero,
  0x0(s0)` = THE FREE (f0 = 0 = the allocator's free marker)**. The
  countdown seed = f6C (the initializer's lhu rec+2).
- func_8003B054 (0x24, the velocity normalize): a2/a3/t0 = lw f38/f3C/f40;
  lh f26 — **f26 != 0 -> the RAW velocity words; f26 == 0 -> sra 16 all
  three** (the integer parts — the f26 == 0 mode carries 16.16-packed
  velocities).
- func_8003B078 (0x64, the integration + gravity): f4 += a2, f8 += a3,
  fC += t0 (the delay store); **a1 = lh D_800B8E90 (THE MODE WORD)** —
  mode == 0 -> jump straight to func_8003B0F0 (no gravity, no clamp); mode
  != 0 -> v1 = 0xFFFEDE78 = **-74120**, and `f3C = f3C - 74120` in the jal
  delay = **THE GRAVITY** (the Y velocity loses 74120 per tick — as 16.16,
  about -1.13 units/tick), then func_8003B170 = the clamp.
- func_8003B170 (0x50, the arena bound clamp): loads f4/f8/fC; **the f26
  polarity is OPPOSITE to func_8003B054 — f26 == 0 -> RAW positions for the
  compare, f26 != 0 -> sra 16**. So f26 selects WHICH side is packed: 0 =
  packed velocities/integer positions, nonzero = integer velocities/packed
  positions. The clamp compares against integer constants either way.
- func_8003B1C0 (the Y floor): Y < lw D_800B8D70 -> Y = the floor, hit flag
  a1 = 1. Y has NO ceiling.
- func_8003B1E0/func_8003B214 (the Z band, mode >= 2 via sltiu 2): Z >
  0x324C2 (205762) -> Z = 0x324C3 (205763) + flag; else Z > 0x322CE (200398)
  -> the free band; else Z <= 200398 -> Z = 0x322CF (200399) + flag. The Z
  free band = [200399, 205763] (about 500 game units tall).
- func_8003B230/func_8003B25C (the X band, mode >= 3 via sltiu 3): X >
  0xF5A7 (62887) -> X = 0xF5A8 (62888) + flag; else X > 0xF47B (62843) ->
  free; else X <= 62843 -> X = 0xF47C (62844) + flag. The X free band =
  [62844, 62888]. Both edges snap one past the compare constant — the
  constants are the last-free-cell tests, the clamped values are the edge
  cells.
- func_8003B270/func_8003B280 (the return): flag set -> store f26 = 0 (THE
  POST-CLAMP ZERO — after any bound contact the object switches to the
  packed-velocity representation), store the clamped f4/f8/fC, return v0 =
  1; no flag -> return v0 = 0 with the positions untouched.
- func_8003B0DC (reached on v0 == 0): **lh f84 != 0 -> f6C = 1 — the one-
  tick keep-alive** (see §6: f84 = 1 is wave B's never-expire). f84 == 0 ->
  fall into the angle walk.
- func_8003B0F0 (0x68, the angle walk + render): f10 += f4A, f12 += f4E,
  f14 += f52 (each stored in the NEXT call's delay slot — the classic MIPS
  shuffle), three func_80031594 packed-sincos calls -> f18/f1C/f20; then
  **f26 == 0 -> jal func_80032BC0(s0) = the TYPE-0 appender; f26 != 0 ->
  jal func_80032C40(s0) = the TYPE-1 appender** (via func_8003B158).

## 3. The render path (the appender band)

- The five thunks over func_80032C60(obj, type): func_80032BC0 = type 0,
  func_80032C40 = type 1, func_80032C00 = type 3 (the popup family's),
  func_80032C20 = type 0x21, func_80032BE0 = type 0x23.
- func_80032C60: the D_800B91D0 enable gate; the D_800B8F48 count >= 0x2F4
  (756) -> printf overflow and skip; else the record at the cursor lw
  D_800B9200. **TWO SHAPES**: the f30 == 1 AND phase-counter < 0x21C0 path
  (func_80032CA8) writes {type@0, **0x1C2**@2, f4@4, f8@8, fC@C, f10@10,
  f12@12, f14@14}; the default (func_80032D2C) writes {type@0, **f30**@2
  (THE MODEL KEY), the same body}. func_80032D94: count++, cursor += 0x18
  (THE RECORD STRIDE), rec+0x14 = f14, rec+0x16 = 4 (the cap?).
- The class-0x38 fragment carries f30 = lhu rec+0 from its spawn row — the
  record tag is the model key unless the row's key halfword == 1 (the
  key-less early-game shape).

## 4. The deaths: countdown vs bound contact

- func_8003B298 (the clamp-hit reclass, jal'd from func_8003B078 when the
  clamp returned 1): **f0 = 0x31**, jal func_800379CC(obj, obj, **3**) —
  the effect init with ROW 3 of D_80097858 — then jal func_8003793C(obj)
  (one 0x31 tick immediately).
- func_8003AABC (the second reclass site, in the mode-machine band): the
  same pattern with the effect row = **lh parent+0xBA** (per-parent row
  select) — func_800379CC(s3, s3, lh s5+0xBA), f0 = 0x31, the tick.
- func_80037A1C(obj, idx): row = D_80097858 + idx*16 (0x10-byte rows);
  f10 = h(row+0), f12 = h(+2), f14 = h(+4), f16 = h(+6), f18 = h(+8),
  f1E = 0, f28 = 0, f1C = h(+0xA), **f1A = -f1C** (the accumulator starts
  one tick negative).
- func_8003793C (the class-0x31 tick, table slot 0x31): f12 += f1E; f1A +=
  f1C; the cap test (f1A & 0xFFFF) < lhu f18 — fail -> `sh zero, 0x0(a2)` =
  FREE (self-expiring); pass -> v0 = (acc << 16) >> 20 = (acc >> 4) & 0xFFF;
  **f30 = lhu f10 + v0** (the count-up tag), append via func_80032E24 (the
  type-4 appender of the func_80032EC4 family) or func_80032EA4 when f26
  != 0.
- D_80097858 row 3 (0x80097888, word-verified) = {0x0335, 0x0040, 0x01FF,
  0x0004, 0x0180, 0x0010} = f10 = 821, f12 = 64, f14 = 511, f16 = 4, f18 =
  384 (the cap), f1C = 16 (the rate): **the flash's f30 walks 821 -> 845
  over 25 ticks then frees**. Row 0 = {0x0335, 0x00C8, ...} (f12 = 200),
  row 1 = {0x0392, ...}, row 2 = {0x034D, ...} — the rows differ in the
  seed and the f12 rate.
- So a fragment's two deaths: **countdown expiry -> silent free; ANY bound
  contact (floor/wall/ceiling band) -> the 0x31 impact flash (25 ticks of
  a counting tag) then free**.

## 5. The script-driven clamp timeline

- func_80031BE0 (the loader, called once per frame by the mode band): a1 =
  lw D_800B8D88 (the cursor); gate = lhu cursor+0; if lhu D_800B90A0 (THE
  PHASE COUNTER) >= gate -> **cursor += 8, D_800B8E90 = lhu cursor+2,
  D_800B8D70 = lw cursor+4**; else leave. func_80031B28 = the init: the
  cursor starts at **D_800973D4** (v0 carried from func_80031B10's tail);
  D_800B8DC0 = 0, D_800B8D90 = 0.
- D_800973D4 = seven 8-byte rows {u16 gate, u16 mode, u32 floor}
  (word-verified): {0, 0, 0}; {**5063**, mode **1**, 0}; {6303, 0, 0};
  {**7750**, mode **1**, **0xFFFFFA00 = -1536** — THE FLOOR DROP};
  {8300, 0, 0}; {8990, 0, 0}; {65535, 0, 0} (the terminal never-fire).
  Interpretation: the arena opens in mode 1 (Y floor only) at phase 5063,
  tightens to mode 2 (the Z band) at 7750 WITH the floor dropping to -1536,
  and mode 3 (the X band) never fires in this list — the modes are the
  per-round stage gates. Byte-verified rows; the stage semantics are
  inference.
- D_800B90A0 is WRITTEN once found: 0x80023890 = `D_800B90A0 = a0 << 1`,
  gated by D_800B93C8 == 1 (the func_80023100 band) — the counter is 2x a
  game variable, and the appender reads it with the 0x21C0 (8640) cap.

## 6. The spawner: two waves from the parent's stream

- func_8003AF10(parent, obj, rec) (the pass-155 initializer, sharpened):
  f0 = 0x38, f28 = 0, the parent copy (f26 halfword, f4/f8/fC words, f10/
  f12/f14 halfs, f18/f1C/f20 words), f30 = lhu rec+0, f48/f4C/f50 = 0,
  **f6C = lhu rec+2 stored in the jal func_800323CC delay** (the countdown
  seed), and the D_800B9440 & 0xC select: == 4 -> f4A = 0x500, == 8 ->
  f52 = 0x500, else f4E = 0x500 (THE SPIN AXIS, phase-picked).
- func_800323CC = **D_800B9440 = 5*n + 1** — the counter steps +5 per call
  (once per walked slot by the full-pool walk, once per spawn by the
  initializer); the & 0xC axis select reads its low bits (4 phases).
- func_8003AB28 (wave A prologue): s3 = the parent; v0 = lw parent+0x60
  (the parent's data block); v1 = lh v0+0xE; s2 = the pool; **s6 =
  D_801788F8** (the global angle halfwords +0/+2); **s5 = D_80097338[v1]**
  (the script-stream base); fp/s7 = the stack transform outs; s4 = s5 + 8.
- func_8003AD90 (wave B prologue): the same s3/s5/s2/s4 without s6/fp/s7 —
  wave B reads the parent's OWN 0x78/0x7A angles instead.
- THE STREAM ROWS: **each row = 0xA bytes = 5 halfwords {key, countdown,
  speed, dA, dB}** — rec+0 = the key (f30), rec+2 = the countdown seed,
  rec+4 = the speed (sign-extended), rec+6 = dA (sign-ext >> 2), rec+8 =
  dB (sign-ext >> 1). The row-key halfword's SIGN BIT terminates the walk
  (negative = end); the D_80097338 blocks are 0xFFFF-terminated script
  streams (the terminators read as negative keys).
- func_8003AB94 (wave A loop): obj = func_800324BC(pool); func_8003AF10
  (parent, obj, s5); **f84 = 0**; **f6C >>= 1 (THE SEED HALVED)**; the
  angles = lh D_801788F8[0] + dA and lh D_801788F8[2] + dB through
  func_80031594 twice, then func_800332C8(angle1, angle2, sp+0x18, fp) (the
  transform triple to the stack); s0 = the speed; a1/a2/a0 = 2 x (out x
  speed) for the three outputs; **the parent's f26 splits the assembly**:
  f26 == 0 -> add the parent's -0xC/-0xA/-0x8 halfwords SIGN-EXTENDED (<< 16
  = the packed inherited term); f26 != 0 (func_8003ACA0) -> store the 2*out*
  speed triple first, then walk the parent's 0x78/0x7A through sincos +
  func_800332C8 with the parent+0x36 multiplier and add 2*(out*parent36) to
  each velocity word. s4 += 0xA, s5 += 0xA; loop.
- func_8003ADE4 (wave B loop): same alloc/init; **f84 = 1**; the angles =
  the parent's lh 0x78 + rec+6 and lh 0x7A + rec+8 (RAW halfword adds, no
  shifts); func_800332C8(s1, v0, sp+0x18, sp+0x1A); the velocities = 2*(out
  x speed) + **the parent's own f38/f3C/f40 >> 1** (THE PARENT VELOCITY
  HALVED); s5 += 0xA; s4 += 0xA; loop.
- THE FOUR CALL SITES (all in the mode-machine op band): jal func_8003AB28
  at **0x80034FB4** (func_80034F90's op: the func_80035E74 WINDOW test —
  func_80035D0C coords, Y' = Y + 0x1555 < 2x0x1555, X' = X + {0x16C1 mode-0
  / 0x1A4F otherwise} < 2x-that, D_800B8ED0 selects — in-window spawns wave
  A, out-of-window frees the object) and at **0x8003892C** (behind the
  s4+0xE2 negative gate + func_800424F0); jal func_8003AD90 at **0x80037D10**
  (wave B, then f0 = **0x30** + func_80037D58 + func_800379F0 +
  func_8003793C on the parent — the parent becomes a class-0x30 effect) and
  at **0x80038824** (wave B + func_800425C4 + D_800B8FC0++ + func_800379F0
  + f0 = **0x31** + func_8003793C on s2 — the parent becomes the 0x31
  flash).
- The keep-alive loop closes: wave B's f84 = 1 makes func_8003B0DC extend
  f6C by one tick EVERY tick — wave-B fragments persist until a bound
  contact (or an external kill); the 0x8003AAE8 band shows f84 being
  DECREMENTED (lhu; -1; sh) elsewhere, so f84 is a COUNT not a boolean.

## 7. The quad-module mirror

- g3org_eu: func_8003AC40 = the tick twin (the same 0x34 shape, the f6C
  countdown, the same free arm), func_8003AC74 = the normalize twin,
  func_8003AC98 = the integration twin with THE EU MODE WORD **D_800B96A4**
  (JP D_800B8E90 + 0x814) and the same gravity constant 0xFFFEDE78 at
  0x8003ACC8 (the -0x3E0 band shift, matching pass 155's mapping).
- g3_jp / g3_eu: the same gravity constant at 0x8003DB94 (func_80033C44.s)
  and 0x8003D7FC (func_800338AC.s) — **all four game modules embed the
  fragment family** (the g3/g3org band twins at their own shifts; the
  per-target census of the sibling tables is a Next).
- NOTE: g3_eu's OWN label func_8003B020 is a DIFFERENT function (a
  mode-machine op switch with jtbl_80020E50) — the address collision is
  incidental, NOT a twin; the EU twins live at their shifted addresses.

## 8. Corrections banked over earlier passes

- pass 155's V said "D_80097338 = 7 pointer rows" — the dlabel bounds give
  **13 rows** (D_800970FC .. D_80097310); pass 155's U said the popup pool
  ends at D_8017BE80 = 74 objects — the FULL-POOL walk covers **124 slots**
  (0x7C bound); both corrected here.
- pass 155's Next list's "the f84 flag's consumer" = ANSWERED: the consumer
  is func_8003B0DC (the one-tick keep-alive), the writers are the spawn
  walks (0/1) plus the decrementing band at 0x8003AAE8.

## 9. Next

1. The class-0x30 effect (table slot 0x30 = func_800378F0) and func_80037
   D58 — the OTHER parent-death reclass — plus the func_80032EC4 record
   family (the type-4/6/0x24/0x26/0x27 appenders) shape.
2. The stream-row sources: decode the D_80097338 blocks as script rows
   {key, countdown, speed, dA, dB} — the keys, speeds and deltas per
   parent type; which parents (lh block+0xE) map to which stream.
3. The phase counter's variable (the 2x source at 0x80023890) and the
   D_800B93C8 gate — the stage/round mapping for the clamp timeline's
   gates 5063/6303/7750/8300/8990.
4. The mode-machine ops that spawn waves A/B (the op dispatch around
   0x80034F90/0x80037D10/0x80038804/0x800388D0) — which script opcodes
   reach them, and the func_80035E74 window test's role in the spawn
   policy.
5. The popup-band hooks func_800425C4/func_800424F0 called beside the wave
   spawns (fire 75's registry consumers still open).
6. THE STALE SWEEP (43 rows) as the Law Zero standing surface; the fresh-
   set request rides the report (day ~83).
