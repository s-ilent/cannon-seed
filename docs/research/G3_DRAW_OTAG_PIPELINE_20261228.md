# G3 DrawOTag pipeline — the jtb queue, the DMA kick, the 64-slot ring,
# the deferred drainer and the completion hook (pass 149, 2026-12-28)

Window cron-202612280610 (job 540513 fire 70). Closes pass 148's Next (1):
*the draw-walk handler decode: the subtype-5 (fast sprite) and subtype-9
(textured quad) handlers behind the D_800B55B0/B4 indirected walk — the
GPU-side meaning of the packet command words and of the forwarded
attribute bits (bit30 → packet bit25, bpp mode, bits 27–29) and the final
primitive shapes.*

HEADLINE 1 — THE PREMISE CORRECTED: there is no software subtype-5/9
handler and no packet walker in libgs. The indirected call chain
GsDrawOt → func_8005FDA4 → jalr \*(jtb+0x8) lands in the **DrawOTag
queue** (func_8006148C), which treats the OT as opaque words: it copies
or queues them and programs the DMA. The "walker" is the **GPU DMA
hardware** reading the linked list; the tag byte 3 pass 148 called "the
handler selector" is the **GsOT_TAG len byte** — the DMA linked-list node
word count (LIBGS.H: `GsOT_TAG {unsigned p : 24; unsigned char num : 8}`
= the classic {addr:24, len:8} node header). The subtype values close
arithmetically: the fast packet = DR_TPAGE + SPRT = 2+4−1... precisely
**5 words** (setSprt: `setlen(p, 4), setcode(p, 0x64)`; the E1 draw-mode
word rides alongside), the quad packet = **9 words** (setPolyFT4:
`setlen(p, 9), setcode(p, 0x2c)` = the textured flat quad pass 148
decoded). The GPU-side meaning of the command words is therefore the
retail GPU opcode table: 0x64 = SPRT (free-size sprite, 4 words:
{r,g,b,code 0x64}, {x0,y0}, {u0,v0,clut}, {w,h}); 0x2C = PolyFT4
(textured flat quad, 9 words: cmd+rgb, 4×{SXY,uv}). bit30 → packet cmd
word bit 25 = the code byte's bit 1 — a bit **no standard opcode in the
LIBGPU.H setcode table ever sets**; retail never delivers it anyway
(pass 147: no consumer reaches a flagged key).

HEADLINE 2 — THE PIPELINE: GsDrawOt(ot) = `lw ot->org, 0x10(a0)` + jal
DrawOTag. DrawOTag (func_8005FDA4, debug string "DrawOTag(%08x)...\n")
runs the queue jtb+0x8 entry with a0 = **the DMA kick** (jtb+0x18 =
func_800613EC), a1 = the OT, a2 = 0, a3 = 0. The queue either (a) spins
on the GPU DMA-ready status bit and **kicks directly**, or (b) when the
GPU is busy, **registers the GPU-DMA completion callback** via
DMACallback(2, func_80061780), stores the OT pointer into a ring slot,
and lets the completion chain kick it later. DrawSyncCallback
(func_8005F748) stores the app's completion hook into D_800B55C4; the
hook fires from func_800619D4 when the ring drains and the DMA goes
idle. ClearImage/LoadImage/StoreImage ride the SAME queue with the
jtb+0x0C RECT-clamp builder as the callback.

Read-only; 78 byte-verified facts in
`scripts/pass149_draw_otag_pipeline.py` (tags A–H). No C/asm/yaml edits;
no renames; no match claim changed.

## 1. The jtb — the ResetGraph jump table

`D_800B55B0 = .word D_800B5570` (static, data fold data_800875B4.data.s)
— the struct is not heap. ResetGraph (func_8005F3A0) prints
"ResetGraph:jtb=%08x,env=%08x\n" with exactly (D_800B5570, D_800B55B8):
the 16-word struct at D_800B5570 is **the ResetGraph jtb**. D_800B55B4 =
`.word printf` = the trace sink; the debug gate = `lbu D_800B55BA;
sltiu 2; bnez` — a debug level ≥ 2 enables the band's printf traces
(DrawOTag, ResetGraph, SetGraphReverse, SetDispMask, DrawSync,
ClearOTag, DrawSyncCallback all carry the same gate).

