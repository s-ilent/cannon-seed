# R1 pass 120 — the seq swap machine's double-pump question closes
# STATICALLY: the slot-0 tick install and the slot-0 NULL release are dead
# in all four retail images (the guard counter's only increment is
# unreachable — the a0 = 0 wrapper is zero-called in every module), slot 0
# keeps main's walk registration for the whole session, and the tick pumps
# exclusively through the channel machine; the EU/org guard counters
# verified with their increment arms; the trampoline twins and the
# saved-handler cells byte-verified (pass 110 errata)

Closes pass 110 §2's OPEN ("whether the tick is double-pumped —
trampoline direct call + slot-0 dispatch — during the channel-0
window") on the static leg, and pass 110 §3's OPEN ("whether the EU/org
guard cells are counters like the JP one"). All addresses absolute per
module; docs only, zero tree change. Method: the numpy five-channel
cell census + absolute-target disassembly over the TRUE baselines
(8/8 MATCH), the jal-target census for every machine/wrapper/thunk,
and delta-chained twin location (every EU twin sits at JP +0xBA8,
org_jp at JP -0x2B64, org_eu at JP -0x2004 inside the seq block).

## 1. The machine's argument and mode map (g3_jp func_8006A548)

The install machine reads ONE register argument and ONE state word:

- a0 = the wrapper flag: only the case-5 arm reads it.
- the mode word D_801703D4 selects the arm (switch at 0x8006a574-a0):
  mode 0 -> EXIT with no state change (0x8006a584);
  mode 1 -> the default arm;
  mode 2 -> s1 = 0xF2000002, pitch s0 = 0x44E8, channel cell = 6
  (0x8006a5f8-60c);
  mode 3 -> s1 = 0xF2000002, pitch s0 = 0x89D0, channel cell = 6
  (0x8006a5e8-60c);
  mode >= 4 except 5 -> the default arm (0x8006a5a0 -> 0x8006a618);
  mode 5 -> the a0-driven arm (0x8006a5a8): a0 != 0 -> s1 =
  0xF2000003, channel cell = 0 (THE SWAP path), flag s0 = 1; a0 == 0 ->
  the guard counter D_801474A8 INCREMENTS (0x8006a5b0-c4: lw/addiu 1/sw)
  and the arm joins the registration phase without touching the channel
  cell.
- the default arm (0x8006a618, modes 1 and 4+): exits unchanged when
  lw D_8016AB3C != 0; else channel cell = 6, pitch s0 = 0x00204CC0 /
  mode (mode < 0x46) or 0x00409980 / mode, the VARIANT cell D_801474B4
  increments (0x8006a684-94 — a counter here, not a boolean), and the
  arm joins the registration phase.

The registration phase (0x8006a6dc) is the pump decision, reached by
EVERY non-exit arm:

- guard D_801474A8 != 0 -> VSyncCallback(a0 = 0x8007BF8C) on slot 0
  (0x8006a6f0-f8) and EXIT. The channel machine is untouched. NOTE the
  argument: 0x8007BF8C is a SEQ-DATA row (words 0x0C330200/0xFFFFFFFE...),
  NOT the tick function — see the erratum below.
- guard == 0 -> the sound-command sequence (func_8004B3C4,
  func_8006AA90(s1), func_8006A958(s1, s0, 0x1000), two bgez spin
  waits, func_8006AA2C(s1)) and THEN the channel swap (0x8006a750-b8):
  channel cell == 0 -> InterruptCallback(0, NULL) frees channel 0, the
  return (the displaced dispatcher) is saved into D_801474BC, and
  InterruptCallback(0, 0x8007A8DC = THE TRAMPOLINE) re-registers;
  channel cell != 0 -> InterruptCallback(chan, variant == 0 ?
  0x8007BF8C : 0x8007A910). func_8004B4F4 closes.

