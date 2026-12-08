# R1 pass 35 — the card template is two-image: the launcher's composer,
# getter, mapper and executor twins, and the enumeration loop dead in both

Date: 2026-12-09 (window cron-20261208-2210, job 540513's twenty-second
fire). Scope: mainmenu_eu static decode, docs only; zero source, YAML,
asm or oracle change; zero renames; zero curated banks.

## The question this pass closes

Pass 34's open (b): **the launcher mapper twin's exact selector
space.**

**Verdict: mainmenu_eu runs the complete card template as
instruction-level twins of the g3_jp lane, over the launcher's OWN
state cell and banks. The mapper func_8003D604 is the func_8002D0B0
twin (identical branch shape: no-container 0x00/0x10, container 2..5
-> 0..3, bank-B 0x10..0x13, the same machine-dead stale-s0 guard);
its getter func_8003A1A4 returns gp+0x564 (the launcher's own pool
cell — g3_jp uses gp+0x94); the cell is composed by the launcher's
binding-layer twin inside func_800396E4.s: func_80039E34 inits the
cell to zero and sets bit 0x1 when bank A's trigger byte D_8013BDE0
== 0 AND tag byte D_8013BDE1 == 0x80 (the same container condition
as g3_jp's func_80026D6C, the −0x80/bne test shape), func_80039E60
sets bit 0x2 from bank B's pair D_8013BE08/D_8013BE09; and the
enumeration loop func_8003CEDC is machine-total unreferenced in
mainmenu_eu exactly like its g3_jp twin func_8002C960 — the dead
chunk is two-image.**

## Part 1 — the mapper twin (func_8003D604)

func_8003D604 (0x8003D604..0x8003D640) + the tail chunks
func_8003D640/func_8003D65C/func_8003D678/func_8003D69C: the
instruction-identical twin of func_8002D0B0's part-1 map —
jal func_8003A1A4 (the getter), mask == 0 -> `sltiu s1 < 2` ->
`(s1 << 4) & 0xF0` (0x00/0x10) else −1; bit 0 set -> s1−2 < 4 ->
0..3 else the s1 == 1 escape (mask & 2 ? −1 : 0x10); bit 0 clear ->
mask == 2 -> `(s1−2) | 0x10` (0x10..0x13) else −(s1 != 0). Every
branch, mask and constant matches pass 34's part 1 one for one.

## Part 2 — the launcher's own cell and banks

- func_8003A1A4 (0x8003A1A4..0x8003A1B0): `lw v0, 0x564($gp)` —
  the launcher's pool cell, gp-relative like g3_jp's but a
  different offset (0x564 vs 0x94).
- The composer spans func_80039E34/func_80039E60 in
  func_80039E34.s's row region (func_800396E4.s): sw zero ->
  0x80039E3C; bank A = lb D_8013BDE0 (trigger) / lb D_8013BE1
  (tag) — the container test is `trigger == 0 && tag == 0x80`
  (0x80039E40 bnez on trigger, 0x80039E50 bne v1, −0x80 on the
  tag) -> sw 1 (0x80039E5C); bank B = D_8013BE08/D_8013BE09 with
  the identical test -> `ori 0x2` into the cell (0x80039E88..94).
  The follow-up chunk func_80039EA4 zero-fills a 4-word band
  (D_8013BE3C descending) and re-reads the mask for the bind walk.
- The launcher's banks live in ITS data (D_8013BDE0/D_8013BE08)
  — the two-image structure g3_jp carries at
  D_800CFE94/D_800CFEBC (pass 31's banks), byte layout +0 trigger
  / +1 tag, the same 0x80 container tag.

## Part 3 — the executor twin and the dead loop

- The executor func_8003D6B4 (pass 34's part 2) takes the mapped
  chan from func_8003D604 at all eight call sites (`addu a0, v0`
  after the mapper jal) — the same map/probe/execute chain.
- The enumeration loop func_8003CEDC (0x8003CEDC: the
  mapper-jal / −1-skip / executor-probe / `s1 |= 1 << s0` body,
  the func_8003CEDC shape) holds ZERO textual references in
  mainmenu_eu — machine-total unreferenced, matching g3_jp's
  func_8002C960..C9BC (pass 34's raw-word-swept dead loop). The
  card lane's statically-dead chunk is TWO-IMAGE.

## Claims

| Claim | Level | Backing |
|---|---|---|
| func_8003D604 = the instruction-identical mapper twin | verified | chunk-by-chunk match vs func_8002D0B0 |
| the launcher getter returns gp+0x564 | verified | the lw at 0x8003A1A4 |
| the composer sets bits 0x1/0x2 on the trigger==0 && tag==0x80 container condition | verified | func_80039E34/E60 (0x80039E40/E50, 0x80039E6C/E80) |
| the launcher's banks are its own data D_8013BDE0/D_8013BE08 pairs | verified | the lb sites |
| the enumeration loop is dead two-image | verified | the textual sweep of func_8003CEDC (zero refs) + pass 34's func_8002C960 sweep |
| the executor consumes the mapped chan at all eight sites | verified | the `addu a0, v0` pattern |

## What this closes and what it opens

Closed: pass 34's open (b) — the launcher's mapper twin has the
IDENTICAL selector space (0x00/0x10, 0..3, 0x10..0x13, −1), fed by
its own getter over its own composed cell.

Opens: (a) the full card-driver entry map in g3_jp — the enclosing
functions of the seven remaining func_8002D0B0 call sites and their
callers (pass 34's open (d), now the card lane's one remaining
static question); (b) the launcher's bind walk after func_80039EA4
(func_80039F38's mask-nonzero path — the launcher's own four-slot
bind); (c) pass 33's open — who calls the func_80027B04.s setter
family; (d) the audio output path (pass 30's open (c)); (e) the
gameinfo runtime semantics (the PCSX-Redux trace item).
