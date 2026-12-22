# R1 pass 132 — the below-image PAIR ARENA: the two-phase allocator over
# [0x80010E0A) pairs + [0x80016106) presence bits, the ADVANCING cursor
# (the gate-cell FOURTH-WRITER correction), the five-cell cursor family,
# the resolver record layout, the mainmenu pre-clear-E02 restamp idiom,
# and the D_800CFA54 record-band writer blocks

Closes all five pass-131 remaining opens: the 10-loop draw pair internals,
the resolver non-empty-path record layout, the gp+0x7F0/0x7F2 census, the
mainmenu s3/s4 producers, and the D_800CFA54 band consumers (as far as the
carved corpus reaches — see the opens list at the end).

CENSUS SURFACE NOTE (this window): the sandbox baselines/ remain the
retired woven-era dumps (baseline_audit 0/8 MATCH — the documented
rollback state; a MISMATCH is not a tree regression) and the standing disc
links 404 (day ~63). Law Zero: the census runs on the COMMITTED ASM CORPUS
(asm/<target>/nonmatchings/**/*.s), name-based matching (%hi/%lo(D_xxx)
pairs sum to the runtime address), gp-relative cells matched as raw
`OFF($gp)` spellings (six modules) or symbolic `%gp_rel(D_xxx)($gp)`
spellings (slps). slps_00270 read from the shared asm/nonmatchings dir.
Banked tool: scripts/pass132_pair_arena.py (read-only, exit 0; sections
A/A2/A3 commit twin + gp anchors, B/B2 writer sets, C/C2 the five-cell
family, D/D2 the resolver + the write-side cursor, E the restamp fleet,
F the record band).

## 1. The pair arena: ONE allocator over TWO bands (the headline decode)

The cmd-2 arm's double memset (pass 130: 0x80010E0A 0xFF × 0x52FC +
0x80016106 0x00 × 0x298 via 0x80047FCC) resets not two unrelated buffers
but the two halves of ONE allocator:

- PAIR BAND [0x80010E0A, 0x80016106): 0x52FC bytes = 5311 words, each word
  = ONE record of two halfwords {hw0, hw1} at 0x80010E0A + w·4; the pair
  (0xFFFF, 0xFFFF) = the FREE word (the 0xFF fill).
- PRESENCE-BIT BAND [0x80016106, 0x8001639E): 0x298 bytes = 5312 bits,
  bit (w % 8) of byte 0x80016106 + w//8 = the VALID flag of word w (the
  0x00 fill = all invisible). 5311 words ≤ 5312 bits — the bit band is
  sized exactly for the pair band.

The accessor programs (g3_jp cited; all verified at insn level):

- WRITER func_80046020(idx, hw0, hw1) (0x30 bytes): idx is halved
  (srl 31 + addu + sra 1 — signed div 2), ×4, + 0x80010E0A, then
  `sh a1, 0x0(a0)` / `sh a2, 0x2(a0)` — the pair lands at word idx/2.
  Touches NO bit.
