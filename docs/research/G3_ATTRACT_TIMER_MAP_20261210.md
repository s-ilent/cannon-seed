# R1 pass 40 — the attract state timer D_800ABE7C's per-state value map:
# 76 effective operations over 49 dispatcher-row chunks — 24 absolute arms
# (values 0x4..0x30B), 2 variant/outcome-keyed computed arms, 3 zero resets,
# 22 per-tick decrements, 8 read-only expiry checks — with the STAR_MODE
# timeline chain (STAR_MODE2..7) decoded as the re-arm spine and the scene
# index D_800ABE94 confirmed as the checkpoint counter

Date: 2026-12-10 (window cron-20261209-2210, job 540513's twenty-fourth
fire). Scope: g3_jp static census of every D_800ABE7C reference across
all rows; docs only; zero source, YAML, asm or oracle change; zero
renames; zero curated banks.

## The question this pass closes

The standing R1 next-question (d) / pass 22's carried item — **the
attract state timer D_800ABE7C's per-state value map** (the dispatcher-row
re-arm sites), a census fact for the attract-machine owner.

**Verdict: D_800ABE7C is a halfword FRAME COUNTDOWN with exactly 76
effective operations in 49 chunks of the dispatcher row func_80033C44.s
(50 `sh` stores, 26 loads — the remaining 84 textual hits are the `lui`
halves) and ZERO references outside that row. Every store either arms an
absolute frame budget, extends it by a variant/outcome-keyed delta, or
resets it to zero; every load pair is a per-tick -1 decrement or an
expiry check. The dominant re-arm value is 0xF (15 frames) — the
standard per-scene-step tick budget, armed at SEVEN sites — and the
large values are the per-scene totals of the STAR_MODE attract timeline
chain, which this pass decodes end to end: STAR_MODE2 (re-arm 0x1A4 =
420), STAR_MODE3/4 (the 0xF step chain), STAR_MODE5 (0x4A = 74, with the
scene-5 progress cell D_800ABE24 reset to 0x20), STAR_MODE6 (0xA9 = 169,
adjusted by the attract VARIANT selector D_800ABF9C: variant A +6 = 175,
variant B -0x23 = 134; the OUTCOME selector D_800ABFC4 == 2 re-arms 0x59
= 89), STAR_MODE7 (the pass-21/22 length-threshold gate) and the final
countdown func_80043F80 whose expiry stores the pass-21 exit trio
D_800AC5AC=1 / D_800ABE94=0 / D_800AC4F4=1. The scene index D_800ABE94
increments at every scene expiry and is zeroed on attract restart in the
launcher row (0x80023610, 0x800245D0) — the checkpoint counter that
pass 22's variant-A/B pack (50/95/140/.../490) walks.**

## Part 1 — the complete value map (all 29 arming sites)

