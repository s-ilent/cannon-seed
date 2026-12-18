# R1 pass 108 — the launcher walk is LIVE in all four game modules:
# main() registers it as the V-BLANK interrupt callback via psyq's
# VSyncCallback; pass 103's dead-code finding takes its erratum (the
# lui probe searched the wrong %lo composition)

Advances pass 107 §4's follow-up (the EU/org walk liveness scans) and
retires pass 103 §4's dead-code finding. All addresses absolute per
module; docs only, zero tree change.

## 1. The five-channel liveness scan (scripts/walk_liveness_scan.py,
##    banked as tools/walk_liveness_scan.py)

Targets: every instruction VA inside each module's walk span
(entry .. epilogue delay slot). Channels: encoded j/jal, I-type branch
targets (beq/bne/blez/bgtz + REGIMM), raw words, lui+lo compositions
(addiu pointer formation + load/store), gp-relative (module gp).

| module     | walk entry  | walk span (incl.)       | pacer twin   | live inbound edges |
|------------|-------------|-------------------------|--------------|--------------------|
| g3_jp      | 0x8002370C  | 0x8002370C..0x80023D74  | D_800ABE4C   | 1 (lui)            |
| g3_eu      | 0x8002376C  | 0x8002376C..0x80023DD4  | D_800AC69C   | 1 (lui)            |
| g3org_jp   | 0x800240E8  | 0x800240E8..0x80024750  | D_800B8D80   | 1 (lui)            |
| g3org_eu   | 0x80024100  | 0x80024100..0x80024768  | D_800B9594   | 1 (lui)            |

