# G3 the record consumer — who walks the communication buffer, the jtbl
# render map, the & 4 render-band split, and the pool base (pass 159,
# 2026-12-30)

Window cron-agent-loop-202612302210 (job 540513 fire 78, second item).
Closes pass 157's Next (2)/(3): *the record CONSUMER (who walks the
D_800B8F48/D_800B9200 buffer) + the 0x2x type modifier's semantic*.

HEADLINE: **func_8002EC80 = the consumer — the main loop calls it right
after the phase-clock writes; it walks count × 0x18-byte records from the
pool base D_80174014 (the cursor's reset value), dispatches each record's
type low nibble through jtbl_80020AF0 (render handlers for low nibbles
0/1/3/4/5/7/0xE; 2/6/8..D skipped), and the FULL type halfword's bit 2
selects the OUTPUT BAND — the family-2 records (types 4/5/0x24..0x27) go
to the 0x7C-stride band at D_8014D668, everything else to the 0x6C-stride
band at D_80146A68. The 0x2x type modifier's semantic = the render-band
split.**

## 1. The pool lifecycle

- The base: func_8004194C (the lh D_800B7FB4 gate) zeroes the count
  D_800B8F48 and re-points the cursor D_800B9200 at **D_80174014** — the
  record pool base, pinned by the reset itself.
- func_8003C384 = the raw append tail: cursor += 0x18, count += 1 (the
  shape every builder's non-overflow path shares).

## 2. The walk (func_8002EC80, called at 0x800239C0 in func_80023100.s)

- Setup: s1 = D_80146A68 (the 0x6C-band output cursor), s2 = D_8014D668
  (the 0x7C-band output cursor), s0 = D_80174014, count = lh D_800B8F48,
  blez → done; s6 = 0xE.
- Dispatch: type = lhu rec+0; nibble = type & 0xF; the sltu guard (nibble
  > 0xE → skip); `jr jtbl_80020AF0[nibble]`.
- jtbl_80020AF0 (15 entries): [0] = 8002ED1C, [1] = 8002ED30, [3] =
  8002ED44, [4] = 8002ED58, [5] = 8002ED6C, [7] = 8002ED80, [E] =
  8002ED94 — the handler thunks; [2]/[6]/[8..D] = func_8002EDDC (the
  skip). So the RENDERED low nibbles = {0, 1, 3, 4, 5, 7, 0xE}; type 6
  (0x26) and the family-3 type 0xC have NO renderer in this walk.
- The consume (func_8002EDA4): the handler's s16 return != 0 → the FULL
  type halfword re-read; type == 0xE → the s1 advance; else (type & 4)
  == 0 → the s1 advance (s1 += 0x6C; s5 += 1), else s2 += 0x7C; s4 += 1.
- The loop tail: s3 += 1 vs the count (re-read each iteration), s0 +=
  0x18 (THE RECORD STRIDE).
- The outputs: a0 = s5 (the 0x6C-band count), a1 = s4 (the 0x7C-band
  count).

## 3. The & 4 split = the 0x2x modifier's semantic

- Types 4/5/6/7/0x24..0x27 (the pass-157 family 2) all have bit 2 set →
  the 0x7C band; types 0/1/3/0x21/0x23 (family 1) and 0xC don't → the
  0x6C band. The 0x2x series renders as its low nibble (0x24 → 4, 0x25 →
  5, 0x26 → 6 → SKIPPED, 0x27 → 7) into the SAME 0x7C band — the
  modifier only matters for the & 4 test and any other full-type
  consumers.
- 0xE (the full type) is special-cased to the 0x6C band ahead of the & 4
  test (0xE & 4 = 4 would otherwise route it to the 0x7C band).

## 4. The seven handlers (shape map)

- Types 0 and 4 — the POSITION shape: out+0 = the type; lh +2 (the tag);
  lw +4/+8/+C minus the anchor globals D_801788CC/D_801788D0/D_801788D4
  (a camera-relative subtraction); lh +0x10/+0x12/+0x14 (the f10/f12/
  f14 record fields); then func_8002F160 (the 0x6C band) for type 0 /
  func_8002F418 (the 0x7C band) for type 4.
- Types 1 and 5 — the FIELD shape: lh +6/+A/+E instead of the positions;
  same builders.
- Types 3 and 7 — the TRANSFORM shape: lh +6/+A/+E → stack, jal
  func_8003360C(sp+0x20, sp+0x24, sp+0x28) (the transform), then the
  builder with the results.
- Type 0xE — the big s1-band handler func_8002EFC0 (lw +4/+8/+C into
  stack vectors at sp+0x28/2C/30).
- The anchor globals: written at 8003B8F8 and 8003BBF4 (the tick-slot-
  0x14 band), zeroed at 80040E00.

## 5. Next

1. The two output bands' record layouts (func_8002F160 over the 0x6C
   stride, func_8002F418 over the 0x7C stride) + who consumes the
   0x6C/0x7C records downstream (the render prep).
2. func_8003360C (the type-3/7 transform).
3. The class-0x28 creator (pass 158's Next (1), open) and slot 0x60's
   chain (Next (2), open).
4. func_80037594 (the 0x71 state-1 handler) + slot 0x1C's f24 machine +
   the D_800B8C08 event-counter block (pass 158's Next (4), open).
5. The stream-row sources per parent type (pass 156 Next (2), open).
6. THE STALE SWEEP (43 rows) as the Law Zero standing surface; the
   fresh-set request rides the report (day ~84).
