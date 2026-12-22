# R1 pass 131 — the mailbox accessor-fleet OPENS closed: get_game_info(0)
# returns the mission flag itself (the E02 mode computer's semantics), the
# D_80144814 array = the 4-entry per-slot word cache, the freshener gate
# cell = the walk's per-tick cursor with its exact writer triplet, and the
# preset-record hw3/hw4 negative (no writer in any module; the record is
# the cmd-2 0xFF band's sentinel bytes)

Closes pass 130's remaining opens (b)/(c)/(d) and closes (a) as a NEGATIVE
census. Docs only, zero tree change.

CENSUS SURFACE NOTE (this window): the sandbox rolled baselines/ back to
the retired woven-era dumps (tools/baseline_audit.py: 0/8 MATCH — the
documented rollback state; a MISMATCH is not a tree regression) and the
standing disc links 404 (both, day ~63). Law Zero: the census therefore
runs on the COMMITTED ASM CORPUS — asm/<target>/nonmatchings/**/*.s (the
git-tracked byte evidence the tree verifies against when the oracle is
provisioned), name-based matching (%hi/%lo(D_xxxxxxxx) pairs sum to the
runtime address), slps_00270 read from the shared asm/nonmatchings dir
its yaml carves into. Every fact below cites carved-row line text.
Banked tool: scripts/pass131_mailbox_opens.py (read-only, exit 0).

## 1. Open (b): get_game_info(0) returns the MISSION FLAG itself

- jtbl_80020480 word 0 = 0x800259A4 (asm/g3_jp/nonmatchings/data/
  data_80020000.data.s:267). The id-0 handler is `lh $s0, 0x0($a1)`
  (0x800259A4) — and a1 is the PROLOGUE's own register: func_80025944
  sets `lui $a1, %hi(D_80010000)` at 0x80025950 (func_80022AFC.s:3997),
  so id 0 reads lh [0x80010000] = the mission/bank SELECTOR FLAG, not a
  block field. Pass 79's setter-side "id 0 = the selector itself" is now
  GETTER-verified.
- The flag's writer set (corpus census, g3_jp): exactly ONE write — the
  initializer's `sh $zero, %lo(D_80010000)($a3)` at 0x800252AC
  (func_800252A8) — pass 124's one-writer law re-verified by name scan;
  6 reads (0x800255A8 / 0x80025954 / 0x80025E9C / 0x80026094 /
  0x80026160 / 0x800261D0, all in the func_80022AFC row).
- The mode computer func_80045BCC (0x20 bytes, word-cited):
  a0 == −1 → v1 = func_80025944(0) = the flag (jal at 0x80045BE0, a0 = 0
  in the delay slot); else v1 = a0 − 1 (0x80045BDC); then
  **E02 = (v1 == 0) ? 1 : 2** (0x80045BEC/94, store 0x80045BFC). E02 is
  the mission-derived MODE cell: flag 0 (bank A) → 1, flag 1 (bank B) → 2.
- Callers per module (the explicit-arg path is REAL in the menus):
  g3 family — exactly ONE caller each, the freshener's E04 == 2 arm with
  a0 = −1 in the delay slot (g3_jp 0x80045C70); the a0 ≠ −1 path is
  NEVER called in the four g3 modules. Boot — one caller each (sces
  0x800255D0, slps 0x80025560). mainmenu_jp — TWO (the freshener arm
  0x8005A2B0 + an explicit-arg site 0x800330FC in func_80035EE4, delay
  `addu $a0, $s4, $zero`); mainmenu_eu — FIVE (the freshener arm
  0x80059EE0 + four explicit sites: func_800257DC ×3 with
  `addu $a0, $s3, $zero` and func_800310C8 ×1 with s4). The menus drive
  the mode cell directly with an explicit selector (INFERRED: s3/s4 =
  the selected mission + 1; their producers not traced).
