# R1 pass 69 — the TIM parse chain: func_8002F9B0 = validate + upload +
# GsTIM_INFO copy-out; func_8002F838 = the general GsSPRITE builder from a
# TIM; the definitive 0x24-byte GsSPRITE field map (cross-checked at THREE
# independent builders); D_800CF134 = the FONT/Glyph TIM (three 64-entry
# glyph tables, 16/12/8 px, chars 0x20..0x5F); D_8014417C = the strip-bank
# TIM (three 8-strip tables); the glyph renderers func_80024D80/24E20/24EA4;
# the upload service pair func_8004BC1C/4B9F4 (indirect dispatch through
# D_80097528); the boot splash func_8002FB20 on the ROM TIM D_800773B0;
# caller census: func_8003003C and func_80024EA4 have ZERO direct callers

Date: 2026-12-13 (window cron-202612132210, job 540513's thirty-fourth
fire, first item). Scope: g3_jp the func_8002F9B0/func_8002F838 bodies in
asm/g3_jp/nonmatchings/func_8002A2DC.s (labels at 0x8002F838/0x8002F9B0
inside the 0x9910-byte carve), the func_80024A94/80024AD8/80024D80/
80024E20/80024EA4 cluster and the func_8002445C consumer in
asm/g3_jp/nonmatchings/func_80022AFC.s, the func_8003003C body in the
same mega-carve, the func_8004BC1C/func_8004B9F4 service bodies, the
boot-splash caller func_8002FB20, and the ROM data labels
D_800772F4/D_800773B0 in data_80071790.data.s. Docs only; zero source,
YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 68's next-question (1) / fire 33's Next (1): **func_8002F9B0's
parse layout — what the D_800CF134/D_8014417C targets receive — paired
with func_8002F838's descriptor build.**

## 1. func_8002F9B0(tim*, out) — validate, parse, upload, copy out

Full body verified (0xA4 bytes incl. the splat-split tail chunks):

- Prologue sp-0x40, ra@0x3C, s0@0x38; `s0 = a1` (the out pointer).
- **The magic gate:** `lw v1, 0x0(a0)`; `bne v1, 0x10` -> the bare
  epilogue (func_8002FA8C) — a pointer whose first word is not the TIM
  id 0x00000010 is silently ignored, the function just returns.
- `a0 += 4` (skip the magic) and `jal GsGetTimInfo(a0, a1 = sp+0x18)` —
  the psyq TIM walker fills a **GsTIM_INFO at sp+0x18** (0x1C bytes):
  `{u32 mode @+0x0; GsRECT rect @+0x4 (x,y,w,h halfwords); u32 *pixel
  @+0xC; GsRECT crect @+0x10; u32 *clut @+0x18}`.
- **The pixel upload is UNCONDITIONAL:** rect halfs (INFO+0x4..0xA) are
  copied to a local GsRECT at sp+0x10 and
  `func_8004BC1C(sp+0x10, INFO.pixel)` runs first.
- **The CLUT upload is gated on TIM mode bit 3:** `lw INFO.mode; srl 3;
  andi 1` — if set, the crect halfs (INFO+0x10..0x16) go to the same
  local rect and `func_8004BC1C(sp+0x10, INFO.clut)` runs. (Bit 3 of
  the TIM flags word = "CLUT present" — the standard TIM semantic.)
- After each upload: `jal func_8004B9F4(0)`.
- **The copy-out tail (func_8002FA54):** seven words sp+0x18..0x30
  (mode, rect.x/y, rect.w/h, pixel, crect.x/y, crect.w/h, clut) are
  stored to s0+0x0..0x18 — **the out target receives the FULL
  GsTIM_INFO (0x1C bytes)**, whatever the caller points at it.

So D_800CF134 and D_8014417C are both **GsTIM_INFO (0x1C-byte)
structures** after their loads.

## 2. func_8002F838(out_desc, tim*) — the general GsSPRITE builder

