# R1 pass 143 — THE BELOW-IMAGE PROTOCOL: the 0x80010E00 band is
# per-module shared staging reused across the eight modules; the boot's
# pair-record mirror cluster is a complete program-level twin of pass
# 132's accessor fleet and is ENTRY-LESS in retail; the jp staging +
# stdio-dump cluster (\GOURB\%s%d.DAT;1 -> 0x80010E00, LOAD_C_GUNNER,
# BISLPS-00270-named dump files, the PC* reader) is ENTRY-LESS in BOTH
# regions; the jp resource chain (gp+0x54) is entry-less while eu's is
# init-wired — the jp/eu mirror-swap map closes fire 63's Next (1) and
# (2) and leaves the jp theater-bank fill open with a new lead

Follows pass 142.  Closes fire 63's Next (1) — "WHO fills jp's record
banks — the boot's func_800248C8.s consumer span + the 0x80010E00 ->
bank copy question" — and Next (2) — "the jp resource chain's
reachability + func_80023100's reference form".  Both close by
REFUTING their premises while replacing them with the real structure.

Banked tool: scripts/pass143_below_image_protocol.py (read-only, exit
0; every fact asserts the exact address+encoding pair from the tracked
.s files — 271 facts across tags A..F: the boot mirror cluster byte
map, the boot reachability census, the slps_00270 mirror, the jp
staging/dump cluster, the jp+eu entry-less census, the gp+0x54 chain,
the TMD walkers, the cross-module getter twins).

## 1. HEADLINE: there is no copy chain because the band IS the shared
   scratch — each module stages its own files into it

The question "who copies 0x80010E00 into jp's record banks" assumed a
cross-module copy step.  The tree says otherwise:

- The band at 0x80010E00..0x800163A0 is BELOW-IMAGE for all eight
  modules (every target's t_addr = 0x80020000, boots included —
  config/splat.sces_00269.yaml and splat.slps_00270.yaml both pin vram
  0x80020000).  It survives module transitions and is reused.
- The BOOT carries the byte-twin of the game's GOURB staging loader:
  sces_00269 func_8002D814 (@8002D814) is the same function shape as
  g3org_jp's func_80025380 — func_800252B0() as the base getter,
  CdSearchFile(&CdlFILE@sp+0x18, name), size = fp+0x4
  (@8002D844 `lw s0, 0x1C(sp)`), and the SAME COMPILER IDIOM that
  captured the destination in pass 142: the delay slot of
  `jal CdSearchFile` (@8002D838 `addu s1, v0`) captures the GETTER'S
  RETURN (0x80010E00) before CdSearchFile runs, and that s1 is the
  CdRead destination.
- The BOOT carries the consumer twin too: func_800272A0.s @80029184
  `jal func_80029FE0` with a3 = func_800252B0() — the same
  "register the object against the staged block" shape as the game's
  func_8002D2B4 chain.
- The game's own loader func_80025380 does the same thing
  (pass 142's finding, re-verified here through the delay-slot
  mechanics).

So the band is written by whichever module is running, for that
module's own use.  Nothing copies it anywhere; "staging -> banks" is
not a dataflow that exists.

## 2. The boot's pair-record mirror cluster: pass 132's four programs,
   compiled again in the boot

sces_00269's func_800248C8.s carries a complete second copy of the
pair-arena protocol the game modules run (pass 130-132's mailbox +
pair band).  The boot copy at 0x800252B0..0x80025B78:

- Getters: func_800252B0 = lui/ori 0x80010E00; func_800252BC = lui/ori
  0x80013200 (the preset-record base).  An initializer clears the
  mailbox cell first: @800252D0/D4 `sh zero -> D_80010E00`.
- The freshener twin func_80025580 (+ its spliced loop fragment
  func_800255FC): gate lh D_8006677C (the boot's entry-gate cell,
  pass 132's "entry gate ... ZERO carved writers, OPEN" — the writer
  is behind the handoff, see §7); E08 = func_8002444C(0x11, E06) with
  the result stored to D_80010E08 (byte-for-byte the game-side
  func_80045C20 freshener shape: E08 = get_player_info(0x11, lh E06));
  on E04 == 2 it recomputes E02 via func_8002552C(-1) +
  func_80024174(0) (the mode-computer twins) and runs the TEN-STEP
  record walk: s2 = func_800258E8(cursor, 0x80010E00) (the resolver),
  then per step func_80025980(cursor, hw0, hw1) + func_80025B08(cursor, 1),
  bounded by `slti v0, v0, 0xA` — the game-side freshener's 10-loop
  from pass 132, cursor advancing +2/step.
