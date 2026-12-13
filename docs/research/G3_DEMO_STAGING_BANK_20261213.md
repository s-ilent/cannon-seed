# R1 pass 67 — func_8002DABC decoded end to end: the demo-slot sprite
# staging renderer — gated on AC494 != 0 AND ABE74 != 0, it renders one
# perspective-scaled GsSPRITE per SET bit of the demo-request word, taking
# each slot's position triple from the stride-0x8C demo records' +0x6/+0xA/
# +0xE halfwords, rotating it by the D_8016AC34/AC36 sin/cos pair, parking
# {x, -y, z} into a per-slot 0x50-stride coordinate structure at
# D_801439C4+0x90, deriving the local-screen matrix, picking the sprite id
# i*4 + {0x101 phase<4 / 0x102 ABE74==1 / 0x100 otherwise} from pass 63's
# 0x100-0x10F block, copying the matched descriptor into the 0x24-stride
# staging area, applying the ABE34 perspective divide with the +/-0xF5 /
# +/-0x55 clamps, and GsSortSprite-ing with the caller's OT pointer; and
# ABE74's dual role is EXPLAINED — it is the demo-sprite stage selector
# (2 = walk/normal, 1 = destruction/HAKAI or demo start, 0 = off), the
# consumer this pass was looking for

Date: 2026-12-13 (window cron-202612131410, job 540513's thirty-third
fire, second item). Scope: g3_jp func_8002DABC and its seven tail
labels inside asm/g3_jp/nonmatchings/func_8002A2DC.s (plus the helper
labels func_800326A8 in the same file, func_80047DA0 in
func_80046C30.s, and the psyq-band func_80049CA4/func_80049D44), the
ABE74 writer set in func_80033C44.s, and the demo-start writer
func_80042F18's context. Docs only; zero source, YAML, asm or oracle
change; zero renames.

## The question this pass closes

