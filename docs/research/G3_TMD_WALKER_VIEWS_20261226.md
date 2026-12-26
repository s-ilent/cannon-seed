# G3 TMD-walker views — the a0×0x34 resolution, the model/sprite dual
# tables, and the DAT offset-table resolver (pass 145, 2026-12-26)

Window cron-202612262210 (job 540513 fire 66). Closes the worklog fire 65
Next (1): *the TMD-walker 0x14 view + a0*12 offset semantics over the
0x34-stride blocks (func_8002EB84(0,0xBD)/func_8002EB84(0xBD,-1)).*

HEADLINE: the fire-65 "a0*12" was an intermediate, not the result — the
prologue encoding computes **a0 × 0x34**, i.e. a0 is a **record index**
into the 0x34-stride table. Walker 2 (func_8002EB84) is the init-time
**sprite-table filler** (two calls covering records [0,189) and [189,284)
= the whole 284-record table), walker 1 (0x8002EAE4) is the init-time
**model-table pointer mapper** (the first 64 records only — the table
continues 316 records past its -1 sentinel, unmapped by this walker).
Both tables are **region-invariant**: jp and eu are byte-equal over the
full model band (382 slots × 5 words) and the full sprite table (285
slots × key/idx/flags). The resolver func_800252D4 decodes as a **DAT
offset-table lookup**: the gp+0x54 block starts with one u32 word per
resource, each a byte offset with a 2-bit low tag; resolve = block +
(tag-stripped offset, signed-divide truncation).

Read-only; 82 byte-verified facts in `scripts/pass145_tmd_walker_views.py`
(tags A–H). No C/asm/yaml edits; no renames; no match claim changed.

## 1. Walker 2's a0 arithmetic — the record index

`func_8002EB84` prologue (g3org_jp, inside func_8002AF84.s):

```
8002EBA8  sll  v0, a0, 1      ; a0*2
8002EBAC  addu v0, v0, a0     ; a0*3
8002EBB0  sll  v0, v0, 2      ; a0*12   <- what fire 65's note recorded
8002EBBC  addu v0, v0, a0     ; a0*13
8002EBC0  sll  v0, v0, 2      ; a0*52   = a0*0x34
8002EBC4  addu s1, v0, v1     ; s1 = *D_800B8AD0 + a0*0x34
```

so **base = *D_800B8AD0 + a0 × 0x34** — a0 selects a start RECORD, not a
byte offset (a0 = 1 → +0x34; a0 = 0xBD → +0x2664 = record 189). The
"0x14-stride view + a0*12 base" of the fire-65 note is thereby resolved:
there is one stride per table (0x34 sprite / 0x14 model) and the base is
an index into the sprite stride.

a1 is a **record-count limit**: `func_8002EBE4` returns when
`s2 >= s3` unless `a1 == -1` (unbounded, run to the -1 key sentinel).
The main's two calls:

- `func_8002EB84(0, 0xBD)` — records [0, 189);
- `func_8002EB84(0xBD, -1)` — records [189, …) until the sentinel.

Together they cover the **whole table** (see §5: 284 real records + the
sentinel at slot 284 — the split at exactly record 189 is a source-level
"first group / rest" split, and record 189 is also the table's only
zero-idx record).

## 2. The two views

**Walker 2 — the 0x34 sprite view** over *D_800B8AD0 = 0x80070A38:

```
record k = { key@+0x00, idx@+0x04, flags@+0x08, GsSPRITE template (0x24)@+0x10 }
```

(0x10 + 0x24 = 0x34.) Loop per record, while key != -1 and count < a1:

1. `idx = record+4`; `if (idx < 0) attr |= 0x80000000` — the "unmapped"
   mark (defensive: see §5, no retail record has a negative idx);
2. else `ptr = func_800252D4(idx)`; `if (ptr == 0) attr |= 0x80000000`;
3. else `func_800304E0(record+0x10, ptr)` — the TIM parse + VRAM upload +
   GsSPRITE build **into the record's own template span** (§4);
4. `attr |= record+8` — the per-record attribute-flags word ORs into the
   built attribute (52 records carry exactly 0x40000000, §5);
