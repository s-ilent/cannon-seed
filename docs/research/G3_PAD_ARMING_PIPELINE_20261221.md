# R1 pass 123 — the pad arming pipeline closes: func_80026D6C is the ARMER
# (multitap detect + the controller-type map into rec+0x42), the walk's
# event engine func_8002945C, the four per-type applies (CFF14 = current
# buttons, CFF24 = previous), the AB304 twist gain's in-function writer,
# AB30C = permanent zero, and the armed-type snapshot chain

Advances pass 122 §9's REMAINING OPENS (five of the seven fully closed;
the menu-lane item and the owner-lane mis-pin untouched). All addresses
RUNTIME and identical to the current-tree labels. Docs only, zero tree
change. Byte evidence: g3_jp unless stated. Method: the bodies from the
splat rows (`asm/g3_jp/nonmatchings/func_80022AFC.s`,
`func_800280A4.s`, `func_80027B04.s`, the data row
`data/data_80022878.data.s`), the censuses from the TRUE payloads with
`scripts/pass123_walkcells.py` (the pass-122 sweep + a gp-relative
channel + a register-honest classifier) and `scripts/pass123_windows.py`
(.s context windows; both banked).

Sanity at open: baselines 8/8 MATCH post-reset; func_80027B04 head
0x2408FFFF re-read OK.

## 1. rec+0x42 = the ARMED CONTROLLER TYPE per slot (the lifecycle,
## closed)

The pass-122 §1 armed-effect word resolves: rec+0x42[slot] carries the
slot's CONTROLLER TYPE, armed each pass by the armer (§2), seeded 0 by
the initializer. Whole-image census (`pass123_walkcells.py`): 28
lui-pair ref sites — 1 initializer seed store + 27 reads — plus the
armer loop's register-indirect stores (invisible to the direct census:
the pointer is composed once in the setup fragment, the mem-ops go
through $a0; §2). The census is complete: 56 textual mentions of
D_80165242 across the rows = 28 refs × the lui+addiu pairs, every one
accounted; the four `sh/sb ..., 0x42($reg)` candidates elsewhere in the
image (0x8003AD8C/0x8003D134/0x800454D8/0x8006A310) all write other
structs (three compose fresh factory objects or unrelated field bundles
— 0x4A/0x4E/0x52 streams —, one is a stack spill); rec+0x42 is beyond
gp-relative reach and has no word-literal refs. The 27 read sites: the
initializer seed at 0x80026D10 is slot-indexed (`addu $at, $at, $s2`
with $s2 = slot*0x44, `sh $zero → rec+0x42[slot]`), then the walk
dispatch arms (tests ==1/2/4/8 at 0x80027024/2712C/27154/271A4/27210/
27280/27424/274B8/27580/27710/27734/27768/27864/278A8), the selector's
kind==0 arm (0x80027CB0, §1 of pass 122), func_800279CC (0x800279E0
signed lh) + the unrolled slot-0..3 reader at 0x800279F8 (rec+0x42/
0x86/0xCA/0x30E read DIRECTLY — they are slot 0..3's armed words:
0x80165286 = base+0x44, 0x801652CA = +0x88, 0x8016530E = +0xCC), the
0x800280A4.s arms (0x800283F0/28468/284E0/285B8), and the apply region
(func_8002945C 0x80029484, func_80029840 0x80029870, func_80029914
0x80029930, func_80029B8C 0x80029BA4).

## 2. func_80026D6C = THE ARMER (0x80026D6C..0x800270D4, one function,
## fragment-split by spimdisasm into ~24 labels)

One function, one epilogue at 0x800270D4 (`jr ra; addu $v0, $t1`). The
program, in order:

1. PORT CHECKS + MULTITAP DETECT: `sw $zero, 0x94($gp)` first (the
   flag cleared at entry). Buffer 1 (D_800CFE94, the InitPAD report
   buffer): if byte0 != 0 skip; else if byte1 == −0x80 (0x80 = the PSX
   MULTITAP ID byte) → `gp+0x94 |= 1`. Buffer 2 (D_800CFEBC): same →
   `gp+0x94 |= 2`. So gp+0x94 = the MULTITAP-PRESENT bits, one per
   port (pass 121 §4's "port-check's own flag cell" takes its identity
   erratum; its `alabel func_800270DC` tail returns gp+0x94 alone).
2. `t1 = 0`, `a1 = 3`; the slot-pointer array D_800CFEE4..D_800CFEF0 is
   CLEARED (a descending 4-iteration `sw $zero` walk).
