# R1 pass 130 — the D_80010E00-E08 argument MAILBOX decoded end to end
# (pass 127's remaining open (d)): the command ladder 0x800459D4
# (commands 0/1/2/3), the slot-select arm as E06's nonzero writer with the
# executed-blob caller pinned (slot = func_80025944(5)'s return), the
# value freshener as E08's ONLY nonzero-capable writer (a getter READ-BACK
# of the current hw1 station code — no user value transits the mailbox),
# the clearer's E06 = -1 sentinel, the revision-uniform cells across all
# eight modules, and the preset record 0x80013200 chained by the third
# trampoline block

Closes pass 127's remaining open (d). All addresses RUNTIME. Docs only,
zero tree change. Byte evidence: g3_jp unless stated; all facts re-read
from the TRUE payloads (`scripts/pass130_mailbox.py`, banked, exits 0,
all word checks True) + the carved row `asm/g3_jp/nonmatchings/
func_80044B4C.s`.

Sanity at open: baselines 8/8 MATCH; disc links 404 BOTH (EU+JP, the
2026-11-09 set, day ~55); HEAD 339539ae = pass 129's tip; digest exit 0.

## 1. The scan-filter erratum — pass 124's blind spot recurs

The banked `scan_hi_lo` census channel carries a `cand >= BASE`
(0x80020000) filter that hides EVERY reference into the 0x80010000 band —
the same blind spot pass 124 banked for the low-band profile banks. The
mailbox cells (0x80010E00..0x80010E08) sit below the image base, so the
banked channel reports ZERO hits while the unfiltered scan finds 34
lui+mem pairs in g3_jp alone. Lesson re-banked: any census touching the
0x80010000 band must run unfiltered.

## 2. The full g3_jp cell census (unfiltered) and the accessor fleet

Every lh/lhu/sh against the five cells (g3_jp; all in the carved row
`func_80044B4C.s`, the dispatcher file):

