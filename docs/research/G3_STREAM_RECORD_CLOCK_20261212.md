# R1 pass 54 — the stream-delivered record: D_801387C4 is a
# 0x50-byte parameter block with exactly ONE writer (the StGetNext
# stream loader's 5x16-byte aligned/unaligned-safe copy from
# ring_ptr + 4 + lh(chunk+0)), its +0x10 halfword IS the frame-clock
# rate (func_80022EC8's AC16C = 2 * lh(record+0x10) verified verbatim,
# attract-gated, -1 bail) and its +0x18/+0x1C/+0x20 words are the
# func_8003E268 triple (scaled x40/13 or x D_800ABFFC, clock snapshot
# D_800ABF1C); D_800ABB9C = the chunk's +2 id halfword with ONE writer
# and a getter whose out-param BOTH callers leave unread (the cell is
# write-only in this image); the St engine contract decoded
# (out2 = the 0x20-byte channel entry with the 1/2/4 state halfword,
# out1 = the 63x0x20 ring data pointer, StSetRing/StGetNext/StFreeRing
# pinned psyq), the descriptor array D_8016AEA8[D_8016AEB0] with the
# double-buffer pair + flag-invert, the private change-cache pair
# 0x800AB324/0x800AB328, and func_8002B1C4 the fourth UNREACHED erratum

Date: 2026-12-12 (window cron-202612120610, job 540513's twenty-ninth
fire, second item). Scope: g3_jp D_801387C4 and its single writer
chain (func_8002AE50/2AE78/2AEA0/2AEF4/2AF38/2AF8C), the getter
func_8002B028 and both callers (func_80022EC8, func_8003E268), the
stream engine rows func_8002ADA0/2ADD0/2AE00/2AE30/2AD54/2AD70 and
the pinned StGetNext (0x800635FC) / StSetRing (0x8006356C) /
StFreeRing (0x80063728), the descriptor array D_8016AEA8 + cells
D_8016AEB0/AEB4/AEC8/AECA, D_800ABB9C, D_800ABB74, the cache pair
0xB8/0xBC($gp), and func_8002FD0C's second tick. Docs only; zero
source, YAML, asm or oracle change; zero renames; zero curated banks.
EU untouched (residue).

## The question this pass closes

Pass 50's next-question (2): **D_801387C4's record layout (+0x10's
identity — the clock source) + D_800ABB9C's writer chain**.

## 1. The St engine contract (from the pinned psyq rows)

The project pins three St rows: StSetRing 0x8006356C,
**StGetNext 0x800635FC** (0xC4 bytes), StFreeRing 0x80063728.
StGetNext's body gives the exact contract:

- `a2 = D_80171E28 + 0x20 * D_80171CF8` — the **channel entry**, a
  0x20-byte record in a per-channel table; its +0x0 halfword is the
  state (`1` = reset-pending, `2` = READY, `4` = consumed).
- State 1 branch: reset the channel index D_80171CF8 to 0 (and clear
  the entry state if D_80171E18 != 0), then re-enter the ready check.
- State != 2: return WITHOUT touching the outputs (the caller's retry
  loop keeps polling).
- State 2: store 4 into the entry state (mark consumed), compute
  `out1 = D_80171E28 + 0x20 * (D_80171EF8 + 63 * channel)`, store
  `out1 -> *a0` and `a2 -> *a1`, return 0.

So **out1 = the ring DATA pointer** (each channel owns a 63-slot band
of 0x20-byte slots — 63 * 0x20 = 2016 bytes per channel; the index
D_80171EF8 is the read cursor) and **out2 = the channel entry
pointer**. The caller's shape (func_8002AE78) retries StGetNext up to
0x800000 times before giving up.

## 2. The loader chain and the record's single writer

The reader driver **func_8002ADA0(buffer_struct, param, mode)** loops
`func_8002AE50(...)` on the same 0x800000 budget (StFreeRing(0) +
retry on exhaustion). The per-entry loader **func_8002AE50**:

1. **func_8002AE78**: `StGetNext(&sp+0x10, &D_800ABB74)` — retry
   loop; success falls into the size gate.
