# R1 pass 137 — THE THIRD CHANNEL IS THE SLAVE-SCREEN ASSIGNMENT
# QUEUE: the 12-way dispatcher's arms, the SLAVE_* request vocabulary,
# the AC5AC phase counter's complete map, the AC40C zero-writer
# upgrade, and the AC0B4 lifecycle census

Follows pass 136 (the beat cells).  Closes pass 136's Next (3) — "the
third channel D_800CCFE4's protocol: resolve the strings its ~12
callers in the 0x80046xxx-0x80047xxx band dispatch" — and Next (4)'s
AC5AC leg, and upgrades Next (1) (the AC40C writer hunt) and Next (2)
(the AC0B4 lifecycle) with byte-complete censuses.  Banked tool:
scripts/pass137_third_channel.py (read-only, exit 0, 118 facts;
sections A the dispatcher, B the third channel, C AC5AC, D the AC40C
hunt, E the AC0B4 census + the expiry trio).

ORACLE SURFACE NOTE (this window differs from passes 133-136): the
oracle came UP disc-free at open — the double-rehydrate order law
(first baseline_audit 0/8 MISMATCH woven-era, re-run rehydrate
restored the extract twins) — and the window spent it on **L1, the
guarded-toolchain attestation re-run: 8/8 GREEN at 6438d40b** (the
first post-CI/toolchain-merge full retail verify; see TASKS.md
2026-12-24).  This pass is still docs-only research (no C/asm/yaml
edits), but the census ran on a witnessed-8/8 host instead of the
woven-era rollback.  Links 404 day ~68.

## 1. The 12-way dispatcher func_80046304 = the slave-screen
## assignment machine (and who runs it)

func_80046304 (g3_jp 0x80046304, 0x100 bytes) is the 12-way display
dispatcher pass 62 met from the consumer side: `lbu a1, AC044` (the
ABFEC mirror, pass 62 §3 — published per master-loop tick by
func_80044514, whose ONLY caller is the master loop func_80042C90 at
0x80042CB0) → bound `sltu 0xB < a1` → error tail func_80046404 →
`jr jtbl_8002158C[key]`.  The jtbl's 12 entries: key 0 →
func_80046414 (the common tail, a plain return — mode 0 sends
nothing); keys 1..11 → eleven 0x10-byte arm rows inside the
dispatcher's own body (0x80046340..0x800463F4), each `jal`ing ONE
third-channel-band function and jumping back to the common tail.

THE CALLER (one, exact): **func_80022FE4 at 0x80022FEC** — the
scene/level INIT (pass 136's third builder consumer, the function
that also drives the pass-6 comm-buffer consumer func_8002DFD8 and
the func_8002F200 SUSPEND-getter arm).  So the dispatcher runs ONCE
PER SCENE/LEVEL INIT, not per tick: each time a scene starts, the
current display mode (the AC044 mirror of the latest ABFEC store)
selects which SLAVE_* request the INIT enqueues.

## 2. The third channel's protocol (Next (3) closes)

The eleven arm callees are exactly the ~12 callers pass 136 found in
the 0x80046xxx-0x80047xxx band, and each one is a single-string
sender: `jal func_80022D58(D_800215xx)` — the D_800CCFE4 builder
(the scene-queue twin) with a0 = one constant name.  The full
request vocabulary (g3_jp dlabels; builder caller → string):

| key | arm VA | callee | string | its own side conditions |
|---|---|---|---|---|
| 1 | 0x80046340 | func_80046424 @0x80046434 | D_800215BC "SLAVE_CLR_MSG_BOARD" | none |
| 2 | 0x80046350 | func_8004646C @0x8004647C | D_800215D0 "SLAVE_TAKEOFF" | ONLY when AC5AC == 4 (lh @0x80046354, ori 4, bne) |
| 3 | 0x80046374 | func_8004649C @0x800464AC | D_800215E4 "SLAVE_ENTRY" | none |
| 4 | 0x80046384 | func_80046CA0 @0x80046CB0 | D_800215F0 "SLAVE_MISSION" | none |
| 5 | 0x80046394 | func_80046E48 @0x80046E58 | D_80021610 "SLAVE_MISSION" | none (dead arm: mode 5 never written) |
| 6 | 0x800463A4 | func_80046F38 @0x80046F48 | D_80021620 "SLAVE_TITLE" | none (dead arm: mode 6 never written) |
| 7 | 0x800463B4 | func_80046FD0 @0x80046FE0 | D_8002162C "SLAVE_ENDING" | none |
| 8 | 0x800463C4 | func_8004709C @0x800470AC | D_8002163C "SLAVE_DEAD" | none |
| 9 | 0x800463D4 | func_800475B0 @0x800475C0 | D_8002164C "SLAVE_ENDING" | none |
| 10 | 0x800463E4 | func_80047694 @0x800476A4 | D_8002165C "SLAVE_DEAD" | none |
| 11 | 0x800463F4 | func_80046CD4 @0x80046CE4 | D_80021600 "SLAVE_TITLE" | none |

