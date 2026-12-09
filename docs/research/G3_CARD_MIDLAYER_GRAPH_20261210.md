# R1 pass 39 — the mid-layer's intra-row chunk graph: the card service has
# FOUR live entry points (the count getter, the directory enumerator, the
# whole-file loader, the violation stub), the "ONE external entry" verdict of
# pass 38 is corrected, the write/format/load/delete/icon families are the
# statically-dead interactive screens, and the file-name convention is the
# P/Q + block-digit + file-digit product

Date: 2026-12-10 (window cron-20261209-2210, job 540513's twenty-fourth
fire). Scope: g3_jp static decode of the row func_8002A2DC (0x9910 bytes,
0x8002A2DC..0x80033BEC) mid-layer span 0x8002B200..0x8002C798 + the
wrapper span 0x8002C960..0x8002CF30, plus the launcher row func_80022AFC
(0x4F44 bytes) and the EU twins in g3_eu; docs only; zero source, YAML,
asm or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 38's Next (1) — **the mid-layer's intra-row chunk graph inside
0x8002B200..0x8002C798: which chunk serves which launcher screen** (the
bounded remainder of the card map).

**Verdict: the span holds 146 splat chunks (108 mid-layer + 38 wrapper
rows). They split into 4 LIVE entry points, a live closure of 43 chunks
reached from them, and ~20 statically-dead compiled functions (103 chunks
with no reference of any form). The live entries are (1) func_8002B20C,
the card file-count getter; (2) func_8002B22C, the card directory
enumerator over the P/Q file convention; (3) func_8002B520, the card
whole-file LOAD service (its only card-op chain is a READ — pass 38's
"save-write service" label is corrected); and (4) func_8002B224, a
return-0 stub that swallows a "SEARCH FILE VIOLATION" handler call. The
launcher-facing surface is FOUR functions, not ONE: pass 38's
14-encoding raw-word sweep missed the two live jals the launcher row
itself issues (0x0C00AC83 -> func_8002B20C at 0x80022ED0 and the
launcher-row jal to func_8002B22C at 0x80026420), so "the card
service's launcher-facing surface is ONE function" is REFUTED. The
interactive card screens (format / load / save / delete / icon-info
families: func_8002B5B0, func_8002B914, func_8002B9A0, func_8002BA68,
func_8002B78C, func_8002B7E4, func_8002B82C, func_8002BF0C, func_8002C36C,
func_8002C5E0, func_8002BF3C, func_8002C530 and their branch pieces)
are statically unreachable in the shipped g3_jp image — the shipped game
keeps only the enumerate + load surface, all four entries two-image
(EU twins func_8002B1FC/func_8002B21C/func_8002B510 jal'd at EU
0x80022F30/0x800263FC and word'd 0x0C00AC87/0x0C00AD44 at EU
0x80022A98/0x80022AAC).**

## Method (the four-leg census)

Every one of the 146 span chunks was swept for: (a) jal edges via the
instruction encodings in the owning row (`(w>>26)==3`, target masked to
26 bits — the first sweep pass dropped the mask and produced garbage
0x2C00xxxx words; fixed); (b) branch edges (`b*`/`j` whose target label
is another span glabel); (c) fallthrough (chunk tails that do not end in
`jr $ra`); (d) jal-encoding words (`.word 0x0Cxxxxxx`), LE byte
comments, and `%hi`/`%lo` address pairs across every asm file of the
target. The owning row contains zero `.word` data-in-code lines, so no
hidden jump tables exist inside it.

## Part 1 — the four LIVE entry points

### func_8002B20C — the card file-count getter (0x11 bytes, leaf)

`*a0 = *(D_800ABB74 + 8)`. Two live callers, both now measured:

- **func_80022EC8** (the launcher row func_80022AFC.s, jal at
  0x80022ED0): fetches the count into D_800AC294, then doubles it in
  place (`D_800AC294 <<= 1`), then calls func_8002B028 (the row-head
  getter pair: stores D_800ABB9C into the caller's cell and returns the
  D_801387C4 base) and reads D_801387C4+0x10; gated on
  `D_800AC494 == 1` it stores `2 * fetched` into D_800AC16C. The count
  doubling is the launcher's own "two entries per file" accounting.
