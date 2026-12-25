# R1 pass 142 — THE GOURB RESOURCE-BLOCK LOADERS: D_800DA548 is the
# formatted-filename buffer, NOT a load destination; the resource-block
# chain (gp+0x54, malloc 0x65800 jp / 0x66000 eu) is eu-ALIVE (the
# TIM1ORG/TIM2ORG/TMD1ORG triple-load) with jp's copy unreferenced;
# the jp staging family targets D_80010E00 below the image; the CdlFILE
# size lives at +0x4 (four independent sites); the CD primitives pinned;
# the snd_fload3_TransBody Vab chunk-streaming family named by its own
# debug strings

Follows pass 141.  Closes fire 61's Next (1) — "the jp bank-block
layout behind D_800DA548 (the CD-load header + the four banks — one
read of the func_80025380 read destination) and the eu func_8002513C
role" — and REFUTES the question's premise while answering it: there
is no bank block loaded at D_800DA548, and the eu func_8002513C is
not that load's twin at all.

Banked tool: scripts/pass142_gourb_block_loaders.py (read-only, exit
0; every fact asserts the exact address+encoding pair from the
tracked .s files — 90 facts across tags A..J: the four CdlFILE
size-read sites, the chain twins, the staging family, the CD
primitive call shapes, the Vab streaming loop, the gp+0x54
lifecycle, the eu pointer cells, the string table, the reference
census, the segment facts).

## 1. HEADLINE: D_800DA548 is the FILENAME BUFFER, and the read
   destination is D_80010E00 below the image

The jp init path func_80023330 (@80023330, inside func_80023100.s)
does exactly two things before tail-jumping to the shared
continuation:

- `func_800454D8(D_800DA548, D_80020098, s1)` — the custom
  sprintf-style formatter (0x258-byte frame, a '%' walker) builds a
  filename AT D_800DA548 from the format string
  D_80020098 = "\GOURB\%s%d.DAT;1" (runtime spelling; the .s source
  doubles the backslashes).  The fault string of the load that
  follows — "LOAD_C_GUNNER:fault!" — pins the intended %s to the
  C_GUNNER name family.
- `func_80025318(D_800DA548)` — the retry-load wrapper.  Inside,
  func_80025380 passes that buffer to CdSearchFile as the NAME, and
  the CD READ lands in the buffer returned by func_80042DEC — which
  is the CONSTANT 0x80010E00, never D_800DA548, never the banks.

D_800DA548's coincidence with the bank region (bank 1 = D_800DA568,
exactly 0x20 later) is ADJACENCY, not layout: D_800DA548 is a
filename buffer; D_800DA568.. is the GsSPRITE record region.  Pass
141's "jp CD-LOADS the block (header + banks as one file block)"
hypothesis is REFUTED for the func_80025318 path — that loader
stages into 0x80010E00, and NOTHING in the g3org_jp tree copies from
0x80010E00 to the banks (the staging address has exactly three
reference forms in g3org_jp: the two getter stubs and the struct
zeroing; the only other referencing module is the BOOT — section
11).

## 2. The CdlFILE empirical layout: size at +0x4, 24-byte window

Four independent sites read the file SIZE from the CdSearchFile
output struct at fp+0x4 (fp = the first CdSearchFile argument, a
stack buffer):

- jp staging loader func_80025380: fp = sp+0x18 (@80025398
  `addiu a0, sp, 0x18`), size @800253B0 `lw s0, 0x1C(sp)`.
- jp resource loader func_800251B0: fp = sp+0x18 (@800251B0), size
  @800251C4 `lw s0, 0x1C(sp)`.
- snd_fload3_TransBody func_8002AFFC: fp = sp+0x10 (@8002B028),
  size @8002B054 `lw v0, 0x14(sp)`.
- eu resource loader func_800251C8: fp = sp+0x18 (@800251C8), size
  @800251DC `lw s0, 0x1C(sp)`.

