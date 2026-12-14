# R1 pass 76 — the TEXT-queue consumer chain closed: func_8004471C/
# 80044728 = the count/base getters (lh 0x79A(gp); &D_801443F4), the
# driver's helper sequence calls func_8002F660 (ONE caller,
# 0x80023058) which walks the pass-61 8-byte packets
# {u32 text ptr, x half, y half} and draws each through the CENTERED
# string draw func_800251EC at pitch 0xC — pass 74's
# "script-record-string pointer" reading CORRECTED (s0 = s2+6 is the
# packet's y-halfword address, the string pointer is packet+0x0, and
# the strings are the pass-61 TEXT queue's — the timid-switch band's
# pusher func_800446AC fills them, not the script system); the EU twin
# map is instruction-identical (func_80044384/80044390/8002F430/
# 8002F474, base D_80144CDC = +0x8E8, the SAME gp+0x79A count cell);
# and pass 74's zero-caller census closes byte-proved: the JP
# left-aligned draw func_8002515C has ZERO callers repo-wide (no named
# ref, no raw jal 0x0C009457), the EU left draw func_80025138 likewise,
# while each region's centered draw has EXACTLY ONE caller (the TEXT
# consumer loop) — plus the ROM glyph tables' 0x900 spacing = 64 x 0x24
# (the GsSPRITE stride) arithmetic