ARGUMENT ERRATUM to pass 110 §2: the chan-6 arms' callback arguments
are the SEQ-DATA addresses 0x8007BF8C (variant == 0) and 0x8007A910
(variant != 0) — raw words 0x3C058007/0x24A5BF8C and 0x3C058007/
0x24A5A910 at 0x8006a798-aac — NOT the functions pass 110 §2 named:
0x8006BF8C (the real tick, the trampoline's jal target, a genuine
function prologue loading D_8016ABDC) and 0x8006A910 (the real
half-rate gate, the D_800BB208 toggle). The same one-hex-digit-high
data addresses ride the DEAD install arm's a0 (0x8007BF8C) in all four
modules (EU 0x8007CB44, org_jp 0x80079428, org_eu 0x80079F98 — vs the
verified code twins 0x8006CB44/0x80069428/0x80069F98; the data content
byte-checked: nops/0x0000FFFF/sequence rows). ONE EXCEPTION: org_jp's
variant != 0 arm alone carries the REAL gate address 0x80067DAC
(0x80067c34-8: lui a1,0x8006 — the code twin), while JP/EU/org_eu
carry the +0x100000 data rows — a per-module inconsistency inside the
same arm pair. Since the
chan-6 path is LIVE (the default arm runs it), the retail game's
survival implies the channel-6 event never delivers (INFERRED — the
registered data rows would otherwise execute as code); the mode-word
mechanism below shows the variant-0 arm additionally requires command
codes 2/3, and the mode-1 default arm increments the variant BEFORE
the registration read, so the variant-0 arm needs a first-ever command
2/3 with no prior default-arm call.

