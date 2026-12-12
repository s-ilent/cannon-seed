# R1 pass 64 — the render context decoded: D_8016AF20 is the
# DOUBLE-BUFFERED OT bank (2 entries x 0x14, selected by D_800ABA94 =
# GsGetActiveBuff): +0x0 = the OT log2 length 0xE written at boot
# (2^14 tags x 4 B = 64 KB — the two tag arrays D_800AC5C4 and
# D_800BC5C4 sit EXACTLY 0x10000 apart), +0x4 = the OT tag-array
# pointer, +0x8..+0x13 carry no direct game-side references
# (libgs-managed); the consumers: GsClearOt(0, 0, ctx) at frame start
# in func_80022F24 right after GsSetRefView2 + GsGetActiveBuff,
# GsDrawOt(ctx) at present in func_80023268 right after
# GsSwapDispBuff, GsSortSprite(sprite, ctx, out) throughout, the
# func_80024414(ctx, 1, 0x3C, 0x60) arm behind func_80025944(0xB),
# and the driver's context tail is SEVEN helpers now decoded as sprite
# stages (func_8002F200 = the mode-8 0x51+0x707 pair, func_8002F09C =
# the AC1CC-keyed +0x7D/-0x7D mirrored pair, func_8002EF84 = the fixed
# 0x700 two-copy pair; each passes ctx straight through as an opaque
# GsOT handle); plus the standalone mini-frame pump func_8002FBAC and
# a SIBLING node table at D_800ABBE4 (the func_8002F368 walker)

Date: 2026-12-13 (window cron-202612130610, job 540513's thirty-second
fire, third item). Scope: g3_jp the 0x14-stride context bank
D_8016AF20 (full reference set incl. the boot writer at 0x80024280),
the frame-start/present pair (func_80022F24's GsClearOt,
func_80023268's GsDrawOt), the driver's seven context-taking tail
helpers (func_8002F200/2F660/2EF14/232D0/2EF84/2F09C/2DABC — the
first/third/fifth/sixth decoded here), the GsSortSprite call shape's
third argument, the standalone pump func_8002FBAC, and the D_800ABBE4
sibling table pointer. Docs only; zero source, YAML, asm or oracle
change; zero renames.

## The question this pass closes

Pass 61's next-question (1) / fire 31's Next (3): **the
render-context record's field map (D_8016AF20[ABA94], 0x14 bytes —
the OT pointer's position and the other three helpers' roles:
func_8002F200/232D0/2EF84's bodies)**, extended by pass 63's
discovery that the driver's tail holds SEVEN context calls, not five.

## 1. The bank: two 0x14-byte OT records, boot-written

D_8016AF20's direct references: the boot writer 0x80024280 (inside
the graphics-init function right after GsInitGraph + GsDefDispBuff —
the same band as the lane programmer's entry, pass 36), the
frame-start GsClearOt 0x80022F88, the driver's base load 0x80023028
(s0 = D_8016AF20), the present-side GsDrawOt 0x800232B4 and the
func_80024414 arm 0x80023330, the standalone pump 0x8002FBF4 and the
attract UI 0x8002FEA8. The boot writes (byte-verified):

- `ori v0, 0xE` -> **ctx[0]+0x0 = 0xE**; `v1 = D_800AC5C4` ->
  **ctx[0]+0x4 = D_800AC5C4**
- **ctx[1]+0x0 = 0xE** (at D_8016AF34); `v0 = D_800BC5C4` ->
  **ctx[1]+0x4 = D_800BC5C4**

The two tag arrays sit **exactly 0x10000 apart** — with 0xE read as
the OT's log2 length, an OT is 2^14 tags x 4 B = 64 KB, matching the
spacing exactly. Fields +0x8..+0x13 of each entry have ZERO direct
label references anywhere in the image: whatever libgs keeps there
(cursors/offsets) is managed exclusively inside the psyq calls. The
selector: every consumer computes `ctx = D_8016AF20 +
D_800ABA94*0x14` with ABA94 = GsGetActiveBuff() (pass 61's single
writer func_80022F24) — the classic double-buffer pair.

## 2. The frame loop's two poles

- **Frame start (func_80022F24)**: GsSetRefView2(D_800CC5C4) ->
  ABA94 = GsGetActiveBuff() -> the 15x-scaled arithmetic ->
  **GsClearOt(0, 0, ctx)** (both args zero — clear from the bottom) ->
  func_80025944(9)'s mode gate -> the AC164 store band (pass 61's
  writer context).
