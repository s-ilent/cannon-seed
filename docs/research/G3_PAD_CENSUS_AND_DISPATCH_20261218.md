# R1 pass 105 — the pad census chain decoded: func_80026D6C is the
# multitap-aware controller census, the walk's "rows" are PAD SLOTS
# (the 0x44-stride record array at D_80165200), the dispatcher
# func_800270E8's full arm map, the rewind chain
# func_80026718 -> func_800276B8 -> func_80026A24, and func_80024580
# = the ABE94 stage binner

Advances pass 103's OPENS list (the walk's callee chain: func_800270E8,
func_80026D6C, func_800279CC/func_80027C28, func_80024580,
func_80026718) and REVISES pass 103's "station sequencer" reading: the
walk's four rows are per-controller slots. All addresses g3_jp; docs
only, zero tree change. gp-relative offsets resolve with gp =
0x800AB26C (locked by the walk's trio block itself: sw s4, 0x0($gp) /
0xC($gp) at 0x80023C4C/0x80023C50 are the gate/AB278 writes).

## 1. func_80026D6C = the multitap-aware controller census (0x80026D6C..0x800270DC)

One logical function of 23 splat units (the head plus cold tails, all
interlinked by branches/fall-throughs; the tail unit func_800270D4
returns t1 in its jr delay slot and carries an alternate exit
func_800270DC returning gp+0x94). Byte-level flow:

1. Port-signature mask (gp+0x94 = D_800AB300, zeroed first): bit 0 set
   iff `(s8)D_800CFE94 == 0 && (s8)D_800CFE95 == -0x80`; bit 1 iff
   `(s8)D_800CFEBC == 0 && (s8)D_800CFEBD == -0x80`. The (0,0x80)
   byte pair = the multitap header signature (INFERRED label: 0x80 is
   the multitap device id; the structure below is byte-verified).
