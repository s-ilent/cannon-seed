# R1 pass 140 — THE MASTER DRIVER'S FULL INIT-ORDER MAP: the per-tick
# frame program decoded end to end in all five dispatcher-carrying
# modules (the 16-step drain + the 5-step tail, positional twin map,
# the CLUT color oscillator, the g3org extra core step, the
# mainmenu_eu structural differences)

Follows pass 139.  Closes pass 139's Next (1) — "the full INIT-order
map per module (pass 138 §6's callee-by-callee program — what each of
the 15-17 INIT jals does; the packet consumers are now five of them,
the rest open)" — and pass 61's standing Next (5) (the EU twin sweep
of the driver program).  Also closes pass 139's Next (4) BY
CROSS-REFERENCE: the D_80142A24 record area's per-tick reader is the
staging renderer (driver step 6, banked in pass 61 and re-verified
here) — fire 60's "likely the second mirror readers func_8002E908-
class" guess was wrong; the answer predates the question.

Banked tool: scripts/pass140_init_order.py (read-only, exit 0, 153
facts; the flat-VA span walk — function = contiguous insns from the
jal target to the first `jr ra` — which reassembles every body
across the carver's fragment boundaries, the positional program
extraction, signature verification per step, and the per-module
oscillator/table/rect extraction from each module's OWN data files).
Method note: pass 138's glabel-span walk under-counts bodies because
the carver splits functions at branch continuations (the oscillator's
head is 14 insns as a glabel but 42 as a flat span); the flat-VA walk
is the reliable unit for program maps from here on.

Terminology fix folded in: pass 61 called func_80022FE4 the "per-tick
driver" while pass 138 called it the "scene-INIT twin" — both names,
one function.  Here it is THE MASTER DRIVER: the per-tick frame
program that runs the dispatcher enqueue, drains every per-tick
request surface, renders the frame, and ends in the present.  The
pass-138 "the dispatcher is each INIT's first jal" fact is preserved:
the enqueue is step 1.

## 1. HEADLINE: the master driver is ONE 21-step program

The g3_jp master driver func_80022FE4 (0x80022FE4..0x800232CC, 186
insns as ONE contiguous flat span — the carved fragments
func_800231B0..func_800232C0 are its continuation band, not separate
functions) executes, per tick:

| # | step | callee (g3_jp) | evidence |
|---|---|---|---|
| 1 | dispatcher (enqueue) | func_80046304 @0x80022FEC | pass 57/61/138 |
| 2 | descriptor scanner | func_8002DFD8(&ABAB4, &ABABC) @0x80023004 | pass 5/61; the D_80166360 comm buffer, 0x18 strides, count D_800AC014, 15-way nibble jtbl; OUT = the two counts |
| 3 | FOBJ consumer | func_8002E894 @0x8002300C | pass 61/139; stages D_80142A24; OUT D_800ABAC4 = staged count |
| 4 | mode-8 overlay pair | func_8002F200(ctx) @0x80023038 | pass 64 |
| 5 | FONT consumer | func_8002F660(ctx) @0x80023058 | pass 61/139 |
| 6 | staging renderer | func_8002EF14(ctx, ABAC4) @0x8002307C | pass 61; READS D_80142A24 |
| 7 | mode-0xB numeric arm | func_800232D0(ctx) @0x8002309C | pass 64 |
| 8 | fixed 0x700 pair | func_8002EF84(ctx) @0x800230BC | pass 61/64 |
| 9 | AC1CC mirrored pair | func_8002F09C(ctx) @0x800230DC | pass 64 |
| 10 | D_801439C4 copier | func_8002DABC(ctx) @0x800230FC | pass 63/64 (full field map still open) |
| 11 | TMD draw loop | func_8002E9F4(ctx, ABAB4) @0x80023120 | pass 5 + this window (§5) |
| 12 | flat projection loop | func_8002EC7C(ctx, ABABC) @0x80023144 | pass 5 + this window (§5) |
| 13 | CLUT color oscillator | func_8002F488() @0x8002314C | NEW this pass (§7) |
| 14 | channel first-byte clears | inline sb zero x3 @0x80023158-0x80023168 | pass 135 addendum banked one of three; all three banked here |
| 15 | play-clock stepper | func_8002334C @0x8002316C | banked 2026-11-25 |
| 16 | stream-wait poll | func_8002AB5C(D_8016AEA8) @0x8002318C | pass 72 |
| 17 | stream stop | func_8002AD24 @0x800231A0 | pass 136's park arm = the stream stop + command 9 |
| 18 | VSync(4 if gate==1 else 0) | inline @0x800231C0/0x800231D0 | walk-dead doc §3 + this window |
| 19 | beat tick | inline lh AC59C != 0 -> decrement @0x800231D8 | pass 136's grace timer, ticked here |
| 20 | AC53A arm + present | inline @0x800231F8..0x800232B8 | GsSwapDispBuff -> func_8002AC04(D_8016AEA8, ABA94) -> GsDrawOt(ctx) |

The program's PRODUCER-CONSUMER SPINE is a four-cell data flow, all
inside the driver (pass 5's out-pointers + pass 61's publisher):

- step 2 writes **D_800ABAB4** (the TMD record count) and
  **D_800ABABC** (the flat-record count) — 8 driver-body references;
- step 3 writes **D_800ABAC4** (the staged-sprite count) — 4 refs;
- step 11 consumes D_800ABAB4, step 12 consumes D_800ABABC, step 6
  consumes D_800ABAC4;
- the ctx argument every helper receives = **D_8016AF20 +
  D_800ABA94*0x14** (pass 64's double-buffered OT bank; D_800ABA94 =
  GsGetActiveBuff(), pass 61).

## 2. THE STREAM GATE (steps 16-18) and the EARLY RETURN

The driver's tail is a three-way gate on the flush-request cell
(g3_jp D_800AB26C = gp+0x0, pass 61):

1. `lw v0, 0x0($gp)`; nonzero -> jump to the continuation (step 18).
2. Zero -> `jal func_8002AB5C(D_8016AEA8)` (the stream-wait poll,
   pass 72's abort poll; its own printf confirms identity).
   Return != -1 -> continuation.  Return == -1 ->
   `jal func_8002AD24` (the stream stop: jal func_8002A29C + the
   command-9 issuer func_8005FA0C(9, 0, 0)) then **j func_800232C0 =
   THE EPILOGUE** — an EARLY RETURN that skips VSync, the beat tick,
   the AC53A arm AND THE PRESENT.  A movie/stream abort tick draws
   nothing and presents nothing; the frame simply ends.
3. The continuation: `lw gp+0` again; == 1 -> **VSync(4)**, else
   **VSync(0)** (the movie-frame pacing is 4 ticks when the gate
   holds 1 — the flush-request cell doubles as the VSync selector);
   the beat tick (lh D_800AC59C, decrement when nonzero — pass 136's
   beat grace timer lives HERE); the AC53A arm (AC53A == 1 &&
   AC534 == 1 && AC536 == 5 -> `sw AC534 -> gp+0` + jal
   func_8002AD24 + j func_80023260; the else path falls through);
   then the present: func_80023268 = func_80024580 -> func_8002343C
   (the per-tick walk driver, pass 63's phases B/D) ->
   **GsSwapDispBuff** -> func_8002AC04(D_8016AEA8, ABA94) (the
   St-channel flip, whose body carries its own upload-pair calls) ->
   **GsDrawOt(ctx)** -> the epilogue (lw ra/s0; jr ra).

The walk-dead doc's "func_80022FE4 -> func_800231B0 -> ...
continuation, after VSync(4|0)" reading is confirmed and extended:
the continuation band is IN-SPAN (one function frame), the gate's
== -1 arm is the early return, and the AC53A arm's `sw a0, 0x0($gp)`
at 0x80023234 is the launcher writing the flush-request cell from
the AC534 cell (pass 61's writer context, now pinned to the arm).

## 3. THE CHANNEL FIRST-BYTE CLEARS: the triple is revision-uniform

Step 14 is not one clear but THREE: `sb zero` to the first byte of
each scene-queue channel buffer of the scene-queue TRIPLE (pass 136:
the triple per game module).  Per module (all five verified in the
driver span):

| module | cleared cells |
|---|---|
| g3_jp | D_800CD3E4 / D_800CD1E4 / D_800CCFE4 |
| g3_eu | D_800CDC34 / D_800CDA34 / D_800CD834 |
| g3org_jp | D_800DA318 / D_800DA118 / D_800D9F18 |
| g3org_eu | D_800DAB2C / D_800DA92C / D_800DA72C |
| mainmenu_eu | D_800D3348 / D_800D3148 / D_800D2F48 |

Each triple = the builder's own queue (pass 138's D_800CCFE4-class)
plus two buffers 0x200 and 0x400 above it (D_800CD1E4 = queue +
0x200, D_800CD3E4 = queue + 0x400; the same spacing in every
module).  Clearing byte 0 = the empty-string reset for the three
strcat targets — the request queues are re-armed for the next
enqueue cycle after the drain.

## 4. THE CROSS-MODULE TWIN MAP (the pass-61 standing EU sweep)

The whole 21-step program is positionally twin-mapped across the
five dispatcher-carrying modules (signature verification per step:
SDK calls, id constants, gp offsets, span sizes).  The flow-cell
twins (driver-span %hi spellings, script section A/B):

| role | g3_jp | g3_eu | g3org_jp | g3org_eu | mainmenu_eu |
|---|---|---|---|---|---|
| driver | func_80022FE4 | func_80023044 | func_800239A0 | func_800239B8 | func_8003757C |
| TMD count (ABAB4) | D_800ABAB4 | D_800AC2F8 | D_800B8998 | D_800B91A0 | D_800CA3E4 |
| flat count (ABABC) | D_800ABABC | D_800AC300 | D_800B89A0 | D_800B91A8 | D_800CA3EC |
| active buffer (ABA94) | D_800ABA94 | D_800AC2D8 | D_800B8978 | D_800B9180 | D_800CA3C4 |
| staged count (ABAC4) | D_800ABAC4 | D_800AC308 | D_800B89A8 | D_800B91B0 | D_800CA3F4 |
| OT bank (0x14 x2) | D_8016AF20 | D_8016B044 | D_80178BD4 | D_80178CBC | D_8018DFA8 |
| St-flip array | D_8016AEA8 | D_8016AFCC | D_80178B5C | D_80178C44 | D_800D3548 |
| flush gate (gp+0 role) | D_800AB26C | (gp+0) | (gp+0) | (gp+0) | D_800C9348 (absolute) |
| beat cell (AC59C) | D_800AC59C | D_800ACDEC | D_800B94D0 | D_800B9CE4 | (inside func_80037920) |
| AC53A family x4 | AC534/36/38/53A | ACD84/86/88/8A | B9468/A/C/E | B9C7C/E/80/82 | CAE80/82/84/86 |

The beat-cell twins cross-check pass 136's banked map (DEC / B94D0 /
B9CE4) — consistent.  mainmenu_eu's AC53A family is spelled
absolutely (CAE80..CAE86); its flush gate D_800C9348 likewise.  If
D_800C9348 is mainmenu_eu's gp+0 then its gp anchor = 0x800C9348,
which would REVISE pass 132's inferred "mainmenu_eu 0x800C9BC0"
(that anchor was inference, never byte-pinned) — flagged for the
menu lane, not claimed here.

The stop twin is 1:1 everywhere (11 insns: the stream reset twin +
the command-9 issuer with `ori a0, 9`): g3_jp func_8002AD24 ->
func_8002A29C + func_8005FA0C(9,0,0); g3_eu func_8002AD14 ->
func_8002A28C + func_8006015C; g3org_jp func_8002B9CC -> func_8002AF44
+ func_8005CEA8(9,0,0); g3org_eu func_8002B974 -> func_8002AEEC +
func_8005D5B0; mainmenu_eu func_80038B30 -> func_800396A4 +
func_800754C4.  The poll twin is 41 insns with its own printf in
every module (g3_jp func_8002AB5C, g3_eu func_8002AB4C, g3org_jp
func_8002B804, g3org_eu func_8002B7AC, mainmenu_eu func_80038968).

## 5. THE TWO DRAW LOOPS (steps 11-12, this window's byte reads)

- **func_8002E9F4 = the TMD world-object draw loop** (161 insns):
  builds six 0x10-byte coordinate records on the stack from the
  0x20-byte template pair at D_8016AE84 (three chunks x2), reads the
  three halfwords D_8016AC24/26/28 (pass 134's motion-channel
  angle/delta outputs) into negated >>4 angle params, calls the
  matrix helpers func_80049308/func_80048FC8/func_80049168, then
  walks the 0x6C-stride object array at D_80138DB4 for ABAB4
  records: per object the type halfword at +0x0 selects the LIGHT
  path (== 3: GsGetLs + GsSetLightMatrix + GsSetLsMatrix) or the
  WORLD path (!= 3: GsGetLw + three matrix applications +
  write-back into the object's coordinate struct), and both paths
  converge on func_800526D4(object+4, ctx, coord, scratch) — pass
  5's GsDOBJ2-class dispatcher.  The scratchpad base 0x1F800000 is
  the matrix workspace throughout.
- **func_8002EC7C = the flat/billboard projection loop** (165
  insns): walks the 0x7C-stride array at D_8013F9B4 for ABABC
  records; per record fetches the attribute halfwords +0x1C/0x20/
  0x24, runs the light/attribute chain (GsGetLs + func_80049CA4 +
  func_8004A0E0 + func_80049D44), then the PERSPECTIVE DIVIDE:
  x = (x * D_800ABE34) / z and y likewise (the D_800ABE34 scaler is
  pass 63/64's shared constant), with the CLIP TEST — |x| > 0xFF or
  |y| > 0x5F+1 culls the record — the surviving x/y store back at
  +0x8/+0xA, the scale word (ABE34 << 13) / z stored at +0x20
  clamped to <= 0x1000 (s4 = 0x1000), and **GsSortSprite** onto the
  ctx.  This is the pass-5 "projected sprites, not TMD polygons"
  loop with its clip/cull arithmetic now byte-complete.

## 6. THE STRUCTURAL DIFFERENCES ACROSS THE BAND

- **g3_eu: 1:1 identical.**  25 jals, same step order, same tail,
  every step's signature matches (span sizes equal the g3_jp
  counterparts to the insn: scanner 106, FOBJ consumer 87, mode-8
  pair 89, FONT consumer 37, staging renderer 27, mode-0xB arm 30,
  fixed-0x700 pair 69, AC1CC pair 72, copier 219, TMD 161, flat
  165, oscillator 42, clock 38, poll 41, stop 11).
- **g3org_jp/g3org_eu: ONE extra core step.**  26 jals = the spine
  + func_800307C8 (g3org_jp) / func_80030410 (g3org_eu), 83 insns,
  inserted between the fixed-0x700 pair (pos 8) and the AC1CC pair
  (pos 10): gated by halfword D_800B8D30 (g3org_eu D_800B9544),
  walks a -1-sentinel entry table at D_80075050 (g3org_eu
  D_80075840) in 0xC strides reading a pointer per entry (with a
  first-byte == 0x44 'D' check selecting the a1 form gp+0x120 vs
  gp+0x120-0x32), forwarding (ptr, a1, gp+0x124 counter, ctx) to
  func_80025B3C (g3org_eu func_80025AD0); the counter advances +2
  or +0xD per entry (the table word == 8 case), bounded 0x4C; the
  tail bounces gp+0x128 up to 0x82 then decrements gp+0x124 by 2
  and clears the gate.  A second gated render pass unique to the
  g3org band; its semantics (what the table holds) are the
  follow-up.
- **mainmenu_eu: the FONT consumer step is ABSENT and the mode-0xB
  arm is REPOSITIONED.**  23 jals = 15 core + 8 tail.  Core order:
  dispatcher, scanner, FOBJ consumer, mode-8 pair, **staging
  renderer (pos 5 — the FONT consumer position)**, fixed-0x700 pair
  (pos 6), AC1CC pair (pos 7), copier (pos 8), TMD (pos 9), flat
  (pos 10), oscillator (pos 11), **mode-0xB arm (pos 12 — after the
  oscillator, with an EXTRA fixed-0x700-pair call tail)**, the
  simplified play-clock twin func_800378D8 (17 insns: gate
  D_800CADE0 + skip when the flush gate holds 1 + `lhu D_800CACD0
  += 2` — the move-counter/arm branch of the g3_jp clock is gone),
  poll (pos 14), stop (pos 15).  Tail: VSync(4)/VSync(0), jal
  func_80037920 (165 insns — the menu's beat/walk arm bundle),
  GsSwapDispBuff, the AC53A arm inline, func_80038ED8, the St-flip
  twin func_80038A10 (51 insns, upload-pair calls like
  func_8002AC04), GsDrawOt.
  - **PASS 139'S FONT-CONSUMER OPEN CLOSES**: mainmenu_eu's FONT
    consumer func_80041164 has zero ref forms because THE DRIVER
    DOES NOT CALL IT — the EU menu's master driver compiled the
    FONT drain step out of its program (and with it, the mode-0xB
    arm moved to the tail of the core).  The menu's FONT packets
    (one send site, pass 139) are never drained by the driver; who
    (if anything) drains them in the menu is the remaining open
    (menu-lane adjacent, recorded not chased).
  - The menu's fixed-0x700 pair runs TWICE per tick when the 0xB
    gate holds (pos 6 unconditional + pos 12 gated).

## 7. THE CLUT COLOR OSCILLATOR (step 13 — the pass's new decode)

**func_8002F488** (g3_jp; twins func_8002F258 / func_80030130 /
func_8002FEB8 / func_80040F8C, all exactly 42 insns):

- Head: `lw gp+0x114 + lw gp+0x118 -> sw gp+0x114` — the index cell
  accumulates the direction cell (bounce pair).  When the sum == 5:
  index = 4, direction = -1 (bounce down BEFORE the load loop, so
  the index 5 is never loaded).  When the index == -1: index = 0,
  direction = +1.  The visited index set is the 5-frame ping-pong
  0,1,2,3,4,3,2,1,0,1,...  Cells: g3-band gp+0x114/0x118 =
  D_800AB380/D_800AB384 (g3_jp, gp = 0x800AB26C); mainmenu_eu
  gp+0x5D4/0x5D8 (module-specific gp layout, same semantics).
- Loop (8 iterations, row stride 0x1C over the table
  D_80077214-class): `lw row+8+index*4` = the row's current frame
  word; `jal func_8004B9F4(0)` (the pass-69/70 upload flush/wait);
  `jal func_8004BC1C(row_base, &frame_word)` (the pass-69/70 VRAM
  upload service).
- Table rows (each module's OWN data file, 8 rows x 7 words): word
  0 = the packed rect pair (x = 0x100, y = 0x1E0 + k for row k),
  word 1 = the rect size (1 x 1), words 2..6 = the FIVE frame
  words.  Row 0's frame words are identical in all five modules:
  0x7FF0, 0x4200, 0x7FF0, 0x4200, 0x7FF0 (BGR555-packed colors).
  Table bases: g3_jp D_80077214 (data_80071790.data.s), g3_eu
  D_80077A54 (data_80071FD0), g3org_jp D_80074EB4 (data_8006EC2C),
  g3org_eu D_800756AC (data_8006F424), mainmenu_eu D_8009A430
  (data_800875B4).

IDENTITY: eight ONE-PIXEL VRAM cells at x=0x100, y=0x1E0..0x1E7 —
inside the CLUT region (VRAM y >= 0x1E0 is the palette band of this
title's layout, cf. pass 70's frame areas at y 0x20/0x110) — each
cycling a 5-frame bouncing palette entry, uploaded via the VRAM
service pair every tick.  An animated 8-cell palette cycler
(flashing indicator colors at texture-load time — the screen
meaning of cells (0x100, 0x1E0+k) is inferred from the VRAM
region, not proven from a texture map).

## 8. Verified vs inferred

VERIFIED (byte level, module-scoped, flat-VA spans): all five
drivers' full spans and jal programs; the 16-step spine + the
9-step tail (8 in mainmenu_eu) with per-step signature checks; the
four flow cells' writer/reader pairs per module; the three sb-zero
channel clears per module (nine cells total, the +0x200/+0x400
triple spacing); the stream gate's three-way structure incl. the
early return; VSync(4|0) both arms; the beat tick's cell + twins;
the AC53A arm's gate chain and its gp+0 write; the stop twins'
reset + command-9 shapes; the poll twins' printf; the TMD loop's
two matrix paths + the func_800526D4 edge; the flat loop's divide/
clip/clamp arithmetic + GsSortSprite; the oscillator's head
arithmetic, bounce cells, 8-row tables, per-row rect pairs
(x=0x100, y=0x1E0+k in ALL five modules' own data) and row-0 frame
words; the upload-pair call shapes; the g3org extra step's gate/
table/counter cells and its func_80025B3C-class edge; mainmenu_eu's
repositioned mode-0xB arm incl. its extra 0x700-pair call; the
menu clock's simplified body.

INFERRED (labeled): the CLUT-region reading of the oscillator's
rects (VRAM band position verified; palette-cell semantics
inferred); the ±0x32 a1 variation and the 0x44 byte check's meaning
in the g3org extra step (structure verified, semantics open); the
menu's func_80037920 bundle (165 insns, its beat tick + walk arms
assumed from position — body not stepped into); "the movie abort
tick presents nothing" (the early return is verified; the visual
consequence is the obvious reading); the D_800C9348-as-gp+0
revision flag (role verified; the gp-anchor arithmetic is open).

## 9. Next

(1) the g3org extra step's table D_80075050/D_80075840: what the
0xC-stride entries hold and what func_80025B3C renders (the 0x44
byte, the ±0x32, the 0x4C bound); (2) mainmenu_eu's func_80037920
(the menu beat/walk bundle — 165 insns, one body read); (3) the
menu FONT channel's non-driver drain (or its absence) — menu-lane
adjacent, coordinate before grabbing; (4) func_8002DABC's full
field map (pass 64's open (2), the D_801439C4 bank); (5) the
demo-request walkers' phase gates (pass 137 Next (4), untouched);
(6) who assigns SLAVE_MISSION/SLAVE_TITLE (pass 138's reopen);
(7) links return -> fresh-set FIRST, then Phase A/B (ladder CLOSED,
C owner-gated); (8) the standing fresh-set request (day ~71).
