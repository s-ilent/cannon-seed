# G3 the 0x7-band keys' consumers — the SLAVE_ENTRY sprite set, the type
# mapper, the 0x710 digit selector, and the twin-list TEXT verdict
# (pass 151, 2026-12-28)

Window cron-202612282210 (job 540513 fire 72). Closes pass 150's Next (1)
(= pass 147's fire-68 Next (2)): *the 30 unconsumed 0x7-band keys
(0x701..0x706, 0x709..0x720) — the mode-machine runtime key spaces?* and
pass 150's Next (2) (fire 68's Next (3)): *the twin list D_801520A8 (count
gp+0x936, appender func_80041B48 with 1 caller) — its consumer — a second
func_8002F53C-shaped chain?*

HEADLINE: **the 0x7 band is the SLAVE_ENTRY screen's sprite set.** The
mode-machine render step `func_800239A0` calls the slave-screen renderer
`func_800437A0` (a 12-way dispatch on the `system_mode` byte D_800B8F78),
whose mode 3 = SLAVE_ENTRY walks four seat objects and appends 0x7-band
keys to the MAIN 6-byte sprite list through two producers — a per-object
**type mapper** (`func_80043C44`: type 2 → keys {0x702, 0x706}, type 4 →
{0x703, 0x705}, types 1/8 → {row index, 0x705}, with the 0x701/0x704
stores **dead in delay-slot clobbers**) and a **digit selector**
(`func_8004421C`: key = 0x710 + idx·4 + the slot-0x11 registry halfword).
The keys then flow through the already-decoded chain `func_8002F53C` →
`func_8003007C` — the same list pass 147 traced, just never followed to
its source. And the twin list is **not** a sprite chain at all: it is the
**centered-TEXT list** (string pointer, x, y) rendered per character
through `func_80025E94`.

Read-only; 61 byte-verified facts in
`scripts/pass151_slave_entry_sprite_keys.py` (tags A–H). No C/asm/yaml
edits; no renames; no match claim changed.

## 1. The type mapper (tag A)

`func_80043C44(a0 = object, a1 = row index, a2 = y)` — splat split
`func_80043C44/80043C84/80043CA0/80043CA8/80043CB4/80043CC0/80043CC8` =
one program:

```
v1 = lh +0xE(a0)                    ; the object TYPE field
type 1:  j func_80043CCC, delay s1 = 0x705    ; s0 untouched = caller's row index
type 2:  s0 = 0x702; j func_80043CCC, delay s1 = 0x706
type 4:  s0 = 0x703; j func_80043CCC, delay s1 = 0x705
type 8:  j func_80043CCC, delay s1 = 0x705    ; s0 untouched
default (type 0):   s0 = 0x704; j func_80043CC8, delay s0 = -1   ; DEAD store
default (type 3/5/6/7): s0 = 0x701; j func_80043CC8, delay s0 = -1 ; DEAD store
join func_80043CC8: s1 = -1
```

The two `0x704`/`0x701` stores are **dead code**: each sits immediately
before a `j func_80043CC8` whose delay slot re-assigns `s0 = -1`, and the
delay slot executes before the target — the constants never survive into
any append. The default arms therefore deliver the skip-marker pair
{-1, -1} (the appender's bit-15 sign-guard turns a negative key into 0,
which the getter misses). `s0` on the type-1/8 arms is the mapper's own
`s0` = the caller's second argument (the row index 0..3) — keys 0..3 are
getter misses, so types 1/8 draw only the gated second sprite.

The hand-off `func_80043CCC` branches on `func_80044288((short)a1)`:
name mode (see §4) or sprite mode `func_80043D98`, which appends to the
MAIN 6-byte list (`func_80041AB0`, 64 callers per pass 147):

- always: `{key1 = s0, x = (short)s2 = y, y = 0x32}` (a2 = 0x32)
- gated on `lhu D_800B9258 & 0x1C`: `{key2 = s1, x = (short)s2, y = 0}`