5. advance +0x34, `s2 += 1`.

**Walker 1 — the 0x14 model view** over *D_800B8AC8 = 0x8006EC60
(entry 0x8002EAE4 — main's raw jal target; splat's func_8002EAA4 label
covers the prologue region and has zero refs of its own):

```
record k = { key@+0x00, idx@+0x04, 0x40-or-0@+0x08, c@+0x0C, ptr-slot@+0x10 }
```

Loop per record, while key != -1:

1. `idx = record+4`; `if (idx < 0) ptr-slot = -1`;
2. else `ptr = func_800252D4(idx)` (nonzero whenever the block is
   loaded — §3); `ptr-slot = ptr;` and `GsMapModelingData(ptr + 4)`;
3. advance +0x14.

So the two lists are a **dual key-space pair**: the model list maps
model keys → TMD pointers (pre-mapped at init, then consumed by whatever
walks the ptr slots at render time — the consumer is the open question,
§9), and the sprite list builds every sprite template's TIM upload +
attribute at init so the render steps' func_8003007C lookups (7 sites)
return ready templates.

## 3. The resolver func_800252D4 — the DAT offset table

```
func_800252D4(idx):
  if idx < 0:  return idx * 4              ; pass-through (callers guard)
  block  = *(gp + 0x54)                    ; the 0x65800 \GOURB\*.DAT block
  entry  = *(block + idx * 4)              ; the offset table
  off    = entry >= 0 ? (entry >> 2) << 2
                      : ((entry + 3) >> 2) << 2   ; signed div-4 truncation
  return block + off
```

The `(entry + 3) >> 2 << 2` negative arm is gcc 2.6.3's **signed
divide-by-four truncating toward zero** — both arms strip the **low two
bits** of the entry. Reading: each table word = `byte-offset | 2-bit
tag`; the resolver returns `block + (offset & ~3)` with sign-preserving
rounding. The block (loader func_8002518C — the ONLY gp+0x54 writer,
init-wired from the hidden main per pass 144) therefore begins with a
`u32 directory` of one word per resource, followed by the blobs; the
sprite table's idx values are exactly **0..125, each used once** (126
blobs, a dense mapping — §5), so the DAT's directory is 126 words.

The resolver's five callers (5 named, 0 raw), every one init-wired from
the hidden main: builder func_8002549C @800254A4, func_80025D58
@80025D60, walker 1 @8002EB24, walker 2 @8002EC10, func_80030E34
@80030E48 (main passes (0x5A,0)(0x5B,1)(0x5C,2) — three more DAT
resources parked into the D_800B8AD8 cell family).

## 4. The builder func_800304E0 = g3_jp's func_8002F838, and the psyq
3.3 header upgrade

