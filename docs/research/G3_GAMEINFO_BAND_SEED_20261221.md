# R1 pass 125 — the gameinfo hand-off band's seed program: func_800252A8
# (+ its func_80025508 tail fragment) decoded end to end — the four-phase
# program (flag head, 4 x 0x2C records, the 0x80010B28 array, the
# single-pass bank-A seed with its four 10 x 0x20 default-name table
# copies), the all-eight twin map with the boot/mainmenu callers and the
# game-module zeros, the t0 counter quirk, and the t3=0x7F single-pass
# verdict that leaves bank B unseeded

Closes pass 124's remaining open (4) ("the low-band initializer's full
seed program — func_80025300..25300+0xA4's field map") and answers its
call-site question. All addresses RUNTIME. Docs only, zero tree change.
Byte evidence: g3_jp unless stated. Method: the twin-window prefix match
across all eight payloads (`scripts/pass125_seed_program.py`, banked) +
instruction-level decode of baselines/g3_jp.bin.

Sanity at open: baselines 8/8 MATCH; disc links 404 (EU+JP, day ~48).

## 1. Extent and fragment split

The initializer is the row pair **func_800252A8 (0x800252A8..0x80025507)
+ func_80025508 (0x80025508..0x8002558F, jr ra at 0x80025588)** in
`asm/g3_jp/nonmatchings/func_80022AFC.s` — one real function split
across two carved rows exactly like the armer (pass 123's pattern): the
outer bank loop's back-edge `bne v0, zero -> 0x800253A4` crosses the row
boundary, and the row tail func_80025508 carries the loop's closing
counters and the return. The pass-124 estimate ("func_80025300..+0xA4")
covered only the first phase; the real program runs to 0x80025588.

## 2. Phase A — the flag head (0x800252A8..0x800252CC)

a3 = 0x80010000; `sh $zero -> D_80010000` (0x800252AC — pass 124's ONE
writer), D_80010002 = 0, D_80010004 = 0, v0 = −1, D_80010006 = 0xFFFF.
All halfword stores, no reads.

## 3. Phase B — the 4 x 0x2C record loop (0x800252D0..0x8002536C)

a2 = 0x80010008 (the curated player base), v1 = 0x80010032 (= base +
0x2A, the cursor); each iteration stores 22 halfwords (hw0 at a2, hw1..21
at v1−40..v1+0) then `t0 += 1; v1 += 44; a2 += 44` (delay slot) and
`slti v0, t0, 4 / bne -> loop top`. Four records at 0x80010008 /
0x80010034 / 0x80010060 / 0x8001008C — the block ends 0x800100B7,
exactly abutting bank A (0x800100B8). The halfword vocabulary, hw0..hw21:

    0 0 1 0 2 3 5 0 1 0 0x7F 0x2D 0 -100 -100 100 100 -100 -100 100 100 0

(the register family pass 124 saw: 1/2/3/5/0x7F/0x2D/±0x64, now placed
per-field). PASS 124'S "0x80010032 pointer" is CORRECTED: it is the
record loop's cursor register v1 (base+0x2A), not a stored pointer.

**THE t0 QUIRK (byte-fact):** t0 — the record-loop counter — has NO
in-function initialization (head 0x800252A8..0x800252FC writes a3/at/v0/
a2/t1/t6/t5/t4/t3/t2/a1/a0/v1 only; `scripts/pass125_seed_program.py`
section 6 re-verifies). The four-record phase executes its 4 iterations
only when the caller enters with t0 = 0 (any entry t0 ≥ 4 skips the
record seed entirely; 0 < t0 < 4 truncates it). The observed callers
enter at the head directly (no argument registers set), so the entry-t0
value is caller-context state — a runtime question (PCSX-Redux per
RUNTIME.md), or the signature of an uncarved real head. INFERRED
(labeled): the callers' preceding callees leave t0 = 0 on the real boot
path; the static reading alone cannot prove it.

## 4. Phase C — the 0x80010B28 array (0x8002536C..0x80025390)

`sh v0=1 -> 0x80010B28`, `sh v0=-1 -> 0x80010B2A`, then six
`sh $zero` -> 0x80010B2C..0x80010B36. The curated "0x80010B28..
halfword array" (pass 28's region-identity work) is HERE identified to
its writer: in g3_jp the initializer is the array's only referencing
code (zero lui-pair refs elsewhere; the array is below the gp reach so
no gp channel exists).

## 5. Phase D — the outer bank loop (0x80025394..0x80025588): ONE pass,
## bank A only

t2 = a3+184 = 0x800100B8 (bank A head), t4 = −1, t1 = a3+1518 =
0x800105EE (= t2+0x536); loop head 0x800253A4. Per pass:

- `sh v0=2 -> 0(t2)` (bank+0x00 = 2), `sh t4 -> t1-1332` (bank+0x02 =
  0xFFFF), `sw v0 -> t1-1330` (bank+0x04 = **[gp+0x58]**, the word), `sb
  v1 -> t1-1326` (bank+0x08 = **[gp+0x5C]**, the byte; both loaded at
  0x800253B0/B4), `sh t4 -> t1-1320` (bank+0x0E = 0xFFFF), `sh $zero ->
  t1-1318/-1316` (bank+0x10/+0x12 = 0).
- four copy loops (a3 = t2+0x14/+0x154/+0x294/+0x3D4; sources
  0x8007677C / 0x800768BC / 0x800769FC / 0x80076B3C, one contiguous
  0x500-byte image block): 10 x 0x20 rows each into bank+0x14..+0x513 —
  **pass 124's stride-0x20 records ARE these 40 copied rows**, and the
  copies tile the bank interior exactly (0x14 + 4*0x140 = 0x514).
- the tail zeros (0x8002555C..0x80025570): bank+0x514 (byte), +0x51C
  (word), +0x524/+0x526 (halfwords), +0x534/+0x536 (halfwords) — the
  seed side of func_800261F4's "bank+0x514 tail".
- `t3 += 1; t1 += 1336; slti v0, t3, 2; bne -> 0x800253A4; t2 += 1336`
  (delay slot).

**THE t3 VERDICT (byte-fact, deterministic):** t3 = 0x7F is seeded
in-function at 0x800252E8 (the record-vocabulary 0x7F register) and
never re-initialized; after the first pass t3 = 0x80, `slti v0, t3, 2`
= 0, the bne fails — **the outer loop runs EXACTLY ONCE: bank A is
seeded, bank B (0x800105F0) is NOT**. The bank B content is whatever
the below-image scratch holds — never seeded by this function. This is
DEAD-CONSISTENT with pass 124's permanent-zero flag verdict: bank B is
never selected in retail, so an unseeded bank B is unreachable state.
(If any code ever flipped the flag, it would read unseeded scratch.)

## 6. The default-name table rows

All 40 copied rows (4 tables x 10 rows, both regions' worth checked
uniform in g3_jp) are BYTE-IDENTICAL:

    halfwords: 2D2D 2D2D 0000 0000 0000 0000 0000 0000 0000 0000
               0002 0000 2D20 2D2D 2D2D 0020
    bytes:     2D 2D 2D 2D 00*16 02 00 00 00 2D 20 2D 2D 2D 2D 00 20
    ascii:     "----" .... "\x02\x00\x00\x00" "- " "----" "\x00 "

Each 0x20 row is a NAME-RECORD template: the four "--" placeholder
bytes, a zero fill, the 02 dword at +0x14, and the trailing "- ----"
placeholder — the empty-name defaults the name-entry system overwrites
at runtime. The initializer is the four source tables' ONLY referencer
in g3_jp (zero word-literal refs elsewhere; the tables are inert image
data). Per-module source bases (one contiguous 0x500 block each):
g3_jp 0x8007677C, g3_eu 0x80076FBC, g3org_jp 0x8007441C, g3org_eu
0x80074C14, mainmenu_jp 0x8006E8B8, mainmenu_eu 0x8006F0F0, sces_00269
0x8006B620, slps_00270 0x8006B97C.

## 7. The all-eight twin map and the call graph

Twin heads (window prefix match vs the g3_jp bytes; prologue
`lui a3, 0x8001 / sh zero, 0(a3)` = 0x3C078001A4E00000 byte-identical
in all eight):

| module | head | shift | prefix match |
|---|---|---|---|
| g3_jp | 0x800252A8 | — | exact (0x2E8 B) |
| g3_eu | 0x80025284 | −0x24 | 304 B |
| g3org_jp | 0x80025F50 | +0xCA8 | 304 B |
| g3org_eu | 0x80025EE4 | +0xC3C | 304 B |
| mainmenu_jp | 0x800353DC | — | 264 B |
| mainmenu_eu | 0x8003537C | −0x60 | 264 B |
| sces_00269 | 0x80023AD8 | — | 264 B |
| slps_00270 | 0x80023AB0 | −0x28 | 264 B |

The prefix divergence points are themselves evidence: the EU/org twins
first differ at instruction 76 (the copy-source addiu constant — their
own .data blocks), the mainmenu/boot twins at instruction 66/67 (the
gp-read pair — their own gp pages). Everything before is byte-shared.

**Callers (jal/j/branch/word-literal/lui-pair census INTO each head):**
- the four GAME modules (g3_jp/g3_eu/g3org_jp/g3org_eu): **ZERO refs of
  any channel** — the initializer is unreached in every game image. The
  band reaches the game modules SEEDED (the below-image persistence
  model, structural).
- mainmenu_jp: ONE jal at 0x8002405C (inside the uncarved
  `data/data_80020000.data.s` band; the wrapper prologue addiu sp/sw ra
  at 0x80024054/58, then jal seed, then its own gameinfo defaults via
  the 0x80035xxx/0x80059xxx band).
- mainmenu_eu: ONE jal at 0x80024050 (same wrapper shape).
- sces_00269: ONE jal at 0x80021844, inside the boot-init row
  `func_8002180C.s` — the boot sequence
  (0x8002D900 → clear 0x80066544 → 0x8002F3C8(2) → 0x8002E674(1) →
  0x800219BC → 0x8002228C → **seed** → clearer) calls it mid-chain.
- slps_00270: ONE jal at 0x80021828 (the same chain, −0x28).

**The boot chain's SECOND call** (sces 0x800252C8 / slps 0x800252A0 =
initializer+0x17F0 in the boot layouts) is the INDEX-CELL CLEARER
twin: slps's body verified (`lui at, 0x8001; sh zero -> 0x80010E00/
0xE02/0xE04`). JP's equivalent lives in the menu band: **func_80045968**
(0x80045970..0x80045994 zeros 0x80010E00/02/04/06/08) — in the boot
modules the clearer sits adjacent to the seed; in JP it was absorbed
into the 0x80045xxx gameinfo band.

Per-module gp cells seeded into bank+0x04/+0x08 (gp values from the
pass-123 gp channel; offsets from each twin's instr-66/67 words):

| module | gp | [gp+X] word | [gp+X+4] byte |
|---|---|---|---|
| g3_jp | 0x800AB26C | 0x800AB2C4 | 0x800AB2C8 |
| g3_eu | 0x800ABAB0 | 0x800ABB08 | 0x800ABB0C |
| g3org_jp | 0x800B7FB4 | 0x800B800C | 0x800B8010 |
| g3org_eu | 0x800B87BC | 0x800B8814 | 0x800B8818 |
| mainmenu_jp | 0x800C8AF4 | 0x800C8FF8 | 0x800C8FFC |
| mainmenu_eu | 0x800C9330 | 0x800C9830 | 0x800C9834 |
| sces_00269 | 0x80065FC4 | 0x80065FCC | 0x80065FD0 |
| slps_00270 | 0x8006632C | 0x80066330 | 0x80066334 |

## 8. Verified vs inferred; remaining opens

VERIFIED: the two-row extent and the boundary-crossing back-edge; the
four-phase store list (head/records/array/bank-A); the record
vocabulary and its per-field placement; the t0/t3 counter byte-facts
and the single-pass verdict; the 40 identical default-name rows and the
initializer's exclusivity over the source tables; the twin map with
prologue identity and the divergence points; the caller census (game
zeros, boot/mainmenu singles); the index-cell clearer pair; the
per-module gp-cell resolution.

INFERRED (labeled): the callers' entry-t0 = 0 on the real boot path;
the band's "seeded by whoever boots" reading (structural, not observed);
the name-record semantics of the 0x20 rows (the "--" placeholder and
runtime overwrite are consistent readings, not traced at runtime).

REMAINING OPENS:
(a) **THE SETTER RECONCILIATION (sharp):** set_player_info's byte-verified
math (re-simulated this pass with correct field extraction: v0 =
((id<<1)+id)<<2 − id = id*11, then <<2 = **id*0x2C** — the curated
"x11x4" idiom; field = 0x80010008 + id*0x2C + 6, bound (id−0x10) < 0x49)
puts its FIRST field (id 0x10) at 0x800102CE — INSIDE bank A's copy-1
span — and its LAST (id 0x58) at 0x8001149E — beyond the band. The
setter's span and the seed's bank-A copies cannot both hold as the whole
story; pass 124's open (2) (the field map) must find the mediator (the
jtbl_80020500 per-id handlers' real base derivation, or a different
arg-register reading).
(b) the entry-t0 runtime value (PCSX-Redux per RUNTIME.md).
(c) bank B's actual retail content (never seeded by this function; who
writes 0x800105F0+, if anything).
(d) the identity of the eight [gp+X]/[gp+X+4] cells (which structure
they belong to per module).

## Errata

- pass 124's "the 0x80010032 pointer" → the record loop's cursor
  register v1 (0x80010008 + 0x2A), not a stored pointer.
- pass 124's extent sketch "func_80025300..25300+0xA4" → the real
  program is the two-row span 0x800252A8..0x80025588 (phase D continues
  through func_80025508).
- fire 55's window start probe: the earlier hand arithmetic placed bank
  copy 1 at 0x800101EC; the correct t2+0x154 is 0x8001020C (the banked
  script's formula is the verified one).
