# R1 pass 58 — the launcher consume's caller chain closes with a
# FIFTH statically-unreached machine: the whole attract-launch state
# machine (0x8002370C..0x80023D48 — the ABE4C-countdown-gated, 0x70-
# frame function whose interior labels are func_8002375C..func_80023D48,
# including the launcher consume func_800239F4 and its disarm tail
# func_80023A84) has ZERO entries in every dispatch form (no jal/j/
# branch/fallthrough, no data-table word in any format, none of the
# three jalr vector families carries it), so pass 53's AC17C writer
# census is AMENDED (the consume-clear is inside an unreached machine:
# the REACHED writer set = FOUR); AC164 = the demo-request count and
# the D_8008AF0C mode index; AC4F4 = the mode-dispatch terminate flag
# (reader func_80042C90's loop check, writers = the unreached launcher
# plus the REACHED func_80043FAC expired-timer tail); and func_80042C90
# decodes in full as the attract mode-dispatch LOOP (10-call per-
# iteration block, the D_8008AF1C[AC5AC & 7] handler jalr, the post-
# ticks, the 12-mode display, the AC4F4 terminate, the stream-reset
# exit), with the vector's contents dumped and slot 5 = the attract
# STATE machine func_80043828 (the 8-way ABE94 walk, arm 7 -> the
# AC5AC/ABE94/AC4F4 advance tail)

Date: 2026-12-12 (window cron-202612121410, job 540513's thirtieth
fire, third item). Scope: g3_jp the launcher machine and its consume
(func_800239F4/23A84), the AC164 writer/reader census, the AC4F4
flag, the mode-dispatch loop func_80042C90 in full, the handler
vector D_8008AF1C's data contents, the attract state machine
func_80043828 (jtbl_80021418) and the func_80043EEC/43F3C/43F4C/
43F80/43FAC advance chain, the exit call func_8002AD24, and the
reachability proof for the unreached machine (jal/j/branch scans,
the data-segment word scan in both hex and symbol form, the three
jalr vector families D_8008AF1C/D_8008A2F4/the step tables).
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 53's next-question (1) (restated as pass 55/56/57's Next (3)):
**the launcher consume's full caller chain (who invokes
func_800239F4's row per state) + the AC164 decrement's downstream
meaning**.

## 1. The launcher machine — one unreached function

The walk is not a set of helpers: it is ONE function spanning
**0x8002370C..0x80023D48** (prologue at 0x80023714, 0x70-byte frame
saving ra/fp/s7..s0, shared epilogue func_80023D48). Its head gates
on **D_800ABE4C** (`lh; nonzero -> decrement + exit` — a countdown
the launcher consumes one tick per call), and both kill-alls RE-ARM
that countdown to **0x3C = 60** (0x800448A8, 0x80044A48) — the
launcher is intended to be locked out for 60 ticks after each
attract restart.

