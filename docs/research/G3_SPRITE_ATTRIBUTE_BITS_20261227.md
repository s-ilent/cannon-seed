# G3 sprite attribute bits — the GsSortSprite consumption map, the mx/my
# pivot law, and the retail fate of the 0x40000000 flag (pass 148, 2026-12-27)

Window cron-202612272210 (job 540513 fire 69). Closes the worklog fire 68
Next (1): *the 0x40000000 bit's runtime semantic (no LIBGS.H macro; the
GsSPRITE attribute high bits' per-pixel meaning) + the mx/my = w>>1/h>>1
builder-side store semantics.*

HEADLINE (two closures and one boundary): **PSBANK is draw suppression** —
`GsSortSprite` tests the attribute word's sign bit FIRST
(`bltz $s1 → epilogue` @80065B80), so any template carrying 0x80000000 is
**never sorted at all**: the walker's unresolved-row arm (pass 147's
`s4 = 0x80000000` OR) produces templates that are inert by construction,
not merely unfetched. And **mx/my is the pivot** — subtracted from the
screen position on the fast path (`x + D_8018DC30 − mx`), the corner origin
on the transform path (`RotTransPers4` over
{−mx,−my}/{−mx+w,−my}/{−mx,−my+h}/{−mx+w,−my+h}), with rotation and scale
happening about it; the builder finisher stores **mx = w>>1, my = h>>1**
(`srl 1` + `sh` @80030620/28), so every walker-built template is
center-anchored and its (x,y) is the sprite's CENTER on screen. The
0x40000000 bit itself rides **into the packet command word's bit 25 on both
paths** (fast +0x08, slow +0x04, both via `srl 5` + `and 0x02000000`) — its
final GPU-side meaning lives behind the indirected draw walk
(`GsDrawOt → func_8005FDA4 → jalr *(D_800B55B0)+8`), which this pass
deliberately leaves open as the next decode target. Combined with pass
147's ownership verdict the flag stays doubly moot on retail: the 52
flagged-key templates are never fetched, and the PSBANK templates are
never sorted.

Read-only; 100 byte-verified facts in
`scripts/pass148_sprite_attribute_bits.py` (tags A–H, exit 0). No C/asm/yaml
edits; no renames; no match claim changed.

## 1. The routine and the struct (tag A)

`GsSortSprite(sprite, ot, side)` = libgs, **0x4FC bytes** (splat size,
mainmenu_eu instance @0x80065B54). The GsSPRITE field map, derived from the
routine's own reads:

| offset | field | read as | used for |
|---|---|---|---|
| +0x00 | attribute | lw (`s1`) | the bit map below |
| +0x04 / +0x06 | x / y | lh | screen anchor (fast path) |
| +0x08 / +0x0A | w / h | lhu | zero-size guards; size word; uv extents |
| +0x0C | tpage param | lhu | only `& 0x1F` consumed (both paths) |
| +0x0E / +0x0F | u / v | **lbu** | the texture origin byte pair |
| +0x10 | tpage | lh | bits 4–9 → the packet tpage slots |
| +0x12 | brid | lh | `<< 22` into the packet |
| +0x14 / +0x15 / +0x16 | r / g / b | lbu | the command word's color |
| +0x18 / +0x1A | mx / my | lh | **the pivot** (see §5) |
| +0x1C / +0x1E | scalex / scaley | lw / lh | the 0x10001000 default word |
| +0x20 | rotated | lw | the rotation arm (see §6) |

