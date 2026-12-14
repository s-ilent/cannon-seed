# R1 pass 77 — the movie CD lifecycle: serial-volume pair, seek/read machine, pump family, seek arms, and the engine entry

Closes pass 75's next-question (3) (`func_8002ACD4` + `func_8002A29C` — pass 73's remaining
movie-band black boxes) and part of next-question (4) (the `func_8005F788`/`func_8005FA0C`
CD-command primitives as seen from the movie band). Scope note: both target functions decode
as something other than pass 73's labels, and the correct reading pulls in the whole
CD/serial lifecycle family around them, so the pass covers that family end to end.

All addresses are g3_jp unless stated. EU twin anchors follow in section 8.

## 1. The two mislabels retired

- `func_8002ACD4` is NOT an "initial descriptor fill". It is the 0x10-byte head of the
  post-seek read-start dispatcher (section 3.3); spimdisasm splits its tail into
  `func_8002ACE4` / `func_8002AD0C` / `func_8002AD14`, all inside TU
  `asm/g3_jp/nonmatchings/func_8002A2DC.s` (the fragments are fall-through code, not
  independent functions).
- `func_8002A29C` is NOT a "mode-3 process arm". It is the 0x28-byte MUTE primitive:
  `SsSetSerialVol(0, 0, 0)`. The pump's mode-3 arm CALLS it (section 4.3); the stop routine
  and the seek arms call it as their first act.

## 2. The serial-volume pair and the cells behind it

- `func_8002A29C` (0x8002A29C, 0x28): MUTE — `SsSetSerialVol(0, 0, 0)`.
- `func_8002A26C` (0x8002A26C, 0x30): RESTORE — `SsSetSerialVol(0, D_800ABB64, D_800ABB6C)`
  (both `lhu`). `D_800ABB64`/`D_800ABB6C` = JPgp+0x8F8/0x900 (gp base 0x800AB26C, the
  pass-73 derivation).
- THE WRITER: `func_80029DC0` (0x80029DC0, 0x6C, the tail of the boot sound-apply chain that
  begins as the VAB walk `func_80029D64` — SsUtGetVabHdr + the 62-entry VAG attribute loop
  `s0 < 0x3E`): stores ONE value into BOTH cells (`sh v0, D_800ABB64; sh v0, D_800ABB6C`),
  `SsSetSerialAttr(0, 0, 1)`, re-reads the two cells into `SsSetSerialVol(0, ...)`,
  `SsSetStereo()`, `SsUtGetVBaddrInSB(*s1)`. The stored value: 0x65 (101) when
  `D_800ABF9C != 0`, else 0x7F (127). So the two cells are the game-wide serial (CD-DA)
  volume settings, and the movie's RESTORE arm re-applies exactly what the mixer initialized.
- Sibling fragment `func_8002A22C` (0x8002A22C): `SsSetSerialVol(0, (short)x, x)` with
  `x = mflo` of the CALLER's division (tail-fragment split; zero named callers). Same family,
  not movie-wired.

## 3. The seek/read machine (the LIBCD face)

### 3.1 The command primitive `func_8005F788(cmd, param, cb)` (0x8005F788, 0x148)

LIBCD member: `cmd & 0xFF` indexes the per-command callback table `D_800AA3EC` (`cmd*4`),
`D_800AA46C` = the command-queue lock cell (saved/set zero/restored), `D_800AA47C` = the
drive status byte. A 3-attempt counter (`s0 = 3`) drives `CD_shell` on failure paths;
`CD_cw(cmd, param, cb)` is the enqueue write. Special case `cmd == 0x10` (CdlGetlocL): when
the drive status has bit 0x20 set, shell out immediately. Semantics pinned: "issue CD
command `cmd` with `param` and completion-callback plumbing, retried".

### 3.2 The read primitive `CdRead2(mode)` (LIBCD, g3_jp 0x80061EA0, extent 0x94; curated row,
sdk_members.py + sig-db)

