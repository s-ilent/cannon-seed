# G3 — The Mode-0 Tail + The Lifetime Seeding (R1 pass 171)

Window: cron-202701021410 (job 540513's fire 85, 2027-01-02). Working surface:
fire 84's Next (1) — func_80032BC0 (the mode-0 tail) + the +0x84/0x6C lifetime
seeding. Everything below is byte-verified against
`asm/g3org_jp/nonmatchings/func_80031ACC.s`, `func_80034BA8.s` and the data
splits; `scripts/pass171_mode0_tail_and_lifetime_seeding.py` re-derives all 22
facts (exit 0). Read-only research: no C/asm/yaml edits, no match claim
changed.

## Headline

**func_80032BC0 = func_80032C60(obj, 0) — and the whole 80032B60..80032F94
band is not a "mode-0 tail" at all. It is THE SECOND RECORD APPENDER FAMILY:
a pair of parallel 0x18-byte record appenders (func_80032C60 = the
phase-gated 0x1C2-tag arm, func_80032EC4 = the ungated family-2 arm) each
fronted by a row of 0x20-byte tag stubs, writing the SAME
count/cursor/count-down trail pass 159's consumer reads (D_800B8F48 /
D_800B9200) — plus the shared gate global D_800B91D0 and the shared
overflow string "Over flow Communication Buffer !".**

**+0x84 is NOT a lifetime word. It is the THIRD timer word of the
class-0x81 (site-C tower_head) and site-E descent records' sub-object trail
(+0x84 countdown / +0x86 accumulator / +0x88 level index) — consumed by the
0x81 tick's chain (func_8003A0C0 -> 3A178 -> 3A208 -> 3A26C) reading its
per-stage timer-step band at rec+0xC2/C4, and written at slot-alloc,
parent-overwrite and per-hit advance sites. The pass-170 "short-record"
rec[0xB0] = 256 / rec[0xB4] = 135 values are that band's low entries (256 /
135 / 50 / 80 / 110 / 130 over +0xB0..+0xC4), not VAs.**

