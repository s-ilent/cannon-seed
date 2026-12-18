# R1 pass 110 — the VBlank slot table's quiet slots: slots[1..7] are
# never registered in any of the four game modules; the seq module's
# channel-0 swap machine (the dispatcher is WRAPPED, not displaced);
# the six-cell guard family mapped per module; StopCallback's a0 is
# dead (byte-verified) and the boot probe's true address is 0x8002A8AC

Advances pass 108's OPENS (the guard-cell identities per module, the
slots[1..7] question, 0x80020070 + the boot probe). New scan tool:
tools/intr_slot_census.py (five-channel refs with both %hi forms,
caller a0-formation by backward walk, intr-thunk window finder,
slot-registrar finder, slot-table range census). All addresses
absolute per module; docs + one tools/ script, zero asm change. The
psylib intr lane boundary is respected: setIntr/startIntr/trapIntr
bodies and the dispatcher's invocation channel stay untouched.

## 1. THE VERDICT: slots[1..7] of the VBlank table are never registered

The 8-word VBlank callback table's only writer paths:

- the SLOT REGISTRAR (g3_jp 0x8004B168, twins below): `slot =
  table + a0*4; if (*slot != a1) *slot = a1` — reached ONLY through
  *(P+0x14), i.e. the two VSync* thunks;
- the clearer func_8004B194(table, 8) inside startIntr's factory
  (pass 108 §3);
- the dispatcher's read/execute loop (pass 108 §3, not a writer).

The two thunks differ in exactly one instruction:

| thunk          | g3_jp     | g3_eu     | g3org_jp  | g3org_eu  | a0 handling |
|----------------|-----------|-----------|-----------|-----------|-------------|
| VSyncCallback  | 0x8004A6A8| 0x8004A0E8| 0x80047B44| 0x8004753C| forced 0 (delay-slot `addu a0,zero,zero`) |
| VSyncCallbacks | 0x8004A6DC| 0x8004A11C| 0x80047B78| 0x80047570| PASSTHROUGH (no a1 shuffle, no a0 force) |

VSyncCallbacks is the psyq slot-selecting entry — it would register
slots 1..7. Its caller census across all four modules: **ZERO jal
callers, ZERO raw-word references** (the a0-passthrough shape is
byte-verified identical in all four). The registrar itself has zero
direct jal callers. Direct references into the table range
(base..+0x27, incl. the count cells +0x20/+0x24) exist ONLY inside the
intr impl block (13 sites per module: the factory, the dispatcher, the
registrar, and five further count-cell referencers at g3_jp
0x8004B200/268/2C8/314/37C — impl-family members left to the psylib
lane). No game-side store reaches the table.

