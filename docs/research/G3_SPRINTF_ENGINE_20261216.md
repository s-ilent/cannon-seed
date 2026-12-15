# R1 pass 86 — the game's sprintf engine, per-conversion: the full
# conversion table, the packed spec struct, the emit pipeline, and the
# invalid-conversion abort

Closes pass 83's open question (a) (the worklog Next (2)): the 88-row TU
func_8004803C..0x80048DB4 = the game's OWN sprintf, and this pass decodes
EVERY conversion arm, both length modifiers' fetch shapes, the packed
spec struct, the space/zero-pad pipeline, the string family (including a
NON-STANDARD length-prefixed `%#s`), the pointer arm, the %n arm, and
the abort semantics for unsupported conversions. Companion to pass 83
(identity + ABI) and pass 85 (the DRAGOON filename site). All addresses
g3_jp; docs only, zero tree change.

## 1. The frame and the spec struct (packed)

func_8004803C(out, fmt, ...): frame 0x258; out at sp+0x258, fmt cursor
sp+0x25C, the varargs base sp+0x260 (= a2; a3 at 0x264 — the o32 stack
arg block, the cursor sp+0x28 initialized to &sp+0x260 and advanced by
lw + addiu 4 per vararg); the char count sp+0x248 (init 0); the emit
scratch pointer sp+0x240 (the digits/chars build BACKWARD, ending
anchored at sp+0x240); the current value sp+0x244; the emit length
sp+0x250.

The SPEC STRUCT is 12 bytes of zeros copied from **D_80092094** on every
'%' (three lw/sw pairs to sp+0x2C/0x30/0x34): a PACKED struct —
`{ u8 flags @0x2C; u8 sign_or_pad @0x2D (overlays the flags word's byte
1 — every flag constant is < 0x100 so byte 0 only); int width @0x30;
int precision @0x34 }` plus the digit-table pointer @0x3C (set only by
x/X/p). The flag bits (all byte-0): 0x1 = '-' left-justify, 0x2 = '+'
sign, 0x4 = '#' alternate, 0x8 = '0' zero-pad, 0x10 = precision-set,
0x20 = 'h' short, 0x40 = 'l' long, 0x80 = 'L' (a third length modifier
that reaches the same fetch code as 'l'). The ' ' flag writes 0x20 into
the sign/pad byte (the zero-pad resolution later reads that byte as the
"sign occupies a width slot" test — the packed reuse, not a bug).

## 2. The main loop, the flag loop, the width/precision parse

Main loop 0x80048068..0x80048078: `char = *fmt++` (sp+0x254); NUL →
done; '%' → the template copy; else the literal emit 0x80048B8C:
`sb char, (out + count)`; count++; loop.

Flag loop 0x800480B4..0x8004835C (re-reads chars, loops to the switch
with the first comparison pre-loaded): '-' → |= 0x1; '+' → |= 0x2; ' '
→ the sign/pad byte = 0x20; '#' → |= 0x4; '0' → |= 0x8; '*' → width =
the next vararg (lw via the cursor; NEGATIVE → flags |= 0x1 and width =
-width — C semantics); '0'..'9' → width = width*10 + d (the sll 2 /
addu / sll 1 / addu ×10 chain); '.' → precision: '*' → precision =
vararg (NEGATIVE → left UNSET — bit 0x10 stays clear), digits →
precision; a positive/zero result sets flags |= 0x10. Loop exit:
LEFT_JUSTIFY clears the ZERO_PAD bit (`flags &= ~8` at 0x8004834C —
left-justify kills zero-pad, C semantics).

## 3. THE CONVERSION SWITCH (0x80048BB4 — the binary-search beq tree)

The dispatch compares s0 (the conversion char) via a balanced beq tree;
the entry at 0x8004835C jumps there with `at = 'n'` pre-loaded in the
delay slot (the first test). Table:

| char | target | behavior |
|------|--------|----------|
| 'd' (0x64) | 0x800483E8 | signed decimal |
| 'i' (0x69) | 0x800483E8 | signed decimal (same arm) |
| 'u' (0x75) | 0x800484A0 | unsigned decimal |
| 'o' (0x6F) | 0x8004864C | octal |
| 'x' (0x78) | 0x80048844 | lowercase hex, table D_800920B4 = "0123456789abcdef" |
| 'X' (0x58) | 0x80048834 | uppercase hex, table D_800920A0 = "0123456789ABCDEF" |
| 'c' (0x63) | 0x80048A0C | single char |
| 's' (0x73) | 0x80048A3C | string (see §5) |
| 'p' (0x70) | 0x800487F8 | pointer — FALLS THROUGH into 'X' |
| 'n' (0x6E) | 0x80048B0C | store the count |
| 'h' / 'l' / 'L' | 0x80048368 / 0x80048394 / 0x800483C0 | flags |= 0x20 / 0x40 / 0x80, re-loop |
| anything else | 0x80048B7C | see §7 — '%' → one literal '%'; else ABORT |

NO FLOAT SUPPORT: 'f' (0x66), 'e', 'g' all fall to the default arm —
consistent with pass 83's call census (strlen/memchr/memmove only) and
with the game's 97 format strings (§8), none of which use a float
conversion.

## 4. The integer family — fetch, sign, zero-pad resolution, digit build

Arg fetch: 'h' set → **lh/lhu** (halfword, sign-extended for d/i,
zero-extended for o/x); 'l' or 'L' or default → **lw** (the d/i fetch
at 0x800483F0 tests only the 0x40 bit; the o/x second fetch at
0x800488A4/0x8004869C adds the 0x20 lhu variant).

Signed (d/i): value at sp+0x244; `bgez` → positive; negative → the
value negated in place and the sign byte (sp+0x2D) = '-' (0x2D);
positive + flags bit 0x2 → sign byte = '+' (0x2B).

The zero-pad-to-width resolution (0x8004851C, shared with o/x at
0x800488C8): if precision NOT set (bit 0x10 clear) AND ZERO_PAD (bit 0x8)
→ **precision = width** (the width becomes the precision), and if the
sign/pad byte != 0 → width -= 1 (the sign occupies a slot); if the
resulting precision <= 0 → precision = 1. So "%08d" = zero-pad to 8
with the sign inside the field; plain precision (".*"/".N") pads zeros
without touching width.

The digit build: `len = 0; do { push the digit byte backward at
--sp+0x240; } while (value);` — per family: d/i = `divu 10` + the
remainder digit ('0'+rem); u = the same unsigned; o = `andi 7` + '0'
(direct '0'+m — no digit table) with `srl 3` per step; x/X = `andi 0xF`
+ `table[v & 0xF]` (the sp+0x3C table pointer) with `srl 4` per step.
The precision zero-fill: after the digits, `while len < precision` push
'0' backward. The '#' alternate: for x/X the '0'/'x' (or '0'/'X') pair
is pushed as two prefix bytes AND precision -= 2 (0x800488FC — the
prefix occupies precision slots); for o the leading '0'. The sign byte
('-'/'+'/' ') is emitted as the first scratch byte when nonzero (the
pad/sign cell doubling as the sign cell — the ' ' flag's 0x20 byte
becomes the leading space of the value).

## 5. The string family — including a NON-STANDARD length-prefixed %#s

The 's' arm (0x80048A3C) reads the pointer arg, then branches on flags
bit 0x4 ('#'):
- '#' CLEAR, precision set (bit 0x10) → len = memchr(str, 0, precision)
  logic: `jal 0x80048DBC` (the A0 trampoline **memchr**, t1 = 0x2E) with
  (str, 0, precision) — the NUL offset within precision bytes, else
  precision → the classic min(strlen, precision).
- '#' CLEAR, no precision → len = `jal 0x80047FFC` (**strlen**, the A0
  0x1B trampoline).
- '#' SET (NON-STANDARD — a length-PREFIXED string): the FIRST BYTE of
  the pointed-at buffer is the length, the string starts at ptr+1
  (sp+0x240 = ptr+1); len = the first byte; with a precision →
  len = min(first byte, precision). The emit then copies len bytes from
  ptr+1. No `.asciz` NUL scan happens on this arm.