**The +0x6C lifetime is real but its SEEDING is per-family, not
per-descriptor: exactly ONE constant seed in the whole band (0x1E = 30
frames at the A590-lane's class-0x38 allocation, func_8003A8F4), and a
RECORD-DRIVEN seed family (the clone-family successor walk reads rec+0xBE /
rec+0xB6 into +0x6C at the seven 80036xxx/8003679C re-seed sites) — no
primary/secondary seeder writes +0x6C at all. The pass-167/168 framing "the
seeder seeds the lifetime" never existed; the pass-171 census closes the
question with 34 write sites classified.**

## A. func_80032BC0 = the mode-0 tail = func_80032C60(obj, 0)

`func_80032BC0` (0x20 bytes @80032BC0) is a pure wrapper: `addiu sp, -0x18;
sw ra; jal func_80032C60; addu a1, zero, zero; lw ra; jr ra`. The mode-0
record emission is func_80032C60 with the record tag = 0.

Its 9 jal sites: func_8003B0F0 @8003B148 (the class-0x38 mode-0 arm, pass
167 confirmed) and func_800350D0's tick @80035210 — the class-0x31 tick
(see H) — plus 7 jal sites inside func_80034BA8.s's 36xxx-38xxx band and one
in func_80031ACC.s's tick walk (@80031CC8, the slot-free class-0x18 arm's
neighbour — the allocator's free path emits one record).

## B. The two tag-stub rows

`func_80032C60`'s row — EIGHT tag stubs, all 0x20-byte `jal func_80032C60;
ori a1, <tag>` shells:

| stub | tag | | stub | tag |
| --- | --- | --- | --- | --- |
| func_80032B44 (epilogue fallthrough) | 0x22 | | func_80032BE0 | 0x23 |
| func_80032B80 | 0x2 | | func_80032C00 | 0x3 |
| func_80032BA0 | 0x20 | | func_80032C20 | 0x21 |
| func_80032BC0 | 0x0 (addu idiom) | | func_80032C40 | 0x1 |

`func_80032EC4`'s row — EIGHT tag stubs: func_80032DB4's second entry @80032DC4
(tag 0x26), func_80032DE4 (0x6), func_80032E04 (0x24), func_80032E24 (0x4),
func_80032E44 (0x27), func_80032E64 (0x7), func_80032E84 (0x25),
func_80032EA4 (0x5).

The tag sets {0x0,0x1,0x2,0x3,0x20,0x21,0x22,0x23} and
{0x4,0x5,0x6,0x7,0x24,0x25,0x26,0x27} are exactly the record types pass 159
census-ed: the C60 row feeds the 0x0E-big-family render tags, the EC4 row
feeds the family-2 types 4/5/0x24..0x27 whose records land in the 0x7C-stride
band (pass 159's render-band split). The low/high duplicate pairs (0x20 vs
0x21, 0x24 vs 0x25, ...) are the pass-160 f24&3 mode-bit selectors seen from
the emitter side.

## C. func_80032C60 = the phase-gated appender

Body (0x48 bytes @80032C60):

1. `lh v0, D_800B91D0` — **the appender gate** (see F). `beqz` -> the shared
   epilogue func_80032DB4 (append suppressed entirely).
2. `lh v0, D_800B8F48` — the record count (pass 159's consumer count) -> a3.
   `slti v0, v0, 0x2F4` (756); `bnez` -> func_80032CA8 (append proceeds);
   fallthrough = `jal printf(D_80021578)` — the string is
   **"Over flow Communication Buffer !\n"** — then `j func_80032DB4`. So
   **756 = the appender's record-capacity bound**, not a phase time.
3. func_80032CA8 (the 0x1C2 arm): `lh v1, obj+0x30`;
   `bne v1, v0(0x1C2) -> func_80032D2C`; `lhu v0, D_800B90A0`;
   `sltiu v0, v0, 0x21C0` (8640); `beqz -> func_80032D2C`. Both arms write
   the same record; the phase gate only decides the tag. Then:
   - `lw a2, D_800B9200` — the record cursor;
   - `sh a1, 0x0(a2)` (a1 = the stub tag); `sh v0(0x1C2), 0x2(a2)`;
   - the body copy `lw obj+0x4/0x8/0xC -> rec+0x4/0x8/0xC` and
     `lhu obj+0x10/0x12 -> rec+0x10/0x12`;
   - `j func_80032D94` with `v0 = a3+1` (the CA8 close: the count+1 comes
     from the head's reload).
4. func_80032D2C (the twin arm): identical copy but `sh obj+0x30, 0x2(a2)` —
   the LIVE object tag replaces the 0x1C2 constant — and its close recomputes
   `v0 = lhu D_800B8F48 + 1` (the compiler's reload elision vs the CA8 arm).
5. func_80032D94 (the shared close): `sh v0, D_800B8F48` (count+1);
   `addiu v0, a2, 0x18; sw v0, D_800B9200` (the cursor advance);
   `sh 4, rec+0x16`; `sh v1(obj+0x14), rec+0x14`.

So the **0x1C2-tag records = {h0 = stub tag, h2 = 0x1C2-or-obj+0x30,
w4/8/C = obj position, h10/12/14 = obj+0x10/12/14, h16 = 4}** — the
pass-159 0x1C2-variant confirmed at the emitter, and the **phase gate
D_800B90A0 < 0x21C0 (8640 = 2 x 4320) splits the tag source**, nothing else.
0x21C0's phase semantics: the pass-158 phase clock D_800B90A0 = 2x the
func_8002BCD0 halfword — 8640 = two full demo-phase laps (4320 frames each).

## D. func_80032EC4 = the ungated family-2 appender

Body (0x48 bytes @80032EC4): the same `D_800B91D0` gate, the same
`D_800B8F48` count load, the same `slti 0x2F4` bound and the same printf
overflow — but **no phase gate anywhere** (no `0x21C0` in the body), and the
append arm func_80032F0C differs:

- `sh a1, rec+0x0` — the LIVE stub tag in the low field (the C60 arm's h0
  was also the stub tag, but here there is no fixed-0x1C2 high pair);
- `sh obj+0x30, rec+0x2`;
- the body copy **shifts one halfword**: `lhu obj+0x12 -> rec+0x10`,
  `lhu obj+0x14 -> rec+0x12`, `lhu obj+0x16 -> rec+0x14` (the C60 arm copied
  obj+0x10/12/14 — the family-2 records carry the angles starting at
  obj+0x12);
- the close: `count+1 -> D_800B8F48`, `cursor += 0x18 -> D_800B9200`,
  `sh 0, rec+0x16`, `sh a0(obj+0x16), rec+0x14`.

The +0x14/0x16 semantics are swapped relative to the C60 arm (same bytes,
opposite order) — a naming hazard for any future struct work: rec+0x16 is
the constant-4 field in the C60 arm and ZERO in the EC4 arm, and rec+0x14 is
obj+0x14 in the C60 arm and obj+0x16 in the EC4 arm.

## E. The trail the appenders share

- **D_800B8F48** = the record count (u16), loaded by both appenders'
  overflow checks and incremented by both closes; the pass-159 consumer
  func_8002EC80 walks count x 0x18 records from the pool base D_80174014
  (pinned by the reset func_8004194C).
- **D_800B9200** = the record cursor (the write pointer), advanced by
  exactly 0x18 per append.
- **D_800B91D0** = the appender GATE (u16): zero in BOTH appenders = emit
  nothing. Its writer census: `sh` @8003FF18/8003FF84 (s0), @8003FF74 (0),
  @80041574 (0), @80041588 (v0) — the 8003FFxx sites sit inside
  func_8003FEBC/func_8003FF0C (the pass-165 event-handler band; the
  func_8003FF0C stub is pass 165's B93E0 payload caller) and 800415xx inside
  func_80041104/func_80041568 (the stage-reset band: the pass-164
  func_800415A4 reset block's neighbour) — i.e. the gate is armed at script
  launch / event handlers and cleared at stage reset.
- The bound 756 = 0x2F4 records — the shared capacity of the pass-159
  record pool for both families.
- The same trail's other emitter: func_8003C290 (the pass-159 0x0E
  big-family appender: `sh 0xE, rec+0`, `sh obj+0x28, rec+2`,
  `lw obj+0x3C/3E/40 -> rec+4/8/C`, `rec+0x16 = 4`) with its +0x210/+0x220/
  +0x230/+0x240 tag-OR jtbl_800218AC arms, and func_8003C384 = the raw
  `cursor += 0x18; count++` tail (pass 159 already banked; re-verified).

## F. The +0x84 sub-object timer trail (the "0x84 lifetime" corrected)

**The class-0x81 tick (slot 0x81 = func_800384C0, VA 80097610 — pass 170's
site-C tower_head slot) is the +0x84 family's owner.** Its state dispatch
(func_800384B8/3850C: state = obj+0x24 through 0/-1/1/2) reaches:

- **func_80038524 (state 0)**: the alloc/init arm — `lhu s1, obj+0x12`
  (the heading), the packed-sincos pair, then the RECORD WALK
  (`lw s3, obj+0x5C`; `lhu s1, 0x0(s3)`; `sll s1, s1, 8` ->
  `sh s1, obj+0x86` = the accumulator seed << 8; the NEXT record halfword
  << 8, minus 1 -> **`sh s1, obj+0x84`** = the countdown seed; the third ->
  +0x88) — the 0x4B-lane record's low triple (shifted << 8) seeds the whole
  +0x84/+0x86/+0x88 trail, then `jal func_800323F4` allocates the CHILD
  object (`sw s0, obj+0x64`, `sw s2, child+0x64`, `sw s4, child+0x60`,
  `sh v1(-1), child+0x24`, `sh obj+0 -> child+0` (the class copy),
  `sh 0, child+0x84/0x86/0x88`, `sh v1(-1), child+0x8C`,
  `sh obj+0x2E -> child+0x2E`, ...).
- **func_8003898C / func_80038A08 (the per-tick arms)**:
  `lhu v0, obj+0x84; addiu v0, 1; sh v0, obj+0x84` (the countdown counts
  UP per hit — the 800389DC arm), plus `sh v1, obj+0x6C` alongside (the
  0x6C copy-in at 80038A0C), the aim chase (func_80033314 /
  func_80038DA0's rec+0x172 heading) and the 0x8A/0x8C angle pair.
- **The parent overwrite arms**: func_800386A8 (`sh obj+0x24+1 -> parent
  +0x24`; `lhu v0, parent+0x84; addiu v0, 1; sh v0, parent+0x84`),
  func_80038788 (the same pair on the +0x64 parent pointer), and the zero
  arms func_800385B8/8003867C/80038978/80038940/80038C2C.
- **The consumer chain (a DIFFERENT family — the site-E descent chain,
  func_80039D74's tick = slot 0xB0)**: func_80039E4C's switch
  (obj+0x24 += 4, jtbl_80021810 = [default, default, default,
  func_8003A590, func_80039EE4, func_8003A0C0]) — state 3 = the A590 lane,
  state 4 = the 39EE4 init arm (`sh 0, obj+0x84`), state 5 = func_8003A0C0:
  `lh v0, obj+0x84`; zero -> `jal func_8003A52C` (the child pass-through);
  nonzero -> func_8003A178:
  `lhu a1, obj+0x88; lhu v0, obj+0x86; subu a1 = 0x88-0x86` — the remaining
  wait — gated by D_800B8F50 (the pass-170 0x4B lane's armed marker) and the
  D_800B8B00 clamp; func_8003A208:
  `lhu v0, obj+0x84; addiu v0, -1; sll 16; sra 15; addu v0, s1(record)`
  -> **`lhu a0, rec+0xC4`** — the per-stage timer-step table — compared
  against `lh a2, obj+0x8C` with the sign-negation
  (`slt v1, v1, a2; negu; xor; subu`) idiom; func_8003A26C writes the new
  step (`sh a1, obj+0x8C`, `sh 1, obj+0x8E`, `+0x8A += a1`) and drives the
  +0x68 sub-countdown + func_8003A2C8 (the D_800B8D28 stage-row read: the
  stage column selects `lhu s0, rec+0xD6[stage]` — the pass-163 ttable
  shape — feeding the D_800B9440 jitter and `sh v0, obj+0x68`).
- **The A590 lane's +0x84 pair**: func_8003AAE8
  (`lhu v0, s4+0x84; addiu v0, -1; sh v0, s4+0x84; sh 0, s3+0` — the class
  store to zero frees the slot) and func_8003A87C (the same countdown on the
  child at s4 = obj+0x64) — the descent lane's own lifetime on the SAME
  word.

**The record bytes (rec 0x4B = 0x80095790, the pass-170 "not VAs" words)**:
+0xB0 = 256, +0xB4 = 135, +0xB8 = 50, +0xBC = 80, +0xC0 = 110, +0xC4 = 130.
func_8003A208's timer-step table starts AT rec+0xC4 = 130; the 0x38524
state-0 walk's `<< 8` shift means the +0x84/+0x86 seeds come from the
+0xAC/+0xB0 halfwords (0x0001 << 8 = 256). So the pass-170 finding
"rec[0xB0] = 256 / rec[0xB4] = 135 are not VAs — past the record ends" is
CONFIRMED and SHARPENED: they are the ascending timer-step band
(256 / 135 / 50 / 80 / 110 / 130) of the tower_head's +0x84 ladder, and the
short-record +0xB4 overruns banked in pass 170 are real records truncated
BEFORE this band.

## G. The +0x6C lifetime seeding (fire 84's Next (1) core answer)

The write-site census (34 `sh/lhu ..., 0x6C($sN)` sites across the two
carves + 5 in func_80031ACC.s) classifies into:

1. **The tick-side countdowns** (the decrement-then-branch idiom
   `lhu/addiu -1/sh`, consumed as the class lifetime):
   - func_8003B020 (slot 0x38, pass 167), func_800350D0 (slot 24 = class
     0x31, VA 8009746C — NEW: the 0x31 tick runs the SAME lifetime pattern,
     expiry `bltz -> func_80035230 = sh 0 -> obj+0` the slot free),
     func_8003B314 (the pass-162 slot-0x13 band), func_8003898C/38BC0
     (the 0x81 tick's own +0x6C and +0x68 pair), func_8003AAFC-side A590
     arms.
2. **The clone-family re-seeds (RECORD-DRIVEN, the seed family)**:
   `lhu v0, rec+0xBE -> sh v0, obj+0x6C` at func_8003679C (@800367B4) and
   func_800368FC (@80036918); `lhu rec+0xB6 -> obj+0x6C` at
   func_80036564 (@80036574), func_800369FC/36A38, func_80036B58/36B70,
   func_80036CC8/36CE4, func_80036DCC/36E30 — the +0x2C chain step
   (func_800373A8) feeds the fresh clone its lifetime straight from the
   master record's timer-table band. **The pass-163 timer-table column IS
   the lifetime source for the clone family** (rec+0xB6 = the ttable's
   word at +0xB6, rec+0xBE at +0xBE).
3. **The ONE constant seed**: func_8003A8F4 @8003A938 — the A590 lane's
   class-0x38 allocation: `ori v0, 0x38; sh v0, child+0` (the class),
   `sh 0, child+0x28/0x26`, `ori v0, 0x1E; sh v0, child+0x6C` (30 frames),
   `sh v1(D_800B8B08), child+0x30`. **This is the ONLY place +0x6C gets a
   compile-time constant** — 30 = the 0xA590-lane wave objects' lifetime in
   frames.
4. **The interval/phase counters** (same offset, different consumer):
   func_800363E8/36404 + the 36564 arm (`sh v0(0x28-derived), obj+0x6E` —
   note 0x6E not 0x6C at 36404/36574: the f6E interval), the 80037xxx
   36A38-family arms, func_8003AFC4 (`sh v0(func_800323CC PRNG), obj+0x6C`
   — the PRNG-scattered lifetime for that family), the copy-ins
   (func_8003B3B8 `lh 0x6C` for the div-by-3 quartering test in the
   pass-162 band).
5. **The reset/zero arms**: func_80037BF4 (`sh 0, obj+0x6C`), the 0x37xxx
   family's clears.

**No primary or secondary seeder writes +0x6C** — func_80031F5C's three
mode arms, func_8003229C, and the allocators' zero sweeps never touch it
(the pass-166/168 seed sets are complete on this word: the tick walks find
+0x6C = 0 until a family seed arms it). So the retail lifetime rules are:
the A590 lane's waves live 30 frames; the clone family inherits its
lifetime from the master record's timer band; everything else counts from
the family's own re-arm sites.

## H. The class-0x31 tick's tail (the second func_80032BC0 caller)

func_800350D0 (slot 24 = D_8009740C[24] @8009746C, exactly one slot) runs:
`+0x6C --; bltz -> func_80035230 (sh 0 -> obj+0, the slot free)`; live ->
func_80035248 (the +0x44/-+0x34 parent-frame walk), then the 0x26
velocity-format dispatch, func_80035618 (the two-vector heading build), the
+0x4000 pitch test, func_800353EC, the v0.v0-speed product vs the
0xF423FF-bound test -> func_80035F44 (the family kill), and the tail
func_800351F0: `sh a0, obj+0x6E` (the +0x2A-clamped interval),
`v0 = (a0 << 16) >> 20` + `lhu s1[2]` (the record's class byte) ->
`sh v0, obj+0x30` (the pixel-tag recompute), then **`lh obj+0x26; beqz ->
jal func_80032BC0` (the mode-0 tag emission, tag 0) vs `bnez ->
func_80035220` which `jal func_80032C40` (the same appender at tag 0x1)**.
The 0x26 velocity-format gate selects the record tag — one appender, two
tags, the pass-159 render-tag census's low/high pairs visible from the
emitter side.

## What this closes and what stays open

Closed (fire 84's Next (1)): func_80032BC0's body and callers; the two
appender families and their shared trail (count/cursor/gate/bound/overflow);
the +0x84 word's true semantic (the tower_head/descent sub-object timer
trail, not a lifetime); the +0x6C seeding rules (one constant, one
record-driven family, no seeder involvement); the 0x31 tick's slot-24 +
appender tail.

Open / natural next: (a) the +0x84 consumer band's D_800B8F50/D_800B8B00
arm/disarm writers (who flips the tower-head lane); (b) the A590 lane's
full walk (func_8003A590's s4/s5 fields — the +0x64 child and the rec+0xB6
angle triple); (c) the func_80035248/35618/353EC/35F44 quartet (the 0x31
family's movement + kill geometry); (d) func_800379CC/func_8003793C (fire
84's Next (2), untouched); (e) the descriptor wave-template census (Next
(3)); (f) func_800265EC's query table (Next (4)).
