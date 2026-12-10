# R1 pass 43 — the script-name corpus and the defeat-scene chunk map: all
# 78 JP dispatcher-row script calls decode to NUL-named scripts (the nine
# stage families, SPARKBIT, VICTORY_INIT + SET2..6, DEFEAT_INIT + SET2..6,
# DEAD_END / DEAD_INIT / DEAD_SET2..9 / DEAD_FLASHx2, KUUBO_DIED,
# STAR_MODE0..7); the defeat/dead-end block runs func_80041A50..func_8004293C;
# the exit-guard note's func_80041B98 claim carries an erratum

Date: 2026-12-10 (window cron-202612101410, job 540513's twenty-fifth
fire). Scope: g3_jp dispatcher row func_80033C44.s script-call census +
the TRUE-space string table in asm/g3_jp/nonmatchings/data/
data_80020000.data.s; EU twin spot-checks in func_800338AC.s + its data
row. Docs only; zero source, YAML, asm or oracle change; zero renames;
zero curated banks.

## The question this pass closes

Next-question (c) — **the defeat-scene chunk map (func_80041A50..
func_800426C4 — which script names the defeat/dead-end chains run)**.

**Verdict: the script-name surface is fully named. The dispatcher row
holds 78 call sites of the script-name builder func_80022DE0, each
passing a0 = the address of a NUL-terminated name in the data row
data_80020000 (TRUE-space strings, 454 .asciz entries row-wide), and
all 78 decode. The defeat/dead-end chains run, in chunk order:
SPARKBIT_INIT (func_80041A50), SPARKBIT (func_80041AB0),
SPARKBIT_HAKAI (func_80041B98), VICTORY_INIT (func_80041C08),
VICTORY_SET2..SET6 (func_80041C88/41D0C/41DA0/41E10/41ED0),
DEFEAT_INIT (func_80042054), DEFEAT_SET2..SET6 (func_800420EC/4217C/
4221C/42288/4235C), DEAD_END (func_800423C0), DEAD_INIT
(func_80042414), DEAD_SET2 (func_80042470), DEAD_FLASH/
DEAD_FLASH2 (func_800424EC/42534), DEAD_SET3..SET9 (func_80042594/
42610/426C4/42770/427E0/42858/4293C) — the block is LONGER than the
question's span: the dead-end tail runs to func_8004293C. The
exit-guard note's claim that func_80041B98 calls VICTORY_INIT is an
ERRATUM: func_80041B98 calls SPARKBIT_HAKAI (a0 = D_800211F8) and
func_80041C08 alone calls VICTORY_INIT (a0 = D_80021208).**

## Part 1 — the builder and the string source

func_80022DE0 (launcher row func_80022AFC.s, 0x80022DE0..0x80022E20)
is a DOUBLE STRCAT filename builder:
`strcat(D_800CD3E4, a0); strcat(D_800CD3E4, D_800AB280)` — the buffer
D_800CD3E4 accumulates prefix + name + suffix, so a0 IS the
NUL-terminated name string and the paired suffix cell D_800AB280
completes the filename. Six further sites pass STAGE names from the
AB-page (a0 = D_800AB9BC "HASSHIN", D_800AB9C4 " BUNKI",
D_800AB9CC "DOLDOVA", D_800AB9D4 "CHIJOU", D_800AB9DC "HOUDAI",
D_800AB9E4 "DUCT") — the stage-name surface rides the same builder.
All string bytes were read from the TRUE-space split data row
(asm/g3_jp/nonmatchings/data/data_80020000.data.s); no baseline dump
read is involved (the local baselines/ are the retired woven-era dumps
this window — baseline_audit 8/8 MISMATCH — and woven-space string
reads land 0x390 B off, as caught and discarded mid-pass).

## Part 2 — the corpus (all 78 JP sites, chunk -> name)

