# R1 pass 85 — the pilot-save resolver: the band's entry and boot-row
# caller found, the per-pilot DRAGOON DAT dispatch, and the mission-record
# fetch pair decoded

Closes pass 84's open questions (a) and (b) (the worklog Next (1)): the
code-as-data band gets its owning function at the call level — entry
**0x8002278C**, called exactly once, from the boot asset-prep row — and
the per-flag dispatch 0x8002296C..0x80022A7C decodes to the PER-PILOT
SAVE-INDEX table that builds `\DRAGOON\<pilot><n>.DAT;1`. Companion to
pass 84 (the partner-pilot flag), pass 83 (the sprintf core), the
card-midlayer graph note (20261210 — whose func_8002B520/BB7C/C9EC/C60C
readings this pass reuses and extends) and the gameinfo accessor notes.
All addresses g3_jp unless stated; docs only, zero tree change.

## 1. The band is a real function — entry 0x8002278C, one caller

The band bytes live under TWO spimdisasm labels that are both lies at
the function level: `jtbl_80022494` (data/data_80022878.data.s) and
`D_80022800` (data/data_80022800.data.s). Decoding the jtbl label's tail
finds the band's PROLOGUE at 0x8002278C: `addiu sp, sp, -0x40` /
`sw ra, 0x3C(sp)` / `sw s2, 0x38` / `sw s1, 0x34` / `jal func_8003044C`
with `sw s0, 0x30` in the delay — frame 0x40, exactly the epilogue's
shape at 0x80022AE4..0x80022AF8 (`lw ra, 0x3C(sp)`, s2/s1/s0 at
0x38/0x34/0x30, `jr ra`, `addiu sp, sp, 0x40`). So the band function =
**0x8002278C..0x80022AF8** (0x36C bytes), one function spanning both
data labels. `func_8003044C` is itself a 2-instruction `jr ra; nop`
stub — the entry's first call is a no-op.

The caller hunt: the raw-jal-word sweep for every entry candidate
0x80022500..0x800227FF (words 0x0C00894x..0x0C0089Fx) across the whole
tree returns ONE hit in g3_jp — **0x8002258C jal 0x8002278C** (raw word
0x0C0089E3) — and it sits INSIDE the boot asset-prep function that
spimdisasm also filed under jtbl_80022494: the frame-0x48 function
0x800224C0..0x80022788 (prologue `addiu sp, -0x48` / `sw ra, 0x40(sp)`
at 0x800224C0/C4; its own epilogue `lw ra, 0x40(sp)` / `jr ra` /
`addiu sp, 0x48` at 0x8002277C..0x80022788). That function is the boot
row pass 68/74 already described (loads TIM.DAT via func_80024760 with
the name from the 0x800717A4 pointer cell, texture pre-load
func_80024AD8(0x4D), pack-font func_800250B0(0x4E), then TMD.DAT via
func_80024760(0x800717A4) at 0x80022564, func_8002DE2C, func_8002DE3C,
func_8002DA58, **the band call**, func_8002FC68(0), printf(0x8002370C? —
0x800217C4 / 0x80020070), the stream validator func_8002A8AC(sp+0x20, 0)
with the "file not found" death path). So the pilot-save resolver runs
mid-boot, right after the asset packs are in and before the movie/stream
probe. The pass-84 open (a) "owning function" closes at the call level:
the band is jal'd ONCE, at 0x8002258C, from the boot function whose body
starts 0x800224C0. (Its first call at 0x800224C8, func_80047EE8, is the
same shape of `jr ra; nop` stub — also a no-op.)

## 2. The band head — restart priming before the gate

0x8002279C func_8003044C() = stub. 0x800227A4 `get_game_info(0x11)` (the
getter func_80025944; id 0x11 reads lhu 0x80010B36 per the accessor
note) — `ori s1, 1`; `bne v0, s1` skips; on == 1 calls func_800299BC =
`ori v0, 1; sh v0, 0xA8(gp); jr ra` — writes halfword 1 to gp+0xA8 =
**D_800AB314** (gp base 0x800AB26C per pass 84's gp+0x18 = 0x800AB284;
the cell is an unnamed `.short` in data_80080048.data.s).

