# R1 pass 138 — THE TWIN REQUEST QUEUES: the third channel's
# vocabulary is 11 keys -> 11 DISTINCT names in every
# dispatcher-carrying module; the pass-137 five-row string ERRATUM
# (cross-module dlabel contamination); mainmenu_jp's senders are dead
# code; the mirror publisher chain and the INIT programs per module

Follows pass 137 (the third channel).  Closes pass 137's Next (1) —
"the third channel's twin request queues in the other game modules"
— and carries the first cut of Next (3) (the INIT twins' ordered
jal programs).  Banked tool: scripts/pass138_twin_queues.py
(read-only, exit 0, 445 facts; sections A the per-module builder /
sender / dispatcher census, C the cross-module vocabulary verdict,
D the mirror publisher chain, E the INIT twins' jal programs,
F the sender reachability census).

## 1. THE PASS-137 STRING ERRATUM (read this before quoting the
## pass-137 table)

Pass 137's request table (its §2) carries five wrong strings: keys
2, 4, 7, 8 and 11.  The correct sends (verified here against each
module's OWN data files) are:

| key | pass 137 said | correct (g3_jp) | evidence |
|---|---|---|---|
| 2 | "SLAVE_TAKEOFF" | **SLAVE_WINDOW_MGR** | g3_jp data_80020000.data.s:2067 `dlabel D_800215D0` = "SLAVE_WINDOW_MGR" |
| 4 | "SLAVE_MISSION" | **SLAVE_TAKEOFF** | g3_jp :2085 `D_800215F0` = "SLAVE_TAKEOFF" |
| 7 | "SLAVE_ENDING" | **SLAVE_GAMEOVER** | g3_jp :2121 `D_8002162C` = "SLAVE_GAMEOVER" |
| 8 | "SLAVE_DEAD" | **SLAVE_RANKING** | g3_jp :2130 `D_8002163C` = "SLAVE_RANKING" |
| 11 | "SLAVE_TITLE" | **SLAVE_DEPATURE** | g3_jp :2094 `D_80021600` = "SLAVE_DEPATURE" |

MECHANISM (proven, not conjecture): the pass-137 script resolved
string constants through a TREE-WIDE dlabel map built with
`setdefault` over `asm.rglob("*.data.s")` — and the five dlabel
NAMES above exist in every module's data with DIFFERENT contents,
because each module's SLAVE_* name pool sits at its own base offset
(the eleven names appear in the same order at slightly different
addresses; g3_jp's pool runs D_800215BC..D_8002165C, g3_eu's runs
D_8002159C..D_8002163C, so the addresses collide but the contents
differ).  `asm/g3_eu/...` sorts before `asm/g3_jp/...`, so g3_eu's
content won every shared name: pass 137's five wrong rows are
EXACTLY g3_eu's strings at those dlabel names (g3_eu D_800215D0 =
"SLAVE_TAKEOFF", D_800215F0 = "SLAVE_MISSION", D_80021600 =
"SLAVE_TITLE", D_8002162C = "SLAVE_ENDING", D_8002163C =
"SLAVE_DEAD" — byte-verified).  The menu pools drift even more:
D_80022B98 = "SLAVE_RANKING" in mainmenu_eu but "SLAVE_TAKEOFF" in
mainmenu_jp.  Pass 138's script loads module-scoped string maps;
every census script that resolves dlabel strings must do the same
(tool lesson banked).

## 2. The corrected vocabulary: one name per key

The corrected g3_jp request table (all other dispatcher-carrying
modules byte-identical, §4):

| key | arm | sender | string | notes |
|---|---|---|---|---|
| 0 | — | — | (plain return, no send) | common tail |
| 1 | 0x80046340 | func_80046424 | SLAVE_CLR_MSG_BOARD | |
| 2 | 0x80046350 | func_8004646C | SLAVE_WINDOW_MGR | the ONLY conditional send: AC5AC == 4 (lh @0x80046354, ori 4, bne) |
| 3 | 0x80046374 | func_8004649C | SLAVE_ENTRY | sender runs 4 side workers |
| 4 | 0x80046384 | func_80046CA0 | SLAVE_TAKEOFF | 1 side worker |
| 5 | 0x80046394 | func_80046E48 | SLAVE_MISSION | dead arm: mode 5 never stored |
| 6 | 0x800463A4 | func_80046F38 | SLAVE_TITLE | dead arm: mode 6 never stored; sender also calls the WINDOW_MGR sender |
| 7 | 0x800463B4 | func_80046FD0 | SLAVE_GAMEOVER | 2 side workers |
| 8 | 0x800463C4 | func_8004709C | SLAVE_RANKING | no side workers |
| 9 | 0x800463D4 | func_800475B0 | SLAVE_ENDING | 2 side workers |
| 10 | 0x800463E4 | func_80047694 | SLAVE_DEAD | 2 side workers |
| 11 | 0x800463F4 | func_80046CD4 | SLAVE_DEPATURE | 2 side workers |

