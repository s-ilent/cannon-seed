# G3 jtb+0x00 — the libapi sys.c RCS version string (pass 150, 2026-12-28)

Window cron-202612281410 (job 540513 fire 71). Closes pass 149's Next (1):
*the jtb+0x00 member 0x80022C6C — a "game-side address in every carve", the
one non-libgs jtb entry — its identity (owner-relevant beside the 0x80022DF8
retitle item).*

HEADLINE — THE ANSWER: **jtb+0x00 is not a function pointer and not
game-side. It is the pointer to the statically-linked libapi module's own
RCS version string.** In mainmenu_eu the struct at D_800B5570 opens with
`.word 0x80022C6C`, and VA 0x80022C6C in mainmenu_eu's own data band is the
`.asciz "$Id: sys.c,v 1.116 1995/12/01 07:03:58 suzu Exp $"` — the RCS Id
of psyq libapi's `sys.c` (the file that defines the GPU queue jump table).
The string ends 0x31 bytes in (49 bytes with NUL), pads to 4-byte
alignment, and the very next aligned VA 0x80022CA0 is the ResetGraph
`"ResetGraph:jtb=%08x,env=%08x\n"` print string (pass 149 fact B) — the
sys.c Id string is the first member of libapi's own string band.

Read-only; 124 byte-verified facts in
`scripts/pass150_jtb_sysc_version_string.py` (tags A–G). No C/asm/yaml
edits; no renames; no match claim changed.

## 1. The 8/8 census — every carve points at its own copy

Each carve embeds its own libapi build, so each jtb+0x00 holds the address
of **that carve's own copy** of the string. The eight carves hold **eight
distinct values** (pass 149's "0x80022C6C in every carve" was a
mainmenu_eu-only observation):

| carve | jtb base | jtb+0x00 value | string at that VA | sys.c revision |
| --- | --- | --- | --- | --- |
| mainmenu_eu | 0x800B5570 | 0x80022C6C | `$Id: sys.c,v 1.116 1995/12/01 07:03:58 suzu Exp $` | v1.116 (EU) |
| g3_eu | 0x80097D04 | 0x800216F0 | same v1.116 string | v1.116 (EU) |
| g3org_eu | 0x800A4A10 | 0x80022044 | same v1.116 string | v1.116 (EU) |
| sces_00269 | 0x8004E020 | 0x80020B74 | same v1.116 string | v1.116 (EU) |
| slps_00270 | 0x8004E398 | 0x80020BA0 | `$Id: sys.c,v 1.109 1995/10/26 13:06:43 suzu Exp $` | v1.109 (JP) |
| mainmenu_jp | 0x800B4D5C | 0x80022CB8 | same v1.109 string | v1.109 (JP) |
| g3_jp | 0x800974E8 | 0x80021710 | same v1.109 string | v1.109 (JP) |
| g3org_jp | 0x800A4230 | 0x80022048 | same v1.109 string | v1.109 (JP) |

The revision split reproduces pass 149 §7's EU/JP libapi build delta from
a completely independent artifact — an RCS file revision, with a date and
an author (suzu): **v1.116 (1995-12-01) in the four EU-built carves,
v1.109 (1995-10-26) in the four JP-built carves**, agreeing 8/8 with the
queue-body mirror families.

slps_00270 and mainmenu_jp are anchored from the reverse direction (their
libapi bands are folded or matched): the cell **holding** the
`&sys.c-string` value locates the struct — mainmenu_jp's cell 0x800B4D5C =
`.word 0x80022CB8` (fold data_8009624C), slps_00270's labeled block
`dlabel D_8004E398` opens with `.word 0x80020BA0` (fold data_8004AD3C;
its members are the symbol-named `func_80031xxx` family). Both maps carry
the JP delta family below.

## 2. The full 16-cell struct map

All 16 cells resolve per carve; every member cell points into the same
carve's own libapi text band. Known members (mainmenu_eu names):

| cell | member | consumer |
| --- | --- | --- |
| +0x00 | **&sys.c version string** | none (see §3) |
| +0x08 | THE QUEUE | DrawOTag/DrawSync family |
| +0x0C | the image RECT builder | ClearImage (a0 = lw jtb+0xC) |
| +0x18 | THE GPU-DMA KICK | DrawOTag (a0 = lw jtb+0x18) |
| +0x24 | the GPU-DMA completion callback (func_80061780) | the folded queue body |
| +0x2C | the reversed-clear drive (func_80060B60) | ClearOTag path (func_8005FCAC) |
| +0x34 | the queue reset | ResetGraph/SetGraphReverse |
| +0x38 | the GPU-status reader | func_80060370 |
| +0x3C | the DrawSync waiter | DrawSync (func_8005F840) |

Two new member decodes this pass (mainmenu_eu):