- **func_8002FDB8** (the owning row's UI body, jal at 0x8002FE20, after
  the func_8002ADA0(0x7530) wait and the func_8005E740(a0, a1>>1)
  call): fetches the count into a local and compares it against half of
  (s7 + the sp+0x48 cell) — the attract-side "enough entries" check.

EU twin func_8002B1FC jal'd at 0x80022F30 in EU func_80022B5C.s (the
launcher rows shift +0x60 from JP to EU).

### func_8002B22C — the card directory enumerator (0x78 frame + 15 branch/jal pieces B278..B4F0)

One compiled function spanning 0x8002B22C..0x8002B508 (the pieces:
B278 the zero loop, B2A8 the one-slot flag, B2AC the per-slot head,
B30C/B35C/B37C/B39C the per-entry filters, B3A0 the record builder,
B438 the entry-loop advance, B44C the terminator, B460/B470/B4D8/B4EC
the slot loop and result selects, B4F0 the epilogue).

- Entry: zeroes 24 words at D_801389F4 (s2 = 0x18 iterations), then
  a0 == -1 means scan ALL slots (sp+0x30 = 6, s7 = 0), else the single
  given slot (sp+0x30 = 1).
- Per slot: `jal func_8002C758(slot, count-out, name-ptr-array-out)` —
  the dir wrapper that rebuilds the gp+0xF0/F4 device prefix ("bu00:"
  style), calls func_8002CEA0(slot, path, "BISLPS-00270", dirents),
  which runs the mapper func_8002D0B0 (-1 -> -0xA), the executor
  func_8002D160 mode 0 (nonzero -> -1), writes the "bu<hl><ll>" digits
  into buf+2/+3, then func_8002D030(path, dirents): strcpy + strcat
  D_800AB36C = "*" (the wildcard), psyq `firstfile`/`nextfile` over a
  0x28-stride dirent array, returns the entry count; CEA0 then extracts
  each entry's name pointer into the caller's array.
- Per entry (the P/Q file convention): byte0 must satisfy
  `(byte0 + 0xB0) & 0xFF < 2`, i.e. byte0 is 'P' (0x50) or 'Q' (0x51);
  the mode arg a1 selects (0 = P-only, 1 = Q-only, 2+ = both);
  byte1 = the BLOCK digit ('0'..'3' = main blocks, else sub-block ->
  the flag array D_801389FC[i] = 1); byte2 = the FILE index digit ->
  D_80138A64[i] = byte2 - 0x30; the first 3 chars are strncpy'd into
  D_8013882C (stride 4), the rest of the name + the per-slot suffix
  D_8007707C[slot] is composed into D_80138894 (stride 0xA, 10-byte
  rows), the pointer stored into D_80138994[i].
- Results: four outs — a3 receives the flag array D_801389FC, stack
  +0x88 the digit array D_80138A64, +0x8C the name-pointer array
  D_80138994, +0x90 the count s5; returns the count, or -1 when the
  caller asked for one slot and found nothing.

Two live callers, both measured:

- **func_800263F4** (the launcher row, jal at 0x80026420): calls
  func_80025944(0) first, then the enumerator with a0 = -1 (ALL slots),
  a1 = a mode arg, a2 = s5; the consumer loop copies each composed name
  into the D_800CFA54 table (stride 0x14) and reads the digits/flags
  into parallel arrays — the launcher's file-list builder.
- **the pilot-loader code-in-data sequence**: raw word 0x0C00AC8B at
  0x80022A38 in data_80022800.data.s, flanked by get_game_info
  (0x80022A40) and the func_8002B520 word (0x80022A4C) — the launch
  flow: enumerate the card, read the game info, load the pilot file.

EU twin func_8002B21C: live jal at 0x800263FC in EU func_80022B5C.s
plus raw word 0x0C00AC87 at 0x80022A98 — two-image.

### func_8002B520 — the card whole-file LOAD service (+ tail B598)

Pass 38 named it "the save-write service"; the ops say otherwise. Flow:

1. `jal func_8002BB7C(0, 0, slot-class=a0, 0; stack: 0, 0, a1=name,
   &sp[0x20]=out)` — **the file-name resolver**, one compiled function
   spanning 0x8002BB7C..0x8002BDB4 (pieces BBD0 the scan loop, BBEC,
   BBF4 the -0xA tail, BBFC, BC0C the digit jtbl, BC7C/BC98 the P/M
   select, BC9C/BCBC/BCD8 the digit emit, BD24/BD70 the census match,
   BD80/BD90/BD94 the compose/append, BDB4 the epilogue): scans the
   a1 string for '(' (0x28), reads the byte at '('+2, v1 = byte - 0x31
   must be <= 0x13 else -1, and dispatches jtbl_800209D0[v1] to s4 =
   0..19 — the SLOT number from the name suffix; builds the "P/M +
   block-digit + file-digit" prefix (a1==0 -> 'P' 0x50, else 'M' 0x4D;
   char[1] = a3+0x30, or a3+0x34 when the +0x10 arg == 1 — the
   sub-block encoding matching B22C's byte1 flag; char[2] = t4+0x30);
   walks the enumerated census (D_8013882C stride 4) matching prefix
   byte0 and strncmp(D_80138894 + s2, name, 5), on match strncpy's the
   census 3-char prefix over the buffer; when a0 != 0 also strncat's
   the input name up to the '(' (s6 = the '(' index); returns s4 (the
   slot) or -0xA.
2. `jal func_8002C9EC(slot)` — the card-present probe (return -2 ->
   the B598 tail).
3. `jal func_80045950()` — the below-image pointer constant: returns
   **0x80010E00** (the pilot-data load buffer in the below-image area;
   its neighbours 0x80010E04/06/08 are the cells named in the R1
   gameinfo next-question).
4. `jal func_8002C60C(slot, slot-class, name=&sp[0x20], out=0x80010E00)`
   — **the whole-file READ loader**: composes the path
   `gp+0xF0/F4 device prefix + strcat D_80020A20 = "BISLPS-00270" +
   strcat name`, selects the file size from the slot-class arg (0/1 ->
   0x559E bytes, 2/3 -> 0xB38 bytes; v1 negative/other keeps 0x559E),
   rounds it up to the 0x80 multiple (the sra 7 / sll 7 pair, +0x80
   when not already aligned), and calls func_8002CD28 — **the stdio
   READ wrapper (open(path,1), lseek(0x200,0), read, close) which is
   therefore LIVE**, reached through C60C's branch chain
   (C60C -> C688 -> C694 -> C6A8 -> C6BC -> jal CD28), not dead as
   pass 38's per-wrapper caller census implied.

The only reference of any form is the raw word 0x0C00AD48 at
0x80022A4C. EU twin func_8002B510 via raw word 0x0C00AD44 at
0x80022AAC — two-image.

### func_8002B224 — the return-0 stub (0x8 bytes)

`return 0`. Jal'd ONCE by func_8002A8AC (the owning row's head region)
at 0x8002A8E0, in the `a1 >= 10` error path, with
a0 = D_800209A0 = the string **"SEARCH FILE VIOLATION"** — the shipped
build stubs out the violation handler (the call remains, the body
returns 0). func_8002A8AC itself is the search-file validator of the
row head.

## Part 2 — the live closure (43 of 146 chunks)

The four entries reach exactly these chunks: B20C (leaf); B22C +
B278/B2A8/B2AC/B30C/B35C/B37C/B39C/B3A0/B438/B44C/B460/B470/B4D8/B4EC/
B4F0 + C758 + CEA0 (+CEF4/CF0C pieces) + D030; B520 + B598 + BB7C +
BBD0/BBEC/BBF4/BBFC/BC0C/BC7C/BC98/BC9C/BCBC/BCD8/BD24/BD70/BD80/BD90/
BD94/BDB4 + C9EC + C60C + C688/C694/C6A8/C6BC + CD28; B224. The
launcher row's own head getters B028/B048 are outside the span and
live.

## Part 3 — the dead compiled functions (~20 entries, 103 unreferenced chunks)

The remaining span entries have NO jal caller, NO branch target from
outside their own function, NO fallthrough predecessor (each tail ends
`jr $ra`), NO jal-encoding word, and NO %hi/%lo address reference
anywhere in the target — statically unreachable:

- **func_8002B5B0** (+ pieces B640, B6A8; jals B6CC(+B72C) and BDE0):
  slot-acquire + present-probe + {BF3C + C530 via B640; C6E8 erase via
  B6CC} — a "manage card" loop.
- **func_8002B914** (+B988): acquire + probe + C60C — a second load
  loop.
