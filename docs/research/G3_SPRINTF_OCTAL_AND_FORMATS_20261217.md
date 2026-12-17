# R1 pass 100 — the sprintf engine's octal '#' path and the format-arg
# census close pass 86's opens (b) and (c)

Closes pass 86 open (b) (the octal arm's '#' with a zero value — "the C
rule emits \"0\" either way; the engine's exact byte path unpinned") and
pass 86 open (c) (whether any call site passes a runtime-built format).
Pass 92 already closed open (a). All addresses g3_jp; docs only, zero
tree change.

## 1. The stack-cell map, now pinned

The engine `func_8004803C(buf, fmt, ...)` (0x8004803C..0x80048D90, pass
83/86) keeps its state on the frame; the exact cells behind pass 86's
glosses:

| cell | role | writers |
|------|------|---------|
| 0x2C($sp) | the flags word (1 '-' LEFT, 2 '+' PLUS, 4 '#' ALT, 8 '0' ZERO_PAD, 0x10 precision-set, 0x20 'h', 0x40 'l', 0x80 'L') | the flag loop |
| 0x28($sp) | the vararg cursor | every fetch |
| 0x30($sp) | THE WIDTH cell | the '*' width arm func_80048184 (`sw vararg, 0x30`, negative → flags \|= 1 + negate) and the digit loop func_8004820C (`width = width*10 + d`, self-looping with the delay-slot seed) |
| 0x34($sp) | THE PRECISION cell | the '*' precision arm (0x8004829C, fetch after '.') and the precision digit loop func_800482CC (same ×10+d shape, seeded at 0; a negative '*' result stays stored with bit 0x10 clear) |
| 0x240($sp) | the backward scratch pointer | the digit/prefix pushes |
| 0x244($sp) | the fetched value | the conversion fetches |
| 0x250($sp) | the digit/emit length | the digit build, the '#' prepend, the fill loop |
| 0x254($sp) | the current format char | the loop |
| 0x25C($sp) | the format cursor | the loop |
| 0x3C($sp) | the hex digit-table pointer | the x/X arms |

## 2. Open (b) closes: the octal arm byte-for-byte, including '#' with zero

The 'o' arm (0x8004864C..0x800487C4) regimes:

1. **Fetch** (func_8004864C/func_80048680/func_80048694): 'l' → lw; 'h' →
   lw then an lhu truncate of the fetched cell (0x800486AC); plain → lw.
   (No sign handling — unsigned by construction.)
2. **Target resolution** (func_800486BC/func_800486F0), reached only when
   bit 0x10 (precision-set) is CLEAR:
   - ZERO_PAD set (`%0..o`): `0x34 = 0x30` — **the fill target becomes
     the width** (the copy at 0x800486E8 runs on the zero-pad fallthrough).
   - ZERO_PAD clear: the copy is SKIPPED (the branch at 0x800486D8 leaves
     0x34 = the parsed precision, 0 when unset) and the floor at
     func_800486F0 tests the OLD 0x34: `bgtz t5 → keep`, else
     `0x34 = 1` — the C "at least one digit" floor. (A negative '*'
     precision also lands here → floor 1.)
   - Precision SET: neither runs — the fill target is the parsed
     precision (a parsed-negative precision with bit 0x10 clear is
     handled by the floor above).
3. **The digit build** (func_80048708/func_80048714): `len = 0` then
   `beqz value → func_80048750` — **value 0 pushes NO digits** (the
   do-while is skipped, not run-once); value != 0 → the andi-7/'0'+m,
   srl-3 backward build.