Full body verified (0x174 bytes with the splat-split arms):

- `s0 = a0` (the out descriptor); `func_8002F9B0(a1, sp+0x10)` — the
  local GsTIM_INFO lands at sp+0x10.
- `GetTPage(INFO.mode, 0, rect.x, rect.y)` — note the RAW mode word is
  passed as the tp argument (no pre-mask in the caller).
- Attribute word: `sw (INFO.mode & 3) << 24 -> +0x0` — only the two
  color-mode bits are set; x = y = 0 (+0x4/+0x6 zeroed).
- **The width conversion dispatch on (mode & 3):** pmode 0 (4-bit) ->
  w = rect.w << 2; pmode 1 (8-bit) -> w = rect.w << 1; pmode 2 (16-bit)
  -> w = rect.w as-is; pmode 3 -> `printf(D_80020B2C)` (the unknown-
  format warning) and w = 0. rect.w is in 16-bit units, so the shift
  converts to texels. The u byte (below) is scaled by the same factor.
- u byte (+0x0E) = `rect.x - ((rect.x < 0 ? rect.x + 0x3F : rect.x) &
  0xC0)` (the page-relative x, i.e. rect.x & 0x3F for the normal
  non-negative case); v byte (+0x0F) = a raw byte store of rect.y (the
  y < 0 `+0xFF` rounding adjust writes v1 which is never consumed —
  dead code; the byte store truncates to y & 0xFF anyway).
- +0x0C = the GetTPage result (s1); +0x10/+0x12 = crect.x/crect.y (the
  CLUT rect position); +0x14/+0x15/+0x16 = 0x80/0x80/0x80 (the neutral
  RGB triple); +0x18 = w >> 1; +0x1A = rect.h >> 1; +0x1C/+0x1E =
  0x1000/0x1000 (the 4096 fixed-point scale = 1.0); +0x20 = 0 (the
  null link word). Nothing at +0x22/+0x23 is written — the 0x24-byte
  descriptor is fully covered otherwise.

## 3. The definitive 0x24-byte GsSPRITE field map

Three independent builders agree, so the map is banked as the
campaign's reference (pass 63's ROM sprite table stride 0x34 = this
0x24 descriptor + a 0x10 tail; pass 67's staging copies are 0x24):

```
+0x00 u32 attribute   = (pixel mode & 3) << 24   (or 0 in the table builds)
+0x04 s16 x           = 0 at build; the SCREEN x (mutated in place by the
                        glyph renderer, see §5)
+0x06 s16 y           = 0 at build; the SCREEN y (same)
+0x08 u16 w           = texel width (mode-converted from the TIM rect,
                        or the cell size 0x10/0xC/0x8 in the glyph tables)
+0x0A u16 h           = texel height
+0x0C s16             = the GetTPage result (the tpage value)
+0x0E u8  u           = the page-relative u (rect.x & 0x3F, or the tiled
                        cell offset in the tables)
+0x0F u8  v           = the page-relative v (rect.y & 0xFF)
+0x10 u16             = crect.x (the CLUT rect x)
+0x12 u16             = crect.y (the CLUT rect y)
+0x14 u8 b            = 0x80
+0x15 u8 g            = 0x80
+0x16 u8 r            = 0x80
+0x18 u16             = w >> 1
+0x1A u16             = h >> 1
+0x1C u16             = 0x1000 (scale_x, 4096 = 1.0)
+0x1E u16             = 0x1000 (scale_y)
+0x20 u32 link        = 0
```

The psyq GsSPRITE correspondence for the name-bearing fields
(x/y/w/h/attribute/RGB/scale/link) is solid; the semantic labels for
+0x0C/+0x0E/+0x0F/+0x10/+0x12 are derived from what the three builders
store there (tpage / u / v / clut-x / clut-y), not quoted from a
header — flagged as such.

## 4. The upload service pair func_8004BC1C / func_8004B9F4

