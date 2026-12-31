# G3 the script-driven clone family: the func_800360BC op dispatcher + its ten handlers (pass 163, 2027-01-01)

Window cron-agent-loop-202701010610 (job 540513 fire 81, first item).
Closes fire 80's queue item (1) (pass 161's Next (2)): *func_80036630/366A4/
36C24's bands — the facing-store/clone callers per tick class*.

HEADLINE: **func_800360BC is THE SCRIPT-DRIVEN CLONE FAMILY dispatcher. The
parent record's static op (lh rec+0x2A, 0..0xA) selects one of ten handlers
through jtbl_80021750; every handler claims a fresh 0xAC pool object via
func_80032494 (the SAME pool as the pass-162 allocator), initializes it as a
CLONE of the caller (position, facing, follower state f78/f7A, coordinate
mode f26), seeds its +0xA4 lifecycle bound from the chain-stepped parent
record's +0xB4 word (the squared-bound family: ±{0x6E, 0xEA, 0x104, 0xB6,
0xF2, +0, +200, +0xC8} offsets per op and per attract config, plus the
0x2F44 / 0x10810 / 0x13F84 / 0x25224 config-0/1 sentinel bases), and hands
the wait-timer discipline to func_800361D0 (the parent's per-stage timer
table at rec+0x34, indexed D_800B8D28*7 + stage, jittered by the PRNG). The
op re-fires on every f68 expiry — the op is a permanent per-object behavior,
not a one-shot. Op 1 = the chain-step re-aimer clone, op 2 = the full
chain-step successor clone, op 3 = the seeds clone (THE PASS-158 SEEDS
RE-DERIVED: f6C = rec+0xB6, f6E = rec+0xB8, f46 = rec+0xB4 off the
CHAIN-STEPPED record), op 4 = the aim-chase clone (the fresh follower starts
at the CURRENT aim D_800B8E68/E78), ops 5/6 = the func_8003632C clone
callers (op 5 advances the dest's +8 cursor by 0x28), op 7 = the
anchor-relative horizontal clone with the D_80097818 slope-bucket kill
table, op 8 = the double-PRNG facing burst, op 9 = the 180-DEGREE MIRROR
clone (dest.f78 = −src.f10, dest.f7A = src.f12 − 0x8000 through the
func_80036EB4 full field map), op 10 = the pool-lock clone with the f34/f44
pair. Five per-tick call sites: the slot-0x71 tick (the gate-consumption
point), the slot-0x81 tick twice (the f6C interval runner + the f8C step
machine), the slot-0xB0 tick (the descent threshold), and one site inside
the pass-162 STATICALLY-UNREACHED dead arm.**

## 1. The dispatcher func_800360BC (0x104)

- Prologue `addiu sp, -0x18`; s0 not saved (a0 is the 0xAC pool object).
- **The f32 gate**: `lh v0, 0x32(a0); beqz v0 -> func_800361C0` — the f32
  word (set to 1 by the slot-0x71 site func_80037654 and the gate-command
  handler func_80034B24, cleared by the consume step func_80037564) gates
  the whole family. f32 == 0 = the script idle.
- **The f68 wait countdown**: `lhu v0, 0x68(a0); addiu v0, -1; sh; sll 16;
  bgez v0 -> func_800361C0` — while the counter is still positive the
  dispatcher exits; on the wrap to negative the op fires. (f68 = 0 → −1 →
  negative → fires: a freshly consumed gate with f68 = 0 fires THIS tick.)
- **The op read + bound**: parent = `lw v0, 0x60(a0)` (the class master
  record, the pass-162 D_80096E40 pointer); op = `lh v1, 0x2A(v0)` — THE
  RECORD'S STATIC OP at rec+0x2A; `ori v0, 0xA; sltu v0 = 0xA < v1; bnez ->
  exit` — ops above 10 are ignored; `v0 = op << 2; jtbl_80021750[op]; jr`.
- **jtbl_80021750** (data_80020000.data.s:1284, 11 words): [0] =
  func_800361C0 (the shared epilogue = the op-0 NOP), [1] = 0x80036128 →
  jal func_8003646C, [2] = 0x80036138 → jal func_80036744, [3] =
  0x80036148 → jal func_800369FC, [4] = 0x80036158 → jal func_80036C24,
  [5] = 0x80036168 → jal func_8003628C, [6] = 0x80036178 → jal
  func_800362F0, [7] = 0x80036188 → jal func_80036F68, [8] = 0x80036198 →
  jal func_80036B24, [9] = 0x800361A8 → jal func_80036D98, [10] =
  0x800361B8 → jal func_800368C8. Every stub tails `j func_800361C0`.
- **func_800361C0** = the bare epilogue (lw ra; jr ra; addiu sp, 0x18).

## 2. The timer: func_800361D0 + the wrapper func_8003626C

- func_800361D0: a0 = the object; **D_800B8D28** (lh) = the timer-row
  selector and **D_800B9098** (lh) = the stage index (the pass-158 stage
  counter, func_800265EC(9), 1..6); parent = lw +0x60; idx = D_800B8D28*7
  + D_800B9098 (sll 3, subu, addu); **base = lh (parent + 0x34 + idx*2)**
  — the parent record carries a TIMER TABLE of 7 halfwords per row at
  rec+0x34, one per stage; jal func_800323CC (THE PRNG STEP — the walk
  advances before every sample); jitter = s16((2*s16(f32) * PRNG) >> 16) −
  s16(f32) (the value-scale spread −f32..+f32: the fresh wait is the table
  halfword scaled by a random factor around 1); **f68 = base + jitter**
  (sh → +0x68).
- func_8003626C = the 2-insn wrapper (jal func_800361D0) — the reload
  every handler calls on its failure path (and most handlers on success
  too: the SOURCE's timer reloads so the op re-fires after the next wait).

## 3. The clone prelude func_8003632C + the tail func_800363E8 (ops 5/6's engine)

- func_8003632C(src = a0, dest = a1): s0 = parent = lw src+0x60; jal
  **func_80033314** (the pass-161 NEGATED-FIELD heading computor — the aim
  globals D_800B8E68/E78 hold the negated-field aim of the SOURCE);
  **field A** = lh rec+0x2E through **func_800372FC** (the ±add variant:
  the test |aim_pitch + fieldA| vs sra(fieldA, 1) & 0xFFFF ... the
  byte-shape: a2 = (s16(fieldA) << 1) >> 15 & 0xFFFF, v0 = E68 + src.f10 +
  fieldA, t0 = E78 − src.f12 + fieldA; the return = (v0 & 0xFFFF) >= a2
  ? −(t0 & 0xFFFF >= a2) : 0 — a dual-window miss test, 0 = the clone
  aborts); **dest.f26 = 0** (sh zero → +0x26 — THE WORD ARM per pass 162);
  the position copy lw src+4/+8/+0xC → dest+4/+8/+0xC; **field B** = lh
  rec+0x30 through func_800372FC (the ±0x8000 wrap variant: a1 += 0x8000
  before the second window test); **v0 == −1 → jal func_800365E0** (the
  PRNG-jittered facing, § 4), else **func_800363C4 = THE 180-DEGREE FLIP**:
  dest+0x10 = −lhu src+0x10 (negu), dest+0x12 = lhu src+0x12 + (−0x8000)
  (the addiu −0x8000 rides the bne delay at 800363AC).
- func_800363E8 (the common tail): jal **func_80037360** (the MINIMAL
  chain step: dest.parent = D_80096E40[lw src+0x60 → lh rec+0x2C], dest.class
  = rec[0], dest.f28 = 0, dest.f30 = rec[2]); v0 = lhu rec+0x28; sh zero →
  dest f6E; jal func_80031594 (delay sh v0 → dest f6C) — the f6C/f6E
  countdown pair = lhu rec+0x28 with f6E zeroed; lh dest+0x10 → jal
  func_80031594 → sw v0 → dest f18; lh dest+0x12 → jal func_80031594 → sw
  v0 → dest f18 AND f1C (the velocity words from the facing sincos);
  lhu src+0x14 → dest f14; lw src+0x20 → dest f20; **the speed from the
  PARENT's record**: lhu rec+0x22 → sh dest f36 AND sh dest f46; jal
  **func_8003740C**(src, dest, dest) (the mover: the rec+0x24/0x26/0x28
  step row through func_80033054, the dest.f26-gated sll transform, the
  position +=); return −1.
- **func_80037360 vs func_800373A8** (both = the dest.parent chain step
  over D_80096E40[lh rec+0x2C]): 37360 = minimal (dest.class = rec[0],
  f28 = 0, f30 = rec[2]); 373A8 = full (adds dest.f2A = 0, f2E = rec[0x14>>1],
  f2C = rec[0xA>>1] — the pass-158 chain-step map). Ops 1 uses 37360, ops
  2/3/4/7/8/10 use 373A8, op 9 uses func_80036EB4.

## 4. THE FACING-JITTER BAND: func_800365E0 → func_80036630/366A4/36700

(The queue's headline functions — the pass-161 "third reader" resolved.)

- **func_800365E0(src, dest)**: jal func_800323CC (the PRNG step); v0 =
  lhu D_800B9440; v1 = lh D_800B8E78 (the aim heading — set by the
  prelude's func_80033314 call); a0 = lh **D_801788FA** (the slot-0x14
  angle block's word — the pass-161 func_8003BA50 family's D_801788F2/FC
  neighborhood); v0 = (PRNG >> 3) & 0x3F (0..63); **slt v1 = (v1 < a0);
  beqz → func_80036630** (the positive store rides the branch delay), else
  **negu v0** (the negative store) — sp+0x10 = ±((PRNG >> 3) & 0x3F), the
  sign picked by whether the aim heading sits below D_801788FA.
- **func_80036630**: jal func_800323CC (the SECOND PRNG draw); sw zero →
  sp+0x18; a0 = sp+0x10, a1 = sp+0x14, a2 = sp+0x18; v0 = (PRNG >> 4) &
  0x3F; **v0 −= 0x20** (the −32..31 spread); sw → sp+0x14; jal
  **func_8003360C(sp+0x10, sp+0x14, sp+0x18)** — THE PASS-159 TYPE-3/7
  TRANSFORM runs over the jitter triple in place. So the sp triple =
  the jittered, transformed AIM OFFSET.
- **The f26 arm split** (func_80036630's tail): lh dest-src f26 (s0 =
  the SOURCE); nonzero → the HALFWORD arm: dx = sp+0x10 − lh src+0x6, dy =
  sp+0x14 − lh src+0xA, dz = sp+0x18 − lh src+0xE; zero → the WORD arm
  (func_800366A4): the sp triple += the anchors lw D_801788CC/D0/D4, then
  −= the source position lw src+4/+8/+0xC. Both arms end in `j
  func_80036700`.
- **func_80036700**: sw a0 → sp+0x18; a0/a1/a2 = the sp triple; jal
  **func_800334FC** (THE PASS-161 HEADING COMPUTOR); **dest.f10 = lhu
  D_800B8E68 (the aim pitch), dest.f12 = lhu D_800B8E78 (the aim heading)**
  — THE AIM STORES INTO THE CLONE: the fresh object's facing = the
  heading of (the jittered target − the source position). Epilogue over
  the 0x30 frame (lw ra/s1/s0; addiu sp, 0x30).
- THE SEMANTIC: the ±(PRNG >> 3) & 0x3F sign-selected offset is the clone's
  aim FAN — the fresh object faces a randomly fanned direction around the
  computed aim, transformed through the same type-3/7 transform the
  pass-159 render path uses. func_80036630/366A4/36700 are NOT separate
  functions — they are the continuation blocks of func_800365E0 (entered
  by beqz/j), one logical routine split by the carve.

## 5. Op 1 — func_8003646C, the chain-step re-aimer clone (+364C0/364D0/3654C/36564)

- The claim func_80032494 → s1 = the fresh object; s3 = parent = lw
  src+0x60; fail → func_8003626C(src) reload + epilogue.
- jal func_80033314(src); **field A = lh rec+0x2E via func_800372A0** (the
  SUB variant of the dual-window test: v0 = E68 − src.f10 + fieldA — the
  mirror polarity of func_800372FC); v0 != 0 → func_800364D0, else the
  abort (a0 = src, return).
- func_800364D0: jal **func_80037360**(src, dest) (the minimal chain step →
  s2 = the dest's new record); **dest.f26 = src.f26** (lhu +0x26 → sh — the
  coordinate mode is INHERITED, not zeroed); the position copy; jal
  **func_8003740C(src, src, dest)** (the mover against the SOURCE); jal
  func_80033314(src) AGAIN (the post-move re-aim); **field B = lh
  s2+0x30** (the DEST's record +0x30 — the chain-stepped record's own
  field) via func_800372A0(src); v0 == −1 → func_800365E0 (the jittered
  facing), else func_8003654C = the DIRECT copy (lhu src+0x10/+0x12 →
  dest+0x10/+0x12, no fan, no negation).
- func_80036564 (the tail): v0 = lhu s2+0x28; sh zero → dest f6E; jal
  func_80031594 (delay sh v0 → dest f6C); lh dest+0x10 → jal func_80031594
  → sw → dest f18; lh dest+0x12 → jal → sw → dest f18/f1C; lhu src+0x14 →
  dest f14; lw src+0x20 → dest f20; **lhu s2+0x22 → sh dest f46; lhu
  s2+0x22 + lhu src+0x36 → sh dest f36** — THE INHERITED SPEED = the
  chain-stepped record's base + the source's speed; jal func_8003626C(src)
  (the SOURCE reload, delay sh → dest f36).

## 6. Op 2 — func_80036744, the full chain-step successor clone (+3678C/3679C/367D8/367FC/36804)

- The claim; fail → reload + j func_800368B0 (the epilogue).
- field A = lh rec+0x2E via func_800372A0(src); v0 != 0 → func_8003679C:
  jal **func_800373A8**(src, dest) (THE FULL CHAIN STEP: dest.parent =
  D_80096E40[rec+0x2C], class = rec[0], **f28 = 1, f2A = 0, f30 = rec[2],
  f2E = rec+0x14, f2C = rec+0xA**); sh zero → dest f24 (the mode flags
  clear); v0 = lhu rec+0xBE → sh → dest f6C (the gate countdown = the
  record's +0xBE); src f34 → dest f34; a0 = src f34; bgez skip; a0 += 3;
  func_800367D8: v0 = src f34 + (a0 >> 2) → sh → dest f44 (**f44 = f34 +
  f34/4** — the interval + the interval/4, the same f34/f44 pair shape op
  10 uses); v1 = lh D_800B8ED0 (the attract config); bnez → func_800367FC:
  v1 = 0x13F84, else v1 = 0x2F44 (the config-0 default rides the bnez
  delay: `ori v1, zero, 0x2F44` @800367F8).
- func_80036804: v0 = lw rec+0xB4; v0*v0 + v1 → sw → dest fA4 (the WORD
  square variant: the +0xA4 lifecycle bound = rec+0xB4² + {0x2F44, 0x13F84});
  the f26/f4/f8/fC copies (dest.f26 = src.f26); jal func_8003740C(src, src,
  dest) (the mover); src f78/f7A → dest f78/f7A (THE FOLLOWER STATE
  INHERITED); src f10/f12 → dest f10/f12; **src f14 → dest f10** (the
  field shuffle rides the jal delay: lhu s1+0x14 loaded earlier, sh → s0+0x10);
  sh zero → dest f72/f74 (the fresh accumulators — the pass-162 six
  state-clone clears); sw zero → dest f48/f4C/f50 (the fresh anchor
  targets); jal func_8003626C(src) (the source reload).

## 7. Op 3 — func_800369FC, the seeds clone (+36A60/36B08) — THE PASS-158 SEEDS RE-DERIVED

- The claim; fail → func_80036B08 (jal func_8003626C(src) + the epilogue).
- jal func_800373A8(src, dest) → a0 = the NEW record; **lhu rec+0xB6 → sh
  dest f6C; lhu rec+0xB8 → sh dest f6E; lhu rec+0xB4 → sh dest f46** —
  pass 158 banked "func_800369FC = THE SEEDS f6C = desc+0xB6 / f6E =
  desc+0xB8 / f46 = desc+0xB4" without the caller context; THIS PASS CLOSES
  IT: func_800369FC is OP 3 of the dispatcher, the seeds come from the
  CHAIN-STEPPED parent record, and the a1 constant = 0x10810 (attract 0) /
  0x2F44 (attract 1) rides the bnez delay pair at 80036A4C/80036A5C.
- func_80036A60: v0 = lh rec+0xB4 (the LH variant); v0*v0 + a1 → sw → dest
  fA4; the f26/f4/f8/fC copies; src f78/f7A → dest f78/f7A (inherited);
  src f34 → dest f34; src f10/f12 → dest f10/f12; **dest f20 = 0x7FFF**
  (THE MAX +0x20 — the pass-160 op-row counter pinned to the ceiling);
  sh zero → dest f72/f74; if (dest f26) != 0: sw zero → dest f48/f4C/f50;
  fall → func_80036B08 reload.

## 8. Op 4 — func_80036C24, THE AIM-CHASE CLONE (+36CB0/36CC8/36D08/36D78)

- The claim (s1 = src, s0 = dest); fail → func_80036D78 reload.
- **jal func_80033314(a0 = s0 = THE FRESH SLOT)** — the negated-field aim
  runs over the ZEROED fresh object (the pass-161 third reader resolved:
  the "reader band" reads the fresh object's zero fields, i.e. the aim of
  the null position); s2 = lw src+0x60; field A = lh rec+0x2E via
  func_800372A0(src); v0 == 0 → reload-exit; field B = lh rec+0x30 via
  func_800372A0(src); **v0 == −1 → dest.f78 = lhu D_800B8E68, dest.f7A =
  lhu D_800B8E78** (THE FRESH FOLLOWER SEEDED WITH THE CURRENT AIM — the
  chase START: the clone begins facing exactly where the aim globals
  point), j func_80036CC8; else func_80036CB0: dest.f78 = src.f10,
  dest.f7A = src.f12 (the source's facing, the pass-161 direct-facing
  shape).
- func_80036CC8: jal func_800373A8(src, dest) (the full chain step); lhu
  rec+0xB6 → dest f6C; lhu rec+0xB8 → dest f6E; lhu rec+0xB4 → dest f46;
  a1 = 0x104 (attract 1) / 0x6E (attract 0); func_80036D08: v0 = lh
  rec+0xB4; **v0 += a1; v0*v0 → dest fA4** (the OFFSET SQUARE variant —
  the bound = (rec+0xB4 ± offset)², the only op that adds the attract
  constant INSIDE the square); the f26/f4/f8/fC copies; src f34 → dest
  f34; **sh zero → dest f72/f74 ALWAYS** (in the 36D08 tail, before the
  f26 gate); if (dest f26) == 0 → func_80036D78 reload; else sw zero →
  dest f48/f4C/f50.

## 9. Ops 5/6 — the func_8003632C callers (func_8003628C/362D4, func_800362F0/36314)

- **Op 5 func_8003628C**: the claim → s0 = dest; fail → func_800362D4 (jal
  func_8003626C(src) + the epilogue); jal func_8003632C(src, dest); v0 ==
  0 → func_800362D4 (the reload); else **lw v0 = dest+8; v0 += 0x28; sw →
  dest+8** — THE +8 CURSOR ADVANCE BY 0x28 on the DEST (the pass-160
  op-row stride — the fresh object's own script cursor steps one row).
- **Op 6 func_800362F0**: the claim; fail → func_80036314 reload; jal
  func_8003632C(src, dest) — NO advance, NO reload on success (the bare
  fall-through return; the source's timer is untouched so the op re-fires
  on the existing wait).

## 10. Op 7 — func_80036F68, the anchor-relative horizontal clone (+37024/3704C/37100..3728C)

- The claim; fail → func_80037188 reload (j func_8003728C).
- jal func_800373A8(src, dest); v1 = lhu rec+0x22 → sh → dest f36 (the
  speed from the record); v0 = lh rec+0x22; **v0 += 0xC8; v0*v0 → dest
  fA4** (the bound = (rec+0x22 + 200)² — keyed off the SPEED field, not
  +0xB4); v1 = lh src f26; != 0 → func_80037024 (copy f26 + the WORD
  position copy) else **dest.f26 = 1 FORCED** (the HALFWORD arm per pass
  162) + **dest f6/A/E = lhu src+4/+8/+0xC − lhu D_801788CC/D0/D4** — THE
  ANCHOR-RELATIVE HALFWORD TARGET: the fresh object's +0x6/+0xA/+0xE
  target fields (the pass-162 follower's halfword-arm target) = the
  source position minus the screen anchors.
- func_8003704C: dest f10/f12 = 0 (the facing zeroed); src f14 → dest f14;
  src f20 → dest f20; sh zero → dest f78; a0 = −lh dest+0x6; a2 = −lh
  dest+0xE; a1 = 0; **jal func_800334FC(a1 = 0)** — THE PURE HORIZONTAL
  AIM (dy = 0); a0 = lhu D_800B8E78 → sh → dest f7A (the follower heading
  = the aim); jal func_80031594(heading) → v0; a0 = lh dest f36; a1 = sra
  v0, 16 (the sin half); a2 = s16(v0) (the cos half); v1 = a1*a0 << 1 →
  sw → dest f40; v0 = a2*a0 << 1 → sw → dest f38 (THE 2-SCALED VELOCITY
  COMPONENTS — the pass-162 applier shape).
- The slope machine: |dest f4| >> 1 / cos (or |dest fC| >> 1 / sin when
  cos == 0), the −1/0x80000000 break guards; **slti v0 = a2 < 0x78 (120);
  bnez → func_80037184: sh zero → dest+0** — THE CLASS-ZERO KILL: the
  ratio below 120 kills the fresh object (the pass-160 walk's lh +0 alive
  check); else v1 = a2 >> 8; slti v0 = v1 < 0x10; taken → func_80037198:
  **a1 = lhu D_80097818[v1 << 2]** (the stride-4 halfword table); not
  taken → func_80037184 (the kill).
- func_80037198 (the bucket path): v0 = s16(a1); v1 = a2 * v0; v0 = (−lh
  dest fA) * lh dest f36; div v0 / a2 (the guard); a0 = lh dest f36 << 1;
  div v1 / a0 (the guard); v1 += s16(v0); v0 = 20*v1 (the sll2/addu/sll2
  chain = ×5 then ×4); div v0 / 0x13 (19!) (the guard); **sh a1 → dest
  f84; jal func_8003626C(src) (the reload, delay sw v0 → dest f3C)**.

## 11. Op 8 — func_80036B24, the double-PRNG facing burst (+36B58/36B94)

- The claim; fail → reload + j func_80036C10.
- jal func_800373A8(src, dest); lhu rec+0xB6 → dest f6C; lhu rec+0xB8 →
  dest f6E; **sh zero → dest f36 (THE SPEED = 0)**; lhu rec+0xB4 → dest
  f46; a1 = 0xEA (attract 1) / 0x6E (attract 0); func_80036B94: v0 = lh
  rec+0xB4; v0 += a1; v0*v0 → dest fA4 (the offset square); **sh zero →
  dest f26 (THE WORD ARM)**; the f4/f8/fC copies; jal func_800323CC (PRNG
  draw 1, the src fC copy rides the delay); v0 = lhu D_800B9440 << 16 >>
  19 (THE SIGNED /8); jal func_800323CC (PRNG draw 2); **sh (draw1 >> 3)
  → dest f78; sh (draw2) → dest f7A** — the fresh object's follower state
  starts at TWO INDEPENDENT PRNG DRAWS (the burst spread); sh zero → dest
  f72/f74; jal func_8003626C(src) (the reload).

## 12. Op 9 — func_80036D98, THE 180-DEGREE MIRROR CLONE (+36DCC/36E74) + func_80036EB4

- The claim; fail → reload + j func_80036EA0.
- jal **func_80036EB4**(src, dest) — THE FULL FIELD CLONE (pass 158
  banked it as "the param band desc+0xBA..C4" reader without the caller;
  THIS PASS PINS IT AS OP 9'S PRELUDE): dest.parent = D_80096E40[lw
  src+0x60 → lh rec+0x2C] (the chain step); dest.class = rec[0]; dest.f28
  = 1; dest.f2A = 0; dest.f0 = rec[0]; dest.f2E = rec+0x14; dest.f2C =
  rec+0xA; **the param band: dest.f10 = rec+0xBA, dest.f12 = rec+0xBC,
  dest.f14 = rec+0xBE, dest.f16 = rec+0xC0, dest.f18 = rec+0xC2, dest.f1C
  = rec+0xC4, dest.f1A = −rec+0xC4** (the pass-158 field map byte-confirmed).
- func_80036DCC: src f26 → dest f26; the f4/f8/fC copies; **dest.f78 =
  −lhu src+0x10 (negu); dest.f7A = lhu src+0x12 + (−0x8000)** — THE
  MIRROR: the pitch negated (the vertical flip) and the heading rotated
  180° (the horizontal flip) — the fresh object faces EXACTLY OPPOSITE
  the source; a0 = the record; lhu rec+0xB6 → dest f6C; lhu rec+0xB8 →
  dest f6E; lh rec+0xB4; v1 = (rec+0xB4) >> 31; v0 += v1; v0 >>= 1 (THE
  SIGNED /2) → sh → dest f36 (**speed = rec+0xB4 / 2**); lhu rec+0xB4 →
  dest f46; a1 = 0xB6 (attract 1) / 0xF2 (attract 0); func_80036E74: v0 =
  lh rec+0xB4; v0 += a1; v0*v0 → dest fA4 (the offset square); sh zero →
  dest f72/f74; jal func_8003626C(src) (the reload).

## 13. Op 10 — func_800368C8, the pool-lock clone (+368FC/3693C/36944/369E8)

- The claim; fail → reload + j func_800369E8.
- jal func_800373A8(src, dest); lhu rec+0xBE → dest f6C; v1 = lh
  D_800B8ED0; src f34 → dest f34; **src f34 → dest f44** (THE f34/f44
  PAIR — both the interval and its /4 carry the SAME value here); bnez →
  v1 = 0x25224, else v1 = 0x2F44 (the delay pairs at 80036938/8003693C);
  func_80036944: v0 = lw rec+0xB4; v0*v0 + v1 → dest fA4 (the WORD square
  + the sentinel); the f26/f4/f8/fC copies; src f78/f7A → dest f78/f7A
  (the follower state inherited); src f10/f12 → dest f10/f12; src f14 →
  dest f14; sh zero → dest f72/f74; sw zero → dest f48/f4C/f50; jal
  func_8003626C(src) (the reload, delay sh v0 → dest f10 = src f14 — the
  same field shuffle as op 2).

## 14. THE PER-TICK WIRING — the five call sites

- **SITE A @80034F74 — INSIDE THE PASS-162 STATICALLY-UNREACHED DEAD ARM**:
  func_80034ED8 (jal func_80034228 + func_800341D8 + func_80034410 +
  func_80034028, the 339A4 gate, the f72/f74 zero tail) → func_80034F20
  (jal func_800353EC + the 0x2F44/0x10810 sentinel pair) → func_80034F40
  (sltu; beqz → func_80034F64) → func_80034F64 (jal func_8003475C +
  func_8003471C + **jal func_800360BC @80034F74**). Entry census: the ONLY
  branches into func_80034ED8 are the TWO dead-arm-internal branches
  (beqz @80034EA0 + bgez @80034EC0, both inside func_80034E94), zero
  jal/j, zero references from outside func_80034BA8.s — the site never
  fires in retail (the pass-162 dead-entry class). Its sentinel pair
  (0x2F44/0x10810) is the same attract-0/1 pair the live ops embed as
  their +0xA4 square bases.
- **SITE B @80037674 — THE SLOT-0x71 TICK** (D_8009740C[0x71] =
  func_800374B4, the pass-158 f24 state machine): the f24 == 1 arm
  func_80037594 → func_800375F4 = THE f5C GATE WAIT (v0 = lw f5C cursor;
  gate = lhu cursor[0]; **sltu v0 = phase D_800B8ED8 < gate; beqz →
  func_8003768C = sh zero → +0 — THE CLASS-ZERO KILL when the next gate
  has passed**); the fall-through gates: rec+0xAE == 0, OR (attract == 1
  AND lh D_800B91F0 != 0 AND phase < 0x898 — the event-counter ceiling
  2200); → func_80037654: **sh 1 → f32 (THE SCRIPT ARM) + jal
  func_800360BC @80037674**. Companion pieces: func_80037564 = the consume
  step (cursor += 2, f32 = 0, f68 = 0, f24++, f70 = the gate); func_800376A4
  = the D_800B8C08 event-counter DECREMENT (the inverse of func_80037530's
  increment), reached on f2E < 0; func_80037690 = the epilogue.
- **SITE C @800389D4 — THE SLOT-0x81 TICK, the f6C-interval runner**
  (D_8009740C[0x81] = 0x800384C0, a carve-fused entry — the handler
  starts INSIDE the func_800384B8 carve block, the same fusion class as
  80037B98/8003BA50): func_8003898C = the f6C countdown (lhu +0x6C −1 →
  sh; blez → the fire lane) with the func_80038DA0 parent-table read
  (sra 15 → the rec pointer, **lhu +0x34** = the same per-stage timer
  table the dispatcher's reloader indexes) and **sh zero → f68 + jal
  func_800360BC @800389D4** on the expiry arm; the jtbl_8002179C[3] and
  [6] words both target func_8003898C (the f84 state machine of the f24
  == −1 arm — 8 slots, ≥ 7 → the "Error in tower_head in tower.c" printf
  at func_800388B0 over D_8002177C).
- **SITE D @80038BA8 — THE SLOT-0x81 TICK, the f8C step machine** (the
  f84 == 2 lane): func_80038AF4 ((f88 | f2A) == 0 → func_80038B28) →
  func_80038B28: s0 = parent; **the rec+0x102 & ~f8A heading offset**
  (the xor-sub not-mask: a0 = (lhu rec+0x102 ^ f8A) − f8A), the heading
  f12 += that offset (sh → +0x12), sincos → f1C; the **f8C step counter**
  (f8C++ vs lh D_800B887C, the bgez reset **f8C = −1**); v0 = lh
  **D_80097AAA[f8C << 2]** (the stride-4 gate halfword); nonzero → **jal
  func_800360BC @80038BA8**; the f68 path func_80038BC0 (the countdown →
  f8C = 0 on expiry).
- **SITE E @8003A854 — THE SLOT-0xB0 TICK** (D_8009740C[0xB0] =
  func_80039D74): the descent chain func_8003A7A4 (v1 = a2 − lhu
  D_801788DA, the bgez keep / negu |angle|) → func_8003A828 (v1 = a2 −
  0x4000, the bgez keep / negu |quadrant-clamped|) → func_8003A83C: v1 =
  lhu s5+0x2E (the record's angle threshold); **sltu(v0 = |angle| &
  0xFFFF < v1); beqz (UNDER threshold) → sh zero → s3 f68 + jal
  func_800360BC @8003A854** (a0 = s3).

## 15. THE EU TWINS — the uniform −0x3E0 shift, all ten handlers verified

- The dispatcher **func_80035CDC** = func_800360BC − 0x3E0 (the same
  f32/f68/op prologue over **jtbl_8002174C** = jtbl_80021750 − 4, 11
  words, [0] = func_80035DE0 the EU epilogue).
- The ten EU stubs at 80035D48..80035DD8 in the SAME op order: op 1
  func_8003608C, op 2 func_80036364, op 3 func_8003661C, op 4
  func_80036844, op 5 func_80035EAC, op 6 func_80035F10, op 7
  func_80036B88, op 8 func_80036744(EU), op 9 func_800369B8(EU), op 10
  func_800364E8(EU) — every handler = its JP counterpart − 0x3E0 (the EU
  label func_80036744 = JP func_80036B24's twin; the EU label
  func_800364E8 = JP func_800368C8's twin — the same numeric labels name
  different functions per tree, as everywhere in the −0x3E0 campaign).
- The EU data globals at the **+0x814 shift**: D_800B953C = D_800B8D28 +
  0x814 (the timer-row selector) and D_800B98AC = D_800B9098 + 0x814 (the
  stage index) — the EU timer reloader func_80035DF0 reads the same
  (row*7 + stage) index; D_800B99FC/970C/97E4/96E4/96CC the same lane.
- The EU f32-writer site **func_80037274** = func_80037654 − 0x3E0 (the
  sltu gate over D_800B96EC = the EU phase, sh 1 → f32, jal
  func_80035CDC); the JP's extra event-counter gates (rec+0xAE /
  D_800B91F0 / the 0x898 ceiling) sit in the preceding EU block
  func_80037214's tail (the sltiu 0x898 at 80037268).

## 16. The constants census (the +0xA4 bound family)

- The attract-config sentinel bases: 0x2F44 (config 0) / 0x10810 (config
  1) — op 3; 0x2F44 / 0x13F84 — op 2; 0x2F44 / 0x25224 — op 10; the
  dead-arm site A carries the same 0x2F44/0x10810 pair as its gate.
- The offset squares ((rec+0xB4 ± c)²): +0x6E/−0x6E (ops 3, 4-config-0,
  7's 0x6E twin, 8-config-0, 10's twin pair), +0xEA/0x104/0xB6/0xF2 (the
  attract-1 arms of ops 8/4/9), +0xC8 (op 7's rec+0x22+200 square), +0
  (ops 2/10 word squares).
- D_80097818 = the 16-entry stride-4 halfword ramp: 0x90C4, 0x87B7,
  0x7EAB, 0x759F, 0x6C93, 0x6386, 0x5A7A, 0x516E, 0x4862, 0x3F55, 0x3649,
  0x2D3D, 0x2431, 0x1B24, 0x1218, 0x090C — LINEAR, step −0x90C/−0x90D,
  read as s16 by the op-7 tail, indexed by (|slope| >> 8) << 2. A linear
  ramp over a slope bucket = a per-bucket correction table (the arctan-
  correction shape); the semantic naming stays open for the curation lane.

## 17. What this closes and what stays open

- CLOSED: pass 161's Next (2) (the func_80036630/366A4/36C24 bands = the
  facing-jitter fan and the aim-chase clone); pass 158's open seeds
  context (op 3) and the func_80036EB4 caller context (op 9); the
  dispatcher's five-site tick wiring; the EU twin set.
- OPEN (the natural next surfaces): the rec+0x34 timer-table row selector
  D_800B8D28's writer (the pass-160 Next (3) D_800B8D70/E90 band is the
  neighboring lane); the D_80097AAA stride-4 gate table's contents; the
  func_800372FC/372A0 dual-window test's exact acceptance geometry (the
  byte shape is banked; the geometric reading is a naming/semantics
  call); the field-B sources rec+0x2E/rec+0x30 per record (the 48-desc
  census can now be joined with the op census per class).
