# R1 pass 97 — the star-panel draw arms close: the four-row walk, the
# three-level dispatch, and the five style handlers

Fire-41's Next (1) item: func_8004402C's per-row draw arms (the D_80021498
pointer table's five targets). This pass decodes the whole stack. All
addresses g3_jp unless marked; docs only, zero tree change.

## 1. The answer in one line

D_80021498 is the TYPE table (8 word entries covering row types 0-7) under
the four-row walk of func_8004402C; the "five targets" are the five STYLE
arms under func_80045348's second-level jump table jtbl_800214E8
(func_8004546C / func_800455C4 / func_800455F8 / func_800456E0 /
func_80045760); the type-1/7 arm func_800453D8 is itself a third-level
STEP machine whose body the census mis-split into a 0x4-byte stub plus
data-word rows (reassembled here). Every arm advances the row's script
cell +0x24; the two finish arms spawn through func_80031C9C, the banked
type-2 Communication-Buffer wrapper.

## 2. The walk — one logical loop, three census rows

func_8004402C (0x28) + func_80044054 (0x48) + func_8004409C (0x30) are
ONE loop split by row boundaries:

- setup (func_8004402C): frame 0x20; s0 = D_8016B014 (the 123-row x 0xAC
  work table, pass 90's mode-0 zeroing target); s1 = 0 (row index); s2 =
  D_80021498 (the type table).
- per row (func_80044054): `v1 = lh 0x0(s0)` — the row's +0 halfword, the
  row TYPE; if `type > 7` skip; else `v0 = s2[type * 4]` and `jr v0` —
  the arms live INLINE in the same body:
  - 0x80044098 (type 0, and the types-2-6 fallthrough): nothing drawn,
    `v0 = s1 + 1`;
  - 0x80044080 (types 1 and 7): `jal func_800453D8(s0)`, then `j
    func_8004409C` with `v0 = s1 + 1`;
  - 0x80044090 (types 2-6): `jal func_80045348(s0)` and FALL THROUGH into
    0x80044098 (advance).
- loop step (func_8004409C): `s1 = v0` sign-extended; if `s1 < 4` back to
  func_80044054 (delay slot: `s0 += 0xAC`); else return. THE WALK IS FOUR
  ROWS ONLY — D_8016B014 rows 0..3, the panel rows (pass 90's mode-0
  generic fill walks the same four rows and breaks at the selected one).
- the caller (pass 90's anchor, confirmed): func_800440CC (0x3C) = `AC29C
  = 0; jal func_8004402C; AC29C = 1; jal func_8004402C` — the two-pass
  flag D_800AC29C 0/1 around two full walks. The arms themselves never
  read AC29C; its readers live elsewhere (0x80034CEC, 0x8003A48C,
  0x8003CBAC inside the sequence unit, plus one in func_8002A2DC.s) — the
  pass flag flavors the downstream draw helpers, not the script arms.

The type table D_80021498 (8 entries at 0x80021498..0x800214B4):
[0x80044098, 0x80044080, 0x80044090, 0x80044090, 0x80044090, 0x80044090,
0x80044090, 0x80044080] — type 0 = no draw; types 1 AND 7 share the
func_800453D8 machine; types 2-6 share func_80045348.

## 3. The types-2-6 arm — func_80045348 (0x80) and jtbl_800214E8

`v1 = lh 0x24(a0)` (the row's +0x24 = the SCRIPT STEP); if `> 4` skip
(func_800453C8, the shared lw-ra return tail); else `jtbl_800214E8[v1]` —
the five word entries at 0x800214E8..0x800214F8 = [0x80045380, 0x80045390,
0x800453A0, 0x800453B0, 0x800453C0]:

- **style 0 — func_8004546C (0x88), the INIT/draw step**: `row+0x30 = lh
  row+0x76 + 0x2F (47)`; `row+0x66 = D_8008B630[row+0x76 & 7]` — the
  8-variant duration table **D_8008B630 = [1, 150 (0x96), 33 (0x21), 25
  (0x19), 17 (0x11), 9, 1, 150]** — stored in the jal func_8004588C delay
  slot; `row+0xE = 0x7000 (28672)`; `row+0x6 = lh row+0x4A; row+0xA = lhu
  row+0x4E` (the draw params copied into the +0x6/+0xA/+0xE triple);
  `jal func_80045928(row)`; `row+0x42 = 0x100 (256)`; `row+0x24++`.
- **style 1 — func_800455C4 (0x2C), the COUNTDOWN step**: `row+0x66--`;
  when the sign-extended value goes negative, `row+0x24++`. NOTE: this
  same function is ALSO the type-1 machine's step 1 — shared arm.
- **style 2 — func_800455F8 (0x48), the WINDOW-TEST step**: with E = lh
  row+0xE, S = lhu row+0x52, F = lhu row+0x42: `((E - F) - S) ^ (E - S) <
  0` -> `row+0x24++` — the XOR-sign trick: advance exactly when S enters
  the window [E - F, E).
- **style 3 — func_800456E0 (0x40), the SPIN+PIN step**: `row+0x78 += 0x800
  (2048)` per tick (a 16-bit angle accumulator, half a GsID circle per
  tick); when it wraps to exactly 0 -> `row+0x12 = 0x7FFF (32767)` (the
  pin stores in func_80045720's first delay slot) and `row+0x24++`; BOTH
  paths converge on the continuation row **func_80045720 (0x40)**: three
  `jal func_80030454` trig evaluations — a0 = lh row+0x10/+0x12/+0x14,
  results to row+0x18/0x1C/0x20 (the banked producer-record angle ->
  converted-form map) — then `jal func_80031C9C(row)` — **the type-2
  Communication-Buffer spawn wrapper** (banked: 7 of its 8 call sites sit
  in exactly this 0x800456xx-0x800458xx cluster) — return.
- **style 4 — func_80045760 (0x20), the TERMINATE step**: `jal
  func_80031C9C` (spawn with the row as passed); return.

## 4. The type-1/7 arm — func_800453D8, the reassembled step machine

The census row func_800453D8 is a 0x4-byte stub (`addiu sp, -0x18`); its
body continues through the data-word rows intr_restart_tail,
intr_start_aux1, intr_start_aux2, intr_start_aux5 and the small code rows
func_80045408 / func_80045424 / func_80045434 / func_80045444 /
func_80045454. Reassembled (all branch encodings verified):

- 0x800453DC `sw ra, 0x10(sp)`; 0x800453E0 `lh v1, 0x24(a0)`; `beq v1, 1
  -> 0x80045434` (word 0x10620012, +0x48); `slti v0, v1, 2`; `beq v0, 0
  -> 0x80045408` (+0x14, the >= 2 chain); `beq v1, 0 -> 0x80045424`
  (+0x28, step 0); default `j 0x8004545C` (0x08011517 — the tail).
- 0x80045408: `beq v1, 2 -> 0x80045444`; `beq v1, 3 -> 0x80045454`;
  default `j 0x8004545C` (aux2 row).
- step 0 (0x80045424) = `jal func_800454F4`; step 1 (0x80045434) = `jal
  func_800455C4` (the shared countdown); step 2 (0x80045444) = `jal
  func_8004565C`; step 3 (0x80045454) = `jal func_80045780`; step >= 4 =
  the tail func_8004545C (0x10).

- **type-1 step 0 — func_800454F4 (0xD0), the INIT step**: the same
  +0x76/+0x30/D_8008B630/+0x66/func_8004588C prologue as style 0; then
  `row+0x6 = 0; row+0xA = -0x80 (-128); row+0xE = 0x100 (256)`;
  `jal func_80045928(row)`; `a0 = lh row+0x4A, a1 = lh row+0x52; jal
  func_8003070C`; `jal func_80030454` on the result — then the x5-x4
  scaling of its low and high halves, NEGATED, stored as the velocity
  pair `row+0x38 = -(5x4xlow), row+0x40 = -(5x4xhigh)` (word cells);
  `row+0x24++`.
- **type-1 step 2 — func_8004565C (0x30), the WINDOW-TEST step**: the
  same XOR-sign trick on WORD fields (row+0x4, row+0x38, row+0x48: advance
  when row+0x48 crosses between (row+0x4 - row+0x38) and row+0x4); the
  census row boundary cuts the post-condition arm (the `lh v1, 0x4A(a0)`
  at 0x80045688 opens the next slice) — honest open.
- **type-1 step 3 — func_80045780 (0x4 stub + intr_start_aux4 words)**:
  `sw ra, 0x14(sp); sw s0, 0x10(sp); s0 = a0; lh v1, 0x00(s0)` (the row
  TYPE again); `bne v1, 1 -> 0x800457B0` (0x14620005, +0x14); the
  type == 1 path: `jal func_80031C9C` (spawn with the passed pointer) and
  `j 0x8004584C` (the epilogue); the other path func_800457B0: `a0 = lh
  row+0x12; jal func_80030454; row+0x1C = v0; jal func_80031C9C(row)` with
  the +0x78/+0x10/+0x30 set loaded — both finish paths SPAWN through the
  type-2 wrapper.

## 5. The row field map this pass adds

Complementing pass 90's mode-0 fill map, the work-table rows (D_8016B014
+ n x 0xAC, n = 0..3 for the panel script) now carry:

- `+0x00` halfword = the row TYPE (0-7; drives D_80021498)
- `+0x24` halfword = the SCRIPT STEP (the per-row program counter; drives
  jtbl_800214E8 for types 2-6, the func_800453D8 compare chain for types
  1/7; incremented by each arm on completion)
- `+0x06/+0x0A/+0x0E` = the per-pass draw params (copied from +0x4A/+0x4E,
  or the literals 0/-128/256 on type-1 init; 0x7000 on style-0 init)
- `+0x30` = the +0x76-derived cell (+47); `+0x42` = the window half-width
  (256 on init); `+0x52` = the animated value; `+0x66` = the countdown
  (D_8008B630[row+0x76 & 7]); `+0x76` = the variant id (& 7); `+0x78` =
  the spin accumulator (+2048/tick, wrap = 0x8000-range overflow to 0)
- `+0x10/+0x12/+0x14` -> `+0x18/+0x1C/+0x20` = the banked angle ->
  trig-form triple (func_80030454)
- `+0x38/+0x40` = the type-1 velocity pair (the negated x5x4-scaled trig
  halves)

## 6. What this changes in the books

- Fire-41's Next (1) draw-arms item closes: the "five targets" =
  jtbl_800214E8's five arms, two of which (style 3 and style 4) end in
  Communication-Buffer spawns; the D_80021498 table is the level above
  them (types), and func_800453D8's step machine the level beside them
  (types 1/7).
- Pass 90's mode-1 reading ("countdown while func_800440CC = the two-pass
  star-panel draw AC29C 0/1 x func_8004402C") is confirmed and now fully
  resolved inside: two walks over FOUR panel rows, each row a script
  stepped by its own +0x24.
- The func_800440CC open from the pass-94 channel-role map (the mode-1
  handler's draw side) closes.
- The row-boundary artifact recurs (func_800453D8 = 0x4 bytes,
  func_80045780 = 0x4 bytes, both with the body in following data-word
  rows) — the pointer-table ground-truth lesson of pass 96 applies here
  too: no table points at these stubs (their dispatchers branch by
  computed address), so the true extents are the reassemblies above.

## 7. Open (honest)

- func_8004588C / func_80045928 / func_8003070C bodies (the draw-param
  and coordinate helpers the init steps call).
- func_8004565C's post-condition arm (the row-boundary cut after
  0x80045688) and the +0x4A-based follow-up.
- The writers of rows 0-3's +0x00 type and +0x24 step outside the arms
  (the mode-0 fill writes +0x3C-family cells per pass 90; the type/step
  writers are the fill's remaining open).
- AC29C's exact effect at its three reader sites (0x80034CEC / 0x8003A48C
  / 0x8003CBAC / func_8002A2DC).