Verified members (mainmenu_eu):

| jtb offset | member | identity |
| --- | --- | --- |
| +0x00 | 0x80022C6C | (game-side entry, not decoded this pass) |
| +0x08 | func_8006148C | **THE QUEUE** (DrawOTag + the image functions) |
| +0x0C | func_80060C48 | the image RECT-clamp builder callback |
| +0x18 | func_800613EC | **THE GPU-DMA KICK** |
| +0x34 | func_80061A94 | the queue reset (mode&7 arms) |
| +0x3C | func_80061BD0 | DrawSync's waiter |

The libapi band identifies itself through its strings: ResetGraph,
SetGraphReverse, SetGraphDebug, SetGrapQue, DrawSyncCallback,
SetDispMask, DrawSync, ClearImage, LoadImage, StoreImage, MoveImage,
ClearOTag, ClearOTagR, DrawOTag, PutDrawEnv, PutDispEnv. DrawSync
(func_8005F840) calls the jtb+0x3C waiter with its mode argument.

## 2. The queue — func_8006148C

Signature `func_8006148C(a0 = callback, a1 = ot/data, a2 = size, a3 =
arg)`. The splat label is a 0x3C stub whose tail `j D_800614D8` jumps
into the real body — **misclassified as the data_800614C8.data.s fold**
(174 words of instructions; the banked pass-144 raw-word lesson live
again). The decoded body (mainmenu_eu, 0x8006148C + 0x800614C8..0x80061780):

1. `func_80061D18()`: deadline = VSync(-1) + 0xF0 → D_800B56D0; spin
   counter D_800B56D4 = 0 (a 240-vblank timeout budget).
2. Ring-full check: `next = (D_800B56BC + 1) & 0x3F`; if next ==
   D_800B56C0 (the consumer) the body retries via func_80061D4C; a
   nonzero return there = bail with -1.
3. `SetIntrMask(0)` (interrupts enabled; the old mask saved to
   D_800B56C4); the queued flag D_800B55C0 = 1.
4. Mode byte D_800B55B9 (ResetGraph sets it to 1) == 0 → the direct path
   with no guards; else guards: next != consumer OR `*D2_CHCR & 0x100`
   OR D_800B55C4 != 0 → the copy path.
5. **Direct path**: spin while `(*GP1 & 0x400) == 0` (the GPU
   DMA-ready status bit), then `jalr s3` — the callback — with a0 = the
   ot/data pointer, a1 = the arg; the last-kicked record
   D_800B56AC/B0/B4 = callback/data/arg; restore `SetIntrMask(saved)`
   (the EU build inline, the JP build in the common epilogue — §7);
   return 0.
6. **Copy path** (GPU busy): `DMACallback(2, func_80061780)` registers
   the GPU-DMA completion callback; with size == 0 (the GsDrawOt case)
   the slot's data pointer = the ORIGINAL ot pointer (no snapshot; the
   game may keep filling the OT until the DMA walks it — the retail
   race the copy variant exists to avoid is avoided differently: the
   pointer-only slot re-kicks the same OT later); with size != 0 the
   (size>>2) words are snapshotted into the slot. The slot fields
   {callback@+0x00, ptr@+0x04, arg@+0x08} = 0x801935E8/EC/F0 +
   idx×0x60; the counter D_800B56BC publishes `next`; restore the mask;
   `func_80061780()`; return the ring depth `(counter − consumer) &
   0x3F`.

ClearImage (func_8005F9D4) shows the second consumer shape: `a0 = lw
jtb+0xC` (the RECT builder), `jalr jtb+0x8` — the queue runs the
builder as the callback once the GPU is free.

