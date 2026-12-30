# G3 the slot-0x60 op-row sequencer + the attract-demo spawn queue + the
# class-0x28 negative proof (pass 160, 2026-12-31)

Window cron-agent-loop-202612310610 (job 540513 fire 79, first item).
Closes pass 158's Next (1)/(2): *the class-0x28 creator* + *slot 0x60's
chain (func_80034DA8 -> 8003375C -> 800339A4/8003379C -> 800337E4/800338E8)*.

HEADLINE: **class 0x28 has NO creation path in retail — the pass-158
slot-0x28 PRNG-burst emitter (func_80037E10) is a DEFENSIVE DEAD ENTRY.
Every class-store site in the g3org band is either an immediate {0x29 x1,
0x30 x2, 0x31 x10, 0x38 x2}, a desc-sourced `lhu desc+0` (the two
creators), or a zero store (the frees + the tick walk's active re-zero);
the 48-desc census carries no 0x28/0x29. The live 0x2x lane is the
func_8003468C reclass -> 0x29 only. Slot 0x60 itself decoded end to end:
one 0x18-byte op row per tick (anchor re-base + target-set/move sub-ops,
jtbl_800215D4, the +0x18 cursor advance), then a bit-15 latch flips the
object to the 2-byte gate-command stream (the SIGNED window -0xA..-2,
jtbl_80021638's nine mode/sound workers, unknown gates kill), all fed by
the ATTRACT-DEMO SPAWN QUEUE (the master 0xC-byte event lists
D_80076D7C/D_80076DA0, the anchor D_800B9130, the two time-tagged spawn
lanes D_800B9050/D_800B9220, and the class-1/2/3 render-marker ticks
whose req +0x18 script pointer is never read).**

## 1. The tick walk (the dispatch layer)

- func_80031C54 walks the D_80178CC8 pool (s0 += 0xAC in the jalr delay
  slot), reads the class = `lh 0(s0)`, and calls `D_8009740C[class](s0)`
  through jalr; the PRNG step func_800323CC (the D_800B9440 = 5n+1
  counter) runs after EVERY tick; 124 slots (slti 0x7C), s1 counting.
- **func_80031CB0 (the default tick) = `sh zero, 0(a0)` — THE ACTIVE
  RE-ZERO**: any object whose class has no live handler is freed by the
  walk itself. func_80031CB8 (slot 0x07) = the bare jr/nop pass tick.
- The class-1/2/3 ticks func_80031CC0/CE0/D00 call the render-record
  appenders func_80032BC0 / func_80032C40 / func_80032C00, the last
  wrapping func_80032C60 with a1 = 3 — the class halfword IS the record
  TYPE for these three (see §5).

## 2. THE CLASS-STORE CENSUS + the 0x28 negative proof

A programmatic scan of both band files (func_80031ACC.s + func_80034BA8.s)
found every `(ori|addiu) reg, zero, imm` that feeds an offset-0 halfword
store within six instructions:

| class | count | sites (the ori/addiu VAs) |
|---|---|---|
| 0x29 | 1 | 800346EC (the func_8003468C reclass) |
| 0x30 | 2 | 8003787C, 80037D18 (the death-path reclasses) |
| 0x31 | 10 | 80032910, 800353B8, 80037C10, 80037F4C, 8003839C, 80038858, 8003AAD0, 8003B2A8, 8003B4C4, 8003B714 (the flash-child spawns) |
| 0x38 | 2 | 8003A91C, 8003AF20 (the debris initializers) |
| 0x28 | **0** | — |

The non-class small stores banked separately: 0xE @8003C298 (the record
type word in the append tail), 0x8 @8003CD08 and 0x1 x2 @80040B44/80040BB0
(other structs). A repo-wide grep for `ori/addiu reg, zero, 0x28` across
all eight modules hits only string parsing (0x28 = '(' at 8002CB08) and
byte counts — no class store.

The two creators' class stores are DESC-SOURCED: func_80031F5C (f60 =
D_80096E40[lh req+0]; class = `lhu desc+0` -> `sh 0(s0)` @80031FB0) and
func_8003229C (f60 = D_80096E40[lh req+2]; the same desc+0 read). The
desc census (first-statement semantics — see §6) confirms pass 158's
fact Z: 129 entries -> 48 distinct pointers, **no desc carries class
0x28 or 0x29** (the two 0x71 descs = D_80094C6C + D_80094DD8; 0x60 x11,
0x18 x6, 0x71 x2, 0x1C x3, 0x1D, 0x19 x2, 0x12 x2, 0x13 x2, 0x68 x2,
0x70 x2, 0x80 x2, 0x81 x2, 0x88 x2, singles 0x10/0x14/0x20/0x50/0x78/
0x79/0x89/0x90/0x98/0xA0, the three 2-byte minimal descs 0x78/0x81/0x13,
and the 0x800B88xx records that double as sequencer-list entries).

CONJUNCTION: no immediate 0x28 store + no 0x28 desc + desc-sourced
creators + the walk's re-zero default => **nothing in retail can create
a class-0x28 object** => the slot-0x28 tick func_80037E10 is a DEFENSIVE
DEAD ENTRY (the table row exists so a stray 0x28 would still be handled,
but the dispatch is unreachable). The 0x2x family's live spawner is the
func_8003468C reclass -> 0x29 only. (Pass 158's Next (1) closes NEGATIVE.)

## 3. THE ATTRACT-DEMO SPAWN QUEUE (what feeds the band)

- **func_80031ACC (the init)**: lh D_800B8ED0 (the attract config from
  func_80031978) == 0 -> D_800B9178 = D_80076D7C (the master list A) +
  D_800B8D88 = D_8009738C; != 0 -> D_80076DA0 (list B) + D_800973D4;
  D_800B8DC0 (the event index) = D_800B8D90 = 0.
- **func_80031D3C (the master walk)**: the 0xC-byte entries {u16 time,
  u16 pad, u32 -> D_800B9220, u32 -> D_800B9050}; while lhu D_800B90A0
  >= time: **sh time -> D_800B9130 = THE PHASE ANCHOR** (the relative
  phase starts at the event time), sw the two pointers, D_800B8DC0 += 1,
  jal func_80032550, cursor += 0xC, loop.
- **func_80031DC0 (the relative phase)**: D_800B8ED8 = lhu D_800B90A0 −
  lh D_800B9130 (the slt clock < anchor branch -> func_80031DF8) — the
  WRAPPED-u16 comparison base every gate in the band uses.
- **func_800321D0 + func_800321FC (the spawn lane)**: the D_800B9050
  8-byte entries {u16 tA, u16 pad, u32 req}; sltu phase < tA -> wait;
  else jal func_80032248(req) — the pass-158 creator — and the cursor
  += 8 while phase >= the next tA (the catch-up loop).
- **func_80031E08 (the second lane)**: the D_800B9220 8-byte entries
  {u16 t, u16 a2, u32 ptr}; fires on t == phase or t == phase − 1 (jal
  func_80031E78), gated by lh D_800B8ED0 == s2 with the 0x157E constant
  (the arm/halt pair — the detail stays open).
- **func_80032550**: D_800B8AE0 = D_8009780C[D_800B8DC0] (the per-event
  word — the pass-156 D_800973D4 "{5063, mode 1} -> {7750, floor −1536}"
  rows live in this family: {u16 t, u16 a2 -> D_800B8E90, u32 a0 ->
  D_800B8D70} via func_80031BE0).

The master lists (config 0 = D_80076D7C): two events at t 0/0x1201 on
the D_800B884C/D_800B8200 pair; config 1 = D_80076DA0: two events at
t 0/0x189E on the 0x80092224/D_80076810 + 0x800939F4/D_80076C7C pairs;
both terminated by the 0xFFFF sentinel. **D_800B8200 = {0xFFFFFFFF,
0x0000FFFF} = the EMPTY config-0 spawn lane** (the tA gate 0xFFFF never
passes). The config-1 lanes: D_80076810 = the wave list (tA 0x25E x6 ->
desc-0x40 reqs, then 0x414/0x4CC/0x56C...); D_80076C7C = the +12-interval
wave (0x596, 0x5A2, ...) of desc-0x4B reqs. The req records: D_80076490
= {gate 0, desc[0x40] (class 3), pos (0xB61, 0x87F, 0x2E65), angles 0,
script D_800B80E8}; D_80076918 = desc[0x4B] (class 0x81).

## 4. Slot 0x60 — the op-row sequencer (func_80034DA8)

Per tick: bit 15 of f24 SET -> the gate walker (§4.3); CLEAR -> ONE op
row, then **f24 |= 0x8000 (the latch)** — the object consumes one row on
its first tick and runs the gate stream forever after; a nonzero return
anywhere -> func_80034F5C = `j func_80034F7C` with the DELAY
`sh zero, 0(s0)` = THE FREE.

### 4.1 The op rows (func_8003375C -> func_800339A4, the 0x18 stride)

- s1 = lw 0x5C(s0) (the op-row cursor, set at creation = lw req+0x18
  alongside f54/f58); op = `lh 0(s1)`; **negative = THE TERMINATOR**
  (the return -> the free).
- f44 = lw 0x4(s1) (the word param); sel = lhu 0x8(s1), whose low 2 bits
  pick the coordinate mode (0 -> func_80033B28, 1..2 -> func_80033B88,
  >=3 -> printf) and low 3 bits pick the sub-op through **jtbl_800215D4**
  (7 entries: [0] func_80033BE0, [1] func_80033D10, [2] func_80033E80,
  **[3] func_80033AFC = the error row**, [4] func_80033C1C, [5]
  func_80033E10, [6] func_80033EBC). ALL six blocks end `j func_80033B0C`
  with the DELAY `addiu s1, s1, 0x18` — every consumed row advances the
  cursor; func_80033B0C stores f5C = s1 and returns 0.
- The coordinate modes: func_80033B28 = **THE ANCHOR RE-BASE** (f4 = lh
  f6 + D_801788CC, f8 = lh fA + D_801788D0, fC = lh fE + D_801788D4 —
  position = field + the shared anchor triple the slot-0x14 band writes;
  func_80033B88 = the inverse read-back).
- The sub-ops: [0] func_80033BE0 = f48/f4C/f50 = lw row+C/10/14 (the
  absolute word target); [1] func_80033D10 = f4A/f4E/f52 = lhu row+C/10/
  14 + jal func_80033FF8; [2] func_80033E80 = the same + jal func_80034010
  (the ROTATE arm); [4] func_80033C1C = the f26 branch (f26 == 0 ->
  f48/f4C/f50 += lw row+C/10/14; f26 != 0 -> the halfword base + the
  optional func_8003360C transform + the anchors); [5] func_80033E10 =
  jal func_80033D4C then the halfword DELTA add; [6] func_80033EBC = the
  mode-branchy base-set.
- The mode helpers: func_80033FE4 (f26 = 0, f24 &= 0xBFFF), func_80033FF8
  (f26 = 1, f24 &= 0xBFFF), func_80034010 (f26 = 1, f24 |= 0x4000) —
  **f26 = the WORD/HALFWORD target mode, f24 bit 14 = the ROTATE flag**.

### 4.2 The per-tick movement (func_8003379C)

Zeroes f34/f38/f3C/f40 + f72/74/76, then jal func_800337E4 (the
target-delta recompute over f48/f4C/f50 vs f4/f8/fC in the f26 shape,
the f24-bit-14 transform variant, jal func_800334FC the mover, then f78
= lhu D_800B8E68, f7A = lhu D_800B8E78) + jal func_800338E8 (dispatches
f24 & 3: 0 -> f10/f12 = f78/f7A; 1 -> f10 = D_801788F4; 2 -> f10 = 0;
3 -> f10 = D_801788F4 with f12 = f7A; else printf).

### 4.3 The gate-command stream (func_80034DF0 -> func_80034FCC)

- The walker: cursor = lw 0x54(s0); gate = lhu 0(cursor); **sltu lhu
  D_800B8ED8 < gate -> WAIT** (func_80034E3C: f6A += 1, no consume);
  else jal func_80034FCC(s0, &cursor); nonzero -> the free; else the
  advanced cursor -> f54 and LOOP (multiple gates can fire in one tick).
- **func_80034FCC: idx = s16(gate + 0x11)**; `sltu 0x11 < idx` -> the
  default (func_80034B14 = return −1 -> the tick's bnez -> THE FREE);
  else jr **jtbl_80021638[idx]** (18 entries): [0..6]+[16]+[17] = the
  default, [7..15] = the nine command workers.
- The command map (gate −0xA..−2):
  - −0xA -> func_80034D08: f24 |= 0x400; the cursor += 6 (a word arg);
    f76 = the sign-split arg, f80 = |f14 − arg|.
  - −9 -> func_80034CBC: f24 &= 0xDFFF; f7E = the halfword arg.
  - −8 -> func_80034C70: f24 |= 0x2000; f7E = the arg.
  - −7 -> func_80034C24: f24 &= 0xEFFF; f7C = the arg.
  - −6 -> func_80034BD8: f24 |= 0x1000; f7C = the arg.
  - −5 -> func_80034BA8: f24 &= 0xF3FF (clear bits 10-11).
  - −4 -> SsGetNck: **the symbol here carries the STUB body f32 = 0**
    (a psyq-name/carve mismatch to curate).
  - −3 -> func_80034B74: **a 4-BYTE carve stub (addiu sp only, no tail)**
    — curate.
  - −2 -> func_80034B24: f32 = 1, f68 = 0.
- THE GATE COMMAND WINDOW: the only surviving gates = the SIGNED
  −0xA..−2 (u16 0xFFF6..0xFFFE); any other value -> the default −1 ->
  THE FREE. **The gate/op halfword space is SIGNED and the phase
  comparison is the wrapped-u16 sltu — the negative offsets fire in the
  phase-wrap window.** The f32/f68/f7C/f7E/f24-bit fields tie this band
  to the 0x71 band's f32/f68 (pass 158's func_80037530 consume shape).

## 5. The class-1/2/3 render markers (the reqs' real payload)

func_80032C60(a0 = the object, a1 = the type 1/2/3): gate lh D_800B91D0
!= 0; the count cap 0x2F4 (756) + printf; tag = lhu f30 — **f30 == type
AND lhu D_800B90A0 < 0x21C0 -> the 0x1C2 tag variant** (pass 157's
"family 1" split); the record {type, tag, f4/f8/fC, f10/f12, +0x14 =
f14, +0x16 = 4}; cursor += 0x18, count += 1 — feeding the pass-159
consumer's pool. The class-1/2/3 ticks NEVER read f54/f5C, so the req
+0x18 script pointer is DEAD WEIGHT for these classes (the config-1
waves' four-byte "script" tokens = unconsumed data).

## 6. The census methodology note

The first-statement semantics matter: a desc's class = the FIRST
`.word`/`.short` statement of its dlabel (`& 0xFFFF` for .word), NOT the
first `.short` anywhere in the body — the mixed-statement descs (e.g.
D_80094C6C = `.word 0x00220071` followed by .short rows) misparse under
the latter rule (an earlier ad-hoc read produced a phantom 0x03 class
for the 0x71 desc D_80094C6C). Pass 158's hw16-from-word-map approach
and this pass's first-statement read AGREE on the census.

## 7. The EU mirror

func_800349C8 = the slot-0x60 tick twin (JP −0x3E0): the same bit-15
latch, func_8003337C = the op walk twin, func_80034B7C = the bail twin;
func_80034A10 = the gate-walker twin over lhu **D_800B96EC** (the EU
relative phase) with the same sltu/loop shape; the f6A wait-counter twin
@80034A5C; func_80034BEC = the command dispatcher twin.

## 8. Next

1. func_800334FC (the mover — the delta-triple integrator) + the
   D_800B8E68/D_800B8E78 pair + the D_801788F4/F6 globals (who writes
   them).
2. The second lane's func_80031E78 + func_80031F5C's full body (the
   req+2 & 7 dispatch, the 0x1C2-tag f30 source) + the 0x80092224/
   0x800939F4 lists (the config-1 second-lane payloads).
3. func_80032584 (the func_80031DF8 arm) + D_800B8D70/D_800B8E90 (the
   mode/floor timeline consumers) — the pass-156 mode-timeline close.
4. The slot-0x13/0x14 ticks (func_8003B2D4/func_8003B574) + the live-slot
   census cross-check (the pass-158 doc's 0x50-entry count vs this
   pass's 82-entry count — the distinct/entry distinction).
5. The SsGetNck/func_80034B74 carve oddities -> the curation lane.
6. THE STALE SWEEP (43 rows) as the Law Zero standing surface; the
   fresh-set request rides the report (day ~85).