Then 0x800227C0 `get_game_info(2)` = LEVEL → s0; 0x800227CC
`get_game_info(0xF)` (lhu 0x80010B34) — the head switch stores a mapped
LEVEL into halfword **0x8008AF40** (`lui at, 0x8009; sh v0, 0xAF40(at)`
at 0x80022870/74; the target resolves below 0x80090000), with TWO maps
selected by id 0xF: id 0xF == 0 → LEVEL 0 = no store (j 0x80022878
bypass), 1 → 1, 2 → 2, 3 → 4, 4 → 6, >4 → bypass; id 0xF != 0 → 1 → 1,
2 → 3, 3 → 5, 4 → 7. Then `get_game_info(0xA)` (lhu 0x80010B2C) stored
to **0x800ABF84** (0x80022880/84). Then 0x80022888 `get_game_info(5)`
(lh record+0xE) → a1; `sltu v0, a1, 4`; < 4 → **func_800459D4(2)** with
a1 (id 5's value) still live in a1 (0x800228B0/B4), else
**func_800459D4(0)** (0x800228A0, a0 = 0). Both fall into 0x800228B8:
s2 = `get_game_info(3)` (lhu record+2); `bne s2, 1 → 0x80022ADC` = exit
with v0 = -1 → the band's whole body runs only when **gameinfo id 3 ==
1** (the pass-84 reader's gate; the field's name stays the pass-79/84
open item — the accessor note's table-order bindings beyond ids 0/1 are
explicitly unverified, and pass 84's LEVEL=id-2 usage contradicts that
table order, so ids are reported numerically here).

## 3. func_800459D4 = the below-image restart-mode setter

Called at the head AND both tail branches, so its shape decides the
band's meaning. func_800459D4(a0 = mode, a1 = value), TU
func_80044B4C.s: s0 = a0; `sll/sra` 16 = (short)mode; switch:
- mode 0 → func_80045A2C: `sh s0, 0x80010E04` — record the mode; return
  via func_80045B8C. (a1 unused.)
- mode 1 → func_80045A3C: a1 = lh **0x80010E06**, a2 = lh
  **0x80010E08**; `sh mode, 0x80010E04`; **set_player_info(0x11,
  cell06, cell08)** (func_80025AD8 — the banked player-record setter,
  base 0x80010008, stride 0x2C, caller-side id 0x11 = its internal
  field 1 after the `addiu a0, -0x10`); return.
- mode 2 → func_80045A98: `sh mode, 0x80010E04`; `sh a1, 0x80010E06`
  (store the VALUE into the data cell); `sh zero, 0x80010E02`; then the
  repo-named `intr_restart_commit` chunk (ori a0 with 0x80010E0A, a1 =
  0xFF, printf 0x80047FCC, a2 = 0x52FC, second printf pair, j
  0x80045AD8→0x80016106 region) — the commit tail.
- mode 3 → func_80045AE0/intr_start_aux6: same cell loads, double
  set_player_info(0x11, ...) pair.
- default → func_80045B6C: printf(D_800214FC, D_8002152C, 0x71, (short)
  mode) — the unknown-mode diagnostic.

So 0x80010E02/04/06/08 = the below-image RESTART BLOCK (the repo's
intr_restart_* labels; 0x80010E00 = the pilot-data load buffer constant
from func_80045950, its +2/+4/+6/+8 the mode/state/data cells). The
band's head: id 5 < 4 → mode 2 (prime cell06 with id 5's value +
commit); else mode 0 (arm nothing).

## 4. The gate passes: flag reset + name match (pass 84, re-cited)

s1 = `get_game_info(4)` = the partner-name buffer POINTER (the getter's
id-4 case returns record+4 — verified pointer class per the accessor
note). `sw zero, 0x18(gp)` at 0x800228D8 resets the flag; the four
strcmp arms (strcmp = func_8004800C) vs "FRANK"/"REIKO"/"JOHNSON"/
"SHARK" at 0x800AB288/90/98/A0 store 1/2/4/8 — pass 84 verbatim, and
this pass re-decodes every word (0x800228D8..0x8002294C) with identical
conclusions.