3. SLOT-POINTER ASSEMBLY: if gp+0x94 == 0 → the two-buffer mode:
   D_800CFEE4 = D_800CFE94 and (if D_800CFEF4 enabled) `t1 |= 1`;
   D_800CFEE8 = D_800CFEBC and (if D_800CFEF8 enabled) `t1 |= 2`
   (slots 0/1 = the two ports' reports). If gp+0x94 != 0 → the
   MULTITAP mode: source = buffer 1 or 2 per the flag bit, and the four
   8-byte sub-blocks at +2/+0xA/+0x12/+0x1A map to slots 0..3, each
   gated by its enable word (D_800CFEF4/CFEF8/CFEFC/CFF00) AND the
   sub-block's connection byte == 0 (byte 0 of the report/sub-block:
   0x00 = device present, the initializer's 0xFF fill = absent — the
   same test gates the direct-buffer path), storing source+off →
   D_800CFEE4/E8/EC/F0 and `t1 |= 1/2/4/8`. `gp+0xA8 = 0` (D_800AB314,
   §8), `a1 = 0`.
4. THE ARMING LOOP (a1 = slot 0..3): `bit = (t1 srav a1) & 1`. Bit
   clear → `sh $zero → 0($a0)` = rec+0x42[slot] = 0 (the DE-ARM path,
   0x80026F80's delay slot). Bit set → the ID MAPPER (0x80026F84):
   `id = lb 0x1(CFEE4[slot])` (byte 1 of the sub-report = the
   peripheral ID), mapped — **0x12 (mouse) → 2, 0x23 (neGcon) → 4,
   0x41 (digital pad) → 1, 0x53 (dual-shock) → 8, anything else →
   0x100** — then `sh v0 → 0($a0)` = rec+0x42[slot] = the mapped type
   (0x80026FDC). Immediately after, `lw CFF14[a3] → sw → 0($t0)`:
   **D_800CFF24[slot] = D_800CFF14[slot]** (word copy — the PREVIOUS
   frame's button word saved before this pass's applies, §4).
5. Loop advance (0x80026FF8): `$t0 += 4; $a3 += 4; $a0 += 0x44; $a1++;
   CFEE4-ptr += 4`; loop while a1 < 4.
6. THE TAIL GATE: `lh $v1, 0xA8($gp)` (D_800AB314): if != 1 → return
   t1. If == 1: `lhu rec+0x42[0]` (slot 0, direct): == 8 → the REARM
   block (0x8002704C); == 0 → return t1; else → `gp+0xA8 = 0`, return
   t1.
7. THE REARM BLOCK (0x8002704C, armed word 8 = dual-shock on slot 0):
   reads slot 0's rec+0x26/0x28/0x2C/0x30/0x34 and stores them into
   slot 3's SAME cells (the direct addresses 0x801652F2/F4/F8/FC/300 =
   slot 3 + 0x26/28/2C/30/34), zeroes slot 3's rec+0x38 (0x80165304),
   ARMS slot 3: `ori 8 → rec+0x42[3]` (0x8016530E), stores
   D_800CFE94 → D_800CFEF0 (slot-3 pointer = buffer 1) and the
   D_800CFF20 pointer → D_800CFF30, and `t1 |= 8`. Returns t1.