- The resolver func_800258E8: a0 halved, *4, +0xA (the pair band
  offset); the (-1, -1) free sentinel double-check; lh 0x6(a1) = the
  E06 slot; the per-slot word cache D_80068F9C refreshed via
  swl/swr at D_80068F9F (pass 131's 4-entry cache, boot twin).
- The writer func_80025980: pair at 0x80010E0A + (cursor/2)*4 —
  `sh a1, 0x0(a0)` / `sh a2, 0x2(a0)`, the pass-132 WRITER twin.
- The reader func_800259B0 + func_80025A08: pair probe, then the
  presence bit via `lbu v0, 0x5306(v0)` / `srav` / `andi 0x1` — the
  bit band base 0x80010E00 + 0x5306 = 0x80016106, byte cursor/8, bit
  cursor%8 — the pass-132 READER twin with the identical +0x5306
  constant.
- The search machine func_80025A34 (+ func_80025AA8): own cursor cell
  D_800660A0 (lh/sh), the pass-132 SEARCH MACHINE twin ("own cursor,
  2 reads + 1 write exactly inside the machine").
- The advance func_80025B08: `sh a0, 0x48($gp)` (the allocation
  cursor write-back) then, when the flag arg is 1, the COMMIT twin:
  `lbu a0, 0x5306(v1)` / `ori v0, 1` / `sllv v0, v0, a1` / `or` /
  `sb a0, 0x5306(v1)` — the game-side func_800461A8 commit
  (lbu 0x5306 + sb-or) byte-for-byte.
- The reader/commit cluster func_80025658..func_80025818: the E04==3
  path; base select — a1 != 0 -> 0x80010E00, a1 == 0 ->
  func_800252BC() = 0x80013200; the record flag (hw2) == 1/3 gates;
  the 5311-capacity overflow guard twice (`lhu D_80066704`, `srl 1`,
  `slti 0x14BF`, printf at "line" 0xFF and 0x149 — D_80066704 = the
  boot's write-side cursor twin of the game's D_800AC16C); the output
  record writes {hw0, hw1, flag} into the a0 array (`sh 0(s1)`,
  `sh 2(s1)`, `sh 4(s1)`); the FIVE-CELL cursor family exactly as
  pass 132's census: gp+0x44 and gp+0x46 (the per-pass counters
  reloaded from gp+0x4C), gp+0x48 (the allocation cursor), gp+0x4A
  (the countdown reloaded to 0x3C = 60), gp+0x4C (the toggle cell).
- A second freshener region at 0x80025834: gate lh D_80066564; the
  same E04==2 + E06 checks; the same 5311 guard + overflow printf
  (0x149); the same writer + advance calls.
- A preset-record initializer region @0x80025450-0x80025488: writes
  E04, clears E02, func_80024308(0x11), then func_800252BC() = the
  preset base 0x80013200 and seeds its fields (lh 0x6/0x8, sh 0x4,
  sh 0x2).

The five-cell family, the capacity, the bit band, the slot cache, the
sentinels — every constant matches pass 132's game-side census.  The
boot ships the whole protocol a second time.

## 3. Boot reachability: the mirror cluster is ENTRY-LESS, the getters
   are not

Census over all of asm/sces_00269 (jal/j + .word forms):

- func_80025580, func_800255FC, func_80025658, func_80025834: ZERO
  jal/j references anywhere in the module.  The boot's freshener,
  10-loop, and reader/commit cluster are dead weight in retail — the
  boot does not run the record protocol.
- The getters stay live outside the cluster: func_800252B0 has
  exactly 3 call sites (func_800272A0.s @80029170/@80029278,
  func_8002C5E4.s @8002D824); func_800252BC has 2 (@800256A4 in
  cluster, @80025468 in the preset initializer region).
- The live getter callers ARE the staging family (§1): the boot's
  loader twin and consumer twin.  That is the boot's entire retail
  use of the below-image band: stage a file into it, hand the base to
  the object registry.

So the answer to "the boot's func_800248C8.s consumer span" is: the
span is the mirror cluster, it is complete, constant-for-constant
identical to the game's protocol — and it is not reachable.  The
"D_800AC40C has zero carved writers, behind the handoff" open from
pass 136 does NOT resolve to the boot: the boot's writer copy is as
dead as the game's reader was live.

## 4. The slps_00270 mirror: same cluster, shifted, getters inlined

The JP boot splits into the shared asm/nonmatchings/ tree and carries
the same cluster at the same function shapes shifted -0x28: the
getters inlined at 0x80025288/0x80025294 (lui/ori pairs), the
initializer at 0x800252AC (`sh zero -> D_80010E00`), the 10-loop
setup at 0x800255B0, and the 0x14BF capacity guard vocabulary (6
sites).  The boots are revision-uniform in the protocol family.

## 5. The jp staging + stdio-dump cluster: what it does

The unit g3org_jp func_80023100.s (132 KB carve) opens with:

- func_80023100: func_80031244(); if func_800265EC(0x11) == 1 then
  func_8002A664() — the accessor getter slot 0x11 (the same slot the
  boot's freshener reads).
- func_800232C4: s0 = func_800265EC(0x2) (the name token); v1 =
  lw 0x18($gp) (the mode cell); the ladder over v1 (== 2, < 3, == 4)
  picks a3 in {1, 2, 3} — the %d half of the filename (the pass-142
  addendum's "a3 stale at the call site" residue is this ladder: a3
  is SET here, the stale case was the other call site).
- func_80023330: func_800454D8(D_800DA548, D_80020098, s1) — the
  sprintf family builds "\GOURB\%s%d.DAT;1" with a3 as %d — then
  func_80025318(D_800DA548) stages the file into 0x80010E00 (the
  retry wrapper func_80025334 loops the loader func_80025380 with the
  0xFFFFFFF counter and printf's D_80020128 = "LOAD_C_GUNNER:fault!"
  on exhaustion).
- The fallback func_80023360: strcmp(s1, D_800B7FF0) (the registered
  name cell), func_80027A14, func_8002BED4(-1, slot, 4, &outs), then
  func_8002C1C8 — the dump-consumer wrapper.
- The success path func_800233F4: func_80042E70(0, -1) reset,
  func_80026238(3, -1) (clear slot 3), func_80026238(4, D_800B7FF8)
  (register the name cell in slot 4 — the pass-142 addendum's
  registry pair), then `j func_80023450` — INTO the PC* reader.
- func_80023450: PCopen(func_80042DEC() /* 0x80010E00 as the name */,
  1), PClseek(fd, 0, 0) (the size probe), func_8004638C(fd, size,
  0x559E), PCclose — the psyq PC-dev file API reading the staged
  block back.
- The dump writers func_8002D8D8/func_8002D9D0 (in func_8002AF84.s):
  func_8002DD58 (the registry slot), func_8002DE08 (the seal), then
  the filename gets its slot digits patched in ('0' + (slot>>4)&0xF
  at name[2], '0' + slot&0xF at name[3]), open(name, 2),
  lseek(fd, 0x200, 0), write(fd, staged_base, size), close — the
  staged GOURB block is written OUT to a file.  The name prefix is
  D_80020A20 = "BISLPS-00270" — the JP DISC CATALOG ID.  The dump
  family names its output files after the retail disc.
- The size selector func_8002D1D8/func_8002D2B4 (twins differing only
  in the final call): strcat(sp+0x10, gp+0xF0 word + gp+0xF4 half),
  strcat(D_80020A20), strcat(s1); size = 0x559E (21950) by default,
  0xB38 (2872) when the mode arg is 2 or 3; rounded up to 128
  (addiu 0x7F / sra 7 / sll 7 / +0x80); then the writer with
  (object, name, staged_base, size).

## 6. Reachability: the cluster is ENTRY-LESS in BOTH regions

- jp: func_80023100, func_800232C4, func_80023330, func_80023360,
  func_8002C258, func_8002C1C8, func_8002D1D8, func_8002D2B4,
  func_8002D8D8, func_8002D9D0, func_80023450, func_80025318 — all
  twelve have ZERO jal/j references from outside the staging/dump/
  resource units (func_80023100.s, func_800250FC.s,
  func_8002AF84.s).  The cluster is internally connected (the edges
  banked: 800232D4 beqz -> 23360, 800232E8 bnez -> 23330,
  80023350 jal -> 80025318, 800233C0 jal -> 8002C1C8,
  80023424 j -> 80023450, 8002C238/8002C340 -> the wrappers,
  8002D28C/8002D368 -> the writers) but nothing outside reaches in.
- eu: the SAME code exists at the SAME VAs, carved into
  func_80022E2C.s: the sprintf site @80023350 references eu's fmt
  twin D_800200AC, the fault string exists (D_80020140 =
  "LOAD_C_GUNNER:fault!\n"), and the eu twins func_80023100 /
  func_800232C0 / func_8002331C / func_80023348 likewise have ZERO
  external references.  The pass-142 note "LOAD_C_GUNNER:fault! =
  jp-only staging" is REFINED: the family exists in both regions and
  is entry-less in both; the jp-only reading holds only in the vacuous
  sense that nothing references it anywhere.
- The dev-capture reading: a staging + stdio dump + PC* read-back
  family that is unreachable in retail is the classic shipped-debug
  shape.  It was wired to run under a dev build (the PC* layer and
  the BISLPS-named dump files only make sense on a dev station); the
  retail link never generated a caller.

## 7. The jp resource chain (gp+0x54): entry-less, eu init-wired

- The loader func_8002518C (jp): frees the old block (jal free),
  CdSearchFile, size = fp+0x4, ceil(/2048) (+1 sector if inexact),
  malloc(0x65800) (lui 0x60000>>16 delay + ori 0x5800), sw v0 ->
  0x54($gp) — THE ONLY gp+0x54 WRITER in g3org_jp — memset(block, 0,
  0x65800), CdlSeekL(0x15, fp, 0) retry, sync == 2,
  CdRead(sectors, block, 0x80), drain, return the block.
- The retry wrapper func_80025140 (+ func_80025124's counter head,
  D_800200F4 = "FLOAD:fault!\n"): ZERO callers.  The whole chain is
  entry-less in jp.
- The resolver func_800252D4(idx): block = lw 0x54($gp); pointer =
  block[idx] (lw), rounded to 4; returns the resource base.  It HAS
  three live call sites — the TMD walkers (§8).
- The texture builder func_8002549C: func_800252D4(a0) -> D_800B89B0
  (the tpage cell), func_80030658, GetTPage, and a 0x20-stride walk
  over D_800DA568 (the template array) — ZERO references.  The
  pass-141/142 "dead builder" status re-verified.
- eu's mirror IS wired: the eu init func_80022E2C calls the retry
  wrapper func_8002513C three times (@80022E90/80022EBC/80022EF4) and
  the builder func_800254B4 (@80022E98); the eu loader mallocs
  0x66000 (memset @80025258/80025260); the eu data carries the
  TIM1ORG/TIM2ORG/TMD1ORG strings (D_8002003C/54/6C).  The pass-142
  eu-alive finding stands.

The jp/eu mirror-swap is now exact: eu ships a live resource chain
(triple-load + builder) and no reachable staging; jp ships a live
staging cluster (unreachable) and a dead resource chain.  Both ship
the other's code; in each region one half is wired and the other is
shipped-but-unreachable.

## 8. The TMD walkers: live callers of a never-loaded block

func_8002AF84.s carries the model-side consumers:

- The list setters: sw a0 -> D_800B8AC8 (@8002EAD8) and
  sw a0 -> D_800B8AD0 (@8002EB78) — the model-list pointer cells.
- Walker 1 (func_8002EB14-class): walks 0x14-stride records from
  *D_800B8AC8 to the -1 sentinel; for each record's resource index
  (lw -0xC(s0)): negative -> store -1; else func_800252D4(idx) and,
  on success, GsMapModelingData(res + 4) — the libgs model mapper.
- Walker 2 (func_8002EB84-class): the same shape over *D_800B8AD0
  with func_800304E0 as the consumer.
- The sprite-bank walker (func_8002E7F8..func_8002EA84): a 4-iteration
  loop (slti s3, 0x4) over 0x24-stride records with 0x50 and 0x8C
  co-strides — the four-bank geometry pass 141 derived from the
  address gaps, now pinned as a real program.

In retail jp, gp+0x54 is never written (the loader is entry-less), so
the block is NULL: any walker iteration with a non-negative index
would resolve through NULL and fault.  The walkers therefore either
never run or only ever see negative indices in retail — which record
source feeds them (level data? the theater state?) is the remaining
open thread, now the LEAD for the jp theater-bank question (§9).

## 9. THE ANSWER to "who fills jp's record banks"

Three senses of "bank", three answers:

1. The pair-record bank (0x80010E0A..0x800163A0): written by the GAME
   modules' own programs — pass 132's four programs with their named
   writer set ("4 writers in g3_jp/g3_eu/g3org_jp/g3org_eu/
   mainmenu_eu").  The boot's mirror copy (§2) is a complete second
   implementation that retail never runs (§3).  Nobody "fills" the
   band for the game; the game fills it itself.
2. The GOURB staged file (0x80010E00..): staged by each module's own
   loader for its own consumption (boot func_8002D814, jp
   func_80025380); the jp game's staging cluster is unreachable in
   retail (§6), so in retail jp even that load does not happen.
3. The four glyph/template banks of the theater credits printer (the
   pass-141 banks above the image end): jp's builder func_8002549C is
   dead, the staging cluster that was hypothesized to fill them is
   dead, and the resource chain that feeds the builder is dead.  THE
   JP FILL REMAINS OPEN — and the only surviving lead is the four-bank
   walker family (§8, the func_8002EA84 program) plus the eu builder
   it mirrors.  Whether jp's theater mode runs with banks built
   elsewhere (a fragment the carver hid) or jp's printer draws from
   never-filled banks is the next decode target — theater lane, not
   claimed here.

## 10. Consequences for the map

- The boot's below-image involvement is now fully scoped: getters
  live (3 sites), loader twin live, everything else dead.  The
  "handoff" wording from the pass-136 open should be read as "behind
  the dispatcher-gap class", not "the boot does it".
- The dev-capture family (staging + BISLPS-00270 dumps + PC*
  read-back) is banked as the second shipped-debug family in the
  corpus, after the pass-142 snd_fload3_TransBody self-naming.
- The five-cell cursor family census (pass 132) gains its boot twin
  at gp+0x44..0x4C — the boot's gp anchor is implied near 0x80066xxx
  (the D_80066704/D_800660A0/D_80068F9C cells), consistent with the
  boot data band, not a new anchor claim.
- The four-bank walker program (0x24/0x50/0x8C strides, count 4) is
  the new theater-lane lead.

## 11. Facts, counts, and tooling

scripts/pass143_below_image_protocol.py: 271 byte-verified facts,
tags A (boot mirror cluster, 60), B (boot reachability + twins, 24),
C (jp staging/dump cluster, 68), D (entry-less census jp+eu, 27),
E (resource chain + walkers + eu mirror, 44), F (cross-module band
map, 48).  Read-only; asserts address+encoding pairs from the tracked
.s files; no file written.

Census method: for every reachability claim, the jal/j reference scan
runs over the whole module directory (all nonmatchings .s files
including data) with definition lines excluded and cluster-internal
edges counted separately; .word pointer forms are scanned for the
dispatch candidates (the only jtbl in the region, jtbl_800200E0, is a
constants selector in func_80024E8C, not a dispatcher into the
cluster).

Open items carried: (a) jp theater-bank fill (theater lane); (b) the
TMD walkers' record source in retail jp; (c) the eu init's getter
calls at 80041934/80041AC0 discard the result (v0 unconsumed at the
next read) — a source-level `func_80041C08();` statement shape, worth
one look when the eu init is decoded.
