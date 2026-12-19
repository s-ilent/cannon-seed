# R1 pass 119 — the four per-device position readers decoded arm-level: the
# button-step mover pair (standard/neGcon), the proportional analog mapper
# (type 8), the delta mouse mover; the support-cell estate (bounds, ranges,
# step tables, collector-written axis cells); the dispatcher's bit-0 return
# and its consumers; pass 111 errata

Advances pass 111 §3's OPENS ("the four readers' arm-level mask maps").
All addresses g3_jp unless stated; the twin legs cover g3_eu, g3org_jp and
g3org_eu. Docs only, zero tree change. Method: absolute-target
disassembly over the TRUE baselines (8/8 MATCH at window open), a
numpy five-channel cell census (raw word, jal/j, gp-relative, lui+lo
pairs in both encodings), and a token-normalized cross-module diff
(pass 116's normalizer).

## 1. Dispatch identity, signature and the return channel (pass 111 refined)

Each reader is reached from exactly ONE jal site, all four inside the
dispatcher func_800270E8's mode != 1 flow: mouse 0x80027444 ->
func_80029028, neGcon 0x80027460 -> func_800289D8, dual-analog
0x80027478 -> func_800286A4, else 0x80027488 -> func_80028D3C. The type
codes come from the mapper's store: type 2 = mouse (device 0x12), 4 =
neGcon (0x23), 8 = dual-analog (0x53); EVERY OTHER type — including
type 1 (jogcon 0x41) and the mapper's 0x100 unknown — falls to
func_80028D3C. ERRATUM to pass 111 §3: func_800286A4 is the TYPE-8
reader, not "(type 1)".

Signature (all four, verified at the call sites): a0 = the pair-x
pointer, a1 = the pair-y pointer (the dispatcher's own sp+0x10/sp+0x12
staging), a2 = slot (sext'd). Record addressing = D_80165200 +
slot*0x44 (EU D_801652CC, org_jp D_80172EA4, org_eu D_80172EB4). The
mode-1 arm returns early (pass 105 §4 step 3) and never reaches the
reader block.

Return channel: at every reader join the dispatcher REPLACES its
result register (`addu s0,v0,zero` at 0x80027450/6c/84/90) — the
reader's return is the seed of the dispatcher's result, and the
button-bit section (skipped wholesale when D_800ABADC != 0) ORs the
event bits on top. The reader flags:

- func_80028D3C (standard) and func_800289D8 (neGcon) return a
  CLAMP FLAG: 1 iff any axis hit its bound this call.
- func_800286A4 (type 8) and func_80029028 (mouse) return a CHANGED
  FLAG: 1 iff the output position pair differs from the record's
  stored pair.

Consumers: both live loops ignore the flag alone — func_8002FF48
bails on `(ret & 0xFE) != 0`, func_8002FFB8's switch tests exact -1/4/8
then `(ret & 0xFE)` (0x8002ffe4..0x80030010), so a position-only event
(ret = 1) just advances the slot. The walk's arms test exact values
(4 = the gp+0xA countdown decrement arm at 0x80023908, 0x10 = the
0x80023930 arm, ...); no arm in the banked map decodes a bare bit 0.

## 2. func_80028D3C — the standard (else) reader: a four-button step mover

Prologue saves a0->s6, a1->s7 (0x80028d64/68), s3 = 0 (the flag), s4 =
slot. Loads: s1 = lhu rec+0x00 (x), s2 = lhu rec+0x02 (y), v1 = lh
rec+0x06 (the swap cell), and per held-button arm the cursor `lh
rec+0x04` indexes the record's own step tables. Every arm calls
func_8002945C(mask, kind 0 = held, slot) first (kind-0 semantics per
pass 105 §3) and is skipped entirely when the button is not held:

- arm 1 (0x80028dc0): mask = (+0x06 == 1 ? 0x1000 TRIANGLE : 0x4000
  CROSS). x -= lhu[rec+0x08 + cursor*2]; if the result < -lh
  D_800ABAEC: flag = 1, x = -D_800ABAEC (0x80028e28-e4c).
- arm 2 (0x80028e50): mask = the OTHER one of the pair. x += the same
  row's entry; if x > D_800ABAEC: flag = 1, x = D_800ABAEC
  (0x80028ea8-ec8).
- arm 4 (0x80028ecc): mask = 0x8000 SQUARE. y -= lhu[rec+0x0E +
  cursor*2]; if y < -lh D_800ABAF4: flag = 1, y = -D_800ABAF4
  (0x80028f24-f48).
- arm 3 (0x80028f4c): mask = 0x2000 CIRCLE. y += lhu[rec+0x0E +
  cursor*2]; if y > D_800ABAF4: flag = 1, y = D_800ABAF4
  (0x80028fa4-fc4).

Tail (0x80028fc8-0x80028f24): the recomputed x/y are written back to
rec+0x00/rec+0x02 AND to *a0/*a1 unconditionally (the pair is always
published; the flag only says whether a bound was hit). The step rows
(+0x08/+0x0E, 3 halfwords each, third row at +0x14) are the
func_80027B04 stores; the cursor cell +0x04 is the rewind re-init's
row-1 default (0x80026bf0: `ori v0,1` -> sh rec+0x04) — the SAME cell
the dispatcher's mouse arms clamp 0..2 (0x800272ec-798), i.e. one
shared index with dual use.

## 3. func_800286A4 — the type-8 (dual-analog) reader: proportional absolute mapper

Reads t7 = lhu rec+0x00 (old x, changed-flag only), t8 = lhu rec+0x02
(old y), a3 = lhu rec+0x26 (the x multiplier), mode = lh rec+0x38.

Mode split (0x800286fc: `bne mode,zero` to 0x80028770):

- mode == 0 (pair A): t1 = LO(mult(a3, lh D_800ABDA6 - 127)) — the x
  delta scaled by +0x26; t3 = lhu D_800ABDA4 - 127 — the raw y delta;
  range cells t5/t4 = lhu rec+0x28/rec+0x2C, t2/t0 = lhu
  rec+0x30/rec+0x34.
- mode != 0 (pair B): the D_800ABDA8/DAAa axis pair and the rec+0x2A/
  +0x2E/+0x32/+0x36 range quartet, same roles.

The +0x26 multiplier is applied mod 2^16 (u16 x s16 product, then
sext16 of the low half): 0x1 = delta, 0x2 = 2*delta, 0xFFFF = -delta
(the invert flag). When sext(+0x26) == -1 the range quartet is also
MIRRORED with negation (0x800287e8-800: t2 := -old +0x34, t0 := -old
+0x30), matching the stick inversion.

Clamp + proportional map, per axis (x chain: t1 vs rec+0x30/+0x34,
bound lh D_800ABAEC, output t0; y chain: t3 vs rec+0x28/+0x2C, bound
lh D_800ABAF4, output a3):

1. t1 clamped into [rec+0x30, rec+0x34] (0x80028818-3c: lower then
   upper);
2. denominator a3 = rec+0x34 if t1 >= 0 else -(rec+0x30) (bgez at
   0x8002887c — the range on the delta's own side; the stored negative
   side makes -(rec+0x30) positive);
3. output = (t1 * bound) / a3 (div with the break-7/break-6
   divide-by-zero guards; t1 == 0 -> output 0, 0x80028898/f0).

So the output is ABSOLUTE — stick centered = position 0, full
deflection = the bound — NOT additive; the record's old pair is read
only for the changed flag (0x80028970-9c: `bne old_x,new_x` /
`beq old_y,new_y` -> t6 = 1). Tail: sh outputs to rec+0x00/+0x02 and
*a0/*a1 (0x800289a0-d0), return t6.

The per-record ranges are seeded +-100 (0x64 / -100) for BOTH pairs by
the rewind re-init func_80026718 via the jtbl_800207E8 store machine
func_80028144(field, slot, value) — arms 0..7 = rec+0x34/+0x28/+0x30/
+0x2C/+0x36/+0x2A/+0x32/+0x2E (0x80028184-2dc; a0 slot < 4, field < 8
guards). The WALK re-applies them per slot from the player records
(see §6).

The record's shadow quartet rec+0x3A/+0x3C/+0x3E/+0x40 (NEW field-map
entries beyond pass 105's +0x38 stop): the analog collector mirrors
the four pad-buffer axis bytes there every tick. func_800280A4(out_x*,
out_y*, slot) = the deflection getter: mode == 0 -> *a0 = lhu
rec+0x3C - 127, *a1 = lhu rec+0x3A - 127; mode != 0 -> rec+0x40 /
rec+0x3E (0x800280b4-140) — the same pair selection and axis-center
idiom as the reader, reading the shadow instead of the globals.

## 4. func_800289D8 — the neGcon reader: step mover with twist-distance pacing

Prologue a0->s7, a1->fp, s5 = 0 (flag). s0/s1 = lhu rec+0x00/+0x02;
s6 = lhu D_800ABB2C; v0 = lh D_800AB30C[slot].

Step pacing (0x80028a5c-b34), gated `v0 != 0 -> skip to the arms`:

- when D_800AB30C[slot] == 0 the per-slot step cache is RECOMPUTED:
  v1 = |lh D_800ABDCC - lh rec+0x22| (twist minus center); a0 = the
  profile denominator from lh rec+0x20 — 15 -> 2, 30 -> 4, anything
  else -> 6 (the 0x1e/0x0f lookups at 0x80028a98-ab8); a1 = v1 / a0
  with a minimum of 8 (0x80028b10-b1c); stored to D_800AB304[slot*2].
- when the toggle is nonzero the cached step is reused.

The dispatcher's neGcon arms toggle D_800AB30C[slot] 0 <-> 1 on the
0xA/5 new-press masks (pass 105 §4; the toggle site 0x800273e4) — the
reader's gate IS the dispatcher's toggle cells: ERRATUM to pass 111
§3's "two distinct estates" — one estate, two uses (arm/freeze the
pacing recompute).

Arms (all kind-0 held tests on the slot): s3 = D_800ABB2C +
D_800ABB3C * step, s6 = D_800ABB2C + D_800ABB44 * step (the two mults
at 0x80028b60/b78). Face mapping by lh rec+0x1E (the neGcon config
cell): == 1 -> arm 1 mask 0x1000 (x MINUS: s0 -= s3, clamp >=
-D_800ABAEC), arm 2 mask 0x4000 (x PLUS: s0 += s3, clamp <=
+D_800ABAEC); else the pair swaps. mask 0x8000 SQUARE = y MINUS (s1 -=
s6, clamp >= -D_800ABAF4); mask 0x2000 CIRCLE = y PLUS (0x80028c08-d4).
Tail = the standard reader's writeback shape; return s5 (clamp flag).

The trio D_800ABB2C/BB3C/BB44 is written by the calibration pair's
arms (func_80027EC0/func_80027FB0's stores at 0x80027f74/7f8c/7f94 and
0x80028068/8080/8088 — pass 105's "min/max/steps with /4 divisions"
compute, now with exact cell identities). rec+0x22 = the twist CENTER
(func_80027E04; the rewind re-init seeds 0x7F at 0x80026c24-2c);
rec+0x20 = the profile selector (func_80027E80; seeded 30 at
0x80026c30-34). D_800ABDCC = the live twist value, written every tick
by the neGcon collector func_800292E8 (store at 0x800292f0).

## 5. func_80029028 — the mouse reader: delta-add mover (head + tail, one function)

Head (0x80029028-80): x_step = (lh D_800AC596 * lh D_800ABAEC) / lh
D_800ABAFC; tail (0x80029084-0x80029200, contiguous fall-through): y_step
= (lh D_800AC594 * lh D_800ABAF4) / lh D_800ABB04; position += step;
clamp to +-bound; changed flag t4 = (old_x != new_x || old_y != new_y)
(0x80029194-c0); writeback to rec+pair and *a0/*a1; return t4. Both
divisions carry the break-7/break-6 guards.

Support cells:

- D_800AC594/AC596 = the per-tick mouse deltas, sext8 of pad-buffer
  bytes [4]/[5], written by the mouse collector func_800293FC
  (0x8002940c/0x80029424); its button word = buf[3] bits 2/3 ->
  0x40/0x20 (0x8002942c-58).
- D_800ABAFC/ABB04 = the divisors, written ONLY by func_80027B8C
  (sole jal caller 0x80026c1c, the rewind re-init): a0/a1 halved with
  sign rounding, multiplied by the record's own lhu rec+0x1C scale
  cell (reloaded at 0x80027bb8), stored to both pairs — the call passes
  (0x2C0, 0x400) with the scale cell just seeded to 1, so the runtime
  divisors are (352, 512) (0x80027bc0-c20). ERRATUM-free refinement of
  pass 105's gloss: both the x and y factors come from the +0x1C cell
  (the mid-body a2 is the reloaded cell, not the third argument).
- The dispatcher's mouse-arm pair-match (0x800275dc/75fc) reads the
  SAME bounds D_800ABAEC/ABAF4 — pass 105's "pair equals
  |D_800ABAEC|/|D_800ABAF4|" gains its exact cell identities.

## 6. The support-cell estate and the calibration chain (writers/readers)

- D_800ABAEC/ABAF4 (the x/y bounds): set via the pair
  func_80027A40 (getter: bounds to *a0/*a1, 0x80027a40-5c) /
  func_80027A60 (setter, 0x80027a60-70). Two writers of the setter:
  the rewind re-init func_80026718 (0x80026b34, values 0x1F4/0x1F4 =
  500/500, right after zeroing D_800ABADC/D_800ABAE4/D_800ABB4C and
  re-arming the calibration pair with (30,30)/(45,45)) and the WALK
  (0x80023e00, values lh D_800AC3A4 / lh D_800AC3AC — the config-band
  constants 0x0B32/0x12A9 seeded at 0x80030854-68). Readers: all four
  reader arms + the dispatcher's mouse pair-match.
- D_800ABDA4/DA6/DA8/DAAa (the four analog axis bytes): written every
  tick by the analog collector func_80029200 from pad-buffer bytes
  [4]/[5]/[6]/[7] (0x80029200-48), mirrored into rec+0x3A/3C/3E/40;
  read by the type-8 reader (both arms) and the census twins at
  0x80029610-30. The collector's button word = ((buf[2]^0xFF) & 0xF9)
  << 8 | (buf[3]^0xFF), COLLAPSING TO 0x800 ALONE when start is held
  (0x800292b0-e0: `andi 0x800; beq -> skip; ori 0x800`).
- The WALK's per-slot config apply (0x80023ec0-0x800241dc, slot loop
  s5 0..3) sources EVERYTHING from get_player_info(func_80025C1c) ids:
  rec+0x06 <- info(0x20) (1/-1 polarity), rec+0x1E <- info(0x40)
  (0xFFFF/1), rec+0x26 <- info(0x50) (0xFFFF/1), the step-table rows
  0/1/2 <- info(0x21)/info(0x22)/info(0x23) through func_80028330(x, 1)
  three times, rec+0x1A <- info(0x24), rec+0x22 <- info(0x41), rec+0x20
  <- info(0x42), the eight range fields <- info(0x54)/info(0x51)/
  info(0x53)/info(0x52)/info(0x59)/info(0x56)/info(0x58)/info(0x57),
  rec+0x38 <- info(0x55). NEW cross-link: the player records (pass
  113/85's 0x2C-stride records at 0x80010008) carry the whole per-player
  pad calibration profile under ids 0x20-0x24 / 0x40-0x42 / 0x50-0x59;
  the walk applies them into the pad records each walk pass, the
  rewind re-init seeds the +-100 defaults.

## 7. Cross-module twins: all four readers instruction-identical modulo addresses

Token-normalized diff (pass 116's normalizer) of each reader's full
span (type8 205, negcon 217, std 187, mouse 118 words) across the four
game modules: ZERO structural diffs. Address-form diff counts — g3_eu
19/21/20/9, g3org_jp 38/38/36/18, g3org_eu 38/38/36/18 (type8/negcon/
std/mouse); every diff is a lui imm, addiu imm or lh/lhu imm. The
button-test callee's body-hash diffs inside the standard reader are the
callee's own address content. Key twin identities: g3_eu 0x800286A0/
0x800289D4/0x80028D38/0x80029024, g3org_jp 0x8002934C/0x80029680/
0x800299E4/0x80029CD0, g3org_eu 0x80029300/0x80029634/0x80029998/
0x80029C84. Per-module estates (record base / bounds pair / mouse
deltas / mouse divisors / neGcon cache+toggle): JP D_80165200 /
0x800ABAEC+ABAF4 / 0x800AC594+AC596 / 0x800ABAFC+ABB04 /
0x800AB304+AB30C; EU D_801652CC / 0x800AC330+AC338 / 0x800ACDE4+ACDE6 /
0x800AC340+AC348 / 0x800ABB38+ABB40; org_jp D_80172EA4 / 0x800B89D0+
0x800B89D8 / 0x800B94C8+0x800B94CA / 0x800B89E0+0x800B89E8 /
0x800B804C+0x800B8054; org_eu D_80172EB4 / 0x800B91D8+0x800B91E0 /
0x800B9CDC+0x800B9CDE / 0x800B91E8+0x800B91F0 / 0x800B8854+0x800B885C
(the last pair = cache then toggle: the toggle twins are byte-verified
by their two-site pattern — dispatcher + reader gate; the cache twins
by the recompute block's store).
The estate splits into sub-blocks with different per-module deltas
(the EU A-block cells sit at +0x834, the B-block at +0x844/+0x850), so
no uniform shift exists — the per-cell addresses above are the evidence.

## 8. ERRATA to pass 111 §3 (the estate-address slips) and pass 105 §1

The old dump's lui+negative-offset compositions were transcribed one
nibble low: the true cells are D_800ABDA6 (not 0x800BBDA6), D_800ABDA4,
D_800ABDA8, D_800ABDAA, D_800ABB2C (not 0x800BBB2C), D_800AB30C (not
0x800BB30C), D_800ABAEC (not 0x800BBAEC), D_800ABAF4 (not 0x800BBAF4),
D_800AC596 (not 0x800BC596), D_800AC594. Pass 111 §3's "two distinct
estates" is RETIRED — the reader's per-slot halfword array IS the
dispatcher's toggle cells D_800AB30C. Pass 111 §3's "the zero arm ...
writes the +0x30 region" is RETIRED — the type-8 reader READS the
+0x28..+0x36 range quartet and writes only rec+0x00/+0x02 and the
caller's pair. Pass 105 §1's func_8002704C gloss ("zero slot 3's +0x04")
is corrected: the zeroed cell is rec3+0x38 (0x80027080 sh to 0x80165304
= D_801652CC + 0x38), the analog-mode cell — consistent with the clone
arming slot 3 as a type-8 pad (TYPE = 8, ranges/button/pointer cloned,
t1 |= 8, D_800CFEF0 = &D_800CFE94).

## 9. Verified vs inferred; opens

VERIFIED (byte/instruction-level against the true baselines 8/8
MATCH): the four dispatch sites and the s0-replace joins (§1); the
standard reader's four arms, step rows, cursor cell, clamp bounds and
writeback (§2); the type-8 reader's mode split, mod-2^16 multiplier,
range mirror on invert, clamp + proportional map, absolute-position
changed flag and the +-100 range seeds via func_80028144 (§3); the
neGcon reader's pacing cache, the toggle-gate identity, the
BBB2C/BB3C/BB44 step composition and the +0x1E swap (§4); the mouse
reader's delta/bound/divisor mapping and the (352,512) divisor source
(§5); the estate censuses (§6); the eightfold twin identity with the
per-module estates (§7); the errata byte checks (§8).

INFERRED (labeled): the pad-buffer byte layout ([0] = ok flag, [1] =
device id, [2..3] = active-low button bytes, [4..7] = the four axis
bytes) — the physical stick/dial naming behind "x <- buf[5], y <-
buf[4]" is hardware-facing; the +0x26 gloss (x sensitivity/invert);
the +0x20 profile semantics (a pace selector, not a divisor value);
the walk's bounds constants' screen-space meaning (0xB32/0x12A9); the
mouse-arm pair-match being a corner test (shape from pass 105, cells
from §5).

OPENS: func_800280A4's caller set (the deflection getter's census is
NOT yet run — likely the calibration pair's sample arms);
func_80028330's identity (the walk's calibration-row transform, three
calls at 0x80023f90/a4/b8); who writes the player-record calibration
fields (set_player_info's 22 arms vs ids 0x20-0x24/0x40-0x42/0x50-0x59
— the setter-side id map for the range ids is pass 113's open tail);
the walk's remaining result arms beyond the 4/0x10 tests (pass 103/105's
row walk owns the rest); whether the dispatcher's mouse-arm pair-match
corner test has a consumer outside the walk (pass 105's open).
