# R1 pass 139 — THE THIRD CHANNEL'S SIDE WORKERS: the senders carry the
# FOBJ and FONT packet channels — two capped transient request buffers
# enqueued by the arms' side workers, drained by INIT-cascade consumers,
# reset per tick by the master-loop band

Follows pass 138.  Closes pass 138's Next (1) — "the mode-specific side
workers (0-4 jals per sender — what each arm's workers set up; the
ENTRY arm's four are the biggest cluster)".  Banked tool:
scripts/pass139_side_workers.py (read-only, exit 0, 288 facts; the
per-module channel derivation from each module's OWN overflow strings,
the full packet-send call census grouped worker -> caller, the
getter-pair consumer detection, the reset twin + bases).  The g3_jp
deep-dive facts were hand-verified against the byte stream this window
before the script generalized them.

## 1. HEADLINE: the side workers are a TWO-PACKET REQUEST PROTOCOL

Every side worker that "sets something up" does it by appending a
packet to one of two transient per-tick buffers.  The strings that
name the channels (each module's own data):

- **FOBJ channel** — overflow printf
  `"Over flow FOBJ packet!\n"` (g3_jp D_800214B8).  The sender
  `func_80044614(id, x, z)` (g3_jp) appends a **6-byte record
  {id, x, z}** — a halfword object id plus two halfword screen
  coordinates — through the bump cursor `D_800ABC14` into the buffer
  at `D_8014419C`, with the count at `gp+0x798` capped at 100.
- **FONT channel** — overflow printf
  `"Over flow FONT packet!\n"` (g3_jp D_800214D0).  The sender
  `func_800446AC(word, x, z)` appends an **8-byte record
  {word, x, z}** — a word plus two halfwords — through the cursor
  `D_800ABC1C` into the buffer at `D_801443F4`, count `gp+0x79A`
  capped at 10.  The FONT packet's word is a TEXT-SLOT request: the
  worker `func_800468CC` walks the 7 x 0x28-byte slot table at
  `D_80144824`, clears the matched slot byte, and sends
  `(D_80144824, x, 0x28)` — buffer base + screen x + the 0x28 slot
  length (§5).

Both senders share the same shape: prologue, overflow guard (count >=
cap -> printf + skip), append {fields} at the cursor, advance the
cursor, store the incremented count.  The FOBJ overflow path lives in
the continuation `func_8004462C`; the FONT sender is self-contained.

## 2. The per-module channel table (script-derived, 5/5)

| item | g3_jp | g3_eu | g3org_jp | g3org_eu | mainmenu_eu |
|---|---|---|---|---|---|
| FOBJ sender | func_80044614 | func_8004427C | func_80041AB0 | func_800416D0 | func_80058884 |
| FOBJ cursor / base | D_800ABC14 / D_8014419C | D_800AC458 / D_80144A84 | D_800B8B48 / D_80151E50 | D_800B9350 / D_801526FC | D_800CA554 / D_80147940 |
| FOBJ count / cap | gp+0x798 / 100 | gp+0x798 / 100 | gp+0x934 / 100 | gp+0x934 / 100 | gp+0xF0C / 100 |
| FOBJ send sites / workers | 64 / 42 | 58 / 39 | 64 / 42 | 64 / 42 | 64 / 42 |
| FONT sender | func_800446AC | func_80044314 | func_80041B48 | func_80041768 | func_8005891C |
| FONT cursor / base | D_800ABC1C / D_801443F4 | D_800AC460 / D_80144CDC | D_800B8B50 / D_801520A8 | D_800B9358 / D_80152954 | D_800CA55C / D_80147B98 |
| FONT count / cap | gp+0x79A / 10 | gp+0x79A / 10 | gp+0x936 / 10 | gp+0x936 / 10 | gp+0xF0E / 10 |
| FONT send sites / workers | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 |
| FOBJ consumer | func_8002E894 | func_8002E664 | func_8002F53C | func_8002F2C4 | func_80040398 |
| FONT consumer | func_8002F660 | func_8002F430 | func_80030308 | func_80030090 | func_80041164 |
| reset twin | func_800444DC | func_80044144 | func_80041978 | func_80041598 | func_8005874C |

Uniformity: identical record sizes, identical caps (100 / 10), ONE
FONT worker per module, and FOBJ worker counts of 42/39/42/42/42 —
the g3_eu revision drops six FOBJ placements (58 vs 64 sites).  The
count cells sit at gp+0x798/0x79A in the g3 band, gp+0x934/0x936 in
g3org, gp+0xF0C/0xF0E in mainmenu_eu — same two-cell pair, module-
specific gp layout.  The cursor pairs are always 8 bytes apart.
mainmenu_jp carries NEITHER channel (no overflow strings, no senders)
— consistent with pass 138's dead-code verdict for its third channel.

## 3. The consumers: the INIT cascade drains both channels

Each consumer is found by the getter-pair call edge (count getter then
buffer-base getter, back-to-back jals).  The getters per module follow
the senders (g3_jp: func_80044690/func_8004469C FOBJ,
func_8004471C/func_80044728 FONT).

- **FOBJ consumer** (g3_jp func_8002E894, hand-verified): loads the
  count + base, walks `count` x 6-byte packets; per packet resolves
  the id via `func_8002F3D4(id, &scratch)` — unresolved (-1) packets
  are DROPPED — then copies the resolved 0x44-byte template into a
  **0x28-stride record area at D_80142A24** (+0x26 x, +0x1E template
  word, +0x00 z), stamps the mirror key byte `D_800AC044` into the
  record's handling, and applies a **±0x12 Z correction**
  (value >= 0 ? -0x12 : +0x12) for keys 2 (WINDOW_MGR) and 7
  (GAMEOVER) only — a half-cell screen shift those two slave screens
  apply to their objects.
- **FONT consumer** (g3_jp func_8002F660, hand-verified): walks
  `count` x 8-byte packets and forwards each to
  `func_800251EC(word, x, z, initArg, 0xC)` — the slave-screen
  string/text request with the scene INIT's own a0 riding along.

NINE of the ten consumers are called by the scene-INIT twin from pass
138's cascade map — the enqueue (the dispatcher, the INIT's FIRST jal)
and the drain (the consumers, later in the same INIT program) happen
within ONE scene-INIT call.  The packets are single-tick transient.
**THE EXCEPTION**: mainmenu_eu's FONT consumer func_80041164 has ZERO
reference forms in the module (no jal, no branch, no j, no raw-VA
.word) — its caller is behind the handoff (or an indirect jtbl call);
the channel itself is live (same sender + reset + getters as the
others).  Recorded as open, not chased into the menu lane.

## 4. The reset: the master-loop band clears both channels per tick

The reset twin (g3_jp func_800444DC) zeroes both counts and re-stores
both cursors to the bases — reached by BRANCH from func_800444B0,
which the master-loop twin func_80042C90 jals at 0x80042CA8, four jals
before the key-byte publisher (pass 138's publisher's caller).  The
gate: `D_800AB26C != 0` takes the packet-channel reset branch;
`D_800AB26C == 0` instead resets the COMMUNICATION BUFFER (pass 6's
D_80166360 pool, count D_800AC014, cursor D_800AC2CC) — the two
per-tick request surfaces sit on mutually exclusive branches of the
same function.  D_800AB26C is read-only-observed in g3_jp (three lw
sites: func_8003F79C, func_80042AC0, func_800444B0; zero symbolic
writers — the handoff-gap class), so which mode drives which branch
is inferred, not proven.

## 5. The g3_jp worker map (hand-verified deep dive)

The ENTRY arm (key 3, sender func_8004649C) runs FOUR side workers:

- `func_800464E8(0x3E2, 0x3B2)` — the 4-row grid walker: s0 walks the
  record array at D_80170394 (stride 0x10, 4 rows); per row,
  `lhu 0xA(s0) & 3` dispatches 0 -> func_80046568 (jal
  func_80046670), 1 -> func_80046598 (func_80046718),
  2 -> func_800465CC (func_80046954), 3 -> func_80046600; the row
  args are (record, i, id_a = 0x3E2 + i, id_b = 0x3B2 + i, y) with
  the Y ladder s2 = -0xB9 + 0x7A * i (-185, -63, 53, 175).  The
  variant builders reach the leaf senders func_80046A8C (id 944, z
  -23), func_80046AB8 (945, -23), func_80046B0C (1014, 50) and
  func_80046D80 — the grid's four object classes.
- `func_80046C30` — FOBJ (0x3DC, -0x73, -0x53) and (0x3DF, -0x46,
  -0x49); `func_80046C68` — FOBJ (0x3E8, +0x73, -0x53) and (0x3E0,
  +0x46, -0x49): MIRRORED X pairs (the left/right object variants),
  same Z per pair.
- `func_80046B44` — the conditional placer: skips unless
  D_800ABE2C != 0 AND D_800AC2F4 != 0; then
  id = ((lhu D_800AC5BC >> 4) & 0xF) + 0x3BF at (-0xA, -0x36),
  id = ((lhu D_800AC5BC & 0xF)) + 0x3BF at (0x16, -0x36), plus the
  fixed (0x3E1, 0, -0x2C) — the config nibble pair selects two
  0x3BF-band object ids.

The other arms (g3_jp, sender -> direct packet-sending workers):
TAKEOFF/key4 func_80046E48 -> func_80046EA8 (988/-50/0, 989/-10/0,
991/-10/20) + func_80046EF0 (1000/+10/0, 1001/+50/0, 992/+10/20) —
the mirrored left/right Takeoff trio with a z=20 outlier pair;
TITLE/key6 (dead arm) func_80046F38 -> func_80046F84 (957, 0, 50);
GAMEOVER/key7 func_80046FD0 -> func_80047038 (976, -100, -40) plus
the deeper func_80047744 cluster (jal'd at 0x80047020: sub-workers
324/-116/-98, 1006/+60, 1007/+115, 979/0/-80, and the 487/488/508/
439 rel-add leaves); ENDING/key9 func_800475B0 -> func_800475FC
(441/0/-40) + func_80047624 (445/0/+40); DEAD/key10 func_80047694 ->
func_800476F4 (976, -100, -40) + func_8004771C (392, +100, -40);
DEPATURE/key11 func_80046CD4 -> func_80046D30 (1002, -90, -60) +
func_80046D58 (1004, +50, -60).  Keys 1 (CLR_MSG_BOARD), 2
(WINDOW_MGR) and 8 (RANKING) have ZERO direct FOBJ workers — key 8
matches pass 138's "no side workers" note; key 2's objects arrive
through the WINDOW_MGR-specific path (the consumer still carries its
±0x12 correction).  The id space spans two bands mixed per arm: the
0x3B2..0x3EE game-object band (ENTRY's 0x3DC-0x3E8 grid, DEPATURE's
1002/1004, TAKEOFF's 988-1001, GAMEOVER/DEAD's 976/979/1006/1007)
and a lower 0x140..0x200 band (GAMEOVER's 324/331/392/439-508
cluster, ENDING's 441/445).  One FOBJ worker func_800468FC (called by
the text-slot worker func_80046830) pairs with the FONT channel (§1)
— text and its object go out together.

## 6. Verified vs inferred

VERIFIED (insn/data level, module-scoped): both overflow strings and
their senders per module; every cursor/base/count/cap cell in §2 from
the sender + reset bodies; the 64/58/64/64/64 + 1/1/1/1/1 send-site
census; the g3_jp worker map §5 (every constant re-read from the byte
stream); both consumers' packet walks and record layouts; the
getter-pair consumer edges for nine consumers; the reset gate's
branch structure and its caller in the master-loop band; the
mainmenu_jp absence of both channels.

INFERRED (labeled): "the packets are single-tick transient" (rests on
the enqueue-within-INIT + drain-within-INIT + per-tick reset
chain — no cross-tick survivor path was found, but the consumer's
record area D_80142A24 could persist beyond the tick); the ±0x12 Z
correction reading (branch structure verified, the pixel meaning
inferred); D_800AB26C's mode semantics (zero symbolic writers); the
mainmenu_eu FONT consumer's caller behind the handoff (zero ref
forms; an indirect jtbl call is not excluded).

## 7. Next

(1) the full INIT-order map per module (pass 138 §6's callee-by-
callee program — what each of the 15-17 INIT jals does; the packet
consumers are now five of them, the rest open); (2) the demo-request
walkers' phase gates (pass 137 Next (4)); (3) who assigns
SLAVE_MISSION/SLAVE_TITLE, if anything (pass 138's reopen); (4) the
D_80142A24 record area's per-tick readers (the consumer's output —
who renders the slave-screen object records; likely the second
mirror readers func_8002E908-class); (5) the g3_eu six dropped FOBJ
placements (which arm lost them — the 58 vs 64 delta); (6) links
return -> fresh-set FIRST, then Phase A/B (ladder CLOSED, C
owner-gated); (7) the standing fresh-set request (day ~70).
