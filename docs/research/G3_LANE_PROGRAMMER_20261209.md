# R1 pass 36 — the lane programmer: the func_80027B04.s setter family's
# only caller is one boot-time config loader entered from main, the
# mode-flag cells are mode-keyed, and the fader/delta-chain control
# fields are static config — not a runtime programmer

Date: 2026-12-09 (window cron-20261209-1410, job 540513's twenty-third
fire). Scope: g3_jp static decode + EU corroboration, docs only; zero
source, YAML, asm or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 33's open, standing since the mode-4 fader machine note: **who
calls the func_80027B04.s setter family — the "lane programmer" that
fills the fader/delta-chain control fields
+0x1A/+0x20/+0x22/+0x26/+0x38 (and the dead-looking +0x24 reader).**

**Verdict: the setter family's only real caller is THE LANE
PROGRAMMER — one compiled function spanning 0x80023DCC..0x80024224
(five splat rows: func_80023DCC/func_80023EC0/func_80023F04/
func_80023F20/func_80023F40), entered exactly once from main
(func_80024224's jal at 0x8002423C, right after CdInit() and
func_8004B554(3)), plus the scene-reset initializer loop
func_80026B64's three cold-default calls. NOTHING else calls the
setters: the fader/delta-chain control fields are BOOT-TIME STATIC
CONFIG, programmed per lane from the player record (get_player_info
ids 0x20..0x24/0x40..0x42/0x50..0x58) through the scene-config lookup
bank D_800CFF32, and never reprogrammed at runtime — the dispatcher
re-slams only the position pair via func_80023D78 at four
attract-transition sites. Two corrections fall out: (1)
func_80027D58 (+0x26) is not an independent dead function — it is the
live tail continuation of func_80027C78's selector-8 path (the census
"1 ref" is that intra-row branch); (2) +0x24 is NOT setter-written at
all — the mode-2 publish stage stores it directly (sh a2 at
0x80029340), and the "+0x24 reader" func_80027E3C is machine-dead as
an entry point (its only ref is func_80027E04's invalid-lane tail
jump), so pass 33's "written EXCLUSIVELY by the guarded setter
family" narrows to: the boot-programmed cells are setter-written
exclusively; +0x24 is machine-written.**

## Part 1 — the caller census (tools/audit_caller_census.py, 586 files)

- func_80027D58 (+0x26 setter): 1 non-definition symref = the
  `beq v1, v0, func_80027D58` at 0x80027CF4 inside func_80027CF0 —
  func_80027C78's selector-8 dispatch tail, not a caller. ZERO
  external entries: the +0x26 setter is reachable ONLY as the tail of
  the multi-setter's selector-8 path.
- func_80027E3C (+0x24 reader): 1 symref = the `beqz v0,
  func_80027E3C` at 0x80027E0C — func_80027E04's invalid-lane error
  path jumping into the reader's prologue-tail (a tail-merge
  artifact). ZERO real callers: the reader is DEAD as an API member;
  the machines read +0x24 directly instead (the lhu at 0x80029334's
  neighbourhood).
- func_80027DC4 (+0x1A setter): ONE real caller — jal at 0x80024038
  (the lane programmer body).
- func_80027E04 (+0x22 setter): TWO real callers — 0x80024068 (the
  programmer) and 0x80026C28 (the scene-reset initializer's cold
  0x7F).
