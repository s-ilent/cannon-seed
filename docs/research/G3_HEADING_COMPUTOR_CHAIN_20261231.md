# G3 the heading computor chain (pass 161, 2026-12-31)

Window cron-agent-loop-202612310610 (job 540513 fire 79, second item).
Closes pass 160's Next (1): *func_800334FC (the mover) + the D_800B8E68/
E78 pair + the D_801788F4/F6 globals*.

HEADLINE: **func_800334FC is NOT a mover — it is THE HEADING COMPUTOR:
given the s16 delta triple (dx, dy, dz) it writes the global pair
D_800B8E78 = the XZ heading (the pass-155 octant atan2 func_8003184C
over dx/dz) and D_800B8E68 = the pitch (the (2·dy·sin)>>16 term fed back
through func_8003184C with the +0x8000 flip below −0x4000, selected by
the |sin| > 0x5A81 (sin 45°) window test; the pure-vertical case
dx == dz == 0 writes E78 = 0 and E68 = ±0x4000). Every consumer in the
band reads this pair back to aim: the slot-0x60 per-tick movement
(func_80033898 → f78/f7A), the diff/accumulator consumer func_800342B8
(the f72/f74 sign-cancellation), the direct facing store func_80036700
(f10/f12), and the third reader band func_80036C24. The D_801788F4/F6
pair — the 0x60 band's f24&3 mode alternatives — is written ONLY by the
slot-0x14 heading computor func_8003BA50 (a 4-byte sll stub falling
through into it), the same atan2+sincos shape with its own pitch
derivation over the D_80178900/902 sincos halves.**

## 1. func_800334FC(dx, dy, dz) — the heading computor

- s0 = s16(a2) (dz), s1 = s16(a0) (dx), s2 = s16(a1) (dy).
- **The pure-vertical arm** (bnez s0 / bnez s1 both fall): D_800B8E78 =
  0; D_800B8E68 = +0x4000 if bgez s2, else −0x4000 — straight up/down.
- **The main path**: jal func_8003184C(s1 = dx, s0 = dz) (the pass-155
  octant atan2) → `sh v0 → D_800B8E78` = THE XZ HEADING; the s16
  round-trip then jal func_80031594 (the packed sincos) → a3.
- **The sin-45 window**: `addiu a0, a0, 0x5A81; ori v0, 0xB501; sltu v0,
  v0, a0; bnez → func_800335B4` — |sin| > sin 45° branches; the fall
  keeps v1 = s16(a3) = the sin and converges into 800335B4 anyway (a1 =
  dx on both paths — the branch delay's `addu a1, s0` is dead).
- **The pitch**: mult s2, v1 (dy × sin) → mflo → `a0 += a0` → sra 16 →
  jal func_8003184C → s16; v1 = a0 + 0x4000; if (a0 < −0x4000) a0 +=
  0x8000 (the ±90° flip); `sh a0 → D_800B8E68` = THE PITCH.

## 2. The consumers (the aim chain)

- func_80033898 (the slot-0x60 per-tick movement, pass 160 fact V): the
  delta triple → jal func_800334FC → f78 = lhu D_800B8E68, f7A = lhu
  D_800B8E78 — the object's facing = its movement direction.
- func_80033314 (the NEGATED-field heading: `negu` over lh +6/+A/+E)
  j func_80033380; func_8003334C (THE TOWARD-ANCHOR heading: lhu
  D_801788CC/D0/D4 − lh +4/+8/+C) falls through into func_80033380;
  func_80033380 = the s16 triple → jal func_800334FC.
- func_800342B8 (the tail-j target of the 80034260 band): the heading of
  the delta triple, then the diffs a3 = E78 − f7A, a0 = E68 − f78 vs the
  object's f72/f74 accumulators with the sign-cancellation zeroing (f72
  XOR pitchdiff < 0 → f72 = 0; f74 XOR headingdiff < 0 → f74 = 0) — a
  "reset the accumulation when the aim flips" pattern.
- func_80036700 (the tail-j target of the func_80036630 band): the
  delta triple → jal func_800334FC → f10/f12 = E68/E78 (the direct
  facing store). func_80036C24's band = the third reader (80036C98/
  80036CA0).

## 3. The slot-0x14 angle block

- func_8003BA4C = the 4-byte `sll`-only carve stub FALLING THROUGH into
  func_8003BA50 (the 80037B90/0x80037B98 carve pattern again).
- func_8003BA50 = the same computor shape for the slot-0x14 band: jal
  func_8003184C(s0, s1) → **D_801788F6 = the XZ heading**; jal
  func_80031594 → sw → D_80178900; the pitch = (lh D_80178900 × s0 + lh
  D_80178902 × s1)×2>>16 → **D_801788F2**; jal func_8003184C(s2-derived)
  → **D_801788F4**; jal func_80031594 → **D_801788FC**.
- **The writer census**: D_801788F4/F6 have exactly ONE store each across
  the band (8003BAD8/8003BA6C) — the func_800338E8 f24&3 modes 1/3
  (pass 160 fact V) read the slot-0x14 band's freshly computed aim.

## 4. The stub

func_80032584 = the bare jr/nop stub — the func_80031DF8 second-lane arm
(pass 160 fact K) does nothing beyond setting s2 = 1.

## 5. Next

1. func_800342B8's caller band (func_80034260) + the f72/f74 accumulator
   consumers (who integrates them).
2. func_80036630/366A4/36C24 bands — the facing-store callers (which
   tick classes drive them).
3. func_80031E78 + func_80031F5C's full body (pass 160 Next (2), open) +
   the 0x80092224/0x800939F4 lists.
4. func_80032584's caller semantics + D_800B8D70/D_800B8E90 (pass 160
   Next (3), open — the pass-156 mode-timeline close).
5. The slot-0x13/0x14 ticks (func_8003B2D4/func_8003B574) + the
   live-census cross-check (pass 160 Next (4), open).
6. THE STALE SWEEP (43 rows) as the Law Zero standing surface; the
   fresh-set request rides the report (day ~85).
