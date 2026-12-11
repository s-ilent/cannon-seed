# R1 pass 52 — the gate cells' producers: D_800AC2B4 is the
# outcome/STAR_MODE hold-budget cell (armed per-outcome — the kill-all
# re-arm 10000, the D_800AC124 timer-map lookups, scene*20, -1
# releases — and drained 0x28/tick by func_80041F90's scoring loop
# while positive), D_800AC4AC's only writer chain
# (func_800441C4 -> func_800441E4, the ten-store ROM-default
# publisher) is STATICALLY UNREACHED so the pass-47 gate's first leg
# never fires statically, and D_8008AF0C's consumer is found — the
# per-bit adder loop that accumulates D_8008AF0C[D_800AC164] into the
# stride-0x8C slots at D_80147530 for each of D_800AC17C's first four
# set bits (with func_80044194 the matching zero-wipe from the
# STAR_MODE reset's fallthrough)

Date: 2026-12-11 (window cron-202612112210, job 540513's twenty-eighth
fire, third item). Scope: g3_jp cells D_800AC4AC / D_800AC2B4 /
D_800AC164 / the 0x780($gp) wrap counter, blocks func_80041F90/
41FCC/42024/42044/42054, func_80044108/44194/441C4/441E4, the census
over all their references, and the D_8008AF3C..4A ROM halfwords.
Docs only; zero source, YAML, asm or oracle change; zero renames; zero
curated banks. EU untouched this pass (residue).

## The question this pass closes

