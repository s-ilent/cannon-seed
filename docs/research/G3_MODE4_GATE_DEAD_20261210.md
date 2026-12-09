# R1 pass 41 — the D_800AC37C == 4 gate: the mode cell has ZERO static
# writers in either retail image (two loads only, bss zero-init), so the
# position-pair pack in func_8003F2D8, the state-4 branch in
# func_8003F434, and pass 37's func_80045174 table walk are all
# dead-unless-runtime — the position pair's measured downstream stops at
# the dispatcher record copy

Date: 2026-12-10 (window cron-20261209-2210, job 540513's twenty-fourth
fire). Scope: g3_jp + g3_eu static census of D_800AC37C / its EU twin
D_800ACBCC and the gated call chains; docs only; zero source, YAML, asm
or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 37's open (d) — **the D_800AC37C == 4 gate on func_8003F2D8's
position-pair packing: which dispatcher state arms it**.

**Verdict: NONE — the cell has zero static writers. D_800AC37C is a
bss-band cell (the payload's zero tail 0x800AC000..0x800AC800,
zero-cleared by crt0 per module load) with exactly FOUR code lines in
g3_jp — the two `lui %hi / lw %lo` load pairs at 0x8003F2D8 and
0x8003F434's chunk — and NO store of any static form: no label-form
`sw/sh/sb`, no raw-`lui` immediate form, no `(0xADDR >> 16)`
expression form, no gp-relative store (offset 0x1110 unused), no
effective-address store through any tracked lui/addiu chain, and no
data-row initializer. The EU twin cell D_800ACBCC (+0x850 band, read at
EU 0x8003EF40 and 0x8003F104 in EU's dispatcher row func_800338AC.s) is
the same shape: two loads, zero writers. The == 4 tests therefore never
pass in the shipped static image of EITHER region: the value would have
to arrive through a runtime pointer/DMA path no static store reveals.
Consequences: (1) func_8003F2D8's == 4 pack (the D_8014752A/2C
dispatcher-record halfwords copied into the state struct's +0x2E/+0x30)
is dead-unless-runtime; (2) func_8003F434's == 4 branch (jal
func_8003F79C + func_80045B9C, reading s2+0x2E) is dead-unless-runtime;
(3) pass 37's "the func_80045174 walk copies +0x14/+0x1C/+0x5E into the
stride-0x10 table D_80170394" carries an ERRATUM — func_80045174 has
ZERO references of any form in g3_jp (no jal, no branch, no data word,
no hi/lo) — the walk never runs at all; (4) the position pair's
measured downstream therefore STOPS at the live dispatcher-record copy
(func_800442D4 -> D_80147524 +0x6/+0x8/+0x5E) — everything the
pass-37 note described past that copy is dead-unless-runtime, the
audio-output lane's next dead-cluster members joining the percent-to-CD
helper func_8002A208.**

## Part 1 — the census

D_800AC37C (g3_jp): `lw` at 0x8003F2DC (func_8003F2D8's head:
`ori v0, 4; bne v1, v0, func_8003F30C` — the non-4 path checks
s2+0x74 == -1 and calls func_8003F8F4) and `lw` at 0x8003F4A0
(func_8003F434: `ori a0, 4; beq v0, a0, func_8003F650` — the == 4
path). No other reference exists in any row, data file, curated bank,
or generated symbol list (the cell is an undefined bss symbol,
build/g3_jp.undefined_syms_auto.txt line 87).

Writer search performed: (a) all label-form stores — the row's
D_800AC37C lines are the 4 load lines only; (b) effective-address
tracking of lui(%hi)+addiu(%lo)+addiu(imm) chains and raw-lui immediate
chains across every g3_jp row, checking every `sw` offset for a
computed 0x800AC37C — zero hits; (c) raw page-address expression forms
(`(0x800ACnnn >> 16)`) — none in the target; (d) gp-relative offset
0x1110 (D_800AC37C = gp 0x800AB26C + 0x1110) — unused; (e) the bss
band itself — data_80080048.data.s ends at 0x800ABFFE, the payload
segment tail (yaml file 0x60848 + 0x2BFB8 = VA 0x800AC800) is the
implicit zero tail.

EU twin: D_800ACBCC = D_800AC37C + 0x850 (the pass-26/32 band), readers
at EU 0x8003EF40 / 0x8003F104 in func_800338AC.s (EU's dispatcher row,
the instruction-identical shift of func_8003F2D8/func_8003F434), zero
writers by the same scan.

## Part 2 — the gated chains

- **func_8003F2D8** (0x30 bytes): == 4 -> `sh D_8014752A -> s2+0x2E`,
  `sh D_8014752C -> s2+0x30` (the dispatcher record's position pair
  into the state struct); != 4 -> func_8003F30C (the s2+0x74 == -1
  check, func_8003F8F4(s2)). The non-4 path is the live one.
- **func_8003F434** (the chunk holding 0x8003F49C): the == 4 branch to
  func_8003F650 — `jal func_8003F79C; jal func_80045B9C; lhu s2+0x2E`
  (the state-4 re-read of the packed pair) — is the dead path; the
  fallthrough (the button-bitfield test D_800AC17C >> D_800AC17C[0],
  the 0x4C comparison chain) is live.
- **func_80045174** (0x40 bytes in func_80044B4C.s, the -0x4A halfword
  walk with the bgez self-loop): zero references of any form — pass
  37's walk description carries the erratum. Its target table
  D_80170394 stays image-initialized-zero with no measured writer (the
  pass-11 note's "tables MUST be populated at runtime" observation now
  extends to this table via a walk that itself is unreachable).

## Part 3 — the model refinement

Pass 37's three-layer audio model keeps its live layer intact: the
position pair IS copied into the dispatcher record by func_800442D4
(live, pass 37 measured), and the record's consumers stand. What
changes: the pair's further journey (the +0x2E/+0x30 pack-out and the
D_80170394 table walk) has no static execution path — the audio
position pair's runtime observability beyond the dispatcher record is
now a PCSX-Redux trace question, not a static one. The dispatcher's
mode word itself (whatever arms 4 into the cell) is likewise
runtime-only.

## Next specific R1 questions

(a) the bss tail 0x800AC000..0x800AC800's other residents (which
labeled cells in the AC3xx page ARE written — D_800AC38C/394/3B4/384
etc. — vs the dead ones, a one-pass classification);
(b) whether a DMA/bulk-copy path targets the band (the launcher/boot
rows' large copies; the module-swap state-restore question);
(c) the gameinfo field semantics at runtime (the PCSX-Redux trace
item — now also the only way to ever see D_800AC37C == 4);
(d) when disc links return: runbook Phase A/B then Phase D in order.
