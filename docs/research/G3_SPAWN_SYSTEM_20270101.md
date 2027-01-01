# G3 the spawn system (pass 166, 2027-01-01)

Window cron-agent-loop-202701011410 (job 540513 fire 82, second item).
Pass 160's Next (2) + fire 81's Next (1): func_80031E78, func_80031F5C's
full body, and the 0x80092224/0x800939F4 lists — decoded as one system.

HEADLINE: **func_80031ACC's cluster is the complete SPAWN SYSTEM, end to
end. func_80031ACC picks the game pair (D_80076D7C, D_8009738C) vs the
demo pair (D_80076DA0, D_800973D4) by the D_800B8ED0 flag. The scheduler
func_80031D20→func_80031D3C walks 12-byte event records {h time, w laneA,
w laneB} (stride 0xC) against the frame counter D_800B90A0, storing the
anchor D_800B9130, the lane cursors D_800B9220/D_800B9050, and computing
the wrapped phase D_800B8ED8 = frame − anchor. The primary walker
func_80031E08 walks 8-byte lane entries {h tA, h req, w desc} (spawn on
tA == phase or tA == phase−1); the gate func_80031E78 applies the req
min-stage, allocates from the 100-slot × 0xAC pool (D_80178CC8..
D_8017CFF8, exactly 0x4330 bytes), and routes class-0x18 descriptors
through the extra arm (stage ≥ 2, query(3) ≠ 1, the late window
D_800B91E8/0x64 ≥ 0x55). The spawner func_80031F5C fetches the master
record D_80096E40[desc class], seeds the object (+0x60 record, +0xA8 =
0x64 — the pass-155 seed CONFIRMED at the source, +0x2E = rec[0x14 +
stage*2] — the per-stage field-A table), and dispatches on desc[1] & 7:
mode 0 = the word-coordinate seeder, mode 1 = the halfword seeder (the
pass-162 gate arms CONFIRMED at their seed source), mode 2 = func_80032134,
modes 3–7 = a printf error. AND THE LISTS ARE DECODED: 0x80092224 = the
DEMO wave lane with 761 entries (tA 62..6022) and 0x800939F4 = the second
demo lane with 400 entries (tA 7..3200); their 0x20-byte descriptor blobs
form one contiguous band 0x80089104..0x80092223 (1161 blobs), flowing
straight into the lane arrays — the whole demo wave system is a single
contiguous data run. The {0xFFFF, 0, 0, 0} records end both event lists:
tA = 0xFFFF is the SENTINEL (the scheduler's frame < 0xFFFF gate always
skips it — the walk stops cleanly; no null-lane crash). BONUS: the
D_800B8D70/B8E90 WRITERS (pass 160's Next (3)) = func_80031BE0, the
stride-8 walker over D_800B8D88, storing each entry's {param → D_800B8E90,
pointer → D_800B8D70}; exactly four reader sites (func_8003B078/B1C0/
B1E0/B230).**

## 1. The selector and the two callers

- func_80031ACC (0x44 bytes): `jal func_80031B80`; if `lh D_800B8ED0 != 0`
  → func_80031B10 (the demo pair: `&D_80076DA0 → D_800B9178`,
  `D_800973D4 → D_800B8D88`), else the game pair (`&D_80076D7C`,
  `D_8009738C`). func_80031B28 stores the secondary pointer and zeroes
  D_800B8DC0/D_800B8D90.
- Exactly two callers (byte-verified census): the game-band hook
  func_8003FE54 (jal @8003FE84, after its func_80023710(D_80021C78) script
  launch) and the boot band (jal @800250AC in func_80023100.s).

## 2. The event scheduler (12-byte records)

- func_80031D20 = the shared-frame prologue (`addiu sp, -0x28`; saves
  ra/s2/s1/s0; s0 = the pool base D_80178CC8) falling through into
  func_80031D3C. The chain's return = func_80031F44 (restores from
  0x24/0x20/0x1C/0x18 — the same frame).
- func_80031D3C loop: `a1 = lw D_800B9178`; gate `frame = lhu D_800B90A0`
  vs `lhu 0(a1)`: while frame >= rec.time — `D_800B9130 = rec.time`,
  `D_800B9220 = rec.laneA` (w @4), `D_800B9050 = rec.laneB` (w @8),
  `D_800B8DC0 += 1`, `jal func_80032550`, cursor += 0xC, repeat.
- func_80031DC0 (the skip arm): if frame >= anchor,
  **`D_800B8ED8 = frame − D_800B9130`** (the wrapped phase — pass 160's
  relative-phase reading CONFIRMED). func_80031DF8: `s2 = 1`,
  `jal func_80032584` (the bare stub), `jal func_800321D0` (the secondary
  walker), then FALLS THROUGH into the primary walker.
- func_80032550 = **`D_800B8AE0 = D_8009780C[D_800B8DC0]`** (pass 160's
  event-lane loader CONFIRMED byte for byte).

## 3. The event lists (the data image)

