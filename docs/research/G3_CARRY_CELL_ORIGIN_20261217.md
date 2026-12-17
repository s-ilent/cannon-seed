# R1 pass 101 — the carry cell's non-zero origin closes pass 89 open (a):
# mainmenu writes the station codes 0..4; the accessor model corrected to
# per-record 44-byte structs with symmetric id maps

Closes pass 89 open (a) (the non-zero ORIGIN of the per-record carry cell
— "if the shipped flow ever carries a non-zero value it enters through a
set_player_info twin call outside this census"). The hedge was right: the
origin exists and lives in mainmenu_jp, outside the pass-89 census. All
addresses g3_jp unless marked; docs only, zero tree change.

## 1. The accessor model, corrected and pinned

The player-info accessors are jtbl-dispatched over PER-RECORD 44-BYTE
STRUCTS at `0x80010008` (the record base = `0x80010008 + record*44`; the
*11*5*2 ladder in both heads). Both take (a0 = id, a1 = record[, a2 =
value]); the id range is 0x10..0x59 (`id - 0x10` indexes the table; the
bounds test `0x49 < id-0x10` errors):

- `func_80025AD8` = set_player_info (error string D_800204C8
  `"%s(%d):Invalid mode switch in set_player_info()"`, __LINE__ 0x1EA).
- `func_80025C1C` = get_player_info (error string D_80020628
  `"%s(%d):Invalid mode switch in get_player_info()"`; ids 0x13..0x1F
  among others map to the error arm — getter-invalid).

The id → field maps are SYMMETRIC (both jtbls dumped in full from the
baseline; first pass at this decode misread the index base and produced a
false asymmetry — corrected before writing, the dump script's row-index
vs id confusion):

| field | id(s) | launcher default (pass 89) |
|-------|-------|-----------------------------|
| +0 | 0x10 | 0 |
| +2 | 0x11 — THE CARRY CELL | 0 |
| +4 | 0x12 | 1 |
| +6 | 0x20 | 0 |
| +8 | 0x21 | 2 |
| +10 | 0x22 | 3 |
| +12 | 0x23 | 5 |
| +14 | 0x24 | 0 |
| +16 | 0x30 | 1 |
| +18..+22 | 0x40/0x41/0x42 | 0 / 0x7F / 0x2D |
| +24/+26 | 0x50/0x51 | 0 / -100 |
| +28/+30 | 0x56/0x52 | -100 / 100 |
| +32/+34 | 0x57/0x53 | 100 / -100 |
| +36/+38 | 0x58/0x54 | -100 / 100 |
| +40/+42 | 0x59/0x55 | 100 / 0 |

So pass 89's "head+0x2" naming = the per-record +2 (0x8001000A for record
0) — the launcher initializer's defaults and the field map stand; only
the WRITER CENSUS was incomplete.

## 2. THE ORIGIN: mainmenu_jp's station-code assigners

mainmenu_jp carries its own setter copy (error string 0x80021618, jtbl at
0x80021650, arms 0x80035C7C..0x80035D24 with the SAME offsets, entry
≈0x80035C0C — the row is data-classified in the extract; the arms read
straight from the baseline). Its 46 call sites (raw-jal census) include
**EIGHT id-0x11 sites** — the carry-cell writers pass 89's census missed:

1. **THE FIVE SIBLING ASSIGNERS** (the func_800314D0.s row family,
   ~0x140 each): sites 0x8002F514 (a2 = 0), 0x8002F654 (a2 = 1),
   0x8002F794 (a2 = 2), 0x8002F8D4 (a2 = 3), 0x8002FA14 (a2 = 4) — each
   `set_player_info(0x11, s0, N)` with N = THE STATION CODE as a literal
   (a2 = `addu a2, zero, zero` for 0; `ori a2, zero, 1/2/3/4` for the
   rest) and a1 = s0 (the record/station index). Each ends with a
   companion call (a0 = 0x80099400, a2 += 0x1E — a per-station display
   step; 0x80099400 is below-image runtime data, not a string).