## 3. The kick — func_800613EC

The register-pointer cells (verified from the data fold):
D_800B5688 = 0x1F801810 (GP0), D_800B568C = 0x1F801814 (**GP1**),
D_800B5690/A4/98 = 0x1F8010A0/A4/A8 (**D2 MADR/BCR/CHCR**), D_800B569C/
A0/A4 = 0x1F8010E0/E4/E8 (**D6 MADR/BCR/CHCR** = the OTC channel),
D_800B56A8 = 0x1F8010F0 (**DPCR**). The kick:

```
*GP1      = 0x04000002   ; GP1(04h) DMA direction = CPU -> GP0
*D2_MADR  = ot           ; the linked-list source
*D2_BCR   = 0            ; unused in linked mode
*D2_CHCR  = 0x01000401   ; bit0 TR start + bit6 link + bit10 RO-busy + bit24 enable
```

The spin's `*GP1 & 0x400` = GPUSTAT bit 10 (the DMA-block ready flag);
the drainer's `*GP1 & 0x04000000` = GPUSTAT bit 26 (the busy-drawing
flag).

## 4. The drain chain

- `func_800617F8` = the consumer step (the DMA-completion callback
  registered by the copy path): `(consumer + 1) & 0x3F` vs the counter;
  ring empty AND D_800B55C4 == 0 → `DMACallback(2, 0)` (the GPU DMA
  callback cleared); else the busy spin (func_80061838/func_8006185C:
  wait `*GP1 & 0x04000000`) into the drainer.
- `func_80061870` = **THE DRAINER**: per slot `callback(slot.ptr,
  slot.arg)` = the deferred kick; the last-kicked record refreshed from
  the slot; `consumer = (consumer + 1) & 0x3F` published; loop while
  `counter != consumer AND (*D2_CHCR & 0x100) == 0` (more slots, DMA
  idle).
- `func_800619D4` = the drained tail: `SetIntrMask(D_800B56C8)`; if the
  ring is empty AND the DMA is idle AND D_800B55C0 was set AND
  D_800B55C4 != 0: clear D_800B55C0 and **`jalr D_800B55C4` = the
  completion hook** — DrawSyncCallback's callback fires exactly when
  the queue drained and the GPU went idle.
- `func_80061BD0` = jtb+0x3C = DrawSync's waiter: mode == 0 loops
  func_80061780 + func_80061D4C until the ring drains, the DMA enable
  clears and the GPU busy flag sets; mode != 0 = the quick poll.
- `func_80061D4C` = the GPU-timeout diagnostic: VSync(-1) vs the
  deadline (240 vblanks) or a 0xF0000 spin cap → prints
  "GPU timeout:que=%d,stat=%08x,chcr=%08x,madr=%08x," +
  "func=(%08x)(%08x,%08x)\n" (the last-kicked record), then
  `SetIntrMask(0)`, consumer = 0, counter = consumer,
  `*D2_CHCR = 0x401`, DPCR |= 0x800, `*GP1 = 0x200`, `*GP1 = 0x100`,
  restore the mask and return -1 — **a full abort-and-rearm, not a
  hang**.

## 5. The reset — func_80061A94 (jtb+0x34)

`mode = a0 & 7`. Arm 0: `*GP1 = 0`, `memset(0x801935E8, 0, 0x1800)` —
**the whole ring = 64 slots × 0x60 = 0x1800 bytes**, the extent
confirmed; SetIntrMask(D_800B56CC saved at entry); func_80061EB8(a0).
Arm 1 (the ResetGraph path): `*D2_CHCR = 0x401` (abort start), DPCR |=
0x800, `*GP1 = 0x200`, `*GP1 = 0x100` (GP1(02) then GP1(01)); common
tail SetIntrMask(D_800B56CC). ClearOTagR (GsClearOt_clear/func_80060B60,
the reversed-clear arm) drives the OTC channel: DPCR |= 0x08000000,
D6_MADR = ot + n×4 − 4, D6_BCR = n, D6_CHCR = 0x11000002 — the hardware
reversed-list fill. ClearOTag (func_8005FBF4) is the software twin:
`sb zero, 0x3(s0)` per tag = **len byte 0** per node and the
0x00FFFFFF end marker — an empty OT is DMA-clean (every node sends zero
words), which is why the direct kick over a fresh OT is harmless.

