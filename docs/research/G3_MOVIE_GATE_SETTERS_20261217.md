# R1 pass 99 — the attract-movie gate D_800AB26C closes: the setter block,
# the pump-arm polarity, the VSync pacer, and the ABF9C-keyed record tables

Closes fire-41's Next (1) trace-buffer gate polarity follow-up ("which arm
of func_80022E24 refreshes the ring entry on decode ticks — the
D_800AB26C setters func_800231F8/func_80023248 decoded") and fire-42's
carried copy of the same item. All addresses g3_jp unless marked; builds
on passes 6/72/73/75/77/90/93/94/95/96/97/98; docs only, zero tree change.

## 1. The gate cell: identity, boot value, and the complete reader/writer map

`D_800AB26C` (`*($gp)`, the crt0-pinned `GP = 0x800AB26C`, pass 93) is the
ATTRACT-MOVIE SYSTEM MASTER FLAG: **0 = the per-tick STR pump machinery is
live, 1 = stopped**. It boots 0 from the image data region (baseline bytes
`00000000` at 0x800AB26C; not bss-zeroed by choice — the value ships in
the image), so the boot movie decodes from the very first master-loop tick
with no initializer call. Every reference site, complete:

Writers (exactly four stores, three of them in the setter block):
1. `func_800231F8` at 0x80023234 (`sw a0, 0($gp)` with a0 = 1) — THE STOP
   ARM (below).
2. `func_80023248` at 0x80023250 (`sw zero, 0($gp)`) — THE RESTART ARM.
3. `func_80023248` at 0x80023254 (`sw zero, 0xC($gp)`) — the companion
   `D_800AB278` cleared with it (the trio, §4).
4. `func_80023BB8` at 0x8002344C/0x80023450 (`sw s4, 0($gp)`;
   `sw s4, 0xC($gp)`) and `func_80023C5C` at 0x8002348C/0x80023490
   (`sw zero, 0($gp)`; `sw v1, 0x10($gp)`) — the SEQUENCE-RECORD WALK's
   trio cycle over {gate, D_800AB278, D_800AB27C} (§8; decode of that walk
   stays open, adjacent to pass 87 open (c)).

Readers (six decision sites + the pacer):
1. `func_80022E24` at 0x80022E27 (`lw v0, 0($gp)`; `bnez ->
   func_80022EC8`) — the master-loop head pump gate (§2).
2. `func_80022FE4` at 0x80023174/0x8002317C (`bnez -> func_800231B0`) —
   the frame-finalize tail: gate != 0 skips the stream-wait poll
   `func_8002AB5C` (§3).
3. `func_800231B0` at 0x800231B0 (`lw v1, 0($gp)`; `bne v1, 1`) — the
   VSync pacer mode select (§5).
4. `func_80042A20` (MAIN_SEQUENCE) at 0x80042AC4 (`lw v0, %lo(D_800AB26C)`;
   `beq v0, s1(=1) -> func_80042BF0`) — gate == 1 (movie stopped) runs the
   pass-12 blind TICKER unconditionally; gate == 0 (movie live) runs the
   `func_80030BEC` pair (AC29C = 0 then s0) and only falls into the ticker
   through the AC0DC != 0 branch at 0x80042B00.
