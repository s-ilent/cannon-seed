# R1 pass 38 — the full card-driver entry map: nine mapper call sites
# resolve to nine wrappers (one dead probe loop, one dead MC-magic
# reader, seven live file/card operations), the whole service lives in
# one frame-row span with a SINGLE external entry (the pilot loader's
# save-write service), and the launcher's bind walk is the same
# container/bank/guard structure over its own banks

Date: 2026-12-09 (window cron-20261209-1410, job 540513's twenty-third
fire). Scope: g3_jp static decode + the mainmenu_eu bind walk, docs
only; zero source, YAML, asm or oracle change; zero renames; zero
curated banks.

## The question this pass closes

Pass 34/35's open (a) — **the full card-driver entry map: the
enclosing functions of the seven remaining func_8002D0B0 call sites
and their callers** — plus pass 35's open (b), **the launcher's bind
walk after func_80039EA4**.

**Verdict: the nine call sites sit in NINE wrappers inside one
contiguous span of the frame row (0x8002C960..0x8002CF30), each a
self-contained card operation guarded by the mapper and the executor:
the dead slot-probe bitmask loop (pass 34), the card-present probe
(6 callers), the MC-magic header reader (ZERO callers — machine-dead,
the card lane's next dead member), the card FORMAT, the load()
wrapper, the stdio WRITE, the stdio READ, the DELETE and the
directory probe. Their callers form a mid-layer in the same row
(0x8002B200..0x8002C798) that is itself called from OUTSIDE the row
exactly ONCE: the raw data word 0x0C00AD48 at 0x80022A4C in the
pilot-loader region — main-side code calling func_8002B520, the
save-write service (slot acquire func_8002BB7C -> present probe ->
func_80045950 -> the stdio write chain func_8002C60C). Everything
else in the mid-layer is intra-row (the attract card UI's own loops).
The launcher's bind walk closes as the SAME structure as g3_jp's
func_80026D6C: two banks (D_8013BDE0/D_8013BE08) with the
trigger==0 && tag==0x80 container condition setting gp+0x564 bits
0x1/0x2, a backward zero walk over four words below D_8013BE3C, the
container-present branch picking the active bank, and the two
no-container binds gating each bank on its own guard word
(D_8013BE40/D_8013BE44) before storing the bank base into the slot
cells D_8013BE30/D_8013BE34.**

## Part 1 — the nine wrappers (all in the frame row)

| wrapper | span | operation | guarded by |
| --- | --- | --- | --- |
| func_8002C960..C9BC | 0x8002C960..0x8002C9E8 | the slot-probe bitmask builder (s1 |= 1 << selector when the executor returns 0 or 3) | mapper + executor mode 1 | 
| func_8002C9EC | ..0x8002CA30 | the card-present probe: executor mode 0, return taxonomy 0 / −1 / −2 / −0xA | mapper, else −0xA |
| func_8002CA40 | ..0x8002CAD0 | the MC-magic header reader: bzero 0x80, func_8002DA00, _new_card, _card_read(chan, 0, buf), func_8002D930 wait, then buf[0] == 'M' (0x4D) && buf[1] == 'C' (0x43) | mapper, else −0xA |
| func_8002CAE0 | ..0x8002CB5C | the card FORMAT: builds the device string ("0"+slot nibbles at buf+2/+3) into the caller's buffer and calls format(path) | mapper + executor mode 0 |
| func_8002CB70 | ..0x8002CC20 | the load() wrapper: device string + func_8002D1F4 (the psyq load() with the file-header block at sp+0x4E) | mapper + executor mode 0 |
| func_8002CC30 | ..0x8002CD08 | the stdio WRITE: open(path, 2), lseek(0x200, 0), write(fd, a2, a3), close; success = fd == write's return | mapper + executor mode 0 |
| func_8002CD28 | ..0x8002CE00 | the stdio READ: open(path, 1), lseek(0x200, 0), read(fd, a2, a3), close | mapper + executor mode 0 |
| func_8002CE20 | ..0x8002CE8C | the DELETE: device string + delete(path) | mapper + executor mode 0 |
| func_8002CEA0 | ..0x8002CF30 | the directory probe (0x290-byte frame): device string + func_8002D030(path, dirent buffer) | mapper + executor mode 0 |

Every live wrapper repeats the same three-leg guard: the mapper
(−1 -> return −0xA "no slot"), the executor probe (mode 0), then the
slot digits (s0 >> 4 and s0 & 0xF, each + 0x30) written into the
caller's device-string buffer at +2/+3 — the "bu00".."bu15" slot
naming. The executor's return 0 = no card (the wrappers return the
slot number immediately, treating it as already-ready in the load/
write/read/delete/dir paths), 3 = a NEW card (format/erase flows).

## Part 2 — the caller census (the mid-layer)

- func_8002C9EC (the probe): SIX jal callers, all in the row —
  0x8002B568 (func_8002B520's body), 0x8002B640, 0x8002B70C
  (func_8002B6CC's body), 0x8002B95C (func_8002B914), 0x8002B9EC
  (func_8002B9A0), 0x8002BAA8 (func_8002BA68).
- func_8002CAE0 (format): ONE caller at 0x8002BF24 (func_8002BF0C's
  body).
- func_8002CB70 (load): ONE caller at 0x8002C3BC (func_8002C36C's
  body).
- func_8002CC30 (write): ONE caller at 0x8002C5E4 (func_8002C5E0's
  body).
- func_8002CD28 (read): ONE caller at 0x8002C6C0 (func_8002C6BC's
  body).
- func_8002CE20 (delete): ONE caller at 0x8002C738 (func_8002C6E8's
  body; func_8002C6E8 itself has two more jals INTO it from
  0x8002B724 and 0x8002BAC0 — the mid-layer's shared erase path).
- func_8002CEA0 (dir): ONE caller at 0x8002C780 (func_8002C758's
  body; func_8002C758 has two jals into it from 0x8002B2B4 and
  0x8002B7A4).
- func_8002CA40 (the MC reader): ZERO references of any form — the
  wrapper is machine-dead. The 'M'/'C' magic check never runs in the
  shipped image; whatever validated the header comment the psyq
  card-read path now returns directly.
- func_8002C960..C9BC (the probe loop): already machine-dead (pass
  34).

The raw-word sweep over every mid-layer entry jal encoding
(0x0C00AD48/AD90/ADB3/AE45/AE68/AE9A/AEB2/AFC3/B0DB/B178/B1AF/B1BA/
B1D6/B290) finds exactly ONE hit outside the frame row: 0x0C00AD48
(func_8002B520) at 0x80022A4C in the data_80022800 row — the
pilot-loader region's code-in-data sequence (flanked by the
func_8002B22C call at 0x80022A38 and a get_game_info call at
0x80022A40, with the printf string 0x800200AC loaded right after).
The card service's launcher-facing surface is ONE function:
func_8002B520, the save-write service.

## Part 3 — the save-write service (func_8002B520, the external entry)

Body: a0 = the caller's file descriptor block (s2), a1 -> stack
+0x18, sp+0x20 = the local buffer (s1, stored at +0x1C as the
out-pointer); jal func_8002BB7C(0, 0, s2, 0) — the slot-acquire
helper (reads its own stack-arg block at +0x48/+0x4C/+0x50); on
v0 >= 0: s0 = the acquired selector; jal func_8002C9EC(s0) — the
present probe; on −2 (a new card) -> bail; jal func_80045950 (the
file-name builder's family per the pilot loader's "\\DRAGOON\\
%s%d.DAT;1" flow); jal func_8002C60C(s0, s2, s1, the name) — the
stdiowrite-chain driver (s3/s2/s1/s4 = the four args, gp+0xF0/F4 =
the service state). The chain continues into func_8002C5E0's stdio
write wrapper (the 0x8002C5E4 site). The pilot loader's own
"card load err(%d) name = %s\n" report (pass 20) is the read-side
twin.

## Part 4 — the launcher's bind walk (mainmenu_eu, pass 35's open (b))

The compiled binding function's tail spans func_80039E9C..0x8003A0xx
in func_800396E4.s:

- func_80039E9C materialises v0 = &D_8013BE3C; func_80039EA4 runs
  the BACKWARD zero walk: `sw zero, 0(v0)`; a1−−; loop while
  a1 >= 0 with v0 −= 4 — four words cleared below BE3C (BE3C/BE38/
  BE34/BE30, the two slot cells included), with a1 = 3 set by the
  composer halves (func_80039E98's ori 3 / func_80039E60's delay
  slot).
- The pool cell gp+0x564 then branches the walk: nonzero (a
  container present — bits composed by func_80039E34/E60 from the
  two banks' trigger==0 && tag==0x80 bytes) -> func_80039F38 picks
  the ACTIVE bank base into v1 (BE08 if its byte0 is zero, else
  BDE0) and continues into the container path (func_80039F50+).
- Zero (no container): bank A binds only if BDE0's byte0 == 0 AND
  the guard word D_8013BE40 != 0 -> D_8013BE30 = &D_8013BDE0,
  t1 |= 0x1; bank B the same with D_8013BE08/D_8013BE44 ->
  D_8013BE34 = &D_8013BE08, t1 |= 0x2.

So the launcher's binding layer is g3_jp's func_80026D6C structure
one-for-one: the container condition, the two pool-mask bits (here
gp+0x564 = pass 35's measured cell), the guard words gating the
no-container binds, the slot cells receiving the bank bases, and
the backward zero walk — with the launcher's own bank bases
(D_8013BDE0/D_8013BE08) and guards (BE40/BE44). Pass 31/34's "the
container model is cross-row" now covers the launcher's walk too.

## Evidence table

| claim | status | machine fact |
| --- | --- | --- |
| the nine mapper sites = nine wrappers in one span | verified | the row map 0x8002C960..0x8002CF30 |
| the wrapper guard shape (mapper -> executor mode 0 -> slot digits) | verified | identical prologue/tail across the seven live wrappers |
| the MC reader is machine-dead | verified | func_8002CA40 zero refs of any form |
| the probe has six callers, all intra-row | verified | the six jal sites 0x8002B568..0x8002BAA8 |
| the format/load/write/read/delete/dir wrappers have one caller each | verified | the census sites 0x8002BF24..0x8002C780 |
| the external entry is func_8002B520 via the pilot-loader raw word | verified | 0x0C00AD48 at 0x80022A4C; the 13 other encodings have zero external hits |
| the save-write service chain | verified | func_8002BB7C -> probe -> func_80045950 -> func_8002C60C -> func_8002C5E0's write |
| the launcher's bind walk = the func_80026D6C structure | verified | the BE30/BE34/BE40/BE44 walk + gp+0x564 bits |
| the launcher's mid-layer intra-row depth | open | the chunk-level call graph inside 0x8002B200..0x8002C798 (bounded follow-up) |

## What this closes and what it opens

Closed: pass 34/35's open (a) — the full card-driver entry map (all
nine sites, all wrapper taxonomies, all callers, the single external
entry); pass 35's open (b) — the launcher's bind walk as the
func_80026D6C twin. The card lane's dead-member list grows by the
MC-magic reader (joining the slot-enumeration loop).

Opens: (a) the mid-layer's intra-row chunk graph (which chunk serves
which launcher screen — bounded, all inside one row); (b) the
gameinfo field semantics at runtime (the PCSX-Redux trace item);
(c) the attract timer D_800ABE7C's per-state value map; (d) the
D_800AC37C == 4 gate (pass 37's open (d)); (e) the standing runtime
questions.
