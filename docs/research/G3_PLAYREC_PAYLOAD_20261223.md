# R1 pass 133 — the pair arena's PAYLOAD: the walk-side producers.
# The arena identifies itself: playrec.c — init_play_record(), the
# move_counter, the record area.  The record-write chain closes pass
# 132's open (c); the payload narrows to a verified form; the search
# cursor twins land in 7/8 modules.

Follows pass 132 (the allocator machine).  This pass answers Next (1)
from the pass-132 worklog ("the arena's payload: correlate the resolver
record with the WRITE-side producers") and closes two of its remaining
opens outright.

CENSUS SURFACE NOTE (this window): the sandbox baselines/ remain the
retired woven-era dumps (baseline_audit 0/8 MATCH — the documented
rollback state; a MISMATCH is not a tree regression) and the standing
disc links 404 (day ~64).  Law Zero: the census runs on the COMMITTED
ASM CORPUS (asm/<target>/nonmatchings/**/*.s), name-based matching.
Banked tool: scripts/pass133_playrec_payload.py (read-only, exit 0,
112 facts; sections A playrec strings, B init_play_record, C/C2 the
move-counter chain, D the stream loader, E the guard + consumer, F the
band direct-writer scan, G the cache twins, H the open hunts, I the
record-write chain).

## 1. The arena names itself — the playrec.c ground truth

Three debug strings sit in every module's data row (revision-uniform,
all eight targets carry all three):

- `"%s(%d):Invalid mode(%d) in init_play_record()\n"` — g3_jp
  D_800214FC (twins: g3_eu 0x800214DC, g3org_jp 0x80021E34,
  g3org_eu 0x80021E30, mainmenu_jp 0x80022AA4, mainmenu_eu 0x80022A58,
  sces 0x80020700, slps 0x800206F4);
- `"playrec.c"` — g3_jp D_8002152C (each module carries its own copy
  next to the other two);
- `"%s(%d):move_counter over the record area !\n"` — g3_jp
  D_80021538 (twins per section A of the script output).

Three printf users in g3_jp (the twins carry the same three):

| site | string | line arg | role |
|---|---|---|---|
| func_80045B6C @0x80045B6C | init invalid-mode | 0x71 = 113 | init_play_record's error tail |
| func_80045D68 @0x80045D98 | move_counter overflow | 0xFF = 255 | the read-side guard |
| func_80045ED4 @0x80045F34 | move_counter overflow | 0x149 = 329 | the write-side bound check |

So the pass-132 "below-image pair arena" is the code's own **record
area** of source file **playrec.c**; D_800AC16C is the code's own
**move_counter**; the D_80144814 zero loops are **init_play_record()**
(line 113 names it).  The two overflow prints pin TWO bound checks over
the same area (read-side line 255, write-side line 329).  Naming note:
all affected row names are curated, not stale census rows — this is
ground truth for a future owner naming call, banked here, zero renames
performed.

The playrec row per module (the row owning the overflow printf —
the accessor row of pass 132): g3_jp func_80044B4C, g3_eu func_800447B4,
g3org_jp func_80042DEC, g3org_eu func_80041C08, mainmenu_jp
func_80062B04, mainmenu_eu func_80058DBC, sces_00269 func_800248C8,
slps_00270 func_80024F10.

## 2. init_play_record() decoded (the cmd-1/cmd-3 zero loops named)

