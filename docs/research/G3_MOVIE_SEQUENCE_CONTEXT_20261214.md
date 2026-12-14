# R1 pass 73 — the movie sequence-context field map: D_8016AEA8 (EU twin
# D_8016AFCC) fully decoded from the setup pair func_8002A830/func_8002A720
# and their consumers — three base cells (+0x00 D_800E07C4, +0x04
# D_800F67C4, +0x0C D_8010C7C4 = the two double-buffered MDEC decode-option
# cells and the strip bank), the +0x08 active-option index cell (= D_8016AEB0,
# toggled 0<->1 per block delivery by func_8002AE00's register-offset write),
# the strip geometry (+0x20 = 0x10 step/width constant, +0x22 = 0xF0 height,
# +0x14 = the width cell rewritten per block from the STR header), the +0x1C
# accumulator / +0x24 ready latch pair driven by the DMACallback(1) handler
# func_8002AAB0 (under the wired all-zero config it fires DONE on the FIRST
# MDEC completion), and the D_800AB320 end-of-stream cell censused at exactly
# THREE gp+0xB4 refs: cleared by func_8002A720 at setup, written 1 by
# func_8002AEEC (a delivered block with header+0x8 >= 0x7530 in pump mode
# 1/2), read by the wait-poll's abort arm (return -1 + re-zero the latch)

Date: 2026-12-14 (window cron-202612141410, job 540513's thirty-sixth
fire, first item). Scope: g3_jp's func_8002A830/8002A720/8002A7B4
(the setup pair + the 4-byte latch copy), the stream callback
func_8002AAB0/8002AB3C, the wait-poll func_8002AB5C/8002AB88/8002ABC4/
8002ABD4, the frame-advance pump func_8002ADA0/8002ADD0/8002AE00/8002AE50/
8002AE78/8002AEA0/8002AEEC/8002AEF4/8002AF38/8002AF8C/8002AFB8/8002AFE8/
8002AFF4/8002B00C/8002B028/8002B20C, the MDEC/St helper layer
func_8005E610/8005E674/8005E6C4/8005E740/8005E7C4/8005E7E8/8005E8F0/
8005E984, the boot-row loop func_80022E24/80022EC8 (the independent ctx
consumer), the render loop func_8002FDB8/8002FECC, and the EU twins in
the func_8002A2CC.s carve (ctx D_8016AFCC, the trio at 0x8002A748/ABC4/
AEDC). Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Fire 35's Next (1) (the D_8016AEA8 field map — anchorable since pass 72
proved the 24-byte payload lands in the probe caller's buffer and the
setup pair's writes are the map) and fire 35's Next (4) (the D_800AB320
writer census — the movie wait-poll's abort input).

## 1. The setup pair (the ctx writers at boot)

func_8002FD0C (the probe-success path, JP) initializes the global
sequence context D_8016AEA8 through two calls before the render loop:

- `func_8002A830(D_8016AEA8, a1 = 0, a2 = 0, a3 = 0, stack = 0xF0)` —
  the initializer. The 5th argument is read from the CALLER's stack
  (the function has no frame: `lw v0, 0x10($sp)` at entry = the first
  stack-passed arg). a3 and the stack arg pass through word-store →
  halfword-re-read latches D_800ABB8C and D_800ABB94. Field writes,
  all instruction-verified: +0x08/+0x18/+0x24 = 0 (words); +0x10/+0x1C
  = a1 (halfwords); +0x12/+0x1E = a2; +0x14 = a3 & 0xFFFF; +0x16 =
  stack & 0xFFFF; +0x22 = stack & 0xFFFF (the DELAY SLOT of the `jr`);
  +0x20 = 0x10; +0x00 = D_800E07C4; +0x04 = D_800F67C4; +0x0C =
  D_8010C7C4 (words).
- `func_8002A720(D_8016AEA8, s0 = the sp+0x30 buffer, a2 =
  func_8002AAB0, a3 = 0, stack = s2 = 0)` — the stream-system binder.
  Its body: D_800ABB7C = a0 (THE CONTEXT LATCH the callback later
  reads); `func_8005E610(0)` = ResetCallback() + func_8005E7E8(0) (the
  MDEC reset arm: 0x80000000 command word into the D_800983CC cell,
  the D_800983A0/AC request cells zeroed, 0x60000000 list header,
  then func_8005E8F0(D_80098314, 0x20) re-init); **`sw zero, 0xB4($gp)`
  = D_800AB320 = 0 — the end-of-stream cell CLEAR**; `func_8005E7C4(cb)`
  = `DMACallback(1, cb)` — the callback is the MDEC DMA-channel-1
  completion handler; `StSetRing(D_800D07C4, 0x20)`; `StSetStream(0,
  s1 = a3 = 0, -1, 0)`; `func_8002AD54(buf, 0)` (a func_8005F788(0x15)
  event wait loop, then func_8002ACD4(buf) — the initial descriptor
  fill, left black-box this pass).

Before both, the three DESCRIPTOR BYTES: func_8002FD0C loads bytes
0/1/2 of the probe's 24-byte payload (`lbu` sp+0x18/19/1A) into its
own sp+0x30/31/32 and calls `func_8002A7B4(sp+0x30)` = the unaligned
lwl/lwr word copy of the first 4 bytes into D_800ABB84 — the stream
record's opening bytes latched for the pump (func_8002AEA0's mode-3
arm re-feeds from D_800ABB84 via func_8002AD54).

