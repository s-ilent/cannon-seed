# R1 pass 70 — the write-only cells and the strip lane's fate: D_800ABF74/
# ABF7C = ONE writer pair, ZERO readers (the demo screen pair is publish-
# only in g3_jp); D_800ABACC = 1 writer + 1 reader (closed); D_800ABBF4 =
# writer only; THE STRIP LANE FULLY MAPPED — the descriptor tables
# D_80143B94/DD4/05C sit between an unreached builder (func_8003003C,
# zero callers) and a LIVE renderer (func_800303B8) driven by the
# orchestrator func_8003025C (the ROM strip script D_80077FF0, band-gated,
# x = 0x80/0xB5) inside the CD-STREAMED MOVIE PLAYER loop func_8002FDB8 —
# boot-reached with fp = 1 via the boot row's raw jal + delay-slot
# `addiu a0, 1`; the movie engine decoded (StGetNext/StFreeRing/CdRead2
# streaming, the 16-texel column-strip uploader func_8002AC04 into the
# double-buffered VRAM bands y 0x20/0x110, the 0x7530-frame advance)

Date: 2026-12-13 (window cron-202612132210, job 540513's thirty-fourth
fire, second item). Scope: g3_jp the func_8002FDB8/8002FECC/8002FF0C
loop, the func_8002FC68/8002FCB8/8002FCCC/8002FD0C boot chain, the
func_8003025C/800303B8/80030424 orchestrator+renderer, the
func_8002AC04 uploader cluster, the func_8002ADA0/8002ADD0/8002AE00/
8002AE30/8002AE50 stream pump, and the boot data rows at
0x80022594/0x8002259C in data_80022878.data.s — all inside
asm/g3_jp/nonmatchings/. Docs only; zero source, YAML, asm or oracle
change; zero renames.

## The question this pass closes

Pass 69's next-question (1) (the strip tables' consumers) + fire 33's
Next (3) (the D_800ABF74/ABF7C readers and the D_800ABACC/D_800ABBF4
cache readers). Reference forms checked: %hi/%lo named cells,
gp-relative (gp = 0x800AB26C — pass 61's 0x798(gp) = D_800ABA04
mapping; the target cells = gp+0xD08/D10/0x860/0x988 — no gp-form
refs exist), raw jal/j words, and computed-address D_ names.

## 1. The write-only cells (census verdicts)

- **D_800ABF74 / D_800ABF7C** (the demo-sprite screen pair pass 67
  published): exactly ONE writer pair — `sw a1 -> ABF74; sw v1 -> ABF7C`
  at 0x8002DDBC/0x8002DDC0 inside the demo-slot sprite staging renderer
  func_8002DABC — and ZERO readers in the whole g3_jp tree. The
  "publications" are publish-only in this revision: no consumer ever
  loads the pair. (The EU twin check stays open — separate module.)
- **D_800ABACC** (the font TIM record cache): 1 writer (func_80024AD8
  at 0x80024AEC) + 1 reader (the re-parse tail func_80024A94 at
  0x80024AAC). CLOSED — the cache's full lifecycle is pass 69's
  resolve->parse plus the loader's re-parse arm.
- **D_800ABBF4** (the strip TIM record cache): 1 writer (func_8003003C
  at 0x8003005C), ZERO readers. The cache is write-only, and its
  writer is itself unreached — see §2.

## 2. The strip descriptor tables and their unreached builder

The three strip tables D_80143B94 / D_80143DD4 / D_8014405C have
exactly SIX references in the tree: three builders (func_8003003C's
mode arms at 0x800300BC/0x800300DC/0x80030104 — pass 69 §6) and three
readers (func_800303B8's kind arms at 0x800303EC/0x80030404/
0x8003041C). The builder func_8003003C has ZERO callers by every
census form (named jal, raw 0x0C00C00F, j 0x0800C00F, .word 0x8003003C,
computed %hi/%lo) — pass 69's open question closes as: **the strip
tables' only builder is unreached in g3_jp.**

## 3. The strip renderer and the orchestrator (both decoded end to end)