In every case the frame reserves exactly 0x18 bytes for the struct
(the saved-register row starts at sp+0x30 in the 0x40-frame
functions), the struct base doubles as the CdlSeekL command PARAM
(section 7 — the loc lives at +0), and the loaded word feeds the
ceil(size/2048) sector math.  Two idioms appear for the same
computation: the trunc-div-plus-correction form (sra 11 with the
+0x7FF negative guard, then +1 when the alignment test fails — the
staging/resource loaders) and the direct form (srl 11, andi 0x7FF,
+1 if nonzero — snd_fload3_TransBody @8002B05C).  The game's ABI
fact is pinned code-behavior: {loc/param @ +0, size @ +4, name @
+8}, a 0x18-byte struct.

## 3. The resource-block chain: the jp/eu twin table

One chain, two regions, three wrappers — the chain that OWNERS
gp+0x54:

| stage | g3org_jp | g3org_eu |
| --- | --- | --- |
| free the old block | func_800250FC (free *(gp+0x54); sw zero, 0x54(gp) @80025110) | func_80025114 (@80025128) |
| retry wrapper | func_80025124 (s0 = 0x0FFFFFFF retries; fault printf D_800200F4 = "FLOAD:fault!") | func_8002513C (same retry count; fault D_8002010C = "FLOAD:fault!") |
| retry loop | func_80025140 | func_80025158 |
| CdSearchFile + size | func_8002518C/func_800251B0 | func_800251A4/func_800251C8 |
| sector math | func_800251D8/func_800251E8 | func_800251F0/func_80025200 |
| malloc + store | func_800251FC: malloc(0x65800) -> sw v0, 0x54(gp) @80025204; fail = "No enough memory" (D_80020104) | func_80025214: malloc(0x66000) -> @8002521C; fail D_8002011C |
| memset + progress | func_80025228: memset(base, 0, 0x65800); "Enough memory" (D_80020118) | func_80025240: memset 0x66000; "Enough memory" (D_80020130) |
| seek + sync + read | func_80025250: CdControl(0x15, fp, 0) retry-until-nonzero; sync == 2 or -1; func_8005D0A8(sectors, *(gp+0x54), 0x80); drain; return the base | func_80025268: identical shape, eu services func_8005D32C/func_8005D2A4/func_8005D7B0 |

THE REAL jp/eu RESOURCE DIFFERENCE: the eu block is 0x800 bytes
larger (0x66000 = 417,792 B vs jp 0x65800 = 415,744 B), and the
ALIVE half is the eu one — see section 10.

## 4. The gp+0x54 lifecycle and the self-relative directory resolver

gp+0x54 holds the malloc'd block base.  Writers: exactly one per
region (jp @80025204 inside func_800251FC; eu @8002521C inside
func_80025214).  Resets: the free functions (jp @80025110 / eu
@80025128).  The resolver twins are byte-identical:

- jp func_800252D4 (+func_800252E4/func_80025304/func_80025310)
- eu func_800252EC (+func_800252FC/func_8002531C/func_80025328)

Idiom: `base = *(gp+0x54)`; if the resource index is negative return
-1; `off = base[index]` (the block's FIRST WORDS are the offset
table); negatives round up (off += 3 before the sra 2 / sll 2
truncation), positives truncate; return `base + aligned-off` — a
classic self-relative directory: the file's head words are byte
offsets into the same block.

The BUILDERS consume it: jp func_8002549C resolves resource a0 ->
sw D_800B89B0, GetTPage of the glyph-table head (D_800DCDE8 word/
halfwords), and fills the record banks at D_800DA568; eu
func_800254B4 is the byte-twin (resolver func_800252EC -> sw
D_800B91B8, tpage service func_8004AF5C, glyph table D_800DD5FC,
bank 1 = D_800DAD7C).  jp's builder is UNREFERENCED module-wide
(census fact I1); eu's is called by the init (I5).

## 5. The eu init triple-load: TIM1ORG -> build, TIM2ORG -> consume,
   TMD1ORG -> consume