g3_jp span 0x80045A60..0x80045B90: two identical zero loops
(func_80045A60 the cmd-1 arm, func_80045B2C the cmd-3 arm) each
`lui $at, %hi(D_80144814); addiu $at, %lo; addu $at, $at, $v1;
sh $zero, 0($at)` with stride 4 while `slti $v0, $v1, 0x10` — the
4-slot × 4-byte record cache D_80144814..D_80144823 zeroed (pass 131's
identity confirmed); the cmd-3 tail stamps gp+0x7F0 = 0 / gp+0x7F2 = 2
(pass 131's neighbor stamps — the same function); the invalid-mode arm
`j func_80045B6C` at 0x80045A24 prints mode = s0 (line 113) and the
shared return tail func_80045B8C.  Zero jal callers for both loops —
entered from the command ladder by fall-through/j (pass 130's
ladder shape).

## 3. The move_counter chain — the write cursor's producer decoded

- WRITER func_80022EC8 @0x80022F1C (row func_80022AFC.s, the walk-side
  row): `jal func_8002B20C(&D_800AC294)` sets D_800AC294 =
  `[[D_800ABB74]+8]` (the live record struct's word at +8), then
  lw/sll 1/sw doubles it (a census scratch, not the cursor);
  `jal func_8002B028(sp+0x10)` returns the FIXED pointer 0x801387C4;
  `lh $a0, 0x10($v0)` = lhu 0x801387D4; gates a0 != -1 AND
  lh D_800AC494 == 1; then **D_800AC16C = a0 × 2**.
- So the move_counter = 2 × (the streamed record tail's +0x10
  halfword), armed by the D_800AC494 play-enable.
- D_800AC494 (the play-enable) census: 16 nonzero stores / 21 zero
  stores / 5 loads, all inside the big state row func_80033C44.s —
  the same row that resets it (0x8004059C, the func_80040590 block
  that also zeroes the move counter itself).
- Helpers: func_8002B028 (0x20 bytes): `[a0] = lhu D_800ABB9C`, returns
  0x801387C4; two callers — 0x80022EF0 (the writer above) and 0x8003E280
  (the second consumer, below).  func_8002B20C (0x18 bytes):
  `[a0] = [[D_800ABB74]+8]`; two callers — 0x80022ED0 (the writer) and
  0x8002FE20.

## 4. The stream loader — where the record tail comes from

func_8002AEF4 (row func_8002A2DC.s, the giant movie/strip row — pass
71's EU strip-lane twin): gate `bne s3, v0 -> func_8002AFB8`; pops
[sp+0x10] = the stream cursor; `a0 = lh [ptr]` (the record length),
`v1 = lhu [ptr+2]` stored to **D_800ABB9C**; ptr += 4 (written back to
[sp+0x10]); `a2 = ptr + a0` = the record end; copies the LAST 0x50
bytes of the record to **D_801387C4** via the alignment-selected loops
(func_8002AF8C aligned lw/sw ×4, func_8002AF38 unaligned lwl/lwr/
swl/swr ×4), 5 × 0x10 words.

- => D_801387C4..+0x4F = the current record's tail copy; its +0x10
  halfword is what the move-counter writer doubles.  The record's own
  arena word index rides in its tail.
- func_8002AFB8 (the gate): a0 = lw [D_800ABB74] (the live record
  struct); lhu [a0+0x10] vs lw gp+0xB8, lhu [a0+0x12] vs lw gp+0xBC;
  both equal -> func_8002AFF4 (the consume path).
- No jal callers for the loader/gate/consume trio in the corpus — the
  stream runs through the row's own fall-through chain (the movie/
  strip band) with the dispatcher outside the carved rows.

## 5. The record-WRITE chain — pass 132's open (c) CLOSES

func_80045ED4(a0 = record pointer, a1 = slot) (0x80045ED4, the playrec
row):

- gates: `lh D_800ABFC4 == 0` (NOTE: the freshener caller
  func_80022B6C checks the SAME cell == 1 — the cell distinguishes the
  two consumer paths), `lh E04 == 2` (the freshener's own arm value),
  `a1 (halved) == E06` (the slot match);
- `a0' = lhu D_800AC16C` (the move counter); `srl 1; slti 0x14BF`
  (= 5311 = the record-area word count — the SAME bound as the guard);
- inside the bound: **`bnez $v0, func_80045F54`** — the call is a
  CONDITIONAL BRANCH, not a jal (the compiler's tail merge:
  func_80045ED4 does nothing after, func_80045F54 ends jr $ra, so the
  branch is a tail call); overflow: printf(move_counter over the
  record area, "playrec.c", 0x149 = 329) -> j func_80045F78.

func_80045F54 with s0 = the record pointer (its own prologue
`addu $s0, $a0, $zero`):

- `a1 = lh [s0+0], a2 = lh [s0+2]; jal func_80046020` with a0 still =
  the raw move counter — the pair writer halves it, so **the record's
  {hw0, hw1} land in the band word at move_counter/2**;
- `a0 = lhu D_800AC16C; a1 = lh [s0+4]; jal func_800461A8` — the commit
  indexes the same word (it halves too) with **flag = the record's
  hw2** (0 = cursor store only, nonzero = bit set).

So each streamed play record = {hw0 @+0, hw1 @+2, flag hw2 @+4, ...}
plus a tail whose +0x10 halfword is the record's own arena word index;
the walk side stamps the pair into the band word at the record's index
(the move_counter), commit publishes it.  pass 132's open (c)
(func_80045F54's "zero jal callers") closes: the caller census missed a
**branch-as-call** — the lesson: tail calls travel as `bxxz reg,
glabel`, not jal.

## 6. The guard + the consumer (the read side, named)

- func_80045D68 (the read-side guard): `v1 = lh [s0+6]` where
  **s0 = 0x80010E00 = THE MAILBOX BASE** (the pass-130/131 mailbox) —
  v1 = **E06**; s2 sign-extended must equal E06 (the slot check);
  `a0 = lhu D_800AC16C; srl 1; slti 0x14BF` — move_counter/2 < 5311
  -> func_80045DB8; overflow -> printf(line 0xFF = 255) -> exit.
- func_80045DB8 (the consumer): `jal func_80045F88` (the resolver) with
  a1 = s0 = the mailbox base and a0 = the raw move counter — the
  resolver halves a0, so the record = the band word AT THE
  MOVE-COUNTER POSITION (the word the write chain stamped);
  `out[s1+0] = lhu [rec]` (hw0), `out[s1+2] = lhu [rec+2]` (hw1);
  `a0 = lhu D_800AC16C; jal func_800460D4` (the search machine);
  `out[s1+4] =` the probe result; then `v1 = lh [s0+4]` = **E04**;
  **E04 == 3** gate -> the countdown family (pass 132 §4).
- The guard's single entry: `beq $v1, $s3, func_80045D68` @0x80045D58
  (the block before; the countdown machine's comparison chain).
- THE SECOND CONSUMER func_8003E268 (row func_80033C44.s): snapshots
  the move counter into **D_800ABF1C**, calls func_8002B028(sp+0x10)
  -> a2 = 0x801387D4 (the record tail +0x10), reads t0 = [a2+8],
  t1 = [a2+0xC], t2 = [a2+0x10] — THREE tail words; a second bound
  `sltiu v0, move_counter, 0x1F06` (7942 — different units than the
  5311 word bound: OPEN nuance); then a t0-based index computation
  (t0·25 « 2 = t0·100, div 13 — the semantic stays OPEN).

## 7. The record area has NO other writers — the direct-writer scan

Named-form scan (`lui %hi(D_x)` + `sh/sw/sb %lo(D_x)(reg)` with
D_x ∈ [0x80010E0A, 0x80016106)) across ALL EIGHT modules:
**zero stores in every module**.  The only band writers are the
accessor programs themselves (the freshener's 10-loop echo, the
func_80045F54 stamp) and the two full-area resets (the cmd-2 memset
arm and its code-as-data twin intr_restart_commit — the dlabel blob at
0x80045AB4 re-decoded this window: ori a0, 0xE0A; ori a1, 0xFF;
jal 0x80047FCC; ori a2, 0x52FC; lui/ori a0 = 0x80016106; a1 = 0;
jal 0x80047FCC; ori a2, 0x298; j func_80045B8C — the exact two bands,
then the return tail).  The payload therefore enters the band ONLY
through the playrec accessors, fed by the streamed records.

## 8. The record-cache twins (all 8 modules)

The zero-loop signature (lui %hi + addiu %lo + addu $at,$at,$v1 +
sh $zero + slti 0x10 inside the module's own playrec row) lands the
per-module cache cell in every module (the scan reports the loop's
second lui = base+2; base = cell − 2):

| module | scan cell | cache base |
|---|---|---|
| g3_jp | D_80144816 | D_80144814 |
| g3_eu | D_801450FE | D_801450FC |
| g3org_jp | D_801524CA | D_801524C8 |
| g3org_eu | D_80152D76 | D_80152D74 |
| mainmenu_jp | D_801476DE | D_801476DC |
| mainmenu_eu | D_80147FBA | D_80147FB8 |
| sces_00269 | D_80068F9E | D_80068F9C |
| slps_00270 | D_800692F6 | D_800692F4 |

The boot bases D_80068F9C/D_800692F4 match pass 131's read-out
exactly; the menu twins (D_801476DC/D_80147FB8) are new facts (pass
131 listed only the EU +0x8E8 shifts and the boots).

## 9. The search-machine cursor twins — pass 132's open (d) closes 7/8

The 1-named-load + 1-named-store cell inside each module's playrec row
(g3_jp ground truth D_800ABC24: load 0x80046124 in func_800460D4, store
0x80046180 in the exit tail func_8004617C):

| module | search cursor | load site | store site |
|---|---|---|---|
| g3_jp | D_800ABC24 | func_800460D4 @0x80046124 | func_8004617C @0x80046180 |
| g3_eu | D_800AC468 | func_80045D3C @0x80045D8C | func_80045DE4 @0x80045DE8 |
| g3org_jp | (spelling differs — the row's freshener tail is code-as-data, pass 131) | — | — |
| g3org_eu | D_800B9360 | func_80043190 @0x800431E0 | func_80043238 @0x8004323C |
| mainmenu_jp | D_800C9D2C | func_8005A714 @0x8005A764 | func_8005A7A0 @0x8005A7C0 |
| mainmenu_eu | D_800CA564 | func_8005A344 @0x8005A394 | func_8005A3EC @0x8005A3F0 |
| sces_00269 | D_800660A0 (best fit in the boot freshener cluster; D_80010004/06 + D_80113412 also match the 1L/1S shape — listed as candidates) | func_80025A34 @0x80025A84 | func_80025ADC @0x80025AE0 |
| slps_00270 | D_80066404 (same caveat: D_80113E8E also matches) | func_80025A0C @0x80025A5C | func_80025AB4 @0x80025AB8 |

## 10. Verified vs inferred; remaining opens

VERIFIED (insn level; script exit 0, 112 facts): the three playrec
strings + the three printf sites with their line numbers; the
init_play_record zero loops + the invalid-mode arm; the move-counter
writer chain (2 × tail+0x10, the D_800AC494 enable, the doubling
scratch); the stream loader's tail copy + the gate; the record-write
chain (func_80045ED4's three gates + the bound + the bnez tail call;
func_80045F54's pair write at move_counter/2 + the hw2-flag commit);
the guard + consumer read-out with s0 = the mailbox base (E06 slot
check, E04 == 3 gate, the probe result); the second consumer's
snapshot + tail reads; ZERO named-form band writers in all 8 modules;
the cache twins ×8; the search-cursor twins ×7/8.

INFERRED (labeled): the arena as the PLAY-RECORD buffer (the strings
name the file, the area and the counter; the "moves" semantics of
{hw0, hw1} stays open); the record tail's +0x10 halfword as the
record's own arena index (the ×2 + the two bound checks agree with a
2-per-word counter, but no record body has been byte-read); the
D_800ABFC4 == 0/== 1 duality as the two consumer paths (record-write
path vs freshener path).

REMAINING OPENS: (a') the func_800264C0 band-handoff receiver + the
+0x08 field writer (unchanged from pass 132); (b') the boot gate arm
mechanism (unchanged); (e') the record bodies' semantic content — what
one "move" IS ({hw0, hw1} meanings) — needs either a record dump
(disc return) or the walk-side producer decode; (g) the walk-side
dispatcher chain: func_80022B6C, func_80022EC8, func_80045ED4 all have
zero jal/zero raw-word refs in the corpus (the walk tick's dispatcher
lives outside the carved rows — a runbook/disc-return item, the same
class as pass 132's boot-gate open); (h) the 0x1F06 = 7942 bound's
units (the second consumer's check vs the 5311 word bound); (i) the
record tail's +8/+0xC/+0x10 words' semantics and func_8003E268's
t0·100/13 computation; (j) D_800ABF1C/D_800ABF9C's consumers;
(k) g3org_jp's search cursor (code-as-data spelling); (l) the menus'
record-build equivalents (pass 132's open (f), unchanged).

## Errata / corrections (supersedes pass 132 where they overlap)

- pass 132 §3 "func_80045F54: Zero jal callers in the g3_jp corpus
  (call site outside the corpus or code-as-data: OPEN)" -> CLOSED: the
  caller is func_80045ED4 in the SAME row, via `bnez $v0,
  func_80045F54` — a tail-call branch, not a jal.  Census lesson
  banked: caller scans must include bxxz-to-glabel branch targets for
  tail calls.
- pass 132 §3 "D_800AC16C = the WRITE-SIDE cursor" -> NAMED: the code
  calls it the move_counter (its own printf); its producer chain is
  decoded (2 × the streamed record tail's +0x10 halfword, armed by
  D_800AC494), not just "2 writers / ~40 readers".
- pass 132 §1 "the cmd-2 arm's double memset" -> the reset program is
  ALSO banked verbatim as the code-as-data dlabel intr_restart_commit
  (0x80045AB4): two jal 0x80047FCC memset-helper calls on the exact
  two bands, then j func_80045B8C — consistent with pass 131's blob
  reading; the memset arm and the blob are the same program in two
  skins.

## 11. Addendum — the D_800CFA54 band BUILDER decoded (open (a')'s
     producer side; same window, second commit)

The exporter func_800264C0's enclosing function is **func_80026268(a0,
a1)** (0x70 bytes): the prologue maps the two IN pointers —
`addu $s7, $a0; addu $fp, $a1` — so the (base, count) handoff rides
the caller's out-pointers through s7/fp, and the tail func_800264C0
(same frame) fills them.  func_80026268's build program:

1. get_game_info(6) -> s5 (the pilot filter), get_game_info(7) -> s6
   (the completion-bit mask); s2 = **D_80076C7C** = the PILOT TABLE:
   {&"NONE", 0} {&"FRANK", 0} {&"REIKO", 1} {&"JOHNSON", 2}
   {&"SHARK", 0x00040004} terminator -1 (8-byte stride {ptr, flag};
   strings at D_800AB2C4/B2CC/B2D4/B2DC/B2E4).
2. func_800262D8/func_80026304 (the walk): for each table row until
   the -1 terminator: keeps rows whose flag passes the s6 mask
   (`and v0, s6, flag` != 0) OR whose +2 halfword passes the s5 filter
   (`slt s5, v0` taken); keeps -> **strcpy(D_800CFA54 + s3·0x14,
   [s2])** = the pilot NAME inline at record +0x00, then +0x0C = 2,
   +0x10 = -1 (s4).  (The +0x04/+0x08 fields stay unwritten for table
   records — the pass-132 "+0x08 unwritten" observation generalizes.)
3. func_80026354/func_80026380 (the mission-name gate): get_game_info(0)
   (the mission flag), func_80045BAC() = the E02 getter (pass 132's
   twin); the visible fall-through path can NEVER reach the
   gate-record builder (the bne/beqz chain forces E02 == 1 AND
   E02 == 0 simultaneously) — func_80026390 is entered ONLY from the
   dispatcher outside the carved corpus (no jal/branch refs in the
   corpus; zero refs to func_80026354/func_80026380 too — the whole
   builder cluster shares the walk tick's dispatcher gap).
4. func_80026390 (the gate-record builder, dispatcher-entered):
   +0x00 = lw [gp+0x80] AND +0x04 = lh [gp+0x84] — with the g3_jp gp
   anchor 0x800AB9E8 these are **D_800ABA68** = the string "NONE" —
   the gameinfo id-4 mission-name buffer (pass 85: branch-A faults
   store set_game_info(4, &"NONE"); pass 87: the selector latches
   record+2 into it).  So the gate record copies the CURRENT MISSION
   NAME inline as a 6-byte word+halfword pair, +0x0C = func_80045C10()
   = lh E06 (the slot), +0x10 = 0.  Pass 132's "the pass-79
   reset-string pointer" gloss CORRECTED: it is the mission name.
5. func_800263F4 (the census append): get_game_info(0), then
   func_8002B22C(-1, flag, s5, sp+0x20, out sp+0x24/28/2C) — pass 85's
   per-pilot census builder (the save-file name dispatch); if the
   [sp+0x2C] count > 0, a stride-0x14 copy loop appends its records
   (+0x0C/+0x10 from the census list).
6. Tail func_800264C0: `[s7] = &D_800CFA54; [fp] = s3 (the count)`.

So the band = the **mission-end pilot roster**: the filtered pilot
names (from the table, flags {0, 0, 1, 2, 0x14}), the current mission
name (the gate record), and the per-pilot census records; the receiver
(the dispatcher outside the carved rows) reads them through the two
out-pointers.  Record shapes: table = {name inline 8B, -, -, 2, -1};
gate = {mission name 6B word+halfword, ..., E06, 0}; census = {name,
..., slot, word} from func_8002B22C's list.  The +0x08 field stays
UNWRITTEN by all three builders (the pass-132 open narrows but does
not close: the receiver may write it behind the handoff).  The EU/menu
equivalents (pass 132's open (f)) keep the same signature shape where
present; the menus/boots do not carry the 0x80/0x84($gp) gate-record
signature — their rosters are built differently (still open).

Banked in scripts/pass133_playrec_payload.py (section F/G/H/I) plus
this hand decode; the script output printed the pilot-table walk
context via the section-A printf users and the D_80076C7C census.

