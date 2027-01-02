# G3 — The Reclass Helpers (R1 pass 172)

Window: cron-202701021410 (job 540513's fire 85, 2027-01-02). Working surface:
fire 84's Next (2) — func_800379CC / func_8003793C (the reclass helpers) plus
their shells func_800379F0 / func_80037A1C and the D_80097858 param-row
table. All facts byte-verified against
`asm/g3org_jp/nonmatchings/func_80034BA8.s`, `func_80031ACC.s` and the data
splits; `scripts/pass172_reclass_helpers.py` re-derives all 16 facts (exit
0). Read-only research: no C/asm/yaml edits, no match claim changed.

## Headline

**func_800379CC / func_800379F0 / func_80037A1C / func_8003793C = THE
CLASS-0x31 RE-ARM RITUAL: a two-step object re-arm that (1) seeds the
D_80097858 param row into the object's field band (+0x10..+0x18/+0x1A/+0x1C/
+0x1E/+0x28) and (2) runs the field counter whose wrap test frees the slot
and whose live path emits a family-2 record every tick through the pass-171
appender (tags 0x4/0x5 selected by the +0x26 velocity-format gate). Every
caller stores class 0x31 into obj+0 around the pair — pass 167's
clamp->reclass (func_8003B298) is one instance of a 19-site ritual, not a
special transition.**

**D_80097858 = 37 rows x 0x10 bytes, and ALL 37 rows carry row+0xC = 0 — the
field the walker copies into obj+0x1C and negates into obj+0x1A. Retail
therefore seeds +0x1A/+0x1C/+0x1E/+0x28 to zero on every re-arm: the
+0x12/+0x1A integrations and the +0x18 wrap-death inside func_8003793C are
LIVE MECHANICS ON AN INERT RETAIL CONFIGURATION (the accumulator never
moves; the wrap test can never fire; the pixel tag +0x30 = the row's hw0
statically). The rows' visible surface is hw0 (the base tag; 9 distinct
values), hw1 (the magnitude), hw2 (the bound), hw3 (the tick class 2/4/5/6/
7), hw4 (the scale) — and the +0xA field (0x10 x34, 0x8 x3), which nothing
in this band reads.**

## A. The shells

- **func_800379CC(a0, a1, a2)** (0x24 @800379CC) = `addu a0, a1, zero; jal
  func_80037A1C; addu a1, a2, zero (delay)`. The walker's object = the
  SECOND arg; the row param = the THIRD; the first arg never reaches the
  walker (the caller-side parent handle, kept for readability).
- **func_800379F0(a0, a1)** (0x2C @800379F0) = `lw v0, obj+0x60 (the master
  record); addu a0, a1 (the SECOND arg = the walker's object); lh a1,
  rec+0xC; jal func_80037A1C`. **The row selector = the parent record's +0xC
  halfword** — the per-record param-row index (pass 164's rec+0xC decoded as
  the D_80097858 row selector).
- **func_80037A1C(obj, param)** (0x44 @80037A1C) = THE ROW WALKER:
  `a1 = &D_80097858[param << 4]`; five halfwords at +0/+2/+4/+6/+8 ->
  obj+0x10/0x12/0x14/0x16/0x18 (a1 advances 2 per read); then
  `lh v0, row+0xC -> obj+0x1C`; `sh 0 -> obj+0x1E`; `sh 0 -> obj+0x28`;
  the DELAY SLOT `negu v0; sh v0 -> obj+0x1A` (the accumulator seeds at the
  negative of row+0xC). Exactly 2 call sites (the two shells).

## B. The field counter (func_8003793C)

