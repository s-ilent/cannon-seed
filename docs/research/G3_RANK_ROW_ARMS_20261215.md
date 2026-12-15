# R1 pass 82 — the mirror dispatch's type-2 and type-3 arms: the rank
# row byte-verified and the empty fourth variant

Closes pass 80's open question (2) (the worklog Next (1)): the bodies of
the dispatch's remaining two walkers — func_800465CC/func_80046954 (type 2)
and func_80046600/func_800469F0 (type 3). Pass 57's one-line summary
("type 2 the rank row, type 3 EMPTY") is byte-verified with one formula
correction. All addresses g3_jp unless stated; the EU twin is checked
instruction-identical (§4).

## 1. func_80046954(record, k, cls2, cls3, x) — the type-2 walker

(func_80046954, 0x9C bytes, in TU func_80044B4C.s; called from the type-2
arm func_800465CC exactly like the type-0/1 arms call their walkers.)

The 5-argument shape is the walkers' shared ABI, re-confirmed here:
s4 = a0 = the mirror record, s2 = (short)a1 = k, s1 = a2 = cls2,
s0 = a3 = cls3, and **s3 = lh 0x40($sp) = the 5th stack argument** = the
column x (the arm stored it at 0x10($sp); 0x10 + the 0x30 frame = 0x40).
Four calls:

1. `func_80046BC4(k, x)` → enqueue((short)(k*4 + 0x100), x, key 0x14) —
   the gauge cell, the same already-matched C-row helper the type-0/1
   walkers use.
2. `func_800469F8((short)cls3, x)` → enqueue(cls3, x, key 0x4B).
3. `func_800469F0(record, (short)k, (short)cls2, (short)cls3, x)` — the
   full 5-argument marshaling **into the no-op stub** (§3). The argument
   setup is real code; the callee does nothing. A once-live fourth
   variant's call slot, kept by the compiler.
4. `func_80046D80(k, x)` → the rank cell (§2).

Versus the type-1 stack (pass 80 §3) the rank row DROPS three emitters:
no func_80046AB8 (the 0x3B1 frame cell at key -0x17), no func_800467A8
(the pass-78 band — no timid switch, no partner name), no func_80046C00
(the cls2 cell at key 0x17). cls2 reaches only the stub call's argument
list; no packet carries it. Versus the type-0 arm it also lacks the
counter builder, the 0x3B0 cell and the 0x3F6 gate. The order differs
too: gauge first, then the cls3 cell — the only walker that does not
start with func_800469F8.

## 2. func_80046D80(k, x) — the rank cell builder, corrected

(func_80046D80, 0x58 bytes, in TU func_80046C30.s.)

- s0 = (short)k, s1 = x; `v0 = func_80025C1C(0x11, k)`.
- **v0 == 0 → the enqueue is SKIPPED** (beqz to the shared epilogue
  func_80046DD8 — func_80046D80's own exit falls through into that same
  tail). Pass 80 §5 recorded the class formula unconditionally; the
  zero-result short-circuit is the correction.
- Else `class = (short)(k*4 + (v0 + 0x710))`, enqueue(class, (short)x,
  key 0x37).

The getter identity closes by citation, not by new decode:
func_80025C1C = **get_player_info** (pass 24's note
G3_GAMEINFO_FIELDS_20261127.md §2-3: the 0x2C-stride player record at
0x80010008, ids 0x10..0x58, id 0x11 = the record head+0x2 halfword), and
pass 24 §4 already censused this exact call site (0x80046DA0,
"get_player_info(0x11, (short)a0)"). So the rank row's cell class is
derived from participant k's player-record head+0x2 field; the class
lands as 0x710 + field + k*4 only while that field is non-zero. Pass 80's
open question (3) is closed as already-answered by the pass-24 record.

## 3. func_80046600 + func_800469F0 — the empty fourth variant

