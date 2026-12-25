# R1 pass 141 — THE G3ORG THEATER-MODE CREDITS ROLL PRINTER: the extra
# driver step's entry table is the staff credits text, walked byte by
# byte and sorted as glyphs from four runtime-built template banks
# (the 0x44 'D' shift, the ±0x32 x base, the 0x4C drain bound, the
# jp CD-load vs eu code-build bank paths, two more printer families)

Follows pass 140.  Closes fire 61's Next (1) — "the g3org extra
step's tables D_80075050/D_80075840 — what the 0xC-stride entries
hold and what func_80025B3C/func_80025AD0 render (the 0x44 byte, the
±0x32, the 0x4C bound)" — and answers it with a much larger machine
than the question assumed.

Banked tool: scripts/pass141_theater_credits.py (read-only, exit 0,
52 facts; the flat-VA span walk over the printer file, the committed
data-word and .asciz extraction per module, the entry-table walk to
the -1 terminator, the jp/eu text diff, the gate-store census across
all module files, and the cross-module signature sweep).

## 1. HEADLINE: the extra step prints THE THEATER-MODE STAFF CREDITS

The g3org extra driver step (pass 140's "gated D_80075050-class
render-table walker") is an ON-SCREEN TEXT PRINTER, and its entry
table is the THEATER-MODE STAFF CREDITS ROLL.  The blobs the walker
receives are .asciz strings committed in data_80020000: entry 0 =
" 'GALAXIAN3 PROJECT DRAGOON' THEATER6", the ORIGINAL STAFF list
(DIRECTOR H.NAKATANI, ASSISTANT DIRECTOR Y.SADAHIRO, CG DIRECTOR
K.IUCHI, CG STAFF, CG TECHNICAL STAFF, VISUAL DESIGN, PROGRAM,
SOUND, INDUSTRIAL DESIGN, MECHANICAL STAFF, ELECTRICAL STAFF), the
"  PLAYSTATION & 'THE RISING OF GOURB'" STAFF list (CG DESIGN,
MECHANICAL DESIGN, VISUAL&SOUND EFFECTS, PACKAGE DESIGN, SPECIAL
THANKS incl. WONDER EGGS, TEST&DEBUG, CO-PRODUCER, PRODUCER), and
the final line "Dedicated to BRAVEST GUNNERS.".  The full roll is
reproduced verbatim in section 6.

## 2. The extra step (g3org_jp func_800307C8 / g3org_eu
   func_80030410, 83 insns each)

One flat span, byte-verified per module:

- Gate: `lh $v0, D_800B8D30` (jp) / `D_800B9544` (eu) — the step
  runs only while the gate halfword is non-zero.
- Walk state: `$s1 = 0x124($gp)` (the Y counter, drained), `$s3 =
  0x120($gp)` (the X base), `gp+0x128` (the quiet-tick counter).
  The three gp cells are EXCLUSIVE to the step file module-wide
  (census fact E3) and the g3org gp anchor is unpinned — flagged
  for the gp-anchor lane.