The eu init func_80022E2C loads THREE resource files through the
SAME gp+0x54 block, via three committed pointer cells
(data_8006F424.data.s):

- D_8006F43C = 0x8002003C = "\GOURB\TIM1ORG.DAT;1" — load #1
  (@80022E90), then the BUILDER func_800254B4(0) @80022E98 (resource
  0 = the TIM block whose head feeds GetTPage), then
  func_80025CEC(1) and func_8002E90C(0, 0xBD).
- D_8006F440 = 0x80020054 = "\GOURB\TIM2ORG.DAT;1" — load #2
  (@80022EBC), func_8002E90C(0xBD, -1), then the FREE
  func_80025114 @80022ED0, func_8002AA7C, func_8002AF14(0x5A, 0x5A).
- D_8006F444 = 0x8002006C = "\GOURB\TMD1ORG.DAT;1" — load #3
  (@80022EF4), then func_8002E85C(D_8006F458).

So the GOURB ORG trio is the credits-printer's resource supply: the
TIM1ORG block's resource 0 IS the glyph-atlas TIM (the "runtime
RAM banks" of pass 141 are eu-CODE-BUILT from it), TIM2ORG feeds
the 0xBD-class service, TMD1ORG feeds the TMD-side consumer.  The
"\DRAGOON\TIM.DAT;1"/"TIM2.DAT;1"/"TMD.DAT;1" strings are a
separate supply family (section 9) not consumed by THIS chain.

## 6. The jp staging family: the GOURB %s%d file into D_80010E00

jp keeps a SECOND, smaller loader family in the same file:

- retry wrapper func_80025318 (0x0FFFFFFF retries; fault
  "LOAD_C_GUNNER:fault!" D_80020128) around
- loader func_80025380: CdSearchFile(fp, name) -> size @+0x4 ->
  ceil(size/2048) -> CdControl(0x15 = CdlSeekL, fp, 0)
  retry-until-nonzero -> sync == 2 -> CdRead(sectors, 0x80010E00,
  0x80) -> drain loop -> return the staging pointer (or -1; the
  wrapper retries only on -1 and returns 0 after exhaustion).

The init's func_80023330 sprintf's the name at D_800DA548
(section 1) and stages the file at D_80010E00; the success path
then runs func_80042E70(0, -1), func_80026238(3, -1),
func_80026238(4, D_800B7FF8) (a name-slot registry write) and
stores the halfword result to D_800B8D78; the failure path reports
through func_800430AC/func_80026238(0x10, ...) and returns -1.
The 0x80010E00/0x80013200 getters (func_80042DEC/func_80042DF8)
and the struct zeroing (func_80042E04: halfwords
D_80010E00..D_80010E0A zeroed, -1 stored at D_80010E06) form the
buffer protocol; the BOOT module carries the byte-twin getters
(section 11).

## 7. The CD primitive roles (pinned by call shape)

- func_8005CC24 (eu func_8005D32C) = the CdControl-class generic
  command issuer (cmd, param, result): the body masks cmd & 0xFF,
  special-cases 0x10 (CdlGetlocL) against the D_800B71C4 & 0x20
  event bit, and drives the banked libapi internals CD_shell /
  CD_cw with a 3-shot retry budget.
- func_8005CB9C (eu func_8005D2A4) = the sync (command 0);
  == 2 (CdlComplete) is the success check (bne v0, 2 at
  @8002540C/@8002528C).
- func_8005D0A8 (eu func_8005D7B0) = the CdRead-class issuer:
  (sector count, destination, mode); mode 0x80 = CdlModeSpeed at
  every site (@80025420/@80025288/@800252A0).
- func_8005D088 = the read-drain (called (1, 0) in a loop until
  the remaining-count leaves > 0 / != -1).
- Command constants seen: 0x15 CdlSeekL (all three resource/staging
  chains — the param IS the CdlFILE base, i.e. the loc at +0),
  0x2 CdlSetloc (the Vab chunk loop, section 8), 0x0 the sync.