## 2. The D_8016AEA8 field map (every row instruction-verified)

| off | size | wired init | role |
| --- | --- | --- | --- |
| +0x00 | word | D_800E07C4 | decode-option cell A (the index-0 pick) |
| +0x04 | word | D_800F67C4 | decode-option cell B (the index-1 pick) |
| +0x08 | word | 0 (= D_8016AEB0) | ACTIVE-OPTION INDEX: the render loop and the boot loop compute `lw(ctx + (cell << 2))`; TOGGLED 0<->1 per successful block delivery by func_8002AE00 (`lw 0x8($s2)` / `sltiu v0, v0, 1` / `sw 0x8($s2)` — the only writer, in register-offset form: zero NAMED refs to D_8016AEB0 anywhere in the tree) |
| +0x0C | word | D_8010C7C4 | the strip bank base — the MDEC feed source (also read BY NAME as D_8016AEB4 by the boot loop) |
| +0x10 | half | a1 = 0 | the snapshot x: the wait-poll timeout copies it to +0x1C; the callback's DONE boundary is `acc < +0x10 + +0x14` |
| +0x12 | half | a2 = 0 | the snapshot y (the timeout's second copy-out source) |
| +0x14 | half | a3 = 0 | the WIDTH cell: the uploader's strip count (`lh` → `sra 4` = w/16 strips of 16 texels, the +0xF adjust for negative) and the callback's boundary operand; REWRITTEN PER BLOCK by the pump (func_8002AFF4) from the STR header's +0x10 halfword via the gp+0xB8 cache |
| +0x16 | half | stack = 0xF0 | WRITE-ONLY: initialized by func_8002A830, rewritten by the pump (func_8002B004) from the header's +0x12 via gp+0xBC; ZERO readers decoded in the movie row |
| +0x18 | word | 0 | zero-initialized; no other movie-row reference |
| +0x1C | half | a1 = 0 | the STRIP ACCUMULATOR (the callback adds +0x20 per completion and zeroes it on DONE) AND the timeout snapshot destination (+0x1C/+0x1E) |
| +0x1E | half | a2 = 0 | the snapshot pair-2 cell (callback DONE zeroes both) |
| +0x20 | half | 0x10 | the strip HEIGHT-STEP constant: the accumulator step, the uploader's strip width (16 texels), the loop/callback multiplier |
| +0x22 | half | stack = 0xF0 | the strip HEIGHT: the callback's load size (`0x10 * +0x22 >> 1` = 0x780 halfwords) and offset stride (`acc * +0x22 << 1` bytes = acc * 0x1E0), the uploader's strip height, the render loop's per-frame feed size; REWRITTEN PER BLOCK by the pump from the header's +0x12 via gp+0xBC |
| +0x24 | word | 0 | the READY LATCH: the callback's DONE path sets 1; the wait-poll spins while 0, its timeout path sets 1 (stop waiting on later frames), its abort path re-zeroes it before returning -1 |

The three base cells' consumers: `func_8005E6C4(selected, 2)` (called
by BOTH the render loop and the boot loop through the +0x08 index)
is the option-word setter — bit 0x08000000 set/cleared by the a1&1
arm, bit 0x02000000 by the a1&2 arm (wired a1 = 2: SET 0x02000000,
KEEP 0x08000000), then `lhu *base` → func_8005E8F0 (the MDEC
quant/param push through the D_80098398/9C/A0 request cells). The
strip bank D_8010C7C4 is the source of every `func_8005E740(dst,
size)` (= func_8005E984 tail: the decode-request word `(size>>5)<<16 |
0x20`, dst into D_800983A4, size word into D_800983A8, 0x01000200 into
D_800983AC — the MDEC request queue the DMA chain consumes).

