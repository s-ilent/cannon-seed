# G3 the popup-object handlers — the two state machines over the D_80178CC8
# pool, the nine handler arms, the shared init/tick helpers, the math layer
# (func_80031594 packed sincos, func_8003184C octant atan2), the JP aux3 tail
# DECODED via the EU twin, and the allocation layer (pass 155, 2026-12-30)

Window cron-agent-loop-202612300610 (job 540513 fire 76). Closes fire 75's
Next (1): *the popup-object handlers func_80042908/42990/42A60/42A94/42AF8/
42B7C/42BFC/42C1C/42C4C — the five-branch state machines, the field maps,
the coordinate chains, who allocates the objects*.

HEADLINE: **the popup band is two parallel 4/5-state machines over a 74-slot
0xAC-stride pool, driven by a class byte, fed by a stream-written param, and
rendered through the pass-146 type-3 stream.** The walk func_800414C8/
func_800414F0 dispatches lh +0 (the class) over the 8-word table D_80021DD0:
class 0 = free, classes 1 and 7 = the if-else machine func_80042874 (states
{atan2-spawn, countdown, f4/fC mover, class-gated finish}), classes 2..6 =
the jtbl machine func_800427E4 (states {0x7000-spawn, countdown, fE mover,
ramp, terminal appender}). Every tick that a handler runs, the object is
appended to the type-3 stream via func_80032C00 -> func_80032C60(obj, 3),
whose model key = lhu +0x30 — the f30 cell the spawners set to f76 + 0x2F.
AND: the JP `intr_start_aux3` misfile is now FULLY DECODED — its 22 words
are func_80042990's true tail (f38 = -20·sin θ, f40 = -20·cos θ, state++),
proven word-for-word against the EU twin func_800425B0's properly-classified
inline tail; the EU `intr_start_aux3` is a DIFFERENT misfile (the func_80042528
body = the func_80042908 twin). Both remain parked read-only for curation.

## 1. The walk and the class table

- func_800414C8 (prologue): s0 = D_80178CC8, s1 = 0, s2 = D_80021DD0;
  func_800414F0: v1 = lh 0(s0); v1 > 7 -> skip; else `jr [D_80021DD0 + v1*4]`;
  func_80041538: s0 += 0xAC, loop while (s1+1) < 4 — FOUR popup objects of
  stride 0xAC at D_80178CC8[0..3].
- D_80021DD0 (word-verified) = {0x80041534, 0x8004151C, 0x8004152C x5,
  0x8004151C}: index 0 = the skip arm (s1 += 1 only), 1 and 7 -> jal
  func_80042874(a0 = s0), 2..6 -> jal func_800427E4(a0 = s0).
- The class byte is the ALLOCATOR's free marker too: func_80032510 walks
  0xAC stride while lh +0 != 0; a free slot (class 0) gets fA8 = 0x64 (100,
  erratum corrected by pass 162 — the seed value, not 0), f30 = -1.
- The pool: D_80178CC8..D_8017BE80 = 0x31B8 = 74 objects of 0xAC
  (func_800324BC(start) = the forward allocator with the end pinned at
  D_8017BE80; func_800324E4(end) = the reverse allocator rooted at
  D_80178CC8). The 0x7B-object wipe func_80041F08/func_80041F14 (pass 154)
  clears f2A across the pool; the popup walk reads only the first 4.

## 2. The two machines

- THE JTLB MACHINE func_800427E4 (classes 2..6): state = lh 0x24(a0);
  (4 < state) -> func_80042864 (the load-ra epilogue); else jr
  jtbl_80021E20[state] = 5 words {0x8004281C, 0x8004282C, 0x8004283C,
  0x8004284C, 0x8004285C} -> jal {func_80042908, func_80042A60,
  func_80042A94, func_80042B7C, func_80042BFC}, each arm ends
  `j func_80042864`.
- THE IF-ELSE MACHINE func_80042874 (classes 1 and 7): state 0 ->
  func_800428C0 -> jal func_80042990 (the atan2 spawner); 1 -> func_800428D0
  -> jal func_80042A60 (the countdown, shared); 2 -> func_800428E0 -> jal
  func_80042AF8 (the f4/fC mover); 3 -> func_800428F0 -> jal func_80042C1C
  (the class gate); default -> func_800428F8 (the epilogue).
