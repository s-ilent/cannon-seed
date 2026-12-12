# R1 pass 57 — the 0x80046xxx-47xxx band is a TWELVE-MODE display
# system: func_80046304 is a jump-table mode dispatcher keyed by the
# LOW BYTE of D_800AC044 (= the ABFEC mirror func_80044514 refreshes
# per mode dispatch, pass 56) with 12 arms — plain return, 46424, the
# AC5AC==4-gated 4646C, two row builders (4649C/46CA0/46CD4 via the
# per-slot builder 464E8), FIVE raw-AC3C4-reader arms (46E48/46F38/
# 46FD0/475B0/47694 — pass 56's readers classified), and arm 8 = the
# OR combiner 4709C; the per-slot builder func_800464E8 walks the four
# mirror slots (s2 = -0xB9 + 0x7A*k row positions) and dispatches on
# slot+0xA & 3 into four display arms sharing func_80044614 (the
# 6-byte display-command bump queue {id, y, param} at D_800ABC14,
# counter D_800ABA04, overflow printf) — the timid switch 0x701..0x706
# by slot+0xE, the credit-diff numeric vs D_800AC094, the rank cells
# 0x710+idx*4, type 3 = EMPTY (the 469F0 stub); D_800ABC2C/ABC34 =
# write-only pair (zero readers anywhere); SAME-WINDOW CORRECTION:
# pass 55's 0x800463C4 caller attribution was wrong — the site jals
# func_8004709C (byte-verified), so 464E8's true callers are
# 4649C/46CA0/46CD4 only

Date: 2026-12-12 (window cron-202612121410, job 540513's thirtieth
fire, second item). Scope: g3_jp the 12-way mode dispatcher
func_80046304 + its table jtbl_8002158C, the per-slot mirror builder
func_800464E8/4651C and its four arms (func_80046568/46598/465CC/
46600) + workers (func_80046670/46718/46954/469F0), the shared
display primitive func_80044614 (with the bump pointer D_800ABC14
and the counter 0x798($gp) = D_800ABA04), the timid switch
func_800467A8/46830/46874, the credit-diff numeric func_80046A28,
the rank-number builder func_80046D80, the OR combiner
func_8004709C/470C4 and its callees (func_8004712C/471FC/47194),
the write-only pair D_800ABC2C/ABC34's full census, and the caller
chain func_80022FE4 -> func_80046304.
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 55's next-questions (3) + (4): **func_80046568/46598/465CC/
46600 (the four type-dispatch arms) and D_800ABC2C/ABC34's
consumer**.

## 1. The band's spine: a 12-way mode dispatcher keyed by AC044

**func_80046304** (jal'd from func_80022FE4 at 0x80022FEC, the
results band's per-tick driver — which continues into
func_8002DFD8(ABAB4, ABABC) and func_8002E894): reads
**`lbu D_800AC044`** (the low byte only), bounds-checks `> 0xB ->
printf(D_80021564)`, and dispatches through **jtbl_8002158C** (12
words, read verbatim from the data segment). D_800AC044 is the
FIRST cell func_80044514 stores (pass 56: the 14-cell debug/state
snapshot publisher — `AC044 = lh D_800ABFEC` refreshed per mode
dispatch), so **the mode key = the low byte of the ABFEC state
word** (e.g. ABFEC = 0x30B dispatches arm 11; the 0x300 family
dispatches arm 0). The 12 arms:

| key | target | body |
|---|---|---|
| 0 | func_80046414 | plain return |
| 1 | 0x80046340 | jal func_80046424 |
| 2 | 0x80046350 | `AC5AC == 4` gate -> jal func_8004646C |
| 3 | 0x80046374 | jal func_8004649C |
| 4 | 0x80046384 | jal func_80046CA0 |
| 5 | 0x80046394 | jal func_80046E48 |
| 6 | 0x800463A4 | jal func_80046F38 |
| 7 | 0x800463B4 | jal func_80046FD0 |
| 8 | 0x800463C4 | jal func_8004709C (the OR combiner) |
| 9 | 0x800463D4 | jal func_800475B0 |
| 10 | 0x800463E4 | jal func_80047694 |
| 11 | 0x800463F4 | jal func_80046CD4 |

Arms 5/6/7/9/10 are EXACTLY pass 56's raw AC3C4 readers
(func_80046E48/46F38/46FD0/475B0/47694 — 8 of the 9 raw loads; the
ninth, func_80047744 at 0x80047758, sits outside the table). The
never-armed AC3C4 verdict therefore classifies five of the twelve
modes as statically-inert display states. Arms 3/4/11 build the
per-record rows through func_800464E8 (each first jals the script
note-on func_80022D58 with its own string: D_800215E4 / D_800215F0
/ D_80021600); arm 3's builder additionally runs func_80046C30/
46C68/46B44 after the rows; arm 11 adds the `AC324 & 0x1C`-gated
func_80046D30/46D58 pair.

## 2. func_800464E8 — the per-slot row builder over the mirror