- E02's downstream (g3_jp): the getter twin func_80045BAC has exactly ONE
  caller — 0x8002635C in the func_80022AFC row (func_80026354 block):
  s0 = func_80025944(0) (the flag, saved in the getter call's delay slot),
  v1 = sext16(E02); the gate accepts ONLY (E02, flag) = (1, 0) or (2, 1)
  (0x80026370 beqz / 0x80026380 bne-bne), mismatched pairs exit to
  0x800263F4; accepted pairs fall into the record build at 0x80026390:
  stride-0x14 records at the D_800CFA54-family band, each {lw [gp+0x80],
  sh [gp+0x84], sw func_80045C10() = lh E06 (the slot), sw …} with s3 as
  the record counter — a per-slot default record set (gp+0x80 =
  0x800ABA68, pass 79's "NONE" reset string) rebuilt per pass.

## 2. Open (c): D_80144814 = the 4-entry per-slot word cache

- The cmd-1 zero loop bounds are WORD-CITED (func_80045A60..A88):
  v1 = 0; loop { sh zero → [D_80144814 + v1]; sh zero → [D_80144816 +
  v1]; v1 += 4 } while v1 < 0x10 — FOUR iterations × 2 halfwords =
  0x80144814..0x80144823 = exactly 4 words. CORRECTION to pass 130's
  "an 8-word array clear" (its gloss over-counted; the array is 4
  words). The cmd-3 arm runs an identical second loop (func_80045B2C).
- Writers: the resolver's non-empty path func_80045FE0 copies the
  below-image scratch pair WORD into the slot's entry with the
  lwl/lwr + swl/swr unaligned pair (0x80045FEC..0x80046014; the swl
  rides D_80144817 = base + 3, the swr the base itself), slot =
  lh [0x80010E06] scaled *4.
- Addressed (returned) by the EMPTY path: 0x80045FC8 materializes
  v1 = D_80144814 + E06*4 and func_80046018 returns a3 = the entry
  address; the freshener then reads the entry's two halfwords
  (lh 0x0(s2) / lh 0x2(s2)) in its 10-loop.
- Indexed ONLY by E06's slot (0..3, validated sltiu < 4 by the cmd-2
  slot-select caller, pass 130). No other references exist anywhere in
  the g3_jp corpus (name census zero outside the resolver/cmd-1/cmd-3
  trio).
- IDENTITY (INFERRED, labeled): the per-slot LAST-RECORD CACHE — what
  each station's slot last delivered from the scratch band; the empty
  path serves the cached entry when the scratch pair is (−1, −1).
- Per-module twins (from each module's swr copy site):
  g3_eu D_801450FC (+0x8E8), g3org_eu D_80152D74, mainmenu_jp
  D_801476DC, mainmenu_eu D_80147FB8, sces_00269 D_80068F9C,
  slps_00270 D_800692F4; g3org_jp's twin rides its code-as-data blob
  (section 3).

## 3. Open (d): the gate cell = the walk's per-tick cursor; its writer
   triplet is revision-uniform

The freshener's gate cell per module (each twin's own lui/lh pair):

| module | freshener | gate cell | mode computer | E02 getter |
|---|---|---|---|---|
| g3_jp | 0x80045C20 | D_800AC1DC (= gp+0x7F4, gp 0x800AB9E8) | 0x80045BCC | func_80045BAC |
| g3_eu | 0x80045888 | D_800ACA2C | 0x80045834 | func_80045814 |
| g3org_jp | 0x800430BC + blob | D_800B9110 (= gp+0x990) | 0x80043068 | func_80043048 |
| g3org_eu | 0x80042CDC | D_800B9924 | 0x80042C88 | func_80042C68 |
| mainmenu_jp | 0x8005A260 | D_800CA2E4 | 0x8005A20C | func_8005A1EC |
| mainmenu_eu | 0x80059E90 | D_800CAB28 | 0x80059E3C | func_80059E1C |
| sces_00269 | 0x80025580 | D_8006677C | 0x8002552C | func_8002550C |
| slps_00270 | 0x80025558 | D_80066AD4 | 0x80025504 | func_800254E4 |

Writer set — EXACTLY THREE per module, revision-uniform (g3_jp cited;
g3org_jp's triplet verified at 0x8003FF40 / 0x80041D54 / 0x80041EF4 in
row func_80034BA8):

1. `sh $s0 → gate` = **1** at 0x80042AA4 in func_80042A78 — the pass-55
   per-tick ORCHESTRATOR block (s0 = 1 from both predecessor arms' delay
   slots 0x80042A64/0x80042A74; the store sits between the jal
   func_800451B4 and the jal func_8003F198, with the script interpreter
   func_80044F60, the metric collector func_80044D2C and the rank walker
   func_80044B7C around it). The cursor is ARMED to 1 each orchestrated
   tick.
2. `sh $zero → gate` at 0x800448B8 in func_800447A8 — a state-reset
   block (ABDD4/ABDF4 = 0, ABE4C = 0x3C, AC59C = 0, the ABE84 counter
   ++).
3. `sh $zero → gate` at 0x80044A58 in func_80044A18 — the 4-record ×
   0x8C-stride reset loop over D_801474FC + the same cell group.

Reader: ONLY the freshener (the gate lh at entry + the resolver
argument a0 + the 10-loop's lhu re-read). The freshener NEVER writes
the cell back — the cursor is a STATIC index (1 = armed), not an
advancing pointer; the 10-loop consumes cursors s1..s1+18 (step 2,
slti 0xA bound) against the SAME resolver record pointer s2.

The cmd-3 arm additionally stamps the NEIGHBOR cells after its zero
loop: `sh $zero, 0x7F0($gp)` and `sh $v0(=2), 0x7F2($gp)` at
0x80045B5C/60 (g3_jp: 0x800AC1D8 = 0, 0x800AC1DA = 2 — the two
halfwords directly below the cursor). New cells banked; their other
references uncensused (remaining open).

g3org_jp's freshener is CODE-AS-DATA end to end: head func_800430BC
(gate read D_800B9110 + prologue + beqz exit), the tail blob dlabel
intr_start_aux4 (0x800430E0..0x80043134: lh a1 = E06; jal 0x0C009A31 →
0x800268C4 the get_player_info twin + ori a0, 0x11; lh v1 = E04; sh v0 →
E08; the E04 == 2 bne; jal 0x0C010C1A → func_80043068 the mode computer
with a0 = −1 in the delay word 0x2404FFFF; lh s0, 0x990($gp) = the gate
re-read; ori a1 = 0x80010E00; jal 0x0C010D09 → 0x80043424 the resolver
twin; lhu s1, 0x990($gp)), then the 10-loop func_80043138 (identical
program to g3_jp's func_80045C9C: draw pair func_800434BC /
func_80043644, s1 += 2, s3 < 0xA).

g3_jp's own cmd-2/cmd-3 continuations are code-as-data too — dlabels
intr_restart_commit (0x80045AB4..AD8: the double memset 0x80010E0A
0xFF × 0x52FC + 0x80016106 0 × 0x298 via 0x80047FCC, then j exit) and
intr_start_aux6 (0x80045AE4..B28: lh a1 = E06 / lh a2 = E08; sh s0 →
E04; sh zero → E02; jal the setter + ori 0x11; **jal 0x0C011657 →
func_8004595C at 0x80045B08**; sh zero, 2(v0) = hw1; sh s0, 4(v0) = hw2;
lh a1, 6(v0) = hw3; lh a2, 8(v0) = hw4; jal the setter + ori 0x11 again;
the second zero loop). CORRECTION to pass 130 §4 "the preset record has
ZERO word-literal/jal refs image-wide": the materializer jal EXISTS at
0x80045B08 inside the dlabel raw words — the insn-only census missed it
(the code-as-data raw-word lesson, pass 79/81's pattern).

## 4. Open (a): the preset record hw3/hw4 — the NEGATIVE closes

- Corpus negative: ZERO lui-0x8001 + mem lo 0x3200..0x3209 pairs and
  ZERO .word literals in [0x80013200, 0x80013208] across ALL EIGHT
  modules (insn-pair scan + data-word pair scan; script sections A/D).
  The record has NO runtime writer anywhere.
- The record's only reachability is the materializer twins
  (`lui v0, (0x80013200 >> 16); jr ra; ori v0, (0x80013200 & 0xFFFF)`):
  g3_jp func_8004595C (callers: 0x80045D44 insn + 0x80045B08 data-word),
  g3_eu 0x800455C4, g3org_jp 0x80042DF8, g3org_eu 0x80042A18,
  mainmenu_eu 0x80059BCC, sces 0x800252BC, slps 0x80025294, and
  mainmenu_jp's blob form (the raw-word triple 0x3C028001 / 0x03E00008 /
  0x34423200 at 0x80059F9C in data_800626E0).
- Band membership: 0x80013200 ∈ [0x80010E0A, 0x80016106) — the cmd-2
  arm's 0xFF memset band (intr_restart_commit). After ANY cmd-2
  slot-select, the record's bytes are 0xFF → hw3/hw4 = 0xFFFF = (−1, −1)
  = the no-slot sentinel (the clearer's E06 = −1 twin, pass 130 §3).
- CONCLUSION (INFERRED, labeled — the platform-RAM caveat: the initial
  band content before any cmd-2 is whatever cleared RAM holds, not
  byte-evidence): cmd 3's second commit set_player_info(0x11, hw3, hw4)
  is the SENTINEL commit (−1, −1) after a cmd-2, or (0, 0) on
  pre-cleared RAM — never a user value. The "preset record" is a
  constant materialization: hw1/hw2 are stamped by the cmd-3 blob
  itself (0 / the raw command), hw3/hw4 are never written by anything.

## 5. The revision-uniform writer triplet + the accessor fleets

- gate cell writers: 3 sites per module × 8 modules = 24 sites, each
  module's trio in the same functional roles (orchestrator arm = 1,
  two reset blocks = 0). The g3_jp trio: func_80042A78 /
  func_800447A8 / func_80044A18 (row func_80033C44).
- E02 getter callers: g3 family 1 (the consistency gate), boot 1,
  mainmenu_jp 6, mainmenu_eu 12 — the menus consume the mode cell
  widely, the game modules only through the (E02, flag) pairing gate.
- get_game_info's caller fleet (g3_jp): 25 jal sites (census section A,
  the shape's jal target) — the accessor is widely used; only the mode
  computer's call passes id 0.

## 6. Verified vs inferred; remaining opens

VERIFIED (name/word-level; script exit 0): the all-module twin table;
the writer triplets with their rows; the flag's single writer; the
id-0 handler identity; the zero-loop bounds; the negative preset
censuses (insn + data words); the blob jals (0x80045B08, 0x8004310C,
0x80059F9C); the E02 getter's g3_jp caller chain.

INFERRED (labeled): E02 = mission+1 semantics (flag 0 → 1, flag 1 → 2);
D_80144814 = the per-slot last-record cache; hw3/hw4 = the sentinel
commit (platform-RAM caveat); the menu's s3/s4 = selected mission + 1.

REMAINING OPENS: the 10-loop draw pair internals (func_80046020 /
func_800461A8 twins and per-module maps — what the 10 draws render per
cursor step); the resolver's non-empty-path record layout (the
0x80010E0A-band pair fields); the gp+0x7F0/0x7F2 cells' full reference
census; mainmenu's explicit mode-computer callers' s3/s4 producers; the
D_800CFA54-family record band's consumers.

## Errata

- pass 130 §4 "an 8-word array clear" → 4 iterations (v1 < 0x10, step 4)
  × 2 halfword stores = 4 words (16 bytes) = exactly the 4-slot array.
- pass 130 §4 "the preset record has ZERO word-literal/jal refs
  image-wide" → the jal EXISTS at 0x80045B08 inside the intr_start_aux6
  dlabel raw words (code-as-data); insn-only scans undercount the blob
  band.
- pass 130 §2's E02 read count "2" → the second read listed is E04's;
  E02 has exactly ONE read (the getter) plus the freshener's own
  in-function lh (the mode computer's caller reads E04, not E02).
