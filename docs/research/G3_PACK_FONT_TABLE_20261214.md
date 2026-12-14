# R1 pass 74 — the pack-font table: func_80024F28 = the glyph sprite-array
# builder (round rect.x to a 0x40 multiple and rect.y to 0x100, one
# GetTPage(mode, 0, rx, ry), then cols x rows 0x24-byte GsSPRITES with
# attribute (mode&3)<<24, u = rx + col*w, v = ry + row*h, the info's crect
# at +0x10/+0x12, RGB 0x80x3, w>>1/h>>1, scales 0x1000, link 0 — the FOURTH
# independent confirmation of pass 69's definitive GsSPRITE field map);
# func_800250B0(id) = the pack-font loader (func_80024910 resolve ->
# func_8002F9B0 parse -> the build into D_800CF154 with w = 0xC, h = 8,
# cols = 0x10, rows = 4 = 64 glyphs of 12x8); the boot rows wire it
# (JP: func_80024AD8(0x4D) at 0x80022514 then func_800250B0(0x4E) at
# 0x8002251C; EU: ids 0 and 1 at 0x80022548/50 into func_80024B38/
# func_8002508C); D_800CF154 (EU D_800CF9A4, +0x850) is the pack-font
# GLYPH TABLE parallel to the ROM font's three tables, rendered by
# func_80025108 (the (c+0xE0)&0xFF law with a 0x40 bound and NO size
# dispatch) and drawn by the left/centered string pair func_8002515C/
# func_800251EC (explicit pitch; the centered one's sole caller =
# func_8002F6A4 in the movie band, pitch 0xC)

Date: 2026-12-14 (window cron-202612141410, job 540513's thirty-sixth
fire, second item). Scope: g3_jp's func_80024F28/80024F78/80024F9C/
80024FE8/80024FFC/80025074/80025084 (the builder), func_800250B0/800250F8
(the loader), func_80024AD8 and its loop pieces (the ROM-font builder,
for the contrast), func_80024D80/80024DB0/80024DC8/80024DE4/80024DF8
(the ROM renderer's dispatch), func_80025108/8002514C (the pack
renderer), func_8002515C/800251EC/8002519C/80025250 (the string pair),
the boot rows in data_80022878.data.s (JP) and data_80022A18.data.s (EU),
and the EU twins in func_80022B5C.s (loader func_8002508C, builder
func_80024F04, resolver func_80024970, parse func_8002F640, target
D_800CF9A4). Docs only; zero source, YAML, asm or oracle change; zero
renames.

## The question this pass closes

Pass 68's still-open next-question (5) (carried through fires 33/34/35):
func_80024F28's body — the runtime upload behind func_800250B0, its
D_800CF154 target.

## 1. func_80024F28 — the glyph sprite-array builder

Signature (all six arguments instruction-verified): `func_80024F28(dst
a0, GsTIM_INFO a1, w a2, h a3, cols stack0, rows stack1)` — the 5th/6th
arguments ride the caller's stack (the callee frame is -0x48: s5 = lw
0x58($sp) = caller sp+0x10 = cols; s7 = lw 0x5C($sp) = caller sp+0x14 =
rows).

Body:

1. `a2 = lh info+0x4` (the GsTIM_INFO's rect.x — pass 69's {mode@0,
   rect@4, pixel@C, crect@10, clut@18} map), rounded DOWN to a 0x40
   multiple (the +0x3F / sra 6 / sll 6 / subu ladder) → s3 = rx.
2. `a3 = lh info+0x6` (rect.y), rounded DOWN to a 0x100 multiple (the
   +0xFF / sra 8 / sll 8 / subu ladder) → s4 = ry.
3. `GetTPage(lw info+0x0 (the mode), 0, rx, ry)` — the same
   raw-mode-word form pass 69 banked for func_8002F838; t6 = result
   & 0xFFFF. `v1 = (lw info+0x0) & 3`; t5 = v1 << 24 — the (mode&3)<<24
   attribute law.