- `s0 = a0` (the MODE, one argument — the movie call passes a1/a2 stale).
- `func_8005F788(0x0E /* CdlSetmode */, sp+0x10, 0)` with `[sp+0x10] = (byte)mode` (the
  `sb s0, 0x10(sp)` sits in the jal's delay slot).
- `mode & 0x100` gates the interrupt wiring: `func_8005FBA8(&data_ready_callback)` =
  `DMACallback(3, cb)` (DMA channel 3 = CDROM) and `func_8005F758(&StCdInterrupt)` = swap
  the CD-event handler into `D_800AA470` (returns the previous handler).
  Inside that gate, `mode & 0x20` sub-selects: SET → `D_801651E0 = 0` +
  `printf("waring:old type streaming mode in CdRead2\n")` (D_80021F7C, the LIBCD typo
  verbatim); CLEAR → `D_801651E0 = 1`. `D_801651E0` = the streaming-mode selector, read by
  StCdInterrupt at 0x80062B7C (the sector-fill dispatcher branches on it — the new-vs-old
  streaming path).
- Tail: `func_8005F788(0x1B /* CdlReadS */, 0, 0)` — start the streaming read. The return
  value is the ReadS acceptance, which is what the movie loop retries on.

### 3.3 The read-start dispatcher `func_8002ACD4(flag)` (0x8002ACD4, 0x10 + fall-through chain)

```
func_8002ACD4:  prologue (ra, s0); s0 = a0
  -> falls into func_8002ACE4:
       do { } while (CdRead2(0x1E0) == 0);        // re-issue Setmode(0xE0)+ReadS until accepted
       if (s0 != 0) { func_8002A26C(); }          // RESTORE serial volume
       else         { func_8002A29C(); }          // MUTE
       -> func_8002AD14 epilogue
```
`0x1E0` = 0x100 | 0x80 | 0x40 | 0x20: double-speed + real-time + sub-header-filter mode bits,
the St-callback wiring bit, and — since 0x20 IS set — `D_801651E0 = 0` + the old-type
warning on every movie start. (The wired retail path therefore always runs the
`D_801651E0 = 0` streaming mode for the movie band; see section 10 open questions.)

### 3.4 The seek-and-start `func_8002AD54(loc, flag)` (0x8002AD54, 0x1C + tail `func_8002AD70`)

`s0 = loc; s1 = flag`; retry loop `do { } while (func_8005F788(0x15 /* CdlSeekL */, loc, 0) == 0)`;
then `func_8002ACD4(flag)` — seek until accepted, then start the read and dispatch the
volume arm by the flag.

### 3.5 The stream stop `func_8002AD24(void)` (0x8002AD24, 0x30)

`func_8002A29C()` (mute) then `func_8005FA0C(0x9 /* CdlPause */, 0, 0)` — the drive paused
and CD-DA silenced. (Same LIBCD face as 3.1; prior notes' "command 9" confirmed as CdlPause.)

## 4. The pump family, extended (pass-75 vocabulary instruction-level confirmed)

`func_8002ADA0(ctx, sentinel, mode)` (0x8002ADA0): `s2 = ctx; s3 = sentinel; s4 = mode;
s1 = 0x800000` (the outer block budget) → `func_8002ADD0`:

- `func_8002AE50(ctx, sentinel, mode)`: `s0 = 0x800000` → `func_8002AE78`:
  `StGetNext(&sp+0x10, &D_800ABB74)` retried while it returns 1 up to 0x800000 attempts;
  exhausted → return 0 (the `-1` caller arm never fires from here — see below).
- Delivered → `func_8002AEA0`: `entry = D_800ABB74`; `frameNum = lw entry+0x8` (pass 75's
  frame-number field, now read at the instruction level). `frameNum < sentinel` → normal
  path with v0 = 2. ELSE the end arm: `mode == 3` → **the rewind arm**: `func_8002A29C()`
  (mute) + `func_8002AD54(D_800ABB84, 1)` (seek BACK to the saved start loc + read +
  RESTORE volume) then v0 = 2; `mode != 3` → `func_8002AEEC`: **`gp+0xB4 = 1`** —
  the end-of-stream cell `D_800AB320` (JPgp+0xB4, pass 73's cell) — then v0 = 2. The
  end block itself still flows into the dims patch and returns the slot pointer, so the
  caller decodes and frees the terminator frame, and the end-of-stream cell tells it to
  stop on the next tick.
- `func_8002AEF4` (mode == 2 only): THE MODE-2 RECORD CHANNEL, now complete:
  `offset = lh slot+0x0`, `id = lhu slot+0x2` → `D_800ABB9C`; **`sp+0x10 += 4`** — the
  payload pointer ADVANCES PAST the 4-byte record header, so the VLC decode (and the pump's
  return) begin at slot+4 in mode 2; source = slot+4+offset; copy 0x50 bytes into the block
  bank `D_801387C4`, alignment-selected loops (`func_8002AF8C` word copy /
  `func_8002AF38` lwl-lwr copy). Pass 75's "+0x0 copy offset, +0x2 id latch" confirmed with
  the +4 advance added.
- `func_8002AFB8`/`func_8002AFE8`: the dims cache — `gp+0xB8` (`D_800AB324`) vs
  `lhu entry+0x10` and `gp+0xBC` (`D_800AB328`) vs `lhu entry+0x12` (pass 75's width/height);
  differ → update the cache.
- `func_8002AFF4`: the dims patch `ctx+0x14 = cached width; ctx+0x16 = ctx+0x22 = cached
  height`; **return `lw v0, 0x10(sp)`** — pass 75's pump-return correction confirmed at the
  instruction level: the (advanced) payload slot pointer is the internal return.
- Back in `func_8002ADD0`: `slot != 0` → `func_8002AE00`: `idx = ctx+0x8` toggled via
  `sltiu/sw` (0 <-> 1); `optionCell = *(ctx + idx*4)` (the +0x00/+0x04 double-buffered pair);
  `func_8005E674(slot, optionCell)` (the MDEC VLC decode over the delivered frame);
  **`StFreeRing(slot)` — the functional free** (pass 75's correction, now at its exact call
  site); return 1. `slot == 0` → budget-- → `StFreeRing(0)` (the inert free — pass 75) →
  retry; budget exhausted → return -1.
- Caller-visible pump returns: **1** (one block delivered+decoded+freed) or **-1** (the
  8M budget exhausted). The slot pointer never escapes `func_8002ADD0` — pass 75's
  "the pump returns the payload slot pointer" is the INTERNAL AE50/AFF4 return.
- `func_8002B20C(out)` (0x8002B20C): `*out = lw entry+0x8` — the frame-number getter; the
  render loop's per-frame poll.

## 5. The seek arms

- `func_8002A7B4(locPtr)` (0x8002A7B4, 0x24): `memcpy(&D_800ABB84, locPtr, 4)` — the
  4-byte CdlLOC {minute, second, frame, pad} SAVE. THE writer of the saved start loc
  (D_800ABB84-87, initial .byte 0x00 in data_80080048). Callers: the engine init
  (0x8002FD40).
- `func_8002B048(slot)` (0x8002B048, 0x84): MUTE → `func_8005F788(0x10 /* CdlGetlocL */,
  0, sp+0x10)` → copy the first three result bytes into sp+0x18 →
  `lba = func_8005FD90(loc) + slot*10` (`s1*5*2` ladder) → `func_8005FC8C(lba, loc)`
  (the matched C `CdIntToPos`-shape row, src/func_8005FC8C.c) →
  `func_8002AD54(loc, 1)` (seek + read + RESTORE). The LIVE-GetlocL restart variant.
  Sole caller: sces_00269's func_800272A0 (the EU boot's own copy — per-target names).
- `func_8002B0CC(slot)` (0x8002B0CC, 0x80): same shape but the base loc comes from the
  SAVED cells `D_800ABB84/85/86` (mute → lba = savedLBA + slot*10 → CdIntToPos →
  seek+read+RESTORE). The SAVED-LOC restart variant. Callers: the boot restart arm
  `func_80023248` (`slot = lhu D_800AC538 >> 1`) and the engine init (0x8002FDA0,
  `slot = (s4+s6)>>1` = 0 with the wired fragment constants).
- `func_8002B14C(slot)` (0x8002B14C, 0x78): DEAD — zero callers, named or raw
  (`53AC000C` absent tree-wide). Same shape with a +slot*1 LBA adjustment (not *10) —
  the un-wired third variant.
- `func_8005FD90(loc)` (0x8005FD90): `CdPosToInt` shape — BCD decode of
  min·60·75 + sec·75 + frame (75 sectors/second).

So "restart the movie at slot k" = seek to `savedStartLBA + 10*k` sectors: the STR files'
chapter/restart points are 10-sector quantized, and the boot's `D_800AC538 >> 1` halves
the doubled counter back into the slot index.

## 6. The engine

`func_8002FC68(selector, movieFileId)` (0x8002FC68, 0x50): `fp = a0`; `sp+0x40 = 0`
(the exit-code cell, read by the exit tail). `fp == 0` → THE BRIEFN CONFIG: `a1 = 4` (the
movie file id fed to the opener), `s5 = 1` (pump mode 1 — NO record copy),
`s2 = s4 = 0`, `s1 = 0x8BE` (= 2 x 1119 terminal frames). `fp != 0` → THE G3ORG CONFIG:
`s5 = 2` (pump mode 2 — the record channel), `s2 = s4 = 0`, `s1 = 0xA4E` (= 2 x 1319).
Pass 75's terminal-frame constants confirmed from the engine side.

- `func_8002FCCC`: `func_8002A8AC(sp+0x18)` opens the movie file record (a1 = the id,
  `sltiu a1, 0xA` bounds check; the >= 10 arm prints via func_8002B224 and returns 0);
  v0 == 0 → `printf("file not found\n")` (D_80020B64) + StopCallback + func_8004B074 +
  `exit()` — the hard fail.
- `func_8002FD0C` (the init): `s7 = s4+s1` (the length constant), `sp+0x48 = s7>>31`
  (the pass-75 sign-bit cell); the record bytes sp+0x18/0x19/0x1A → sp+0x30;
  `func_8002A7B4(sp+0x30)` — SAVE the start loc; `func_8002A830(ctx, 0,0,0, stack 0xF0)`
  (the pass-73 full init); `func_8002A720(ctx, locBuf, func_8002AAB0, 0, stack s2)` — the
  stream binder WITH THE START LOC and the strip-pump callback (pass 73's args now pinned);
  `func_8002ADA0(ctx, 0x7530, s5)` — PRIME the first block;
  `func_8002B0CC((s4+s6)>>1)` — re-seek to the saved loc (slot 0);
  `func_8004B958(1)`; `gp+0x120 = gp+0x11C = 0`.
- `func_8002FDB8` (the frame body): `idx = D_8016AEB0` (ctx+0x8, the index cell — NOTE: a
  NAMED `lw` here at 0x8002FDB8; see section 9 correction (c)); the option cell
  `*(ctx + idx*4)` → `func_8005E6C4(cell, 2)` (the per-frame MDEC option set);
  the strip prime `(ctx+0x20 * ctx+0x22)>>1 = 0x780` → `func_8005E740(ctx+0x0C, 0x780)`;
  `func_8002ADA0(ctx, 0x7530, s5)` — the per-frame pump; v0 == -1 → exit;
  `func_8002B20C(sp+0x38)` — the current frame number; the exit gate
  `NOT (frameNow < (s7 + sp+0x48)>>1)` → exit (pass 75's threshold, engine-side confirmed;
  the wired arms carry sp+0x48 = 0); `func_8002FF48()` — the skip gate (below), 1 → exit;
  `s2 = frameNow - (s4+s6)>>1` — THE RELATIVE FRAME (the pass-75 subu reading; the overlay
  bands' key); `GsGetActiveBuff()`; `func_8005DBE0(D_8014773C + buff*0xE1)` (the per-buffer
  work-area selector, stride 0xE1 — open question); `s1 = D_8016AF20 + buff*0x14` (the
  driver context, pass 64's stride); `GsClearOt(0, 0, s1)`; `fp == 1` →
  `func_8003025C(s1, s2)` (the strip orchestrator with the relative frame — pass 70's
  overlay bands; skipped when fp != 1).
- `func_8002FECC` (the frame tail): `func_8002AB5C(ctx)` — the abort poll, -1 → exit;
  `VSync(4)`; `GsSwapDispBuff()`; **`func_8002AC04(ctx, buffIdx)`** — the presentation
  call (the runbook Phase-D target's JP twin — its call context NOW PINNED:
  a0 = D_8016AEA8, a1 = the active buffer index); `GsDrawOt(s1)`; loop.
- `func_8002FF0C` (the exit): `func_8002AD24()` (mute + CdlPause);
  `lw v0, 0x40(sp)` — the exit code; epilogue. sp+0x40 has no nonzero writer in the walked
  fragments (open question).
- `func_8002FF48`/`func_8002FF68`/`func_8002FF90`/`func_8002FF94`/`func_8002FFA4`
  (the skip gate): `func_80026D6C()` once; then controller index `s0 = 0..3`
  (`slti s0 < 4` loop): `func_800270E8(sp+0x10, sp+0x12, s0, 2)`; -1 or
  `v0 & 0xFE == 0` → next controller; ANY nonzero button mask (bit 0 stripped — the
  connected/sticky bit reading is labeled) → return 1. The movie aborts on a button press
  from any of the four ports.

## 7. The boot wiring

- The boot data row at 0x80022594 (`data_80022878.data.s`): `.word 0x0C00BF1A` =
  `jal func_8002FC68` with delay slot `addu a0, zero, zero` — **the boot starts the BRIEFN
  movie (fp = 0)**; the engine's own fp==0 arm supplies `a1 = 4`. Immediately after, the
  boot re-opens the movie file record itself (`jal func_8002A8AC` at 0x800225B0 on
  sp+0x20) with the same "file not found" → printf + StopCallback + exit fail chain.
- The boot restart arms (disassembled TU func_80022AFC): `func_800231F8` —
  `D_800AC53A == 1 && D_800AC534 == 1 && D_800AC536 == 5` → `sw a0, 0(gp)` +
  `func_8002AD24()` (the stop arm); the `D_800AC536 != 5` arm → `func_80023248`:
  `gp+0 = gp+0xC = 0`, `func_8002B0CC(lhu D_800AC538 >> 1)` (the restart arm), tail
  `func_80023260` clears `D_800AC53A`.
- The boot pump call at 0x80022EA4: `func_8002ADA0(ctx, lw D_800ABA9C, 2)` — mode 2 (the
  record channel) with the budget CELL as the sentinel (the movie engine passes the
  literal 0x7530; the boot loop's sentinel is a variable).

## 8. The EU twins

- Mute/restore pair: EU `func_8002A25C` = `SsSetSerialVol(0, D_800AC3A8, D_800AC3B0)` and
  EU `func_8002A28C` = the mute, in `asm/g3_eu/nonmatchings/func_800280A0.s`. The cells sit
  at EUgp+0x8F8/0x900 (gp base 0x800ABAB0) — the SAME gp offsets as JP, confirming the
  module-relative layout.
- The pump + engine + seek arms: the signature words of `func_8002AE00` (the sltiu toggle),
  `func_8002AFF4` (the dims patch `sh 0x14(s2)`), `func_8002B048` (the s1*10 ladder), and
  the engine init (`s7 = s4+s1`, `addu s7, s4, s1` word 0x21B89102) all hit
  `asm/g3_eu/nonmatchings/func_8002A2CC.s` — the identical EU TU at its own address base
  (the movie band's -0x10 shift; per-function deltas vary, do NOT assume a uniform shift
  across TU boundaries).
- The EU boot-side pump lives in the boot data rows (the scan lane's surface), mirroring JP.
- g3org_eu carries its own module-local binder copy `func_8002A720` (0x3C bytes) —
  per-module copies, same roles.

## 9. Corrections banked against earlier passes

(a) `func_8002ACD4` "initial descriptor fill" → RETIRED: the post-seek read-start
dispatcher (Setmode+ReadS retry + volume flag arm). (b) `func_8002A29C` "mode-3 process
arm" → RETIRED: the mute primitive; the mode-3 arm is `func_8002AEA0`'s rewind branch.
(c) Pass 73's "D_8016AEB0 — ZERO named refs in the tree" → AMENDED: the render loop reads
it BY NAME at 0x8002FDB8 (`lui/lw %hi/%lo(D_8016AEB0)`); the register-offset toggle in
`func_8002AE00` remains the only writer. (d) Pass 75's "the pump returns the payload slot
pointer" → PRECISED: the slot pointer is the INTERNAL `func_8002AE50` return feeding
`func_8002ADD0`'s s0; the caller-visible pump values are 1 (delivered) and -1 (budget).

## 10. Verified vs inferred, and the open questions

VERIFIED (instruction-level, addresses above): every flow arrow, the two volume cells'
writer and values, `CdRead2`'s full body including the 0x100/0x20 gates and the old-type
printf string, the CdlSeekL/CdlGetlocL/CdlSetmode/CdlReadS/CdlPause command ids, the pump's
frame-number gate / end-of-stream write / mode-2 record copy with the +4 advance / dims
cache + patch / toggle + option-cell select + VLC + functional free, the seek arms' LBA
arithmetic (10-sector quantization) and the dead third arm, the engine's fp configs,
length constants (0x8BE/0xA4E), saved-loc mechanism, skip gate's four-port loop, and the
boot-side wiring addresses.

INFERRED (labeled): the `v0 & 0xFE` bit-0 strip = a connected/sticky flag in
`func_800270E8`'s return; the 10-sector chapters' meaning (restart quantization vs
lead-in); `D_801651E0 = 0` at movie start = the movie band intentionally running the
"old-type" streaming path (the warning prints on every start); the exit-code cell
sp+0x40 staying 0.

OPEN QUESTIONS:
1. Which caller passes pump mode 3? The census'd sites pass 1 (BRIEFN engine fragment) and
   2 (G3ORG fragment + the boot). If none exist, the rewind arm is statically unreachable
   and the "looping movie" reading is refuted — needs a repo-wide mode census
   (the g3org modules + EU boots).
2. The G3ORG path's movie file id: the fp==0 arm sets `a1 = 4`; the fp!=0 arm leaves a1 to
   the caller. The boot row sets only a0 = 0. Where does the G3ORG start chain set a1
   (g3org module data rows)?
3. `func_80026D6C`/`func_800270E8` (the skip gate's pad primitives) — decode and name.
4. The exit-code cell sp+0x40: any nonzero writer?
5. `func_8004B958(1)` and `func_8005DBE0(D_8014773C + buff*0xE1)` (the 0xE1-stride
   per-buffer work area) — un-decoded.
6. The `func_8002A720` binder's own body tail (the loc flow into StSetStream/seek) —
   pass 73 walked the head; the tail's loc→seek handoff to `func_8002AD54` is now
   implied by this pass but not re-walked instruction-by-instruction.
7. When disc links return: BRIEFN.STR's sector bytes settle whether the 10-sector
   quantization is chapter lead-in or restart granularity (section 5), and whether the
   record header {offset, id} really sits at slot+0 (the +4 advance).
