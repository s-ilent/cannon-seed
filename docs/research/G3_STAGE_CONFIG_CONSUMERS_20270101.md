# G3 the stage-config consumer census (pass 165, 2027-01-01)

Window cron-agent-loop-202701011410 (job 540513 fire 82, first item).
Pass-164 follow-up: the D_80097C8A..C90 config words' consumers (fire 81's
Next (3)) — the four scatter globals D_800B9108/B9158/B91C0/B93E0, their
reader functions, the tables they index, and the C88 writer ladder.

HEADLINE: **all four scatter globals are now accounted for. D_800B9108 =
THE ROW SELECTOR of the two-row D_80097EF0 stage-set pointer table (12
words per row), read by exactly one function — func_80041F5C, the per-slot
config loader with 23 call sites in the 8003DA50..8003F8F8 event-handler
band. D_800B93E0 = THE INVERTED GATE on the func_8003D974 script-launch
lane (nonzero = suppress the D_80021BE8 event script). D_800B9158 and
D_800B91C0 have ZERO readers anywhere — store-only globals, the defensive
class. AND THE C8A CONFIG WORD CARRIES A REGIONAL DIFF: JP D_80097C8A = 0
vs EU D_80098466 = 1 — the JP build defaults to row 0 of the stage-set
table, the EU build to row 1; neither tree ever rewrites it at runtime.
The pass-164 "never mutated" conclusion is REFINED: the runtime global
D_800B8D28 stays reset-only, but its CONFIG SOURCE D_80097C88 is
option-driven — func_800231E4 stores {1, 3, 5, 4} into it from the
query(2) result (gated by query(0xF)), so the pass-163 timer-table column
is not a fixed constant across configs. The EU data segment shifts are
NON-UNIFORM: +0x7DC (the 0x80097Cxx block), +0x808 (the 0x800B88xx-F0
block), +0x814 (the D_800B8D28+ globals), and the boot-band text is nearly
VA-aligned (+0x18 at the C88-writer stub) — the uniform −0x3E0 text shift
is a game-band (0x80034xxx+) property only.**

## 1. The config blocks and the C8A regional diff

| word | JP (D_80097Cxx) | EU (D_800984xx) | scatter target JP -> EU |
|------|------|------|------|
| +0 (C84 / 98460) | 0x0003 | 0x0003 | D_800B93D0 -> D_800B9BE4 |
| +2 (C86 / 98462) | 0x0001 | 0x0001 | D_800B9300 -> D_800B9B14 |
| +4 (C88 / 98464) | 0x0001 | 0x0001 | D_800B8D28 -> D_800B953C |
| +6 (C8A / 98466) | **0x0000** | **0x0001** | D_800B9108 -> D_800B991C |
| +8 (C8C / 98468) | 0x0001 | 0x0001 | D_800B9158 -> D_800B996C |
| +A (C8E / 9846A) | 0x0000 | 0x0000 | D_800B91C0 -> D_800B99D4 |
| +C (C90 / 9846C) | 0x0000 | 0x0000 | D_800B93E0 -> D_800B9BF4 |

- The **C8A word is the only regional difference** in the block: JP 0, EU 1.
  Every other word matches byte for byte (and the trailing C92/9846E = 0).
- None of C8A/C8C/C8E/C90 has any writer in either tree (the init's lhu is
  their only code reference). The scatter copies are the runtime values.

## 2. The scatter re-verified (func_80041680 / func_800412A0)

- JP func_80041680 (0x94 bytes): seven `lhu` from D_80097C84..C90 into
  v1/a0/a1/a2/a3/t0/t1, then seven `sh` into D_800B93D0/B9300/B8D28/
  B9108/B9158/B91C0/B93E0 — register-threaded, byte-verified as seven
  pairs. Plus: `sh zero -> D_800B9208` and `D_800B9210`, and
  `ori v0, 0xF; sh -> D_800B8F98`.
- EU twin func_800412A0 (in the func_800347C8.s carve, at JP − 0x3E0):
  the same shape over D_80098460..6C -> D_800B9BE4/B9B14/B953C/B991C/
  B996C/B99D4/B9BF4, zeros to D_800B9A1C/B9A24 (both +0x814 twins), and
  D_800B97AC = 0xF. All seven pairs byte-verified.

## 3. The reference census (both trees, instruction-level)

| global | JP readers | JP writers | EU twin | EU readers | EU writers |
|--------|-----------|------------|---------|------------|------------|
| D_800B9108 | **1** (lh @80041F5C) | 1 (the scatter) | D_800B991C | 1 (lh @80041B7C) | 1 |
| D_800B9158 | **0** | 1 | D_800B996C | 0 | 1 |
| D_800B91C0 | **0** | 1 | D_800B99D4 | 0 | 1 |
| D_800B93E0 | **1** (lh @8003D994) | 1 | D_800B9BF4 | 1 (lh @8003D5B4) | 1 |

