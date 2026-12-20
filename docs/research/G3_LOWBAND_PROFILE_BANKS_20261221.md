# R1 pass 124 — the low-band profile banks: the bank-select flag's only
# writer is the band initializer's zero store (flag permanently 0 in
# retail, bank B never selected), the reduced setter's bank pair is
# D_800100B8 / D_800105F0 in ALL EIGHT modules, and the dispatch head's
# 35 call sites

Advances fire 52's Next (1) remainder — "the reduced-setter pair's two
record banks + the 0x80010000 flag's writer" (the mainmenu
profile-writer fleet stays open). All addresses RUNTIME. Docs only,
zero tree change. Byte evidence: g3_jp unless stated. Method: the
low-band lui-pair census (the pass-122 sweep with the `cand >= BASE`
filter RELAXED — the tool's BASE guard excludes everything below the
0x80020000 load base, which is exactly where this band lives;
`scripts/pass123_walkcells.py` carries the unfiltered channels) + the
.s bodies from `asm/g3_jp/nonmatchings/func_80022AFC.s`.

Sanity at open: baselines 8/8 MATCH; the band census reproduced 7/6/4
site counts.

## 1. The low band lives BELOW the load base — in all eight modules

All eight PS-X EXE headers load at 0x80020000 (header +0x18 re-read per
baseline), so the 0x80010000-0x80010xxx band sits BELOW the loaded
image — it survives module swaps and is the game's persistent config
scratch. The band's reference census is revision-INVARIANT: exactly
7 lui-pair sites for D_80010000, 6 for D_800100B8, 4 for D_800105F0 in
EVERY payload (g3_jp/g3_eu/g3org_jp/g3org_eu/mainmenu_jp/mainmenu_eu/
sces_00269/slps_00270), and **zero compositions anywhere for
0x800101B8** — the fire-52 worklog's bank address was a typo; bank A is
D_800100B8 (corrected here and in the erratum below).

## 2. D_80010000 = the bank-select flag; its ONLY writer is the band
## initializer's zero store

The seven flag sites (g3_jp; identical count everywhere):
- THE ONE WRITE: `sh $zero → D_80010000` at 0x800252AC, the head of
  func_800252A8 — the LOW-BAND INITIALIZER (its continuation
  func_80025300 seeds the band: D_80010002 = 0, D_80010004 = 0,
  D_80010006 = −1, then the register family 0/1/2/3/5/0x7F/0x2D/
  ±0x64 for the 0x80010008+ fields and the 0x80010032 pointer; the
  same seed vocabulary as the config initializer family).
- SIX READS (`lh`), each the bank-select preamble of one setter entry:
  0x800255A8 (func_80025590), 0x80025954 (func_80025944), 0x80025E9C
  (func_80025E60), 0x80026094 (func_80026090), 0x80026160
  (func_8002615C), 0x800261D0 (func_800261CC).

NO nonzero writer exists in any form: the flag is PERMANENTLY 0 in
retail g3_jp — **bank A is always selected; bank B is dead-selected**.
The pass-122 census's `cand >= BASE` filter is why this band was
invisible to the earlier sweeps (the write site 0x800252AC was never
in a scan; the pass-121 setter census saw only the bank-agnostic
dispatch heads).

## 3. The bank pair: A = D_800100B8, B = D_800105F0 (0x538 apart)

Every setter entry composes its bank pointer from the flag:
`lh D_80010000; bnez → <bank-B arm>; <bank-A compose 0x800100B8>;
j <common handler>` — the bank-B arms are the tiny ori fragments
(func_800255C0 `ori $s1, 0x5F0`, func_8002596C, func_800260B0,
func_8002617C, func_800261EC — each 4-8 bytes: the same register
re-based to 0x800105F0). The common handlers then index the ACTIVE
bank: records at stride 0x20 (`sll $v0, $a1, 5` at func_800260B8's
dispatch), the 4-word record copy at func_80026184 (`lw 0/4/8/0xC
from $a3`), and the +0x514 sub-structure tail (func_800261F4:
`addiu $v0, $v0, 0x514` — bank+0x514).

## 4. The reduced setter's shape: dispatch head func_80025944 (bound
## 0x11, jtbl_80020480) and the second entry func_80025590

- func_80025944: sign-extends the id, `sltu 0x11 < id → error tail
  func_80025AAC` (the return −1 family), else `jtbl_80020480[id*4]`
  — the per-id handler jump table (17 entries, ids 0..0x11). 35 call
  sites: TEN raw-word jals from the executed-blob band
  (0x800227A4/27A8/27AC..27CC/2878/2888/28B8/28D0/2950/2A0C/2A40 —
  the blob is the config system's own program) + 25 across the code:
  the walk band (func_80022B6C ×2, 22BBC, 22CB0 ×2, 22F24, 232D0,
  234D4, 2375C, 244B0, 2451C), the apply region (func_80026268 ×2,
  26354, 263F4), and the menu band (func_8002E974, 2F224, 30F14,
  4053C, 44738, 448E0, 45BCC, 46830, 46DEC ×2).
- func_80025590(a0, a1): the same bound (`ori 0x11` then the sltu at
  the func_800255C4 continuation), bank select, then its own body —
  9 call sites (3 blob: 0x80022A98/2AA8/2AD0 + func_80022B6C, 22CB0
  ×2, and the menu's func_80046220/46298 ×2).
- func_80025E60/26090/261CC read the flag with 0 jal callers: they are
  fall-through continuations of the same two real functions' bodies
  (the spimdisasm fragment split, the armer's pattern again); their
  bank-B arms are the 260B0/2617C/261EC fragments.

## 5. Verified vs inferred; remaining opens

VERIFIED: the 7/6/4 census in all eight payloads; the zero 0x800101B8
count everywhere; the flag's sole writer and its position in the band
initializer; the six reader preambles' bank compositions (both arms,
all forms); the stride-0x20 record indexing and the 4-word copy; the
bound-0x11 sltu shapes and the jtbl dispatch; the caller lists above.

INFERRED (labeled): the two banks being a save/restore pair (the
flag-select mechanism is verified; the intended flip-writer is absent
from every revision — the scheme degrades to bank-A-only in retail);
"persistent across module swaps" (the band is below every module's
load base — the persistence is structural, not observed).

REMAINING OPENS: the 17 jtbl_80020480 handlers' per-id semantics (the
record fields each id writes); the bank records' field map (what the
0x20-stride records hold — presumably the calibration profiles the
menu writes); the mainmenu profile-writer fleet's per-site value
sources (fire 52's other remainder, untouched this pass); the low-band
initializer's full seed program (func_80025300..25300+0xA4's field
map); whether the executed blob's ten calls encode the config system's
own write schedule.

## Errata

- fire 52's Next record ("the reduced-setter pair's two record banks
  (0x800101B8/0x800105F0)") → bank A is **D_800100B8**; 0x800101B8 has
  zero compositions in all eight payloads (typo, propagated to
  fire 53's Next list).
- pass 122/121 census method note: the sweep tools' `cand >= BASE`
  filter makes every below-base address invisible; the low band needs
  the relaxed channel (banked here; pass123_walkcells.py carries it).
