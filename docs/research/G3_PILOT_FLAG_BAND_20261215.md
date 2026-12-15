# R1 pass 84 — the partner-pilot flag: the gp+0x18 writer found in the
# code-as-data band

Closes pass 79's open question (2) (the worklog Next (4)): who writes the
word at 0x800AB284 (gp+0x18) that "the OR cell absorbs and the
super-blaster unlock requires". Answer: the code-as-data band — a
strcmp-driven pilot-name matcher — and the word is THE PARTNER-PILOT
FLAG (FRANK=1 / REIKO=2 / JOHNSON=4 / SHARK=8). Companion to pass 79
(the gameinfo state blocks) and pass 83 (the sprintf core — whose caller
census this pass corrects, §3). All addresses g3_jp unless stated.

## 1. The reader, re-read with the flag named — func_80022CB0

(func_80022CB0, TU func_80022AFC.s; caller census first: NO external
callers of any kind — it is the fall-through continuation of the metric
formatter's mission-result path: func_80022BBC's beq at 0x80022BC8 and
func_80022CA8's tail j at 0x80022C98 both land in it. The results tick
is the only entry.)

Gates, in order:
1. `lh D_800AC164 == 2` — the mission-result state cell (pass 79's
   reading).
2. `get_game_info(3) == 1` — the unnamed record+0x2 latch (pass 24/79's
   unnamed id-3 arm).
3. `lw 0x18($gp)` — the flag word — **must be non-zero**.
4. `lh D_800ABE44` (the player-record index word) — must not be -1 and
   must not equal the state value 2.

Actions:
- `set_game_info(7, flag)` → per pass 24's id-7 setter wording, the
  value is OR'd into the state block's record+0x12 bitfield — **the
  partner-completion absorb**: the current pilot's bit joins the
  bitfield at every recorded mission result.
- then `get_game_info(2) == 4` (LEVEL 4) AND `flag == 8` →
  `set_game_info(0xC, -1)` — **SUPER_BLASTER := -1**. In plain terms:
  finish a level-4 mission with SHARK as the partner and the super
  blaster unlocks. Pass 79's "LEVEL-4 + flag-8" shorthand now has both
  operands named.

## 2. The writer — the code-as-data band 0x800228A0..0x80022964