Caller census: 3 direct code callers — the walk (func_800237A4),
the rewind re-init (func_80026770), the attract path (func_8002A29C,
TWO sites 0x8002FF54/0x8002FFC0) — plus ONE raw-word jal inside the
0x800227xx-22Axx executed-blob band (splat marks it data;
data_80022800.data.s word 0x0C009B5B at 0x80022A04; the same
code-blob pattern as pass 121's boot driver). The armer exists in ALL
EIGHT modules: the srav+andi+bnez+ori-0x23 signature (0x00A91007 /
0x30420001 / bnez / 0x34020023) has exactly ONE site per payload —
g3_jp 0x80026F6C, g3_eu 0x80026F68, g3org_jp 0x80027C14, g3org_eu
0x80027BC8, mainmenu_jp 0x8003A07C, mainmenu_eu 0x8003A034, sces_00269
0x80026168, slps_00270 0x80026120; the game-module heads (the lb +
`sw zero, 0x94($gp)` = 0xAF800094 pair) are g3_jp 0x80026D6C, g3_eu
0x80026D68, g3org_jp 0x80027A14, g3org_eu 0x800279C8 (the menus' and
boots' heads compose differently and are not pinned by that pair).

## 3. func_8002945C(mask, id, slot) = the walk's BUTTON-EVENT engine
## (40 call sites; the "dead" fragments are its dispatch tails)

One function (0x8002945C..0x800295DC, tails at 294A8/294D8/294E8/29520/
2955C/29598/295D4/295D8). Head: `a3 = lhu D_800CFF14[slot*4]` (the
CURRENT button word, low halfword of the word array), `v0 = lhu
rec+0x42[slot]`; armed type 0 → return 0. Armed: dispatch on id = a1:

- id 0 (or <2, tail 294D8): HELD test — `v0 = a3 & a0`; nonzero → t0=1.
- id 1 (tail 294E8): NEW-PRESS — `lw CFF24[slot*4]` (the PREVIOUS
  word, §2 step 4) : `a0 & prev` nonzero → return t0 (0); else
  `a3 & a0` nonzero → t0 = 1. (Bit set now AND not last frame.)
- id 2 (tail 29520): REPEAT — prev&mask nonzero → the hold path 29598;
  else cur&mask nonzero → **D_800ABAE4 = 2**, t0 = 1.
- id 3 (tail 2955C): REPEAT with **D_800ABAE4 = 4**.
- The hold path 29598: cur&mask == 0 → return 0; else `ABAE4--`;
  if the pre-decrement value was > 0 → return t0 (0); expired →
  **ABAE4 = 2**, t0 = 1 (the repeat fires).

So D_800ABAE4 (zeroed by the initializer, pass 122 §2 step 5) = the
walk's button-repeat TIMER cell, written here (ids 2/3 set 2/4, the
hold path decrements); the pass-122 "D_800ABAE4 = 0" seed is this
cell's only other touch. Return = t0 (0/1) via 295D4/295D8.

## 4. func_80029840(slot) = the PER-TYPE APPLY dispatcher; CFF14 =
## the current button word per slot

Body (0x80029840..0x800298E4): `a0 = lw CFEE4[slot*4]` (the armed
sub-report pointer), `v1 = lhu rec+0x42[slot]`, dispatch —
**2 (mouse) → func_800293FC, 4 (neGcon) → func_800292E8, 8 (dual-shock)
→ func_80029200, else (1 digital + 0x100 unknown) → func_800293C4** —
returning the callee's result. Exactly ONE jal caller per apply; both
walk arms (func_80027178 0x80027178, func_800276FC 0x80027750) store
the result: `sw → D_800CFF14[slot*4]` — and both arms first mirror
`rec+0x42[slot] → D_800CFF04[slot*4]` (0x80027144/0x80027730; the
CFF04 word array is the walk's own armed-type mirror — a new cell).
The four applies:

- **func_800293C4 (digital + unknown)**: button word only —
  `(byte2 ^ 0xFF) & 0xF9 << 8 | (byte3 ^ 0xFF) & 0xFF`, force 0x800 if
  the 0x800 bit decodes set.
- **func_800293FC (mouse)**: byte4 signed → D_800AC594, byte5 signed →
  D_800AC596 (the MOUSE DELTAS — the cells func_80029028/29100 scale by
  the origin/publisher pair, pass 122 §3); returns the button bits
  0x40/0x20 from byte3's bits 2/3 (active-low mapped).
- **func_800292E8 (neGcon)**: bytes 4..7 → D_800ABDCC/ABDCE/ABDD0/ABDD2
  (the neGcon ANALOG BAND); byte4 (the twist) ALSO → rec+0x24[slot]
  (0x80029340); builds the button word like the digital apply, then
  adds the analog-derived bits — ABDCE ≥ 0x80 → |= 1<<6, ABDD0 ≥ 0x80
  → |= 1<<7, ABDD2 ≥ 0x80 → |= 1<<2 — and forces 0x800.
- **func_80029200 (dual-shock)**: bytes 4..7 → D_800ABDA4/ABDA6/ABDA8/
  ABDAA (the STICK BAND); rec+0x3A[slot] = byte4, rec+0x3C[slot] =
  ABDA6 read-back, rec+0x3E[slot] = ABDA8, rec+0x40[slot] = ABDAA; then
  the plain button word (0xF9/0xFF inverted, 0x800 forced).

So the record's cells rec+0x24 (neGcon twist) and rec+0x3A/3C/3E/40
(dual-shock sticks) are written HERE per pass — rec+0x24's writer is
the neGcon apply (the menu's func_80027E44 getter reads it back, pass
122 §5's 1-caller shape). The applies' return values fit 16 bits, so
CFF14's word-high halves stay 0.

## 5. func_800289D8 completes: the AB30C gate, the twist-delta div, the
## AB304 gain (WRITER FOUND, in-function)

The whole scaling computation is ONE function 0x800289D8..~0x80028BC0
(fragments 289D8/28ABC/28AC4/28AC8/28AD4/28AF0/28B08/28B20/28B24/28B38/
28BBC/28BC4): head reads rec+0x00/0x02[slot] (s0/s1), `lhu D_800ABB2C`
(s6), then `lh D_800AB30C[slot*2]` (0x80028A50): bnez → 28B38 (the
AB30C non-zero arm SKIPS the recompute). The zero arm (always taken in
retail, §6): `v1 = lh D_800ABDCC − lh rec+0x22[slot]` (the twist delta
vs the record cell), `a0 = lh rec+0x20[slot]` mapped — **30 → 4, 15 →
2, else 6** (0x80028A98..28AC4) — then |v1|; if the mapped divisor ≥
|v1| → a1 = 0, else `div v1/a0` → quotient. The clamp tail (28B08):
`slti a1 < 9; bnez → 28B24` else `a1 = 8`; **func_80028B24: `sra v0,15`
(= slot*2) + `sh a1 → D_800AB304[slot*2]`** (0x80028B34) — the AB304
writer is REACHED by this branch (`bnez $v0, func_80028B24` at
0x80028B14) and FALLS THROUGH into the scaled arm 28B38: `a1 = lhu
AB304[slot*2]` (the fresh gain), `mult ABB3C × a1` accumulate s3, `mult
ABB44 × a1` accumulate s6, then rec+0x1E[slot] == 1 → (a0, s4) =
(0x1000, 0x4000) else (0x4000, 0x1000) (the direction swap), then the
func_8002945C(flag, 0, slot) call and the ABAEC-bound subtract (§3 of
pass 122 stands). THE OPEN ANSWERS: **D_800AB304 = the per-pass twist
gain min(|ABDCC − rec+0x22[slot]| / rec+0x20-mapped-divisor, 8) —
written AND read inside func_800289D8 each pass**; it is not
runtime-seeded elsewhere and not permanent-zero (the pass-122 §3
"runtime-seeded elsewhere or genuinely zero" inference takes its
erratum; the direct census missed the writer because the write's
lui-pair is classified at the AB304 address but the WRITE is reached
via a branch, not a caller — and the earlier tool reported 0 jal
callers for the fragment, which is true and irrelevant).

## 6. D_800AB30C = PERMANENT ZERO (the writer-proof)

Whole-image census (lui-pair exact + gp-relative + word-literal, all
eight-channel forms): exactly TWO mentions image-wide — the reads at
0x800273E4 (walk arm: `lh AB30C[slot*2]; bnez → 0x8002740C`) and
0x80028A50 (func_800289D8's gate). NO write site in any form; zero in
the file. **D_800AB30C is permanently zero in g3_jp retail**: the
0x8002740C arm is dead, func_800289D8's recompute path always runs,
and the scaled arm is entered ONLY by fall-through from the AB304
write. (The AB30C non-zero arm would skip the recompute and reuse the
last-written gain — the gate's intended writer exists in no revision's
visible code; cross-module zero-check = a small open.)

## 7. D_800ABDCC = the neGcon analog band (the writer-body open, closed)

The pass-122 "one writer, the sh at 0x800292F0 (inside the
func_800292E8 region)" resolves: func_800292E8 IS the neGcon apply
(§4) — D_800ABDCC/ABDCE/ABDD0/ABDD2 are its byte-copied analog values,
written ONLY there (1 jal caller: the dispatcher's type-4 arm), read by
func_800289D8's div (the twist delta), the walk arm at 0x800273E4's
region (AB30C gate family), and the button-word read-backs inside the
neGcon apply itself.

## 8. D_800AB314 (gp+0xA8) = the dual-shock REARM gate

Refs: cleared by the armer twice (0x80026F48 pre-loop, 0x80027040
tail-else), read by the armer tail (0x80027014) and by the mini-function
family at 0x800299B0 (`lh 0xA8($gp)` getter — 0 callers), 0x800299BC
(`ori 1; sh → 0xA8($gp)` SETTER — ONE caller), 0x800299CC (zeroer — 0
callers). The setter's one caller is a RAW-WORD jal at 0x800227B8
inside the executed-blob band (data_80022878.data.s, word 0x0C00A66F) —
the same VM/script blob that raw-calls the armer itself (0x80022A04).
So the blob sets the gate; the armer's next pass sees it 1 and checks
slot 0's armed word for the ==8 rearm. func_80029914 (the type-mask
held-test that jal-calls func_8002945C at 0x80029974) and func_800298E4
(the mouse-test, returns id byte == 0x12) have ZERO references in
g3_jp — two more dead accessors of the walk's event engine (the
cross-module dead-census is a small open).

## 9. func_800279CC and the armed-type snapshots (both callers decoded)

func_800279CC(slot) = `lh rec+0x42[slot]` sign-extended, return
(0x2C bytes; the 0x800279F8 fragment after it is a SEPARATE unrolled
slot-0..3 reader, §1). Callers:

- The walk's cancel arm func_80023AD4 (reached by `j` from
  func_80023910; the fragment chain = the walk's cancel/countdown
  machinery: D_800AC164 = a1−1, cue func_80029FC0(0x35), the
  D_80071790[$s0] = 30 countdown): after writing the pair
  (D_8016AFF4[$s0] = lhu sp+0x12, D_8016B004[$s0] = −lhu sp+0x10),
  `jal func_800279CC($s2)` and **`sh → D_801474E4[$s0]`** — the walk
  keeps its OWN armed-type mirror in the 0x801474E4 band (new cell;
  indexed like the pair/countdown arrays).
- The rewind re-init's fragment func_80026848 (inside func_80026718's
  span): `jal func_800279CC($s0)`, then `sw → rewind_struct + 8 +
  slot*0xC` ($s2 = the struct base) — **the rewind struct's per-slot
  +8 cell (pass 122 §4's map) is the ARMED-TYPE snapshot**; the loop
  (26870) runs slots 0..3.

## 10. Verified vs inferred; remaining opens

VERIFIED (byte/instruction level, payload re-reads): the armer's full
program incl. both port checks, the id map (all five outcomes), the
CFF24 copy, the rearm block's every store; the event engine's four
dispatch ids and both timer cells; the four applies' every store and
return shape; the AB304 div operands, divisor map (30→4/15→2/else 6)
and the clamp; the AB30C two-mention census; ABDCC's sole writer; the
AB314 ref set incl. the raw-jal caller addresses; the snapshot stores
of both 279CC callers; the eight-module signature scan (one site each)
and the four game-module heads.

INFERRED (labeled): the peripheral-ID semantics of the mapped constants
(0x12 mouse / 0x23 neGcon / 0x41 digital / 0x53 dual-shock — standard
PSX report IDs; the byte-1 source and the connection-byte test are
verified from the code, the DEVICE names are the classic table, not
renamed anywhere); the executed-blob band being a script/VM program
(the raw-jal shapes are verified; the interpreter is not decoded);
"current/previous" for CFF14/CFF24 (the copy direction and the
new-press usage are verified; the frame cadence is inferred from the
walk's per-pass call chain).

REMAINING OPENS: the executed-blob band 0x800227xx-22Axx (its
interpreter + the jtbl_80021F4 command map, pass 120's open); the
D_800CFF20/CFF30 pointer pair's full story (the rearm block reads
CFF20, stores CFF30); the walk arms' per-type body details beyond this
pass's census (the 271E0/27200/... fragments' full flow); the menus' 16
extra mask-clear sites (menu lane, untouched); the SpuGetReverbModeDepth
mis-pin (owner-lane naming call); cross-module dead-census for
func_800298E4/29914/28B24 and the AB30C zero-check in the other seven.

## Errata

- pass 122 §3: "D_800AB304/AB30C ... runtime-seeded elsewhere or
  genuinely zero (which would zero the scaled arm's contribution)" →
  AB304 is written per-pass by func_800289D8's own clamp tail (§5);
  AB30C is permanent zero (§6) — the scaled arm always runs on the
  fresh gain, and the AB30C-gated skip never fires.
- pass 121 §4: "gp+0x94, the port-check's own flag cell" → the
  MULTITAP-PRESENT bits (§2 step 1), cleared at entry, bit per port.
- pass 122 §9: "rec+0x42's walk-side management (27 refs)" → CLOSED:
  the armer writes it, the initializer seeds it, nothing else does
  (§1/§2); the armed-effect framing becomes the armed CONTROLLER TYPE.