Head: `s4 = a0, s3 = a1` (the two position bases the arm callers
pass — 0x3E2/0x3B2 for arms 3/4/11), **`s2 = -0xB9`**, s1 = 0, s0 =
D_80170394 (the mirror base, stride 0x10). Per slot
(func_8004651C): `lhu slot+0xA` (the snapshot TYPE), `type & 3`:
1 -> func_80046598; else `< 2` (i.e. 0) -> func_80046568; 2 ->
func_800465CC; 3 -> func_80046600. The advance func_8004662C: s4++,
s3++, s1++, s0 += 0x10, loop while s1 < 4.

**The s2 accumulator = the row Y progression**: init -0xB9 = -185,
step `s2 += 0x7A` (122) per record -> -185, -63, 59, 181 for slots
0..3 — the four rows' vertical positions, passed to each worker as
the 5th argument (0x10($sp)). All four arms share the same argument
shape: `a0 = s0` (slot ptr), `a1 = s1` (index, sign-extended),
`a2 = s4`, `a3 = s3`, `0x10($sp) = s2`, and all end with the same
`s2 += 0x7A` then func_8004662C (arm 3 by fallthrough).

**The four workers**:

- **type 0 (func_80046568 -> func_80046670) — the FULL row**: jal
  func_800469F8 (cell 0x4B), func_80046A28 (the credit-diff
  numeric), func_80046A8C (cell 0x3B0), func_80046AE4 (cell 0x3F6,
  gated on `D_800ABE2C == 2` OR `D_800AC324 & 0x30`), func_80046BC4
  (the x*4+0x100 cell 0x14), func_800467A8 (the timid switch),
  func_80046C00 (cell 0x17).
- **type 1 (func_80046598 -> func_80046718) — the reduced row**:
  func_800469F8, func_80046AB8 (cell 0x3B1), func_80046BC4,
  func_800467A8, func_80046C00.
- **type 2 (func_800465CC -> func_80046954) — the rank row**:
  func_80046BC4, func_800469F8, **func_800469F0 (an EMPTY jr-ra
  stub — the row's mid-step does nothing)**, func_80046D80 (the
  rank-number builder: jal func_80025C1C(0x11, index), then cell
  **0x710 + index*4** at y, param 0x37).
- **type 3 (func_80046600) — the EMPTY row**: its worker IS the
  stub func_800469F0; the arm only pushes the accumulator step —
  no display commands at all.

## 3. The shared primitive func_80044614 and the matched-C helpers

**func_80044614(id, y, param)** = the 6-byte display-command bump
queue: `a3 = id; if (id < 0) a3 = 0` (the negative-id clamp), the
counter **0x798($gp) = D_800ABA04** (`>= 0x64` -> printf(D_800214B8)
the overflow warning, no push), else push `{sh id -> +0, sh y ->
+2, sh param -> +4}` into the buffer at `lw D_800ABC14` (the bump
pointer) and `D_800ABC14 += 6`. Everything in this band draws by
pushing these packets — the band is a command-stream display
system, not a direct GsSort caller.

The three matched-C members (landed 2026-10-25, the 0x4B pair
family): **func_800469F8(x, y) = func_80044614(x, y, 0x4B)**;
**func_80046BC4(x, y) = func_80044614(x*4+0x100, y, 0x14)** (the
4-fold extend + 0x100); **func_80046C00(x, y) = func_80044614(x, y,
0x17)** — the same one-src-many-targets wrapper class, callees and
consts all verified in the C comments.

**The timid switch func_800467A8(slot, index, y)**: reads
`lhu slot+0xE` (the +0x86 mirror) and selects {2 -> s0 = 0x702 with
s1 = 0x706; 1 -> s1 = 0x705; 4 -> s0 = 0x703 with s1 = 0x705; 8 ->
s1 = 0x705; default s0 = 0x704, unmatched -> -1} — a pair of
timid/text ids per record code — then func_80046830: jal
func_80046DEC(index) (the name-equality check via func_80025944(3)
and func_80025944(0x10)), jal func_80025944(4) and
**strcpy(D_80144824, v0)** (the name buffer copy) followed by the
7-slot terminator scan (`0x20` space / `0x28` open-paren byte
comparisons over D_80144824/D_80144825 — a name truncation
pass).

**The credit-diff numeric func_80046A28(slot, y)**: gate
`D_800ABE2C == 2` -> exit; else `slot+0x0` (the snapshot CREDIT)
vs **D_800AC094**; if credit < AC094: jal func_8004803C(buffer,
D_800ABA70, AC094 - credit) — a numeric-format call producing the
difference string (the deficit display).

## 4. The OR combiner (arm 8) in full

