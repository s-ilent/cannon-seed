# G3 the B92F8 sound-trigger surface — the six readers of func_80041FE8.s,
# the (time, effect) stream player, the once-latch machinery, the sound
# chain behind them, the rank build + the two seat publishers feeding the
# D_8017E048 registry, and the intr_start_aux3 dlabels that are CODE
# misfiled as data in BOTH regions (pass 154, 2026-12-29)

Window cron-agent-loop-202612292210 (job 540513 fire 75). Closes fire 74's
Next (1) (= the pass-153 doc §11 item 1): *func_80041FE8.s's five B92F8
readers — the OTHER consumer of the never-written cell*.

HEADLINE: **the second B92F8 consumer is the sound-effect trigger surface.**
All six readers in func_80041FE8.s test the SAME bit (0x20) of the same
never-written cell, and every arm behind them forwards into
`func_80030744(id)` — a translation-table walk over `D_80074F94` that lands
in `func_8002AC68`, the voice starter (per-id volume table × the global
volume, normalized by 0x7F, into the psyq Ss* layer). The piece pass 153
could not name is now named: **D_800B92F8 & 0x20 = the master sound-arm
gate**, its two consumer files are the SLAVE-screen band (the modes 5/6/7/9/10
gate, decoded pass 153) and this file, and the never-written verdict
extents to the whole surface: no sound ever fires from these arms in retail
JP — while the stream *walk* itself and its clock are fully live elsewhere
(see the erratum below). ALSO: the `intr_start_aux3` dlabels in BOTH
regions hold real instructions (JP = func_80042990's true tail, EU =
func_80042528's body), zero references — the pass-144 census lesson live
again, this time in a symbol-named data label.

ERRATUM vs pass 153 §3 (no contradiction, a scope note): the B92F8
read-only-zero verdict stands — the cell is never STORED — but the
*(time, effect)* stream machinery behind func_800423FC is live: the clock
`D_800B92B8` advances +2 per tick (JP func_80023DA4/func_80023DB4 in the
func_80023100 band; EU twins on D_800B9ACC). What never fires is the
B92F8-gated DISPATCH of that clock's work. My first scan pass missed the
JP store because a `head -12` truncated the rg output — the banked lesson
(scan windows wide, never trust a truncated list) is re-banked.

Read-only; 79 byte-verified facts in
`scripts/pass154_b92f8_sound_trigger_surface.py` (tags A–T). No C/asm/yaml
edits; no renames; no match claim changed.

## 1. The six readers (tag A)

`asm/g3org_jp/nonmatchings/func_80041FE8.s` reads `D_800B92F8` six times
(the pass-153 raw-word scan's "five readers" undercounted by one):

| # | VA | function | the arm |
|---|----|----------|---------|
| 1 | 0x800421D8 | func_800421C8 | the seat publisher's gated copy arm |
| 2 | 0x80042400 | func_800423FC | the (time, effect) stream player |
| 3 | 0x800424F4 | func_800424F0 | the latched wrapper (4 external sites) |
| 4 | 0x80042564 | func_80042560 | the latch CLEAR |
| 5 | 0x80042594 | func_80042590 | the extended wrapper (internal) |
| 6 | 0x800425C8 | func_800425C4 | the direct wrapper (3 external sites) |

All six `lhu` share encoding 0xF8924294 and all six are followed by
`andi .., 0x20` — reader 1's mask lands in `$t0` and is HELD across its
whole 4-seat loop, readers 2-6 re-test per call. One bit, six arms; the
cell is never written anywhere in the tree (pass 153), so none of the six
arms can run in retail JP.

## 2. The stream player (tag B)

func_800423FC (called once per frame at 0x8003FF24 inside the
func_8003FF14 block): mask on → cursor = `lw D_800B8D48`; the stream is a
list of **(time, effect) halfword pairs**:

- `time == -1` = the end marker (exit, cursor NOT saved);
- the clock gate: `lh D_800B92B8 < time` → hold (exit, cursor NOT saved —
  the same pair is re-read next frame until the clock catches up);
- the kill switch: iff `lh D_800B8ED0 == 1` and effect in 0xC..0xF → exit;
- effect >= 0 → `func_80042524(effect)` (the once-latch);
- effect < 0 → three more halfwords are consumed and
  `func_80042590(effect & 0x7FFF, p1, p2, p3)` is called with p1..p3 **dead**
  (the callee forwards only a0 — the pass-153 dead-argument class);
- then func_800424D8 saves the advanced cursor back.

## 3. The once-latch and the wrappers (tags C, D)

func_80042524: `lh D_800B94C0` nonzero → silent return; else
D_800B94C0 = 1 then `jal func_80030744((s16)a0)`. func_80042560 (called at
0x8003FEA4) is the mask-gated CLEAR of D_800B94C0 — the latch is re-armed
while the mask bit reads set, which it never does in retail. The two
direct wrappers (func_800424F0 / func_800425C4) are gate → `jal
func_80030744((s16)a0)` bodies. Call-site arguments (tag S): the constant
0x3F rides both 0x80040688 and 0x80040868 delay slots, 0 rides 0x80032954,
and the dynamic ids are `lh s4+0xEE` / `lh s0+0x10` / `lh s5+0xBC` /
`lh a1+0x10` — constant and object-field effect ids.

## 4. The sound chain (tags E, F)

func_80030744(id): walks `D_80074F94`'s {id, mapped} short pairs
(+4 per pair) to the 0xFFFF terminator; a hit loads `a0 = lh pair+2` (the
mapped id) and calls `func_8002AC68(a0)`; a miss returns. The table opens
{1→0, 3→1, 4→2, 0→3, 2→4, 5→5} then carries the 0x39/0x3A/0x3B/0x3C →
6/7/8/9 band (byte-verified rows). func_8002AC68: negative ids bail to
func_8002AE28 (which carries the printf error arms); otherwise the per-id
half `lh D_8007498C[id*2]` multiplies `lhu D_800B8A38` (the global volume),
is normalized by `div 0x7F`, and drives func_80066094 (@0x8002ADBC) /
func_80066FB4 (@0x8002AE00) / func_8006647C (@0x8002AE98) — the psyq Ss*
layer, unnamed in this module's symbol space.

**Semantic closure:** the stream entries are (time, sound) pairs, the
extended commands are sounds with three dead args, the latch makes the
first entry of a stream fire exactly once per arm, and the D_80074F94
table maps game-side sound ids onto the voice layer's ids.

## 5. The clock and the stream source (tags G, H)

- The clock: JP `func_80023DA4` = `lhu D_800B92B8; addiu 2` →
  `func_80023DB4` stores it back (inside the func_80023100 band). EU twins
  func_80023DBC/func_80023DCC on `D_800B9ACC`. The stream clock is live.
- The selector func_80041F5C (mode machine):
  `stream = lw [D_80097EF0 + state*48 + variant*4]` with state = `lh
  D_800B9108`, variant = `lh D_800B8DC8`; `D_80097CE4[variant]` →
  D_800B92E8; `B8DE0 = lhu B90A0`; **the clock resets to 0 per stream
  pick**. The default reset func_80041F2C: clock 0, B8DE0 0, cursor =
  D_800B92E8 = D_800B88EC (the RAM staging base). func_80041F08/func_80041F14
  wipe 0x7B objects at 0xAC stride over D_80178CC8.

## 6. The rank build and the two seat publishers (tags I, J, K, T)

The per-frame block func_8003FF14 calls, in order: the stream player
(0x8003FF24) → the seat publisher func_800421C8 (0x8003FF2C) → the percent
chaser func_80042650 (0x8003FF34) → the rank build func_80042018
(0x8003FF54).

- **The rank build**: per seat k, D_800B90B0 bit k set → score = `lw
  seatobj+0x34` else 0 → `D_801523C8[k] = {score, k}`; the bubble sort
  (func_80042090's adjacent 16-byte swaps while rec[i].word <
  rec[i+1].word, 4 outer passes) sorts descending; the winner = `lh
  D_801523CC` after sort → `D_80152448[seat] = {score, 1}`, the rest
  {score, rank}.
- **The rank publisher** (func_80042180/func_800421A4, ungated): per seat
  k: `D_8017E048+0x10k+4` = word D_80152448[k].score (always); `+8` = rank
  iff D_800B90B0 bit(rank) set else 0; `seatobj+0x38` = the same. This is
  the write side of pass 153's mode-8 aggregate walk (which reads row+4).
- **The gated copy arm** (func_800421C8/func_800421F0/func_8004222C): the
  mask held in t0 across the loop; per seat: seatobj+0x60 != 0 AND mask →
  copy {word seatobj+0x34 → row+4, half seatobj+0x38 → row+8, half
  seatobj+0x86 → row+0xE}; EVERY seat accumulates (s16)seatobj+0x34 into
  `D_800B8EE8` (init 0 per call).
- **The ungated publisher** (func_800425F8/func_80042610, called at
  0x8003FE98): row+0 = `lhu seatobj+0x3C`, row+0xA = `lhu seatobj+0x44`,
  row+0xE = `lhu seatobj+0x86` — row+0xE has TWO writers (the gated arm
  and this one).
- **The accumulator's consumer** (tag K): func_80023530 reads D_800B8EE8
  and computes *10 (sll 2 + addu + sll 1) — the same *10 law as pass 153's
  vsprintf score chains; the seat-score sum feeds the total display.
- The registry band's other readers (tag T): func_800440CC (four sites:
  0x80044550/0x800445A4/0x80044C98/0x80044D20) and func_80042DEC
  (0x800439B0) — the per-field consumer decode = next-pass work.

The 0x10-stride registry record at D_8017E048 + 0x10k now has its full
writer map: {+0 = seatobj+0x3C (ungated), +4 = the seat score word (rank
publisher + gated arm), +8 = the rank (rank publisher + gated arm), +0xA =
seatobj+0x44 (ungated), +0xE = seatobj+0x86 (both)}.

## 7. The rest of the file, pinned (tags L, M, N, O)

- **The seat initializer** func_8004226C/func_800422C0/func_8004232C
  (jal @0x800403E0 in the mode machine, plus one inside func_80025094):
  per seat: `sh s5 → seatobj+0`; ten field writes around seatobj+0x5C; the
  +0x52..+0x5A sub-record from `D_80097D14[s5*16]` (three words ×3, one
  lhu, the +0x58 tail = s16 + 0x2000 with the negative arm negating
  first); `func_800268C4(0x11, s5)` → seatobj+0x88, the (v0-3) < 2 arm
  sets seatobj+0x5C = 1. The D_800B90B0 writes sit right next to the
  0x800403E0 call (0x800403EC zero + 0x800404AC set).
- **The percent chaser** func_80042650: a0 = `lh D_800B92C8` (0 → return);
  target = max(lh D_800B91E8, 0); delta = value − target; |delta| < 0x14 →
  step 1, < 0x64 → 0x14, else 0x64; B92C8 += signed step — the displayed
  percent moves toward its target by bounded steps.
- **The tick pair**: func_800426F8 (31 mode-machine sites): D_800B9450 =
  a0, D_800B9310 = 0, jal func_80042748; func_80042728 (22 sites):
  D_800B9310++, return −1. func_80042748 selects D_80097F50 (B8ED0 == 0)
  vs D_80098160 (else), entry a0*8; func_80042778 publishes {+0, +2, +4} →
  D_800B9468/946A/946C (+0x1E on the third iff B8ED0 == 0); func_800427BC
  sets D_800B946E = 1 and B946C += 2.
- **The popup-object dispatchers**: func_800427E4 (a0 = the object):
  selector `lh a0+0x24` > 4 → exit; `jtbl_80021E20` = {0x8004281C,
  0x8004282C, 0x8004283C, 0x8004284C, 0x8004285C} = {func_80042908,
  func_80042A60, func_80042A94, func_80042B7C, func_80042BFC}.
  func_80042874: the same selector 0..3 as an if/else chain →
  {func_80042990, func_80042A60, func_80042AF8, func_80042C1C}. The caller
  func_800414F0 dispatches the object state `lh s0+0` over `D_80021DD0`
  (8 entries word-verified: state 0 → continue, 1 → func_80042874 path,
  2..6 → func_800427E4 path, 7 → func_80042874 path). The five handlers'
  bodies (the 0x76/0x24/0x4A/0x4E/0x52/0x66 field maps, the
  func_80031594/func_8003184C coordinate transforms, the +0x78 ramp) are
  the next pass's meat.

## 8. THE AUX3 FINDING (tags P, Q)

`intr_start_aux3` — a name carried in all six targets' symbol files
(type:s32) — is **code misfiled as data** in both g3org regions:

- **JP** (asm/g3org_jp/nonmatchings/func_80041FE8.s, 0x80042A08..0x80042A60,
  22 words): func_80042990's TRUE TAIL. The label is declared
  `nonmatching func_80042990, 0x78` and the body truncates right after its
  last jal; the 22 words continue it and close with {lw ra 0x14(sp), lw s0
  0x10(sp), jr ra, addiu sp 0x18} — exactly matching func_80042990's own
  prologue (addiu sp −0x18; sw ra 0x14; sw s0 0x10).
- **EU** (asm/g3org_eu/nonmatchings/func_80041C08.s, 0x80042530..): the
  same symbol on a DIFFERENT slice — the EU func_80042528 label (twin of
  JP func_80042908 at −0x3E0) keeps only TWO insns (addiu sp −0x18; sw ra
  0x14) and its whole body from 0x80042530 is filed under the aux3 dlabel
  (the words decode as the 0x76-field reader: sw s0 0x10(sp); addu s0, a0,
  zero; lhu v0, 0x76(s0) — the twin of JP func_80042908's head).

Both dlabels have ZERO code references in their whole trees (line-level
scan, declaration lines excluded) — the symbol exists only in the symbol
files. The fix is a splat-yaml size correction (give func_80042990 its
0xD0 extent / func_80042528 its 0x88 and drop the dlabels) — **a curation
candidate, parked read-only here**: it changes the extracted shape and
belongs to the owner-adjacent yaml lane, not a decode pass. Note the EU
address-map trap: EU's aux3 sits at 0x80042530, NOT at JP − 0x3E0
(0x80042628) — the two regions misfiled different slices of the same band.

## 9. The EU mirror (tag R)

The six reader twins live at JP − 0x3E0 in
asm/g3org_eu/nonmatchings/func_80041C08.s (0x80041DE8 / 0x8004201C /
0x80042110 / 0x80042180 / 0x800421B0 / 0x800421E4) with the EU cells
D_800B9B0C (the gate), D_800B955C (the cursor), D_800B9ACC (the clock),
D_800B96E4 (the mode byte). The player twin func_8004201C and the latched
wrapper twin func_80042110 are shape-equal on the masked streams. The
per-region address-map discipline (pass 150/152) held: the EU label
`func_800425B4` hits found by an earlier raw-word scan were EU's OWN
namespace, not JP's — cross-region caller scans must resolve through each
region's own symbol map.

## 10. Close state and next

Close state: 1 commit this window (script + doc + index + TASKS record);
tree clean, pushed; oracle UP disc-free; no C/asm/yaml edits (docs-only
research — no match claim changed); zero renames; single-session clean;
disc links still 404 (day ~82, fresh-set request stands).

Next (in priority order):
1. **The popup-object handlers**: func_80042908 / func_80042990 /
   func_80042A60 / func_80042A94 / func_80042AF8 / func_80042B7C /
   func_80042BFC / func_80042C1C / func_80042C4C — the five-branch object
   state machines over the 0x24 selector (the field maps, the
   func_80031594/func_8003184C coordinate chain, the +0x78 ramp, the
   func_80042D28 D_80098360/D_80098378 table reads), plus who allocates
   the objects and what the jtbl selectors' semantic states are.
2. **The registry consumers**: func_800440CC's four D_8017E048 sites and
   func_80042DEC's — which rows/fields each reads, closing the writer map
   of §6 against pass 152's slot-0x11 wording.
3. **The seat-object field map**: the +0x3C/+0x44/+0x60/+0x86 fields'
   writers (the initializer's ten writes + the mode-machine writes) to
   finish the D_8017E048 provenance chain.
4. fire 74's Next (2)-(6) (the seat objects' +4/+8 writers continue here
   via §6; the slot-0x11 semantics; D_801506D8's renderer; the trio-cell
   writers; the 0x80022DF8 retitle).
5. links return → fresh-set FIRST, then runbook Phase A/B (ladder CLOSED,
   C owner-gated).
6. the standing fresh-set request (day ~82).
7. do-NOT-grab list unchanged (mainmenu_jp lane, shared names, owner-gated
   rows, parked lanes per WORK_QUEUE.md) + the aux3 yaml fix parked for
   the curation lane (§8).
