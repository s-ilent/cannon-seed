# R1 pass 114 — the config block's writer path, part 2: set_score decoded (entry, comparator, staging, commit flag), the pre-record accessor pairs, and the initializer caller census completed across all eight modules — with the pass-79 §7 g3_eu address erratum

Completes fire 48's Next (1) "the config block's writer path (who fills
0x80010008+ — the card-load layer's option path)" ON TOP of pass 79
(docs/research/G3_GAMEINFO_STATE_BLOCKS_20261215.md), which already
banked the region map, the 18-id field map, the init values, and the
boot-module-only initializer model. Pass 113's §4 left "the score
pair's body spans" open; pass 79's §4 left the slps/mainmenu callers
inferred. This pass: the score family decode, the pre-record accessor
pairs, the caller census completion, and two errata. Docs only, zero
tree change. All addresses g3_jp unless stated; byte-verified against
the true baselines 8/8 MATCH (after the fire-47/48 rollback dance:
first audit 0/8 woven-era MISMATCH, rehydrate, second audit 8/8).

## 1. The initializer caller census, completed (closes pass 79 §4's inferred items)

Cross-module census (byte-signature search
`3C078001 A4E00000 3C018001 A4200002 3C018001 A4200004 2402FFFF
3C018001 A4220006` over all eight TRUE images, then j/jal/bal/word
ref census on each initializer address):

| module | initializer | refs |
|---|---|---|
| g3_jp | 0x800252A8 | NONE (dead) |
| g3_eu | **0x80025284** | NONE (dead) |
| g3org_jp | 0x80025F50 | NONE (dead) |
| g3org_eu | 0x80025EE4 | NONE (dead) |
| mainmenu_jp | 0x800353DC | jal 0x8002405C (data-carved boot code) |
| mainmenu_eu | 0x8003537C | jal 0x80024050 |
| sces_00269 | 0x80023AD8 | jal 0x80021844 (pass 79's caller) |
| slps_00270 | 0x80023AB0 | jal 0x80021828 |

No bal and no raw-word references anywhere. NEW against pass 79: the
slps_00270 (JP boot) twin is now BYTE-VERIFIED with its caller at
0x80021828 (pass 79 §4 carried it as "inferred, carve pending"), and
BOTH mainmenu builds initialize too — the mainmenu callers are
data-carved boot-band functions (mainmenu_jp prologue at 0x80024054,
the region lives in data_80020000.data.s) that run the initializer
then 0x80059FA8. The sces boot chain runs it after
SetMem/SetVideoMode/graphics init (pass 79 §4), mainmenu re-runs it in
its own boot band. The four game-module copies stay unreached by every
call channel (pass 79's model stands, now image-wide incl. the org
modules at their own shifted addresses).

ERRATUM to pass 79 §7: the g3_eu twins are NOT at the JP addresses.
g3_eu's initializer is at **0x80025284** (0x24 bytes before JP's
0x800252A8) and its base getter (`jr ra; lui v0,0x8001`) at
**0x8002527C** — pass 79 §7's "init 0x800252A8, base getter
0x800252A0" quotes the JP addresses.

## 2. The pre-record accessor pairs D_80010004/06 (new)

Two cells below the record band (pass 79's region map "+0x004/+0x006
cells (init 0 / -1)"), each with a dedicated accessor pair OUTSIDE the
18-id vocabulary:

- **D_80010004**: setter func_800261FC (0x800261FC..0x80026238: clamp —
  a0 <= 0 -> 1, a0 >= 5 -> 4, sext, store) + getter func_80026238
  (lh). The clamp mirrors the id-2 LEVEL range 1..4.
- **D_80010006**: setter func_80026248 (raw halfword store) + getter
  func_80026258 (lh).

Callers (g3_jp): each setter has EXACTLY ONE code caller, both inside
the boot function func_80022AFC — func_800261FC at 0x80022C4C fed by
`lh D_800AC164` (the pass-103 AC164 countdown cell; the mission-result
path's own cell), func_80026248 at 0x80022CB8 fed by `lh D_800ABE44`
(an estate cell, the same one pass 79 §5's mission-result gate tests).
The getters have zero jal callers. The boot seeds these two
pre-record cells from the AC164/ABE44 estate cells.

## 3. The score family (pass 113's "score pair's body spans" open, closed)

- **set_score = func_80025E68** (0x80025E68..0x80026064): args
  (table 1..4, entry ptr, commit flag). Same two-base formation as the
  gameinfo accessors (selector *(short)0x80010000 == 0 -> 0x800100B8
  else 0x800105F0). Table select: 1 -> base+0x14, 2 -> +0x154,
  3 -> +0x294, 4 -> +0x3D4 (the four 0x140 tables of pass 79 §3);
  anything else -> the carved default arm 0x80025F04 (printf
  "…in set_score()", "gameinfo.c", line 0x291 = 657, return -1 via
  j 0x80026064).
- Body: an insertion walk over the 10 rows (s0 = 0..9, row stride
  0x20) with staging at **0x800DFCD4** (0x140 bytes = 10 × 0x20, below
  the image in the 0x800D band): per row, if the comparator's previous
  answer differed from the sentinel (s3 != s5), fetch the comparator's
  returned pointer and copy its 0x20 bytes into the staging slot,
  latching the NEW-entry row index when the comparator returns the
  caller's entry (v0 == s4); otherwise copy the table row as-is.
  Second loop (only when the commit flag a2/s7 == 1) copies the staged
  rows BACK over the table (s1 = 0x800DFCD4 re-derived as 0x800DFE14 -
  0x140). So set_score(table, entry, commit): a dry-runnable
  insert-or-better test plus a committed write-back — the retail UI
  can probe a score before committing the rank table.
- **the comparator func_80025DC4** (0x80025DC4..0x80025E64): returns
  the pointer to the "better" of two entries — compares word +8, word
  +0xC, halfword +0x10, halfwords +0x12 and +0x14 (first difference
  decides, higher value wins). Entry format = the 0x20-byte row: name
  chars at +0..+7, score words at +8/+0xC, display halfwords at
  +0x10/+0x12/+0x14.
- The default rows are PRE-RENDERED TEXT (pass 79 §3's tables, content
  now byte-read): row word 0 = 0x2D2D2D2D = "----", words 1-4 = 0,
  word 5 = 2, words 6/7 = 0x2D2D2D20 / 0x00202D2D ("-- -", "- -\0") —
  the empty-ranking placeholder ships with its display strings baked
  in (identical first row in all four ROM tables at 0x8007677C/68BC/
  69FC/6B3C), which is why the initializer copies whole 0x20 rows
  instead of building strings at runtime.
- **get_score_list**: default arm 0x80026130 (D_800207B4, line 720,
  returns -1). The unit **func_8002615C** (0x8002615C..0x800261EC) is
  a STRING walker (per-char worker func_80025108 with a stride, the
  same loop shape as func_800251EC), the third member of the
  string/table helper family, called from func_80022AFC with a stack
  struct (a0 = &sp[0x10]) — it is NOT a config-band writer.

## 4. The card-layer arms: the full gate chains (delta over pass 79 §5)

Pass 79 §5 banked the semantics ("func_80046220: set(5,-1);
func_80046298: set(3,-1) + set(4,&D_800ABA68 'NONE') — the attract
reset pair, both behind func_800459D4(0)"). This pass pins the gate
chains instruction-level (inside the func_80044B4C card unit): both
arms call func_80045B9C + func_80045C10 (the pass-106 index readers),
sext the second's return, test it (== 2 in func_80046220, == 1 in
func_80046298), check `(v1 & 0xFFFF) < 4` (sltiu), then read
D_800AC17C, srav it by its own sext'd value, andi 1 — the pass-111
AC17C gate bit — and bail to func_800462EC if set; otherwise
func_800459D4(0) (the pass-106 screen-mode teardown arm) and the
setter pair above. So the continue-state erase is gated by the same
AC17C bit that gates the pass-111/112 chain, and fires only for the
matching index. No bulk copy into the config band exists anywhere
(lui-0x8001 + jal sweep over all eight images: only accessor calls and
the pass-106 work-area printf sites) — the card-load layer's "option
path" the fire-48 brief hypothesized does not exist; the card layer
only mutates ids 3/4/5 through the setters.

## 5. The snapshot/restore pair, pinned (erratum to pass 106 via pass 113's note)

func_8002658C (snapshot) / func_800265E4 (restore), raw-word-jal'd
from the data row at 0x800224E0/0x80022704, copy EXACTLY the four
carry cells: for slot 0..3, sext(get_player_info(0x11, slot)) -> sw to
**0x800DFE14[slot]** (lui 0x800D / addiu -0x1EC); restore reads the
words back into set_player_info(0x11, slot, value). ERRATUM: the
array is at **0x800DFE14** (0x800D band, byte-verified in both
bodies), not pass 106/113's "D_800CFE14". The array sits immediately
after the set_score staging buffer (0x800DFCD4 + 0x140 = 0x800DFE14)
— the score staging and the carry snapshot are adjacent below-image
RAM. Neither address collides with the pass-106 work-area at
0x80010E00 (image-relative band, different region).

## 6. Verified vs inferred; opens

VERIFIED (byte/instruction-level, true baselines 8/8 MATCH): the
all-eight initializer addresses and their complete j/jal/bal/word
ref censuses; the slps_00270 and both mainmenu callers; the g3_eu
init/base-getter addresses (the erratum); the accessor pairs' clamp
logic and their single boot callers; set_score's entry, table
selects, insertion walk, staging address, commit gate, default arm;
the comparator's field list; the default rows' byte contents; the
card-layer arms' gate chains and setter arguments; the snapshot/
restore pair's id-11-only copying and the 0x800DFE14 array.

INFERRED (labeled): the semantic gloss of the record fields +0x1A..
+0x28 (symmetric ±100 pairs, all four slots) and of D_80010004/06 (a
LEVEL-mirror cell and an estate-seeded toggle); pass 79's MISSION
selector and record-purpose glosses stand unchanged.

OPENS (pass 79's list stands, minus what this pass closed): the
code-as-data band 0x80022850..0x80022AE4's owning function(s) (scan
lane); gp+0x18 (0x800AB284)'s writer; the four 0x2C records'
cross-module readers; the mainmenu_jp func_80038318 rowdef walk; the
unnamed cells 0xB2A/0xB30/0xB32/0xB36's producers; get_score_list's
body between the carved default arms (this pass mapped set_score's
body only); the setter twins in EU/org (pass 113's first open — the
init/base-getter addresses are now banked, the setter arms remain
unwalked in EU/org).