0x24 bytes total — the template stride the getter consumers copy (pass
147's 0x24-byte copies).

## 2. The suppression law and the select law (tag B)

**Suppression**: `lw $s1, 0x0($s0)` then `bltz $s1, .L8006602C`
(@80065B78/80) — attribute bit31 set → straight to the epilogue. No packet,
no OT link, nothing. This is what PSBANK (0x80000000, LIBGS.H:23) *does* in
this libgs build. Two more guards follow: `w == 0` (@80065B90) and
`h == 0` (@80065BA0) both skip.

**Select law** (@80065BA8..80065BE8): the fast path is taken iff

```
bit27 (0x08000000) is set
OR ( lw 0x1C(s0) == 0x10001000          # scalex = scaley = 0x1000 = 1.0
     AND lw 0x20(s0) == 0                # rotated == 0
     AND (attr & 0x00C00000) == 0 )      # the flip pair clear
```

The 0x10001000 sentinel is the **both-scales-1.0 word** in psyq fixed
point — verified at the source: the builder finisher stores 0x1000 at
+0x1C and +0x1E (`ori $v0, $zero, 0x1000` @80030630), whose little-endian
word is exactly 0x10001000. Bits 22/23 (0x00C00000) are the uv-flip pair
(§4) and they force the transform path; bit27 is a force-fast override.

## 3. The fast path (tag C)

No camera transform at all. The screen position is built directly:

```
t0 = x + D_8018DC30 - mx      # lh 0x4, add the offset, subu the pivot
t1 = y + D_8018DC34 - my      # lh 0x6, add the offset, subu the pivot
```

D_8018DC30/D_8018DC34 are exactly the cells `GsSetDrawBuffOffset` writes
(`sh $s1/$s0` @800733D8/E0) — the fast path honors the draw-buff offset.
The packet (a0 = the `_make_packet` cursor D_8018DA28):

| packet word | content |
|---|---|
| +0x04 | `0xE1000200` \| attr24,25<<7,8 (`srl 17`+`andi 0x180`) \| attr27,28<<5,6 (`srl 23`+`andi 0x60`) \| (GsSPRITE+0xC & 0x1F) |
| +0x08 | `0x64000000` \| **attr bit30 → bit25** (`srl 5`+`and 0x02000000` @80065C34/3C) \| attr bit6 → bit24 (`sll 18`+`and 0x01000000`) \| b<<16 \| g<<8 \| r |
| +0x0C | `(screen_x & 0xFFFF) \| (screen_y << 16)` |
| +0x10 | u \| v<<8 \| tpage[4:9]<<16 \| brid<<22 |
| +0x14 | w \| h<<16 — **no attribute bits**: the fast path `j`-umps to the join (@80065CF0) past the attr tail |

The `_make_packet` 4th argument **a3 = 5** (`ori $a3, $zero, 0x5`
@80065C88) — and `_make_packet` stores it into the tag word's **byte 3**
(`sb $s3, 0x3($s0)` @80066448): the OT link word is
{next_ptr[23:0], subtype[7:0]}, and byte 3 is the handler selector the
draw walk dispatches on.

## 4. The slow path — the transform and the flip pair (tag D)

The pivot-relative corners are built at sp+0x60..0x7F:

```
(-mx, -my), (-mx + w, -my), (-mx, -my + h), (-mx + w, -my + h)
```

(`negu` @80065E04/08; the corner stores @80065E0C..E68), the GTE
environment is prepared (`ReadGeomScreen` @80065DD0,
`SetTransMatrix` @80065DF0 on the matrix assembled from the D_8018DF0C
base ± scale ± the z rotation), and `RotTransPers4` runs
(@80065E94, the four SXY + flag outputs at sp+0x80..0x94). The packet:

| packet word | content |
|---|---|
| +0x04 | `0x2C000000` (the textured-flat-quad block) \| **attr bit30 → bit25** (the same `srl 5`+`and 0x02000000` @80065F24/2C) \| attr bit6 → bit24 \| r \| g<<8 \| b<<16 |
| +0x08 / +0x10 / +0x18 / +0x20 | the four SXY corners (sp+0x80/84/88/8C) |
| +0x0C | (uA \| vA<<8) \| tpage[4:9]<<16 \| brid<<22 — uv corner 1 |
| +0x14 | (uB \| vA<<8) \| (GsSPRITE+0xC & 0x1F)<<16 \| **the attribute tail** — uv corner 2 |
| +0x1C | (uA \| vB<<8) — uv corner 3 |
| +0x24 | (uB \| vB<<8) — uv corner 4 |

**The uv endpoint law** (attr bits 23/22, re-tested @80065E9C/EDC):

```
uA = bit23 ? u + w - 1 : u        uB = bit23 ? u : u + w - 1
vA = bit22 ? v + h - 1 : v        vB = bit22 ? v : v + h - 1
corners 1/2/3/4 = (uA,vA) / (uB,vA) / (uA,vB) / (uB,vB)
```

So **bit23 = the horizontal mirror** (the U endpoints swap between the
quad's left and right corners) and **bit22 = the vertical mirror** (the V
endpoints swap top/bottom) — and per the select law a flipped sprite
always takes the quad path. The attribute tail ORs bits 24/25 into
+0x14 bits 24/23 (`srl 1`+`and 0x01800000` @80065FF8/FC) and bits 28/29
into bits 21/22 (`srl 7`+`and 0x00600000` @80066008/0C) — note the slow
path forwards bit29, which the fast path drops. The `_make_packet`
subtype here = **9** (`ori $a3, $zero, 0x9` @80065FBC).

## 5. The pivot and the builder (tag E) — the mx/my closure

`GsSortSprite` consumes mx/my in both paths: subtracted from the screen
position (fast) and as the corner origin (slow) — rotation and scale
happen **about** it. The builder finisher (g3org_jp's walker band,
func_800305F8):

```
srl $v1, $v1, 1  → sh +0x18     # mx = w >> 1
srl $a0, $a0, 1  → sh +0x1A     # my = h >> 1
ori 0x1000 → sh +0x1C, sh +0x1E # scalex = scaley = 1.0
sw $zero, 0x20                  # rotated = 0
sb 0x80 × 3 (+0x14/15/16)       # r = g = b = neutral
```

**THE MX/MY SEMANTIC, CLOSED (fire 68 Next (1))**: mx/my = the sprite
pivot, and the builder stores mx = w>>1, my = h>>1 — every walker-built
template is center-pivoted, 1.0-scaled, unrotated and unflipped, so it
takes the fast select arm and lands with its **center** at
(x + drawbuff_offset, y + drawbuff_offset). The templates' (x,y) fields
are CENTER coordinates, not top-left coordinates.

The builder head (func_800304E0) sets the only attribute bits the builder
itself writes: `andi 3; sll 24; sw +0x0` — **attribute bits 24/25 = the
TIM color mode (mode & 3)**. That decodes the first half of the high-bit
forwarding map: the bpp mode rides into the packet (+0x04 bits 7/8 on the
fast path, +0x14 bits 24/23 on the slow path).

## 6. The rotation arm (tag F)

The fast-rotated arm (taken when the select predicate is nonzero only via
rotated ≠ 0 or a non-default scale, and bit27 forces fast only when set):
the rotated field is divided by 360 through the constant-division sequence
`mult $v1, $v0` (0xB60B60B7) / `mfhi` / `addu` / `sra 8` / sign fix
(@80065D60..8C) — **0xB60B60B7 = 2^40/360 + 1 unsigned; `mult` is signed,
so the operand is −1240768329 and the +v add-back reconstructs the
unsigned magic** — the script verifies q(v) = v/360 (truncating) over
0..3999 and the boundary values. The quotient lands in the z-angle slot
(sp+0x4C) of the {x@0, y@2, z@4} angle struct (x/y zeroed), which
`func_80066150` consumes: each angle is masked `& 0xFFF` (the 4096-unit
psyq angle convention), indexes `D_800B0470` one word per index
(`sll 2`), and each word packs **{low16 = sin, high16 = cos}**
(sll16/sra16 split vs sra16 @80066180/84/90); the matrix multiplies shift
`>> 12` (the 4096 fixed point). The base matrix comes from **D_8018DF0C**
— the same cell `Gssub_make_matrix` copies from (@80072664/70).

Retail reachability: the builder stores rotated = 0, walker 2 only ORs
the flags word into attribute (+0x00) and never touches +0x20, so
**every walker-built template takes the rotated == 0 arm and the
func_80066150 arm is unreachable for retail-built sprites**. (A consumer
that hand-set rotated would reach it; none exists on the getter paths.)

## 7. The retail cross-link (tag G)

Re-parsing the sprite table (g3org_jp `data_8006EC2C.data.s`, base
0x80070A38, 0x34 stride, 284 rows + the slot-381 sentinel): the rec+8
flags word takes **exactly two values over all 284 rows —
0x00000000 ×232 and 0x40000000 ×52** — bit30 is the ONLY high bit any
retail table row delivers, and it rides at fill time exactly as pass 147
banked (`lw $v1, -0x8($s0)` + `or $v0, $v0, $v1` @8002EC38/40; the
unresolved arms OR `s4 = 0x80000000` — `lui $s4, 0x8000` @8002EBDC —
@8002EC0C/28).

Putting pass 147 and this pass together:

- **PSBANK rows** (idx < 0 or the resolver miss): attribute 0x80000000 →
  `GsSortSprite`'s bltz → **never sorted, never drawn**. The unresolved
  rows are inert by construction, a stronger statement than "unfetched".
- **Flagged rows** (bit30): never FETCHED (pass 147's ownership verdict —
  no getter consumer reaches any flagged key). Had any consumer fetched
  one, bit30 would ride into the packet command word's **bit 25** on BOTH
  paths — the flag is not dropped anywhere between the table and the
  packet.

## 8. The mirror and the boundary (tag H)

Eight GsSortSprite instances across the carves (mainmenu_eu, g3org_eu,
g3org_jp, sces_00269 as standalone files; g3_eu inside
func_80051678.s, g3_jp inside func_80051D14.s, mainmenu_jp inside
func_80070998.s with splat-split islands — the compare collects by VA
range, not by label span; plus the shared carve's func_80036D90.s copy).
The normalized raw-encoding compare (addresses, %hi/%lo cells, branch/jal
targets and the lui/ori immediate *renderings* — spimdisasm renders the
same `lui` as `(0x10001000 >> 16)` or `(0x10000000 >> 16)` depending on
where the pairing ori sits — normalized to their raw halves) shows **8/8
identical instruction streams**: one libgs routine, eight linked copies.

The callee names differ per carve and are curation state, not encoding:
g3_eu curates the two matrix helpers as **ScaleMatrix@0x80049BC8 /
TransMatrix@0x80049BA4** at the same two call slots where other carves
carry raw func_ twins (mainmenu_eu's func_8005E0A4/func_8005E1C8); the
mainmenu_eu symbols file already curates ScaleMatrixL and SetTransMatrix,
so these two slots are the natural next curation candidates.

**The boundary**: the draw-side consumer is indirected — `GsDrawOt` is a
thin wrapper (`jal func_8005FDA4` @8007273C) over a dispatcher that loads
the pointer cell **D_800B55B0** and `jalr`s its +0x8 field
(@8005FDE8/FDFC). The GPU-side meaning of the packet command words
(0xE1000200-family tpage word + 0x64000000-family sprite word on the fast
path; the 0x2C000000 textured-quad word on the slow path) and of the
forwarded attribute bits (bit30 → packet bit25, the bpp mode, bits 27–29)
belongs to the subtype-5/9 handlers behind that pointer — the next pass's
decode target.

## 9. Next

1. The draw-walk handler decode: what the subtype-5 (fast sprite) and
   subtype-9 (textured quad) handlers do with the packet words —
   including the GPU-side meaning of the forwarded attribute bits (bit30 →
   packet bit25, bpp mode, bits 27–29) and the final primitive shapes.
2. The 30 unconsumed 0x7-band keys (0x701..0x706, 0x709..0x720) — the
   mode machine's runtime key spaces?
3. The twin list D_801520A8 (count gp+0x936, appender func_80041B48 with
   1 caller) — who consumes it.
4. The dest D_801506D8's renderer (the 0x28-stride records' sort walk) and
   D_800B89A8's readers.
5. fire 65's standing items: the trio-cell writers (D_801551B6+0x8Ck), the
   mode-machine gate contexts, the eu 13-step chain, the per-module
   encoding sweep, the 0x80022DF8 retitle (owner-relevant).
6. The ScaleMatrix/TransMatrix curation slots (mainmenu_eu
   func_8005E0A4/func_8005E1C8) — owner-lane candidates, not a grab.
7. Links return → fresh-set FIRST, then runbook Phase A/B (ladder CLOSED,
   C owner-gated).
8. The standing fresh-set request (day ~78 on the dead 2026-11-09 set).
9. Do-NOT-grab list unchanged (mainmenu_jp lane, shared names,
   owner-gated rows, parked lanes per WORK_QUEUE.md).
