# R1 pass 61 — the display-command queues' consumer chain closes: the
# D_800ABC14 bump array is ONE 200-entry region split into a 100 x
# 6-byte SPRITE queue (base D_8014419C, counter D_800ABA04 = 0x798(gp))
# and a 10 x 8-byte TEXT queue (base D_801443F4 = sprite base + 0x258,
# packets {u32 text ptr, x, y}, counter D_800ABA06 = 0x79A(gp)); the
# reset site is func_800444DC gated by func_800444B0's "word at gp+0
# != 0" test, called per mode-dispatch iteration at 0x80042CA8 (the
# mode-dispatch loop's per-iteration block, pass 58); the consumer is
# the per-tick driver func_80022FE4 itself: func_80046304's arms push,
# then func_8002E894 resolves each sprite packet through func_8002F3D4
# (the sprite-table lookup) into the 0x28-stride staging records at
# D_80142A24 (count published to D_800ABAC4, the mode-2 arm adjusts
# param by +/-0x12 behind func_80025944(1)), then the five render
# helpers over the per-active-buffer context D_8016AF20[D_800ABA94 =
# GsGetActiveBuff()]: func_8002F200, func_8002F660 (the TEXT consumer:
# per packet jal func_800251EC(text, x, y, ctx, 12)), func_8002EF14
# (GsSortSprite per staged record, key = record+0x24), func_800232D0,
# func_8002EF84 (the fixed id-0x700 sprite)

Date: 2026-12-12 (window cron-202612122210, job 540513's thirty-first
fire, third item). Scope: g3_jp the two display-command queues (bases
D_8014419C/D_801443F4, bumps D_800ABC14/ABC1C, counters 0x798/0x79A
($gp)), the pushers func_80044614/462C/465C and func_800446AC with
their overflow printfs D_800214B8/D_800214D0, the getters
func_80044690/4469C/4471C/44728, the reset func_800444DC and its gate
func_800444B0 over D_800AB26C (gp+0), the consumers func_8002E894 and
func_8002F660, the renderer func_8002EF14, the sprite resolver
func_8002F3D4, the text renderer func_800251EC (identity only), the
driver func_80022FE4's full call order, the staging buffer
D_80142A24, the active-buffer selector D_800ABA94 (GsGetActiveBuff),
and the per-buffer context bank D_8016AF20.
Docs only; zero source, YAML, asm or oracle change; zero renames.

## The question this pass closes

Pass 57's next-question (5) / fire 30's Next (3): **the
display-command queue's CONSUMER (who drains the D_800ABC14 bump
stream per frame — the render-side tie for the whole band; the
D_800ABA04 counter's reset site)**.

## 1. The two queues and their plumbing

