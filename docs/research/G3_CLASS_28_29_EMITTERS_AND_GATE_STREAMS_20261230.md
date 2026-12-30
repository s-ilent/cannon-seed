# G3 the class-0x28/0x29 emitter pair + the f5C gate-stream band + the desc
# system (pass 158, 2026-12-30)

Window cron-agent-loop-202612302210 (job 540513 fire 78, first item).
Closes pass 157's Next (1): *func_80037E10 (the {gate, op} executor at
tick-table slot 0x28) + func_80037B98 (slot 0x29) — the classes-0x28/0x29
script band and its f5C row sources*. Also closes pass 156's Next (3)/(4):
*the phase counter's 2x source variable + the D_800B93C8 gate*.

HEADLINE: **slot 0x28 = a PRNG-randomized burst emitter that spawns
class-0x31 flash children on a desc-driven interval (the interval reloads
from the f60 descriptor's +0xAC halfword, the burst delta = three samples
of the D_800B9440 = 5n+1 counter scaled by the object's f2C angle word);
slot 0x29 = a fixed-seed variant (f6C = 0 / f6E = 1 / f70 = 5 / f84 = 3,
hardcoded in its creator func_80034644/3468C) that spawns 0x31 flashes
with -100-scaled velocity terms and dies into a 0x30 flying flash; the
f5C "script cursor" is NOT a {gate, op} pair list — the rows are a PURE
GATE HALFWORD STREAM consumed 2 bytes per step (pass 157 fact L
corrected), the consumed gate value is stored into f70, and the gate
streams are pointed to by spawn-request word +0x18; the whole family is
parametrized by the D_80096E40 descriptor-pointer table (129 entries, 48
distinct ≥0xB4-byte config records chained through their +0x2C next-index
halfwords), and the phase clock is D_800B90A0 = 2 × a per-frame game
variable gated by D_800B93C8 == 1.**

## 1. The tick-table picture

- D_8009740C = 256 slots. Live: {0x01, 0x02, 0x03, 0x07, 0x13, 0x14,
  0x18, 0x1C, 0x28, 0x29, 0x30, 0x31, 0x38, 0x60, 0x71, 0x78, 0x81,
  0x90, 0xA0, 0xB0}; everything else = func_80031CB0 (`sh zero, 0(a0)`,
  the walk's active re-zero).
- New slots identified this pass: 0x60 = func_80034DA8 (the desc-chain
  worker: runs func_8003375C once, latches bit 15 of f24), 0x71 =
  func_800374B4 (THE f24 STATE MACHINE — see §5), 0x78 = func_800326D0,
  0x81 = 0x800384C0 (an inner entry — the carve merged a 2-insn epilogue
  with the real function, exactly like 0x80037B98), 0x90 = func_8003258C,
  0xA0 = func_80038DD0 (whose band contains func_80038E74, the
  five-object group converter, §6), 0xB0 = func_80039D74.
- 0x80037B98 (slot 0x29) is an INNER ENTRY: carved `func_80037B90` =
  func_80037B60's 2-insn found-tail stub (`jr ra`) PLUS the real handler
  prologue at 80037B98.

## 2. Slot 0x28 — the PRNG burst emitter (func_80037E10, real extent
80037E10..80038018 = 0x208 bytes across ten carve blocks)

- Head: lh D_800B8ED0 (the attract-mode config flag, §7); s3 = a0; both
  paths load f60 (the DESC pointer) — fall path into v1, bnez path into
  a1 (the register choice is the compiler's only difference).
- Life: f6C (u16) -= 1; was 0 → 80037FF0 = `sh zero, 0(s3)` = THE FREE.
- Interval: f6E (u16) -= 1; still >= 1 → 80037FC0 = the type-0/1 appender
  (f26 == 0 → func_80032BC0, else func_80032C40) and done.
- Expiry (f6E was 0): v0 = lhu 0xAC(desc) → f6E (THE INTERVAL RELOAD from
  the descriptor); child = func_80037B28(parent) (the allocator, §4);
  NULL → free the parent.
- The burst math: s0 = lhu f2C (s16); s1 = f2C >> 1; then THREE jal
  func_800323CC with `lh D_800B9440` re-sampled between each: each
  result = D_800B9440 × f2C − ((f2C>>1)<<16); the f26 == 0 fall path
  shifts all three >> 16 (the normalize), f26 != 0 keeps the 32-bit raw
  values (the INVERSE polarity of the pass-156 clamp site — polarity
  varies per site, do not assume).
- func_800323CC = the PRNG step: **D_800B9440 = D_800B9440*5 + 1** (s16
  wrap) — pass 156's "5n+1 counter" pinned to its exact instruction
  shape.
- The child: class = 0x31 (the flash); f26 copied; f4/f8/fC = parent
  pos + the three deltas; jal func_800379F0(parent, child) = the param
  init (§4); a FOURTH PRNG call; then bit 2 of D_800B9440: set → skip
  the halving, clear → child f12 >>= 1; then the appender runs.

## 3. Slot 0x29 — the fixed-seed flash spawner (0x80037B98..80037BF8)

- f6C counts down BY 2 PER TICK (the compiler stores v1−1 for the test,
  then v1−2): v1 == 0 → the 0x30 death path; (v1−2) != 0 → the type-0/1
  appender (f26 split, same pair); v1 == 2 (f6C lands exactly 0) → the
  f70 block + the spawn block.
- The f70 block: f70 (u16) -= 1; (f70−1) != 0 → spawn block; f70 was 1
  → `sh zero → f6C` (redundant, f6C is already 0) → spawn block. The f70
  SEED comes from the gate-stream consumer func_80037530 (§5) — the
  consumed gate value IS the f70 seed, so this band's sub-countdown =
  a gate word.
- The spawn block: f6E = lhu f84 (the interval copy); child =
  func_80037B28(parent); NULL → the death path; else child class = 0x31,
  child f26 = parent f26, and the velocity terms over the parent's
  param-row fields f1A = −row[6], f1C = row[6], f1E, f18 = row[4] with
  the −100 multiplier (addiu −0x64): X ~ (f1A×f1C)>>15 × −100, Y ~
  f18×−100 (×2), Z ~ (f1A×f1E)>>15 × −100 (×2); the f26 == 0 path adds
  the three >> 16 shifts; child f4/f8/fC = parent pos + terms; jal
  func_80037A84(parent, child).
- The death path 80037D10 = pass 156/157's reclass block verbatim: wave
  B (func_8003AD90), f0 = 0x30, func_80037D58 self-halve, func_800379F0,
  func_8003793C — a 0x29 emitter ends as a flying flash.

## 4. The helpers (the spawn plumbing)

- func_80037B28 = the allocator: walk from D_8017BE80 backward by 0xAC
  while lh +0 != 0 (class 0 = free), pinned at the D_80178CC8 base with
  func_80037B7C as the base-cell last check; the found-tail = the
  2-insn stub at 80037B90. func_80037B00 = the same walk from D_8017E018
  (the wider pool top).
- func_800379F0(parent, child) → func_80037A1C(child, idx): idx = lh
  (parent desc +0xC); row = D_80097858 + idx×0x10; child f10 = row[0],
  f12 = row[1], f14 = row[2], f16 = row[3], f18 = row[4], f1C = row[6],
  f1A = −row[6]; row[5] and row[7] are SKIPPED; f1E = 0, f28 = 0.
- func_80037A84(parent, child) = 379F0 + the follow-up: child f12 >>=
  1 (srl LOGICAL), and f1E = (f12>>1) / (f18>>4) (the divisor-0 guard
  keeps f1E = f12>>1) — the derived flash-life counter.
- D_80097858 = 37 rows × 8 halfwords. Row 0 = {0x335, 0xC8, 0x1FF, 4,
  0x180, 0x10, 0, 0}; row 3 (the pass-156 impact-flash row) = {0x335,
  0x40, 0x1FF, 4, 0x180, 0x10, 0, 0}; row 13 = {0x386, 0x70, 0x17F, 2,
  0xC0, 0x10, 0, 0}; row 21 = {0x392, 0x80, 0xFFFF, 5, 0x180, 0x10, 0,
  0}. Field shapes: row[2] = an AND-mask-looking constant (0x1FF/0xFF/
  0x3F/0x17F/0xFFFF — a PRNG mask candidate), row[3] = small codes
  (2..7), row[4] = divisors (0x80..0x180).

## 5. Slot 0x71 — the f24 state machine + the GATE-STREAM correction

- func_800374B4 (slot 0x71): v1 = lh f24; 0 → func_80037530; 1 →
  func_80037594; 2 → func_80037734; else idle.
- func_80037530: lh(desc+0xAE) != 0 → the D_800B8C08 event counter
  (lhu [0] += 1, sh 1 → [2]) and NO consume; else CONSUME: gate = lhu
  f5C[0]; f5C += 2; f32 = 0; f68 = 0; f24 += 1; **the delay store puts
  the consumed gate into f70** — the f70 seed = the gate word.
- **CORRECTION over pass 157 fact L**: the f5C rows are a PURE GATE
  HALFWORD STREAM — the cursor advances 2 bytes per consumed row and the
  "second halfword" is simply the next gate; there is no op field. The
  executor (func_80037E10) never reads f5C at all; pass 157's "{gate,
  op}" reading came from reading the consume path's two halfwords as one
  row.
- func_80037D80 (the pass-157 gate-wait band): confirmed ZERO references
  beyond its own declarations (no jal caller, no table entry — dead or
  externally driven); its consume semantics match 37530's family (gate
  sign-ext < −1 stop / == 0 free / == 1 one more executor call), the
  wait loop calls the executor under the SIGNED slt against lh
  D_800B90A0.