**func_800303B8(x, y, ot, kind, idx@0x28(sp))** — the strip draw:
kind 0 -> D_80143B94, kind 1 -> D_80143DD4, kind 2 -> D_8014405C;
entry = table + idx * 0x24 (the same 9*idx<<2 arithmetic as the glyph
renderer); **entry->x = x, entry->y = y in place** (the identical
in-place mutation pattern pass 69 banked for the glyphs); then
`GsSortSprite(entry, ot, 0)`.

**func_8003025C(ot a0, selector a1)** — the per-frame orchestrator:
- s3 = a0 (the OT); a3 = a1 (the selector); `a2 = D_80077FF0 +
  (gp+0x11C) * 0x20` — the ROM strip SCRIPT, a stride-0x20 record
  array terminated by a -1 first word, indexed by the sequence counter
  at gp+0x11C (= D_800AB388).
- Per record (fields from base s0-0x18): the band gate — skip unless
  `record+0x4 <= selector < record+0x4 + record+0x8`. Inside the band:
  x = 0x80 when record+0x0 < 0xE else 0xB5 (a0 = -0x28 at 0x80030268,
  so s2 = -0x28 + 0xA8 = 0x80, or after -0x23: -0x4B + 0x100 = 0xB5 —
  CONSTANT screen x values); y = (record+0x14)*16 + 0x30 (a1 = 0x48
  from the sentinel check's delay, minus 0x18) or 0x50 on the >= 0xE
  path; then `func_800303B8(x, y, ot, kind = record+0xC, idx =
  record+0x10)`, and a SECOND draw when record+0x14 != 0 with
  kind = record+0x18, idx = record+0x1C.
- On band skip: if gp+0x120 (= D_800AB38C) == 1, clear it and ADVANCE
  the counter gp+0x11C += 1 (the sequence position moves only on
  skips); the record walk continues while the terminator test fails.
- The success path stores 1 to gp+0x120 and returns.

## 4. The movie player (the loop that drives the orchestrator)

**The boot chain (all raw-word-wired):** the boot data row at
0x80022594 is `jal func_8002FC68` with DELAY SLOT `addiu a0, zero, 1`
(the raw rows are EXECUTABLE instruction sequences, delay slots and
all — not an interpreted table). func_8002FC68(a0 = 1): fp = 1 -> the
func_8002FCB8 arm (a1 = 2, s5 = 2, s1 = 0xA4E); the fp == 0 arm (a1 =
4, s5 = 1, s1 = 0x8BE) is never wired. func_8002FCCC:
`func_8002A8AC(sp+0x18)` (the file/asset probe) — success ->
func_8002FD0C; failure -> printf(D_80020B64) + StopCallback +
func_8004B074 + **exit()**. func_8002FD0C = the sequence context
setup: func_8002A7B4, the func_8002A830/func_8002A720 pair over the
D_8016AEA8 object (0xF0 rows, the func_8002AAB0 callback), func_8002ADA0(D_8016AEA8,
0x7530, s5), func_8002B0CC, func_8004B958(1), and — the strip lane's
reset — `gp+0x120 = 0; gp+0x11C = 0`.

**func_8002FDB8 = the RENDER LOOP** (entered by fall-through):
- `a0 = *(s3 + *(s3+8)*4)` (s3 = D_8016AEA8) -> func_8005E6C4(a0, 2);
  `func_8005E740(s3+0xC, (lh s3+0x20 * lh s3+0x22 + sign) / 2)`;
- `func_8002ADA0(s3, 0x7530, s5)` — the frame advance with the 30000
  timeout; -1 -> the exit funnel func_8002FF0C;
- `func_8002B20C(sp+0x38)`; the band check `(s7 + t0) >> 1` vs
  sp+0x38's word — beyond it -> exit;
- `func_8002FF48()` — returns 1 -> exit;
- the OT/tag setup: s2 = sp+0x38 word - GsGetActiveBuff(); the tag
  base D_8014773C + 225*buff*256 (57600 per buffer — the same stride
  the boot splash uses) -> func_8005DBE0; the OT at D_8016AF20 +
  20*buff -> GsClearOt(0, 0, ot);
- **fp == 1: `func_8003025C(ot, s2)` — the orchestrator EVERY frame**
  (a0 = the OT from the delay slot, a1 = s2 = the sp+0x38 word minus
  the active buffer);
- func_8002FECC: `func_8002AB5C(s3)` (-1 -> exit), VSync(4),
  GsSwapDispBuff, `func_8002AC04(s3, buff)`, GsDrawOt(ot), and
  `j func_8002FDB8` — the loop.

**func_8002AC04(ctx, buff) = the movie texture uploader:** s3 = 0xF0
when buff == 0 else 0 (the double-buffered VRAM band selector); per
16-texel column strip i (count = (lh ctx+0x14 + rounding) >> 4): the
upload rect {x = i*0x10, y = s3 + 0x20, w = lh ctx+0x20, h = lh
ctx+0x22}, source = ctx+0xC + i*16*h*2 (column-major 16-wide blocks),
`func_8004BC1C(rect, data)` — the pass 69 §4 upload service — then
`func_8004B9F4(0)`. The frame areas sit at VRAM y 0x20 / 0x110.

**The stream pump (func_8002ADA0 cluster):** the 0x800000-budget
retry loop around func_8002AE50 (the StGetNext/StFreeRing streaming
API with the func_8002A29C/func_8002AD54 helpers and func_8005E674);
func_8002ACE4 polls `CdRead2(0x1E0)` until non-zero; func_8002AD24 =
the shutdown (func_8002A29C + func_8005FA0C). The movie engine =
CD-STREAMED frame data feeding the column-strip uploader.

## 5. The contradiction, banked as observed

The orchestrator runs every frame (fp = 1 is the only wired config),
but the descriptor tables it draws from have an unreached builder
(§2). In the static image the tables are bss-zero, so the strip draws
emit all-zero GsSPRITEs (attribute 0, w/h 0, tpage 0) with only the
in-place x/y set — the fp == 1 strip overlay renders EMPTY unless
something outside the static call graph fills the tables. No runtime
patcher exists (pass 14's no-store proof over the whole image), and
the streamed data path uploads to VRAM directly without touching the
tables. The coherent readings, both recorded: (a) the strip overlay =
a retired/never-fed path left wired in this revision; (b) the builder
was meant to run on a boot path that got cut. The EU twin decides
which — its strip-lane VAs are the next check.

## 6. Verified vs inferred

Verified (instruction-level): every census verdict in §1-§2 (all four
reference forms checked per cell); func_800303B8's kind dispatch,
indexing and in-place x/y; func_8003025C's full record walk (band
gate, the two fixed x values from the a0 = -0x28 arithmetic, the y
formulas, both draws, the counter advance rules); the boot row's
executable form incl. the delay-slot a0 = 1; func_8002FC68/FCB8/FCCC's
arm constants and the exit path; func_8002FD0C's setup calls and the
counter reset; the render loop's every step and constant (0x7530,
57600*buff, D_8016AF20 + 20*buff, VSync(4)); func_8002AC04's full
upload loop (the buff->band mapping, the column-major stride, the
ctx+0xC source base); the stream pump's shape (the 0x800000 budget,
StGetNext/StFreeRing, CdRead2(0x1E0)).

