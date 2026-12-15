# R1 pass 83 — the game's sprintf core: the counter-difference builder's
# dead buffer and the live score panels

Closes pass 80's open question (1) (the worklog Next (2) second half): the
third "queue writer" is not a queue writer — func_8004803C is the game's
own sprintf implementation, and pass 80's counter-difference builder
func_80046A28 formats into a buffer nobody reads. Companion to pass 82
(the type-2/type-3 arms) and pass 80. All addresses g3_jp.

## 1. func_8004803C(buf, fmt, ...) — the game's own sprintf

(the entry function func_8004803C sits at the head of TU
func_8004803C.s, an 88-row band spanning 0x8004803C..0x80048D90
(~0xD54 bytes) whose rows are the formatter and its helper arms; the
full per-row decode remains a queued pass — this note pins the entry,
the ABI and the census.)

- The ABI is pinned at six call sites (§3): a0 = the output buffer,
  a1 = a .rodata format string, a2/a3/stack = the varargs.
- The head: the first format byte is loaded (lb) and stored to a local;
  **a NUL byte bails immediately** (to the 4-byte func_80048D8C); the
  dispatcher compares it against **0x25 ('%')** — literals take the copy
  path, '%' takes the conversion path. A state pointer D_80092094 is read
  at entry (the conversion's working state).
- The call census over the whole 88-row TU: **exactly three callees —
  strlen, memmove, memchr** (each once). No draw calls, no queue pushes,
  no printf: a pure string formatter. Whatever it produces lands in the
  caller's buffer and nowhere else.
- INFERRED (labeled): "the game's own sprintf" identity rests on the
  ABI (buf-first, fmt-second, varargs-after), the .rodata format-string
  args and the pure-string call census; whether any row of this TU is
  shared with the psyq libc rows in the SDK lanes is not probed here —
  a sig-db cross-check is a possible follow-up, and no rename rides on
  it.

## 2. func_80046A28 — the counter-difference builder RETIRED to a dead
## sprintf

(func_80046A28, 0x54 bytes, TU func_80046A28.s; pass 80 §3's "the
record+0x0 value vs D_800AC094 counter-difference builder into
func_8004803C(sp+0x10, &D_800ABA70, ...)" — the reading was right about
the arithmetic and wrong about the consequence.)

- Gates, in order: **lh D_800ABE2C == 2 → bail** (the inverse of the
  band's 0x3F6 gate — the builder runs when the state cell is NOT 2);
  **lh record+0x0 >= lh D_800AC094 → bail** (slt + beqz: proceeds only
  when the record's credit word is strictly below the counter cell).
- Value: a2 = (short)(D_800AC094 - record+0x0) — negu + addu, the
  counter-difference, positive by the gate.
- Call: `func_8004803C(sp+0x10, D_800ABA70, diff)` — D_800ABA70 is the
  format string **"%d"** (byte-read from the data rows:
  `.asciz "%d"`), not a queue base. The a1 (x) argument is accepted and
  never read.
- **The output is dead.** The body ends at the sprintf's delay slot;
  control falls into the shared epilogue func_80046A7C; the sp+0x10
  buffer is read by nothing. The pass-80 "third queue's writer side"
  reading is retired: the type-0 arm emits a gated, discarded "%d" of
  the counter difference every tick it runs. The real queue writers
  remain func_80044614 (FOBJ) and func_800446AC (TEXT) — the same
  write-only-artifact class the campaign keeps meeting (pass 70's
  publish-only cells).

## 3. The six call sites — four live panels, one debug overlay, one
## save-name builder

| site | buffer | format | value | consumer |
|------|--------|--------|-------|----------|
| func_80046A28 (type-0 walker) | stack sp+0x10 | "%d" (D_800ABA70) | (short)(D_800AC094 − record+0x0) | NONE — dead buffer |
| func_800472DC (HUD cluster) | stack sp+0x10 | "%06d" (D_800ABA74) | mirror record+0x4 word × 10 | the merged-tail glyph walk func_80047318 (lbu per formatted char) |
| func_80047814 (HUD cluster) | global D_801651F0 | "%08ld" (D_800ABA7C) | SUM of mirror record+0x4 words (0x10 stride, a0+1 records) × 10 | consumer not traced this pass |
| func_80047928 (HUD cluster) | stack sp+0x10 | "%06d" (D_800ABA84) | mirror record+0x4 word × 10 | merged tail (same shape as 472DC) |
| func_800232D0 (boot TU func_80022AFC.s) | global D_800CC5E4 | "MAP COUNTER = %d" (D_800200CC) | lhu D_800ABFA4 | drawn via func_80024414(a1=1, a2=0x3C, a3=0x60) |
| (the code-as-data band, raw jal 0x0C01200F at 0x800229CC — added by pass 84) | global 0x800CD614 | "\\DRAGOON\\%s%d.DAT;1" (D_80020098) | the partner-name buffer + the save slot | the save-file name builder; see G3_PILOT_FLAG_BAND_20261215.md §3 |

(Six sites total; this note's original five missed the band's raw-word
jal because named-ref greps cannot see calls living in data rows — the
raw-word jal sweep is now part of the census method, recorded in pass
84 §3.)

Details that pin the semantics:

- The ×10 multiplier on every score panel is the **results ×10** of
  pass 55's scoring-loop closure (hold-budget drain → adder accumulate →
  sum → results ×10): the mirror record+0x4 word holds the accumulated
  sum, the panels render it times ten, six digits per record ("%06d")
  and eight digits for the grand total ("%08ld" — a long conversion, the
  only one in the family).
- func_800472DC's and func_80047928's epilogues are tail-merged INTO the
  next row (the same fall-through shape pass 82 documents for the type-3
  arm): the continuation walks the formatted buffer byte-by-byte
  (lbu 0x10($sp + k)) — the per-digit glyph rendering. The buffer is
  genuinely consumed there, unlike §2's dead one.
- func_800232D0 is **gated by get_game_info(0xB) == 1** (func_80025944
  with a0 = 0xB, bne → bail): the MAP_COUNTER_DISP toggle of the pass-79
  gameinfo map. So gameinfo id 0xB's consumer closes: the flag enables
  the "MAP COUNTER = %d" debug overlay drawn at (0x3C, 0x60) through
  func_80024414 from the global D_800CC5E4 (re-read at 0x80024454 in the
  draw band). D_800ABFA4 is the displayed counter value.

## 4. What this closes and what stays open

CLOSED: pass 80's open question (1) — there is no third queue writer;
the counter-difference builder is a vestigial sprintf (dead buffer), and
the enqueuer pair stands alone. func_8004803C's identity, ABI and call
census pinned; the score-panel format family ("%d"/"%06d"/"%08ld") and
the ×10 rendering tied to pass 55's scoring loop; gameinfo id 0xB's
consumer closed.

OPEN: (a) the sprintf body's per-conversion decode (the %d/%ld width and
neg handling — a queued pass of its own; the ABI and the call census do
not depend on it); (b) D_800AC5BC's nibble producer (pass 78's open
question (3), still open); (c) the player-record head+0x2 field's
runtime meaning (pass 24/82's item, runtime territory); (d) the grand
total's consumer (D_801651F0's reader) — a small follow-up census, not a
blocker.