The pushers (pass 57's func_80044614 and the text pusher found here)
write into ONE data region: the sprite queue's base **D_8014419C** and
the text queue's base **D_801443F4 = D_8014419C + 100 * 6** — a
contiguous 200-entry command arena. Exact cells:

| queue | base | bump ptr | counter | packet | cap | overflow printf |
|---|---|---|---|---|---|---|
| sprite | D_8014419C | D_800ABC14 | D_800ABA04 = 0x798($gp) | 6B {sh id, sh y, sh param} | 0x64 = 100 | D_800214B8 |
| text | D_801443F4 | D_800ABC1C | D_800ABA06 = 0x79A($gp) | 8B {sw text ptr, sh x, sh y} | 0xA = 10 | D_800214D0 |

- Sprite push func_80044614/462C/465C: the negative-id clamp (a0 < 0
  -> a3 = 0), the counter overflow test (>= 0x64 -> printf, no push),
  the sh/sh/sh packet write, bump += 6. The whole 0x80046xxx band's
  display arms push here (pass 57's matched-C helpers included —
  46 jal sites censused across func_80046C30.s/func_80044B4C.s/
  func_80046A28.s).
- Text push **func_800446AC** (0x20 frame): `beqz a0 -> return` (a
  NULL text pointer pushes nothing), counter >= 0xA -> printf
  (D_800214D0), else `sw a0 -> +0` (the text pointer), `sh a1 -> +4`,
  `sh a2 -> +6`, bump += 8. **Its ONLY caller is 0x800468EC** (the
  func_800467A8/46830 timid-switch band — the name/trait text of
  pass 57's full-row type-0 arm; the text queue is that arm's string
  channel).
- Getters (the consumer's API): func_80044690 (sprite count),
  func_8004469C (sprite base), func_8004471C (text count),
  func_80044728 (text base) — four `jr ra` getters.

## 2. The reset site

**func_800444DC**: `sh 0 -> 0x798($gp)`, `D_800ABC14 = D_8014419C`,
`sh 0 -> 0x79A($gp)`, `D_800ABC1C = D_801443F4` — BOTH counters
zeroed and BOTH bump pointers reset to their bases. Gated by
**func_800444B0**: `lw D_800AB26C` (the word at $gp+0x0); nonzero ->
func_800444DC. The caller: **0x80042CA8 inside the mode-dispatch loop
func_80042C90's per-iteration block** (pass 58's 10-call block: the
record FILL func_80044294, then func_800444B0, then the snapshot
publisher func_80044514) — the flush runs at the START of each
mode-dispatch iteration, before the arms push again. D_800AB26C (the
gp+0 flush-request cell) is written by the launcher row (sw a0 at
0x80023234, sw zero at 0x80023250) and also read by the orchestrator
(0x80042AC0) and 0x8003F79C; the queues are therefore drained either
by this conditional flush or overwritten per staging call — the
staging consumer never leaves stale packets visible (section 3).

## 3. The consumer: the driver func_80022FE4 in full

func_80022FE4 (jal'd per tick from the results band's caller chain —
pass 57's driver) is itself the drain; its full call order:

1. **jal func_80046304** (0x80022FEC) — the system_mode arms push
   into both queues (pass 57's whole band is the producer side).
2. **jal func_8002DFD8(ABAB4, ABABC)** — the two-cell side handler.
3. **jal func_8002E894** (0x8002300C) — THE SPRITE-QUEUE CONSUMER:
   s6 = jal func_80044690 (count), s2 = jal func_8004469C (base);
   per packet (stride 6): `lh id`, jal **func_8002F3D4(id, sp+0x10)**
   (pass 47's sprite-table resolver; -1 -> skip the packet), copy the
   9-word (0x24-byte) sprite descriptor into the staging record at
   **D_80142A24** (stride 0x28), then `y -> +0x24`, `param -> +0x26`;
   **the mode-2 special**: when `lbu AC044 == 2` (pass 59's
   SLAVE_WINDOW_MGR key), jal func_80025944(1) and if it returns 1
   the param cell is FLIPPED by +/-0x12 (negative -> +18, else -18);
   returns s5 = THE STAGED COUNT.
4. The count -> **D_800ABAC4** (published).
5. **jal func_8002F200(record)** — record = D_8016AF20 +
   D_800ABA94*0x14 (section 4).
6. **jal func_8002F660(record)** — THE TEXT-QUEUE CONSUMER: count =
   jal func_8004471C, base = jal func_80044728; per packet (stride 8):
   `lw text ptr -> a0`, `lh +4 -> a1` (x), `lh +6 -> a2` (y), a3 =
   the record, sp+0x10 = 0xC; jal **func_800251EC(text, x, y, record,
   12)** — the text renderer (pass 47's HUD queue draw call; identity
   recorded, not re-decoded here).
7. **jal func_8002EF14(record, D_800ABAC4)** — THE SPRITE RENDERER:
   per staged record i < count: `a2 = lw 0x24(record)` (the y cell as
   the sort key), **jal GsSortSprite(record, a1 = the record's
   context)** — the direct OT edge pass 47's atlas identified.
8. **jal func_800232D0(record)**, then **jal func_8002EF84(record)**
   — the latter re-resolves the FIXED id **0x700** through
   func_8002F3D4 and stages/draws it (the mode-independent fixed
   sprite the band always draws).

## 4. The render context and the active-buffer selector

D_800ABA94 has exactly ONE writer: **func_80022F24** (0x80022F40,
right after GsSetRefView2(D_800CC5C4)): **D_800ABA94 =
GsGetActiveBuff()** — the active double-buffer index. The five render
helpers all receive **D_8016AF20 + ABA94 * 0x14** — a per-ACTIVE-
BUFFER context record (stride 0x14, two entries): the OT bank the
commands sort into. So the drain is fully frame-coherent: the arms
push during the mode-dispatch iteration, the driver stages and sorts
into the active buffer's context the same tick, and the next
iteration's conditional flush (section 2) resets the bump pointers
when the gp+0 cell requests it.

## 5. Verified vs inferred

Verified (instruction-level): both bases' addresses and the +100*6
adjacency; both counters' gp offsets and every lh/sh site; the
pushers' full bodies incl. both overflow printfs; the four getters;
the reset's four stores and the gate's gp+0 test; func_800444B0's
call site at 0x80042CA8 (pass 58's block position); the driver's
eight-call order with every argument shape; the consumer loops'
strides (6/8/0x28), the resolver's -1 skip, the 0x24-byte descriptor
copy, the mode-2 +0x12 flip behind func_80025944(1), the text
renderer's argument shape (text, x, y, record, 12), the GsSortSprite
edge with the +0x24 key; D_800ABA94's single writer =
GsGetActiveBuff() after GsSetRefView2; the 0x14-stride context
arithmetic; func_800446AC's single caller 0x800468EC; the raw
jal-word sweep over all queue plumbing (the getters/reset/pushers'
only references are the ones listed).

Inferred (flagged): the "render context" label for the 0x14-byte
record (the helpers' argument identity is verified; its full field
map — the OT pointer position especially — is not decoded here);
the text renderer func_800251EC's internals (identity and call shape
verified; body not re-decoded); the gp+0 cell's full semantics (the
writer/reader sites are verified; which launcher event sets the
flush request is not traced); the mode-2 param flip's screen meaning
(the byte behavior is verified; "bounce" is inference).

## 6. Next specific questions

1. The render-context record's field map (D_8016AF20[ABA94], 0x14
   bytes — the OT pointer's position and the other three helpers'
   roles: func_8002F200/232D0/2EF84's bodies).
2. func_8002F3D4's sprite table (pass 47's GsSPRITE staging re-read:
   the id space 0x700/0x41/0x14/0x17/0x4B/0x3B0-0x3F0/0x188...
   -> the table's layout and the -1 gaps).
3. func_800251EC's body (the text renderer — glyph walk, the 0xC
   argument's meaning; pairs with the pass-47 HUD note).
4. The gp+0 flush-request cell's writers (0x80023234's sw a0 — which
   launcher event).
5. The EU twin sweep (standing): the queue pair, the driver order
   and the staging buffer at the EU VAs.
6. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
