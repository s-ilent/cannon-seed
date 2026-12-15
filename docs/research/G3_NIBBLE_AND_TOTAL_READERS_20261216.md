# R1 pass 88 — the D_800AC5BC nibble chain (a packed base-15 counter
# pair) and the grand-total buffer's readers (two digit-walk FOBJ
# emitters)

Closes pass 78's open question (3) (the worklog Next (5)) and pass 83's
open question (d) (the worklog Next (6)). D_800AC5BC's nibble = the
QUOTIENT of the sequence counter divided by 15, packed base-15 with its
remainder — and D_801651F0 is the rendered grand-total STRING, walked
byte-by-byte by two HUD emitters. Companion to pass 78/80 (the TEXT and
FOBJ queues), pass 83 (the sprintf core), pass 85/87 (the gameinfo and
restart plumbing). All addresses g3_jp; docs only, zero tree change.

## 1. D_800AC5BC = the snapshot of D_800AC5A4 — func_80044514

The store census: D_800AC5BC has ONE sh writer — 0x800445E4 in
func_80044514 (TU func_80033C44.s) — and two lhu readers (func_80046B6C/
func_80046B8C in func_80046A28.s — the pass-80 vestigial-sprintf TU's
class-pair builder, per the FOBJ walk note's "classes 0x3BF + ((AC5BC >>
4) & 0xF)"). func_80044514 = THE STATE-SNAPSHOT function (frame 0x8,
s0 spilled): it reads FIFTEEN cells and mirrors each into a parallel
cell set — D_800ABFEC→v1→D_800AC044, D_800ABCC0→a0→D_800AC3BC,
D_800ABE74→a1→D_800AC3EC, D_800ABFA4→a2→D_800ABD8C, D_800AC16C→a3→
D_800ABF24, D_800AC384→t0→D_800AC004, D_800ABF94→t1→D_800AC2A4,
D_800AC394→t2→D_800AC484, D_800AC17C→t3→D_800AC2F4, **D_800AC5A4→t4→
D_800AC5BC**, D_800AC06C→t5→D_800AC44C, D_800ABFC4→t6→D_800ABF2C,
D_800ABE24→t7→D_800AC38C, D_800AC08C→s0→D_800ABD9C — plus the constant
D_800AC32C = 4. So the live cell family is the AC5A4/AC17C/ABFEC/...
side; the AC044/AC3BC/AC3EC/ABD8C/... side is the SNAPSHOT the FOBJ/TEXT
machinery reads — pass 80's enqueuer-side cells.

## 2. The nibble producer — D_800AC5A4 = pack15(D_800AC02C)

D_800AC5A4's sh writers, all four in func_80033C44.s:

1. **func_800433EC + func_80043438 — THE PRODUCER**: `v0 = lh D_800AC02C;
   div v0, 15` (with the break-7 guard), then func_80043438: `mflo v0 =
   quotient; mfhi v1 = remainder; sll v0, 4; andi 0xF0; or v1, v1, v0;
   sh v1, D_800AC5A4` — **D_800AC5A4 = (AC02C % 15) | ((AC02C / 15 & 0xF)
   << 4)** — the counter packed base-15, remainder in the low nibble,
   quotient in the high nibble. The FOBJ class pair's nibble
   ((AC5BC >> 4) & 0xF) = the QUOTIENT = AC02C / 15 — the per-section
   class offset. D_800AC02C = the sequence/section counter (the pass-78
   TEXT band's gate cell).
2. func_80043354 (the non-sequence arm): gated lh D_800AC164 != 0 →
   func_80043380's chain; == 0 → **D_800AC02C = 0x1D0, D_800AC5A4 = 0x30**
   (the phase-init pair; 0x30 = the pack15 of 45 — quotient 3, remainder
   0 — the arm presets the packed form directly).
3. The same 0x1D0/0x30 pair in the func_80042F3C region (the second
   phase arm, func_80042F5C/60).
4. **func_80043290 — the NEXT_SEQUENCE reset**: opens with
   func_80022D9C(**D_800213C8 = " NEXT_SEQUENCE"**) then D_800AC59C = 8,
   **D_800AC02C = 0, D_800AC5A4 = 0**.

So the nibble chain end-to-end: the sequence counter AC02C → packed
base-15 into AC5A4 (per the div-15 producer or the phase presets) →
snapshotted into AC5BC by func_80044514 → the FOBJ class pair 0x3BF +
(AC02C / 15 & 0xF) at the enqueuer. Pass 78's open (3) CLOSED.

## 3. The grand-total buffer's readers — pass 83's open (d)

D_801651F0's census: ONE writer (func_80047814 — pass 83's "%08ld"
sprintf of Σ mirror words × 10) and THREE readers, two of them real:

1. **func_800474AC** — the per-digit emitter: `a0 = lbu D_801651F0[s0]`
   (s0 = the byte index), then **func_80044614(a0 + 0x1CB, (short)a1,
   -0x32, ...)** — func_80044614 = THE FOBJ ENQUEUER (pass 80's queue
   producer) — so each ASCII digit of the rendered grand total becomes
   one FOBJ with the glyph id digit + 0x1CB, the x cursor advancing s1
   += 8 per digit.
2. **func_80047CE8** — the twin emitter: same walk, glyph id digit +
   0x1B7, x advance **0xD** (13), y -0x5E — the second HUD placement.
3. (The third addiu site at 0x80047830 is func_80047814's own sprintf
   target — the writer.)

So **D_801651F0 = the rendered grand-total STRING buffer** (the sprintf
target), and its readers are the two digit-walk FOBJ emitters that lay
the total out as glyphs in the two HUD spots. The pass-83 note's
"consumer untraced" closes: the consumers are the emitters, and the
buffer's role is STRING (rendered digits), not numeric state — the
numeric state lives in the mirror records themselves.

## 4. Verified vs inferred, and what stays open

VERIFIED: the single-writer AC5BC census and the func_80044514
fifteen-cell mirror (every lui/at + sh pair read); the div-15 pack in
func_800433EC/func_80043438 (both mflo/mfhi arms and the break guard);
the three preset writers (0x30 × 2, 0 × 1) with the " NEXT_SEQUENCE"
string byte-read; the D_801651F0 three-site census with the two
digit-walk emitters' glyph offsets (0x1CB/0x1B7), x advances (8/0xD) and
y offsets (-0x32/-0x5E).

INFERRED (labeled): AC02C as "the sequence/section counter" (from the
" NEXT_SEQUENCE" reset arm and the per-section class derivation — the
counter's decrement sites are not traced here); the snapshot family as
"the enqueuer-side mirror" (from the FOBJ walk note's cell names).

OPEN: (a) AC02C's decrement site(s) — the six sh writers include the
0x800435D8 arm (v1) not decoded here; (b) the exact FOBJ semantics of
the digit glyphs (func_80044614's packet layout is pass 80's; the
0x1CB/0x1B7 glyph-id base vs the class pair interplay is the FOBJ
note's §); (c) the fifteen-cell snapshot family's other consumers (only
AC5BC and AC17C are traced so far).
