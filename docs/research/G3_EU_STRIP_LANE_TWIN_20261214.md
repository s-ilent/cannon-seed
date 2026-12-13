# R1 pass 71 — the EU strip-lane twin: the strip lane is LIVE in g3_eu
# (the builder REACHED by three boot-row jals on TIM ids 0x50/0x51/0x52,
# modes 0/1/2; the orchestrator gated fp == 0 — the polarity flip vs
# g3_jp's fp == 1 — and fp == 0 is the only wired config in BOTH
# regions); PASS 70'S THREE ERRATA land (the JP boot row's delay slot is
# `addu a0, zero, zero` = a0 = 0, NOT `addiu a0, 1`; the fp == 0 arm IS
# wired; the orchestrator therefore NEVER runs in g3_jp and the §5
# contradiction resolves as the CUT-BOOT-PATH reading, refined: the lane
# was cut from the JP revision, not retired in both); the demo screen
# pair's EU twin D_800AC7C4/AC7CC closes publish-only in BOTH revisions

Date: 2026-12-14 (window cron-202612140610, job 540513's thirty-fifth
fire, first item). Scope: g3_eu's movie/strip band inside the giant
unsplit row asm/g3_eu/nonmatchings/func_8002A2CC.s (true span
0x8002A2CC..0x80033854, 0x9588 bytes), EU main's boot data rows in
asm/g3_eu/nonmatchings/data/data_80022A18.data.s (a woven-era name; the
row's true span is 0x80022428..0x80022800 per vram 0x80020000/start
0x800 and the yaml's 0x3d8 pin), and the g3_jp twins in
asm/g3_jp/nonmatchings/func_8002A2DC.s + data_80022878.data.s for the
comparison. Docs only; zero source, YAML, asm or oracle change; zero
renames.

## The question this pass closes

Pass 70's next-question (1) (the EU twin of the strip lane — "find the
g3_eu func_8003003C equivalent and check whether the EU build REACHES
the builder; that decides the §5 verdict") and fire 34's Next (1). The
pass also closes pass 70's next-question (5) / fire 34's Next (6) (the
demo screen pair's EU twin) as a side census, and lands three errata
against the pass 70 record itself.

## 1. The EU carves and the twin anchors

The EU tree carves the whole game-side 0x8002A2CC..0x80033854 band as
ONE unsplit asm row (func_8002A2CC.s, 0x9588 bytes) — every function
address below is a block label inside it, not a carve boundary. The
boot data rows live in data_80022A18.data.s whose FILE NAME is a
woven-era name: the row starts at yaml offset 0x2C28 = true VA
0x80022428 (vram 0x80020000, start 0x800), so EU main's code-in-data
band 0x800224D8..0x800227E8 sits inside it as pass 25 recorded.

Twin anchors (all byte-verified in both trees):
- the strip tables: EU D_8014435C / D_8014459C / D_80144824 = JP
  D_80143B94 / D_80143DD4 / D_8014405C + a uniform +0x7C8;
- the strip TIM record: EU D_80144A64 = JP D_8014417C + 0x8E8 (pass
  25's TIM-loader drift);
- the strip TIM record cache: EU D_800AC438 = JP D_800ABBF4 + 0x844
  (the sdata law);
- the sequence counters: EU gp+0x11C/gp+0x120 = 0x800ABBCC/0x800ABBD0
  = JP D_800AB388/D_800AB38C + 0x844;
- the ROM strip script: EU D_80078828 = JP D_80077FF0 + 0x838.

## 2. The EU builder twin (func_8002FCCC) and its REACH

func_8002FCCC (0x8002FCCC..0x8002FD44, 0x78 bytes, with satellite
blocks to 0x8002FE7C) is the EU twin of JP's strip builder
func_8003003C: prologue, `jal func_80024970` (the resolve twin) with
s0 = a1 = mode, `sw v0 -> D_800AC438` (the strip TIM record cache,
same single-writer shape as JP's D_800ABBF4), `beqz v0 -> func_8002FE6C`
(the exit), a1 = D_80144A64 (the strip TIM record), `jal func_8002F640`,
then the record fields (the mode word at +0x0, the GsRECT head at
+0x4/+0x6 — the lh pairs D_80144A68/D_80144A6A, x/y per the 0x1C
GsTIM_INFO map pass 69 banked) into `jal func_8004DB08` (the GetTPage
twin, a1 = 0), and the three mode arms:
- mode 0 (func_8002FD44) -> table D_8014435C, u-step t4 = 0x8, v-step
  t6 = 0x20;
- mode 1 (func_8002FD54) -> table D_8014459C, t4 = 0x8, t6 = 0x20;
- mode 2 (func_8002FD78) -> table D_80144824, t4 = 0x10, plus the
  rect.w/rect.h remainder math (round-down to 64/256 multiples) and
  t0 = 0x78, a3 = 0x10;
- mode >= 3 falls THROUGH into the mode-0 arm (the same fall-through
  law pass 69 banked for JP);
then the descriptor build loop (func_8002FDDC -> func_8002FE04):
entries stride 0x24, w/h/tpage/u/v/uv-byte fields stored per entry,
the v position advancing by t6 per band — the JP shape exactly.

THE REACH CENSUS: the EU builder is referenced by THREE raw jal words
0x0C00BF33 in EU main's boot data rows — at 0x80022584, 0x80022590 and
0x8002259C — each preceded by `ori a0, zero, 0x50/0x51/0x52` (the TIM
id) and followed by the delay slot setting a1 = 0/1/2 (the mode). So
the EU build calls the strip builder THREE TIMES at boot, on TIM ids
0x50, 0x51, 0x52 with modes 0, 1, 2 — ALL THREE tables are built
before the movie plays. (No named jal, no j, no .word, no %hi/%lo
references exist anywhere else in the EU tree; the tables' complete EU
reference census = exactly SIX refs — three builder arms + three
renderer arms, the same six-ref shape pass 70 banked for JP.)

JP's twin func_8003003C remains machine-total UNREFERENCED (pass 70's
census) — pass 25 had already banked the trio as "the lane's first
asymmetrically-wired function"; this pass BODY-IDENTIFIES the EU
trio's callee as the strip builder and closes the question it opened.

## 3. The EU fp selector and the polarity flip

func_8002F8F8 (0x50 bytes) is the EU twin of JP func_8002FC68: fp = a0;
`bnez fp -> func_8002F948` (the a1 = 2, s5 = 2, s1 = 0xA4E arm —
IDENTICAL constants to JP); the fp == 0 fall-through sets a1 = 4,
s5 = 1, s2 = s4 = 0, s1 = 0x8BC (JP 0x8BE — a real -2 constant drift,
the only body difference in the selector) and jals the probe wrapper
func_8002F95C (probe func_8002A89C; failure -> printf(D_80020B44) +
StopCallback + func_80026D48 (JP func_8004B074's wrapper twin) + exit).

THE BOOT WIRING: EU's movie chain is entered by exactly ONE raw jal —
0x0C00BE3E (jal func_8002F8F8) at boot row 0x800225F8 — with delay slot
`addu a0, zero, zero` = a0 = 0 = fp = 0. JP's movie chain entry (boot
row 0x80022594, jal func_8002FC68) carries the SAME delay slot word
0x00002021 (addu a0, zero, zero = a0 = 0). fp == 0 is the ONLY wired
config in both revisions.

THE POLARITY FLIP: the EU render loop (the func_8002FA4C region) gates
the orchestrator call at 0x8002FB4C as `bnez $fp, func_8002FB5C; jal
func_8002FE7C` — the orchestrator runs when fp == 0. JP's loop gates
its orchestrator call on fp == 1. With both boots wiring fp = 0:
- EU: the orchestrator func_8002FE7C runs EVERY frame of the movie.
- JP: the orchestrator func_8003025C NEVER runs.

## 4. The EU orchestrator and renderer twins

func_8002FE7C (+ satellites to 0x8002FFF4) = the orchestrator twin:
s4 = a0 (the OT); `a2 = D_80078828 + (gp+0x11C) << 5` (the ROM strip
SCRIPT at 0x80078828, stride-0x20 records, -1 first-word terminator,
indexed by the sequence counter — the JP law verbatim); the band gate
(skip unless record+0x4 <= selector AND selector <= record+0x4 +
record+0x8 — the EU test is inclusive at the upper bound; JP's was
banked as strict, a nuance flagged in §6); the x arithmetic: a0 starts
-0x32 (JP -0x28), s3 = a0 + 0xBC = 0x8A (JP 0x80), the record[0] == 0xD
arm adds 0x64 (x = 0xEE) — JP's second x was 0xB5 via -0x4B + 0x100;
the y constants: t0 = 0x46 (draw 1's a1), s1 = t0 - 0x8 = 0x3E or
(record+0x14 << 4) + t0 - 0x18 (draw 2), s5 = t0 + 0x8 = 0x4E (draw 3)
vs JP's 0x30/0x50 forms; THREE draw slots per record through the
renderer twin func_80030020 — draw 1 unconditional (kind = record+0xC,
idx = record+0x10), draw 2 when record+0x14 != 0 (kind = record+0x18,
idx = record+0x1C), draw 3 when record+0x14 == 3 (kind = record+0x18,
idx = record+0x1C + 1) — the third arm is an EU-only shape (JP's
reading had two); success stores 1 to gp+0x120; the skip path clears
gp+0x120 when it was 1 and advances gp+0x11C — the counter law
identical to JP.

func_80030020 (+ arms 50/64/7C + tail 8C) = the renderer twin: kind 0
(default, incl. >= 3 fall-through) -> D_8014435C, kind 1 ->
D_8014459C, kind 2 -> D_80144824; entry = table + idx * 0x24 (the
9*idx<<2 arithmetic); the SAME in-place x/y mutation as JP's
func_800303B8 (`sh t0, 0x4(entry); sh a1, 0x6(entry)`); then
`GsSortSprite(entry, ot, 0)` — the JP renderer verbatim modulo the
table bases.

## 5. The two scripts differ, and EU uses a kind JP never does

Byte-walked from the dlabels: EU's script (D_80078828) holds 14 records
before the -1 word at 0x800789E8; JP's (D_80077FF0) holds 15 before the
-1 at 0x800781D0. The record fields (id, band low, band width,
second-draw flag, idx, kind, kind, idx — the +0x0..+0x1C map):
- EU bands start at selector 0x1E (JP 0x0F) and the band layouts
  differ record by record;
- EU's kind column (+0x14) = {2:6, 3:3, 1:4, 0:1} — KIND 3 IS EXERCISED
  (three records), which is exactly the draw-3 arm's trigger; JP's =
  {1:2, 0:7, 2:6} — no kind 3 anywhere, so JP's script could never
  have fired a third draw;
- 6 EU records carry +0xC != 0 (JP 7); one record[0] == 0xD in both
  (the +0x64 x arm).
The scripts are region-specific content, not twins.

## 6. Verified vs inferred

Verified (instruction-level, both trees): the twin address map in §1
(every delta recomputed from the %hi/%lo pairs); the EU builder's full
body incl. the three mode arms' constants and the 0x24-stride loop;
the reach census (three 0x0C00BF33 words + their delay-slot arg pairs;
zero other reference forms tree-wide); the six-ref table census; the
selector's arm constants and the single boot-row jal with the
`addu a0, zero, zero` delay in BOTH regions; the polarity flip (the
`bnez $fp` at EU 0x8002FB4C vs JP's fp == 1 gate); the orchestrator's
script base, stride, band gate, x/y arithmetic and all three draw
arms; the renderer's kind dispatch and tail; both scripts' record
walks and kind histograms; the demo-pair census in §7.

Inferred (flagged): the EU record-field SEMANTICS beyond the offsets
(kind/idx/band names derived); the inclusive-vs-strict upper bound of
the band gate (JP's strict reading came from pass 70's prose, not a
re-diff — one of the two readings may be a decode nuance); whether the
EU y constant t0 = 0x46 is a constant or a register the callers vary
(the boot rows never call the orchestrator directly, only the loop
does); the u/v semantics of the builder's t4/t6 pairs beyond "step
constants"; the TIM ids 0x50/0x51/0x52's content identity (the
resolve->parse chain was not re-walked on the EU side).

## 7. The demo screen pair's EU twin (pass 70's §1 fully closes)

The EU twins of JP D_800ABF74/ABF7C are D_800AC7C4/AC7CC (+0x850 — the
sdata drift is non-uniform past the +0x844 law; recorded as observed).
The EU demo-staging renderer twin publishes them at 0x8002DB90/98
(`sw a1 -> AC7C4; sw v1 -> AC7CC`) inside the ±0x55 clamp tail (the
func_8002DB74 block sits immediately before) — the same writer-pair
shape as JP's 0x8002DDBC/DC0. READER CENSUS: zero references of any
form to D_800AC7C4/AC7CC in the whole EU tree. The demo screen pair is
PUBLISH-ONLY in BOTH revisions — fire 34's Next (6) closes, and pass
70 §1's last open cell (the EU twin check) closes with it.

## 8. Next specific questions

1. The strip tables' EU content at runtime: the three TIM ids
   0x50/0x51/0x52 resolve through func_80024970 -> the pack loader
   (pass 68's D_800AB2C0 pool family) — the EU packs' on-disc tables
   and where ids 0x50-0x52 land (the EU DRAGOON/TIM.DAT twin).
2. The EU script's 14 records' per-record geometry: which strips draw
   where across the BRIEFN stream's frame bands (the selector axis is
   the frame index — EU bands 0x1E.. cover only part of the stream).
3. The fp == 1 arm's EU fate: constants a1 = 2/s5 = 2/s1 = 0xA4E are
   identical to JP, but no boot row or code path wires fp = 1 in
   either revision — the fp == 1 movie (probe id 2 =
   '\GOURB\G3ORG.STR;1') is dead config in both.
4. JP's 0x8BE vs EU's 0x8BC s1 constant (the selector's only body
   drift): one 2-unit frame-count difference in the fp == 0 stream
   length — confirm against the stream's real frame count if the disc
   ever returns.
5. The D_800AB320 (gp+0xB4) abort cell's writer (the movie wait-poll's
   abort input — the controller callback side), still open from the
   pass-72 reads.
