# R1 pass 37 — the audio output path closes as TWO DISJOINT subsystems:
# the music lane's position pair and fader banks never reach any SPU
# call, and the complete SPU output surface is the script executor plus
# boot-time and frame-level CD-volume management

Date: 2026-12-09 (window cron-20261209-1410, job 540513's twenty-third
fire). Scope: g3_jp static decode, docs only; zero source, YAML, asm
or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 30's open (c), carried through passes 33..36: **the audio output
path — who translates the position pair / fader banks into the SPU
channel state (the pass-15 executor's volume path was guessed as the
likely meet).**

**Verdict: there is NO meet — the guess is refuted. The music lane is
acoustically SELF-CONTAINED: the per-lane position pair (+0x00/+0x02),
the fader banks (D_800ABB2C/3C/44), and the delta-chain slots never
flow into any psyq audio call. A full jal-level sweep of every
Ss*/Spu* site in the game rows shows the SPU output surface is
exactly four writers: (1) the sound init + re-attach pair
(func_80029D64/func_80029F0C spans): boot-time SsSetMVol,
SsSetSerialAttr, SsSetStereo, SsSetSerialVol and the global L/R
scalers D_800ABB54/5C = 0x5A plus the CD-volume pair D_800ABB64/6C =
0x65-or-0x7F keyed on the attract variant D_800ABF9C; (2) the script
executor (func_80029FC0's chain): SsUtKeyOn + SsUtSetVVol per note-on
with volumes = the per-program multiplier D_80076CEC x the scalers;
(3) main's raw-word call func_8002A2C4 (the L/R scaler setter — the
data word 0x0C00A8B1 at 0x80022554, pass 25's call 16) — the ONLY
runtime writer of the scalers; (4) the frame machinery's CD-volume
mute/restore (func_8002A29C x6 stores 0/0/0; func_8002A26C x1
restores D_800ABB64/6C). The position pair's real downstream is
game-side state: the orchestrator's persisted cells
D_8016AFF4/D_8016B004/D_801474E4 -> func_800442D4's per-lane copy
into the dispatcher record D_80147524 (+0x6/+0x8/+0x5E) ->
func_8003F2D8 (gated on D_800AC37C == 4) copies the L/R positions
into a state struct's +0x2E/+0x30, and a func_80045174 walk copies
record +0x14/+0x1C/+0x5E into the 3-entry stride-0x10 table at
D_80170394. The percent-to-CD helper func_8002A208 (v x 127/10 ->
SsSetSerialVol) is machine-dead: ZERO references of any form.**

## Part 1 — the complete SPU output surface (the jal census)

Every psyq audio call site in the game rows (the 0x8006D/6E rows are
the psyq API bodies themselves and are excluded):

| call | sites | where | classification |
| --- | --- | --- | --- |
| SsSetMVol | 2 | 0x80029D40 / 0x80029E5C | sound init + re-attach, boot only |
| SsSetSerialAttr | 2 | 0x80029DD8 / 0x80029F60 | sound init + re-attach, boot only |
| SsSetStereo | 2 | 0x80029DF8 / 0x80029F80 | sound init + re-attach, boot only |
| SsSetSerialVol | 5 | 0x80029DF0 / 0x80029F78 (boot 0x65-or-0x7F), 0x8002A254 (dead helper), 0x8002A284 (restore), 0x8002A2AC (mute) | boot + frame machinery |
| SsUtKeyOn (func_80068BF8) | 1 | 0x8002A114 | the script executor only |
| SsUtSetVVol (func_80069B18) | 1 | 0x8002A158 | the script executor only |
| SsUtGetVagAtr / SsUtSetVagAtr / SsVabOpen* / Spu* | — | the boot chain (pass 16) + the psyq rows | boot only |
| SpuVmGetProgVol | 1 | 0x8006CE80 | the psyq region |

No game row outside the tick row (func_800280A4.s) touches an audio
API at all. The music engine's own rows (func_80022AFC.s,
func_80027B04.s) contain ZERO audio calls.

## Part 2 — the scalers' writer census (why the meet cannot exist)

D_800ABB54/D_800ABB5C (the executor's global L/R scalers, 0x7F =
full):

- writes: 0x80029DA8/DB0 (func_80029D64 — the sound init's VagAtr
  loop tail, both = 0x5A unconditionally) and 0x80029F30/38
  (func_80029F0C — the re-attach twin, same 0x5A), plus
  func_8002A2C4's two stores (a0 -> D_800ABB54, a1 -> D_800ABB5C).
- func_8002A2C4's only caller is the raw data word 0x0C00A8B1 at
  0x80022554 in main's code-in-data row (pass 25's call 16) — a
  main-side volume call, not a music-lane one.
- reads: the executor's volume chain only (0x8002A008, 0x8002A050).

The music lane's record band (D_80165200..) is NEVER read by any
audio API caller: the executor's chain touches D_80076CEC (the
multiplier table), D_800CFF88 (the tone bytes), D_800D0744 (the
voice handles), the vab id 0x80016600 and the two scalers — all
script-lane state.

## Part 3 — the CD-volume lane (the SsSetSerialVol family decoded)