func_8004709C: script note-on func_80022D58(D_8002163C), then
func_800470C4: the four-iteration OR loop (`lw slot+0x4`, v1 += 0x10,
s0 3..0) accumulating into a0, **`sw a0 -> D_800ABC2C`**,
**`sh 4 -> D_800ABC34`**; then `s0 = lh D_800AC2F4` (the AC17C
MIRROR — the cell pass 56 proved func_80044514 refreshes per mode
dispatch, so this read is live-fed); `a0 = OR >> 16` rides the
delay slot into **func_8004712C — whose head OVERWRITES a0 = 0x3F8**
(the arg is passed and ignored, a dead argument); then a0 =
D_80092084, a1 = the AC2F4 value, a2 = D_80170394 -> **func_800471FC**
(the row builder over the mirror from Y = -0xC8, s1 = 3 down — the
same descending shape); then **func_80047194** (the fixed sprite
band 0x3F9/0x183/0x186/0x187 at y = 0x82/0x4B/0x32/0x87, x-offsets
-0x46/-0x32/-0x28) and the func_80047490/47508 pair.

**D_800ABC2C/ABC34's consumer verdict: write-only pair.** Full
census: exactly TWO references each (the writer's own lui+sw/sh at
0x800470D8-0x800470E8), zero loads in any form (no lui-load, no
0x9C0($gp) alias — $gp = 0x800AB26C, no data-segment word). The
aggregate's only observable use is the DEAD ARG to func_8004712C;
the mirror's rows are built from the AC2F4 feed and the slots
directly. Like AC3C4 and record+0x60 (pass 56), the OR composite is
computed every arm-8 dispatch and read by nothing — residue of a
metric the display never consumed (or that a below-census reader
would have consumed).

## 5. The pass-55 erratum (same-window correction)

Pass 55's note lists func_800464E8's callers as "func_80046304 via
0x800463C4, func_8004649C via 0x800464B8, func_80046CA0 via
0x80046CBC/0x80046CF0". **Both attributions at the extremes are
wrong**:

1. The site 0x800463C4 (inside func_80046304) jals
   **func_8004709C**, not func_800464E8 — byte-verified
   (instruction word 0x0C011C27 = jal 0x8004709C; it is arm 8 of
   the table above).
2. The site 0x80046CF0 belongs to **func_80046CD4** (arm 11), not
   func_80046CA0 (whose jal is at 0x80046CBC).

**func_800464E8's true caller set = {func_8004649C @0x800464B8,
func_80046CA0 @0x80046CBC, func_80046CD4 @0x80046CF0}** — three
callers still, but func_80046304 reaches the builder only
transitively through arms 3/4/11. The pass-55 note's mirror-dispatch
claim (func_80042C90's jal at 0x80042CB8 -> func_8004515C) is
unaffected.

## 6. Verified vs inferred

Verified (instruction-level + data-segment): the 12 table words of
jtbl_8002158C; func_80046304's key read (lbu AC044) and bounds
printf; the five raw-reader arms matching pass 56's reader census;
func_800464E8's head (s2 = -0xB9, the D_80170394 walk) and the
per-slot type dispatch (+0xA & 3, the four targets); the four
workers' full call lists; the advance's register deltas; the s2
step 0x7A at all four arm tails; func_80044614's full body (the
negative clamp, the D_800ABA04 counter with the 0x64 printf gate,
the 6-byte push through the D_800ABC14 bump pointer); the three
matched-C helper bodies; the timid switch's five outcome pairs and
the D_80144824 name-copy scan; func_80046A28's credit-vs-AC094
diff and the func_8004803C format call; the combiner's OR loop,
the ABC2C/ABC34 stores, the AC2F4 read, the dead-arg jal, and the
471FC/47194 shapes; the write-only census for both cells (2 refs
each, no alias, no data word); the 0x800463C4/0x80046CF0 byte
decodes for the erratum.

Inferred (flagged): the "display system" intent label (the command
stream, the timid ids, the name buffer and the row positions are
verified; the screen's identity — ranking vs hi-score vs results —
is read through the shapes, not named by a string); the row Y
progression's screen-space meaning (-185/-63/59/181 at the
callers' 0x3E2/0x3B2 bases); func_80046424/4646C (arms 1/2) stay
undecoded; the AC5AC == 4 arm-2 gate's meaning (AC5AC = the
advancer's counter, pass 53); which low-byte values occur at
runtime (the ABFEC writer set's value range — pass 53 banked
0x30B/0x300; the full 0..0xB census is a below-census question).

## 7. Next specific questions

1. func_80046424 and func_8004646C (arms 1/2 — the only undecoded
   arms; 4646C is AC5AC-gated).
2. The ABFEC value census at runtime (which low bytes 0..0xB the
   writers actually produce — arms 5/6/7/9/10's reachability rides
   on it; pairs with the never-armed AC3C4 verdict).
3. func_800471FC's row body in full (the -0xC8 walk's per-slot
   fields and the D_80092084 argument's role).
4. func_80046C30/46C68/46B44 (arm 3's additional builders) — the
   non-row decorations of mode 3.
5. The display-command queue's CONSUMER (who drains the
   D_800ABC14 bump stream per frame — the render-side tie for the
   whole band; the D_800ABA04 counter's reset site).
6. The EU twin of the 12-mode dispatcher (the standing sweep: the
   table, the arms, the builder, the combiner at the EU VAs).
7. The launcher consume's full caller chain + the AC164 decrement's
   downstream meaning (pass 58's standing item).
