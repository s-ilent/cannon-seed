# R1 pass 122 — the pad-record applier cluster closes: the seven kind→cell
# maps, the initializer = the Psy-Q pad bring-up, the mirrored config-band
# twins' asymmetric cross-outputs, the rewind mask-clear's tail and cue
# mapping, the dead-accessor census, and the eight-module revision-twin map

Advances pass 121 §8's REMAINING OPENS (the first two fully, two more
partially) and pass 119 §6's glosses. All addresses RUNTIME and identical
to the current-tree labels (the yaml/gen_ld reconciliation places every
row at its label address; verified via `build/g3_jp.gen.ld` placements,
the ELF symbol table and the pass-121 revalidation facts re-read from the
TRUE payloads). Docs only, zero tree change. Byte evidence: g3_jp unless
stated. Method: the bodies from the splat rows (`asm/g3_jp/
nonmatchings/func_80027B04.s`, `func_80022AFC.s`, `func_800280A4.s`,
`func_80070570.s`, `GsSetOrign.s`, `func_80027A40.s`), the reference
censuses from the payloads with a jal/j + word-literal + lui+addiu/ori +
lui+load/store sweep (`scripts/pass122_appliers.py`,
`scripts/pass122_twins.py`, `scripts/pass122_locate.py` — banked).

Sanity at open: `baselines/` held the woven-era framed dumps again (the
rehydrate-before-reset signature); re-run of rehydrate post-reset
restored 8 MATCH / 0 MISMATCH before any decode; the func_80027B04 head
word 0x2408FFFF and the setter head 0x27BDFFE8 re-read OK.

## 1. The seven field appliers' own bodies (pass 119 §6's glosses superseded)

All from the carve row `func_80027B04.s` (one splat row holding the whole
cluster, labels = runtime). Record base D_80165200, stride 0x44
(v0 = (slot*17)<<2). "slot" is always the a2/a1 halfword sign-extended
and bounds-checked `< 4` (unsigned halfword `sltiu 4`).

- `func_80027B04(x, y, slot, row, z)` — the step-row applier (pass 121
  §3 reconfirmed): gates slot < 4 and row < 3 (return −1 on violation);
  `sh x → D_80165208 + slot*0x44 + row*2` (rec+0x08+row*2), `sh y →
  D_8016520E + …` (rec+0x0E+row*2), `sh z(lhu sp+0x10) → D_80165214 +
  …` (rec+0x14+row*2); return 0.
- `func_80027C28(v0, v1, slot)` — the pair reset: gates slot < 4;
  `sh v0 → D_80165200 + slot*0x44` (rec+0x00), `sh v1 → D_80165202 + …`
  (rec+0x02); return 0, −1 on violation.
- `func_80027C78(value, slot, kind)` — THE SELECTOR-DRIVEN applier:
  gates slot < 4 (−1 otherwise, always 0 on dispatch); selector =
  `kind` — except kind == 0, where the selector is READ from the
  record itself: `lhu D_80165242 + slot*0x44` (rec+0x42, the per-record
  armed-effect word). Selector 1 → `sh value → D_80165206 + slot*0x44`
  (rec+0x06); selector 4 → rec+0x1E; selector 8 → rec+0x26; any other
  selector value (0/2/3/5/6/7/…) stores NOTHING and still returns 0.
  Pass 119's "+0x06/+0x1E/+0x26 applies" glosses become: kinds 1/4/8
  target those cells DIRECTLY, and the walk's slot-0 dispatch with kind
  0 would apply wherever rec+0x42 points. rec+0x42 is seeded 0 by the
  initializer (§2) and carries 27 further references across the walk row
  (the walk manages the armed-effect word per slot; walk-lane decode).
- `func_80027D84(value, slot)` — `sh value → D_80165238 + slot*0x44`
  (rec+0x38); slot < 4 else −1.
- `func_80027DC4(value, slot)` — rec+0x1A (`D_8016521A`).
- `func_80027E04(value, slot)` — rec+0x22 (`D_80165222`).
- `func_80027E80(value, slot)` — rec+0x20 (`D_80165220`).
- NEW neighbor `func_80027E44(slot)` — the rec+0x24 getter: gates
  slot < 4 (−1), returns `lh D_80165224 + slot*0x44`. (Splat shows it
  as the func_80027E3C fragment — the fragment head is 27E04's `jr ra`
  tail; the real body starts 0x80027E44.)