- **Present (func_80023268)**: func_8002343C -> **GsSwapDispBuff** ->
  func_8002AC04(D_8016AEA8, ABA94) (the St-channel double-buffer
  flip, pass 54's descriptor array) -> **GsDrawOt(ctx)**.

So the OT the helpers sorted into all frame is drawn at present and
cleared at the next frame's start, both via the SAME ctx value — the
bank is frame-coherent end to end.

## 3. GsSortSprite's third argument = the table's out word

Every GsSortSprite in the band is `GsSortSprite(sprite, ctx, a2)`;
where the sprite comes from the sprite table (pass 63), a2 = the
lookup's out word — `lw 0x60(sp)` = the node+0xC value (the table's
out column: 0/1/2/0xC/0xE per id group). In the staging renderer
func_8002EF14 the a2 = the staging record's +0x24 sort key (pass 61's
shape re-confirmed byte-for-byte: per staged record `lw a2, 0x24(s0)`,
GsSortSprite(record, ctx), stride 0x28). The third argument's runtime
meaning (an OT sub-slot? a libgs attribute?) is not decoded — the
VALUE provenance is verified.

## 4. The driver's context tail: the helpers decoded

All seven helpers receive ctx = D_8016AF20 + ABA94*0x14 and treat it
as an OPAQUE GsOT handle — none dereference its fields; each builds
one or two sprite packets (stack copies of a node descriptor with
patched halfwords) and GsSortSprites them:

- **func_8002F200** (helper 5): head gates on gp+0x108 (a boot latch —
  zeroed once at 0x8002F218, the gp+0x104 cell); body =
  func_80025944(8) gate -> builds the **0x51 sprite** on the stack
  (sh 0x51 @+0x38 = id? no — the patched cells: 0x51 @+0x0, 0x1F8
  @+0x2, 3 @+0x4, 1 @+0x6, clamped 0x51-0x7F pair at +0x8/+0xA/+0xC
  via the 0x110($gp) counter) -> resolves id **0x707** (the table's
  node 246) -> sorts both onto ctx (the 0x8002F2E8 lookup's copy at
  sp+0x48 + the stack sprite).
