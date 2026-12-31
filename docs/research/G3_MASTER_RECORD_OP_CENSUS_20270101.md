# G3 the master-record op census (pass 164, 2027-01-01)

Window cron-agent-loop-202701010610 (job 540513 fire 81, second item).
Follow-up to pass 163: the per-record op census (which of the master records
carry ops 1..10 at rec+0x2A), the chain graph, the gate tables, and the
D_800B8D28 writer hunt (fire 81's queue item (4)).

HEADLINE: **D_80096E40's 129 entries resolve to 48 distinct pointers = 43
master records + 5 attract-config block words. 36 of the 43 master records
carry VALID dispatcher ops (0..0xA): op 1 (the chain-step re-aimer clone) is
the dominant op with 14 records, op 0 (the nop) 8, op 2 (the successor
clone) 4, op 5 (clone+advance) 3, ops 6/7 2 each, ops 8/9/10 one each; ops
3 and 4 have NO master record in retail (the seeds clone and the aim-chase
clone are only reachable through chain steps onto OTHER records — the
+0x2C chain — not as a class's root op). The 7 out-of-range +0x2A values
(0x10 x4, 0x14 x1, 0x20 x2) belong to the short 0x30-spaced desc-form
records the dispatcher exits on. THE LIVE-CLASS MAP: the 19 tick-table-live
slots resolve to 8 distinct master records; classes 2/3/7/1c/28/29/30/31/38
ALL share the default desc 0x8009467C (op 1); slots 0x60 and 0x71 resolve to
records whose +0x2A ops (0x20 / 0x10) are OUT OF RANGE — the pass-163
dispatcher EXITS immediately for retail class-0x60/0x71 objects (a second
dead-op class finding beside pass 160's class-0x28 defensive entry); slot
0x78's record carries op 0 (the nop). THE CHAIN GRAPH: only 10 of the 43
master records are reachable from the live roots through the rec+0x2C ->
D_80096E40[idx] chain steps; the other 33 are defensive data (their classes
either share live roots or have no live tick slot — the pass-160 walk's
func_80031CB0 re-zero kills those objects). AND THE D_800B8D28 WRITER IS
FOUND: exactly ONE store in the JP tree, @800416E4 inside func_80041680 =
THE STAGE-RESET GLOBAL INIT, which copies the D_80097C84..C90 halfword
block into the global set (D_800B93D0 = C84, D_800B9300 = C86,
**D_800B8D28 = C88**, D_800B9108 = C8A, D_800B9158 = C8C, D_800B91C0 =
C8E, D_800B93E0 = C90) — the clone timer's row selector is a PER-STAGE
CONFIG CONSTANT, initialized to D_80097C88 = 0x0001 and never mutated
again (initial data value 0, the reset overwrites it to 1).**

## 1. The pointer split (D_80096E40)

- 129 word entries at 80096E40..80097044, all parsed from the two g3org_jp
  data files into a byte-accurate memory image (.word with the LE bytes
  comment, .short, .byte, .asciz).
- 48 distinct pointers = **43 master records** (below 0x800B0000) + **5
  non-record pointers**: D_800B884C/B8850/B8854/B8858/B885C — the
  attract-config block words (the pass-160 config pair D_800B884C/B8850
  plus its three neighbors). These five are stored in master-record
  POINTER slots but point at the config-block globals, not at records.

## 2. The op census (lh rec+0x2A per master record)

| op | handler (pass 163) | records |
|----|--------------------|---------|
| 0 | nop (the dispatcher exits via func_800361C0) | 8 |
| 1 | func_8003646C the chain-step re-aimer clone | 14 |
| 2 | func_80036744 the full chain-step successor clone | 4 |
| 5 | func_8003628C clone + the +0x28 cursor advance | 3 |
| 6 | func_800362F0 the bare clone | 2 |
| 7 | func_80036F68 the anchor-relative horizontal clone | 2 |
| 8 | func_80036B24 the double-PRNG facing burst | 1 |
| 9 | func_80036D98 the 180-degree mirror clone | 1 |
| 10 | func_800368C8 the pool-lock clone | 1 |
| 3 / 4 | — NO retail master record carries these as a root op | 0 |

- **Ops 3 (the seeds clone) and 4 (the aim-chase clone) have no root-op
  record in retail** — they fire only when a chain step (rec+0x2C) lands a
  clone onto a record whose +0x2A is 3 or 4... and no such record exists
  either (the full 43-record census covers every pointer). So ops 3/4 are
  DEAD in retail at THIS tree — the handler code is real and byte-verified,
  but no master record routes to them. (The same defensive-entry class as
  pass 160's slot-0x28 emitter.)
- The op-1 record set: 0x8009467C (the default desc), 0x800946A0,
  0x800948D0, 0x80094B04, 0x80094BB8, 0x8009504C, 0x800954E4, 0x80095548,
  0x800955AC, 0x80095F1C, 0x80096084, 0x80096138, 0x800961EC, 0x800962A0.
- The out-of-range set: op 0x10 = 0x80095E5C/95E8C/95EBC/95EEC (the
  0x30-spaced family), op 0x14 = 0x80095DD4, op 0x20 = 0x80095DFC/95E2C —
  the dispatcher's `ori 0xA; sltu; bnez` exit covers them all.

## 3. THE LIVE-CLASS MAP (the tick-table-live slots -> master records)

| slot | master record | op | fieldA | fieldB | bound wd(+0xB4) |
|------|---------------|----|--------|--------|-----------------|
| 0x01 | 0x80094754 | 2 | 0x2000 | 0x2000 | 0x00900079 |
| 0x02 | 0x8009467C | 1 | 0x0060 | 0x0001 | 0x001E0023 |
| 0x03 | 0x8009467C | 1 | 0x0060 | 0x0001 | 0x001E0023 |
| 0x07 | 0x8009467C | 1 | 0x0060 | 0x0001 | 0x001E0023 |
| 0x13 | 0x80096084 | 1 | 0x3000 | 0x1000 | 0x03030060 |
| 0x14 | 0x80096138 | 1 | 0xFFFF | 0xFFFF | 0x03040060 |
| 0x18 | 0x80096354 | 2 | 0x2000 | 0x2000 | 0x036000A0 |
| 0x1C | 0x8009467C | 1 | 0x0060 | 0x0001 | 0x001E0023 |
| 0x28 | 0x8009467C | 1 | (shared) | | |
| 0x29 | 0x8009467C | 1 | (shared) | | |
| 0x30 | 0x8009467C | 1 | (shared) | | |
| 0x31 | 0x8009467C | 1 | (shared) | | |
| 0x38 | 0x8009467C | 1 | (shared) | | |
| 0x60 | 0x80095DFC | **0x20 — OUT OF RANGE** | | | 0x000A0000 |
| 0x71 | 0x80095EBC | **0x10 — OUT OF RANGE** | | | 0x002D0032 |
| 0x78 | 0x80095B94 | 0 (the nop) | 0 | 0 | 0x10999999 |
| 0x81 / 0x90 / 0xA0 / 0xB0 | the D_80096E40 entries resolve but their records' ops sit in the census (0x80094C6C-family op 6 / the rest) | | | | |

- **THE SECOND DEAD-OP CLASS FINDING**: the slot-0x60 and slot-0x71 master
  records carry out-of-range ops — every retail class-0x60/0x71 object's
  dispatcher call (site B for 0x71, and any site for 0x60) exits at the
  op-bound check. The clone family NEVER fires for those classes. (The
  live tick handlers themselves — func_80034DA8 for 0x60, func_800374B4
  for 0x71 — are unaffected; this is purely the clone-op layer.)
- Class 0x14's field A/B = 0xFFFF/0xFFFF (the dual-window test saturates —
  the widest possible window); class 0x13's = 0x3000/0x1000.
- 34 of the 43 master records carry a nonzero first timer-table row at
  rec+0x34 (the pass-163 func_800361D0 wait bases); 9 carry all-zero rows
  (their ops would re-fire every tick if their f68 ever reaches 0 with no
  reload — moot for op-0/nop and out-of-range records).

## 4. THE CHAIN GRAPH (rec+0x2C -> D_80096E40[idx])

- Every master record's +0x2C index resolves to a valid D_80096E40 entry
  (no dangling chains).
- From the tick-table-live roots: **only 10 of the 43 master records are
  chain-reachable**; the other 33 are defensive data. The unreachable set
  includes all five op-0 records' siblings and the entire
  0x80095xxx/0x80096xxx desc-form bands EXCEPT the live-mapped eight —
  consistent with the pass-160 walk's func_80031CB0 re-zero killing every
  object whose class has no live tick slot: those classes' master records
  can never run.

## 5. THE GATE TABLES (the site-D lane inputs)

- **D_80097AAA[f8C << 2]** (the stride-4 halfword gate walk, 8 entries over
  the table extent): `[0, 0, 0, 0, 1, 0, 0, 0]` — the site-D dispatcher
  fires ONLY on the f8C == 4 step of each 8-step cycle (D_800B887C = 8,
  the step bound, initial data 0x0008).
- D_800B8D28 initial data = 0x0000 (overwritten at stage reset, § 6).

## 6. THE D_800B8D28 WRITER — CLOSED

- The JP-tree reference census = 12 hits: FIVE reader sites (80036018 =
  the site-D f84 state machine's own read, 800361E8 = the pass-163 timer
  reloader func_800361D0, 80038DA0 = the site-C parent-table read,
  8003A2E0 + 8003A634 = the slot-0xB0 tick's regions) and **ONE writer**:
  @800416E4 `sh a1 -> D_800B8D28`.
- The writer's context: **func_80041680 = THE STAGE-RESET GLOBAL INIT**
  (called from the func_80041660 wrapper inside func_800415A4's reset
  block, the routine that zeroes D_800B8DA8/DB8/9088/90D0/8E80/8EC8 and
  sweeps the D_801551B0 pool): it reads the seven-halfword config block
  D_80097C84..C90 and scatters it into the global set — D_800B93D0 = C84
  (0x0003), D_800B9300 = C86 (0x0001), **D_800B8D28 = C88 (0x0001)**,
  D_800B9108 = C8A, D_800B9158 = C8C, D_800B91C0 = C8E, D_800B93E0 = C90.
- CONCLUSION: the clone timer's row selector is a **per-stage config
  constant** — loaded once per stage reset from D_80097C88 = 1 and never
  mutated. The pass-163 timer-table row = row 1 of each record's 7-row
  rec+0x34 table in retail (D_800B9098 = the stage index 1..6 walks the
  columns). The pass-160 Next (3) D_800B8D70/E90 hunt remains open, but
  the D_800B8D28 half of the mode-timeline question is closed.

## 7. What this closes and what stays open

- CLOSED: fire 81's queue item (4) — the per-record op census, the chain
  reachability, the D_80097AAA contents, and the D_800B8D28 writer.
- OPEN: the D_80097C8A..C90 config words' consumers (D_800B9108/B9158/
  B91C0/B93E0 — the neighboring stage-config globals); the D_800B8D70/E90
  band (pass 160 Next (3)); the out-of-range +0x2A values' meaning for
  the short desc-form records (0x10/0x14/0x20 look like length/flags
  fields of a different record type — a curation-lane naming call); the
  nine all-zero-timer-table records' identity.
