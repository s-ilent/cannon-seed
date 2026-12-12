# R1 pass 60 — func_80043828's eight state arms decode in full as the
# STAR_MODE0..7 attract timeline: the head builds "WAIT_FOR_RESTART"
# per tick (func_80022D9C's name-keyed build) and mirrors
# ABEDC &= ~0x20 / ABEA4 -> ABE9C / AC56C -> ABFBC; state 0 is the
# RESTARTER (STAR_MODE0 script, ABE44 = -1 then the ABFC4-matching
# armed record's +0x0 id, the last armed record published into
# D_8016B218/B23C/B28C/B28E + AC57C, the FOBJ pump stream D_8016B014
# wiped 123 x 0xAC by func_80044A6C then packed 4 records deep
# {+0x3A -> +0x0, 0 -> +0x24, +0x0 -> +0x74, +0x38 -> +0x76}, six
# progress cells zeroed, ABE7C = 0xEF, ABE94++); states 1/2 pump the
# stream per tick through func_800440CC and on drain re-arm the next
# state's timer (0x1A4, then 0xF with ABFEC = 0x309) and cascade
# same-tick; states 3/4/5 advance their progress cells (+4/+1/+1 into
# AC4BC/AC5B4/ABE24 mirrored to AC0D4/AC184/AC38C with the 0x80/0x1E/
# 0x20 caps); state 6 arms the 0xA9 base ±(0x6/0x23) variant then the
# 0x59 base +0x19/+0xF unless ABFC4 == 2; state 7 is the EXIT GATE:
# four variant-keyed card-count thresholds on lw AC294 (0x16F8/0xC78/
# 0x1E76/0x141E by ABF9C x ABFC4) OR the timer drain terminate the
# mode-dispatch loop (AC5AC = 1, ABE94 = 0, AC4F4 = 1); two dead
# exit tails (func_80043FD4 AC5AC = 2, func_80043FF0) have ZERO
# callers; ABFC4's writer set = seven (five timeline-band stores +
# both kill-all zeroes)

