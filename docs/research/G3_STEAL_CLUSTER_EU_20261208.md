# R1 pass 32 — the steal cluster is dead two-image: the EU twins swept,
# the numerator cell measured at +0x850, and both pass-17 errata are
# region-identical

Date: 2026-12-08 (window cron-20261208-1410, job 540513's twenty-first
fire). Scope: the pass-29 two-image discipline applied to pass 31's
dead cluster; docs only; zero source, YAML, asm or oracle change; zero
renames; zero curated banks.

## The question this pass closes

Pass 31's open (a): **the EU twin sweep of the steal cluster + the
two pass-17 errata.**

**Verdict: the steal machinery is statically dead in BOTH retail
images. The EU twins are instruction-identical modulo a uniform -0x4
code drift (func_80029980/299AC/299B8/299C8 vs JP's
func_80029984/299B0/299BC/299CC) and hold ZERO references of any
static form in g3_eu (name census empty outside the owning row's
endlabels; the raw jal/j/data sweep over all g3_eu rows is empty), so
the EU gp+0xA8 only ever holds 0 and the EU steal path is
unreachable. The EU data cells shift +0x850: the predicate's numerator
cell is D_800ACDE6 (JP D_800AC596 +0x850, pass 26's measured band) and
the record banks are D_800D06E4/D_800D070C (JP D_800CFE94/D_800CFEBC
+0x850) with the guards at D_800D0744.. (JP D_800CFEF4.. +0x850). Both
pass-17 errata are region-identical: the EU entry tests trigger == 0
(the same bnez/bne polarity at 0x80026D74/88) and the EU container
choice keeps the (pool & 1) -> CFE94 alternative (0x80026E6C..84,
v1 = &D_800D070C default, &D_800D06E4 on the bit set).**

## The EU twin map

| chunk | JP | EU | drift | body |
|---|---|---|---|---|
| pan predicate | func_80029984 | func_80029980 | -0x4 | `lh D_800ACDE6; slti v0, -0xA; beqz -> skip; ori a0, 1` — instruction-identical, numerator cell +0x850 |
| getter | func_800299B0 | func_800299AC | -0x4 | `lh 0xA8($gp)` |
| requester | func_800299BC | func_800299B8 | -0x4 | `ori v0, 1; sh 0xA8($gp)` |
| clearer | func_800299CC | func_800299C8 | -0x4 | `sh zero, 0xA8($gp)` |
| binding entry | func_80026D6C | func_80026D68 | -0x4 | trigger polarity identical |
| container choice | func_80026E70 | func_80026E6C | -0x4 | the (pool & 1) select identical |
| steal path | func_8002704C | (the EU walk-twin's steal chunk) | -0x4 region | unreachable both images |

The EU binding-layer row is func_80022B5C.s (the EU orchestrator row)
and the API row is func_800280A0.s — the same two-row split as JP's
func_80022AFC.s / func_800280A4.s.

## The sweep

Machine sweep over every g3_eu row file for (a) the four EU names
outside their own glabel/endlabel lines and (b) the raw encodings
(jal 0x0C00A660/0x0C00A66B/0x0C00A66E/0x0C00A672, the j twins, and the
data words 0x80029980/0x800299AC/0x800299B8/0x800299C8): **zero hits
of every form**. The only name matches are the owning row's own
definition/endlabel artifacts. The EU gp+0xA8's writers are the same
three sh-zero sites as JP (0x80026F44 pre-walk, 0x8002703C post-walk,
the clearer) — the value is 0 forever, the steal chunk unreachable.

## The errata, two-image

1. **Trigger polarity:** the EU entry reads D_800D06E4 (trigger) /
   D_800D06E5 (tag) with the SAME branch shape — `bnez trigger ->
   skip`, `bne tag, -0x80 -> skip` — so the pool-mask bit is
   (trigger == 0 && tag == 0x80) in both regions. Pass 17's "base+0
   != 0" wording was wrong in both.
2. **Container choice:** the EU chunk func_80026E6C defaults v1 to
   &D_800D070C and switches to &D_800D06E4 when (pool & 1) != 0 — the
   same CFE94-wins-the-tie alternative pass 17's pointer list missed.
   The slot-1 sub-record test (`lb 0x2(v1)` + the guard
   D_800D0744) is instruction-identical.

## Evidence table

| Claim | Level | Backing |
|---|---|---|
| the four EU chunks exist and are instruction-identical modulo -0x4 | verified | chunk reads in func_800280A0.s / func_80022B5C.s |
| the EU numerator cell = D_800ACDE6 (+0x850) | verified | the func_80029980 lui/lh pair |
| the EU banks/guards = +0x850 (D_800D06E4/D_800D070C/D_800D0744..) | verified | the EU entry + container-choice chunks |
| zero static references in g3_eu (all forms) | verified | the name + raw sweep over all EU rows |
| the errata are region-identical | verified | the EU entry + func_80026E6C reads |
| the EU steal chunk unreachable | verified | gp+0xA8 writers are sh-zero only (same as JP) |

## What this closes and what it opens

Closed: pass 31's open (a) — the steal cluster is the lane's third
dead cluster TWO-IMAGE, and both pass-17 errata now carry their
region-identical backing (the errata were JP-only reads before this
pass; they are now facts about both retail images).

Opens: (a) pass 30's standing opens — the mode-4 fader machine's
complete decode, the mode-8 delta-chain tail, the audio output path
(the pass-15 executor's volume path is the likely meet); (b) the
driver row's pool-side record layout (func_8002D0B0's tail branches,
the 0x0/0x10 selectors); (c) the gameinfo field semantics at runtime
(the PCSX-Redux trace item); (d) when disc links return, runbook
Phase A/B; the fresh-set request rides every report.
