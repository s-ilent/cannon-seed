# R1 pass 109 — two g3_jp censuses close: func_80045968 is
# zero-referenced across all five channels (pass 106's open upgrades
# to verified-zero), and D_800ABFAC's complete writer set is 38
# stage-handler stores + 1 binner read (pass 105's open)

Advances pass 106's open ("func_80045968 has zero encoded call sites
in the JP link") and pass 105's open (D_800ABFAC's writer set). All
addresses g3_jp; docs only, zero tree change.

## 1. func_80045968 — verified zero-reference

scripts/scan_refs.py g3_jp 0x80045968 (all five channels: jal/j, raw
word, lui+addiu pointer formation, lui+load/store, gp with the module
anchor 0x800AB26C): ZERO hits. The pass-106 open's "zero encoded call
sites" upgrades to zero references of ANY kind — no call, no branch,
no pointer-table entry, no address formation. The index-cell init
(E04 = 0, E06 = -1, E02 = 0, E08 = 0, pass 106's decode) is
unreferenced object code in g3_jp.

## 2. D_800ABFAC — the complete reference census

scan_refs (absolute + gp channels) plus the two-hop composition
check (lui + addiu base + load/store landing exactly on the cell):
39 sites, ALL direct-form (lui at, 0x800A / sh reg, -0x4054(at));
ZERO base-rel compositions; ZERO gp-channel refs (the compiler
addressed the cell absolutely throughout, like D_800ABADC).

- 38 WRITERS, one store each, spread over the work-function region
  (pass 94's stage-handler family): func_80040590 (0x800405B4),
  func_80040628, func_80040830, func_800408E0, func_800409A0,
  func_80040A34, func_80040BB0, func_80040C3C, func_80040C90,
  func_80040D20, func_80040DCC, func_80040E60, func_80040FCC,
  func_8004105C, func_800410B0, func_80041144, func_800411F0,
  func_80041284, func_80041444, func_800414D8, func_8004157C,
  func_80041610, func_800416C8, func_8004175C, func_8004181C,
  func_800418B0, func_80041968, func_80041A08, func_80041C08,
  func_80041CC0, func_80041D0C, func_80041DD8, func_80042054,
  func_80042124, func_80042288, func_800422E8, func_800427A8,
  func_80042858.
- 1 READER: func_80024580 (pass 105's ABE94 stage binner) at
  0x80024598 `lh v1, -0x4054` — the gate compares against 0x20
  (0x800245A0 `ori v0, 0x20`; 0x800245A4 `bne v1, v0`).
- Stored values: small constants via ori (sampled: 0x37 at
  func_80040590's site, 0x21 at func_80040D20's, 0x25 at
  func_800427A8's — the latter matches pass 96's SET5 bank).
- NOTE (minor erratum): the binner's first gate reads **D_800BBA8C**
  (0x80024580 `lui a0, 0x800B` + 0x80024584 `lw a0, 0xBA8C(a0)`;
  compared against -1), not D_800ABA8C as pass 105's gate list
  glossed — one-hex drift in the note, not in the decode. The other
  two gates verify byte-wise: ABFAC == 0x20 and *(gp+0x4C) == 0
  (0x800245AC `lw v0, 0x4C($gp)` with gp = 0x800AB26C).

## 3. Verified vs inferred; opens

VERIFIED: the five-channel zero-reference result for func_80045968;
the 39-site census with the two-hop composition check ruling out
base-rel stores; the writer function list; the binner gate's cell,
constant and comparison; the sampled ori constants.

INFERRED (labeled): the semantic role (per-stage marker/duration
values consumed by the binner's == 0x20 bin gate — the write-only-
elsewhere shape with one gate reader).

OPENS: the EU/org twins of the ABFAC census (each module's own cell
at its own shift); what arms the 38 stage handlers' values into the
binner's bins (the twelve-bin map, pass 105); func_80045968's origin
(a JP-only init the linker kept but no caller reached — same class as
the pre-pass-108 walk question, now settled as truly unreferenced in
the image).
