# R1 pass 56 — the emit leg's two arms are both never armed:
# D_800AC3C4 has ZERO writers in the whole repo (18 loads / 12 reader
# functions: eight masked sites — seven & 0x20 gates plus walker B's
# emit-arm t0 — and one & 1 gate and nine raw-value lh readers in the
# results band) and the record+0x60 event counter (D_8014755C +
# k*0x8C) has zero absolute references and no computed store on any
# record-family carrier, so walker B's mirror-emit leg is DOUBLY
# statically dead (trigger and gate both never armed — not a new
# unreached machine, a dead leg inside a live walker); plus three
# side censuses: the mode dispatcher func_80042C90's per-dispatch
# call block is the record FILL (func_80044294) + a 14-cell debug
# snapshot publisher (func_80044514 — which also writes AC2F4, the
# AC17C mirror pass 55's OR combiner reads) + the mirror snapshot
# (func_8004515C) + the & 1 gate tick (func_80042D4C), the launcher
# consume's tail ALSO disarms record+0x44/+0x46, and the fill chain's
# complete per-record field map gains +0x24/+0x26/+0x28/+0x2A

Date: 2026-12-12 (window cron-202612121410, job 540513's thirtieth
fire, first item). Scope: g3_jp the walker B emit leg's two arm
cells — D_800AC3C4 (the & 0x20 gate) and the stride-0x8C record
family's +0x60 event counter (D_8014755C + k*0x8C) — full write
census across all eight targets, the $gp-alias hypothesis ($gp =
0x800AB26C, AC3C4 = $gp + 0x1158), the data-segment pointer search,
the complete reader census with containing functions, the mode
dispatcher's per-dispatch call block, the launcher-consume tail
func_80023A84, the record fill chain func_80044294/442BC/442D4/
4434C/44390/443C0/44410/4443C/44470, the wipe func_80044194 and the
drain func_80041FCC/42024/42044 store sets.
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 55's next-questions (1) + (2): **the +0x60 event counter's
producer (who arms record+0x60 = D_8014755C + k*0x8C) and
D_800AC3C4's writer (the & 0x20 gate's arm)**.

## 1. D_800AC3C4 — zero writers, full reader census

Repo-wide census (all eight targets, address-form AND value-form):
**D_800AC3C4 has 36 references = 18 address-forming lui + 18 loads,
and NOT ONE store**. The store sweep covered `sw/sh/sb %lo(D_800AC3C4)`
and every `D_800AC3xx` store (neighbors AC3B4/AC394/AC384/AC3AC/
AC3A4/AC3FC/AC354/AC38C/AC32C/AC3BC/AC3CC/AC3DC/AC3EC all HAVE
writers — the cell sits in a written neighborhood but is itself
never stored); the $gp-alias hypothesis was swept and closed (pass
52 established $gp = 0x800AB26C, so AC3C4 = 0x1158($gp) — zero hits
at that offset and at the negative form); and the data-segment
pointer search (raw address word in .data/.rodata) found nothing.
The 18 loads sit in 12 reader functions:

| site | function | form |
|---|---|---|
| 0x80042C04 | func_80042BF0 | `lhu; andi 0x20` gate |
| 0x80042D50 | func_80042D4C | `lhu; andi 0x1` gate |
| 0x8004314C | func_80043130 | `lhu; andi 0x20` gate |
| 0x80044D3C | func_80044D2C (walker B) | `lhu; andi 0x20` = the emit-arm t0 |
| 0x80044F64 | func_80044F60 (script interpreter) | `lhu; andi 0x20` gate |
| 0x80045058 | func_80045054 | `lhu; andi 0x20` gate |
| 0x800450C8 | func_800450C4 | `lhu; andi 0x20` gate |
| 0x800450F8 | func_800450F4 | `lhu; andi 0x20` gate |
| 0x8004512C | func_80045128 | `lhu; andi 0x20` gate |
| 0x80046E60/0x80046E80 | func_80046E48 | raw `lh` + `beqz` x2 |
| 0x80046F5C | func_80046F38 | raw `lh` + `beqz` |
| 0x80046FEC/0x80047008 | func_80046FD0 | raw `lh` + `beqz` x2 |
| 0x800475CC | func_800475B0 | raw `lh` + `beqz` |
| 0x800476B0/0x800476CC | func_80047694 | raw `lh` + `beqz` x2 |
| 0x80047758 | func_80047744 | raw `lh` + `beqz` |