- THE CLASS GATE func_80042C1C: lh f0 == 1 -> jal func_80032C00 (append) then
  `j func_80042CE8` (the shared epilogue); ELSE falls through into
  func_80042C4C (the ramp-reverse). Classes 1 and 7 run the same machine and
  split here: class 1's state 3 = a plain appender, class 7's = the model-swap
  reverse ramp. That is why D_80021DD0 lists the if-else machine twice.

## 3. The handlers (the field map)

Object fields used (0xAC stride, offsets from the object pointer):
f0 = class, f4/f8/fC = position words, f6/fA = halfword position copies,
fE = the fE-mover counter, f10/f12/f14 = three angles, f18/f1C/f20 = packed
sincos caches, f24 = state, f26 = copied parent field, f28 = sub-class,
f30 = MODEL KEY (lhu'd by the type-3 appender), f38/f40 = velocity words,
f42 = the fE step, f48/f50 = crossing limits, f4A/f4E/f52 = velocity triple,
f5C/f60 = allocator zeroes, f66 = the countdown seed, f6C/f70/f72/f74 =
class-0x38/transform fields, f76 = THE PARAM (stream-written), f78 = ramp,
f7A/f7C/f7E/f80 = the shadow cells, f84 = spawn flag, fA8 = allocator seed
0x64 (100 — erratum corrected by pass 162).

- func_80042908 (jtbl state 0, the 0x7000 spawner): f30 = f76 + 0x2F; f66 =
  D_80098378[f76 & 7] (delay-stored around the jal func_80042D28); f6 = lhu
  f4A, fA = lhu f4E; fE = 0x7000; jal func_80042DC4 (the reset quad); f42 =
  0x100; state++.
- func_80042990 (if-else state 0, the atan2 spawner): same f30/f66 opening;
  f6 = 0, fA = -0x80, fE = 0x100 (NOT 0x7000); jal func_80042DC4; a0 = lh f4A,
  a1 = lh f52 -> jal func_8003184C (θ = the octant atan2) -> jal
  func_80031594(θ) with delay `addu a0, v0` -> THE TAIL (§5).
- func_80042A60 (BOTH machines' state 1): f66--; (f66-1) >= 0 -> the 2-insn
  early return func_80042A8C; else state++. The seed = D_80098378[f76 & 7] =
  {1, 150, 33, 25, 17, 9, 1, 150}.
- func_80042A94 (jtbl state 2, the fE mover): a0 = fE - f52; v1 = fE - f42;
  the crossing test = xor((fE - f42 - f52), (fE - f52)) sign; no cross ->
  fE = fE - f42 (the integration — f42 = 0x100 per tick toward the f52 stop);
  cross -> fE = f52 AND state++; func_80042ADC ends with jal func_80032C00 —
  the object is appended EVERY tick.
- func_80042AF8 + func_80042B28 + func_80042B64 (if-else state 2, the f4/fC
  mover): X leg — (f4 - f38 - f48) xor (f4 - f48) sign test; cross -> v1 = lh
  f4A else v1 = f4 unchanged; `sw v1, 0x4(a0)`. Y leg — (fC - f40 - f50) xor
  (fC - f50); cross -> v1 = lw f50 AND state++ (only the Y leg advances);
  func_80042B64 stores fC (in the jal delay) and appends. The f4 += f38 /
  fC += f40 integration itself happens in the class-0x38 tick code
  (func_8003B054: f4 += f38-word, f8 += f3C-word, fC += f40-word with the
  D_800B8E90 gate) — the mover only tests and resets.
- func_80042B7C + func_80042BBC (jtbl state 3, the ramp): per tick
  f78 += 0x800 (11.25° in 0x10000-turn units) and f12 -= 0x800 (the value
  computed in the bnez delay, stored in CALL1's delay inside func_80042BBC);
  when f78 wraps past 0xFFFF (32 ticks = one full turn) -> f12 = 0x7FFF and
  state++; else func_80042BBC: f18 = sincos(f10), f1C = sincos(f12 new),
  f20 = sincos(f14) — each call's return lands in the NEXT call's delay slot
  (the classic MIPS result shuffle) — then jal func_80032C00(s0).
- func_80042BFC (jtbl state 4): jal func_80032C00(a0) and return — the
  terminal appender, no state change (the object renders every tick until
  killed elsewhere).
- func_80042C4C (class 7, if-else state 3, the ramp-reverse): R =
  sincos(f12) -> f1C; append; then f30 = 0x36 (THE MODEL-KEY SWAP — the
  rendered model changes mid-animation); the four fields f30/f10/f12/f14
  saved to the shadow f7A/f7C/f7E/f80; f78 -= 0x400 (the reverse ramp, twice
  the forward rate would be 0x800 — this is half); f12 = f78 - 0x400 (via the
  jal delay `sh v0, 0x12(s0)`); the angles re-walked (f18 = sincos(f10), f1C =
  sincos(f12 new), f20 = sincos(f14)); append; then the shadow restored into
  f30/f10/f12/f14. Note 0x36 = 54 = 0x2F + 7: the swap model is the key the
  param-7 popup would carry — coincidence or intent not resolved here.
- func_80042CE8 = the shared epilogue (lw ra; lw s0; jr ra; addiu sp).
- func_80042CF8 = jal func_800334FC(f6, fA, fE) — the three-angle matrix
  setter over D_800B8E68/D_800B8E78 (the D_800B8E78 zero path banked).

## 4. The shared init helpers

- func_80042DC4 = the reset quad: f78 = 0, f10 = 0, f12 = 0x7FFF, f14 = 0,
  f18 = 0x7FFF (the last as a WORD store — two halfwords).
- func_80042D28 = the swing-row selector: base = D_80098360; lh f76 == 1 or
  == 7 -> base = D_80098360 + 0xC (the second row).
- func_80042D5C = the velocity walk: a0 = lh [base + f74*2 + 2] = the swing
  halfword row[f74 + 1]; R = func_80031594(a0); f4A = (sign-ext low16(R) * 6)
  >> 6 = sin·3/32; f4E = -0x80 = -128; f52 = (high16(R) * 6) >> 6 = cos·3/32.
- THE SWING TABLE D_80098360 as halfwords = {-7865, -4095, -1316, +1316,
  +4095, +7865} / {-7020, -4095, -1316, +1316, +4095, +7020} — two SYMMETRIC
  swing paths through zero (the magnitudes dip to 1316 at the center). f74 is
  NOT a counter: the mode machine's stream ops zero f72/f74 at 7 sites
  (0x80034F1C/80036898/800369D0/80036AF0/80036C00/80036D60/80036E90) and
  func_8003CF24 writes f70/f72/f74 from the func_800332C8 transform triple —
  f74 is a transform output, normally 0 at spawn (row[1] = -4095 = the fixed
  start angle).

## 5. The math layer

- func_80031594 = THE PACKED SINCOS. a0 = angle; quadrant = a0 & 0xC000;
  idx = a0 & 0x3FFE (delay); the quarter-wave table D_8009A3A8[i] =
  trunc(sin(i·90°/16384)·32768) verified empirically at i = 1/2/4/8/16/64
  ({0, 6, 12, 18, 25, 31, ...} head). Four quadrant arms:
  - quad 0 (func_800315E8): v0 = table[(0x4000-idx)>>1] (the complement =
    cos), a1 = table[idx>>1] (the angle = sin); j func_800316F0 with delay
    `sll v0, v0, 16`; func_800316F0 = `or a1, a1, v0; addu v0, a1, zero` —
    RETURN v0 = (cos << 16) | (sin & 0xFFFF).
  - quad 0x4000 (func_80031624): -sin(idx) << 16 | cos(comp).
  - quad 0x8000 (func_80031668): (-cos) << 16 | (-sin & 0xFFFF).
  - quad 0xC000 (func_800316B0): sin(idx) << 16 | (-cos & 0xFFFF).
  All four produce {high = cos(angle), low = sin(angle)} — verified by
  quadrant math against the table's own semantics. The a0 leftover on EVERY
  path = 0x4000 - idx (an addressing artifact, consumed by nobody).
- func_8003184C = THE OCTANT ATAN2 (in func_8002AF84.s, 0x8003184C..):
  t0 flags (bit3 = a0 < 0, bit2 = a1 < 0, bit1 = swapped); swap so a3 =
  min(|a0|, |a1|), a2 = max; ratio = (min << 16) / max — the <<16 pre-scale
  makes the integer div a 16.16 fixed-point quotient (a2 == 0 -> arctan 0;
  > 0xFFFF -> the 0x2000 = 45° cap, which is exactly the a0 == a1 case);
  arctan = D_80098388[ratio >> 4] (ascending {0, 2, 5, 7, 10, 12, ...});
  base = D_8009736C[t0 >> 1] = {0, 0x4000, 0x8000, 0x4000, 0, 0xC000,
  0x8000, 0xC000}; sign = D_8009736C[8 + (t0 >> 1)] = {0,1,1,0,1,0,0,1}
  (negate the arctan when set); result = base ± arctan, sign-extended
  16-bit. CONVENTION (from the octant pairing): func_8003184C(0, +100) = 0
  and func_8003184C(+100, 0) = 0x4000 — the angle measured FROM the +a1
  axis TOWARD +a0. So the spawner's θ = func_8003184C(f4A, f52) inverts the
  f4A = sin·r / f52 = cos·r spawn exactly: atan2(sin·r, cos·r) = θ, and
  sincos(θ) reproduces the direction. The round trip closes.

## 6. THE AUX3 DECODE (the misfile, now complete)

- JP intr_start_aux3 = 22 words at 0x80042A08..0x80042A5C = func_80042990's
  TRUE TAIL (the declared body 0x78 truncates after the jal func_80031594 +
  `addu a0, v0` delay at 0x80042A04). The 22 words decode (mini-decoder,
  byte-verified) EXACTLY as:
  `sll v1, v0, 16; sra v1, v1, 16` (v1 = sin θ, sign-extended);
  `sll a0, v1, 2; addu a0, a0, v1` (a0 = sin·5); `sra v0, v0, 16` (v0 = cos θ);
  `sll v1, v0, 2; addu v1, v1, v0` (v1 = cos·5); `sll a0, a0, 1; addu a0, a0,
  a0` (a0 = sin·20); `sll v1, v1, 1; addu v1, v1, v1` (v1 = cos·20);
  `lhu v0, 0x24(s0)`; `subu a0, $zero, a0` (negu); `subu v1, $zero, v1`;
  `sw a0, 0x38(s0); sw v1, 0x40(s0)` — **f38 = -20·sin θ, f40 = -20·cos θ**;
  `addiu v0, v0, 1; sh v0, 0x24(s0)` (state++); the epilogue {lw ra 0x14(sp);
  lw s0 0x10(sp); jr ra; addiu sp 0x18} matching func_80042990's own prologue.
- THE PROOF: the EU twin func_800425B0 is properly classified and its INLINE
  tail 0x80042628..0x8004267C is WORD-FOR-WORD the same 22-word sequence
  (checked word-by-word from the byte comments): the EU tail computes the
  identical f38 = -20·sin θ / f40 = -20·cos θ / state++. The JP misfile is
  therefore fully understood, not just epilogue-matched (the pass-154
  finding upgraded).
- THE EU AUX3 = A DIFFERENT MISFILE: EU intr_start_aux3 = 32 words at
  0x80042530.. = the EU func_80042528 body from its THIRD insn (the label
  keeps addiu sp/sw ra) — decoding as the twin of JP func_80042908 (the
  0x7000 spawner: lhu 0x76, the D_80098B54 sub-type lookup, fE = 0x7000,
  f42 = 0x100). One symbol name, two different misfiled bodies. Both yaml
  size fixes (func_80042990 -> 0xD0 + drop the JP dlabel; func_80042528 ->
  0x88 + drop the EU dlabel) remain parked read-only for the curation lane.

## 7. The allocation layer (who makes the objects)

- func_800324BC(start)/func_800324E4(end) -> func_80032510: walk 0xAC stride
  while lh +0 != 0 and ptr < end; a free slot (class 0) -> fA8 = 0x64 (100 —
  the pass-162 erratum correction; the beqz delay slot's ori 0x64), f30 = -1,
  return the pointer. Pool = D_80178CC8..D_8017BE80 (74 × 0xAC).
- func_8003AF10(parent, obj, rec) = the CLASS-0x38 initializer (a third
  family the popup walk skips via its > 7 guard): f0 = 0x38, f28 = 0, the
  parent copy block (f4/f8/fC words, f10/f12/f14 halfwords, f18/f1C/f20
  words, f26), f30 = lhu rec+0 (the model key), f48/f4C/f50 = 0, f6C = lhu
  rec+2 (jal func_800323CC), and the D_800B9440 & 0xC three-arm select:
  == 4 -> f4A = 0x500, == 8 -> f52 = 0x500, else f4E = 0x500.
- The spawn walks func_8003AB94/func_8003ADE4: obj = func_800324BC(D_80178CC8);
  jal func_8003AF10(parent, obj, rec) with rec = D_80097338[lh parent+0xE]
  (7 pointer rows into the D_800970FC.. blocks); f84 = 0/1.
- THE POPUP PARAM IS STREAM-DRIVEN: func_80034D08 (a mode machine script
  interpreter op) reads a word + a halfword from the cursor, tests
  (word - lh f14), sign-flips the halfword on the negative arm, then
  f76 = the halfword (THE PARAM the handlers consume), f80 = -delta, f7E =
  func_80034B1C(h). The spawners then map f76 -> the model key (f30 =
  f76 + 0x2F) and the countdown seed (f66 = D_80098378[f76 & 7]).

## 8. The seat-block parallel (the popup's data side)

- func_8004226C = the four 0x8C seat blocks at D_801551B0 (s4 stride; s1 =
  s4 + 0x5C; s3 = D_8017E050 = the registry rows): f0 = the seat index;
  jal func_80042380(s4, seat) fills f52/f54/f56 = 3× D_80097D14[seat].
  word{0,1,2} and f5A = lhu +0xC; func_800268C4(0x11, seat) -> f88; the
  (v0 - 3) < 2 arm (v0 ∈ {3, 4}) -> f5C = 1; the 0x8C-stride loop over four
  seats. Pass 154's registry writer func_800421F0/func_8004222C walks the
  same blocks (lh +0 = the seat, the D_800B8EE8 accumulator).
- D_80097D14 = four 0x10-byte seat records = {-6, -20, 30, -1092}, {-2, -20,
  30, -263}, {2, -20, 30, 810}, {6, -20, 30, 1638} — the shared {-20, 30}
  middle pair and the ±small / ±large bookend pattern (the seat-position
  geometry the popups inherit through the ×3 scaling).

## 9. The EU mirror

The handler twins in func_80041C08.s (EU = JP + 0x1C20 for the tail band):
func_80042528 (the 0x7000-spawner twin, MISFILED as aux3 from insn 3),
func_800425B0 (the atan2 spawner, PROPERLY classified — the proof copy),
func_80042680 (the countdown), func_800426B4/func_800426FC (the movers),
func_80042748 (the ramp), func_8004283C (the terminal appender),
func_8004286C (the class gate), func_80042908 (the ramp-reverse),
func_80042918 (the setter), func_80042948 (the row selector), func_8004297C
(the velocity walk), func_800429E4 (the reset quad); the EU cell set
(D_80098B54 the sub-type table, func_8003146C the atan2 twin, func_800311B4
the sincos twin). Spot checks passed on the countdown and the spawner tail.

## 10. Next

1. The class-0x38 family: func_8003B020/func_8003B054/func_8003B078 (the
   f6C countdown, the f4/f8/fC integration with the D_800B8E90 gate) and
   its render path — the popup movers' integration counterpart.
2. The mode machine's script ops that drive the popup objects (the stream
   interpreter band around func_80034D08; who writes f0 = the class bytes
   1..7, f24 = the initial states, f28).
3. func_8003AF10's caller context (the D_80097338 record blocks D_800970FC..
   decoded; func_800323CC; the f84 flag's consumer).
4. The registry consumers func_800440CC (x4) + func_80042DEC vs the writer
   map (fire 75's Next (2), still open).
5. The seat-object field writers (+0x3C/+0x44/+0x60/+0x86) (fire 75's
   Next (3), still open).