The single live edge per module is the SAME shape at the boot driver
(main's embedded body, inside the data row per pass 93):

- g3_jp 0x8002259C/0x800225A0: `lui a0, 0x8002` + `addiu a0, a0, 0x370C`
  → a0 = 0x8002370C; 0x800225A4 `jal 0x8004A6A8`.
- g3_eu 0x80022600/0x80022604: a0 = 0x8002376C; 0x80022608
  `jal 0x8004A0E8` (= the carved row `VSyncCallback.s`).
- g3org_jp 0x80022F14/0x80022F18: a0 = 0x800240E8; 0x80022F1C
  `jal 0x80047B44`.
- g3org_eu 0x80022F2C/0x80022F30: a0 = 0x80024100; 0x80022F34
  `jal 0x8004753C`.

ZERO live edges in the branch/word/jal channels for all four modules
(no branch into the walk from outside, no pointer-table entry, no
direct call — the walk is reached ONLY through the callback
registration). 62 internal edges per module (branch/jal, the walk's
own plumbing; g3org_eu's splat even alabels the entry D_80024100).

## 2. THE PASS-103 ERRATUM

Pass 103 §4 banked "zero lui/addiu assemblies (hi 0x8002 / lo
−0x48F4)". That composition assembles to 0x80020000 − 0x48F4 =
0x8001B70C — 0x8000 BELOW the walk entry. The probe wrongly added
0x8000 to the lo half (the round-up step is only correct when lo >=
0x8000; here lo = 0x370C < 0x8000, so the true pair is hi 0x8002 /
lo +0x370C). The reference existed all along at 0x8002259C. Pass 103's
branch/word/jal channel results were correct — the walk really has no
other inbound edges — but the "walk is unreferenced" verdict, the
"vestigial producer->dead-consumer chain" reading of the pacer, and
the "the trio's A and C setter arms are dead in g3_jp" consequence ALL
take the erratum.

## 3. The registration chain (g3_jp instruction-level; twins below)

main() = the boot driver 0x800224C0 (pass 93) calls, in order:
0x800224D8 `jal ResetCallback` (0x8004A618, a0 = 2 from 0x800224D4's
delay-slot ori), then after the 0x8002AAAC(sp+0x20, 0) probe and its
conditional block, 0x8002259C/0x800225A0 form a0 = &walk and
0x800225A4 `jal VSyncCallback`. main's later `StopCallback`
0x800225D0 passes a0 = 0x80020070 (a D_80020000-row address, not the
walk) and the post-loop site 0x80022724 passes a0 = 0 — neither
touches the walk's slot (byte-verified).

psyq intr-family map (g3_jp; the carved rows name the API surface):

| address    | symbol             | forwards to       |
|------------|--------------------|-------------------|
| 0x8004A618 | ResetCallback      | *(P+0xC) = startIntr |
| 0x8004A648 | InterruptCallback  | *(P+0x8) = setIntr   |
| 0x8004A678 | DMACallback        | *(P+0x4)             |
| 0x8004A6A8 | VSyncCallback      | *(P+0x14)            |
| 0x8004A6DC | VSyncCallbacks     | *(P+0x14)            |
| 0x8004A70C | StopCallback       | *(P+0x10)            |

P = *(0x80097474) = 0x80097454 (image-initialized self-referential
table: P+0x20 = the pointer cell itself; members 0x80021668, 0,
0x8004AA74, 0x8004A7B0, 0x8004ABC8, NULL, 0x8004AC78, 0x800963EC).

- VSyncCallback (0x8004A6A8): `v0 = P; a1 = a0 (the fn); F = *(P+0x14);
  jalr F` with the delay slot forcing a0 = 0 — F(0, fn).
- F = *(P+0x14) = func_8004B168 (image value NULL — filled at runtime
  by startIntr's init): `slot = 0x800974B0 + a0*4; if (*slot != a1)
  *slot = a1` — the SLOT REGISTRAR for the 8-word callback table at
  0x800974B0.
- startIntr (0x8004A7B0, the ResetCallback impl): guards on the
  0x800963EC halfword flag, writes through the pointer cells
  0x80097478/7C/80, then the factory func_8004B094: zeroes
  *(0x800974D4's value), stores 0x107 there, zeroes 0x800974D0, calls
  0x8004B194(0x800974B0, 8) = the 8-slot table CLEARER, calls
  InterruptCallback(0, 0x8004B0EC) = registers the DISPATCHER, and
  fills P+0x14 = func_8004B168 (the slot registrar) and P+0x4 =
  func_8004AD3C's return (the DMACallback impl).
- The DISPATCHER func_8004B0EC: `s0 = 0x800974B0; count = *(0x800974D0);
  *(0x800974D0) = count+1; loop { v0 = *s0; if (v0 != 0) jalr v0;
  s0 += 4; s1++; } while (s1 < 8)`. SLOT 0 IS CALLED ON EVERY
  INVOCATION (the NULL-guard only skips calls; the count only shrinks
  the tail window slots[1..8-count)). Whoever holds slot 0 runs on
  every dispatcher pump.
- NET: main() registers the launcher walk as the V-BLANK callback —
  slot[0] = &walk — and the walk's body executes per dispatcher pump,
  self-paced by the pacer (read at the walk's first instruction:
  nonzero -> decrement and exit; the results module's writers
  0x800448A8/0x80044A48 arm 0x3C, so the body runs once per arming).

## 4. The twin map (EU/org modules)

| module   | VSyncCallback | P cell      | P (=table)  | slot registrar twin |
|----------|---------------|-------------|-------------|---------------------|
| g3_jp    | 0x8004A6A8    | 0x80097474  | 0x80097454  | func_8004B168       |
| g3_eu    | 0x8004A0E8    | D_80097C90  | (row-bound) | (chain verified at the VSyncCallback boundary) |
| g3org_jp | 0x80047B44    | 0x800A41BC  | 0x800A419C  | (byte-identical thunk shape) |
| g3org_eu | 0x8004753C    | 0x800A499C  | 0x800A497C  | (byte-identical thunk shape) |

g3_eu's VSyncCallback is a carved, symbol-bound row (VSyncCallback.s,
0x8004A0E8, P cell D_80097C90, F = *(P+0x14), delay-forced a0 = 0).
The org twins are instruction-identical to g3_jp's thunk shape with
their own P cells; both org tables match the g3_jp layout 1:1 (self-
reference at +0x20, NULL at +0x14, the same 8-member member classes).
The walk row-base twins (the init signatures, per module):

| module   | row base   | init site             |
|----------|------------|-----------------------|
| g3_jp    | D_801474FC | (pass 103)            |
| g3_eu    | D_80147E28 | 0x80023810/0x80023814 |
| g3org_jp | D_801551B0 | 0x8002418C/0x80024190 |
| g3org_eu | D_80155AA0 | 0x800241A4/0x800241A8 |

## 5. The replacement chain — who takes slot 0 from the walk

Exactly three VSyncCallback call sites per module: main's walk
registration plus TWO in the sound/seq module:

| module   | main site  | seq install site | seq release site |
|----------|------------|------------------|------------------|
| g3_jp    | 0x800225A4 | 0x8006A6F8       | 0x8006A850       |
| g3_eu    | 0x80022608 | 0x8006B2A0       | 0x8006B3F8       |
| g3org_jp | 0x80022F1C | 0x80067B94       | 0x80067CEC       |
| g3org_eu | 0x80022F34 | 0x800686F4       | 0x8006884C       |

- INSTALL (g3_jp, func_8006A548's .L8006A6DC arm, row-annotated):
  `if (*(0x801474A8) != 0) { a0 = SsSeqCalledTbyT (0x8006BF8C);
  VSyncCallback(SsSeqCalledTbyT) }` else the intr_stop_begin teardown
  arm. g3_eu's twin: guard cell 0x800BBA38 (an image-resident cell,
  not the JP below-image estate — per-module data placement differs),
  arg = 0x8006CB44 (the EU SsSeqCalledTbyT twin), same polarity.
- RELEASE: `VSyncCallback(NULL)` (the thunk's delay slot forces the
  registrar's fn = 0 through to slot 0) then the guard cell cleared
  (g3_jp 0x8006A85C `sw zero, D_801474A8`; g3_eu clears its companion
  0x800BBA40). Byte-identical shape in both dumps.
- CONSEQUENCE: the walk holds slot 0 from main's registration until
  the sound/seq module's first install; after that the walk is never
  called again by this dispatcher (no re-registration site exists in
  any of the four images). The trio's A/C arms therefore fire in the
  VBLANK CONTEXT during the walk's registration window, while the
  B/D/rewind arms (func_8002343C family) run in the main-loop
  context.

## 6. Consequences and errata

- Pass 103 §4 "THE DEAD-CODE FINDING": RETIRED for all four modules.
  The walk was never dead — the lui probe missed the boot driver's
  embedded reference (§2). The branch/word/jal zero-edge results stand.
- Pass 103 §4 "vestigial producer->dead-consumer chain" (the pacer
  writers 0x800448A8/0x80044A48): RETIRED — the consumer is the
  registered VBlank callback.
- Pass 103 §4 "the trio's A and C setter arms are dead in g3_jp":
  RETIRED — they are live VBlank-context traffic while the walk holds
  slot 0. Pass 107 §4 "the dead-code finding now stands only for the
  g3_jp link": RETIRED — no module has a dead walk.
- Pass 107 §4's "g3org_jp/g3org_eu trio blocks at instruction level"
  open: still open (this pass verified the org VSyncCallback/entry/
  row-base/store patterns, not the five-condition gate bodies).
- The sdk-curation lane gains a banked anchor set: the psyq intr
  family (ResetCallback/InterruptCallback/DMACallback/VSyncCallback/
  VSyncCallbacks/StopCallback/setIntr/startIntr) is present and
  symbol-bound in g3_jp/g3_eu; the org twins are shape-verified.

## 7. Verified vs inferred; opens

VERIFIED (instruction/byte-level, true baselines + carved rows): the
four walk entries/spans/pacers/row bases (§1/§4); the boot driver's
lui+addiu+jal triple in all four (§1); pass 103's wrong-%lo mechanism
(§2); g3_jp's VSyncCallback/slot-registrar/dispatcher/startIntr/factory
bodies (§3); g3_eu's symbol-bound VSyncCallback row; the org thunk
twins' byte-identical shape and P-table layouts (§4); the three-site
VSyncCallback census per module and the install/release/guard shapes
(§5); main's StopCallback call arguments (0x80020070 / 0 — not the
walk).

INFERRED (labeled): the VBLANK context of the dispatcher's pump (the
dispatcher is registered via setIntr, the intr layer is the psylib
lane's territory — the exact channel/level is that lane's call); the
runtime order of main's registration vs the seq module's install (the
image fixes only the call sites, not the interleaving).

OPENS: the dispatcher's invocation channel and cadence (psylib intr
lane — setIntr/startIntr/trapIntr); the walk's live window behavior
(what the boot/sequence VBlank walk actually drives in the record
estate — its callees func_800270E8/func_800279CC/func_80027C28 remain
undecoded, pass 103's opens carry them); 0x80020070's identity (the
StopCallback(0x80020070) argument, a D_80020000-row address) and the
0x8002AAAC boot probe; the g3org trio blocks at instruction level;
the guard-cell identities per module (g3_jp D_801474A8 sits 0x54
before the row base — same estate; g3_eu's 0x800BBA38 is
image-resident); whether any of slots[1..7] of the 0x800974B0 table
are ever registered (only slot 0 has a registration site).