So the cell's read surface is THREE kinds: eight masked `& 0x20`
sites (the emit-gate family — pass 47's attract-tick gates, the
script interpreter's per-frame gate and walker B's t0), one masked
`& 0x1` site (func_80042D4C, jal'd by the mode dispatcher at
0x80042D00), and nine raw-value readers in the results band
(0x80046C30.s region — the func_80046E48/46F38/46FD0/475B0/47694/
47744 cluster whose nonzero paths jal func_80046EA8/func_80047038/
func_800476F4/func_800477A8). A cell both bit-tested at 0x20/0x1
and value-tested raw is a flag word whose low bits carry separate
meanings per consumer band.

**Verdict: never armed in this image.** With bss-zero as the only
value source, every `& 0x20` gate is statically closed (bgtz/beqz
take the zero path), walker B's emit-arm t0 is always zero, and all
nine raw readers always branch to their zero paths. The producer,
if it exists at all, is below the static census (interrupt/callback
side) — the same residue class as the pass-52 publisher chain, but
here there is not even an unreached writer chain to name: the cell
simply has no writer of any form in the static image.

## 2. record+0x60 — the event counter has no producer either

The absolute address D_8014755C has ZERO references repo-wide. The
counter is only ever reached computed: walker B reads it as
`lh 0x2C($a1)` on the +0x34 walk (a1 = D_80147530 + k*0x8C, so
0x2C-relative = record-base +0x60, verified at 0x80044D54/0x80044D68
— the read, the `beqz` skip and the consume store `sh zero, 0x2C($a1)`
all ride the same walk pointer). Producer hunt over every record
carrier:

- **the +0x34 walk**: the drain func_80041FCC (D_80147530-based,
  0x80042000) stores only `0x0($v1)` — the +0x34 adder accumulate;
  walker B stores only the consume and the sum.
- **the +0x28 walk** (a1 = D_80147524, the fill chain
  func_800442BC -> 442D4 -> 4434C/44390/443C0/44410/4443C/44470, a
  4-record loop with `a1 += 0x8C; a3 < 4`, jal'd from
  func_80044294 which is jal'd by the mode dispatcher at
  0x80042CA0): stores 0x5E/0x8/0x6/0x16/0x14/0x1A/0x18/-0x2/-0x4/
  0x2/0x0 relative to a1 = record +0x86/+0x30/+0x2E/+0x3E/+0x3C/
  +0x42/+0x40/+0x26/+0x24/+0x2A/+0x28 — **the fill's complete
  per-record field map gains the four low fields +0x24/+0x26/
  +0x28/+0x2A** (each a descriptor-pair fill: the ROM word read at
  D_8016AFB0/D_8016AE6C-style tables, `& 1` flag-invert, `<< 1`
  doubling — the same shape as the +0x42/+0x40 pair). Still no
  0x38($a1) (= record+0x60) store anywhere in the chain.
- **the base walk**: the wipe func_80044194 (4-record loop) zeroes
  ONLY +0x3C (the credit); walker A (D_801474FC-based) writes only
  +0x38 (the rank halfword); the results region's s6 walk
  (func_80022AFC, s6 = D_801474FC at 0x800237B0, `s6 += 0x8C` at
  0x80023CBC) is read-only.
- **the ARM and handlers**: func_800436B4 stores only +0x46/+0x44
  (countdown/type) and the AC17C arm word; func_800436F4 stores
  +0x46 and the ABF6C flag; func_80043604 zeroes +0x0; the drained
  watchdog func_80043770 and the no-op func_800437F8 store nothing
  into the family; the launcher consume tail func_80023A84 zeroes
  +0x44/+0x46 (see section 3).

