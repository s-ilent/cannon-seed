# G3 — The Slot Array (R1 pass 173)

Window: cron-202701022210 (job 540513's fire 86, 2027-01-02). Working surface:
fire 85's Next (1) — the D_80155218/1C/20 "position banks" behind the +0x2A
bit-split spawner (pass 172's fact G). All facts byte-verified against
`asm/g3org_jp/nonmatchings/func_80034BA8.s`, `func_80041FE8.s`,
`func_80023100.s` and the data splits; `scripts/pass173_slot_array.py`
re-derives all 28 facts (exit 0). Read-only research: no C/asm/yaml edits, no
match claim changed.

## Headline

**D_80155218/1C/20 are not three independent banks — they are the +0x68/+0x6C/
+0x70 member columns of ONE 4-element × 0x8C-byte slot array at D_801551B0
(E_i = 0x801551B0 + i·0x8C, extent ..0x801553E0). The spawner's s1 walk seeds
0x1A4 = 3·0x8C and steps −0x8C in the loop-back DELAY SLOT, so bit i of
obj+0x2A reads E_i+0x68/6C/70 (bits 3..0 → E_3..E_0) into child+0x4/8/0xC.
The same array serves a second bit-split walk (func_80038C64, the row+0x24
anchor), two +0x88 state machines (func_8003574C/3584C over jtbl_800216E8/
80021700), a nibble decoder (func_80035A38, weights 1000/84/10/1) that
accumulates E_i+0x34, the D_800B90B0 demo-side walks, a D_8017E048/D_801523C8
status fan-out, a 4-slot initializer, and a D_80097D14 ×3 param seeder whose
retail table spreads the four slots laterally at x = {−6, −2, +2, +6}.**

**The negative that anchors the next window: the position triple E_i+0x68/6C/
70 has NO writer anywhere in g3org_jp's labeled access space. The spawner's
reads are the only textual refs of D_80155218/1C/20 (exactly two each), no
numeric `lui 0x8015` exists module-wide, and the ×3 seeds land at +0x52/54/56,
not the triple. The triple's fill path is the pass's one OPEN item.**

## A. The frame (how the walkers pin the array)

- The spawner (pass 172's G, now with the loop mechanics): `func_80035310`
  loads s4 = lh obj+0x2A, s2 = 3, s1 = 0x1A4; `func_80035344` tests
  `srav s4 >> s2 & 1`, allocates via func_800323F4 per set bit, reads
  `lw D_80155218/1C/20 + s1` into child+0x4/8/0xC, reclasses the child
  (row 0x22 via func_800379CC, ori 0x31 → child+0, sh 0 → child+0x26);
  `func_800353C4` = the loop-back `bgez s2` with **`addiu s1, s1, -0x8C` in
  the delay slot** — the row cursor, not a scale constant. Bit i therefore
  reads 0x80155218 + i·0x8C.
- func_80035960 = the upward walk with the wrap reset: `s0 += 1; sltiu < 4`
  loops with `addiu s1, s1, 0x8C` in the delay slot; on wrap s0 = 0 and s1 =
  &D_801551B0. Five more walkers repeat the 0x8C × 4 shape (func_8003C6C8,
  func_8004149C, func_80041630, func_80041EB4, func_8004232C).
- Address arithmetic (byte-pinned in fact B): D_80155218/1C/20 =
  E_0+0x68/6C/70; the walk-2 anchor D_80155354 = E_3; D_80155398 = E_3+0x44;
  D_80155236 = E_0+0x86; D_801551F4 = E_0+0x44. The array's extent ends
  exactly at D_801553E0 (the next structure), and D_8015518C (the
  StSetStream-cleared word) sits just below the base — both are separate.

## B. The two driver families

- **Game side — obj+0x2A (halfword bit pattern):**
  - func_80035980 = the slot driver: per set bit, `sh s0 → D_800B8D90` (the
    slot-index global) then `jal func_8003574C(obj, E_i, s4)`; gated by
    lh D_800B91D0 == 1 (pass 171's phase gate). func_800359E4 = the
    obj+0xA8 > 0 skip arm, else `jal func_80035A38(E_i, lh s4+0x6)`.
  - **func_80035904 = THE ROW RESOLVER**: s0 = lh D_800B8D90; v0 = s0·5;
    v1 = v0·7 (so 35·s0); `sll v1, 2` → **140·s0 = 0x8C·s0**; s1 =
    D_801551B0 + 140·s0. D_800B8D90 is a row index into the E-array.
  - **func_8003574C** = the E_i+0x88 state machine over **jtbl_800216E8 =
    [0x80035820, 0x80035790, 0x800357EC, 0x80035790, 0x800357EC]**: state 0
    and the >4 escape (80035820) = the obj+0x2E countdown + obj+0xA8 = 0;
    states 1/3 (80035790) = `lhu obj+0xA8 − 0x4B → sh`, on ≤ 0 obj+0x88 += 1
    + obj+0xA8 += 0x64; states 2/4 (800357EC) = the double obj+0x2E countdown
    then obj+0xA8 = 0 + `jal func_80035A38(E_i, lh rec+0x6)`.
  - **func_80038C64/38CCC/38CF8 = THE SECOND BIT-SPLIT WALK** (the row+0x24
    anchor): gate lh D_800B91D0 == 1; s3 = lw obj+0x60, s4 = lw obj+0x64; jal
    func_80035310 FIRST, then per set bit of obj+0x2A (s0 = 3..0, s1 = &E_3,
    **−0x8C in the delay slot**): `jal func_8003584C(obj, E_i, rec)` + the
    direct `jal func_80035A38(E_i, lh rec+0xE4)`.
- **Demo side — D_800B90B0 (word bit pattern):**
  - func_80035AFC/35B08/35B34: s1 = &E_0; per set bit of
    `D_800B90B0 >> s0 & 1`: `jal func_80035A38(E_i, the lhu D_800970C4[...]
    value)`; **s1 += 0x8C in the delay slot**, s0 = 0..3.
  - func_800241B0/241D4 (func_80023100, the attract loop): the same bit walk
    (s2 = the bit index) with the pad arms (func_80043038/430AC), the
    D_800B94E0 gate, the D_8006EC2C lookup, `jal func_8002AC68(0xA)`.
  - func_80042018/42040/42064: per set bit, `lw E_i+0x34 → D_801523C8[i·8]+0`
    + `sh a0 → +4`; a1 += 0x8C in the delay slot; the 4-bit × 4-element
    nested loop.

## C. The +0x88 state machines' shared tail — the nibble decoder

**func_80035A38(a0 = the row, a1 = the packed value)** = the decode-and-
accumulate: n3 = a1[15:12] (sign-extended via `<< 16 >> 20`), n2 = a1[11:8],
n1 = a1[7:4], n0 = a1[3:0]; the weight chains **n3·125 « 3 = ·1000, n2·21 « 2
= ·84, n1·5 « 1 = ·10**, n0 raw; value = n3·1000 + n2·84 + n1·10 + n0; then
`lw 0x34(a0)` + value → `sw 0x34(a0)` — E_i+0x34 is the per-slot accumulator
word. The odd 84 weight (not 100) is what the byte stream says; both state
machines and both demo arms feed it from record fields (+0x6, +0xE4) and the
D_800970C4 table.

func_8003584C (the twin over **jtbl_80021700 = [0x800358E4, 0x80035890,
0x800358C8, 0x80035890, 0x800358C8]**): state 0 / >4 escape (800358E4) =
obj+0x88 += 1 + obj+0xA8 = 0; states 1/3 (80035890) = obj+0xA8 −= 0x4B, on
≤ 0 obj+0x88 += 1 + obj+0xA8 += 0x64 (the 100-tick rearm); states 2/4 =
obj+0x88 += 1; every path falls into the rec+0xE4 → func_80035A38 tail.

## D. The per-slot surface (the field map so far)

E_i fields byte-verified in use: **+0x0** (the slot id, written by the
initializer, broadcast by func_80040ED4), **+0x24/+0x28** (the func_80040AA0
gate pair), **+0x34** (the nibble-accumulator word — cleared by func_80041EB4,
copied to D_801523C8 by func_80042040, broadcast to D_800B94B0), **+0x38**
(written from D_80152448[i·8]+4 bit-gated by func_800421A4; latched +0x38 →
+0x3A by func_80040E50; broadcast to D_80178F42), **+0x3A** (the latch,
broadcast to D_80178ECC), **+0x3C** (the flags halfword — OR-accumulated by
func_8004149C, cleared by func_80041630, fed to D_8017E048[i·0x10]+0 by
func_80042610), **+0x44** (the counter — E_3's is the func_80040900 state
selector and the func_800403B4-arm increment target), **+0x46** (the
func_80040B90 countdown), **+0x50/+0x5C/+0x5E/+0x60** (initializer clears;
+0x5C also = the anchor for the whole clear family and the sh-1 target on
the 3/4 path), **+0x52/54/56** (the D_80097D14 ×3 halfword seeds), **+0x58/
+0x5A** (the fourth param raw and its abs+0x2000 flag form), **+0x68/6C/70**
(the position triple — spawner-read only), **+0x86** (fed to
D_8017E048[i·0x10]+0xE), **+0x88** (the tick state seeded by
func_800268C4(0x11, slot) — the initializer stores the result and its 3/4
sub-range gates `sh 1 → E_i+0x5C`).

## E. The initializer and the param seeder

- **func_8004226C/422C0/4232C = THE SLOT INITIALIZER** (the 4-slot loop, s1 =
  E_i+0x5C): `sh s5 (the slot) → E_i+0x0`; `sw fp (0) → E_i+0x34`; the hw
  clears at +0x38/3A/44/46/50/5C/5E/60 (the s1-anchor family −0x24/−0x22/
  −0x18/−0x16/−0xC/0/+2/+4); `sh func_800268C4(0x11, slot) → E_i+0x88`
  (s1+0x2C); the 3/4 pass (`(v−3) & 0xFFFF < 2`) writes `sh s7 (1) → E_i+0x5C`
  and E_i+0x0 = s5; the D_8017E050 side row (`sw fp → −0x4(s3)`, `sh s7 →
  0x0(s3)`, s3 += 0x10); the loop `s1/s4 += 0x8C` × 4.
- **func_80042380 = THE D_80097D14 PARAM SEEDER** (a1 = slot·16): lw +0/+4/+8
  each ×3 → `sh E_i+0x52/54/56`; lhu +0xC → `sh E_i+0x5A` and, when negative,
  abs(v)+0x2000 → `sh E_i+0x58` (the +0x2000 negative flag).
- **D_80097D14 = THE 4-SLOT FORMATION PARAM TABLE** (16 bytes/slot), retail:
  x = {−6, −2, +2, +6} (the even lateral spread), y = −20 on all four rows,
  z = +30 on all four rows, h = {0xFBBC, 0xFEF9, 0x032A, 0x0666}. The ×3
  seeds land as {−18, −6, +6, +18} / −60 / +90.

## F. The E_3 event driver and the broadcast

- **func_80040900 = THE E_3 EVENT DRIVER**: s0 = D_801551B0+0x1A4 (= E_3),
  s2 = +0x1E8 (= E_3+0x44), s1 = 3 (the slot id); the state = lh E_3+0x44:
  0 → func_80040AA0 (sh 0 → D_800B8EA0[slot·2]; the D_800B9410 == 2 gate;
  the lhu E_3+0x24/0x28 gate), 1 → func_80040B90 (E_3+0x46 countdown, < 0 →
  D_800B8EA0[slot] = 1), 2 → func_80040C0C, else func_800409B0 =
  printf(D_80021D10). Exactly 5 call sites (func_8003DAA4 ×4 + func_800407F0).
- **func_80040ED4 = THE MATCHED-ELEMENT BROADCAST**: lhu E_i+0x3A →
  D_80178ECC; lhu E_i+0x0 → D_80178F40; lhu E_i+0x38 → D_80178F42 with
  sh 0 → D_80178EF0; lhu E_i+0x34 → D_800B94B0.
- The OR/clear pairs: func_8004148C/4149C (the OR of E_i+0x3C over the four
  elements), func_80041630 (the +0x3C clear), func_80041EB4 (the +0x34 clear
  + the global reset: D_800B8D30 = 0, D_800B8D80 = 0x3C, D_800B94D0 = 0,
  D_800B9110 = 0).

## G. The open item

The position triple's fill path: nothing in g3org_jp writes E_i+0x68/6C/70
through a label or a numeric immediate. The candidates for the next window:
the D_80152448 feed chain (whose own writers are the next layer up), a
pointer-chase writer through one of the 28 D_801551B0 refs whose full bodies
were not needed for the facts above, or the EU twin's structure at a
different address (D_80155A68/6C/70, 18 refs each) as the compiler-decision
comparison. The spawner's semantics do not change: whatever the triple
holds at spawn time is what the fresh class-0x31 children get as positions.
