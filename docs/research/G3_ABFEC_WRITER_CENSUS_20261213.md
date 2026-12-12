# R1 pass 62 — the ABFEC writer census closes: 26 direct sh sites, no
# alias, no gp-relative access — the low-byte production set is
# {0,1,2,3,4,7,8,9,A,B} and NOTHING writes 5 or 6, so display modes 5
# (SLAVE_MISSION) and 6 (SLAVE_TITLE) are statically unreachable; the
# 0x302 WINDOW_MGR cluster is 11 sites across the script step-chunk
# band + the outcome-reset tail; the singles are the mode transitions
# (ENTRY via " WAIT_STEP2", TAKEOFF via " NEXT_SEQUENCE" + the
# launcher, GAMEOVER x3 incl. "VICTORY_SET3" and a 0x176-tick timer
# behind the FOBJ-stream wipe, RANKING = attract state 0, ENDING =
# attract state 2's drain, DEAD, DEPATURE = the demo arm); the zeros
# are the reset family; the 0x201 pair (demo start + the attract-arm
# entry stub) carries high byte 0x02 that NO reader observes; AC044's
# mirror chain is closed — one writer, sourced from ABFEC, two lbu
# readers

Date: 2026-12-13 (window cron-202612130610, job 540513's thirty-second
fire, first item). Scope: g3_jp the complete D_800ABFEC writer set
(26 direct `sh %lo(D_800ABFEC)($at)` sites — 25 in
asm/g3_jp/nonmatchings/func_80033C44.s, 1 in
func_80022AFC.s/func_800235E0), every site's value provenance traced
to its constant load, the enclosing splat label and the entering
transfer (jal/j/branch) for each, the D_800AC044 mirror's full
reference set, and the reachability of pass 59's twelve system_mode
arms. Docs only; zero source, YAML, asm or oracle change; zero
renames.

## The question this pass closes

Pass 57's next-question (2) / pass 60's next-question (1) / fire 31's
Next (1): **the ABFEC value census at runtime — which low bytes 0..0xB
the writers actually produce; the 12 display modes' runtime
reachability map (arms 5/6/7/9/10's reachability rides on it, paired
with the never-armed AC3C4 verdict)**.

## 1. The census: 26 sites, every value a compile-time constant

Method: grep the whole g3_jp asm for `%lo(D_800ABFEC)` — 26 store
sites, all `sh` through `$at` after `lui $at, %hi(D_800ABFEC)`; no
`sw`, no gp-relative form (`0xD80($gp)` searched — zero hits, even
though ABFEC = gp+0xD80 with gp = D_800AB26C), no computed store. The
value register ($v0/$v1/$zero) was traced back to its producer at
every site: all 24 non-zero sites load an immediate (`ori $r, $zero,
0x3XX` or `0x201`), so every written value is a compile-time
constant. The two `$zero` sites store 0x0000.