## 5. THE DISPATCH — the per-pilot save-index table (pass 84 open (b))

0x80022950 `get_game_info(2)` → v0; 0x80022958 `lw v1, 0x18(gp)` = the
flag; `beq v1, 0 → 0x800229EC` (the GHOST arm, §7); delay `addu s0, v0`
= s0 = LEVEL. Then the a3 selector over v1 (the flag bits) with a0 = 2
pre-set:

```
0x8002296C  beq  v1, 2      → REIKO arm 0x80022990
0x80022970  (delay) slt v0, v1, 3
0x80022974  bne  v0, 0      → sprintf arm (flag < 3, not 0/2 ⇒ flag == 1
0x80022978  (delay) a3 = 1     FRANK)                       [FRANK: a3=1]
0x8002297C  ori  v0, 4
0x80022980  beq  v1, 4      → JOHNSON arm 0x800229A0
0x80022988  j    0x800229B8 (flag == 8) ; delay none
0x800229B8  a3 = 1                                              [SHARK: a3=1]
REIKO arm:
0x80022990  bne  s0, s2     → sprintf arm ; (delay) a3 = 2
0x80022998  j    0x800229BC ; (delay) a3 = 1     [REIKO: LEVEL==id3 ? 1 : 2]
JOHNSON arm:
0x800229A0  beq  s0, s2     → 0x800229B8 (a3 = 1)
0x800229A8  bne  s0, a0(2)  → sprintf arm ; (delay) a3 = 3
0x800229B0  j    0x800229BC ; (delay) a3 = 2
                                               [JOHNSON: LEVEL==id3 ? 1 :
                                                LEVEL==2 ? 2 : 3]
```

With the gate id-3 == 1 live: REIKO's digit is 1 on LEVEL 1 and 2
otherwise; JOHNSON's is 1/2/3 by LEVEL 1/2/≥3. Then the filename build:

```
0x800229BC  sprintf(0x800CD614, 0x80020098, s1 = name, a3)
0x800229DC  func_80024954(0x800CD614)
```

0x80020098 = `"\DRAGOON\%s%d.DAT;1"` (byte-read), 0x800CD614 = the path
buffer (pass 84's address, confirming the main-flow note's older
0x800AD614 was the era-typo). THE TABLE: FRANK → `\DRAGOON\FRANK1.DAT;1`
always; REIKO → REIKO1/REIKO2; JOHNSON → JOHNSON1/2/3; SHARK →
`\DRAGOON\SHARK1.DAT;1` always. The digit is the per-pilot briefing
index by LEVEL, not a memory-card slot.

## 6. func_80024954 = LOAD_C_GUNNER — the retry wrapper, 0 = fault

