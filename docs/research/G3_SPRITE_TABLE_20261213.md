# R1 pass 63 — func_8002F3D4's sprite table decoded: D_800ABBEC points
# at a 273-node ROM array at 0x80072FD4 (stride 0x34 = 13 words: {sw id
# @+0x0, sw key2 @+0x4, sw attr-flags @+0x8, sw out @+0xC, the 9-word
# inline GsSPRITE descriptor @+0x10..+0x33}), id = -1 sentinel at node
# 273 (0x80076748); the pointer is set ONCE by the standalone setter at
# 0x8002DECC (one raw jal 0x0C00B7B3 at 0x8002252C in the launcher
# band, a0 = 0x80072FD4); the id-keyed scan has SEVEN jal callers, the
# key2-keyed second family at 0x8002F428 has ZERO (dead code); the
# descriptors are ZERO in ROM and are built at boot by the indexed walk
# func_8002DEDC(0, -1) — raw-called at 0x80022538 — through the
# texture-record resolver func_80024910 (the pointer array at gp+0x54 =
# D_800AB2C0) and the builder func_8002F838 (func_8002F9B0 + GetTPage);
# the full id census: a sparse curated 273-id set, every push id used by
# a statically-reachable arm resolves, 0x14/0x17/0x4B are NOT table ids
# (the matched-C wrappers' constant params), and the driver's tail
# carries TWO MORE context-taking calls pass 61 did not list
# (func_8002F09C at 0x800230DC, func_8002DABC at 0x800230FC)

Date: 2026-12-13 (window cron-202612130610, job 540513's thirty-second
fire, second item). Scope: g3_jp the sprite-table lookup
func_8002F3D4 and its two scan families, the D_800ABBEC pointer cell
(full reference set), the node array at 0x80072FD4 (all 274 nodes
parsed from the data segment), the boot-time descriptor build chain
(func_8002DEDC -> func_80024910 -> func_8002F838 -> func_8002F9B0 +
GetTPage), the seven consumer call sites, the display band's pushed
ids vs the table's id set, and the per-tick driver func_80022FE4's
tail call order. Docs only; zero source, YAML, asm or oracle change;
zero renames.

## The question this pass closes

Pass 61's next-question (2) / fire 31's Next (2): **func_8002F3D4's
sprite table (pass 47's GsSPRITE staging re-read: the id space
0x700/0x41/0x14/0x17/0x4B/0x3B0-0x3F0/0x188 -> the table's layout and
the -1 gaps)**.

## 1. The pointer cell and the node array

D_800ABBEC has exactly four references: ONE store (`sw a0 ->
D_800ABBEC` at 0x8002DED0) and three loads (0x8002DF10 in the indexed
accessor, 0x8002F3D8 in the id scan, 0x8002F42C in the dead second
family). The store belongs to a standalone 3-instruction setter at
0x8002DECC (lui/sw/jr — splat emitted it merged with the preceding
function's epilogue, but the entry is real and its only caller is the
raw word 0x0C00B7B3 at **0x8002252C** in the launcher band, whose
argument setup is `lui a0, 0x8007; addiu a0, a0, 0x2FD4` -> a0 =
**0x80072FD4**). So the table pointer is set exactly once, at boot,
and never re-pointed: **D_800ABBEC = 0x80072FD4 for the whole process
lifetime**.

The array: 274 emitted nodes at stride 0x34 (13 words). Node layout
(byte-verified against every access shape):

| offset | field | role |
|---|---|---|
| +0x00 | sw id | family-1 key (the push id); -1 = the SENTINEL |
| +0x04 | sw key2 | family-2 key (uncalled) |
| +0x08 | sw attr-flags | OR'd into the descriptor's attribute at boot (0x40000000 on 27 nodes) |
| +0x0C | sw out | written to *a1 on a family-1 match |
| +0x10..+0x33 | 9 words | the inline GsSPRITE descriptor the scan RETURNS (node+0x10) |

The sentinel node 273 at 0x80076748 carries id = key2 = -1; every
scan stops on it.

## 2. The two scan families

**Family 1 (func_8002F3D4, the live one)**: load the table pointer,
walk nodes; per node compare a0 with id; on match: *a1 = node+0xC's
word, return node+0x10 (the inline descriptor pointer); on id == -1:
return -1. SEVEN jal callers: 0x8002DC68 (inside the seventh render
helper's band, section 5), 0x8002E7A4, 0x8002E8E4 (the display-queue
staging consumer func_8002E894's loop — pass 61's per-packet lookup),
0x8002EF98, 0x8002F0BC, 0x8002F2E8, 0x8002F720. All but the last two
copy the returned 9-word descriptor out (the 8x4+1 unrolled copy);
most load the id dynamically from a record halfword.