- Table: `$s2 = D_80075050` (jp) / `D_80075840` (eu); the mode word
  `D_80075058`/`D_80075848` is ENTRY 0's ptr word — `== -1` skips
  the whole walk (the table's own disable switch).
- Entry shape (0xC stride): `{word0 = stride class, word1 =
  bank-arg, ptr = .asciz blob}`.  `s0 = s2 + 8` reads the ptr;
  `-0x4($s0)` and `0x0($s2)` supply the two stack args; the same
  word0 doubles as the per-entry advance AND stack arg #5.
- The 0x44 check: `lbu $v1, 0x0($ptr)`; `ori $v0, $zero, 0x44`;
  the bne's delay slot spells `a1 = s3` (the non-D path) while the
  j-target's delay slot re-spells `a1 = s3 - 0x32` — so a blob
  whose FIRST BYTE is 'D' (0x44) prints with its x base shifted
  LEFT by 0x32 (50 px).  Exactly one row qualifies in each region:
  the final dedication (jp entry 126, eu entry 127).
- Call: `func_80025B3C(ptr, gp0x120 - (0x32 if blob[0]=='D' else 0),
  s1, ctx, word0, word1)` with `a3 = the driver's a0` (the OT
  context that reaches GsSortSprite).
- Per-entry bounds: `sltiu $v0, $s1+0x64, 0xC9` — the call happens
  only while the running Y stays in **[-0x64, 0x64]** (±100 px).
  The ADVANCE happens regardless: word0 != 8 → `s1 += 2 + word0`
  (via the `s1+2` delay slot); word0 == 8 → `s1 += 0xD`.
- Terminator: the loop bottom checks the NEXT entry's ptr; `== -1`
  exits the walk.
- Exit logic: post-walk `s1 < 0x4C` → `gp+0x128 += 1`, and at
  **0x82** the step clears its own gate (`sh $zero, D_800B8D30`);
  else `gp+0x124 -= 2` — the DRAIN that scrolls the roll.

Dynamics (byte-derived, the visual reading): every tick the walk
renders the lines whose computed Y falls in the ±100 band; while
the post-walk Y >= 0x4C the Y base drains 2 px per tick, sliding
the whole block upward so later lines enter from below — a credits
scroll — and after the band empties the quiet-tick counter reaches
0x82 (130) and the step disarms itself.

Enabler: the gate is armed by `func_8003F34C` (jp, @0x8003F358:
`slti $v0, $v1, 0x438; beqz -> skip; ori $v0, 1; sh`) — the theater
sequence counter reaching the 0x438 (1080 frame = 18 s) class — and
by its eu twin `func_8003EF6C` @0x8003EF7C (same slti 0x438, in
func_800347C8.s).  Two more zero-clears sit in the same big file
(jp func_80041C44/func_80041EB4-class sites @0x80041D34/0x80041ED4;
eu @0x80041958/0x80041AF8).

## 3. The string walker + glyph sorter twins

Walker: g3org_jp func_80025B3C / g3org_eu func_80025AD0 (36 insns
each).  Takes the blob ptr, the X base, the Y counter, the OT
context and the two entry words; returns immediately when
`blob[0] == 0`; otherwise walks the blob BYTE BY BYTE until NUL,
calling the sorter once per byte as `(byte, pos, y, ctx, word0,
word1)`, advancing `pos += word0 + 1` — one pixel of kerning on
top of the stride.

Sorter: g3org_jp func_80025A6C / g3org_eu func_80025A00 (51 insns
each).  Selects the template bank from the stride class and the
bank-arg, patches the record, and sorts it:

- Remap: byte 0x27 (') is re-spelled to 0x22 (") before indexing.
- Glyph index: `(byte + 0xE0) & 0xFF` — ASCII 0x20..0x7F maps to
  cells 0x00..0x5F (the atlas is 0x20-based).
- Bank select: stride < 0xD (i.e. 8) and arg == 0 →
  D_800DBBE8-class; 8 and arg != 0 → D_800DC4E8-class; stride ==
  0xC → D_800DAE68-class; stride == 0x10 → D_800DA568-class.
  (eu: D_800DC3FC / D_800DCCFC / D_800DB67C / D_800DAD7C.)
- Record patch: `sh pos, +4` (x) and `sh y, +6` (y) — the 1995-10
  libgs GsSPRITE layout has x@+4/y@+6, NOT the psyq-4 attribute
  word.
- `jal GsSortSprite` with `(record, ctx, 0)` — ctx IS the OT
  handle the master driver threads through everything.

## 4. The four template banks + the builder split (jp CD-load vs
   eu code-build)

The four banks sit ABOVE the image end (jp D_800DA568..D_800DCDE8,
eu D_800DAD7C..D_800DD5FC — the image ends at 0x800B9800), i.e.
runtime RAM.  Geometry from the committed address gaps: 64 × 0x24
cells (16 px bank), 96 × 0x24 (12 px bank — the only FULL-ASCII
one, which is why the roles table runs through it), 64 × 0x24
(8 px arg-0), 64 × 0x24 (8 px arg-1).  The 0x24-stride record is
the 1995-10 libgs GsSPRITE: link@+0, x/y@+4/+6, w/h@+8/+A (the
stride class), tpage@+C, u/v@+E/+F, per-cell halfwords@+10/+12,
r/g/b = 0x80@+14..16, +18 = 8.

The builder writes all four banks as ONE function of four fill
loops: g3org_jp func_8002549C (265 insns; GetTPage of the
D_800DCDE8-class TIM block feeds tpage; u = (i % 16) * 16, v =
i & 0xF0; the per-cell halfwords come from the D_800DCDE8-class
glyph table rows, 0x10-stride; func_800252D4 resolves the block
through the gp+0x54 pointer array — the "\\DRAGOON\\TIM.DAT;1"
load).  The eu builder func_800254B4 mirrors it (265 insns, same
record offsets, GetTPage-free — the eu flow differs).

AND THE PATHS SPLIT (fact C5 — a real jp/eu structural
difference):

- g3org_jp: the builder is UNREFERENCED module-wide (no jal/j/word
  rows).  The init (func_80023100.s) instead runs the
  func_80025318 retry-load chain ("LOAD_C_GUNNER:fault!" on
  failure) whose loader func_80025380 = CdSearchFile + 2048-byte
  sector math + the func_8005CC24 read service, anchored at
  D_800DA548 — 0x20 bytes before the first sprite bank.  The JP
  banks are CD-LOADED (header + banks as one file block).
- g3org_eu: the builder func_800254B4 IS called — func_80022E2C's
  init @0x80022E98, `a0 = 0`, after func_8002513C.  The EU banks
  are CODE-BUILT.

Open (next-pass material): the exact jp read destination (the
block layout behind D_800DA548), and the eu func_8002513C role.

## 5. Two more printer families share the file (census only)

- Family 2 (plain, init-region): jp walker func_80025964 (32
  insns) called from the init @0x80024E48; jp sorter func_800258C4
  (39 insns) selects three banks (DBBE8/DAE68/DA568).  eu twins:
  walker func_8002597C (init @0x80024E60), sorter func_80025954 —
  the eu sorter census is fragment-truncated (9 insns vs the jp
  twin's 39; the carver split) — flagged for the fragment-
  realignment census.
- Family 3 (CENTERED, driver-side): jp walker func_80025E94 (44
  insns) called from the extra-step file @0x80030368 — it
  computes `strlen`, subtracts `(len-1)*stride/2` from the x base
  (self-centering), walks with `pos += stride` (no kerning) — and
  its sorter func_80025DB0 (20 insns) uses the D_800DCE08 bank.
  eu twins: walker func_80025E28 (@0x800300F0), sorter
  func_80025D44 (D_800DD61C bank).  This is the theater flow's
  centered-label printer — full decode = next-pass material.

Cross-module (fact F1): g3_jp/g3_eu/mainmenu_jp/mainmenu_eu carry
zero walker signatures (0x44 + sltiu 0xC9) and zero
theater-credits strings (g3_jp has 3 GetTPage uses from other
subsystems; the mainmenu "PROJECT DRAGOON" strings are the THEATER
menu labels — menu lane, untouched).  The credits printer is
g3org-exclusive, consistent with pass 140's "the g3org band adds
ONE core step".

## 6. THE ROLL — g3org_jp verbatim (127 entries; blank = the
   " " cell, 38 uses)

    ' 'GALAXIAN3 PROJECT DRAGOON' THEATER6'      (8px, arg-1 bank)
    'ORIGINAL STAFF'                             (8px, arg-1 bank)
    'DIRECTOR' / 'H.NAKATANI'
    'ASSISTANT DIRECTOR' / 'Y.SADAHIRO'
    'CG DIRECTOR' / 'K.IUCHI'
    'CG STAFF' / 'M.TSUCHIDA', 'A.INOUE', 'I.NAKAYAMA', 'K.SHOUJI',
                 'K.IUCHI'
    'CG TECHNICAL STAFF' / 'N.SAITO', 'Y.OHBA', 'H.SAITO',
                 'T.WATANABE'
    'VISUAL DESIGN' / 'K.MIZUNO', 'M.OZAKI', 'K.NAKANO'
    'PROGRAM' / 'K.KOMAI', 'K.MORIYA'
    'SOUND' / 'S.HOSOE', 'A.SASO'
    'INDUSTRIAL DESIGN' / 'T.YANO'
    'MECHANICAL STAFF' / 'Y.HADA', 'T.WAKAYAMA', 'J.IKUTA',
                 'K.KUWASAWA', 'D.KANNO'
    'ELECTRICAL STAFF' / 'M.YAMADA', 'K.ASANO', 'T.INUI',
                 'S.TSUNOO', 'S.HAGA'
    '  PLAYSTATION & 'THE RISING OF GOURB''      (8px, arg-1 bank)
    'STAFF'                                      (8px, arg-1 bank)
    'H.AKAHORI'
    'CG DESIGN' / 'T.NAKAZAWA', 'A.KAWAMI', 'M.YAMAMOTO'
    'MECHANICAL DESIGN' / 'K.SATOH'
    'VISUAL&SOUND EFFECTS' / 'A.KOHRIYAMA', 'Y.YAMADA', 'Y.WADA',
                 'S.SUZUKI', 'Y.SHINGAI'
    'PACKAGE DESIGN' / 'T.SUZUKI'
    'SPECIAL THANKS' / 'M.SHINOHE', 'H.UENO', 'A.SHIMIZU',
                 'WONDER EGGS'
    'TEST&DEBUG' / 'T.HARA', 'S.TSURUYA', 'A.KOYAMA', 'M.KUSANO',
                 'T.CHIDA', 'T.KIUCHI', 'T.IWAMOTO',
                 'T.KANEMATSU', 'W.YASUDA', 'S.INAMOTO'
    'CO-PRODUCER'
    'PRODUCER' / 'S.OKAMOTO', 'T.YOSHIZAKI', 'S.YOKOYAMA'
    'Dedicated to BRAVEST GUNNERS.'               (the 'D' row)

Class facts (script D2/D3): 63 rows at 8 px / 64 rows at 12 px
(eu 63/65); arg-1 (the second 8 px bank) on entries 0/1/56/57 only
(the two title/header pairs); blank-line cell = a single space,
38 uses; 81 unique blobs (eu 82).

JP/EU diff (fact D4): the eu table inserts **ARNIE CACHELIN** into
SPECIAL THANKS (before WONDER EGGS) and runs 128 entries vs the
jp 127; the common 127 rows are otherwise text-identical (0 diffs
modulo the insertion shift).

## 7. Open / Next

(1) the jp bank-block layout behind D_800DA548 (the CD-load header
+ the four banks — one read of the func_80025380 read destination)
and the eu func_8002513C role; (2) family 2 + family 3 full decode
(the init-region printer's text sources — what does the boot print?
— and the centered printer's message set); (3) the eu family-2
sorter fragment realignment (carver split); (4) the g3org gp
anchor (unpinned — the gp+0x120/0x124/0x128 cells resolve once it
is); (5) fire 61's Next (2): mainmenu_eu's func_80037920 (the menu
beat/walk bundle, 165 insns); (6) the demo-request walkers' phase
gates (pass 137 Next (4)); (7) who assigns SLAVE_MISSION/
SLAVE_TITLE (pass 138's reopen); (8) links return -> fresh-set
FIRST, then runbook Phase A/B (ladder CLOSED, C owner-gated);
(9) the standing fresh-set request (day ~72).
