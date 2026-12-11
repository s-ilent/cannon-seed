# R1 pass 53 — the demo-request machine: func_800246A8 is an
# EMPTY two-instruction stub (jr ra; nop — the pass-50 "per-bit call"
# does nothing), D_800AC17C has exactly five writers (the launcher
# consume-clear func_800239F4 &= ~(1<<s2) gated on AC404==0 with the
# AC164 decrement; the demo-start reset+arm pair in func_80042F18
# (= 0 then |= 0x9 with AC164 = 2); the record ARM func_800436B4
# |= 1<<a1; the kill-all func_800447A8 = 0), and the request machinery
# lives in a FOUR-RECORD stride-0x8C family at D_801474FC — type
# halfword at +0x44, pending countdown at +0x46 (armed 0xE = 14),
# credit at +0x3C, the adder slot at +0x34 (D_80147530), walked
# DESCENDING by the dispatcher func_80043464 (types 0-3 -> spawn gate
# func_80043604 / pending tick func_800436F4 / drained watchdog
# func_80043770 / no-op func_800437F8) and ASCENDING by the advancer
# func_80043290 (0 -> 3, 1 -> 2), with the per-record flag array
# D_800ABF6C and the pulse cell D_800AC404 closing the loop

Date: 2026-12-12 (window cron-202612120610, job 540513's twenty-ninth
fire, first item). Scope: g3_jp func_800246A8/24698, the demo-bit scan
func_80040798/407D4/407F8 and its callers (func_800406C4/40704/40758),
the D_801474FC record family and both 0x8C-strided walkers
(func_80043464/4348C/434B4/434D0/434E0/434F4/43504/43514/43528;
func_80043290/432E8/43300/4330C/43310), the type handlers
func_80043604/43658/43698/436B4/436E4/436F4/43730/43770/43788/437F0/
437F8, the launcher consume rows func_800239F4/23A84, the demo start
func_80042F18, the kill-all func_800447A8, the cells D_800AC17C /
D_800ABF6C / D_800AC404 / D_800AC164 / D_800AC49C / D_800AC4DC /
0x800AB9F8 (0x78C($gp)), and the full reference census over all of
them. Docs only; zero source, YAML, asm or oracle change; zero
renames; zero curated banks. EU untouched this pass (residue — see
section 6).

## The question this pass closes