- The boot value: func_80029D64/func_80029F0C end by storing 0x5A
  into the scalers and 0x5A into D_800ABB5C/54 — then func_80029FA8
  stores the variant-keyed value (a0 != 0 -> 0x65, else 0x7F —
  func_80029F9C's select) into BOTH D_800ABB64 and D_800ABB6C. The
  attract-variant selector D_800ABF9C (pass 22's constant-0 switch)
  therefore pins the CD volume to 0x7F in the shipped image.
- The mute: func_8002A29C = SsSetSerialVol(0, 0, 0) — SIX callers,
  all in the frame-function row (0x8002AD0C, 0x8002AECC, 0x8002B058,
  0x8002B0DC, 0x8002B15C + the row-internal one) — the
  transition/attract mute.
- The restore: func_8002A26C = SsSetSerialVol(0, D_800ABB64,
  D_800ABB6C) — ONE caller at 0x8002ACFC (the frame row).
- The percent helper: func_8002A208(v) computes v x 127 (sll 7 +
  subu) then divides by 10, and its overflow-check tail
  func_8002A224 falls into func_8002A23C =
  SsSetSerialVol(0, quotient, quotient) — a v/10-of-full-scale CD
  volume setter. ZERO references of any form (name census + raw
  word sweep): machine-dead, the only SsSetSerialVol wrapper the
  game never calls.
- Pass 15's open (3) is hereby closed: the wrapper trio
  func_8002A23C/26C/29C belongs to the CD/serial mixer lane, NOT to
  the script path — only func_8002A23C's fall-through could ride a
  keyon volume and it is only reachable through the dead
  func_8002A208.

## Part 4 — the position pair's real downstream (game-side, not audio)

The full reader census of the orchestrator's persisted cells
(D_8016AFF4 / D_8016B004 / D_801474E4) outside their writers:
func_800442D4 ONLY. That chunk (called with a1 = the dispatcher
record base D_80147524) copies per lane: D_801474E4[lane] ->
record+0x5E, D_8016AFF4[lane] -> record+0x8, D_8016B004[lane] ->
record+0x6, then continues into the func_8004434C/44390 walk (the
record's +0x14/+0x16/+0x1A cells against D_8016AE6C[lane] bits —
the pass-30 dispatcher-record field machine). The record's mixer
offsets then leave the audio world entirely:

- func_8003F2D8 (the dispatcher row): gated on D_800AC37C == 4, it
  lhu's record+0x6 and +0x8 into a state struct's +0x2E/+0x30 (the
  sibling func_8003F298 packs D_800ABC06/08 into +0x30/+0x24/+0x28
  — the same struct's other channels).
- func_8004515C/func_80045174: a 3-iteration stride-0x10 walk from
  a0 = &record+0x5E copying record+0x14, +0x1C, +0x5E (the -0x4A/
  -0x42/0x0 window) into the table at D_80170394.

Both consumers are game-side state packing. NO SPU call appears
anywhere in either chain.

## Part 5 — the corrected audio model

The module's acoustic behaviour is now fully pinned as three
independent layers:

1. THE SCRIPT LANE (the only SPU voice writer): the 46-command
   script table -> the executor -> SsUtKeyOn + SsUtSetVVol with
   volumes = multiplier x the boot scalers (0x5A), optionally
   re-scaled once by main via func_8002A2C4. The music lane has no
   input here.
2. THE CD LANE: boot 0x7F (the variant-keyed pair), muted to 0/0/0
   by the frame machinery during transitions, restored from the
   pair. The percent helper is dead.
3. THE MUSIC LANE (the four tick machines): the position pair, the
   fader banks and the delta chains are the GAME'S state — they
   feed the dispatcher record and the state packs (func_8003F2D8,
   func_80045174), i.e. the lane drives game-side choreography, not
   the SPU. Its "audio" vocabulary (L/R, full-scale 500, pan legs)
   describes the game's own two-axis model, and the only acoustic
   consequence of the whole engine is WHATEVER the script lane
   plays while the lane's mode/script state changes.

## Evidence table

| claim | status | machine fact |
| --- | --- | --- |
| the position pair never reaches an audio call | verified | zero audio jals in func_80022AFC.s/func_80027B04.s; the pair's reader census = the dispatcher record chain only |
| the fader banks never leave the tick row | verified | D_800ABB2C/3C/44 referenced only by the tick row + the setter row + the data row |
| the scalers' runtime writer is func_8002A2C4 alone | verified | the 4-site write census + the raw word 0x0C00A8B1 at 0x80022554 |
| the executor = the only SsUtKeyOn/SsUtSetVVol caller | verified | 1 site each, func_8002A0C8/func_8002A140 |
| the boot scalers = 0x5A, the CD pair = variant-keyed | verified | func_80029D64 tail + func_80029FA8/29F9C |
| the CD mute x6 + restore x1 live in the frame row | verified | func_8002A29C/func_8002A26C caller censuses |
| the percent CD helper is machine-dead | verified | func_8002A208 zero refs of any form |
| pass 15's open (3): the wrapper trio = the CD lane | verified | the trio bodies + caller censuses |
| the dispatcher record's mixer offsets are game-side state | verified | func_8003F2D8's D_800AC37C==4 gate + the func_80045174 walk |
| pass 30's "executor volume path is the likely meet" | refuted | no overlap between the two subsystems' cell sets |

## What this closes and what it opens

Closed: pass 30's open (c) — the audio output path, as a complete
three-layer model with the meet refuted; pass 15's open (3) — the
SsSetSerialVol wrapper trio belongs to the CD lane; the
func_8002A208 dead-helper finding joins the lane's dead-cluster
list (the scheduler + driver-2 pair, the request producers, the
steal machinery, the card enumeration loop, and now the percent
helper).

Opens: (a) the gameinfo field semantics at runtime (the PCSX-Redux
trace item — now sharper: the player-record ids the lane programmer
consumes are the whole live input of the music lane's config);
(b) the full card-driver entry map (pass 34/35's open); (c) the
attract timer D_800ABE7C's per-state value map (the slam sites +
the mute sites give the frame machinery two consumer pairs);
(d) the D_800AC37C == 4 gate — which dispatcher state picks the
position-pair packing (a bounded follow-up on func_8003F2D8's
caller); (e) the standing runtime questions.
