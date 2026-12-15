# R1 pass 89 — the player-record head+0x2 field: the launcher's record
# initializer, the restart-block carrier cycle, and the module-exit
# snapshot

Closes the worklog Next (7) (pass 82/24's open item — the head+0x2
runtime meaning, marked runtime territory). The field is the per-player
CARRY CELL: initialized 0 by the launcher's own player-record
initializer, carried across module swaps through the restart block
(cells 0x80010E06/08), snapshotted out at module exit, consumed at
module entry, and read in-game as the rank-cell class offset. All
addresses g3_jp unless stated; docs only, zero tree change.

## 1. The launcher's player-record initializer — func_800353DC

mainmenu_jp func_800353DC.rowdef.s (0x800353DC..0x800356C4, 0x2E8
bytes): the gameinfo header wipe FIRST (the same four stores as
g3_jp's func_800252A8 — 0x80010000 = 0, +2 = 0, +4 = 0, +6 = -1), then
**a2 = 0x80010008** (the player-record base) + the same init-constant
block (t1 = 1, t6 = 2, t5 = 3, t4 = 5, t3 = 0x7F, t2 = 0x2D, a1 = -100,
a0 = 100, v1 = 0x80010032), then the per-record init loop .L80035434
(v1-relative stores covering one 0x2C record; the cursor advances per
record):

head+0x0 = 0, **head+0x2 = 0** (v1-0x28 = 0x8001000A — the id-0x11
field boots at ZERO), head+0x4 = 1, head+0x6 = 0, head+0x8 = 2,
head+0xA = 3, head+0xC = 5, head+0xE = 0, head+0x10 = 1, head+0x12 = 0,
head+0x14 = 0x7F, head+0x16 = 0x2D, head+0x18 = 0, head+0x1A = -100,
head+0x1C = -100, head+0x1E = 100, head+0x20 = 100, head+0x22 = -100,
head+0x24 = -100, head+0x26 = 100, head+0x28 = 100, head+0x2A = 0.

So the launcher initializes the player-record area itself (the mainmenu
module's own copy of the initializer — the pass-79 "initializer
boot-module-only" reading extends to the launcher for the PLAYER family,
and the field map's defaults are now byte-read: the 0x7F/0x2D pair and
the ±100 tail are the head's built-in defaults).

## 2. The carrier cycle — head+0x2 ⟷ the restart block's cell08

The complete id-0x11 (head+0x2) writer census stands at the restart
consumes only: func_80045A54 (func_800459D4 mode 1: set_player_info
(0x11, lh cell06, lh cell08)) and the mode-3 double (intr_start_aux6)
— plus the sces boot twin (func_800248C8.s 0x800253A4: a2 = lh
D_80010E08 → the boot's set_player_info twin). And D_80010E08's writers:

1. **func_80045C60** — THE MODULE-EXIT SNAPSHOT (the function containing
   func_80045C10, 0x80045C20..): gated lh D_800AC1DC != 0, then a1 =
   lh D_80010E06 (the player index), **v0 = get_player_info(0x11, a1)**
   (the indexed player's head+0x2), **D_80010E08 = v0** — the value
   copied INTO the restart block at exit; then lh D_80010E04 == 2 →
   func_80045BCC(-1) (the pass-85 band-tail companion call).
2. **func_80045968 — THE RESTART-BLOCK RESET** (new): cells 0x80010E00/
   02/04 = 0, **0x80010E06 = -1** (no player selected), **0x80010E08 = 0**,
   then `memset(0x80010E0A, 0xFF, 0x52FC)` — the ENTIRE below-image
   block wiped to 0xFF past the header cells (the pass-85 band tail's
   func_80045C10/cell06-08 family sits inside this cleared span).
3. the boot initializer (sces func_800252C8: cell06 = v0, cell08 = 0).

So the value's runtime shape: **head+0x2 = a per-player value persisted
across the module swaps via the restart block** — exit: head+0x2 →
cell08 (func_80045C60); entry: cell06 (the player index) + cell08 (the
value) → set_player_info(0x11, ...) (func_800459D4 mode 1/3); reset:
both zeroed by func_80045968. The consumer in-game: func_80046D80's
rank-cell class = 0x710 + v0 + k*4, gated v0 != 0 (pass 82), plus the
metric formatter's getter sites (pass 24's census).

## 3. The cross-module twins

The same carrier pattern exists in every game module: g3org_jp has its
own setter/getter twins (func_800260F8.s — the 0x80010008 base pair),
its own cell08 read/write pairs (func_80042DEC.s 0x80042EE4/0x800430FC:
lh cell08 → the set_player_info twin's a2; the 0xFF-memset reset arm),
and g3org_eu mirrors at func_80042A54/0x80042D1C. So the head+0x2
carrier is a campaign-wide mechanism, not a g3_jp local.

## 4. Verified vs inferred, and what stays open

VERIFIED: the launcher initializer's head field map word-by-word (all
22 stores); the header wipe's four stores; the exit snapshot's gate +
copy + the == 2 arm; the block reset's five stores + the memset span;
the mode-1/3 consume arguments (pass 85); the g3org twins' cell08
pairs; the sces boot twin's a2 source.

INFERRED (labeled): "the per-player carry value" as the field's ROLE
(from the carrier cycle's shape — the value's semantic content beyond
"the rank-cell class offset" is not pinned by any string or table);
the D_800AC1DC gate as "the hand-off armed" test (cell named in pass
24's census but semantically open).

OPEN: (a) the non-zero ORIGIN of head+0x2 — the extracted surfaces'
id-0x11 writers all consume cell08, whose writers all read head+0x2 or
zero; if the shipped flow ever carries a non-zero value it enters
through a set_player_info twin call outside this census (the setter
jtbl's scattered order could also expose head+0x2 under another id) —
recorded as the honest gap; (b) D_800AC1DC's writer (the hand-off arm
cell); (c) the head defaults' meanings (0x7F/0x2D and the ±100 tail —
shape only).

## 5. The worklog Next list — status

With this pass the fire-38 Next list is fully cleared: (1) the band
dispatch + fetch pair (pass 85), (2) the sprintf per-conversion (pass
86), (3) D_800ABE44's writer (pass 87), (4) the id-3 latch producer
(pass 87), (5) the D_800AC5BC nibble (pass 88), (6) the D_801651F0
reader (pass 88), (7) this pass. Next (8) = the disc-link return
(dead links, day ~38 — the fresh-set request rides the report).
