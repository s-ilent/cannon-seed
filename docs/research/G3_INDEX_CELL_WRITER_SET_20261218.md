# R1 pass 106 — the D_80010E04/06 index cells' JP writer set closes:
# the cells are fields of the work-area struct at 0x80010E00, the
# writers live in the func_80045968 init + the func_800459D4 four-arm
# screen-mode dispatcher (7 encoded call sites incl. a data-embedded
# stub blob), and the readers are the screen-conditional draw walkers

Advances pass 103's open (the D_80010E04/06 writer set: "EU writes
them at 0x800455E8..0x80045600 per pass 24; the JP writers are
unenumerated") and pass 105's slot-cell vocabulary. All addresses
g3_jp; docs only, zero tree change.

## 1. The census (four channels, byte-verified twice)

tools/xref_census.py g3_jp: D_80010E04 = 9 lui-channel refs, 7 for
D_80010E06, ZERO word/gp/jal refs (no pointer-table entries, no
gp-relative form, no code-address confusion). A dedicated scanner
(scripts/scan_index_cells.py, lui+lo compositions with the referencing
instruction's opcode) finds exactly 9 + 7 compositions — census
matches scan, and every one sits in the func_80044B4C row between
0x80045968 and 0x80045F08. TWO of the 16 are invisible to the asm
symbol grep (0x80045AE0 read E06, 0x80045AF0 write E04): they live
inside the dlabels intr_restart_commit (0x80045AB4) and
intr_start_aux6 (0x80045AE4) — interrupt-section code continuations
emitted as raw words — the same pattern as the intr_restart_begin
dlabel at 0x80045A04 (whose j word targets func_80045B6C).

## 2. The estate: the work-area struct at 0x80010E00

func_80045950 = the pointer getter `return 0x80010E00`; func_8004595C
= `return 0x80013200` (the second work area). Layout (byte-pinned):

- +0x00 D_80010E00, +0x02 D_80010E02, +0x04 D_80010E04,
  +0x06 D_80010E06, +0x08 D_80010E08 — the halfword cells.
- +0x0A .. +0x52FD: a 0x52FC-byte buffer memset to 0xFF at init —
  an ENTRY TABLE of 4-byte records (func_80045F88 indexes it
  `(count/2)*4 + 0xA` from the base).
- 0x80016106 .. +0x298: a second buffer memset to 0 at init.

func_80045968 = THE INIT (0x80045968..0x800459D0): E00 = 0, E02 = 0,
E04 = 0, E06 = -1, E08 = 0, the two memsets. NOTE: func_80045968 has
ZERO encoded call sites in the whole g3_jp image (no jal/j word, no
lui-composition) — orphaned within the JP link (open: reached from
another module's link, or only by the restart path's own blob).

Cell roles (byte-facts + INFERRED labels): E04 = the SCREEN-MODE cell
(0..3, the dispatcher's arm selector); E06 = the SLOT/INDEX cell
(init -1, the pass 24/103 "current slot" the getters return); E02 = a
two-state cell driven by func_80045BCC (a0 == -1 -> jal
func_80025944(0) -> v1, else v1 = a0 - 1; E02 = v1 ? 2 : 1 — so
E02 = 1 or 2); E08 = a result cell (written only by func_80045C20
with func_80025C1C(0x11, E06)'s return, read as the second argument
of func_80025AD8(0x11, E06, E08) in arms 1 and 3).

## 3. THE WRITER SET

D_80010E04 (5 write sites, all in the init + dispatcher cluster; the
value is always the mode constant):
- func_80045968 @0x80045980: sh zero (INIT 0).
- func_800459D4 arm 0 @0x80045A2C: sh s0 (= 0) -> epilogue.
- arm 1 @0x80045A4C: sh s0 (= 1), then func_80025AD8(0x11, E06, E08)
  and the D_80144814/16 sweep (eight halfwords at 0x80144814..1A/16..22
  zeroed, stride-4 loop v1 = 0..0xC).
- arm 2 @0x80045A98: sh s0 (= 2), E06 = a1, E02 = 0, then the
  intr_restart_commit continuation: memset(E0A, 0xFF, 0x52FC),
  memset(0x80016106, 0, 0x298) — the buffer WIPE (the restart arm).
- arm 3 @0x80045AF4 (inside intr_start_aux6): sh s0 (= 3), E02 = 0,
  func_80025AD8(0x11, E06, E08), then func_8004595C() and the second
  area's cells (lh 6(v0)/lh 8(v0) read, sh zero 4(v0)/sh zero 2(v0) —
  0x80013202/13204 cleared), func_80025AD8(0x11) again, the D_80144814/16
  sweep, gp+0x7F0 (D_800ABA5C) = 0 and gp+0x7F2 (D_800ABA5E) = 2.
- (out-of-range mode -> func_80045B6C = printf(D_800214FC,
  D_8002152C, 0x71, mode) — the diagnostic.)

D_80010E06 (2 write sites):
- func_80045968 @0x8004598C: sh -1 (INIT).
- func_800459D4 arm 2 @0x80045AA0: sh a1 — the dispatcher's SECOND
  argument; the only runtime writer of the slot cell.

D_80010E02 (4 write sites): init 0; arm 2 = 0; arm 3 = 0 (via the
intr_start_aux6 trampoline word 0xA4200E02 = sh zero, 0xE02(at));
func_80045BF8 @0x80045BFC (= 1 or 2 per func_80045BCC).
D_80010E08 (2 sites): init 0 @0x80045998; func_80045C20
@0x80045C5C (= func_80025C1C's return).

## 4. The dispatcher's caller census (7 encoded jal sites)

- 0x80023654 (func_80022AFC row, the rewind machine — pass 103's
  "func_800459D4(func_80045B9C(), func_80045C10())": re-applies the
  CURRENT mode, with a1 = the current E06).
- 0x8004627C and 0x800462C8 (func_80046220/func_80046298, gated by
  the D_800AC17C bit test): both pass mode 0 (the teardown), then
  jal func_80025590(5, -1) / (3, -1) and (4, D_800ABA68).
- FOUR sites inside the data-embedded stub blob
  (asm/g3_jp/nonmatchings/data/data_80022800.data.s — hand-written
  branchy stubs the decompiler never walked; the xref jal channel
  caught them): 0x800228A0 (mode 0), 0x800228B0 (mode 2, reached
  when func_80025944(5) < 4 — the RESTART with slot = that value),
  0x80022A8C and 0x80022AB8 (a1 = -1). The blob's shape:
  func_80025944(5) -> r; r < 4 ? func_800459D4(2) : func_800459D4(0);
  then func_80025944(3).

## 5. The reader set

- E04: the getters/walkers keyed on the screen mode —
  func_80045B9C (the one-line getter, 8 jal refs), func_80045C20
  (screen == 2: E08 = func_80025C1C(0x11, E06), then the 10-entry
  draw walk func_80046020/func_800461A8 over the table; 1 jal ref,
  called at 0x80022B74), func_80045CF8 (screen == 3: base = a1 ?
  func_8004595C() : 0x80010E00, then the struct field walk; 1 jal
  ref at 0x8003F2A0), func_80045ED4 (screen == 2 AND a1 == E06 AND
  D_800ABFC4 == 0: the D_800AC16C >> 1 >= 0x14BF printf guard then
  the draw pair; 1 jal ref at 0x8003F6B4).
- E06: the getters/args — func_80045C10 (the one-line getter, 7 jal
  refs), arms 1/3 (as func_80025AD8's a1), func_80045C20 (as
  func_80025C1C's arg), func_80045ED4 (the slot match).
- The entry-table walker func_80045F88(count, base): indexes the
  +0xA buffer by count/2, treats a (-1, -1) record as the empty entry
  and falls back to D_80144814 + E06*4 — tying the entry table, the
  slot cell and the sweep area D_80144814 together.

## 6. Consequences

- pass 24's EU claim (writes at 0x800455E8..0x80045600) and this JP
  set agree in shape: the writers are ONE dispatcher family, the mode
  constants 0..3 for E04, the single runtime E06 writer = arm 2's
  a1. Any JP code reading E04 != 0..3 hits the printf diagnostic.
- The screen-mode vocabulary now ties to pass 105: the walk's
  index-cell gate (func_80045B9C() == 1) reads E04 — the walk ran
  only in screen mode 1 (the AC5AC == 2 config screen), matching the
  dispatcher's mode-1 arm being the only one that calls
  func_80025AD8(0x11, E06, E08) before the sweep.
- The rewind's full-sequence reset (pass 103's s0 == 1 arm) calls
  the dispatcher with the CURRENT mode — a mode re-apply, not a
  change; the mode CHANGES come from the stub blob (0/2) and the two
  teardown arms (0).

## 7. Verified vs inferred; opens

VERIFIED: the 9+7 composition census (tool + independent scanner,
including the two trampoline-resident refs); every write site with
its value and address; the init's buffer geometry (0x52FC at +0xA,
0x298 at 0x80016106); the dispatcher's four arms incl. the raw-word
continuations; the 7 jal sites (3 in code rows with their mode
arguments, 4 in the stub blob) and the blob's func_80025944(5)
gate; the getter/walker reader set with their jal counts.

INFERRED (labeled): the cell role names (screen-mode / slot /
two-state / result); the stub blob as the slot-restart path; the
"screen mode" reading of E04's 0..3.

OPENS: func_80045968's zero-reference status in JP (who inits the
work area in the JP link?); the stub blob's full decode
(data_80022800.data.s, the words before/after the four jal sites);
func_80025AD8/func_80025590/func_80025944/func_80025C1C's id
vocabulary (0x11, 5, 3, 4 - the same id family pass 102's gameinfo
accessor uses); the D_80144814/16 sweep area's owner; gp+0x7F0/7F2/7F4
(D_800ABA5C/5E/64) semantics; whether the EU twins at 0x800455E8..600
match this arm map (the pass 24 claim predates the dispatcher decode).
