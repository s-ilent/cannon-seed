# R1 pass 55 — the stride-0x8C slots' consumer chain is LIVE and
# double: the orchestrator func_80042A78 runs BOTH walkers per tick —
# func_80044D2C (sums the four record+0x34 adder slots into
# D_800ABFB4, the metric the results formatter func_80022BBC
# publishes x10; plus the AC3C4&0x20-gated per-record emit of
# {adder word, +0x38, +0x86} into the mirror) and func_80044B7C
# (reads lw 0x34($a1) at 0x80044BB0 to build the D_80144714 table
# {adder-or-0, record idx} keyed by AC17C's bits, DESCENDING-sorts
# it and re-ranks it into D_80144794, whose per-bit halfword lands in
# record+0x38 via func_80044D08); the record MIRROR at D_80170394
# (4 x 0x10 packets: {credit, word, half, type, +0x86}) is written by
# the two walkers plus the snapshot func_8004515C from the mode
# dispatcher func_80042C90, and consumed by the type-keyed 4-way
# dispatch func_800464E8 and the OR-combiner func_8004709C (the four
# +0x4 words OR into D_800ABC2C); D_800AC47C's writer set = FOUR
# (the timeline-start tail, the drain's done store, the two kill-alls)
# and func_80041F90's caller = the outcome reset func_80041F18's
# ABE7C >= 2 branch — NO new unreached machine (the pass-52 premise
# "consumer not opened" closes with everything reached)

Date: 2026-12-12 (window cron-202612120610, job 540513's twenty-ninth
fire, third item). Scope: g3_jp the record family's +0x34 adder slots
(D_80147530 + k*0x8C), the two orchestrator-driven walkers
(func_80044D2C/44D54/44D90 and func_80044B7C/44BA4/44BC0/44BC8/44BE4/
44BF4/44C3C/44C44/44C88/44C9C/44CE4/44D08), the tables
D_80144714/D_80144794, the mirror D_80170394 and its five writers +
two consumers (func_8004515C/45174, func_800464E8/4651C/4654C,
func_8004709C/470C4), the cells D_800ABFB4 / D_800AC3C4 /
D_800ABC2C / D_800ABC34, D_800AC47C's full store census, and the
func_80041F90 reachability chain (func_80041ED0/41F18/41E50).
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 52's next-question (1) + (2): **the stride-0x8C slots' consumer
(who reads D_80147530.. + k*0x8C) + D_800AC47C's writer set +
func_80041F90's own caller**.

## 1. The orchestrator runs BOTH walkers per tick

