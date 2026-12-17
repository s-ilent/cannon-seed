# R1 pass 107 — the trio's five-channel writer census in g3_jp (three
# NEW stores banked: the boot-time gate clear inside main(), four
# mirror writers beyond the one-line setter, the crt0 gp-pin pair's
# exact address), the gp-anchor bank for all eight modules, and the
# cross-module census: the trio machinery exists in FOUR modules —
# pass 103's "the EU link dropped the walk entirely" is retired

Advances pass 103's last open ("the trio's live-side writer census
across the module set — the pass-99 writer list needs the same
five-channel scan this pass used"). All addresses absolute per module;
docs only, zero tree change.

## 1. The g3_jp five-channel census (scanner: scripts/scan_refs.py)

Targets {D_800AB26C gate, D_800AB274, D_800AB276, D_800AB278,
D_800AB27C, D_800AB2B6, D_800ABADC} scanned in all five channels
(gp-relative, absolute lui+lo compositions, raw words, j/jal). ZERO
raw-word and j/jal refs for every cell (no pointer-table or
function-pointer traffic anywhere). The trio is pure gp-channel data
plus D_800ABADC which the compiler addressed absolutely (offset
+0x970 from gp, in range, but the chosen form is lui+lo).

Writers (complete, 17 stores total):

- gate D_800AB26C (10):
  0x800224E8 sw zero — INSIDE MAIN (func_800224C0, pass 93's boot
  driver): the BOOT-TIME CLEAR. ERRATUM to pass 99 §1 ("boots 0 from
  the image ... with no initializer call"): there IS an initializer
  store, main() clears the gate on the boot path; the image value is
  still 0 so the boot movie decodes from the first tick either way.
  0x80023234 sw a0 (=1) — the setter block's STOP arm (pass 99);
  0x80023250 sw zero — the RESTART arm; 0x80023478 sw s0 (=1) — the
  driver's phase-B executor; 0x800234B0 sw zero — the driver's
  phase-D executor; 0x800235B8 and 0x800235E8 sw zero — the rewind
  machine's two gate-clear arms; 0x80023C4C sw s4 (=1) — the walk's
  phase-A arm; 0x80023C8C sw zero — the walk's phase-C arm.
- D_800AB278 (3): 0x80023254 sw zero (the restart's companion clear,
  pass 99), 0x8002347C sw zero (driver B), 0x80023C50 sw s4 (=1)
  (walk A).
- D_800AB27C (2): 0x800234B4 sw zero (driver D), 0x80023C90 sw v1
  (walk C).
- D_800AB274 countdown (2): 0x8002345C sh v0 (the driver head's
  decrement store), 0x80023660 sh v0 (= 5, the rewind tail's pace
  re-arm, pass 103).
- D_800AB276 countdown (2): 0x800237A0 sh v0 (= 0x32, the walk's
  mode-gate init), 0x80023924 sh v0 (the state-5 WAIT decrement).
- D_800AB2B6 (2): 0x80023CFC sh zero, 0x80023D44 sh v0 (both in the
  walk's row-exit/tail region).
- D_800ABADC mirror (5 — four beyond pass 103's one-line setter):
  0x80026B18 sh zero (inside func_80026B64, the walk-adjacent big
  function — the mirror CLEARED there), 0x80028394 sh a0 (the
  banked one-line setter), 0x80028520 sh v0, 0x8002853C sh v0,
  0x8002854C sh zero (three in the 0x800285xx cluster that follows
  the setter — the rewind machine's sibling arms).
- Readers banked: the six gate decision sites of pass 99 §1 all
  reappear in the scan (0x80022E24, 0x80023174, 0x800231B0,
  0x8003F79C absolute, 0x80042AC4 absolute, 0x800444B4 absolute) plus
  the driver/walk/rewind internal reads; the mirror's readers = the
  dispatcher's two gate checks (0x80027494, 0x8002759C — pass 105's
  D_800ABADC wholesale skip) plus six reads in the 0x800284xx cluster.
- THE GP PIN: the ADDIU channel finds exactly one gp formation:
  0x80047F70 lui gp, 0x800AB26C-hi + 0x80047F74 addiu gp, gp, lo —
  the crt0 gp-pin pair's exact address (pass 93's "crt0-pinned
  GP = 0x800AB26C" now has its byte address).

## 2. The gp-anchor bank (all eight modules)

Each module's baseline contains exactly one `lui gp + addiu gp, gp`
pair (scan over all lui-gp compositions):

| module       | gp base    | pin site    |
|--------------|------------|-------------|
| g3_jp        | 0x800AB26C | 0x80047F70  |
| g3_eu        | 0x800ABAB0 | 0x80047BD8  |
| g3org_jp     | 0x800B7FB4 | 0x8004540C  |
| g3org_eu     | 0x800B87BC | 0x8004502C  |
| mainmenu_jp  | 0x800C8AF4 | 0x8005C5B0  |
| mainmenu_eu  | 0x800C9330 | 0x8005C1E0  |
| sces_00269   | 0x80065FC4 | 0x8002D988  |
| slps_00270   | 0x8006632C | 0x8002DB94  |

(sces/spls anchors match the xref_census docstring's --gp example and
the boot targets' gp-relative convention.)

## 3. The cross-module trio census (gp+0 / +8 / +0xC / +0x10 stores)

- **g3_eu** (trio = gate 0x800ABAB0, countdown 0x800ABAB8, AB278-eu
  0x800ABABC, AB27C-eu 0x800ABAC0): the COMPLETE 16-store writer set
  present, same shape as g3_jp shifted: the boot clear 0x8002250C
  (inside main's EU twin), the stop arm 0x80023294, the restart pair
  0x800232B0/B4, the driver-B pair 0x800234D8/DC, the rewind gate +
  AB27C-eu clears 0x80023510/14, the two rewind tails 0x80023618/48,
  the countdown stores 0x800234BC/0x800236C0, the walk-A pair
  0x80023CAC/CB0, the walk-C pair 0x80023CEC/CF0.
- **g3org_jp** (trio = 0x800B7FB4/B7FBC/B7FC0/B7FC4) and
  **g3org_eu** (0x800B87BC/87C4/87C8/87CC): the same 16-store set
  1:1 (boot clear, stop, restart+AB278, driver-B+AB278, rewind
  gate+AB27C, two rewind tails, two countdown stores, walk-A pair,
  walk-C pair) at their own shifts.
- **mainmenu_jp** (0x800C8AF4) / **mainmenu_eu** (0x800C9330): gp+8 /
  +0xC / +0x10 STORES EXIST but ZERO gp+0 stores — the record-shape
  differs (no gate cell, no boot clear, no stop/restart arms at the
  twin VAs; writers 0x80023B10-18 the triple store block
  {+8 = v0, +0xC = 0, +0x10 = 0}, 0x80023C00/CF4, 0x80024444/50).
  Byte fact banked WITHOUT claiming trio equivalence: mainmenu's
  small-data anchor hosts a different subsystem at the same offsets.
- **sces_00269 / slps_00270**: ZERO stores in all four offsets — the
  boots carry no trio-shaped machinery at all.

## 4. THE ERRATUM: the walk exists in g3_eu, g3org_jp, g3org_eu

pass 103 §4 banked "g3_eu does not carry the walk at all (the EU
link dropped it)" and "the init-signature absence in the other seven
modules" on the probe `(lui s6, 0x8014 + addiu s6, 0x74FC)` — that
probe tested ONLY the g3_jp ROW BASE (D_801474FC), not the walk. The
trio arms are walk-independent evidence, and they EXIST in all three
modules. VERIFIED for g3_eu at instruction level: the trio block
func_80023C18 (0x80023C18..0x80023CBC) is the same five-condition
gate as g3_jp's func_80023BB8 — func_80023448() == 0 (the
func_800233E8 twin), s5 == 0, gp+8 == 0, the AC17C twin
D_800AC9CC >> s2 & 1, the AC59C twin D_800ACDEC == 0 — then the trio
read (gp+0/0xC/0x10) and the phase-A arm (sw s4 → gate + AB278-eu,
j func_80023CF4 = the C arm), plus the mark writes at D_800CDE54 /
D_800CDE34 / D_800CDE44 (the CD5E4/5F4/604 twins; the func_80023BD4
block stores s4 on the s3&2 arm with the s3&4 branch into the trio
block). g3org_jp/g3org_eu carry the same arm shapes at their shifts
(store-pattern verified; block-level verify = open).
CONSEQUENCE: pass 103's dead-code finding stands ONLY for g3_jp's
link (the five-channel zero-ref scan was g3_jp-scoped); whether the
EU/org walks are live (referenced) is the follow-up — the same
five-channel entry-scan must run per module against each module's own
walk entry (the entries sit unlabeled after the func_80023xxx
epilogues: g3_eu's trio block ends 0x80023CBC; g3org_jp's walk-A pair
at 0x80024628).

## 5. Verified vs inferred; opens

VERIFIED: every store site with its address, opcode class and value
gloss in g3_jp (17 stores) and the three twin modules (16 each); the
zero-word/jal channel result for all seven trio cells; the mirror's
five writers; the gp-pin pair's address; the one-lui-gp-per-module
anchor table; g3_eu's walk trio block instruction-level (the five
conditions and the EU mark cells).

INFERRED (labeled): the boot-clear reading of main()'s sw zero (the
store's position inside func_800224C0's body; the cell boots 0
either way); the phase labels carried from passes 99/103.

OPENS: liveness of the EU/org walks (the per-module entry scans);
the walk row-base twins per module (g3_eu's D_801474FC-equivalent,
the org rows); mainmenu's gp+8/0xC/0x10 record identity; the
g3org_jp/g3org_eu trio blocks at instruction level; the mirror's
0x80026B18 and 0x800285xx writer contexts (which functions contain
them); the countdown/mirror boot values per module; whether the EU
image's gate boot value is also in-image (the pass 99 image-value
check was g3_jp).
