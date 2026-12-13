# R1 pass 68 — the asset-record array is the DISC FILE ITSELF: D_800AB2C0
# (gp+0x54) = the malloc'd 0x66000-byte pack buffer holding "\DRAGOON\TIM.DAT;1"
# or "\DRAGOON\TMD.DAT;1" with an ON-DISC offset table — nobody fills it in
# RAM; func_80024910(id) = pool + align(table[id]) with the -1 sentinel
# collapsing to pool+0 and negative ids returning -1; the boot row loads TIM.DAT
# (texture pre-load via func_80024AD8 + the 273-sprite descriptor build) then
# frees it, and loads TMD.DAT for the 307-node model walk; five consumers
# censused; the TMD record's +0xC = the OBJ4 table feeding GsLinkObject4, so
# the model node's +0xC "small count" {0,8,9,A,B} = the object (part) count

Date: 2026-12-13 (window cron-202612131410, job 540513's thirty-third
fire, third item). Scope: g3_jp the func_80024730..func_80024954 cluster
in asm/g3_jp/nonmatchings/func_80022AFC.s (the loader/destroyer/
resolver), the launcher raw-call rows in data/data_80022878.data.s, the
name-pointer cells data_80071790.data.s and the pack-name strings
data_80020000.data.s, the func_80024AD8/func_800250B0/func_8003003C
consumer bodies, and the func_8002F368 callers' GsLinkObject4 context.
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 65's next-question (3) / fire 32's Next (3): **the asset-record
array's population (who fills D_800AB2C0[] — the disc/boot asset
loader) and one record's full layout (texture header + TMD + the +0xC
count's meaning)**.

## 1. The pool cell and its only two writers

`D_800AB2C0` (gp+0x54) is the asset-pack BUFFER POINTER, with exactly
two writers in the whole tree:

- `0x80024840` (inside func_80024838): `gp+0x54 = malloc(0x66000)` —
  the 417,792-byte pool (the `ori 0x6000` in func_80024838's delay
  slot ORs into the pre-set `0x60000` to form the size). NULL ->
  printf(D_80020104) and return 0.
- `0x8002474C` (func_80024738): `gp+0x54 = 0` after `free(gp+0x54)` —
  the destroyer.

The malloc'd block is `memset(pool, 0, 0x66000)` immediately after
(func_80024864) — so every byte of the "array" arrives either from the
memset or from the DISC READ that follows. **Nobody fills D_800AB2C0[]
from RAM state: the table is on the disc.**

## 2. The loader: func_80024760 -> func_800247C8

`func_80024760(a0 = file name char*)`: s1 = the name; s0 = 0xFFFFFFF
(the retry budget). `func_8002477C`'s loop: `func_800247C8(name)`
until the result != -1, decrementing s0 each miss; on exhaustion
printf(D_800200F4) and return 0.

`func_800247C8(name)` (the actual load, 0x38+0x28+0x10+0x14+0x2C+0x28
+0x44-byte label chain):

1. If gp+0x54 != 0: `free` it (the previous pack is released — the
   pool is single-buffer, reused across the two boot loads).
2. `CdSearchFile(sp+0x18, name)`; zero -> return -1.
3. s0 = the dirent's size (`lw 0x1C($sp)`), rounded up to 0x800
   sectors (the addiu 0x7FF / sra 11 / sll 11 pair; the not-aligned
   path also pre-sets a0 = 0x60000 — flag: the exact role of the
   0x60000 constant in the read setup is untraced).
4. `malloc(0x66000)` -> gp+0x54 (NULL -> printf + return 0);
   printf(D_80020118); `memset(pool, 0, 0x66000)`.
5. The CD read chain: `func_8005F788(CdlFILE*, 0, a0)` in a loop
   until nonzero (a0 = 0x15 = 21 on the entry/loop edges); `a0 = 0;
   func_8005F700(sp+0x10)` (result must == 2); `func_8005FC0C(s0 =
   the rounded size, pool, 0x80)`; `func_8005FBEC(0)` polled until it
   returns -1 (the completion wait).
6. Return `gp+0x54` (the loaded pack base).

Callers: NONE by name — the loader and the destroyer are called ONLY
through raw data words in the launcher row (0x0C0091D8 = func_80024760
at 0x8002250C and 0x80022564; 0x0C0091CE = func_80024738 at
0x80022540 and 0x8002271C).

