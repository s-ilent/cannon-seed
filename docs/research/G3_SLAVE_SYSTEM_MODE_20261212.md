# R1 pass 59 — the 12-way display dispatcher is the SLAVE BOARD's
# system_mode handler table, NAME-COMPLETE: the bounds printf reads
# "Invalid system_mode = 0x%x (in slave)\n" and every mode 1..11 fires
# a SLAVE_* script note-on (CLR_MSG_BOARD / WINDOW_MGR / ENTRY /
# TAKEOFF / MISSION / TITLE / GAMEOVER / RANKING / ENDING / DEAD /
# DEPATURE sic) through func_80022D58's name-keyed executor; arms 1/2
# decoded (arm 1 = note-on only; arm 2 = note-on + the AC3C4-gated
# window painter func_80047744, the "ninth reader outside the table"
# of pass 57), arms 5/6/7/9/10 RECLASSIFIED from bare raw readers to
# note-on + one/two-stage AC3C4-gated fixed-sprite painter chains,
# arm 6 jals arm 2's body unconditionally, and the painter pre-gate
# func_800477A8 feeds a LIVE cell: D_800AC15C = clamp(lh AC484, 0,
# 10000) / 100 — one writer, read by the painters AND by the results
# formatter func_80022BBC; the stub quartet func_8004644C/46454/4645C/
# 46464 is fully unreferenced

Date: 2026-12-12 (window cron-202612122210, job 540513's thirty-first
fire, first item). Scope: g3_jp the system_mode dispatcher arms 1/2
(func_80046424/4646C), the window painter func_80047744 and its
pre-gate func_800477A8 (with the splat-continuation labels
func_800477C8/477D0/477E0/477F8), the SLAVE_* string block
0x800215BC..0x8002165C, the five raw-reader arms' full bodies
(func_80046E48/46F38/46FD0/475B0/47694 + their stage painters
46EA8/46EF0/46F84/47038/47060/47080/475FC/47624/476F4/4771C), the
func_80047020 bridge, the stub quartet, the AC15C/AC484 censuses,
and the func_80022BBC results-band reader.
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 57's next-question (1): **func_80046424 and func_8004646C (the
12-way table's undecoded arms 1/2; 4646C is AC5AC-gated)** — and in
doing so it re-classifies the five "raw AC3C4 reader" arms and names
every mode.

## 1. The band names itself: system_mode on the slave board

The dispatcher's bounds-fail string **D_80021564 = "Invalid
system_mode = 0x%x (in slave)\n"** — func_80046304 is the SLAVE
BOARD's system_mode handler table (the arcade cabinet's slave-CPU
window/entry/takeoff/departure machinery carried into the PSX port),
keyed by the low byte of the ABFEC mirror D_800AC044 (pass 56/57).
Every non-zero arm opens with a script note-on through func_80022D58
whose argument is the SCRIPT NAME STRING — the note-on system is
name-keyed, and the block 0x800215BC..0x8002165C holds one name per
mode:

| key | string | arm body |
|---|---|---|
| 0 | — | plain return (the func_80046414 epilogue) |
| 1 | SLAVE_CLR_MSG_BOARD | note-on only (func_80046424) |
| 2 | SLAVE_WINDOW_MGR | note-on + func_80047744 (func_8004646C; AC5AC == 4 gate at the dispatch site) |
| 3 | SLAVE_ENTRY | the row builder func_8004649C + func_80046C30/46C68/46B44 |
| 4 | SLAVE_TAKEOFF | the row builder func_80046CA0 |
| 5 | SLAVE_MISSION | note-on + two AC3C4 stages (func_80046EA8, func_80046EF0) |
| 6 | SLAVE_TITLE | note-on + jal func_8004646C (arm 2's body, UNGATED) + one AC3C4 stage (func_80046F84) |
| 7 | SLAVE_GAMEOVER | note-on + two AC3C4 stages (func_80047038, func_80047060); zero paths -> func_80047020 |
| 8 | SLAVE_RANKING | the OR combiner func_8004709C (pass 57) |
| 9 | SLAVE_ENDING | note-on + one AC3C4 stage (func_800475FC + func_80047624) |
| 10 | SLAVE_DEAD | note-on + two AC3C4 stages (func_800476F4, func_8004771C) |
| 11 | SLAVE_DEPATURE (sic — the source's own typo) | the row builder func_80046CD4 + the AC324 & 0x1C pair func_80046D30/46D58 |

The whole SLAVE_* family joins the script name corpus (the pass-15
note-on executor and the pass G3_SCRIPT_NAME_CORPUS_20261210 corpus).
CAUTION: the next string after SLAVE_DEAD, D_80021668 = "$Id:
intr.c,v 1.71 1995/08/29 11:01:44 suzu Exp $", is psyq's interrupt
module RCS tag that happens to sit adjacent — it is NOT part of the
band.

## 2. Arm 1 — func_80046424: the message-board clear

0x28 bytes: prologue (0x18 frame, ra saved), **jal
func_80022D58(D_800215BC)** ("SLAVE_CLR_MSG_BOARD"), epilogue. Mode 1
is the pure script trigger — no display work at all; the "clear the
message board" behavior lives behind the script the name selects.

## 3. Arm 2 — func_8004646C: the window manager

0x30 bytes: prologue, **jal func_80022D58(D_800215D0)**
("SLAVE_WINDOW_MGR"), **jal func_80047744**, epilogue. The AC5AC ==
4 gate lives at the DISPATCH site (0x80046350: `lh AC5AC; bne 4 ->
the epilogue`), not in the callee. **func_80047744 is pass 57's
"ninth raw AC3C4 reader that sits outside the table" — it IS
table-reachable, as arm 2's callee.** Caller census: func_8004646C's
callers = {the arm-2 dispatch site 0x80046364, **arm 6's
func_80046F38 at 0x80046F50** — mode 6 runs the window manager's
body unconditionally, so a SLAVE_TITLE dispatch fires BOTH the
SLAVE_TITLE and SLAVE_WINDOW_MGR note-ons and then the painter};
func_80047744's callers = {func_8004646C at 0x80046484,
**func_80047020**}.

## 4. func_80047744 — the window painter, and the LIVE percent cell

Body (0x54): **jal func_800477A8** (the pre-gate), then `lh
D_800AC3C4`; `== 0 -> func_80047798` (bare return); else the paint
chain jal func_80047858, jal func_800479CC (with a0 = -0xBF — a
negative display id, consumed after func_80044614's negative clamp
semantics), jal func_80047B74, jal func_80047B9C, jal func_80047CCC,
jal func_80047D44. Because pass 56 proved AC3C4 is never armed, the
paint chain is statically dead — but the PRE-GATE IS NOT.

**func_800477A8** (the logical run 0x800477A8..0x80047814 across the
splat labels func_800477A8/477C8/477D0/477E0/477F8, which fall
through into one another): `lh D_800AC484`; negative -> v1 = 0;
`slti v1 < 0x2711` (10001) — if v1 >= 10001 the flow falls into
func_800477C8 which zeroes v1; then the guarded `div v1, 100`
(break 7/break 6 zero/divisor traps), **`mflo` -> `sh -> D_800AC15C`**
— so **D_800AC15C = clamp(lh AC484, 0, 10000) / 100: a percentage
cell**. The tail also primes a0 = 3, a1 = D_80170394 (the mirror
base), a3 = 0 — but func_80047858's head re-sources its own
s-registers (s1 = the mirror base directly), so the priming is
vestigial.

**D_800AC15C's census — the pass's LIVE result**: exactly ONE writer
(the 0x80047810 store) and REAL readers — func_800479CC's body
(three lh + one lhu at 0x800479D4/479E8/479F8/47A24: the painter
renders the percentage), func_80047BDC/47C40 (two more painter-band
reads), and **the results formatter func_80022BBC at 0x80022C04**
(`lhu AC15C; sh v1, 0x20($sp)` feeding the jal func_80025944 format
call). So the path AC484 (the ABFA4 mirror cell of the pass-56
snapshot publisher) -> /100 clamp -> AC15C -> painters + results
display is statically reachable and live-consumed: it runs on every
arm-7 dispatch (SLAVE_GAMEOVER's zero path func_80047020 ->
func_80047744 -> func_800477A8, which executes BEFORE the AC3C4
gate) and on arm 2 whenever AC5AC == 4. Whether modes 2/7 occur at
runtime rides on the ABFEC value census (pass 57 §7 (2), still
open) — but unlike the write-only pairs (ABC2C/ABC34) and the
never-armed AC3C4, this cell's consumer chain exists and is reached
whenever the mode dispatches.

## 5. Arms 5/6/7/9/10 — RECLASSIFIED: note-on + gated painter chains

Pass 57 labeled these "raw AC3C4 readers — five statically-inert
display modes". Their full bodies show a uniform shape — each is
**note-on + one or two AC3C4-gated stages of fixed-sprite pushes
through the shared func_80044614 bump queue**:

- **Arm 5 (func_80046E48, SLAVE_MISSION)**: stage 1 nonzero ->
  func_80046EA8 = pushes {0x3DC @ y -0x32 p 0, 0x3DD @ y -0xA p 0,
  0x3DF @ y -0xA p 0x14}; stage 2 nonzero -> func_80046EF0 = pushes
  {0x3E8 @ y 10 p 0, 0x3E9 @ y 0x32 p 0, 0x3E0 @ y 10 p 0x14}.
- **Arm 6 (func_80046F38, SLAVE_TITLE)**: first jal func_8004646C
  (arm 2's body, section 3); then ONE AC3C4 stage: nonzero ->
  func_80046F84 = `lh D_800ABE2C`; `== 2 -> skip`; else `lhu AC324
  & 0x60` nonzero -> push {0x3BD @ y 0 p 0x32}.
- **Arm 7 (func_80046FD0, SLAVE_GAMEOVER)**: stage 1 nonzero ->
  func_80047038 = push {0x3D0 @ y -0x64 p -0x28}; stage 2 nonzero ->
  func_80047060 = `lh D_800ABF2C`; `== 1 -> a0 = 0x3D1` (the branch
  delay slot sets 0x3D1 always, the fallthrough overwrites a0 =
  0x188) -> func_80047080 pushes {a0 @ y 0x64 p -0x28}; BOTH zero
  branches (0x80046FF4, 0x80047010) -> func_80047020 = jal
  func_80047744 (section 4 — the paint is AC3C4-gated away, the
  pre-gate's AC15C percent runs).
- **Arm 9 (func_800475B0, SLAVE_ENDING)**: ONE AC3C4 stage: nonzero
  -> func_800475FC = push {0x1B9 @ y 0 p -0x28} AND func_80047624 =
  push {0x1BD @ y 0 p 0x28}.
- **Arm 10 (func_80047694, SLAVE_DEAD)**: stage 1 nonzero ->
  func_800476F4 = push {0x3D0 @ y -0x64 p -0x28}; stage 2 nonzero ->
  func_8004771C = push {0x188 @ y 0x64 p -0x28}; the zero path is a
  bare return (func_800476E4) — arm 10 has NO 47744 call.

So the modes' LIVE effects are the note-ons (plus arm 7's AC15C
percent via the zero path); every paint stage is gated on the
never-armed AC3C4 and is statically dead. The five arms are not
"bare readers": they are the mission/title/gameover/ending/dead
slave-board screens whose graphics were wired behind the same
never-armed cell pass 56 classified.

## 6. The stub quartet

func_8004644C / func_80046454 / func_8004645C / func_80046464 (0x8
bytes each, `jr ra; nop`) sit between arms 1 and 2 in the merged
file. Census: ZERO references — no jal/j in any asm, no src
reference, and no data-segment word in any form. Fully unreferenced
stubs (the splat stub class of pass 57's func_800469F0), unlike
469F0 which had one caller.

## 7. Verified vs inferred

Verified (instruction-level + data segment): the bounds string
D_80021564 text and all nine SLAVE_* strings with their addresses;
arm 1 and arm 2's full bodies (the note-on targets, the 47744 call);
the AC5AC == 4 gate at the dispatch site; func_8004646C's two callers
(0x80046364, 0x80046F50) and func_80047744's two callers
(0x80046484, func_80047020) — func_80047020's only references are
arm 7's two zero-branches 0x80046FF4/0x80047010; func_80047744's
full body and pre-gate func_800477A8's arithmetic (the negative and
>= 10001 clamps, the div guards, mflo -> sh AC15C); the AC15C census
(one writer, the listed readers incl. func_80022BBC's 0x80022C04
lhu with the 0x20($sp) feed into func_80025944); arms 5/6/7/9/10's
full bodies with every stage painter's sprite id/y/param triple;
the stub quartet's zero-reference census (asm + data); D_80021668's
intr.c RCS tag content.

Inferred (flagged): the "slave board system_mode table" reading
(the printf names it; the port's slave-CPU emulation intent is
inference from the names ENTRY/TAKEOFF/DEPATURE + the SLAVE_ prefix
family); the percent semantics of AC15C (the clamp/div arithmetic
is verified; "percentage" is the arithmetic's natural reading); the
script-note-on semantics of the SLAVE_* names (the executor call
shape is verified; what each script does behind its name is not
decoded here); why the paints hang off the never-armed AC3C4 (the
same open question pass 56 banked — a disabled or above-census-fed
feature).

## 8. Next specific questions

1. The ABFEC value census (pass 57 §7 (2), now sharper): which low
   bytes the ABFEC writers actually produce — arms 2/5/6/7/9/10's
   runtime reachability and the AC15C feed ride on it; the writer
   set of D_800ABFEC itself (pass 56 published AC044 = lh ABFEC per
   mode dispatch, but who writes ABFEC?).
2. func_80047858/479CC/47B74/47B9C/47CCC/47D44 (the window paint
   chain's six painters — the percent render in 479CC especially;
   statically dead paint, but the shapes complete the mode-2
   picture).
3. func_80046C30/46C68/46B44 (arm 3's SLAVE_ENTRY decorations —
   pass 57 §7 (4), unchanged) and the arm-11 pair func_80046D30/
   46D58.
4. func_80022D58's name-keyed executor mechanics end to end (which
   table maps the SLAVE_* names to script bodies — the pass-15/12-10
   corpus notes cross-reference).
5. The EU twin sweep (pass 57 §7 (6), standing): the system_mode
   table, the SLAVE_* strings, the painter chains at the EU VAs.
6. The display-command queue's CONSUMER (pass 57 §7 (5), standing —
   fire 30's Next (3)).
7. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