(the band pass 79 recorded as scan-lane "owning function(s) unrecovered";
the flag hunt found the writer here — the owning function question stays
open, but the writer's own rows are now decoded.)

- Gate: `get_game_info(3) == 1` (s2 latches the value — which is 1 on
  this path, a fact the compiler exploits below); else a far bail to
  0x80022ADC.
- **`sw $zero, 0x18($gp)` at 0x800228D8** — the flag resets to 0 every
  pass through the gate.
- `s1 = get_game_info(4)` — the in-block partner-name buffer address
  (pass 79: the <=9-char strcpy target inside the state block).
- Four strcmp arms — the callee is **func_8004800C = strcmp** (its own
  TU strcmp.s; the band's jal raw words are 0x0C012003), each against a
  pilot-name slot, each match storing that slot's bit into the flag:

| slot | data row (byte-read) | bit | store instruction |
|------|---------------------|-----|-------------------|
| 0x800AB288 | "FRANK" | 1 | `sw $s2, 0x18($gp)` at 0x800228F8 — s2 latches the id-3 value, which is 1 exactly because the gate demanded it (the compiler folding the constant 1 into the reused register) |
| 0x800AB290 | "REIKO" | 2 | `sw $v0` with `ori $v0, 2` in the bne delay slot, at 0x80022914 |
| 0x800AB298 | "JOHNSON" | 4 | `sw $v0` with `ori $v0, 4`, at 0x80022930 |
| 0x800AB2A0 | "SHARK" | 8 | `sw $v0` with `ori $v0, 8`, at 0x8002294C |

  Each store sits in the FALSE arm of `bne $v0, $zero` — it executes
  exactly when strcmp returned 0, i.e. the current partner name equals
  the slot. Each match OVERWRITES the flag (no OR-accumulate): with
  distinct names at most one slot matches, so **the flag = the matched
  pilot's bit**; the boot default "NONE" (0x800AB2B0, next to "GHOST" at
  0x800AB2A8) matches nothing and the flag stays 0 — which is why the
  reader's non-zero gate and the static image agree.

So: **gp+0x18 = the partner-pilot flag** — which pilot the current
partner name is, encoded 1/2/4/8, written by the band's name-match loop
behind the id-3 gate, read by the reader's absorb + unlock gates.

## 3. The band's other business, and a pass-83 correction

After the match loop the band reads its own flag back (`lw $v1,
0x18($gp)` at 0x80022958), bails on zero, and dispatches per-flag value
(v1 == 2 / slti < 3 / == 4 comparisons, LEVEL-vs-s2 checks, a3 =
1/2/3) into:

- **`sprintf(0x800CD614, "\\DRAGOON\\%s%d.DAT;1", nameBuffer, slot)`**
  (raw jal 0x0C01200F at 0x800229CC; D_80020098 byte-read:
  `.asciz "\\DRAGOON\\%s%d.DAT;1"`) — THE SAVE-FILE NAME per pilot per
  slot, built from the partner-name buffer — followed by
  func_80024954 and a GHOST branch (`strcmp` vs "GHOST" at 0x800AB2A8;
  a zero result leads through func_80026D6C and the mission-record
  fetch pair func_8002B22C(-1, MISSION, 4, three sp out-pointers) /
  func_8002B520(MISSION, nameBuffer)). The band is the save-file +
  ghost-data processor; its owning function(s) remain the scan-lane
  item.

**PASS-83 CORRECTION: the sprintf caller census is SIX sites, not
five.** The band's raw jal 0x0C01200F at 0x800229CC (dst 0x800CD614,
fmt D_80020098, args = the name buffer + the slot index) is invisible to
named-ref greps because it sits in data rows — the lesson lands: any
call census that claims completeness over the code-as-data bands MUST
run the raw-word jal sweep (0x0C + (target>>2) encoding) alongside the
named grep. Pass 83's ABI/table claims are otherwise unchanged (this
site's shape matches them exactly).

## 4. The EU twin

- The band twin (g3_eu data_80022800.data.s) stores to **gp+0x14** —
  `sw $zero` at 0x80022938 and three `sw $v0` at 0x80022974/90/AC, the
  same reset + three-constant shape — so the EU flag cell = EU-gp+0x14
  (the gp-addressed layout shifts the flag one slot earlier); no
  gp+0x18 store exists in EU (checked: the 0xAF8x0018 raw-word sweep
  over EU's data rows returns nothing).
- The four pilot names sit at EU 0x800ABB10/18/20/28 ("FRANK", "REIKO",
  "JOHNSON", "SHARK" — byte-read, +0x88C vs JP), "GHOST" next door.
- The reader twin func_80022B5C.s reads `0x14($gp)` twice
  (0x80022D48/0x80022D90) — instruction-identical gates. Zero semantic
  drift EU↔JP.

## 5. Verified vs inferred, and what stays open

VERIFIED: the reader's four gates and two actions word-by-word, the
writer's reset + four strcmp arms with their store values, the
pilot-name data rows, the save-file format string, the raw-word
sprintf site, the EU band + reader twins.

INFERRED (labeled): the bitfield's meaning as "which pilots have
completed missions" (from pass 24's id-7 OR-absorb wording + the
one-bit-per-mission shape — the runtime accumulation is not traced);
GHOST as ghost/replay data (name and branch shape only).

OPEN: (a) the band's owning function(s) — pass 79's scan-lane recording
stands, now with the band's first ~0xC0 bytes decoded; (b) the band's
per-flag dispatch 0x8002296C..0x80022A7C (the per-pilot save logic) — a
queued decode; (c) D_800ABE44's runtime writer (the record-index word;
its -1 boot park is banked); (d) the gameinfo id-3 latch's producer
(both gates demand it == 1; the setter's id-3 arm is unchecked per pass
79).