- **D_800B9158 and D_800B91C0 are store-only** — written once per stage
  reset, never read. The same defensive class as pass 70's publish-only
  pair. Their C8C/C8E config sources are still copied faithfully; the
  consumers simply do not exist in this build.
- The one-reader pair: the loader func_80041F5C (JP 80041F5C; EU 80041B7C,
  the −0x3E0 twin, same first-instruction shape) and the gate
  func_8003D974 (JP; EU twin in the parallel carve at the same line).

## 4. func_80041F5C — the per-slot config loader

- `v1 = lh D_800B9108` (the row, signed), `a1 = lh D_800B8DC8` (the slot
  column, signed), `a0 = lhu D_800B90A0` (a copied counter).
- The row-table address math, byte-verified: `v0 = v1*2 + v1` (`sll` +
  `addu` = ×3), `v0 <<= 4` (×0x30), `+ D_80097EF0`, `+ a1*4`, `lw` →
  **`D_800B8D48 = D_80097EF0[row*0x30 + col*4]`**.
- **`D_800B92E8 = D_80097CE4[col]`** (the pointer table, § 5).
- `sh zero -> D_800B92B8` (the walk counter reset), `sh a0 -> D_800B8DE0`.
- The tail `beqz a1` / `slti a1, 9` / `beqz` pair sits **AFTER the loads**:
  the 9-bound gates the walkers that consume the loaded pointers, not the
  loads themselves. The column domain is 0..11 (12 words per row), and
  func_8003F88C explicitly drives col 11 (`sh 0xB -> D_800B8DC8` before
  its func_8003F8E0 -> func_80041F5C call).

## 5. The two tables

**D_80097EF0 — exactly 2 rows of 12 words** (extent 80097EF0..80097F4F;
the next dlabel D_80097F50 starts at +0x60):

| slot | row 0 | row 1 |
|------|-------|-------|
| 0–3 | D_800B892C ×4 | D_800B8938 ×4 |
| 4 | D_80097D54 | D_80097D54 (shared) |
| 5 | D_80097D9C | D_80097D9C (shared) |
| 6 | D_800B8930 | D_800B8930 (shared) |
| 7 | D_800B892C | D_800B8938 |
| 8 | D_80097DE4 | D_80097E8C |
| 9 | D_800B8934 | D_800B893C |
| 10 | D_80097E1C | D_80097EC4 |
| 11 | D_80097E30 | D_80097ED8 |

- Slots 4/5/6 are row-invariant; the rest swap between two parallel
  descriptor families (the B892C family vs the B8938 family, and the
  97DEx/E1C/E30 vs 97E8C/EC4/ED8 descriptor sets). With JP C8A = 0 the
  retail JP build always walks row 0; the EU build (C8A-twin = 1) walks
  row 1. The EU table twin D_800986CC carries the same shape with the
  +0x808/+0x7DC-shifted pointers (B9134 family, 98530/98578/985C0/985F8/
  9860C vs B9140 family, 98668/986A0/986B4).
- **D_80097CE4** = 12 word pointers: [D_80097CA4, D_800B88F0, D_800B88F8,
  D_800B8900, D_800B8908, D_800B890C, D_800B8914, D_800B891C, D_800B8924,
  D_80097CB4, D_80097CC4, D_80097CD4]. CAUTION: the EU data file also
  has a pointer table at 800984C0 whose entries include `.word D_800B9108`
  — that is the EU twin of the D_80097CE4 row (EU 800B9108 = JP
  D_800B8900's twin, +0x808), NOT a pointer to the row-selector global.

## 6. func_8003D974 — the inverted gate

- `jal func_8002FE9C`; nonzero returns exit. `D_800B8CB0 += 2` (a tick
  counter), then **`v1 = lh D_800B93E0`; nonzero jumps past the payload** —
  the C90 config value 0 means the lane is OPEN by default in both builds.
- Payload conditions: `D_800B8DC8 < 9` (sltiu) AND `D_800B91E8 <= 0`
  (bgtz), then `jal func_8003F88C`.
- **func_8003F88C** = launch the D_80021BE8 script through the
  func_80023754 script-runner, then reset D_800B91E8 = −1, set
  D_800B8DC8 = 0xB and D_800B8EF8 = 2, and call func_8003F8E0 (which
  re-enters the loader func_80041F5C with col 11).

## 7. The call-site census and the slot selector

- Exactly **23 `jal func_80041F5C` sites**, all inside the event-handler
  band 8003DA50..8003F8F8 (the func_80034BA8.s carve): 8003DA68, 8003DD34,
  8003DDF4, 8003DE94, 8003DF48, 8003E184, 8003E2C0, 8003E374, 8003E5A4,
  8003E6E4, 8003E7D0, 8003EA40, 8003EAF4, 8003EB8C, 8003EC40, 8003ECE0,
  8003ED94, 8003EF4C, 8003F064, 8003F0D4, 8003F1A4, 8003F624, 8003F8F8.
- The gate has exactly ONE caller: the 8-byte stub **func_8003FF0C**
  (jal func_8003D974 + `ori s0, 1`), reached from func_8003FEBC's band.
- **D_800B8DC8 = the current stage-slot index** (initial data 0): each
  handler either writes a constant (e.g. `ori 2` then `sh`) or advances it
  (lhu, +1, sh — verified adjacent to its loader call @8003DD34) before
  calling the loader; func_8003F88C sets 0xB. So the loader's 12 columns =
  the per-stage slot set, cols 0..8 the normal progression, col 0xB the
  script-launch slot.

## 8. The C88 writer ladder — the pass-164 refinement

- **func_800231E4** (an 8-byte stub @800231E4): `sh v0 -> D_80097C88`.
- The mapping chain in func_80023100's band: `s0 = query(2)` (func_800265EC,
  the options accessor), gated by `query(0xF) != 0` for the {2,3,4} arms:
  s0 = 1 → store 1; s0 = 2 → 3 (via func_800231D8); s0 = 3 → 5 (via
  func_800231E0); s0 = 4 → 4; s0 = 0 or ≥ 5 → **no store** (the ladder
  jumps to func_800231EC, which continues with the D_800B8EB8 = query(0xA)
  scatter).