Pass 64's next-question (2) / fire 32's Next (2): **func_8002DABC's
full decode — the D_801439C4 staging bank's field map + the
D_800ABE34 scalers**. Pass 63's completion note had already pinned the
call site (the per-tick driver's tail, 0x800230FC in
func_80022AFC.s/func_80022FE4's band, "resolves ids and copies
descriptors into the D_801439C4 staging bank with D_800ABE34-scaled
coordinates"); this pass decodes the whole body and corrects pass
64's phrasing (see the corrections section).

## 1. Gates, phase counter, argument

`func_8002DABC(a0)` — a0 is the caller's OT pointer, parked at
sp+0x60 by the first-gate's delay slot and used verbatim as
GsSortSprite's second argument per slot. One caller (0x800230FC, the
driver tail — pass 61/63's context).

Three gates, checked at entry:

1. `lh D_800AC494 != 0` — the attract gate (pass 46: armed to 1 by the
   step chunks, cleared by the resets). Zero -> straight to the
   epilogue func_8002DDFC.
2. `lh D_800ABE74 != 0` — the demo-sprite stage selector (see section
   5). Zero -> same exit.
3. The phase counter `D_800AB378` (gp+0x10C = D_800AB26C + 0x10C):
   increments EVERY call that passes gates 1-2, wraps 0..7 (`slti vs
   8`, reset to 0). Its phase half (counter < 4 vs >= 4) selects the
   sprite-id base (section 4).

## 2. The per-slot loop (i = 0..3 over the demo-request bits)

Cursor setup: s1 = s5 = D_801439C4 with stride 0x24 (the GsSPRITE
descriptor copy area), s0 = the same base with stride 0x50 (the
coordinate-structure area, fields at +0x90 relative), s4 = 0x90 with
stride 0x50 (the coordinate-structure base for GsGetLs), s2 = 0 with
stride 0x8C (the demo-record offset), s3 = 0 (the slot index).

Per slot i, gated on `D_800AC17C >> i & 1` (the four-bit demo-request
word — pass 53's cell; a CLEAR bit skips the slot entirely):

1. Read the slot's position triple from the stride-0x8C demo records
   at D_801474FC: `lh D_80147502 + i*0x8C` (= record + 0x6), `lh
   D_80147506 + i*0x8C` (= record + 0xA), `lh D_8014750A + i*0x8C`
   (= record + 0xE) into a 12-byte scratch vector. **Three new fields
   pinned on pass 53's record family: +0x6/+0xA/+0xE = the slot's
   x/y/z position halfwords.**
2. `jal func_800326A8(x*, y*, z*)` — the 2-D rotation helper
   (0x150 bytes): rotates the (x, y) pair by the sin/cos halfword
   pair at D_8016AC34/AC36 with the D_8016AC2E scale (mult/sra
   16/2*(a*b)>>16 form, three-plane composition), an in-place weave/
   sway of the triple around the origin. **The D_8016AC2E/AC34/AC36
   cells are the rotation's sin/cos/parameter triple (their writers
   are residue).**
3. `jal func_80047DA0(x*, y*, z*)` — the second-stage game helper
   (0x148 bytes, func_80046C30.s band; body flagged, not decoded this
   pass).
4. Park the (post-rotation) triple into the slot's coordinate
   structure: `sw zero -> coord+0x00` (the link word = NULL — the
   structure base = D_801439C4 + 0x90 + i*0x50, one 0x50-byte
   GsCOORDINATE2-shaped structure per slot) and the triple {x, -y, z}
   at coord+0x18/+0x1C/+0x20 (the matrix-translation area; **the y
   element is NEGATED in parking — the screen-y sign convention**).
5. `GsGetLs(coord_i, sp+0x10)` — derive the local-screen matrix;
   `jal func_80049CA4(ls)` — the psyq work-area guard (reads the
   D_800920E8 work counter, printf overflow at >= 0x280 prims);
   `jal func_8004A0E0(ls, {x,-y,z} halfwords, out sp+0x40)` — the
   vector transform; `jal func_80049D44` — psyq-band tail.
6. Pick the sprite id: `a0 = i*4 + base` where base = 0x101 when the
   phase counter < 4, 0x102 when `lh D_800ABE74 == 1`, else 0x100.
   **This is pass 63's "x*4+0x100" family — the ids 0x100..0x10F with
   out word 1 are exactly this machinery's id space.**
7. `jal func_8002F3D4(id, sp+0x5C)` — pass 63's sprite-table scan;
   returns the node; the out word lands at sp+0x5C.
8. Copy the node's 9-word GsSPRITE descriptor (0x24 bytes) into the
   staging area D_801439C4 + i*0x24 (an 8-word unrolled loop plus one
   tail word).
9. Perspective scale, only when the transform's z (sp+0x48) is
   NONZERO: `x' = x_out * D_800ABE34 / z`, `y' = y_out * D_800ABE34 /
   z` (mult + div, with the standard break-7/break-6 zero/overflow
   guards), then the clamps `x' in [-0xF5, +0xF5]` (245) and `y' in
   [-0x55, +0x55]` (85), then `sh x' -> record+0x4`, `sh y' ->
   record+0x6` — INSIDE the copied descriptor, the GsSPRITE x/y
   fields — and the FULL unclamped words are also published to
   **D_800ABF74 (x) and D_800ABF7C (y)**. When z == 0: skip the scale
   and sort with the descriptor's stored x/y (ROM-zero = 0,0 = the
   screen centre).
10. `GsSortSprite(sprite_copy_i, a0 = the caller's OT pointer, side =
    the out word at sp+0x5C)` — pass 63's out words (0/1/2/0xC/0xE)
    as the sort side, matching pass 61's reading of the queue-driven
    sorts.

Loop advance: s1 += 0x24, s5 += 0x24, s0 += 0x50, s4 += 0x50, s2 +=
0x8C, s3++; four iterations.

## 3. The D_801439C4 bank's field map (complete)

| offset | size | content |
|---|---|---|
| +0x00 + i*0x24 | 0x24 | slot i's GsSPRITE descriptor copy (attr @+0x0, screen x @+0x4, screen y @+0x6, w/h/tpage/rect from the table node) |
| +0x90 + i*0x50 | 0x50 | slot i's coordinate structure: link @+0x00 = NULL (zeroed every tick), translation triple {x, -y, z} @+0x18/+0x1C/+0x20 |
| +0x60($sp) | — | (stack) the caller's OT pointer, parked for GsSortSprite |