Stage-progression scripts (the attract-state handler chunks
func_8004053C..func_800419D0, one call each):
INIT_HASSHIN (func_8004053C, D_80020FDC), HASSHIN (func_800405F0,
the AB-page stage string), HASSHIN2 (func_80040668, D_80020FEC),
HASSHIN3 (func_80040704, D_80020FF8), WARP_CHU (func_80040798,
D_80021004), WARP_AFTER_INIT (func_80040830, D_80021010),
WARP_AFTER (func_800408A8, D_80021020), WARP_AFTER2 (func_80040934,
D_8002102C), KICHI_BEFORE_INIT (func_800409A0, D_80021038),
KICHI_BEFORE (func_800409FC, D_8002104C), KICHIKUN (func_80040A88,
D_8002105C), " BUNKI" (func_80040AD4, stage string), KICHI_FAIL1
(func_80040B64, D_80021068), KICHI_FAIL2 (func_80040C04,
D_80021074), KICHI_HAKAI (func_80040C90, D_80021080), KICHI_SUCS
(func_80040CE8, D_8002108C), KICHI_SUCS2 (func_80040D60,
D_80021098), HAMM_BEFORE_INIT (func_80040DCC, D_800210A4),
HAMM_BEFORE (func_80040E28, D_800210B8), HAMMERHEAD (func_80040EB4,
D_800210C4), HAMM_FAIL1 (func_80040F80, D_800210D0), HAMM_FAIL2
(func_80041024, D_800210DC), HAMM_HAKAI (func_800410B0, D_800210E8),
HAMM_SUCS (func_8004110C, D_800210F4), HAMM_SUCS2 (func_80041184,
D_80021100), DOL_BEFORE_INIT (func_800411F0, D_8002110C), DOL_BEFORE
(func_8004124C, D_8002111C), DOLDOVA (func_800412D8, stage string),
DOL_FAIL1 (func_800413A4, D_80021128), KUUBO_DIED (func_80041444,
D_80021134), DOL_SUCS (func_800414A0, D_80021140), DOL_SUCS2
(func_80041510, D_8002114C), INIT_CHIJOU (func_8004157C,
D_80021158), INIT_CHIJOU2 (func_800415D8, D_80021164), CHIJOU
(func_8004165C, stage string), HOUDAI_BEFORE_INIT (func_800416C8,
D_80021174), HOUDAI_BEFORE (func_80041724, D_80021188), HOUDAI
(func_800417B0, stage string), DUCT_BEFORE_INIT (func_8004181C,
D_80021198), DUCT_BEFORE (func_80041878, D_800211AC), DUCT
(func_80041904, stage string), SPARK_BEFORE_INIT (func_80041968,
D_800211B8), SPARK_BEFORE (func_800419D0, D_800211CC).

