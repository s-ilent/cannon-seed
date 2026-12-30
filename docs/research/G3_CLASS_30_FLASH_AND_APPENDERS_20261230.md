# G3 the class-0x30 flying flash + the appender family map — the 0x30 tick,
# the velocity halver, the three record-builder families, the type taxonomy,
# and the f5C script-cursor band (pass 157, 2026-12-30)

Window cron-agent-loop-202612301410 (job 540513 fire 77, second item).
Closes pass 156's Next (1): *the class-0x30 effect (table slot 0x30 =
func_800378F0) + func_80037D58 + the func_80032EC4 record family (the
type-4/6/0x24/0x26/0x27 appenders)*.

HEADLINE: **class 0x30 = a flash that keeps flying — the same position
integration as the fragments with NO gravity and NO clamp, followed by the
class-0x31 flash body; the stream-record band is THREE builder families
with a clean type taxonomy (family 1 = types 0/1/3/0x21/0x23 carrying f10,
family 2 = types 4/5/6/7/0x24..0x27 carrying f16 instead, family 3 = the
caller-less type 0xC) — and the object field f5C is a per-object script
cursor over the SAME phase counter that drives the clamp timeline.**

## 1. The class-0x30 tick (func_800378F0)

- v0/v1/a1 = lw f38/f3C/f40, a2/a3/t0 = lw f4/f8/fC; f4 = f38 + f4, f8 =
  f3C + f8, fC = f40 + fC (the delay store) — **the SAME integration the
  fragment tick runs**, then `jal func_8003793C(a0)` — **the class-0x31
  flash body**.
- No D_800B8E90 test, no gravity (0xFFFEDE78 never appears), no clamp —
  so table slot 0x30 = the 0x31 tick PLUS the integration: **a 0x30 object
  flashes while continuing to drift on its (halved) velocities**.
- The site at 0x80037D10: jal func_8003AD90(s0) (wave B), f0 = 0x30, then
  **func_80037D58(parent, parent) — the parent's OWN f38/f3C/f40 >> 1** —
  then func_800379F0 (the effect init from lh [block+0xC]) +
  func_8003793C. The halving mirrors wave B's "the parent velocity halved"
  rule: the dying parent's momentum survives at half strength into its
  flash.
- func_80037D58(a0, a1) = the helper: lw a0's f38/f3C/f40, sra 1 each,
  sw into a1's f38/f3C/f40.

## 2. The appender family map

Three builder families feed the SAME 0x18-byte record pool (the cursor
D_800B9200, the count D_800B8F48, the cap 756, the enable gate D_800B91D0):

- **Family 1 — func_80032C60(obj, type)**, types {0, 1, 3, 0x21, 0x23}
  (func_80032BC0/32C40/32C00/32C20/32BE0): the two shapes from pass 156
  (f30 == 1 + counter < 0x21C0 -> the 0x1C2 tag; else the f30 model key);
  the body = {type@0, tag@2, f4/f8/fC@4..C, **f10@10, f12@12, f14@14**,
  **4**@16}.
- **Family 2 — func_80032EC4(obj, type)**, types {4, 5, 6, 7, 0x24, 0x25,
  0x26, 0x27} (the eight thunks func_80032DB4 = 0x26, func_80032DE4 = 6,
  func_80032E04 = 0x24, func_80032E24 = 4, func_80032E44 = 0x27,
  func_80032E64 = 7, func_80032E84 = 0x25, func_80032EA4 = 5): ONE shape —
  {type@0, **f30@2 always** (no 0x1C2 split), f4/f8/fC, **f12@10, f14@12,
  f16@14**, **0**@16}. The markers: rec+0x10 carries f12 (not f10) and
  rec+0x16 = 0 (not 4). **The class-0x31 impact flash renders HERE: f26 ==
  0 -> type 4, f26 != 0 -> type 5.**
- **Family 3 — func_80032F98(obj)**, the single type **0xC**: {type@0,
  f30@2, f4@4, f8@8, **no fC**, f12@10, **no f14**, f16@14, 0@16} — the
  type constant is pre-loaded in its overflow-path delay (ori v0, 0xC).
  **No jal caller exists in the g3org_jp nonmatching band** — dead or
  reached through a path outside the extracted band.
- The overflow string dlabel D_80021578 = `.asciz "Over flow Communication
  Buffer !\n"` — the record pool is the game's communication buffer; the
  EU data band carries the same string.
- Type reading: 0..3 = the model-key records (the popup/fragment band),
  4..7 = the effect records (the flash band; the 0x2x series = the same
  four with a +0x20 modifier), 0xC = a reduced model record. The 0x2x
  modifier's semantic is a Next.

## 3. The f5C script-cursor band (the per-object timeline)

- func_80037D80: a1 = lw f5C (the object's own cursor); gate = lh
  cursor+0; if lh D_800B90A0 (THE SAME PHASE COUNTER that gates the clamp
  timeline) < gate -> jal func_80037E10 (the op executor) and continue;
  else consume: gate sign-ext < -1 = the terminator; cursor+2 -> f5C;
  gate == 0 -> FREE the object; gate == 1 -> execute func_80037E10.
- So **f5C points into a per-object {u16 gate, u16 op} halfword row list
  driven by the same global phase counter** — the same {gate, action}
  idiom as the clamp-timeline rows D_800973D4, but per-object.
- func_80037E10 = tick-table slot 0x28 and 0x80037B98 = slot 0x29 — the
  {gate, op} family belongs to classes 0x28/0x29; func_80037D80 itself has
  no live caller in the g3org_jp nonmatching band (a setup helper for the
  family).

## 4. The EU mirror

- g3org_eu func_80037510 = the class-0x30 tick twin: the same six loads,
  the same three add/sw, `jal func_8003755C` (the flash-twin twin) in the
  delay — **the -0x3D8 band shift** (the tail band was -0x3E0; the shifts
  vary per band, as pass 155 banked). func_8003755C's head = the flash
  body (f12 += f1E etc.).
- The "Over flow Communication Buffer !" string exists in the EU data
  band; the EU builder twins live in the EU's own address space (the EU
  g3org band is less extracted — a Next for the sibling census).

## 5. Next

1. func_80037E10 (the {gate, op} executor at tick-table slot 0x28) +
   func_80037B98 (slot 0x29) — the classes-0x28/0x29 script band and its
   f5C row sources.
2. The 0x2x type modifier's semantic (0x24..0x27 vs 4..7) in the record
   consumer (whoever walks the D_800B9200 buffer).
3. The record CONSUMER: who reads the 0x18-byte records out of the
   communication buffer (the D_800B8F48/D_800B9200 pair) — the render
   side of the stream.
4. The stream-row sources per parent type (the D_80097338 blocks decoded
   as {key, countdown, speed, dA, dB} rows) — pass 156's Next (2), open.
5. The phase counter's 2x source variable + the D_800B93C8 gate — pass
   156's Next (3), open.
6. THE STALE SWEEP (43 rows) as the Law Zero standing surface; the fresh-
   set request rides the report (day ~83).