4. Guard: rows (s7) <= 0 → return. Then the OUTER loop over rows (t1 =
   0..s7-1), each row: t4 = t3 (the row's v), the inner loop over cols
   (a2 = 0..s5-1), a1 = t0 + 0x20 (the negative-offset write cursor),
   a3 = s3 (the u cursor).
5. The inner loop builds ONE 0x24-byte GsSPRITE per glyph (offsets from
   the t0 cursor): +0x00 = t5 (attribute, mode<<24); +0x04/+0x06 = 0
   (x/y); +0x08 = w (the arg); +0x0A = h; +0x0C = t6 (the tpage);
   +0x0E = sb a3 (the u byte = rx + col*w, advanced by w per column);
   +0x0F = sb t4 (the v byte = ry + row*h); +0x10 = lhu info+0x10
   (crect.x); +0x12 = lhu info+0x12 (crect.y); +0x14/+0x15/+0x16 =
   0x80/0x80/0x80 (t2); +0x18 = (w >> 1); +0x1A = (h >> 1) — both
   RELOADED from the sprite's own fields and shifted; +0x1C/+0x1E =
   0x1000 (t7, the scales); +0x20 = 0 (the link word). Then t0 += 0x24,
   a1 += 0x24, a3 += w, loop while col < cols.
6. The outer loop's delay slot: t3 += h (the next row's v).

This is the FOURTH independent builder confirming pass 69's definitive
0x24-byte GsSPRITE field map (after func_8002F838, the func_80024AD8
loops, and the func_8003003C loop) — the first one that varies w/h
by argument instead of constants.

## 2. func_800250B0 — the pack-font loader

`func_800250B0(id a0)`:

1. `func_80024910(id)` — pass 68's pack resolver (the D_800AB2C0 pool,
   pool + align(table[id]), -1 sentinel → pool+0). Returns the TIM
   pointer; 0 → the bare return (func_800250F8).
2. `func_8002F9B0(tim, sp+0x18)` — pass 69's TIM parse chain (the
   magic gate + GsGetTimInfo + the uploads + the seven-word GsTIM_INFO
   copy-out into sp+0x18).
3. `func_80024F28(D_800CF154, sp+0x18, w = 0xC, h = 8, cols = 0x10,
   rows = 4)` — 64 sprites (16 x 4) of 12 x 8 texels, 0x600 bytes, at
   D_800CF154.

## 3. The two font sets (ROM vs pack)

The boot rows wire BOTH loaders back to back (data_80022878.data.s):

- 0x80022514: raw word 0x0C0092B6 = `jal func_80024AD8`, delay slot
  0x3404004D = `ori a0, 0x4D` — the ROM font loads PACK ID 0x4D.
- 0x8002251C: raw word 0x0C00942C = `jal func_800250B0`, delay slot
  0x3404004E = `ori a0, 0x4E` — the pack font loads PACK ID 0x4E.

