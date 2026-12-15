# R1 pass 79 — the gameinfo state blocks: the region layout, the get/set field map, and the boot-only initializer

Closes pass 78's open question (1) (the worklog Next (1)): the state blocks' full
field map — base A 0x800100B8 / base B 0x800105F0, the sizes, and the
+0x2/+0x4/+0x534 writers. Companion to pass 78 (the TEXT queue's content side,
whose 46DEC gate reads two of these fields). All addresses g3_jp unless stated.

## 1. The region: one 0x538-stride record array below the image

The "two state blocks" are adjacent records of ONE array. Base B (0x800105F0) =
base A (0x800100B8) + **0x538**; the initializer's loop advances both its
destination (t2) and its tail-cell pointer (t1) by 0x538 per iteration over
exactly two iterations (`slti $v0, $t3, 0x2` at 0x8002557C). Each block's last
halfword sits at +0x536: block A's is 0x800105EE (= the accessor's a1+0x5EE
cell), block B's is 0x80010B26 (= the a1+0xB26 fallback cell) — the "fixed
cells" of pass 78's id-12 arm are the SAME field of each record, read
A-directly with a B-fallback. The eight cells at 0x80010B28..0x80010B37 begin
the region's tail AFTER block B (0x80010B28 = B + 0x538).

Full region map (0x80010000..0x80010B38, all below-image RAM — every module
loads at t_addr 0x80020000 per config/exe.json, so this region persists across
all module swaps; the sound chain's below-image resident pattern, pass 14):

| range | content |
|---|---|
| +0x000 | MISSION selector (halfword; 0 = block A, nonzero = block B) |
| +0x002 | TV_MODE (halfword) |
| +0x004/+0x006 | cells (init 0 / -1) |
| +0x008..+0x0B7 | FOUR 0x2C-byte records (init-only; see §3) |
| +0x0B8..+0x5EF | STATE BLOCK A (0x538) |
| +0x5F0..+0xB27 | STATE BLOCK B (0x538) |
| +0xB28..+0xB37 | eight fixed halfword cells (the id-8..11/13..15/17 field row) |

## 2. The accessors are gameinfo.c — get_game_info / set_game_info

The setter's per-arm diagnostic strings name BOTH functions and the original
source file. The default arm prints `"%s(%d):Invalid mode switch in
get_game_info()\n"` with a1 = D_80020174 = **"gameinfo.c"** (D_80020450, line
0x194); the setter's default arm prints the same frame as
`"...Invalid mode switch in set_game_info()\n"` (D_800203D4, line 0x140). So:

- **getter func_80025944 = get_game_info(id)** — pass 78's 18-entry map is
  table-verified against jtbl_80020480 (every entry resolved to the arm
  address; id 17 = the lhu 0xB36(a1) arm confirmed).
- **setter func_80025590(id, value) = set_game_info** — the mirror accessor:
  same base selection (lh D_80010000; s1 = 0x800100B8 else +0x5F0), an 18-entry
  jtbl_80020408, shared epilogue func_80025930, and a per-arm range check whose
  FAILURE prints the field's name. The 12 checked arms name 12 fields:

| id | field (from the diagnostic string) | target | check |
|----|-------------------------------------|--------|-------|
| 0 | MISSION | region+0x0 (the selector itself) | (u16)value < 2 |
| 1 | TV_MODE | region+0x2 | < 2 |
| 2 | LEVEL | block+0x0 | (u16)(value-1) < 4 (1..4) |
| 3 | (unnamed — no check) | block+0x2 | none |
| 4 | PARTNER NAME | block+0x4 strcpy | strlen < 10 ("Too long PARTNER NAME") |
| 5 | PLAY_RECORDING | block+0xE | (u16)(value+1) < 5 (-1..3) |
| 6 | CLEAR_LEVEL | block+0x10 | < 5 |
| 7 | (unnamed — no check) | block+0x12 | 0 → clear; else \|= (OR-write arm) |
| 8 | PAUSE_DISP | 0x80010B28 | < 2 |
| 9 | (unnamed — no check) | 0x80010B2A | none |
| 10 | MUTEKI_MODE | 0x80010B2C | < 2 |
| 11 | MAP_COUNTER_DISP | 0x80010B2E | < 2 |
| 12 | SUPER_BLASTER | block+0x536 | (u16)(value+1) < 2 ({-1, 0}) |
| 13 | (unnamed — no check) | 0x80010B30 | none |
| 14 | (unnamed — no check) | 0x80010B32 | none |
| 15 | TUNE_LEVE (sic — the original typo) | 0x80010B34 | < 2 |
| 16 | PARTNER_G_NUM | block+0x534 | < 4 |
| 17 | (unnamed — no check) | 0x80010B36 | none |

Setter id 0 writes the selector cell itself — the MISSION field IS the
block-selection switch (0 = attract/non-mission state block A, 1 = the
in-mission block B). The getter's id-12 arm reads block A's SUPER_BLASTER
(a1+0x5EE) and, when it is the -1 sentinel, returns `!block B's` (a1+0xB26) —
the cross-block read the setter's selected-block write feeds.

The PARTNER NAME is an IN-BLOCK buffer (≤9 chars + NUL), not a pointer: the
getter's id-4 arm returns the address block+0x4 (`addiu $s0, $v1, 0x4`); the
setter's id-4 arm strcpy's into it. Pass 78's "string pointer" wording is
corrected: the block holds the string.

## 3. The block field map (per 0x538 record) and its initializer

The initializer func_800252A8 (the head: sh zero → D_80010000, +0x2, +0x4;
sh -1 → +0x6; then the 4-record loop; then the 2-block loop) writes:

| block offset | init value | field |
|---|---|---|
| +0x0 | 2 | LEVEL |
| +0x2 | -1 | the unnamed id-3 flag |
| +0x4 | lw 0x800AB2C4 = "NONE\0" | PARTNER NAME (first 4 bytes) |
| +0x8 | lb 0x800AB2C8 = 0 | PARTNER NAME (5th byte, the NUL) |
| +0xE | -1 | PLAY_RECORDING |
| +0x10 | 0 | CLEAR_LEVEL |
| +0x12 | 0 | the OR cell |
| +0x14..+0x513 | four 0x140-byte tables copied from D_8007677C / D_800768BC / D_800769FC / D_80076B3C (contiguous 10-row x 0x20 tables = 40 records) | the block's record area |
| +0x514 (byte), +0x51C (word), +0x524, +0x526 | 0 | zero tail |
| +0x534 | 0 | PARTNER_G_NUM |
| +0x536 | 0 | SUPER_BLASTER |

Both default-name sources are the same 5-byte string: D_800AB2C4 = "NONE" (the
init copy) and D_800ABA68 = "NONE" (the setter(4, ...) reset string). The four
0x2C-byte records at region+0x8 (values per record: 0, 0, 1, 0, 2, 3, 5, 0, 1,
0, 0x7F, 0x2D, 0, -0x64, -0x64, 0x64, 0x64, -0x64, -0x64, 0x64, 0x64, 0 — the
0x7F/±0x64 volume-class constants) have NO reader in the static g3_jp image
(the in-window access census finds only the init's writes; they are outside
the accessor's 18-id field set and below gp's 16-bit-reachable window) — a
negative result, cross-module readers (mainmenu/sces) are the follow-up.

## 4. The initializer is BOOT-MODULE-ONLY (the g3_jp copy is unreached)

func_800252A8 and the base-pointer getter func_800252A0 have ZERO references
in the whole g3_jp carve: no named jal/j, no raw jal/j word
(0x0C0094AA/0x080094AA/0x0C0094A8/0x080094A8), no pointer word
(0x800252A8/0x800252A0) — swept byte-exact across every g3_jp .s file.

The BOOT module carries the twin: sces_00269's func_80023AD8 is the same
initializer (sh zero → D_80010000 at 0x80023ADC, the 0x538 stride at
0x80023DA8/DB4), and it has exactly ONE caller — **sces_00269's boot chain
func_8002180C** at 0x80021844, right after SetMem(2)/SetVideoMode(1)/graphics
init and before the rest of boot. So the region is initialized ONCE at cold
boot by the license/boot module, then persists below-image across every module
swap; each swapped-in module (g3_jp's func_800252A8, the g3_eu twins at the
same addresses, mainmenu/g3org's copies) carries its own unreached twin. The
slps_00270 (JP boot) twin is the same claim with its carve pending (scan lane)
— inferred, not yet byte-verified.

## 5. The live-id call census (getter + setter)

Named call sites (the 0x5196000C/0x6495000C byte sweep + the jal census):
getter 22 sites, setter 6 sites. Live getter ids: **0, 1, 2, 3, 4, 6, 7, 8, 9,
11, 13, 14, 16** (ids 12, 15, 17 have no named caller). Live setter ids:
**3, 4, 5, 6, 7, 12**. The keyed semantics:

- func_80022B6C (boot): if D_800ABFC4 == 1 and get(6) CLEAR_LEVEL >= get(2)
  LEVEL → set(6, LEVEL) — the clear-level progression latch.
- func_80022CB0 (mission-result path, D_800AC164 == 2): if get(3) == 1 and
  gp+0x18 (0x800AB284) != 0 and D_800ABE44 ∉ {-1, 2} → set(7, gp+0x18) (the OR
  cell absorbs the flag); then if get(2) == 4 and gp+0x18 == 8 → **set(12, -1)
  SUPER_BLASTER := -1** — the level-4 super-blaster unlock.
- func_80046220: set(5, -1) PLAY_RECORDING reset. func_80046298: set(3, -1) +
  set(4, &D_800ABA68 "NONE") — the attract reset pair (both behind
  func_800459D4(0)).
- func_80046DEC (pass 78's double test): get(3) == 1 && get(16) == row field —
  the unnamed flag gates the TEXT queue's STRING arm; the comparand is
  PARTNER_G_NUM.
- func_80046830 (the TEXT band): get(4) = the PARTNER NAME buffer for strcpy.
- func_80045BCC: a0 == -1 → get(0) MISSION (the selection read).
- func_8002E974: get(1) TV_MODE == 1 → branch (the TV-mode display gate).
- func_8002F224: get(8) PAUSE_DISP → builds the {0x51, 0x1F8} pause packet.
- func_800232D0: get(11) MAP_COUNTER_DISP == 1 → the map-counter display path.
- func_80022F24: get(9) == -1 → branch (the unnamed 0xB2A cell's -1 default).
- func_800234D4/func_8002375C: get(8) vs gp+0x0.
- func_800244B0: get(13) (unnamed 0xB30 cell) vs 4; func_8002451C: get(14)
  nonzero → the D_800AC0B4 reset path; the same id-14 read in
  func_8004053C/80044738/800448E0 gates the same resets.
- func_80026268: get(6) then get(7) (CLEAR_LEVEL and the OR cell).

## 6. The code-as-data band hides more accessor calls (scan-lane finding)

The region 0x80022850..0x80022AE4 (data rows data_80022800.data.s /
data_80022878.data.s) is CODE the scanner classified as data — the words
decode to real instructions: getter calls with a0 = {2, 3, 4, 5, 10, 16}
(0x80022878 id 10 MUTEKI_MODE, 0x80022888 id 5 PLAY_RECORDING with a <4 range
test, 0x800228B8 id 3, 0x800228D0 id 4, 0x80022950 id 2, plus 0x80022878-file
sites) and setter calls set(3, -1), set(4, "NONE"), set(16, ...) preceded by
func_800459D4 (0x0C011675) — a SECOND copy of the attract-reset setter pair,
plus PARTNER_G_NUM/MUTEKI_MODE writes, ending in an lw ra, 0x3C(sp) epilogue.
The owning function(s) are unrecovered — this band is the scan lane's material
(recorded here so the accessor census is not read as complete: the band adds
live getter ids 5 and 10 and a live setter id 16).

## 7. EU twins

g3_eu func_80022B5C.s carries the accessor family at the SAME addresses:
getter 0x80025944 (jtbl_80020498 = JP jtbl_80020480 + 0x18, the uniform shift),
setter 0x80025590 (jtbl_80020420), init 0x800252A8, base getter 0x800252A0.
The twin claim rests on the shared base-selection sequence and jtbl structure
(verified for the getter's dispatch; the setter arms were not re-walked
instruction-by-instruction in EU this pass).

## 8. Verified vs inferred, and the open questions

VERIFIED: the 0x538 stride (both from the base delta and the loop's addiu
pair), the full region map, the 18-entry setter jtbl arm map with the 12 named
fields, the getter jtbl confirmation of pass 78's map, the in-block PARTNER
NAME buffer, the init's per-field values, the "NONE" defaults, the
boot-module-only initializer with its single sces caller, the live-id census
(named sites), the CLEAR_LEVEL latch and the SUPER_BLASTER unlock semantics.

INFERRED (labeled): the MISSION selector doubles as a 0/1 mode flag (both
readings fit the code; the string says MISSION); the unnamed id-3 flag's
game-meaning (pass 61's "timid" hypothesis stands, now with the -1-init and
the attract-reset evidence); the four 0x2C records' purpose (volume-class
constants, init-only in JP); the slps_00270 boot twin (carve pending).

OPEN QUESTIONS:
1. The code-as-data band 0x80022850..0x80022AE4: recover the owning
   function(s) (scan lane) — it carries the second attract-reset pair and the
   MUTEKI_MODE/PLAY_RECORDING/PARTNER_G_NUM writes.
2. gp+0x18 (0x800AB284)'s writer (the flag the OR cell absorbs; == 8 unlocks
   the super blaster).
3. The four 0x2C records' readers (cross-module: mainmenu/sces/g3org).
4. The four 0x140 tables D_8007677C..D_80076B1B (40 records x 0x20) — the
   block's record area's content (pairs with pass 61's record-layout item).
5. The mainmenu_jp func_80038318 rowdef walk over both bases (the mainmenu
   consumer entry point).
6. The unnamed cells 0xB2A/0xB30/0xB32/0xB36's producers (only init writes +
   the reads above are known).