| cell | writes | reads |
|---|---|---|
| E00 | 1 (clearer, zero) | 0 |
| E02 | 5 (clearer zero; cmd-2 arm zero; tramp2 zero; 0x80045BBC zero-setter; 0x80045BFC the mode computer's store) | 2 (0x80045BB0 getter, 0x80045BA0 is E04) |
| E04 | 4 (clearer zero; the cmd-0 arm 0x80045A30 = s0; tramp1/tramp2 stamps 0x80045A50/AF4) | 5 (0x80045B9C getter ×8 callers; the freshener 0x80045C58; 0x80045D20, 0x80045EF4 consumers) |
| E06 | 2 (clearer **E06 = −1**; **the cmd-2 arm 0x80045AA4 = a1**) | 5 (both trampolines, the freshener, 0x80045C10 getter ×7 callers, 0x80045F08) |
| E08 | 2 (clearer zero; **the freshener 0x80045C60 = v0**) | 4 (both trampolines, 0x80045A48/AEC) |

The accessor fleet (g3_jp): E04 getter 0x80045B9C (**8 jal callers**:
0x80022C54/0x80023644/0x800237F8 walk band, 0x8003F234/0x8003F26C/0x8003F66C
menu band, 0x80042FC0, 0x80046228 dispatcher band); E02 getter 0x80045BAC
(1: 0x8002635C); E02-zero setter 0x80045BBC; **the E02 mode computer
0x80045BCC** (a0 = −1 → v1 = func_80025944(0), else v1 = a0 − 1; E02 =
1 if v1 == 0 else 2; one caller 0x80045C70); E06 getter 0x80045C10
(7 callers). **E06's only nonzero writer = the command-2 arm; E08's only
nonzero-capable writer = the value freshener.**

## 3. The clearer's TRUE program — E06 = −1, the no-slot sentinel

g3_jp func_80045968 (0x80045968..0x8004599C+): E00 = 0, E02 = 0, E04 = 0,
**v0 = −1; E06 = v0 (0xFFFF — the SENTINEL)**, E08 = 0. The boot twin
(slps 0x800252A0) is the same shape (word-verified incl. 0x800252C0
`addiu v0,zero,-1` + 0x800252C8 `sh v0 → 0xE06`). Pass 125 §7's
"zeros 0x80010E00/02/04/06/08" and pass 127 §6's gloss are corrected:
the clearer stamps the no-slot sentinel −1, it does not zero E06.

## 4. The command ladder (0x800459D4, row func_80044B4C.s)

`ladder(a0, a1)`: s0 = raw a0; a0 = sext16(a0); compare chain: **cmd 0**
→ the E04 arm (0x80045A2C: `sh s0 → E04`); **cmd 1** → tramp1
(0x80045A3C: a1 = lh E06, a2 = lh E08, `sh s0 → E04`, jal setter
(0x80025AD8) with id 0x11 in the DELAY SLOT, then a zero loop over
0x80144814+v1/0x80144816+v1 for v1 = 0..0x10 step 4 — an 8-word array
clear); **cmd 2** → the SLOT-SELECT arm (0x80045A98: `sh s0 → E04`,
**`sh a1 → E06`**, E02 = 0, then the 0x80047FCC memset helper twice:
**(0x80010E0A, 0xFF, 0x52FC)** filling 0x80010E0A..0x80016106 and
**(0x80016106, 0, 0x298)** zeroing 0x80016106..0x800163A0 — a 0x3496-byte
below-image scratch-band reset); **cmd 3** → tramp2 (0x80045AE0: a1 =
lh E06, a2 = lh E08, E04 = s0, E02 = 0, jal setter id 0x11, then **jal
func_8004595C** = `lui v0,0x8001; jr ra; ori v0,v0,0x3200` → **returns
0x80013200**, the PRESET RECORD base; the continuation then: [0x80013202]
(hw1) = 0, [0x80013204] (hw2) = s0 (the raw command), and a SECOND
setter call `set_player_info(0x11, [0x80013206], [0x80013208])` — the
preset record's hw3/hw4 as (slot, value)). Default arm 0x80045B6C;
epilogue 0x80045B8C. The preset record has ZERO word-literal/jal refs
image-wide — it is reachable only through func_8004595C's materialization.

**The value freshener (0x80045C20, its own row):** gate `lh [0x800AC1DC]
!= 0`; then a1 = lh E06 (the slot); **v0 = get_player_info(0x11, a1)** —
the getter twin reads the CURRENT hw1 station code back out of the
selected slot's record; v1 = lh E04; **`sh v0 → E08`**; then branches on
E04 == 2. Sole caller: jal at 0x80022B74 in the carved function
0x80022B6C (row func_80022AFC.s) — the walk-side freshener, which then
tests [0x800ABFC4] == 1.

## 5. WHO fills the mailbox — the seven ladder callers

Command and slot extracted from the jal delay slots (word-verified):

| caller | command | a1 | band |
|---|---|---|---|
| 0x800228A0 | 0 | (cmd-0 arm ignores a1) | executed blob (0x800227A4.. band); the sltiu a1<4 gate FELL THROUGH — slot >= 4 invalid |
| **0x800228B0** | **2 (slot-select)** | **func_80025944(5)'s return, validated `sltiu < 4`** | executed blob — the walk-band slot-select handler |
| 0x80022A8C | 0 (s0==1 path; a0=1 rides 0x80022A84's delay) | −1 (sentinel) | executed blob |
| 0x80022AB8 | 1 (commit) | −1 (sentinel) | executed blob |
| 0x80023654 | sext16(E04-getter return) | sext16(s0 arg) | row func_80022AFC.s |
| 0x8004627C | 0 | — | dispatcher band re-entry (0x80046220) |
| 0x800462C8 | 0 | — | dispatcher band re-entry |

**The answer to open (d):** E06's nonzero slot arrives ONLY through the
command-2 arm from the executed blob's slot-select handler (0x800228B0),
whose slot value is the func_80025944(5) dispatch return (the id-5
handler's answer) validated < 4. E08's value is NEVER a user input: it is
the getter READ-BACK of the current station code, freshened by the
walk-side block before the trampolines re-commit it via
set_player_info(0x11, slot, value). The user's actual station choice
flows through the direct setter sites (pass 127's census: g3_jp
0x80026610 with the gp-loaded value; 0x80045B20's preset-record-driven
call — v0 = the preset record, a1 = [0x80013206] hw3, a2 = [0x80013208]
hw4, hw1 = 0, hw2 = s0).

## 6. The revision-uniform mailbox — all eight modules, same cells

Every module has exactly THREE trampoline setter sites (jal setter +
`ori a0,zero,0x11` in the delay slot) and reads/writes the SAME
0x80010E0x below-image cells:

| module | sites | cells |
|---|---|---|
| g3_jp | 0x80045A54 / 0x80045B00 / 0x80045B20 | 0x80010E02/04/06/08 |
| g3_eu | 0x800456BC / 0x80045768 / 0x80045788 | same |
| g3org_jp | 0x80042EF0 / 0x80042F9C / 0x80042FBC | same |
| g3org_eu | 0x80042B10 / 0x80042BBC / 0x80042BDC | same |
| mainmenu_jp | 0x8005A094 / 0x8005A140 / 0x8005A160 | same |
| mainmenu_eu | 0x80059CC4 / 0x80059D70 / 0x80059D90 | same |
| sces_00269 | 0x800253B4 / 0x80025460 / 0x80025480 | same |
| slps_00270 | 0x8002538C / 0x80025438 / 0x80025458 | same |

Pass 127 §6's "same shape, own index-cell addresses" is corrected: the
addresses are identical everywhere (the below-image band is
revision-invariant, pass 124's model).

## 7. Verified vs inferred; remaining opens

VERIFIED (word-level, script checks all True): the unfiltered census
counts; the clearer's sentinel program (g3_jp + slps twin); the ladder's
compare chain, arm bodies and delay-slot ids; the freshener's gate,
getter round trip and E08 store; the seven callers' (command, a1)
extractions; the memset helper's two calls with the 0x52FC/0x298 band
math (0x80010E0A + 0x52FC = 0x80016106, + 0x298 = 0x8001639E); the
all-eight uniformity table; the preset-record materialization.

INFERRED (labeled): the "no-slot sentinel" reading of E06 = −1; the
"value freshener" gloss (the read-back commit model); the memset
identity of 0x80047FCC (dst, value, size — its own body untouched this
pass); the preset-record semantics of the hw3/hw4 commit pair.

REMAINING OPENS: who fills the preset record 0x80013200's hw3/hw4 (the
(slot, value) pair's writers); the E02 mode computer's func_80025944(0)
return semantics; the 0x80144814 8-word array's identity; the 0x800AC1DC
gate cell's writer; pass 127 open (e) (the id-0x41 region-split values
1478 JP / 1499 EU into hw10 and the 0x8002D5CC..760 small-value block).

## Errata

- pass 127 §6 "same shape, own index-cell addresses" → the cells are the
  SAME 0x80010E0x addresses in all eight modules.
- pass 125 §7 / pass 127 §6's clearer gloss ("zeros 0x80010E00/02/04/06/
  08") → the clearer stamps E06 = −1 (the sentinel), E00/E02/E04/E08 = 0.
- pass 127 §6's trampoline shape → completed: the command ladder, the
  cmd-2 slot-select arm, the freshener chain, and the third
  preset-record-driven site are all part of the same dispatcher file.
- the banked `scan_hi_lo` channel → blind below 0x80020000 (section 1);
  unfiltered scans are mandatory for the 0x80010000 band.
