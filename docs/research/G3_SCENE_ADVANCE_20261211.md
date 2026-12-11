# R1 pass 49 — the scene-advance mechanics: the timeline walks the 12
# rows linearly — each row's final step waits for the global frame
# counter D_800AC16C to reach the row's mark, then writes the next
# row's step offset into D_800AC43C, increments D_800ABE94, and jals
# the target chunk directly; func_800423C0 is the jump-to-DEAD path
# (scene 0xB); the DEFEAT row's end branches through the pass-40
# timer-value map D_800AC124; 33 scene-counter writers total

Date: 2026-12-11 (window cron-202612110610, job 540513's twenty-seventh
fire, third item). Scope: g3_jp dispatcher row chunks — the
D_800ABE94 scene-counter writer census (33 functions), the row-final
tail func_80040934 in full, and the alternate-path chunk
func_800423C0. Docs only; zero source, YAML, asm or oracle change;
zero renames; zero curated banks. EU untouched this pass (residue).

## The question this pass closes

Worklog next-question (1) of pass 47 — **the scene-advance mechanics:
which chunk advances D_800ABE94 / resets D_800AC43C per row**.

**Verdict: the scene axis is walked linearly by the rows' own final
steps**, each with a shared tail shape; there is no central
advancer.

## 1. The writer census

33 functions store D_800ABE94 in the dispatcher row (JP): seven are
step-table row-final steps (func_80040934 = row 1's WARP_AFTER2,
func_80040D60 = row 2's KICHI_SUCS2, func_80041184 = row 3's
HAMM_SUCS2, func_80041510 = row 4's DOL_SUCS2, func_8004165C = row 5's
CHIJOU middle step, func_800417B0 = row 6's HOUDAI middle step,
func_80041904 = row 7's DUCT middle step), four are the fail-path
chunks between rows (func_800407F8, func_80040C3C, func_8004105C,
func_800413F0), two are pass 43's SPARKBIT/HAKAI erratum pair
(func_80041AEC, func_80041B98), one is the alternate path
(func_800423C0), one is DEFEAT_SET6's lookup-driven end
(func_8004235C), and the remainder are the outcome/STAR_MODE region
resets (func_80041F18, func_80042984, func_80042F18, func_80043040,
func_800430F8, func_80043224, func_80043310, func_80043800,
func_80043ADC, func_80043BA8, func_80043C28, func_80043C68,
func_80043CFC, func_80043D90, func_80043EC4, func_80043FAC,
func_80043FD4, func_80044108 — the last being pass 44's STAR_MODE
reset block).

## 2. The shared row-final tail (func_80040934 read in full)

```
jal func_80022DE0(D_8002102C)      ; build the row's final script name
   ("WARP_AFTER2" for row 1)
lhu v0, D_800AC16C                 ; the global attract frame counter
sltiu v0, v0, 0x299                ; below the row's mark (665)?
bnez v0 -> func_80040990           ; yes -> the wait path
   ori v1, zero, 2                 ; (delay) the next row's step offset
; fallthrough (counter reached the mark):
sh v1 -> D_800AC43C                ; step index := 2 (row-specific)
lhu v0, D_800ABE94; addiu v0, 1
sh v0 -> D_800ABE94                ; scene := scene + 1
jal func_80044AC0
jal func_80040A88                  ; jump DIRECTLY into the next row's
                                   ; step-2 chunk (row 2's KICHIKUN)
```

So each row's final step: **wait for the frame mark, then write the
next row's step offset into the step index (2 for the row-1 -> row-2
transition), increment the scene counter, and jal the target chunk
directly** — the pass-46/47 dispatcher (func_800404D8) picks up the
same state on subsequent ticks. The step offsets are row-specific
(not always 2 — the other row-final tails carry their own ori
constants); the wait chunks (func_80040830/func_80040990) are the
below-mark paths, and D_800AC16C is the global frame counter gating
every advance (the same cell the audio-row state loop reads in the
banked pass-30 note).

## 3. The special paths

- **func_800423C0** (the tick driver's alternate path, pass 47): the
  two value alternatives in its tail are **-1 and 0xB** — the
  timeline's emergency/jump route writes the DEAD row (scene 11) or
  an invalid (-1) state; the pass-47 gate reading ("what runs when
  the timeline is not gated on") resolves to this jump-to-DEAD
  machine.
- **func_8004235C** (row 10's DEFEAT_SET6 end): the scene value comes
  from the lookup `D_800AC124[D_800ABE7C - 1]` — the pass-40 attract
  state timer's per-state value map decides the post-defeat scene —
  plus the row's final script name build (D_800212A4 region).
- The zero-writers (func_80041F18, func_80042984, func_80043310,
  func_80043800, func_80043FAC, func_80043FD4, func_80044108) are the
  outcome/STAR_MODE region's scene resets — the pass-44 STAR_MODE
  reset block among them.

## 4. Verified vs inferred

Verified (read from the split rows): the 33-writer census by owner;
func_80040934's full tail (gate constant 0x299, step offset 2, the
+1 increment, the direct func_80040A88 jal); the six other row-final
steps' shared shape (`lhu D_800ABE94; addiu 1; sh`); func_800423C0's
-1/0xB alternatives; func_8004235C's D_800AC124[D_800ABE7C-1] lookup;
the zero-writer set. Inferred (flagged): the per-row step offsets
beyond row 1 -> 2 (the other tails' ori constants are read but their
per-row mapping was not tabulated this pass); "global attract frame
counter" for D_800AC16C is a behavioral reading (the audio-row state
loop's use is banked, not this pass's evidence); func_80044AC0's role
in the tail is not opened.

## 5. Next specific questions

1. Tabulate every row-final step's mark constant (the sltiu bound)
   and step offset (the ori constant) — the full transition table.
2. The wait chunks' bodies (func_80040830/func_80040990) — what they
   do below the mark (re-run the final script? spin?).
3. func_80044AC0 (the advance tail's helper) and func_80040990.
4. D_800AC16C's writer (who increments the global frame counter —
   the launcher row's tick family is the candidate).
5. The fail-path chunks' scene writes (func_800407F8/40C3C/4105C/
   413F0) — do they jump the timeline to the FAIL steps of their own
   row?
6. EU twin of the transition table at the shifted VAs.