Eleven send sites, NINE distinct names (MISSION/TITLE/ENDING/DEAD
each sent from two different keys).  **D_800CCFE4 = the
SLAVE-screen request queue**: the strings are pass 59/62's SLAVE_*
display-mode names verbatim, and the builder is the same twin shape
as the scene queue — `strcat(buf, "SLAVE_x"); strcat(buf, " ")` —
so the requests enqueue space-separated into D_800CCFE4 exactly like
the scene names do.  (g3_eu builder func_80022DB8 11 sites,
g3org_jp func_800236CC 11, g3org_eu func_800236E4 11, mainmenu_eu
func_8003732C 11, mainmenu_jp func_80037388 4 — the menu wires only
four keys; the boots have no builders.)

## 3. THE MODES-5/6 MYSTERY RESOLVES (pass 62's verdict reframed)

Pass 62 proved no ABFEC writer ever produces low byte 5
(SLAVE_MISSION) or 6 (SLAVE_TITLE) and called the modes statically
unreachable.  The dispatcher shows WHY they still exist: the
MISSION/TITLE slave screens are assigned THROUGH THE THIRD CHANNEL
(key 4's and key 11's sends are live: TAKEOFF-active scenes request
SLAVE_MISSION, DEPATURE-active scenes request SLAVE_TITLE), not
through ABFEC stores.  The ABFEC mode word and the slave-screen
assignment are two separate planes that share a name vocabulary;
keys 5/6 (and their arms) are the vestigial direct mode path.  The
drain consumer that applies the requests stays behind the handoff
(pass 135's dispatcher-gap class) — it is the presumptive writer of
the slave-screen state, OPEN.

## 4. D_800AC5AC — the complete reference map (Next (4) closes)

26 symbolic refs, ZERO gp-form (0xBC4($gp) sweep empty).  The
complete classified set (g3_jp):

WRITERS (11 sites, every value provenance traced):
- `ori 1` — func_80043800 @0x80043814 (the attract-arm entry stub,
  pass 62's site) AND func_80043FAC @0x80043FB0 (the ABE7C ending
  countdown's expiry arm: func_80043F70 tests the AC294 ring frame
  count < 0x141E, func_80043F80 ticks ABE7C down, and on expiry the
  fall-through sets AC5AC = 1 + clears ABE94 — the attract cycle's
  RESTART).
- `ori 2` — func_80043FD4 @0x80043FDC (the state-drain family's
  second phase stamp).
- `ori 3` — func_800235E0 @0x80023634 (the launcher TAKEOFF arm,
  pass 62's site).
- `+= 1` (lhu/addiu 1/sh) — SEVEN increment families: func_800246B0
  (0x800246B4/C4), func_800246D0 (0x800246F4/704), func_80041F18
  (0x80041F48/74), func_8004235C (0x80042398/AC), func_80042984
  (0x80042988/A4), func_800429B8 (0x800429FC/A0C — INIT_SEQUENCE,
  pass 136's "AC5AC += 1"), func_80043310 (0x8004332C/40).  The
  attract counter advances one step per phase arm.
- `0` — func_80044108 @0x8004411C (the kill-all reset, pass 62's
  site).

READERS (10 sites): the master loop func_80042C90 (lhu @0x80042CCC —
pass 90's loop reads the attract phase); the walk/launcher band lh
five (func_80022F24 @0x80022FB0, func_800233E8 @0x800233EC,
func_8002377C @0x80023780, func_800237F8 @0x8002382C, func_800238C4
@0x800238E8 — the demo-request machine gates on the phase); the six
increment lhu halves; and **the dispatcher's key-2 gate lh
@0x80046354 (== 4)** — the only conditional send in the whole
request table: mode-2 (WINDOW_MGR) scenes send SLAVE_TAKEOFF only
when the attract counter has reached phase 4.

Semantic carrier: AC5AC = the ATTRACT/DEMO PHASE COUNTER — armed 1
at attract-arm entry (and re-armed 1 on the ending countdown's
expiry), advanced +1 by each sequence/phase arm (INIT_SEQUENCE
included), set 3 by the launcher TAKEOFF, reset 0 by kill-all,
compared == 4 by the one gated request arm, and polled by the
master loop and the demo-request walkers.  The pass-124/125 profile
mapping reduces to this: the cell is the phase key the request
machine and the walkers dispatch on, not a low-band record index
(the low-band banks D_800100B8/D_800105F0 are untouched by it —
zero cross-references in the census).

## 5. D_800AC40C — the writer hunt upgrades to byte-complete (Next (1))

All four surfaces, all five game modules with banked twins, ZERO
hits:
- symbolic: 1 ref in g3_jp (the BUNKI gate's `lw` @0x80040B00, pass
  136) — no store anywhere;
- gp-form: 0xA24($gp) sweep empty (g3_jp anchor 0x800AB9E8);
- raw words: 317,399 .word rows decoded as insns across the whole
  tree; lui/lo pairs landing on the cell (g3_jp hi 0x800B lo -15348;
  g3_eu 0x800ACC5C hi 0x800B lo -13220; g3org_jp 0x800B9340 hi
  0x800C lo -27840; g3org_eu 0x800B9B54; mainmenu_jp 0x800CA484;
  mainmenu_eu 0x800CAD58) and raw gp-form stores (offsets 0xA24 /
  0xA24 / 0xBC0 / 0x110C / 0x1198 where anchors banked): ZERO
  stores, ZERO loads;
- absolute pointer words equal to the cell: ZERO in every module.

The outcome cell has no producer in ANY addressable form in the
carved corpus — the write is behind the handoff, now verified across
carved AND raw-word surfaces (the dispatcher-gap class, same as the
queue drains).  Whatever code writes it also never materializes an
addressable reference in the image words we can see; it must be
reached by a base register arithmetic outside the lui/lo/gp forms
(the handoff blob's own addressing), OPEN with the rest of the gap
band.

## 6. D_800AC0B4 — the lifecycle census closes (Next (2))

7 symbolic refs, zero gp-form (0x6CC($gp) empty).  Complete writer
classification:

| function | VA | op | value | role |
|---|---|---|---|---|
| func_8002451C | 0x8002453C | sh | 0 | the get_game_info(0xE) arm: probe zero → clear the AC0B4/AC2BC/AC584 trio |
| func_80024558 | 0x8002455C | sh | -1 | the same arm's nonzero branch: arm the trio to 0xFFFF (entered by `bnez` @0x80024530; the AC2BC store @0x80024564 confirms the trio walk) |
| func_800318EC | 0x800318F8 | sh | state | the walk-side entity stamp (entered by `bltz` @0x800318C0; then `sltu a0 = preset > 0` + jal func_80034E0C((preset>0)*2)) — the beat-live value SOURCE is the walk band's own state |
| func_8004053C | 0x80040574 | sh | 0 | the INIT_HASSHIN step's probe-zero clear |
| func_80044738 | 0x80044794 | sh | 0 | the WAIT_STEP0 reset (pass 136's clearer) |
| func_800448E0 | 0x8004493C | sh | 0 | the second reset block |
| func_80040AD4 | 0x80040B14 | lh | read | the BUNKI gate's beat-live poll |

THERE IS NO CARVED BEAT-END CLEARER: the walk side only STAMPS
AC0B4 (func_800318EC); every zero-store is an init/reset arm, and
the beat's completion signal is AC40C (written behind the handoff).
The attract script's fail route (AC0B4 == 0) therefore fires when
the walk-side entity has stopped stamping the cell AND the reset
family has cleared it — the lifecycle is reset-block-driven, not
beat-event-driven.

And func_80023BB8's post-expiry gp-writes (Next (2)'s second half):
re-confirmed at insn level — the expiry block's trio cycle writes
`sw s4 → 0x0($gp)/0xC($gp)` @0x80023C4C/C50 (the movie-gate trio
{gate, D_800AB278, D_800AB27C}, pass 99 §8) behind the AC59C == 0
gate @0x80023C0C and the AC17C bit test @0x80023BF0 — those gp
targets are the STR-movie parking cells, NOT beat cells; the beat
and the movie machinery only share the one-shot AC59C delay.

## 7. Verified vs inferred; Next

VERIFIED (insn/census level): the dispatcher's key chain and single
INIT caller; all 12 jtbl entries and 11 arm rows with their jal
targets; all 11 send sites' string constants (dlabel-resolved); the
key-2 gate (AC5AC == 4); AC5AC's 26 refs with the 11 writer
provenances and 10 readers; the three writer-fragment entries
(0x80043F80 beqz / 0x80024530 bnez / 0x800318C0 bltz); AC40C's zero
across symbolic + gp + 317,399 raw words + pointer words in five
modules; AC0B4's 7-site classification; the trio-cycle targets.

INFERRED (labeled): the SLAVE_* strings as slave-screen requests
applied by the handoff consumer (the queue-shape + name-vocabulary
evidence is verified; the apply step is behind the gap); the
phase-per-arm reading of AC5AC's increments; the vestigial-direct-
path reading of arms 5/6.

NEXT: (1) the third channel's twin request queues in the other game
modules (g3_eu func_80022DB8's 11 sites resolve at their own
shifts — expected same vocabulary); (2) the handoff consumer's
gap-band sweep for the D_800CCFE4/AC40C producers (the runbook
disc-return item, unchanged); (3) func_80022FE4's full INIT-order
map (what runs before/after the dispatcher — the scene INIT's
program); (4) the demo-request walkers' phase gates (the five lh
readers in the launcher band); (5) links return → fresh-set FIRST,
then Phase A/B (the ladder CLOSED — C owner-gated); (6) the standing
fresh-set request (day ~68).