`func_800304E0(template, tim)` spans 0x800304E0..0x80030658 (0x178
bytes, 94 insns; splat splits the tail into func_80030558/78/AC/C8/E4/F8
labels). Compared instruction-for-instruction against g3_jp's
func_8002F838 (pass 69's general builder, 0x174 bytes): **zero mnemonic
diffs over the common 93 slots** — one extra slot, the same program.
Pass 69's field map therefore applies to the record templates wholesale:

- `*tim != 0x10` → return, template untouched (func_80030658's gate);
- `GsGetTimInfo(tim+4, sp+0x18)` — the matched `src/GsGetTimInfo.c`
  TimImage layout `{mode@+0, cx,cy,cw,ch@+4, clut@+0xC, px,py,pw,ph@+0x10,
  pixel@+0x18}`;
- upload #1 = the FIRST block (rect@+4, data@+0xC) — the CLUT when the
  TIM has one, else the image; upload #2 (gated on `mode >> 3 & 1`) =
  the second block (rect@+0x10, data@+0x18) — the image when the CLUT is
  present. (Pass 69's "pixel unconditional / CLUT gated" naming was
  psyq-convention-derived and flagged there; the matched TimImage now
  pins the binary behavior as block-1 always, block-2 gated.)
- `GetTPage(mode, 0, block1.x, block1.y)`; attribute = `(mode & 3) << 24`;
  x = y = 0; w = the mode-converted block1 width (4-bit `<<2`, 8-bit
  `<<1`, 16-bit as-is, else the printf + w = 0 arm); u = the
  page-relative block1.x byte; v = the block1.y byte; +0x0C = tpage;
  +0x10/+0x12 = block2 x/y; r/g/b = 0x80/0x80/0x80; +0x18/+0x1A =
  (converted w) >> 1 / block1.h >> 1; +0x1C/+0x1E = 0x1000/0x1000;
  +0x20 = 0.

**Header upgrade**: the sandbox `psyq/3.3/PSX/INCLUDE/LIBGS.H` pins the
official 0x24-byte GsSPRITE — `{attribute; short x,y; u_short w,h;
u_short tpage; u_char u,v; short cx,cy; u_char r,g,b; short mx,my;
short scalex,scaley; long rotate}` — so pass 69's derived labels upgrade
to header-cited names: +0x0C = **tpage**, +0x0E/+0x0F = **u/v**,
+0x10/+0x12 = **cx/cy**, +0x18/+0x1A = **mx/my** (the builder's
`w>>1/h>>1` stores), +0x1C/+0x1E = **scalex/scaley**, and pass 69's
"+0x20 link" corrects to **rotate** (the 3.3 struct has no link field).

The builder's second caller is NOT a table filler: func_80030918
@8003093C builds one sprite from the static ROM TIM **D_80075650** and
patches the v byte (+0x16) to 0x3C — the boot-splash pattern of pass 69
§7 — dispatched on a0 < 2.

## 5. The data

**Sprite table** 0x80070A38..0x8007441C = 285 × 0x34 slots, of which
**slot 284 is the -1-key sentinel** — pass 144's "285 records" included
the terminator; the real count is **284 records**. All 3705 words are
present in the data file; every template span (+0x10..+0x33 of every
record) is zero in the image (runtime fill confirmed by §2's program).

- record 0: key 0x65, idx 2; the OT-key band 0x100..0x10B = records
  1..12; record 189 (0xBD): key 0x3B0, **idx 0** — the dense mapping's
  first blob and the second call's boundary;
- idx values: 283 positive + record 189's 0 — **0..125, each used
  exactly once**; the only 0xFFFFFFFF idx is the sentinel, so the
  0x80000000 mark path never fires on retail data;
- keys: 284 distinct, no duplicates; bands (key >> 8): 0x00×1 (0x65),
  0x01×77, 0x02×5, 0x03×156, 0x07×33, 0x08×1, 0x09×11;
- the flags word (+8): 52 records carry exactly **0x40000000** — keys
  0x179-0x182, 0x343-0x34C, 0x357-0x35C, 0x36B/36C, 0x373/374, 0x37B/37C,
  0x38E-0x391, 0x3A1-0x3A8, 0x3D8-0x3DB, 0x3E2-0x3E5 — sub-bands of the
  HUD/results key space (0x3E2-0x3E5 = pass 80's results cls2 band;
  0x3B0/0x3B1 = the gauge/rank classes pass 80/82 pinned).

**Model band** 0x8006EC60..0x80070A38 = **382 × 0x14 slots** (0x1DD8
bytes; the band runs to the sprite table, not to walker 1's stop):

- walker 1 walks until the first -1 key — **slot 64** — so it maps 64
  records: 27 with a non-negative idx (keys 0x8..0xB, 0xE..0x15,
  0x17/0x18, 0x22/0x23, 0x30..0x33, 0x36, 0x50, 0x52, 0x54, 0x55, 0x70,
  0x71) get TMD pointers + GsMapModelingData, 37 with a negative idx get
  ptr-slot = -1; keys 0x1, 0xC, 0xD, 0x20/0x21, 0x24/0x25, 0x34/0x35 are
  among the negative-idx rows;
- **slots 65..380 = 316 more well-formed records** (keys 0x9E, 0x9F,
  0xA0, 0xA1, 0xB0..0xB6, …, 0x35C, 0x360..0x363, 0x370..0x373,
  0x380..0x381) that walker 1 NEVER touches — their ptr slots stay 0 in
  the image; whoever maps/consumes them is the new open question (§9);
- the (+8, +0xC) words: (0x40, 0)×254, (0x40, 8)×60, (0x40, 0xA)×21,
  (0x40, 2)×10, (0x40, 4/6/B)×1 each, and (0, 0)×33 — the 33 zero-flag
  rows are keys 0x80..0x9C (idx -1) plus slots 140..164, 252..253;
  the constant 0x40 and the small even +0xC values are recorded
  uninterpreted;
- slot 381 = the full {-1, -1} terminator at 0x80070A24, immediately
  before the sprite table.

## 6. The eu twins — full region invariance

- cells: **D_800B92D0** = the model cell (jp D_800B8AC8 twin),
  **D_800B92D8** = the sprite cell (jp D_800B8AD0 twin); walker twins
  func_8002E90C (sprite, identical ×0x34 encoding) and func_8002E86C
  (model) read them;
- eu main's setters: func_8002E8FC(0x80071230) @80022E80 = the eu
  SPRITE table; func_8002E85C(0x8006F458) @80022F04 = the eu MODEL
  table — both jp + 0x7F8;
- walker-2 call args identical: (0, 0xBD) @80022EAC and (0xBD, -1)
  @80022EC8;
- **byte-equality**: the model band over all 382 slots × 5 words = 0
  diffs; the sprite table over 285 slots × {key, idx, flags} = 0 diffs
  (the eu record-0 key parses as `.asciz "e"` = 0x65 — a splat string
  classification, not a region diff).

## 7. The runtime consumers

- **func_8003007C** (the template getter over *D_800B8AD0, 0x20 bytes)
  — 7 named sites, all inside the func_8002AF84.s mega-carve: 0x8002E910
  (the four-bank walker's resolve step), 0x8002F44C, 0x8002F590,
  0x8002FC40, 0x8002FD64, 0x8002FF90, 0x800303C8 — the mode-machine
  step functions' per-key template fetches. Their key arguments are the
  per-site decode (Next).
- The model list's render-time consumer (who walks *D_800B8AC8's ptr
  slots by key) is NOT identified this pass — the four-bank walker is
  sprite-only; flagging as the lead open question on the model side.

## 8. Verified vs inferred

Verified (instruction/data-level): the ×0x34 prologue encoding and its
per-argument values; the a1 limit semantics and both call sites' delay
slots (jp + eu); both walkers' loop bodies and store targets; the
resolver's two arms and the div-4 truncation idiom; the five resolver
callers and two builder callers; the func_800304E0 ≡ func_8002F838
mnemonic equality; the psyq 3.3 header field names; every §5 census
number (parsed from the tracked data file word columns, the .asciz
record-0 key handled); the region byte-equalities.

Inferred (flagged): the 2-bit low-tag reading of the DAT directory
entries (the idiom strips two bits; whether the bits are a tag or
alignment padding is not decodable from the image); the 0x40000000
attribute bit's libgs semantic (the psyq 3.3 header documents the field
as "pers,trans,rotate,disp" without bit constants — the observed fact is
the 52-record cluster); the 0x40/+0xC model-record fields; the
"first group / rest" reading of the 189 split (structurally certain,
intent inferred); the post-sentinel model segment's consumer.

## 9. Next specific questions

1. **The post-sentinel model segment** (slots 65..380, keys 0x9E..0x381):
   who maps it (a second walker with its own base cell, or direct
   address arithmetic) and who reads the ptr slots — the model side's
   render consumer.
2. The 7 func_8003007C sites' key arguments (which consumers use which
   of the 284 keys; the 0x40000000-flagged clusters' owners).
3. The attribute bit 0x40000000's runtime effect (libgs attribute bit
   30) and the mx/my = w>>1/h>>1 store semantics.
4. The func_80030E34 three-cell family D_800B8AD8 (resources
   0x5A/0x5B/0x5C) — what the three blobs feed.
5. fire 65's remaining Next: the trio-cell writers (D_801551B6+0x8Ck and
   the template spans), the mode-machine gate contexts, the eu 13-step
   chain, the per-module encoding sweep, the 0x80022DF8 retitle
   (owner-relevant).
6. links return -> fresh-set FIRST, then runbook Phase A/B (ladder
   CLOSED, C owner-gated).
