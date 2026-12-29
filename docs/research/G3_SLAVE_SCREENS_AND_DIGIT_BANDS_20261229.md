# G3 the remaining SLAVE screens — the append-ABI erratum, the B92F8
# read-only-zero verdict, the two digit bands' consumers, the 24-segment
# bar, and the sprite-table closure for every appended key (pass 153,
# 2026-12-29)

Window cron-agent-loop-202612291410 (job 540513 fire 74). Closes fire 73's
Next (1) + (2) (= pass 152's doc §11 items 1-2): *the 0x100+4i per-seat tag
band's four sprites + the remaining SLAVE screens (mode 5 func_800442E4,
mode 6 func_800443D4, mode 7 func_8004446C, mode 8 func_80044538, mode 9
func_80044A4C, mode 10 func_80044B30, mode 2's func_80044BE0 — three more
func_800454D8 call sites ride 800447AC/80044CDC/80044DF8)*.

HEADLINE: **half the slave-screen band never renders, and now we can prove
it from three independent directions.** (1) `D_800B92F8` — the gate of the
modes 5/6/7/9/10 sub-arms — has **zero store sites in the whole JP tree**
(symbolized + raw-word scan), so those screens draw only their title
strings. (2) The append-ABI erratum: the appender's second argument lands
at GsSPRITE.**x** (+4) and the third at GsSPRITE.**y** (+6) — fires 71-73's
"(key, y, x)" wording was inverted. (3) The sprite-table sweep finds **nine
appended keys with no table row** — every one of them sits behind a gate
that is itself closed or a live-walk value that the getter silently drops.
The live content rides modes 2 (SLAVE_WINDOW_MGR: the 24-segment bar + the
per-seat scores + the total) and 8 (SLAVE_RANKING: the same scores plus the
percent readout), driven by the publisher `func_800419B0`'s copy chain —
whose full read/write map is now pinned (B9228 = copy of B90B0, B93B8 =
copy of B92C8).

Read-only; 90 byte-verified facts in
`scripts/pass153_slave_screens_and_digits.py` (tags A–AC). No C/asm/yaml
edits; no renames; no match claim changed.

## 1. The append-ABI erratum (tag A)

