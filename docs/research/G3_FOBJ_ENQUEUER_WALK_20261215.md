# R1 pass 80 — the FOBJ enqueuer and the mirror row walk: the results panel packet stack

Closes pass 78's open question (2) (the worklog Next (2)): func_80044614's body
(the FOBJ enqueuer) and func_80046718's row walk — the pass-61 dispatch's
second half with 469F8/46AB8/46BC4/46C00 decoded. Companion to pass 78 (the
band = the walk's middle arm) and pass 55 (the mirror and its 4-way dispatch).
All addresses g3_jp unless stated.

## 1. The FOBJ enqueuer func_80044614(class, x, key) — complete

(func_80044614 + the arms func_8004462C/4465C + the epilogue func_80044680,
in TU func_80033C44.s.)

- a3 = a0 (the class); a0 sign-extended; **a0 < 0 → a3 = 0** (a negative class
  enqueues as class 0 — the "-1 = no sprite" convention of the band's pair map
  lands as a class-0 packet, not as a skip).
- `count = lh 0x798(gp)` (= D_800ABA04, the FOBJ queue counter — the TEXT
  counter D_800ABA06's neighbor at gp+0x79A); `count >= 100` (slti 0x64) →
  `printf("Over flow FOBJ packet!\n")` (D_800214B8) and bail — the FOBJ
  queue's overflow diagnostic, the twin of the TEXT queue's "Over flow FONT
  packet!".
- Else the write arm func_8004465C: `sh count+1, 0x798(gp)`; cursor =
  D_800ABC14; **the 6-byte packet `{sh class @+0, sh x @+2, sh key @+4}`**
  written at the cursor; `cursor += 6` stored back.

So the enqueuer is the PRODUCER side of pass 22's verified consumer (the
100-entry x 6-byte FOBJ sprite command queue). The queue's accessor pair sits
right next to it: func_80044690 = the count getter (lh 0x798(gp)) and
func_8004469C = the base getter (&D_8014419C). The TEXT queue's pusher
func_800446AC (pass 78) is the 8-byte-packet sibling in the same TU.

## 2. The four "un-decoded" walk helpers are already-landed C rows

The worklog's "469F8/46AB8/46BC4/46C00 un-decoded" splits in half:

- **func_80046AB8(x)** (asm, TU func_80046A28.s) = `func_80044614(0x3B1, x,
  -0x17)` — the fixed 0x3B1 packet. Its twin func_80046A8C = the 0x3B0
  packet with the same key -0x17.
- **func_800469F8 / func_80046BC4 / func_80046C00** are ALREADY MATCHED C
  ROWS (yaml `[0x271F8, c, func_800469F8]`, `[0x273C4, c, func_80046BC4]`,
  `[0x27400, c, func_80046C00]` — the 2026-10-24/25 landing windows; they sit
  between the func_80044B4C and func_80046A28/46C30 asm rows, which is why
  they have no .s bodies):
  - `func_800469F8(x, y)` = `func_80044614(x, y, 0x4B)` — the 0x4B-key member.
  - `func_80046BC4(x, y)` = `func_80044614((short)(x*4 + 0x100), y, 0x14)` —
    the 4-fold-extend +0x100 member (the gauge-bar class scaler).
  - `func_80046C00(x, y)` = `func_80044614(x, y, 0x17)` — the 0x17-key member.
  The three are members of the landed palette-fade wrapper family (the
  one-src-many-targets class per src/func_8005AC68.c / func_8005AE34.c /
  func_8005AE70.c), each with the per-target delta of calling this target's
  own func_80044614.

## 3. The row walk func_80046718(record, k, cls2, cls3, x) — the type-1 arm

(func_80046718 in TU func_80044B4C.s; the record = a D_80170394 mirror record,
k = the participant index, cls2/cls3 = per-record classes, x = the column.)

1. `func_800469F8(cls3, x)` → enqueue(cls3, x, key 0x4B).
2. `func_80046AB8(x)` → enqueue(0x3B1, x, key -0x17).
3. `func_80046BC4(sign16(k), x)` → enqueue(k*4 + 0x100, x, key 0x14) — the
   per-participant gauge class 0x100/0x104/0x108/0x10C.
4. `func_800467A8(record, sign16(k), x)` — pass 78's band (the type→pair
   switch; the FOBJ arm enqueues the pair classes at keys 0x32/0, the STRING
   arm enqueues the truncated partner name at y = 40).
5. `func_80046C00(sign16(cls2), x)` → enqueue(cls2, x, key 0x17).