Victory/defeat/dead-end block (the question's span):
SPARKBIT_INIT (func_80041A50, D_800211DC), SPARKBIT (func_80041AB0,
D_800211EC), SPARKBIT_HAKAI (func_80041B98, D_800211F8),
VICTORY_INIT (func_80041C08, D_80021208), VICTORY_SET2
(func_80041C88, D_80021218), VICTORY_SET3 (func_80041D0C,
D_80021228), VICTORY_SET4 (func_80041DA0, D_80021238), VICTORY_SET5
(func_80041E10, D_80021248), VICTORY_SET6 (func_80041ED0,
D_80021258), DEFEAT_INIT (func_80042054, D_80021268), DEFEAT_SET2
(func_800420EC, D_80021274), DEFEAT_SET3 (func_8004217C,
D_80021280), DEFEAT_SET4 (func_8004221C, D_8002128C), DEFEAT_SET5
(func_80042288, D_80021298), DEFEAT_SET6 (func_8004235C,
D_800212A4), DEAD_END (func_800423C0, D_800212B0), DEAD_INIT
(func_80042414, D_800212BC), DEAD_SET2 (func_80042470, D_800212C8),
DEAD_FLASH (func_800424EC, D_800212D4), DEAD_FLASH2 (func_80042534,
D_800212E0), DEAD_SET3 (func_80042594, D_800212EC), DEAD_SET4
(func_80042610, D_800212F8), DEAD_SET5 (func_800426C4, D_80021304),
DEAD_SET6 (func_80042770, D_80021310), DEAD_SET7 (func_800427E0,
D_8002131C), DEAD_SET8 (func_80042858, D_80021328), DEAD_SET9
(func_8004293C, D_80021334).

Attract timeline (the exit-gate chunks func_80043930..func_80043EEC):
STAR_MODE0 (func_80043930, D_80021438), STAR_MODE1 (func_80043B5C,
D_80021444), STAR_MODE2 (func_80043BDC, D_80021450), STAR_MODE3
(func_80043C68, D_8002145C), STAR_MODE4 (func_80043CFC, D_80021468),
STAR_MODE5 (func_80043D90, D_80021474), STAR_MODE6 (func_80043E2C,
D_80021480), STAR_MODE7 (func_80043EEC, D_8002148C).

## Part 3 — the defeat-scene chunk map

The block's shape (pass 40's timeline arms + this pass's names): the
scene block enters at func_80041A50 (arm 0x2AC, jal'd from 0x80041950
and 0x80041A38) running SPARKBIT_INIT; the SPARKBIT triple
(INIT/SPARKBIT/HAKAI) bridges the stage lane into the outcome lanes;
VICTORY_INIT opens the victory lane (func_80041C08, pack D_800ABFEC=
0x302, D_800AC494=0, outcome D_800ABFC4=1) and VICTORY_SET2..6 are
its five follow-up chunks (0x30B total per pass 40's func_80041DD8
arm); DEFEAT_INIT opens the defeat lane (func_80042054, pack
D_800ABFEC=0x302, D_800AC2B4=-1, D_800AC494=0, D_800ABFAC=0x38,
outcome 2) with DEFEAT_SET2..6 following (the 0x2C/0xF/0x176 step
arms are func_80042124/func_80042254/func_800422E8 per pass 40);
DEAD_END (func_800423C0, pack D_800AC2B4=-1, D_800ABE94=0xB, outcome
2) opens the dead-end lane and DEAD_INIT + DEAD_SET2..9 + the two
DEAD_FLASH strobes run the longest chain — twelve chunks, 0x30B + 0x176
+ the micro-step arms. The six in-span func_80044AC0 two-channel
selector calls (0x80041A68/0x80041B80/0x80041BF0/0x80041CC0/0x80042124
/0x8004242C) arm the frame-gate/payload cursors for the running
script.

## Part 4 — the erratum

The exit-guard note's section 5 sentence "func_80041B98 and
func_80041C08 both call func_80022DE0(D_80021208 = VICTORY_INIT)" is
WRONG for func_80041B98: the raw pair is
`lui $a0, %hi(D_800211F8); addiu $a0, %lo(D_800211F8); jal
func_80022DE0` at 0x80041BA0..0x80041BA8 — SPARKBIT_HAKAI — followed
by the ori 0x1/0x9/0x2 pack (D_800ABE74=1, D_800ABE94=9,
D_800AC43C=2). func_80041C08's own pair (0x80041C10..0x80041C18,
a0 = D_80021208 = VICTORY_INIT) stands. Pass 40's
"VICTORY_INIT func_80041B98/func_80041C08" grouping inherits the same
erratum. Neither note's conclusions about the OUTCOME packs change —
only the script NAME attached to func_80041B98.

## Part 5 — the EU twins

The EU data row carries the identical corpus at a -0x20 string-block
shift (SPARKBIT_INIT D_800211BC, SPARKBIT_HAKAI D_800211D8,
VICTORY_INIT D_800211E8, DEFEAT_INIT D_80021248, DEAD_END
D_80021290). The EU script-name builder is func_80022E40 (the EU
launcher row's split shifted; JP func_80022DE0's twin), and the EU
dispatcher row func_800338AC.s carries the sites (e.g. EU 0x80041878
sets a0 = D_800211E8 and jals func_80022E40, followed by the SAME
ori 0x302 pack and the D_800AC9EC read). The corpus is two-image
name-identical.

## Consequences

1. Next-question (c) is CLOSED: the defeat/dead-end chains run the
   DEFEAT_INIT/SET2..6 and DEAD_END/DEAD_INIT/DEAD_SET2..9/DEAD_FLASHx2
   scripts, bridged from the stage lane by the SPARKBIT triple, with
   VICTORY_INIT/SET2..6 as the parallel victory lane.
2. Pass 40's STAR_MODE exemplar generalizes: each STAR_MODE chunk
   names its own script (STAR_MODE0..7), so the attract timeline's
   eight modes each load a named stream through the same builder.
3. KUUBO_DIED (func_80041444, D_80021134) is a dedicated
   carrier-destroyed script inside the DOL lane — the stage families
   each carry INIT/BEFORE/FAIL1/FAIL2/HAKAI/SUCS/SUCS2 step names,
   a complete stage-script grammar.
4. Residues: the six in-span selector slot arguments (a1) are
   register-sourced, not immediates — the slot map per chunk is open;
   the suffix cell D_800AB280's runtime content (the filename
   completion) is open; the AB-page stage-name sites' caller context
   (why six chunks call with bare stage names) is open.