| # | VA | splat label | value | low byte / mode | entry path |
|---|---|---|---|---|---|
| 1 | 0x800406C8 | func_800406C4 | 0x302 | 2 WINDOW_MGR | bnez from func_80040668 |
| 2 | 0x80040868 | func_80040830 | 0x302 | 2 | bnez from func_80040798 |
| 3 | 0x800409C8 | func_800409A0 | 0x302 | 2 | step-chunk band (no entering transfer found) |
| 4 | 0x80040DF4 | func_80040DCC | 0x302 | 2 | band |
| 5 | 0x80041218 | func_800411F0 | 0x302 | 2 | band |
| 6 | 0x800415A4 | func_8004157C | 0x302 | 2 | jal from func_800413F0 |
| 7 | 0x800416F0 | func_800416C8 | 0x302 | 2 | band |
| 8 | 0x80041844 | func_8004181C | 0x302 | 2 | band |
| 9 | 0x8004199C | func_80041968 | 0x302 | 2 | band |
| 10 | 0x80041C30 | func_80041C08 | 0x302 | 2 | band (the exit-guard pack, G3_EXIT_GUARD_OWNERS) |
| 11 | 0x8004208C | func_80042054 | 0x302 | 2 | j from func_80041F18 and func_80041F90 (the outcome-reset family) |
| 12 | 0x80041D3C | func_80041D0C | 0x307 | 7 GAMEOVER | script "VICTORY_SET3" (D_80021228) via func_80022DE0 |
| 13 | 0x80041F14 | func_80041ED0 | 0x300 | 0 display-off | beqz from func_80041E10 (the ABE7C < 3 early-exit) |
| 14 | 0x80041F58 | func_80041F18 | 0x0000 | 0 | the outcome reset (zeroes ABE94 too, then AC2B4/AC394 from AC124/...) |
| 15 | 0x8004231C | func_800422E8 | 0x307 | 7 | ABE7C countdown drain — `ori 0x307` rides the `bnez` delay slot, AC1CC zeroed beside it |
| 16 | 0x80042670 | func_80042658 | 0x30A | 10 DEAD | beqz from func_80042610; zeroes ABE74 first |
| 17 | 0x80042908 | func_800428E8 | 0x307 | 7 | beqz from func_800428B8; jals the FOBJ-stream wiper func_80044A6C first, zeroes AC1CC, then arms ABE7C = 0x176 |
| 18 | 0x80042F38 | func_80042F18 | 0x201 | 1 CLR_MSG_BOARD | jal from func_80042E8C (the demo-start writer, pass 56's AC164 context) |
| 19 | 0x800430D4 | func_800430A4 | 0x303 | 3 ENTRY | jal from func_80042E8C; script " WAIT_STEP2" (D_8002139C); store behind `func_8004528C != -1` |
| 20 | 0x800431DC | func_800431D8 | 0x30B | 11 DEPATURE | bltz from func_8004319C (the demo-request arm — pass 53's "ABFEC = 0x30B + func_80045054(0x3F)") |
| 21 | 0x800432CC | func_80043290 | 0x304 | 4 TAKEOFF | script " NEXT_SEQUENCE" (D_800213C8); AC59C = 8, AC02C/AC5A4 zeroed beside |
| 22 | 0x80043808 | func_80043800 | 0x201 | 1 | the attract-arm entry stub (AC5AC = 1, ABE94 = 0) directly before the attract machine func_80043828 |
| 23 | 0x8004395C | func_80043930 | 0x308 | 8 RANKING | jal from func_80043828 — pass 60's state-0 RESTARTER (STAR_MODE0) |
| 24 | 0x80043C34 | func_80043C28 | 0x309 | 9 ENDING | bltz from func_80043BDC — pass 60's state-2 drain (STAR_MODE2) |
| 25 | 0x8004412C | func_80044108 | 0x0000 | 0 | jal from func_80042C64 — the kill-all/reset machine (zeroes AC5AC/ABE94/AC194...) |
| 26 | 0x80023620 | func_800235E0 | 0x304 | 4 TAKEOFF | the launcher machine (func_80022AFC.s): after jal func_800448E0, zeroes ABE94/AC43C, AC5AC = 3 |

## 2. The reachability map: modes 5 and 6 are never selected

Low-byte production histogram (mode = pass 59's arm table):

| mode | written by | sites | verdict |
|---|---|---|---|
| 0 (plain return / display-off) | 0x0000 x2 (outcome reset, kill-all) + 0x300 x1 (ABE7C<3 early-exit) | 3 | reachable — the idle |
| 1 SLAVE_CLR_MSG_BOARD | 0x201 x2 (demo start func_80042F18; attract-arm entry stub func_80043800) | 2 | reachable — both writers are attract/demo machinery |
| 2 SLAVE_WINDOW_MGR | 0x302 x11 (ten script step-chunk bodies + the outcome-reset tail func_80042054) | 11 | reachable — the dominant HUD mode; every script step chunk arms it |
| 3 SLAVE_ENTRY | 0x303 x1 (func_800430A4, " WAIT_STEP2", behind func_8004528C != -1) | 1 | reachable |
| 4 SLAVE_TAKEOFF | 0x304 x2 (func_80043290 " NEXT_SEQUENCE"; launcher func_800235E0) | 2 | reachable |
| 5 SLAVE_MISSION | — | 0 | **statically UNREACHABLE** |
| 6 SLAVE_TITLE | — | 0 | **statically UNREACHABLE** |
| 7 SLAVE_GAMEOVER | 0x307 x3 (VICTORY_SET3 func_80041D0C; the ABE7C drain func_800422E8; the post-wipe arm func_800428E8 with its 0x176-tick timer) | 3 | reachable |
| 8 SLAVE_RANKING | 0x308 x1 (attract state 0) | 1 | reachable |
| 9 SLAVE_ENDING | 0x309 x1 (attract state 2's drain) | 1 | reachable |
| 10 SLAVE_DEAD | 0x30A x1 (func_80042658) | 1 | reachable |
| 11 SLAVE_DEPATURE | 0x30B x1 (the demo-request arm func_800431D8) | 1 | reachable |

Consequences, tied to the standing verdicts:

- **Arms 5/6 are doubly dead.** Pass 56 classified them as raw
  D_800AC3C4 readers (never-armed cell), pass 59 reclassified them as
  note-on + AC3C4-gated painter chains — pass 62 adds the stronger
  half: the mode itself can never be dispatched, because no writer in
  the image produces low byte 5 or 6. The SLAVE_MISSION/SLAVE_TITLE
  note-ons can never fire through the table (arm 6's UNGATED jal into
  arm 2's body, pass 59, is moot — arm 6's key never occurs).
- **Arms 7/9/10 are reachable but half-dead.** Their writers are real
  (three GAMEOVER entries, the attract ENDING re-arm, the DEAD
  transition), so the SLAVE_GAMEOVER/ENDING/DEAD note-ons DO fire at
  runtime — but their painter chains stay behind the never-armed
  AC3C4 gate (pass 56), so the sprite stage of those modes is
  statically dead even when the mode runs. The mode fires; the
  painters never paint.
- **The high byte is write-only state.** Writers produce three
  high-byte families: 0x00xx (0x0000), 0x02xx (0x201, both
  attract/demo writers), 0x03xx (everything else). The only reader
  chain is `lhu D_800ABFEC -> sh D_800AC044` (func_80044514's
  publisher, the sole AC044 writer) and then two `lbu D_800AC044`
  reads (the dispatcher's key at 0x80046308 and the mode-2 special at
  0x8002E948) — both read the LOW byte only. No `lh` of AC044, no
  other reference in the image: the 0x02xx-vs-0x03xx distinction is
  never observed at runtime (an ABI artifact of the demo writers, not
  a display state).

## 3. The mirror chain, closed end to end

ABFEC: 26 writers, 1 load site (0x80044520, inside the snapshot
publisher func_80044514). AC044: 1 writer (0x8004459C, same function,
stores the loaded halfword), 2 readers (both `lbu`, low byte). That
is the complete reference set for both cells — the dispatch key's
provenance is airtight: the 12-way dispatcher's key is always a
mirror of the most recent ABFEC store, refreshed per mode dispatch
(pass 56's per-iteration block).

## 4. Verified vs inferred

Verified (instruction-level): all 26 store sites' addresses, opcodes
and constant values (the $v0/$v1 traces land on `ori $r, $zero,
0x3XX`/`0x201` at every non-zero site); the absence of sw/gp-relative
forms (the `0xD80($gp)` sweep over all g3_jp asm returned zero); the
single ABFEC load and the single AC044 store + two lbu reads (the
full `%lo` grep sets for both cells); the entering transfers for 19
of 26 sites (jal/j/beqz/bnez/bltz traced with enclosing labels);
pass 60's state-0/state-2 attribution of the 0x308/0x309 sites; the
"VICTORY_SET3"/" WAIT_STEP2"/" NEXT_SEQUENCE" script strings at their
dlabels; the func_800428E8 wipe-then-arm shape (wiper jal, AC1CC
zero, 0x307, ABE7C = 0x176); the func_800422E8 drain's delay-slot
`ori 0x307`.

Inferred (flagged): the "step-chunk band" label for the 0x302
cluster's ten sites (their bodies open with script calls and sit in
passes 47/49/50's timeline machinery — the per-site step-table row
attribution is that lane's decode, not done here); the seven sites
with "band" entry paths are reached by intra-band fall-through/branch
whose exact upstream trigger is not traced; the "display-off"
reading of mode 0 (arm 0 is a plain return — no push happens, which
verifies no display work, but "off" as a screen state is inference);
the demo-vs-attract semantics of the 0x02xx high byte (the value
distinction is verified; its meaning is unused by any reader).

## 5. Next specific questions

1. The 0x302 cluster's step-table attribution: which of pass 47's
   12x62 step-table rows own the ten band sites (pairs with pass
   50's transition table).
2. The upstream triggers for the transition singles' callers:
   func_80042610/func_800428B8/func_8004319C's own callers — who
   fires DEAD, the post-wipe GAMEOVER and the demo DEPATURE.
3. func_80042E8C's body (the common caller of the demo-start 0x201
   and the ENTRY 0x303) — the demo orchestrator's shape.
4. The ABDDC gate at func_80041D0C (VICTORY_SET3's conditional —
   whose cell and when it is nonzero).
5. The EU twin sweep (standing): the ABFEC writer set at the EU VAs
   (expect the same value histogram shifted).
6. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
