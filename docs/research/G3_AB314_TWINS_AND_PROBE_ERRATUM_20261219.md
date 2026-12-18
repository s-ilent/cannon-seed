# R1 pass 112 — the AB314 twins: the jogcon gate is dead by construction in ALL FOUR game modules; the census's fifth (boot) caller banks; the pass-110 probe gloss takes its erratum (the probe body was pass 72's all along); the unrooted chain closes in all four modules

Advances pass 111's OPENS (the AB314 twins in g3_eu/g3org, their dispatcher
arms' live-ness; whether func_8002FFB8's chain has a live path in another
module) and pass 110's OPENS (the 0x8002A8AC probe's full body). Docs only,
zero tree change. All addresses byte-verified against the true baselines
8/8 MATCH at window open.

## 1. The twin cell map — gp+0xA8 in every module

The jogcon flag is the census estate's gp+0xA8 cell in every module. With
pass 107's gp-anchor bank (each module's single `lui gp/addiu gp` pair):

| module   | gp base    | cell        | inside dlabel (offset)      |
|----------|------------|-------------|-----------------------------|
| g3_jp    | 0x800AB26C | D_800AB314  | D_800AB30C (+8)             |
| g3_eu    | 0x800ABAB0 | 0x800ABB58  | D_800ABB50 (+8)             |
| g3org_jp | 0x800B7FB4 | 0x800B805C  | D_800B8054 (+8)             |
| g3org_eu | 0x800B87BC | 0x800B8864  | D_800B885C (+8)             |

In all four modules the cell sits at +8 inside the dispatcher-toggle
estate dlabel (g3_jp's D_800AB30C = the toggle array pass 111 §3 already
names). The four glabel scans below read `0xA8($gp)` and nothing else in
the estate: exactly six references per module (three census + three
accessor), the same six-site shape pass 111 banked for g3_jp.

## 2. The accessor trios (byte-identical shapes)

Getter `lh 0xA8(gp); jr ra` / setter `ori v0,1; sh 0xA8(gp); jr ra` /
clearer `sh zero, 0xA8(gp); jr ra`:

| module   | getter     | setter     | clearer    |
|----------|------------|------------|------------|
| g3_jp    | 0x800299B0 | 0x800299BC | 0x800299CC |
| g3_eu    | 0x800299AC | 0x800299B8 | 0x800299C8 |
| g3org_jp | 0x8002A658 | 0x8002A664 | 0x8002A674 |
| g3org_eu | 0x8002A60C | 0x8002A618 | 0x8002A628 |