Pass 47's next-question (3): **D_800AC2B4/D_800AC4AC's writers (the
gate cells' producers) + D_8008AF0C's consumer**.

## 1. D_800AC4AC — the flag with no live writer (unreached erratum #3)

The census over D_800AC4AC finds exactly ONE store in the image:
0x8004426C inside func_800441E4 — a frame-less publisher that loads
seven halfwords from the ROM cells D_8008AF3C/3E/40/42/44/46/48
(values 3, 1, 1, 0, 1, 0, 0 per the data row) and stores TEN cells:

AC49C = 3, AC3CC = 1, ABDFC = 1, **AC1D4 = 0** (the script-stream
selector's mode word — pass 50's D_8008B1A8 row selector), AC224 = 1,
AC28C = 0, **AC4AC = 0**, plus AC064 = 0xF, AC2D4 = 0, AC2DC = 0.

Its only caller is the tiny wrapper func_800441C4 (jal at 0x800441CC)
— and **neither function has ANY other reference**: the named sweep is
empty outside their own rows and the raw-word sweep for the jal
encodings 0x0C011071/0x0C011079 finds nothing. So the whole publisher
chain is statically unreached — the lane's third unreached-machine
erratum (after pass 45's func_800312E4/func_80031338 and pass 41's
func_80045174 walk) — and **D_800AC4AC has no live static writer at
all**: the pass-47 three-way gate's first leg (`lh D_800AC4AC; bnez ->
step dispatcher`) never fires statically; the gate's effective legs
are the func_8002F1F4 pre-test, scene >= 9, and D_800AC2B4 > 0.

## 2. D_800AC2B4 — the outcome hold-budget cell (full census)

**Writers (JP)**:

- func_80035348 (the def-spawn region): `sh (a2 − quotient)`, a
  computed value (the AC09C-division tail at 0x800353DC/0x8003540C).
- func_80041AEC (the SPARKBIT_HAKAI region, 0x80041B34): -1, gated by
  a `sltiu 0x2704` (10004) test; the region's second site 0x80041B50.
- func_80041E90 (VICTORY region, 0x80041ECC): `(v1 * 20) & 0xFFFF` —
  scene-scaled arm.
- func_80041F18 (the outcome reset, 0x80041F60): the D_800AC124
  lookup value — **the same value also stored to D_800AC394** (the
  pass-45 orchestrator's gate cell — the pair).
- func_80041FCC (0x80041FD4): the running drain (section 3).
- func_80042054 (DEFEAT_INIT, 0x80042098): -1 (with ABFEC = 0x302,
  ABFC4 = 2).
- func_800423C0 (the alternate path, 0x800423E0): its tail value.
- func_800447A8 + func_80044950 (the kill-all family, 0x80044844/
  0x800449D0): **0x2710 (10000)** — the attract-restart re-arm.

**Readers**:

- The pass-47 gate itself (func_80040460): signed `lh; bgtz ->
  func_800404D8` — positive = the step dispatcher runs; <= 0 falls
  into the jal func_800423C0 alternate path.
- func_80042A78 (the orchestrator): `AC394 > 0 && AC2B4 < 2000 ->
  sh 0x20 -> D_800AC10C` (with s0 -> D_800ABEB4).
- func_800451B4 (the orchestrator chain): computes
  `AC394 − max(AC2B4, 0)`.
- func_80041E10 (VICTORY_SET5 region): `AC2B4 / 100` (div with the
  break-7 guard) — a percentage computation.
- func_80030F14 (the audio row): `get_game_info(3) != -1` then
  `AC2B4 / 100` — the same percentage shape in the audio lane.
- func_80041F90: the drain driver (section 3).

**Verdict: D_800AC2B4 is the outcome/STAR_MODE hold budget** — armed
per state/outcome (10000 on restart, timer-map values, scene*20,
-1 releases), drained 40/tick while the scoring loop runs, gating the
main timeline's step dispatcher positively and the alternate path
negatively, and feeding percentage/threshold computations in both the
game and audio rows.

## 3. The drain loop and D_8008AF0C's consumer (func_80041F90/41FCC)

func_80041F90 (the outcome region): if D_800AC47C != 0 -> exit; if
AC2B4 > 0 -> decrement it by 0x28 and fall into func_80041FCC; else
**AC47C = 1** (the done flag) and exit.

func_80041FCC (the while-positive body): commits the decremented
value to AC2B4; advances the gp-relative wrap counter
`lw/sw 0x780($gp)` — **D_800AB9EC** (JP gp = 0x800AB26C, banked) — by
+0x28 per tick, wrapping `counter -= 0x3C` when it reaches 0x64; then
runs the ADDER LOOP:

```
a2 = lh D_8008AF0C[lh(D_800AC164)]   ; the per-mode halfword
                                     ; {0,60,30,20,15,12,10,0}[mode]
v1 = &D_80147530
a3 = lw D_800AC17C                   ; the 4-bit demo-request word
                                     ; (pass 50's scene-0 scan source)
loop (a0 = bit index 0.., a1 = set bits found):
  if bit a0 of AC17C SET:
    a1++
    *v1 += a2                        ; accumulate the mode halfword
  v1 += 0x8C                         ; stride 0x8C per BIT scanned
  until a1 == 4
```

So **D_8008AF0C is the per-mode per-tick adder table**: while the
hold budget is positive, each set bit of D_800AC17C (up to four)
accumulates the mode's halfword into its own slot at
D_80147530 + k*0x8C — the dispatcher-record region's stride-0x8C slot
family. The matching ZERO-WIPE is func_80044194 (sh zero -> *v1 over
D_801474FC + k*0x8C, k = 0..3), reached by FALLTHROUGH from
func_80044108's tail (pass 44's STAR_MODE reset block, which also
clears ABF4C/ABF94) — the reset block wipes the slots the adder
fills.

D_800AC164 (the mode index into D_8008AF0C) has six writers:
func_80022FD0 + func_80023A80 (the launcher row), func_80042F58
(zero), func_80042FFC, func_8004374C, func_80044820 (zero, kill-all).

## 4. Verified vs inferred

Verified (instruction-level): the single-store census on AC4AC and
the unreached status of func_800441C4/441E4 (named + raw-word sweeps
empty); func_800441E4's full ten-store body with the ROM values
{3,1,1,0,1,0,0} + 0xF; the complete AC2B4 writer/reader lists with
each site's value shape; func_80041F90's drain-then-done flow; the
0x780($gp) = D_800AB9EC wrap counter arithmetic (+0x28, wrap -0x3C at
0x64); the adder loop's exact indexing (stride 0x8C per scanned bit,
first four SET bits, base D_80147530) and D_8008AF0C's halfword
values {0,60,30,20,15,12,10,0}; func_80044194's wipe (base
D_801474FC) and its fallthrough entry from func_80044108; the six
D_800AC164 writers.

Inferred (flagged): the "hold budget" label for AC2B4 (the values,
drain rate, gate polarity and percentage uses are verified; the
intent label reads through the outcome region's unopened heads); the
"scoring" reading of the adder loop (the accumulation is verified;
what the slots feed is the slots' own consumer census, not opened);
the AC164 mode-index semantics (writers verified; which launcher path
sets which mode is residue); whether any runtime path re-arms AC4AC
outside the static image (the unreached publisher is the only static
candidate).

## 5. Next specific questions

1. The stride-0x8C slots' consumer (who reads D_80147530.. + k*0x8C)
   — what the accumulated per-mode values drive.
2. D_800AC47C's writer set (the done flag's other producers) and
   func_80041F90's own caller (which outcome state runs the drain).
3. func_80035348's full body (the def-spawn region's AC2B4
   computation: the AC09C division and a2's meaning).
4. The unreached publisher's intent — func_800441C4/441E4's ROM
   defaults re-seed AC1D4/AC4AC etc.; is the chain reached via an
   indirect vector (the mode-handler slots are all named — none is
   441C4 — so likely compile-dead; confirm against the EU image).
5. D_800AC10C's consumers (the 0x20 the orchestrator publishes while
   AC2B4 < 2000) and D_800ABEB4's.
6. EU twin of the gate cells at the shifted VAs (the ACBCC-band
   twins).
