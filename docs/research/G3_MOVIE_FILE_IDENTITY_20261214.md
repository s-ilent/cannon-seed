# R1 pass 72 — the movie file identity: the probe func_8002A8AC is a
# 10-entry x 0x4C stream-record resolver (name[0x32] + loaded-flag
# halfword + a 24-byte payload cache) with the table at JP D_80076D84 /
# EU D_800775C4; the ten stream names byte-read from the retail image
# (\MISSION.STR;1, \GOURB\G3ORG.STR;1, \LOGO.STR;1,
# \DRAGOON\BRIEFN.STR;1, \DRAGOON\G32CMXA.STR;1, \DRAGOON\G33CMXA.STR;1,
# \DRAGOON\G34CMXA.STR;1, \GOURB\G3ORG2.STR;1, \MOV.STR;1 — region-
# invariant; the \GOURB prefix confirmed real by the disc's own ISO9660
# listing); the ONLY wired probe id is 4 (the fp == 0 arm), so the boot
# movie = \DRAGOON\BRIEFN.STR;1; and the two movie-loop polls decoded
# (func_8002FF48 = the 4-slot pad-scan skip trigger, func_8002AB5C =
# the 0x800000-budget stream-wait with the D_800AB320 abort cell)

Date: 2026-12-14 (window cron-202612140610, job 540513's thirty-fifth
fire, second item). Scope: g3_jp's func_8002A8AC/8002A8F0/8002AA54/
8002AA68/8002A9D0/8002AA90 probe chain, the record table words in
data_80071790.data.s (and the EU twin table in data_80071FD0.data.s at
D_800775C4), the boot chain arms in func_8002FC68/8002FCB8/8002FCCC,
the two polls func_8002FF48/8002AB5C, and the rodata strings at
D_800209A0/D_800209B8/D_80020B64 in data_80020000.data.s. Docs only;
zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 70's next-question (2) (the movie file identity: the probe's
target and the stream name) and fire 34's Next (2); plus fire 34's
Next (3) (func_8002FF48's and func_8002AB5C's bodies — the movie
player's controller side).

## 1. The probe (func_8002A8AC) — a stream-record resolver

func_8002A8AC(buf a0, id a1): `sltiu v0, a1, 0xA` — ids >= 10 take the
failure arm (printf(D_800209A0) + `jal func_8002B224(buf, 0, 0)` +
return 0); ids 0..9 index the record table. The offset arithmetic
`((id*4+id)<<2 - id) << 2` = id * 0x4C — the records are 0x4C bytes.
The caller is JP func_8002FCCC (the movie chain's probe wrapper): a0 =
sp+0x18 (the caller's 24-byte descriptor buffer), a1 = the arm
constant — 4 from the fp == 0 arm, 2 from the fp == 1 arm.

Record layout (all offsets instruction-verified):
- +0x00: the stream NAME, a NUL-terminated string inside 0x32 bytes;
- +0x32: the LOADED flag, a halfword (read via the D_80076DB6 + id*0x4C
  form — D_80076DB6 = table + 0x32);
- +0x34: the 24-byte PAYLOAD cache (six words, read via the
  D_80076DB8..D_80076DCC + id*0x4C ladder).

Flag == 1: the six payload words copy straight out to the caller's
buffer (two 2-word ladders through sp+0x10..0x27) and the probe returns
1 — the cache hit. Flag != 1: the load path func_8002AA54/AA68:
strcpy(sp+0x28, record base), then `CdSearchFile(sp+0x10, sp+0x28)` —
a 10-retry loop (s0 = 0xA, decremented per attempt, the function
returns 0 when all ten fail). Success (func_8002A9D0): the same
copy-out to the caller, the same 24 bytes cached into record+0x34, and
the flag halfword set to 1 — the record is the stream's one-time
descriptor cache.

## 2. The ten stream names (byte-verified, region-invariant)

The table at JP D_80076D84 (inside data_80071790.data.s) and the EU
twin table at D_800775C4 (+0x840, inside data_80071FD0.data.s) carry
IDENTICAL bytes — the names are region-invariant. Raw-image read:

  rec0: (all zero — an empty slot; id 0 is never wired)
  rec1: \MISSION.STR;1
  rec2: \GOURB\G3ORG.STR;1
  rec3: \LOGO.STR;1
  rec4: \DRAGOON\BRIEFN.STR;1
  rec5: \DRAGOON\G32CMXA.STR;1
  rec6: \DRAGOON\G33CMXA.STR;1
  rec7: \DRAGOON\G34CMXA.STR;1
  rec8: \GOURB\G3ORG2.STR;1
  rec9: \MOV.STR;1

The odd-looking segments are REAL: the disc's own ISO9660 listing
(disc_j_true/, the runbook's extract line) spells `GOURB_G3ORG.EXE;1`
for the payload executable — '\GOURB' is a genuine directory on the
retail disc, so '\GOURB\G3ORG(.2).STR;1' are genuine stream paths;
'\DRAGOON\BRIEFN.STR;1' / '\DRAGOON\G32-34CMXA.STR;1' likewise read as
the retail bytes spell them.

PARSE LESSON BANKED: spimdisasm's .data.s lines carry the raw byte
column (`/* 575D0 80076DD0 5C4D4953 */ .word 0x53494D5C`) — the THIRD
hex group is the image bytes, the .word value is the little-endian
re-read. Parsing the .word value and re-packing it little-endian
double-reverses the bytes (the first read pass produced the nonsense
'SIM\NOISRTS.'); parsing the raw byte column (or packing the
.value-as-int BIG-endian, the same thing) gives the true ASCII.

## 3. The wired selection: the boot movie is \DRAGOON\BRIEFN.STR;1

JP func_8002FC68's two arms pass the probe id: fp == 0 -> a1 = 4,
fp == 1 -> a1 = 2 (pass 71's erratum correction: fp == 0 is the ONLY
wired config, via the boot row's delay slot `addu a0, zero, zero`; the
same for EU func_8002F8F8). Therefore:

- THE BOOT MOVIE = record 4 = '\DRAGOON\BRIEFN.STR;1' — the DRAGOON
  briefing stream, in BOTH regions (the region difference is only in
  the strip overlay riding on it — pass 71's verdict);
- record 2 ('\GOURB\G3ORG.STR;1') is the never-wired fp == 1
  selection — dead config in both revisions;
- records 0/1/3/5/6/7/8/9 (\LOGO, \MISSION, the CMXA set, \GOURB\G3ORG2,
  \MOV) are reachable ONLY if some other caller passes their ids — the
  probe's complete caller census is the movie chain alone (one call
  site in each revision), so in the static image they are all unreached.

The 24-byte payload the copy-out hands back is the stream descriptor
func_8002FD0C feeds into the D_8016AEA8 context setup (pass 70's
sequence-context block); its field semantics remain the D_8016AEA8
field-map question (fire 34's Next (4), still open).

## 4. The error strings

- D_800209A0 = "SEARCH FILE VIOLATION" — the probe's id >= 10 text;
- D_800209B8 = "time out in decoding !\n" — the wait-poll's
  budget-exhausted text (§5);
- D_80020B64 = "file not found\n" — the movie chain's probe-failure
  text before StopCallback + the PadStop wrapper + exit() (the EU twin
  prints D_80020B44; JP D_800209A0's EU twin is D_800209B8 — the rodata
  drift +0x18, so the EU trees' cell NUMBERS do not map 1:1 by name).

## 5. The two polls (fire 34's Next (3))

func_8002FF48 (0x8002FF48..0x8002FFA4) = the PAD-SCAN SKIP TRIGGER:
s0 = 0, s1 = -1; per slot s0 in 0..3: `func_800270E8(sp+0x10, sp+0x12,
s0, 2)` — the pad-read twin (the EU render-loop region calls its twin
func_800270E4 with the identical shape); a status of -1 or
(status & 0xFE) == 0 advances to the next slot; any other status
returns 1 — the movie loop treats 1 as the exit trigger (pass 70's
"func_8002FF48() — returns 1 -> exit"); after four slots it returns 0.
So the movie skips when any of the four pads reports an active status
byte.

func_8002AB5C(ctx a0) (0x8002AB5C..0x8002ABF4 with satellites) = the
STREAM-WAIT POLL: budget = 0x800000 at sp+0x10; if ctx+0x24 (the
ready flag) != 0 already, the func_8002ABD4 arm tests the ABORT CELL
gp+0xB4 (= D_800AB320): == 1 -> budget = -1 (the immediate abort
value) and return; else zero ctx+0x24 and wait. The wait loop
(func_8002AB88/ABC4) only decrements the budget and re-tests the
callback-set ready flag — the poll WAITS, it does not pump (the
stream pump lives in the func_8002ADA0/8002AE50 advance chain per
pass 70). Budget exhausted: printf(D_800209B8 "time out in decoding
!\n"), the context's +0x10/+0x12 halfwords snapshot into +0x1C/+0x1E,
ctx+0x24 = 1 (the latch), return. The return value is the budget word
(sp+0x10): 0x800000-normal vs -1-abort — the caller's exit funnel
reads it.

## 6. Verified vs inferred

Verified (instruction-level): the probe's id gate, the id*0x4C
arithmetic, the record layout (flag at +0x32 via the D_80076DB6 form,
payload at +0x34..+0x4B), the strcpy/CdSearchFile/10-retry load path,
the cache-writeback and flag set; all ten names' raw bytes in BOTH
tables (byte-identical); the boot chain's a1 = 4/2 arm constants; the
three strings' .asciz texts; both polls' bodies and constants (the
0x800000 budget, the 4-slot scan, the & 0xFE test, the D_800AB320
abort form gp+0xB4); the EU probe twin func_8002A89C's table base
D_800775C4.

Inferred (flagged): the payload's field semantics (the 24 bytes' map
inside the D_8016AEA8 context — fire 34's Next (4)); the pad-read
twin's a3 = 2 mode value's meaning (register-level shape only); the
empty rec0's purpose (never wired, never named — possibly a
placeholder slot); whether the BRIEFN/CMXA/G3ORG stream names carry a
further runtime transform (CdSearchFile takes the bytes as-is — the
disc listing confirms the directory prefix exists, so no transform is
needed for the wired id 4).

## 7. Next specific questions

1. The D_8016AEA8 field map (fire 34's Next (4)) — now anchorable: the
   24-byte payload lands in the probe caller's sp+0x18 buffer and the
   sequence-context setup consumes it; the func_8002A830/func_8002A720
   setup pair's writes are the map.
2. The D_800AB320 abort cell's writers (the wait-poll's abort input —
   the callback/controller side; gp+0xB4's writer census).
3. The unreached stream ids (0/1/3/5/6/7/8/9): a campaign-level
   question — the \LOGO/\MISSION/\CMXA streams' consumers are the
   module-swap siblings (MAINMENU.EXE, GOURB_G3ORG.EXE), not the boot
   payload; the mainmenu trees' own probe twins would confirm.
4. The EU script's band axis (pass 71's Next (2)) now has its
   selector's unit: the BRIEFN stream's frame index — the band check
   (s7 + t0) >> 1 vs sp+0x38's word in the render loop is the frame
   counter the orchestrator's bands gate on.