2. **func_8002AEA0**: `lw entry+0x8` (the channel entry's size word);
   `sltu (size < a1)` — if SMALLER, proceed (v0 = 2); if the size
   >= a1 and mode == 3, run the func_8002A29C +
   func_8002AD54(D_800ABB84, 1) side path first; any non-2 mode path
   stores error 3 into 0xB4($gp) (func_8002AEEC).
3. **func_8002AEF4** (mode == 2 gate): reads the ring data pointer
   out1 = sp+0x10; `lh a0 = chunk+0x0`, `lhu v1 = chunk+0x2`;
   cursor = chunk + 4; **`sh v1 -> D_800ABB9C`** (0x8002AF20);
   `a2 = cursor + a0`; if `(a2 | D_801387C4) & 3` -> the unaligned
   path, else the aligned path; bound `t0 = a2 + 0x50`.
4. **func_8002AF38 / func_8002AF8C**: the copy — 0x50 bytes from a2
   into **D_801387C4**, five 16-byte chunks (`lwl/lwr`+`swl/swr`
   unaligned-safe vs `lw`/`sw` aligned), advancing both pointers.

So **D_801387C4's only writer is this copy** (the census over the
whole tree finds no other reference to the address): a 0x50-byte
block whose source is `ring_ptr + 4 + lh(chunk+0)` — the chunk
carries a two-halfword mini-header `{u16 skip, u16 id}` and the
record follows after the skip. The chunk's id halfword lands in
**D_800ABB9C** (one store, 0x8002AF20).

## 3. The record's consumers — the layout that matters

The getter **func_8002B028(out)**: `*out = lhu D_800ABB9C; return
D_801387C4`. It has exactly two callers, and together they consume
only four of the record's cells:

1. **func_80022EC8** (the attract tick, pass 50's clock writer):
   first `func_8002B20C(D_800AC294)` (`*a0 = entry+0x8` — the
   channel entry's size word) then `AC294 = 2 * AC294` (a fresh
   recompute each tick, not an accumulator); then the getter;
   **`a0 = lh(D_801387C4 + 0x10)`** — bail if -1, bail if
   `lh D_800AC494 != 1` (the attract gate), then
   **`sh (a0 << 1) -> D_800AC16C`**. Pass 50's claim verified
   verbatim: the frame clock is NOT incremented per tick — it is
   RE-SET each attract tick to 2 x the record's +0x10 halfword, so
   **+0x10 is the stream-delivered clock RATE** (a -1 sentinel means
   "hold").
2. **func_8003E268** (the second getter caller): snapshots
   `lhu D_800AC16C -> D_800ABF1C`; calls the getter; `a2 = record +
   0x10`; reads **`lw t0 = record+0x18`, `lw t1 = record+0x1C`,
   `lw t2 = record+0x20`** (the words AFTER the clock halfword);
   if `lh D_800ABF9C != 0` -> multiply all three by
   `lh D_800ABFFC`; else if `AC16C >= 0x1F06` (7750) -> scale all
   three by `v * 40 / 13` (div, break-7-guarded); falls into
   func_8003E3BC with the scaled triple.

Everything else in the 0x50 bytes is **delivered but unread** in this
image (no other reader of the record exists — the getter has exactly
two callers and no direct address references anywhere else).

## 4. D_800ABB9C's writer chain — and why it is write-only

Census: ONE writer (the loader's `sh` at 0x8002AF20 — the chunk's +2
id halfword), ONE reader (the getter's `lhu` into the out-param) —
and **both getter callers pass `&sp+0x10` as the out-param and never
load it back** (func_80022EC8 keeps only the return value;
func_8003E268 likewise; the byte-sweep of both frames shows no
`0x10($sp)` read). So D_800ABB9C is **written every successful load
and never consumed** in the static image — a diagnostic/stream-id
cell whose consumer the final build dropped (or one that lives on in
a sibling build). Recorded as a fact, not renamed.

## 5. The descriptor machinery around the loader

- **D_8016AEA8** is a POINTER ARRAY: `a0 = D_8016AEA8[D_8016AEB0]`
  (lw-indexed) in both ticks. Each element points to a stream
  descriptor whose census-known fields are: +0x0/+0x4 = a
  double-buffer pointer pair, +0x8 = a flag (func_8002AE00 INVERTS it
  per successful read: `sltiu (v < 1)` then stores back, then selects
  `descriptor[new_flag]` and hands the pair's selected pointer to
  func_8005E674 + StFreeRing), +0x14/+0x16/+0x22 = the loader's
  cache-out (func_8002AFF4 stores the channel entry's +0x10/+0x12
  halfwords there).
- The channel entry's +0x10/+0x12 pair is CHANGE-TRACKED by
  func_8002AFB8 against the private cache cells **0xB8($gp) =
  0x800AB324 and 0xBC($gp) = 0x800AB328** (the pair is touched by
  func_8002AFB8/2AFE8/2AFF4 only); on change the cache updates, on
  match the cached values flow into the descriptor's +0x14/+0x16/+0x22.
- **The config cells**: D_8016AEB4 (a pointer) + the halfword pair
  D_8016AEC8/D_8016AECA — the tick computes
  `func_8005E740(D_8016AEB4, (AEC8 * AECA) / 2)` (signed-round) after
  `func_8005E6C4(descriptor, 2)`; D_800ABA9C feeds the driver's param.
  None of the four cells has a named-code writer in the census
  (initialized outside the matched surface — boot/CD-init residue).
- **The second tick**: func_8002FD0C drives the SAME descriptor array
  and config cells (func_8002A7B4/2A830/2A720 preamble, TWO
  func_8002ADA0 calls, func_8002B0CC, func_8004B958, the same
  func_8005E6C4 + func_8005E740 shape reading 0x20/0x22/0xC($s3)).

## 6. The unreached erratum: func_8002B1C4

The 0x18-byte channel-entry snapshot getter (six words from
`lw D_800ABB74` into `a0[0..5]`) has **zero named references and zero
raw jal-word hits** (0x0C00AC71 swept across asm/ and data/) — the
lane's FOURTH statically-unreached machine (after pass 45's
func_800312E4/31338, pass 41's walk, and pass 52's publisher chain).
Its body decode stands; its reachability does not.

## 7. Verified vs inferred

Verified (instruction-level): StGetNext's full body (the state
machine, the out-pointer math, the 63-slot band arithmetic);
func_8002AE50's complete flow (the StGetNext retry loop, the size
gate, the mode-2 gate, the mini-header read, the id store to
D_800ABB9C, the skip arithmetic, both copy paths with the 0x50 bound);
the single-writer claim on D_801387C4 (whole-tree address census);
func_80022EC8's clock store (2 x lh(record+0x10), the -1 bail, the
AC494 == 1 gate, the AC294 size-doubling preamble) — pass 50's
formulation verbatim; func_8003E268's triple read (+0x18/+0x1C/+0x20),
the two scale paths (x40/13 with the break guards, x D_800ABFFC) and
the D_800ABF1C clock snapshot; D_800ABB9C's one-writer/one-reader
census and the unread out-param in both getter callers (byte-swept);
the descriptor array indexing, the flag invert, the entry-pair change
cache (private gp pair), the descriptor cache-out stores; the second
tick's shape; func_8002B1C4's zero-reference status (named + raw).

