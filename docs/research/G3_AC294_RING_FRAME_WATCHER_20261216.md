# R1 pass 95 — AC294's producers close: the single writer is the
# ring-header refetch + double, and mode 7 watches a movie's cut frame

Fire-40's Next list asked for "AC294's producers beyond the doubling
write". This pass closes it: there are none — and the "doubling
write" itself is REFRESH-DERIVED, not a self-doubling counter. All
addresses g3_jp; docs only, zero tree change.

## 1. The complete census — seven sites, one writer, four readers

The TRUE-image census gives D_800AC294 exactly seven lui+lo refs:

- **The writer func_80022EC8 (0x5C, in the boot row
  func_80022AFC.s — embedded-code territory, the scan-lane's own
  neighborhood)**: three refs —
  1. `a0 = &D_800AC294` (0x80022EC8/CC) then **jal func_8002B20C**;
  2. `lw v0, AC294` (0x80022ED8/DC);
  3. `v0 <<= 1; sw AC294, v0` (0x80022EE4..0x80022EEC) — pass 90's
     "doubling" store.
- **The four readers = STAR mode 7's exit watcher
  func_80043EEC**: the (ABF9C, ABFC4)-selected threshold arms —
  0x80043F2C (slti vs 0x16F8 = 5880), 0x80043F3C (vs 0xC78 = 3192),
  0x80043F60 (vs 0x1E76 = 7798), 0x80043F70 (vs 0x141E = 5150) —
  byte-verified against pass 90's threshold table.

No other references of any channel (word/gp/jal included); the
writer's only entry is the branch from func_80022E24 (§3). The
producer census is complete.

## 2. The writer decoded — a REFETCH, then a double

func_8002B20C (0x18, in the func_8002A2DC row) is a pure getter:
`*a0 = *(D_800ABB74 + 8)`.

D_800ABB74 is the STR ring machinery's payload/ring-entry pointer —
the StGetNext out-cell (func_8002AE78's retry loop passes a1 =
&D_800ABB74; pass 75 §6 banks that the pump returns the payload
slot pointer and pass 75 §2 pins the ring entry as the 32-byte STR
header copy). So `*(D_800ABB74 + 8)` = **the current stream record's
frame number** (pass 75's header field map: +0x8 = the frame
number).

The writer's true semantics: **AC294 = frame-number << 1**, refetched
EVERY call — not AC294_prev << 1. Pass 90's "doubling accumulator"
reading is corrected: the cell holds twice the stream's current
frame number at the moment of the update.

## 3. The caller and the gate

The writer has NO jal callers — it is reached by a **branch**:
func_80022E24 (0xA4, the boot row) opens with
`lw v0, 0x0($gp)` = D_800AB26C (pass 6's Communication Buffer gate
cell — 4 lui + 23 gp refs, the boot row's setters at 0x80023234
inside func_800231F8 and the clear at 0x80023250 inside
func_80023248) and `bnez v0, func_80022EC8` — the writer is the
gate arm of func_80022E24's own body (a continuation sharing its
frame; the scanner labels it a separate function). func_80022E24 is
the master loop's FIRST head-pipeline call (pass 90's pipeline):

- gate != 0 → the func_80022EC8 arm (the AC294 refetch+double),
  then func_8002B028 (the second getter: `*a0 = D_800ABB9C`
  halfword, returns &D_801387C4 — the record-array base the tail
  reads);
- gate == 0 → the movie decode arm (func_8005E6C4 the MDEC VLC
  stage, the D_8016AEA8/D_8016AEB0 record walk, func_8005E740, the
  func_8002ADA0 probe with a2 = 2), converging on the -1 check →
  func_8002AD24 or continue.

A side confirmation: func_8002B20C has exactly TWO callers — the
writer (0x80022ED0) and 0x8002FE20 inside the movie render-loop
gate region (pass 75's func_8002FDB8 neighborhood) — the same
ring-header frame-number fetch feeding both the AC294 update and
the movie terminal gate.

The tick-level polarity (which arm runs while a movie actually
plays — i.e. who refreshes the ring entry on decode ticks) stays an
open labeled; the structural roles of both arms are pinned.

## 4. What mode 7's thresholds mean under the corrected reading

With AC294 = 2 × frame-number, the four (ABF9C, ABFC4)-selected
thresholds are **doubled-frame cut points**: 0x16F8 = 5880 → frame
2940; 0xC78 = 3192 → frame 1596; 0x1E76 = 7798 → frame 3899;
0x141E = 5150 → frame 2575. This matches pass 75's banked ×2 idiom
exactly (the movie terminal-gate constants 0x8BE/0xA4E are 2× the
1119/1319 terminal frames — "whether the x2 encodes the interleaved
audio blocks or is pure authoring idiom is disc-gated"). The mode-7
exit = "the playing stream reached its per-config cut frame": STAR
mode 7 is THE MOVIE EXIT WATCHER, ending the sequence on the
ending/demo FMV's cut frame rather than on a tick count.

## 5. Books

- Fire-40's Next item "AC294's producers beyond the doubling write"
  CLOSES: the single producer is the func_80022EC8 arm, entered
  once per active tick by the branch from func_80022E24's gate
  check; the write is a ring-header refetch + double, not a
  self-doubling loop.
- Pass 90's mode-7 description gains the corrected cell semantics
  (frame-number × 2) and the movie-exit reading; pass 75's ×2 idiom
  gets a second, independent confirmation site.
- The gate cell D_800AB26C's two setter sites are named for the
  polarity follow-up (func_800231F8 conditional set, func_80023248
  clear).