Date: 2026-12-12 (window cron-202612122210, job 540513's thirty-first
fire, second item). Scope: g3_jp the attract STATE machine
func_80043828 (the mode vector D_8008AF1C slot 5), its head mirrors,
jtbl_80021418 and all eight arms (func_80043930/43B5C/43BDC/43C68/
43CFC/43D90/43E2C/43EEC) with their splat-continuation labels, the
STAR_MODE0..7 script strings D_80021438..2148C, the state-0 record
walk and FOBJ-stream pack, the pump-stream wiper func_80044A6C/44A78,
the ABE7C timer chain, the ABFEC display-mode arms, the AC294
card-count thresholds, the ABFC4/ABE44/AC294 censuses, and the two
unreferenced exit tails func_80043FD4/43FF0.
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 58's next-question (1): **func_80043828's eight state arms in
full (func_80043930/43B5C/43BDC/43C68/43CFC and the rest — the
attract per-state behaviors; the timeline's second dispatcher
alongside pass 50's scene rows)**.

## 1. The head and the dispatch

func_80043828 (jalr'd per mode-dispatch over D_8008AF1C[AC5AC & 7]
when AC5AC & 7 == 5, pass 58): jal func_80022D9C(D_80021400 =
"WAIT_FOR_RESTART") — pass 47's name-keyed script build/select, run
EVERY tick with the wait-for-restart script; then the mirrors
`lhu ABEDC & 0xFFDF -> ABEDC` (clear bit 0x20), `ABEA4 -> ABE9C`,
`AC56C -> ABFBC`; then `lh ABE94` bounds 0..7 (`sltu 7 < ABE94 ->
the epilogue func_80043920`) and the 8-way jtbl_80021418 dispatch
(words verified: 0x800438A8/438B8/438C8/438D8/438E8/438F8/43908/
43918). **ABE94 = the eight-state timeline index** (pass 58's
"scene index"/pass 40's checkpoint counter doubles as this
machine's state axis — the same cell both machines walk).

The arms and their scripts (every arm opens with a func_80022DE0
name-keyed script call):

| state | arm | script | behavior |
|---|---|---|---|
| 0 | func_80043930 | STAR_MODE0 | the RESTARTER (section 2) |
| 1 | func_80043B5C | STAR_MODE1 | ABE7C--; drain -> 0x1A4, ABE94++, run state 2; else pump func_800440CC |
| 2 | func_80043BDC | STAR_MODE2 | ABE7C--; drain -> ABFEC = 0x309, ABE7C = 0xF, ABE94++, run state 3; else pump |
| 3 | func_80043C68 | STAR_MODE3 | AC4BC += 4 mirrored to AC0D4; ABE7C--; drain -> AC0D4 = 0x80, ABE7C = 0xF, ABE94++, run state 4 |
| 4 | func_80043CFC | STAR_MODE4 | AC5B4 += 1 mirrored to AC184; ABE7C--; drain -> AC184 = 0x1E, ABE7C = 0xF, ABE94++, run state 5 |
| 5 | func_80043D90 | STAR_MODE5 | ABE24 += 1 mirrored to AC38C; ABE7C--; drain -> ABE24/AC38C = 0x20, ABE7C = 0x4A, ABE94++, run state 6 |
| 6 | func_80043E2C | STAR_MODE6 | ABE7C--; drain -> the 0xA9/0x59 double variant arm (section 4), ABE94++ (no same-tick cascade into state 7) |
| 7 | func_80043EEC | STAR_MODE7 | the EXIT GATE (section 5) |

The state transitions CASCADE: states 1-5 run the next state's body
in the same tick after advancing (jal into the next arm), so a drain
walks states forward until a non-draining timer holds; state 6 does
NOT cascade into state 7 (the next dispatch reaches it via the
table); state 7 exits the machine.

## 2. State 0 — the restarter in full

One logical function across the splat labels func_80043930/439B4/
439FC/43A00/43A38/43A90/43AA8/43ADC:

1. **ABE44 = -1**; **ABFEC = 0x308** (the display-mode word's low
   byte = 8 = the SLAVE_RANKING arm — pass 59's system_mode table;
   the attract restart selects the RANKING display); the six-cell
   status block D_8016AC18/1C/20 (words) + AC24/26/28 (halfwords)
   wiped.
2. **The demo-record walk** (four records at D_801474FC, stride
   0x8C — pass 53's request machinery): per record `lhu +0x38 ->
   sh +0x3A` (the +0x38 stage is copied to +0x3A ALWAYS); records
   with +0x38 == 1 count into a2 and set s0 = the record (delay
   slot, last match wins); the FIRST record with +0x38 == 1 whose
   stage equals `lh ABFC4` stores its +0x0 id into ABE44. Loop
   while index < 4.
3. Post-walk: if a2 == 0 AND ABFC4 == 1, `sh 7 -> 0x3A(s0)` — with
   s0 = 0 this corner writes through a null base (0x8000003A); the
   contract (ABFC4 == 1 implies an armed record) makes it
   impossible-by-data, flagged as a latent anomaly, not decoded as
   intent.
4. **The publish**: jal func_80044A6C (the pump-stream wiper,
   section 3); a3 = D_8016B218; if s0 != 0: s0's +0x3A ->
   D_8016B218[0], +0x0 -> D_8016B28C, D_8016B23C = 0, +0x38 ->
   D_8016B28E, +0x34 -> D_800AC57C (pass 55's AC57C reader in the
   results formatter gets the record's +0x34 adder slot).
5. **The FOBJ pump stream pack** (runs in both the s0 == 0 and
   s0 != 0 cases — the block falls through): a3 = D_8016B218 -
   0x204 = **0x8016B014** (pass 44's pump stream), t1 = 7, a1 =
   record+0x38, a0 = stream + 0x24; per record: `lh +0x2(a1)` (the
   just-copied +0x3A); == 7 -> skip the record; else `sh a2 ->
   0x0(a3)` (the stage byte into the packet head), `lhu record+0x0
   -> sh 0x50(a0)` (the id into +0x74), `sh 0 -> 0x0(a0)` (+0x24),
   `lhu record+0x38 -> sh 0x52(a0)` (+0x76), advancing a3/a0 by
   0xAC. So each packet = {+0x00 = stage, +0x24 = 0, +0x74 = id,
   +0x76 = stage}, stride 0xAC, records 0..3 -> packets 0..3, stage
   7 records skipped.
6. **The tail**: zero AC4BC/AC5B4/ABE24/AC0D4/AC184/AC38C (the six
   progress/mirror cells of states 3/4/5), **ABE7C = 0xEF** (239 —
   pass 40's timeline-start arm), **ABE94 += 1** (state 0 -> 1).

## 3. func_80044A6C — the pump-stream wiper

v1 = D_8016B014, v0 = 0x7B; func_80044A78: `sh 0 -> 0x0(v1)`,
v1 += 0xAC, loop 123 times — **the 123 x 0xAC packet array wiped**
(0x6A94 bytes; the same 0xAC stride state 0's pack walks and pass
44's pump reads through the 8-way command dispatch D_80021498).
The wipe runs BEFORE the pack, so the stream is exactly the four
packed records every restart.

## 4. States 1-6 — the timer chain and the variant arms

- States 1/2 are the only arms that run the FOBJ pump
  (func_800440CC, pass 44) in their live path — pass 44's
  "STAR_MODE1/STAR_MODE2 timer chunks" confirmed with the full
  state map (states 3-6 return without pumping; state 7 neither).
- State 2's expiry arms **ABFEC = 0x309** (display mode 9 = the
  SLAVE_ENDING arm, pass 59) before the 0xF re-arm.
- State 3: progress AC4BC += 4 mirrored to AC0D4 (cap 0x80 on
  drain); state 4: AC5B4 += 1 mirrored to AC184 (cap 0x1E); state
  5: ABE24 += 1 mirrored to AC38C (cap 0x20, re-arm 0x4A) — pass
  40's per-state progress cells and caps confirmed with their
  mirror pairs named.
- State 6's expiry is the DOUBLE VARIANT ARM: first
  **ABE7C = 0xA9 + (ABF9C == 0 ? 0x6 : -0x23)** (0xAF/0x86 — pass
  40's "+6/-0x23 over the 0xA9 STAR_MODE6 base", now keyed on ABF9C
  alone); then, unless **ABFC4 == 2**, the second arm OVERWRITES it:
  **ABE7C = 0x59 + (ABF9C != 0 ? 0x19 : 0xF)** (0x72/0x68); both
  paths then ABE94++. Pass 40's attribution refined: the second
  arm's skip condition is ABFC4 == 2 exactly.

## 5. State 7 — the exit gate

script STAR_MODE7, then the threshold pick over `lw D_800AC294`
(pass 39's doubled card file count): {ABF9C == 0, ABFC4 == 2} ->
0x16F8; {ABF9C == 0, ABFC4 != 2} -> 0xC78; {ABF9C != 0, ABFC4 == 2}
-> 0x1E76; {ABF9C != 0, ABFC4 != 2} -> 0x141E. func_80043F80:
`beqz (AC294 < threshold)` -> the terminate tail func_80043FAC with
v0 = 1; else ABE7C--, and a drained timer (`bgez` fail) falls into
the same tail. **func_80043FAC: AC5AC = 1, ABE94 = 0, AC4F4 = 1**
— pass 58's expired-timer tail in full context: the attract exits
either when the card count crosses its variant threshold or when
the state timer drains; AC5AC = 1 pre-sets the next mode (vector
slot 1), ABE94 resets, and AC4F4 = 1 terminates the mode-dispatch
loop this tick (pass 58's loop check), whose exit runs
func_8002AD24 (the stream reset + command 9).

## 6. The dead exit tails and the cell censuses

- **func_80043FD4** (AC5AC = 2, ABE94 = 0 — the mode-2 exit
  variant): ZERO references of any form — an unreferenced exit
  tail, the third dead chunk in this band after the pass-59 stub
  quartet (the machine exits through 43FAC's mode 1 only).
- **func_80043FF0** (a0 = D_801474FC, a2 = 0, a1 = 0 — the
  record-walk argument setup): ZERO references — a setup whose
  consumer walk was folded into state 0's inline loop.
- **ABE44**: one writer (state 0's -1 init + the match store), read
  by the results formatter func_80022BBC (0x80022BC0 head and the
  0x80022C24/0x80022C7C argument loads) — the cell pairs with
  AC15C (pass 59) in the same consumer.
- **ABFC4**: seven writers — the five timeline-band stores
  (0x80041B48 sh a0, 0x80041BC8 sh v0, 0x80041C3C sh s0,
  0x800420A4 sh v0, 0x800423F8 sh v0 — the demo/dead-end blocks)
  plus both kill-all zeroes (0x80044754, 0x800448FC); readers =
  state 0's match, state 6's skip, state 7's threshold pair, and
  the results band (0x80022B7C) + two more loads (0x80023374/
  0x800233A0, 0x80045ED8). ABFC4 = the outcome-keyed variant cell
  (0 = the attract variant A side, 2 = the state-6-skip and
  state-7 threshold key, 1 = state 0's publish key).

## 7. Verified vs inferred

Verified (instruction-level + data segment): the head mirrors and
the WAIT_FOR_RESTART build; jtbl_80021418's eight words; all eight
arms' full bodies across their splat labels (scripts STAR_MODE0..7
at D_80021438/44/50/5C/68/74/80/8C, every ABE7C decrement/re-arm
value 0xEF/0x1A4/0xF/0x4A/0xA9±/0x59±, every progress/mirror write
and cap 0x80/0x1E/0x20, the ABFEC 0x308/0x309 arms, the pump calls
in states 1/2 only, the same-tick cascades 1->2->3->4->5->6 and
their absence at 6->7); state 0's record walk (the unconditional
+0x38 -> +0x3A copy, the a2/s0/ABE44 logic with the delay-slot
semantics), the publish block, the stream pack's four fields per
0xAC packet, and the wiper's 123 x 0xAC zero loop; state 7's four
thresholds and the 43F80/43FAC terminate; the two dead tails' zero
references; the ABE44/ABFC4 writer-reader censuses.

Inferred (flagged): the "timeline" reading of the STAR_MODE0..7
progression (the mechanics are verified; the attract-demo
interpretation rides on pass 53/58's demo-request context); the
card-count threshold semantics (AC294 = the doubled card count,
pass 39; the 0x16F8/0xC78/0x1E76/0x141E values' meaning as
"enough saves" is inference from the cell's identity); ABFC4's
value-domain labels (the writers/reader shapes are verified; which
outcome writes which value is not traced here); the state-0 null
corner as a latent anomaly (the byte-level behavior is verified;
the impossible-by-contract judgment is inference).

## 8. Next specific questions

1. The ABFEC writer set consolidated (pass 57 §7 (2), now with two
   more writers found): the full 0..0xB low-byte census across all
   writers — the 12 display modes' runtime reachability map.
2. The five ABFC4 timeline-band writers' bodies (0x80041B48/41BC8/
   41C3C/420A4/423F8 — which outcome stages write which values;
   pairs with the results band's readers).
3. func_800440CC's pump over the packed stream (pass 44's body re-
   read with state 0's packet fields now named: +0x00 stage, +0x24
   zero, +0x74 id, +0x76 stage).
4. D_8016AC18's six-cell status block (state 0 wipes it; who fills
   and reads it — the publish-side companion to D_8016B218).
5. The EU twin sweep (the standing item): the state machine's EU
   arms, thresholds and strings at the EU VAs.
6. The display-command queue's CONSUMER (pass 57 §7 (5), standing —
   fire 30's Next (3)).
7. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