## 3. The callback (func_8002AAB0) — the MDEC strip pump

Registered as the MDEC DMA-channel-1 completion handler. Body: reads
the ctx from D_800ABB7C; `acc = lhu(+0x1C); acc += lhu(+0x20)` stored
back; boundary check `acc < lh(+0x10) + lh(+0x14)`:

- CONTINUE: `func_8005E740(bank + acc * lh(+0x22) * 2, lhu(+0x20) *
  lh(+0x22) >> 1)` — the NEXT strip row fed to the MDEC (offset uses
  the ALREADY-INCREMENTED acc, so the render loop's own manual feed of
  bank+0 is strip 0 and the callback feeds strips 1..n-1).
- DONE (func_8002AB3C): `+0x24 = 1` (READY), `+0x1C = 0`, `+0x1E = 0`.

Under the WIRED boot config (+0x10 = 0, +0x14 = 0) the boundary is
`0x10 < 0` = false on the FIRST invocation: the callback fires DONE
immediately — the strip-pump arm never runs, and the ready latch = 1
after the first MDEC completion. A 320-wide config (+0x14 = 0x140)
would pump 20 strips per frame. The wired-0 shape is consistent with
pass 71's cut-boot-path verdict for JP: the machinery is intact but
the boot wiring neutralizes the strip pump.

## 4. The wait-poll (func_8002AB5C) refined

- budget (sp+0x10) = 0x800000; if `+0x24 != 0` jump straight to the
  abort check; else s1 = 1 and fall into the countdown.
- Countdown (func_8002AB88/8002ABC4): budget-- ; on zero → printf(
  D_800209B8 "time out in decoding !\n") + snapshot `lhu +0x10` → +0x1C,
  `lhu +0x12` → +0x1E + `+0x24 = s1 (1)`; then falls into the abort
  check (a timed-out frame STILL honors the end-of-stream cell); else
  re-load +0x24 — while it stays 0 the loop continues.