- NEW neighbor `func_80027B8C(x, y, slot)` — the scaled-pair publisher:
  g = `lhu D_8016521C + slot*0x44` (rec+0x1C, the per-slot gain);
  `D_800ABAFC = (x/2) * g`, `D_800ABB04 = (y/2) * g` (signed /2 with
  round-toward-zero via srl-31/addu/sra-1; the body's first two stores
  of x/2, y/2 are overwritten by the scaled stores — final cell contents
  are the scaled values).

## 2. func_80026A80 = the pad/input-state initializer (the apply head's
## first callee, fully decoded)

`func_80026A80()` spans 0x80026A80..0x80026D68 (0x2E8). Splat fragments
it into four glabels (func_80026A80/26AAC/26AD0/26B64 — the fill-loop
back-edge targets); it is ONE function with one epilogue at 0x80026D64.
Program, in order:

1. Fill `D_800CFE94[0x21..0] = 0xFF` and `D_800CFEBC[0x21..0] = 0xFF`
   (two 34-byte descending byte loops).
2. `jal func_800715BC` with (D_800CFE94, 0x22, D_800CFEBC, 0x22) — that
   function prints `%s\n` with the string at D_800AB22C → **"PS-X
   Control PAD Driver  Ver 3.0"**, calls func_80071758 (after
   D_800ABC84 = 0) and func_80071664(0,0,0,0), and persists the args to
   D_800ABC88/8C/98 — i.e. the Psy-Q **InitPAD(buf1, len1, buf2, len2)**
   glue; the two 0xFF arrays are the two pad-report buffers (len 0x22
   = 34, the standard pad-buffer length).
3. `jal func_80071684` (delay slot s6 = 0xF) — the pad-driver restart
   glue: func_80070588, intr_stop_begin, SysDeqIntRP(1, D_800ABC68),
   SysEnqIntRP(1, D_800ABC68), `[D_800AB258] = −2` and `+0x4 |= 1`,
   func_80070570(0), ChangeClearRCnt(3, 0), func_8004B4F4().
4. `ChangeClearPAD(0)`; s5 = 0xF.
5. `D_800ABADC = 0` (the corner-test cell, pass 121 §7), `D_800ABAE4 = 0`,
   `D_800ABB4C = 0` (the config-twin gate, §3).
6. `GsSetOrign(0x1F4, 0x1F4)` — (500, 500).
7. `func_80027EC0(0x1E, 0x1E)`, `func_80027FB0(0x2D, 0x2D)` — the config
   twins' first applies: (30, 30) and (45, 45); s4 = s3 = 0x2D.