## 6. The subtype resolution — the pass-148 premise corrected

pass 148's HEADLINE 3 called the OT-tag byte 3 "the handler selector the
walk dispatches on". The decode shows:

- the queue never reads a tag byte (the OT moves as opaque words — the
  snapshot copy and the MADR pointer are the only uses);
- the DMA hardware walks the linked list and its per-node word count
  comes from the node header's top byte = GsOT_TAG.num (LIBGS.H 3.3:
  `{unsigned p : 24; unsigned char num : 8;}`);
- the arithmetic closes both ways: subtype 5 = the fast packet word
  count (E1 draw-mode word + the 4-word SPRT — setSprt setlen 4, code
  0x64), subtype 9 = the quad packet word count (PolyFT4 — setPolyFT4
  setlen 9, code 0x2C, the textured flat quad pass 148 decoded with
  four interleaved SXY/uv pairs).

So the final primitive shapes ARE the GPU opcodes 0x64 (SPRT) and 0x2C
(PolyFT4), and the forwarded attribute bits land where pass 148's
byte-verified shifts put them: bit30 → cmd word bit 25 = code-byte bit
1 — no LIBGPU.H opcode sets bit 1 (reserved; the psx-spx polygon map
labels word bit 25 MOD — flagged derived-only here), and retail never
delivers the flag (pass 147's ownership verdict: PSBANK rows never
sorted, flagged rows never fetched).

## 7. The mirror — one pipeline, two build variants

The per-carve hunt runs through each carve's own "DrawOTag(%08x)...\n"
string → the DrawOTag body → the jtb pointer cell → the members → the
queue/kick/drain bodies. The psyq VAs are **per-carve** (g3_eu's
0x800614C8 band is game code — the shared-VA shortcut does not exist
here). The normalized shape compare (opcode + register fields, all
immediates/targets/labels masked) says:

- **EU family** (mainmenu_eu reference, g3_eu 0x8004CFB0, g3org_eu
  0x8004A404, sces_00269 0x800315F4): queue head [entry..+0x118], kick
  (0x4C) and drain chain (0x29C) shapes identical; the queue tail
  restores the interrupt mask inline per path (direct +0x13C, copy
  +0x2A8).
- **JP family** (g3_jp 0x8004D648, g3org_jp 0x8004AAE4): queue head,
  kick and drain chain shapes identical; the tail is restructured and
  the mask restore lives in the COMMON epilogue (the JP body runs 8
  bytes longer; the drain chain sits at driver+0x78 = entry+0x374).
  Same observable semantics — the mask is restored on both paths —
  different code placement: an EU/JP libapi build delta, not two
  programs.
- mainmenu_jp: the string exists (0x80022E40) but no nonmatching
  referent — the band is matched or folded in the lane-owned carve;
  untouched per the lane rule.
- slps_00270: no asm tree in this sandbox state — nothing to compare.

## 8. Errata and notes

- The jtb's +0x00 member = 0x80022C6C, a game-side address in every
  carve's own text — the one non-libgs entry; its identity stays open
  (owner-relevant candidate alongside the 0x80022DF8 retitle item).
- D_800B55C4 (the completion hook) has exactly one writer
  (DrawSyncCallback) and one jalr (func_800619D4); D_800B55B9 (the
  queue mode byte) is written once (ResetGraph → 1) — after any
  ResetGraph the copy path's guards are live.
- The timeout path resets the consumer to 0 mid-queue; the diagnostic
  prints the ring deficit `(counter − consumer) & 0x3F` as "que=%d".