## 8. snd_fload3_TransBody — the Vab chunk-streaming family, named
   by its own debug strings

The third loader family (func_8002AF84.s) names itself in its own
printf strings: "Cannot find file(%s) in snd_fload3_TransBody()
\n,filename", "No enough memory in snd_fload3_TransBody()",
"CdReadSync in snd_fload3_TransBody()".  Three chains in the file
(@8002B02C, @8002B254, @8002B71C) share the idiom:

- CdSearchFile(fp = sp+0x10, name) -> size @ fp+0x4 (site A3) ->
  ceil(size/2048) via the srl/andi form -> malloc(0x40000) ->
  memset(0x40000) -> per-chunk loop:
  - func_8005D22C(fp) / func_8005D128(cursor) — the loc service
    pair; the cursor advances 0x80 sectors per iteration
    (@8002B198 `addiu s3, s3, 0x80`).
  - CdControl(0x2 = CdlSetloc, loc, 0), then
    func_8005D0A8(0x80, buf, 0x80) — a CONSTANT 128-sector
    (0x40000-byte) chunk per read, mode CdlModeSpeed.
  - drain, then SsVabTransBodyPartly(buf, transfer) with
    transfer = 0x40000 for the full chunks and
    (size & 0x3FFFF) for the last (@8002B154/@8002B158), followed
    by the SsVabTransCompleted wait loop.
- free(buf) at the end; the transferred count is the return.

This is the sound-side supply chain (VH/VB bodies streamed from CD
in 0x40000 chunks) — the same subsystem as the payload's parked
SsVabOpenHeadWithMode draft chain (sces_00269 twin), now with its
own named body-side loader.

## 9. The loader string table (both regions)

jp (data_80020000.data.s): "\DRAGOON\TIM.DAT;1" @D_80020000,
"\DRAGOON\TMD.DAT;1" @D_80020014, "\GOURB\TIM1ORG.DAT;1"
@D_80020028, "\GOURB\TIM2ORG.DAT;1" @D_80020040,
"\GOURB\TMD1ORG.DAT;1" @D_80020058, the sprintf fmt
"\GOURB\%s%d.DAT;1" @D_80020098, "FLOAD:fault!" @D_800200F4,
"No enough memory" @D_80020104, "Enough memory" @D_80020118,
"LOAD_C_GUNNER:fault!" @D_80020128, plus the snd_fload3_TransBody
quartet @D_8002085C/98/C4/D4.

eu: "\DRAGOON\TIM.DAT;1" @D_80020000, "\DRAGOON\TIM2.DAT;1"
@D_80020014 (EU-ONLY — the jp table has TMD.DAT here; a real
string-table structural diff), "\DRAGOON\TMD.DAT;1"
@D_80020028, the sprintf fmt @D_800200AC (same text, different
address), "FLOAD:fault!" @D_8002010C, "No enough memory"
@D_8002011C, "Enough memory" @D_80020130.

The fault text splits cleanly: "FLOAD:fault!" belongs to the
RESOURCE-block wrapper in BOTH regions (jp D_800200F4 / eu
D_8002010C); "LOAD_C_GUNNER:fault!" is the jp-only STAGING
wrapper's fault.  Pass 141's attribution of the retry-load chain
to the C_GUNNER name stands for the staging family only.

## 10. The reference census (alive vs dead)

- jp builder func_8002549C: 0 external references (I1) — DEAD.
- jp resource retry wrapper func_80025124 + the whole jp resource
  chain: no direct caller found in the tree (I2; the free function
  func_800250FC likewise has no external jal) — REACHABILITY =
  OPEN (candidates: a word-ref/jtbl entry, the boot-side flow, or
  genuinely dead weight duplicated from the eu flow).
- jp staging retry wrapper func_80025318: 1 external caller (the
  init func_80023100.s @80023350) — ALIVE (I3).
- eu resource retry wrapper func_8002513C: the init's three call
  sites (I4) — ALIVE.