(The setter addresses are the FUNCTION starts; the `sh` is at +4 in each,
which is why the g3_jp sites read 99B0/99C0/99CC and the g3_eu ones
99AC/99BC/99C8.) Getter and clearer remain zero-referenced in all four
modules (pass 111's dead-accessor finding generalizes).

## 3. The arming blocks — same construction, different carve

The id-17 conditional arming (option dispatcher with a0=0x11; if ==1 then
the setter; then the id-2 query) exists in all four modules:

- g3_jp: words at 0x800227A4 (jal func_80025944, delay `ori a0,0x11`),
  0x800227B0 `bne v0,s1,+3`, setter call word 0x0C00A66F at 0x800227B8,
  id-2 query at 0x800227C0 — inside the research-established
  func_8002278C band, DATA-carved (the words live under the D_80022288
  data labels; pass 85/111's function reading stands byte-wise).
- g3_eu: words at 0x80022804 (jal func_80025920 = the EU dispatcher twin,
  delay `ori a0,0x11`), 0x80022810 `bne v0,s1,+3`, setter call word
  0x0C00A66E at 0x80022818, id-2 at 0x80022820 — DATA-carved under the
  D_80022800 label, same shape word-for-word (shift -0x18 vs JP here,
  unlike the census's -4).
- g3org_jp: CODE-carved as its own function func_80023100
  (0x80023100..0x80023134): `jal func_80031244` (delay sw s0) then
  `jal func_800265EC` (delay `ori a0,0x11`) at 0x80023118,
  `bne v0,s1,func_80023134`, setter `jal func_8002A664` at 0x8002312C;
  the id-2/id-0xF queries follow as func_80023134.
- g3org_eu: CODE-carved as func_80023118 (0x80023118..0x8002314C):
  `jal func_80030E64`, `jal func_80026580` (delay `ori a0,0x11`) at
  0x80023130, `bne v0,s1,func_8002314C`, setter `jal func_8002A618` at
  0x80023144; func_8002314C = the id-2/id-0xF queries.

Arming callers (the boot flow):

- g3org_eu: main IS code-carved — func_80022E2C (0x80022E2C..0x80022F78)
  calls the arming at 0x80022F1C (`jal func_80023118`), between
  func_8002E488 and func_800306A8(1), and then registers the walk
  (`lui a0,0x8002/addiu a0,D_80024100 + jal VSyncCallback` at
  0x80022F2C/34 — pass 108's banked site) and runs the boot probe
  (func_8002B4FC(sp+0x20, 2) at 0x80022F3C-40; failure arm = printf +
  StopCallback + func_800279A8 + exit, success arm = the func_80022F78
  shutdown/LoadExec body).
- g3org_jp: main's flow is DATA-carved; the caller word 0x0C008C40 at
  0x80022F04 (`jal func_80023100`) sits in the same-shaped sequence:
  walk registration at 0x80022F14-1C (a0 = 0x800240E8, jal 0x80047B44 —
  pass 108's banked site, word-verified here), probe
  func_8002B554(sp+0x20, 2) at 0x80022F24-28, halt arm printing the
  0x80020070 row = "file not found\n" (byte-verified in org_jp's rodata,
  same string as JP's).
- g3_jp/g3_eu: the arming sits inside main's embedded boot body (pass
  111's 0x800227B8 caller reading; EU's setter call word verified here).

Context corroboration: the org boots probe with id 2 (=\GOURB\G3ORG.STR;1
per pass 72's stream table) where g3_jp's main probes id 0
(=\MISSION.STR;1) — the org builds boot the org attract stream, as the
module split implies.

## 4. The census heads — FIVE callers per module (the boot caller is new)

Census head per module (fingerprint: the `sw zero, 0x94($gp)` head store):

| module   | head       | walk call  | pad-region | mode-2 poll | unrooted chain | boot call |
|----------|------------|------------|------------|-------------|----------------|-----------|
| g3_jp    | 0x80026D6C | 0x800237A4 | 0x80026770 | 0x8002FF54 (func_8002FF48) | 0x8002FFC0 (func_8002FFB8) | 0x80022A04 |
| g3_eu    | 0x80026D68 | 0x80023804 | 0x8002674C | 0x8002FBE4 (func_8002FBD8) | 0x8002FC50 (func_8002FC48) | 0x80022A64 |
| g3org_jp | 0x80027A14 | 0x80024180 | 0x80027418 | 0x80030D4C (func_80030D40) | 0x80030DB8 (func_80030DB0) | 0x80023378 |
| g3org_eu | 0x800279C8 | 0x80024198 | 0x800273AC | 0x80030994 (func_80030988) | 0x80030A00 (func_800309F8) | 0x80023390 |

The boot caller is NEW (earlier passes banked walk/poll/chain only): the
boot flow calls the census once at boot — JP word 0x0C009B5B at 0x80022A04,
EU word 0x0C009B5A at 0x80022A64 (both under the D_80022800 data label),
org_jp `jal func_80027A14` at 0x80023378 (inside func_80023360), org_eu at
0x80023390 (inside func_80023378). In the JP/EU boot bands the census call
sits AFTER the arming in address order, and in the orgs the arming
function is called from main before the census-call function runs — so in
every module the FIRST census call already happens after the boot arming,
and its zero-at-join destroys the flag on that first run.

## 5. Dead by construction — verified per module

The pass-111 g3_jp dataflow generalizes byte-wise:

- g3_eu: join = func_80026F44 (`sh zero, 0xA8(gp)`), reached by
  func_80026F14's `bnez`/`beqz` pair and its fall-through; all three
  inbound edges are census-internal (no external refs to
  func_80026F44/F48/F4C/F68 anywhere in the g3_eu tree). The mapper loop
  head func_80026F68 has exactly one more inbound — the back-edge at
  0x80027008 (`slti a1,4`). Post-loop check at 0x80027010
  (`lh v1, 0xA8(gp)`): ==1 reads slot-0 type D_8016536E; ==8 branches to
  the clone arm func_80027048; ==0 exits; else clears at 0x8002703C. The
  only value-1 writer is the boot setter.
- g3org_jp: join = alabel func_80027BF0 (0x80027BF0), loop head
  0x80027C14, back-edge 0x80027CB4, check 0x80027CBC, slot-0 type cell
  D_80172EF6, clone arm func_80027CF4, clear 0x80027CE8. Zero external
  references to the join/setup/head labels outside func_800260F8.s.
- g3org_eu: join = func_80027BA4, setup 0x80027BA8/BAC, head 0x80027BC8,
  check 0x80027C70, type cell D_80172FE6, clone arm func_80027CA8, clear
  0x80027C9C. Zero external references outside func_800250FC.s.
- g3_jp: pass 111 §1 (unchanged).

CONSEQUENCE: the jogcon re-arm is dead by construction in ALL FOUR game
modules — the boot arming cannot survive to the post-loop check anywhere.

## 6. The clone-arm twins (source-cell tuples)

Each ==8 arm reads five halfword cells, one pointer cell, and zeroes one
destination cell (the slot-0 -> slot-3 config clone):

| module   | lhu sources                              | pointer cell  | zeroed cell |
|----------|------------------------------------------|---------------|-------------|
| g3_jp    | 0x80165226/28/2C/30/34                   | *(0x800CFF20) | 0x80165304  |
| g3_eu    | 0x80165352/54/58/5C/60                   | *(0x800D0770) | 0x80165430  |
| g3org_jp | 0x80172EDA/DC/E0/E4/E8                   | *(0x800DDBD4) | 0x80172FB8  |
| g3org_eu | 0x80172FCA/CC/D0/D4/D8                   | *(0x800DE3E8) | 0x801730A8  |

All four arms continue with `ori v0,8` into the same clone body shape.

## 7. The unrooted chain closes in all four modules

func_8002FFB8's twins each have ZERO inbound references of any channel:

| module   | mode-2 poll twin | unrooted chain twin | chain inbound |
|----------|------------------|---------------------|---------------|
| g3_jp    | func_8002FF48 (live) | func_8002FFB8   | 0 (pass 111)  |
| g3_eu    | func_8002FBD8       | func_8002FC48   | 0             |
| g3org_jp | func_80030D40       | func_80030DB0   | 0             |
| g3org_eu | func_80030988       | func_800309F8   | 0             |

(The chain bodies each jal the census internally — that is an outbound
edge and does not root them.) Pass 111's cross-module question closes:
the richer result switch is unreferenced object code in EVERY module.

## 8. ERRATUM to pass 110 §4 — the probe gloss retires; the probe body was pass 72's

Pass 110 §4's erratum fixed the probe ADDRESS correctly (0x8002A8AC, not
0x8002AAAC) but appended a wrong identity gloss: "a sound-estate pointer
load *(0x800BBB7C) + halfword accumulators — the probe's full decode
stays open". Byte truth at 0x8002A8AC: `addiu sp,sp,-0xA8` + the ra/s4-s0
saves + `sltiu v0, a1, 0xA` + the id>=10 failure arm (printf D_800209A0 +
func_8002B224(buf,0,0) + return 0) — EXACTLY pass 72's stream-record
resolver decode. There is no sound-estate load at the probe head.

The "full body" open was therefore already CLOSED by pass 72 (the probe =
a 10-entry x 0x4C stream-record resolver; the record table at
D_80076D84; the wired boot id; the \DRAGOON\BRIEFN.STR;1 boot movie).
The gloss's 0x800BBB7C: zero references anywhere in the g3_jp tree
(code OR data); the address is covered by the D_800ABFFC sound-estate
data blob but is not a referenced cell. Retire the gloss; keep the
address erratum; the open itself closes by reference to pass 72.

## 9. Verified vs inferred; opens

VERIFIED (byte/instruction-level, true baselines 8/8 MATCH): the four
cells at gp+0xA8 and their toggle-estate dlabel membership (§1); the four
accessor trios' shapes (§2); the four arming blocks incl. the raw-word
decodes where data-carved (§3); the org arming callers and org main-flow
context incl. pass 108's walk-registration corroboration (§3); the four
census heads and their five callers each, incl. the boot caller words
(§4); the three new modules' join-dominance + zero-external-edge scans
(§5); the four clone-arm tuples (§6); the three unrooted twins' zero
inbound (§7); the probe head bytes and the 0x800BBB7C zero-reference
(§8).

INFERRED (labeled): the boot-order reading (arming before first census
run) from address order in linear boot bands — the org call graph makes
it explicit, the JP/EU data-carved bands support it at address level
only; the option-17 = jogcon gloss stays pass 111's intent reading.

OPENS: the four readers' arm-level mask maps (pass 111 §3, next pass);
func_80025944's id vocabulary (fire-45 Next (2), now with four module
twins to cross-check: 0x80025944/0x80025920/0x800265EC/0x80026580);
the EU/org guard-counter increment sites (pass 110); the trampoline
double-pump question (pass 110); the org arming prologues' first calls
(func_80031244/func_80030E64 — identity open); the five lhu source
tuples' cell semantics (the slot-0 config fields the clone would copy).