- **func_800469F0 (0x8 bytes) = `jr $ra; nop`** — a literal no-op stub.
  Pass 57's "EMPTY" reading is now byte-verified. Caller census: exactly
  two jal sites in all of g3_jp (0x80046620 = the type-3 arm, 0x800469BC
  = the type-2 walker's vestigial call) — no pointer references, no raw
  words. (g3_jp's name space only: mainmenu_eu's same-named 0x5C-byte
  function is a different module's function at the same VMA — the
  name==VMA convention is per-target, no relation.)
- **func_80046600 (0x2C bytes)** = the identical 5-argument marshaling
  (a0 = record, a1 = (short)k, a2 = (short)cls2, a3 = (short)cls3,
  stack 0x10($sp) = the column — the sll into the beq delay slot supplies
  the sra source), `jal func_800469F0`, then it does **not** jump back:
  its last instruction is the inline `addiu $s2, $s2, 0x7A` and control
  falls through into the loop tail func_8004662C. The other three arms
  end with `j func_8004662C; addiu $s2, $s2, 0x7A` (the addiu in the
  delay slot); the type-3 arm enters the tail directly — the compiler's
  tail-merge, and the reason this arm is 0x2C bytes while its siblings
  are 0x30/0x34.
- Net effect: a type-3 mirror record renders NOTHING — the dispatch leg
  is consumed, the arm marshals five arguments and throws them away.

## 4. The EU twin — instruction-identical

g3_eu's dispatch lives in TU func_800447B4.s: func_80046184 (the type
dispatch, same lhu +0xA / andi 0x3 shape), func_800461B4 (the 2/3
splitter), func_800461D0 → func_800462D8 (type 0), func_80046200 →
func_80046380 (type 1), **func_80046234 → func_800465BC (type 2)**,
**func_80046268 → func_80046658 (type 3, the same 0x2C fall-through
tail-merge shape)**. The EU walker func_800465BC runs the same four-call
sequence over func_8004682C (the gauge C-row twin), func_80046660 (the
0x4B twin), func_80046658 and func_800469E8 (the rank builder twin); the
EU stub **func_80046658 = the same 8-byte `jr $ra; nop`**. Zero semantic
drift EU↔JP across the whole cluster.

## 5. The dispatch table consolidated — all four arms verified

| type | JP arm | JP walker | EU arm | EU walker | packets emitted |
|------|--------|-----------|--------|-----------|-----------------|
| 0 | func_80046568 | func_80046670 | func_800461D0 | func_800462D8 | counter-diff sprintf (dead buffer, §pass 83) + 0x3B0 + 0x3B1 + gauge + gated 0x3F6 + band pair + cls2 |
| 1 | func_80046598 | func_80046718 | func_80046200 | func_80046380 | cls3 + 0x3B1 + gauge + band pair + cls2 |
| 2 | func_800465CC | func_80046954 | func_80046234 | func_800465BC | gauge + cls3 + (stub) + rank 0x710-class |
| 3 | func_80046600 | func_800469F0 | func_80046268 | func_80046658 | none |

(type-0's full stack per pass 80 §3; the sprintf is this window's pass-83
subject.) Per-record classes stay pass 80's: cls2 = 0x3E2+k, cls3 =
0x3B2+k, the column x = -0xB9 + k*0x7A.

## 6. Verified vs inferred, and what opens

VERIFIED: both arms' bodies and the stub (with the two-caller census),
the fall-through tail-merge explaining the 0x2C size, the rank builder's
zero-skip, the rank class formula's gating, the EU twin's
instruction-identity, the walker ABI's 5th stack argument.

INFERRED (labeled): none new; the 0x710+ field's visual identity ("rank
marker") stays shape-from-usage, and the key→y mapping stays pass 22's
consumer-side reference.

OPEN: (1) func_8004803C — now pinned as the game's own sprintf core (see
the companion note G3_SPRINTF_CORE_20261215.md); its full 0x8004803C..
0x80048D90 body remains a queued decode. (2) the D_800AC5BC nibble's
producer (pass 78's open question (3), still open). (3) the player-record
head+0x2 field's runtime meaning (pass 24's open item (a) — runtime
territory).
