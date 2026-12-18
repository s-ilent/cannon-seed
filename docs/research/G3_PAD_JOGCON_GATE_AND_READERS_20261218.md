# R1 pass 111 — the jogcon gate closes: D_800AB314's writer set is an
# accessor trio armed once from main's boot block (id 17 of the
# func_80025944 option system) and destroyed by the census's own
# zero-at-join — func_8002704C is dead by construction; func_8002FFB8's
# chain is five-channel zero-referenced (unrooted) in g3_jp; the four
# position readers' signatures and input cells bank

Advances pass 105's OPENS. All addresses g3_jp; docs only, zero tree
change. Tool: tools/intr_slot_census.py (pass 110).

## 1. D_800AB314's writer set — CLOSED (the jogcon gate's retail bug)

The census (gp channel, gp = 0x800AB26C) finds six references:

- 0x80026F48 `sh zero, 0xA8(gp)` — the census's unconditional
  zero-at-join (pass 105 §1 step 4);
- 0x80027014 `lh v1, 0xA8(gp)` + 0x80027040 `sh zero, 0xA8(gp)` — the
  post-loop check (read) and the in-arm clear (see below);
- 0x800299B0/99C0/99CC — a dedicated ACCESSOR TRIO:
  func_800299B0 = the getter (`lh 0xA8(gp); jr ra`),
  func_800299BC = the setter-to-1 (`ori v0,1; sh; jr ra`),
  func_800299CC = the clearer-to-0 (`sh zero; jr ra`).

Accessor caller census: the setter has exactly ONE caller — main's
boot block 0x800227B8 inside func_8002278C (the init function main
calls at 0x8002258C, before the walk registration and the boot
probe). The arming is CONDITIONAL: 0x800227A4 `jal func_80025944`
(delay a0 = 0x11) — the option/config dispatcher called with id 17 —
and only if its return == 1 does the setter run; 0x800227C0 then
queries id 2. So D_800AB314 = 1 iff option 17 is on at boot. The
getter and the clearer are zero-referenced dead accessors.

THE MECHANISM (pass 105's finding upgraded from observed-dead to
dead-by-construction): the census func_80026D6C zeroes D_800AB314 at
its join (0x80026F48) BEFORE the mapper loop, and the post-loop check
(0x80027014: `lh v1, 0xA8(gp)`; if != 1 skip; if == 1 and slot 0's
TYPE (D_80165242) == 8 -> the jogcon re-arm func_8002704C; if == 1
and the type is neither 8 nor 0 -> the flag is cleared at 0x80027040
and the function exits) therefore reads the value it just zeroed —
the boot arming cannot survive to the check inside ANY census call,
and the setter fires only once at boot. The jogcon re-arm is
UNREACHABLE in g3_jp by dataflow, not just by observation. (The
design intent is legible: option 17 arms a per-boot jogcon flag; the
census was meant to test slot 0's TYPE == 8 — the id-0x41 device
class — and clone slot 0's config into slot 3; the zero-at-join
destroys the flag first.)

## 2. func_8002FFB8's caller — CLOSED: the chain is unrooted

Five-channel census (jal/word/lui/gp/branch): func_8002FFB8 has ZERO
references of any kind in g3_jp. Its chain entry func_8002FFD0 has
exactly one inbound edge — a branch from 0x80030020, INSIDE
func_8002FFB8's own body (the result-switch region). func_8002FF48's
epilogue (jr ra at 0x8002FFB0 + delay) rules out fall-through into
func_8002FFB8. ERRATUM to pass 105 §5's summary line: "func_8002FFB8's
chain (mode 2, live)" — the chain is NOT live; it is unreferenced
object code in g3_jp (the same class as pass 109's func_80045968).
The LIVE mode-2 poll is func_8002FF48 alone (its caller func_8002FDB8
at 0x8002FE44, the render loop, banked pass 105). The richer result
switch (0x8002FFE0..0x80030018+) belongs to the unrooted chain; its
arm-level decode is deferred until a caller exists (none does, in any
channel).

## 3. The four position readers — signature + input cells banked

Common signature, verified from the readers' own prologues: a0 = the
pair-x pointer, a1 = the pair-y pointer (both saved to callee-saved),
a2 = the slot (sext via sll16/sra16); record addressing =
slot*0x44 through D_80165200 (the *17*4 = 0x44 idiom). All four read
the record's +0x00/+0x02 pair cells as inputs. pass 105's "(pair)"
call-shape gloss refines to (pair_x_ptr, pair_y_ptr, slot).

- func_800286A4 (type 1): reads +0x00/+0x02/+0x26/+0x38; branches on
  +0x38 (the analog-mode cell the dispatcher's dual-analog arm also
  reads); the zero arm computes against lh 0x800BBDA6 with the -127
  axis-center idiom (addiu v0,-127) and writes the +0x30 region.
- func_800289D8 (neGcon): prologue saves a0->s7, a1->fp; reads
  +0x00/+0x02 (s0/s1), lhu D_800BBB2C, and the per-slot halfword
  array at 0x800BB30C[slot] (lui-form, NOT the dispatcher's gp-based
  toggle cells D_800AB30C — two distinct estates).
- func_80028D3C (else): standard shape (s6 = a0, s7 = a1, slot = a2),
  reads +0x00 first.
- func_80029028 (mouse): head + cold-tail split (the second splat
  unit's prologue at 0x80029084 — the same head+tail pattern as the
  census func_80026D6C's 23 units); mult-idiom blocks (the
  mult/mflo pairs my first dump printed as .words); reads lh
  0x800BC596, lh 0x800BBAEC, and the record pair.

ARM-LEVEL REMAINING: each reader's full per-arm mask semantics (what
each returns into the dispatcher's s0) stay open — this pass banks
the signature, the input cells and the key branches only.

## 4. Verified vs inferred; opens

VERIFIED (byte/instruction-level, true baselines 8/8 MATCH): the
six-site D_800AB314 reference map and the accessor trio's shapes
(§1); the setter's single caller and the func_80025944(17)
conditional arming (§1); the census's zero-at-join -> check dataflow
(§1); func_8002FFB8's five-channel zero and func_8002FFD0's single
internal edge (§2); func_8002FF48's epilogue (no fall-through, §2);
the four readers' prologues/signatures, record addressing and input
cells (§3).

INFERRED (labeled): the option-17 = jogcon-mode gloss for the
func_80025944 id (the id vocabulary is fire-45's open); the design
intent reading of the jogcon gate (§1, marked as intent); the mouse
reader's axis-source cells' roles (0x800BC596/0x800BBAEC).

OPENS: the four readers' arm-level mask maps (§3); func_80025944's
id vocabulary (fire-45 Next (2)); the AB314 twins in g3_eu/g3org
(their dispatcher arms' live-ness — pass 105's open); the dead
accessors' fate (getter/clearer unreferenced — cleanup candidates
only if the owner ever wants the lane); whether func_8002FFB8's chain
has a live path in another module (the func_8002704C-style
cross-module question).
