# R1 pass 116 — the gameinfo accessor twins per-arm instruction diff: all 18 getter arms and all 18 setter arms plus both dispatch prologues token-identical across all eight modules modulo relocation — closes pass 115 §2's "trusted-by-structure" caveat at the byte level

Closes pass 115 §2's REMAINS (the per-arm caveat: "the EU/org/mainmenu/
sces/spls arms remain trusted-by-structure ... The cheap follow-up is a
per-arm instruction-diff pass across the eight copies"). Docs only, zero
tree change. Read-only over the true baselines (8/8 MATCH set).

## 1. Method

Each baseline is a MODE2/2352 framed sector image, so every module was
de-framed with tools/deframe.py first (runtime payload, VA = 0x80020000 +
payload offset — the notes' address system IS this runtime system). Per
module, from pass 115's twin map:

- the accessor heads re-verified (getter signature-exact in all eight,
  setter signature-exact in all eight — an independent re-confirmation of
  pass 115);
- both jtbls re-read (18 entries each, all 36 verified in-span — same
  re-confirmation);
- arm regions cut between consecutive jtbl targets (duplicates shared),
  the last region running to the first `jr ra` past the last arm start;
- every instruction word normalized into a relocation-independent token:
  position-independent branches kept raw; local jumps span-relative;
  lui+ori/addiu pairs with hi 0x8002 resolved through the module's own
  data (string CONTENT for the error/format strings, jtbl identity for the
  dispatch tables); config-RAM references (hi 0x8001) identical in all
  eight links; and calls resolved by psyq A0h BIOS-stub identity.

The stub rule was the load-bearing discovery: every call inside both
accessors targets a 4-word A0h thunk (`addiu t2,zero,0xA0; jr t2;
addiu t1,zero,<id>; nop`), so the callee identity IS the A0 function
number — printf = A0:3f (14 sites), strlen = A0:1b, strcpy = A0:19 (the
PARTNER_NAME pair, in pass 113's order). The thunk words are byte-identical
in all eight modules. (A naive 64-word body hash over the thunk over-captures
the neighbouring stub block and manufactures phantom "two printf variants"
across the links — the stub-id identity erases it.)

Reference: g3_jp (pass 113's per-arm decode).

## 2. Result

288 arm copies (2 accessors x 18 arms x 8 modules) + 16 prologues compared:
ZERO diffs. Every non-JP module's arm i is token-identical to g3_jp's
arm i, for both accessors, including:

- every cell offset (the s1-relative group-A/B cells, the 0x8001B26..36
  shared option halfwords, the id-12 fixed 0x800105EE read and its
  0x8001B26 fallback, the id-12 setter's s1+0x536 write that moves with
  the selector — pass 113's retail-bug candidate re-confirmed in all
  eight);
- every range check and its immediate (sltiu bounds, the andi/sltiu
  idiom, the id-3/9/13/14/17 check-free arms, the id-7 OR-in arm);
- every error string BYTE-IDENTICAL by content across the eight ("Invalid
  mission value in set_game_info()" through "Invalid PARTNER_G_NUM value
  in set_game_info()", the PARTNER NAME "Too long" string, and both
  "Invalid mode switch" defaults) with their line-number immediates
  (0xC8/0xCF/0xD6/0xE2/0xEA/0xFA/0x109/0x114/0x11B/0x122/0x131/0x139/0x140,
  0x194);
- the dispatch prologues (selector read, group-A/B base formation, sltu
  0x11 bound, jtbl dispatch) — 16/16 identical;
- the setter epilogues (per-accessor lw/jr/addiu tails) inside the last
  arm regions — identical.

Span bookkeeping (runtime VAs, cut at the first `jr ra` past the last
arm): the getter is 0x194 bytes and the setter 0x3B4 bytes in EVERY
module — the twin copies are not just equivalent per arm, they are the
same SIZE with the same internal layout (arm order, epilogue position and
padding identical), i.e. the same object code at eight link addresses.

| module | get span | set span | get arms | set arms |
|---|---|---|---|---|
| g3_jp | 80025944..80025AD8 | 80025590..80025944 | 800259A4..80025A74 | 800255F8..800258DC |
| g3_eu | 80025920..80025AB4 | 8002556C..80025920 | 80025980..80025A50 | 800255D4..800258B8 |
| g3org_jp | 800265EC..80026780 | 80026238..800265EC | 8002664C..8002671C | 800262A0..80026584 |
| g3org_eu | 80026580..80026714 | 800261CC..80026580 | 800265E0..800266B0 | 80026234..80026518 |
| mainmenu_jp | 80035A78..80035C0C | 800356C4..80035A78 | 80035AD8..80035BA8 | 8003572C..80035A10 |
| mainmenu_eu | 80035A18..80035BAC | 80035664..80035A18 | 80035A78..80035B48 | 800356CC..800359B0 |
| sces_00269 | 80024174..80024308 | 80023DC0..80024174 | 800241D4..800242A4 | 80023E28..8002410C |
| slps_00270 | 8002414C..800242E0 | 80023D98..8002414C | 800241AC..8002427C | 80023E00..800240E4 |

## 3. What this closes and what remains

CLOSES: pass 115 §2's per-arm caveat — the eight accessor copies are
per-arm byte-equivalent modulo relocation, so pass 113's full JP semantic
map (the 18-id vocabulary, every check, every retail name) now applies to
ALL EIGHT modules at the instruction level, not by structure. Also
re-confirms pass 115 §3's verified set (heads + 36 jtbls) independently.

REMAINS: nothing on this axis. The accessor family's open items are the
ones pass 113 already banked (the unnamed ids' semantics, the walk's id-8
read vs the seq module, the config RAM's provenance) — none of them is a
twin-verification question any more.

## 4. Verified vs inferred

VERIFIED (byte-level, true baselines 8/8 MATCH): the eight de-framed
payloads' accessor heads, 36 jtbls (18/18 in-span each), all 288 arm
regions and 16 prologues token-equal to g3_jp; the A0h stub identities
(printf 0x3F, strlen 0x1B, strcpy 0x19) byte-identical across the eight;
the error/format strings content-identical across the eight; the uniform
0x194/0x3B4 accessor sizes.

INFERRED (labeled): nothing new — the arm SEMANTICS remain pass 113's
(retail names are facts; the field glosses are reading).

Tool: scripts/arm_diff_gameinfo.py banked in the sandbox (read-only over
baselines/, depends on tools/deframe.py; NOT committed — docs-only pass,
re-derivable from §1).
