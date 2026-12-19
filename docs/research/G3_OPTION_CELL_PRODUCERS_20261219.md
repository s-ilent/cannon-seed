# R1 pass 118 — the unnamed option cells' producers: a full store census over all eight images finds exactly two writer channels for the whole 0x8001B28..0x8001B36 block — the cold-boot initializer's eight halfword seeds (id9 = -1, ids 13/14/17 = 0) and set_game_info's own arms — and nothing else; with pass 113's zero callers for ids 9/13/14/17, the cells are write-once-at-boot and the jogcon arming can never fire in retail

Closes pass 79/113/115's standing open (G3_GAMEINFO_STATE_BLOCKS
§208 item 6, restated in pass 113 §4 and pass 115's line): "the unnamed
cells 0xB2A/0xB30/0xB32/0xB36's producers (only init writes + the reads
above are known)". Docs only, zero tree change. Read-only over the true
baselines 8/8 MATCH.

## 1. Method

Three independent sweeps over each module's de-framed runtime payload
(the pass 116 deframe + normalization stack), covering every store
addressing channel:

1. pair-resolved absolute stores (lui r,0x8001 + ori/addiu r,r,lo, then
   sb/sh/sw off(r) with the resolved target in the cell set);
2. group-base-relative stores (the pair resolving to 0x800100B8 /
   0x800105F0, then sb/sh/sw at the B-cell offsets +0xA72/+0xA78/+0xA7A/
   +0xA7E from A and +0x53A/+0x540/+0x542/+0x546 from B), tracked across
   the whole span with clobber/jr resets — the accessor-style prologue
   idiom;
3. a completeness sweep with NO base-register assumption: every sb/sh
   word in the image whose immediate equals a cell offset, plus every sw
   whose aligned window covers a cell (sw 0xB28 would hide id9, sw 0xB30
   would hide id14, sw 0xB34 id17 — none exist).

## 2. Result

Every store to the option halfword block in all eight images belongs to
one of two channels; there are no others:

**Channel 1 — the cold-boot initializer's seed block** (eight `sh` via
the a3 = 0x80010000 register, at the tail of the initializer's record
seeding loop, pass 114's initializer entry +0xC8..+0xE8 in g3_jp):

| cell | id | seed |
|---|---|---|
| +0xB28 | 8 PAUSE_DISP | 1 |
| +0xB2A | 9 (unnamed) | **-1** |
| +0xB2C | 10 MUTEKI_MODE | 0 |
| +0xB2E | 11 MAP_COUNTER_DISP | 0 |
| +0xB30 | 13 (unnamed) | 0 |
| +0xB32 | 14 (unnamed) | 0 |
| +0xB34 | 15 TUNE_LEVE | 0 |
| +0xB36 | 17 (unnamed, jogcon) | 0 |

Initializer seed-block addresses (first/last sh): g3_jp
0x80025370..0x80025390, g3_eu 0x8002534C..0x8002536C, g3org_jp
0x80026018..0x80026038, g3org_eu 0x80025FAC..0x80025FCC, mainmenu_jp
0x800354A4..0x800354C4, mainmenu_eu 0x80035444..0x80035464, sces_00269
0x80023BA0..0x80023BC0, slps_00270 0x80023B78..0x80023B98.

**Channel 2 — set_game_info's own arms** (the s1-relative `sh` at the
arm ends; g3_jp 0x800256A8/0x800256B0/0x800256EC/0x80025728/0x80025730/
0x80025738/0x80025774/0x8002577C for ids 8/9/10/11/13/14/15/17 — the
same arms pass 116 verified token-identical eightfold).

The r0-base sb words the sweep surfaced (g3_jp 0x80086EA0, g3_eu
0x80021A14/18/1C, mainmenu_jp 0x8008BC50, mainmenu_eu 0x8008D9C0)
target absolute 0x0000B28/0x00000B30/0x00000B34 (base $zero), NOT the
0x8001 band — out of scope by address.

## 3. Consequences (the open's answer)

With pass 113's caller census (no set_game_info callers for ids 9/13/
14/17 anywhere, and the boot band's three setter calls carry ids -1/4/?
only) the cells are WRITE-ONCE-AT-BOOT in every retail image:

- **id 9 (0x8001B2A)**: seeded **-1** and never written again. The sole
  code reader (0x80022F94, pass 113's census; the getter sexts) reads a
  constant -1. The -1 seed is the same "unset" sentinel idiom as
  D_80010006 = -1 (pass 114).
- **id 13 (0x8001B30), id 14 (0x8001B32)**: seeded 0, never written;
  their readers (0x800244B8; 0x80024524/0x8004055C/0x8004477C/0x80044924)
  read constants 0.
- **id 17 (0x8001B36, the jogcon flag)**: seeded 0, never written. The
  pass-113 tie-in's arming `if (get_game_info(17) == 1) set D_800AB314`
  can therefore never fire in any of the eight retail images — the
  jogcon flag path is dead retail code unless something outside these
  images seeds the cell (no memory-card restore path exists — pass 114
  closed the card-layer option path negative, and this census confirms
  no bulk or partial writer of any width).

The seed block also completes pass 79 §4's boot init chain on the
DIRECT side: besides the boot-band accessor word calls, the initializer
itself seeds the whole option halfword row in one place — PAUSE_DISP
defaults ON (1), the cheat and display flags default OFF (0), the
unnamed id 9 defaults to the unset sentinel (-1).

## 4. Verified vs inferred

VERIFIED (byte-level, true baselines 8/8 MATCH): the two writer channels
and their full per-module addresses; the eight seed values; the absence
of every other store width/idiom over the cell set (pair-absolute,
group-base-relative, raw-immediate, and word-window sweeps all agree).

INFERRED (labeled): the "dead retail jogcon path" gloss (the byte facts
are the seed/census; the never-fires reading follows from them plus
pass 113's caller census).

Tool: the sweep is a one-shot inline scan (liveness-tracked base
registers + immediate sweep); not banked as a standalone script — the
method is fully specified in §1.
