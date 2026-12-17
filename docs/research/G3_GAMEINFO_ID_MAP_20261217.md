# R1 pass 102 — the gameinfo accessor id→field map, complete per-case:
# TV_MODE = the header +2 only; the record +2 is its own bare cell
# (pass 87 open (a) closes with a §5 correction); pass 23's table-order
# binding corrected

Closes pass 87 open (a) (the TV_MODE name binding between the header +2
and the record +2). Corrects pass 23's table-order id→name binding
(the honest gap recorded there). Independently corroborates pass 88 §2
(the fourth 0x140 table — open (d) was already closed there). All
addresses g3_jp unless marked mainmenu_jp/sces_00269; docs only, zero
tree change.

## 1. The two-base accessor structure

Both accessors build TWO bases in their prologues, and every case's
target register tells which home the field lives in:

- set_game_info(id, val) = func_80025590: `s0 = a1` (val saved first),
  then `a1 = 0x80010000` FIXED (the header base — a1 is overwritten
  after the val save), then the flag `lh v0, 0x80010000`: 0 →
  `s1 = 0x800100B8` (base A), ≠ 0 → `s1 = 0x800105F0` (base B) —
  s1 = THE FLAG-SELECTED record base. Range 0..0x11, jtbl_80020408,
  `jr v0` at 0x800255f0; range-error arm 0x80025918 prints
  D_800203D4 at line 0x140 = 320.
- get_game_info(id) = func_80025944: the same construction with
  `v1` = the flag-selected base and `a1 = 0x80010000` fixed;
  jtbl_80020480; range-error arm 0x80025aac prints D_80020450 at
  line 0x194 = 404.

So: `(a1)` targets = the header block at 0x80010000; `0xB28..(a1)`
targets = the fixed halfword array 0x80010B28..0x80010B36;
`(s1)`/`(v1)` targets = the flag-selected record.

## 2. The complete setter map — 18 arms, each per-case verified