Inferred (flagged): the D_8016AEA8 context's field semantics beyond
the read offsets (+0x8 index, +0xC data base, +0x14 strip count,
+0x20/+0x22 strip w/h — names derived, not proven); the record
array's field names (kind/idx/band — offset-based); the fp == 0 arm's
purpose (never wired; constants recorded); whether the exit funnel
func_8002FF0C's remaining tail returns to the boot flow (the
0x40(sp) word's producer was not traced); which of the §5 readings
is the real one (EU twin decides); the movie's content source (the
streamed file's identity — the func_8002A8AC probe's target string
not yet read).

## 7. Next specific questions

1. The EU twin of the strip lane (the g3_eu carves at shifted VAs —
   find its func_8003003C equivalent and check whether the EU build
   REACHES the builder; that decides the §5 verdict).
2. The movie file identity: func_8002A8AC's probe string and the
   CdSearchFile/stream name the pump feeds on (the D_80020B64 error
   string's text too).
3. func_8002FF48's body (the loop's exit poll) and func_8002AB5C's
   body (the per-frame poll) — the movie player's controller side.
4. The D_8016AEA8 context's full field map (the func_8002A830/
   func_8002A720 setup pair's writes) — the movie player's state
   object.
5. The demo screen pair's EU twin (D_800ABF74/ABF7C at the EU map —
   any reader there closes fire 33's Next (3) completely).
