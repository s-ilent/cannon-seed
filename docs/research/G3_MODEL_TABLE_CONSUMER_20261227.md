# G3 model-table consumer — the slot-381 sentinel correction, the
# func_80030010 key getter, and the 0x18-record stream player (pass 146,
# 2026-12-27)

Window cron-202612270610 (job 540513 fire 67). Closes the worklog fire 66
Next (1): *the post-sentinel model segment (slots 65..380, keys 0x9E..0x381)
— who maps it and who reads the ptr slots.*

HEADLINE (a correction, then the answer): pass 145's "walker 1 walks until
the first -1 key — slot 64" was **wrong** — the -1 key sits at slot **381**
(the {-1,-1} terminator); slot 64 holds key 0x9D with idx -1, and the
"sentinel at slot 64" was pass 145's own script hitting its
`len(recs) > 64` safety bound at 65 records. Walker 1 therefore walks **381
records**, mapping every idx >= 0 row: **211 TMD pointers** + 170 ptr slots
= -1. The "316 unmapped post-sentinel records" do not exist. THE ANSWER:
walker 1 itself maps the whole table (no second mapper — GsMapModelingData
keeps exactly one call site), and the ptr slots are read by
**func_80030010**, the model-table key getter, called from the
**type-0x18-record stream player** func_8002EC80 (main-wired via
func_80023100), whose materializers turn {key, transform, dims} records
into 0x6C-byte model objects (TMD pointer into obj+0x64,
GsLinkObject4(ptr+0xC, ...)) in bank D_80146A68 and 0x7C-byte sprite
objects (ready template copy) in bank D_8014D668.

Read-only; 110 byte-verified facts in
`scripts/pass146_model_table_consumer.py` (tags A–H). No C/asm/yaml edits;
no renames; no match claim changed.

## 1. The sentinel correction (pass 145 errata)

The data (data_8006EC2C.data.s, all 382 slots re-parsed):

```
slot 63 @0x8006F14C: key 0x9C, idx -1, +8 0x40, +C 0, ptr 0
slot 64 @0x8006F160: key 0x9D, idx -1, +8 0x40, +C 0, ptr 0   <- NOT a sentinel
slot 65 @0x8006F174: key 0x9E, idx -1, +8 0x40, +C 0, ptr 0
slot 66 @0x8006F188: key 0x9F, idx 0x1C, ...                   <- mapped row
...
slot 381 @0x80070A24: key -1, idx -1                            <- the terminator
```

Walker 1's stop rule re-verified from the asm (8002EB48..58): `lw v0, 0(s1)`
of the NEXT record, `bne v0, s2(=-1), loop` — it stops only on the -1 KEY.
The pass-145 script's model-table walk carried
`if len(recs) > 64: break` as a safety bound and stopped at 65 records;
its fact line "model table records until first -1 key: 65" was then
narrated as "the sentinel is at slot 64". The same script's own H-section
scan of the FULL band found the only -1 key at slot 381 — the two sections
contradicted, and the narrative followed the bound, not the data.

Consequences: pass 145's "walker 1 maps 64 records (27 + 37)" was the
first-64 prefix's idx distribution, not the walker's range; the true
census is **211 mapped / 170 ptr = -1** over 381 real rows. The (0,0)-flag
note also fixes: the 33 zero-flag rows are keys 0x80..0x8E (slots 36..50),
0x100..0x107 (slots 140/141/142/145/146/147), 0x117..0x120 (slots
155..164), and 0x1A2/0x1A3 (slots 252/253) — NOT "0x80..0x9C + slots
140..164 + 252..253".

## 2. The DAT directory is 206 blobs, not 126

Model idx values are **dense 1..205** (205 distinct over the 211 mapped
rows); sprite idx values are dense **0..125** (126 distinct, each used
once). Union: **0..205 = 206 distinct blob indices** — the resolver's
`*(block + idx*4)` at idx 205 reads block+0x334, so the DAT directory is
at least 206 words. Pass 145's "126-blob directory" counted the sprite
side only. Blob reference classes: blobs 1..125 are referenced by BOTH
tables (the same blob index feeds a sprite-template build AND a model map
— the builders' gates decide which parse produces anything: the TIM
builder returns silently unless the first word is 0x10; the model side
maps unconditionally), blobs 0x7E..0xCD (80) are model-only, blob 0 is
sprite-only.