Pass 50's next-question (1) / pass 52's residue: **func_800246A8 (the
demo-bit scan's per-bit call) + D_800AC17C's writers**.

## 1. func_800246A8 — the per-bit call is an EMPTY STUB

The label sits at 0x800246A8 inside row func_80024698's extent (after
that row's own epilogue) and its entire body is:

```
jr   $ra
nop
```

Two instructions, frame-less, no delay-slot work. The census finds
exactly two call sites in the image:

1. **The demo-bit scan** — jal at 0x800407F0 in func_800407D4, inside
   the WARP_CHU tail chain pass 50 mapped. The scan walks bit index
   s0 = 0..3 of D_800AC17C (`lw; srav s0; andi 1`), the `addiu s0, 1`
   rides the branch delay slot (so the index advances on EVERY bit,
   set or clear), and the jal fires only per SET bit — calling the
   stub for nothing. The loop-back lives in the fallthrough row
   func_800407F8 (`slti s0, 4; bnez -> func_800407D4`), so the pair
   is one logical loop over four bits.
2. **The record ARM** — jal at 0x800436DC in func_800436B4, executed
   right after the `AC17C |= (1 << a1)` store (section 3).

So the "one call per SET bit" pass 50 flagged has NO effect: the real
work of the scan tail is the damper store, the step-2 write and the
scene increment, all outside the call. The stub is best read as a
vestigial hook (a removed debug/spawn callback whose body the final
build emptied — the shape matches the neighbouring stub cluster
func_80024664/24698/24718/24720/24728/24730, six more `jr ra` rows in
the same band, several of which the mode-handler table also names).
The EU side differs structurally: g3org_eu keeps a REAL 0x30-byte row
at its own 0x800246A8 (different binary layout — in g3_eu the same
address lands mid-row inside func_80022B5C's extent), so the stub is
a JP-image fact; the per-machine EU comparison is the standing twin
sweep.

## 2. D_800AC17C — the request word and its five writers

Complete store census (every `sw` to the cell; the remaining thirteen
references are all loads):

1. **func_800239F4** (launcher row, 0x80023A70): read-modify-write
   `AC17C &= ~(1 << s2)` — the CONSUME-CLEAR. Full gate chain: mode
   match (s3 vs v0), `lh D_800AC02C >= 0`, `lh D_800AC164 != 0`, bit
   s2 of AC17C SET, and **lh D_800AC404 == 0** (the pulse cell — see
   section 4). When the per-record flag D_800ABF6C[s0>>1] reads 0 the
   tail also stores `AC164 = AC164 - 1` at 0x80023A80 (pass 52's
   launcher-row mode decrement; the ABF6C-set variant jumps to
   func_80023A84 instead).
2. **func_80042F18** (the demo start, 0x80042F50): `AC17C = 0` — the
   full reset, between the kill-all call (func_80044738) and the
   re-seed block (AC02C = 0x1D0, AC5A4 = 0x30, ABE7C = 0, AC494 = 0,
   AC43C = 0, AB9F8 = 0, AC404 = 0, ABE74 = 1, ABF94 = 0, ABE94 = 1).
3. **func_80042F18** again (0x80043010): `AC17C |= 0x9` — the
   demo-start ARM (bits 0 and 3), paired with `AC164 = 2` and the
   record-field increments of section 3.
4. **func_800436B4** (the record ARM, 0x800436D8):
   `AC17C |= (1 << a1)`.
5. **func_800447A8** (the kill-all initializer, 0x80044810):
   `AC17C = 0`, inside the twenty-cell zero sweep that also re-arms
   AC2B4 = 0x2710 and AC394 = 0x2710.

**Verdict: D_800AC17C is the four-bit demo-request word** — bits 0..3
map one-to-one onto the four records of section 3; armed by the demo
start (bits 0+3) and by the records' own spawn gate (any single bit),
cleared wholesale by the two resets, and consumed bit-by-bit by the
launcher row (which also decrements the mode index AC164 per
consumption).

The thirteen load sites, for the record: func_800237D4 and
func_80023BB8 (launcher row), func_8002DB50, func_80030C1C,
func_80034E64, func_8003F434, func_800407D4 (the scan), func_80041FCC
(the pass-52 adder), func_8004354C, func_80044514 (an `lhu` — the
only half-width read; noted as residue), func_80044B7C, func_80044C9C,
func_80046220, func_80046298.

## 3. The record family — four stride-0x8C records at D_801474FC

The walker prologue func_80043464 fixes the geometry:
`s1 = 3`, `s0 = D_801474FC + 0x1A4`, `s2 = D_801474FC + 0x1E8`.
Since 0x1A4 = 3 * 0x8C and 0x1E8 = 0x1A4 + 0x44, the family is:

- **record k base = D_801474FC + k*0x8C, k = 0..3**
  (record 0 = D_801474FC, 1 = D_80147588, 2 = D_80147614,
  3 = D_801476A0)
- **+0x44 = the TYPE halfword** (the dispatch command: 0/1/2/3)
- **+0x46 = the pending countdown** (armed to 0xE = 14)
- **+0x3C = the credit counter** (decremented by AC49C = 3 per arm)
- **+0x34 = the adder slot** (D_80147530 — func_80041FCC's per-set-bit
  accumulation target, pass 52)
- **+0x00 = the wipe field** (func_80044194's zero-wipe base, pass 52)

Per-record flag array **D_800ABF6C[k]** (four halfwords) and pulse
cell **D_800AC404** complete the state.

### 3a. The descending dispatcher func_80043464 (five callers)

Four iterations, k = 3, 2, 1, 0 (s0/s2 step -0x8C, s1 counts down,
loop while s1 >= 0 via func_80043528). Dispatch on `lh *s2` (the
+0x44 type): **0 -> func_80043604** (via func_800434D0), **1 ->
func_800436F4** (via func_800434E0), **2 -> func_80043770** (via
func_800434F4), **3 -> func_800437F8** (via func_80043504), anything
else -> func_80043514 (a printf debug branch through D_800213D8).
Callers (all in the attract band): func_80040590 (0x800405C4),
func_800405F0 (0x80040618), func_80040668 (0x800406AC), func_80040704
(0x80040740 — the demo-wait tick), func_80043380 (0x80043380 — the
tail of func_80043354, which runs when AC164 != 0; func_80042F18
calls func_80043354 between the kill-all and the arm).

### 3b. The four type handlers

- **Type 0 = the spawn gate** (func_80043604): stores 0 into
  D_800ABF6C[k]; if `lh D_800AC4DC == 2` the gate reads record fields
  0x24|0x28 (zero -> skip); otherwise the gate is `record.0x3C >=
  lh D_800AC49C` (the ROM-default 3): pass -> debit `0x3C -= AC49C`
  and, unless `0x78C($gp)` (= **0x800AB9F8**) reads 1, set
  D_800ABF6C[k] = 1; either way **fall through into the ARM**
  (func_800436B4, below) with the countdown init v0 = 0xE.
- **The ARM** (func_800436B4): `record.0x46 = 0xE` (14-tick pending
  countdown), `record.0x44 = 1` (type -> pending), `AC17C |= 1 << a1`
  — then the empty stub call. So a spawn-gate record ARMS ITS OWN
  REQUEST BIT and a 14-tick fuse.
- **Type 1 = the pending tick** (func_800436F4): `record.0x46--`;
  non-negative -> D_800ABF6C[k] = 1 (still live); wrapped (the
  0xFFFF test) -> func_80043730: `record.0x44 = 2` (type -> drained),
  **D_800AC164++** (the mode index — the writer pass 52 banked as
  "func_8004374C" is 0x8004374C, inside this row), D_800ABF6C[k] = 0.
- **Type 2 = the drained watchdog** (func_80043770/43788): scan
  D_800ABF6C[0..3]; ANY set flag -> exit (a request is still in
  flight elsewhere). All clear AND `record.0x3C >= AC49C` -> fire the
  pulse: **0x800AB9F8 = 1** and **D_800AC404 = 1**, then debit
  `0x3C -= AC49C`.
- **Type 3 = the no-op** (func_800437F8: `jr ra`).

### 3c. The ascending advancer func_80043290 (three callers)

The second strided walker: a0 counts 0..3, v1 starts at
D_80147540 (record 0 + 0x44) and strides **+0x8C** — i.e. it visits
the four TYPE fields ascending. Per record: type 0 -> **store 3**;
type 1 -> **store 2**; anything else untouched. Tail: AC5AC++ (the
wrap counter) and **D_800ABE94 = 0** (the scene counter reset).
Callers: the demo start func_80042F18 (0x80043028), func_80043278
(0x80043278), func_800433D4 (0x800433D4) — the two small attract
state rows.

### 3d. The demo-start wiring (func_80042F18's tail)

After the reset block and the func_80043354/func_80045B9C calls, when
func_80045B9C returns 3: `AC164 = 2`, ABE74 = 1, `AC17C |= 0x9`, and
**`lhu(D_80147540)++` and `lhu(D_801476E4)++`** — i.e. records 0 and
3's type fields each increment once — then jal func_80043290. Reading
through the advancer: a record sitting at 0 (fresh) goes 0 -> 1 ->
2 (watchdog), one sitting at 2 goes 2 -> 3 (no-op), one at 3 goes
3 -> 4 (the out-of-range printf branch). So the demo start both arms
request bits 0+3 directly and ADVANCES the two records' life-cycles
one step, with the advancer's 1 -> 2 promotion guaranteeing the
watchdog role for freshly-armed records.

### 3e. The demo-wait tick and the scan tail (the func_80040704 chain)

func_80040704 (the demo-wait state tick, called from func_800406C4's
tail at 0x800406EC): script select func_80022DE0(D_80020FF8);
**D_800ABE7C--**; while the state timer is still positive ->
func_80043464 (the records tick every attract tick); at zero ->
func_80040758: jal func_80023D78, `sh 1 -> D_800AC494` (the attract
gate ARM — pass 46's cell), `AC43C++`, -> the scan func_80040798:
clock gate `lhu D_800AC16C >= 0x152` (else epilogue exit), damper
`sh 2 -> D_800ABE74`, s0 = 0, then the four-bit scan of section 1
(empty stub per set bit), then the always-advance tail: `AC43C = 2`
(the pass-50 step-2 write), `D_800ABE94++` (next scene), jal
func_80044AC0, jal func_80040934.

## 4. The pulse cell D_800AC404 and the flag array D_800ABF6C

**D_800AC404** (census): writers — 0x800239C8 (launcher row
func_80023930's region, `sh s4`), func_80042F18 (= 0, the demo-start
reset), **func_800431D8** (= 1, preceded by `ABFEC = 0x30B` and
followed by jal func_80045054(0x3F) — a second, direct fire path in
the attract band), **func_80043788** (= 1, the type-2 watchdog's
all-drained fire); readers — func_80023968, func_800239F4 (the
launcher consume gate: the consume-clear refuses while the pulse is
hot). **D_800ABF6C[k]**: set 1 per tick while a type-1 countdown runs
(func_800436F4 non-wrap path), set 1 by the spawn gate's credit debit
(func_80043698), cleared by the spawn-gate head (func_80043604) and
at countdown wrap (func_80043730); read by the launcher consume
(func_800239F4 selects the AC164-decrement variant when 0) and by the
type-2 watchdog's all-clear scan. **0x800AB9F8** (0x78C($gp)): set 1
by the watchdog fire, zeroed by the demo-start reset and the
launcher-row AC404 writer's block (0x80042F8C); read by the spawn
gate (skips the flag-set when hot).

## 5. Verified vs inferred

Verified (instruction-level): func_800246A8's two-instruction body and
the exact two call sites (0x800407F0 scan, 0x800436DC arm) plus the
g3org_eu/g3_eu layout facts; the five-store AC17C census and every
site's gate chain (including func_800239F4's AC404 gate and the
0x80023A80 AC164 decrement); the record geometry (0x1A4 = 3*0x8C,
0x1E8 = +0x44) and all four type handlers instruction-by-instruction
(spawn-gate threshold AC49C, debit, AB9F8 skip, arm v0 = 0xE; the
0x46 decrement and wrap -> AC164++ / ABF6C = 0; the watchdog's
any-flag exit and the AB9F8+AC404 fire); the advancer's 0 -> 3 and
1 -> 2 promotion and its ABE94 reset; the demo-start tail's +1s,
|= 0x9, AC164 = 2 and advancer call; the func_80040704 chain
(ABE7C--, walker, AC494 arm, AC16C >= 0x152 gate, damper 2, scan,
AC43C = 2, ABE94++, the two tail calls); the AC404/ABF6C/AB9F8
censuses.

Inferred (flagged): the "demo-request" reading of the whole machine
(the bit mapping, the 14-tick fuse and the pulse wiring are
verified; the label reads through the attract state names); the type
life-cycle reading of +0x44 (0 fresh -> 1 pending -> 2 drained -> 3
no-op; the producer of a LEGITIMATE type 3 and the meaning of the
out-of-range dispatch are open); the demo-start +1s' intent (the
advancer-ordering argument in 3d is the inferred part); whether the
empty stub ever had a body in a sibling build (the six-stub cluster
observation is suggestive, not proof); func_80044514's half-width
AC17C read; the EU twin machine as a whole.

## 6. Next specific questions

1. The launcher consume's full context: func_800239F4's caller chain
   (the row's head func_80022AFC is pass 50's launcher) — which
   states invoke the consume, and what AC164's decrement selects
   downstream (pass 50's D_8008B1A8 row-selector link).
2. The type-3 producer: is there a path that legitimately parks a
   record at +0x44 = 3, or does the advancer's 0 -> 3 promotion make
   3 the terminal state (with the out-of-range 4+ only reachable via
   repeated demo starts)?
3. The +0x34 adder slot's consumer (pass 52's open question — who
   READS D_80147530 + k*0x8C; the adder and the wipe are both banked,
   the reader is not).
4. func_800431D8's direct AC404 fire path: which attract state it
   serves (ABFEC = 0x30B + func_80045054(0x3F)) and how it
   interleaves with the watchdog fire.
5. func_80044514's `lhu D_800AC17C` — half-width read of a word cell;
   confirm the low-half interpretation against its caller context.
6. The EU twin of the whole machine (the standing sweep): the record
   base, the walkers, the stub cluster and the five writers at the
   EU VAs.