**Family 2 (the anonymous block at 0x8002F428..0x8002F44C + its loop
func_8002F44C/46C/480)**: walks the SAME array at the SAME 0x34
stride with the SAME sentinel (id at +0x0), but keys the match on
node+0x4 (key2) and returns node+0x10 / writes node+0xC identically.
Its entry has ZERO references of any form (no glabel to branch to, no
raw jal/j word 0x0C00BD0A/0x0800BD0A anywhere): statically dead code
— the key2 namespace is write-only data (0xAA, 0x85-0x94, 0x74-0x7A,
0x62-0x65, 1-0x41 pairs, 0x9A-0x9F, 0xA0-0xAE, 0xB0-0xCD — plausibly
a texture index, unobserved).

## 3. The boot-time descriptor build

The descriptors are ZERO in ROM (all 273 nodes' 9-word bodies emit
0x00000000). They are built once at boot:

- **func_8002DEDC(start_index, count)** — the indexed walk: s1 =
  table + 0x34*index (the 13x multiply is `((a0*3)<<2 + a0)<<2` =
  a0*52); loops per node: id at node+0x0; `bgez` id -> the build path;
  **build**: a0 = id -> jal **func_80024910** (the texture-record
  resolver: for id >= 0 returns `lw` of the pointer array at
  **gp+0x54 = D_800AB2C0[id]** — a runtime-filled pointer band splat
  emits as an empty-string cell right before the "NONE" string; -1 for
  negative ids); nonzero result -> jal **func_8002F838(node+0x10,
  texrec)** = the DESCRIPTOR BUILDER (jal func_8002F9B0(texrec, sp+0x10)
  -> {u32 mode @+0x10, sh @+0x14, sh @+0x16, u16 @+0x18, u16 @+0x1A};
  GetTPage; writes attr = (mode & 3) << 24, zeroes x/y at +0x4/+0x6,
  stores w/h at +0x8/+0xA, and the +0xC+ tail through the rest of its
  body); zero result -> attr |= 0x80000000 (the no-texture mark); then
  attr |= node+0x8 (the per-node static flags word) and `sw` back to
  descriptor word 0; walks until count nodes or the sentinel.
- Its only caller: raw word 0x0C00B7B7 at **0x80022538** (the launcher
  band, right after the setter call) with a0 = 0 (`addu a0, zero,
  zero`) and a1 = -1 (`ori a1, zero, -1` in the next call's delay
  slot) — i.e. **func_8002DEDC(0, -1): walk ALL nodes from index 0 to
  the sentinel**. The whole table's descriptors are built in one boot
  pass.

So the "-1 gaps" have three distinct mechanisms: (a) the table
SENTINEL (id == -1, node 273), (b) the per-node no-texture mark
(attr |= 0x80000000) when the texture pointer is null, and (c) the
CONSUMER-side skip when a pushed id misses the table (pass 61's -1 ->
skip the packet).

## 4. The id census vs the display band

All 273 ids (sparse, curated — NOT a dense range): 0x65;
0x100-0x10F (16, out = 1); 0x120-0x123; 0x144 + 0x147-0x14C;
0x16B-0x182 (24, out = 2); 0x183-0x188 + 0x18A (0x188 = node 57);
0x1B9/0x1BD/0x1C1/0x1C2; 0x1E7-0x1F0; 0x1FB-0x204 (out = 0xC);
0x335-0x37C + 0x386-0x3A6 (paired, out = 2, the 0x40000000 flag word
in alternating groups); 0x3B0-0x3F3 + 0x3F8-0x3FD sparse (0x3B0/0x3B1/
0x3B2-0x3B5/0x3BF-0x3C8/0x3D0/0x3D1/0x3D3-0x3E5/0x3E8/0x3EA/0x3EC/
0x3EE/0x3EF/0x3F0-0x3F3/0x3F8/0x3F9); 0x3FA-0x3FD (out = 0xE);
**0x700-0x71F (32)**; 0x800.

Cross-checks against the display band's pushed ids (pass 57/59/61):

- Every statically-REACHABLE push resolves: the fixed 0x700 (node
  239), the timid switch 0x701-0x706 (nodes 240-245), the rank cells
  0x710/0x714/0x718/0x71C (nodes 255/259/263/267 — the 0x710+idx*4
  family), the reachable arms' painter ids 0x3D0/0x3D1/0x188/0x1B9/
  0x1BD (nodes 227/228/57/59/60), the OR combiner's fixed band
  0x3F9/0x183/0x186/0x187 (nodes 234/52/55/56), and the wrapper
  family's computed id (x*4 + 0x100, x in 0..3 = 0x100-0x10C, all
  present).
