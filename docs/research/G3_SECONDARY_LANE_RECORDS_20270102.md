# G3 the secondary-lane record resolutions (pass 170, 2027-01-02)

Window cron-agent-loop-202701020610 (job 540513 fire 84, second item).
Pass-168 follow-up: the per-class master-record resolutions for the
secondary-lane descriptor classes {0x43, 0x50, 0x51, 0x4B, 0x84} plus the
0x40 anchor (fire 83's Next (2)).

HEADLINE: **the five secondary-lane classes split three ways. 0x40 AND
0x51 both resolve to obj class 0x71 (the func_800374B4 tick — the
pass-163 slot-0x71 band) through records 0x80094C6C / 0x80094DD8 with ops
6/6 and rec[0xA] = 0x60 (the wave class seeded into obj+0x2C). 0x43 →
obj 0x78 (func_800326D0) via 0x80095070 (op 5). 0x4B → obj 0x81 (the
pass-163 site-C tower_head slot, tick 0x800384C0) via 0x80095790 (op 8,
the only long-record movement pair rec[0xB0] = 256 / rec[0xB4] = 135).
0x84 → obj 0xB0 (the pass-163 site-E descent slot, func_80039D74) via
0x800966D8 (op 9). AND 0x50 DOES NOT RESOLVE TO A RECORD: D_80096E40[0x50]
= 0x800B884C = one of the pass-164 ATTRACT-CONFIG BLOCK WORDS (BSS,
runtime-written) — the config-word pointer class inside the secondary
lane itself. All five record ops sit inside the pass-163 dispatcher's
0..0xA range (the clone family CAN fire for these objects), and the
lane/head-time censuses of pass 168 re-verify byte-exact.**

## 1. The lane censuses (re-verified)

| lane | entries | head time | desc classes |
|------|---------|-----------|--------------|
| D_80076810 | 32, 0xFFFF-closed | 0x25E | 0x40 ×18, 0x43 ×1, 0x50 ×1, 0x51 ×12 |
| D_80076C7C | 31, 0xFFFF-closed | 0x596 | 0x4B ×30, 0x84 ×1 |

The per-class time spans: 0x40 = t 606..1388 (18), 0x51 = t 1722..1990
(12) interleaved across the rec0 window; 0x4B = t 1430..1778 (30) spans
the whole rec1 window.

## 2. The resolutions

| desc class | D_80096E40 → | obj class0 | tick slot | tick handler | op (rec+0x2A) |
|-----------|--------------|-----------|-----------|--------------|----------------|
| 0x40 | 0x80094C6C | **0x71** | [0x71] | func_800374B4 | 6 |
| 0x43 | 0x80095070 | 0x78 | [0x78] | func_800326D0 | 5 |
| 0x50 | **0x800B884C** | (BSS config word) | [0x90]* | func_8003258C | n/a |
| 0x51 | 0x80094DD8 | **0x71** | [0x71] | func_800374B4 | 6 |
| 0x4B | 0x80095790 | 0x81 | [0x81] | 0x800384C0 | 8 |
| 0x84 | 0x800966D8 | 0xB0 | [0xB0] | func_80039D74 | 9 |

*0x50's class0 read is the BSS word's runtime content — the static image
cannot show it; the [0x90] slot assignment derives from that word's baked
neighbors and is marked uncertain (the runtime pointer decides).

- The 0x40/0x51 pair share the class-0x71 tick AND rec[0xA] = 0x60: the
  secondary spawner seeds obj+0x2C = 0x60 — the wave class — as the chain
  value. Their timer-table row 1 = [40,40,40,35,35,30,30] and [40 ×7].
- 0x4B's row 1 = [65,65,65,60,60,55,55] — the longest lifetime program of
  the six; its stage fields rec[0x14]/[0x16] = 2 (vs 0x43's 10).
- The fieldA/B windows (rec+0x2E/0x30): 0x40/0x51 = {0xFFFF, 0}, 0x43 =
  {352, 1}, 0x4B = {0xFFFF, 0xFFFF} (the pass-164 saturated-window shape),
  0x84 = {8192, 0}.

## 3. The short-record class

The rec[0xB4] words of 0x40 (0x20FED0), 0x51 (0x20FED0) and 0x84
(0x340C21B) are NOT VAs — the fields lie past those records' ends (the
pass-164 short-record class extends into the secondary lanes). Only 0x4B
carries a clean long-record movement pair (rec[0xB0] = 256, the
func_800344C4 formation amplitude; rec[0xB4] = 135, the speed word);
0x43's pair = 0/0.

The 0x40 descriptor's shared word w0x18 = 0x800B80E8 (the pass-168 BSS
pointer, byte-confirmed) and the first 0x51 descriptor carries the
0x0/0x8000/0x0 angle triple (the 180° bank — the movers).

## 4. What this closes and what stays open

- CLOSED: fire 83's Next (2) — the per-class record resolutions for
  0x43/0x50/0x51/0x4B/0x84, with the 0x50 = config-word exception and the
  0x40/0x51 → 0x71 pairing.
- OPEN: (1) func_80032BC0 (the mode-0 tail) + the +0x84/0x6C lifetime
  seeding (fire 83's Next (3)); (2) func_800379CC/func_8003793C (the
  reclass helpers, Next (4)); (3) the descriptor wave-template census
  (the 1161 blobs, Next (5)); (4) func_800265EC's query table (Next (6));
  (5) the boss state handlers 0-8's individual bodies (pass 169's open
  item); (6) links return → fresh-set FIRST, then runbook Phase A/B;
  (7) the standing fresh-set request (day ~88).
