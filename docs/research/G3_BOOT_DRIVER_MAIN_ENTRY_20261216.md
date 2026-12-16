# R1 pass 93 — the master loop's entry: main() = the boot driver
# 0x800224C0, and the embedded glue chain that calls it

Pass 90 closed with an honest open: the results master loop
func_80042C90 has no direct caller in the extracted surfaces, its
entry read as "function-pointer word outside the extracted surfaces".
This pass closes it. The caller exists — it is INSTRUCTION-ENCODED
INSIDE A DATA ROW, invisible to every committed-asm caller census and
to the xref census's lui/word/gp channels. All addresses g3_jp unless
marked; docs only, zero tree change.

## 1. The census that failed, and the channel that was missing

The hunt ran across all eight retail images (the TRUE baselines were
restored this window from the in-repo extract/ twins — see the
window record; witness 8/8 again):

- exact data words 0x80042C6C / 0x80042C90 / 0x80042C64: ZERO in all
  eight images (xref_census word channel).
- neighborhood words into [0x80042C60..0x80042D4C]: ZERO.
- unaligned byte patterns (LE 6C 2C 04 80 etc.): ZERO.
- lui+lo compositions, 6-instruction window: ZERO.
- wide-window addiu/ori compositions (48-instruction lookback, both
  the 0x8004 positive-lo and the 0x8005 negative-lo pages, all eight
  images): ZERO.
- committed-asm branch/jal forms (symbolized + raw lowercase): ZERO.