## 2. The 0x710 digit selector (tag B)

`func_8004421C(idx, y)` (class-2 objects):

```
v0 = func_800268C4(0x11, (short)idx)    ; the indexed registry reader
if v0 == 0: return                      ; zero-value arm draws nothing
key = idx*4 + (v0 + 0x710)              ; sll a0, s0, 2 / addiu v0, 0x710 / addu
append {key, (short)y, y = 0x37}        ; via func_80041AB0, a2 = 0x37
```

`func_800268C4(slot, idx)` is the indexed member reader over the
44-byte-stride record array at 0x80010008 + 44·idx (the stride built by
`sll 1 / addu / sll 2 / subu / sll 2` = idx·44): slot 0x11 dispatches
through jtbl_80020660[1] to `lhu s0, 0x2(a1)` — the record's **+0x2
halfword**. Its setter twin `func_80026780(slot, idx, value)` dispatches
jtbl_80020500[1] to `sh a2, 0x2(a1)`.

The value's lifecycle is fully wired:

- **SAVE** `func_80027234`: `D_800DDAC8[i] = (short)get(0x11, i)` for
  i < 4 — called by a **raw jal word 0x0C009C8D at 0x80022E18**, inside
  the pass-144 hidden-main head (the pass-144 "decode raw data-band words
  as j/jal encodings" lesson live).
- **RESTORE** `func_8002728C`: `set(0x11, i, D_800DDAC8[i])` for i < 4 —
  called by **raw jal word 0x0C009CA3 at 0x80023078**, inside the
  hidden-main step band.
- **Staging rewrites** `func_80042ED8/func_80042F7C/func_80042FBC`:
  `set(0x11, lh D_80010E06, lh D_80010E08)` — idx and value ride in the
  0x80010E00 staging cells (pass 143's shared staging band).

Because the h values live in runtime RAM (the 0x80010008 records and the
above-image mirror D_800DDAC8, both outside the payload's static data),
**which of 0x710..0x720 the retail build actually fetches is
runtime-dependent**. The byte-verified arithmetic: keys = 0x710 + i·4 + h
with i ∈ {0..3} (the walk bound) and h = the unsigned `lhu` value; h in
0..3 covers 0x710..0x71F, and i = 0 with h ≤ 0x10 reaches 0x720; since h
is unsigned and the base is 0x710, **0x709..0x70F are unreachable through
this site**.

## 3. The frame wiring (tag C)

The render step `func_800239A0` (pass 144's mode-machine step) runs the
whole consumer chain per frame:

1. `jal func_800437A0` @800239A8 — the slave-screen drawer, which
   **appends** the 0x7-band keys (and the 0x3B2/0x3E2 digit bands) to the
   MAIN list;
2. `jal func_8002EC80` @800239C0 — the type-0x18 record stream player
   (pass 146) over (D_800B8998, D_800B89A0);
3. `jal func_8002F53C` @800239C8 — the MAIN list chain (pass 147's
   getter consumer; result word → D_800B89A8);
4. `jal func_8002FEA8` @800239F4 — the current UI object's sprite-stream
   builder over &D_80178BD4[D_800B8978·0x14] (builds stream records with
   keys 0x51/0x1F8);
5. `jal func_80030308` @80023A14 — the TWIN list consumer over the same
   object base.

So the 0x7-band keys take the standard path: appended by the screen
drawer, fetched by the getter inside the list chain, patched, and sorted.
Pass 147's "mode-machine runtime key spaces?" hypothesis is confirmed
with a refinement: not the mode machine's own keys — the **slave UI
screen drawers** (the slave subsystem's own sprite set, selected by the
per-object type and the slot-0x11 registry values).

## 4. The twin-list TEXT verdict (tag C — pass 150's Next (2) CLOSED)

`func_80030308(obj)` = the twin consumer (its count/base accessors
`func_80041BB8`/`func_80041BC4` were the only textual twins found):

```
s4 = obj
s3 = lh 0x936(gp)                       ; the twin count
s2 = &D_801520A8                        ; the twin base
while s1 < s3:
  a0 = lw +0(s2) ; a1 = lh +4 ; a2 = lh +6 ; a3 = obj
  sp+0x10 = 0xC
  func_80025E94(a0, a1, a2, a3, width = 0xC)
  s2 += 8
```

`func_80025E94` is the **centered string walker**: `strlen`, then
`(len-1)·width` with the sign-fixed halving `((v0 + (v0>>31 sign)) >> 1)`
subtracted from x (the string is centered about its anchor), then one
`func_80025DB0(char, x, y, obj, width)` per byte with x += width per
char. Its 5th argument (sp+0x48) = the char-cell width = 0xC from the
consumer.

The appender `func_80041B48` (cap **0xA**, overflow printf D_80021E08,
8-byte entries `{sw a0@+0, sh a1@+4, sh a2@+6}`) has exactly ONE caller:
`jal func_80041B48` @80043D88 in the name-parser tail `func_80043D68` —
an entry `{&D_801524D8, (short)s2, 0x28}`: a pointer to the name string
buffer, its y, and a constant. **The twin list is the centered-TEXT list,
not a second sprite chain** — pass 150's Next (2) question answered
negatively in the best way: the sprite side of the twin family does not
exist.

The name-parser context: `func_80043CCC` name mode does
`strcpy(D_801524D8, func_800265EC(4))` (the slot-4 name token, pass 142's
C_GUNNER-class accessor), scans `D_801524D8[i] == 0x20 && D_801524D9[i]
== 0x28` (a " (" separator) within 7 chars, null-terminates at the hit
(or at 7), and twin-appends the truncated name. The sprite mode (§1)
appends the 0x7-band keys instead — per row, the screen draws EITHER the
seat's name text OR its sprite pair.

## 5. The screen and the entry drawer (tags D, E)

`func_800437A0` = the slave-screen renderer: `lbu D_800B8F78`
(the system_mode byte — the same byte pass 147 banked as the ±0x12
y-patch class), bound `sltu 0xB`, dispatch jtbl_80021EC4 (12 arms); > 0xB
prints `"Invalid system_mode = 0x%x (in slave)\n"`. The mode strings sit
beside the table: SLAVE_CLR_MSG_BOARD (mode 1), SLAVE_WINDOW_MGR (mode 2,
gated on `lh D_800B94E0 == 4`), **SLAVE_ENTRY (mode 3)**, SLAVE_TAKEOFF,
SLAVE_DEPATURE, SLAVE_MISSION, SLAVE_TITLE, SLAVE_GAMEOVER,
SLAVE_RANKING, SLAVE_ENDING, SLAVE_DEAD. Mode 3 = `func_80043938` =
print SLAVE_ENTRY + `func_80043984(0x3E2, 0x3B2)` + func_800440CC +
func_80044104 + func_80043FE0.

`func_80043984(a0 = 0x3E2, a1 = 0x3B2)` walks **four** 0x10-byte objects
at D_8017E048 + i·0x10 (s1 < 4), y = −0xB9 + i·0x7A, class =
`lhu +0xA(s0) & 3`:

| class | drawer | 0x7-band producer |
| --- | --- | --- |
| 0 | func_80043B0C | — |
| 1 | func_80043BB4 | the type mapper (§1) |
| 2 | func_80043DF0 | the 0x710 selector (§2) |
| 3 | func_80043E8C | — |

(the four drawers share the per-row arg family: (obj, i, 0x3E2+i, 0x3B2+i,
y) — the 0x3E2/0x3B2 arms are the pass-147 digit-band bases for the
rank/score digits).

The objects are built by `func_80042138/func_80042180` copying 8-byte
rows from the D_80152448 template array, each slot gated by
`(bitmask >> i) & 1` over `*D_800B90B0` — pass 144's bitmask cell. The
name hand-off `func_80044288(i)`: returns 1 iff `func_800265EC(3) == 1`
and `func_800265EC(0x10) ^ (short)i == 0` (the registry slot-0x10 value
equals the row index) — then the row renders its NAME (twin list), else
its sprites (main list).

## 6. The census verdict (tag F)

| keys | verdict |
| --- | --- |
| 0x700 | pass 147's static UI constants (1 live site, 1 dead twin) |
| 0x701 | **DEAD constant** — stored, clobbered by the delay slot, never appended |
| 0x702, 0x703 | **LIVE** — the mapper's first keys for types 2/4 |
| 0x704 | **DEAD constant** — same clobber shape |
| 0x705, 0x706 | **LIVE** — the mapper's second keys (types 1/4/8 and 2), gated on D_800B9258 & 0x1C |
| 0x707, 0x708 | pass 147's static UI constants |
| 0x709..0x70F | **zero consumers found** (see §8) |
| 0x710..0x720 | the digit selector's runtime set: key = 0x710 + i·4 + h(i), i ∈ 0..3, h = the slot-0x11 halfword (runtime; h 0..3 → 0x710..0x71F, i=0 h≤0x10 → 0x720) |

The 30-key question resolves to: 4 live mapper keys + 2 dead constants +
7 unreachable keys + 17 selector keys (a runtime subset of 0x710..0x720).

## 7. The EU mirror (tag G)

g3org_eu carries the same band: the type mapper constants at
0x80043898..0x800438E4 (the 0x704/0x701 dead arms, the 0x702/0x703 first
keys, the 0x705/0x706 second keys — JP −0x3E0) and the 0x710 selector
base at 0x80043E74, plus the pass-147 UI constants (0x700 @8002F9C4).
The sprite tables are byte-equal per pass 145, so the key rows and the
verdicts hold for both regions.

## 8. The sweep negatives (tag H)

The exhaustive immediate sweep over all g3org_jp code (ori/addiu/xori/
andi/slti/sltiu, immediates 0x700..0x7FF): 14 distinct values — the key
set above, plus 0x7C0 ×4 (a GTE/CLUT mask family), 0x7CF ×2 (the libapi
band pair), 0x7D0 ×2 (2000 = loop bounds), 0x7FF ×14 (masks and the
ceil-div-2048 idiom). **No immediate in 0x709..0x70F exists anywhere in
the carve's code**, and the only computed 0x7-band base is the
selector's 0x710 — so 0x709..0x70F have no consumer of any class in
g3org_jp (the same negative holds structurally for EU by the mirror).

## 9. Next

1. The class-0/class-3 drawers (`func_80043B0C`, `func_80043E8C`) and the
   remaining SLAVE_ENTRY arms (`func_800440CC/80044104/80043FE0` +
   `func_80043E94/80043F54/80044060/8004409C`) — the 0x3B2/0x3E2 digit
   bands' producers and the rest of the seat row.
2. The D_80152448 template array's 8-byte rows and D_800B90B0's bitmask
   writer (which seats the bitmask selects; the mode-machine gate
   contexts).
3. The slot-0x11 value's semantics (what the +0x2 halfword counts; the
   staging rewrites' trigger) — pins WHICH selector keys retail fetches.
4. fire 68's Next (4): the dest D_801506D8's renderer (the 0x28-stride
   records' sort walk) + D_800B89A8's readers.
5. fire 65's standing items: the trio-cell writers (D_801551B6+0x8Ck),
   the mode-machine gate contexts, the eu 13-step chain, the per-module
   encoding sweep; the 0x80022DF8 retitle (owner-relevant).
6. Links return → fresh-set FIRST, then runbook Phase A/B (ladder CLOSED,
   C owner-gated).
7. The standing fresh-set request (day ~80).
8. Do-NOT-grab list unchanged (mainmenu_jp lane, shared names,
   owner-gated rows, parked lanes per WORK_QUEUE.md).