**Reachability proof (the pass's core result)**: the range has zero
entries in every dispatch form —

1. no `jal`/`j` whose target lands in [0x8002370C, 0x80023D48]
   (full instruction-level scan of every g3_jp asm file);
2. no cross-file or out-of-range branch into the range (the
   preceding block ends `jr ra` at 0x80023708, so no fallthrough);
3. no data-segment word in the range in EITHER form (raw hex
   `0x80023xxx` or symbol `.word func_80023xxx`) — the scan covered
   every g3_jp data file including all jump tables;
4. none of the three jalr dispatch families can carry it: the mode
   vector **D_8008AF1C** (dumped: {func_800246B0, func_800246D0,
   func_80042E10, func_800429B8, func_80042A20, func_80043828,
   func_80042E08, func_80042E08}), the 256-way record-type table
   D_8008A2F4 (256 entries scanned), and the scene-step tables
   (whose chunks live in the 0x80040xxx band).

This is the lane's **FIFTH statically-unreached machine** (after
pass 45's func_800312E4/31338, pass 41's walk, pass 52's ROM-default
publisher chain, pass 54's func_8002B1C4) — and it is by far the
largest (~0x640 bytes of attract logic).

**The pass-53 amendment**: pass 53 counted "launcher consume-clear
func_800239F4" among D_800AC17C's five writers. The consume-clear
lives INSIDE this unreached machine — the REACHED AC17C writer set
is FOUR (the demo-start reset func_80042F18 = 0, the demo-start arm
|= 0x9, the record ARM func_800436B4 |= 1<<a1, the kill-all = 0).

## 2. The machine's body — the attract-launch state machine

Per record (s0 = index 0..3, s1 = &substate, s2 = the AC17C bit,
s3/s4/s5 = the input triple):

- **func_800237F8/238C4 (the entry gates)**: jal func_80045B9C and
  func_80045C10 (the input getters; results compared against s4/s2
  — the expected button state), the AC5AC mode tests (== 2 / == 5),
  and the per-bit branch func_800237D4 (`AC17C >> s2 & 1` set ->
  the launch attempt).
- **func_80023930/2398C (the per-record stages)**: substate 0 ->
  guard D_80071790[s0] == 0 AND AC404 == 0, jal func_80029FC0(0xA)
  (the script note-on, pass 15's executor), substate += 3;
  substate 3 -> guard ABF6C[s0] == 0, jal func_80029FC0(0x34), SET
  the AC404 pulse, substate += 3 (bounded < 7).
- **func_800239F4 (the LAUNCHER CONSUME, the mode-0x10 stage)**:
  gates = the mode match (`s3 == 0x10`), `AC02C >= 0` (the credit
  gate), **AC164 != 0** (zero -> func_80023D24, see below), the bit
  test (`AC17C >> s2 & 1 == s4`), **AC404 == 0** (the pulse clear);
  the consume = `AC17C &= ~(s4 << s2)`; **AC164-- ONLY when
  ABF6C[s0] == 0** (the per-record flag marks already-counted
  records); then the disarm tail func_80023A84 — zeroes
  record+0x44/+0x46 (pass 56's refinement), jal func_80029FC0(0x35),
  and `sh 0x1E -> D_80071790[s0]` (the 30-tick per-record cooldown,
  decremented on EVERY walk exit via func_80023AB0).
- **func_80023D24 (the AC164 == 0 path)**: `sh 1 -> D_800AC4F4` +
  jal func_80029FC0(0x35) — the no-more-demo-requests response that
  TERMINATES the mode-dispatch loop (section 4).

## 3. AC164 — the demo-request count and the adder mode index

Complete census: **writers** = func_80042F18 (= 0, the demo-start
reset; TWO stores — 0x80042F58 sh zero and 0x80042FFC sh v0, both
inside the demo-start body), the record-ARM wrap (0x8004374C sh v1,
func_800436F4's region — pass 53's countdown wrap ++), the kill-all
(0x80044820 sh zero), func_80022F24 (0x80022FD0 sh a0, the results
band), and the unreached launcher's decrement (0x80023A80). **The
only live DECREMENTER is inside the unreached machine** — in the
reached image AC164 is armed/cleared/reset but never spent.
**Readers** (17 sites): the drain's adder index (func_80041FFC —
`D_8008AF0C[AC164]`, pass 52: AC164 indexes the per-mode adder
values {0,60,30,20,15,12,10,0}), the launcher machine itself, the
attract-state ticks (0x80042E64, 0x8004318C, 0x80043358/433A0, the
watchdog band 0x80043738), the results band (func_80022BBC
0x80022C48, func_80022CB0 0x80022CC4, 0x8003A514/3A5B0/3A9F4/
3B290/3B9F0/3CC00), the pool band (0x80034E2C, 0x80035394/35550),
and the stream region (0x80030F18/30F60/31040/31380). So AC164 is
BOTH the demo-request count AND the D_8008AF0C row selector — the
two readings are consistent (the count runs 0..6 over the same
small domain as the mode table).

## 4. AC4F4 — the mode-dispatch terminate flag

**Reader**: func_80042C90's loop check (`lh AC4F4; != 1 -> loop
back to the dispatch head`). **Writers**: the unreached launcher's
three sites (func_8002366C sh v0 — an exit tail that converges into
the shared epilogue, func_80023D14 sh 1, func_80023D24 sh 1) and
**func_80043FAC** — the REACHED advance tail (v0 = 1 on the
`ABE7C < 0` expired path, reached via vector slot 5: func_80043828
-> jtbl_80021418 arm 7 (0x80043918) -> jal func_80043EEC -> the
three j-sites (0x80043F34/43F44/43F68) -> func_80043F80's timer
tail (`sh ABE7C; bgez skip; ori v0, 1`) -> func_80043FAC:
`AC5AC = 1, ABE94 = 0, AC4F4 = 1`). So the mode-dispatch loop
terminates when the attract state's timer expires — the launcher
machine would have terminated it the same way (and fired script
0x35) had it ever been wired in.

## 5. func_80042C90 — the attract mode-dispatch loop in full

Per iteration: jal func_80022E24 (the script select), func_80024718,
**func_80044294** (the record FILL, pass 56), func_800444B0,
**func_80044514** (the 14-cell snapshot, pass 56),
**func_8004515C** (the mirror snapshot, pass 55), func_800450C4
(the & 0x20 once-latch tick, pass 15); then the mode handler
**`jalr` over D_8008AF1C[AC5AC & 7]** (the vector's contents
dumped in section 1 — slots 6/7 share func_80042E08); then the
post-ticks func_8004450C, func_800450EC, func_80042D4C (the & 1
tick), func_80024720, func_80024728; then **func_80022FE4** (the
12-mode display dispatcher, pass 57); then the AC4F4 terminate
check; on exit **func_8002AD24** = jal func_8002A29C (the stream
reset) + func_8005FA0C(9, 0, 0) (command 9) — the mode-transition
release. Pass 45/55's partial views of this function (the
func_8004515C call at 0x80042CB8) fold into this full body.

**func_80043828 (vector slot 5, mode 5) = the attract STATE
machine**: mirrors ABEDC (&= ~0x20), ABEA4 -> ABE9C, AC56C ->
ABFBC, then the 8-way walk over **ABE94** via jtbl_80021418
(arms 0x800438A8..0x80043918: jal func_80043930 / func_80043B5C /
func_80043BDC / func_80043C68 / func_80043CFC / ... / arm 7 jal
func_80043EEC) — the per-state behavior table behind the attract
timeline.

## 6. Verified vs inferred

Verified (instruction-level + data dumps): the launcher machine's
extent and prologue; the ABE4C gate + the kill-alls' 0x3C re-arms;
the zero-entry proof across all dispatch forms (jal/j/branch scans,
the data-word scan in both forms, the three jalr families with the
vector's eight words and the 256-entry type table dumped); the
consume's five gates and the nor/and consume arithmetic; the AC164
conditional decrement (ABF6C[s0] == 0 only); the disarm tail's
stores and script fires (0xA/0x34/0x35); the D_80071790[s0]
cooldown set 0x1E and the every-exit decrement; the AC164 writer
set (six sites, two inside func_80042F18) and the 17-reader census;
the AC4F4 reader/writer set; func_80042C90's complete call block
with the jalr and the terminate check; the D_8008AF1C vector dump;
func_80043828's head mirrors and its 8-way table; the
func_80043EEC->43F80->43FAC advance chain; func_8002AD24's exit
body.

Inferred (flagged): the "demo-request count" label for AC164 (the
writer/reader shape and the launcher's consume are verified; the
label reads through the unreached machine's intent); the input
getters func_80045B9C/45C10's exact button semantics (the
comparison shape is verified; the mask reading is inferred); why
the launcher is unwired (a disabled feature — the scripts, cells
and cooldowns all exist; the wiring absence is the fact, the intent
is inference); the launcher's substate walk mapping to demo
playback (the stages fire exactly one note-on per substate step;
the playback reading is inferred from the 0x35/0x34/0xA sequence).

## 7. Next specific questions

1. func_80043828's eight state arms in full (func_80043930/43B5C/
   43BDC/43C68/43CFC and the rest — the attract per-state behaviors;
   the timeline's second dispatcher alongside pass 50's scene rows).
2. func_80045B9C/45C10 (the input getters — the mask semantics).
3. The func_80043EEC->43F80 chain's full body (what the three j-sites
   compute before the timer tail).
4. func_80042F18's second AC164 store (0x80042FFC's value — the
   demo-start's count re-arm) and its AC02C/AC5A4 companions.
5. The EU twin (the standing sweep): the launcher machine's EU
   address, the vector contents, the 12-mode display's EU twins.
6. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