No other fields of the bank are touched by this function (the
+0x24..+0x8F and +0x1E0.. bands are untouched here — any further
consumers are residue). **D_800ABE34 = the perspective/focal scale
word** (the divide's multiplier, 32-bit lw); **D_800ABF74/ABF7C = the
published screen position pair** (full-width, unclamped, one write
per rendered slot per tick — their readers are residue).

## 4. Corrections this pass banks

- **Pass 64's "D_800ABE34/D_800ABDDC scalers" phrasing was half
  wrong:** D_800ABDDC is not a scaler — it is the VICTORY gate cell,
  fully decoded by pass 66 (zero at INIT_HASSHIN, one at VICTORY_INIT,
  -1 abort at func_8003B8D0, read by VICTORY_SET3). The only scale
  factor in func_8002DABC is D_800ABE34 (focal) plus the fixed +/-0xF5
  / +/-0x55 screen clamps.
- **Pass 47's ABE74 dual-role flag is resolved:** the "destruction-
  effect constant selector" reading and the "damper store" reading are
  the same cell seen from two sides — ABE74 is the demo-sprite STAGE
  SELECTOR consumed by func_8002DABC's gate and id-base selection
  (section 5).

## 5. The ABE74 stage selector (the consumer found)

The complete writer set (10 stores, values verified at every site):

| value | writers | meaning |
|---|---|---|
| 2 | WARP_CHU's advance path (0x800407CC, row 0 step 5); SPARK_BEFORE_INIT (0x80041988, row 8 step 1) | the walk/normal stage |
| 1 | func_80041B98's site (0x80041BC0, the SPARKBIT_HAKAI step, row 8 — pass 43's erratum site); func_80042F18's two sites (0x80042FA4/0x80043004, the demo-start writer, s0 = 1 from the func_80044738 jal's delay slot) | the destruction/HAKAI or demo-start stage |
| 0 | VICTORY_SET3 (0x80041D5C), a DEFEAT-row chunk (0x800421E8), a DEAD-row chunk (0x8004265C), both kill-alls (0x8004415C/0x800447E4) | off |

So func_8002DABC runs whenever the attract gate is armed AND a row has
armed the stage selector: during the rows' normal play ABE74 = 2 (ids
0x100/0x101 by phase half), during the SPARK row's HAKAI step and the
demo-start sequence ABE74 = 1 (ids 0x102 base), and the kill-alls plus
the outcome rows' chunks park it at 0 (the renderer exits at the
gate). The stage selector therefore directly re-keys the four demo
slots' sprite ids — the 0x102 id family is the destruction/HAKAI
variant of the same four slots.

## 6. Verified vs inferred

Verified (instruction-level): all three gates' cells and polarities;
the gp+0x10C phase counter's increment/wrap; the four-slot loop's
cursor strides (0x24/0x50/0x8C) and the AC17C bit test; the position
triple's record offsets (+0x6/+0xA/+0xE) against the D_801474FC base;
func_800326A8's rotation form and its sin/cos cells; the coord
structure's link-zero and translation parking (including the y
negation); the GsGetLs/func_80049CA4/func_8004A0E0/func_80049D44 call
shapes and func_80049CA4's work-area guard body; the id selection's
three-way base arithmetic (delay-slot placement verified); the
descriptor copy's exact 9-word extent; the ABE34 divide chain with
both break guards; the clamp bounds; the +0x4/+0x6 store targets
inside the copied descriptor; the ABF74/ABF7C publications; the
GsSortSprite argument wiring (OT = sp+0x60 = the parked a0, side =
sp+0x5C = the table out word); the ABE74 ten-site writer set with
values (func_80042F18's s0 = 1 traced to the 0x80042F40 delay slot).

Inferred (flagged): the GsCOORDINATE2 shape of the 0x50-byte
structures (the link/translation offsets match psyq's struct but the
rotation words are never written by this function — whoever
initialises them is residue); func_80047DA0's body (0x148 bytes,
second-stage transform, undecoded); func_8004A0E0's exact identity
(psyq-band, no glabel in the game tree — signature-shaped as a
vector-matrix transform); the "weave/sway" semantics of the rotation
(the cells' writers undecoded); the readers of ABF74/ABF7C; the
semantic of the phase counter's 0..7 cycle beyond the id-base split.

## 7. Next specific questions

1. D_8016AC2E/AC34/AC36's writers (the rotation's sin/cos/parameter
   triple — presumably one writer ticks them per frame; the wave
   source of the demo sprites' motion).
2. func_80047DA0's body (the second-stage transform of the same
   triple — 0x148 bytes in the func_80046C30.s band).
3. D_800ABF74/ABF7C's readers (the published screen pair — a HUD or
   tracker consumer expected).
4. The demo records' +0x6/+0xA/+0xE producers (who parks the positions
   into the stride-0x8C records — the fill chain func_80044294's
   eleven stores now have three more fields to account for).
5. The 0x50-byte coordinate structures' rotation words (who sets
   coord->matrix outside the translation — if nothing does, the slots
   render axis-aligned).
6. The EU twin sweep (standing): func_8002DABC's EU twin and the
   bank/record VAs.
7. When disc links return: the fresh-set FIRST re-provisions baselines/
   (disc_return's witnessed gates), then runbook Phase A/B, then Phase
   D in order per docs/DISC_RETURN_RUNBOOK.md (func_8006AF70
   owner-gated SKIP without the owner call).
