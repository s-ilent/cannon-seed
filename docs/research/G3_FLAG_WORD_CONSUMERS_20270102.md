# G3 the +0x24 flag word consumers (pass 169, 2027-01-02)

Window cron-agent-loop-202701020610 (job 540513 fire 84, first item).
Pass-168 follow-up: what reads obj+0x24's 0x800 vs 0x4800 bits downstream
— the tick-band consumers (fire 83's Next (1)).

HEADLINE: **obj+0x24 = THE PER-OBJECT FLAG WORD (u16), class-interpreted.
The spawn side: the primary spawner's alloc zeroes it; the mode-0 and
mode-1 seeders both write 0x800 (the seeder mark; +0x26 = 0/1 the
velocity format), the mode-2 seeder writes 0x4800 (the transform bit
0x4000 PLUS the seeder mark), the secondary seeder writes 0. The runtime
side: a SCRIPT-COMMAND family drives bits 0x400/0x1000/0x2000 through
func_80034FCC's jump table (raw stream commands −10..−2); the class-0x60
tick (slot 0x60 = func_80034DA8) uses bit 0x8000 as the ACTIVATION LATCH
(first tick = the func_8003375C eligibility check, fail = the slot frees,
pass = latch + the formation chain whose func_800347B4 dispatch routes
bit 0x400 to the func_80034800 accumulator and bit 0x800 to the
func_800344C4 formation-offset integrator); func_800348B0/34968 use bit
0x1000 as the live-field override (+0x7C/7E vs the low-code angle
source); func_80033824 is the 0x4000 TRANSFORM CONSUMER (the velocity
triple runs through func_8003360C before the per-axis angle deltas); and
the class-0xA0 tick (slot 0xA0 = func_80038DD0) gates THE NEWBOSS1 STATE
MACHINE (func_80038F80: state = +0x24 & 0x7FFF, 9 states through
jtbl_800217BC, transitions write 0x8001/0x8003/0x8007 = the latch PLUS
the state code, 0xFFFF = the terminal, with the "Error in newBoss1.c %d"
string confirming the source file).**

## 1. The spawn-side writers

| site | value | +0x26 |
|------|-------|-------|
| func_80031F5C alloc @80031FA8 | 0x0000 | — |
| func_800320B0 (mode 0, word seeder) | **0x0800** | 0 |
| func_800320F0 (mode 1, halfword seeder) | **0x0800** | 1 |
| func_80032134 (mode 2 seeder) | **0x4800** | 1 |
| func_8003229C (secondary seeder) | 0x0000 | 0 |

- The pass-168 reading confirmed at the seed source: 0x4800 = 0x4000 +
  0x800 — the transform bit rides ON TOP of the same seeder mark the
  mode-0/1 arms carry. Low bits 0-1 = 0 in every seeder write.
- The class-0x38 movement-program band (func_8003B020..8003B298) contains
  ZERO +0x24 accesses — it consumes +0x26 only (the pass-167 format
  flag). The class-0x38 objects never read the flag word.

## 2. The script-command family (bits 0x400/0x1000/0x2000)

**func_80034FCC** = the dispatcher: `lhu 0(a1)` (the stream cursor),
advance 2, `addiu 0x11` + sll/sra sign-extend, the `sltu 0x11` bound
(default arm func_800350B4 = the func_80034B14 stub), then `sll 2` +
jtbl_80021638. Valid commands are NEGATIVE s16 halfwords −10..−2:

| raw cmd | handler | effect on +0x24 |
|---------|---------|-----------------|
| −2 (0xFFFE) | func_80034B24 | (+0x32 = 1, +0x68 = 0) |
| −3 (0xFFFD) | SsGetNck | (+0x32 = 0) |
| −4 (0xFFFC) | func_80034B74 | 4-byte stub, nothing |
| −5 (0xFFFB) | func_80034BA8 | `&= 0xF3FF` (clears 0x400 + 0x800) |
| −6 (0xFFFA) | func_80034BD8 | `\|= 0x1000` |
| −7 (0xFFF9) | func_80034C24 | `&= 0xEFFF` (clears 0x1000) |
| −8 (0xFFF8) | func_80034C70 | `\|= 0x2000` |
| −9 (0xFFF7) | func_80034CBC | `&= 0xDFFF` (clears 0x2000) |
| −10 (0xFFF6) | func_80034D08 | `\|= 0x400` |

- Each set/clear helper has exactly ONE caller — its jump-table wrapper
  inside func_80034FCC. func_80034BA8 routes through the func_80034B1C
  stub (always returns 0 — the compiled-out debug hook).
- jtbl_80021638 = 18 words: [0..6] + [16..17] = the default arm, [7..15]
  = the nine command targets above.
- The pair with pass 166's spawner: the secondary seeder seeds +0x32 = 1,
  and script cmd −2 sets +0x32 = 1 too (cmd −3 clears it) — the script
  stream and the seeder write the same field.
- The missing `|= 0x800` script command does not exist: the seeder mark
  is spawn-time only; scripts can only clear it (via cmd −5's 0xF3FF).

## 3. The class-0x60 wave tick: the activation latch + the flag routing

**D_8009740C[0x60] = func_80034DA8** (exactly one slot — the pass-167
census's wave class):

1. `lh 0x24; andi 0x8000` — SET → continue at 80034DF0 (the update arm);
   CLEAR → the first-tick entry path.
2. First tick: `jal func_8003375C` = the eligibility check (`jal
   func_800339A4`, negative = fail; else `jal func_8003379C`, return 0).
   Nonzero return → func_80034F5C: **`sh zero → obj+0` = THE SLOT FREE**
   (the allocator's marker — the object never lived).
   Zero return → **`+0x24 |= 0x8000` = THE ACTIVATION LATCH** (addiu
   −0x8000, sh back).
3. Both arms converge at 80034DF0: the +0x54 script-cursor walk gated by
   D_800B8ED8 (the pass-166 wrapped phase), then the life chain `jal
   func_8003475C` (the formation updater) → `jal func_8003471C` (the +0x26
   gate: 0 → func_80032BC0, ≠0 → func_80032C40) → `jal func_800360BC`.

So bit 0x8000 = the one-shot entry gate, NOT a death flag: once latched,
the check never re-runs.

**func_8003475C** (inside the chain): the packed-sincos refresh over
+0x10/12/14 → +0x18/1C/20 with **func_800347B4 folded between** the
second and third sincos:

- `lhu 0x24; andi 0x400` — SET → `jal func_80034800` = **the 0x400
  accumulator** (+0x80 counter, +0x76 delta, the xor/bgez sign test; on
  the crossing `jal func_80034D78` = THE SELF-CLEAR of bit 0x400; the
  tail +0x14 += the delta);
- else (the delay slot `andi 0x800`): SET → `jal func_800344C4` =
  **the 0x800 integrator**; CLEAR → return.

**func_800344C4** (the seeder-mark consumer): s2 = obj+0x60 (the master
record), the wrap test `2*rec[0xB0]` vs `rec[0xB0] + obj+0x14` (sltu →
func_800345E4), then the low-code switch (`andi 0x3`): code 0 →
func_80034548 (delta = +0x74 lhu); code 1 → skips through the slti-3 arm;
code 2 → func_80034554 (delta = +0x7A − D_801788F6, negu arm); code 3 →
func_80034580 = **printf(D_800215F0) the invalid-code error**. The tail
func_80034590 = **+0x14 += delta, s16, bounded against the SIGNED lh
rec[0xB0]** with the negu arm — the formation-offset oscillator (the
accumulator +0x14 swings within the record's ±0xB0 amplitude). THE
SEEDER MARK (0x800) THUS MEANS "RUN THE FORMATION OFFSET INTEGRATOR".

**func_800348B0/34968** (the angle-source pair, called with s1 = obj):
`lh 0x24; andi 0x1000` — SET → the live fields s2 = +0x7C / s3 = +0x7E
with s4/s5 = record+0xAC/0xAE; CLEAR → the low-2-bit code: 0 →
func_80034910 (+0x78); **1 → printf(D_80021610) the error**; 2 →
func_80034920 (`jal func_8003184C(+0x3E, D_801788F2)`); 3 →
func_80034944 (D_801788F4). BIT 0x1000 = THE LIVE-FIELD OVERRIDE.

## 4. The 0x4000 transform consumer

**func_80033824**: `lhu 0x24; andi 0x4000; bnez → func_80033858`.

- CLEAR arm: loads the +0x4A/4E/52 angular velocities and the +0x6/A/E
  angles, a0 = sp+0x10, the plain per-axis subs.
- SET arm (func_80033858): the SAME velocity triple stored to sp+0x10/14/18
  then **`jal func_8003360C(sp+0x10, sp+0x14, sp+0x18)`** — the pass-159
  three-angle transform — before the identical per-axis subs.
- Common tail (func_80033898): `jal func_800334FC` (the pass-161 aim
  computor) over the three deltas, then D_800B8E68/E78 → **+0x78/0x7A**.

THE TRANSFORM FLAG MEANING, CLOSED: 0x4000 = "the angular-velocity triple
runs through the func_8003360C transform before the facing delta" — the
mode-2 spawn convention propagating into the wave-object aim update. The
set/clear helpers **func_80034010** (ori 0x4000 + 0x26 = 1) and
**func_80033FE4** (& 0xBFFF + 0x26 = 0) pair the transform bit with the
velocity FORMAT flag; the four callers = func_80033BE0 + func_80033CBC
(clear) and func_80033E80 + func_80033F80 (set) — the runtime mode-switch
sites.

## 5. The class-0xA0 boss tick and the newBoss1 state machine

**D_8009740C[0xA0] = func_80038DD0** (exactly one slot — the pass-167
census's one 0x80-desc lane-1 resolution):

- 0x8000 CLEAR → func_80038E34 = **the boss init** (`sh zero → +0x90`,
  +0x30 = record[0x2], `jal func_80039280` + `jal func_800394F0`);
- 0x8000 SET → func_80038DFC: **+0x90 != 0 → `jal func_80038F80`** (the
  state machine), else `jal func_80038E74`.

Same latch pattern as class 0x60, inverted polarity: for the boss the
latch means "armed — run the state machine".

**func_80038F80 = THE NEWBOSS1 STATE MACHINE** (the adjacent string
D_800217E0 = `"Error in newBoss1.c %d"` names the source file): `lhu
0x24; andi 0x7FFF` = THE STATE CODE; `sltu (8 < code)` → func_8003905C
(the default); else jtbl_800217BC (9 words 80038FD4..80039054 step 0x10,
in-function targets) → the nine handlers:

| state | handler |
|-------|---------|
| 0 | func_8003930C |
| 1 | func_80039378 |
| 2 | func_80039444 |
| 3 | func_800395D8 |
| 4 | func_80039644 |
| 5 | func_8003970C |
| 6 | func_80039944 |
| 7 | func_800399C0 |
| 8 | func_80039A94 |

The transitions (all write 0x8000-class values back):

- **func_800392B4** (the arming writer): `sh −0x7FFF (= 0x8001) → +0x24`,
  +0x90 = 1, +0x92 = 0x8000, +0x94 = 0 — latch + state 1 + the timer
  block arms.
- **func_80039644** (state 4): the +0x92 angle integrator (+= 0x300 per
  tick through the packed sincos into +0x20) saturates at 0x4001 → resets
  +0x92 = 0x4000, **`sh 0x8003 → +0x24` (self)** and **`sh 0x8007 → +0x24`
  of the object at obj+0x8C**, then the D_800B90A0 0x15AF/0x173F window
  check (outside → `jal func_800368C8`).
- **func_80039E4C**: `+0x24 + 4` (s16) with the `sltu (6 < code)` bound —
  the state advances in steps of 4.
- **func_80039FA8** (the terminal): **`sh 0xFFFF → +0x24` of the a1
  object**, +0x26 = 0, +0x8A = 0, +0x10 = 0, **+0x18 = 0x7FFF** — the
  all-bits terminal state on the linked object.

The 0x8000-class writes (0x8001/0x8003/0x8007/0xFFFF) are the latch PLUS
the state code — the boss's own convention on top of the shared word.

## 6. What this closes and what stays open

- CLOSED: fire 83's Next (1) — the +0x24 mode-word flag semantics. The
  full bit map: 0x0800 = the seeder mark (→ the func_800344C4 formation
  integrator), 0x4000 = the transform flag (→ the func_8003360C aim arm),
  0x400 = the script-set accumulator mark (→ func_80034800, self-clears),
  0x1000 = the script toggle AND the angle-source override, 0x2000 = the
  second script toggle, 0x8000 = the per-class activation latch, bits 0-1
  = the per-class sub-state code, and the boss packs latch+state into one
  word masked 0x7FFF.
- CORRECTED: the pass-168 framing called 0x800 "the mode-0/1 flag" — it
  is the seeder mark shared by all three primary modes (mode 2 included).
- OPEN: (1) the per-class record resolutions for 0x43/0x50/0x51/0x4B/0x84
  (fire 83's Next (2) remnant); (2) func_80032BC0 (the mode-0 tail) + the
  +0x84/0x6C lifetime seeding; (3) func_800379CC/func_8003793C (the
  reclass helpers); (4) the descriptor wave-template census (the 1161
  blobs); (5) func_800265EC's query table; (6) the boss state handlers
  0-8's individual bodies (the state-4 writer decoded; the rest open);
  (7) links return → fresh-set FIRST, then runbook Phase A/B; (8) the
  standing fresh-set request (day ~88).