- eu builder func_800254B4: the init @80022E98 (I5) — ALIVE.

THE CORRECTED jp/eu SPLIT (revising pass 141's one-liner): eu
CODE-BUILDS the credits banks from the TIM1ORG block (load ->
resolve -> build); jp carries the builder AND the resource chain
as unreferenced code and runs the STAGING family instead — the jp
record-bank fill is therefore NOT in this file and remains the
pass's headline open item (section 12).

## 11. The segment facts: the staging lives BELOW both images

Both the g3org module and the boots load at 0x80020000
(config/splat.g3org_jp.yaml: t_addr 0x80020000, entry 0x8004538C;
config/splat.sces_00269.yaml: vram 0x80020000, entry 0x8002D908).
0x80010E00 and 0x80013200 are therefore OUTSIDE both images —
fixed low-RAM buffers of the shared resident region — and BOTH
modules reference them with byte-twin getter stubs:

- g3org_jp func_80042DEC (0x80010E00) / func_80042DF8 (0x80013200)
- sces_00269 func_800252B0 (@800252B0, same 0x80010E00) /
  func_800252BC (@800252BC, same 0x80013200), plus the struct
  zeroing twin func_800252C8 (the boot's func_80042E04 twin).

The boot additionally CONSUMES the staging region in its own flow
(func_800248C8.s @800255D8+: func_800258E8(gp+0x48 halfword,
0x80010E00, ...)) — the boot-side half of the 0x80010E00 protocol
is the natural next-pass target.

## 12. Open / Next

(1) WHO fills jp's record banks: the builder and the resource
chain are unreferenced in jp, the staging family loads to
0x80010E00, and the boot references the same buffer — walk the
boot's func_800248C8.s consumer span and the 0x80010E00 -> bank
copy question end to end.  (2) the jp resource chain's
reachability (word-ref/jtbl vs dead); func_80023100's own
reference form (no direct caller found — INIT-cascade entry is
the likely path).  (3) the sprintf's %s/%d argument provenance
(the C_GUNNER name cell D_800B7FF8-class and the %d source; a3 is
not re-set at the 80023340 call site).  (4) the eu consumers
func_8002E90C(0xBD, -1) / func_8002E85C and func_80025CEC(1).  (5)
func_8005D128/func_8005D22C (the loc service pair) and
func_8005D0A8/func_8005D088 full bodies.  (6) family 2 + family 3
full decode (fire 61's Next (2)); (7) the eu family-2 sorter
fragment realignment; (8) the g3org gp anchor; (9) mainmenu_eu's
func_80037920 (fire 61's Next (2) standing); (10) the
demo-request walkers' phase gates; (11) SLAVE_MISSION/SLAVE_TITLE
assignment (pass 138's reopen); (12) links return -> fresh-set
FIRST, then runbook Phase A/B (ladder CLOSED, C owner-gated);
(13) the standing fresh-set request (day ~73).

## 13. ADDENDUM (same window): the sprintf %s provenance

The init trace resolves the %s half of queue item (3): at @3A44
the init calls the accessor `func_800265EC(0x4)` and takes the
return as s1 (@3A50 `addu s1, v0, zero`) — the string the whole
strcmp chain tests (D_800B7FD0 @3A5C, D_800B7FD8 @3A78,
D_800B7FE0 @3A94-class, D_800B7FE8 @3AB0-class) and that reaches
func_800454D8 as the %s.  The same slot 4 is written back on the
staging-load success path (func_80026238(4, D_800B7FF8) @3C1C):
accessor slot 4 IS the C_GUNNER-class name token, func_800265EC =
the getter and func_80026238 = the setter of one registry family,
and s2 = `func_800265EC(0x3)` (@3A34) is the success constant the
func_8002C1C8 path compares against.  The four comparison cells
(D_800B7FD0/B7FD8/B7FE0/B7FE8) and the %d argument (a3 is not
re-set at the 80023340 call site — a stale register at runtime)
remain the open residue of item (3).