2. **The table-driven loop** at 0x80036744: a 4-iteration loop writing
   `lw 0x0(0x800D05E4 + k*4)` into record k's carry cell (below-image
   table, mainmenu image ends 0x800CA000).
3. **The struct-reader site** 0x8005A160 (func_80062B04.s): reads a
   struct's +6/+8 halfwords into (record, value) and writes them.
4. **The clear site** 0x8002E5C0 (func_80030348.s):
   set_player_info(0x11, 3, 0).

## 3. The g3_jp census completion — the D_800CFE14 save-slot pair

Two NEW g3_jp id-0x11 sites, both raw-word-jal'd from the boot driver
(data row data_80022878 — the pass-93 lesson: invisible to named greps):

- `func_8002658C` (0x8002658C) = the SNAPSHOT: for s0 = 0..3,
  `D_800CFE14[s0] = get_player_info(0x11, s0)` — the four carry cells
  saved into a 16-word-slot below-image table (0x800CFE14, 0x170 bytes
  before the pass-15 tone array).
- `func_800265E4` (0x800265E4) = the RESTORE: for s0 = 0..3,
  `set_player_info(0x11, s0, D_800CFE14[s0])`.
- Callers: raw words 0x0C009963 / 0x0C009979 at 0x800224E0 (the driver's
  EARLY part — before the launcher initializer runs) and 0x80022704
  (AFTER the master loop's return at 0x800226F4, before the module-exit
  handler).

So the below-image table is the boot's own carry persistence: snapshot
the four cells at boot, let the session run, restore them after the
session ends. The D_800CFE14 pair CONSERVES (its values originate from
the cells themselves); the only NON-conserving writers are mainmenu's
station assigners (§2.1) and the table loop (§2.2).

## 4. Open (a)'s answer

**The non-zero origin exists: the mainmenu flow writes the per-station
codes 1..4 (and table values) directly into the carry cells.** The full
writer set is now: the launcher initializer (+2 = 0, pass 89), the g3
entry consumes (cell08 — conserved), the g3 exit snapshots (conserved),
the restart-block reset (0), the sces boot twin (0 at boot), the boot
driver's D_800CFE14 snapshot/restore pair (conserved), and mainmenu's
five sibling assigners + the 0x800D05E4 table loop + the struct-reader
site (THE sources of non-zero values). The value's role now has its
producer: it is the station/wing code the mainmenu flow assigns, and the
in-game consumer (pass 82's func_80046D80 class key `0x710 + v0 + k*4`)
selects the rank-row style by that code. The cycle with the boot driver
means a code written during one session persists into the next boot's
snapshot — soft-reset persistence for the station assignment.

## 5. Verified vs inferred; opens

VERIFIED (instruction-level / baseline reads): both accessor heads' ABI
and bounds; both jtbls dumped in full with the symmetric id→offset map;
the error strings and __LINE__ constants; the launcher-default table's
alignment with the id map (pass 89's map re-checked against the offsets);
mainmenu's setter copy (jtbl 0x80021650, arms, error string 0x80021618);
the 46-site caller census; the eight id-0x11 sites' a2 sources (the
literals 0/1/2/3/4 read from the delay/fallthrough slots); the
D_800CFE14 pair's bodies and their raw-word callers at 0x800224E0/
0x80022704; the mainmenu image extent (0x800CA000) vs the below-image
tables (0x800D05E4, 0x80099400, and g3_jp's 0x800CFE14).

INFERRED (labeled): the station-code reading of the literals 1..4 (the
five sibling family's shape + the pass-82 class consumer make it the
natural reading; no string names it); the companion call 0x80026784 as a
display step; the boot driver's snapshot-before-launcher /
restore-after-session ordering (the raw-jal addresses against the
pass-93 flow).

OPENS (new/labeled): the five sibling assigners' callers (which mainmenu
states invoke them); the 0x800D05E4 table's writers; the 0x8005A160
struct's owner (func_80062B04's role); the sces/slps boot twins' full
id-0x11 site sets; the D_800CFE14 region's collision surface (what else
writes 0x800CFE14..0x800CFE23 — the sound work area adjacency).