Every arm was instruction-read from the true baseline (validate →
printf(file="gameinfo.c" D_80020174, line) → epilogue, or the bare
store in the jump's delay slot). The 12 validation strings each bind
to the ONE arm that carries them:

| id | name (own string) | store target | validation | line |
|----|-------------------|--------------|------------|------|
| 0x00 | mission | `sh (a1)` = **0x80010000 THE FLAG** | val < 2 | 200 |
| 0x01 | TV_MODE | `sh 2(a1)` = **0x80010002 header +2** | val < 2 | 207 |
| 0x02 | LEVEL | `sh (s1)` = selrec+0 | (val−1) < 4 → 1..4 | 265 |
| 0x03 | — bare — | `sh 2(s1)` = selrec+2 | none | — |
| 0x04 | PARTNER NAME | strcpy dst selrec+4 | strlen < 10 | 276 |
| 0x05 | PLAY_RECORDING | `sh 0xe(s1)` = selrec+0xE | (val+1) < 5 → −1..3 | 283 |
| 0x06 | CLEAR_LEVEL | `sh 0x10(s1)` = selrec+0x10 | val < 5 | 290 |
| 0x07 | — bare, OR-in — | selrec+0x12 `|= val` (0 clears) | none | — |
| 0x08 | PAUSE_DISP | 0x80010B28 | val < 2 | 214 |
| 0x09 | — bare — | 0x80010B2A | none | — |
| 0x0A | MUTEKI_MODE | 0x80010B2C | val < 2 | 226 |
| 0x0B | MAP_COUNTER_DISP | 0x80010B2E | val < 2 | 234 |
| 0x0C | SUPER_BLASTER | `sh 0x536(s1)` = selrec+0x536 | (val+1) < 2 → −1..0 | 313 |
| 0x0D | — bare — | 0x80010B30 | none | — |
| 0x0E | — bare — | 0x80010B32 | none | — |
| 0x0F | TUNE_LEVE | 0x80010B34 | val < 2 | 250 |
| 0x10 | PARTNER_G_NUM | `sh 0x534(s1)` = selrec+0x534 | val < 4 | 305 |
| 0x11 | — bare — | 0x80010B36 | none | — |

The setter strings (D_80020140 mission / D_80020180 TV_MODE /
D_800201B4 PAUSE_DISP / D_800201E8 MUTEKI_MODE / D_80020220
MAP_COUNTER_DISP / D_8002025C TUNE_LEVE / D_80020290 LEVEL /
D_800202C0 PARTNER NAME / D_800202F4 PLAY_RECORDING / D_8002032C
CLEAR_LEVEL / D_80020364 PARTNER_G_NUM / D_8002039C SUPER_BLASTER)
therefore bind to ids 0,1,2,4,5,6,8,0xA,0xB,0xC,0xF,0x10 — NOT the
pass-23 table-order reading "0x2..0x11 → PAUSE_DISP..SUPER_BLASTER",
which is retired. Six ids are bare (3, 7, 9, 0xD, 0xE, 0x11): no
string, no line, straight store.

## 3. The getter map — symmetric per id, one special arm

get_game_info's 18 arms mirror the setter ids exactly (verified
per-arm): id 0 `lh (a1)` = the flag; id 1 `lhu 2(a1)` → sign-extended
= header +2; id 2 `lh (v1)` = selrec+0; id 3 `lhu 2(v1)` = selrec+2
(pass 87's byte-read confirmed); id 4 returns the POINTER `v1+4`
(the name buffer address, symmetric with the setter's strcpy dst);
ids 5/6/7 = selrec+0xE/0x10/0x12; ids 8,9,0xA,0xB,0xD,0xE,0xF,0x11 =
`lhu 0xB28..0xB36(a1)`; id 0x10 = `lh 0x534(v1)`. The one special
arm: **id 0xC never returns the stored value** — it reads
`lhu 0x5EE(a1)` = base A + 0x536 (FIXED, not flag-selected); if that
is −1 it reads base B + 0x536 (`0xB26(a1)`) and returns −1 only when
base B's value is ALSO −1 (`nor` + `sltiu ..,1` + `negu`), else 0.
So `get_game_info(0xC)` = the dual-base probe "is SUPER_BLASTER −1
in BOTH record sets", returning −1 or 0 and never a stored value.

## 4. Open (a)'s answer — TV_MODE names the header +2 ONLY

- id 1's arm carries the TV_MODE string (D_80020180) and line
  0xCF = 207, and its store is `sh a0, 2(a1)` = **0x80010002, the
  HEADER +2** (g3 delay-slot store 0x8002566c).
- id 3's arm is BARE: `j` epilogue with `sh s0, 2(s1)` = the
  SELECTED-RECORD +2 (store 0x800257c0) — no string, no line, no
  merged tail. Each setter arm is self-contained; there are no
  chunk-merged case tails in this function.
- mainmenu_jp's twin (entry 0x800356C4, prologue identical, jtbl at
  0x80021558) repeats the structure byte-for-byte: id 1 arm
  0x80035768 with the twin's TV_MODE string (0x800212D0), line 0xCF,
  store `sh a0, 2(a1)` at **0x800357a0** = the header +2; id 3 arm
  0x800358f0 bare with the twin's selrec+2 store at 0x800358f4.

**THE PASS-87 §5 CORRECTION:** the twin's "+2 store at 0x800357A0"
that pass 87 read as "the selector writes record+2 = 1" is the ID-1
arm's delay-slot store — the TV_MODE HEADER write, not the record+2
write. The record+2 channel is the twin's id-3 arm plus the twin's
id-3 CALL SITES (below). The latch reading of the band gate
`get_game_info(3) == 1` stands ("the selector set the selected
record's +2 to 1"), but its byte path is id 3, not the TV_MODE case.
TV_MODE therefore names ONE cell: the header +2 (0x80010002). The
record +2 is its own bare, unnamed field.

## 5. The caller censuses — who writes what

- g3_jp set_game_info: **9 jal-shaped sites** (matches the banked
  census 6 + 3 raw words as one word-level population). By id:
  id 3 ×5 (0x80022a98 with a1 = −1 — the boot −1 reset; 0x80022aa8;
  0x80022d14; 0x800462d4; 0x800462e4 — the last two in the
  func_80046298 row), id 0x10 ×1 (0x80022ad0, a1 = −1), id 6 ×1
  (0x80022bb4), id 0xC ×1 (0x80022d40), id 5 ×1 (0x80046288).
  **The g3 module never writes the flag (0), TV_MODE (1), LEVEL (2)
  or PARTNER NAME (4)** — it touches only the run-state fields
  (record +2, +0xE, +0x10, +0x534, +0x536 and CLEAR_LEVEL). This
  refines pass 87 §5's "the only g3-side writes are the two −1
  resets": five id-3 sites total, two of which are the −1 resets.
- mainmenu_jp twin: **105 sites**. id 3 dominates (~25 sites: the
  per-record values incl. literals 0..4, `lw a1, 8(s0)` struct loads
  and gp-relative table loads — the same 0..4 station-code family
  pass 101 found writing the player carry cells). id 1 (TV_MODE)
  has exactly TWO sites, both in func_8002E5F4 (0x8002e76c with
  val = the function's own argument, 0x8002e798 with val = 0).
  id 0 (the flag) sites at 0x80024070 (the boot driver's data-row
  region) and in the 0x8002Exxxx/0x80033xxx/0x80034Exxx blocks.
  The bare fixed-array cells get real traffic too: id 9 (0x80010B2A)
  with values −1..5 (0x800349a0..0x80034aa8), id 7 = the OR-in cell
  with bits 1,2,4,6 seen (0x80034ad4..0x80034bfc) — selrec+0x12 is
  a bitmask cell, id 0xD/0xE with values 0..3.

## 6. Corroboration — the fourth 0x140 table (open (d) was pass 88's)

An independent re-walk of the sces boot initializer func_80023AD8
confirms pass 88 §2 exactly: FOUR 10-row × 0x20 unrolled copy loops —
D_8004B620 → record+0x14 (0x80023c00), D_8004B760 → +0x154
(0x80023c64), D_8004B8A0 → +0x294 (0x80023cc8), **D_8004B9E0 →
+0x3D4 (0x80023d2c)** — sources consecutive 0x140 apart, dests
tiling +0x14..+0x514. The walk also shows the WHOLE treatment runs
twice (t3 counts 2, t1/t2 stride 0x538 — BOTH record areas get the
identical init), and the record tail after the fourth table
(+0x514..+0x536 zeros, the +4/+8 partner-name word, the +2/±0xE −1
parks) completes the 0x538 record map. Pass 87 §6's "three copies"
was an undercount; pass 88's correction is right.

## 7. Verified vs inferred; opens

VERIFIED (instruction-level, true baseline; tree data rows
corroborate jtbl_80020408): both prologues' base construction; all
36 arms (18 setter + 18 getter) with their store targets,
validations, strings and __LINE__ constants; both modules' setter
arms (the twin's id-1/id-3 stores at 0x800357a0/0x800358f4); the
9-site g3 census and the 105-site twin census with id-literal
classification where the window is unambiguous; the sces four-copy
walk; the record-A/B init map's agreement with pass 87 §6.

INFERRED (labeled): the station/sub-record-code reading of the
record+2 values 0..4 (the pass-101 carry-cell symmetry makes it the
natural reading; no string names the cell); the bitmask reading of
selrec+0x12 (bits 1/2/4/6 seen at the OR-in sites); the boot-driver
region site 0x80024070's id/val (data-row context, args unresolved).

OPENS (new/labeled): the six bare ids' names exist only in caller
context (3 = pass 87's latch cell; 9/0xD/0xE/0x11 = the fixed-array
bare cells; 7 = the bitmask OR-in) — naming them is a caller-census
per-cell follow-up; the getter's id-0xC dual-base probe's purpose
(why BOTH bases must hold −1); func_8002E5F4's two TV_MODE sites'
states (which menu flow writes the header +2, and to what values);
the ambiguous-arg flag sites (0x8002e32c et al.) resolved at
site level rather than window level.
