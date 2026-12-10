# R1 pass 42 — the bss tail resident classification: the band is the
# crt0-zeroed beyond-image bss (retail header b_size = 0), 95/107 JP and
# 96/111 EU referenced cells carry static stores (sh-dominant), 12/15 are
# read-only (pass 41's D_800AC37C class now quantified), and the EU twin
# shift is a uniform +0x850 for 102/107 addresses

Date: 2026-12-10 (window cron-202612101410, job 540513's twenty-fifth
fire). Scope: g3_jp + g3_eu static census of every cell at or above the
payload end (0x800AC000 JP / 0x800AC800 EU); docs only; zero source,
YAML, asm or oracle change; zero renames; zero curated banks.

## The question this pass closes

Next-question (a) — **the bss tail 0x800AC000..0x800AC800's resident
classification (which AC3xx-page cells are written vs dead)**.

**Verdict: the band is real, crt0-zeroed static bss — not heap, not
DMA scratch, not an address-space accident. 107 referenced addresses
(82 linker symbols + 25 symbol-less interior cells) span
0x800AC004..0x800AC5C4 in g3_jp; 111 (81 + 30) span
0x800AC804..0x800ACE14 in g3_eu. 95 of the 107 JP addresses and 96 of
the 111 EU addresses carry STATIC stores (sh 344 / sw 24 JP, sh 373 /
sw 26 EU — the band is a halfword-cell band), every one of them in
label form (%hi/%lo pairs); zero raw-numeric and zero gp-relative
references exist in either image. The 12 JP / 15 EU READ-ONLY cells
are pass 41's D_800AC37C class, now quantified: statically they can
only ever be read as their crt0 zero. The EU twin mapping is a uniform
+0x850 at the reference level for 102/107 JP addresses (including
AC004 <-> AC854 at the band head and AC37C <-> ACBCC), with 5
JP-only addresses (AC1E4 + the AC534/536/538/53A halfword run) and 9
EU-only addresses (the head cluster AC804/80C/814/83C/84C + the tail
run ACD84/86/88/8A, the same shifted slot as JP's run but with
different per-image usage).**

## Part 1 — the physical band