- **func_8002F09C** (helper 6): reads **D_800AC1CC** (the halfword the
  GAMEOVER arms zero — pass 62's func_80041D0C/422E8/428E8 context) as
  the lookup id; on hit, TWO copies of the node descriptor: copy A
  patched x = **-0x7D** (+0x4), attr words -0x8000 @+0x1C / 0x6000
  @+0x1E; copy B patched x = **+0x7D**, -0x8000 @+0x24 / 0x6000
  @+0x26 — a MIRRORED PAIR around the screen center — both
  GsSortSprite'd onto ctx with a2 = the out word.
- **func_8002EF84** (helper 7): resolves the FIXED id **0x700** (pass
  61's identity confirmed); two stack copies: copy A patches +0x6 =
  v0 (a computed halfword), +0x1C = -0x8000, +0x1E = 0x1000; copy B
  patches +0xC = 0, +0xE = 0x68, +0x24 = -0x8000, +0x26 = 0x1000;
  both sorted with a2 = the out word. The 0x68/-0x8000/0x1000 halfword
  family = the libgs attribute/x cells this band's sprites always
  carry.
- **func_8002F660** (helper 6 of pass 61's list — the TEXT consumer)
  and **func_8002EF14** (the staging renderer) and **func_800232D0**
  (helper 8): shapes re-verified unchanged (pass 61's record stands);
  func_800232D0 additionally = the **func_80024414(ctx, 1, 0x3C, 0x60)
  arm** behind func_80025944(0xB) == 1, with the func_8004803C format
  call (D_800200CC) between them — the mode-0xB overlay's numeric row
  on the same OT.
- **func_8002DABC** (helper 9, pass 63's discovery): the
  D_801439C4-staging descriptor copier with the D_800ABE34-scaled
  coordinates (decoded enough in pass 63 §5; full field decode still
  open).

## 5. Outside the driver: the pump and the sibling table

- **func_8002FBAC** = a standalone MINI-FRAME PUMP: GsClearOt(0, 0,
  ctx on its OWN ABA94 read) -> GsSortSprite(sp+0x10, ctx, s3) ->
  VSync(0) -> GsSwapDispBuff — one sprite per frame, no driver. The
  boot/attract-side loop that runs before (or instead of) the game
  driver; its caller chain is not traced here.
- **func_8002FDB8** = the attract UI (pass 39's card-band caller)
  reads the bank the same way (0x8002FEA8).
- **A SIBLING node table**: the function right after func_8002F200's
  tail (the func_8002F368 band) walks a table pointed at by
  **D_800ABBE4** with the SAME node shape as pass 63's array (id at
  +0x0, the -1 sentinel, the +0xC-relative payload walk). D_800ABBE4
  is a second pointer cell 8 bytes below D_800ABBE4's sibling
  D_800ABBEC — a parallel sprite/asset namespace whose base, id set
  and consumers are undecoded (next-window material).

## 6. Verified vs inferred

Verified (instruction-level): the boot writes 0x80024280-0x800242A8
(two 0xE lengths, two tag pointers, the 0x10000 spacing read off the
addresses); the frame-start GsClearOt(0, 0, ctx) and present
GsDrawOt(ctx) sites with the ABA94*0x14 arithmetic; the seven
helpers' ctx-opaque handling and each GsSortSprite's argument shape
(sprite, ctx, out); func_8002EF84's two patched copies byte-level
(the +0x6/+0x1C/+0x1E and +0xC/+0xE/+0x24/+0x26 halfword stores);
func_8002F09C's AC1CC read, its -0x7D/+0x7D mirrored x patches and
its two sorts; func_8002F200's gp-latch head, its 0x51 stack sprite
and its 0x707 lookup; func_8002EF14's +0x24 key re-read; func_800232D0's
func_80025944(0xB) gate, func_8004803C format call and
func_80024414(ctx, 1, 0x3C, 0x60) tail; the pump's four-call cycle;
the func_8002F368 band's D_800ABBE4 pointer read and sentinel shape.

Inferred (flagged): the libgs GsOT field-name mapping for +0x0/+0x4
(the observed length/tag-pointer pair and the 64 KB arithmetic are
verified; the psyq struct spelling is inferred from the 1995-10 SDK
era, not decoded from headers); the third GsSortSprite argument's
runtime semantics; the "+0x8..+0x13 libgs-managed" reading (zero
direct references is verified; "managed by the psyq calls" is
inference); the patch halfwords' screen meaning (0x68/-0x8000/0x1000/
0x6000 = attribute/x cells by shape, not by name); the pump's place
in the boot flow (its caller chain not traced); the sibling table's
identity (its walker's shape is verified; its base/id set are not).

## 7. Next specific questions

1. The D_800ABBE4 sibling table: its base (who sets the pointer), its
   node array's id set, and the func_8002F368 band's consumer — the
   second sprite namespace.
2. func_8002DABC's full decode: the D_801439C4 staging bank's field
   map and the D_800ABE34/D_800ABDDC scalers' meaning (the seventh
   helper's per-frame update).
3. The gp+0x104/0x108/0x110 latch-counter family (func_8002F200's
   boot latch, the 0x51-pair's clamp counter) — who sets the boot
   values and when the counter clamps.
4. The EU twin sweep (standing): the OT bank's boot writes at the EU
   VAs (expect the same 0xE/64KB pair at the EU tag addresses).
5. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
