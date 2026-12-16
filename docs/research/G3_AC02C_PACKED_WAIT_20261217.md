# R1 pass 98 — AC02C closes: the packed wait cell, its writer set, and
# the record-table diagnostic walk

Fire-41's Next (1) item: AC02C's remaining writers (the 0x800435D8 arm).
This pass closes the cell. All addresses g3_jp unless marked; docs only,
zero tree change.

## 1. The answer in one line

D_800AC02C is the sequence module's WAIT cell stored in PACKED 15-tick
units. The 0x800435D8 arm is the per-record-row decrement of that
diagnostic walk (`AC02C = max(AC02C - 15, 0)` per qualifying row), and
the cell's full circuit is: armed to 0x1D0 (464) by the WAIT_STEP0 phase
arm (twice, plus a third assert via the set helper), re-armed/selected by
the func_80043354 helper's difficulty chain, decremented by 1 per
WAIT_FOR_START tick (pass 88/90), decremented by 15 per record row by the
0x800435D8 walk, zeroed by NEXT_SEQUENCE, and read back through the
`AC02C / 15 / 10` division chain whose quotient 3 (from 464) is exactly
the value WAIT_STEP0 branches on.

## 2. The complete site census

Nine static sites, all g3_jp (python census over asm/g3_jp/nonmatchings):

| site | function | op | note |
| --- | --- | --- | --- |
| 0x80023A00 | func_800239F4 (func_80022AFC.s unit) | lh read | the boot-side read |
| 0x80042E78/88 | func_80042E10 (WAIT_FOR_START) | lhu read + sh write | the pass-88/90 per-tick decrement (-1) under the (AC4DC == 0 && AC164 != 0) gate |
| 0x80042F64 | func_80042F18 (WAIT_STEP0) | sh write | AC02C = 0x1D0 (464) |
| 0x80042F9C | func_80042F18 | sh write | the same 0x1D0 again (double store) |
| 0x800431A0 | func_8004319C | lh read | the START_SW arm's read |
| 0x800432B8 | func_80043290 (NEXT_SEQUENCE) | sh write | AC02C = 0 |
| 0x80043370 | func_80043354 | sh write | the set helper (AC164 == 0 arm: 0x1D0) |
| 0x800433F0 | func_800433EC | lh read | THE PACKED READ: AC02C / 15 |
| 0x800435B4/435D8 | func_800435B0 + func_800435D4 | lhu read + sh write | THE 0x800435D8 ARM: the -15 floored decrement |

## 3. The 0x800435D8 arm — the record-table diagnostic walk

