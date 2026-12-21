# R1 pass 127 — THE SETTER RECONCILIATION closes pass 125's sharp open (a):
# the id/slot role split (the 0x2C-scaled term is the SLOT argument, the id
# only indexes the table), the 74-id jtbl_80020500 dispatch with 22 real
# field ids and 52 gap-error entries, the complete id -> record-offset field
# map (mirrored exactly by the getter's jtbl_80020660), the all-eight twin
# map with per-module table addresses, the 24/46/4 caller census with the
# full mainmenu id vocabulary, and the D_80010E0x argument-mailbox
# trampolines

Closes pass 125's remaining open (a) and pass 124's remaining open (2)
(the bank records' field map). All addresses RUNTIME. Docs only, zero
tree change. Byte evidence: g3_jp unless stated; all facts re-read from
the TRUE payloads (`scripts/pass127_setter_reconciliation.py`, banked,
29/29 word checks OK) + the carved rows in
`asm/g3_jp/nonmatchings/func_80022AFC.s` and
`asm/g3_jp/nonmatchings/data/data_80020000.data.s`.

Sanity at open: baselines 0/8 MISMATCH (the woven-era dumps — the
rollback signature), rehydrate re-provisioned, second audit 8/8 MATCH;
disc links 404 BOTH (EU+JP, the 2026-11-09 set, day ~46).

## 1. The signature correction — set_player_info(id, slot, value)

The carved body (func_80025AD8, 0x11C) decodes as:

    a1 = sext16(a1);  v0 = (3*a1) << 2 - a1 = 11*a1;  v0 <<= 2 = a1*0x2C
    record = a1 = 0x80010008 + a1*0x2C          <- the SCALED term is a1
    a0 -= 0x10;  k = sext16(a0)
    if (0x49 < k) unsigned -> error tail func_80025BF4
    v1 = record + 6                             <- the delay-slot addiu
    jr jtbl_80020500[k]                          <- k = (id - 0x10)

so **a0 = the field id** (accepted k = 0x10-0x10 .. 0x59-0x10, i.e. the
74 ids 0x10..0x59 — `sltu v0, 0x49, k` rejects only k > 0x49, one MORE
than pass 125's "< 0x49" gloss), **a1 = the slot / record index** (the
0x2C-scaled term pass 125 mis-attributed to the id), **a2 = the value**.
Pass 113's signature "(slot, id, value)" had the first two roles
swapped; the carry-cell doc's call form set_player_info(0x11, s0, N) =
(id, slot, value) is the correct reading.

## 2. The jtbl anatomy — 74 words, 22 field ids, 52 gap errors

jtbl_80020500 (g3_jp 0x80020500..0x80020624, 74 words) maps k = id-0x10
to one of the 22 store arms (0x80025B44..0x80025BF0, each `j
func_80025C0C` with the `sh a2, off(a1|v1)` riding the delay slot) or to
the error tail func_80025BF4 itself. THE ID -> FIELD MAP (record offset
= the arm's store offset against record/a1 or v1 = record+6; hw index =
offset/2; seed default from pass 125's record vocabulary):

| id | k | rec+off | hw | seed |
|----|----|---------|----|------|
| 0x10 | 0 | +0x00 | hw0 | 0 |
| 0x11 | 1 | +0x02 | hw1 | 0 (the station code) |
| 0x12 | 2 | +0x04 | hw2 | 1 |
| 0x20 | 16 | +0x06 | hw3 | 0 |
| 0x21 | 17 | +0x08 | hw4 | 2 |
| 0x22 | 18 | +0x0A | hw5 | 3 |
| 0x23 | 19 | +0x0C | hw6 | 5 |
| 0x24 | 20 | +0x0E | hw7 | 0 |
| 0x30 | 32 | +0x10 | hw8 | 1 |
| 0x40 | 48 | +0x12 | hw9 | 0 |
| 0x41 | 49 | +0x14 | hw10 | 127 (0x7F) |
| 0x42 | 50 | +0x16 | hw11 | 45 (0x2D) |
| 0x50 | 64 | +0x18 | hw12 | 0 |
| 0x51 | 65 | +0x1A | hw13 | -100 |
| 0x52 | 66 | +0x1E | hw15 | 100 |
| 0x53 | 67 | +0x22 | hw17 | -100 |
| 0x54 | 68 | +0x26 | hw19 | 100 |
| 0x55 | 69 | +0x2A | hw21 | 0 |
| 0x56 | 70 | +0x1C | hw14 | -100 |
| 0x57 | 71 | +0x20 | hw16 | 100 |
| 0x58 | 72 | +0x24 | hw18 | -100 |
| 0x59 | 73 | +0x28 | hw20 | 100 |

The id space is nibble-structured: the head trio 0x10-0x12, the 0x2X
block (5 fields), the lone 0x30, the 0x40-0x42 trio, and the full 0x50-
0x59 decade (hw12..21: 0x50-55 walk the even halfwords, 0x56-59 the
odd). The remaining **52 in-range ids are GAP entries that point at the
SAME error tail as the bound failure** — "Invalid mode switch in
set_player_info()" (D_800204C8, "gameinfo.c", line arg 0x1EA = 490;
pass 113's "line 328" was a misread) — so gap ids and out-of-range ids
behave identically. THE GETTER (func_80025C1C, jtbl_80020660) mirrors
the setter EXACTLY: 22 lhu arms (lhu s0, off(a1|v1) BEFORE the j, sll
in the delay slot — the opposite scheduling of the setter's j-then-sh),
the same 22-offset set, the same 22-id set, in ALL EIGHT modules; its
error tail prints line 0x241 = 577 (pass 113's "364" also a misread).

## 3. THE RECONCILIATION VERDICT — the paradox dissolves

The record array (slots 0..3) spans 0x80010008..0x800100B7: slot0
0x80010008..0x80010033, slot1 ..0x8001005F, slot2 ..0x8001008B, slot3
..0x800100B7 — **abutting bank A (0x800100B8) with ZERO overlap**. The
seed's phase-B four records ARE the setter's target array, and the
record halfword vocabulary is the field-default table. Pass 125's
"setter's first field (id 0x10) at 0x800102CE — INSIDE bank A's copy-1
span, last (id 0x58) at 0x8001149E" was the product of scaling the ID:
under the corrected map no setter write with slot <= 3 touches bank A,
bank B, the 0x80010B28 array, or the index cells; the true max write is
rec3+0x28 = 0x800100B4 (id 0x59). The slot>=4 spill into bank A's
copy-1 span is UNREACHABLE: no caller passes slot >= 4 (section 5; the
three apparent slot=5 sites are an a1-reload artifact — `addu a1, s0,
zero` at jal-4 carries the real register slot, the `ori a1, zero, 5`
pre-store is dead scheduling).

## 4. The all-eight twin map with per-module table addresses

Twin heads located by the invariant 17-word prologue window (the body
is byte-identical through the bound check; the per-module divergence is
the jtbl %hi/%lo pair and the error-string addresses):

| module | setter | set-tbl | getter | get-tbl |
|---|---|---|---|---|
| g3_jp | 0x80025AD8 | 0x80020500 | 0x80025C1C | 0x80020660 |
| g3_eu | 0x80025AB4 | 0x80020518 | 0x80025BF8 | 0x80020678 |
| g3org_jp | 0x80026780 | 0x80020500 | 0x800268C4 | 0x80020660 |
| g3org_eu | 0x80026714 | 0x80020518 | 0x80026858 | 0x80020678 |
| mainmenu_jp | 0x80035C0C | 0x80021650 | 0x80035D50 | 0x800217B0 |
| mainmenu_eu | 0x80035BAC | 0x80021630 | 0x80035CF0 | 0x80021790 |
| sces_00269 | 0x80024308 | 0x80020418 | 0x8002444C | 0x80020578 |
| slps_00270 | 0x800242E0 | 0x8002040C | 0x80024424 | 0x8002056C |

All eight tables: 74 words, 52 gap entries, 0 unclassified, the same
id set and the same offset set (the EU doc's "jtbl_80020518" was the EU
twin's table, correct in its own module). The data-band layout is
self-consistent: set_game_info's jtbl_80020408 (18) ends at D_80020450
(the get_game_info error string), get_game_info's jtbl_80020480 (18)
ends at D_800204C8 (the set_player_info error), the setter's 74-word
table ends at D_80020628 (the getter's error), the getter's ends at
D_80020788 (set_score's error) — every table abuts the next family
member's error string.

## 5. The caller census (jal only; zero branch/literal refs everywhere)

- **The four game modules: 6 sites each = 24 total** (pass 121's count,
  now site-level): static ids 0x10 x2 (0x80022C90/2CA8 g3_jp — hw0 +
  hw0-with-value-1, the mission/level-1 writes) + 0x11 x2 (0x80026610
  the station-code write with the value loaded via gp, 0x80045B20) + 2
  register-sourced sites (the trampolines, section 6).
- **mainmenu: 46 sites each** — the FULL id vocabulary, histogram (JP;
  EU identical): 0x11 x8, 0x21 x3, 0x22 x3, 0x23 x3, 0x24 x2, 0x40 x2,
  0x41 x1, 0x42 x3, 0x50 x1, 0x51 x1, 0x52 x1, 0x53 x2, 0x54 x2,
  0x55 x4, 0x56 x2, 0x57 x2, 0x58 x2, 0x59 x2. Three blocks: (a) the
  NINE-site default-restoration run 0x800240D8..0x80024158 right after
  the wrapper's own seed call (jal 0x8002405C -> the seed twin
  0x800353DC; the defaults run AFTER it, linear +0x7C) writing the
  calibration ±100 fields — ids 0x51..0x59 with values that INVERT the
  seed's hw13-16 pattern (100/-100 vs seed -100/100) and set hw21=100
  (seed 0) — the retail default calibration is the WRAPPER's, not the
  seed's; (b) the runtime adjustment block 0x8002D194..0x8002D760 (the
  0x8002D194 site: id 0x41 value 1478 JP / 1499 EU — region-split
  constants into hw10; the 0x8002D5CC..604 block: small values 1/5/3/7
  into 0x54/59/56/53/58/57); (c) the 0x21/22/23 preset-index writers
  (slot 2 with value -1; slot register-sourced with values 2/3) + the
  bare 0x80033D9C/F14/4058 trio; slot values are static 2/3 or register
  s0, never >= 4.
- **The boots (sces/slps): 4 sites each** — one gp-valued id-0x11 write
  (0x80024E40 — the jogcon-flag-path station write), one static id 0x11
  (0x80025480/458), two trampoline sites (section 6).

## 6. The station-code trampolines — the D_80010E0x cells are the
## setter's argument MAILBOX

g3_jp func_80045A3C (0x24): `lui a1, 0x8001 / lh a1, 0xE06(a1)` (slot =
[D_80010E06]), `lui a2, 0x8001 / lh a2, 0xE08(a2)` (value =
[D_80010E08]), `sh s0 -> D_80010E04`, `jal setter` with **the id in the
jal's DELAY slot** (`ori a0, zero, 0x11` — why naive pre-jal lookbacks
miss it). The sibling block at 0x80045AF0 adds `sh zero -> D_80010E02`.
So the D_80010E00..0x80010E08 cells — pass 125's "index-cell clearer
twin" targets — are the station-code write's argument mailbox: the
clearer zeroes them so the next trampoline call writes
set_player_info(0x11, 0, 0). Per-module twins: mainmenu_jp
0x8005A094/0x8005A140, mainmenu_eu 0x80059CC4/0x80059D70, sces
0x800253B4/0x80025460, slps 0x8002538C/0x80025438 (same shape, own
index-cell addresses).

## 7. Verified vs inferred; remaining opens

VERIFIED (byte/instruction-level, true baselines 8/8 MATCH, 29/29
script checks): the setter/getter prologue words incl. the idiom and
the 0x49 bound; the 74-word tables and their 22/52 split in all eight;
the arm inventories (22 sh / 22 lhu) with identical offset sets; the
full id -> offset map; the caller counts 24/46/4 per module class and
the static-id histograms; the trampoline words incl. the delay-slot
ids; the wrapper's seed-then-defaults ordering (jal target decoded).

INFERRED (labeled): the field semantic glosses (station code = hw1 per
the carry-cell doc's call form; hw13..21 the calibration ±100 fields —
values and id structure are byte facts, the "calibration" naming is the
pass-121 lane's reading); the boot-order reading (boot seeds + station
writes, then mainmenu re-seeds and writes the final calibration
defaults — structural from the call graph, not runtime-traced).

REMAINING OPENS:
(a) pass 125's open (d): the identity of the eight [gp+X]/[gp+X+4]
cells (bank+0x04/+0x08 per module).
(b) pass 125's open (b): the entry-t0 runtime value (PCSX-Redux per
RUNTIME.md).
(c) pass 125's open (c): bank B's retail content (never seeded; who
writes 0x800105F0+, if anything).
(d) WHO fills the D_80010E06/E08 mailbox with nonzero slot/value — the
menu's station-select handler (the cells' nonzero writers are the next
census).
(e) the id-0x41 region-split values (1478 JP / 1499 EU into hw10) and
the small-value adjustment block 0x8002D5CC..760's semantics (which UI
state they encode).
(f) pass 124's remaining opens untouched here: the 17 jtbl_80020480
handlers' per-id semantics; the mainmenu profile-writer fleet's
per-site value sources beyond the setter calls; the executed blob's
write schedule.

## Errata

- pass 125's field formula "field = 0x80010008 + id*0x2C + 6" — the
  scaled term is the SLOT argument; the id only indexes the table. Its
  "last field (id 0x58) at 0x8001149E" dissolves (true max write with
  slot <= 3: 0x800100B4); its "first field (id 0x10) at 0x800102CE"
  likewise (id 0x10 slot 0 = 0x80010008+0x00; +6 was the v1 bias).
- pass 125's bound gloss "(id-0x10) < 0x49" — the check accepts
  k <= 0x49 (74 ids, 0x10..0x59); 0x59 is a real id (hw20).
- pass 113's signature "(slot, id, value)" -> (id, slot, value); its
  error-line numbers 328/364 -> 0x1EA (490) / 0x241 (577).
- pass 121's banked caller-id list ("0x21/22/23, 0x40/41/42/24/50/55")
  was incomplete: the mainmenu fleet also writes 0x51/52/53/54/56/57/
  58/59 — the full 0x5X decade.