4. **The '#' prepend** (func_80048750, 0x8004875C..0x800487AC): runs only
   if bit 0x4 set AND `len != 0` (the `beqz t7` at 0x8004876C) AND the
   LEFTMOST digit (lb at 0x240(sp), the backward scratch's current head)
   is not already '0' (the `beq t8, '0'` at 0x80048784); prepend = push
   '0' at scratch-1, len += 1. For a nonzero octal value the leftmost
   digit is never '0', so the guard's second half only matters for the
   compiler's shared shape; the `len != 0` guard is what makes value 0
   skip the prepend.
5. **The '0' fill** (func_800487B0/func_800487C4): while `len < target`,
   one push per entry with len += 1 in the DELAY SLOT (the branch's
   delay `sw t5, 0x250(sp)` executes on both the taken and not-taken
   paths — the exit iteration still commits its increment), so the final
   len is the first value >= target.

Simulation of the exact branch/delay structure against glibc (all nine
regimes match):

| format | value | engine result | glibc |
|--------|-------|---------------|-------|
| %o | 0 | "0" | "0" |
| %#o | 0 | "0" | "0" (no "00") |
| %o | 8 | "10" | "10" |
| %#o | 8 | "010" | "010" |
| %08o | 3 | "00000003" | "00000003" |
| %#08o | 8 | "00000010" | "00000010" |
| %#.4o | 8 | "0010" | "0010" |
| %.0o | 0 | "" | "" |
| %#.0o | 0 | "" | "" |

Open (b)'s answer: **%#o of 0 emits exactly "0"** — the byte path is the
`len != 0` guard at 0x8004876C (skip the prepend) + the no-precision
floor 0x34 = 1 (func_800486F0) + exactly one fill push. The engine is
C-correct across the whole octal surface, including the %.0o-of-0 empty
string and the zero-pad-to-width regime.

## 3. Open (c) closes: the six-site census is complete, all formats literal

The complete caller set of func_8004803C (xref jal channel = 6; five text
jals + ONE raw-word jal in the data rows — the pass-93 lesson, also
already banked as pass 84's sixth site):

| site | a1 (format) | literal | string |
|------|-------------|---------|--------|
| func_800232D0 (0x80023304, the MAP COUNTER overlay) | D_800200CC | yes | `MAP COUNTER = %d` |
| func_80046A28 (0x80046A74, the vestigial counter-difference, pass 83) | D_800ABA70 | yes | `%d` |
| func_80047310 (0x80047310, the per-record score panel) | D_800ABA74 | yes | `%06d` |
| func_80047840 (0x80047840, the grand total) | D_800ABA7C | yes | `%08ld` |
| func_8004795C (0x8004795C, the second score panel) | D_800ABA84 | yes | `%06d` |
| 0x800229CC (raw word 0x0C01200F inside data row data_80022800 — the per-pilot save-name builder, pass 84) | 0x80020098 | yes | `\DRAGOON\%s%d.DAT;1` |

Every a1 is a lui/addiu literal to a .rodata/.data string; none is
register-derived, none is built on the stack. **No runtime-built format
reaches the engine** — the wired live conversions are only d/s (+ the
width/zero-pad machinery), so the o/x/X/u/c/p/n arms, the '#'/'+'/' '
flag arms and the %#s length-prefix arm are STATICALLY DEAD in the retail
image: they exist in the compiled engine, they are byte-verified (this
pass + pass 86), and no live call site can reach them. Open (c)'s answer:
no, and the dead arms stay dead by census.

## 4. Precisions banked against pass 86

- Pass 86 §4's "for o the leading '0'" is now the exact two-guard prepend
  (len != 0 AND leftmost != '0') with the delay-slot-committed fill loop;
  the "the arm shares the hex prefix code shape — one word-level check
  short of pinned" INFERRED label retires.
- The fill-regime map (precision → precision; zero-pad → width; neither →
  floor 1) was not spelled out in pass 86 — banked here; it is what makes
  %8o-of-3 space-pad correctly (target 1, emit pad) while %08o-of-3
  zero-pads (target 8).
- The width/precision cell assignment (0x30 = width, 0x34 = precision)
  pins pass 86's struct gloss to concrete offsets.

## 5. Verified vs inferred; opens

VERIFIED (instruction-level, addresses above): the cell map incl. both
parse loops and both '*' arms; the octal arm's full branch/delay
structure (the fetch/truncate, the target resolution's skip-vs-copy
order, the value-0 digit skip, the two-guard prepend, the
delay-committed fill); the nine-case glibc-equivalence simulation; the
six-site caller census incl. the raw-word channel and the a1-literal
check at every site; the six format strings read from the baseline.

INFERRED (labeled): none new — the octal reading is complete at the byte
level; the dead-arm statement rests on the caller census (a seventh,
indirect caller through a function pointer cannot be excluded by census,
but none exists in the image: the xref word/lui/gp channels for
0x8004803C are 0/0/0 and the engine is never stored into any table).

OPENS: none carried from pass 86 (b)/(c). New small opens: the d/i arm's
own value-0/precision-0 path (same shape presumed, one word-level check
short — the %.0d-of-0 empty-string case); the '%c' arm's width-pad
behavior (C pads '%c' to width with spaces; the engine's c arm at
0x80048A0C is one branch short of pinned).