- Abort check (func_8002ABD4): if `D_800AB320 == 1` → `+0x24 = 0` AND
  budget = -1 (the frame's caller exits the movie); else return the
  budget (the remaining budget on success, 0 after a timeout).

## 5. The D_800AB320 end-of-stream cell — the three-ref census CLOSED

Exactly three gp+0xB4 references exist in the whole g3_jp tree, all in
the movie row (pass 70's four-form census lesson re-applied: the cell
has ZERO named D_800AB320 references — the gp-relative form is the
only access shape):

1. `sw zero, 0xB4($gp)` at 0x8002A758 — func_8002A720, the CLEAR at
   stream setup.
2. `sw v0(1), 0xB4($gp)` at 0x8002AEEC — **func_8002AEEC, the only
   writer of 1**, reached from func_8002AEA0 when BOTH: the pump
   delivered a block (StGetNext succeeded inside the 0x800000 retry
   budget), AND the block's header +0x8 word >= the pump's size arg
   (`sltu v0, v0, s1` = header8 < 0x7530 takes the normal arm), AND
   the pump's mode arg != 3. The mode = func_8002ADA0's a2 = s5
   (1 = the fp == 0 wired arm, 2 = the fp == 1 arm); mode 3 would run
   the pump's own process arm (func_8002A29C + func_8002AD54(
   D_800ABB84, 1)) instead.
3. `lw v1, 0xB4($gp)` at 0x8002ABD4 — the wait-poll's abort arm, the
   only reader.

So D_800AB320 is the STREAM-END SENTINEL: cleared at setup, written
once when an oversized header block arrives in pump mode 1/2, read by
every frame's poll — the movie ends the frame AFTER such a block. The
render loop ALSO carries an earlier end gate on the SAME header field:
`func_8002B20C(sp+0x38)` copies header+0x8 to *a0, and the loop exits
when `header8 >= (s4 + s1) >> 1` = 0x45F (s1 = 0x8BE, the fp == 0
stream-length constant). Two gates on one field, thresholds 0x45F and
0x7530; the loop gate fires first per frame, the sentinel covers the
wait-poll path.

## 6. The pump's block handler and the dims patch

func_8002ADA0(ctx, 0x7530, mode) → func_8002ADD0 loop → func_8002AE50
pump: StGetNext(sp+0x10, &D_800ABB74) with the 0x800000 retry budget
(failure exhaust = v0 0 → StFreeRing(0) + retry loop; func_8002B00C is
the shared return). On delivery:

- header8 < 0x7530 → v0 = 2 (normal block); header8 >= 0x7530 and
  mode != 3 → the sentinel write (above); mode == 3 → the process arm.