Both bodies verified (they are the VRAM-touch layer under every
func_8002F9B0 parse):

- **func_8004BC1C(rect, data):** first `func_8004BA60(D_80021844, rect)`
  — a tag/trace call with a ROM string; then the indirect dispatch:
  `v0 = *(u32*)D_80097528` (the service struct pointer), `a0 = *(v0+0x20)`
  (the context), `v0 = *(v0+0x8)` (the function pointer), `jalr` with
  `a2 = 0x8`, `a3 = data`. The 0x8 is the operation code of the
  dispatch (the upload op in this service table's numbering).
- **func_8004B9F4(a0):** reads the byte flag D_80097532; if it is >= 2
  an extra indirect call through D_8009752C's struct (a1 = a0) runs
  first; then UNCONDITIONALLY `(*(D_80097528 struct)+0x3C)(a0)`. With
  a0 = 0 from func_8002F9B0 this is the post-upload service call.
- The service struct at D_80097528 (+0x8 fn, +0x20 ctx, +0x3C fn) and
  the sibling at D_8009752C, plus the state byte D_80097532, are the
  game's virtualized GPU-service layer — identity beyond the observed
  dispatch shape is NOT claimed here.

## 5. D_800CF134 = the FONT/Glyph system (func_80024AD8 cluster)

**func_80024AD8(asset id)** — full body verified:

1. `func_80024910(id)` -> the record; `D_800ABACC = record` (the cache
   cell, pass 68); NULL -> bare return.
2. `func_8002F9B0(record, D_800CF134)` — parse + upload into the
   GsTIM_INFO at D_800CF134.
3. `t4 = GetTPage(D_800CF134.mode, 0, lh D_800CF138, lh D_800CF13A) &
   0xFFFF` — one shared tpage from the TIM's rect.x/rect.y.
4. THREE build loops, 0x40 (64) iterations each, entry stride 0x24,
   each entry built exactly per the §3 map with attribute = 0,
   x = y = 0, shared tpage (t4), shared CLUT position (lh D_800CF144 /
   lh D_800CF146 = the parsed INFO's crect.x/crect.y — D_800CF144 =
   D_800CF134 + 0x10), RGB 0x80 triple, 0x1000 scales, null link:

   - **D_800CD634** — the 16px table: w/h = 0x10/0x10; u byte =
     `(i & 0xF) << 4` (0..0xF0, 16 cells per row); v byte =
     `(i >> 4) << 4` (rows 0/16/32/48) — a 256x64 cell grid.
   - **D_800CDF34** — the 12px table: w/h = 0xC/0xC; same u tiling
     (16-texel pitch); v byte = `(i >> 4) << 4 + 0x40` (rows 64..112,
     immediately below the 16px rows).
   - **D_800CE834** — the 8px table: w/h = 0x8/0x8; u byte =
     `(i & 0x1F) << 3` (32 cells per row); v byte = `(i >> 5) << 5 +
     0x80` (rows 128/160).

   The rounding helper chunks (func_80024B54/B60/24C10/24C1C/24CD4/
   24CE0) implement the (i + n-1) >> k << k ceil-and-mask around the
   negative-i guard; the negative paths are unreachable for i >= 0 but
   the compiler emitted them through the shared tail structure.

   The three tables sit CONSECUTIVELY in RAM (D_800CD634 + 64*0x24 =
   0x800CF334; D_800CDF34 starts at 0x800CDF34; D_800CE834 follows at
   0x800CE834) — an index beyond 63 in one table walks into the next.

**func_80024D80(char, x, y, ot, size@0x28(sp))** — the glyph renderer,
full body verified:

- Size dispatch on the FIFTH argument: `< 0xD` -> the 8px table
  (D_800CE834); `== 0xC` -> the 12px table (D_800CDF34); `== 0x10` ->
  the 16px table (D_800CD634). (0xC is tested first, so the 8px arm
  effectively serves sizes 0..0xB.)
- `a0 += 0xE0` in a delay slot, then `index = (char + 0xE0) & 0xFF` —
  chars 0x20..0x5F (ASCII space..underscore) map to indices 0..63.
  Chars outside that band wrap or run past the 64-entry table (into
  the next table, see above).
- entry = table + index * 0x24; **the entry's own +0x4/+0x6 are
  OVERWRITTEN with x/y** (the screen position — the table is mutated
  per draw; sequential text is safe, concurrent same-index glyphs are
  not), then `GsSortSprite(entry, ot, 0)`.

**The string draws** — both verified:

- **func_80024E20(str, x, y, ot, size@0x40(sp))**: per char,
  func_80024D80(char, x, y, ot, size); advance = size + 1 per char
  (1px letter-spacing on top of the cell size).
- **func_80024EA4(str, x, y, ot, size@0x40(sp))**: identical except
  advance = size + 2. ZERO callers (named or raw word 0x0C0093A9) —
  dead in-tree.

**The consumer:** the driver's text block renderer func_8002445C
(func_80022AFC.s) is the only named func_80024E20 call site
(0x8002446C): it walks 0x100-stride string rows rooted at
D_800CC5E4, one func_80024E20 per row, y stepping 0x9 per row.

**func_80024A94** (splat label) = the pack-loader's shared re-parse
tail: `func_8002F9B0(*(D_800ABACC), D_800CF134)` — re-uploads and
re-parses the ALREADY-RESOLVED font record without re-resolving; the
loader arms reach it via bne at 0x80024A48 and j at 0x80024A68/0x80024A70.

## 6. D_8014417C = the strip-bank system (func_8003003C)

**func_8003003C(asset id a0, mode a1)** — full body verified:

1. `func_80024910(a0)` -> the record; `D_800ABBF4 = record` (the cache
   cell, pass 68); NULL -> bare return.
2. `func_8002F9B0(record, D_8014417C)` — parse + upload into the
   GsTIM_INFO at D_8014417C.
3. `t9 = GetTPage(D_8014417C.mode, 0, lh D_80144180, lh D_80144182) &
   0xFFFF`.
4. Mode dispatch (delay-slot constants make t2 = 0x8 for every path):
   - mode 0 -> table **D_80143B94**: 8 strips, w = 0x100 (256), h =
     0x20 (32), u = 0, v = 0 stepping +0x20 per strip.
   - mode 1 -> table **D_80143DD4**: identical geometry (8 x 256x32,
     v step 32).
   - mode 2 -> table **D_8014405C**: 8 strips, w = 0x50 (80), h = 0x10
     (16), u = 0, v base = `rect.y & 0xFF` (from the parsed TIM's own
     rect!), v step 0x10.
   - mode >= 3 falls THROUGH into the mode-0 arm (the mode-0 target is
     the sequential fall-through of the dispatch chain) — a default
     arm, not a separate table.
   The shared loop (func_80030140/func_80030168) fills each 0x24 entry
   per the §3 map with the strip's own w/h (t1/a3), shared tpage (t9),
   CLUT position from D_8014418C/D_8014418E (= D_8014417C + 0x10, the
   parsed crect), RGB 0x80, halves, 0x1000 scales, null link; u stays
   constant (s1 = 0) and v accumulates t0 per entry.
5. The `w == 0` path (func_800301D0/func_800301E0) is statically DEAD:
   t2 = 0x8 on every dispatch path, so the beqz at 0x80030140 never
   takes it. (The path's bounded spin loop and the half-stride second
   loop at func_80030214 are unreachable as emitted.)

**func_8003003C has ZERO direct callers in the g3_jp tree** — no named
jal and no raw word 0x0C00C00F anywhere in the module. The strip-bank
system is either vestigial in this revision or reached through an
indirect dispatch not yet censused; open question (§8.3).

## 7. The boot splash func_8002FB20

Verified: `func_8002F838(sp+0x10, D_800773B0)` — the descriptor source
is a ROM-EMBEDDED TIM (dlabel D_800773B0: magic 0x00000010, flags
0x8, CLUT rect {0x60, 0x1E0, 16, 16} — a 16x16 CLUT at (96, 480));
`sh 0x3C -> +0x16` patches the descriptor's v byte to 0x3C after the
build (the splash shifts the texture row); the s0 == 0/1 arms pick
the VSync(16)/VSync(0) pacing and the GsGetActiveBuff render loop
(Ot work at D_8014773C + 57600*buff, clear + sort + swap + draw).
Called only via the RAW words 0x0C00BEC8 at 0x800224FC and 0x80022714
in the boot row — the same launcher pattern pass 68 banked for the
pack loads. The sibling ROM table D_800772F4 ({short, short} pairs,
-1-terminated) is walked by func_8002FA9C — which has ZERO direct
callers — flagged as dead in-tree.

## 8. Verified vs inferred

Verified (instruction-level): func_8002F9B0's magic gate, the
GsGetTimInfo call shape, the unconditional pixel upload, the mode-bit-3
CLUT gate, the seven-word copy-out; func_8002F838's GetTPage args, the
attribute construction, the pmode width-conversion dispatch incl. the
printf arm, the u/v byte computations, every remaining store; the
§3 field map at all three builders; both service bodies' dispatch
mechanics; func_80024AD8's resolver->cache->parse->tpage flow and all
three build loops' tiling math and constants; func_80024D80's size
dispatch, the +0xE0 index shift, the in-place x/y mutation and the
GsSortSprite shape; both string draws and their advances; the driver
consumer's row walk; func_8003003C's dispatch constants, per-arm
tables and geometries, the fall-through default and the dead w==0
path; the boot splash's ROM TIM source, the +0x16 patch, the raw-word
call sites; the zero-caller results for func_8003003C (raw 0x0C00C00F),
func_80024EA4 (raw 0x0C0093A9) and func_8002FA9C (raw 0x0C00BEA7).

Inferred (flagged): the GsTIM_INFO struct LAYOUT beyond the read
offsets (the field names mode/rect/pixel/crect/clut follow the psyq
convention — the offsets themselves are what the code does); the
GsSPRITE name correspondence for +0x0C/+0x0E/+0x0F/+0x10/+0x12
(derived from three builders' consistent behavior, not from a
header); the service struct's identity (fn/ctx/flag roles observed,
not named); the font asset id passed to func_80024AD8 by the boot row
(the arg crosses the raw-word boundary); whether any indirect dispatch
reaches func_8003003C; the strip tables' consumers (none censused
this pass); the glyph tables' behavior for chars outside 0x20..0x5F
(the index arithmetic allows the wrap/past-the-end reads but no
such call site was traced).

## 9. Next specific questions

1. The strip tables' consumers (who reads D_80143B94/D_80143DD4/
   D_8014405C — the D_800ABBF4 cache's readers) and, if nobody does,
   whether func_8003003C is vestigial in this revision.
2. The driver text renderer's full block (func_80024414/8002445C — the
   D_800CC5E4 row structure, the row count, the size argument's value,
   and who fills the text rows) — the glyph system's caller side.
3. func_80024F28's body (the runtime upload behind func_800250B0, its
   D_800CF154 target) — pass 68's next-question (2), still open.
4. The service struct at D_80097528 (+0x8/+0x20/+0x3C functions, the
   D_80097532 flag, the D_80021844/D_80021800 tag strings) — name the
   virtualized GPU-service layer.
5. The EU twin sweep (the standing item): the g3_eu driver carve
   func_80022B5C.s carries the same cluster at shifted VAs (its own
   func_80024AD8 labels) — verify the tiling constants and the
   advance/size conventions match.
6. The boot splash's render loop constants (D_8014773C + 57600*buff vs
   the main bank's 0x10000 stride at D_8016AF20 — a separate tag/OT
   setup worth one paragraph when the splash lane opens).