Date: 2026-12-14 (window cron-202612142210, job 540513, second item).
Scope: g3_jp func_8004471C/func_80044728 (the pass-74 Next (2)
helpers), func_8002F660/func_8002F6A4 (the TEXT consumer and its
packet loop), the driver-band call site 0x80023058, the JP raw-jal
censuses for func_8002515C/func_800251EC, the EU twins in
func_80022B5C.s (func_800250E4/80025138/80025178/800251A4/800251C8/
8002522C) and func_8002A2CC.s (func_8002F430/8002F474/8002F4A4) and
func_800338AC.s (func_80044384/80044390/80044144's reset), and the
pass-74 Next (5) censuses. Docs only; zero source, YAML, asm or
oracle change; zero renames.

## 1. The two helpers (pass 74 Next (2))

- func_8004471C (0x8 bytes): `lh $v0, 0x79A($gp); jr ra` — returns the
  TEXT queue COUNT. 0x79A(gp) = D_800ABA06, exactly pass 61's TEXT
  counter cell.
- func_80044728 (0x10 bytes): `return &D_801443F4` — the TEXT queue
  BASE, exactly pass 61's 10 x 8-byte TEXT queue (sprite base + 0x258).

Both are named getters, not logic — the "helpers" question closes as
accessors for the pass-61 queue.

## 2. The consumer (func_8002F660 + func_8002F6A4)

func_8002F660(a0 = ctx):
- s4 = a0 (the ctx passed through — the ONLY use of the argument);
- s3 = func_8004471C() (the count), s2 = func_80044728() (the base);
- `blez s3` skips when the queue is empty;
- s5 = 0xC (the pitch), s0 = s2 + 6 (the y-halfword address of packet
  0), s1 = 0.

func_8002F6A4 (the loop body):
- `lh a1, -0x2(s0)` = packet+0x4 (x), `lh a2, 0x0(s0)` = packet+0x6
  (y), `lw a0, 0x0(s2)` = packet+0x0 (the text pointer);
- `jal func_800251EC` with a3 = s4 (the ctx) and the stack slot =
  s5 (pitch 12);
- s0 += 8, s2 += 8, s1++ — loop while s1 < s3.

So the draw is func_800251EC(text, x, y, ctx, 12) per packet — pass
61's description confirmed at instruction level, and the packet shape
{text ptr, x half, y half} matches pass 61's 8-byte TEXT queue
exactly.

CORRECTION (banked against pass 74 §7's closing sentence): pass 74
called s0 = s2+6 "a script-record-string pointer — the briefing text
path". The instruction facts: s0 = s2+6 is the ADDRESS of the packet's
y halfword; the string pointer is packet+0x0 (lw 0x0(s2)); the packets
are the pass-61 TEXT queue's — filled by func_800446AC (its only
caller = 0x800468EC in the timid-switch band, the full-row type-0
arm's string channel). The movie band's centered text is the TEXT
queue's draw path; the script-record channel is a separate system.

## 3. The caller (the driver's helper sequence)

func_8002F660 has exactly ONE caller: `jal func_8002F660` at
0x80023058 (asm/g3_jp/nonmatchings/func_80022AFC.s line 431). The
site sits in the per-tick driver's render-helper sequence between the
func_8002F200 (0x80023038) and func_8002EF14 (0x8002307C) calls, with
a0 = D_8016AF20[GsGetActiveBuff()] built by the (idx*5)<<2 =
idx*0x14 stride arithmetic — pass 64's 0x14-stride context records.
Pass 61's five-helper list is confirmed with the TEXT consumer in
place.

## 4. The zero-caller census (pass 74 Next (5), byte-proved)

Method: named-reference grep (zero hits for both draws) + raw-jal
census over every target's asm (the .s word column is little-endian
bytes — the banked parse lesson; the jal words are the byte patterns
below):

- JP func_8002515C (left-aligned, 0x8002515C): jal word 0x0C009457 =
  bytes `5794000C` — ZERO hits repo-wide. Zero callers CONFIRMED.
- JP func_800251EC (centered): one caller, func_8002F6A4 at 0x8002F6C0
  (bytes `7B94000C`) — the pass-74 statement stands.
- EU func_80025138/func_80025178 (the left-aligned twin, prologue +
  loop in func_80022B5C.s): jal word 0x0C00944E = bytes `4E94000C` —
  ZERO hits. The EU left draw is equally dead.
- EU func_800251C8 (the centered twin): ONE caller — the EU movie
  carve's consumer loop at 0x8002F490 (bytes `7294000C`).

So the left/centered pair's census is region-symmetric: left = dead in
both regions (a vestigial sibling of the centered draw — same body
minus the strlen/centering prologue), centered = exactly one caller
per region (the TEXT consumer).

## 5. The EU twin map (instruction-identical)

- count getter func_80044384 = `lh $v0, 0x79A($gp)` — the SAME gp
  offset 0x79A in both regions (the EU count cell is the EU gp's
  +0x79A); one caller (0x8002F450).
- base getter func_80044390 = `return &D_80144CDC` — the EU TEXT
  queue base, JP D_801443F4 + 0x8E8 (the non-uniform drift class of
  the TIM record/strip trio); its ONE caller is the EU consumer
  (0x8002F458).
- The EU reset site func_80044144 zeroes 0x798(gp)/0x79A(gp) and
  publishes the bases D_80144A84 (sprite, +0x8E8) / D_80144CDC (text,
  +0x8E8) into D_800AC458/D_800AC460 — the EU twin of JP's reset
  func_800444DC shape.
- The EU consumer func_8002F430 + packet loop func_8002F474 +
  epilogue func_8002F4A4 (func_8002A2CC.s): instruction-identical to
  the JP triple (the same s4 = a0 passthrough, the same blez skip,
  the same s5 = 0xC, the same +6/+8 walk, the same slt/bnez loop).
- The EU pusher increments 0x79A(gp) at 0x80044358 — the EU twin of
  JP func_800446AC's counter.

The TEXT queue subsystem is therefore fully twin-mapped end to end:
reset, pusher, count/base getters, consumer loop, centered draw.

## 6. The ROM glyph tables' 0x900 spacing (pass 74 Next (5) tail)

D_800CD634 (16px) -> D_800CDF34 (12px) -> D_800CE834 (8px): the
deltas are +0x900 and +0x900. Each table = 64 glyph entries x the
0x24-byte GsSPRITE descriptor stride (pass 69's definitive field map)
= 64 * 0x24 = 0x900 exactly — the three tables are three consecutive
64-descriptor arrays, the same 64 x 0x24 shape as the pack-font
descriptor array func_80024F28 builds (cols x rows = 0x10 x 4 = 64).
The spacing question closes arithmetically.

## 7. Verified vs inferred

Verified (instruction level): both getter bodies and their gp/base
cells; the consumer's register flow (the s4 = a0 passthrough resolved
— pass 74's "a3 = the 5th stack arg" reading of the pitch stands, and
the a3 = ctx passthrough now pinned); the single caller at 0x80023058
and its ctx arithmetic; all four raw-jal censuses (byte patterns
listed); the EU twin bodies and addresses; the 0x900 spacing
arithmetic.

Inferred (labeled): none new this pass — every claim above is
instruction or arithmetic fact. The TEXT queue's CONTENT (which
strings the timid-switch arm pushes, the x/y values) stays the
pass-61 standing open item; the left-aligned draw's vestigial status
(dead in both regions) is a census fact, not an intent claim.

## 8. Next specific questions

1. The TEXT queue's content side: func_800446AC's caller
   (0x800468EC, the timid-switch band) — the strings, the x/y
   sources, and the row-type-0 arm's format chain (pass 61's
   standing item, now with the full read side mapped).
2. func_8002ACD4 (the initial descriptor fill) and func_8002A29C
   (the mode-3 process arm) — pass 73's remaining movie-band black
   boxes, now with the pass-75 slot/entry vocabulary.
3. The D_800983xx MDEC request-cell family and func_8005E674's VLC
   loop (the pass-75 Next (4)).
4. When disc links return: BRIEFN.STR's sector bytes would settle the
   pass-75 labeled inferences (mode words, +0x0C, the s1 x2 question).