- func_80037734 (the desc-gated emitter, state 2): the gate compares
  against lhu D_800B8ED8 with sltu (UNSIGNED — the relative phase, §7);
  gate reached → ONE type-0 record + the bare epilogue (NO cursor
  advance — this band's f5C is a single gate, consumed at setup level);
  waiting → the skip rule: lh(desc+0xAE) == 1 requires D_800B8ED0 == 1
  AND lh D_800B91F0 != 0 AND D_800B8ED8 < 0x898; the body: f6C −1 (was
  0 → appender), f6E −1 (>= 1 → appender), expiry → f6E = lhu
  desc+0xAC (the same interval reload) + child = func_80032494(parent);
  the spawn math is a 2D ROTATION with A = lh desc+0xA6, B = lh
  desc+0xAA, Y = lh desc+0xA8: X = (A×f1E + B×f1C)×2>>16, Z = (B×f1E −
  A×f1C)×2>>16 (the f26 == 0 shifts), child = CLASS 0x30 (a flying
  flash) at the parent position with that velocity + func_800379F0.

## 6. The spawn side — the descriptor system

- func_80032248(req) → func_8003229C(req, cell): allocate via
  func_8003241C(D_80178CC8); the request's lh +0 must be 0; then:
  f60(cell) = D_80096E40[lh req+2] (THE DESC POINTER TABLE); class =
  lhu desc+0; f28 = −1; f24 = 0; f2A = 0; f2C = lhu desc+0xA; f2E = lhu
  desc+0x14 + 2×lh D_800B9098 (the per-stage array); f32 = 1; f68 = 0;
  f26 = 0; f4/f8/fC = lw req+4/8/C; f10/f12/f14 = lhu req+0x10/0x12/
  0x14; f18 = func_80031594(f10), f1C = func_80031594(f12), f20 =
  func_80031594(f14) (the packed sincos); **f5C = f54 = f58 = lw
  req+0x18 — THE GATE-ROW POINTER SOURCE**.
- func_800373A8(parent, child) = the DESC CHAIN STEP: child f60 =
  D_80096E40[lh(parent desc +0x2C)]; child class = lhu newdesc+0; f28 =
  1; f30 = lhu newdesc+2; f2E = lhu newdesc+0x14 (direct); f2C = lhu
  newdesc+0xA; returns the newdesc pointer.
- func_800369FC(parent): child = func_80032494(parent); desc =
  func_800373A8(...); **f6C = lhu desc+0xB6 (the life seed), f6E = lhu
  desc+0xB8 (the interval seed), f46 = lhu desc+0xB4**; the 0x10810 vs
  0x2F44 constant selected by D_800B8ED0.
- func_80036EB4(parent, child): the same chain step, then the param
  band f10..f1C from desc+0xBA/BC/BE/C0/C2/C4 with f1A = −desc+0xC4;
  f28 = 1 (not −1); f2E direct.
- func_80034644/34680/3468C = ONE creator split by the carve (3468C is
  reached by the tail `j` from 34644): the f26-polarity velocity source
  (f26 == 0 → lh f3A/f3E/f42 into f38/f3C/f40, else the lw words), the
  f4 += f38 integration, jal func_800425C4(lh desc+0x10) (the popup-band
  hook), a PRNG step, **THE HARDCODED SEEDS f6C = 0 / f6E = 1 / f70 = 5
  / f84 = 3**, f0 = 0x29 (THE RECLASS), f28 = 0, the D_800B8FC0 counter
  += 1, then func_8003471C (the type-0/1 appender). SIX jal callers:
  one at 0x80034EC8 (the 0x60-chain) and FIVE in func_80038E74.
- func_80038E74: s1 = lw f84, s2 = lw f88, s3 = lw f64 (+0x8C pointer
  chains), f2A copied to all five, jal func_80034DA8 (the slot-0x60
  tick), and when the object's class == 0x29 → **FIVE jal func_80034644
  — the whole linked group reclassed to 0x29 emitters**.
- D_80096E40 = 129 word entries (0x00..0x80), 48 distinct desc pointers;
  the class census: 0x60 × 11, 0x18 × 6, 0x71 × 2, 0x50/0x68/0x70/0x80/
  0x88 × 2 each, singles 0x10/0x12/0x13/0x14/0x19/0x1C/0x1D/0x79/0x81/
  0x89/0x90/0x98/0xA0; three 2-BYTE minimal descs (.short dlabels):
  D_80095070 = class 0x78, D_80095790 = 0x81, D_80095A10 = 0x13. The
  default desc D_8009467C carries class 0x50 = the re-zero no-op slot.
  **NO desc carries class 0x28/0x29** — 0x29 objects come from the
  func_8003468C reclass; the 0x28 creator is NOT in the band (open).

## 7. The phase clock (closes pass 156 Next (3)/(4))

- **D_800B90A0 = lh(+0x10 of func_8002BCD0's result) << 1**, written at
  0x80023894 (func_8002383C's tail), gated by **lh D_800B93C8 == 1** and
  the halfword != −1 — the 2x source variable and the gate both found.
- D_800B9098 = func_800265EC(9)'s return (a stage index), written at
  0x80023948 when lh D_800B94E0 == 4 and (a0−1) < 6 — the stage index
  1..6 selects the desc's +0x14 array halfword (f2E).
- D_800B8ED8 = lhu D_800B90A0 − lh D_800B9130 (func_80031DC0) — the
  RELATIVE phase the 0x71 band's unsigned gate compares use.
- D_800B8ED0 = the attract-mode config pair from func_80031978(a0):
  0 → the 0x12A9/0xB32/0x32/0x5F/... constant set, 1 → the 0x1471/
  0xC44/0x37/... set.

## 8. The EU mirror

- The EU gate band: lw 0x5C(a0) at 0x800379A8 = the func_80037D80 twin
  (80037D80 − 0x3D8, the banked band shift). The EU executor twin's
  decrement pattern (lhu 0x6C + the bltz/bgez pair) present in the
  0x80037A38 band. A second EU lw-5C site at 0x80037184 belongs to the
  37594-twin band (Next-level detail).

## 9. Next

1. The class-0x28 CREATOR (no desc and no ori-0x28 site in the band —
   candidates: a computed store, a desc outside D_80096E40, or the
   func_8003379C → 800338E8 chain under slot 0x60).
2. Slot 0x60's chain (func_80034DA8 → 8003375C → 800339A4/8003379C →
   800337E4/800338E8) — the most common desc class (11 descs).
3. The record CONSUMER (who walks the D_800B8F48/D_800B9200 buffer) +
   the 0x2x type modifier's semantic (pass 157 Next (2), open).
4. func_80037594 (the 0x71 state-1 handler) + slot 0x1C's f24 machine
   (func_80038018/380C0/38158) + the D_800B8C08 event-counter block.
5. The stream-row sources per parent type (the D_80097338 blocks as
   {key, countdown, speed, dA, dB} rows — pass 156 Next (2), open).
6. THE STALE SWEEP (43 rows) as the Law Zero standing surface; the
   fresh-set request rides the report (day ~84).