- **jtb+0x38 = the GPU-status reader**: func_80060B48 = `lui/lw
  D_800B568C; lw 0(v0); jr ra` — a 4-instruction `return *GP1` stub.
  func_80060370 = its API wrapper: load jtb+0x38, `jalr`, then
  `srl v0, v0, 31` — **return GPUSTAT bit 31** (the draw-status bit).
- the remaining unnamed cells (+0x04, +0x10, +0x14, +0x1C, +0x20, +0x28,
  +0x30) are all consumed (§3) but keep their splat names for now — no
  over-naming without owner-visible call semantics.

## 3. The member-load census — nobody ever reads +0x00

Per carve, the pointer cell that the code actually loads sits immediately
after the struct (jtb+0x40: mainmenu_eu D_800B55B0, g3_eu D_80097D44,
g3org_eu D_800A4A50, sces_00269 D_8004E060, slps_00270 D_8004E3D8,
mainmenu_jp D_800B4D9C, g3_jp D_80097528, g3org_jp D_800A4270 — each
holds `&jtb`). The census tracks **every load of that cell** in the
carve's function files to first clobber (register-tracking, linear
window) and collects the member offsets used through the pointer:

- **22 loads in each of the seven decodable carves** (mainmenu_jp: 0 — its
  band is fully folded; the census there is vacuous, not contradicting).
- The consumed offset set is **identical in all seven**:
  {0x08, 0x0C, 0x10, 0x14, 0x18, 0x1C, 0x20, 0x28, 0x2C, 0x34, 0x38,
  0x3C} — twelve members.
- **Offset 0x0 never occurs** in any carve: the version pointer is
  static-init-only, never read or written at runtime by any function-file
  code path. No store targets the pointer cell itself either.
- Unconsumed by function-file code: {+0x00, +0x04}. (+0x24 is consumed by
  the folded queue body per pass 149 — the census covers function files
  only, which is why +0x24/+0x30 land outside this set.)

So the "+0x00 = a game-side entry" worry is closed **negatively as well
as positively**: the cell is a version stamp the runtime never touches.

## 4. The delta families — the EU/JP build delta, member by member

With the queue at +0x08 as the anchor, every member's (member − queue)
delta is uniform 4/4 inside each family, and (JP − EU) is exactly one of
−8 / 0 / +8 per cell:

| cells | JP − EU | reading |
| --- | --- | --- |
| +0x38 status reader, +0x2C reversed-clear, +0x0C builder, +0x20 LoadImage | **−8** | linked before the JP growth |
| +0x04, +0x10, +0x14, +0x18 kick, +0x1C, +0x28, +0x30 | **0** | linked between the growth and the queue |
| +0x24 DMA callback, +0x34 reset, +0x3C waiter | **+8** | linked after the JP queue body's longer tail |

The −8 class locates the first JP `+8` growth **inside the LoadImage
body**: StoreImage − LoadImage = 0x254 (EU) vs 0x25C (JP), while
queue − StoreImage = 0x3D0 in **both** families. The +8 class is pass
149 §7's queue-body tail restructure (reset/waiter/DMAcb shifted +8,
already banked). Two JP +8 growths — LoadImage's body and the queue
tail — account for all three delta classes across the whole table.
Pass 149's build-delta verdict is confirmed a **third way**, now from
the static data tables alone.

## 5. Errata

1. **pass 149 §8's errata line was wrong twice**: "the jtb's +0x00 member
   = 0x80022C6C, a game-side address in every carve's own text" — (a) the
   value is per-carve (0x80022C6C is mainmenu_eu's alone; eight carves,
   eight distinct values); (b) the identity is **libapi-side content**
   (the statically-linked sys.c version string) sitting in each game
   module's data band because libapi is linked into each carve — not a
   game-side entry at all. No owner decision is needed for jtb+0x00; the
   0x80022DF8 retitle item (g3org_jp's main, pass 144) stands alone.
2. **pass 149 §7's "slps_00270: no asm tree in this sandbox state" was
   wrong**: slps_00270's tree is the asm **root** (`asm/nonmatchings` +
   `asm/data`; `config/splat.slps_00270.yaml` sets `asm_path:
   asm/nonmatchings`). Its jtb (the labeled block D_8004E398), its 22
   pointer-cell loads and its full member map are banked in this pass.

## 6. Notes for the owner-relevant items

- g3org_jp's sys.c string sits at 0x80022048 (g3org_eu's own copy at
  0x80022044) — both inside the libapi string band of their carves.
- The sys.c string's neighbors are libapi's own strings (in mainmenu_eu:
  the ResetGraph print at 0x80022CA0 immediately after the Id string's
  4-byte-aligned end), so "address band 0x80022xxx" per carve mixes
  libapi and game content — VA adjacency alone is NOT provenance; the
  jtb+0x00 value is the reliable pointer.
- mainmenu_jp remains untouched (lane-owned carve); all its facts here
  come from the data folds and carry no edits.