- func_80027E80 (+0x20 setter): TWO real callers — 0x80024078 (the
  programmer) and 0x80026C34 (the initializer's cold 0x1E).
- func_80027D84 (+0x38 setter): TWO real callers — 0x800241D4 (the
  programmer) and 0x80026C58 (the initializer's cold 0).

The whole "family" is therefore not a general-purpose API surface —
it is the private write set of one config loader plus three
cold-default stores, exactly matching the guarded-lane-checked shape
(a1 = lane < 4, else return −1) that pass 33 described.

## Part 2 — the lane programmer decoded (0x80023DCC..0x80024224)

One compiled function over five splat rows: the prologue at
0x80023DCC (`addiu sp, -0x38`; ra + s0..s5 saved) matches the
epilogue at 0x80024200 (lw ra/s5/s4/s3/s2/s1/s0, `jr ra`), and the
only external jal targets the row head — 0x8002423C, inside
func_80024224 (main's own prologue calls CdInit at 0x8002422C and
func_8004B554(3) at 0x80024234 immediately before). The music lane's
entire configuration therefore loads ONCE, at boot, before any scene
runs.

Head (0x80023DCC..0x80023EC0):

- jal func_80026A80 — the scene reset head.
- GsSetOrign(D_800AC3A4, D_800AC3AC) — the audio origin pair.
- NINE jal func_800282E4(value, slot, 3) sites (0x80023E14..E8C):
  value = the config halfwords D_800AC22C/234/24C/254/25C/264/26C/
  27C/284 (stride 8), slot = 1..9, a2 = 3. func_800282E4 is the LOOKUP
  BANK WRITER: `andi a2, 1` picks the bank, the odd bank being
  D_800CFF32 — so the scene-config halfwords are copied into lookup
  slots 1..9 of the same D_800CFF32/D_800CFF4A two-bank table that
  pass 30's func_80028330 reads.
- falls through with a0 = 0x20 into the loop head.

Per-lane loop (s5 = lane 0..3; head func_80023EC0, body
func_80023F04/F20/F40):

- get_player_info(0x20, lane) -> s0; (0x40) -> s3; (0x50) -> s4
  (func_80025C1C, the pinned getter).
- The MODE-FLAG POLARITY: `bnez (id << 16)` -> a0 = −1, fallthrough
  -> a0 = 1 — the flag is 1 when the id reads ZERO, −1 otherwise.
- jal func_80027C78(±1, lane, 1) at 0x80023F08 -> +0x06;
  (±1, lane, 4) at 0x80023F28 -> +0x1E; (±1, lane, 8) at
  0x80023F48 -> +0x26 (the selector-8 path tail-calls func_80027D58).
  The selector keys on the MODE space (1/4/8 = the tick machines'
  modes), so +0x06/+0x1E/+0x26 are the per-mode config cells of
  modes 1/4/8 — pass 30's "mode-flag cells" reading, now with the
  mechanism and the inverted polarity pinned.
- get_player_info(0x21/0x22/0x23, lane) -> indices; jal
  func_80028330(idx, 1) each (0x80023F90/FA4/FB8) — the D_800CFF32
  lookup; three jal func_80027B04(L, L, lane, k = 0/1/2, stack arg =
  0) at 0x80023FDC/FFC/401C write the triple arrays:
  A[k] = +0x08+k*2, B[k] = +0x0E+k*2, C[k] = +0x14+k*2 = 0.
  REGISTER-LEVEL WRINKLE: only the FIRST TWO lookups land — their
  results are captured in the delay slots of the following calls
  (s0 = lookup(0x21) at 0x80023FA8's slot, s1 = lookup(0x22) at
  0x80023FBC's slot), the k=0/k=1 calls write A[0]=B[0]=L1 and
  A[1]=B[1]=L2, and the k=2 call's a0/a1 = s0 re-loaded from the
  k=0 CALL'S RETURN VALUE (the delay slot at 0x80023FE0 captures
  func_80027B04's v0; a successful store returns 0) — so
  A[2] = B[2] = C[2] = 0 ALWAYS, and the third lookup
  (get_player_info(0x23) -> func_80028330) is DEAD COMPUTATION whose
  result is never consumed. Pass 30's "triple arrays fed through the
  lookup from ids 0x21/0x22/0x23" narrows: only ids 0x21/0x22 feed
  rows 0/1; row 2 is the zero row.
- jal func_80027DC4(get_player_info(0x24), lane) at 0x80024038 ->
  +0x1A.
- jal func_80027E04(get_player_info(0x41), lane) at 0x80024068 ->
  +0x22 (the fader machine's leg cell).
- jal func_80027E80(get_player_info(0x42), lane) at 0x80024078 ->
  +0x20 (the fader machine's divisor-selector cell).
- jal func_80027FB0(v, v) at 0x80024088 with v = the D_800AC284
  halfword (the delay slot copies a0 into a1 — the two args are
  EQUAL, there is no lane argument) — the global staging:
  func_80027FB0 stores its two args into the global cells
  D_800ABB1C/D_800ABB24 (here both = v), then branches on
  D_800ABB4C into the /4 delta prep over the D_800ABB0C seed (pass
  30's "global ramp-prep companion"); the slot-9 config word doubles
  as the staged global value.
- jal func_80027EC0(v, v) at 0x80024098 with v = the D_800AC25C
  halfword (same paired-arg shape); the scene-reset initializer's
  twin call uses the literal pair (0x1E, 0x1E) at 0x80026C4C.
- EIGHT jal func_80028144(value, lane, slot) at 0x800240CC..0x800241BC:
  get_player_info(0x54/0x51/0x53/0x52/0x59/0x56/0x58/0x57) ->
  fader slots 0..7 — the non-monotonic tail order of the player
  record's 0x50..0x58 block (per the gameinfo-fields note) matches the
  slot order exactly.
- jal func_80027D84(get_player_info(0x55), lane) at 0x800241D4 ->
  +0x38 (the mode-8 delta-chain's interleaved pair-selector).
- tail: jal func_80023D78(a0 = 0x20, machine-ignored) — the POSITION
  SLAM: func_80023D78 loops lanes 0..3 calling func_80027C28(0,
  D_800717B4[lane], lane) at 0x80023DA4 (pass 30's third machine-read
  call site of the apply pair), then returns.

## Part 3 — func_80027C78 is a mode-keyed multi-setter with a read path

The selector switch (0x80027CC0..0x80027D58):

- sel 0: returns the current mode word +0x42 (lhu D_80165242 +
  lane*0x44) — the setter doubles as a mode READ.
- sel 1 -> func_80027D04: store a0 at +0x06.
- sel 4 -> func_80027D2C: store a0 at +0x1E.
- sel 8 -> func_80027CF0's `beq v1, 8` -> func_80027D58: store a0 at
  +0x26.
- sel 2/3: j func_80027D7C with a3 = −1 (rejected); sel 5/6/7: same
  with a3 = 0 (rejected); lane >= 4: −1.

So the "family" the machines consume is really TWO setters + one
multi-setter keyed on the mode space, one dead reader, and one
tail-merged continuation. The mode-keying is the reason the family
has no other callers: every write is a per-mode config cell, and
only the boot-time loader has a reason to touch them.

## Part 4 — the cold defaults (scene-reset initializer func_80026B64)

The per-lane loop (the second setter caller) writes, BEFORE the
programmer's values get a chance to matter in scene-reset contexts:
+0x04 = 1, +0x1C = 1, then func_80027B8C(0x2C0, 0x400, lane) (the
ramp seeds), then the setter calls func_80027E04(0x7F, lane) ->
+0x22 = 0x7F, func_80027E80(0x1E, lane) -> +0x20 = 0x1E,
func_80027D84(0, lane) -> +0x38 = 0, the triple arrays
A[0] = 30−s6 / B[0] = 30−s5 / C[0] = 3, A[1] = B[1] = 30 / C[1] = 5,
A[2] = s4 / B[2] = s3 / C[2] = 7 (func_80027B04 with the stack arg
3/5/7), the eight fader slots = +100/−100/−100/+100/+100/−100/−100/
+100 (func_80028144, slots 0..7), and the direct zero stores
+0x06 = 0, +0x1E = 0, +0x26 = 0, +0x42 = 0. The programmer then
overrides the same cells from the player record — and the two run
as ONE boot sequence: func_80023DCC's head calls func_80026A80 at
0x80023DE8 (the cold chain's only caller — its compiled tail falls
through into the per-lane cold loop func_80026B64..0x80026D44,
which returns), so the module boots cold-then-programmed every
time, and the player-record values are what survive.

## Part 5 — the runtime correction: +0x24 is machine-written

The mode-2 publish stage (the dispatcher's mode-2 handler
func_800293FC's neighbourhood at 0x80029334) stores a2 directly into
D_80165224 + lane*0x44 (`sh a2, 0(at)` at 0x80029340) — the +0x24
cell is a RUNTIME machine cell, fed by the publish path, read back
directly by the machines. func_80027E3C (the guarded reader) never
runs: pass 33's "the +0x24 reader func_80027E3C" is a dead API
member, and pass 33's "written EXCLUSIVELY by the guarded setter
family" narrows as recorded in the verdict. The runtime-varying
state of a per-lane record is therefore exactly: the position pair
+0x00/+0x02 (the apply machines + the dispatcher's slams), +0x24
(the mode-2 publish), and the mirrored slots +0x3A..+0x40 (the
mode-8 staging); every control field is boot-static.

## Part 6 — the dispatcher's four position-slam sites

All four jal func_80023D78 sites outside the programmer live in the
dispatcher row's attract-transition chunks: func_80040668
(0x800406B4 — after func_80022DE0(D_80020FEC) and the attract
countdown D_800ABE7C decrement hits zero, with func_80043464
between), func_800406C4 (0x800406CC), func_80040704 (0x80040748) and
func_80040758 (0x80040758), the latter pair around the
D_800AC43C/D_800AC494 cells. The position pair is the only control
state the running game rewrites, and it only ever slams back to
(0, D_800717B4[lane]).

## Part 7 — the EU corroboration

The EU module carries the SAME chain at the SAME virtual addresses:
the programmer row asm/g3_eu/nonmatchings/func_80022B5C.s jal's the
EU setter twins func_80027C74 three times (0x80023F68/88/A8),
func_80027B00 three times (0x8002403C/5C/7C), func_80027DC0
(0x80024098), func_80027E00 (0x800240C8), func_80027E7C (0x800240D8),
func_80027EBC (0x800240F8) and func_80027D80 (0x80024234); the EU
initializer row carries the same cold-default call at 0x80026B1C.
The EU record base is D_80165330 (JP D_80165200 +0x130 — the record
band does NOT share the +0x850 data shift of the steal-cluster band
measured in pass 32; the two bands drift independently). The EU
setter field addresses D_8016534A/A50/A52/A56/A68 land in exactly
the same three files as JP (the setter row, the initializer row, the
tick row), with the tick row holding the reads and the
initializer/programmer rows holding the writes — the two-image
claim covers the whole config-loader structure.

## Evidence table

| claim | status | machine fact |
| --- | --- | --- |
| func_80027D58's only ref = func_80027CF0's sel-8 tail branch | verified | census + 0x80027CF4 |
| func_80027E3C has zero callers (dead reader) | verified | census + 0x80027E0C tail jump |
| func_80027DC4/E04/E80/D84's callers = programmer + initializer only | verified | census sites 0x80024038/068/078/1D4, 0x80026C28/C34/C58 |
| the programmer is ONE compiled function 0x80023DCC..0x80024224 | verified | prologue/epilogue register+frame match (sp −0x38, ra+s0..s5) |
| entered once from main after CdInit + func_8004B554(3) | verified | func_80024224 jal at 0x8002423C |
| the lookup bank D_800CFF32 slots 1..9 = the config halfwords | verified | nine func_800282E4(v, slot, 3) sites, odd-bank store |
| the triple arrays = lookup(get_player_info(0x21/22/23)), C = 0 | verified | func_80028330(idx,1) + three func_80027B04 stack-arg-0 calls |
| +0x1A/+0x22/+0x20/+0x38 = get_player_info(0x24/0x41/0x42/0x55) | verified | 0x80024038/068/078/1D4 |
| flag polarity: 1 when the id reads 0, else −1 | verified | bnez/addiu −1 vs ori 1 slot pairs |
| func_80027C78 = mode-keyed multi-setter (0 read, 1/4/8 write, 2/3/5/6/7 rejected) | verified | the 0x80027CC0..0x80027D58 switch |
| the fader slots' id order 0x54/51/53/52/59/56/58/57 -> slots 0..7 | verified | the eight func_80028144 sites |
| the tail slam = func_80023D78 = per-lane (0, D_800717B4[lane]) | verified | the 0x80023DA4 func_80027C28 loop |
| the dispatcher re-slams positions at four attract transitions | verified | func_80040668/func_800406C4/func_80040704/func_80040758 sites |
| +0x24 is machine-written by the mode-2 publish, the reader is dead | verified | sh a2 at 0x80029340; census |
| the EU carries the same chain at the same VAs | verified | EU jal set at the same addresses; EU record base +0x130 |
| the record band does not share the +0x850 steal-band shift | verified | EU field sweep D_8016534A.. hits the same three-file set |

## What this closes and what it opens

Closed: pass 33's open (b) — the setter family's caller is the
boot-time lane programmer (main -> func_80023DCC), the control
fields are static config, the flag polarity and the mode-keyed
selector space are pinned, +0x24's writer is the mode-2 publish
stage, and the EU runs the identical loader.

Opens: (a) the audio output path — who translates the position pair
/ fader banks into the SPU channel state (pass 30's open (c), now
sharper: the inputs are boot-static, so the executor's volume path
is the whole dynamic story); (b) the gameinfo field semantics at
runtime (the PCSX-Redux trace item — the ids this loader consumes
are the head+6 block the gameinfo notes pinned); (c) the full
card-driver entry map (pass 34/35's open); (d) the attract timer
D_800ABE7C's per-state value map (the slam sites give the countdown
one consumer pair already); (e) the standing runtime questions.