Body (0x6C @8003793C): `a2 = a0`;
`+0x12 += +0x1E (sh back)`; `a1 = +0x1A + +0x1C`; `sh a1 -> obj+0x1A`;
then the WRAP test: `andi v0, a1, 0xFFFF; sltu v0, v0, lhu obj+0x18` —
`v0 == 0` (accumulator >= the +0x18 limit) -> **func_800379B8 = `sh 0,
obj+0` = THE SLOT FREE**; live -> `sll v0, v1(+0x1C), 16; srl v0, 20` (the
pass-171 pixel-tag extraction = the accumulator >> 4) `+ lhu obj+0x10 ->
sh obj+0x30` (the tag recompute), then the appender pair: **lh obj+0x26 ==
0 -> jal func_80032E24 (the pass-171 TAG-0x4 EC4 stub, ori a1 = 0x4);
nonzero -> func_800379A8 = jal func_80032EA4 (the TAG-0x5 stub, ori a1 =
0x5)**; both tail into func_800379BC (the epilogue).

So the class-0x31 object emits a family-2 record (type 4 or 5 by the +0x26
gate — the SAME gate that picks the raw-word vs sra16 velocity format in the
pass-162/167 movement band) EVERY TICK of its life, with rec+0 = the stub
tag, rec+2 = obj+0x30 = the pixel tag, rec+4/8/C = the position words,
rec+0x10/12/14 = obj+0x12/0x14/0x16 (the shifted EC4 copy — the row's hw1/
hw2/hw3 as seeded).

## C. The row census (D_80097858)

37 rows x 0x10 (extent 0x80097858..0x80097AA8 — the pass-164 site-D ladder
table D_80097AA8 starts where the rows end). Byte-verified:

- **row+0xC = 0 on ALL 37 rows** -> +0x1C = 0, +0x1A = 0, +0x1E = 0,
  +0x28 = 0 for every retail re-arm; the +0x12 integrator accumulates 0;
  the wrap accumulator stays 0 < +0x18 (every row's hw4 >= 0x80) — the
  death arm can never fire.
- **hw0 (-> obj+0x10, the base tag)**: {0x16B x1, 0x335 x8, 0x34D x9,
  0x365 x1, 0x36D x2, 0x375 x1, 0x386 x1, 0x392 x13, 0x3D4 x1}.
- **hw3 (-> obj+0x16)**: {2, 4, 5, 6, 7} — the tick-class field the
  downstream consumers read from the record trail.
- **hw2 (-> obj+0x14, the bound)**: {0x3F, 0xFF, 0x13F, 0x17F, 0x1FF,
  0xFFFF}; **hw4 (-> obj+0x18, the wrap limit / scale)**: {0x80, 0xC0,
  0x100, 0x180}; **hw1 (-> obj+0x12)**: 0x1E..0x320 (the magnitudes).
- **the +0xA field** = 0x10 on 34 rows, 0x8 on rows 25/34/35 — read by
  NOTHING in this band (a spare/other-lane field; pass 158 banked the rows
  as "37 rows" without this split).
- Row 3 (the pass-167 clamp-reclass row) = [0x335, 0x40, 0x1FF, 4, 0x180];
  row 34 (0x22 = the split-spawner row) = [0x36D, 0x40, 0xFF, 7, 0x80].

## D. The rec+0xC row selectors (byte-verified)

| class | record | rec+0xC row |
| --- | --- | --- |
| 0x2/0x3/0x7/0x1C/0x28/0x29/0x30/0x31/0x38 | 0x8009467C (the default desc) | 2 |
| 0x40 | 0x80094C6C | 1 |
| 0x43 | 0x80095070 | 0 |
| 0x4B | 0x80095790 | 0x20 (32) |
| 0x51 | 0x80094DD8 | 1 |
| 0x84 | 0x800966D8 | 1 |
| 0x60 | 0x80095DFC | 0 |
| 0x71 | 0x80095EBC | 0 |
| 0x78 | 0x80095B94 | 0x18 (24) |
| 0x81 | 0x800964BC | 1 |
| 0xB0 | 0x14 (the short-record pointer class, not a VA) | n/a |

So a func_800379F0 re-arm on a default-desc object seeds ROW 2
([0x34D, 0xC8, 0x1FF, 6, 0x180]); the 0x4B tower-head lane seeds ROW 32
([0x392, 0x100, 0x1FF, 5, 0x180]); the 0x78 lane ROW 24 ([0x392, 0x1E,
0xFF, 5, 0x180]).

## E. The caller census (the ritual's 19 sites)

- **func_800379CC x3**: 800353B0 (func_80035344, a2 = 0x22), 8003AAC8 (the
  A590 lane's func_8003AABC, a2 = `lh rec+0xBA` — the record's +0xBA
  halfword as the row selector), 8003B2B4 (the pass-167 clamp reclass
  func_8003B298, a2 = 0x3).
- **func_800379F0 x8**: 800378C0 (func_8003787C), 80037A90 (func_80037A84),
  80037D34 (func_80037D10), 80037F84 (func_80037F4C), 800383A4
  (func_8003838C), 80038850 (func_80038804), 8003B4BC (the pass-162 slot-13
  band's reclass), 8003B70C (the slot-14 band's reclass).
- **func_8003793C x8**: 80037924 (func_800378F0), 80037D3C, 800383AC,
  80038860, 8003AAD8, 8003B2BC, 8003B4CC, 8003B71C.
- The canonical shape at 7 of the sites: `[ori 0x31 -> sh obj+0] -> jal
  func_800379F0(child) -> jal func_8003793C(child)` back-to-back
  (func_80037D10/3838C/38804/3B4BC/3B70C + the 379CC sites at 35344/3AABC/
  3B298 store the class around their call pairs). The two arg-shape
  outliers: func_800378F0 adds a word pair into the +0x8/+0xC stores before
  its func_8003793C; func_80037A84 runs the walker then the +0x12/0x18
  srl-halving math (pass 158's "f12 srl-halving + the derived f1E
  quotient").

## F. The split spawner (func_80035310/35344, the third 379CC caller)

func_80035310 = the head: `s4 = lh obj+0x2A` (the BIT PATTERN; zero ->
func_800353CC, the exit), `s2 = 3` (the bit cursor), `s1 = 0x1A4 = 420`
(the bank stride). func_80035344 = the bit loop: `srav v0 = s4 >> s2 & 1`;
clear -> func_800353C4 (the next bit, `s2 -= 1` in the delay); set ->
`jal func_800323F4` (the pool alloc) and the **D_80155218/1C/20 position
banks** -> child+0x4/0x8/0xC, then `func_800379CC(parent, child, 0x22)` +
`ori 0x31 -> sh child+0` + `sh 0 -> child+0x26`. The arming site =
func_80032B1C in the class-0x60 op band: `lh obj+0x2A; beqz -> func_80032B44
(sh 0 -> obj+0, the slot free); nonzero -> jal func_80035310(obj), ori 0x20
-> sh obj+0x2E` — the pass-160 op-0x20 marker. So the +0x2A word (pass 163's
op-0x20 arm) = a 4-bit alloc mask driving up to 4 simultaneous class-0x31
objects at row 34.

## What this closes and what stays open

Closed (fire 84's Next (2)): the four helpers' bodies and roles; the
D_80097858 row shape + the all-zero +0xC census; the rec+0xC selector map;
the 19-site class-0x31 ritual; the wrap-test inertness; the tag-0x4/0x5
appender pairing behind the +0x26 gate; the +0x2A bit-split spawner.

Open / natural next: (a) the D_80155218/1C/20 position banks (the
320-byte-per-slot tables — what object field they pre-stage); (b) the
func_80037A84 body's +0x12/0x18 srl-halving band (pass 158's open item);
(c) the A590 lane's full walk (pass 171's Next (2) — now including the
+0xBA row selector); (d) the +0x84 consumer band's D_800B8F50/D_800B8B00
arm/disarm writers (pass 171's Next (1)); (e) the descriptor wave-template
census (fire 84's Next (3)); (f) func_800265EC's query table (Next (4)).