**THE GAP: xref_census.py has no jal/j channel.** A direct
`jal target` is encoded as opcode 3 with the 26-bit field
(target >> 2) & 0x3FFFFFF — the value 0x0C010B1B is NOWHERE equal to
the target address itself, so neither the word channel nor the lui
channel can see it. The first manual scan forgot the 0x3FFFFFF mask
and also saw nothing; the corrected masked scan found the sites in
seconds. Tool gap banked; the census now carries the channel (see
tools/xref_census.py this commit's sibling change).

## 2. THE FIND: jal 0x80042C6C at 0x800226F4

- g3_jp: word 0x0C010B1B at VA 0x800226F4 = `jal 0x80042C6C`.
- g3_eu: word 0x0C010A35 at VA 0x80022750 = `jal 0x800428D4`
  (the EU twin entry — same +8 offset into the same jr-ra stub
  shape: EU stub func_800428CC, entry initializer at 0x800428D4,
  loop head func_800428F8, dispatch table D_8008B734).

Both sites sit INSIDE data rows — embedded code the scanner
classified as data. objdump never symbolized them; no committed asm
line carries them.

## 3. The caller decoded: main() = the boot driver 0x800224C0

The embedded function containing the jal:

- **extent 0x800224C0..0x8002278C (0x2CC), frame 0x48** — prologue
  `addiu sp, sp, -0x48; sw ra, 0x40(sp)` at 0x800224C0/C4; epilogue
  `lw ra, 0x40(sp); nop; jr ra; addiu sp, sp, 0x48` at
  0x8002277C..0x80022788. This is pass 85's "boot asset-prep
  function 0x800224C0" — pass 85 pinned its call INTO the band
  (jal 0x8002278C at 0x8002258C, verified again this pass) and now
  its full body is decoded: the driver calls the whole game.
- pre-call block 0x80022690..0x800226F4:
  - jal 0x8002ADA0 with a0 = D_8016AEA8 (the movie sequence
    context, pass 73) built at 0x8002269C/A0, a1 = D_800ABA9C (the
    boot zero-range start, the crt0 stub's own target) and a2 = 2 in
    the delay slot; then jal 0x8004B958 with a0 = 1 in the delay.
  - `AC364 = 4` (ori v0, 4; sw via 0x800AC364).
  - the three TRACE BUFFER heads cleared with `sb zero`:
    0x800CD1E4, 0x800CD3E4, 0x800CCFE4 — the strcat-append channels
    of pass 90 reset to empty strings before the game starts.
  - `AC4F4 = 0` (sh zero) — the loop-exit cell (pass 90: the loop
    runs while lh AC4F4 != 1).
  - `AC3C4 |= 0x20` (lhu AC3C4; ori 0x20; sh) — the gate bit the
    AC3C4-cursor leaf inside the loop tests (0x80042C08 `andi v0,
    0x20` bail); the boot driver arms the cursor machinery it is
    about to call.
  - **jal 0x80042C6C** — the master-loop entry initializer (frame
    0x18: func_80044108 reset, ABEDC = -1, s0 = &D_8008AF1C) falling
    into the loop head func_80042C90. THE ENTIRE GAME SESSION RUNS
    INSIDE THIS CALL.
- post-call chain from 0x800226FC: jal 0x80022B6C, jal 0x800265E4,
  jal 0x8002A7D8 (the stream probe of pass 85), jal 0x8002FB20, ...
- tail 0x80022764..0x80022778: a0 = 0x80020080, a1 = 0x801FFF00,
  jal 0x8004B474 — the RAM-wide clear — then the epilogue.

## 4. The glue above it: crt0 main glue, gp = 0x800AB26C

The driver's ONLY caller: **jal 0x800224C0 at 0x80047F90** — inside
the data row data_80047F1C (VA 0x80047F1C..0x80047FAC), which
carries the crt0 MAIN GLUE as embedded code:

- 0x80047F40..0x80047F64: a0 = 0x80171F04 (the boot zero-range END),
  v1 = *(0x800920D4), a1 = v0 - v1 - a0 (the memory-size
  computation), a0 = the heap base argument.
- 0x80047F68..0x80047F6C: **ra parked to 0x800ABC3C** (a static
  cell) — the restart-parking pattern.
- 0x80047F70..0x80047F74: **lui gp, 0x800B; addiu gp, -0x4D94 →
  $gp = 0x800AB26C** — THE $gp VALUE, now pinned from the image
  itself (the LOADMAP's "crt0 stub initializes $gp" gets its
  constant).
- 0x80047F78: fp = sp; jal 0x8004B494 with a0 += 4 in the delay
  (the __main/ctor stage of the glue).
- 0x80047F84..0x80047F8C: ra restored from 0x800ABC3C.
- 0x80047F90: **jal 0x800224C0 = THE CALL TO main()**.
- 0x80047F98: `break 0x4D`-shaped word — the post-main trap (main
  never returns; the kernel halts here).

So the boot-to-game chain, end to end, all of it embedded or
scan-labeled code:

pc0 0x80047EF0 (zero-fill D_800ABA8C..D_80171F04, return 4)
  → crt0 glue 0x80047F40..0x80047F94 (gp = 0x800AB26C, ra parked,
    ctor call)
    → jal 0x800224C0 = main / the boot driver
      → init calls; the movie-context pair; AC364 = 4
      → trace buffers reset; AC4F4 = 0; AC3C4 |= 0x20
      → jal 0x80042C6C = THE MASTER LOOP (the game)
      → jal 0x80022B6C = the module-exit handler (see §5)
      → more calls; the RAM-wide clear; epilogue
    → break trap.

## 5. Bonus closure: pass 91's "no direct caller" for the reader

The first post-loop call lands on ANOTHER embedded function:

- **0x80022B6C (frame 0x38)**: prologue
  `addiu sp, sp, -0x38; sw ra, 0x34(sp)`, and its FIRST body call is
  **jal func_80045C20** (delay: sw s0, 0x30(sp)) — pass 89/91's
  module-exit player-carry snapshot. Then: lh D_800ABFC4 (the
  pass-87 cell), `bne v1, 1` gate, the func_80025944 sequence with
  a0 = 2 and a0 = 6, the slt/beq arm, jal 0x80025590 with a0 = 6.
- The masked jal scan also re-ran over the pass-91 reset cluster:
  func_80044108 (the loop's own reset) keeps its single caller (the
  entry initializer's jal at 0x80042C74); func_80045C20's blanket
  "no direct caller — function-pointer-dispatched" is REFUTED — its
  caller is the embedded post-loop handler 0x80022B6C. The three
  resets func_800447A8 / func_80044A18 / func_80044950 still show
  ZERO references in every scanned form (jal/j with the mask, lui,
  word, gp) — their dispatch homes stay open (candidates: register
  dispatch inside the band's switch machinery, or embedded sites
  with register-held targets).

## 6. What this changes in the books

- Pass 90's honest open (master-loop entry) is CLOSED: the caller is
  main()'s embedded body at 0x800226F4, not a data word.
- The "results harness is entered once per boot under main()" is now
  the structural frame for the whole sequence family: the states,
  the STAR dispatcher, the timers — all run inside the single
  main()-called master loop, and the module-exit snapshot fires in
  the same embedded chain right after the loop returns.
- $gp = 0x800AB26C is banked for g3_jp (the xref census's gp channel
  can now run absolutized: `tools/xref_census.py g3_jp --gp
  0x800AB26C`).
- The scan lane's method gains a leg: caller censuses MUST include
  the masked jal/j channel over the raw images, because the boot
  region's real control flow lives in data rows (data_80022878 for
  the driver/band/post-loop fn — a stale-name row, true span
  0x80022288..0x80022800, name +0x5F0 pre-flip — and data_80047F1C
  for the glue, correctly named).
- EU twin confirmed instruction-identical: jal 0x800428D4 at
  0x80022750 in g3_eu, same pre-call shape (EU trace-buffer twins
  0x800CDA34/0x800CDC34/0x800CD834, AC-cell twins 0x800ACC14 /
  0x800ACBB4 / 0x800ACD44), same glue region above it.