- The result (str start, len) goes to the emit tail (§6) like any
  conversion.

## 6. The emit pipeline (0x80048C9C..0x80048D6C) and 'n'

len < width AND LEFT_JUSTIFY clear → the right-side pad loop: `sb 0x20
(space), out + count` per missing slot (the width cell decrements per
pad). Then `jal 0x80048DCC` = the A0 **memmove** trampoline: memmove(out
+ count, sp+0x240 - len (the scratch start), len) — a0 = out+count, a1 =
the scratch, a2 = len. count += len. len < width AND LEFT_JUSTIFY set →
the left-side pad loop (spaces after the value). NOTE: the emit pads
with SPACES only — the zero padding is entirely inside the digit build
(via the width→precision trick), so "%08d" zeroes but "%-8d"/"%8d"
space-pad here.

'n' (0x80048B0C): the pointer arg = lw; 'h' set → `sh count, (ptr)`;
'l'/'L'/default → `sw count, (ptr)`; the count cell = sp+0x248 = the
chars written so far. Then the main loop continues (no emit).

## 7. The abort semantics — unsupported conversions TRUNCATE

The default arm 0x80048B7C: if the conversion char == '%' → emit one
'%' (sb at out+count, count++) and continue (the %% escape — the lone
'%' at the end of a format string also lands here via the spec parse
reading the NUL, then aborting the same way but WITHOUT the extra emit —
char 0 != '%' → straight to the epilogue). If the char is anything else
('f', 'e', 'g', 'z', 'b', ...) → **j 0x80048D90 = the epilogue**: the
output is NUL-terminated at out+count and the function returns —
i.e. an unsupported conversion silently TRUNCATES the formatted string
at that point. All exit paths share the epilogue: `sb zero, (out +
count)`; `return v0 = count` (the char count, NUL excluded).

## 8. The format-string vocabulary census (the engine's live surface)

The 97 `%`-carrying `.asciz` strings across g3_jp's data rows use ONLY:
%d, %s, %06d, %08ld, %x, %02x, %04x, %08x (80 of the 97 are pure
integer conversions) — all inside the supported set; **zero** float
conversions (consistent with §3) and **zero** `%#` uses (the
length-prefixed-%s arm of §5 is STRING-DEAD — reachable only from a
runtime-built format, and the game's sprintf callers pass literal
constants per pass 83's six-site census). The length-prefixed arm and
the 'n' arm are engine capability without in-tree string users; the
'p' arm is likewise unused by the data strings.

## 9. Verified vs inferred, and what stays open

VERIFIED (word-by-word over the full 0x8004803C..0x80048DB4 decode):
the packed spec struct + template copy; every flag arm and its bit; the
width/precision parse including the '*' negatives; the conversion
switch's full target list; the fetch shapes (lh/lhu/lw per modifier per
family); the sign/zero-pad resolution with the width-1 sign slot; the
backward digit build; the '#' octal/hex prefixes and the %#s
length-prefix arm; the %s memchr/strlen split; the space-pad emit
pipeline with the memmove copy; the %n store shapes; the invalid-
conversion abort; the epilogue (NUL + return count); the three data
tables (the zero template, both hex digit tables); the A0 trampolines
(strlen 0x1B / memchr 0x2E / memmove).

INFERRED (labeled): the '#' octal prefix's exact push (the arm shares
the hex prefix code shape — one word-level check short of pinned); the
'L' flag reaching only the d/i fetch's 0x40 test (the bit is OR'd at
0x800483C0 but the d/i fetch tests only bit 0x40 — so 'L' behaves as
'l' for the integer family and is a no-op for o/x's lhu-vs-lw choice
beyond the shared 0x40 test).

OPEN: (a) whether the memchr-precision path's NULL result falls back to
precision or 0 (the chunk chain at 0x80048AE0.. computes the length; the
bne chain reads as fallback-to-precision — one word-level check short of
pinned); (b) the octal arm's '#' with a zero value (the C rule emits
"0" either way — the engine's exact byte path unpinned); (c) whether any
of the six call sites passes a runtime-built format (the census says
literal constants; a runtime format would activate the dead arms).