The census rows func_8004354C + func_8004357C + func_800435B0 +
func_800435D4 + func_800435E0 reassemble into ONE walk over the
0x8C-stride record table (the pass-91 record region D_801474FC family;
this walk's base = D_80147524):

- **prologue func_8004354C**: `v0 = lh AC0F4`; zero -> return (the gate:
  the walk runs only while AC0F4 != 0); `a2 = 0` (row index); `a1 = 1`
  (the slot bitmask); `t0 = lw AC17C` (the active-slot bitmask,
  pass-97-adjacent cell); `a3 = 8` (the marker value); `a0 = D_80147524`.
- **row test func_8004357C**: `v0 = (short)a1 & t0` — bit not set -> next
  row (func_800435E0); else `lh v0, -0x4(a0)`; if `v0 == 8` ->
  func_800435B0; else `lh v0, 0x0(a0)`; if `v0 != 8` -> next row; else ->
  func_800435B0. So a row qualifies when either of its two adjacent
  marker halfwords (the -0x4 tail cell of the previous row and the +0x0
  head cell of this row base) reads 8.
- **THE ARM func_800435B0 + func_800435D4**: `v0 = lhu AC02C; v0 -= 0xF
  (15); if (sign-extended) >= 0 -> store; else v1 = 0` — then
  **func_800435D4 stores v1 into AC02C at 0x800435D8** (the named write
  site) and computes `v0 = a2 + 1` for the loop.
- **loop step func_800435E0**: `a2 = v0; a0 += 0x8C`; if `(short)a2 < 4`
  -> back to func_8004357C (delay slot: `a1 <<= 1` — the bitmask shifts
  to the next slot); else return (the func_800435FC bare-return tail).
- THE WALK IS FOUR ROWS (a2 < 4), matching the panel-row count of pass
  97 and the pass-91 record-region 4-row shapes.
- The neighboring rows func_800434E0/434F4/43504/43514 + func_80043528
  are the REVERSE walk of the same table (s0/s2 -= 0x8C per step, s1 the
  countdown): per row it calls func_800436F4(s0, s1) / func_80043770(s0)
  / func_800437F8(s0) or — func_80043514 — `printf("Invalid entry_mode
  %d (in sequence.c)", lh 0(s2))`, the game's own diagnostic for an
  unhandled record type (the same D_800213D8 format that named the unit
  in pass 96).

## 4. The set helper and the difficulty chain

**func_80043354 (0x2C)** — called from FIVE sites (func_80042F18 the
WAIT_STEP0 arm, func_8004308C, func_80043118, func_800431B0, func_8004323C
— the phase-arm family): `v0 = lh AC164`; non-zero -> func_80043380; zero
-> `AC02C = 0x1D0 (464); AC5A4 = 0x30 (48)` (the difficulty-0 default).

**func_80043380 (0x4C)**: `jal func_80043464` (the per-difficulty
prologue); `v0 = lh AC4DC`; non-zero -> **func_800433EC** (the packed
read); else `AC164 >= 4` -> **func_800433CC**: `jal func_80045054(a0 =
0x3F (63))` (the 63-tick variant); else `v1 = lh 0x78C($gp)` (= D_800AB9F8):
`== 1` -> **func_800433D4**: `jal func_80043290` (the NEXT_SEQUENCE reset —
so AC02C = 0, the wait skipped) then `j func_80043454` (the shared return
tail); else -> **func_800433E4**: `jal func_8004354C` — THE DIAGNOSTIC
WALK of section 3 runs here, inside the set helper itself.

## 5. The packed read — the base-15 division chain

**func_800433EC (0x1C)**: `v0 = lh AC02C; v1 = 0xF; div v0 / v1` (the
`break 7` div-by-zero guard) -> **func_80043408** (the LO/HI overflow
guard) -> **func_80043420**: `v0 = mflo` (the /15 quotient); `v1 = 0xA;
divu v0 / 10` (second guard) -> the continuation consumes `AC02C / 15 /
10 = AC02C / 150` (quotient in LO, remainder in HI). For the armed value
464: 464 / 15 = 30 r 14; 464 / 150 = **3 r 14** — and func_80042F18's own
branch after `jal func_80045B9C` tests `== 3`, the same quotient. The
pass-88/90 "packed base-15 counter" gloss resolves: the cell is stored in
15-tick units and the readers unpack it by the /15 (then /10) division
chain.

## 6. The WAIT_STEP0 arm — the arming context

func_80042F18 (0x118, the " WAIT_STEP0" phase arm; beacon through
func_80022D9C = channel 0, not channel 1): `ABFEC = 0x201 (513)`; `jal
func_80044738`; `jal func_80044DD0`; `AC17C = 0` (the slot bitmask); `AC164
= 0`; **`AC02C = 0x1D0 (464)` twice**; `AC5A4 = 0x30 (48)`; `ABE7C = 0`;
`AC494 = 0`; `AC43C = 0` (the event step selector); `0x78C($gp) = 0`
(D_800AB9F8); `AC404 = 0`; `ABE74 = 1`; `ABF94 = 0`; **`ABE94 = 1`** (the
event GROUP selector -> group 1 = the 3-stage list [0x80040840,
func_800408A8, func_80040934] of pass 96's table); `jal func_80043354`
(the set helper re-asserts AC02C = 464 + AC5A4 = 48 for AC164 == 0); `jal
func_80045B9C` then the `== 3` branch (the div-chain quotient, section 5)
selecting the D_80147540/D_801476E4 setup path or the v0 = 2 path.

## 7. What this changes in the books

- Fire-41's Next (1) "AC02C's remaining writers (the 0x800435D8 arm)"
  closes: the writer set is complete at five writers (func_80042E10 -1/tick,
  func_80042F18 464 x2, func_80043290 0, func_80043354 464, the
  func_800435B0/435D4 walk -15 floored) and three readers (func_800239F4,
  func_8004319C, func_800433EC + the walk's own lhu).
- The pass-88 open (a) / pass-90 "packed base-15" gloss resolves into the
  concrete division chain (AC02C / 15 / 10, quotient 3 from the armed 464).
- The record-table diagnostic walk is the SECOND consumer of the AC17C
  slot bitmask (the first was func_80041FCC's pool path in pass 96) and
  the second 0x8C-stride 4-row walk (the first = pass 91's func_80044A18
  zero family) — the record region's tooling shape is now consistent:
  one forward diagnostic walk (AC0F4-gated, the -15 arms) and one reverse
  handler walk (the per-type dispatch + the entry_mode printf).
- The wait-skip path (0x78C($gp) == 1 -> the NEXT_SEQUENCE reset from
  INSIDE the set helper) is a new cross-link: the difficulty selector can
  reach into the reset function to zero the wait cell.

## 8. Open (honest)

- func_80043464 (the per-difficulty prologue), func_80045054 (the 63-tick
  variant's writer side), func_800436F4/43770/437F8 (the reverse walk's
  per-type handlers), func_80045B9C (the == 3 source), and the div
  chain's continuation after func_80043420 (where LO/HI land).
- The two marker halfwords' exact record fields (the -0x4 tail cell vs
  the +0x0 head cell of the 0x8C row base D_80147524).
- AC0F4's writer set (the walk's gate cell) and the 0x800435CC delay-slot
  value's consumer (v0 = a2 + 1 rides both branches).
