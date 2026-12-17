# R1 pass 103 — the launcher walk func_8002370C decoded end to end and
# found DEAD in g3_jp; the trio {AB26C,AB278,AB27C} four-phase cycle
# completed with the per-tick driver chain; pass 99 §8's writer-#4
# addresses retired as a misread

Advances pass 87 open (c) (the D_801474FC record area's consumers) and
closes pass 99 §8's open walk decode. All addresses g3_jp; docs only,
zero tree change.

## 1. The record estate the walk owns (the below-image map)

- Per-station ROWS: `D_801474FC`, FOUR rows stride 0x8C (0x801474FC /
  0x80147588 / 0x80147614 / 0x801476A0) — pass 87's record area. The
  walk's only direct row writes: +0x44/+0x46 zeroed (func_80023A84).
- Per-row STATE cells: `D_8014772C` + s0 (four halfwords immediately
  after the rows — 0x8014772C − 0x801474FC = 0x230 = 4 × 0x8C).
- Per-row CANCEL cells: `D_801474E4` + s0 (four halfwords 0x18 before
  the row base), set −1 by the skip arm.
- Per-row marks: `D_800CD5E4`/`D_800CD5F4` (+s0, written 1 in the
  s3&2 arm; `D_800CD604`+s0 receives the row's type s3 at row exit).
- Per-row position pair: `D_8016AFF4`/`D_8016B004` (+s0), ping-ponged
  through the sp+0x10/sp+0x12 stack pair by the two callees.
- Per-row gates: `D_800ABF6C`+s0 and the image-resident array
  `D_80071790`+s0 (cooldowns; the 0x1E = 30 refill).
- Walk outputs: the reset sweep copies CD5E4/CD5F4 →
  `D_8016AFB0`/`D_80165E4C` (or zeroes them when `D_800ABAAC` is set)
  and clears the marks + ABAAC.
- The trio (gp-relative): gate `D_800AB26C` ($gp+0), `D_800AB278`
  (+0xC), `D_800AB27C` (+0x10), the AB274 countdown ($gp+8), the
  AB276 countdown ($gp+0xA), the AB2B6 flag ($gp+0x4A).

## 2. The walk's control flow (entry unlabeled at 0x8002370C)

The carved row asm/g3_jp/nonmatchings/func_80022AFC.s carries the walk
physically after func_800236F8's epilogue with no glabel: entry
0x8002370C (`lui v0, hi(D_800ABE4C)`), prologue 0x80023714 (sp −0x70;
ra/fp/s7..s0 saved), epilogue func_80023D48.

1. PACER: `lh v0, D_800ABE4C`; nonzero → decrement and exit (the walk
   runs one tick in 0x3C=60 — see §5 for who arms it).
2. `func_8002375C`: gate == 1 → `get_game_info(8)` (PAUSE_DISP);
   PAUSE_DISP == gate → exit.
3. `func_8002377C` (mode gate): AC5AC == 2 → s5 = 1; AC5AC == 5 →
   s5 = the gate value; else s5 = 0 and `AB276 = 0x32` (50).
4. Loop init `func_800237A4`: s2 = 0 (row index); the mask
   `func_80026D6C()` → sp+0x18; s6 = D_801474FC; s7 = 1 (bit seed);
   s5 = s0; s4 = 1; s0 = 0 (byte offset, steps of 2); s1 = fp =
   D_8014772C.
5. Loop head `func_800237D4`: (AC17C >> s2) & 1 set → body; clear →
   body only if s5 != 0, else advance. (In the AC5AC==2 mode the bit
   filter is bypassed.)
6. Body `func_800237F8`: requires `func_80045B9C()` == 1 (= lh
   D_80010E04, index cell 1) and `func_80045C10()` == s2 (= lh
   D_80010E06, the CURRENT row index) — the walk only processes the
   currently-selected row. AC5AC == 2 && s5 != 1 → straight to the
   dispatcher; else the STATE machine on ($s1) (values 0/3/6): state 0
   with D_80071790+s0 == 0 and AC404 == 0 → cue `func_80029FC0(0xA)`,
   state = 3; state 3 with ABF6C+s0 == 0 → cue 0x34, AC404 = 1,
   state += 3 (capped: ≥ 7 → 6).
7. Skip arm `func_80023884`: (sp+0x18 mask & s7) nonzero → the
   dispatcher anyway; else state = 0, `D_801474E4+s0 = −1`, advance.
8. Dispatcher `func_800238C4`: `s3 = func_800270E8(sp-pair, s2, s5)`
   (the row's TYPE); s3 == −1 → advance; s5 != 1 → the gate-0 arm
   (`func_80023AD4`, below); AC5AC == 5 && s3 != 4 → the AB276
   countdown decrement (the state-5 WAIT, `func_80023910`); AC5AC == 5
   && s3 == 4 && AB276 != 0 → the same WAIT.
9. The CANCEL type (s3 == 0x10, `func_800239F4`): requires AC02C ≥ 0
   and AC404 == 0 and the row's AC17C bit set; **clears the row's
   AC17C bit** (`AC17C &= ~(1 << s2)`), decrements `AC164`; when
   ABF6C+s0 != 0 additionally zeroes row+0x44/+0x46 and the state
   cell, cues 0x35 and sets `D_80071790+s0 = 0x1E`; when AC164 hits 0
   the whole walk aborts (`AC4F4 = 1`, cue 0x35, `func_80023D24`).
10. Gate-0 arm `func_80023AD4` (s5 != 1): lhu sp+0x12 →
    `D_8016AFF4+s0`, −lhu sp+0x10 → `D_8016B004+s0`, then
    `func_800279CC(s2)` whose return → `D_801474E4+s0` (the cancel
    cell also carries the callee's result).
11. Gate-1 arm `func_80023B30`: −lhu D_8016B004+s0 → sp+0x10, lhu
    D_8016AFF4+s0 → sp+0x12, `func_80027C28(a0, a1)` (the pair
    consumer).
12. Post-row `func_80023B74`: s3&2 set → CD5E4+s0 = 1 and, if
    CD604+s0 has bit 1, CD5F4+s0 = 1.
13. THE TRIO BLOCK `func_80023BB8` (per-row, gated by s3&4): the five
    conditions (func_800233E8() == 0 — i.e. NOT (AC5AC == 4 &&
    ABE94 ∈ {9,10,0xB}); s5 == 0; AB274 == 0; the row's AC17C bit set;
    AC59C == 0), then: (0,0,0) → gate = 1, AB278 = 1; (1,0,0) →
    gate = 0, AB27C = 1; else unchanged; then
    `func_80028394(gate)` = the one-line mirror `D_800ABADC = gate`.
14. Row exit `func_80023CA0`: `CD604+s0 = s3`; advance `func_80023CB0`
    (s0 += 2) / tail `func_80023CB4` (s1 += 2, s2 += 1, s6 += 0x8C,
    s7 <<= 1; s2 < 4 → loop). After four rows: gate == 1 →
    `D_800ABAAC = 1`; AB2B6 → `D_800AC324++` and AB2B6 = 0; exit.

## 3. The trio's four-phase cycle — now complete

The walk's arms (§2.13) are phases A and C; the per-tick driver
func_8002343C (called every tick from func_80023268, itself the
func_80022FE4 → func_800231B0 → … continuation, after VSync(4|0), the
AC59C decrement and the AC53A/AC534/AC536/AC538 arm that can set
gate = AC534 and clear AC53A) carries phases B and D:

- A: (0,0,0) → (1,1,0) [walk row arm] + `D_800ABADC = 1`.
- B: (1,1,0) → (1,0,0) [driver, on the AB274 countdown expiring]:
  `func_8002AD24()`, gate = 1, AB278 = 0, `func_8002F1D8()`.
- C: (1,0,0) → (0,0,1) [walk row arm] + mirror 0.
- D: (0,0,1) → (0,0,0) [driver]: `func_8002ACD4(D_800ABAA4)`, gate = 0,
  AB27C = 0, `func_8002F1E8()`.
- The driver's third arm (gate == 1 && PAUSE_DISP == 1 &&
  func_800233E8() == −1, i.e. AC5AC == 4 && ABE94 ∈ {9,10,0xB} — the
  exact complement of the walk's blocker): the SEQUENCE REWIND —
  `func_80026718()`, the `func_8002F1C0/func_8002F1CC(n)` handle walk
  with `func_80029FC0(0x36)` cues, then sub-arm s0==1 →
  `func_800448E0()` + **ABE94 = 0 + ABFEC = 0x304 + AC43C = 0 +
  AC5AC = 3** + `func_800459D4(func_80045B9C(), func_80045C10())`;
  every sub-arm ends gate = 0, `func_8002F1E8()`, `D_800ABADC = 0`,
  **AB274 = 5**.

The AB274 countdown (set 5 by the rewind arms, decremented per tick by
the driver head) paces phase B; the walk's (0,0,0) arm needs it back
at 0. func_80023460's AB278==1 arm and func_80023490's AB27C==1 arm
are the driver's B/D executors; func_800234D4..func_800235E0 the
rewind machine.

## 4. THE DEAD-CODE FINDING — the walk is unreferenced in g3_jp

Exhaustive reference scan of the whole g3_jp image for the entry
0x8002370C: **zero** jal words, zero j words, zero branch targets
(all I-type branch opcodes decoded), zero raw 0x8002370C words (no
function-pointer table entry), zero lui/addiu assemblies (hi 0x8002 /
lo −0x48F4). Every inbound edge to every walk label (loop head, inits,
body, tail) is INTERNAL. The walk is physically dead object code in
g3_jp.

Corroboration: the init signature (lui s6,0x8014 + addiu s6,0x74FC)
exists ONLY in g3_jp — g3_eu does not carry the walk at all (the EU
link dropped it), nor do slps/sces/mainmenu/g3org. The slps_00270
symbols file's `func_8002370C (branch target)` is a FALSE friend: the
boot module's 0x8002370C is a DIFFERENT function (a sprite-loader loop
prologue −0x40 with the s0<s2 × 0x80066E34+s0·0x100 pattern) reached
by its own blez — same VA, unrelated code.

Consequences banked: in g3_jp the trio's A and C SETTER arms are dead,
so the LIVE trio traffic is only func_800231F8's gate = AC534 arm and
the driver's B/D/rewind arms (which can only consume states someone
else set). `D_800ABE4C` (the walk pacer) has exactly four image refs:
the dead walk's read+decrement and TWO live writers at 0x800448A8 and
0x80044A48 (both `ori v0, 0x3C; sh` — arming 60, inside the results
module's stride-0x8C reset arms) — a vestigial producer→dead-consumer
chain. `D_801474E4`'s writer set is likewise walk-only; the live
consumer of the AREA is pass 87's results-module walk plus the rewind
machine's row getters (the D_80010E04/06 index cells).

## 5. Errata

- Pass 99 §8's writer #4 addresses (0x8002344C/0x80023450 and
  0x8002348C/0x80023490) are RETIRED: those words are `sw s0, 0x18($sp)`
  and a nop (stack saves in func_8002343C's prologue region), not gate
  writes. The real trio-cycle sites are 0x80023C4C/0x80023C50 (the A
  arm) and 0x80023C8C/0x80023C90 (the C arm) inside the walk, plus the
  driver's B/D sites (0x80023478/0x8002347C and 0x800234B0/0x800234B4)
  and the rewind arms' gate=0 stores. Pass 99's "(s4, s4, 0)" gloss
  stands byte-wise (s4 = 1) but the arm is PER-ROW and five-condition
  gated, not an unconditional per-tick cycle.
- func_80028394 = the one-line setter `D_800ABADC = a0` (its label sits
  on the setter; the code after 0x800283A4 is the next function) — the
  trio's every transition is mirrored into D_800ABADC.
- func_80045B9C / func_80045C10 = the D_80010E04 / D_80010E06 index
  cells' getters (pass 24's index-cell family), the walk's row-select
  precondition.

## 6. Verified vs inferred; opens

VERIFIED (instruction-level, true baseline + the carved row): the walk
entry/prologue/epilogue and all fourteen control blocks; the loop
registers' roles (s0 halfword offset, s1 state pointer, s2 row index,
s6 row pointer stride 0x8C, s7 bit seed, s5 mode, s4 = 1); the state
machine's arms and cues; the cancel type's AC17C bit-clear and the
AC164 countdown; the trio's A/C arms byte-for-byte; the driver chain
(func_8002343C..func_800236F8) with the B/D arms, the AB274 pacing and
the rewind machine's register writes; the four-phase cycle's closure;
the zero-reference scan (all five reference channels); the
init-signature absence in the other seven modules; the slps
false-friend identification; func_80045B9C/func_80045C10's
index-cell reads; func_80028394's one-line body.

INFERRED (labeled): the "station sequencer" role of the rows (the
per-station structure, the AC17C station-bitmask from pass 88, the
selection index cells and the 0..4 station-code family make it the
natural reading); the D phase's func_8002ACD4(D_800ABAA4) as the
movie-object release (the pass-99 movie-lifecycle family's shape);
the rewind machine as the attract-loop reset (the ABFEC = 0x304
step-chunk marker and AC5AC = 3 match pass 96/90's banked state
vocabulary).

OPENS (new/labeled): func_800270E8 (the type getter) and
func_800279CC/func_80027C28 (the pair compute/consume callees) — the
walk's semantics ride on them and they are undecoded; func_80024580
(the per-tick call between the AC53A arm and the trio driver — pass
99/101's fresh open, still open); func_80026D6C (the mask source) and
func_80026718 (the rewind's opener); the D_80010E04/06 index cells'
writer set (EU writes them at 0x800455E8..0x80045600 per pass 24; the
JP writers are unenumerated); whether the dead walk's source ran in a
JP-only build path (the EU link's total absence suggests a
region-gated call site the JP optimizer folded); the trio's live-side
writer census across the module set (who else sets AB278/AB27C — the
pass-99 writer list needs the same five-channel scan this pass used).