The per-tick orchestrator func_80042A78 (pass 45's cell) executes, in
order: `AC29C = 1`; jal func_8003E268 (pass 54's record-triple
consumer); jal func_80044F60 (the script interpreter); **jal
func_80044D2C at 0x80042A90** (walker B — the adder-slot
sum/emit); jal func_800451B4 (the AC394 - max(AC2B4, 0) compute);
`AC1DC = 1`; jal func_8003F198; jal func_8003E784; **jal func_80044B7C
at 0x80042AB8** (walker A — the adder-slot table build); then the
lw D_800AB26C compare and the double func_80030BEC block. Both
walkers are REACHED — the pass-52 "consumer not opened" residue
closes with no unreached machine (the lane's count stays FOUR, all
prior: pass 45's func_800312E4/31338, pass 41's walk, pass 52's
publisher chain, pass 54's func_8002B1C4).

## 2. Walker B — the sum and the gated emit (func_80044D2C)

Head: `D_800ABFB4 = 0` (the accumulator reset), a3 = 0, a2 =
**D_801703A2**, a1 = **D_80147530** (record 0 + 0x34 — the walk is
+0x34-RELATIVE), `t0 = lhu D_800AC3C4 & 0x20`.

Per record (func_80044D54, a1 = D_80147530 + k*0x8C):
- `lh record+0x60` (the +0x34-relative +0x2C — a per-record
  EVENT COUNTER): zero -> skip; `t0 == 0` -> skip; else
  **consume it (`sh zero -> record+0x60`)** and EMIT into the mirror:
  `lw record+0x34 -> mirror[k]+0x4` (**the adder slot's word**),
  `lhu record+0x38 -> mirror[k]+0x8`, `lhu record+0x86 ->
  mirror[k]+0xE`.
- Advance (func_80044D90): **`D_800ABFB4 += lh record+0x34`** — the
  SIGNED halfword of the adder slot accumulates EVERY record,
  emitted or not; a1/a2 += 0x8C/0x10; loop while a3 < 4.

So **D_800ABFB4 = the tick sum of the four records' adder values**,
and its reader (pass 55 census) is **func_80022BBC** (the metric
formatter, 0x80022BD8): `v1 = lw D_800ABFB4; v0 = v1 * 10` (the
shift-add x10), stored into the results record at sp+0x18 and
submitted through func_8002615C. The scoring loop closes: hold
budget drain (func_80041FCC accumulates D_8008AF0C[mode] per set
AC17C bit) -> walker B sums -> the results formatter publishes x10.
The emit leg is gated on **D_800AC3C4 & 0x20** — AC3C4 has FOUR lhu
readers (0x80042C04/0x80042D50/0x8004314C and walker B) and NO
named writer (bss-zero default would hold the emit leg closed;
residue — section 6).

## 3. Walker A — the table build, sort and re-rank (func_80044B7C)

Entry func_80044B7C: a1 = D_801474FC (record base), a2 =
**D_80144714** (a 4x8-byte RAM table), a3 = lw D_800AC17C, t0 = 3,
v1 = 1 (bit mask).

- **func_80044BA4** (per record k): `v0 = AC17C & (1 << k)`;
  SET -> **`lw v0 = record+0x34` at 0x80044BB0 (THE ADDER-SLOT
  READ)** and store it into the table slot; CLEAR -> store 0
  (func_80044BC0); either way `sh k -> slot+0x4`; a1 += 0x8C,
  v1 <<= 1, loop 4 records. So **D_80144714[k] = {word = the
  record's accumulated adder value (or 0), half = k}**.
- **func_80044BE4/44BF4/44C3C/44C44**: the bubble passes — t0 = 3
  down, comparing adjacent slots and SWAPPING when
  `slot[i].word < slot[i+1].word` (a DESCENDING sort by the adder
  value; the biggest accumulator surfaces to slot 0).
- **func_80044C44/44C88/44C9C**: the re-rank — walks the sorted
  slots and writes **D_80144794[record_idx] = {word = the sorted
  word, half = the rank counter}`** (the rank halfword counts the
  positions consumed; the exact dedup semantics and the one-slot
  boundary quirk are residue, section 6). The zero-init
  func_80044B4C (4 x {0,0}) is called by BOTH kill-alls
  (func_800447A8 at 0x80044878, func_80044950 at 0x80044A04) — the
  ranking resets when the attract restarts.
- **func_80044CE4/44D08**: the record walk — per record k, reads
  the table pair (t1 = D_80144794 + k*0x8 advancing): `sw
  slot.word -> mirror[k]+0x4` (ALWAYS), tests `AC17C >> k & 1`:
  SET -> `sh slot.half -> record+0x38` AND `-> mirror[k]+0x8`;
  CLEAR -> zeros in both (mirror stride 0x10, record stride 0x8C,
  4 records).

So **record+0x38 = the record's per-bit RANK halfword** (re-derived
each tick from the descending adder order), and the mirror's +0x4/+0x8
carry the ranked table values.

## 4. The mirror D_80170394 — five writers, two consumers

The mirror is a **4 x 0x10 packet family at D_80170394** (slot k =
D_80170394 + k*0x10; per slot: +0x0 word, +0x4 word, +0x8 halfword,
+0xA halfword, +0xE halfword):

- **+0x4 / +0x8**: walker A (the ranked table values) or walker B's
  emit (the adder word + record+0x38) — both write the same slots
  (order-dependent overlay, residue which wins observably).
- **+0x0 / +0xA / +0xE**: the SNAPSHOT **func_8004515C** (called from
  **func_80042C90** — the mode dispatcher's path, jal at 0x80042CB8):
  per record, `lhu record+0x3C (the credit) -> slot+0x0`,
  `lhu record+0x44 (the type) -> slot+0xA`,
  `lhu record+0x86 -> slot+0xE` (a0 = D_80147582 = record 0 + 0x86,
  strides 0x8C; the -0x4A/-0x42 relative reads).

Consumers:

1. **func_800464E8/4651C** (the type dispatch — three callers:
   func_80046304 via 0x800463C4, func_8004649C via 0x800464B8,
   func_80046CA0 via 0x80046CBC/0x80046CF0): reads
   `lhu slot+0xA` (the snapshot TYPE) and dispatches `type & 3`:
   0 -> func_80046568, 1 -> func_80046598, 2 -> func_800465CC,
   3 -> func_80046600 (a per-record state machine over the mirror).
2. **func_8004709C/470C4** (the OR combiner — one caller:
   func_80046304 at 0x800463C4): after func_80022D58(D_8002163C),
   ORs the four `slot+0x4` words together into a0 and stores
   **`D_800ABC2C = OR`** and **`D_800ABC34 = 4`**; then reads
   AC2F4, srl 16, jal func_8004712C. The ABC2C/ABC34 pair has no
   named reader in the census (write-only pair; residue).

## 5. D_800AC47C's writer set and func_80041F90's caller

**D_800AC47C — exactly FOUR stores** (the census is complete):

1. 0x800405AC `sh zero` — func_80040590 (the timeline-start
   fallthrough tail, pass 50's cell).
2. 0x80041FC0 `sh v0(=1)` — func_80041F90 itself (the done flag
   when the budget has drained).
3. 0x800447CC `sh zero` — func_800447A8 (kill-all).
4. 0x80044974 `sh zero` — func_80044950 (the kill-all family's
   second member).

Reader: func_80041F90's own gate (`lh; bnez -> exit`). So AC47C =
the drain-done latch: armed 0 by the timeline start and both
kill-alls, set 1 once by the drain's exhaustion, and consulted only
by the drain.

**func_80041F90's caller**: NOT a jal — the outcome reset
**func_80041F18 branches to it** (`beqz v0, func_80041F90` at
0x80041F34, v0 = `sltiu(ABE7C, 2)`): func_80041F18 decrements the
attract state timer D_800ABE7C and — while the PRE-decrement value
is >= 2 — diverts into the drain driver instead of re-arming
(the < 2 path stores the D_800AC124 timer-map pair into AC2B4/AC394,
zeros ABE94, sets ABFEC = 0x300, AC484, jals func_800477A8 and
enters func_80042054). func_80041F18's own entry chain:
func_80041ED0 (prologue + script select func_80022DE0(D_80021258) +
the ABE7C < 3 early-exit storing ABFEC = 0x300) is branched to from
the VICTORY region (`beqz v0, func_80041ED0` at 0x80041E50).

So the drain runs **while the outcome state's timer counts down from
its arm value**: each tick decrements ABE7C; once the timer is under
2 the state re-arms; in between, func_80041F90's budget drain (and
pass 52's adder loop inside func_80041FCC) runs per tick — the
whole scoring window is bounded by ABE7C's countdown.

## 6. Verified vs inferred

Verified (instruction-level): the orchestrator's call sequence with
both walker sites (0x80042A90, 0x80042AB8); walker B's full body
(the ABFB4 reset + sum arithmetic, the +0x60-relative event counter
gate and consume, the three-field emit with the exact mirror
offsets); walker A's table build (the lw 0x34($a1) adder read at
0x80044BB0, the {adder-or-0, k} slots, the descending bubble sort,
the D_80144794 re-rank writes, the +0x38 record store and the
mirror overlay); the kill-all zero-init calls (0x80044878,
0x80044A04); the mirror's three-writer geometry (+0x4/+0x8 overlay,
+0x0/+0xA/+0xE snapshot from func_80042C90's jal at 0x80042CB8);
the two mirror consumers (the type & 3 four-way dispatch with its
three callers; the four-word OR into D_800ABC2C + ABC34 = 4);
D_800ABFB4's reader func_80022BBC with the x10 shift-add; the
AC3C4 four-reader/no-named-writer census; the complete four-store
AC47C census; func_80041F90's branch-entry from func_80041F18 with
the ABE7C >= 2 condition and the < 2 re-arm path.

Inferred (flagged): the "rank" reading of D_80144794's halfword
(the write pattern is verified; the rank-vs-dedup distinction and
the one-slot boundary quirk at the walk's end are residue);
which of walker A/walker B's mirror writes wins observably (both
run per tick — the +0x4/+0x8 overlay order is the orchestrator's
call order, walker B FIRST then walker A, so walker A's values are
the last written); the event counter +0x60's producer (no named
writer found — like AC3C4, likely armed below the named census);
the "scoring metric" label for ABFB4 x10 (the chain is verified;
the intent label reads through the results screen); the ABC2C/ABC34
pair's consumer; the EU twin of the whole chain.

## 7. Next specific questions

1. The +0x60 event counter's producer (who arms
   record+0x60 = D_8014755C + k*0x8C — the emit leg's trigger).
2. D_800AC3C4's writer (the & 0x20 gate's arm — bss-zero would
   close the emit leg statically).
3. func_80046568/46598/465CC/46600 (the four type-dispatch arms of
   func_800464E8) — the mirror state machine's four behaviors.
4. D_800ABC2C/ABC34's consumer (the OR composite's reader — below
   the named census or computed-addressing).
5. The exact dedup/rank semantics of func_80044C44/44C88/44C9C
   (the slot boundary and the rank counting) — worth a focused
   decode if the attract-rank behavior ever matters for matching.
6. The EU twin chain (the standing sweep): the orchestrator twins,
   both walkers, the tables, the mirror at the EU VAs.
