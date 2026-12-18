# R1 pass 113 — the gameinfo.c API: get_game_info/set_game_info decode closes fire 45's id-vocabulary open — every option field is NAMED by the retail's own error strings; the four-function family maps (game-info pair, player-info pair, score pair); the boot init sequence and the full g3_jp caller census bank

Closes fire 45's Next (2) "the func_80025AD8/func_80025590/func_80025944/
func_80025C1C id vocabulary" with the jogcon tie-in (id 17 now carries its
retail name-path). Docs only, zero tree change. All addresses g3_jp,
byte-verified against the true baselines 8/8 MATCH.

## 1. The pair — one getter, one setter, one field map

- func_80025944 = **get_game_info(id)** (0x80025944..0x80025AAC+): reads
  *(short)0x80010000 (a1 = 0x80010000 after the bare lui); v1 = the config
  base — 0x800100B8 if the selector halfword is 0, else 0x800105F0 (the
  bnez arm ORs 0x5F0 into the lui'd 0x80010000). id sext'd; `sltu 0x11,id`
  sends ids > 17 to the default arm (printf D_80020450
  "%s(%d):Invalid mode switch in get_game_info()", %s = D_80020174
  "gameinfo.c", %d = the caller's line number 0x15E); otherwise
  jtbl_80020480[id] (18 entries).
- func_80025590 = **set_game_info(id, value)** (0x80025590..0x80025940):
  same selector/base formation (s1), same id range, jtbl_80020408[id];
  every arm writes `sh` into the SAME cell its getter arm reads, most
  behind a range check whose violation prints the field's own error
  string with "gameinfo.c" and the source line number; return shim
  func_80025930.

THE VOCABULARY (id / field name / cell / getter form / setter check):

| id | field (retail name) | cell (a1 = 0x80010000, s1 = base) | get | set check |
|----|---------------------|-----------------------------------|-----|-----------|
| 0  | MISSION             | *(short)0x80010000 (also the group selector) | lh | value < 2, err @line 200 |
| 1  | TV_MODE             | *(short)0x80010002 | lh / sext | < 2, err 207 |
| 2  | LEVEL               | *(short)(s1+0) | lh | 1..4, err 265 |
| 3  | (unnamed — the record/continue cell; pass 85's set(3,-1) on load fault) | *(short)(s1+2) | sext u16 | none |
| 4  | PARTNER NAME        | s1+4 = a 10-char string | returns the POINTER s1+4 | strlen(value) < 10 else err 276, then strcpy |
| 5  | PLAY_RECORDING      | *(short)(s1+0xE) | lh | (value+1) < 5, err 283 |
| 6  | CLEAR_LEVEL         | *(short)(s1+0x10) | lh | < 5, err 290 |
| 7  | (unnamed bitfield — pass-95's mask family cell) | *(short)(s1+0x12) | lh | OR-in: value==0 clears, else `lhu; or; sh` |
| 8  | PAUSE_DISP          | sext *(u16)(a1+0xB28) | sext | < 2, err 214 |
| 9  | (unnamed)           | sext *(u16)(a1+0xB2A) | sext | none |
| 10 | MUTEKI_MODE (the invincibility cheat) | sext *(u16)(a1+0xB2C) | sext | < 2, err 226 |
| 11 | MAP_COUNTER_DISP    | sext *(u16)(a1+0xB2E) | sext | < 2, err 234 |
| 12 | SUPER_BLASTER       | 0x800105EE (get, FIXED) / s1+0x536 (set) | special: if the cell == -1, return -1 when *(u16)0x800100B26 == 0 else 0 | (value+1) < 2 (values -1/0), err 313 |
| 13 | (unnamed)           | sext *(u16)(a1+0xB30) | sext | none |
| 14 | (unnamed)           | sext *(u16)(a1+0xB32) | sext | none |
| 15 | TUNE_LEVE (retail typo for TUNE_LEVEL) | sext *(u16)(a1+0xB34) | sext | < 2, err 250 |
| 16 | PARTNER_G_NUM       | *(short)(s1+0x534) | lh | < 4, err 305 |
| 17 | (unnamed) — THE JOGCON FLAG (pass 111) | sext *(u16)(a1+0xB36) | sext | none |

THE JOGCON TIE-IN byte-closes pass 111's intent reading: the setter's
id-17 arm writes exactly 0xA8(gp)-estate cell D_800AB314's option shadow
at 0x800100B36 (the cell the census zeroes and the post-loop check
tests); the boot arming `if (func_80025944(17) == 1) <set the flag>`
reads THIS vocabulary entry. The option system and the pad census meet
at one named flag.

The id-12 ASYMMETRY (banked as observed): the getter's primary read is
FIXED at 0x800105EE (a1+0x5EE — the group-A extended cell, = s1_A+0x536)
regardless of the selector, while the setter writes s1+0x536 which MOVES
with the selector (0x80010B26 when group B is selected). With group B
selected, set SUPER_BLASTER writes a cell get never reads. Retail bug
candidate — observed, not tuned.

## 2. The four-function family (gameinfo.c)

- func_80025AD8 = **set_player_info(slot, id, value)** — 22 store arms,
  jtbl_80020500, default err D_800204C8 "...in set_player_info()"
  (line 328); records = 0x2C-byte stride at 0x80010008 (the
  (a1*2+a1)*4-a1 << 2 = a1*0x2C idiom), field id carries -0x10 (so id
  0x11 = record field 1 — pass 85's set_player_info(0x11, ...) consumed
  by the below-image restart setter).
- func_80025C1C = **get_player_info(slot, id)** — 22 load arms,
  jtbl_80020660, default err D_80020628 "...in get_player_info()"
  (line 364), same record addressing.
- set_score / get_score_list: the default-error arms bank at
  0x80025F04 (D_80020788 "...in set_score()", line 657) and
  0x80026130 (D_800207B4 "...in get_score_list()", line 720, returns
  -1); the bodies are adjacent units (splat carves the default arms as
  their own mini-units) — exact spans = follow-up.
- The family's RAM region: player records at 0x80010008 (stride 0x2C),
  the group cells at 0x800100B8 (group A) / 0x800105F0 (group B, =
  A+0x538), the extended cells at 0x800105EC/EE (A) and 0x80010B24/26
  (B), the shared option halfwords at 0x800100B26..0x800100B36, the
  selector at 0x80010000 — ALL below the module's 0x80020000 load base,
  NOT carved by the tree (runtime config RAM; the tree's lowest label is
  D_80020000). Provenance of the block's contents (card load vs
  defaults) = follow-up.

## 3. The boot init sequence and the caller census

Boot-band word calls to the getter/setter (both JP and EU boot bands,
region-invariant): ids 17 (the jogcon arming), 2, 15, 10, 5, 3, 4, 2,
0, 0 for the getter; the setter's boot calls at JP 0x80022A98 (value
-1), 0x80022AA8 (id 4 — the name init), 0x80022AD0; EU mirrors at its
own shifts. The boot initializes the whole vocabulary before the first
census run.

g3_jp code callers of get_game_info (25 sites): id 0 x3 (0x80045BE0 the
card/load layer, 0x80026354, 0x800263F4), id 1 x1 (0x8002E974), id 2 x2
(0x80022B90, 0x80022D1C), id 3 x3 (0x80046E04, 0x80022CD4, 0x80030F74),
id 4 x1 (0x80046848), id 6 x3 (0x80022BA0, 0x80022C18, 0x8002629C),
id 8 x3 (0x800234E4, 0x8002376C — the walk — 0x8002F224), id 9 x1
(0x80022F94), id 11 x1 (0x800232D8), id 13 x1 (0x800244B8), id 14 x4
(0x80024524, 0x8004055C, 0x8004477C, 0x80044924), id 16 x1 (0x80046E18).
set_game_info code callers: 0x80022BB4 (6, s0), 0x80022D14 (7, ...),
0x80022D40 (?, -1), 0x80046288 (?, -1), 0x800462D4 (?, -1), 0x800462E4
(4, ... — the name write, matching pass 85's "NONE" default). UNCALLED
in g3_jp: ids 5/10/12/17 getters appear only in the boot band; id 12
(SUPER_BLASTER) has NO caller anywhere in g3_jp — an orphaned cheat
option in this build (its cell is the id-12 special's fallback subject).

## 4. Verified vs inferred; opens

VERIFIED (byte/instruction-level, true baselines 8/8 MATCH): both
dispatchers' selector/base formation and jtbls (jtbl_80020480 /
jtbl_80020408); all 18 getter arms and all 18 setter arms incl. every
range check; the error strings and their line-number args (the strings
read from data_80020000's carve, byte-verified); the family members'
record strides, store/load counts and default arms; the boot-band word
calls incl. the id constants; the caller census (25 getter + 7 setter
code sites + the boot words); the below-0x80020000 non-carve.

INFERRED (labeled): the field-name-to-cell semantic glosses beyond the
retail names (what MISSION 0/1 means, what the unnamed ids 3/7/9/13/14
hold) — the names are retail facts, the semantics are reading; the
config RAM's provenance (card-load vs defaults) is unread.

OPENS: the setter twins in EU/org (JP 0x80025590's counterparts; the
getter twins banked pass 112); the score pair's body spans; the config
block's writer path (who fills 0x80010008+ — the card-load layer's
option path); the unnamed ids 3/7/9/13/14's readers' semantics; the
walk's id-8 read (PAUSE_DISP) vs the seq module's pause path.
