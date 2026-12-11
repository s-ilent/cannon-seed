# R1 pass 48 — the pair-half pattern machine: the +0x84 ROM block is
# an array of 0xA-byte emitter-pattern entries walked by a +0x84
# cursor; func_80039694 (reached via the +0x90 flag dispatch
# func_80039268) paces on the +0x6C counter, kills on a negative entry
# word, and func_800396F0 emits a type-0x31 record per entry through
# the 124-slot allocator; the even/odd pair-half identities select
# between the D_8008A990 / D_8008AA00 pattern arrays

Date: 2026-12-11 (window cron-202612110610, job 540513's twenty-seventh
fire, second item). Scope: g3_jp dispatcher row chunks func_80039268 /
func_80039288 / func_8003929C / func_800395F4 / func_800395A4 /
func_800395CC / func_800395DC / func_80039694 / func_800396D8 /
func_800396F0 / func_800397C4, the pattern blocks D_8008A990 /
D_8008AA00 (data row 78816..78920 region), and the pass-45 pair-half
stamping. Docs only; zero source, YAML, asm or oracle change; zero
renames; zero curated banks. EU untouched this pass (residue).

## The question this pass closes

Worklog next-question (2) of window cron-202612102210 and pass 45's
residue — **what the pair-half parameter blocks D_8008A990/D_8008AA00
hold, and func_80039694's body**.

**Verdict: the +0x84 pair-half block is a per-half EMITTER PATTERN
array** — 0xA-byte entries {+0x0 threshold halfword, +0x2 signed
resource/continue word, +0x4/+0x6/+0x8 position-or-delta triple} —
walked by a cursor that func_800396F0 advances by 0xA per emission,
pacing on the record's +0x6C counter, with a negative entry word
terminating (killing) the record. The even/odd pair-half identity
(pass 45's mfhi test) selects which of the two pattern arrays the
record walks.

## 1. The machine end to end

**Entry**: func_800395F4 (pass 45's single-caller block at
func_800393A4, gated +0x2E >= 0) stamps +0x84 = D_800AB994[even/odd]
(the pattern array) and +0x90 = 1, +0x28 = 0, +0x6C = -1.

**Dispatch**: func_80039268 reads the record's +0x90 flag: 0 ->
func_80039288 (the func_800392D8 alternative), 1 ->
func_8003929C -> **func_80039694**, else -> skip
(func_800392BC). The pair-half stamping therefore routes its records
into the pattern machine by construction (+0x90 = 1).

**Pace** (func_80039694, two callers: func_8003929C at 0x8003929C and
func_800395F4's tail at 0x8003967C):

```
lhu  v0, +0x6C(rec); v0++; sh v0, +0x6C(rec)   ; tick counter++
a0  = lw +0x84(rec)                            ; the pattern cursor
v1  = lhu 0x0(a0)                              ; entry threshold
if counter < threshold -> func_800397BC        ; under-threshold leg
   (jal func_800395A4 -> +0x26 mode dispatch:
    0 -> jal func_80031C3C (kind 0x20 world request)
    1 -> jal func_80031CBC (kind 0x21 world request — the banked
         wrapper table's single static ref, confirmed at 0x800395dc)
    else -> return)
```

**Terminate/emit** (the fallthrough func_800396D8, taken when the
counter reaches the threshold): `lh v0, 0x2(a0)` (the entry's signed
word); s2 = v0; v0 >= 0 -> **func_800396F0**; v0 < 0 -> `sh zero,
0x0(rec)` (kill) -> func_800397C4 tail.

**Emit** (func_800396F0): reads the entry's triple
`lhu 0x4/0x6/0x8(a0)`, advances the cursor `a0 += 0xA` and stores it
back to +0x84 (s3 = &rec+0x84 staged in func_80039694's delay slot),
allocates a fresh slot via **func_800314B8** (the full 124-slot
bound; 0 -> func_800397A0 pool-full path), stamps the new record's
**type = 0x31** (the banked emitter type), +0x30 = s2 (the entry's
resource word — the banked +0x30 model-resource id semantics), +0x26
from the parent's +0x26, and calls **func_800320F0(parent, triple...)**
with the three halfwords staged on the stack — the banked pass-8/9
emitter field sources.

## 2. The pattern arrays

Both arrays are 0x70-byte (28-word) blocks in data_80080048.data.s,
zero-terminated in D_8008AA00's tail:

- **D_8008A990** (even-half): +0x0 = 0x0000, +0x2 = 0x001E (30),
  +0x4..+0x8 = {0x0000, 0x0064, 0x0001}, then the ramp-like signed
  halfword run (-30, -40, -80 pairs) observed in pass 45.
- **D_8008AA00** (odd-half): +0x0 = 0x0000, +0x2 = 0x000B (11),
  +0x4..+0x8 = {0x0014, 0x000A, 0x0014}, then its own signed run
  (-400, 2, -30, 500, ...) with the double-zero terminator.

Both arrays' first entries carry threshold 0x0000 — with a ROM block
in +0x84 the under-threshold leg (`counter < 0`) is arithmetically
unreachable after the increment, so the ROM-path record takes the
fallthrough every threshold tick: entry word 30 / 11 >= 0 -> emit.
The under-threshold leg (the kind 0x20/0x21 spawn thunks) needs a
nonzero +0x84->+0x0 — which the field's OTHER flavor (the banked
clone-chain child link: lhu 0x0 = the child record's type word)
would provide. The two legs correspond to the two +0x84 flavors;
flagged inferred (the exact caller set that arms the child-link
flavor into this machine is not swept this pass).

## 3. Field-map updates (supersets of the banked atlas)

- **+0x84** — third flavor: the per-half emitter-pattern cursor (ROM
  array pointer, advanced 0xA per emission), alongside the banked
  clone-chain child link and the type-0x29 count read.
- **+0x90** — the pattern-machine flag (1 = pair-half stamped;
  func_80039268's dispatch selector), first mapped this pass.
- **+0x6C** — the machine's tick counter here (the banked rate-gate /
  reload-timer reading remains the type-0x29/0x31 handlers' use).

## 4. Verified vs inferred

Verified (read from the split rows and the data row): func_80039268's
+0x90 dispatch; func_80039694's two call sites and full body;
func_800395A4's +0x26 dispatch and both thunk identities (the banked
func_80031CBC single-ref site confirmed byte-level);
func_800396D8's kill leg; func_800396F0's full emit sequence incl.
the cursor advance and the type-0x31 stamp; both pattern arrays'
first entries and terminators. Inferred (flagged): the "0xA-byte
entry" layout reading (threshold/resource/triple) is a structural
inference from the stride and the field uses — no comment names it;
the entry-count per array (terminator shape beyond D_8008AA00's tail)
and the triple's exact gameplay meaning (position vs delta) are
residue; the child-link-flavor reachability of the under-threshold
leg is inferred.

## 5. Next specific questions

1. The pattern arrays' full entry decode: count the 0xA-byte entries
   per array (terminator shape), map each triple against the banked
   emitter field sources, and name the pattern's gameplay shape
   (formation vs stream).
2. func_800392D8 (the +0x90 == 0 alternative) — body and how its
   records differ.
3. Which callers arm +0x84 = child link into this machine (the
   under-threshold leg's live population), if any.
4. func_800320F0's full body (the emitter constructor's parameter
   pass-through) and its EU twin.
5. The type-0x31 records emitted here — do they re-enter the pass-45
   producer census's live-handler spawner (func_80031920 family)?
6. EU twin of the whole machine at the shifted VAs.
