# R1 pass 78 — the TEXT queue's content side: the timid-switch band, the pusher, and the state-value getter

Closes pass 76's next-question (3) (the worklog Next (3)): the TEXT queue's CONTENT side —
the strings, the x/y sources, and the row-type-0 arm's format chain. Companion to pass 76
(the queue's read side: the accessors, the consumer, the centered draw). All addresses
g3_jp unless stated.

## 1. The band containing 0x800468EC (the timid-switch row renderer)

The band is one function split by spimdisasm into
`func_800467A8` (0x40) + the type arms `func_80046804/4680C/46818/46824/4682C` +
`func_80046830` (0x44) + `func_80046874/468AC/468CC/468FC/4693C`, in TU
`asm/g3_jp/nonmatchings/func_80044B4C.s`.

- Entry `func_800467A8(record, a1, x)`: `type = lh record+0xE` (pass 61's row-type field)
  and a six-way switch that sets the SPRITE-CLASS PAIR `{s0, s1}`:

| type | s0 | s1 |
|------|-----|-----|
| 0 | -1 | -1 |
| 1 | 0x704 | 0x705 |
| 2 | 0x702 | 0x706 |
| 4 | 0x703 | 0x705 |
| 5/6/7 | 0x701 | -1 |
| 8 | 0x701 | 0x705 |

  (the 0x700-class ids from pass 47's sprite-table space; type 0 = no sprites).
- `func_80046DEC((short)a1)` decides the arm: returns 1 iff **`func_80025944(3) == 1` AND
  `func_80025944(0x10) == (short)a1`** — i.e. the selected state block's +0x2 halfword is 1
  AND its +0x534 halfword equals the row's field.
- STRING arm (46DEC == 1, the pass-61 row-type-0 arm's format chain):
  `v0 = func_80025944(4)` (the string getter — returns the POINTER `selectedBase + 4`),
  `strcpy(D_80144824, v0)` (the 0x20+ byte working buffer), then the truncate scan over
  `v1 = 0..6`: `buf[v1] == ' '` (0x20) and `buf[v1+1] == '('` (0x28) → truncate, or
  `buf[0] == '('` → truncate; after 7 chars fall through anyway; `buf[v1] = 0`; then
  **`func_800446AC(D_80144824, x, 0x28)`** — the pusher with y = the CONSTANT 40 and
  x = `(short)s2` = the row's x (the walker `func_80046718`'s stack arg, `lh sp+0x38`).
  So the TEXT queue's strings are the state record's string field, truncated at the first
  " (" annotation within 7 characters.
- FOBJ arm (46DEC != 1): `func_80044614((short)s0, x, 0x32)` then — iff
  `lhu D_800AC324 & 0x1C != 0` — the conditional second `func_80044614((short)s1, x, 0)`.
  `D_800AC324` is a boot-read-modified config halfword (the RMW at 0x80023CF4-08 in the
  boot TU); bits 2-4 gate the second sprite. The earlier FOBJ-path note's "first FOBJ key
  is -1" misread a0 (the sprite class) for the key — the keys are 0x32 and 0.

## 2. The pusher `func_800446AC(text, x, y)` (0x800446AC, 0x3C + tail `func_800446E8`) — complete

- `text == 0` → no-op.
- `count = lh 0x79A(gp)` (D_800ABA06, pass 76's counter); `count >= 10` →
  `printf("Over flow FONT packet!\n")` (D_800214D0) and bail — the queue's overflow
  diagnostic string.
- Tail `func_800446E8`: `cursor = D_800ABC1C`; `sh count+1, 0x79A(gp)`;
  **the 8-byte packet `{sw text @+0, sh x @+4, sh y @+6}`** written at the cursor;
  `cursor += 8` stored back. Pass 76's consumer reading (packet+0 = the string pointer,
  +4/+6 = the x/y halves) now confirmed FROM THE WRITER SIDE. The cursor cell is the
  reset func_80044144's publish target (pass 76: &D_801443F4 JP / &D_80144CDC EU).

## 3. The state-value getter `func_80025944(id)` (0x80025944 + `func_80025970/25A34`)

The 18-entry jump table `jtbl_80020480` (bound test allows 0x00..0x11) over a SELECTED
state base: `sel = lh D_80010000`; base = `0x800100B8` (sel == 0) else `0x800105F0`;
`a1` stays `&D_80010000`. The full per-id map:

| id | arm | field |
|----|-----|-------|
| 0 | lh a1+0x0 | the selector cell itself (D_80010000) |
| 1 | lhu a1+0x2 | base A's +0x2 (0x80010002) |
| 2 | lh v1+0x0 | selected base +0x0 |
| 3 | lhu v1+0x2 | selected base +0x2 — the timid flag |
| 4 | v1+0x4 | selected base +0x4 — THE STRING POINTER (address returned) |
| 5 | lh v1+0xE | selected base +0xE |
| 6 | lh v1+0x10 | selected base +0x10 |
| 7 | lh v1+0x12 | selected base +0x12 |
| 8-11 | lhu a1+0xB28/0xB2A/0xB2C/0xB2E | fixed cells 0x80010B28-0x80010B2E |
| 12 (0xC) | lhu a1+0x5EE, -1 sentinel | 0x800105EE; if -1 → NOT(lhu a1+0xB26) |
| 13-15 | lhu a1+0xB30/0xB32/0xB36 | fixed cells 0x80010B30-0x80010B36 |
| 16 (0x10) | lh v1+0x534 | selected base +0x534 — the row-field comparand |
| 17 (0x11) | 0x80025A10 | lhu a1+0xB36 arm (the bound includes 0x11) |

So the band's switch reads exactly two cells of the selected state block (+0x2 and +0x534)
plus the +0x4 string pointer, and the boot/attract state blocks (pass 61's script-record
system) are the content source for the whole TEXT queue.

## 4. EU twins

- Pusher: EU `func_800338AC.s` @ ~0x8004433C (`sh v1, 0x79A(gp)` at 0x80044358 — pass 76's
  anchor) — instruction-identical end to end: the null guard, the < 10 gate, the overflow
  printf (EU string D_800214B0 = the same "Over flow FONT packet!"), the write cursor
  **D_800AC460** (the EU twin of JP D_800ABC1C), the same 8-byte packet shape, the +8
  advance.
- The band/getter twins live in the same EU TU at shifted addresses (the EU jtbl is the
  shifted twin of jtbl_80020480); the band itself was not re-walked in EU this pass —
  the pusher identity plus pass 76's consumer-triple identity carry the twin claim.

## 5. Verified vs inferred, and the open questions

VERIFIED: the type→sprite-pair switch (all six arms), the 46DEC double test, the strcpy +
7-char truncate-before-'(' chain, the pusher's full body with the overflow string, the
packet layout from the writer side, the 18-entry jtbl's per-id field map, the two state
bases and the selector cell.

INFERRED (labeled): the "(x" truncation = stripping a parenthesized annotation (the
strings' on-disc shape is disc-gated); the selected base +0x2/+0x534 cells' game-meaning
(the timid flag naming is pass 61's); id 17's arm being reachable (the bound test allows
it — whether any caller passes 0x11 is uncensus'd).

OPEN QUESTIONS:
1. The state blocks' full field map (base A 0x800100B8 / base B 0x800105F0 — sizes,
   +0x2/+0x4/+0x534 writers) — pairs with pass 61's standing record layout item.
2. `func_80044614`'s body (the FOBJ enqueuer) and `func_80046718`'s row walk (the
   pass-61 dispatch's second half: 469F8/46AB8/46BC4/46C00 un-decoded).
3. `D_800AC324`'s bits 2-4 producer value (the boot RMW's source byte).
4. getter ids used elsewhere: a repo-wide `func_80025944` call census (which of the 18
   ids are live).
5. EU band walk (the shifted twin of the 0x80046830 band).