ELEVEN send sites, ELEVEN distinct names — key k sends the slave
screen whose name is the k-th entry of the ABFEC display-mode
vocabulary, a clean 1:1 (pass 137's "9 distinct names with
MISSION/TITLE/ENDING/DEAD duplicated" was the contamination
speaking).  Every sender = `jal builder(name)` + 0-4 mode-specific
side-worker calls (censused per sender in the script output; the
workers are next-pass material).  The builder protocol is
`strcat(queue, name); strcat(queue, " ")` with the separator a
one-byte " " constant — g3_jp D_800AB280, g3_eu D_800ABAF8,
g3org_jp D_800B7FC8, g3org_eu D_800B8804, mainmenu_jp D_800C9040,
mainmenu_eu D_800C9878, all `.asciz " "`.

## 3. THE MODES-5/6 STORY CORRECTED (pass 137 §3 reframed again)

Pass 137 §3 resolved pass 62's modes-5/6 mystery by claiming keys
4/11 carried the live MISSION/TITLE sends.  That rested on the
contaminated rows.  Corrected: key 4 sends SLAVE_TAKEOFF and key 11
sends SLAVE_DEPATURE; the MISSION/TITLE arms are keys 5/6 — the
same keys whose modes ABFEC never stores.  So SLAVE_MISSION and
SLAVE_TITLE are unreachable through the third channel TOO: pass 62's
statically-unreachable verdict now extends to BOTH planes, and the
vestigial reading of arms 5/6 stands without the two-plane
re-framing.  Where (and whether) the MISSION/TITLE slave screens
are ever assigned is OPEN again — honestly open this time; no
carved site requests them.

## 4. The per-module twin map (five dispatcher-carrying modules)

| item | g3_jp | g3_eu | g3org_jp | g3org_eu | mainmenu_eu |
|---|---|---|---|---|---|
| dispatcher | func_80046304 | func_80045F6C | func_800437A0 | func_800433C0 | func_8005A574 |
| size | 0x100 | 0x100 | 0x100 | 0x100 | 0x100 |
| bound tail | func_80046404 | func_8004606C | func_800438A0 | func_800434C0 | func_8005A674 |
| jtbl | jtbl_8002158C | jtbl_8002156C | jtbl_80021EC4 | jtbl_80021EC0 | jtbl_80022AE8 |
| key byte (mirror) | D_800AC044 | D_800AC894 | D_800B8F78 | D_800B978C | D_800CA988 |
| gate cell (== 4) | D_800AC5AC | D_800ACDFC | D_800B94E0 | D_800B9CF4 | D_800CAF00 |
| INIT twin (single caller) | func_80022FE4 @0x80022FEC | func_80023044 @0x8002304C | func_800239A0 @0x800239A8 | func_800239B8 @0x800239C0 | func_8003757C @0x80037584 |
| builder | func_80022D58 | func_80022DB8 | func_800236CC | func_800236E4 | func_8003732C |
| request queue | D_800CCFE4 | D_800CD834 | D_800D9F18 | D_800DA72C | D_800D2F48 |
| publisher (store) | func_80044514 | func_8004417C | func_800419B0 | func_800415D0 | func_80058784 |
| publisher's caller | func_80042C90 @0x80042CB0 | func_800428F8 @0x80042918 | func_8004012C @0x8004014C | func_8003FD4C @0x8003FD6C | func_80056F00 @0x80056F20 |
| other mirror reader | func_8002E908 @0x8002E948 | func_8002E6D8 @0x8002E718 | func_8002F5B0 @0x8002F5F0 | func_8002F338 @0x8002F378 | func_8004040C @0x8004044C |