## 3. The model getter func_80030010

Splat splits it into func_80030010/38/58/6C/70 — one program:

```
func_80030010(key@a0, out8@a1, outc@a2):
  a3 = *D_800B8AC8                  ; the model table base
  if *a3 == -1: -> 8003006C (t0 = 0) -> 80030070
  t0 = 0; t1 = -1 (miss return); t2 = -1
  v1 = a3 + 0xC                     ; points at record+0xC
  loop 80030038/58:
    if a0 != *a3 (key@+0): a3 += 0x14; v1 += 0x14; retry until key == -1
    match:  t1 = *(v1+4) = rec+0x10 = THE PTR SLOT
            t0 = *(v1-4) = rec+0x8    -> stored to *a1 (delay slot)
            t3 = *v1     = rec+0xC    -> stored to *a2 (tail)
  80030070: *a2 = t3; return v0 = t1
  miss: *a1 = t0 = 0; return -1
```

ABI: returns the record's ptr slot (walker-1-filled TMD pointer, or -1 for
the 170 idx<0 rows — walker 1 stores -1 there at init), writes rec+8 into
*a1 and rec+0xC into *a2; a key with no row returns -1. Exactly 2 named
callers (0 raw): func_8002EFC0 @8002F034 and func_8002F160 @8002F1B0.
There is no ptr==0 window: after walker 1 runs, every ptr slot is either a
TMD pointer or -1.