- COMMIT func_800461A8(idx, flag) (0x34 + continuations): FIRST
  `sh a0, 0x7F4($gp)` — the cursor cell store (section 2) — then, when
  flag != 0 (a1<<16 bnez), w = idx/2 (the same halving chain) and
  func_800461EC sets the bit: byte = lbu 0x5306(base + w//8) where
  base = 0x80010E00 → 0x80016106 + w//8, `v0 = 1 << (w % 8)`,
  `a0 |= v0`, `sb` back. flag == 0 → func_80046218 bare return (cursor
  store only, no bit).
- READER func_80046050(idx, base=0x80010E00) (0x38 bytes): reads the pair
  at 0x80010E0A + idx·4; if BOTH halfwords are 0xFFFF → return 0 (free)
  via func_800460CC; else the halving chain func_80046088/46098 leads to
  func_800460A8: `lbu v0, 0x5306(base + sext16(idx//8))`, `srav v0, v0,
  (idx % 8)`, `andi 1` — the presence bit. So busy = pair ≠ (−1,−1) AND
  bit == 1; a written-but-uncommitted word reads FREE.
- SEARCH MACHINE func_800460D4(idx, base) (0x74 + loop func_80046148):
  the free-run probe. s1 = idx/2, s3 = s1 (remembered); first probe at s1;
  on 0 (free) it walks s0 = D_800ABC24's halfword upward
  (`slt s1` bound, func_80046148 loop) re-probing each word with the
  SAME base; exits on the first non-zero (busy) result. The exit tail
  func_8004617C stores the REMEMBERED index back: `sh s3 → D_800ABC24`.
  D_800ABC24 = the search machine's OWN cursor, exactly 2 reads + 1 write,
  all inside func_800460D4/func_8004617C (name census, g3_jp).

TWO-PHASE COMMIT (INFERRED, labeled): the pair write is invisible (bit 0)
until the commit sets the bit — a reader between the two calls sees the
word as free. The writer fills, the commit publishes. The cmd-2 reset
returns the whole arena to all-free by the same two coordinates
(0xFF pairs + 0x00 bits).

## 2. The ADVANCING cursor — the gate-cell FOURTH-WRITER correction

func_800461A8's opening store `sh $a0, 0x7F4($gp)` = gp(0x800AB9E8) +
0x7F4 = **D_800AC1DC** — the freshener gate cell itself. Pass 131's
writer census matched only lui %hi + sh %lo name pairs and structurally
could not see a gp-relative store; its §3 claim "the freshener NEVER
writes it back — the cursor is a STATIC index (1 = armed), not an
advancing pointer" is CORRECTED:

- The 10-loop func_80045C9C calls func_800461A8(cursor + 2i, 1) each step
  (a0 = s0 = cursor + 2i), so the cursor cell ADVANCES +2 per committed
  word — +20 per orchestrated tick (ten 2-stride steps). The next tick's
  resolver call then starts at the advanced index (word cursor/2 + 10):
  the cell is the ARENA ALLOCATION CURSOR, not a static armed flag.
- The cell's true writer set per module (script section B):

| module | gate/cursor cell | named writers | gp-form writer (the commit twin) |
|---|---|---|---|
| g3_jp | D_800AC1DC (gp+0x7F4) | 3 (arm 0x80042AA4 = 1, resets 0x800448B8/0x80044A58 = 0) | func_800461A8 @0x800461A8 `sh a0, 0x7F4($gp)` |
| g3_eu | D_800ACA2C (gp+0x7F4) | 3 (0x8004270C / 0x80044520 / 0x800446C0) | func_80045E10 @0x80045E10 |
| g3org_jp | D_800B9110 (gp+0x990) | 3 (0x8003FF40 / 0x80041D54 / 0x80041EF4) | func_80043644 @0x80043644 |
| g3org_eu | D_800B9924 (gp+0x990) | 3 (0x8003FB60 / 0x80041974 / 0x80041B14) | func_80043264 @0x80043264 |
| mainmenu_jp | D_800CA2E4 (gp+0xF6C) | **1** (arm 0x800570E4 = 1; NO reset writers anywhere in the corpus) | func_8005A7E8 @0x8005A7E8 |
| mainmenu_eu | D_800CAB28 (gp+0xF68) | 3 (0x80056D14 / 0x80058B28 / 0x80058CC8) | func_8005A418 @0x8005A418 |
| sces_00269 | gate D_8006677C, cursor gp+0x48 | gate: 0 (see below) | func_80025B08 @0x80025B08 `sh a0, 0x48($gp)` |
| slps_00270 | gate D_80066AD4, cursor D_80066370 | gate: 0 (see below) | func_80025AE0 @0x80025AE0 `sh a0, %gp_rel(D_80066370)($gp)` |

- THE PASS-131 "3 sites per module × 8 modules = 24, revision-uniform"
  claim is falsified twice: (a) five modules carry a FOURTH (gp-form)
  writer; (b) mainmenu_jp has NO zero-reset writers at all — exactly TWO
  writers (the orchestrator-analog func_800570CC arm to 1 + the commit
  twin advance; the full-name census finds only 0x8005A260 lh and
  0x800570E4 sh). mainmenu_eu keeps the full 3+1 shape — a real JP/EU
  menu asymmetry.
- THE BOOT DIVERGENCE: boot's fresheners read TWO different cells — the
  ENTRY GATE by name (sces D_8006677C @0x80025580, slps D_80066AD4
  @0x80025558) and the ALLOCATION CURSOR gp-relative (sces gp+0x48
  @0x800255DC/0x800255F0, slps D_80066370 @0x800255B4/0x800255C8). In the
  six game/menu modules both roles collapse onto ONE cell. The boot gate
  cells have ZERO carved writers (0 stores / 1 load each; the sces cell is
  a zero-initialized dlabel blob) — the arm mechanism lives outside the
  carved corpus (code-as-data or loader side): OPEN.
- Module gp anchors derived this window (script section A3): g3_jp
  0x800AB9E8 (pass 131), g3_eu 0x800AC238, g3org_jp 0x800B8780 (via the
  commit twin; the blob re-reads the same cell, lh s0, 0x990($gp)),
  g3org_eu 0x800B8F94, mainmenu_jp 0x800C9378, mainmenu_eu 0x800C9BC0,
  slps_00270 0x80066000 (INFERRED from the disassembler's symbolic
  %gp_rel resolution), sces_00269 NOT derivable (raw offsets only).

## 3. The four commit programs and the write-side cursor D_800AC16C

- THE FRESHENER 10-LOOP (func_80045C20 → func_80045C9C): cursor = lhu
  gp+0x7F4; resolver(cursor) → s2; then i = 0..9: a1/a2 = lh [s2]/lh [s2+2]
  (the resolved record's two halfwords, RE-READ each step), a0 = cursor +
  2i: func_80046020(cursor+2i, hw0, hw1) then func_800461A8(cursor+2i, 1).
  Ten identical pair words stamped into a contiguous 10-word run
  (words cursor/2 .. cursor/2+9), each committed + bit set, cursor ending
  at cursor + 20.
- THE SINGLE-RECORD WRITER func_80045F54 (0x18 bytes): a0 preset by the
  caller; pair write func_80046020(a0, lh[s0], lh[s0+2]) then commit
  func_800461A8(lhu[D_800AC16C], lh[s0+4]) — the index comes from
  D_800AC16C (the WRITE-SIDE cursor) and the flag from the record's THIRD
  halfword (0 = cursor store only, nonzero = bit set). Zero jal callers
  in the g3_jp corpus (call site outside the corpus or code-as-data: OPEN).
- D_800AC16C census (script section D2): exactly 2 writers — 0x80022F1C
  `sh v0` (row func_80022AFC.s) and 0x800405A4 `sh zero` (the reset) —
  plus ~40 readers spread over the walker/lane rows (0x80023384,
  0x80030C84, 0x8003E268, 0x800407xx-0x800413xx ...). The most-read cell
  in the arena neighborhood: the walk-side consumes the write cursor
  everywhere.
- THE CONSUMER func_80045DB8: resolver(s0) → v0; lhu [v0]/lhu [v0+2] → the
  caller's record; a0 = lhu[D_800AC16C]; jal func_800460D4 (the free-run
  probe with the write cursor as the bound); result → [s1+4]; then the
  record's hw2 (`lh [s0+4]`) != 3 gate leads into the countdown family
  (section 4).

## 4. The five-cell cursor family — open 3 CLOSES (g3_jp full census)

The gate/cursor cell is the middle of a five-cell family
(gp+0x7F0 .. gp+0x7F8 in g3_jp); every reference in the module
(script section C — the cells have NO named-form refs, gp-relative only):

| cell | g3_jp addr | role (byte-verified) | refs (stores/loads) |
|---|---|---|---|
| cursor−4 | 0x800AC1D8 (gp+0x7F0) | per-pass counter A | 3 stores (cmd-3 stamp 0x80045B5C `sh zero`; cluster 0x80045E20/0x80045E30) / 1 load (0x80045DFC) |
| cursor−2 | 0x800AC1DA (gp+0x7F2) | per-pass counter B | 3 stores (cmd-3 stamp 0x80045B60 `sh v0(=2)`; cluster 0x80045E60/0x80045E74) / 1 load (0x80045E3C) |
| cursor | 0x800AC1DC (gp+0x7F4) | the arena allocation cursor | 1 store (commit twin) / 2 loads (freshener 0x80045C7C/0x80045C90) |
| cursor+2 | 0x800AC1DE (gp+0x7F6) | the COUNTDOWN cell | 2 stores / 1 load — all func_80045E7C |
| cursor+4 | 0x800AC1E0 (gp+0x7F8) | the RELOAD/toggle cell | 2 stores / 3 loads |

The cluster program (func_80045DB8 → func_80045E20/E2C/E3C/E60/E70 →
func_80045E7C → func_80045EB4): each pass decrements counter A or B
(bgtz → `v0−1` → sh back); when a counter is ≤ 0 it is reloaded from
cursor+4 (or defaults 2/3); then the countdown cursor+2 decrements
(`lhu −1 sh`); at 0 it reloads to 0x3C (= 60) and TOGGLES cursor+4
(nonzero → 0 at func_80045EB4, zero → 1 at 0x80045EA8). A two-speed
per-pass timing machine riding the same five cells the cmd-3 arm stamps
(the stamps = its initial conditions). Revision-uniform: g3_eu carries the
identical shape at 0x800457C4..0x80045B1C (script section C prints every
module).

## 5. The resolver record layout — open 2 CLOSES

- func_80045F88(a0 = the cursor halfword, a1 = 0x80010E00): a0 is HALVED
  then ×4 +0xA → a3 = 0x80010E0A + (cursor/2)·4 — the record pointer is
  the pair word at the cursor's own word index.
- If the pair is (−1,−1) (empty): return a3 = D_80144814 + E06·4 — the
  per-slot cache entry (pass 131's identity confirmed as the SERVE path).
- Else func_80045FE0: `lwl/lwr` the pair word then `swl/swr` into
  D_80144814 + E06·4 (the swl rides D_80144817 = base+3) — the non-empty
  path REFRESHES the cache from the band. The record = ONE pair word
  {hw0, hw1}; the cache = the last non-empty pair served per slot.
- The freshener's 10-loop then re-reads the pair from s2 each step and
  re-commits it into the run: the arena accumulates the CURRENT record
  across a 10-word window per tick (INFERRED: a short per-tick history /
  broadcast; the exact consumer semantics stay open).

## 6. The mainmenu explicit mode-computer args = the PRE-CLEAR E02 —
   open 4 CLOSES (pass 131's "selected mission + 1" inference corrected)

The accessor fleet around the mode computer has a THIRD member pass 131
did not name: the E02 CLEARER.

- g3_jp: func_80045B9C = lh E04 getter, func_80045BAC = lh E02 getter,
  **func_80045BBC = `sh zero → E02`** (0x10 bytes), func_80045BCC = the
  mode computer. mainmenu_jp twins: func_8005A1EC getter /
  func_8005A1FC clearer; mainmenu_eu: func_80059E1C getter /
  func_80059E2C clearer (+ three MORE clearer bodies func_80059BD8/
  80059D08/80059D50 — the menu fleet carries several clearer twins).
- EVERY explicit-arg mode-computer site follows the same idiom
  (script section E, all sites mechanically verified):
  `jal getter` → `sll v0, v0, 16` → `jal clearer` (E02 zeroed; v0
  UNTOUCHED by the clearer's jr-ra) with `sra $sX, $v0, 16` in the delay
  slot → later `jal mode-computer` with `a0 = sX`.
  **a0 = the PRE-CLEAR E02 value carried in v0 across the clearer call.**
  Sites: mainmenu_jp 0x800330FC (func_80035EE4, s4); mainmenu_eu
  0x80028898/0x80028994/0x80028E18 (func_80028844/func_80028940/
  func_80028DD0, s3) + 0x800330FC (func_8003305C — the JP twin body, s4);
  the sixth site per menu is the freshener's a0 = −1 arm (uncalled with
  explicit args).
- Semantics: mode-computer(a0) computes E02 = (a0−1 == 0) ? 1 : 2 — for
  a0 = the old E02 ∈ {1, 2} this is an IDEMPOTENT RESTAMP of the same
  mode; for any other value it CLAMPS to 2. The getter→clear→restamp
  sequence refreshes the mode cell through its own accessor, not a
  "selected mission + 1" argument. Pass 131's INFERRED gloss is
  corrected (its own doc marked it untraced).

## 7. The D_800CFA54 record band — open 5 (writers closed, readers open)

All ten corpus refs sit in row func_80022AFC.s (g3_jp), three writer
blocks + one exporter:

- func_80026304: strcpy(D_800CFA54 + s0, [s2]) — an inline STRING at
  record +0x00 — then D_800CFA60 + s0 (= +0x0C) ← 2, D_800CFA64 + s0
  (= +0x10) ← s4; a stride-0x14 loop over an 8-byte-stride source list
  with a terminator compare.
- func_80026390 (the pass-131 consistency-gate record build): +0x00 ←
  lw [gp+0x80] (the pass-79 reset-string pointer), +0x04 ← sh [gp+0x84],
  +0x0C ← func_80045C10() = lh E06 (the slot), +0x10 ← 0.
- func_80026444: a second strcpy copy + +0x0C ← [list], +0x10 ← [list],
  stride-0x14 over s1 < [sp+0x2C].
- func_800264C0 (the EXPORTER): `sw &D_800CFA54 → [s7]`, `sw s3 (the
  record count) → [fp]` — the band is handed out as a base pointer +
  count. ZERO load-form refs to the band exist in the corpus: the readers
  live behind that handoff (whoever receives s7/fp) — OPEN.
- Field map (stride 0x14): +0x00 inline string, +0x04 halfword, +0x08
  UNWRITTEN by any block (open), +0x0C slot/word, +0x10 word.
- Per-module band-base twins via the `lw x, 0x80($gp)` + `lh x, 0x84($gp)`
  writer signature: g3_jp 0x800CFA54, g3_eu 0x800D02A4 (+0x850),
  g3org_jp 0x800DD708, g3org_eu 0x800DDF1C (+0x814); the menus/boots do
  not carry the signature (their record builds use other cells — open).

## 8. Verified vs inferred; remaining opens

VERIFIED (insn/word level; script exit 0, 183 facts): the arena's two
bands and their sizes; the writer/commit/reader/search programs with
addresses; the commit twins in all eight modules with their cursor
offsets; the full writer sets (named + gp-form); the boot two-cell
divergence; the five-cell family census in all modules; the resolver
layout including the cache refresh; the clearer fleet and all explicit
mode-computer sites; the band's writer blocks + exporter; D_800AC16C and
D_800ABC24's reference sets.

INFERRED (labeled): the two-phase commit semantics; the 10-word run as a
per-tick history/broadcast; the gp anchors for slps/sces (symbolic);
the countdown machine's timing role (per-pass decrement, 60-pass reload).

REMAINING OPENS: (a) who receives the func_800264C0 band handoff (the
band's readers) — and the +0x08 field's writer; (b) the boot gate arm
mechanism (outside the carved corpus); (c) func_80045F54's caller (zero
corpus jals — outside the corpus or code-as-data); (d) the per-module
twins of the search machine's D_800ABC24 and of the reader chain heads;
(e) what the pair words CONTAIN semantically (the hw0/hw1 payload values
— next window can correlate the resolver record with the writer-side
producers); (f) the menus' record-build equivalents (the 0x80/0x84($gp)
signature miss).

## Errata (supersedes pass 131)

- pass 131 §3 "the freshener NEVER writes it back — a STATIC cursor" →
  the commit twin writes the cursor +2 per 10-loop step (+20 per tick);
  the cell is the advancing arena allocation cursor. The three named
  writers stand (arm + two resets).
- pass 131 §5 "3 sites per module × 8 modules = 24 sites, revision-uniform"
  → four writers in g3_jp/g3_eu/g3org_jp/g3org_eu/mainmenu_eu (3 named +
  1 gp-form), TWO in mainmenu_jp (no reset writers at all), and boot's
  gate cells have ZERO carved writers (the boot freshener reads a separate
  entry-gate cell while allocating on a separate cursor cell).
- pass 131 "REMAINING OPENS: ... the gp+0x7F0/0x7F2 cells' full reference
  census" → closed here (section 4: 4 refs each, all gp-relative, plus the
  cursor+2/+4 census).
- pass 131 §1 INFERRED "s3/s4 = the selected mission + 1; their producers
  not traced" → producers traced: s3/s4 = the pre-clear E02 value carried
  across the E02-clearer call; the restamp is idempotent/clamping.