func_80024954(name) (TU func_80022AFC.s): s0 = 0xFFFFFFF (the retry
budget, the same 0xFFFFFFF shape as func_80024760's loader); loop
func_80024970: v0 = func_800249BC(name); != -1 → return v0; else
decrement, retry; exhaustion → printf(0x80020128 = **"LOAD_C_GUNNER:
fault!\n"**) and **return 0**. So 0 = load failed (after ~268M retries
of the underlying fault), nonzero = loaded.

func_800249BC(name): func_80045950() first (v0 = the 0x80010E00
constant — discarded in-register, the load target rides inside the read
chain, marked open below); CdSearchFile(sp+0x18, name) → -1 on zero;
s0 = dirent size (lw 0x1C(sp)) rounded up to 0x800 (the addiu 0x7FF /
sra 11 / sll 11 pair — the func_800247C8 shape); func_8005F788(&dirent,
0, 0) loop; func_8005F700(0, &sp+0x10) == 2 gate; func_8005FC0C(size,
dirent, 0x80) = CD_readm(s2, s1, 0x80) 3-retry kicker (D_800AA75C mode
cell, D_800AA760 the mode-word store; the buffer constant lives in the
CD layer, not in the argument list); read-kick failure → func_80024A78's
func_8005FBEC(0) wait loop (blez → return the CdSearchFile value; retry
while != -1); success paths return the CdSearchFile value; CdSearchFile
zero → -1.

The band's polarity therefore: **load OK (nonzero) → branch B; load
fault (0) → branch A**:

- branch A (0x80022A88..): `func_800459D4(0, -1)` (mode 0 — nothing
  armed), `set_game_info(3, -1)` (func_80025590, id 3 halfword = -1),
  `set_game_info(4, &"NONE")` (id 4 = the in-block name buffer), exit
  v0 = -1.
- branch B (0x80022AB8..): `func_800459D4(1, -1)` (mode 1 — consume
  cell06/08 into the player record via set_player_info(0x11, ...)),
  `func_80045C10()` = **lh 0x80010E06** (the 2-instruction getter),
  `set_game_info(0x10, (short)cell06)` (id 0x10 = record+0x534 per the
  accessor note), exit v0 = -1.

So a healthy pilot file arms the restart-mode-1 consume and copies its
cell at 0x80010E06 into gameinfo id 0x10; a dead file resets id 3 to -1
and the partner name to "NONE" and arms nothing. All exits store v0 = -1
into halfword **D_800ABE44** (0x80022ADC..E0 `sh v0, 0xBE44(at)`, at =
0x800B): the band is the -1 writer of pass 84's open (c) — every path
(one of them via the 0x80022AB4 delay `addiu v0, -1`) parks -1 there,
so the cell is -1 whenever the band returns; a NON-(-1) value (the
reader's `not in {-1, 2}` gate) can only come from elsewhere — the "2"
writer stays open.

## 7. The GHOST arm and the mission-record fetch pair (0x800229EC..)

flag == 0 (boot default "NONE" matched nothing) → 0x800229EC:
strcmp(name, 0x800AB2A8 "GHOST"):
- == 0 (the name IS GHOST): `s0 = 0` (delay), v0 = 1 → the 0x80022A80
  `bne s0, v0` TAKEN → **branch B** with NO load — GHOST rides the
  healthy path, consuming whatever the head primed into cell06/08.
- != 0: func_80026D6C() (0x80022A04 — the banked GHOST-branch callee);
  `get_game_info(0)` (id 0 = the mission halfword itself, lh 0x80010000
  per the accessor note); the three stack out-pointers sp+0x24/28/2C →
  0x10/14/18(sp); **func_8002B22C(-1, mission, 4, sp+0x20)** (raw word
  0x0C00AC8B at 0x80022A38); `get_game_info(0)` again; **func_8002B520
  (mission, name)** (0x0C00AD48 at 0x80022A4C); `beq v0, s2`:
  - == id-3 (1): s0 = 0 (delay) → branch B — the record matched, keep
    the healthy path.
  - != : **printf(0x800200AC = "card load err(%d) name = %s\n", v0,
    name)** via func_80047FEC (0x80022A5C..68 — the error report the
    main-flow note saw), s0 = 1, v0 = 1 → fall-through → **branch A**
    (the defaults reset).

The band's a2 = 4 into func_8002B22C is DEAD — the callee never reads
it (verified through the whole body; it saves a0/a1/a3 only).

### func_8002B22C — the card census fetch (new decode, extends the
### midlayer note's "enumerate the card" line)

func_8002B22C(a0 = record, a1 = row-filter, a2 = unused, a3 = flags-out,
stack: levels-out, names-out, count-out), TU func_8002A2DC.s
(0x8002B22C..0x8002B4F0):

1. Prologue saves a0→sp+0x18, a1→sp+0x20, a3→sp+0x28; s5 = 0 (the match
   count), sp+0x38 = 0 (the stop flag); the zero-fill loop
   func_8002B278 stores zero 25 times descending from **D_801389F4** —
   clears the words D_80138994..D_801389F4 (the census work area).
2. `s7 = a0`; a0 == -1 → t1 = 6, sp+0x30 = 6, s7 = 0 (scan from record
   0); else sp+0x30 = 1, s7 = a0 (one attempt at that record).
3. Retry loop func_8002B2AC: `func_8002C758(s7, &sp+0x10, &sp+0x14)` =
   the per-slot directory reader (banked: its dir callee func_8002CEA0,
   the count byte + row-pointer array out) → fp = v0. fp <= 0 →
   func_8002B460: `s7++` in the delay (next record), fp >= 0 (i.e. 0 =
   no entries) sets sp+0x38 = 1 (stop); fp < 0 keeps retrying while the
   sp+0x30 budget lasts (func_8002B470 decrements it).
4. fp > 0: walk the rows (s2 = 0..count-1, s3 = the row-table cursor):
   the row filter at func_8002B30C — `lbu row[0]; +0xB0; andi 0xFF;
   sltiu 2` ⇒ row[0] ∈ {**0x50 'P', 0x51 'Q'**} else skip; then a1 (the
   band passes `get_game_info(0)` = mission ∈ {0,1} by its setter's
   val<2 rule): a1 == 0 → skip 'Q' rows (byte0 == 0x51 check); a1 == 1
   → skip 'P' rows (0x50 check); other → take both. Then func_8002B37C:
   `lbu row[1] - 0x30; slti 4` — row[1] must be a digit '0'..'3' (the
   block digit); out-of-range ⇒ the flag word = 1, in-range ⇒ 0, stored
   to **D_801389FC[s5]** (s4 = base + s5*4).
5. Match handler func_8002B3A0: level digit = `lbu row[2] - 0x30` →
   **D_80138A64[s5]**; `strncpy(D_8013882C + s5*4, row, 3)` — the 3-char
   prefix copy (type + block + file digits, the census prefix func_8002
   BB7C later matches); name area **D_80138894 + s5*10** = `strcpy(row+3)`
   + `strcat(D_8007707C[s7])` — **D_8007707C = the six-suffix table
   " (1)" " (2)" " (A)" " (B)" " (C)" " (D)"** (byte-read in
   data_80071790.data.s → the name strings 0x800AB32C..0x800AB354), so
   the census name = row[3..] + the ATTEMPT-index suffix (s7 = which
   record attempt matched); pointer **D_80138994[s5]** = &name; s5++.
6. Tail func_8002B470 (budget exhausted or stop): the four outputs —
   *0x88(sp) (stack arg 1) = **D_80138A64** (levels), *a3 = **D_801389FC**
   (flags), *0x8C(sp) (stack arg 2) = **D_80138994** (name pointers),
   *0x90(sp) (stack arg 3) = **s5** (the count). Return: stop-flag set →
   fp = (s5 > 0) → return 1/0; budget gone with a0 == -1 → return -1;
   else return the last func_8002C758 value. The band ignores the
   return; it reads the outputs via its sp+0x20/24/28/2C block.

So the fetch pair's read side: func_8002B22C lists the memory-card
census ('P'/'Q' rows per the mission filter), func_8002B520 loads the
whole matched card file into the 0x80010E00 block (the banked
midlayer-graph chain func_8002BB7C → func_8002C9EC probe → func_80045950
→ func_8002C60C read), and the band's `beq v0, s2` compares the load
service's result against gameinfo id 3.

## 8. set_game_info byte-verifications this pass adds

func_80025590(id, val) (TU func_80022AFC.s, 0x80025590..0x80025930):
`lh 0x80010000` = the record-base selector flag; nonzero → s1 =
**0x800105F0**, zero → s1 = **0x800100B8** — the two bases differ by
exactly **0x538** (pass 79's base A/base B + stride, now byte-verified
from the setter side). Range check `id > 0x11` → func_80025918 (the
"Invalid mode switch in set_game_info()" printf). jtbl_80020408 = 18
entries (id 0..0x11). The **id-4 case** (0x800257C4): strlen(val) ≥ 10 →
printf(D_800202C0, ..., 0x114) then strcpy anyway; else
`strcpy(base+4, val)` — the partner-name strcpy with the 10-char cap,
byte-verifying that the band's `set_game_info(4, &"NONE")` writes the
STRING into the in-block buffer (not a halfword of the pointer). The
assert-store pattern confirmed on the id-1/2 cases (the sh rides the
branch's delay slot before the diagnostic printf — the store always
happens; so `set_game_info(3, -1)` in branch A stores -1 unconditionally
even if the id-3 validator objects).

## 9. The EU twin — same shape, own addresses

g3_eu's band = asm/g3_eu/nonmatchings/data/data_80022800.data.s, same
label split. Verified word-by-word: the strcmp twin func_80047C74 (vs
JP func_8004800C), the getter twin func_80025920, the flag cell gp+0x14
(pass 84), the name arms at **0x800ABAC8/BAD0/BAD8/BAE0** — the word-
table copy inside D_800ABAB0 ("FRANK\0\0\0" etc., NONE at 0x800ABAF0) —
while pass 84's cited 0x800ABB08..0x800ABB30 rows are the SIBLING
.asciz copy 0x48 later (both exist; pass 84's addresses were the
sibling, this pass's are the band's actual strcmp targets); the sprintf
twin func_80047CA4 with the same format string at EU 0x800200AC and
buffer **0x800CDE64**; the LOAD_C_GUNNER twin func_800249B4; the
GHOST-branch twin func_80026D68; the fetch-pair twins via raw words
0x0C00AC87 (func_8002B21C) at 0x80022A98 and 0x0C00AD44 (func_8002B510)
at 0x80022AAC; the dispatch (a3 = 1/2/3, the LEVEL vs id-3 comparisons)
instruction-identical; the error printf twin func_80047C54 on EU
0x800200C0 ("card load err(%d) name = %s\n" byte-read in EU's
data_80020000.data.s — the EU format string 0x800200AC is the DRAGOON
name builder, the err-report sits +0x14 later).

## 10. Verified vs inferred, and what stays open

VERIFIED: the band's entry/frame/epilogue match; the unique caller word
and its host function's frame; every dispatch word and the a3 table;
the sprintf/format/buffer addresses; func_80024954/func_800249BC's
retry + return taxonomy with the "LOAD_C_GUNNER:fault!" string; both
terminal branches word-by-word; func_800459D4's four modes over
0x80010E02/04/06/08 with the set_player_info(0x11, ...) consumes;
func_8002B22C end to end (filters, arrays, outputs, return taxonomy,
the dead a2); the D_8007707C suffix table; the id-4 strcpy case and the
two-base selector; the D_800ABE44 = -1 on every exit; the EU twin's
arm/strcmp/sprintf/fetch-pair words.

INFERRED (labeled): the restart block's module-swap role (from the repo's
intr_restart_* labels + the pass-79 below-image persistence reading);
"the loaded DAT's +6/+8 halfwords feed cell06/08" (func_800249BC's load
target rides inside the CD chain — the 0x80010E00 constant is fetched
then discarded in-register, so the buffer linkage is coherent but not
instruction-pinned); the per-pilot digit as "briefing index" (from the
name shape and the LEVEL comparison; no string table says so).

OPEN: (a) the id-3 gate's producer and name (pass 84 open (d),
unchanged — the band only consumes it); (b) D_800ABE44's non-(-1)
writer (this pass closes the -1 park: the band itself); (c) func_800249
BC's load buffer (which fixed address CD_readm fills — the 0x80010E00
link is inferred); (d) func_800459D4's mode-2/3 commit tails
(0x80016106 region) and the intr_restart block's other consumers; (e)
the band head's LEVEL map at 0x8008AF40 and id-0xA at 0x800ABF84 (who
reads them); (f) the mission filter a1's non-{0,1} values (the band can
only pass id 0's halfword — the both-types arm may be unreachable from
the band but reachable from func_800263F4's launcher call, whose mode
arg the midlayer note records).