## 3. func_80024910: the resolver (the full body)

`func_80024910(a0 = asset id)`:

- a0 < 0 -> return -1 (the j's delay slot overwrites the a0*4 delay
  computation). **This is the -1 guard pass 63/65 banked.**
- a0 >= 0: `word = lw pool[a0]` (pool + a0*4); then
  - word >= 0: return `pool + (word & ~3)` (the sra 2/sll 2 pair =
    align-down of the on-disc offset);
  - word < 0: `word += 3` then the same align pair, so the -1
    sentinel (0xFFFFFFFF) collapses to offset 0 -> **returns pool+0**
    (the table area itself — a benign non-null "missing" pointer;
    this is why pass 63's walk needed the id != -1 check at the NODE
    level, not the resolver level).

So the pack's first words are a 4-byte-per-id OFFSET TABLE written on
the disc; a record's address = pool + align(table[id]). The layout
question's answer: a record is whatever the pack points at — the TIM
pack's records are TIM chains (func_8002F9B0's parser shape), the TMD
pack's records are TMD blocks with the object table at +0xC (section
5).

## 4. The packs, the boot flow, the five consumers

The name pointers: `lw 0x179C(0x8007...)` -> `*0x8007179C =
0x80020000` = **"\DRAGOON\TIM.DAT;1"**; `lw 0x17A4(0x8007...)` ->
`*0x800717A4 = 0x80020014` = **"\DRAGOON\TMD.DAT;1"** (strings
verified at their dlabels).

The launcher raw row's boot flow (every step verified against the
raw-word sequence at 0x80022504..0x8002257C):

1. `func_80024760(*0x8007179C)` — load TIM.DAT into the pool.
2. `func_80024AD8(a0 = the boundary value crossing the loader's exit)` —
   resolve one asset id (the a0 the loader's exit path leaves; the
   success trace leaves a0 = 1 — FLAGGED: the crossing value is a
   register artifact, the intended C argument is not byte-provable),
   cache the record pointer into **D_800ABACC**, parse its TIM chain
   via func_8002F9B0 into D_800CF134, GetTPage per parsed record, and
   build the 0x24-stride entries at D_800CD634 (the boot CLUT/TPAGE
   table).
3. `func_8002DEDC(0, -1)` — the sprite-table walk (pass 63): builds
   all 273 GsSPRITE descriptors out of THIS pool (func_80024910 at
   0x8002DF68 inside the walk).