- **func_8002B9A0** (+BA4C, BA50): acquire + probe + BF3C + C530.
- **func_8002BA68** (+BAC8): acquire + probe + C6E8 (erase).
- **func_8002B78C** (+B8B4, B8CC): the second C758 dir-probe caller —
  a variant enumerator loop.
- **func_8002B7E4** (+B8A0), **func_8002B82C** (+B844, B8A0): jal-free
  UI loop pieces.
- **func_8002BF0C -> CAE0** (format wrapper), **func_8002C36C <->
  CB70** (load wrapper), **func_8002C5E0 -> CC30** (the stdio WRITE
  wrapper — dead; the whole write path is dead), **func_8002C6E8**
  (delete/erase wrapper), **func_8002CA40** (the MC-magic header
  reader, pass 38), **func_8002C960..C9BC** (the slot-probe loop,
  pass 34).
- **func_8002BF3C** — the per-file info/icon reader (0x130 frame: path
  build + func_8002C3E0 attribute read + the 0x11 attr word + branches
  on the slot-class into C064/C170/C050/C07C/... carrying the
  Shift-JIS display string D_80020A30) and **func_8002C530** — the
  whole-file WRITE twin of C60C (same gp-prefix + "BISLPS-00270" +
  name compose, same 0x559E/0xB38 size select) whose branches run
  C5AC/C5B8/C5CC -> C5E0 -> CC30.
- **func_8002BDE0** — the standalone census scanner (strlen first,
  then the same D_8013882C/D_80138894 walk as BB7C's tail; calls the
  LIBC strlen alias func_80047FFC).
- The C434/C460/C480/C4A0/C4B8/C4C8/C4D4/C4F0 pieces are C3E0's
  continuations; C140 calls the strcat alias func_80047FDC.

These are the card UI's interactive screens (format / load / save /
delete / icon-info), complete with their own acquire+probe+operate
skeletons — the shipped game disabled the whole interactive layer and
kept only enumerate + load. Their structure matches pass 35's
launcher-twin template in mainmenu_eu.

## Part 4 — the file-name convention (measured)

Card files carry: byte0 = 'P' or 'Q' (the file class; P = the class
the launcher loads by default, Q = the second class), byte1 = the
block digit ('0'..'3' = main blocks 0..3, else sub-block — flag 1),
byte2 = the file index digit (stored as D_80138A64[i]), bytes[3..] =
the file title, completed by the per-slot suffix D_8007707C[slot].
The read path composes `<device prefix><BISLPS-00270><3-char
prefix name>` with sizes 0x559E (blocks 0/1) vs 0xB38 (blocks 2/3).
"SEARCH FILE VIOLATION" is the stubbed validator message of the row
head (D_800209A0).

## Corrections recorded against pass 38

1. "The card service's launcher-facing surface is ONE function" —
   REFUTED. It is FOUR: B20C, B22C, B520, B224. Pass 38's sweep list
   (AD48/AD90/ADB3/AE45/AE68/AE9A/AEB2/AFC3/B0DB/B178/B1AF/B1BA/B1D6/
   B290) omitted AC83 (func_8002B20C) and AC8B (func_8002B22C), both
   of which the launcher row jals LIVE.
2. func_8002C60C is the whole-file READ loader (device prefix +
   "BISLPS-00270" + name, size-keyed, rounded, read via CD28) — NOT
   "the stdio write chain". The write chain is C530 -> C5E0 -> CC30
   and is DEAD in g3_jp.
3. func_8002B520 is the card file-LOAD service (name resolve -> probe
   -> 0x80010E00 buffer -> whole-file read), not a "save-write
   service". No save/write path is live anywhere in the image.

## Next specific R1 questions

(a) who writes the device-prefix cells gp+0xF0/gp+0xF4
(D_800AB3F0/D_800AB3F4, read by C60C/C530/CEA0/BF3C/C758/C6E8) — the
six in-row sites are all loads; the writer is outside the row (boot or
the mapper's slot program) and would close the path-compose story;
(b) the D_8007707C per-slot suffix table's contents (the composed-name
second halves — a data-row read, one grep away);
(c) func_800263F4's mode argument source (s5) — which launcher state
asks for P-only vs both classes;
(d) the gameinfo field semantics at runtime (the PCSX-Redux trace item
per RUNTIME.md, now including 0x80010E00 as the pilot-load destination);
(e) when disc links return: runbook Phase A/B then Phase D in order.