Sharpened ABI for the sprite getter func_8003007C (pass 144's "{key@+0,
value@+0xC}" was loose): it matches key@+0 over the 0x34 stride and
returns **rec+0x10 = the TEMPLATE address** while storing the record's
+0xC word into *a1. A SECOND sprite getter exists at 0x800300D0 (entry
folded into splat's func_800300C8 label; body func_800300F4/114/128) that
matches **rec+0x4 (idx)** instead — and it has ZERO callers (dead).

The fifth resolver caller func_80025D58 is NOT dead (the raw-word sweep
finds `jal 0x0C009756` @0x80022E54 in the hidden main, delay slot
`ori a0, 1`): it is the boot preload of **DAT blob 1** parsed as a TIM
(func_80030658 parse + func_80025BD0 upload anchored at D_800DCE08 with
the 0x10/0x4 params) — a 0-named, 1-raw call site.

## 4. The materializers — the model-object init

**func_8002EFC0(record@a0, obj@a1)** — the case-14 materializer, key =
sign16(lhu rec+2 **+ 8**):

1. copies rec+4/8/C to the stack, calls func_8003360C (the transform
   builder, pass 144's trio member);
2. `s0 = func_80030010(lhu rec+2 + 8, &out8, &outc)`; s0 == -1 → jump
   func_8002F138 (a bare epilogue, returns 0 = "nothing materialized");
3. success (func_8002F054..): GsInitCoordinate2(dst, obj+0x14);
   **obj+0x64 = s0 (the TMD pointer)**; GsLinkObject4(s0+0xC, obj+0x4, 0);
   obj+0x8 = the coord; rotation prep (rec+0x10/0x12 >> 4 with the
   round-toward-zero negative arm, 0x800 for the sign arm);
   func_8004523C(coord triple); the DOUBLED rotations into obj+0x2C/0x30/
   0x34; func_800301DC; func_8004764C(obj+0x18, {0x4000, 0x4000, 0x2000});
   **obj+0x4 = out8 (rec+8, the 0x40-or-0 word); obj+0x68 = outc (rec+0xC,
   the small even word); obj+0 = 3** (the constant type).

**func_8002F160(obj@a0, key@a1, ...)** — the cases-0/1/3 materializer, key
= the arg (callers pass **lh rec+2 raw**, no bias): same success shape
(func_8002F1D0..F2B8: GsInitCoordinate2, obj+0x64 = TMD ptr,
GsLinkObject4, doubled rotations, func_800301DC) plus
func_800302D4(coord, lh D_800B8F30 × 2); its callers func_8002EE2C/EEB4/
EF18 copy the record's FULL type halfword (0x20/0x21/0x23) into obj+0 and
the camera-relative positions (D_801788CC/D0/D4 subtracted). Fail tail
func_8002F2BC = bare epilogue, returns 0.

So the obj classes: type 3 = rendered (EFC0), types 0x20/0x21/0x23 =
stored (F160). The getter's out params land in obj+0x4 / obj+0x68 of both.

## 5. The stream player func_8002EC80

Splat splits the entry: func_8002EC80's prologue (0x68 bytes) falls
THROUGH into the splat-labeled func_8002ECE8 — the 15-case dispatcher.
Player state: dst bank A s1 = **D_80146A68** (0x6C-byte objects), bank B
s2 = **D_8014D668** (0x7C-byte objects), record cursor s0 =
**D_80174014**, count gate lh D_800B8F48 (blez → epilogue), counters
s3/s5/s4.

Per record (**0x18-byte stride**, s0 += 0x18): type = lhu rec+0 & 0xF
(type > 14 skipped via sltu vs s6 = 0xE), dispatch jtbl_80020AF0 (15
entries):

| case | target | action |
|---|---|---|
| 0, 1 | 8002EE2C / 8002EEB4 | model obj → F160 (raw key = lh rec+2) into bank A |
| 3 | 8002EF18 | model obj → F160 (transform triple rec+6/A/E prep) into bank A |
| 14 | 8002EFC0 | model obj, key = lhu rec+2 + 8, type = 3, into bank A |
| 4, 5, 7 | 8002F2E8 / F350 / F394 | sprite obj → shared func_8002F418 → func_8003007C(key = lh rec+2): template copy (0x24 bytes from rec+0x10) into obj+0x4, camera-relative pos, obj+0x28 = the getter's out (+0xC word) — into bank B |
| 2, 6, 8..13 | func_8002EDDC | advance-only |

Tail func_8002EDA4: handler return == 0 → cursor advance only; else if
rec+0 == 0xE OR (rec+0 & 4) == 0 → bank A += 0x6C, count A++; else bank B
+= 0x7C, count B++ (the record's bit-2 encodes the bank). Epilogue
func_8002EDF4: *s7 = count A, *fp = count B.

Wiring (all byte-verified): hidden main raw jal 0x0C008C40 @0x80022F04 →
func_80023100 → (1 named jal) → func_8002EC80. The player is LIVE.

Render consumers: bank A walk (func_8002F7E8 region): obj type == 3 →
GsGetLs, GsSetLightMatrix, GsSetLsMatrix, func_8004FB70(obj+0x4 handler
chain, OT, coord, obj+0x68); types 0x20/0x21/0x23 → coordinate writeback
ONLY (8 words into the obj's coord — their TMD pointers are never sorted;
a registry/shadow semantic). Bank B walk func_8002F924 over D_8014D668
(sprite objects, s5 = 0x1F800000 high halves — the GsSortSprite path).

## 6. The appenders — who fills the stream

- **Reset** func_8004194C (the mode machine func_80034BA8's init chain,
  after func_80023798/800250DC/80041730, gated on D_800B7FB4 == 0):
  count D_800B8F48 = 0, cursor cell **D_800B9200 = &D_80174014**.
- **Shared appender** func_80032C60(src@a0, type@a1) in func_80031ACC.s:
  gate lh D_800B91D0; cap 0x2F4 records (printf overflow arm D_80021578);
  writes {type@+0, key@+2, src+4/8/C words, src+0x10/0x12 halfwords,
  src+0x14, 4@+0x16} through the D_800B9200 cursor, count++. The key
  halfword = **lhu src+0x30**, EXCEPT the constant **0x1C2** arm when
  (src+0x30 == the pre-append count AND lhu D_800B90A0 < 0x21C0).
- **Eight fixed-type wrappers** (all in func_80031ACC.s, one jal each
  into func_80032C60): 0x0/0x20 → case 0, 0x1/0x21 → case 1, 0x3/0x23 →
  case 3 — every one a RAW-KEY model path — and 0x2/0x22 → advance-only.
  No type with nibble 0xE in this cluster.
- **The mode machine's appender** func_8003C290(src@a3): type halfword
  **0xE** (case 14 — the +8-bias path), key@+2 = **lhu src+0x28**, words
  from lh src+0x3C/3E/40, halfwords src+0x10/0x12, 0@+0x14, 4@+0x16 —
  then the variant table jtbl_800218AC selected by lh src+0x80 (skip > 4):
  **case 0 = no bump, case 1 = +0x210, case 2 = +0x230, case 3 = +0x220,
  case 4 = +0x240** — cases 2/3 are SWAPPED relative to their indices.
  Case-14 keys are therefore lhu src+0x28 + 8 + {0, 0x210, 0x230, 0x220,
  0x240}.

The bumped keys EXIST in the model table and are mapped: key 0x218 @slot
291 (idx 0x81), 0x228 @295 (0x85), 0x238 @299 (0x89), 0x248 @303 (0x8D) —
model-only DAT blobs past the sprite range, flags (0x40, 0xA). The 0x1C2
constant row (slot 264) has idx = -1: on the model paths it yields ptr = -1
= a clean "no model" fail (and 0x1CA = 0x1C2+8 has no row — absent keys
fail cleanly too). So every producer's key space lands either on a mapped
row or a clean miss.

## 7. The eu mirror

The eu model cell D_800B92D0 keeps exactly the jp 3-site pattern (setter
8002E85C, walker twin func_8002E86C, getter twin **func_8002FD98**); the
eu getter twin has exactly 2 named callers (the F160 twins @5612/@5732) —
the same chain. The eu sprite cell D_800B92D8 has 4 sites (setter, walker
2 twin, func_8003007C twin, the dead idx-keyed getter twin). Eu model
table: -1 keys only at slot 381; slot 64 = key 0x9D idx -1 — identical to
jp (the tables are byte-equal, pass 145).

## 8. Verified vs inferred

Verified (instruction/data-level): the slot-64/381 data and the walker-1
stop rule; the 211/170 census and the ptr-slot zeros; the 206-blob idx
union; the getter's full decode and its 2 callers; the materializers'
success/fail paths and field stores; the 15-case jtbl, the bit-2 bank law,
the 0x18 stride; the hidden-main → func_80023100 → func_8002EC80 wiring;
the appender caps/gates/key rules and the 8 wrapper types; the mode
machine's type-0xE record layout and the 5-way bump table; the bump-slot
rows and the 0x1C2 row; the eu 3-site pattern and the eu sentinel.

Inferred (flagged): the blob-dual-parse semantics (blobs 1..125 feed both
a TIM parse and a TMD map at boot — which parse produces anything is
decided by the builders' gates; the retail boot's acceptance of this is
observed, not explained); the meaning of the appender's 0x1C2 constant
arm (a "no model" marker on the model paths — the condition
src+0x30 == count is recorded, its intent is not decodable statically);
the src+0x28/0x30 id fields' runtime value ranges (they are animation-
driven counters, func_80032AA8's tail increments +0x30 and counts down
+0x84 — the concrete id sequences are runtime data, not image data); the
registry/shadow reading of the 0x20/0x21/0x23 object classes; libgs's
GsLinkObject4/func_8004FB70 behavior on the linked handler chain.

## 9. Next specific questions

1. The sprite-getter consumers' key arguments (the 7 func_8003007C sites:
   which of the 284 keys each requests; the 0x40000000-flagged clusters'
   owners) — fire 66's Next (2), now with the ABI sharpened.
2. The 0x40000000 attribute bit's runtime effect + the mx/my store
   semantics (fire 66's Next (3)).
3. The func_80030E34 three-cell family D_800B8AD8 (resources 0x5A/0x5B/
   0x5C) — what the three blobs feed (fire 66's Next (4)).
4. The mode-machine append contexts: which modes run func_8003C290 (the
   src+0x28 id base) and the func_80032C60 wrappers (the src+0x30 ids) —
   the theater/mode gating of D_800B7FB4/D_800B91D0/D_800B90A0.
5. The bank-A/B render walks in full (func_8002F7E8's prologue prep and
   func_8002F924's sort path), plus func_8004FB70's identity.
6. fire 65's standing items: the trio-cell writers, the mode-machine gate
   contexts, the eu 13-step chain, the per-module encoding sweep, the
   0x80022DF8 retitle (owner-relevant).
7. links return -> fresh-set FIRST, then runbook Phase A/B (ladder CLOSED,
   C owner-gated).
