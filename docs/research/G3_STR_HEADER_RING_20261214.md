# R1 pass 75 — the STR header field map via the ring machinery: the
# game's "StHeader" is the 32-byte ring ENTRY and it is a full copy of
# the sector's 32-byte STR header (8-WORD transfer), so the pump's
# header+0x8 word = the STR frame number (both end gates are
# frame-number gates) and header+0x10/+0x12 = the frame width/height
# (the pass-73 width/height inference is structurally confirmed) — plus
# the StGetNext two-output contract, the StCdInterrupt entry lifecycle
# (state halfword 0/1/2/3/4 with every writer pinned), StFreeRing's
# free-from-slot semantics, and the pump-return CORRECTION: the pump
# returns the payload slot pointer (not the code 2), so func_8005E674
# decodes the delivered frame data and the StFreeRing call is
# functional — the ring advances only there

Date: 2026-12-14 (window cron-202612142210, job 540513). Scope: the
vendored psyq stream stack in g3_jp — StSetRing/StClearRing/
init_ring_status/StGetNext/StCdInterrupt(=func_800629D4)/
data_ready_callback/StFreeRing/StSetStream/StSetMask — plus the movie
band's header consumers (func_8002AEA0/8002AEEC/8002AEF4/8002AFB8/
8002AFE8/8002AFF4/8002B00C/8002B028/8002B20C, the render-loop gate in
func_8002FDB8, the fp arms func_8002FC68/8002FCB8/8002FD0C, and the
boot loop's func_80022EC8) and the EU twins (StGetNext = func_80063F8C,
StCdInterrupt = func_80063364, mainmenu_eu's = func_80078948). Docs
only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 73's Next (4) / the worklog Next (1): the STR header field map
(+0x0/+0x2/+0x8/+0x10/+0x12) against the psyq StHeader layout —
settling the width/height inference and the two end gates' thresholds.
Also closes the black-box around StGetNext/StCdInterrupt/StFreeRing
(pass 73 §9's SDK-side residue) and CORRECTS two pass-73 readings
(the pump's return value and what the game's "header pointer" is).

## 1. The ring bank and StSetRing — the layout

`StSetRing(a0, a1)` (0x30 bytes) stores `D_80171E28 = a0` (the ring
bank base) and `D_80171EF8 = a1` (the sector count — the game passes
D_800D07C4 and 0x20 = 32), then calls StClearRing. The bank layout
that StGetNext's arithmetic implies:

- entries table: bank + idx*32 for idx < count — 32-byte ring entries
  (init_ring_status zeroes entry[i].+0x0 for i < a1; StClearRing also
  resets D_80171CF8/D_80171CF0/D_80171CEC (read/fill/next indices),
  D_8016AEA4 (the frame-done flag), D_8016AAB4, D_801651D8,
  D_801474D8);
- data area: bank + count*32 = bank + 1024 — 2016-byte (0x7E0) slots,
  one per sector.

The game's ring = 1024 (entries) + 32*2016 (data) = 0x10000 bytes.

## 2. StGetNext (0xC4) — the two-output contract and the state machine

`StGetNext(&out1, &out2)` (the game: StGetNext(sp+0x10, &D_800ABB74)):

- entry = bank + readIdx(D_80171CF8)*32.
- state = lhu entry+0x0. state == 1 → REWIND: readIdx = 0, and if
  D_80171E18 != 0 clear entry[0].+0x0; re-check entry[0].
- state == 2 → DELIVER: entry+0x0 = 4 (consumed); return 0 with
  *out1 = bank + count*32 + readIdx*2016 (THE PAYLOAD SLOT) and
  *out2 = entry (bank + readIdx*32).
- otherwise → return 1 (not ready) with both outputs UNTOUCHED.

So the game's persistent D_800ABB74 = the ring entry and sp+0x10 = the
payload slot. The pump's 0x800000 retry budget re-calls StGetNext
while it returns 1.

## 3. StCdInterrupt (func_800629D4, 0x5A0) — the sector fill

The CD sector interrupt. Instruction-level flow:

- D_801651DC (set by StSetStream's a0 & 1) selects the player path
  (== 0, the wired config) vs the direct-video register path.
- The fill entry = bank + fillIdx(D_80171CEC)*32 (latched at
  D_80146DBC); requires entry+0x0 == 0 (free) else the busy paths
  (the 4/9 error codes into D_800AA7FC, the ring-jam fix at
  .L80063024/.L80063084 which copies the current entry over bank[0]
  when bank[0].+0x0 == 0 — an 8-word copy).
- **THE HEADER COPY: 8 WORDS (32 BYTES), not 8 bytes** — mem2mem(entry,
  CDbuf + count(D_80170458)*2048 + D_80171E0C, 8, 0) or the dma_execute
  equivalent (channel 3, 8 words, the 0x11000000 descriptor) when
  D_80171E0C == 0. The WORD-count reading is proven by the payload
  copy: 0x1F8 words = 2016 bytes = EXACTLY the slot stride (a byte
  count of 504 would fill a quarter of each 2016-byte slot and leave
  the frame math inconsistent). So each 2048-byte CD chunk =
  [32-byte STR sector header][2016-byte MDEC payload] — 32 + 2016 =
  2048 exactly.
- The payload copy: mem2mem(dataBase + fillIdx*2016 (D_80171E24),
  CDbuf + count*2048 + D_80171E0C + 0x20, 0x1F8 words, last-flag) —
  the +0x20 skip = the 32-byte header; the flag a3 = 1 on the LAST
  sector of a frame.
- Sector classification: lhu entry+0x2 → (v >> 10) & 0x1F compared to
  D_8016AC64 (the StSetStream-zeroed filter cell, == 0 wired) — the
  accept gate; the mode low byte 0x60/0x01 survives only transiently
  (the state writes land at +0x0 right after).
- The frame walk: entry+0x4 = the sector index within the frame,
  entry+0x6 = sectors-in-frame — the last-sector test is
  entry+0x4 == entry+0x6 - 1 (0x800631A4/31AC); on the last sector
  D_8016AEA4 = 1 and the trackers D_801651D8/D_801474D8 clear.
- entry+0x8 (halfword read at 0x80062CF0/0x80062EA0) = the frame
  number: compared against D_80171E18 (the rewind threshold — 0 in the
  wired config, so the rewind path never fires) and latched into the
  tracker D_801474D8.
- **entry+0x1C..0x1F = the CD time code**: the 4 bytes polled from the
  controller port *(D_800AA7BC) into sp+0x28, then lwl/lwr →
  swl/swr into entry+0x1C.
- Tail: entry+0x0 = 3 (filling); fillIdx++; count++; and when
  D_8016AEA4 == 1 (the frame completed) → data_ready_callback:
  entry+0x0 = 2 (READY), fillIdx advance, and the user callback
  D_8016AA44 (StSetStream's a3; the game passes 0).

Entry state lifecycle (all writers pinned): 0 = free
(init_ring_status/StClearRing/StFreeRing), 1 = rewind marker
(StCdInterrupt's jam path .L80062FA8), 2 = ready
(data_ready_callback), 3 = filling (StCdInterrupt tail), 4 = delivered
(StGetNext).

## 4. THE STR SECTOR HEADER FIELD MAP (the deliverable)

The ring entry = a full copy of the sector's 32-byte STR header, so
every field the game reads is the on-disc STR header field:

| off | size | field | in-tree evidence |
| --- | --- | --- | --- |
| +0x00 | u32 | mode (video = 0x80010160) | the +0x2 filter check reads mode>>16; the state machine reuses the low byte (+0x0 halfword cycles 0x60 → 3 → 2 → 4 → 0 after each phase) |
| +0x04 | u16 | sector index within frame | StCdInterrupt's last-sector test (+0x4 == +0x6-1) |
| +0x06 | u16 | sectors in frame | StCdInterrupt's test; **StFreeRing frees exactly +0x6 consecutive entries** |
| +0x08 | u32 | frame number | StCdInterrupt's rewind/tracker reads; the pump's sentinel gate; the render-loop gate; the boot loop's copy-out |
| +0x0C | u32 | (never read in-tree) | no reference anywhere in g3_jp — role unverifiable disc-free |
| +0x10 | u16 | width | the pump's dims patch (func_8002AFB8/AFF4) → ctx+0x14 |
| +0x12 | u16 | height | the same patch → ctx+0x16 AND ctx+0x22 |
| +0x1C | 4 B | (reserved in the format) | OVERWRITTEN by psyq with the sector's CD time code (MMSSFF) |

The psyq StHeader convention matches field-for-field: this IS the
documented StHeader shape (mode / sectorNo / nSectors / frameNo /
... / width / height), implemented as the ring entry.

## 5. The two end gates — both are FRAME-NUMBER gates

- Pump sentinel (func_8002AEA0): header+0x8 (word) >= s1 → if the pump
  mode != 3, func_8002AEEC writes 1 into the end-of-stream cell
  (D_800AB320 = gp+0xB4; EU 0x800ABB64) → the frame's wait-poll aborts
  (return -1) the frame AFTER. The wired s1 = 0x7530 = 30000 — no real
  frame reaches it; it guards the stream terminator.
- Render-loop gate (func_8002FDB8 at 0x8002FE30): header8 >=
  (s7 + sp+0x48) >> 1 exits the movie (func_8002FF0C). s7 = s4 + s1
  precomputed at 0x8002FD18 and sp+0x48 = s7 >> 31 (the sign bit = 0
  for the wired arms), so the threshold = (s4+s1)/2 — the compiler's
  signed-division idiom. The fp arms set s4 = 0 in BOTH configs and
  s1 = 0x8BE (fp == 0, BRIEFN.STR) / 0xA4E (fp != 0, G3ORG.STR) —
  thresholds 0x45F = 1119 and 0x527 = 1319. The consistent reading:
  the movie ends after playing frame 1119 / 1319 — the s1 constants
  are 2x the terminal frame number (74.6 s / 87.9 s at 15 fps are both
  plausible movie lengths). Whether the x2 encodes the interleaved
  audio blocks or is pure authoring idiom is disc-gated (labeled).
- The render loop's `subu s2, header8, (s4+s6)>>1` (s6 = s4>>31 = 0)
  = the raw frame number, passed as a1 to the strip orchestrator
  func_8003025C — the frame-range selector behind pass 70's
  "x 0x80/0xB5" overlay bands.

## 6. THE PUMP-RETURN CORRECTION (banked against pass 73 §6)

func_8002AFF4's tail is `lw $v0, 0x10($sp)` — **the pump returns the
PAYLOAD SLOT POINTER (StGetNext's first out), not the code 2**. The
ori-2s inside func_8002AEA0/8002AEEC are the mode-dispatch marker for
func_8002AEF4's `bne s3, v0` and are clobbered before the return.
Consequences, all instruction-verified:

- func_8002AE00's `func_8005E674(s0 = slot, ctx[new option cell])` =
  the MDEC VLC decode CONSUMING THE DELIVERED FRAME DATA (the frame =
  sectorsInFrame consecutive 2016-byte slots, contiguous by
  construction).
- `StFreeRing(s0 = slot)` is FUNCTIONAL: StFreeRing computes
  slotIdx = (arg - dataBase) / 2016 (the 0x82082083 magic division,
  signed), requires entry[slotIdx].+0x0 == 4, clears sectorsInFrame
  consecutive entry states, and advances the read index by
  sectorsInFrame. The ring's read side advances ONLY here — the pump
  loop is what keeps the stream moving.
- The StGetNext-exhaust retry path's `StFreeRing(0)` is INERT as
  written: slotIdx = (0 - dataBase)/2016 lands outside the table for
  any sane bank, the state==4 check fails, StFreeRing returns 1
  without touching anything. Harmless; labeled.

## 7. The boot loop's independent header consumers (func_80022EC8)

- `func_8002B20C(&D_800AC294)` copies header+0x8 (the frame number)
  into D_800AC294, then the cell is DOUBLED (`sll 1`) — a per-frame
  publish of frameNo*2.
- `func_8002B028(sp+0x10)` copies the +0x2 latch D_800ABB9C (the
  delivered sector's mode>>16 halfword, latched by the pump's mode-2
  arm) and returns D_801387C4 (the 0x50-byte block bank).
- `lh a0, 0x10(D_801387C4)` == -1 skips the publish; else (after the
  D_800AC494 == 1 gate) `sh (a0 << 1), D_800AC16C`. The block bank's
  +0x10 halfword is a -1-terminated field of the copied 0x50-byte
  record — the mode-2 record semantics stay the next pass's item.

## 8. StSetStream (0x88) and StSetMask — the wired config

StSetStream(a0, a1, a2, a3): StSetMask(1); D_801651DC = a0 & 1 (0 =
the ring/player path — the game passes 0); **D_80171E0C = 0** (the
driver's copy-mode cell StCdInterrupt tests); D_8016AA44 = a3 (the
data-ready user callback); D_8016AA4C = the 5th stack arg (the
frame-done user callback); **D_8016AC64 = 0 and D_8016AB60 = 0** (the
filter cells); D_801651D8/D_801474D8 = 0. **a1 and a2 are NOT stored
by this build** — the game's StSetStream(0, 0, -1, 0) passes -1 into
an unused register. D_80171E18 (the rewind threshold StCdInterrupt
tests) is never set by StSetStream — BSS-zero, so the rewind path is
statically dead in the wired config.

## 9. Verified vs inferred

Verified (instruction level): the bank layout arithmetic in
StGetNext/StFreeRing/init_ring_status; the state lifecycle writers
(0/1/2/3/4); the 8-WORD header copy and the 0x1F8-WORD payload copy
(the word-count reading forced by 0x1F8*4 = 2016 = the slot stride
and 32+2016 = 2048); the +0x4/+0x6 last-sector test and StFreeRing's
+0x6 free count; the +0x8 frame-number reads; the +0x1C time-code
copy; the +0x2 filter and StSetStream's cell map; the two end gates'
arithmetic (0x7530; (s4+s1)>>1 with s4 = 0 and s1 = 0x8BE/0xA4E); the
pump-return correction (func_8002AFF4's `lw v0, 0x10(sp)`);
StFreeRing(slot)'s functional free; the boot loop's consumers; the EU
twin addresses (StGetNext func_80063F8C, StCdInterrupt func_80063364,
mainmenu_eu func_80078948).

Inferred (labeled): +0x0 = 0x80010160 for video (the mode word's low
byte is transient under the state writes; the exact retail values are
disc-gated); the s1 = 2x terminal-frame reading of the render-loop
constants; the D_80171E0C cell's exact driver semantics (reset by
StSetStream, tested by StCdInterrupt to pick mem2mem vs dma_execute,
and added into the mem2mem source address); the identity of what the
+0x2 filter REJECTS (audio sectors — no in-tree counter-example);
+0x0C's role. The 0x50-byte mode-2 record copy's slot+0x0/+0x2
semantics remain open (pass 73's mode-2 residue).

## 10. Next specific questions

1. func_8002F6A4 (the movie-band text renderer): the script-record
   walk (s0 = s2+6), the string source, the func_8004471C/80044728
   helpers — the worklog Next (2); the mode-2 record channel
   (D_801387C4's 0x50-byte blocks) is the same lane.
2. The 0x50-byte mode-2 copy's record format: slot+0x0 (the copy
   offset), slot+0x2 (the id latch), the block bank's -1-terminated
   +0x10 field and the D_800AC16C publish.
3. func_8002ACD4 (the initial descriptor fill) and func_8002A29C (the
   mode-3 process arm) — pass 73's remaining black boxes, now with
   the slot/entry vocabulary to decode them against.
4. The D_800983xx MDEC request-cell family and func_8005E674's VLC
   loop — the decode side of the slot (how the 2016-byte slots are
   consumed per frame).
5. When disc links return: the BRIEFN.STR sector bytes would settle
   every labeled inference in §9 (mode words, the +0x0C field, the
   s1 x2 question, the audio-sector filter shape).
