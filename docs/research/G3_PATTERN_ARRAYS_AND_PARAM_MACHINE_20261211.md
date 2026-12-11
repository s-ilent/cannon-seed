# R1 pass 51 — the pattern arrays decoded and the +0x90 == 0 machine
# opened: both pair-half ROM blocks are 11-entry emission schedules
# {threshold, resource word, x/y/z offset triple} that kill on a -1
# word at threshold 20 — and the machine's actual loads (lhu +0, lh +2,
# lhu +4/6/8, stride 0xA) re-align pass 48's transcription (its
# "under-threshold leg unreachable" claim is refuted: entries 2..9
# carry thresholds up to 20, so the kind 0x20/0x21 spawn thunks run in
# the wait gaps); func_800320F0 is the fixed-point vector transform
# that rotates the triple by the parent's +0x18..+0x22 elements, and
# func_800396F0's tail composes the spawn position = parent world
# position + rotated offset — the pattern is a FORMATION around the
# parent, oriented by its heading; func_800392D8 is only a prologue:
# the +0x90 == 0 route is the +0x54 command-stream machine paced by
# D_800ABFA4 (= the D_800AC16C clock mirror) with five halfword
# commands 0x11..0x15 (set/accumulate +0x7C/+0x7E, write a linked
# child's +0x86), armed by the two-child clone builder func_800391AC

Date: 2026-12-11 (window cron-202612112210, job 540513's twenty-eighth
fire, second item). Scope: g3_jp pattern arrays D_8008A990/D_8008AA00
(data_80080048.data.s), the machine blocks func_80039268/39288/3929C/
392AC/392B8/392BC/392D8/392F8/39348/39358/39570/396F0/39770/397A0/
397BC/397C4/397E0/398A4/398E8/39930/39974/399BC/399F0/399F4, the
transform func_800320F0, the clone builder func_800391AC, the sibling
stream machine func_80038BA8, and the clock mirror func_80030E5C.
Docs only; zero source, YAML, asm or oracle change; zero renames; zero
curated banks. EU untouched this pass (residue).

## The question this pass closes

Pass 48's next-questions (1) the pattern arrays' full entry decode,
(2) func_800392D8's body, and the arming half of (3) (who arms the
child-link flavor into this machinery).

## 1. The corrected entry layout and both arrays in full

The machine reads each entry as `thr = lhu 0x0(cursor)`, `word =
lh 0x2(cursor)`, `triple = lhu 0x4/0x6/0x8(cursor)`, `cursor += 0xA`
(func_80039694/func_800396F0 re-read) — five halfwords per entry.
Re-splitting both 0x70-byte blocks on that stride (11 entries + one
pad halfword each) corrects pass 48's transcription (its "+0x2 =
0x001E (30)" for D_8008A990 and "+0x2 = 0x000B (11)" for D_8008AA00
read the halfwords at 4-byte misalignment; the actual first entries
are {thr 0, word 0} and {thr 0, word 11}):

**D_8008A990 (even half)** — resource words 0, 1, 30, 10, 2, 3, 1,
30, 2, 11, then the kill:

| k | thr | word | triple (x, y, z) |
|---|---|---|---|
| 0 | 0 | 0 | {20, 30, 100} |
| 1 | 0 | 1 | {-30, -40, -80} |
| 2 | 2 | 30 | {50, -30, 140} |
| 3 | 3 | 10 | {-30, -50, -200} |
| 4 | 3 | 2 | {20, 70, 320} |
| 5 | 5 | 3 | {-80, -30, -250} |
| 6 | 6 | 1 | {-30, 80, 400} |
| 7 | 10 | 30 | {40, -30, -300} |
| 8 | 10 | 2 | {30, 20, 500} |
| 9 | 15 | 11 | {-20, 10, -400} |
| 10 | 20 | -1 (KILL) | {0, 0, 0} |

**D_8008AA00 (odd half)** — the SAME resource multiset in reverse
order (11, 2, 30, 1, 3, 2, 10, 30, 1, 0) with its own triple run and
the identical kill entry (thr 20, word -1):

| k | thr | word | triple |
|---|---|---|---|
| 0 | 0 | 11 | {20, 10, -400} |
| 1 | 0 | 2 | {-30, 20, 500} |
| 2 | 2 | 30 | {-40, -30, -300} |
| 3 | 3 | 1 | {80, 400, 3} |
| 4 | 3 | 3 | {80, -30, -250} |
| 5 | 5 | 2 | {-20, 70, 320} |
| 6 | 6 | 10 | {30, -50, -200} |
| 7 | 10 | 30 | {-50, -30, 140} |
| 8 | 10 | 1 | {30, -40, -80} |
| 9 | 15 | 0 | {-20, 30, 100} |
| 10 | 20 | -1 (KILL) | {0, 0, 0} |

Both arrays are shape-identical schedules; the reversed resource
sequence is a verified data-shape fact (the two pair halves emit the
same ten resources in opposite order).

