# R1 pass 34 — the driver row's pool-side record: func_8002D0B0 is the
# memory-card slot mapper, the 0x0/0x10 selectors are psyq card channels,
# and the binding layer's pool mask is the card lane's container state

Date: 2026-12-09 (window cron-20261208-2210, job 540513's twenty-second
fire). Scope: g3_jp static decode, docs only; zero source, YAML, asm
or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 31's open (b), standing since the binding-mask note: **the driver
row's pool-side record layout — func_8002D0B0's tail branches and what
the 0x0/0x10 selectors point into.**

**Verdict: there is no game-side record behind the selectors — the
mapped values ARE psyq LIBCARD channel numbers. func_8002D0B0 is the
CARD-SLOT MAPPER: it reads the binding layer's pool mask
(func_800270DC = `lw v0, 0x94($gp)` = D_800AB300) and maps a raw
selector onto the card channel space — no container: selector 0 ->
chan 0x00, selector 1 -> chan 0x10 (the slot lives in bit 4), else
−1; container bank CFE94 active (mask bit 0): selectors 2..5 -> chans
0..3, selector 1 -> (mask bit 1 ? −1 : 0x10), else −1; container bank
CFEBC only (mask == 2): selectors 2..5 -> chans 0x10..0x13, else −1.
Every consumer feeds the mapped value straight into the psyq card
family (_card_info/_card_load/_card_clear/_new_card/_card_read) via
the executor func_8002D160 and its siblings. The binding layer's
"pool" and the card lane's slot pool are the SAME structure: gp+0x94
is written ONLY by the binding layer func_80026D6C (init 0, the two
container-condition bits) and read outside it ONLY by this card
mapper — pass 31's "the container model is cross-row" is now a
measured fact: the music lane's container bits ARE the card lane's
slot-pool state. One bonus: the slot-enumeration loop
func_8002C960..func_8002C9BC (build the bitmask of selectors 0..5
whose mapped chan passes the executor probe) is machine-total
unreferenced — the card lane's own statically-dead chunk.**

## Part 1 — the mapper (func_8002D0B0, 0x3C + tail chunks)

Entry: a0 = the raw selector (s1); jal func_800270DC (0x8002D0C0) —
the getter at 0x800270DC is an `alabel` mid-entry of func_800270D4,
returning gp+0x94.

- mask == 0 path (0x8002D0CC..0x8002D0E8): `sltiu s1 < 2`; fail ->
  return −1 (0x8002D0D4..DC); pass -> `s0 = (s1 << 4) & 0xF0`
  (0x8002D0E0..E8) — selector 0 -> 0x00, selector 1 -> 0x10.
- mask != 0, bit 0 set (func_8002D0EC, 0x8002D0EC..0x8002D108):
  `a0 = s1 − 2`; `sltiu a0 < 4` -> return s1−2 (0..3 — pass 31's
  "2..5 -> 0..3"); else func_8002D108 (0x8002D108..0x8002D120): s0
  starts −1; `s1 == 1` -> `mask & 2` nonzero -> return −1, zero ->
  return 0x10; other s1 -> return −1.
- mask != 0, bit 0 clear (func_8002D124, 0x8002D124..0x8002D144):
  `bne mask, 2` -> return s0 (STALE — but machine-dead: gp+0x94 only
  ever holds 0/1/2/3, the writer census is binding-layer-only, so
  bit0-clear && mask != 0 forces mask == 2 exactly); mask == 2:
  `s1 − 2 < 4` -> return `(s1−2) | 0x10` (0x10..0x13); else
  `s0 = −(s1 != 0)` (0x8002D140..0x8002D144) — −1 unless s1 == 0.
- Epilogue func_8002D14C. Full output space: {0x00, 0x10} ∪ {0..3} ∪
  {0x10..0x13} ∪ {−1}.

## Part 2 — the executor and the card family

func_8002D160 (0x8002D160..0x8002D1E0, the single-slot executor):
a0 = the mapped chan (s1), a1 = a mode flag (s0):
1. jal func_8002D9A8 — the quad-1 event check (see part 3); the
   incoming a0 is IGNORED (overwritten by the descriptor loads).
2. jal _card_info(a0 = chan) — psyq LIBCARD member
   (config/symbols.curated.txt placements; the A-syscall wrapper
   0xAB per the TASKS card-family record).
3. jal func_8002D8B8 — the wait-and-identify stub (prologue-only,
   falls into func_8002D8C0).
4. mode != 0 -> return the identified value; mode == 0: value == 2 ->
   return 2; value == 3 -> jal func_8002DA00 (quad-2 check) + jal
   _card_clear(chan) + jal func_8002D930 (quad-2 wait) -> return 2;
   else jal func_8002D9A8 + jal _card_load(chan) + jal
   func_8002D8B8 -> return.
   (Return taxonomy across the sites: 0 = ok, 2 = the load/clear
   path ran, 3 = the identify value, −1/−2/−0xA = the error codes —
   −0xA returned when the mapper itself fails, −2 on identify == 3
   at func_8002C9EC.)

The other seven call sites (0x8002CA48, 0x8002CAF0, 0x8002CB84,
0x8002CC54, 0x8002CD4C, 0x8002CE30, 0x8002CED4) share the shape —
map, −1/−0xA guard, then the executor or the direct family
(func_8002CA40's site: bzero(sp+0x10) + func_8002DA00 + _new_card +
_card_read — the format path; the rest: func_8002D160 with mode 0/1
and the 0/1/3 result taxonomy). Live callers: func_8002C9EC from
0x8002B568 and 0x8002B640; func_8002CAE0 from 0x8002BF24;
func_8002CB70 from 0x8002C3BC; func_8002CC30 from 0x8002C5E4 — the
card service entries inside the same row.