**The ROM font** (func_80024AD8(id), pass 69's chain re-confirmed):
func_80024910(id) → the TIM pointer cached to D_800ABACC →
func_8002F9B0 into the GsTIM_INFO at D_800CF134 → ONE GetTPage(mode,
0, lh D_800CF138, lh D_800CF13A) (the info's own rect.x/y — NOT
rounded here) → THREE 64-entry sprite arrays built with constant
tiling: 16px at D_800CD634 (w = h = 0x10, u = (i&0xF)<<4, v = i&0xF0,
scales 8/8), 12px at D_800CDF34 (w = h = 0xC, u = (i&0xF)<<4, v =
(i&0xF0) + 0x40, scales 6/6), 8px at D_800CE834 (w = h = 8); crect for
all three from D_800CF144/D_800CF146 (= D_800CF134+0x10/+0x12, the
shared info's crect). func_80024A94 = the shared re-parse tail
(the cached D_800ABACC re-parsed into D_800CF134).

**The pack font** (this pass): ONE 64-entry array at D_800CF154,
12 x 8 glyphs tiled at 12 x 8 pitch (u = rx + col*12, v = ry + row*8 —
rx/ry the 0x40/0x100-ROUNDED rect), crect from the pack TIM's own
info. The +0x40/+0x100 rounding mirrors func_8002F838's tpage
alignment law (pass 69) — the pack font's GetTPage lands on a tpage
boundary, the ROM font's takes the raw rect.

**The renderers**: the ROM side func_80024D80 dispatches by size
(<0xD → D_800CE834, ==0xC → D_800CDF34, ==0x10 → D_800CD634) with the
(c+0xE0)&0xFF index and in-place x/y mutation then GsSortSprite (pass
69's law, re-verified at func_80024DB0/DC8/DE4/DF8). The pack side
func_80025108(c, x, y, ot) = the SAME index law ((c+0xE0)&0xFF) with a
`sltiu 0x40` BOUND (chars outside 0x20..0x5F do not draw), entry =
D_800CF154 + idx*0x24, the entry's +0x4/+0x6 (x/y) mutated in place,
GsSortSprite(entry, ot, 0) — NO size dispatch: one fixed 12 x 8 table.

## 4. The string pair

- func_8002515C(str, x, y, ot, pitch): the LEFT-ALIGNED draw — walk
  the NUL-terminated string, func_80025108 per char, x += pitch (the
  5th stack argument read at lw 0x48($sp)).
- func_800251EC(str, x, y, ot, pitch): the CENTERED draw — strlen,
  x -= ((len-1) * pitch) >> 1 (the srl 31 addu sra rounding ladder),
  then the same loop.
- Callers: func_800251EC has exactly ONE caller — func_8002F6A4 in the
  movie band (func_8002A2DC.s), which sets the pitch s5 = 0xC (= the
  glyph width 12) and walks s0 = s2 + 6 (a script-record-string
  pointer) — the movie-band text path (the briefing/demo renderer).
  func_8002515C has ZERO direct callers in the tree (raw-word or
  module-swap callers are the open question).

## 5. The EU twins (all instruction-verified)

- Boot rows (data_80022A18.data.s): 0x80022548 = `jal func_80024B38`
  (the EU ROM-font loader twin) with delay slot `addu a0, zero, zero`
  = **pack id 0**; 0x80022550 = `jal func_8002508C` (the EU pack-font
  loader twin) with delay slot `ori a0, 0x1` = **pack id 1**. THE
  CROSS-REGION PACK-ID SPLIT: JP 0x4D/0x4E vs EU 0/1 — the two
  regions' pack tables (func_80024910 / func_80024970's offset tables
  inside the pack file) order the font TIMs differently; observed, the
  table derivation is the next question.
- EU loader func_8002508C: resolver func_80024970, parse func_8002F640
  (the movie-band text shift), builder func_80024F04 (JP -0x24), same
  argument set (w = 0xC, h = 8 delay slot, stack 0x10/4), target
  **D_800CF9A4** (JP D_800CF154 + 0x850 — the non-uniform sdata drift
  class pass 71 recorded past +0x844).
- The EU pack renderer reads D_800CF9A4 at 0x80025108/0x8002510C (the
  same index*0x24 + in-place x/y + GsSortSprite law).

## 6. Verified vs inferred

Verified (instruction level): the builder's full write ladder and both
rounding ladders; the GetTPage form; the loader's three-call chain and
argument constants (0xC/8/0x10/4); the boot rows' raw jals and delay-
slot ids in BOTH regions; the ROM font's three-table tiling constants
and shared crect source; the pack renderer's index law and 0x40 bound;
the string pair's alignment math; the sole caller of func_800251EC at
func_8002F6A4 with pitch 0xC; the EU twin set (func_8002508C/80024F04/
80024970/8002F640/D_800CF9A4).

Inferred (labeled): the pack ids 0x4D/0x4E vs 0/1 pointing at the two
regions' TIM.DAT ordering (the pack offset-table contents are not
decoded); the 12 x 8 glyph cell being the "12px" pack font's full cell
(the glyph BITMAPS are not inspected); func_8002F6A4's role as the
briefing/demo subtitle path (its script-record walk is not decoded);
the D_800CF154/D_800CF9A4 array extents (0x600 bytes = 64 x 0x24) vs
the neighboring ROM tables' 0x900 spacing (the gap's content is not
decoded).

## 7. Next specific questions

1. The pack offset tables (func_80024910's table[id] inside the
   D_800AB2C0 pool): entries 0x4D/0x4E (JP) and 0/1 (EU) — the pack
   file's on-disc layout and whether the two regions ship different
   TIM.DAT orderings.
2. func_8002F6A4 (the movie-band text renderer): the script-record
   walk (s0 = s2 + 6), the string source, and its func_8004471C/
   80044728 helpers — the briefing subtitles' full path.
3. func_8002515C's zero-caller census — raw-word or module-swap
   callers (the MAINMENU.EXE / GOURB_G3ORG.EXE siblings' question,
   fire 35's Next (6)).
4. The ROM tables' 0x900 spacing (D_800CD634 → D_800CDF34 →
   D_800CE834) vs the 0x600 needed for 64 x 0x24 — what fills the
   extra 0x300 (padding, a fourth row of reserved entries, or the
   arrays being larger than 64).
