# R1 pass 121 — the pad-reader epilogue: the deflection getter is dead 8/8,
# the calibration chain closes end to end (boot config preset → walk-tail
# preset-LUT seeds → the launcher's profile writers), the walk's result map
# completes with a new mode-5 abort arm, and the mouse corner test's
# consumers reach outside the walk

Advances pass 119 §9's OPENS (all five taken) and pass 105 §4/§6's quick
phrasings. All addresses RUNTIME (the de-framed baseline's address space,
the same space pass 119/120 decode in; carve equivalents given for the new
sites). Docs only, zero tree change. Byte evidence: g3_jp unless stated.

## 1. OPEN 1 CLOSED — func_800280A4 is zero-referenced dead code in all
eight retail images

The deflection getter (pass 119 §3: the shadow-quartet getter over
rec+0x38..0x40 with the −0x7F centering) has, per module: 0 jal/j sites,
0 32-bit word literals, 0 lui+addiu compositions (BOTH forms checked —
plain `lui 0x8002` and the hi+1/negative-lo form `lui 0x8003 +
addiu 0x80a4`). The twin set was located by the unique prologue signature
(sign-extend a2; v1 = a2*0x44 via sll/sra/sll/addu/sll — the a2*17<<2
ladder) — one hit per module:
g3_jp 0x800280A4 (the banked name), g3_eu 0x800280A0, g3org_jp
0x80028D4C, g3org_eu 0x80028D00, mainmenu_jp 0x8003B1B4, mainmenu_eu
0x8003B16C, sces_00269 0x800272A0, slps_00270 0x80027258 — the four
game-module twins sit at type8-reader − 0x600 exactly, as the twin
ordering predicted (the boot twins not cross-checked against their
reader addresses this pass). Body identity re-verified on the boot
twins (mainmenu_jp/slps_00270: same sll/sra/sll/addu/sll chain, same
lh/lhu quartet at the per-module record-base+0x38 cells — 0x80188100
(= base+0x38, base ≈ 0x801880C8) and 0x80113DB8 (base ≈ 0x80113D80)). VERDICT:
the getter is DEAD EIGHTFOLD — an accessor the retail game never calls
in any module. Its shadow quartet stays written (the collector mirrors
it) and read by the type-8 reader only.

## 2. OPEN 2 CLOSED — func_80028330 = the calibration-preset LUT reader;
func_800282E4 = the LUT writer

`func_80028330(idx, flags)` (runtime 0x80028330, carve 0x80029760) is a
two-table halfword selector, NOT a row transform:

- `idx = sign16(a0)`; **idx == 0 → return without setting v0** — the
  entry-v0 leaks through (an uninitialized-return corner the compiler
  emitted; at the walk's three sites the entry v0 is the id-0x23
  get_player_info return, so an unset 0x21 profile yields the 0x23
  value, not 0).
- `flags & 1` → `return sign16(lhu D_800CFF32 + idx*2)` (table A);
  `flags & 2` → table B at D_800CFF4A; neither flag → returns entry-v1
  (never taken at the call sites, a1 = 1 always).
- The tables sit in the BELOW-IMAGE data region (runtime 0x800CFF32/
  0x800CFF4A — beyond the module image end 0x80099E40 and beyond the
  carve segment; 12 halfwords apart). Their only code references are
  four read compositions (the two arms here + two in the writer below)
  — the tables are runtime-seeded, not disc-file init data.
- The reader's only callers: the walk-tail apply's three step-row sites
  0x80023F90/A4/B8 (all flags = 1 → table A). No bounds check on idx —
  retail safety rides on the value range the menu writes (see §5).

`func_800282E4(value, idx, flags)` (runtime 0x800282E4, carve 0x80029714)
= the writer twin: idx == 0 → no-op; flags&1 → `sh value → tblA[idx]`;
flags&2 → table B. Its NINE call sites are all in the walk-tail apply's
head (0x80023E14-E8), all with flags = 3 → BOTH tables written, indices
1..9, so tblA ≡ tblB at runtime.

## 3. The walk-tail apply block, complete (one function, two carve labels)

The block spans runtime 0x80023DCC..0x80024220 (carve 0x8002474C..; the
generated symbols func_80023D94 and func_80023F40 both land inside it —
scan artifacts, not two functions; func_80023D48 = the walk's epilogue
and func_80023D78 = a small 4-loop that precede it). Structure:

1. Head: `func_80026A80()`, then the bounds setter
   `func_80027A60(lh D_800AC3A4, lh D_800AC3AC)` at 0x80023E00 (the
   site pass 119 §6 attributed to "the WALK" — see §4's erratum).
2. The nine LUT seeds (0x80023E08-E8), ONCE before the slot loop:
   `func_800282E4(lh D_800AC2xx, k, 3)` for k = 1..9 sourcing the config
   band cells D_800AC22C/234/24C/254/25C/264/26C/27C/284 (strides
   8,0x18,8,8,8,8,0x10,8 — the band holds interleaved cells).
3. The per-slot loop (s5 = 0..3, back-edge `slti 4; bne → 0x80023EC0`
   at 0x800241EC-F4), each iteration:
   - info(0x20)/(0x40)/(0x50) through the ternary `value = info ? -1 : 1`
     (0x80023EF4-F00: nonzero → 0xFFFF, zero → 1) into
     `func_80027C78(value, slot, kind)` kinds 1/4/8 — pass 119 §6's
     rec+0x06/+0x1E/+0x26 applies with the exact sense now pinned.
   - the three step-row applies: `func_80027B04(v, v, slot, 0/1/2, 0)`
     with v = tblA[info(0x21/0x22/0x23)] (the LUT read through
     func_80028330(idx, 1) — the info value is a PRESET INDEX, and the
     applied value is the LUT rung, not the raw id).
   - info(0x24) → func_80027DC4, info(0x41) → func_80027E04,
     info(0x42) → func_80027E80, info(0x55) → func_80027D84.
   - the eight range fields via func_80028144 kinds 0..7 ←
     info(0x54/0x51/0x53/0x52/0x59/0x56/0x58/0x57) — pass 119's field
     map byte-reconfirmed (fields +0x34/+0x28/+0x30/+0x2C/+0x36/+0x2A/
     +0x32/+0x2E).
   - TWO DIRECT CONFIG-BAND APPLIES (not through the player record):
     `func_80027FB0(lh D_800AC284, lh D_800AC284)` (0x80024080-8C) and
     `func_80027EC0(lh D_800AC25C, lh D_800AC25C)` (0x80024090-9C).
4. Loop exit: `jal func_80023D78` (0x800241F8) — the 4-iteration pair-
   consumer reset `func_80027C28(0, D_800717B4[k], k)` — then epilogue.

`func_80027B04` (carved, 0x80027B04) verified as the step-row applier:
gates `slot < 4` and `row < 3` (return −1 on violation, 0 on success);
writes THREE halfword tables per record at slot*0x44 from base
D_80165208 = D_80165200+8: rec+0x08+row*2 ← a0 (x), rec+0x0E+row*2 ← a1
(y), rec+0x14+row*2 ← the stack arg (z — the walk passes 0, so the third
table zeroes). Pass 119 §2's x/y rows stand; the third row +0x14 is NEW.

## 4. THE APPLY IS BOOT-TIME — erratum to pass 119 §6's "each walk pass"

Caller census: `jal 0x80023DCC` has EXACTLY ONE hit (0x8002423C), inside
the 0x80024224 init-chain function (func_80061D88 → func_8004B554(3) →
apply → func_800244B0 → func_8004EB00(0x200, 0xF0, 0, 0) ...); 0x80024224
has EXACTLY ONE caller — the boot driver's raw-word-jal at runtime
0x800224F4 (carve 0x80022ADC, inside the data_800224CC row, adjacent to
pass 79's code-as-data band), where pass 101's save-slot snapshot
func_8002658C and the trio-gate zero store sit immediately before. So
the whole profile apply runs ONCE PER MODULE LOAD, not per walk pass.
Pass 119 §6's "the walk applies them into the pad records each walk
pass" takes its ERRATUM — the WALK (func_8002370C, the V-Blank callback)
never calls the apply block; it only READS the resulting pad records.

### 4a. The config initializer func_80030838 — two presets, preset 2 dead

`func_80030838(a0)` (runtime 0x80030838, carve 0x80033098; one caller —
the boot driver 0x800224EC with the delay slot `addu a0,zero,zero` →
PRESET 1 always at boot):

| cell | preset 1 (a0 = 0) | preset 2 (a0 != 0) |
|------|-------------------|--------------------|
| D_800ABF9C | 0 | 1 |
| D_800ABFFC | 1 | 3 |
| bounds x D_800AC3A4 | 0x0B32 (2866) | 0x0C44 (3140) |
| bounds y D_800AC3AC | 0x12A9 (4777) | 0x1471 (5233) |
| ladder cells D_800AC22C..AC284 (k=1..9) | 50, 95, 140, 185, 230, 275, 320, 365, 410 (50+45k) | 55, 104, 154, 203, 253, 302, 352, 401, 451 (+49/+50 alternating) |
| D_800ABE34 (common tail 0x8003097C) | 0x01EA (490) | 0x01A4 (420) |

Preset 2 has ZERO call sites anywhere in the image (the jal census scans
data rows too) — a dead configuration. Pass 119 §6's single bounds pair
(0xB32/0x12A9) extends to a two-preset family; the preset-1 values stand.

## 5. OPEN 3 CLOSED — the calibration profile's writers are the menu; the
game modules and boots never write it

Every module carries TWO accessor pairs: a REDUCED pair (dispatch bound
`sltu 0x11`, ids 0x00..0x11) and a FULL pair (`sltu 0x49`, ids
0x10..0x59; g3_jp setter 0x80025AD8 / getter 0x80025C1C, jtbl
0x80020500, fixed record base 0x80010008). Pass 101's mainmenu addresses
were RUNTIME and correct for the FULL pair — its jtbl 0x80021650 (head
0x80035C0C's dispatch, arms 0x80035C7C..D24) and entry ≈0x80035C0C are
byte-reconfirmed here; only its "error string 0x80021618" gloss is off
(that address is inside the full setter's jtbl span — the set_player_info
error string actually starts at 0x800215D0). The additional variant this
pass surfaced is the REDUCED pair: mainmenu_jp head 0x80035A78, jtbl
0x800215D0, record base flag-selected between banks 0x800101B8/
0x800105F0 by the cell at 0x80010000 (mainmenu_eu twin 0x80025920).

Full-setter call-site census (jal only; per site the a0 id literal):

- g3 modules: 6 sites each (g3_jp 0x80022C90/22CA8/26610/45A54/45B00/
  45B20; EU/org_jp/org_eu the same six-site shape), ALL ids 0x10/0x11 —
  the mode word and the carry cell. No calibration id is ever written
  in-game.
- boots (sces_00269/slps_00270): 4 sites each, all 0x11.
- mainmenu_jp / mainmenu_eu: 46 sites each — the calibration-writer
  fleet: the RANGE BLOCK 0x800240C8..0x80024158 (a ten-call sequence:
  first id from a stack cell, then literals 0x54/0x51/0x53/0x52/0x59/
  0x56/0x58/0x57/0x55 — the writer twin of §3's range applies); the
  preset-index writers ids 0x21/0x22/0x23 at 0x8002FD9C/FE20/FEA4 and
  0x8002FF20/FF30/FF40 plus singles 0x80033D9C/3F14/4058; id 0x40 at
  0x8002EFCC/2F12C; id 0x41 at 0x8002D194; id 0x42 at 0x800306B4/07B4/
  08B4; id 0x24 at 0x80032B44/2C6C; id 0x55 at 0x8003365C/3748; the
  0x50/0x55 clear-block pair at 0x8002E5CC/5E5E0/5EF0; the 0x2Dxxx
  range block ids 0x54/0x59/0x56/0x53/0x58/0x57 at 0x8002D5CC..D760;
  plus the id-0x11 carry-cell sites pass 101 itemized.

So the full chain: the launcher initializer (pass 89's mainmenu_jp
func_800353DC, carve 0x800353DC = runtime 0x800327EC) seeds the shared
record band at 0x80010008 with the profile defaults via RAW STORES
(0x21→2, 0x22→3, 0x23→5 = preset indices; the ±100 range tail; 0x41→0x7F,
0x42→0x2D — pass 101's default column byte-read); the menu's option
screens REWRITE the profiles at runtime through the FULL setter; the
game module's boot apply (§3) reads them once per load and distributes
them into the pad records. The game modules never write a profile id.

## 6. OPEN 4 CLOSED — the walk dispatcher func_800238C4's complete
result-value map

The per-row dispatch after `s3 = func_800270E8(sp-pair, row, mode s5)`:

- s3 == −1 → row advance (0x80023CB0).
- s5 != 1 → the gate-0 arm (0x80023AD4) with NO value tests.
- s5 == 1, AC5AC == 5:
  - s3 == 4 && AB276 (gp+0xA) == 0 → **WALK ABORT**: `D_800AC4F4 = 1`
    then straight to the epilogue (0x80023D14-D18-D1C) — NEW vs pass
    103's map, which only recorded the != 0 WAIT arm.
  - s3 == 4 && AB276 != 0, or s3 != 4 → the WAIT: AB276 > 0 → decrement
    (0x80023910-28); either way the gate-0 arm.
- s5 == 1, AC5AC != 5:
  - s3 == 4 → the state-4 machine (pass 103 §2.6's arms: state 0 with
    cooldown 0 and AC404 == 0 → cue func_80029FC0(0xA), state = 3; state
    3 with ABF6C == 0 → cue 0x34, AC404 = 1, state += 3 capped ≥ 7 → 6),
    then falls into the cancel test.
  - s3 == 0x10 → the CANCEL arm (pass 103 §2.9 byte-reconfirmed, with
    its abort join pinned: AC164 == 0 → `D_800AC4F4 = 1` + cue 0x35 →
    epilogue, 0x80023D24-D30).
  - ANY OTHER VALUE — including the bare reader flags (bit 0 =
    clamp/changed), 1, 2, 8, 0x20, 0x40, 0x80 — has NO value-specific
    arm: it falls to the cooldown decrement (D_80071790+row > 0 →
    decrement, 0x80023AB0-D0) then the gate-0 arm. Bit 0 is never
    decoded alone (pass 119's reading confirmed byte-level).
- Post-row bit tests (pass 103 §2.12/13): s3 & 2 → the CD5E4/CD5F4
  marks; s3 & 4 → the trio block.

## 7. OPEN 5 CLOSED — the mouse corner test's consumers reach outside
the walk

Byte-pinned shape of the dispatcher's mouse arm (type-2 slot, after the
reader join, g3_jp 0x80027570-88):

- The gesture: `func_8002945C(0x20, kind 0, slot)` (circle held) AND
  `func_8002945C(0x40, kind 1, slot)` (cross newly pressed).
- ABADC != 0 variant (0x80027620-4C): gesture met → `s0 &= 0xFD` (bit
  0x2 CLEARED, in the j-delay slot 0x8002764C) + `s0 |= 0x4` (0x80027664)
  — UNCONDITIONALLY, no pair-match.
- ABADC == 0 variant (0x800275D8-64): the same gesture additionally
  gates the set on the PAIR-MATCH — `|pair.x| == lh D_800ABAEC &&
  |pair.y| == lh D_800ABAF4` (absolute-value compares, 0x800275D8-E10);
  match → the same clear-0x2 (delay 0x8002761C) + set-0x4; no match →
  falls to the select test.
- Pass 105 §4's two bullets stand; the additions: the circle-held
  precondition, and the bit-0x2 clear existing in BOTH arms.

NEW ERRATUM to pass 105 §4: the 0xB0-vs-0xF0 face-mask split is
MODE-KEYED, not slot-keyed — s7 = a3 = the mode (0x8002716C), never
rewritten between there and the test (liveness-checked across
0x800271E0..0x80027454), tested `sign16(s7) == 2` at 0x80027504-08:
mode 2 → mask 0xB0, mode 0 (the walk) → 0xF0. Pass 105's "except slot 2
uses 0xB0" takes its erratum ("except mode 2").

CONSUMERS OUTSIDE THE WALK: YES, byte-verified. (1) The rewind re-init
func_80026718 drives the dispatcher mode 2 (via func_800276B8(slot,1,2))
and ORs each live slot's result into the accumulator D_800CFE24[0]
(0x80026838-44); its post-loop pair checks then test that accumulator
(0x80026894-92C): (acc&1)&&(acc&2) → func_80026A24(s2, 3); (acc&0xC)==
0xC → (s2, 0xC); (acc&0x30)==0x30 → (s2, 0x30); (acc&0x30)!=0 →
(s2, 0xF); (acc&1) → (s2, 0x30) — pass 105 §6's quick phrasing now byte-
exact (the fifth check's mask is 0x30, not pass 105's implied order).
func_80026A24 = `acc &= ~mask` + a per-slot mask test loop (0x80026A24-
6C). The corner test's bit-0x2 clear and bit-0x4 set therefore directly
modulate which rewind pair-action fires. (2) func_8002FF48 (the movie-
playback poll, mode 2) bails on `(ret & 0xFE) != 0` — both the 0x4 set
and the 0x2 clear feed that test. (3) BONUS CLOSE: func_8002FFB8's chain
is ZERO-REFERENCED in g3_jp in every static form (0 jal — data rows
included — 0 word literals, 0 lui+addiu compositions): pass 105's
"caller not identified" sharpens to UNREACHABLE IN RETAIL g3_jp (the
EU/org twins not re-censused this pass).

## 8. Verified vs inferred; remaining opens

VERIFIED (byte/instruction-level against the true baselines): the
eight-twin getter census incl. both lui forms (§1); the LUT reader/
writer bodies and their four table references (§2); the apply block's
seed/loop structure, every callee+kind, the func_80027B04 field map,
the slot-loop back-edge and the pair-consumer reset (§3); the boot-only
caller chain and both config presets with every seeded value (§4); the
per-module setter dispatch bounds and every call site's id literal
(§5); the dispatcher's complete switch incl. both abort joins (§6);
the corner-test arms, the s7 liveness, the rewind accumulator checks
and the func_8002FFB8 zero-reference (§7).

INFERRED (labeled): the ladder rungs' screen-space/pacing meaning (the
values are step presets consumed by the standard reader's cursor rows —
the units are the reader's; the 45 vs 49/50 spacing is arithmetic fact,
the intent is not); the menu's profile writers being option-screen code
(the sites are menu-address-range code writing UI-adjacent values; the
screen identity is not decoded here); the idx bounds safety riding on
the menu's value range.

REMAINING OPENS: func_80026A80 (the apply head's first callee) and the
func_80027C78/27DC4/27E04/27E80/27D84/27EC0/27FB0 field appliers' own
bodies (kind→cell maps beyond pass 119 §6's glosses); the func_80026A24
tail beyond the mask loop (which rewind action each mask triggers —
pass 105/rewind lane); the reduced-setter pair's two record banks
(0x800101B8/0x800105F0) and the 0x80010000 flag's writer; the mainmenu
profile-writer fleet's per-site value sources (the stack-cell id at
0x800240C8 and each block's value registers); func_8002FFB8's EU/org
twins; D_800ABF9C/D_800ABFFC/D_800ABE34's consumers.

## 9. POST-COMMIT REVALIDATION (same window) — all byte-facts stand
against the TRUE baselines

The window OPENED with the woven-era MODE2-framed dumps in baselines/
(the audit's MISMATCH signature: rehydrate had run BEFORE the origin
reset, violating the fire-50 order law — repaired mid-window by
re-running rehydrate post-reset, restoring 8/8 MATCH). Every decode
above ran against the stale files' DEFRAMED payloads. After the restore,
each key byte-fact was re-verified directly against the TRUE de-framed
payloads: the getter-twin prologue words at all eight twin sites
(word-exact, every module), the walk's LUT reader/writer call sites
(jal targets 0x80028330/0x800282E4), the config-preset literals
(ori 0x12A9/0x0B32 and the nine ladder oris with their flags=3 delays),
the setter head (0x27BDFFE8) and its 0x49 bound, the boot driver's
raw-word-jal to 0x80030838 with the a0=0 delay (0x00002021), the
corner-test andi s0,0xFD / ori s0,0x4 arms, the rewind accumulator
checks with all five mask arguments (3/0xC/0x30/0xF/0x30), and the
apply loop's slti-4 + bne back-edge to 0x80023EC0. VERDICT: the stale
deframed view is byte-identical to the TRUE payload in every checked
region — the file-level sha1 mismatch lives in the framing bytes and in
the stale view's truncated tail (0x79E40 vs the true 0x8C000; the
addresses this pass reads all sit below the truncation). No decode
changes; no errata to this note.
