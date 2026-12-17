# R1 pass 104 — the two pass-86 leftovers close: %.0d of 0 emits the
# empty string (the d/i arm shares the octal arm's value-0 digit skip),
# and '%c' width-padding lives in the shared emitter and honors '-'

Closes pass 100's two remaining small opens (the d/i arm's
value-0/precision-0 path — "same shape presumed, one word-level check
short"; the '%c' arm's width-pad behavior — "one branch short of
pinned"). All addresses g3_jp; docs only, zero tree change.

## 1. The d/i value-0 digit skip — the beqz is at 0x80048578

The d/i arm's digit build (after the shared zero-pad resolver at
0x8004851C):

```
0x80048574: sw zero, 0x250(sp)            # len = 0
0x80048578: beqz t2(value) -> 0x800485d0  # THE VALUE-0 SKIP
0x80048580: (loop) divu value, 10; --scratch; '0'+rem; len++; value = /10
0x800485c4: bnez value -> loop
0x800485d0: (fill) while len < precision: push '0' backward; len++
0x800485dc: beqz (len < precision) -> 0x80048614   # fill done
```

The same `beqz`-not-run-once shape pass 86/100 pinned for the octal
arm. Consequences, all byte-verified:

- **`%.0d` of 0: precision set (bit 0x10) → the resolver is skipped
  wholesale (bnez 0x80048524 -> 0x80048574); value 0 → no digits
  (len = 0); the fill tests `len(0) < precision(0)` = false → no
  fill → len stays 0 → the EMPTY STRING.** The sign byte is only
  pushed when nonzero (0x80048618 `lb t1, 0x2D(sp)`; beqz -> the
  plain emit), so `%+.0d` of 0 = "+" and `%.0d` of 0 = "" — the
  glibc semantics exactly.
- `%d` of 0 (no precision, no zero-pad): the resolver's floor-1
  (0x80048568) applies → precision = 1 → the fill pushes one '0' →
  "0". (The floor at 0x80048560 `bgtz t7`: on the zero-pad path t7 is
  the RESULTING precision — reloaded at 0x8004854C/0x80048558 after
  the width copy and the sign-slot decrement; on the no-zero-pad path
  t7 is the OLD 0x34 cell via the beqz delay slot at 0x80048538. Both
  consistent with the banked gloss; the zero-pad path's floor tests
  the width copy, so "%08d" keeps precision = width.)
- The sign byte (sp+0x2D) is pushed AFTER the digits and the fill
  (0x80048618..0x80048630: the first scratch byte, len++) — the '-'/
  '+'/' ' lead the value, matching pass 86's sign-cell gloss at the
  byte level.

## 2. The '%c' arm — no branch of its own; the pad is the emitter's

`%c` (0x80048A0C..0x80048A34) is six instructions and no branch:

- t5 = sp+0x28 (the vararg pointer); scratch head −1; `lw t8, (t5)`
  (a WORD fetch); `sb t8` — the LOW BYTE of the vararg word is the
  output char; len (0x250) = 1; the arg pointer += 4;
  `b 0x80048C9C` (the common emitter).

The width-pad question resolves in the EMITTER (0x80048C9C), which
every arm reaches:

1. `slt at, len, width`; len >= width → no pad.
2. `andi t0, flags(0x2C), 1` — **bit 0x1 = the '-' flag**;
   set → skip the pre-pad (left-justify).
3. Pre-pad loop (0x80048CC8..0x80048CFC): write ' ' at out+pos,
   pos++, width--, `while len < width` — exactly (width − len)
   spaces BEFORE the value.
4. `memcpy(out + pos, scratch, len)` via 0x80048DCC (a0 = out + pos,
   a1 = the scratch tail sp+0x240, a2 = len).
5. Post-pad loop (0x80048D18+): the '-' path writes the trailing
   spaces after the value.

**So `%5c` = four spaces + the char, `%-5c` = the char + four
spaces; the precision cell is never touched by the c arm (len stays
1) and the emitter tests only width.** The "one branch short" was
this emitter's `andi flags, 1` test. The c arm's word-fetch + low
byte store also pins the arg class (int, consumed as 4 vararg bytes).

## 3. Verified vs inferred; opens

VERIFIED (instruction-level, true baseline): the d/i digit build's
value-0 skip and the fill loop; the %.0d-of-0 empty-string path
including the resolver skip; the resolver's floor tests (both t7
sources, delay slots accounted); the sign byte's post-fill push; the
c arm's six instructions with len = 1 and the byte store; the
emitter's pre-pad loop, the '-' test, the memcpy call and the
post-pad loop.

INFERRED (labeled): none new — both opens close at the byte level
with no residual interpretation.

OPENS: none carried. The sprintf engine's arm map is now complete at
the byte level for every live conversion (d/i/u/o/x/X/c/s/p/n, the
flag re-loop and the abort arm), with pass 100's dead-arm statement
unchanged.
