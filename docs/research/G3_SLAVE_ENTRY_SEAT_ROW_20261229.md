# G3 the SLAVE_ENTRY seat row — the four class drawers, the key-band
# producers, the D_800B8D60 dead-gate verdict, and the full 12-arm
# slave-screen dispatch (pass 152, 2026-12-29)

Window cron-agent-loop-202612290610 (job 540513 fire 73). Closes fire 72's
Next (1) (= pass 151's queue (1)): *the class-0/class-3 drawers
(func_80043B0C, func_80043E8C) + the remaining SLAVE_ENTRY arms
(func_800440CC/80044104/80043FE0 + func_80043E94/80043F54/80044060/8004409C)
— the 0x3B2/0x3E2 digit bands' producers and the rest of the seat row.*

HEADLINE: **the seat row is four sprite key-bands driven by two live
counters, and half of it never draws.** The SLAVE_ENTRY walker
`func_80043984(0x3E2, 0x3B2)` carries the two band bases itself — `cx =
0x3E2+i` and `cy = 0x3B2+i` are not coordinates but **sprite keys**, fed as
first arguments into three landed one-line wrappers. Each seat object's
class (`lhu +0xA & 3`) picks one of four drawers: class 0 = the 7-step
chain, class 1 = the 5-step chain (both end in pass 151's type mapper),
class 2 = the 4-step chain (ending in the 0x710 digit selector), class 3 =
**a 0x8-byte no-op**. The `0x3B0/0x3B1` statics mark class 0 vs class 1
seats, and the whole class-0 countdown branch — `vsprintf("%d",
D_800B8FC8 - obj+0)` into a discarded local buffer behind the
`D_800B8D60 == 2` gate — is **dead twice over**: the gate variable is
written to zero at both of its write sites and nowhere else, and the
vsprintf output has no consumer.

Read-only; 49 byte-verified facts in
`scripts/pass152_slave_entry_seat_row.py` (tags A–N). No C/asm/yaml edits;
no renames; no match claim changed.

## 1. The mode-3 head (tag A)

`func_80043938` (mode 3 of the slave-screen renderer `func_800437A0`,
pass 151's jtbl decode) is a 0x4C-byte shell:

1. `func_800236CC(D_80021F1C)` — the string drawer over `"SLAVE_ENTRY"`.
2. `func_80043984(0x3E2, 0x3B2)` — the seat walker (below).
3. `func_800440CC()` — statics `{0x3DC, -0x73, -0x53}` + `{0x3DF, -0x46, -0x49}`.
4. `func_80044104()` — statics `{0x3E8, 0x73, -0x53}` + `{0x3E0, 0x46, -0x49}`.
5. `func_80043FE0()` — the digit display (§ 7).

All appends across the screen ride `func_80041AB0(key, y, x)` — the
pass-147 6-byte MAIN list appender; the second and third arguments are the
y/x placement.

## 2. The seat walker (tag B)

`func_80043984(cx, cy)` keeps `s4 = cx`, `s3 = cy`, `s2 = -0xB9` (the y
base), `s1 = i` (the row index), `s0 = D_8017E048` (four 0x10-byte seat
objects). The loop head `func_800439B8` reads `class = lhu +0xA(s0) & 3`
and dispatches through four shim blocks:

| class | shim | drawer |
|---|---|---|
| 0 | `func_80043A04` | `func_80043B0C` |
| 1 | `func_80043A34` | `func_80043BB4` |
| 2 | `func_80043A68` | `func_80043DF0` |
| 3 | `func_80043A9C` | `func_80043E8C` |

Every shim passes `(obj, i, cx, cy)` in `a0..a3` with `y` at
`stack+0x10` (the callee's 5th argument). The tail `func_80043AC8`
increments `s4`/`s3`/`s1`, adds `0x7A` to `y`, and loops while `i+1 < 4`
with `s0 += 0x10` — so `cx`/`cy` walk the bands `0x3E2..0x3E5` and
`0x3B2..0x3B5` as i goes 0..3.

## 3. The class drawers (tags C–F)

**Class 0 — `func_80043B0C`** (7 calls):

```
func_80043E94(cy, y)    ; key 0x3B2+i  @ 0x4B
func_80043EC4(obj, y)   ; the DEAD countdown vsprintf (§ 6)
func_80043F28(y)        ; static 0x3B0 @ -0x17
func_80043F80(obj, y)   ; gated 0x3F6 @ 0x32 (§ 6)
func_80044060(i, y)     ; key 0x100+4i @ 0x14
func_80043C44(obj,i,y)  ; pass 151's type mapper (0x702/703/705/706)
func_8004409C(cx, y)    ; key 0x3E2+i @ 0x17
```

**Class 1 — `func_80043BB4`** (5 calls): `E94(cy,y)` → `F54(y)` (static
`0x3B1 @ -0x17`) → `44060(i,y)` → `MAPPER(obj,i,y)` → `4409C(cx,y)`. No
`EC4`/`F28`/`F80` — the class-1 seat trades the class-0 countdown block
for the `0x3B1` marker.

**Class 2 — `func_80043DF0`** (4 calls): `44060(i,y)` → `E94(cy,y)` →
`E8C(obj,i,cx,cy,y)` — **the class-3 drawer called as a sub-step with the
full 5-arg shape** — → `func_8004421C(i,y)` (the 0x710 digit selector,
pass 151).

**Class 3 — `func_80043E8C` = `jr ra; nop`** (0x8 bytes, verified). The
class-3 seat draws nothing of its own; the class-2 flow calls it as an
empty sub-step (a compiler-folded common tail: class 2 = class 3's would-be
superset).

## 4. The landed wrappers — the counters ARE keys (tag G)

All three shared sub-arms are already-landed c rows in
`config/splat.g3org_jp.yaml`, each a one-line wrapper over the appender:

| yaml row | source | body | band |
|---|---|---|---|
| `[0x24694, c, func_80043E94] # 0x30` | `src/func_80043E94.c` | `func_80041AB0(x, y, 0x4B)` | `cy = 0x3B2+i` — the seat-frame band |
| `[0x24860, c, func_80044060] # 0x3c` | `src/func_80044060.c` | `func_80041AB0(i*4+0x100, y, 0x14)` | `0x100+4i` — the per-seat tag band (4 keys/seat) |
| `[0x2489C, c, func_8004409C] # 0x30` | `src/func_8004409C.c` | `func_80041AB0(x, y, 0x17)` | `cx = 0x3E2+i` — the seat-entry band |

This closes fire 72's "0x3B2/0x3E2 digit bands' producers" question: the
bands are produced by the walker's own counters, and the
`func_80043E94(cy, y)` calls in all three drawers pass the *current
counter value* as the sprite key. The `0x3BF..0x3C8` digit band of § 7 is
the only other computed base on this screen.

## 5. The static arms (tag H)

- `func_800440CC` = `{0x3DC, -0x73, -0x53}` + `{0x3DF, -0x46, -0x49}`.
- `func_80044104` = `{0x3E8, 0x73, -0x53}` + `{0x3E0, 0x46, -0x49}` — the
  y-mirrored pair of `func_800440CC` (0x73 vs -0x73, 0x46 vs -0x46; the
  keys 0x3DC/0x3DF vs 0x3E8/0x3E0 are not mirrored, so the halves use
  different art).
- `func_80043F28` = `{0x3B0, y, -0x17}` (class-0 seats), `func_80043F54` =
  `{0x3B1, y, -0x17}` (class-1 seats).
- `func_80043F80` = `{0x3F6, y, 0x32}` gated `lh D_800B8D60 == 2` AND
  `lhu D_800B9258 & 0x30` — never fires in retail JP (§ 6).
- `func_800441CC`/`func_800441F4` = `{0x3EA, -0x5A, -0x3C}` /
  `{0x3EC, 0x32, -0x3C}`, gated `lhu D_800B9258 & 0x1C` inside
  `func_80044170` (mode 11) — the same mask that gates pass 151's mapper
  second append.

## 6. The dead-gate verdict (tags I, J)

**`D_800B8D60` is zero-only.** Its entire write census in the JP tree is
two `sh $zero` sites — `func_80041C44` @80041CD4 and `func_80041DEC`
@80041E60 — plus readers in `func_80043EC4` (lh, `== 2`),
`func_80043F80` (lh, `== 2`), `func_80043FE0` (lh, `!= 0`). No nonzero
store exists anywhere.

Consequences, retail JP:

- `func_80043EC4(obj, y)`: reads `lh D_800B8D60`, returns unless `== 2`.
  Behind the gate: `func_800454D8(sp+0x10, D_800B8954, D_800B8FC8 -
  lh obj+0)` — the vsprintf engine rendering the seat's countdown as
  decimal text into **EC4's own stack buffer** — and then EC4 returns. The
  buffer has no consumer in EC4's body; the class-0 countdown is **dead
  twice over** (gate closed, output discarded).
- `func_80043F80`'s `{0x3F6}` append rides the same `== 2` gate — never
  fires.
- `func_80043FE0`'s `!= 0` early-out therefore **always falls through** in
  retail: the digit display § 7 draws whenever `D_800B9228 != 0`.

`func_800454D8` = the vsprintf/sprintf engine (≥ 0xD50 bytes): 0x258-byte
locals, `a0..a3` spilled at `0x258/0x25C/0x260/0x264` (the classic
varargs spill), `lb a1[0]` with 0 → the done block `func_80046228`,
`%` (0x25) → the format dispatch `func_80046028` band. `D_800B8954 =
"%d"` (data, verified). Four call sites total in this file band
(`80043F10`, `800447AC`, `80044CDC`, `80044DF8`) — the other three belong
to the mode 5..10 screens (future passes).

## 7. The mode-3 digit display (tag K)

`func_80043FE0`: early-out while `D_800B8D60 != 0` (always passes through,
§ 6); return unless `lh D_800B9228 != 0`; then two appends:

- key `((lhu D_800B94F0 >> 4) & 0xF) + 0x3BF` at `(y -0xA, x -0x36)`;
- key `(lhu D_800B94F0 & 0xF) + 0x3BF` at `(y 0x16, x -0x36)`;

then `{0x3E1, 0, -0x2C}`. The two nibbles of the published halfword pick
two sprites from the `0x3BF..0x3C8` band (ten digits, 0..9) — a 2-digit
numeric display, gated on the publisher's `D_800B9228`.

## 8. The full dispatch + the string mapping (tag L)

`jtbl_80021EC4` (12 arms, verified word-by-word):

| mode | arm | body |
|---|---|---|
| 0 | `func_800438B0` | the shared epilogue — draws nothing |
| 1 | `0x800437DC` → `func_800438C0` | prints `D_80021EF4 "SLAVE_CLR_MSG_BOARD"` |
| 2 | `0x800437EC` | gated `lh D_800B94E0 == 4` → `func_80043908` prints `D_80021F08 "SLAVE_WINDOW_MGR"` + `func_80044BE0` |
| 3 | `0x80043810` → `func_80043938` | SLAVE_ENTRY (this pass) |
| 4 | `0x80043820` → `func_8004413C` | prints `D_80021F28 "SLAVE_TAKEOFF"` + the same seat walk |
| 5 | `0x80043830` → `func_800442E4` | future pass |
| 6 | `0x80043840` → `func_800443D4` | future pass |
| 7 | `0x80043850` → `func_8004446C` | future pass |
| 8 | `0x80043860` → `func_80044538` | future pass |
| 9 | `0x80043870` → `func_80044A4C` | future pass |
| 10 | `0x80043880` → `func_80044B30` | future pass |
| 11 | `0x80043890` → `func_80044170` | prints `D_80021F38 "SLAVE_DEPATURE"` + the same seat walk + the B9258&0x1C-gated pair |

**The string-table order is NOT the arm order**: mode 11's handler prints
"SLAVE_DEPATURE" (pass 151's ordered string list stays correct as a list,
but the mode→string mapping follows the handlers). Modes 4 and 11 reuse
`func_80043984(0x3E2, 0x3B2)` byte-identically — the seat row renders on
three of the twelve screens (ENTRY, TAKEOFF, DEPATURE), and only the
string + statics differ.

## 9. The state writers (tag M)

- `func_800419B0` = the UI-state publisher: `v1 → D_800B8F78` (the
  system_mode byte itself is an argument), `t3 → D_800B9228`, `t4 →
  D_800B94F0`, plus 11 more halfwords (`B92F0/B9320/B8CC0/B8E58/B8F38/
  B91D8/B93B8/B9380/B8E60/B92C0`), with `lhu D_800B8FC0 → s0 → D_800B8CD0`.
  The single source of the `B9228`/`B94F0` values § 7 consumes.
- `func_80041C44` = the zero-reset block: `B9260 = 0`, `B9410 = 0`,
  `B8D60 = 0`, `0x2710 → B91E8/B92C8`, `v1 → B8FC8`, and `sw zero →
  D_800B90B0` (the pass-144 bitmask cell) — the SLAVE state reset.
- `func_80041DEC` carries the second reset pair (`B8D60 = 0` @80041E60,
  `v1 → B8FC8` @80041E7C).

## 10. The EU mirror (tag N)

Shape-equal (funcs/`D_` names masked, whitespace collapsed per the fire-72
lesson) on four representative bodies: `func_800440CC` vs EU
`func_80043CEC` (14 insns), `func_80043B0C` vs EU `func_8004372C` (42),
`func_80043938` vs EU `func_80043558` (19), `func_80043DF0` vs EU
`func_80043A10` (39) — the JP −0x3E0 map holds through the band, so every
verdict above holds for both regions.

One naming trap banked: **the same numeric address is different code in
the two region maps.** EU's `func_80043E94` = a 0x14-byte shared-epilogue
block (`lw ra; lw s1; lw s0; jr ra`), while JP's `0x80043E94` label = the
landed c row (the 0x4B wrapper, § 4). EU 80043E94 = JP 80044274 − 0x3E0;
JP's shared-epilogue twin is `func_80044274`. Cross-region address
comparisons in this band must resolve through each region's own symbol
map, never by number.

## 11. Next

1. The `0x100+4i` per-seat tag band's four sprites (what the 4 keys per
   seat draw — the P1..P4 tags? the seat numbers?) — rides the same
   symbols file as pass 147's static UI keys.
2. The remaining SLAVE screens: mode 5 `func_800442E4`, mode 6
   `func_800443D4`, mode 7 `func_8004446C`, mode 8 `func_80044538` (its
   band re-reads `D_800B9228` @80044588), mode 9 `func_80044A4C`, mode 10
   `func_80044B30`, mode 2's `func_80044BE0` — three more
   `func_800454D8` call sites ride `800447AC/80044CDC/80044DF8`.
3. `func_800419B0`'s argument sources (t0..t7, v1) — who fills the UI
   state; the publisher's own callers.
4. Fire 72's Next (3): the slot-0x11 value's semantics (what the +0x2
   halfword counts) — still open, pins WHICH selector keys retail
   fetches.
5. Fire 68's Next (4): the dest D_801506D8's renderer + D_800B89A8's
   readers.
6. Links return → fresh-set FIRST, then runbook Phase A/B (ladder CLOSED,
   C owner-gated).
7. The standing fresh-set request (day ~82).
8. The do-NOT-grab list unchanged (mainmenu_jp lane, shared names,
   owner-gated rows, parked lanes per WORK_QUEUE.md).
