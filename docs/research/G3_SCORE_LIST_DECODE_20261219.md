# R1 pass 117 — get_score_list decoded and twinned across all eight modules: a pure row-pointer getter over the four 0x140 ranking tables (no row bound check, default prints "Invalid player entry", returns -1); ZERO callers in the six game/boot modules, exactly two in each mainmenu build (the ranking-screen reader) — closes pass 114's "body between the carved default arms" follow-up

Closes pass 114 §3's trailing open ("get_score_list's body between the
carved default arms — this pass mapped set_score's") and pass 113 §4's
"the score pair's body spans" at the read side. Docs only, zero tree
change. Read-only over the true baselines 8/8 MATCH.

## 1. The function

**get_score_list = 0x80026090..0x8002615C** (g3_jp; 51 words, frame 0x18),
directly after set_score's epilogue (set_score 0x80025E68..0x80026064
per pass 114; its 0x38-frame epilogue is the preceding words). Head:

    lui v0,0x8001; lh v0,0(v0)          selector *(short)0x80010000
    addiu sp,sp,-24; bnez; sw ra,0x10(sp)
    (0)  -> v1 = 0x800100B8  (group A)  j past the B arm
    (nz) -> v1 = 0x800105F0  (group B)

the SAME two-base formation as the accessors and set_score. The table
select is a beq chain (no jtbl): 1 -> +0x14, 2 -> +0x154, 3 -> +0x294,
4 -> +0x3D4 — the four 0x140 ranking tables of pass 79 §3 / pass 114's
set_score selects, verbatim; the row shift `sll v0,a1,5` sits in each
beq's DELAY SLOT, so the return computes

    v0 = base + table_off + row*0x20

through the common tail (lw ra,0x10(sp); jr ra; addiu sp,sp,24 at
0x8002614C..0x80026158) that the default arm also falls into. The
default arm (0x80026130..0x80026150, the carved mini-unit) prints
D_800207B4 "%s(%d):Invalid player entry in get_score_list()" with
"gameinfo.c" and line 0x2D0 = 720 (the retail line number pass 113
banked) and returns -1 — so the retail names the row argument a
"player entry".

TWO facts beyond pass 114's sketch: (1) there is NO row bound check —
a1 is shifted and added raw (the caller must supply 0..9), unlike every
checked set_game_info arm; (2) the function returns a POINTER into the
runtime config band, not a copy — the read side of the same tables
set_score writes through staging + commit.

## 2. The eight twins

Byte-signature search (selector read + frame + bnez + ra save) locates
the twin in every module; the full 0xCC body diffed token-normalized
(the pass 116 normalizer) against g3_jp: ZERO diffs. Same head, same
base formation, same beq chain, same four offsets, same default arm,
same line 720 — the same object code at eight link addresses:

| module | get_score_list |
|---|---|
| g3_jp | 0x80026090 |
| g3_eu | 0x8002606C |
| g3org_jp | 0x80026D38 |
| g3org_eu | 0x80026CCC |
| mainmenu_jp | 0x800361C4 |
| mainmenu_eu | 0x80036164 |
| sces_00269 | 0x800248C0 |
| slps_00270 | 0x80024898 |

## 3. The caller census (jal + word + j, each module's own payload)

UNCALLED in all six game/boot builds: g3_jp, g3_eu, g3org_jp, g3org_eu,
sces_00269, slps_00270 — zero jal, zero data-carved word refs, zero j
refs. The third orphaned retail reader after the id-12 SUPER_BLASTER
accessor (pass 113) and the dead game-module initializer copies (pass
114): the game modules never read the ranking tables through this API.

The ONLY callers are the two MAIN MENU builds — exactly two jal sites
each:

- mainmenu_jp: 0x8002BEF0 and 0x8003417C
- mainmenu_eu: 0x8002BEF0 and 0x8003411C

Both sites take (table in s6, row in s4) and read the returned row's
+0x14 display halfword immediately (`lh a0,0x14(row)`) — the third of
the comparator's three display halfwords (pass 114's row format: name
chars +0..+7, score words +8/+0xC, display halfwords +0x10/+0x12/+0x14).
The second site hardcodes table 4, row 0 (`ori s6,zero,4` then
`addu s4,zero,zero`) — the first entry of the fourth ranking table; the
first site passes caller-supplied table/row registers (the iterating
site). This is the ranking-screen reader: the menu renders the score
tables through get_score_list, which is why the API survives in the
menu links and nowhere else.

## 4. What this closes and what remains

CLOSES: pass 113 §4's "the score pair's body spans" (set_score pass 114,
get_score_list this pass — the family is fully mapped: comparator
func_80025DC4, set_score func_80025E68, get_score_list 0x80026090); pass
114 §3's get_score_list follow-up.

REMAINS: who the mainmenu's s6/s4 originate from (the table/row loop
drivers around 0x8002BEF0/0x8003417C — the ranking-screen walk) — a
mainmenu-side follow-up, not a config-band question; and pass 79's
standing opens (unchanged).

## 5. Verified vs inferred

VERIFIED (byte-level, true baselines 8/8 MATCH): the eight entries
(signature-exact heads), the eight 0xCC bodies token-equal to g3_jp, the
four table offsets (+0x14/+0x154/+0x294/+0x3D4), the raw row shift with
no bound check, the default arm's string/line 720/-1 return and its fall
into the common tail, the 12 jal/word/j ref facts per module (2 calls in
mainmenu, none elsewhere), both mainmenu sites' +0x14 reads and the
second site's table-4/row-0 constants.

INFERRED (labeled): the "ranking-screen reader" gloss for the mainmenu
call sites (the +0x14 read and the constants are byte facts; the screen
attribution is reading).

Tool: scripts/disasm_range.py banked in the sandbox (linear VA-range
disassembly over the deframed payloads; NOT committed — docs-only pass).