**Schedule arithmetic** (the +0x6C counter starts at -1 per pass 48's
stamping, increments once per machine call): entries 0/1 emit at
ticks 0/1, entries 2..6 at ticks 2..6; entry 7 (thr 10) WAITS at
ticks 7..9 — each wait tick runs the under-threshold leg
(func_800395A4's +0x26-mode dispatch into the kind 0x20/0x21 spawn
thunks func_80031C3C/func_80031CBC) — then emits at tick 10; entry 8
emits at 11; entry 9 waits 12..14, emits at 15; entry 10 waits
16..19 and kills the record at tick 20. So a 21-tick schedule: a
seven-record burst, wait-gap spawns, three spaced emissions, then
self-kill.

**Pass 48 erratum (refuted claim)**: "with a ROM block in +0x84 the
under-threshold leg is arithmetically unreachable" — true only for
the FIRST entry; entries 2..9 carry thresholds 2..20 that outrun the
per-tick counter, so the kind 0x20/0x21 spawn thunks ARE live on the
ROM path (in the wait gaps). The leg does not need the child-link
flavor to be reachable.

## 2. The triple is a rotated local offset (func_800320F0 + func_800396F0)

func_800320F0(parent, &x, &y, &z) is a fixed-point vector transform
reading SIX halfword elements of the parent record at +0x18/+0x1A/
+0x1C/+0x1E/+0x20/+0x22 and writing the three transformed halfwords
back over the caller's staged triple (a1/a2/a3):

```
u = (2*(x*M20 + y*M22)) >> 16
w = (2*(x*M22 - y*M20)) >> 16
Ztmp = (2*(z*M1A - u*M18)) >> 16
x' = (2*(w*M1C + Ztmp*M1E)) >> 16   -> 0x0(a1)
y' = (2*(u*M1A + z*M18)) >> 16      -> 0x0(a2)
z' = (2*(y*M20 - w*M1C)) >> 16      -> 0x0(a3)
```

— the (x, y) plane rotates by the {M20, M22} pair, the (u, z) plane
by {M18, M1A}, and x' mixes w through {M1C, M1E}: a two-pass
orientation compose (the (2*v)>>16 form = the game's 1/2-scaled
sin/cos convention). Verified instruction-level; the geometric
labeling is the structural reading.

func_800396F0's tail (completing pass 48's emit leg): after the
transform it sign-extends the rotated triple, reads the parent's
world position words +0x4/+0x8/+0xC, and stores the new record's
+0x4/+0x8/+0xC = parent position + rotated offset (jal func_80037DE8
as the spawn tail). The new record's +0x26 = the parent's +0x26
(copied pre-transform) gates the composition units: zero adds the
raw sign-extended halfword (a 1/65536 fraction of the parent's
16.16-fixed position), nonzero pre-shifts the offset <<16 (whole
units) — flagged inferred reading of the units; the instruction flow
is verified.

**Verdict: the pattern triple is an offset in the PARENT'S LOCAL
FRAME** — the +0x84 pattern machine spawns type-0x31 records in a
formation around the parent, oriented by the parent's current
rotation elements (+0x18..+0x22), ten emissions per schedule with
the resource word in +0x30 (the banked model-resource id semantics).

## 3. func_800392D8 is a prologue — the +0x90 == 0 route is the +0x54
command-stream machine

func_800392D8 (0x20 B) saves ra/s2/s1/s0, sets s0 = the record, s1 =
the dispatcher's second arg, s2 = -1, and FALLS THROUGH into
func_800392F8 — one compiled function spanning the splat blocks:

```
func_800392F8 (loop head):
  cursor = lw +0x54(rec)                    ; the +0x54 stream cursor
  a0 = lhu 0x0(cursor)
  if lhu(D_800ABFA4) < a0 -> func_80039348  ; wait leg: +0x6A(rec)++
  v0 = func_800397E0(rec, &cursor)          ; consume one command
  if (int16)v0 == -1 -> func_80039570       ; exit
  cursor += committed amount; j func_800392F8 (commit to +0x54 in the
  delay slot)
func_80039570 (exit):
  sh zero -> *(lw +0x84(rec))               ; kill the child at +0x84
  sh zero -> *(lw +0x88(rec))               ; kill the record at +0x88
  sh zero -> +0x0(rec)                      ; kill self
```

**D_800ABFA4 is the pacing clock**: its only JP writer is
func_80030E5C (func_8002A2DC.s) — `sh lhu(D_800AC16C) -> D_800ABFA4`
— a mirror of the attract timeline clock cell this pass's pass-50
work corrected (pass 50). The +0x6A cell is the machine's wait
counter (the same cell the sibling machine func_80039358 paces on
against its own +0x58 stream).

**The command set (func_800397E0)**: one halfword per command, valid
range 0x11..0x15 via jtbl_80020D9C (anything else -> jal func_80033BB0,
the shared default; every handler's consumed-word advance goes
through func_80033BB8):

