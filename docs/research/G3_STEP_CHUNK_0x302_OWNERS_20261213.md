# R1 pass 66 — the 0x302 cluster's step-table attribution: all eleven
# WINDOW_MGR arms belong to the timeline's row-opening chunks — one per
# row 1..10 (two of them the raw unnamed chunks 0x80040840 = "WARP_AFTER_INIT"
# and 0x80042064 = "DEFEAT_INIT") plus one conditional mid-row tail in
# HASSHIN2 (row 0) — and pass 62's two label-based owners (func_80040830,
# func_80042054) were splat-straddle artifacts whose extents are epilogue +
# the next chunk; the uniform opener archetype publishes a per-scene constant
# N to ABFAC + AC51C, clears AC3DC, and resets the step index to 1; the
# func_8004528C wait-predicate ALWAYS returns -1, which makes its callers'
# fall-through paths statically dead and the demo ENTRY 0x303 store
# unconditional; and the ABDDC gate's full lifecycle closes (zero at
# INIT_HASSHIN, one at VICTORY_INIT, -1 abort via func_8003B8D0, read by
# VICTORY_SET3)

Date: 2026-12-13 (window cron-202612131410, job 540513's thirty-third
fire, first item). Scope: g3_jp the giant dispatcher row
asm/g3_jp/nonmatchings/func_80033C44.s (the eleven 0x302 sites and the
step chunks owning them), the helper labels func_8004525C/func_8004528C
(func_80044B4C.s), func_80023D78 (func_80022AFC.s), the step-table data
row data_80080048.data.s, and the script strings data_80020000.data.s.
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 62's next-question (1) / fire 32's Next (1): **the 0x302 cluster's
step-table attribution — which of pass 47's 12x62 step-table rows own
the ten band sites** (pairs with pass 50's transition table). Pass 62's
flagged inference left the ten band sites as "step-chunk band" without
per-site owners; this pass pins every site's owning row/step/script and
corrects two of the census's label-based owners.

## 1. Two splat-straddle corrections first

Splat extents inside func_80033C44.s straddle logical chunk boundaries
wherever a chunk's epilogue adjoins the next chunk's prologue. Two of
pass 62's eleven owners were such artifacts:

- **func_80040830** (census site 2's owner): its extent (0x38) is
  WARP_CHU's epilogue (`lw $ra, 0x14($sp)` / `lw $s0, 0x10($sp)` /
  `jr $ra`) followed by the raw chunk **0x80040840**, whose body is
  WARP_AFTER_INIT. The `bnez $v0, func_80040830` from WARP_CHU's wait
  path (0x800407C0) lands on the EPILOGUE (a plain return), not on the
  store. The 0x302 store at 0x80040868 belongs to the raw chunk
  0x80040840 = the step-table's row 1 entry — **owner: WARP_AFTER_INIT
  (row 1 step 1)**.
- **func_80042054** (census site 11's owner): its extent (0x10) is ONLY
  an epilogue. The 0x302 store at 0x8004208C belongs to the raw chunk
  **0x80042064** = the step-table's row 10 entry — **owner: DEFEAT_INIT
  (row 10 step 1)**. The outcome-reset family's entries into
  func_80042054 (the `j` at 0x80041F88 from func_80041F18, the `bnez`
  at 0x80041F9C and the `j` at 0x80041FC4 from func_80041F90, the
  `bnez` at 0x80041FE4 from func_80041FCC — four entries, not two) all
  land on that epilogue: they are RETURN paths after the reset work,
  and none of them arms 0x302. **The outcome reset does not re-arm
  WINDOW_MGR** — its own ABFEC store is the 0x0000 (display-off) site
  14, and the display stays at mode 0 until the next row opener runs.

## 2. The attribution: every row opener arms WINDOW_MGR

All eleven 0x302 sites, by true owner (rows per pass 47's table; the
entering transfers re-verified this pass):

| # | store VA | true owner | row / step | script | arm shape |
|---|---|---|---|---|---|
| 1 | 0x800406C8 | func_800406C4 (tail of func_80040668) | 0 / 3 | HASSHIN2 (D_80020FEC) | CONDITIONAL: `bnez` when the decremented D_800ABE7C < 0x1E; value rides the delay slot |
| 2 | 0x80040868 | raw 0x80040840 | 1 / 1 | WARP_AFTER_INIT (D_80021010) | unconditional at chunk entry; N = 0x1D |
| 3 | 0x800409C8 | func_800409A0 | 2 / 1 | KICHI_BEFORE_INIT (D_80021038) | unconditional; N = 0x1E |
| 4 | 0x80040DF4 | func_80040DCC | 3 / 1 | HAMM_BEFORE_INIT (D_800210A4) | unconditional; N = 0x1F |
| 5 | 0x80041218 | func_800411F0 | 4 / 1 | DOL_BEFORE_INIT (D_8002110C) | unconditional; N = 0x30 |
| 6 | 0x800415A4 | func_8004157C | 5 / 1 | INIT_CHIJOU (D_80021158) | unconditional; N = 0x1C; SECOND entry = the direct jal from DOL_FAIL1's mark tail |
| 7 | 0x800416F0 | func_800416C8 | 6 / 1 | HOUDAI_BEFORE_INIT (D_80021174) | unconditional; N = 0x31 |
| 8 | 0x80041844 | func_8004181C | 7 / 1 | DUCT_BEFORE_INIT (D_80021198) | unconditional; N = 0x32 |
| 9 | 0x8004199C | func_80041968 | 8 / 1 | SPARK_BEFORE_INIT (D_800211B8) | unconditional; N = 0x33; also ABE74 = 2 first |
| 10 | 0x80041C30 | func_80041C08 | 9 / 1 | VICTORY_INIT (D_80021208) | unconditional; N = 0x38; also ABFC4 = 1, ABDDC = 1, AC19C++ |
| 11 | 0x8004208C | raw 0x80042064 | 10 / 1 | DEFEAT_INIT (D_80021268) | unconditional; N = 0x38; also ABFC4 = 2, AC2B4 = -1, ABF4C++ |

(No 0x302 site exists in rows 0's INIT_HASSHIN, row 11's DEAD_INIT, or
anywhere else — the census's 26-site grep already proved the negative;
rows 0 and 11 are the two rows whose openers never arm WINDOW_MGR.)

## 3. The opener archetype and the per-scene constant N

The nine row-opener chunks (sites 2-11) are one uniform shape (0x5C
bytes; the two raw chunks identical but unnamed):

1. `jal func_80022DE0(script-name)` — build the row's INIT script.
2. `sh zero -> D_800AC494` — clear the flag (HASSHIN3's expiry sets it
   to 1; DOL_FAIL1's tail and every opener clear it).
3. `ori $v0, 0x302; sh -> D_800ABFEC` — arm WINDOW_MGR.
4. `ori $v0, N; sh N -> D_800ABFAC; jal func_8004525C(N)` — publish the
   scene constant twice: ABFAC, and inside the helper AC51C = N +
   AC3DC = 0 + `jal func_800452AC`.
5. `ori $v0, 1; sh 1 -> D_800AC43C` — the step index moves to 1 (the
   row's SECOND step; the opener itself was step 0 of its row).
6. return.

The N constants (ABFAC = AC51C = N): row 1 = 0x1D (29), row 2 = 0x1E
(30), row 3 = 0x1F (31), row 4 = 0x30 (48), row 5 = 0x1C (28), row 6 =
0x31 (49), row 7 = 0x32 (50), row 8 = 0x33 (51), row 9 = 0x38 (56),
row 10 = 0x38 (56). The demo-band ENTRY writer func_800430A4 uses the
same helper pair with N = 0x29 (41). AC51C/AC3DC's consumer is
func_800452AC's band (residue, next questions).

Entry paths (reference-grepped across the whole g3_jp tree): the eight
NAMED openers have ZERO direct callers — they are reached only through
the step table (data row .word entries at D_8008AE04/AE20/AE3C/AE54/
AE60/AE6C/AE78/AE88) via func_800404D8's jalr. The two RAW chunks are
the step table's own raw entries (row 1's 0x80040840, row 10's
0x80042064). INIT_CHIJOU additionally has exactly ONE direct caller:
`jal func_8004157C` at 0x8004142C.

## 4. The row-boundary machinery the openers sit in

- **DOL_FAIL1's mark tail** (label func_800413F0 inside row 4 step 4):
  waits on `lhu D_800AC16C >= 0x1214`; when the mark arrives:
  AC494 = 0, AC43C = 0, ABE94++ (scene 4 -> 5), then `jal func_8004157C`
  — the fail path jumps STRAIGHT into row 5's opener, which re-arms
  WINDOW_MGR and resets AC43C to 1. (Below the mark: plain return.)
- **WARP_CHU's advance path** (func_80040798's fall-through, row 0
  step 5): waits on `lhu D_800AC16C >= 0x152`; when the mark arrives:
  ABE74 = 2, then the pass-50 demo-bit scan (s0 = 0..3 over
  `D_800AC17C >> s0 & 1`, `jal func_800246A8` per set bit), then
  AC43C = 2 (hard-set — it lands MID-ROW at row 1 step 3), ABE94++
  (scene 0 -> 1), `jal func_80044AC0`, then `jal func_80040934`
  (WARP_AFTER2, row 1 step 3). Below the mark: plain return through
  the func_80040830 epilogue.
- **HASSHIN2's countdown tail** (func_800406C4, row 0 step 3): per tick
  ABE7C--, and when the NEW value < 0x1E (sign-extended): 0x302 ->
  ABFEC (value in the bnez delay slot), `jal func_80023D78`, AC43C++,
  then `jal func_80040704` — continuing INTO HASSHIN3 the same tick.
  Above the threshold: `jal func_80043464` + `jal func_80023D78` per
  tick and stay (func_80023D78 walks the D_800717B4 cooldown table;
  func_80043464 sets up D_801474FC+0x1A4/+0x1E8 record-bank pointers —
  both multi-label, left to their lanes).
- **HASSHIN3's expiry tail** (func_80040758, row 0 step 4): on OLD
  ABE7C <= 0: `jal func_80023D78`, AC494 = 1, AC43C++, `jal
  func_80040798` — into WARP_CHU the same tick, NO ABFEC write.
  Above zero: the func_80043464/func_80023D78 wait pair and stay.

## 5. The func_8004528C polarity finding (always -1)

func_8004528C's complete body: `lhu AC3DC; addiu +1; sh; jr $ra` with
the return value -1 in the DELAY SLOT (`addiu $v0, $zero, -0x1`). It
increments the per-scene elapsed counter and ALWAYS returns -1. Every
branch keyed on its return value therefore has a fixed polarity:

- The four BEFORE chunks' `jal func_8004528C; bnez $v0, <continue>`
  (KICHI_BEFORE func_800409FC, HAMM_BEFORE func_80040E28, DOL_BEFORE
  func_8004124C, CHIJOU's func_800415D8): bnez is ALWAYS taken — the
  fall-through `jal func_80040524` is statically dead from every site.
  (func_80040524 itself is a 2-instruction stub: `ori 0x4F; addiu -1`
  — returns 0x4E, never runs.)
- The demo ENTRY writer func_800430A4: `jal func_8004528C; addiu $v1,
  -1; bne $v0, $v1, func_80043118` — bne is NEVER taken (v0 == v1 ==
  -1), so the **0x303 ENTRY store is UNCONDITIONAL per call** and the
  func_80043354 exit is statically dead. This inverts pass 62's flagged
  inference "store behind func_8004528C != -1": the store is the
  always-executed fall-through, mode 3's reachability stands, and the
  "wait" reading of the guard is the dead side.

## 6. The ABDDC lifecycle (closes pass 62's next-question 4)

D_800ABDDC's complete reference set (5 writers, 1 reader):

| site | label | effect |
|---|---|---|
| 0x80040594 | func_8004053C = INIT_HASSHIN (row 0 step 1) | ABDDC = 0 |
| 0x80041C4C | func_80041C08 = VICTORY_INIT (row 9 step 1) | ABDDC = 1 |
| 0x8003B8E4 | func_8003B8D0 | if `lh 0x90($a0) != 0`: ABDDC = -1 and `sh zero, 0($a0)` |
| 0x800447BC | func_800447A8 | ABDDC = 0 |
| 0x80044964 | func_80044950 | ABDDC = 0 |
| 0x80041D28 | func_80041D0C = VICTORY_SET3 (row 9 step 3) | the READER: `lh` gates VICTORY_SET3's 0x307 store |

So the gate is armed exactly at VICTORY_INIT (1), read mid-row by
VICTORY_SET3 (nonzero -> the GAMEOVER note-on path), and cleared by
INIT_HASSHIN at every row-0 restart plus the two zero-writers in the
driver band (func_800447A8/func_80044950); func_8003B8D0 is the abort
writer (-1, keyed by the caller-record's +0x90 halfword). VICTORY_INIT
also writes ABFC4 = 1 and DEFEAT_INIT writes ABFC4 = 2 — two of pass
60's five timeline-band ABFC4 writers pinned by name alongside their
variant keys.

## 7. Verified vs inferred

Verified (instruction-level, read from the asm this pass): the exact
extents of func_80040830 (epilogue + raw 0x80040840 body) and
func_80042054 (epilogue only) and func_800406C4; the eleven sites'
owners by the nearest enclosing step-table entry or branch source; the
bnez/bne polarities incl. the delay-slot value rides (0x302 at
0x800406A8, 0x2 at 0x800407C4 — the latter is NOT a mode write); the
opener archetype's six-step shape at all nine openers with the N
constants; the per-opener reference sets (eight named openers zero
direct callers; INIT_CHIJOU exactly one); DOL_FAIL1's tail and
WARP_CHU's advance path line-by-line; func_8004525C/func_8004528C's
full bodies; func_800430A4's guard polarity; the ABDDC six-site set
and func_8003B8D0's body; the script strings "HASSHIN2",
"WARP_AFTER_INIT", "DEFEAT_INIT" at their dlabels (the remaining
opener names per pass 47's banked grammar).

Inferred (flagged): "WINDOW_MGR is the dominant HUD mode" as a runtime
statement (the arms are static facts; the painters behind the never-
armed AC3C4 gate remain pass 56's verdict); the semantic reading of N
(scene length / countdown budget — ABFAC/AC51C's consumer
func_800452AC is undecoded); "the outcome reset leaves the display
off until the next row opener" (follows from the store set, but the
mode-0 painter's behavior is pass 59's arm-0 plain return); the
demo-bit scan's per-bit effect (func_800246A8 undecoded); the cooldown
walk func_80023D78 and the record-bank setup func_80043464 (entry
shapes only; multi-label bodies left to their lanes).

## 8. Next specific questions

1. AC51C/AC3DC's consumer chain (func_800452AC's body — what the
   per-scene constant N drives; whether ABFAC is a second display of
   the same budget or a separate cell with its own reader).
2. The row 1 -> 2 boundary: row 1's chunks WARP_AFTER/ WARP_AFTER2's
   tails — which mark advances ABE94 (1 -> 2) and whether any tail
   mirrors WARP_CHU's demo-bit scan shape (the row 0 -> 1 advance is
   now banked; rows 2-4's boundaries ride the BEFORE chunks'
   func_8004528C-tick loops).
3. D_800AC494's reader (the flag HASSHIN3's expiry sets and every
   opener clears — who consumes 1, and what it gates).
4. func_80044AC0's body (WARP_CHU's advance-tail call between the scan
   and the WARP_AFTER2 jump).
5. The EU twin sweep (standing): the eleven arms at the EU VAs (expect
   the same archetype; the N constants and raw-chunk addresses will
   differ).
6. When disc links return: the fresh-set FIRST re-provisions baselines/
   (disc_return's witnessed gates), then runbook Phase A/B, then Phase
   D in order per docs/DISC_RETURN_RUNBOOK.md (func_8006AF70
   owner-gated SKIP without the owner call).