8. Per-slot loop (s1 = 0..3, s2 += 0x44 per iteration):
   - `D_800CFF14[s1] = 0`, `D_800CFF24[s1] = 0` (two word arrays; note
     D_800CFF24's word 3 overlaps the LUT-A table's dead entry 0 at
     D_800CFF32 — benign, the LUT writer never writes index 0).
   - `func_80027C28(0, 0, s1)` — pair reset.
   - step rows: `func_80027B04(0x1E − s6, 0x1E − s5, s1, 0, z=3)` =
     (15, 15); `(0x1E, 0x1E, s1, 1, z=5)` = (30, 30); `(s4, s3, s1, 2,
     z=7)` = (45, 45) — the third table (rec+0x14+row*2) is seeded
     3/5/7 by row, NOT zero (the walk's applies later store 0; pass 121
     §3's "walk passes 0" statement was about the walk's calls only).
   - rec+0x04 = 1 and rec+0x1C = 1 (the scaled-pair gain = 1).
   - `func_80027B8C(0x2C0, 0x400, s1)` — raw (704, 1024) published
     scaled by the fresh gain 1.
   - `func_80027E04(0x7F, s1)` → rec+0x22 = 0x7F; `func_80027E80(0x1E,
     s1)` → rec+0x20 = 30.
   - `func_80027FB0(s4, s3)` = (45, 45) then `func_80027EC0(0x1E,
     0x1E)` = (30, 30) — per slot.
   - `func_80027D84(0, s1)` → rec+0x38 = 0.
   - `func_80028144(±100, s1, kind)` for kinds 0..7 — signs +,−,−,+,+,−,−,+
     (the range-field defaults over pass 119 §6's field map).
   - rec+0x06 = 0, rec+0x1E = 0, rec+0x26 = 0, **rec+0x42 = 0** (the
     armed-effect selector, §1).
   - `D_800CFEF4[s1] = 1`.
9. Epilogue.

Caller census: exactly ONE jal in the whole image — the apply head
0x80023DE8 (the walk-tail apply block's first call, pass 121 §3 item 1);
the same single-caller shape holds in all seven twin modules (§7), each
pinning that module's apply block.

## 3. The config-band twins' state block, complete

`func_80027EC0(x, y)` publishes `D_800ABB0C = x`, `D_800ABB14 = y`, then
branches on the gate `lh D_800ABB4C`:

- gate == 2: `D_800ABB2C = 2*x − lh D_800ABB1C`, `D_800ABB34 = 2*y −
  lh D_800ABB24`, `D_800ABB3C = (lh D_800ABB1C − x)/4`, `D_800ABB44 =
  (lh D_800ABB24 − y)/4` (signed div by 4, break-guarded).
- gate != 2: `D_800ABB4C = 1` (and no cross-outputs).

`func_80027FB0(x, y)` is the MIRROR: publishes `D_800ABB1C = x`,
`D_800ABB24 = y`; gate == 1 → `D_800ABB2C = 2*lh D_800ABB0C − x`,
`D_800ABB34 = 2*lh D_800ABB14 − y`, **`D_800ABB3C = (x − lh
D_800ABB0C)/4`**, `D_800ABB44 = (y − lh D_800ABB14)/4`; gate != 1 →
`D_800ABB4C = 2`. The two arms pivot on each OTHER's published raw pair
(27EC0 pivots on 27FB0's ABB1C/24, 27FB0 on 27EC0's ABB0C/14), and the
div-4 outputs carry OPPOSITE sign senses ((old−new)/4 vs (new−old)/4) —
an arm asymmetry, not a decode slip (re-read twice from the listing).

Runtime sequence: the gate starts 0 (§2 step 5); the first cfgA(30,30)
takes the != 2 arm (gate → 1, no outputs), the first cfgB(45,45) takes
the == 1 arm (outputs computed vs the seeded ABB0C/14, gate → 2); the
per-slot loop then toggles cfgB/cfgA each iteration, recomputing the
cross-outputs 2×4 more times with ABB1C/24 = 45 and ABB0C/14 = 30.

Consumers (whole-image census): the walk-side pair
`func_800289D8/func_80028B38` — func_800289D8 reads `lhu D_800ABB2C`
plus rec+0x00/0x02 (the §1 pair-reset cells) and the per-slot flag
`lh D_800AB30C[slot*2]`; the non-zero-flag arm (func_80028B38) scales
`lhu D_800ABB3C` and `lhu D_800ABB44` by `lhu D_800AB304[slot*2]`,
accumulates into s3/s6, tests rec+0x1E against 1 for the
0x1000/0x4000 direction swap, calls func_8002945C(flag, 0, slot), and
subtracts the scaled accumulation from rec+0x00 under the
`D_800ABAEC` bound. The div consumers `func_80029028` /
`func_80029100` compute `(lh D_800AC596 × lh D_800ABAEC) / lhu
D_800ABAFC` and `(lh D_800AC594 × lh D_800ABAF4) / lhu D_800ABB04`.
D_800AB304/AB30C are zero in the file and show only base-composition
loads (no visible writer in g3_jp) — runtime-seeded elsewhere or
genuinely zero (which would zero the scaled arm's contribution); their
writer is a new open. D_800ABDCC (read by func_800289D8) has ONE
writer: the sh at 0x800292F0 (inside the func_800292E8 region).

## 4. func_80026A24's tail and the rewind ladder's actions (the rewind
## lane's question, answered in place)

`func_80026A24(base, mask)` = clear, not test: `*base &= ~mask` (nor),
then a 4-iteration loop (stride 0xC) clearing `base + k*0xC + 0x10` for
k = 0..3 the same way — pass 121 §7's "per-slot mask test loop" phrasing
takes its erratum (it is a mask-CLEAR loop; and + sw, no test). The
rewind struct at D_800CFE24: +0x00 the accumulator word, +0x04 the
live-mask word (func_80026D6C's return, D_800CFE28), per-slot record
cells at +8/+0xC/+0x10 + k*0xC, +0x38 the post-ladder acc snapshot,
+0x3C/0x40/0x44 the per-slot +8/+0xC/+0x10 snapshots, +0x6C the OR
aggregate of all slot results; gp+0x8C (gp = 0x800AB26C, one setup site
0x80047F70) = the OR-history accumulator, gp+0x90 = the cue gate (must
be 1), gp+0x94 = 0x800AB300, the port-check's own flag cell (set and
cleared inside func_80026D6C; distinct from D_800ABAE4).

The five-check ladder then acts (all sequential, each re-reading the
acc): (acc&3)==3 → clear 3; (acc&0xC)==0xC → clear 0xC; (acc&0x30)==0x30
→ clear 0x30; (acc&0x30)!=0 → clear 0xF; (acc&1) → clear 0x30. THE
ACTIONS (the open's answer): after the ladder, `gp+0x8C |= acc`; then
**acc bit 0x10 AND gp+0x90 == 1 → func_80029FC0(0x37)** (cue 0x37),
**acc bit 0x20 AND gp+0x90 == 1 → func_80029FC0(0x35)** (cue 0x35).
Because the ladder clears complete 0x30 pairs first and the corner
test's set-bit is 0x4 (bit 2, not 4/5), the cues fire only for the
reader's high bits 0x10/0x20 surviving the ladder — a complete 0x30
pair, or any 0x30 bit alongside acc bit 0, cancels both cues. The
pair-reset context also gained its third caller: the walk's own arm
func_80023B30 writes the NEGATED pair (−lhu D_8016B004[·], lhu
D_8016AFF4[·]) through func_80027C28 (0x80023B68), alongside the
apply-tail reset (0x80023DA4) and the initializer (0x80026B90).

## 5. The dead-accessor census (g3_jp, whole image incl. data rows)

- `func_80026A0C` (gp+0x8C getter) and `func_80026A18` (gp+0x8C
  zeroer): 0 references each — the CELL is live (the rewind re-init
  reads/ORs gp+0x8C directly, lw/sw 0x8C($gp)), but both accessor
  FUNCTIONS are unreached, the same shape as pass 121's dead deflection
  getter.
- `func_80027E44` (the rec+0x24 getter): 0 references in g3_jp — and 0
  in g3_eu, g3org_jp, g3org_eu, sces_00269, slps_00270 — but EXACTLY 1
  caller in mainmenu_jp AND mainmenu_eu: the menus are the only
  revisions that read rec+0x24 back.
- `func_8002FFB8` (the movie-playback chain): 0 refs in g3_jp (pass
  121's bonus verdict stands). Its EU twin found by shape search at
  **g3_eu 0x8002FC48** (shape-identical, 16/16 words) — and IT also has
  0 references. No shape match in g3org_jp/g3org_eu/mainmenu_jp/
  mainmenu_eu/sces_00269/slps_00270: the chain exists only in the JP/EU
  game revisions and is dead in both.
- `func_80027B8C` (the scaled-pair publisher): exactly 1 caller per
  module in all eight — the initializer's per-slot loop. Its published
  cells are read by func_80029028/29100 only.
- `func_800715BC` (InitPAD glue) and `func_80071684` (restart glue):
  exactly 1 caller each — the initializer.

## 6. The preset cells' consumers (pass 121 §8's last open, classified)

`D_800ABF9C` (the preset flag, init 0 / preset-2 arm 1): 46 lui-pair
sites — 2 WRITE sites (0x80030844 inside func_80030838 = the pass 121
§4a initializer's preset-1 store, and 0x800308E0 inside the
func_800308E0 label = the preset-2 arm's own store; the label is inside
the same body — a spimdisasm fragment, matching §4a's two-preset
family) and 44 reads — 2 in func_800280A4.s (func_80029D64 at
0x80029D9C, func_80029F0C at 0x80029F24), 14 more in func_8002A2DC.s,
25 in func_80033C44.s, 3 in func_80044B4C.s — incl. the attract
hold-gate
reader pass 47 banked at func_80042A20). `D_800ABFFC` (init 1/preset-2
3): 4 write sites (both initializer arms, two cells each) + reads at
0x8002E5EC (func_8002E5A4 — the menu's 0x50/0x55 clear-block function
per pass 121 §5's site list) and 0x8003E388 (func_8003E388). `D_800ABE34`
(init 0x1EA/preset-2 0x1A4): writes at 0x80030970 (sh) and 0x8003097C
(sw — §4a's common tail); reads at 0x800242DC (INSIDE the apply block's
init-chain function func_80024224 — the boot chain reads the companion
value immediately after the apply), and 0x8002DCD0/2ED38/2EE1C (the
menu band, lw).

## 7. The origin-pair identity chain (new: the corner-test bounds'
## provenance)

`GsSetOrign(x, y)` (yaml row [0x8260], runtime 0x80027A60) is a 2-store
setter: `sh a0 → D_800ABAEC`, `sh a1 → D_800ABAF4`, return. The adjacent
row pinned `SpuGetReverbModeDepth` (func_80027A40) is in fact the
READ-BACK twin: `0(a0) = lhu D_800ABAEC; 0(a1) = lhu D_800ABAF4` —
nothing reverb about it; the woven-era SDK pin on that row is WRONG for
the body (owner-lane naming call, flagged, not touched). Chain: the
config initializer seeds the preset origin pair D_800AC3A4/AC3AC (§4a's
"bounds" cells = 0xB32/0x12A9 for preset 1); the apply head calls
GsSetOrign(lh D_800AC3A4, lh D_800AC3AC) each module load (pass 121 §3
item 1 — its "bounds setter func_80027A60" takes its identity erratum:
that callee is the SDK GsSetOrign); the initializer also sets (500,500)
first; the corner test then compares |stick pair| against the LIVE
origin cells D_800ABAEC/ABAF4 (pass 121 §7's bound lh's) — the corner
gesture is calibrated against the drawing origin, whose magnitude comes
from the calibration preset. Pass 119 §6's field-applier story and pass
121's "bounds" language therefore resolve to: the config band holds the
drawing-origin presets; "bounds" was the origin pair all along.

## 8. The eight-module revision-twin map

Method: the ten leaf appliers compared word-by-word at the
getter-twin deltas (pass 121 §1's table) with immediates masked
(`scripts/pass122_twins.py`); the revision-local drivers located by
shape search with a 12-word anchor (`scripts/pass122_locate.py`).

Leaf appliers (step-row, scaled-pair publisher, pair reset, selector,
rec+0x1A/0x20/0x22/0x24/0x38, cfg A/B): present at the delta in ALL
EIGHT modules, shape-identical except the data-base immediates — the
only diffs are the record-base/state-block compositions. Per-module
bases (effective addresses):

| module | record base (jp 0x80165200) | state block (jp 0x800ABAFC) | initializer | apply-head call |
|---|---|---|---|---|
| g3_jp | 0x80165200 | 0x800ABAFC | 0x80026A80 | 0x80023DE8 |
| g3_eu | 0x8016532C | 0x800AC340 | 0x80026A5C | 0x80023E48 |
| g3org_jp | 0x80162EB4 | 0x800A89E0 | 0x80027728 | 0x800247C4 |
| g3org_eu | 0x80162FA4 | 0x800A91E8 | 0x800276BC | 0x800247DC |
| mainmenu_jp | 0x801680C8 | 0x800A9C54 | 0x80039B90 | 0x80024534 |
| mainmenu_eu | 0x801681E8 | 0x800AA48C | 0x80039B28 | 0x8002450C |
| sces_00269 | 0x80163304 | 0x800A60D0 | 0x80025C5C | 0x80021A30 |
| slps_00270 | 0x80163D80 | 0x800A6434 | 0x80025C34 | 0x800219D8 |

Initializer shape diffs vs g3_jp: g3_eu 19/186 (the closest revision);
g3org_jp/g3org_eu/mainmenu_jp/mainmenu_eu/sces/slps all 40/186 (the
later revision family; same 0x27BDFFC8 head in all seven). The rewind
re-init func_80026718 and the pad-check func_80026D6C are
revision-local: the mid-body anchor (the dispatcher-call block at
func_800267E4) matches ONLY in g3_eu (0x800267C0, shape-identical →
g3_eu's rewind re-init at 0x800266F4); the mask-clear func_80026A24 +
its loop func_80026A3C are SHAPE-IDENTICAL in all eight (g3_eu
0x80026A00/26A18, g3org_jp 0x800276CC/276E4, g3org_eu 0x80027660/27678,
mainmenu_jp 0x80036EB8/36ED0, mainmenu_eu 0x80036E58/36E70, sces
0x80025254/2526C, slps 0x8002522C/25244).

Caller-count pattern for the leaf set (jal census per module at the
delta): the four game modules are IDENTICAL — getter 0, publisher 1,
pair-reset 3, selector 3, rec+0x1A 1, rec+0x22 2, rec+0x20 2,
rec+0x38 2, cfgA 3, cfgB 3. The menus are richer (getter 1 — the menu
reads rec+0x24; pair-reset 4, selector 8, rec+0x1A 3, rec+0x22 3,
rec+0x20 3, rec+0x38 6, cfgA 4, cfgB 4). The boots are minimal
(selector 0, rec+0x1A 0 — no walk; pair-reset 1, rec+0x22/0x20/0x38 1,
cfgA/cfgB 2). The mask-clear's five-check ladder has 5 callers in the
game modules and boots, but 21 in mainmenu_jp/mainmenu_eu (the menu's
own mode machinery reuses the clear; its 16 extra sites are menu-lane
material).

## 9. Verified vs inferred; remaining opens

VERIFIED (byte/instruction level, payload re-reads): every §1 body incl.
both new neighbors; §2's full program incl. the InitPAD banner string
("PS-X Control PAD Driver  Ver 3.0" at 0x800AB230, fmt "%s\n"), the
restart glue's syscall sequence, every init literal (0xFF fills, the
3/5/7 z seeds, 0x7F/0x1E/0 seed values, the ±100 sign pattern, rec+0x42
= 0, D_800CFEF4 = 1); §3's twin arms incl. the sign asymmetry and the
gate sequence; §4's clear loop, struct map and both cue arms;
§5's zero-reference counts; §6's read/write classification with
enclosing rows; §7's two-store setter/getter pair; §8's shape-identity
and the full per-module table.

INFERRED (labeled): the InitPAD/restart-glue SDK identities (rest on the
banner string + the classic arg shape + the SysDeq/SysEnqIntRP/
ChangeClearRCnt sequence; not renamed); the cross-output semantics
being a "pivot + lead/lag" scheme (the arithmetic is exact, the
control intent is not decoded); the D_800AB304/AB30C gains being
runtime-seeded (zero in file, no g3_jp writer found — could be a
block-sweep writer composing a lower base).

REMAINING OPENS: rec+0x42's walk-side management (27 refs in the walk
row — the armed-effect word's per-slot lifecycle); the walk's
D_800CFF14/CFF24 word arrays' readers (6 refs each — walk lane);
D_800AB304/AB30C's writer (or the proof of permanent zero);
D_800ABDCC's writer body (func_800292E8 region); func_800279CC (2
callers: walk + rewind loop — rewind lane); the mainmenu's 16 extra
mask-clear sites and its rec+0x24 read (menu lane); the
SpuGetReverbModeDepth mis-pin (owner-lane naming call).

## Errata

- pass 121 §7: "func_80026A24 = acc &= ~mask + a per-slot mask test
  loop" → the loop is a mask-CLEAR (and + sw), not a test; cells
  base+0x10+k*0xC, k = 0..3.
- pass 121 §3 item 1: "the bounds setter func_80027A60" → the callee is
  the SDK GsSetOrign; the apply head sets the DRAWING ORIGIN from the
  config band, and the config band's "bounds" cells D_800AC3A4/AC3AC
  are the origin presets.
- pass 119 §6's applier glosses (+0x06/+0x1E/+0x26/+0x1A/+0x22/+0x20/
  +0x38) stand; §1 adds the kind==0 selector arm and the exact
  bounds/returns.