2. Slot-assignment phase (t1 = the returned live-slot mask, zeroed):
   - No header anywhere (mask == 0): slot 0's pointer D_800CFEE4 =
     &D_800CFE94 iff `CFE94[0] == 0 && D_800CFEF4 != 0` (t1 |= 1);
     slot 1's D_800CFEE8 = &D_800CFEBC iff `CFEBC[0] == 0 &&
     D_800CFEF8 != 0` (t1 |= 2) — the plain two-port layout.
   - Header present: base = (mask & 1) ? &CFE94 : &CFEBC (chosen
     once), and slots 0..3 fill from base+2 / base+0xA / base+0x12 /
     base+0x1A (stride 8 = the multitap's four pad units), each gated
     by `unit[0] == 0` and its enable word D_800CFEF4/F8/FC/CFF00 != 0
     (t1 |= 1/2/4/8). All four slot pointers D_800CFEE4/E8/EC/F0 are
     zeroed before this phase.
3. The mapper loop (4 iterations, a0 = D_80165242 + 0x44*i, a2 walks
   the pointer array): unassigned slot -> `D_80165242[i*0x44] = 0`;
   assigned slot -> device id = `(s8)slotptr[i][1]`, mapped to the
   slot's TYPE code: 0x23 -> 4, 0x12 -> 2, 0x41 -> 1, 0x53 -> 8,
   anything else -> 0x100; the halfword is stored AND the word
   D_800CFF14[i] is copied to D_800CFF24[i] (assigned slots only).
   INFERRED id vocabulary: 0x23 = neGcon, 0x12 = mouse, 0x41 = JogCon,
   0x53 = dual-analog (the PSX device-id table); the codes 4/2/1/8 are
   this engine's internal type codes (their consumers are decoded in
   §4 and match: mouse handling under 2, neGcon under 4, analog-range
   handling under 8).
4. gp+0xA8 = D_800AB314 is zeroed unconditionally at the join
   (func_80026F48) BEFORE the mapper loop, and the post-loop check
   `gp+0xA8 == 1` therefore never fires: the jogcon re-arm
   func_8002704C (clone slot 0's +0x26/+0x28/+0x2C/+0x30/+0x34 fields
   into slot 3's record, zero slot 3's +0x04, set slot 3's TYPE = 8,
   refresh slot 3's enable word) is UNREACHABLE dead code inside this
   function. D_800AB314's writer set = a new open.

Call sites (grep, whole module): the dead walk (0x800237A4), the
rewind opener (0x80026770), and TWO LIVE calls at 0x8002FF54 and
0x8002FFC0 (func_8002FF48 / func_8002FFB8, §5) — the census runs every
tick on the live paths, so pass 103's "walk-only" implication for this
area is retired.

## 2. The per-slot record array D_80165200[4] (stride 0x44)

Every 0x44-stride reference in the dispatcher family is a field of ONE
per-slot record array based at D_80165200 (four slots, 0x44 = 68 bytes
each). Fields byte-pinned:

- +0x00/+0x02: the slot's position pair (func_80027C28 writes it).
- +0x04: the mouse-cursor counter 0..2 (clamped both ways by the
  dispatcher's mouse arms; zeroed by the dead jogcon arm for slot 3).
- +0x06: type-1 config cell (func_80027C78's type-1 store).
- +0x08/+0x0E/+0x14: three 3-entry halfword rows (func_80027B04:
  args stored at +8+2*j, +0xE+2*j, +0x14+2*j, j < 3; third value read
  from sp+0x10 = a stack argument).
- +0x1A: mouse-mode cell (read by the dispatcher's mouse arm: nonzero
  switches the mouse button masks 0xA/5 to 0xC/3; writer
  func_80027DC4).
- +0x1C: scale cell (func_80027B8C multiplies the halved x/y by it).
- +0x1E: neGcon config cell (func_80027C78's type-4 store).
- +0x20/+0x22/+0x24: cells (setters func_80027E80/func_80027E04;
  getter func_80027E3C reads +0x24).
- +0x26/+0x28/+0x2C/+0x30/+0x34: five cells (read by the dead jogcon
  arm; +0x26 is also func_80027C78's type-8 store target via
  D_80165226).
- +0x38: analog-mode cell (read by the dispatcher's dual-analog arm;
  writer func_80027D84).
- +0x42: THE TYPE CODE (the mapper's store; read everywhere).

The whole setter/getter family sits in func_80027B04.s: func_80027B04
(3-row store), func_80027B8C (halve + scale, results to D_800ABAFC /
D_800ABB04), func_80027C28 (position pair), func_80027C78 (type-routed
config store: type 4 -> +0x1E, type 1 -> +0x06, type 8 -> +0x26; other
types store nothing; slot >= 4 returns -1), func_80027D84 (+0x38),
func_80027DC4 (+0x1A), func_80027E04 (+0x22), func_80027E3C (getter
+0x24), func_80027E80 (+0x20). All bounds-check the slot < 4.

func_80027EC0/func_80027FB0 = the analog-range calibration pair over
D_800ABB0C/14/1C/24/2C/34/3C/44 gated by the phase cell D_800ABB4C
(0/1/2: first sample, second sample, compute min/max/steps with /4
divisions). Bodies byte-read; role INFERRED from the math shape.

## 3. The button pipeline: func_80029840 + func_8002945C

- func_80029840(slot) = the per-slot BUTTON-WORD collector: reads the
  slot pointer D_800CFEE4[slot] and the TYPE, dispatches per type
  (2 -> func_800293FC, 4 -> func_800292E8, 1 -> func_80029200, else
  func_800293C4) and returns the normalized button word. The
  dispatcher stores it: `D_800CFF14[slot] = func_80029840(slot)`.
  (pass 103's note mis-attributed this store to the type — the type
  went to D_800CFF04[slot] in the dispatcher head; CFF14 gets the
  collector's return.)
- D_800CFF14[slot] = CURRENT button word; D_800CFF24[slot] = the
  PREVIOUS tick's copy (made by the census's mapper loop, assigned
  slots only). func_8002945C(mask, kind, slot) = the button test:
  returns 0 if the slot's type is 0; kind 0 = held test
  (`mask & cur`); kind 1 = NEW-PRESS test (`mask & prev` -> 0, else
  `mask & cur`); kinds 2/3 = func_80029520/func_8002955C (repeat
  variants, read but not fully decoded this pass). The engine's button
  bits are active-high libpad bits: 0x10 triangle, 0x20 circle,
  0x40 cross, 0x80 square, 0x100 select, 0x800 start (INFERRED from
  the mask values' use; the test structure is byte-verified).

## 4. func_800270E8 = the walk's dispatcher, full arm map (0x800270E8..0x800276B8)

Signature `(pair_x, pair_y, slot, mode)` (a0/a1 = the sp+0x10/sp+0x12
halfword pair pointers, a2 = slot, a3 = mode). Returns -1 for an empty
slot; otherwise a BITMASK. Flow:

1. head: type = `D_80165242[slot*0x44]`; `D_800CFF04[slot] = type`;
   type == 0 -> return -1.
2. `func_80029840(slot)` -> `D_800CFF14[slot] = ret`.
3. mode == 1 (the AC5AC==2 config variant, the walk's s5 == 1):
   s0 = 4 if (type == 2 ? circle 0x20 : start 0x800) NEWLY pressed;
   then +0x10 if (type == 8 && +0x38 == 1 ? mask 8 : cross 0x40)
   newly pressed; return early (func_80027270/func_80027688).
4. mode != 1 (modes 0 and 2 are identical inside — the mode value only
   matters as == 1 or not):
   - type == 2 (mouse): masks 0xA/0xC (or 5/3 via +0x1A) nudge the
     +0x04 cursor counter up (cap 2) and down (floor 0); buttons
     0xC/0xA increment, 3/5 decrement.
   - type == 4 (neGcon): masks 0xA or 5 newly pressed TOGGLE
     `D_800AB30C[slot]` (0 <-> 1).
   - all types: the position pair is filled by the per-device reader —
     type 2 -> func_80029028(pair), type 4 -> func_800289D8(pair),
     type 1 -> func_800286A4(pair), else func_80028D3C(pair); the
     result (the same mask) lands in s0. The four readers are
     identity-pinned by dispatch, bodies undecoded this pass.
   - button bits (SKIPPED WHOLESALE when D_800ABADC != 0 — the trio's
     mirror cell gates the input sampling):
     bit 0x2: any face button HELD — mask 0xF0 (triangle+circle+cross+
     square), except slot 2 uses 0xB0 (same minus cross) and cross
     instead sets 0x10; mouse slots additionally CLEAR 0x2 when the
     pair equals |D_800ABAEC|/|D_800ABAF4| exactly (the andi s0, 0xFD
     arms).
     bit 0x4: (mouse, ABADC != 0) cross 0x40 newly pressed; (mouse,
     ABADC == 0) reached via the pair-match path; (mode 1) start —
     see step 3.
     bit 0x8: the kind-1 test of the leftover a0 (0x100 = select on
     the mouse fall-through arm).
     bit 0x10: cross 0x40 (0x40 mask, kind 1 in mode 1, kind 0/1 in
     the tail arms).
5. return s0 (func_8002768C = the shared epilogue).

## 5. The two LIVE mode-2 loops (the dispatcher's real callers)

- func_8002FF48: census (func_80026D6C), then loop slots 0..3 calling
  func_800270E8(sp+0x10, sp+0x12, slot, mode = 2); return 1 early if
  any slot's result has `(ret & 0xFE) != 0` (any event bit except bit
  0), else after four slots return 0. Called from func_8002FDB8 at
  0x8002FE44 — the Gs RENDER LOOP (GsGetActiveBuff/GsClearOt/
  VSync(4)/GsSwapDispBuff/GsDrawOt) whose exit path calls
  func_8002AD24 (the trio's phase-B executor): this is the
  MOVIE-PLAYBACK INPUT POLL — bail out of playback when any controller
  does anything.
- func_8002FFB8 + its chain (func_8002FFD0..): census, then a per-slot
  mode-2 dispatcher walk with a richer result switch (-1 / 4 / ...,
  0x8002FFE0 onwards). Caller of func_8002FFB8 not yet identified
  (open).
So the dispatcher's caller census: the dead walk (modes 0/1 via s5),
func_8002FF48 (mode 2, live), func_8002FFB8's chain (mode 2, live).

## 6. The rewind chain: func_80026718 -> func_800276B8 -> func_80026A24

- func_80026718 (called at 0x80023510, the rewind machine) = the
  rewind's pad-config RE-INIT. Two modes by gp+0x88 = D_800AB2F4:
  zero -> D_800CFE28 = 0 and the four slot result words
  (D_800CFE34/40/4C/58, stride 0xC) zeroed; nonzero -> census into
  D_800CFE28, D_800CFE24[0] = 0, D_800CFE90 = 0. Then the slot loop
  (bit seed s3): dead slot -> type only; live slot ->
  func_800276B8(slot, 1, 2) into the slot's result word, OR'd into
  the accumulators D_800CFE90 (always) and D_800CFE24[0] (when the
  result != -1 and the slot's +0xC word == 0). Post-loop pair checks
  on the accumulator: (bits 1|2 both) / (0xC both) / (0x30 nonzero) /
  (bit 0) fire func_80026A24(s2, mask) with masks 3, 0xC, 0xF, 0x30;
  then gp+0x8C = D_800AB2F8 |= acc; cue func_80029FC0(0x37) when
  (acc & 0x10) && gp+0x90 == 1, cue 0x35 when (acc & 0x20) &&
  gp+0x90 == 1 (gp+0x90 = D_800AB2FC, set to 1 by the one-line
  func_80026708); snapshot acc -> D_800CFE5C; finally each slot's
  {+8, +0xC, +0x10} words shadow-copied to {+0x3C, +0x40, +0x44}
  (the previous-frame snapshot array at D_800CFE60).
- func_800276B8 (0x800276B8..) = the rewind-mode sibling of the
  dispatcher (args (slot, mode, kind=2); kind == 0 early-returns
  gp+0x868 = D_800ABAD4). Same record/type vocabulary; body shares
  the dispatcher's arms (read at head level; the shared-unit mapping
  is an open).
- func_80026A24(base, mask) = the PAIR-READY CONSUMER: clears the
  mask from the accumulator D_800CFE24[0] AND from every slot's
  result word (nor/negate mask, four-slot loop). So the rewind's
  per-slot events are one-shot: consumed by pair, cue, and snapshot.
- func_800279CC(slot) = the one-line TYPE getter
  `lh D_80165242[slot*0x44]` (the walk's gate-0 arm stores it into
  D_801474E4[slot] — the "cancel" cells carry the slot's type). The
  code after its jr (0x800279F8) is the next function: a four-word
  seed that copies the slots' TYPE cells D_80165242/86/CA/0E(+0x110)
  into the enable words D_800CFEF4/F8/FC/CFF00.
- The walk's pair consume func_80027C28(x, y, slot) = the position
  store into the record (+0x00/+0x02), bounds-checked. The walk's
  gate-1 arm feeds it (-D_8016B004[slot], D_8016AFF4[slot]).

## 7. func_80024580 = the ABE94 stage binner (0x80024580..0x80024698)

The pass 99/101 fresh open closes. Called per tick from func_80023268
(0x80023268, the driver chain). Three gates: `D_800ABA8C != -1`,
`lh D_800ABFAC == 0x20`, `gp+0x4C == 0` (D_800AB2B8). Active path:
D_800AC43C = 0 always; the value D_800ABA8C is binned into the
sequence-stage cell D_800ABE94:
  [0,0x90C) -> 0; [0x90C,0xCBA) -> 1; [0xCBA,0xE02) -> 2;
  [0xE02,0x106E) -> 3; [0x106E,0x152C) -> 4; [0x152C,0x2044) -> 5;
  [0x2044,0x2508) -> 6; [0x2508,0x2CF0) -> 7; [0x2CF0,0x2FEE) -> 8;
  [0x2FEE,0x3546) -> 9; [0x3546,0x4248) -> UNCHANGED (no store);
  [0x4248, inf) -> 0xA.
Then func_8002B0CC(value/2) (the standard signed /2 idiom; the same
helper appears in the render loop at 0x8002FDA0), gp+0x4C = 1, and
D_800ABA8C = -1 (the one-shot latch). The producer at 0x8002451C
stores D_800ABA8C before jal func_80025944(0xE) whose halfword result
lands in D_800AC0B4/AC2BC/AC584 (or zeroes them). The bins [0x90C =
2316 .. 0x4248 = 16968] look like frame/step counts of the attract
sequence (INFERRED); ABE94 is the cell pass 103's rewind gloss reads
as the sequence stage (ABE94 = 0 resets, the ∈ {9,10,0xB} test, and
now this binner's 0..0xA).

## 8. Consequences

- The walk's four rows = per-controller slots: the mask = the
  live-slot bitmask (func_80026D6C's t1), -1 = empty slot, the row
  records at D_801474FC (stride 0x8C) are per-slot configuration
  states, D_801474E4 carries the slot's TYPE, and CD5E4/CD5F4/CD604
  are per-slot marks (CD604 = the dispatcher's full bitmask at row
  exit). pass 103's "station sequencer" role for the rows is REVISED
  to per-controller slot state; the AC17C bit filter and the
  D_80010E04/06 index-cell gate keep their byte-level readings.
- The dispatcher's bitmask semantics: bit 0x2 = face buttons held,
  0x4 = start/confirm (mode 1) or the mouse-specific arms, 0x8 =
  select-family new press, 0x10 = cross. The walk's arms consume:
  s3&2 -> the CD5E4/CD5F4 marks; s3&4 -> the TRIO BLOCK (phase A/B
  trigger on START); CD604 gets the whole mask.
- The pad subsystem is LIVE independently of the dead walk: the
  census + collector + dispatcher + rewind chain all run (render-loop
  poll and rewind re-init), so the 0x44-record array, the CFF14/24
  button pipeline and the CFEE4/CFEF4 slot estate are live state.
- D_800ABADC (the trio mirror) gates the dispatcher's button-bit
  section wholesale — a new consumer for the mirror cell.

## 9. Verified vs inferred; opens

VERIFIED (instruction-level, true baselines 8/8 MATCH): every arm and
branch target cited above with its address; the census's signature
checks, slot-pointer fills, enable-word gates and id->type map; the
mapper loop's stores and the CFF14->CFF24 copy; the collector
dispatch and the CFF14 write by the dispatcher; func_8002945C's
kind-0/kind-1 semantics; the dispatcher's full arm map including the
ABADC gate and the slot-2 0xB0 asymmetry; the record field map with
every setter/getter; the rewind chain's accumulators, pair consumes,
cues 0x35/0x37 and shadow copy; func_80024580's gates, bins, tail and
latch; the four func_80026D6C call sites and the func_8002FF48
render-loop context; gp = 0x800AB26C via the trio block's own stores.

INFERRED (labeled): the multitap/device-id vocabulary (0x23 neGcon,
0x12 mouse, 0x41 JogCon, 0x53 dual-analog; (0,0x80) = multitap
header); the button-bit names (libpad active-high); the binner's
frame-count reading; the render loop's movie-playback role (from the
Gs calls and the func_8002AD24 bail).

OPENS (new/labeled): D_800AB314's writer set (the dead jogcon arm's
gate cell); func_8002FFB8's caller and its result-switch arms
(0x8002FFE0..0x80030018+); func_80029520/func_8002955C (the repeat
kinds); the four position readers func_80029028/289D8/286A4/28D3C
bodies; func_800276B8's full body vs the dispatcher's shared units;
the calibration pair's caller and the D_800ABB0C..44 cell semantics;
D_800ABFAC's writer set (the binner's 0x20 gate); the producer chain
of D_800ABA8C upstream of 0x8002451C; func_80029840's four collectors
(func_800293FC/292E8/29200/293C4) bodies; whether func_8002704C's
clone arm has any live path in another module (g3_eu etc.).