- 0x11 (func_800398A4): `+0x7C(rec) = word` (set).
- 0x12 (func_800398E8): `+0x7C(rec) += word + 7` (accumulate, +7
  bias).
- 0x13 (func_80039930): `+0x7E(rec) = word` (set).
- 0x14 (func_80039974): `+0x7E(rec) += word + 9` (accumulate, +9
  bias).
- 0x15 (func_800399BC/399F0/399F4): pick the linked record by the
  next halfword (0 -> `lw +0x84(rec)` = child one, else `lw +0x88`)
  and `+0x86(linked) = word` — the parent PROGRAMS ITS CHILDREN.

So the +0x90 == 0 records run a paced PARAMETER PROGRAM over a
halfword stream at +0x54 that drives the record's own +0x7C/+0x7E
cells and writes into the +0x84/+0x88-linked children's +0x86, and
the program's exit kills the whole group.

## 4. The arming census

- **func_800391AC** (the two-child clone builder) arms the whole
  shape: clears +0x10/+0x7C/+0x14, sets +0x20 = 0x7FFF, moves +0x14
  -> +0x12, allocates TWO records via func_80031490 (the 124-slot
  allocator — the full-pool bound per the banked producer-records
  note), stamps each child type 7 (+0x0 = 7) with +0x64 = the parent,
  +0x60 = s1, +0x36 = lhu(+0xC4 of s1), zeroed +0x84/+0x86/+0x68/+0x88/
  +0x14/+0x20 = 0x7FFF; stores child one -> +0x84(parent), child two
  -> +0x88(parent), **+0x90(parent) = 0** — routing the parent into
  the command machine (section 3) — and sets +0x24 |= 0x8000. The
  pass-48 open question "which callers arm the child-link flavor"
  closes here: func_800391AC's children are the +0x84/+0x88 links the
  machine reads, and the exit kill (func_80039570) zeroes exactly
  those two children's type words.
- The +0x54 cursor's ARMER (as opposed to the loop's own commit) is
  residue, but the shape has a SECOND instance: **func_80038BA8** is
  the same +0x54-cursor / D_800ABFA4-paced machine consuming through
  a different interpreter (func_80034068 — named, not opened this
  pass), with the same +0x6A wait counter — at least two record
  classes run parameter programs over +0x54 streams.
- func_800395F4's stamping (+0x90 = 1, pass 48) remains the only
  known route into the pattern machine; func_8003A98C and
  func_8003C534 also store +0x90 (v0 and 0 respectively — the other
  +0x90 writers, unread bodies, residue).

## 5. Verified vs inferred

Verified (instruction-level, from the split rows and the data row):
the 11-entry/0xA-stride layout of both arrays from the machine's
actual loads; both entry tables' values as printed; the kill entries
(thr 20, word -1) and the pad halfwords; the schedule arithmetic
(counter start -1, +1 per call, wait-vs-emit per threshold); the
under-threshold leg's liveness on the ROM path (thresholds 2..20);
func_800320F0's full transform (six elements, the (2*v)>>16 form,
write-back over a1/a2/a3); func_800396F0's tail (position compose
parent+0x4/8/C, +0x26 copy, func_80037DE8 jal); func_800392D8's
prologue + the func_800392F8 loop (+0x54 cursor, D_800ABFA4 gate,
+0x6A wait, func_800397E0 consume, -1 exit); the five command
bodies; func_80039570's triple kill; func_800391AC's full arming
(two type-7 children, +0x84/+0x88/+0x90, func_80031490
allocations); D_800ABFA4's single writer (func_80030E5C mirroring
D_800AC16C); the sibling machines func_80038BA8/func_80039358 shapes.

Inferred (flagged): the geometric labeling of func_800320F0 (two
plane rotations — structure verified, geometry named); the +0x26
units reading (fraction vs whole-unit offset composition); "parameter
program" as the +0x54 stream's purpose (the command effects are
verified; the intent label reads through the +0x7C/+0x7E consumers,
not opened); the formation reading of the pattern (offsets are
parent-local by construction; the gameplay shape — ring vs wedge —
follows from the triples' geometry, not measured); the +0x90 writers
func_8003A98C/func_8003C534's routes (stores verified, bodies
unread); D_800ABFA4's unit equivalence with D_800AC16C (the store
copies the value verbatim — verified — but the refresh cadence is
func_80030E5C's, unread).

## 6. Next specific questions

1. The +0x7C/+0x7E consumers (the programmed cells' downstream) —
   what the parameter program drives.
2. func_80034068 (the sibling interpreter over func_80038BA8's +0x54
   stream) — command set and whether it shares jtbl_80020D9C.
3. func_800391AC's caller (who builds two-child groups) + the type-7
   records' handlers.
4. The +0x90 writers func_8003A98C/func_8003C534 — which routes they
   arm (pattern machine vs command machine vs other).
5. D_800ABFA4's refresh cadence (func_80030E5C's caller chain) and
   the remaining D_800AC16C-mirror consumers.
6. EU twin of the pattern arrays + the machine at the shifted VAs.
