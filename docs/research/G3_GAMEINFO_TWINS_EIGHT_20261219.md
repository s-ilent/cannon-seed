# R1 pass 115 — the gameinfo accessor twins across all eight modules: get_game_info/set_game_info located and structurally verified in every link (head signature, two-base formation, full 18-entry dispatch tables span-valid) — closes pass 113's "setter twins in EU/org" open at the pass-79 twin standard, upgraded to a full jtbl walk per module

Closes pass 113 §4's first open ("the setter twins in EU/org — JP
0x80025590's counterparts; the getter twins banked pass 112") and
extends pass 79 §7's EU-twin verification (which rested on the shared
base-selection sequence + getter jtbl only, "the setter arms were not
re-walked") to ALL EIGHT modules with the setter included. Docs only,
zero tree change. Byte-verified against the true baselines 8/8 MATCH.

## 1. The twin map

Method: byte-signature search over each true image for the accessor
heads (getter `27BDFFE8 AFBF0014 AFB00010 3C058001 84A20000 00000000
14400003 3C038001`; setter `27BDFFE0 AFBF0018 AFB10014 AFB00010
00A08021 3C058001 84A20000 00000000 14400003 3C118001` — the identical
prologues, selector read `lh (0x8001)`, bnez + lui of the base
register), then per module: the two-base formation words (`ori v1,
0xB8` / `ori v1, 0x5F0` — group A / group B of pass 79's record
array) verified present in the head window, and BOTH dispatch tables
walked: 18 entries each, every entry resolving inside its accessor's
span.

| module | get_game_info | set_game_info | getter jtbl | setter jtbl |
|---|---|---|---|---|
| g3_jp | 0x80025944 | 0x80025590 | 0x80020480 | 0x80020408 |
| g3_eu | 0x80025920 | 0x8002556C | 0x80020498 | 0x80020420 |
| g3org_jp | 0x800265EC | 0x80026238 | 0x80020480 | 0x80020408 |
| g3org_eu | 0x80026580 | 0x800261CC | 0x80020498 | 0x80020420 |
| mainmenu_jp | 0x80035A78 | 0x800356C4 | 0x800215D0 | 0x80021558 |
| mainmenu_eu | 0x80035A18 | 0x80035664 | 0x800215B0 | 0x80021538 |
| sces_00269 | 0x80024174 | 0x80023DC0 | 0x80020398 | 0x80020320 |
| slps_00270 | 0x8002414C | 0x80023D98 | 0x8002038C | 0x80020314 |

All eight: signature MATCH, both base words present, getter jtbl 18/18
entries inside the getter span, setter jtbl 18/18 inside the setter
span. The g3_eu shift is uniform -0x24 for the accessor pair (matching
pass 114's initializer shift, init 0x80025284 vs JP 0x800252A8); the
org_jp link keeps the JP jtbl ADDRESSES (0x80020480/0x80020408 — its
data layout below 0x80020500 matches g3_jp's), while org_eu uses the
EU tables (0x80020498/0x80020420, JP +0x18). mainmenu/sces/spls carry
their own table addresses. slps_00270's tables sit at JP-0xC
(0x8002038C/0x80020314).

## 2. What this closes and what remains

CLOSES: pass 113 §4's "the setter twins in EU/org" (the twins exist at
banked addresses with the same structure — every module links its own
copy of gameinfo.c's accessor pair with the same 18-id dispatch and
the same group-A/B base formation). Pass 79 §7's getter-only twin
verification is superseded for the setter (its jtbl now walked) and
extended to the six modules pass 79 did not cover.

REMAINS (the depth line): pass 79 §7's per-arm caveat inverts here —
the dispatch STRUCTURE is verified in all eight, but the per-arm
field/check equivalence (each of the 18 arms byte-equal to pass 113's
JP map) was verified for g3_jp only (pass 113). The EU/org/mainmenu/
sces/spls arms remain trusted-by-structure (identical head, identical
table sizes, entries inside spans), not per-arm-diffed. The cheap
follow-up is a per-arm instruction-diff pass across the eight copies.

The sces/spls getter/setter now complete the boot modules' accessor
map: the boot builds read AND write the same 18-id vocabulary at cold
boot (pass 79 §4's init chain, pass 113's boot-band words, and now the
accessors themselves located).

## 3. Verified vs inferred

VERIFIED (byte-level, true baselines 8/8 MATCH): all eight getter/
setter addresses (signature-exact heads); the two-base ori words in
every head; the 36 jtbls (2 per module) at the banked addresses with
18/18 span-valid entries each.

INFERRED (labeled): per-arm equivalence beyond g3_jp (structure-level
evidence only, see §2).