## Part 3 — the card event machinery

- func_8002D8B8 (0x8) is a prologue-only stub that FALLS THROUGH
  into func_8002D8C0 (0x8002D8C0..0x8002D920): loop TestEvent over
  the four descriptors D_800ABBA4/D_800ABBAC/D_800ABBB4/
  D_800ABBBC and return the index 0..3 of the one that fired
  (the wait-and-identify). func_8002D9A8 (0x8002D9A8..0x8002D9FC)
  runs the same four TestEvents once and returns (the fire-and-check
  quad-1 pass).
- func_8002D930 mirrors it over the SECOND quad
  D_800ABBC4/D_800ABBCC/D_800ABBD4/D_800ABBDC (func_8002D938 the
  identify variant, func_8002DA00 the fire-and-check twin).
- The two quads = the card event descriptor cells (one per card
  slot pair — end/error classes), registered by the card boot (the
  InitCARD/StartCARD/_bu_init chain banked in the TASKS card-family
  record). The descriptors are read via `lw` from the D_800ABBA4..
  band; the events themselves are psyq EVT descriptors.

## Part 4 — the cross-model cell and the dead enumeration loop

- gp+0x94 (D_800AB300) writer census: sw zero (init, 0x80026D74),
  sw v0 (bit 0x1, 0x80026D94), lw/sw (bit 0x2, 0x80026DC0/CC), lw
  (0x80026DEC) — ALL inside the binding layer func_80026D6C's span;
  the getter 0x800270DC and the card mapper are the only readers.
  The music binding layer composes the bits (container conditions
  per bank — pass 31), and the CARD lane's slot mapping consumes the
  same bits: one cell, two subsystems.
- The launcher runs the same template: mainmenu_eu's card executor
  func_8003D6B4 (0x8003D6B4..0x8003D734) is the func_8002D160 twin
  (func_8003DEFC the pre-step, _card_info, func_8003DE0C the
  identify, _card_load the reload path, func_800862C4 the
  _new_card/_card_write variant), and its eight call sites map the
  selector through their own mapper twin (`addu a0, v0` after the
  mapper jal) — the module-swap card-service symmetry.
- The enumeration loop func_8002C960..func_8002C9BC (0x8002C960:
  s1 = 0/s0 = 0/s3 = −1/s2 = 3 init, then the body func_8002C988:
  for s0 = 0..5, map the selector, −1 skip, executor probe, `s1 |=
  1 << s0` on pass) holds ZERO references of any static form: no
  jal/j/branch textual refs and no raw jal words (0x0C00B258 /
  0x0C00B262 sweep empty) — machine-total unreferenced, the card
  lane's first statically-dead chunk (the loop body's own back-edge
  bnez at 0x8002C9C4 aside).

## Claims

| Claim | Level | Backing |
|---|---|---|
| func_800270DC returns gp+0x94 = D_800AB300 | verified | the alabel lw at 0x800270DC |
| no-container map: selector 0/1 -> chan 0x00/0x10, else −1 | verified | 0x8002D0D4..0x8002D0E8 |
| container CFE94 map: selectors 2..5 -> 0..3; s1==1 -> (mask&2 ? −1 : 0x10); else −1 | verified | func_8002D0EC/func_8002D108 |
| container CFEBC-only map: selectors 2..5 -> 0x10..0x13, else −1 | verified | func_8002D124 |
| the mask != 2 guard on the bit0-clear path is machine-dead (mask ∈ {0,1,2,3}) | verified | the writer census + the bit0 test |
| the mapped value is the psyq LIBCARD chan everywhere | verified | all nine sites feed _card_info/_card_load/_card_clear/_new_card/_card_read |
| the executor = event-wait + _card_info + identify + load/clear paths | verified | func_8002D160 body |
| the two event quads D_800ABBA4..BC / D_800ABBC4..DC | verified | func_8002D8C0/func_8002D938 TestEvent loops |
| func_8002D8B8/D930 are prologue-only fallthrough stubs | verified | 0x8-byte bodies |
| gp+0x94 written only by the binding layer, read outside only by the card mapper | verified | the 0x94($gp) site census |
| the launcher runs the same mapper+executor template | verified | mainmenu_eu func_8003D6B4 + its own mapper twin |
| the enumeration loop func_8002C960..C9BC is machine-total unreferenced | verified | textual ref sweep + raw jal words 0x0C00B258/0x0C00B262 empty |
| the full card-driver entry map (the enclosing functions of the remaining sites) | open | bounded follow-up |

## What this closes and what it opens

Closed: pass 31's open (b) — the "pool-side record" is the psyq card
channel space; the 0x0/0x10 selectors are the two direct card slots
(slot in bit 4), the container paths map the selectors onto the
per-bank sub-slot chans (0..3 vs 0x10..0x13), and the binding layer's
pool mask is simultaneously the music lane's container state and the
card lane's slot-pool state.

Opens: (a) the full card-driver entry map — the enclosing functions
of the seven remaining call sites and their callers (the service
surface the launcher/game expose); (b) the launcher's mapper twin's
exact selector space (does mainmenu enumerate the same 0..5?); (c)
pass 33's open — who calls the func_80027B04.s setter family; (d)
the audio output path (pass 30's open (c)); (e) the gameinfo runtime
semantics (the PCSX-Redux trace item).