- CONSEQUENCE: the pass-163 timer-table column (D_800B8D28, reloaded from
  C88 at each stage reset) = **1 in the default config, 3/5/4 under the
  matching option states**. Pass 164's "initialized to 1 and never
  mutated" holds for the runtime global D_800B8D28 but not for the config
  source. The EU writer twin func_800231FC (@80023200, `sh -> D_80098464`)
  confirms the same ladder exists in the EU build.
- Layout note: the EU boot-band carve is func_80022E2C.s and the stub sits
  at EU = JP + 0x18 — the boot band is nearly VA-aligned, unlike the
  game band's uniform −0x3E0.

## 9. The downstream walkers (the loaded pointers' consumers)

- **func_800423FC** (in the func_80041FE8.s carve): gated by
  `D_800B92F8 & 0x20`; `s0 = lw D_800B8D48`; walks the pointed stream —
  `t0 = lhu 0(s0)`, s16, **0xFFFF = the terminator**, else `s0 += 2` and
  continues.
- **func_8004008C** (in the func_80034BA8.s carve): the same `& 0x20`
  gate over `D_800B92E8`, with the extra **D_800B92B8 count bound**
  (`slt a0 < B92B8` exits) and the cursor write-back (`sw`).
- So both loader outputs are descriptor-stream pointers consumed by the
  D_800B92F8 bit-0x20 tick lane — the same flag family func_8003D974's
  sibling sites test. The full stream semantics are the next window's
  surface.

## 10. The EU/JP shift map (evidence for future twin hunts)

| domain | JP range | shift (EU − JP) | verified anchors |
|--------|----------|-----------------|------------------|
| text (game band) | 0x80034BA8 + | **−0x3E0** | func_800412A0 = 80041680 − 0x3E0; func_80041B7C = 80041F5C − 0x3E0; jtbl −4 (pass 163) |
| text (boot band) | 0x80023xxx | **≈ aligned (+0x18 drift at 800231FC)** | the C88-writer stub |
| data (0x80097Cxx block) | 0x80097C84.. | **+0x7DC** | C84 → 98460; CE4 → 984C0; EF0 → 986CC |
| data (0x800B88xx-F0 block) | 0x800B88F0.. | **+0x808** | B88F0 → B90F8; B892C → B9134 |
| data (D_800B8D28+) | 0x800B8D28.. | **+0x814** | B8D28 → B953C; B9108 → B991C; B9208 → B9A1C |

- Twin hunts must anchor per symbol; a single global shift assumption
  mis-maps across the boundaries (the pass-163 +0x814 and this pass's
  +0x7DC/+0x808 domains overlap in VA range but not in offset).

## 11. What this closes and what stays open

- CLOSED: fire 81's Next (3) — the C8A..C90 consumers. All four scatter
  globals decoded (row selector / store-only pair / inverted gate); the
  two tables dumped; the C88 ladder banked; the C8A regional diff banked.
- OPEN: (1) the descriptor-stream semantics (the D_80097DEx/E1C/E30 and
  97E8C/EC4/ED8 pointed blocks — what the walkers read); (2) the
  D_800B89xx-family identities (the B892C/B8938/B8930 descriptor globals);
  (3) the B9158/B91C0 store-only pair — confirm the EU/JP symmetric
  dead-store reading stands (a curation-lane naming call, owner-gated);
  (4) func_800265EC's query table (ids 0x2/0xA/0xF/0x11 seen); (5) the
  event-handler band's per-handler script tables (D_800218FC/D_80021BE8
  and friends); (6) the D_800B8D70/E90 band (pass 160 Next (3), open);
  (7) func_80031E78 + func_80031F5C + the 0x80092224/0x800939F4 lists
  (pass 160 Next (2), open).