CROSS-MODULE VERDICT (script section C): the vocabulary is
key-for-key IDENTICAL in all five modules — 44/44 sends match the
corrected g3_jp table, zero differences, same 11 names, same
wired-keys set {1..11}, same no-send key 0.  The mirror chain has
the same shape everywhere: exactly ONE symbolic store (the
publisher, whose only jal caller is the master-loop twin), the
dispatcher's lbu, and exactly ONE additional reader twin; zero
gp-form references were found for any of the five key cells in the
publisher scan.  The gate cell rides the key-2 arm in every module
(lh + ori 4 + bne at the same arm position — the AC5AC twins map
banked: D_800ACDFC / D_800B94E0 / D_800B9CF4 / D_800CAF00 join
g3_jp's D_800AC5AC).

## 5. mainmenu_jp: the third channel exists only as dead code

mainmenu_jp carries the builder (func_80037388, queue D_800D2704,
same strcat/strcat shape) and FOUR senders — SLAVE_TAKEOFF
(func_8005B2E0), SLAVE_DEPATURE (func_8005B314), SLAVE_ENDING
(func_8005BBF0), SLAVE_DEAD (func_8005BCD4) — and NOTHING ELSE of
the chain: no 12-way dispatcher (pass 137's B-census agrees: 4
builder sites), no arms, no jtbl.  The reachability census (script
section F) proves the four senders DEAD: zero jal callers, zero `j`
references, zero raw-VA `.word` pointers anywhere in the module.
The JP menu's slave-screen assignment therefore rides some other
path entirely (or nothing requests slave screens in the JP menu) —
OPEN, menu lane adjacent but not lane-owned (this is a game-protocol
census fact, recorded here; the mainmenu_jp census realignment
itself stays with its lane).  mainmenu_eu by contrast carries the
FULL live chain (11 arms + dispatcher + INIT twin).

## 6. The INIT twins' ordered jal programs (first cut of Next (3))

The dispatcher call is the FIRST jal of every scene INIT twin —
the request enqueue happens before any other INIT work:

- g3_jp func_80022FE4: 16 jals; dispatcher @0x80022FEC, then the
  consumer cascade func_8002DFD8 (the pass-6 comm-buffer consumer),
  func_8002E894, func_8002F200 (the SUSPEND-getter arm), func_8002F660,
  func_8002EF14, func_800232D0, func_8002EF84, func_8002F09C,
  func_8002DABC, func_8002E9F4, func_8002EC7C, func_8002F488,
  func_8002334C, func_8002AB5C, func_8002AD24.
- g3_eu func_80023044: 16 jals, same shape (func_8002DDA8 = the
  comm-consumer twin, func_8002EFD0 = the SUSPEND-getter twin).
- g3org_jp func_800239A0 / g3org_eu func_800239B8: 17 jals each
  (one extra consumer vs the g3 band).
- mainmenu_eu func_8003757C: 15 jals.

Full INIT-order map (what each callee does, the walk/launcher
hand-offs) stays open — pass 137 Next (3) continues.

## 7. Verified vs inferred

VERIFIED (insn/data level, module-scoped): all five modules' builder
sites + sender bodies + a0 constants against each module's OWN data
rows; the 12-entry jtbls and per-key arm->sender->string chains; the
single INIT caller per module; the key-2 gate cell per module; the
publisher store + caller + second reader per module; the separators
(" " x6); the queue buffers x6 (incl. mainmenu_jp's D_800D2704); the
dead-code proof for mainmenu_jp's four senders (jal + j + raw-VA
.word, all zero); the erratum mechanism (g3_eu/g3_jp dlabel contents
byte-compared; the five contaminated rows match g3_eu's contents
exactly).

INFERRED (labeled): the request-queue consumer still behind the
handoff (pass 135/136/137's dispatcher-gap class, unchanged); the
"one name per key" reading of the vocabulary; the dead-sender
reading of mainmenu_jp (zero refs = dead; a computed call could
in principle hide from all three ref forms but none of the module's
jtbls or pointer words carry the sender VAs).

## 8. Next

(1) the mode-specific side workers (0-4 jals per sender — what each
arm's workers set up; the ENTRY arm's four are the biggest cluster);
(2) the full INIT-order map per module (pass 137 Next (3) — the
callee-by-callee program); (3) the demo-request walkers' phase gates
(pass 137 Next (4), untouched); (4) who assigns SLAVE_MISSION/
SLAVE_TITLE screens, if anything does (the honestly-open reopen of
pass 62's modes-5/6); (5) mainmenu_jp's live slave-screen path (or
its absence) — menu-lane-adjacent, coordinate before grabbing;
(6) links return -> fresh-set FIRST, then Phase A/B (ladder CLOSED,
C owner-gated); (7) the standing fresh-set request (day ~69).