| list | records (h time, w laneA, w laneB) |
|------|-------------------------------------|
| game D_80076D7C | {0, &D_800B884C, &D_800B8200}, {0x1201, &D_800B884C, &D_800B8200}, {0xFFFF, 0, 0} |
| demo D_80076DA0 | {0, &0x80092224, &D_80076810}, {0x189E, &0x800939F4, &D_80076C7C}, {0xFFFF, 0, 0} |

- The game list fires the same lane pair twice (at stage start and at
  frame 0x1201 = 4609); its laneA/laneB = the attract-config block words
  D_800B884C/D_800B8200 — **the config block IS runtime lane data** (the
  config applier writes the lane entries into B884C..B885C; pass 164's
  "attract-config words in pointer slots" context). D_800B8200 = 0xFFFFFFFF
  = the DISABLED secondary lane (tA = 0xFFFF sentinel inside the word).
- The 0xFFFF sentinel: the scheduler's gate (`sltu frame, 0xFFFF` → skip)
  never fires the terminator record — the walk stops cleanly. (The spimdisasm
  `.word 0xFFFF0000` directive text at 80076D94 displays byte-swapped; the
  bytes comment and the retail baseline g3org_jp.bin agree: the stored word
  = 0x0000FFFF.)
- The frame counter D_800B90A0 resets: the boot band, the stage-reset
  region, and **func_8003DAA4 @8003DAB8** (an event-handler-band function
  that zeroes D_800B90A0 alongside D_800B8D10/B93C8/B93B0 — the scripted
  sequence-clock reset).

## 4. The lane arrays (the 0x80092224/0x800939F4 lists)

- Format: 8-byte entries `{h tA, h req, w desc}`; the walkers stop on the
  first tA > phase (0xFFFF sentinels close both arrays).
- **Lane 1 (0x80092224): 761 entries**, tA = 62, 62, 62, 62, 62, 66, 70,
  70, 70, 72 (req 3), ... up to 6022 — the full demo wave timeline; req ∈
  {0, 2, 3} (the min-stage gate halfword).
- **Lane 2 (0x800939F4): 400 entries**, tA = 7 ×13, 9, 12 ×6, ... up to
  3200; req ∈ {0, 3, 4}.
- The descriptors: lane 1's 761 distinct pointers = 0x80089104 + k × 0x20
  (contiguous); lane 2's 400 = 0x8008F024 + k × 0x20 — **one contiguous
  descriptor band 0x80089104..0x80092223 (1161 × 0x20-byte blobs), which
  then flows into lane 1's array at 0x80092224 and lane 2's at 0x800939F4**
  (the whole demo wave system = a single data run).
- The first descriptor D_80089104 = {h class 0x11, h mode 0, w coords
  0x20D0, −0x96, 0x23BE, w 0, w 0x80076DD4, w D_800B8200, w D_800B822C} —
  class 0x11, mode 0 (the word seeder).

## 5. The primary walker and the gate

- **func_80031E08**: `v1 = lw D_800B9220`; {a1 = lhu 0(v1) = tA, a2 = lhu
  2(v1) = req, s1 = lw 4(v1) = desc}; RETURN while phase < tA; advance
  `D_800B9220 += 8`; spawn via func_80031E78 when tA == phase or
  tA == phase−1 (the pass-160 window CONFIRMED); the 0x157E one-shot arm
  (D_800B8ED0 == 1, gp+0x8AC flag) also routes to func_80031E78; otherwise
  loops to the walker head (catch-up: every due entry spawns in one pass).