| site | chunk | value | group |
| --- | --- | --- | --- |
| 0x8004063C | func_80040628 | 0x12C (300) | the dynamic-name loader chain (func_800405F0 runs func_80022DE0(D_800AB9BC), gated by func_8004528C's return; the else-path fills v1 = 0x20) |
| 0x80041A7C | func_80041A50 | 0x2AC (684) | the victory/defeat scene block (jal'd from 0x80041950 and 0x80041A38) |
| 0x80041B5C | func_80041AEC | 0x2C (44) | the DEAD_END handler (pass 22's outcome-2 member) |
| 0x80041DF0 | func_80041DD8 | 0x30B (779) | the defeat-scene total |
| 0x8004214C | func_80042124 | 0x2C (44) | defeat-scene step |
| 0x8004225C | func_80042254 | 0xF (15) | defeat-scene step tick |
| 0x80042330 | func_800422E8 | 0x176 (374) | defeat-scene total |
| 0x80042440 | func_80042414 | 0x4 (4) | defeat-scene micro-step |
| 0x800424B0 | func_80042470 | 0xF (15) | scene step tick |
| 0x800425E4 | func_800425DC | 0xF (15) | scene step tick |
| 0x80042698 | func_80042658 | 0xF (15) | scene step tick |
| 0x8004282C | func_80042818 | 0xE (14) | scene step (off-by-one variant) |
| 0x80042910 | func_800428E8 | 0x176 (374) | scene total |
| 0x80042F74 | func_80042F18 | ZERO | WAIT_STEP0's clear (pass 22: the same chunk clears D_800AC164) |
| 0x800430F8 | func_800430F8 | 0x1F4 (500) | the level-start wait (the GsSetOrign full-scale coincidence) |
| 0x8004320C | func_8004320C | 0x3C (60) | the level-start grace |
| 0x80043B38 | func_80043ADC | 0xEF (239) | the STAR_MODE timeline head (the copy-loop chunk's tail arms it) |
| 0x80043BB4 | func_80043BA8 | 0x1A4 (420) | STAR_MODE2's re-arm (pass 22's variant-B checkpoint total) |
| 0x80043C40 | func_80043C28 | 0xF (15) | the timeline step tick |
| 0x80043CD4 | func_80043C68 | 0xF (15) | timeline step tick |
| 0x80043D68 | func_80043CFC | 0xF (15) | timeline step tick |
| 0x80043E04 | func_80043D90 | 0x4A (74) | STAR_MODE5's total (D_800ABE24 reset to 0x20 in the same tail) |
| 0x80043E74 | func_80043E2C | 0xA9 (169) | STAR_MODE6's base |
| 0x80043E88 | func_80043E84 | v1 + 6 (variant A) / v1 - 0x23 (variant B) | the VARIANT-KEYED computed arm over D_800ABF9C |
| 0x80043EAC | func_80043E84 | 0x59 (89) | the OUTCOME-2 branch (D_800ABFC4 == 2) |
| 0x80043EC0 | func_80043EBC | v1 + 0xF | the second computed arm |
| 0x8004476C | func_80044738 | ZERO | the pack clear |
| 0x80044914 | func_800448E0 | ZERO | the pack clear |

Decrement sites (load, `addiu reg, reg, -1`, store — 22):
func_80040668, func_80040704, func_80041AEC, func_80041E10, func_80041F18,
func_8004217C, func_800422E8, func_8004235C, func_80042470, func_80042594,
func_80042610, func_800426C4, func_800428B8, func_8004293C, func_80042E10,
func_80043B5C, func_80043BDC, func_80043C68, func_80043CFC, func_80043D90,
func_80043E2C, func_80043F80. Read-only expiry checks (8): func_80041ED0,
func_80042288, func_800424EC, func_80042534, func_80042858, func_800431B0,
func_8004323C, plus func_80041E10's second read. Four of the read-only
sites use SIGNED `lh` (func_800424EC/42534/431B0/4323C), the rest
unsigned `lhu`.

## Part 2 — the STAR_MODE timeline chain (the spine, decoded)

Each scene chunk = `jal func_80022DE0(<script name>)` (the script-stream
selector), a per-scene progress cell increment (D_800AC4BC +4 for
STAR_MODE3, D_800AC5B4 +1 mirrored into D_800AC184 for STAR_MODE4,
D_800ABE24 +1 mirrored into D_800AC38C for STAR_MODE5), the D_800ABE7C
-1 decrement, and on expiry (`bgez` fails): increment the scene index
D_800ABE94, re-arm, `jal` the next scene chunk. The chain in order:

1. func_80043ADC (arm 0xEF = 239) — the head, inside the slot-copy
   chunk; on expiry jal func_800440CC with the armed value as a1.
2. func_80043B5C (decrement) -> func_80043BA8 (arm 0x1A4 = 420, index++)
   -> func_80043BDC: STAR_MODE2 (D_80021450).
3. func_80043C28 (arm 0xF, index++) -> func_80043C68: STAR_MODE3
   (D_8002145C; progress D_800AC4BC += 4, mirrored to D_800AC0D4).
4. func_80043CFC: STAR_MODE4 (D_80021468; progress D_800AC5B4 += 1,
   mirrored to D_800AC184; the delay path sets v1 = 0x1E = 30).
5. func_80043D90: STAR_MODE5 (D_80021474; progress D_800ABE24 += 1
   mirrored to D_800AC38C; expiry resets D_800ABE24 = 0x20, arms
   0x4A = 74, index++) -> func_80043E2C.
6. func_80043E2C: STAR_MODE6 (D_80021480; expiry arms 0xA9 = 169, then
   the VARIANT selector D_800ABF9C != 0 -> 0xA9 - 0x23 = 134 else
   0xA9 + 6 = 175 — pass 22's variant-B timeline shortening, now
   measured as a countdown delta; the OUTCOME selector D_800ABFC4 == 2
   branches to the 0x59 = 89 arm) -> func_80043EC4 (index++) ->
   func_80043EEC.
7. func_80043EEC: STAR_MODE7 (D_8002148C) + the length-threshold gate
   (pass 21/22's 0x16F8/0xC78/0x1E76/0x141E tiers over D_800AC294,
   variant/outcome-keyed).
8. func_80043F80: the final per-tick decrement; expiry (beqz path)
   stores the pass-21 exit trio D_800AC5AC=1 / D_800ABE94=0 /
   D_800AC4F4=1.

## Part 3 — the other groups

- The dynamic-name loader chain (func_800405F0 -> func_80040628, arm
  0x12C = 300; the func_8004528C gate's else path fills v1 = 0x20) with
  the pass-33 attract-transition decrement sites func_80040668 /
  func_80040704 (the four attract-transition position-pair re-slams
  live in the same region).
- The victory/defeat/dead-end scene block (func_80041A50 arm 0x2AC,
  jal'd from 0x80041950/0x80041A38; func_80041AEC the DEAD_END handler
  with its own 0x2C arm + decrement; func_80041DD8 arm 0x30B; the
  15-frame step ticks at func_80042254/42470/425DC/42658; the 0x176
  scene totals; the 0x4 micro-step) — pass 22's outcome-keyed init
  chunks (VICTORY_INIT func_80041B98/func_80041C08, DEFEAT_INIT
  func_80042054, DEAD_END func_800423C0).
- The wait/level-start states: func_80042F18 (WAIT_STEP0, zero clear),
  func_800430F8 (0x1F4 = 500), func_8004320C (0x3C = 60), with the
  signed-lh expiry checks at func_800431B0/func_8004323C.
- The zero resets at func_80044738/func_800448E0 (the pack clears).

## Census facts for the attract-machine owner

1. D_800ABE7C has ZERO references outside func_80033C44.s — the timer
   is dispatcher-row-private; the launcher row touches only the scene
   index D_800ABE94 (read at 0x800233FC, zeroed at 0x80023610 and
   0x800245D0 on attract restart).
2. The re-arm values cluster: 0xF x7 (the step tick), 0x2C x2, 0x176 x2,
   and eight distinct per-scene totals (0x4/0xE/0x4A/0x59/0xA9/0xEF/
   0x1A4/0x30B) plus the four entry-chain budgets (0x12C/0x2AC/0x1F4/
   0x3C).
3. All decrements are -1 per dispatch tick; four expiry checks are
   signed comparisons — the signed/unsigned split is real (the signed
   sites treat the countdown as a signed short).
4. The variant/outcome-keyed computed arms (+6/-0x23 over the 0xA9
   base; +0xF; the 0x59 outcome-2 branch) are the only non-constant
   arms — the timeline's variant-B shortening and the defeat-path
   shortening are countdown DELTAS, not separate schedules.

## Next specific R1 questions

(a) the defeat-scene chunk map (func_80041A50..func_800426C4): which
script names the defeat/dead-end chains run (the STAR_MODE exemplar
generalizes — one read per chunk); (b) func_800440CC's role (the
timeline's armed-value helper, jal'd with the scene budget as a1);
(c) the D_800AC4BC/D_800AC5B4/D_800ABE24 progress cells' consumers (the
scene-local counters the timeline increments); (d) the gameinfo field
semantics at runtime (the PCSX-Redux trace item); (e) when disc links
return: runbook Phase A/B then Phase D in order.