4. `func_80024738` — free the TIM pool, gp+0x54 = 0.
5. The sound re-attach (0x0C00A78B, pass 28) + the scaler write
   (0x0C00A8B1 with 0x5A/0x5A, pass 37's main raw-word call).
6. `func_80024760(*0x800717A4)` — load TMD.DAT into a fresh pool.
7. `0x8002DE2C(a0 = 0x800717C4)` — the model-table setter (pass 65).
8. `func_8002DE3C` — the model boot walk (func_80024910 at
   0x8002DE7C): per node, texrec = func_80024910(asset-id), payload =
   texrec, `GsMapModelingData(texrec + 4)`.

The five func_80024910 callers (complete census):

| caller | VA | pool | role |
|---|---|---|---|
| func_80024AD8 | 0x80024AE0 | TIM | the boot texture pre-load (cache D_800ABACC, the D_800CD634 table) |
| func_8002DEDC's walk | 0x8002DF68 | TIM | the 273 sprite descriptors |
| func_800250B0 | 0x800250B8 | TIM (runtime) | the runtime texture-load service: func_8002F9B0 parse to stack, {0x10, 4} args, func_80024F28(D_800CF154, parsed, 0xC, 0x8) upload |
| func_8003003C | 0x80030050 | TIM (runtime) | the mode-dispatched texture setup: cache **D_800ABBF4**, parse into D_8014417C, GetTPage, 4-way dispatch on a1 (== 1 -> func_800300DC, < 2 -> func_800300BC, ...) |
| func_8002DE3C's walk | 0x8002DE7C | TMD | the 307 model payloads + GsMapModelingData |

## 5. The TMD record's +0xC and the model node's count

The func_8002F368 runtime lookup (pass 65) returns the TMD texrec with
*out1 = the node's attr word and *out2 = the node's +0xC value. This
pass pins what the callers DO with it: the func_8002E318-band caller
(after the miss check) runs `GsInitCoordinate2(s1+0x14, coord)`,
stores the texrec at s1+0x64, then **`GsLinkObject4(texrec + 0xC, s1+
0x4, 0)`** — the TMD record's +0xC is the GsOBJ4 object table the
linker walks. So the model node's +0xC "small count" {0, 8, 9, A, B}
(pass 65) is the model's OBJECT (ship part) COUNT handed to the
GsLinkObject4 chain — parts-per-model, not bytes or sub-models. (The
exact arg wiring of the count into the second caller 0x8002E508's
band is flagged; the +0xC = the OBJ4 table is verified in this body.)

## 6. Corrections this pass banks

- Pass 63's "pointer array at gp+0x54 = D_800AB2C0, splat-emitted as
  an empty-string cell" reading is refined: D_800AB2C0 is not a
  RAM-built pointer array at all — it is the loaded PACK FILE's base,
  whose on-disc offset table plays the array's role, and the resolver
  adds the pool base to the aligned offset.
- Pass 65's asset-namespace statement ("one asset-record namespace
  backs BOTH the sprite texture build AND the model TMD") is sharpened
  to TWO packs: the TIM pool backs the sprite descriptors (and is
  freed before the TMD pool is loaded — the namespaces are SEQUENTIAL,
  never co-resident), the TMD pool backs the models. The gp+0x54
  pointer array the sprite build uses = the TIM pack's own offset
  table.

## 7. Verified vs inferred

Verified (instruction-level): the pool cell's two writers and the
free; the loader's full chain (CdSearchFile, the sector rounding,
malloc(0x66000), memset, the four func_8005Fxxx CD calls and the
completion poll); the retry budget 0xFFFFFFF; func_80024910's complete
body incl. the -1 guard and both align paths; the two raw-word call
forms (0x0C0091D8/0x0C0091CE) and their four sites; the name-pointer
cells' words (0x80020000/0x80020014) and the two .asciz strings; the
boot flow's eight steps in order; all five resolver callers with their
VAs; func_80024AD8's cache cell D_800ABACC, parse target D_800CF134
and the D_800CD634 stride-0x24 build; func_800250B0's upload shape;
func_8003003C's cache cell D_800ABBF4, parse target D_8014417C and the
mode dispatch heads; GsLinkObject4(texrec+0xC, ...) in the
func_8002E318-band caller.

Inferred (flagged): the TIM/TMD pack INTERNAL record layouts beyond
the anchor points (+0x4 = the TMD header for GsMapModelingData, +0xC =
the OBJ4 table — the TIM chain's byte layout inside func_8002F9B0's
parse is its own lane); the 0x60000 constant's role in the read setup;
the intended C argument of func_80024AD8 (the a0 crossing the loader
boundary); the negative-offset align path beyond the -1 sentinel; the
count's exact arg wiring at the second runtime caller; whether any
LATER load replaces the TMD pack (the two boot loads are the only
raw-word sites — a runtime re-load would need another func_80024760
reference, none exists).

## 8. Next specific questions

1. func_8002F9B0's parse layout (the TIM chain's field map — what the
   D_800CF134/D_8014417C targets receive; pairs with func_8002F838's
   descriptor build).
2. func_80024F28's body (the runtime texture-upload helper behind
   func_800250B0 — its D_800CF154 target and the {0xC, 0x8} args).
3. func_8003003C's four mode arms (the D_8014417C setup variants and
   their callers — who calls the mode-dispatched texture setup at
   runtime).
4. D_800ABACC/D_800ABBF4's readers (the two cached record pointers —
   which render paths consume them).
5. The GsLinkObject4 chain's consumer (s1's structure = the runtime
   model instance; the count's walk length).
6. The EU twin sweep (standing): the pack names, pointer cells and
   loader VAs in g3_eu (expect the same two-file flow).
7. When disc links return: the fresh-set FIRST re-provisions baselines/
   (disc_return's witnessed gates), then runbook Phase A/B, then Phase
   D in order per docs/DISC_RETURN_RUNBOOK.md (func_8006AF70
   owner-gated SKIP without the owner call).
