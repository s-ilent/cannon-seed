# R1 pass 87 — D_800ABE44's runtime writer and the WAIT_FOR_RESTART
# dispatcher; the mission-end reset twin; the id-3 cell's setter-side
# producer; the corrected nine-site set_game_info census

Closes pass 84's open questions (c) and (d) (the worklog Next (3)+(4)).
The record-index word D_800ABE44 gets its non-(-1) writer — the
WAIT_FOR_RESTART mode-0 record walk — and the gameinfo id-3 cell gets
its setter-side producer (the mainmenu module's own set_game_info twin).
Companion to pass 84 (the reader's gates), pass 85 (the band's -1 parks
and restart modes). All addresses g3_jp unless stated; docs only, zero
tree change.

## 1. D_800ABE44's writers — complete census, open (c) closed

The store sweep (every `sh ..., 0xBE44(at)` — words 0xA4xxBE44 / raw
byte columns 44BExxA4) across g3_jp finds EXACTLY THREE store sites:

1. the band's exit store 0x80022AE0 (pass 85: v0 = -1 on every path);
2. **0x80043950 in func_80043930**: another -1 park;
3. **0x800439F8** — the NON-(-1) writer: `v0 = lhu 0x0(v1)` (a record
   row's FIRST halfword) → `sh v0, D_800ABE44`.

So D_800ABE44 = the selected record row's first halfword, parked at -1
by two reset sites and written once a row is selected. The pass-84
reader's gate `lh D_800ABE44 ∉ {-1, 2}` reads as "a row is selected AND
it is not the row whose first halfword is 2".

## 2. The owning function: the WAIT_FOR_RESTART mode dispatcher

func_80043828 (TU func_80033C44.s): opens with
`func_80022D9C(D_80021400)` — **D_80021400 = "WAIT_FOR_RESTART"**
(byte-read; the mode-name trace print). Snapshots: D_800ABEDC &= ~0x20
(stored back), D_800ABEA4 → D_800ABE9C, D_800AC56C → D_800ABFBC; a1 =
lh D_800ABE94 = the SYSTEM MODE; `sltu 7, a1` bail to func_80043920;
**jtbl_80021418[a1]** over modes 0..6:
mode 0 → func_80043930 (inline jal 0x800438A8 + j), mode 1 →
func_80043B5C, 2 → func_80043BDC, 3 → func_80043C68, 4 → func_80043CFC,
5 → func_80043D90, 6 → func_80043E2C — every arm rejoins at
func_80043920 (the common tail, lw ra / jr).

**func_80043930** (mode 0 = the state reset): func_80022DE0(D_80021438);
**D_800ABE44 = -1**; **D_800ABFEC = 0x308**; zeroes the cell family
D_8016AC18/1C/20 (words) and D_8016AC24/26/28 (halfwords); s0 = 0;
then the RECORD-AREA WALK (spimdisasm chunks func_800439B4/800439FC/
80043A00 = ONE tail-merged function; the loop back-edge at 0x80043A10
`bnez (row < 4), func_800439B4` with the cursor +0x8C per row):
v1 = &D_801474FC, a2 = -1, t0 = 0 (row counter), t1 = 1, a3 = -1, a1 =
lh D_800ABFC4. Per row (4 rows, stride **0x8C**):
  `v0 = lhu row+0x38`; copy to row+0x3A; if (short)v0 != 1 → exit;
  if lh D_800ABE44 != -1 → count (a2++); if a1 (D_800ABFC4) != 1 → exit;
  **D_800ABE44 = lhu row[0]** (the write at 0x800439F8); s0 = the row.
Exit piece: if a2 == 0 AND lh D_800ABFC4 == 1 → **row+0x3A = 7** (the
matched row's status word armed).

So the mode-0 reset scans the four 0x8C-stride record rows at
D_801474FC for the row whose +0x38 == 1 and stamps D_800ABE44 with that
row's first halfword (= 2 for the second row — the value pass 84's gate
excludes). OPEN (c) CLOSED: the non-(-1) writer = the WAIT_FOR_RESTART
mode-0 record walk; the -1 parks = the band (pass 85) + this reset's
own store.

## 3. The mission-end reset twin — func_80046298

In the mirror-dispatch TU (func_80044B4C.s), the chunk func_80046298:
gated `lw D_800AC17C; srav by a1; andi 1` (a bit test), then
**func_800459D4(0)** (restart mode 0 — arm nothing) + **set_game_info
(3, -1)** (0x800462D4) + **set_game_info(4, &D_800ABA68)** (0x800462E4)
— EXACTLY the band's branch-A choreography (pass 85 §6). A second arm
(0x8004627C) does func_800459D4(0) + set_game_info(**5**, -1) instead.
So the mission-end path repeats the reset pair in the g3 module itself:
id 3 → -1 and the partner name → D_800ABA68 (the reset string; the id-4
strcpy case applies). The band's branch A is the boot-side twin of this.

## 4. The corrected set_game_info caller census — NINE sites

The pass-84 lesson applies to CODE rows too: the raw-word jal sweep must
grep the .s BYTE COLUMN (the jal word 0x0C009564 appears in code rows as
bytes `6495000C`), not the .word value. Corrected census (g3_jp, nine
sites): func_80022B6C's tail 0x80022BB4 = set_game_info(**6**, s0) (the
metric-rank pair the accessor note recorded); the reader func_80022CB0's
two (ids **7** and **0xC** — pass 84 verbatim); **func_80046298's three
(ids 3, 4, 5)**; the band's three (ids 3, 4, 0x10 — pass 85). The EU and
other modules: ZERO occurrences of the byte column (their setters are
their own twins).

## 5. The id-3 cell — record+2, and its setter-side producer (open (d))

The getter jtbl_80020480[3] = 0x80025A28 = `lhu v0, 0x2(v1)` — id 3
reads the flag-selected RECORD's +2 (base A 0x800100B8 / base B
0x800105F0; the accessor note's id-2 case = record+0, id 5 = record+0xE,
id 6 = record+0x10, id 7 = record+0x12 — the record-block family). The
g3_jp setter's jtbl[3] = 0x800257BC = `sh s0, 0x2(s1)` — the id-3 store
at record+2, and the TV_MODE validation string (D_80020180, __LINE__
0xCF = 207) rides the case storing at the same +2 (the chunk-merged
case tails). THE PRODUCER: the **mainmenu module's own set_game_info
twin** — mainmenu_jp func_80038318.rowdef.s: the identical two-base
selector (lh 0x80010000 → s1 = 0x800100B8 / 0x800105F0 at
0x800356D8..0x800356F8), the 0x11 range check, its own jtbl_80021558,
and the **+2 store at 0x800357A0 with the same validate (val < 2) and
the same __LINE__ 0xCF printf** — so the selector module writes
record+2 (= 1) through its twin when the mission/TV-mode state is set,
and the g3 module's getter reads it back. The band's gate
`get_game_info(3) == 1` = "the selected record's +2 cell was set to 1 by
the selector before the module swap" (the below-image record region
persists across module swaps per pass 79). Open (d) closes at the
mechanism level: the latch is the selector's record+2 write; the only
g3-side writes are the two -1 resets (the band's branch A + func_80046298).

NAMING CAVEAT (recorded honestly): the cell's NAME is the setter's own
line-207 binding — the accessor note's table-order reading called id 1
"TV_MODE" (lhu 0x80010002, the HEADER +2), and the header +2 and record
+2 are DIFFERENT cells that both carry line-207 validation in their
respective cases; whether "TV_MODE" names the header cell, the record
cell, or both is a one-case-word check in the setter tables left open
here rather than guessed.

## 6. The wipe and the boot init map — byte-verified

func_800252A8 (the g3_jp wipe): header stores `sh zero → 0x80010000`
(mission = 0), `sh zero → 0x80010002` (header +2), `sh zero →
0x80010004` (partner buffer[0] = NUL), `sh -1 → 0x80010006`; then the
init-map constant block for the record area (t1 = 1, t6 = 2, t5 = 3,
t4 = 5, t3 = 0x7F, t2 = 0x2D, a1 = -100, a0 = 100, v1 = &0x80010032).

The BOOT-side record initializer = sces func_80023AD8 (the boot chain's
fourth call at 0x80021844): zeroes the 0x80010B28..0x80010B36 fixed-id
family, then the record-A loop at 0x80023BD4 over base 0x800100B8:
**record+0 = 2** (the LEVEL cell boots at 2), **record+2 = -1** (id 3
parked -1 at boot), the partner-name word = gp+0x8, the +8 byte = gp+0xC,
**record+0xE = -1** (id 5), **record+0x10 = 0** (id 6), **record+0x12 =
0** (id 7); then THREE 10-row × 0x20 table copies (ROM tables D_8004B620
/ D_8004B760 / D_8004B8A0) into record A at +0x14 / +0x154 / +0x294
(the pass-79 "four 0x140 tables" — 0x154−0x14 = 0x294−0x154 = 0x140).
So id 3's boot value = -1, and the == 1 latch can only come from the
selector's write (§5) — the producer chain is now end-to-end.

## 7. Verified vs inferred, and what stays open

VERIFIED: the three-store D_800ABE44 census; the WAIT_FOR_RESTART
string and the jtbl_80021418 mode table; the mode-0 reset's cell family
and the record walk word-by-word (stride 0x8C, the 4-row cap, the
+0x38 == 1 filter, the D_800ABE44 = row[0] write, the +0x3A = 7 arm);
func_80046298's reset triple; the nine-site census with the byte-column
method; the getter/setter id-3 = record+2 from both jtbls; the
mainmenu twin's selector + validate + line binding; the wipe's four
header stores; the boot initializer's record-A init map and the three
table-copy loops.

INFERRED (labeled): the row's first halfword = "the row id" (from the
pass-84 gate's exclusion of 2 and the walk's selection shape); the
WAIT_FOR_RESTART print as a mode-name trace (string + call shape);
"the selector writes record+2 = 1 before the module swap" (the
persist-across-swap region is pass 79's banked reading; the exact
selector call-site value 1 is the setter's argument, not traced to a
specific menu event).

OPEN: (a) the TV_MODE name binding between the header +2 and the record
+2 (§5 caveat); (b) the mode 1..6 handlers of the WAIT_FOR_RESTART
dispatcher (func_80043B5C..func_80043E2C — untouched this pass); (c)
the D_801474FC record area's other consumers (the +0x38/+0x3A field
semantics beyond this walk); (d) the fourth 0x140 table (the initializer
shows three copies at +0x14/+0x154/+0x294; pass 79's "four" implies a
+0x3D4 copy — one more loop's worth of reading).