The sibling walker **func_80046670(record, k, cls2, cls3, x)** = the type-0
arm with the SAME five calls plus three extras: `func_80046A28(record, x)`
(the record+0x0 value vs D_800AC094 counter-difference builder into
func_8004803C(sp+0x10, &D_800ABA70, ...)), `func_80046A8C(x)` (the 0x3B0
packet), and `func_80046AE4(record, x)` — which enqueues (0x3F6, x, 0x32) iff
`lh D_800ABE2C == 2` AND `lhu D_800AC324 & 0x30 != 0` (the second config gate
beside the band's & 0x1C). So the packet stack per column:

| key | class | source |
|-----|-------|--------|
| 0x4B | cls3 | the walker's 4th arg |
| -0x17 | 0x3B0 | type-0 arm only |
| -0x17 | 0x3B1 | both arms |
| 0x14 | k*4 + 0x100 | the gauge bar |
| 0x32 | 0x3F6 | type-0 arm, state/config gated |
| 0x32 / 0 | the band's pair | the record's row-type |
| 0x17 | cls2 | the walker's 3rd arg |

## 4. The caller chain closes: pass 55's dispatch is the render driver

The walkers have EXACTLY ONE caller each, and both sit in pass 55's
**func_800464E8 = the type-keyed 4-way dispatch over the D_80170394 mirror**
(func_800464E8(a0 = 0x3E2, a1 = 0x3B2) from the results-screen path
func_8004649C): s4 = a0, s3 = a1, s2 = -0xB9 (the first column x), s1 = 0
(the record index), s0 = &D_80170394; per record: `type = lhu s0+0xA & 0x3`:

| type | arm | walker |
|------|-----|--------|
| 0 | func_80046568 | func_80046670 |
| 1 | func_80046598 | func_80046718 |
| 2 | func_800465CC | func_80046954 |
| 3 | func_80046600 | (the fourth variant) |

called as `walker(mirror record, k, s4, s3, stack = s2)` where s4/s3 INCREMENT
per record (s4 += 1, s3 += 1 in the loop tail func_8004662C) — so cls2 =
0x3E2+k and cls3 = 0x3B2+k, the per-participant frame classes — and s2 += 0x7A
(the four column x's = -0xB9, -0x3F, 0x35, 0xAF). Pass 55's consumer question
closes at the render level: the mirror's four records are the four result
panels, one column each, type-keyed to the render variant.

## 5. The fixed-packet helper cluster (func_80046A28.s / func_80046C30.s)

The two TUs around the walkers are a cluster of fixed-argument enqueuer
wrappers — the static HUD panel layer: func_80046C30 (0x3DC@-0x73,-0x53 +
0x3DF@-0x46,-0x49), func_80046C68 (0x3E8@0x73,-0x53 + 0x3E0@0x46,-0x49 — the
mirrored left/right pair), func_80046CA0 (the strcat text builder
func_80022D58(D_800215F0) + func_800464E8(0x3E2, 0x3B2)), func_80046CD4 (the
same shape with D_80021600 + the & 0x1C-gated func_80046D30/80046D58 =
0x3EA@-0x5A,-0x3C and 0x3EC@0x32,-0x3C), func_80046B44 (the D_800AC2F4-gated
pair built from D_800AC5BC's nibble: classes 0x3BF + ((AC5BC >> 4) & 0xF) at
keys -0x36, plus 0x3E1@0,-0x2C), and func_80046D80 (the func_80025C1C(0x11,
s0)-driven class = 0x710 + result + s0*4, key 0x37). func_8004649C ties the
layer together (text builder + the dispatch + the mirrored panel pairs + the
nibble-driven pair). 64+ jal sites reach func_80044614 across these TUs (plus
the code-as-data band sites of pass 79 §6).

## 6. Verified vs inferred, and the open questions

VERIFIED: the enqueuer's full body (the negative-class zeroing, the 100-entry
cap with the "Over flow FOBJ packet!" string, the 6-byte packet, the cursor
advance), the queue's accessor pair, the three C-row helpers' key constants,
both walkers' full call sequences, the caller chain through func_800464E8's
type dispatch with the per-record class increments and the 0x7A column stride,
the 0x3F6 gate (state == 2 && config & 0x30).

INFERRED (labeled): the keys are the vertical slots of the panel layout (the
pass-22 consumer's rendering semantics — the consumer side was verified in
pass 22, the y-meaning of the key field is that note's reading); the classes'
visual identities (0x3B0/0x3B1 frames, 0x100+k*4 gauges, 0x3E2+k/0x3B2+k
panel edges — shape-from-usage only); D_800ABE2C == 2 as "the results state"
(matches D_800AC164 == 2's mission-result path in pass 79 §5, not proven).

OPEN QUESTIONS:
1. func_80046A28's func_8004803C(sp+0x10, &D_800ABA70, counter) call — the
   third queue's writer side (the counter-difference builder).
2. func_80046954 (type 2) and func_80046600 (type 3) — the remaining two
   render variants' bodies.
3. func_80046D80's class formula (0x710 + func_80025C1C(0x11, k) + k*4) and
   func_80025C1C's identity (the second accessor family's getter).
4. The D_800AC5BC nibble's producer (the & 0x1C/0x30/0x1C config bits' source
   value — pass 78's open question (3) remains).
5. The consumer's key → y mapping (pass 22's note is the reference; a
   consumer-side re-walk would close it).