- Normal block, mode == 2 (func_8002AEF4's `bne s3, 2` skips): the
  0x50-BYTE payload copy — source = the StGetNext status pointer + 4 +
  `lh(+0x0)`, dest = D_801387C4 (the block bank), word or lwl/lwr loop
  by `(src | dst) & 3`; the header's +0x2 halfword latched to
  D_800ABB9C (func_8002B028 copies it out and returns D_801387C4 — the
  boot loop's reader). Mode 1 (the wired arm) SKIPS the copy — the
  dims patch only.
- func_8002AFB8 (both paths): the header's +0x10/+0x12 halfwords vs
  the cache cells gp+0xB8/0xBC (= D_800AB324/D_800AB328); drift →
  func_8002AFE8 re-caches; func_8002AFF4 then patches the ctx:
  **+0x14 = header +0x10, +0x16 = header +0x12, +0x22 = header +0x12**
  — the STR header carries the frame dimensions and the pump keeps the
  strip geometry live per block (the width cell feeding the uploader's
  strip count, the height cell the strip stride and the feed size).
- Back in func_8002ADD0: a nonzero pump result → func_8002AE00 — the
  +0x08 TOGGLE + `func_8005E674(result, ctx[new index])` =
  MDEC_vlc/MDEC_vlc2 (the VLC decode driver over the other option
  cell) + StFreeRing(result).

## 7. The boot-row loop — an independent ctx consumer

The boot block's own movie loop (func_80022E24 / func_80022EC8 in the
0x80022xxx boot region) performs the SAME index-select + option-set +
feed shape against the SAME ctx: `lw D_8016AEB0` → ctx[idx] →
func_8005E6C4(sel, 2); `lh D_8016AEC8/CA` (= ctx+0x20/+0x22) →
mult → `func_8005E740(lw D_8016AEB4 (= ctx+0x0C), product >> 1)`;
`func_8002ADA0(ctx, lw D_800ABA9C, 2)`; the -1 exit arms
func_8002AD24; the non-exit path func_8002B20C(D_800AC294) (the
header8 copy-out into the cell) + the cell doubled each frame +
func_8002B028. Independent confirmation of the map from the boot side
(with its own budget cell D_800ABA9C and counter cell D_800AC294
instead of the fp-arm constants).

## 8. The EU twins (all instruction-verified)

- ctx = **D_8016AFCC** (JP D_8016AEA8 + 0x124 — the non-uniform BSS
  drift class pass 71 recorded), passed to the EU setup twins at
  0x8002F9E4/0x8002FA00.
- option cells = D_800E0F8C / D_800F6F8C (+0x7C8 both), strip bank =
  D_8010CF8C (+0x7C8) — the uniform +0x7C8 band drift of the strip
  tables.
- end-of-stream cell = **0x800ABB64** (EU gp 0x800ABAB0 + 0xB4; JP
  D_800AB320 + 0x844 — the counters/cache drift class). Same trio:
  clear at 0x8002A748, write-1 at 0x8002AEDC, read at 0x8002ABC4 —
  the EU carve's uniform -0x10 text shift vs JP.
- callback func_8002AAA0, advance func_8002AD90, copy latch
  func_8002A7A4, EU setup pair func_8002A820/8002A710. Same field
  writes (the sh/sw ladder at 0x8002A844..0x8002A898 verified
  instruction-identical).

## 9. Verified vs inferred

Verified (instruction level): every ctx field write in §2; the +0x08
toggle in func_8002AE00; the three-ref census of gp+0xB4; the callback
boundary and DONE path; the poll's budget/latch/sentinel flow; the
pump's dims patch (+0x14/+0x16/+0x22 from the header halfwords via
gp+0xB8/BC); the 0x50-byte mode-2 copy into D_801387C4; the boot loop's
ctx reads; the EU twins' addresses and the trio shape; DMACallback(1)
as the callback registration; StSetRing(D_800D07C4, 0x20) /
StSetStream(0, 0, -1, 0).

Inferred (labeled): the STR header's +0x10/+0x12 halfwords being the
frame width/height (consistent with +0x14 = the uploader's strip count
and +0x22 = the strip stride, but the STR header spec itself is not
decoded here); the MDEC-layer units of func_8005E740's size argument
(the >>5<<16|0x20 request word); the exact retail rhythm of the
+0x08 toggle (per block delivery) vs the per-frame option selection;
the semantic of header+0x8 (the two end gates' thresholds 0x45F and
0x7530 are instruction facts; what the field counts — bytes, sectors,
frames — is not). func_8002ACD4, func_8002A29C, func_8002AD24,
func_8005EA14/5EAAC and the D_800983xx request-cell family stay
black-box.

## 10. Next specific questions

1. func_8002ACD4 (the initial descriptor fill) and func_8002A29C (the
   mode-3 process arm) — the remaining pump black boxes.
2. The D_800983xx MDEC request-cell family (D_80098314/3A0/3A4/3A8/3AC/
   3C8/3CC/3D0) — the DMA chain's shape and who consumes it.
3. The +0x08 toggle's retail rhythm: StFreeRing + the per-delivery
   alternation vs the loops' once-per-frame option reads — which cell
   is live for the frame's actual decode.
4. The STR header field map (+0x0/+0x2/+0x8/+0x10/+0x12) against the
   psyq StHeader layout — would settle the width/height inference and
   the two end gates' thresholds.
5. The 24-byte payload's role in the descriptor buffer (sp+0x18) after
   func_8002FD0C copies bytes 0..2 — does the rest feed
   func_8002ACD4/func_8002AD54 through the sp+0x30 buffer?
