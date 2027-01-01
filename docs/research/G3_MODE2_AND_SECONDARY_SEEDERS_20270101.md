# G3 the mode-2 + secondary seeders (pass 168, 2027-01-01)

Window cron-agent-loop-202701012210 (job 540513 fire 83, second item).
Pass-166/167 follow-up: func_80032134 (the mode-2 arm of the primary
spawn dispatch) + func_8003229C (the secondary-lane seeder) + the
secondary descriptor shape and lane censuses (fire 82's Next (2)).

HEADLINE: **func_80032134 = THE MODE-2 SEEDER: the same angle+velocity
pair shape as mode 1, but +0x24 = 0x4800 — bit 0x4000 = THE PASS-162
TRANSFORM FLAG — and the three seeded angles run through jal
func_8003360C (THE PASS-159 THREE-ANGLE TRANSFORM) with the transformed
values written back to +0x6/A/E. func_8003229C = THE SECONDARY SEEDER
with its own conventions: the class comes from desc+0x2 (the h0 == 0
marker), the master record = D_80096E40[h2] → the object's class0;
+0x28 = −1 (the primary seeds +1), +0x32 = 1 (the primary seeds 0),
+0x68 = 0; the raw WORD positions from desc w4/8/C; the desc angles
h0x10/12/14 copied AND packed-sincos'd into +0x18/1C/20; and desc w0x18
tripled into +0x5C/+0x54/+0x58. The secondary lanes: D_80076810 = 32
entries (classes {0x40 ×18, 0x43, 0x50, 0x51}), D_80076C7C = 31 entries
(classes {0x4B ×30, 0x84}) — desc 0x40 resolves through D_80096E40 to
record 0x80094C6C → obj class 0x71 (the pass-164 live class).**

## 1. func_80032134 — the mode-2 seeder

- `sh 1 → +0x26` (the halfword-mode flag, same as mode 1);
  **`sh 0x4800 → +0x24`** — bit 0x4000 (the pass-162 transform flag)
  PLUS 0x800 (the mode-0/1 flag). The pass-162 "+0x24 bit-0x4000
  func_8003360C transform" reading CONFIRMED at the seed source.
- desc h4/8/0xC → `+0x4A/+0x6`, `+0x4E/+0xA`, `+0x52/+0xE` (the
  angular velocity + angle pairs, the mode-1 shape).
- The sp+0x10/0x14/0x18 triple (the three current angles) → **`jal
  func_8003360C(sp+0x10, sp+0x14, sp+0x18)`** — the pass-159 type-3/7
  three-angle transform (the same routine pass 163's facing-jitter band
  uses); the lhu results → `+0x6/+0xA/+0xE` (the transformed initial
  angles).

## 2. func_8003229C — the secondary seeder

- **The class = `lh 0x2(s1)`** — desc+0x2, not desc+0 (the h0 == 0
  marker convention func_80032248 tests). Master record =
  `D_80096E40[h2]` → `+0x60`.
- The seed deltas vs the primary func_80031F5C: **`+0x28 = −1`** (the
  primary seeds +1), **`+0x32 = 1`** (the primary seeds 0), **`+0x68 =
  0`** (new field), `+0x26 = 0`, `+0x24 = 0`, `+0x2A = 0`;
  `+0x0 = lhu 0(record)` (the object class), `+0x2C = lhu 0xA(record)`,
  `+0x2E = lhu 0x14(record + stage*2)` (the per-stage field-A, the
  pass-166 shape).
- The copies: desc **w4/8/C → obj +0x4/8/0xC** (the raw WORD positions,
  no format flag); desc **h0x10/12/14 → obj +0x10/12/14 AND through
  func_80031594 (the packed sincos) → +0x18/1C/20** (the angles AND
  their sincos); desc **w0x18 → obj +0x5C AND +0x54 AND +0x58** (the
  triple-shared word — one source, three sinks).

## 3. The secondary descriptors and lanes

- The descriptor shape (D_80076490, 0x20 bytes): {h0 = 0 (the marker),
  h2 = 0x40 (the master-record index), w4 = 0xB61, w8 = 0x87F, wC =
  0x2E65 (the positions), h0x10/12/14 = 0 (the angles), w0x18 =
  D_800B80E8 (the shared word, a BSS pointer)}.
- **D_80076810 = the demo rec0's secondary lane: 32 entries** {h time
  (head 0x25E), w desc}, all descs in the D_800764xx-5xx band; the desc
  h2 class census = **{0x40 ×18, 0x43 ×1, 0x50 ×1, 0x51 ×12}**; the
  0xFFFF sentinel closes the array.
- **D_80076C7C = the demo rec1's secondary lane: 31 entries** (head time
  0x596); the class census = **{0x4B ×30, 0x84 ×1}**; the 0xFFFF
  sentinel.
- The resolutions: **D_80096E40[0x40] → record 0x80094C6C → obj class
  0x71** (the pass-164 live class — the slot-0x71 tick band); 0x50/0x51/
  0x43/0x4B/0x84 resolve to their own records (the per-class census =
  open).

## 4. What this closes and what stays open

- CLOSED: fire 82's Next (2) — the mode-2 seeder and the secondary
  seeder bodies; the secondary descriptor shape; the two demo secondary
  lanes' census; the pass-162 0x4000 transform flag confirmed at the
  seed source.
- OPEN: (1) the mode-word flag semantics (what reads +0x24's 0x800 vs
  0x4800 bits downstream — the tick-band consumers); (2) the per-class
  record resolutions for 0x43/0x50/0x51/0x4B/0x84; (3) func_80032BC0
  (the mode-0 tail) + the +0x84/0x6C lifetime seeding; (4)
  func_800379CC/func_8003793C (the reclass helpers); (5) the descriptor
  wave-template census (the 1161 blobs); (6) func_800265EC's query
  table; (7) links return → fresh-set FIRST, then runbook Phase A/B;
  (8) the standing fresh-set request.