Inferred (flagged): the "clock RATE" label for record+0x10 (the
2 x recompute is verified; the semantic reading — the stream telling
the attract timeline how fast to advance — is inferred from the
consumer shape); the chunk mini-header reading `{u16 skip, u16 id}`
(the arithmetic is verified; the field semantics are data-shaped and
the disc content is not available); which stream/CD filler feeds the
ring (the St ring writer side is outside the named census — the
D_8016AEA8 descriptor pointers, D_8016AEB4 and the AEC8/AECA pair are
read but never written by matched code); func_8005E674/5E6C4/5E740's
identities (unnamed rows, psyq-adjacent); the record's unread cells'
purpose; the EU twin of the whole chain.

## 8. Next specific questions

1. The ring's filler: find the writer of the 0x20-byte slots (the CD
   read path behind StSetRing's ring at the D_80171E28 table — the
   D_80171EF8 read-cursor's advance site would pin the chunk cadence).
2. func_8003E3BC (the scaled triple's consumer) — what the
   +0x18/+0x1C/+0x20 words drive after the 40/13 or ABFFC scale.
3. D_800AC294's other readers (the doubled size word's consumers —
   the AC294 census is open).
4. The descriptor array's writers (D_8016AEA8[k], D_8016AEB0's
   setter) — boot-side init or a named-code writer outside the
   current census.
5. The -1 sentinel's producer: does any stream chunk ever carry -1 in
   record+0x10 (the "hold" case), or is the bail purely defensive?
6. The EU twin chain (the standing sweep): the loader, the record,
   the getter callers at the EU VAs.
