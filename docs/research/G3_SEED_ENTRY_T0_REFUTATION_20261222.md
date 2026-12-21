# R1 pass 129 — the seed's entry-t0 question closes BY REFUTATION: the
# record-loop counter is initialized in-function at head+0x24
# (`addu t0, zero, zero`, word 00004021) in ALL EIGHT seed twins —
# pass 125's "THE t0 QUIRK (byte-fact)" was a head-write census misread
# (rd = 8 omitted, contradicting the note's own 264-byte prefix match) —
# the boot-chain t0-flow census (the ra KSEG-bit trick, the no-op stub,
# the all-ambient chain, the mainmenu wrappers' zero static refs) banked
# as corroboration + tooling — the PCSX-Redux runtime question is MOOT

Closes pass 125's remaining open (b) and pass 127's remaining open (b).
All addresses RUNTIME. Docs only, zero tree change. Byte evidence: all
eight TRUE payloads (`scripts/pass129_seed_entry_t0.py`, banked, exits 0).

Sanity at open: baselines 0/8 MISMATCH (the woven-era rollback signature),
ORDER-LAW rehydrate re-run, second audit 8/8 MATCH; disc links 404 BOTH
(EU+JP, the 2026-11-09 set, day ~55); HEAD 9920fd1a = origin/main (fire
56's tip); digest exit 0.

## 1. The refutation core — head+0x24 = addu t0, zero, zero in all eight

The word at seed_head+0x24 is **0x00004021 = `addu t0, zero, zero`**
(rd = 8, rs = rt = 0) in **every one of the eight twins** (g3_jp 0x800252CC,
g3_eu 0x800252A8, g3org_jp 0x80025F74, g3org_eu 0x80025F08, mainmenu_jp
0x80035400, mainmenu_eu 0x800353A0, sces_00269 0x80023AFC, slps_00270
0x80023AD4). The first ten head words are byte-identical across all eight:
the phase-A prologue (lui a3,0x8001 / sh 0(a3) → D_80010000; at-pairs →
D_80010002/04; v0 = −1; sh → D_80010006) followed by the counter init.
The init sits AFTER the five phase-A stores and BEFORE a2 = 0x80010008
(head+0x28/+0x2C) and the record-vocabulary setup — exactly where a
loop-counter initialization belongs.

**Pass 125 section 3's "THE t0 QUIRK (byte-fact)" is REFUTED.** Its
head-write census ("writes a3/at/v0/a2/t1/t6/t5/t4/t3/t2/a1/a0/v1 only")
omitted rd = 8; its "scripts/pass125_seed_program.py section 6 re-verifies"
carried the same blind spot. The note's own twin-prefix evidence already
contained the init: sces/slps/mainmenu match g3_jp for 264 bytes, and
head+0x24 = instruction 9 sits INSIDE that common prefix — the quirk
paragraph contradicted the note's own match table.

## 2. The record phase is entry-t0-INDEPENDENT — exactly 4 iterations

The loop tail is byte-identical in all eight (inside the common prefix):

    head+0xB0  25080001  addiu t0, t0, 1
    head+0xB4  2463002C  addiu v1, v1, 0x2C
    head+0xB8  29020004  slti  v0, t0, 4      (SIGNED compare)
    head+0xBC  1440FFE6  bne   v0, zero, loop-top (target head+0x58)
    head+0xC0  24C6002C  addiu a2, a2, 0x2C   (delay slot)

Worked example (sces): the loop spans head+0x58 (0x80023B30, the loop top
a2-store) .. head+0xC4 (0x80023B9C, phase C's first `ori v0,1`); the tail
words sit at 0x80023B88/8C/90/94/98. With t0 = 0 seeded in-function,
`slti` (signed) holds for t0 = 0..3 and fails at 4 — the four-record
phase (0x80010008..0x800100B7, pass 125's vocabulary) runs EXACTLY 4
iterations in every module. No truncation, no skip, no caller context.
Pass 125 §3's "any entry t0 ≥ 4 skips the record seed entirely; 0 < t0 < 4
truncates it" dissolves: those regimes are unreachable state.

## 3. The boot-chain t0-flow census (the tool that found it)

The census was built to answer open (b) statically — walk the boot path
backwards from the seed's entry and compute the ambient t0. Its result
made the pass-125 reading impossible, which located the misread:

- **sces entry region** (0x8002D908..0x8002D9B0, `_pc0` = 0x8002D908):
  the boot clears 0x80066098..0x8012C16C, materializes the KSEG trick —
  **`lui t0, 0x8000` at 0x8002D950, `or ra, v0, t0` at 0x8002D954**
  (the kernel-segment bit forced on the return address), saves ra to
  **0x800661C0** (0x8002D984) and restores it (0x8002D99C-9A0) around the
  first call; gp = 0x80065FC4 (0x8002D988-8C, pass 125's value); s8 = sp;
  then `jal 0x8002F448` (0x8002D994, delay `addi a0,4` — the graphics-init
  stage) and `jal func_8002180C` (0x8002D9A8).
- **sces chain** (func_8002180C's pre-seed calls, in order): 0x8002D900
  (**jr-ra stub, 2 instructions** — the boot's no-op first call) →
  0x8002F3C8(a0=2) → 0x8002E674(a0=1; the 5-instruction 0x8005CF20
  store-and-return twin) → 0x800219BC → 0x8002228C → **seed 0x80023AD8**.
  ALL t0-AMBIENT: the stub is 2 instructions; the two mid-row callees
  live in the carved row 0x8002E610..0x8002F4A8 whose WHOLE extent scans
  ZERO t0 writes; 0x800219BC [.., jr ra 0x80021A40) and 0x8002228C
  [.., jr ra 0x80022324) scan zero. The caller prefix 0x8002180C..0x8002184C
  (prologue..jal+delay slot) scans zero.
- **slps mirror** (entry 0x8002DB14, everything +0x20C..): `lui t0, 0x8000`
  at 0x8002DB5C, `or ra` 0x8002DB60, ra cell **0x80066524**, gp =
  0x8006632C (pass 125's value), `jal 0x8002F94C` (0x8002DBA0), `jal
  func_80021800` (0x8002DBB4). The caller's pre-seed chain: 0x8002DB0C
  (jr-ra stub) → 0x8002F8BC(a0=2) → 0x80021964 → **seed 0x80023AB0** —
  all t0-ambient ([jr 0x8002F9B4) and [jr 0x800219E8) scan zero). The
  caller also stores a0 → D_8001689C — a BELOW-IMAGE scratch cell,
  consistent with pass 124's below-image persistence model.
- **mainmenu**: the wrappers (prologues 0x80024054 / 0x80024048, `addiu
  sp,sp,-0x38` shapes) write NO t0 in prologue+jal+delay-slot; ZERO
  static channels reach the wrapper heads image-wide (jal/j = 0,
  branch = 0, word-literal = 0, lui-pair = 0 — nothing in any module
  materializes 0x80024054/0x80024048). The data-carved boot band enters
  them by statically unmaterialized dispatch only, so the wrapper's
  entry-t0 is dispatch-ambient — MOOT given section 1.
- **THE REDUCTIO**: the chain is t0-ambient all the way up to the entry
  region's `lui t0, 0x8000` — the LAST t0 write on the static boot path.
  Without the seed's own init, every boot entry would reach the record
  loop with t0 = 0x80000000; the SIGNED `slti v0, t0, 4` then holds until
  t0 climbs from −2147483648 to 4 — **2147483652 iterations**, each
  storing 22 halfwords at a2 = 0x80010008 + 44·i. A retail impossibility
  (RAM-clobbering at ~2^31 scale). The init is therefore REQUIRED —
  and it sits at head+0x24.

## 4. Verified vs inferred; remaining opens

VERIFIED (byte-level, all eight true payloads): the head+0x24 word and
the head[0..9] identity matrix; the +0xB0..+0xC0 loop-tail identity and
the 4-iteration semantics; the sces/slps entry-region decodes (KSEG pair,
ra cells 0x800661C0/0x80066524, gp values, call sites); the chain
members' zero-t0-write spans with their bounds; the mainmenu wrappers'
zero-t0 prefixes and the four-channel zero-ref census into their heads.

INFERRED (labeled): the KSEG-trick PURPOSE of the lui-t0/or-ra pair (the
kernel-segment reading of `or ra, v0, t0`); the "unmaterialized dispatch"
reading of the mainmenu wrapper's zero refs (the data-carved boot band's
threading is the pass-124 executed-blob pattern; the entry channel is
not statically visible).

REMAINING OPENS: none for the entry-t0 question — pass 125 open (b) and
pass 127 open (b) are CLOSED. Still open from pass 127's list: (a) the
eight [gp+X]/[gp+X+4] cells' identity (pass 125 open (d)); (d) WHO fills
the D_80010E06/E08 mailbox with nonzero slot/value; (e) the id-0x41
region-split values (1478 JP / 1499 EU into hw10) and the small-value
adjustment block 0x8002D5CC..760's semantics; (f) pass 124's jtbl_80020480
per-id handlers and the executed blob's write schedule.

## Errata

- pass 125 §3 "THE t0 QUIRK (byte-fact)" → REFUTED: the counter IS
  initialized at head+0x24 (`addu t0, zero, zero`) in all eight twins;
  the head-write census omitted rd = 8.
- pass 125 §3's entry-t0 regimes ("t0 ≥ 4 skips / 0 < t0 < 4 truncates")
  → unreachable state; the record phase is deterministic (4 iterations).
- pass 125 §8 INFERRED ("the callers' preceding callees leave t0 = 0 on
  the real boot path") → wrong model twice over: the chain leaves t0 =
  0x80000000 ambient (the entry's KSEG materialization), and the
  in-function init makes the entry value irrelevant.
- pass 125 §8 REMAINING OPEN (b) and pass 127 §7 REMAINING OPEN (b)
  (the PCSX-Redux runtime question) → CLOSED MOOT.
- pass 125 §1's sces/slps mainmenu-jal note "0x8002405C" — unchanged and
  re-confirmed here (jal target 0x800353DC = the mainmenu_jp seed).