5. `func_800444B0` (the head-pipeline member) at 0x800444B4: gate == 0 →
   `AC014 = 0` + `AC2CC = &D_80166360` (the Communication Buffer base,
   pass 6's schema); gate != 0 → `gp+0x798/0x79A (0x800ABA04/06) = 0` +
   `ABC14 = &D_8014419C` + `ABC1C = &D_801443F4` — the request-target
   pointer swap between the comm-buffer producer and the sequence-record
   pair.
6. `func_8003F79C` at 0x8003F7A0 (`bnez -> func_8003F7D4`): the script
   note-on tick (`func_80029FC0(0xB)` — pass 15's executor) runs ONLY
   while gate == 0; gate != 0 skips the whole sound tick.

The cell is therefore SHARED between the movie machinery (1/2/3) and the
sequence/comm-buffer subsystem (4/5/6 + the §8 walk) — pass 6's
"comm-buffer gate" label covers the second half; this pass names the whole
system the attract loop's mode flag.

## 2. The pump arm and THE POLARITY ANSWER

`func_80022E24` (0xA4) is the master loop's FIRST head-pipeline call
(`jal func_80022E24` is the very first instruction of `func_80042C90`'s
loop body at 0x80042C90). Full flow:

```
v0 = *($gp)
if (v0 != 0) goto func_80022EC8            ; gate set: skip the decode pump
; gate == 0: the decode pump
a0 = D_8016AEA8[lw D_8016AEB0]             ; the movie-ctx table, indexed
jal DecDCTin(a0, 2)                        ; func_8005E6C4 = DecDCTin
a1 = (lh D_8016AEC8 * lh D_8016AECA) >> 1  ; the dims product halved
jal DecDCTout(D_8016AEB4, a1)              ; func_8005E740 = DecDCTout
v0 = func_8002ADA0(&D_8016AEA8, lw D_800ABA9C, 2)  ; the pass-77 pump
if (v0 != -1) goto func_80022EC8           ; DECODE TICK: same writer
jal func_8002AD24                          ; mute + CdlPause (pass 77 §3.5)
j func_80022FD4                            ; SKIP writer AND view block, return
```

**THE ANSWER: the ring entry refresh is NOT gated by the flag cell.**
`func_80022EC8` (the AC294 refetch+double writer, pass 95) is entered by
BOTH arms — the gate-set arm (`bnez`, the movie machinery stopped) AND the
decode-success arm (`func_8002ADA0` returned 1, a frame delivered+decoded+
freed). The ONLY path that skips the writer is the pump's -1 budget
exhaustion path (8M-retry timeout, pass 77 §4), which also skips the
`func_80022F24` view/OT block (GsSetRefView2 + GsGetActiveBuff +
func_8005DBE0 + GsClearOt + func_80025944(9) + the AC164 store at
0x80022FD0) and returns through `func_80022FD4` (which is `func_80022E24`'s
own epilogue — `lw ra, 0x20($sp)` matches its 0x28 frame; the spimdisasm
row split hides the flow). On every normal tick — decode or not — AC294
ends as `ring_frame << 1` (pass 95's corrected refetch+double) and the
view/OT block runs.

The `func_80022EC8` tail detail (completing pass 95): after the double,
`func_8002B028(sp+0x10)` stores `D_800ABB9C` (the mode-2 record id, pass
77 §4) into sp+0x10 and RETURNS `&D_801387C4` (the record-block bank);
`lh a0, 0x10(&D_801387C4)` = the block's +0x10 halfword; if it is not -1
AND `lh D_800AC494 == 1`, then `D_800AC16C = a0 << 1`. So the demo-clock
cell AC16C is fed from the MODE-2 RECORD BLOCK's +0x10 field — the same
0x50-byte bank the pass-77 record channel fills per delivered frame —
complementing the card-midlayer note's `func_80044B7C` feeder with the
pump-side feeder. (The -1 sentinel test means an unset record block never
arms the clock.)

## 3. The frame-finalize tail and the setter block

`func_80022FE4` (0x1CC + the split tail) is the master loop's LAST
tail-pipeline call (jal at 0x80042D18). After the render chain and the
three trace-buffer clears (0x80023154..0x80023168, pass 94) and
`func_8002334C`, the tail:

```
v0 = *($gp)
if (v0 != 0) goto func_800231B0            ; stopped: no poll
v0 = func_8002AB5C(&D_8016AEA8)            ; the stream-wait poll (pass 72)
if (v0 != -1) goto func_800231B0           ; still running: pacer + setter
jal func_8002AD24                          ; -1: mute + CdlPause
j func_800232C0                            ; skip the setter entirely
```

`func_800232C0` is `func_80022FE4`'s own epilogue (`lw ra, 0x1C($sp)`
matches the 0x20 frame) — so a -1 poll tick ends the frame WITHOUT the
setter and without the VSync pacer. `func_800231B0` (0x800231B0, 0x20) is
the row-split continuation, not a separate function: the two branches at
0x8002317C/0x80023198 jump into it mid-body.

## 4. The setter's three arms

```
func_800231B0: if (*($gp) == 1) VSync(4) else VSync(0)
func_800231D8: if ((v0 = lh D_800AC59C) != 0) D_800AC59C = v0 - 1
               (fallthrough either way)
func_800231F8: if ((v1 = lh D_800AC53A) != 1) goto func_80023268  ; NORMAL
               if ((a0 = lh D_800AC534) != v1) goto func_80023260 ; CLEAR-STATE
               if ((v1 = lh D_800AC536) != 5) goto func_80023248  ; RESTART
               *($gp) = a0 (= 1)                                  ; STOP
               jal func_8002AD24                                  ; mute+pause
func_80023260: D_800AC53A = 0
func_80023248: *($gp) = 0; D_800AB278 = 0
               func_8002B0CC(lhu D_800AC538 >> 1)                 ; RE-SEEK
func_80023268: func_80024580(); func_8002343C(); GsSwapDispBuff();
               func_8002AC04(&D_8016AEA8, lw D_800ABA94); GsDrawOt(...)
```

- **NORMAL arm** (`D_800AC53A != 1`): the per-frame display submit —
  swapbuffers + `func_8002AC04` (the decoded movie buffer's strip blit,
  pass 77 §6's presentation call) + the OT draw. THIS is what puts the
  boot movie's frames on screen; there is no separate movie-present path.
- **CLEAR-STATE arm** (`AC53A == 1 && AC534 != 1`): clear AC53A only — a
  no-submit tick, back to normal next tick.
- **RESTART arm** (`AC53A == 1 && AC534 == 1 && AC536 != 5`): gate = 0,
  `D_800AB278 = 0`, then `func_8002B0CC(AC538 >> 1)` = pass 77 §5's
  saved-loc restart: mute → `CdPosToInt(D_800ABB84)` +
  `(AC538>>1)*10` sectors → `CdIntToPos` → CdlSeekL retry + CdRead2(0x1E0)
  + RESTORE serial volume. AC53A then cleared. The movie continues on the
  next pump tick from the new position — the attract sequence's
  chapter-jump.
- **STOP arm** (`AC53A == 1 && AC534 == 1 && AC536 == 5`): gate = 1,
  mute + CdlPause, AC53A cleared. The movie machinery ends for good; the
  loop continues at the VSync(4) pace with the ticker driver.

`D_800AC59C` (the countdown that falls through into the setter every
tick) is a one-shot DELAY cell armed by the sequence steps in
"only-if-zero" form (e.g. 0x80040ACC: `if AC59C == 0: AC59C = 8`; six
read+arm pairs at 0x80040ABC/0x80040B98/0x80040EE8/0x80040FB4/0x8004130C/
0x800413D8, one sh at 0x800432B0, the resets 0x800448B0/0x80044A50) and
read as a gate by the §8 walk (0x80023C0C) — it delays the trio cycle by
the armed tick count, decrementing once per frame-finalize.

## 5. The VSync pacer, instruction-level

`VSync(a0)` (0x8004B1C0, 0x148, SDK row): a0 < 0 or a0 == 1 → return the
counter delta immediately (poll); a0 == 0 → `v_wait(counter_target, 0)`
(one vblank); a0 >= 2 → `v_wait(counter_target, a0-1)` (a0 vblanks).
`v_wait` (0x8004B308, 0x9C) spins until the D_800974D0 vblank counter
passes the target, timeout-guarded by a `count << 15` spin budget; on
timeout it prints `"VSync: timeout\n"` (D_80021700) and re-arms
ChangeClearPAD(0) / ChangeClearRCnt(3, 0). So the frame-finalize pacer is:

- gate == 0 (movie live): **VSync(0) = one vblank per master-loop tick**
  — the 60 fps movie pace;
- gate == 1 (movie stopped): **VSync(4) = four vblanks per tick** — the
  attract sequence's steady state runs the whole loop at ~15 fps.

This is the first instruction-level ground for the attract loop's frame
rate split; pass 90's "loops while AC4F4 != 1" master loop therefore runs
at two speeds keyed by the same flag.

## 6. The arming chain: func_8004525C is the MOVIE-RECORD ARMER, not a timer

The chain that fills the setter's state cells:

```
func_8004525C(a0) [0x8004525C]: AC51C = a0 (sh); AC3DC = 0 (sh);
                                jal func_800452AC(a0)
func_800452AC(a0) [0x800452AC]: v1 = a0 << 3
                                base = (D_800ABF9C != 0) ? D_8008B418
                                                         : D_8008B208
                                goto func_800452DC with v1 = base + v1
func_800452DC    [0x800452DC]: AC534 = lhu row+0; AC536 = lhu row+2;
                                AC538 = lhu row+4
                                if (ABF9C == 0) AC538 = row4 + 0x1E  ; +30
                                else goto func_80045320 (delay v0 = row4+0x1E,
                                                     overwritten by the reload)
func_80045320    [0x80045320]: AC53A = 1; AC538 = lhu(AC538) + 2      ; +2
```

- The two bases `D_8008B208` (ABF9C == 0) and `D_8008B418` (ABF9C != 0)
  sit 0x210 apart: two 66-row tables of 8-byte records
  `{lhu +0, lhu +2, lhu +4}` (the +6 halfword is zero throughout the
  valid rows; table A is valid through row 65, table B's rows 64-65 read
  garbage — the wired extent is 66 rows for A, 64 for B).
- **CORRECTION against pass 96/the step-chunk note**: `AC51C` (written by
  func_8004525C) and `AC3DC` (incremented by func_8004528C) have NO
  readers anywhere in the image — the only four references are the two
  stores in func_8004525C and the load+store in func_8004528C. They are
  write-only bookkeeping of the armed N, not a live timer pair; the
  pass-96 "timer arm / duration mirror" gloss and the step-chunk note's
  "AC51C/AC3DC's consumer is func_800452AC's band" both retire: the REAL
  semantic carrier of `func_8004525C(N)` is the SIDE EFFECT — arming
  table row N into {AC534, AC536, AC538} (+ the variant-keyed tail). The
  step-chunk N constants (rows 29/30/31/48/28/49/50/51/56/56 and the demo
  writer's 41) are therefore MOVIE-RECORD INDICES into these tables.
- The two tables are IDENTICAL in rows 0-21 and 29-51; they differ ONLY
  in the AC538 values of the big-offset rows (22-28, 52-53, 55, 57, 59)
  and the ABF9C-keyed tail arithmetic: variant A arms +30 (15 chapters in
  the doubled encoding), variant B arms +2 (1 chapter) AND sets AC53A = 1
  (the choreography mode). So the attract VARIANT (pass 22's constant-0
  switch, pass 71's polarity flip) selects both WHICH chapter offsets the
  restarts use and WHETHER the setter choreography runs at all.

## 7. The chapter arithmetic, grounded

With AC538 = the DOUBLED chapter slot (pass 77 §5: "the boot's
D_800AC538 >> 1 halves the doubled counter back into the slot index";
func_80045320's +2 = +1 slot):

- RESTART seek = `savedStartLBA + (AC538>>1) * 10` sectors, saved start =
  the pass-77 func_8002A7B4 save (D_800ABB84/85/86). Table A/B's AC538
  values for the AC536 = 13 rows span 11..23229 doubled = 5..11614 slots
  = 50..116140 sectors of offset — 0.7 s..25.8 min of stream at the 1x
  75-sectors/s rate, 0.3 s..12.9 min at the 2x rate the CdRead2(0x1E0)
  mode arms — restart marks from the stream's head to ~13 minutes deep,
  consistent with the attract loop's sectioned demo footage (the G3ORG
  attract the fp!=0 config plays, pass 77 §6). (Inferred: the exact
  per-row semantics need disc data; the arithmetic and the feeding sites
  are instruction-level.)
- The -1 rows (AC538 = 65535, AC536 ∈ {1,2,3,4,5,6,10,11,21}) arm
  restarts that never fire as restarts: rows with AC534 = 0 only clear
  AC53A (no-op arming), row 6 {1, 5, -1} is THE STOP record.
- The small-value rows (AC536 ∈ {12, 18, 20, 31, 47}, AC538 ∈ 0..60) arm
  restarts within the first ~5 slots — start-of-movie re-arms.

## 8. The shared trio and the open walk

`func_80023BB8`/`func_80023C5C` (the tail of the sequence-record walk in
the launcher row, ~0x800239EC..0x80023CA0) cycle the trio {gate,
D_800AB278, D_800AB27C}: all-zero → (s4, s4, 0); (s4, 0, 0) → (0, 0, s4),
gated by the one-shot AC59C == 0 and the AC17C bit test, then
`func_80028394(gate)`. The walk also reads/writes AC02C/AC164/AC17C/
AC404/ABF6C and the D_801474E4 record area — its full decode is the
record-area lane's business (pass 87 open (c)); banked here as the gate
cell's second writer family and the reason D_800AB278/AB27C must be read
together with it.

## 9. Verified vs inferred; opens

VERIFIED (instruction-level, addresses above): the boot value 0; all four
store sites and six decision sites; the pump arm's both-into-writer
polarity and the -1 skip path incl. the func_80022FD4/func_800232C0
epilogue attribution; the setter's three arms; the record tables' dumps
from the baseline (both bases, all 66 rows, the row-identical/diff row
sets); the AC51C/AC3DC zero-reader census (all four reference sites); the
VSync/v_wait instruction decode incl. the timeout string; the arming
chain's branch/delay-slot behavior (the func_80045320 reload overwrites
the delay-computed +0x1E); func_8002B028's return = &D_801387C4 and the
AC16C feed's gate/sentinel.

INFERRED (labeled): the per-row restart semantics of §7 (the arithmetic
is verified; the chapter-mark reading needs disc data); AC16C as the
"demo clock" field's meaning beyond the two verified feeders; the trio
walk's subsystem identity.

OPENS (new/labeled):
1. The §8 walk's full decode (pass 87 open (c) adjacency).
2. func_80024580/func_8002343C (the normal submit arm's two helpers) —
   decode.
3. D_800ABA9C (the pump sentinel cell, 3 lui refs, all read-side here) —
   writer census.
4. The AC59C arming sites' step identities (which sequence rows arm which
   delay).
5. D_800AC534/536/538's pre-movie consumers: none exist (census: the
   setter + the armer only) — confirmed closed, no other reader.