- The PS-X EXE header declares **NO bss**: the header writer
  tools/mkpsxexe.py packs zeros at 0x20 (data addr/size) and 0x28 (bss
  addr/size), filling only pc0@0x10, gp0@0x14, t_addr@0x18,
  t_size@0x1C (= the linked payload length: 0x8C000 JP → payload VAs
  0x80020000..0x800AC000; 0x8C800 EU → end 0x800AC800), sp0@0x30.
  This writer's output is byte-exact against the witnessed true-image
  hashes when CI is green, so the facts are pipeline facts. (Caveat
  banked: the local baselines/ images in this window are the retired
  woven-era dumps per baseline_audit 8/8 MISMATCH — every other number
  in this note is read from TRUE-space sources, the split asm rows and
  the tree's symbol files, which the rollback does not touch.) The
  disc loader therefore clears NOTHING beyond the image — the band's
  zero state is established by the game itself.
- The crt0 entry (pc0 = func_80047EF0 JP) loads v0 = D_800ABA8C,
  v1 = D_80171F04, then func_80047F00 loops
  `sw $zero, 0($v0); addiu $v0, 4; sltu $at, $v0, $v1; bnez` — a
  word-at-a-time clear of **[0x800ABA8C, 0x80171F04) = 0x67478 B**,
  starting 0x474 B INSIDE the image tail (the loaded image's last
  0x474 B are re-zeroed at runtime) and running 0x5C4 B past the
  payload end through the whole band. EU twin: pc0 = func_80047B58
  clears **[0x800AC2D0, 0x80172824) = 0x66554 B** (0x530 B in-image).
  Every band cell in both images starts zeroed by this loop; the
  header b_size = 0 is cosmetic because crt0 hardcodes the range.
- The malloc row is `addiu $t2, $zero, 0xA0; jr $t2; addiu $t1, 0x33`
  — a BIOS A-table syscall jump: the heap is kernel-managed and NOT
  statically placed. The band is not a malloc arena; it is pure
  linker-placed bss whose addresses the original build's map carried
  into the split (the undefined_syms_auto entries).

## Part 2 — the census

Forms swept per row (tools-free, full-text scan over
asm/<t>/nonmatchings/**/*.s and src c files): label tokens, raw
lui/addiu numeric pairs, gp-relative displacements (gp = 0x800AB26C JP
/ 0x800ABABC EU from the gp+0x94 = D_800AB300 anchor at func_800270DC),
and numeric 0x800ACxxx data words. Result: **1464 label-form events JP,
1552 EU, zero raw, zero gp-relative** — the band is referenced only
through %hi/%lo label pairs.

- JP: 107 referenced addresses (0x800AC004..0x800AC5C4); 82 have
  undefined_syms_auto entries, 25 are symbol-less interiors (e.g. the
  AC1CC cell with 18 references, and the AC534..AC53A four-halfword
  run).
- EU: 111 referenced addresses (0x800AC804..0x800ACE14); 81 syms,
  30 interiors.
- Consumer rows (JP events): the dispatcher row func_80033C44.s 982
  (67%), the audio row func_8002A2DC.s 188, the launcher row
  func_80022AFC.s 142, func_80044B4C.s 74, the boot/libgcc row
  func_80046C30.s 52, func_800280A4.s 14, func_80046A28.s 12. Seven
  rows own the whole band in JP; EU mirrors within ±5%.

## Part 3 — the store/read classification

Op histogram JP: lui 732 (one per %hi), sh 344, lhu 165, lh 151, lw 44,
sw 24, lbu 2, addiu 2. EU: lui 776, sh 373, lhu 166, lh 161, lw 46,
sw 26, addiu 2, lbu 2. **95/107 JP and 96/111 EU referenced addresses
carry static stores.** Hottest cells (JP = EU - 0x850 throughout):

- D_800AC43C / D_800ACC8C — 216 events, 68 stores: the launcher row
  sh-zeroes it (0x80023624, 0x800245BC) and the dispatcher row both
  reads (lh 0x800404E4) and writes (sh 0x800405D4) it — a hot
  halfword state cell reset by the launcher.
- D_800AC494 / D_800ACCE4 — 84 events, 37 stores.
- D_800AC16C (84 events), D_800AC164 (58), D_800AC50C (54),
  D_800AC5AC (52 events, 12 stores).

**The 12 JP read-only cells** (pass 41's class, quantified):
AC0DC, AC0F4, AC18C, AC1C4, AC36E, **AC37C** (the pass-41 cell, 4 refs
= two lui/lw pairs), **AC3C4** (36 events of pure lhu/lh reads from the
dispatcher row and func_80044B4C — the hottest never-written cell),
AC40C, AC414, AC41C, AC56C, and AC5C4 (a single lui+addiu pair at
launcher 0x80024284 — the ADDRESS is taken and no byte is ever
loaded/stored: an end-limit/pointer-form cell). EU twins: AC92C, AC944,
AC9DC, ACA14, ACBBE, **ACBCC**, **ACC14**, ACC5C, ACC64, ACC6C, ACDBC,
ACE14 — 12/12 at +0x850. EU adds three read-only cells with no JP
twin: ACD84/ACD86/ACD88 (lh/lh/lhu).

## Part 4 — the twin shift erratum

The "+0x850 band" shorthand of the earlier passes is a REFERENCE-level
truth, not a syms-level one: **102/107 JP addresses have a
signature-verified EU twin at exactly +0x850** (identical reference
count + op-shape), from AC004 <-> AC854 to AC5C4 <-> ACE14. The
undefined_syms_auto asymmetry (82 JP vs 81 EU entries) reflects which
cells the original builds gave linker symbols to, not layout. The 5
JP-only addresses (AC1E4; AC534/AC536/AC538/AC53A — a four-halfword run
that JP writes and EU never does) and 9 EU-only addresses (the head
cluster AC804/AC80C/AC814/AC83C/AC84C sitting BELOW the +0x850-mapped
body start AC854 — EU AC814 has 40 events and AC83C 54, both with no
JP signature match anywhere — plus the tail run ACD84/ACD86/ACD88/
ACD8A, occupying the SAME shifted slot as JP's AC534 run but with
different usage) are per-image private storage: the band head and the
AC534-slot are where the two builds diverge.

## Part 5 — the boot row's one seed store

Exactly ONE static band store lives in the boot/libgcc row
(func_80046C30.s): `sh $v1, %lo(D_800AC15C)($at)` at VA 0x80047810 in
func_800477F8 — the normal-result tail of a signed divide (the
INT_MIN/-1 overflow guard func_800477E0 breaks 6; the chunk then
mflo's the quotient into AC15C and sets up a1 = D_80170394, a0 = 3,
a3 = 0 for the following table walk). AC15C (16 events, 6 stores) is
therefore the one band cell whose first nonzero value arrives while
the boot chain is still running; every other cell's nonzero content is
written later by game rows.

## Consequences

1. Next-question (a) is CLOSED: 95/107 JP (96/111 EU) cells are
   statically written; the 12/15 read-only cells are the complete
   dead-unless-runtime residue, and pass 41's D_800AC37C verdict
   generalizes to exactly that set.
2. Next-question (b) (the DMA/bulk-copy state-restore) stays OPEN —
   the crt0 clear is a one-shot at boot; whether a runtime path
   bulk-copies the band on module swaps is unmeasured.
3. The band top 0x800AC800 (JP) is a docs convention; the true cell
   population ends at AC5C4 (JP) / ACE14 (EU) — AC5C4/ACE14 are
   address-taken end-limit cells, giving the band a natural
   self-describing extent of 0x5C4 (JP) / 0x614 (EU) bytes.
4. AC43C/ACC8C (216 events) is the band's hottest cell and the
   dispatcher/launcher's shared state hand-off — top of the decode
   queue.