- **func_80031E78** (the gate): skip while `stage (lh D_800B9098) <
  s16(a2)` (the req halfword = the min-stage); `s0 = func_8003246C(s0)`
  (the pool alloc; s0 == 0 → skip); if `desc class == 0x18`: the extra arm
  — skip while stage < 2, skip when `query(3) == s2 (1)`, and the late
  window: `s16(D_800B91E8) / 0x64 >= 0x55` required (the division idiom
  splits across func_80031F04/31F1C's carves; the quotient < 0x55 skips).
  All other classes spawn directly via func_80031F30 (`a0 = desc`,
  `a1 = the allocated slot`).

## 6. The spawner func_80031F5C and the seed set

- `class = lh 0(desc)`; **master record = `D_80096E40[class]`** (the class
  index × 4 into the 129-entry table — the pass-164 census's consumer side).
- The seed set (s0 = the slot): `+0x60 = record` (the pass-162 reading
  CONFIRMED at the writer), `+0x28 = 1`, `+0x24 = 0`, `+0x2A = 0`,
  `+0x00 = lhu 0(record)` (the record's class halfword), `+0x2C = lhu
  0xA(record)`, **`+0x2E = lhu 0x14(record + stage*2)`** (THE PER-STAGE
  FIELD-A — pass 164's rec+0x14 "f2Esrc" is a per-stage array indexed by
  D_800B9098), **`+0xA8 = 0x64`** (the pass-155 fA8 seed CONFIRMED at the
  true source — the pass-162 erratum's origin), `+0x32/+0x7C/+0x7E = 0`.
- The mode dispatch: `mode = lhu 2(desc) & 7`:
  - **mode 0 = func_800320B0** (the WORD seeder): `+0x26 = 0`, `+0x24 =
    0x800`; desc words @4/8/0xC → obj `+0x48/+0x4C/+0x50` AND
    `+0x04/+0x08/+0x0C` — the pass-162 word-arm shape CONFIRMED.
  - **mode 1 = func_800320F0** (the HALFWORD seeder): `+0x26 = 1`,
    `+0x24 = 0x800`; desc halfwords @4/8/0xC → obj `+0x4A/+0x4E/+0x52`
    AND `+0x06/+0x0A/+0x0E` — the pass-162 halfword-arm shape CONFIRMED.
  - mode 2 = func_80032134 (0x9C bytes — the complex seeder; body open).
  - modes 3–7 = func_80032058 = **`printf(D_80021568)`** (the bad-mode
    error branch).
- The common tail func_80032068: obj `+0x14 = lhu 0x10(desc)`,
  `+0x5C = w 0x14(desc)`, `+0x54 = w 0x18(desc)`, `+0x58 = w 0x1C(desc)`,
  `+0x6A = −1`.

## 7. The pool and the tick walk

- **func_80032510 = the allocator**: walks 0xAC-stride slots (the pass-162
  object size CONFIRMED at the allocator), returns the slot whose
  `lh 0(slot) == 0` (the free flag), `0x64` on failure; func_8003246C =
  the wrapper (a0 = the caller's pool base s0, a1 = D_8017CFF8).
- **The pool bounds close exactly**: D_80178CC8..D_8017CFF8 = 0x4330 bytes
  = **100 slots × 0xAC**.
- func_80031B50 = the master spawn tick: func_80031BE0 (the secondary-table
  walker) → func_80031D20 (scheduler + walkers) → func_80031C2C.
- func_80031C2C/31C54 = the tick walk: 124 slots (`s1 < 0x7C` — pass 160's
  count CONFIRMED), `jalr D_8009740C[class]`, `jal func_800323CC` (the
  PRNG step) after every tick (pass 160 CONFIRMED).

## 8. The secondary catch-up lane

- func_800321D0/321FC: walk the D_800B9050 array (8-byte `{h time, h ?,
  w ptr}`); skip while phase < time; spawn while phase >= next time (the
  catch-up semantics differ from the primary's window match); the cursor
  write-back.
- func_80032248 (the secondary spawner): allocate from D_80178CC8 via
  func_8003241C; exit if the slot is 0 or `lh 0(desc) != 0` (the secondary
  descriptors use the h0 == 0 marker convention, not a class index); else
  `jal func_8003229C` (the 0x130-byte seeder — body open).

## 9. THE D_800B8D70/B8E90 WRITERS (pass 160 Next (3)'s writer half)

- **func_80031BE0** = the stride-8 walker over D_800B8D88 (the secondary
  table picked at stage load): skip while frame < h0; else
  **`D_800B8E90 = lhu 2(entry)` (the param halfword), `D_800B8D70 = lw
  4(entry)` (the pointer word)**, cursor += 8.
- The game secondary table D_8009738C = 4 entries: {0, 0, 0}, {0x1200, 1,
  0}, {0x1AC0, 1, 0xFFFFF300}, {0x1D00, 0, 0} — the B8D70 value = a packed
  coordinate/pointer word per phase window.
- The reader census = exactly 4 sites: **func_8003B078** (lh @8003B088),
  **func_8003B1C0** (lw @8003B1C4), **func_8003B1E0** (lhu @8003B1E4),
  **func_8003B230** (lhu @8003B234) — the reader-side decode = the next
  window's surface.

## 10. What this closes and what stays open

- CLOSED: pass 160's Next (2) (func_80031E78 + func_80031F5C's full body +
  the 0x80092224/0x800939F4 lists) and Next (3)'s writer half
  (D_800B8D70/B8E90); the pass-155/160/162 confirmations banked at their
  sources.
- OPEN: (1) the reader-side decode of the D_800B8D70/B8E90 consumers
  (func_8003B078/B1C0/B1E0/B230); (2) func_80032134 (the mode-2 seeder)
  and func_8003229C (the secondary seeder) bodies; (3) the descriptor
  blob semantics (the 1161 × 0x20-byte wave templates — the class/mode/
  coordinate distribution census); (4) func_80031BE0's D_800B8D88 cursor
  walk's terminator (the game table's 4 entries then the 0x800973AC gap);
  (5) the D_800B89xx-family identities (the row-0/row-1 stage-set table's
  pointed globals — pass 165's open item); (6) the D_800B8D70/E90 band's
  remaining open half (pass 160 Next (3) readers); (7) func_80031E78 +
  func_80031F5C + the lists done — the pass-160 Next (2) fully retired.
