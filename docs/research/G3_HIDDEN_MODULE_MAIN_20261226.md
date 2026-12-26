# G3 hidden module main — the theater-lane rewiring (pass 144, 2026-12-26)

Window cron-202612261410 (job 540513 fire 65). Closes the worklog fire 64
Next (1): *the jp theater-bank fill lead — the four-bank walker program
`func_8002E7F8..8002EA84` end to end (what feeds `*D_800B8AC8`/`D_800B8AD0`,
the setters' callers, walker reachability).*

HEADLINE: **the g3org_jp module main is misclassified as data**, and the
labeled-symbol census could not see it. Decoding the raw `.word` lines
(the pass-14 "data-row j/jal encoding sweep" technique, applied to a whole
function band) re-wires four pass-141/142/143 verdicts:

1. the "unreferenced" setters (`0x8002EAD4 -> D_800B8AC8`,
   `0x8002EB74 -> D_800B8AD0`) are **called from main** with static
   image-list pointers;
2. the "dead" jp texture builder `func_8002549C` is **called** (a0 = 0);
3. the "entry-less" resource retry chain `func_80025124` is **called 3x**;
4. the "entry-less" mode dispatcher `func_80023100` and the coordinate
   initializer `func_8002E700` are **called**.

The four-bank walker itself is **live** (a render step of the per-tick
frame program), and its two data feeds resolve to **static image lists**,
not to the disc resource chain. eu ships the byte-parallel walker program
**unwired** — a real jp/eu structural difference, opposite in direction to
the pass-142 resource-chain split.

Read-only; 109 byte-verified facts in
`scripts/pass144_hidden_main_rewiring.py` (tags A–F). No C/asm/yaml edits;
no renames; no match claim changed.

## 1. The hidden jp main

`config/splat.g3org_jp.yaml` pins the payload at t_addr 0x80020000 with
**entry pc0 = 0x8004538C**. That entry is the crt0 BSS-zero loop:

```
8004538C  lui v0, %hi(D_800B8970)   ; BSS start
80045394  lui v1, %hi(D_8017FBB8)   ; BSS end
8004539C  sw zero, 0(v0) ... loop   ; zero-fill
```

so the module BSS is `[0x800B8970, 0x8017FBB8)` (0xC7248 bytes) — which
contains `D_80151678` (the walker's sprite/coord block), `D_801551B6`
(the walker's trio-cell table), `D_801553F0` (the per-buffer work areas,
0xE100 stride) and `D_80178BD4` (the 0x14-stride GsOT array). All
zero-initialized.

The crt0 continuation (`jal` 0x80048930 @80045418, `jal` 0x80022DF8
@8004542C) is itself misclassified as data (`data_800453B8.data.s`). The
second target, **0x80022DF8, is the module main** — and it sits between
`jtbl_80022DCC` and `func_80023100`, where spimdisasm emitted raw words
(the address has no symbol, so the labeled census saw nothing):

```
main (0x80022DF8, hidden in data_8002332C.data.s / data_80023000.data.s):
  jal 0x80045384            (crt0 helper)
  jal 0x800488A0            (a0=2)
  jal 0x80047AB4            (s0=4)
  jal 0x80027234
  jal 0x80031978            (a0=1)
  jal 0x80024C00            <- GsDefDispBuff graphics init (LIVE)
  jal 0x80030918            (a0=2)
  jal 0x80025124            (a0 = lw(0x8007EC44))  <- resource retry #1
  jal 0x8002549C            (a0=0)                 <- THE "DEAD" BUILDER
  jal 0x80025D58            (a0=1)
  D_800B8AD0 = 0x80070A38   (setter 0x8002EB74 @80022E64) <- LIVE
  jal 0x8002EB84            (a0=0, a1=0xBD)        <- TMD walker 2
  jal 0x80025124            (a0 = lw(0x8007EC48))  <- resource retry #2
  jal 0x8002EB84            (a0=0xBD, a1=-1)       <- TMD walker 2 again
  jal 0x80030E34            (0x5A,0)(0x5B,1)(0x5C,2)
  jal 0x800250FC
  jal 0x8002AAD4
  jal 0x8002AF6C            (0x5A,0x5A)
  jal 0x80025124            (a0 = lw(0x8007EC4C))  <- resource retry #3
  D_800B8AC8 = 0x8006EC60   (setter 0x8002EAD4 @80022EEC) <- LIVE
  jal 0x8002EAE4                                   <- TMD walker 1
  jal 0x8002E700                                   <- coordinate init
  jal 0x80023100                                   <- the "entry-less" dispatcher
  jal 0x80030A60            (a0=1) ... [0x80023000 band:
  jal 0x8002B3C8, 0x8002BA48, 0x80048DF4, 0x80040108,
  0x800234E0, 0x8002728C, 0x8002B480, 0x80030918, 0x800250FC,
  0x80047BA8, 0x800489F0, 0x80048510, 0x80060C80, 0x80067CB4,
  0x80067D58, 0x800489C0, 0x800488F0, 0x80048910] then return
```

The band spans 0x80022DF8..0x80023100 (0x304 bytes) plus the separate
0x80023000..0x80023100 band. Both are tracked as raw words today; retitling
them (a yaml/scan pass) is owner-relevant and left unclaimed here.

eu's contrast: the eu crt0 (`func_80044FAC`, BSS `[0x800B9178, 0x8018049C)`)
calls **`func_80022E2C` — a LABELED function** (data_80044FD8.data.s holds
the same jal encoding, but the target had a symbol, so splat rendered the
call and the whole eu program as real functions). The eu/jp "asymmetry" in
pass 143's census was a **symbol accident**, not a structural one.

## 2. Corrected verdicts

| Pass-142/143 verdict | Now |
| --- | --- |
| "jp builder func_8002549C dead (0 refs)" | **LIVE** — main @80022E4C, a0 = 0 |
| "retry func_80025124/25140 zero callers" | **LIVE** — main @80022E44/E80/EDC, args = `lw(0x8007EC44/48/4C)` |
| "jp resource chain entry-less; gp+0x54 never written in retail" | the chain is **init-wired from main**; the resolver's `gp+0x54` block is loaded in retail |
| "setters unreferenced; *D_800B8AC8/D_800B8AD0 stay NULL" | **LIVE** — set to the static lists 0x8006EC60 / 0x80070A38 |
| "func_80023100 entry-less" | **LIVE** — main @80022F04 |
| "the boot mirror + jp staging are shipped-but-unreachable" | unchanged (separate question — the staging functions still show no labeled or encoded refs from main's list) |

## 3. The four-bank walker program, end to end

`func_8002E764` (g3org_jp, inside func_8002AF84.s) is a **per-tick render
step** of the master frame program: the mode machine `func_80034BA8` calls
`func_800239A0` (the render-frame prologue: `GsSetRefView2(D_800D94F8)`,
`D_800B8978 = GsGetActiveBuff()`, `func_8005B07C(&D_801553F0 + buf*0xE100)`,
`GsClearOt(0, 0, &D_80178BD4 + buf*0x14)`), whose step chain then runs
`func_80023CAC`, `func_8002FC2C`, `func_800307C8` (the pass-141 credits
printer), `func_8002FD44`, **`func_8002E764`**, `func_8002F69C`,
`func_8002F924`, `func_80030130` — each with a0 = the active GsOT
(s0 = `&D_80178BD4` pinned at 800239E0).

Program shape (`func_8002E764..func_8002EA84`):

- **Gates**: `lh D_800B93C8` (non-zero) and `lh D_800B8DA8` (non-zero),
  both written by the mode machine `func_80034BA8` (10+ sites); the 4-bit
  bank mask `D_800B90B0` (written by `func_8002444C` @8002444C and 4
  func_80034BA8 sites) selects banks via `srav`/`andi 1`.
- **State**: an 8-tick phase counter at `gp+0x10C` (incremented, reset at 8).
- **Block**: `D_80151678` = {4 × 0x24-byte GsSPRITE records @+0x00..0x90;
  4 × 0x50-byte GsCOORDINATE2 records @+0x90..0x1D0} — the coords are
  initialized once by `func_8002E700`/`func_8002E724`
  (`GsInitCoordinate2(0, coord)`, bound `slti s1, 0x1D0`) from main.
- **Per bank k = 0..3** (`slti s3, 0x4`; strides: sprite +0x24, coord +0x50,
  trio cell +0x8C):
  1. read three halfwords from the BSS trio table
     `D_801551B6/BA/BE + 0x8C*k` into sp+0x50/54/58;
  2. `func_8003360C(&c0,&c1,&c2)` then `func_8004523C(&c0,&c1,&c2)` — the
     two transforms over the cell pointers;
  3. write the results into the coord record:
     `coord+0x00 = 0`, `coord+0x18 = c0`, `coord+0x1C = -c0`,
     `coord+0x20 = c1`;
  4. `GsGetLs(coord, ls)` + `func_80047140` + `func_8004757C(ls, in, out)`
     + `func_800471E0` (the libgs local-screen projection);
  5. perspective divide: `screen = out * lh(D_800B8D68) / out_z` for both
     axes;
  6. clamps: x to [-0xF5, 0xF5], y to [-0x55, 0x55] (a 0xEA/0xAA window);
  7. **OT-layer select**: `idx = 0x100 + k*4 + {0x101 if phase < 4;
     0x102 if phase >= 4 && mode == 1; 0x100 otherwise}`;
  8. `func_8003007C(idx, &out)` — the static-list resolver (below);
  9. copy the resolved record's 0x24-byte GsSPRITE template (record+0x10)
     into `D_80151678 + 0x24*k`;
  10. patch the sprite's x/y (+4/+6), publish them to `D_800B8EA8/EB0`,
      `GsSortSprite(spr, ot, ...)`.

`func_8003007C` walks `*D_800B8AD0` as **0x34-stride records
{key@+0, value@+0xC}** (advance +0x34 at 800300B4), returns the matching
record+0x10 and stores the value to the out pointer.

## 4. The static lists

- `D_800B8AD0` = **0x80070A38** (image data): **285 records × 0x34** (to
  0x8007441C). Record k = {key@+0x34k, model-idx@+0x34k+4, then the
  0x24-byte GsSPRITE template @+0x34k+0x10}. Keys: 0x65; 0x100..0x10B
  (the walker's exact key domain, values 1); 0x144/0x147..0x14C;
  0x120..0x123; 0x16B..0x16F; ... Model indices 2..35+. **Every template
  span is zero in the image** — the sprite templates are runtime-filled
  (or the sprites render blank); no other static writer of the list.
- `D_800B8AC8` = **0x8006EC60** (image data): starts {1, -1, 0x40, ...} —
  for TMD walker 1 the first record's index word is **-1** (empty list);
  further -1 sentinels at +0x68/+0x16C.
- The TMD walkers read the same blocks with a **0x14-stride
  {idx@+4, ptr@+0x10} view** and an `a0*12` base offset (walker 2 called
  with a0 = 0 and 0xBD). The dual-view record semantics are the open
  decode.

So the answer to the lead: **the four-bank walker's banks are filled from
image data** (the static key/template table), not from the disc resource
chain; the walkers' model-mapping side *does* go through the (now live)
disc chain via `func_800252D4` (`gp+0x54`).

## 5. The eu twins

- eu walker program present and **byte-parallel**: loop head
  `func_8002E580` (mask cell `D_800B98C4` = jp `D_800B90B0` twin; trio
  `D_80155AA6/AAA/AAE` = jp `D_801551B6/BA/BE` + 0x8F0; transforms
  `func_8003322C`/`func_80044E5C`; advance `func_8002E80C` = jp
  `func_8002EA84` encoding-for-encoding), sort tail `func_8002E7FC` = jp
  `func_8002EA74`.
- **Unwired in eu**: zero labeled references to `func_8002E580` anywhere
  in g3org_eu. eu main (`func_80022E2C`) calls a **different step set**
  (13 steps @800239D8..80023B40: `func_8002EA08` — a jtbl record walker
  over D_801471F4/D_8014DDF4/D_80174104 gated by `lh D_800B975C` —
  `func_8002F2C4`, `func_8002FC30`, `func_80030090`, `func_8002F944`,
  `func_80023CC4`, `func_8002F9B4`, `func_80030410`, `func_8002FACC`,
  `func_8002E4EC`, `func_8002F424`, `func_8002F6AC`, `func_8002FEB8`).
- eu still wires the *init* half from main: retry `func_8002513C` ×3,
  builder `func_800254B4`, walker-2 twin `func_8002E90C` ×2, setter
  `func_8002E85C` (→ `D_800B92D0`), walker-1 twin `func_8002E86C`,
  dispatcher twin `func_80023118`.

The jp/eu structural split for the theater band is therefore the **reverse
image** of the pass-142 resource-chain split: there eu was wired and jp
wasn't (now corrected — both are wired); here **jp runs the four-sprite
walker and eu ships it dead**.

## 6. Consequences

- The pass-141 "theater-bank fill" open question narrows: the jp banks of
  the four-sprite band are image-data fed; the pass-141 *glyph* template
  banks (8/8/12/16 px) are built by the now-live builder
  `func_8002549C`/`func_800254B4` from the (now live) loaded resource
  block. The remaining residue is runtime: the trio cells
  (`D_801551B6+0x8Ck`) have no static writer, and the static template
  spans are zero — whether a runtime patcher fills either is the next
  read.
- The reachability census must decode **raw `.word` lines as instructions
  (j/jal encodings) in every data file** — the pass-14 lesson (g3_jp main
  0x80022548) now generalizes: g3org_jp's main hides the same way, and any
  module's main can. Labeled-only census verdicts ("entry-less") are
  provisional until the sweep runs for that module.
- The boot-mirror (pass 143 HEADLINE 2/3) and staging-cluster (HEADLINE 4)
  verdicts used the same labeled census — they are now **provisional**
  until the encoding sweep is re-run on sces_00269/slps_00270. (The
  pass-143 census *did* scan data files, but only for labeled forms.)

## 7. Facts and tooling

`scripts/pass144_hidden_main_rewiring.py` — 109 byte-verified facts,
tags A (hidden main decode + setter args, 17), B (the four-bank walker
program + resolver, 38), C (setters, cells, static lists, 10), D (eu
twins + eu main calls, 21), E (the live jp chain, 16), F (crt0/BSS
bounds, 7). Read-only; asserts address+encoding pairs from the tracked
.s files; no file written.

## 8. Open items

1. The TMD-walker 0x14-stride view + `a0*12` offset semantics over the
   0x34-stride blocks.
2. Runtime writers (if any) of the trio cells `D_801551B6+0x8Ck` and the
   template spans of the 0x80070A38 table.
3. The mode-machine gate contexts: which modes arm `D_800B93C8`,
   `D_800B8DA8`, `D_800B90B0` (func_80034BA8 write sites).
4. The eu step-set mapping (13 steps, incl. the jtbl record walker
   `func_8002EA08`) vs the jp 8-step chain.
5. Retitle 0x80022DF8 = main (yaml/scan pass, owner-relevant).
6. The encoding sweep for the remaining modules' mains (slps/sces/
   mainmenu/g3) to re-ground every "entry-less" verdict.