- **0x14/0x17/0x4B are NOT table ids** — they are the matched-C
  wrapper family's constant PARAM arguments (src/func_80046BC4.c:
  `func_80046BC4(x, y) = func_80044614(x*4 + 0x100, y, 0x14)`); the
  pass-61 Next (2) id-space shorthand mixed push ids with wrapper
  params.
- Gaps that would skip: 0x189 (0x188 -> 0x18A), 0x3DD/0x3DE (arm 5's
  painter pushes 0x3DD — arm 5 statically unreachable per pass 62),
  0x3E9 (arm 5 again), 0x3F4-0x3F7 incl. pass 57's "gated cell 0x3F6"
  (behind the never-armed AC3C4 gate — dead either way). No
  statically-reachable push id misses.

## 5. The driver's tail: two more context calls (pass-61 completion)

Byte-verified in the per-tick driver func_80022FE4's tail (s0 =
D_8016AF20 set at 0x80023024): after pass 61's eight-call order ends
with jal func_8002EF84 at 0x800230BC, the driver continues with TWO
MORE calls taking the same context a0 = D_8016AF20 + D_800ABA94*0x14
(the recomputed 5x<<2 shape at 0x800230D0-0x800230E0 and
0x800230F0-0x80023100):

- 0x800230DC: **jal func_8002F09C(context)** — undecoded here.
- 0x800230FC: **jal func_8002DABC(context)** — its 0x210-byte body
  gates on D_800AC494 (the attract gate) and D_800ABE74, bumps a
  gp+0x10C counter, resolves table ids through func_8002F3D4
  (0x8002DC68) and copies the returned node descriptors into the
  D_801439C4 staging bank with D_800ABE34-scaled coordinates (the
  mult/div block at 0x8002DCCC-0x8002DD58). Its full decode (and
  func_8002F09C's) is the render-context pass's material — pass 61's
  "five render helpers" undercounts the driver's context-taking tail
  by two.

## 6. Verified vs inferred

Verified (instruction-level + data segment): D_800ABBEC's full
reference set (1 store, 3 loads); the setter entry 0x8002DECC and its
single raw caller 0x8002252C with the 0x80072FD4 argument (the
lui/addiu pair decoded word-by-word); the 274-node array at
0x80072FD4 (all 13-word nodes parsed; ids, key2s, attr-flag words,
out words and the sentinel at 0x80076748); family 1's scan shape and
all seven jal sites; family 2's zero-reference verdict (raw-word
sweep 0x0C00BD0A/0x0800BD0A empty); the indexed walk's entry, its
13x indexing, its func_80024910/func_8002F838 calls and the writeback
`sw v0, 0x0(s0)`; func_80024910's pointer array at gp+0x54 (gp =
0x800AB26C from pass 61's counter identities); func_8002F838's
attr/x/y/w/h stores and GetTPage edge; the walk call 0x80022538 with
a0 = 0, a1 = -1; the driver's two extra tail calls and the context
arithmetic; the ROM-zero descriptor bodies (the parsed 9-word blocks).

Inferred (flagged): the "GsSPRITE" reading of the 9-word descriptor
(the GetTPage + w/h/x/y shape matches libgs; the full field map past
+0xC is not decoded); the key2 namespace's "texture index" guess
(uncalled family); D_800AB2C0's runtime-filled pointer-array
identity (the resolver's indexing is verified; who fills the array —
the TIM/texture load band — is not traced); the no-texture mark's
screen meaning (the 0x80000000 OR is verified; libgs's
"off/non-extend" semantics is inference); whether any RUNTIME record
carries a push id outside the table's 273 (static evidence only — the
dynamic ids come from data this pass did not decode); pass 57's
"gated cell 0x3F6" push-site attribution (the id is absent from the
table; the push site itself was not re-read this pass).

## 7. Next specific questions

1. The render-context pass (pass 61's Next (1) / fire 31's Next (3)),
   now with a sharper target: the driver's full tail is SEVEN
   context-taking calls (func_8002F200/2F660/2EF14/232D0/2EF84/
   2F09C/2DABC — the 0x14-byte context record's field map incl. the
   OT pointer position; func_8002DABC's D_801439C4 staging bank and
   the D_800ABE34 scaling).
2. Who fills the D_800AB2C0 texture-pointer array (the TIM/texture
   boot band) and what one texture record looks like (func_8002F9B0's
   input shape).
3. func_8002F09C's body (the sixth context helper).
4. The 0x80000000 no-texture mark: which nodes end up marked (the
   texture array's population vs the 273 ids — any id that misses the
   pointer array draws nothing).
5. The EU twin sweep (standing): the setter/table/lookup at the EU
   VAs (expect the same 274-node table at the EU data base).
6. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