`func_80041AB0(key, a1, a2)` stores `{key @+0, a1 @+2, a2 @+4}` into the
6-byte MAIN list (the appender body). The consumer `func_8002F53C` copies
the 0x24-byte GsSPRITE template into the 0x28-stride dest record, then
stores the list's second halfword at **dest+4** and the third at
**dest+6** — and the LIBGS.H 3.3 layout (pass 145's header cite) puts
`short x` at +4 and `short y` at +6. The ±0x12 patch reads/writes dest+6
(pass 147's "y-patch" label was right). **ERRATUM: the append signature is
`func_80041AB0(key, X, Y)`** — pass 152 §1's "the second and third
arguments are the y/x placement" and §7's digit-display labels invert x/y.
The key/placement tuples themselves are unchanged; only the labels flip.
This pass writes all tuples as {key, X, Y}.

## 2. The screen strings — the mode map is complete (tag B)

The six handlers print (via the string drawer `func_800236CC`):

| mode | handler | string |
|---|---|---|
| 5 | `func_800442E4` | `D_80021F48` "SLAVE_MISSION" |
| 6 | `func_800443D4` | `D_80021F58` "SLAVE_TITLE" |
| 7 | `func_8004446C` | `D_80021F64` "SLAVE_GAMEOVER" |
| 8 | `func_80044538` | `D_80021F74` "SLAVE_RANKING" |
| 9 | `func_80044A4C` | `D_80021F84` "SLAVE_ENDING" |
| 10 | `func_80044B30` | `D_80021F94` "SLAVE_DEAD" |

The full 12-mode map: 0 none, 1 SLAVE_CLR_MSG_BOARD, 2 SLAVE_WINDOW_MGR,
3 SLAVE_ENTRY, 4 SLAVE_TAKEOFF, 5 SLAVE_MISSION, 6 SLAVE_TITLE,
7 SLAVE_GAMEOVER, 8 SLAVE_RANKING, 9 SLAVE_ENDING, 10 SLAVE_DEAD,
11 SLAVE_DEPATURE. The string-table order still is not the arm order (F38
"SLAVE_DEPATURE" sits between TAKEOFF and MISSION but serves mode 11).

## 3. The B92F8 read-only-zero verdict (tag C)

`D_800B92F8` is the gate of modes 5/6/7/9/10's sub-arms (the double-gated
appends below). Its entire JP-tree census: 54 symbolized references, ALL
`lhu`/`lh` reads (the five screens + five more readers in func_80041FE8.s);
the raw-word scan over the code and data bands finds no `sh`/`sw` encoding
with offset 0x92F8 and no gp-relative `0x10E0($gp)` form (gp = 0x800B8218,
solved from the appender cell packing gp+0x934 = D_800B8B4C). **No writer
exists.** The cell sits in the crt0-zeroed BSS band, so it stays 0 forever:
**the B92F8-gated sub-arms of modes 5/6/7/9/10 never fire in retail JP.**
Those screens render only their title string — plus modes 6/7's window
content (§ 5), which is NOT B92F8-gated.

## 4. Modes 5, 9, 10 — the static pairs (tags D, O, Q)

- Mode 5 (SLAVE_MISSION): the **double gate** — call `func_80044344`,
  re-read B92F8, call `func_8004438C`. 44344 = {0x3DC, X -0x32, Y 0} +
  {0x3DD, X -0xA, Y 0} + {0x3DF, X -0xA, Y 0x14}; 4438C = {0x3E8, X 0xA,
  Y 0} + {0x3E9, X 0x32, Y 0} + {0x3E0, X 0xA, Y 0x14} — X-mirrored
  columns (left/right mission text blocks).
- Mode 9 (SLAVE_ENDING): `func_80044A98` = {0x1B9, X 0, Y -0x28} +
  `func_80044AC0` = {0x1BD, X 0, Y 0x28}, one B92F8 gate.
- Mode 10 (SLAVE_DEAD): `func_80044B90` = {0x3D0, X -0x64, Y -0x28} (the
  same static as mode 7's) + `func_80044BB8` = {0x188, X 0x64, Y -0x28},
  one B92F8 gate. Symmetric left/right with mode 7's pair.

## 5. Modes 6 and 7 — the window-content carriers (tags E, F)

Mode 6 (SLAVE_TITLE) = print "SLAVE_TITLE" → `jal func_80043908` — the
shared body that prints "SLAVE_WINDOW_MGR" AND calls `func_80044BE0` (the
full window content, § 7) — then the B92F8-gated `func_80044420` =
{0x3BD, X 0, Y 0x32} iff `lh D_800B8D60 == 2` OR `lhu D_800B9258 & 0x60`
(the OR-composition; with B8D60 zero-only the live opener is the 0x60
mask). So SLAVE_TITLE renders the window-mgr content under both strings.

Mode 7 (SLAVE_GAMEOVER) = print "SLAVE_GAMEOVER" → the B92F8-gated
`func_800444D4` = {0x3D0, X -0x64, Y -0x28} → re-read → `func_800444FC`:
`a0 = lh D_800B8E60 == 1 ? 0x3D1 : 0x188`, then the fall-through append
{a0, X 0x64, Y -0x28} (a branch-fallthrough composition — the compiler
splices the two arms into func_8004451C). Every path reaches
`func_80044BE0`: the gameover screen always draws the window content.

## 6. Mode 8 — SLAVE_RANKING (tags G–N)

**Head** (`func_80044538` + the loop label func_80044560): print
"SLAVE_RANKING"; the aggregate walk = 4 iterations `lw +0x4` over the four
0x10-byte seat objects OR'd → `sw D_800B8B60`; 4 → `sh D_800B8B68`;
`lh D_800B9228` → s0; `jal func_800445C8` with delay-slot `srl a0, a0, 16`
(a0 = aggregate>>16 — **DEAD**: 445C8's first body insn overwrites a0);
`jal func_80044698(D_8009EDCC, B9228, D_8017E048)` — a0 DEAD again (44698
reads only a1/a2); `jal func_80044630`. D_800B8B60/B8B68 have exactly 4
symbolized references in the tree = mode 8's own writes — a **write-only
pair** (the pass-34 publish-only class).

**Left/right statics**: `func_800445C8` = {0x3F8, -0x64, -0x46}, {0x1C1,
-0xA0, -0x32}, {0x184, -0xB9, -0x28}, {0x185, -0x50, -0x28} + jal 4481C +
jal 44858; `func_80044630` = {0x3F9, 0x82, -0x46}, {0x183, 0x4B, -0x32},
{0x186, 0x32, -0x28}, {0x187, 0x87, -0x28} + jal 4492C + jal 449A4.
`func_8004481C` = key pick `lh D_800B8E60 == 1 ? 0x1C2 : 0x18A` at
(X -0x50, Y -0x32).

**The seat-row walk** (`func_80044698` → func_800446D0 → tail): 4
iterations, bit test `B9228 & (1 << i)`; per set bit: `func_8004472C(a0 =
X = -0xC8 + i*0x84, a1 = i)` + `func_80044778(X, seat obj)`; X step 0x84,
obj += 0x10. `func_8004472C` = {i + 0x3B2, X, Y -0x19} — pass 152's
seat-frame band, now also on the ranking screen in bit order — plus
{i + 0x3FA, X, Y 0x37}: **pass 147's class-14 band 0x3FA..0x3FD finally
has its consumers pinned** (the ranking screen's four seat rows).

**The per-seat number** (vsprintf site 2 of 4): `func_80044778` =
`vsprintf(sp+0x10, D_800B8958 "%06d", lw obj+4 * 10)` @800447AC; the char
walk skips every '0' byte (leading-zero suppression for the zero-padded
format) and renders the rest as `c + 0x1CB` at (X = X_base - 0x18 + 8*n,
Y = 0x41).

**The percent readout**: `func_80044858` = s0 = `lh D_800B92C8` / 100;
quotient == 100 → {0x1FC, -0x26, -0x28}, {0x1FB, -0x1E, -0x28}, {0x1FB,
-0x16, -0x28} ("100" with the digit band) + the 0x65 marker at X -0x8;
else two digits of floor(B92C8/100) at X -0x1E/-0x16 + the same 0x65
marker (Y -0x28 throughout).

**The total text** (small band): `func_8004492C` renders six chars
`D_80172EA4[2..7]` as `byte + 0x1CB` at (X = 0xA0 + 8*i, Y -0x32) — no
'0'-skip.

**The 4-digit counter**: `func_800449A4` = a0 = min(`lh D_800B8CD0`,
0x270F); 4 iterations of div-10 with digit = rem & 0xF + 0x1FB at
(X = 0xE6 - 8*i, Y -0x28) — **zero-padded**, right-aligned with a
descending X, no '0'-skip. D_800B8CD0 = the publisher's copy of
`lhu D_800B8FC0` (§ 9).

## 7. Mode 2 — the SLAVE_WINDOW_MGR content (tags R–Y)

`func_80044BE0` = `jal func_80044C44`, then the B92F8 gate → `jal
func_80044CF4`, `jal func_80044E68` (delay slot a0 = -0xBF), `jal
func_80045010`, `jal func_80045038`, `jal func_80045168`, `jal
func_800451E0`.

**The percent writer** (`func_80044C44`): v1 = `lh D_800B93B8` clamped
(negative → 0, ≥ 0x2711 → 0x2710), ÷ 100 → `sh D_800B9090` — **THE WRITER
of the bar cell**; then the 4-object sum walk (`lw +0x4`, addu) → a2 =
(a3*4 + a3)*2 = a3*10 → `vsprintf(D_80172EA4, D_800B8960 "%08ld", a3*10)`
@80044CDC — **the buffer writer** (vsprintf site 4 of 4). So
`D_800B9090 = clamp(B93B8, 0..10000)/100` in 0..100.

**The seat walk** (`func_80044CF4`): 4 iterations, bit = `lhu D_800B9228
& (1 << i)` (the same bit law as mode 8's walk); per set bit:
`func_80044DC4(obj, X = -0xF2 + 0x7B*i)` + {(lhu obj+8 & 7) + 0x11F,
X + 0x59, Y 0x64} + {0x3F0 + i, X + 0x36, Y 0x5C}.

**The per-seat number** (vsprintf site 3 of 4): `func_80044DC4` =
`vsprintf(sp+0x10, D_800B8968 "%06d", lw obj+4 * 10)` @80044DF8 + the char
walk skipping '0', rendering `c + 0x1B7` at (X = base + 13*n, Y = 0x65) —
the LARGE band with the 13-px advance.

**The 24-segment bar** (`func_80044E68`, the X cursor starts at -0xBF):
three passes over `lh D_800B9090` — (1) `(B9090 >> 2)` copies of 0x147 at
Y -0x5E with X += 8 per segment (the cursor saved back); (2) if B9090 !=
100, ONE key `((B9090 & 3) ^ 3) + 0x148` at the cursor (the tail piece);
(3) if B9090 < 0x60, `(0x18 - (B9090 >> 2))` copies of 0x14B — the classic
filled/tail/empty bar: 24 segments at 8 px.

**The labels**: `func_80045010` = {0x144, X -0x74, Y -0x62};
`func_80045038` = jal `func_80045078` (the B9090 two-digit readout: ≥ 100
→ "100" = {0x1E8, 0x11}, {0x1E7, 0x1E}, {0x1E7, 0x2B}; else digit
d + 0x1E7 at X 0x1E / 0x2B — the LARGE band) + {0x3EE, X 0x3C, Y -0x5E} +
{0x3EF, X 0x73, Y -0x5E}.

**The total text** (large band): `func_80045168` renders six chars
`D_80172EA4[2..7]` as `byte + 0x1B7` at (X = 0xA5 + 13*i, Y -0x5E) —
**INDEX-sliced**: the first two chars of the "%08ld" string never render,
and there is NO '0'-skip (unlike the number walks — the two total-text
renderers slice by index, the two number renderers suppress by value).

**The gated tail**: `func_800451E0` = {0x3D3, X 0, Y -0x50} gated
`lh D_800B93B8 >= 0` AND `lh D_800B9380 != 0` AND `lhu D_800B9258 & 0x1C`
(the same 0x1C mask as pass 151's mapper second append and mode 11's
static pair).

## 8. The two digit bands (tag Z)

- **small** = `0x1FB + d` (ASCII `c + 0x1CB`, 8-px X advance) — the
  mode-8 number walk, the mode-8 percent readout, the mode-8 total text
  and the mode-8 4-digit counter. The table rows 0x1FB..0x204 all carry
  class 12 (pass 147's census, now consumer-verified).
- **large** = `0x1E7 + d` (ASCII `c + 0x1B7`, 13-px advance) — the mode-2
  number walk, the mode-2 readout and the mode-2 total text. The table
  rows 0x1E7..0x1F0 all carry class 0.
- the 0x65 marker follows both percent displays; the 0x1FC key is the
  large-band digit '1' used by the "100" arm.

## 9. The publisher map (tag AA)

`func_800419B0` = 14 `lhu` reads (B8F20, B8BF4, B8DA8, B8ED8, B90A0,
B92B8, B8EC8, B92C8, B90B0, B94D8, B8FA0, B8EF8, B8D58, B8FC0) → 15 `sh`
writes: B9260 = 4 (constant), B8F78 = B8F20 (the system_mode byte is a
COPY of B8F20), B92F0 = B8BF4, B9320 = B8DA8, B8CC0 = B8ED8, B8E58 =
B90A0, B8F38 = B92B8, B91D8 = B8EC8, **B93B8 = B92C8** (the mode-2 bar
source is a copy of the very cell mode 8's percent reads), **B9228 =
B90B0** (the seat-bitmask copy — B90B0 is the cell pass 144's reset block
zeroes), B94F0 = B94D8, B9380 = B8FA0, B8E60 = B8EF8, B92C0 = B8D58,
B8CD0 = B8FC0. The append-list count resets (0x934/0x936($gp) — the cells
beside the D_800B8B48/D_800B8B50 pointers, gp = 0x800B8218) and D_800B8F48
= 0 ride the pass-146 reset block `func_8004194C`/`func_80041978`, NOT the
publisher. D_800B92F8 is not publisher-written (§ 3).

## 10. The sprite-table closure (tag AB)

The 0x34-stride static table at 0x80070A38 parses as **285 records × 13
words** (284 real rows + the 0xFFFFFFFF sentinel at slot 284, pass
145/147's census). The template spans are zeroed in image (boot-built).

**Next (1) closed**: the four per-seat tag keys exist as rows — key 0x100:
idx 3, flags 0, class 1; 0x104: idx 7; 0x108: idx 11; 0x10C: idx 15 (idx
steps of 4, matching the i*4+0x100 walk; the idx values are the DAT blob
indices the resolver func_800252D4 maps).

**The sweep**: 117 distinct appended keys across modes 2..11 — NINE have
NO sprite-table row (the getter func_8003007C returns -1 and the consumer
drops the record): 0x11F/0x124/0x125/0x126 = the mode-2 tag append's
(obj+8 & 7) values 0/5/6/7 (a LIVE walk — only values 1..4 render, keys
0x120..0x123); 0x3BD = mode 6's OR-gated append (the 0x60 mask CAN open —
the append fires but is a silent miss); 0x3DD/0x3E9 = mode 5's column pair
(behind the dead B92F8 gate); 0x3DE = the entry-less orphan (§ 11); 0x3F6
= mode 3's append, now dead three times over (the B8D60 zero-only gate +
the B9258 & 0x30 mask + the missing row). Every LIVE append outside these
gates resolves to an existing row.

## 11. The orphan (tag P)

`func_80044AE8` = {0x3DE, X 0x32, Y 0x32} gated `lh D_800B8DD0 == 0` AND
`lh D_800B90B8 < 0x1E` — ZERO callers in the JP tree (no symbolized jal,
no raw jal word 0x0C0112BA in the scanned bands). Entry-less, the pass-143
class; its key 0x3DE is also table-absent (§ 10), so the block could never
have rendered anything.

## 12. The EU mirror (tag AC)

The EU twins exist at JP − 0x3E0 in `asm/g3org_eu/nonmatchings/
func_80043CEC.s` (func_80043F04/43FF4/4408C/44158/4466C/44750/44800/44864).
Shape-equal (funcs/D_ masked, whitespace collapsed per the fire-72 lesson)
on four representative bodies: mode 5 (20 insns), the mode-8 head (10),
the window content (21), the percent writer (8) — the JP − 0x3E0 map holds
through the band, so every verdict above holds for both regions (with the
per-region symbol-map trap of pass 152 §10 still in force).

## 13. Next

1. `func_80041FE8.s`'s five B92F8 readers — the OTHER consumer of the
   never-written cell (probably the same always-zero pattern).
2. The seat objects' +4/+8 writers (the %06d score sources and the
   0x11F-band tag values) — who fills D_8017E048's four records.
3. Fire 72's Next (3): the slot-0x11 value's semantics — still open.
4. Fire 68's Next (4): the dest D_801506D8's renderer + D_800B89A8's
   readers.
5. Fire 65's standing items: the trio-cell writers (D_801551B6+0x8Ck), the
   mode-machine gate contexts, the eu 13-step chain, the per-module
   encoding sweep.
6. The 0x80022DF8 retitle (owner-relevant) + the jtb consumed-but-unnamed
   members.
7. Links return → fresh-set FIRST, then runbook Phase A/B (ladder CLOSED,
   C owner-gated).
8. The standing fresh-set request (day ~82).
9. The do-NOT-grab list unchanged (mainmenu_jp lane, shared names,
   owner-gated rows, parked lanes per WORK_QUEUE.md).
