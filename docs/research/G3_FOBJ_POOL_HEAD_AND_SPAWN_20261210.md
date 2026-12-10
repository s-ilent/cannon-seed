# R1 pass 45 — the object pool's head machinery: the pump walks only
# the first 4 slots, the pool layers into 0x158 pair-records, the live
# def-spawn family lives in the dispatcher row (func_800360F4 ->
# func_800360F4's func_80036210), the per-tick orchestrator
# func_80042A78 runs the object walk twice per tick around the phase
# cell, and the banked def-spawn machine func_800312E4/func_80031338
# has zero static references

Date: 2026-12-10 (window cron-202612102210, job 540513's twenty-sixth
fire). Scope: g3_jp rows func_80033C44.s (the dispatcher row) and
func_8002A2DC.s (the audio row), the data row data_80080048.data.s
(D_80089D3C, D_8008A2F4, D_800AB994, D_8008A990/D_8008AA00), and the
pass-44 pump blocks func_8004402C/54/9C. Docs only; zero source, YAML,
asm or oracle change; zero renames; zero curated banks. EU untouched
this pass (residue).

## The question this pass closes

Worklog next-question (1) of window cron-202612101410 — **"the FOBJ
loader side: who fills D_8016B014 and the packet layout"**.

**Verdict: nothing loads D_8016B014 from disc.** The pool is filled
in-process, slot by slot, by 27 static allocator call sites — all in
the dispatcher row func_80033C44.s — through the two scan wrappers
already banked in the producer-records atlas (func_80031530 with the
74-slot bound D_8016E1CC, func_800314B8 with the full 124-slot bound
D_80170364; both funnel into the func_800315AC ID==0 scan that stamps
+0xA8 = 100 and +0x30 = -1). The "packet layout" half of the question
dissolves into a correction of pass 44: the FOBJ-packet pump does not
walk the pool — it walks only the pool's first **4** slots.

## 1. The pump's 4-slot bound (pass-44 sharpening)

`func_800440CC` (sh 0 -> `func_8004402C` -> sh 1 -> `func_8004402C`
around the phase cell D_800AC29C) drives the loop pair
`func_80044054`/`func_8004409C` at 0x80044054..0x800440C8:

- `func_80044054`: `lh v1, 0x0(s0)` (the slot's type word); type > 7
  skips to the advance tail; type 0..7 jumps through
  `D_80021498[type]` (a table of in-row jump targets — absent from the
  producer-records atlas's dispatch tables), landing on either
  `jal func_800453D8` (0x80044080) or `jal func_80045348` (0x80044090)
  with a0 = the slot pointer, or the fallthrough.
- `func_8004409C`: the index `s1` is sign-extended and tested
  `slti v0, s1, 0x4` — the loop continues only while the index is
  below **4**, with `addiu s0, s0, 0xAC` in the delay slot.

So the STAR_MODE pump consumes exactly the first **4 pool slots**
(stride 0xAC from D_8016B014) — slots 4..123 are invisible to it. The
"runtime stream" of pass 44 is the pool's head: 4 slots, not 124.

## 2. The 0x158 pair-record layer

`func_800395F4` (0x800395F4..0x80039647, one caller:
`func_800393A4` at 0x800393E8, gated on the record's +0x2E >= 0) ends
with a division-based alignment test:

```
subu  v0, s0, D_8016B014      ; offset of the record inside the pool
divu  v0, v0, 0x158
mfhi  v1                      ; remainder: 0 or 0xAC
sltu  v1, zero, v1            ; 0 if 0x158-aligned, 1 if odd half
sll   v1, v1, 2
lw    v1, D_800AB994[v1/4]    ; D_800AB994 = { D_8008A990, D_8008AA00 }
sh    1, 0x90(a0); sw v1, 0x84(a0); jal func_80039694(a0)
```

The pool therefore layers into **0x158-byte pair-records**
(0x158 = 2 x 0xAC): 62 pair-records span the pool exactly
(0x5350 = 62 x 0x158 = 124 x 0xAC), the 74-slot allocation ceiling
D_8016E1CC is exactly 37 pair-records, and the test above classifies a
slot as the even or odd half of its pair, storing the matching ROM
parameter block pointer (D_8008A990 for even, D_8008AA00 for odd — two
0x70-apart parameter blocks in data_80080048.data.s) into **+0x84** —
a second writer of a field the producer-records atlas maps as the
clone-chain child link. The field is overloaded: handler-side
re-parameterization writes the pair-half parameter block, clone chains
write the child pointer.

## 3. The live def-spawn family (dispatcher row)

**`func_800360F4`** (0x800360F4, one caller: `func_80035418` at
0x80035504) is the def-spawn entry the atlas's creation-path 1
described — but reached from the dispatcher row, not the audio row:

1. `jal func_80031530` (74-slot bound) with the request record as a0;
   s1 = request, s0 = fresh slot (0 = pool full).
2. Failure path: `func_800355C8(request)` then return.
3. Success: `jal func_80036210` with a0 = request, a1 = fresh slot.

**`func_80036210`** (0x80036210) initializes the fresh slot from the
definition chain with a **different transition key** than the banked
machine: it reads the request's definition pointer `+0x60`, takes
**`lh(def+0x2C)`** as the D_80089D3C index (the banked
func_800312E4/func_80031338 pair keys on `src+0x2`), then stamps
dst+0x60 = new definition, **+0x28 = 1** (vs -1 in the banked machine),
+0x2A = 0, +0x0 = `lhu(def+0x0)` (type from the definition, as banked),
**+0x2E = `lhu(def+0x14)`** (fixed tail offset — no D_800AC164 global
index), +0x2C = `lhu(def+0xA)`, and continues into `lhu(def+0xBA)` and
beyond (the definitions are 0xB4-byte structs).

**Allocator-site census** (enclosing-function map, whole dispatcher
row): `func_80031530` (74-bound) x 12 producer functions —
func_800355E8, func_8003564C, func_800357C8, func_80035AA0,
func_80035C24, func_80035D58, func_80035E80, func_80035F80,
func_800360F4, func_800362C4, func_80036D78, func_80037108;
`func_800314B8` (124-bound) x 15 producer functions — func_8003688C,
func_800396F0, func_8003A5D4 (the banked clone-chain builder),
func_8003A710, func_8003AB40, func_8003AC48, func_8003AECC,
func_8003BC08, func_8003C094, func_8003C534 (x2), func_8003C60C,
func_8003C678, func_8003CAFC, func_8003CFD0. The 74-bound producers
cluster at 0x80035xxx-0x80037xxx, the 124-bound at 0x80036xxx-0x8003Dxxx.

Handler-side re-parameterization: `func_800395F4` (section 2) is
jal'd only from `func_800393A4` (a gameplay handler body touching the
+0x2A laser-contact flag, +0x8C, +0x30, func_80034C60) when +0x2E >= 0.

## 4. The per-tick orchestrator func_80042A78

The producer-records atlas characterizes func_80042A78 as the laser
walk's entry (its `jal func_8003E784` at 0x80042AB0). The full body is
the per-tick object-system orchestrator:

1. `sh s0, D_800AC29C` — publish the phase value s0 (the caller's
   scene/mode selector) into the phase cell.
2. Pre-tick machine chain: `func_8003E268` (s1 = 1 armed in the delay
   slot) -> `func_80044F60` -> `func_80044D2C` -> `func_800451B4` ->
   `sh s0, D_800AC1DC` -> `func_8003F198` -> `func_8003E784` (the
   banked laser walk: clears obj+0x2A over 124 slots, then the
   32-laser lsr_mode dispatch) -> `func_80044B7C`.
3. Gate: `lw D_800AB26C == s1(1)`? -> exit branch to func_80042BF0.
4. **The double object walk** — the same two-phase shape as pass 44's
   pump: `sh zero, D_800AC29C`; `jal func_80030BEC` (the banked
   sweeper entry: pre-steps func_80030C7C/func_80030DBC then the
   124-slot D_8008A2F4 walk); `sh s0, D_800AC29C`; `jal func_80030BEC`
   again.

So the sweeper walk runs **twice per tick** around the phase cell
(0 then s0), sharing D_800AC29C with the pump — two two-phase machines
over one pool: the sweeper covers all 124 slots every tick, the pump
covers the head 4 slots only in STAR_MODE1/2 ticks.

## 5. Reachability erratum on the banked def-spawn machine

The producer-records atlas's creation path 1 (`func_800312E4(src)` ->
`func_800314B8` -> `func_80031338(src, new)`) is body-verified but its
entry is **statically unreached** in g3_jp: zero named references, zero
raw jal words (0x0C00C4B9 for func_800312E4, 0x0C00C4CE for
func_80031338), zero raw j words, and zero data-row `.word` pointer
entries anywhere in asm/g3_jp or src/. The body decode stands; the
live equivalent of its behavior is the dispatcher-row family of
section 3 (func_800360F4 -> func_80036210), which allocates with the
74-slot bound and keys the definition table on def+0x2C. The audio
row's driver chain func_80030BAC/func_80030BEC remains live (section
4) — only the audio row's *spawner* is dead. EU reachability not swept
this pass (residue).

## 6. Verified vs inferred

Verified (read directly from the split rows): the 4-slot pump bound;
the D_80021498 jump-table dispatch shape; the 0x158 alignment test and
the D_800AB994 pair-half write; the func_800360F4/func_80036210 decode
and the allocator-site census (all 27 sites' enclosing functions read
from the row text); the func_80042A78 body sequence and both sweeper
call sites; the zero-reference sweep over func_800312E4/func_80031338.
Inferred (flagged): the "pair-record" reading of the 0x158 layer is a
structural inference from exact divisibility (62 x 0x158 = 124 x 0xAC
= 0x5350, ceiling 37 pairs = 74 slots) plus the even/odd remainder
test — no code comments or strings name it; the D_8008A990/D_8008AA00
blocks' field meanings are unread this pass.

## 7. Next specific questions

1. What do the pair-half parameter blocks D_8008A990/D_8008AA00 hold
   (0x70-byte twins; the +0x84 consumers read them as ROM pointers)?
2. func_80039694's body — the stamping tail's callee (called with the
   record pointer right after the pair-half write).
3. Is func_80036210's def+0x2C key the same field the banked type-0x18
   handler advances as its phase accumulator (+0x2C = lhu(def+0x2A)
   modulo wrap)? If yes, spawned children inherit the parent's phase.
4. Map the 12 74-bound producer functions to their gameplay handler
   types (which emitter states spawn through which bound).
5. EU twin sweep: the pump's 4-slot bound, the 0x158 layer, and the
   spawn family at the shifted VAs.
6. The pass-43 tie remains open: which of the named script files drive
   which producer (the script rows reach the dispatcher through the
   func_80022DE0 filename builder; the pool's producers are fed by
   handler logic — the intermediate request construction is the gap).
