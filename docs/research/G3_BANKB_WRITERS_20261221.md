# R1 pass 128 — bank B's writer census closes pass 125's open (c): the
# ONLY compositions of bank-B addresses in any module are the gameinfo
# family's six flag-gated entry arms (two branch-target stubs on the
# pre-loaded register, three branch-target fragments with their own
# lui-pair, one fused delay-slot ori — the lui-pair census's blind spot
# banked), no extended-cell lui-pairs exist anywhere, and with the flag
# permanently zero bank B is never seeded, never written, never read

Closes pass 125's remaining open (c) ("bank B's actual retail content —
who writes 0x800105F0+, if anyone"). All addresses RUNTIME. Docs only,
zero tree change. Byte evidence: all eight payloads
(`scripts/pass128_bankb_writers.py`, banked) + the carved rows in
`asm/g3_jp/nonmatchings/func_80022AFC.s`.

Sanity at open: baselines 8/8 MATCH; disc links 404 (EU+JP, day ~46).

## 1. The composition census — 10 lui-pair sites per module, uniform

Every module composes exactly **6 x bank A (0x800100B8) + 4 x bank B
(0x800105F0)** via lui-pairs, and NOTHING else in the
[0x800105EC, 0x80010B28) span (no 0x800105EE/0x80010B24/26 extended-cell
compositions — the id-12 fixed read rides the flag-read lui as
`lh 0x5EE(reg)` offset form, which is why no pair exists). All ten sites
carry the flag gate within 12 instructions (`lh D_80010000` + conditional),
including the fused-shape site (section 2). The per-entry pairing in
g3_jp: bank-A compose at X with the bank-B compose at X+0x0C for the
three continuation entries (0x800260A4/0x800260B0, 0x80026170/0x8002617C,
0x800261E0/0x800261EC), the fused pair at 0x80025EA0/0x80025EA8 (the
func_80025E60 entry), and the two stub-form entries (func_80025590 at
0x800255B4, func_80025944 at 0x80025960).

## 2. The three bank-B compose shapes (the lui-pair census's blind spot)

The bare `ori 0x5F0` census (op 0xD, imm 0x05F0 — 6 sites per module,
address order preserved across all eight) reveals the shapes the
lui-pair scan cannot see:

- **Branch-target stub, pre-loaded register (2 per module):** g3_jp
  0x800255C0 (`ori s1, s1, 0x5F0`, set_game_info's bnez target — s1 was
  pre-loaded 0x80010000 by the flag-read compose) and 0x8002596C
  (`ori v1, v1, 0x5F0`, get_game_info's bnez target). Each falls through
  into the common body (func_800255C4 / func_80025970).
- **Branch-target fragment with its own lui-pair (3 per module):**
  g3_jp 0x800260B0/B4, 0x8002617C/80, 0x800261EC/F0 — the continuations
  func_800260B0/2617C/261EC each re-compose `lui v1, 0x8001 / ori v1,
  0x5F0` inside the fragment.
- **Fused delay-slot compose (1 per module):** g3_jp 0x80025EA0/08 (the
  func_80025E60 entry): `lui v1, 0x8001` (the bank-B hi pre-load) +
  `bnez v0 -> func_80025EB4` + **`ori v1, v1, 0x5F0` riding the bnez's
  DELAY SLOT (executes unconditionally)**, then the fall-through
  re-composes bank A (`lui v1` / `ori v1, 0xB8`) — the branch target
  skips the bank-A re-ori, so flag=0 leaves v1 = bank A and flag!=0
  leaves v1 = bank B with ONE compose per path.

Total: **6 bank-B composes per module = one per family entry** (the six
setter/getter entries), every one behind the flag select.

## 3. The verdict — bank B is dead-selected, dead-written, dead-read

- The ONLY code in any module that can address bank B is the gameinfo
  family's six entry arms, all gated on `lh D_80010000; bnez`.
- The flag's sole writer is the band initializer's zero store (pass
  124's byte-fact; re-verified: no nonzero writer exists in any form).
- Therefore the bnez arms never execute: **bank B (0x800105F0..0x80010B27)
  is never seeded, never written, never read in retail** — its content
  is undefined below-image scratch, and the bank-B-storing arms are
  unreachable state exactly like the flag itself. This closes pass
  125's open (c) dead-consistent with the permanent-zero flag verdict
  and pass 124's save/restore-pair reading (the scheme degrades to
  bank-A-only; the intended flip-writer is absent from every revision).

## 4. Verified vs inferred; remaining opens

VERIFIED (byte-level, all eight): the 10-site lui-pair census uniformity;
the zero extended-cell compositions; the ori-0x5F0 census (6 per module,
the same three-shape split everywhere); the gate presence per site; the
fused shape's words; the fall-through targets of the stubs.

INFERRED (labeled): the "never read" phrasing covers the offset-form
reads THROUGH the family's composed base register — a direct bank-B
read with an independent compose does not exist (that is the census
fact); the id-12 fixed read (0x800105EE) is a bank-A-edge cell read
ungated (it does not move with the selector — pass 113's asymmetry,
unchanged here).

REMAINING OPENS: pass 125's (a) CLOSED by pass 127, (b) the entry-t0
runtime value (PCSX-Redux per RUNTIME.md), (d) the eight
[gp+X]/[gp+X+4] cells' identity; pass 127's (d) who fills the
D_80010E06/E08 mailbox; the 17 jtbl_80020480 handlers' per-id
semantics (pass 124's other open).

## Errata

- pass 124's "the bank-B arms are the tiny ori fragments
  (func_800255C0 ori 0x5F0, func_8002596C, func_800260B0, func_8002617C,
  func_800261EC — each 4-8 bytes)" — the five fragments are TWO stubs
  (pre-loaded register, 4 bytes) + THREE own-lui-pair fragments (8
  bytes), and the SIXTH bank-B compose is not a fragment at all but the
  fused delay-slot ori at 0x80025EA8 (the func_80025E60 entry); the
  fragment list was also missing the set_game_info entry's pairing.
