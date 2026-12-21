# R1 pass 126 — the pad lane's cross-module dead-census: D_800AB30C is
# write-free in ALL EIGHT modules (exactly one reference each — the
# twist-gate lh in the func_800289D8 twin), the mouse-test accessor
# func_800298E4 is dead in all eight, the type-mask held-test
# func_80029914 is LIVE in the two mainmenu modules and dead in the
# other six, and the scaled-arm/clamp fragment flow is branch-identical
# in all eight

Closes pass 123's remaining open (4) (the cross-module dead-census for
func_800298E4/29914/28B24 and the AB30C zero-check in the other seven).
All addresses RUNTIME. Docs only, zero tree change. Byte evidence: all
eight retail payloads; twin finding by the WILDCARD window match (lui /
its addiu-or-ori follower / branch immediates masked — the plain
byte-window match fails because these small functions embed
module-dependent absolutes like the 0x800CFEE4 slot-pointer band;
`scripts/pass126_dead_census.py`, banked).

Sanity at open: baselines 8/8 MATCH.

## 1. The AB30C cells are NOT all at gp+0xA0 — the true per-module map

The pass-123 derivation AB30C = gp+0xA0 holds ONLY for the four game
modules. The func_800289D8 head-twin (prologue window
0x800289D8..0x80028A10, found in all eight) reads its AB30C gate at
twin+0x78 through a lui/addiu pair; resolving that pair per module
gives the TRUE cells:

| module | 289D8-twin | read site (twin+0x78) | AB30C cell | gp offset |
|---|---|---|---|---|
| g3_jp | 0x800289D8 | 0x80028A50 | 0x800AB30C | +0xA0 |
| g3_eu | 0x800289D4 | 0x80028A4C | 0x800ABB50 | +0xA0 |
| g3org_jp | 0x80029680 | 0x800296F8 | 0x800B8054 | +0xA0 |
| g3org_eu | 0x80029634 | 0x800296AC | 0x800B885C | +0xA0 |
| mainmenu_jp | 0x8003BAE8 | 0x8003BB60 | 0x800C9068 | +0x574 |
| mainmenu_eu | 0x8003BAA0 | 0x8003BB18 | 0x800C98A0 | +0x570 |
| sces_00269 | 0x80027BD4 | 0x80027C4C | 0x80066028 | +0x64 |
| slps_00270 | 0x80027B8C | 0x80027C04 | 0x8006638C | +0x60 |

The shortcut would have mislabeled the boot/mainmenu cells: slps's SIX
gp+0xA0 lw reads (0x80029AC0..0x8002A310) belong to a DIFFERENT
structure of the boot pad band (0x80029Axx-2Axxx), not to AB30C-slps.

## 2. The write-free verdict, now module-uniform

Full-channel census (lui-pair both hi forms + gp-rel at each cell's
TRUE offset + word-literal) over all eight TRUE cells: **exactly ONE
reference each — the twist-gate lh read inside the func_800289D8 twin
— and ZERO writers in ALL EIGHT modules.** The pass-123 permanent-zero
verdict extends to the whole campaign: no revision ever stores to the
AB30C gate; its value is whatever the below-image scratch holds.

ERRATUM (pass 123): "two-mention census (both reads)" OVERCOUNTS — the
loose-channel re-scan (lui 0x800A/0x800B + follower within 8 + mem-op
within 4, plus every gp-offset form) finds EXACTLY ONE g3_jp reference
(lui 0x800B + addiu + lh, lui site 0x80028A50, mem site 0x80028A5C);
the second "mention" was the census's site/mem double-count.

## 3. The three accessors' cross-module twins

Per-module twin heads (wildcard window match; g3_jp row extents
func_800298E4 = 0x30 B, func_80029914 = 0x40 B, 28B window =
func_80028B08+func_80028B24 = 0x30 B):

| module | 298E4 twin | 29914 twin | 28B twin |
|---|---|---|---|
| g3_jp | 0x800298E4 | 0x80029914 | 0x80028B08 |
| g3_eu | 0x800298E0 | 0x80029910 | 0x80028B04 |
| g3org_jp | 0x8002A58C | 0x8002A5BC | 0x800297B0 |
| g3org_eu | 0x8002A540 | 0x8002A570 | 0x80029764 |
| mainmenu_jp | 0x8003C9F4 | 0x8003CA24 | 0x8003BC18 |
| mainmenu_eu | 0x8003C9AC | 0x8003C9DC | 0x8003BBD0 |
| sces_00269 | 0x80028AE0 | 0x80028B10 | 0x80027D04 |
| slps_00270 | 0x80028A98 | 0x80028AC8 | 0x80027CBC |

- **func_800298E4 (the mouse-test, id == 0x12): ZERO refs of any
  channel in ALL EIGHT modules** — the accessor is dead campaign-wide,
  not a g3_jp quirk.
- **func_80029914 (the type-mask held-test): dead in the four game
  modules and the two boot modules (zero refs), but LIVE in the two
  mainmenu modules** — ONE jal each (mainmenu_jp 0x80028DF0 ->
  0x8003CA24, mainmenu_eu 0x80028D90 -> 0x8003C9DC, the −0x60 twins).
  The mainmenu_jp call context: a four-slot loop (`addiu a0, a0, 1 /
  slti / bne` back-edge, the `a0 == 4` skip) that calls the held-test
  per slot and stores the result to gp+0x5C (0x800C8B50) — the
  mainmenu's own per-slot armed-type probe that the game modules
  dropped. The caller sits inside mainmenu_jp's uncarved pad-band row
  (`data/data_80029D38.data.s`), so the enclosing-function boundary is
  the row question, not a new carve need.
- **the 28B fragment flow (scaled arm + clamp tail): branch-identical
  in ALL EIGHT** — three branch-into refs each (two scaled-arm entries
  at twin−0x14/−0x0C from the enclosing func_800289D8 twin, one bnez at
  twin+0x0C reaching the clamp tail at twin+0x1C). The pass-123
  branch-reached reading of func_80028B24 holds module-uniformly; the
  clamp is never jal'd anywhere.

## 4. Verified vs inferred; remaining opens

VERIFIED: the per-module TRUE AB30C cells (the 289D8-head-twin read at
+0x78, resolved per module); the 1-read/0-writer census over all eight;
the 298E4 all-eight dead verdict; the 29914 six-dead/two-live map with
the mainmenu call sites; the 28B three-branch pattern in all eight.

INFERRED (labeled): the mainmenu live-call's per-slot loop reading (the
loop shape is decoded, the surrounding function's extent is not — the
row is uncarved); "dead in the game modules" meaning the walk arms
inline their type tests (pass 123's per-type applies) rather than
calling the accessor — consistent but not traced instruction-by-
instruction here.

REMAINING OPENS:
(a) the mainmenu per-slot probe's enclosing function and its gp+0x5C
result cells' consumers (mainmenu_jp 0x800C8B50 / mainmenu_eu twin);
(b) whether the boot modules' six gp+0xA0 lw reads (slps
0x80029AC0..0x8002A310) belong to the rewind struct or another band
(their owner function census);
(c) the game modules' inline replacement for the held-test (pass 123's
walk-arms per-type body detail — the 271E0/27200/... fragments).