Slot-table bases per module (from the registrar's own lui/addiu):
g3_jp 0x800974B0, g3_eu 0x80097CCC, g3org_jp 0x800A41F8,
g3org_eu 0x800A49D8.

VERDICT: the VBlank table is a single-slot mechanism in practice —
slot 0 only, held by the walk (main) then the seq tick (install) then
NULL (release). The dispatcher's count cell shrinks only the tail
window; slots[1..7] are never filled in any of the four retail
images.

## 2. THE CHANNEL-LEVEL SWAP MACHINE (new vs pass 108)

The InterruptCallback census (7 jal sites per module, same shape):

- spec 3 x1: inside the impl family (g3_jp 0x8004AD6C);
- spec 2 x2: the sound-driver reset twins (g3_jp 0x80061018/0x80061098,
  fn 0x80061B3C, a0 formed in the jal's delay slot — `ori a0,zero,2`);
- spec 0 / cell-driven x3: the seq module's SWAP and RESTORE arms
  (g3_jp 0x8006A768, 0x8006A7B0, 0x8006A890) inside func_8006A548.

The swap machine (g3_jp instruction-level; twins at the addresses
below, byte-identical shape):

- SWAP arm (0x8006A750): if *(chan cell) == 0: `InterruptCallback(0,
  NULL)` — frees channel 0 (the dispatcher), stores the call's return
  (the displaced handler) into the saved-handler cell, then registers
  the TRAMPOLINE func_8006A8DC on channel 0. If *(chan cell) != 0:
  registers on that channel, fn chosen by the variant cell: variant==0
  -> the tick itself (g3_jp 0x8006BF8C), variant!=0 -> the HALF-RATE
  gate func_8006A910.
- TRAMPOLINE func_8006A8DC: `v0 = *(saved cell); if (v0)
  jalr v0; jal tick` — calls the saved dispatcher AND then always
  calls the tick. The dispatcher is therefore WRAPPED during the seq
  window, not displaced: the slot table keeps being pumped.
- HALF-RATE gate func_8006A910: toggle cell D_800BB208 — first call
  sets it and SKIPS the tick, next call clears it and runs the tick
  (the tick at half the pump rate).
- RESTORE arm (0x8006A868, the release path): rereads the channel
  cell; == -1 -> nothing; == 0 -> `InterruptCallback(0, *(saved
  cell))` (the dispatcher comes back); != 0 -> `InterruptCallback(ch,
  0)`; then the channel cell is reset to -1.

The install arms of the same function write the channel cell FIRST
(g3_jp 0x8006A5D8 writes 0 = the channel-0 claim; 0x8006A60C/63C write
6), so the swap target channel is per-song state. Pass 108 §5's
"after the install the walk is never called again" still holds for the
WALK itself (its slot 0 goes tick -> NULL and no re-registration site
exists), but the replacement chain is now complete at BOTH levels:
slot 0 via VSyncCallback (pass 108) and channel 0 via InterruptCallback
(this pass). OPEN (labeled): the runtime interleaving of the arms
(which song states claim channel 0 vs 6, and whether the tick is
double-pumped — trampoline direct call + slot-0 dispatch — during the
channel-0 window) is image-fixed only at the call sites; the actual
order is runtime behavior.

## 3. THE GUARD-CELL FAMILY MAP (per module)

The seq module's six-cell swap estate, init values from the
initializer block (g3_jp 0x8006A154..0x8006A190, row func_8006A054's
tail; guard/AC/B4/BC/AC zeroed, channel cell = -1, B8 = the return of
jal 0x8004E1B0). All references live exclusively in each module's seq
block (g3_jp 0x8006A054..0x8006Bxxx; EU/org equivalents):

| role               | g3_jp      | g3_eu      | g3org_jp   | g3org_eu   |
|--------------------|------------|------------|------------|------------|
| guard (counter)    | D_801474A8 | 0x800BBA38 | D_8015515C | 0x800C8744 |
| channel cell       | D_801474B0 | 0x800BBA3C | D_80155164 | 0x800C8748 |
| variant cell       | D_801474B4 | 0x800BBA40 | D_80155168 | 0x800C874C |
| saved handler      | D_801474BC | 0x800BBA48 | (stride: D_8015516C, inferred) | (stride: 0x800C8750, inferred) |
| extra (init 0)     | D_801474AC | —          | —          | —          |
| init handle (B8)   | D_801474B8 | —          | —          | —          |

Pass 108's "g3_eu guard 0x800BBA38 + companion 0x800BBA40" refines to:
0x800BBA40 is the VARIANT cell (cleared at 0x8006B3D8), the channel
cell is 0x800BBA3C (reset to -1 at 0x8006B448), the saved handler is
0x800BBA48 (restore load 0x8006B430). The g3_jp install arm increments
the guard cell (0x8006A5B4: `lw; addiu 1; sw` — a counter, not a
boolean); the EU/org install arms only test != 0 in the window dumped.

## 4. StopCallback's argument is dead; the boot probe erratum

- g3_jp 0x80020070 (main's StopCallback a0, pass 108's open) = the
  asciz row "file not found\n" in data_80020000. The call chain in
  main: the boot probe `jal 0x8002A8AC` (a0 = sp+0x20, a1 = 0) returns
  v0; v0 == 0 -> a0 = 0x80020070 and `jal 0x80047FEC` (the error
  print/halt helper); StopCallback at 0x800225D0 then runs with a0
  still = the string pointer — a REGISTER LEFTOVER, not an argument.
  The third StopCallback site (g3_jp 0x8002FCEC, inside
  func_8002FC68's body, the shutdown routine main calls at 0x80022594
  before the walk registration) passes 0x80020B64 = the same "file not
  found\n" string at its other placement — same leftover mechanism.
- StopCallback's impl (0x8004AC78, *(P+0x10)) byte-read end to end:
  reads the 0x800963EC enabled-flag, calls impl 0x8004B444, writes the
  flag cells through 0x8009747C/80, calls 0x8004B4F4 — a0 is
  overwritten in the first arm's delay slot (`addiu a0,s0,0x38`) and
  NEVER read. VERIFIED: StopCallback() ignores its first argument.
- ERRATUM to pass 108 §3/§7: the boot probe cited as "0x8002AAAC" is
  0x8002A8AC (0x8002AAAC is the previous function's epilogue `addiu
  sp,sp,0xA8` — one-hex drift, same family as pass 109's binner-gate
  erratum). Probe identity (first instructions of 0x8002A8AC's
  callee-shape region): a sound-estate pointer load *(0x800BBB7C) +
  halfword accumulators — the probe's full decode stays open.
- DMACallback census (completes the API map): per-channel wrappers
  g3_jp 0x8005E7A0 (spec 0), 0x8005E7C4 (spec 1), 0x8005FBAC (spec 3),
  0x80064BF0 (spec 4) — each `DMACallback(ch, a0)`, a1 = the passed fn;
  inline sites: spec 1 (0x8004B8B4), spec 2 (0x8004D784 fn 0x8005D944
  and 0x8004D9F4). All library-internal (psyq CD/file drivers).
- main's post-StopCallback call (g3_jp 0x800225D8) = the thin wrapper
  0x8004B074 over sound-module 0x80071704 (census-level identity).

## 5. Verified vs inferred; opens

VERIFIED (byte/instruction-level against the true baselines 8/8
MATCH): the VSync* thunk pair's a0 handling and per-module addresses
(§1); VSyncCallbacks' zero callers and the registrar's zero direct
callers in all four modules; the 13-site table-range reference map
(impl block only); the four slot-table bases; the swap machine's
arms/restore/trampoline/half-rate gate (§2); the six-cell family map
and init values (§3, org saved-handler cells inferred by stride and
labeled); the StopCallback impl's dead a0 and the leftover-string
mechanism (§4); the 0x8002A8AC probe address and main's boot-failure
block.

INFERRED (labeled): the runtime interleaving of the swap arms and the
possible double-pump of the tick during the channel-0 window (§2
open); the org saved-handler cell addresses by stride (§3); the
0xF2000002/0003 command-word gloss for the seq control arms (shape
only); the five further count-cell referencers in the impl block are
impl-family members (identity only, not decoded — psylib lane).

OPENS: the 0x8002A8AC probe's full body; the trampoline's
double-pump question at runtime; func_8006A910's toggle cell
D_800BB208's other readers; D_800AB314's writer set and the pad
cluster opens (pass 105's list — next pass); the EU/org init-handle
cells' values; whether the EU/org guard cells are counters like the
JP one (install-side increment sites not yet located in the EU/org
windows dumped).