**Verdict: no producer of any form.** The +0x60 event counter is
armed nowhere in the static image — like AC3C4 itself. The two
arms of walker B's emit leg are therefore BOTH statically dead:
the trigger (`record+0x60 != 0`) never fires AND its gate
(`AC3C4 & 0x20`) never opens. This is NOT a fifth unreached
machine (walker B itself runs every tick and its sum leg — the
D_800ABFB4 accumulate — is live; the lane's count stays FOUR): it
is a dead EMIT LEG inside a live walker, and the mirror slots
+0x4/+0x8 it would write are in practice fed by walker A alone
(pass 55's "which overlay wins" residue resolves: walker B's emit
contributes nothing statically; walker A's ranked values are the
only writer of those two fields).

## 3. Side censuses this pass banked

- **The mode dispatcher func_80042C90's per-dispatch call block is
  now fully mapped**: jal func_80044294 (the record FILL,
  0x80042CA0) -> jal func_80044514 (the debug snapshot,
  0x80042CB0) -> jal func_8004515C (the record mirror snapshot,
  0x80042CB8, pass 55) -> jal func_80042D4C (the & 1 gate tick,
  0x80042D00). Every mode dispatch re-fills the record family from
  the descriptors, snapshots sixteen state cells, snapshots the
  mirror and runs the & 1 gate.
- **func_80044514 = a 14-cell debug/state snapshot publisher**: it
  reads D_800ABFEC/ABCC0/ABE74/ABFA4/AC16C/AC384/ABF94/AC394/
  AC17C/AC5A4/AC06C/ABFC4/ABE24/AC08C and stores them to
  D_800AC044/AC3BC/AC3EC/ABD8C/ABF24/AC004/AC2A4/AC484/AC2F4/
  AC5BC/AC44C/ABF2C/AC38C/ABD9C respectively, plus `AC32C = 4`
  (the marker). **AC2F4's writer is FOUND**: the AC17C mirror that
  pass 55's OR combiner func_8004709C reads (`AC2F4 srl 16 -> jal
  func_8004712C`) is refreshed per mode dispatch — the combiner's
  read is live-fed. (Pass 57 carries the consumer decode.)
- **The launcher consume's tail disarms its record**: func_80023A84
  (the branch target on the ABF6C == 0 path, with the AC164--
  riding it) zeroes record+0x44 (type) and +0x46 (countdown) via
  s6 = D_801474FC — a full disarm of that record slot, then jal
  func_80029FC0(0x35) (a script note-on, pass 15's executor) and
  `sh 0x1E -> D_80071790 + s0` (30 into a per-state timer array).
  This refines pass 53's launcher consume: the record's identity
  fields, not just its bit, are cleared.
- **The publisher func_800441E4 confirmed NOT to touch AC3C4**: its
  ten ROM-default stores are AC064/AC2D4/AC2DC/AC49C/AC3CC/ABDFC/
  AC1D4/AC224/AC28C/AC4AC (re-verified instruction-level) — the
  AC3C4 neighborhood writer hypothesis is closed.

## 4. Verified vs inferred

Verified (instruction-level, repo-wide greps + per-function reads):
the zero-store census for AC3C4 (36 refs = 18 lui + 18 loads, no
sw/sh/sb in any target, no $gp-alias store at 0x1158($gp), no data
word); the 12-function/18-load reader census with the exact masks;
walker B's event-counter read/consume offsets (0x2C($a1) on the
+0x34 walk); the fill chain's complete store set (11 offsets, none
0x38-relative); the wipe's single +0x3C store; the drain's single
+0x0 store; walker A's +0x38 rank store; the ARM/handlers' store
sets (+0x46/+0x44/+0x0); the launcher consume tail's +0x44/+0x46
zeroes; the mode dispatcher's four-jal per-dispatch block
(0x80042CA0/CB0/CB8/D00); func_80044514's 14 read/store pairs +
AC32C = 4; the publisher's ten stores (no AC3C4).

Inferred (flagged): the interrupt-side producer possibility for
both cells (absence of a static writer does not prove absence of a
runtime writer — but no pointer-table or alias route exists
either, so the burden stays with a below-image writer);
the flag-word reading of AC3C4 (three consumer bands with three
mask shapes — the bit semantics are consistent, the intent label
is read through the consumer behavior); the fill's four low fields
(+0x24/+0x26/+0x28/+0x2A) as "descriptor-pair fills" (the ROM
table sources and the flag-invert/doubling shape are verified; the
gameplay meaning of the pairs is not); which record the launcher
consume disarms per iteration (s6's per-record advance on that
path is pass 58's question).

## 5. Next specific questions

1. func_80046568/46598/465CC/46600 (the four type-dispatch arms of
   func_800464E8) — the mirror state machine's four behaviors.
2. D_800ABC2C/ABC34's consumer (the OR composite's reader — pass
   55's residue; func_80044514's AC2F4 feed makes the combiner's
   neighborhood live, so the ABC2C hunt re-runs with the AC3xx
   store census as the template).
3. The launcher consume's full caller chain (who invokes
   func_800239F4's row per state) + the AC164 decrement's
   downstream meaning (pass 58's standing item, now with the
   disarm refinement).
4. The nine raw AC3C4 readers' nonzero paths (func_80046EA8/
   47038/476F4/477A8 — the results-band reactions if the cell were
   ever armed) — worth one decode pass if the flag word's intent
   ever matters for matching.
5. The fill chain's four low fields (+0x24/+0x26/+0x28/+0x2A) —
   what the descriptor pairs mean per record.
6. The EU twin (the standing sweep): AC3C4's EU address and reader
   set, the fill chain's EU twins, the dispatcher block's EU VAs.