The mode word's mechanism (the seq command intake, 0x8006a3c8-fc, one
function before the machine): a0 = the command word; a0 & 0x1000 ->
D_8016AB3C = 1 (the machine's exit gate SET) and D_801703D4 = a0 &
0x0FFF; else D_8016AB3C = 0 and D_801703D4 = a0 RAW; the command is
then dispatched through jtbl_80021F4 (mode < 6, sltiu/slti guards,
0x8006a400-34). The machine's "modes" are the seq COMMAND codes, and
the writers are all inside the seq block: the intake (0x8006a3e4/3fc),
and three command handlers re-storing 5 / a0 / 0x3C-then-5 (0x8006a460/
48c/49c) behind the D_801474B8 init-handle test (0x8006a444/46c — B8
is the initializer's jal 0x8004E1B0 return, pass 110 §3).

The two wrappers (0x8006a7d8: machine(1); 0x8006a7f8: machine(0)) are
its only callers (the machine's own jal census = the two wrapper sites,
nothing else). The swap wrapper has exactly TWO callers per module —
the movie band: g3_jp 0x80029d34/0x80029e50, g3_eu 0x80029d28/0x80029e40,
g3org_jp 0x8002a9dc/0x8002aaf8, g3org_eu 0x8002a988/0x8002aaa0 (the
sound/seq control arms of the movie playback band; the boot module
carries none).

## 2. THE PUMP VERDICT: no double-pump is reachable in any retail image

The double-pump scenario needs slot 0 = the tick (the install arm) to
coexist with channel 0 = the trampoline (whose body jalr's the saved
dispatcher and then jal THE TICK unconditionally). The install arm
fires only when the guard != 0. The guard's COMPLETE reference set per
module (six sites, byte-identical roles):

| role            | g3_jp          | g3_eu          | g3org_jp       | g3org_eu       |
|-----------------|----------------|----------------|----------------|----------------|
| init store      | 0x8006a154     | 0x8006ad04     | 0x800675f0     | 0x80068158     |
| increment lw/sw | 0x8006a5b0/c0  | 0x8006b158/68  | 0x80067a4c/5c  | 0x800685ac/bc  |
| install test    | 0x8006a6dc     | 0x8006b284     | 0x80067b78     | 0x800686d8     |
| restore test    | 0x8006a83c     | 0x8006b3e4     | 0x80067cd8     | 0x80068838     |
| restore zero    | 0x8006a858     | 0x8006b400     | 0x80067cf4     | 0x80068854     |

The increment arm is reachable ONLY through machine(0) (the case-5
a0 == 0 path), and machine(0)'s only entry is the a0 = 0 wrapper —
whose caller census is EMPTY in all four modules (g3_jp func_8006A7F8,
g3_eu 0x8006B3A0, g3org_jp 0x80067C94, g3org_eu 0x800687F4: zero jal
callers, zero word references). The restore's zero-write sits in the
restore arm's guard != 0 branch — dead for the same reason. The
initializer stores 0. Therefore the guard is IDENTICALLY 0 in every
reachable state: the install-phase test always takes the guard == 0
branch, so

- the slot-0 tick install (g3_jp 0x8006a6f0-f8 and its byte-verified
  twins g3_eu 0x8006b298-a0 / org_jp 0x80067b8c-94 / org_eu
  0x800686ec-f4, a0 = the seq-data address of the erratum above) is
  DEAD CODE in all four images — and doubly so: even unreached-state
  arguments would have registered a data row, not a function;
- the restore arm's slot-0 NULL release (g3_jp 0x8006a850-54) is DEAD
  CODE in all four images;
- slot 0 keeps main's own registration (the walk, g3_jp 0x800225a4)
  for the whole session — the seq machine NEVER touches slot 0;
- the tick pumps through the channel machine ALONE: at most once per
  VBlank (channel 0 = the trampoline's jal tick after the saved
  dispatcher; channel 6 = the tick or the half-rate gate by the
  variant cell). THE DOUBLE-PUMP CANNOT HAPPEN.

ERRATUM to pass 110 §1's verdict sentence: "held by the walk (main)
then the seq tick (install) then NULL (release)" — the "seq tick
(install)" and the "NULL (release)" arms are the dead arms proven
above; slot 0 is the walk's for the entire session and the seq's
slot-0 sites never execute. Pass 110 §2's "the actual order is runtime
behavior" hedge is RESOLVED statically: the arms are mutually
exclusive per call AND the slot-0 arms are unreachable in every
reachable state.

ERRATUM to pass 110 §3: "the EU/org install arms only test != 0 in
the window dumped" — the EU/org guards ARE counters with byte-identical
increment arms (the table above; g3_eu 0x8006b150 gate `bne a0,zero`,
org twins same shape), and the same unreachable-wrapper verdict holds
in all three non-JP modules.

## 3. The restore arm and the VSyncCallback argument convention

The restore (g3_jp func_8006A818; EU 0x8006B3C0, org_jp 0x80067CB4,
org_eu 0x80068814 by the same deltas): exits when lw D_8016AB3C != 0;
zeroes the variant cell; func_8004B3C4; then the guard test (dead) —
the guard != 0 arm is VSyncCallback with a0 = 0 in its delay slot
(0x8006a850/854) — followed by guard = 0; the guard == 0 path: channel
cell == -1 -> nothing; == 0 -> InterruptCallback(0, lw D_801474BC = the
saved handler — the dispatcher comes back); != 0 -> InterruptCallback
(chan, 0); the channel cell resets to -1 (0x8006a898-a0); func_8004B4F4.

Argument-convention note (resolves pass 110 §1's thunk table): psyq's
VSyncCallback is the SINGLE-argument slot-0 entry — a0 IS the callback
function, and the thunk's delay-slot `addu a0,zero,zero` forces the
REGISTRAR's slot argument to 0 internally. So the install arms pass the
tick in a0 (0x8006a6f0-f4), and the restore's dead arm passing a0 = 0
IS VSyncCallback(NULL) — the slot-0 release. The restore's caller is
main's boot block alone (g3_jp jal 0x80022744, right after the walk
registration at 0x800225a4), where the channel cell is still at its
init -1 and the guard at 0, so the boot restore is a no-op that only
re-asserts the -1 channel cell. The trampoline (g3_jp 0x8006A8DC) reads
the saved-handler cell, jalr's it when nonzero, then jal THE TICK —
byte-verified twins below.

## 4. Twin map (verified by the jal census and byte dumps)

| member               | g3_jp      | g3_eu      | g3org_jp   | g3org_eu   |
|----------------------|------------|------------|------------|------------|
| machine              | 0x8006A548 | 0x8006B0F0 | 0x800679E4 | 0x80068544 |
| wrapper (a0 = 1)     | 0x8006A7D8 | 0x8006B380 | 0x80067C74 | 0x800687D4 |
| wrapper (a0 = 0)     | 0x8006A7F8 | 0x8006B3A0 | 0x80067C94 | 0x800687F4 |
| trampoline           | 0x8006A8DC | 0x8006B484 | 0x80067D78 | 0x800688D8 |
| saved-handler cell   | D_801474BC | 0x800BBA48 | D_80155170 | 0x800C8754 |
| tick (code, trampoline target) | 0x8006BF8C | 0x8006CB44 | 0x80069428 | 0x80069F98 |
| half-rate gate (code) | 0x8006A910 | 0x8006B4B8 | 0x80067DAC | 0x8006890C |
| install/chan-6 callback args (seq data, variant0/variant1) | 0x8007BF8C/0x8007A910 | 0x8007CB44/0x8007B4B8 | 0x80079428 / 0x80067DAC (the REAL gate) | 0x80079F98/0x8007890C |
| guard cell           | D_801474A8 | 0x800BBA38 | D_8015515C | 0x800C8744 |
| channel / variant    | D_801474B0/B4 | 0x800BBA3C/BBA40 | D_80155164/68 | 0x800C8748/4C |
| mode word            | D_801703D4 | (EU twin +0x850 band) | (org twins) | (org twins) |

The trampolines are byte-verified in all four modules (saved-cell load,
jalr, jal tick): EU 0x8006b484-a4 (cell 0x800BBA48, tick 0x8006CB44),
org_jp 0x80067d78-94 (cell D_80155170, tick 0x80069428), org_eu
0x800688d8-f4 (cell 0x800C8754, tick 0x80069F98). ERRATUM to pass 110
§3's stride-inferred org saved-handler cells: the real cells are
D_80155170 and 0x800C8754 (+0xC from the channel cells D_80155164/
0x800C8748, matching the JP channel-to-saved stride), NOT the
inferred D_8015516C/0x800C8750. The EU half-rate gate and org twins
are cited at the machine-relative deltas (+0xBA8 / -0x2B64 / -0x2004)
and byte-checked at the variant-cell test shape; the mode word's
EU/org twins are the seq lane's data row (not chased here).

## 5. Verified vs inferred; opens

VERIFIED (byte/instruction-level against the true baselines 8/8
MATCH): the mode switch and the a0-driven case-5 arm including the
guard increment (§1); the registration phase's guard test and both
channel-swap arms (§1); the guard's complete six-site reference set in
all four modules and the a0 = 0 wrappers' zero-caller status in all
four (§2 — the reachability proof); the restore arm's shape and its
single boot caller (§3); the trampoline/saved-handler/tick twin table
(§4); the swap wrapper's exactly-two movie-band callers per module
(§1).

INFERRED (labeled): the movie-band call sites' enclosing functions
(the 0x80029xxx/0x8002Axxx band ownership is pass 77/81's movie
territory; the enclosing function extents were not chased); the
half-rate gate's EU/org addresses by delta (shape-checked, not
byte-diffed); the mode word's EU/org twin addresses; the runtime
interleaving of the SOUND-command sequence relative to the VBlank edge
(the spin waits' length is runtime behavior).

OPENS: the channel-6 event's delivery liveness (the live default arm
registers seq-data rows as channel-6 callbacks — the retail game's
survival says the event never delivers; the kernel event-enable census
is the seq lane's next step); the jtbl_80021F4 command handlers' full
map (the seq command vocabulary behind the mode word); the mode-word
command values' runtime set (the intake's callers); the dead arms'
fate (the slot-0 install/release pair and the guard counter are
cleanup candidates only if the owner ever wants the lane); the
half-rate gate's toggle cell D_800BB208's other readers (pass 110's
remaining open, unchanged); func_8006A958/func_8006AA90/func_8006AA2C's
command semantics (the sound lane).
