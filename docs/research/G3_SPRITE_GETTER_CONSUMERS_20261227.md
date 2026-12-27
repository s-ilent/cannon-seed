# G3 sprite-getter consumers — the 7 func_8003007C sites' key laws, the
# 0x40000000 flag's delivery path, and the duplicate-key erratum (pass 147,
# 2026-12-27)

Window cron-202612271410 (job 540513 fire 68). Closes the worklog fire 67
Next (1): *the 7 func_8003007C sites' key arguments — which consumers use
which of the 284 sprite keys; the 0x40000000-flagged clusters' owners.*

HEADLINE (an erratum, a delivery law, and a verdict): pass 145's "keys: 284
distinct, no duplicates" was **wrong** — key **0x3A0 sits at BOTH records
179 and 180** as byte-identical 13-word rows (idx 0x79, flags 0, +0xC = 2),
so the real count is **283 distinct keys over 284 rows** (pass 145's set
arithmetic counted the -1 sentinel as one of its "284"). The forward key
walk therefore **shadows record 180** — its template is fetched by nobody.
And the flagged-cluster verdict: **no getter consumer can reach any of the
52 flagged keys** — the static consumers use the walker's 12-key OT-band
set plus the UI constants 0x700/0x707/0x708; the runtime consumers' key
sources (the D_80151E50 6-byte list with its 64-caller appender, and the
stream player's sprite arms) either avoid the flagged set entirely
(47 static list keys + six digit-selector bands, none overlapping) or are
**unfed on retail** (the stream's type-4/5/7 sprite arms have no record
producer — func_80032C60 is exactly the 8 fixed-type wrappers and
func_8003C290 writes only type 0xE). The flag itself **does** reach the
runtime templates: walker 2 ORs rec+8 into template+0
(GsSPRITE.attribute) after the builder for every resolved row — but no
GsSortSprite ever sorts a flagged template through the getter paths.
53 of the 284 rows (52 flagged + 1 shadowed) have no getter path to their
template at all.

Read-only; 88 byte-verified facts in
`scripts/pass147_sprite_getter_consumers.py` (tags A–H). No C/asm/yaml
edits; no renames; no match claim changed.

## 1. The getter (tags A)

`func_8003007C(key, out)` — splat split `func_8003007C/3009C/300B4/300C8`
= one program (0x8003007C..0x800300CC):

```
v1 = *D_800B8AD0            ; the sprite-table pointer cell (hidden-main
                            ; setter 0x8002EB74 @ raw jal 80022E64, pass 144)
v0 = *(v1+0)                ; record 0's key
a2 = -1                     ; the miss default
if key == -1: return -1     ; (empty table)
loop:                       ; step = 0x34 (800300B4)
  if a0 != *(v1+0): v1 += 0x34; continue (until the -1 sentinel)
  match: *a1 = *(v1+0xC)    ; 800300A4/B0 — the delay-slot store
         a2 = v1+0x10       ; 800300A8 — the return = the TEMPLATE address
return a2
```

The getter reads **only key@+0 and the +0xC word** — idx@+4 and flags@+8
are never touched (the walk compares `lw 0(v1)` and the match loads
`0xC(v1)` alone). The zero-caller idx-keyed twin (the 800300D0 band,
splat-folded into `func_800300C8`'s label) matches rec+4 instead over the
same stride and ABI; its raw jal-encoding scan stays at **0 hits**
(pass 146's fact re-verified by encoding, not just by name).

## 2. The seven sites and their key laws (tag B)

The seven textual `jal func_8003007C` sites (all in
`asm/g3org_jp/nonmatchings/func_8002AF84.s`):

| # | site | entry | key (a0) law |
|---|------|-------|--------------|
| 1 | 8002E910 | trampoline | s3·4 + {0x100 \| 0x101 \| 0x102} — the select law below |
| 2 | 8002F44C | func_8002F418 | `(short)a1` — a parameter |
| 3 | 8002F590 | func_8002F58C | `lh 0(s2)` — the D_80151E50 list entry |
| 4 | 8002FC40 | func_8002FC2C | constant **0x700** |
| 5 | 8002FD64 | func_8002FD44 | constant **0x708**, gated on `lh D_800B9100` |
| 6 | 8002FF90 | func_8002FF78 | constant **0x707**, behind the countdown band |
| 7 | 800303C8 | func_800303A0 | constant **0x700**, gated on `lh D_800B9118` — **DEAD** |

**The trampoline select law** (sites 1; the entries live in the four-bank
walker's func_8002E7F8 band): `a1 = s3 << 2` (the bank term), then
`*(gp+0x10C)` (the 8-tick phase counter) drives the arm choice:

- phase < 4: `bnez → 8002E90C`, delay `a0 = a1+0x100`, then 8002E90C
  rewrites `a0 = a1+0x101` → **key = s3·4 + 0x101**
- phase ≥ 4 ∧ `lh D_800B8DA8 != 1`: `bne → 8002E910` with `a0 = a1+0x100`
  kept → **key = s3·4 + 0x100**
- phase ≥ 4 ∧ `lh D_800B8DA8 == 1`: fall-through `j 8002E910`, delay
  `a0 = a1+0x102` → **key = s3·4 + 0x102**

The bank loop bound is `slti v0, s3, 0x4` — s3 = 0..3 (four banks), so the
reachable key set is exactly {0x100, 0x101, 0x102, 0x104, 0x105, 0x106,
0x108, 0x109, 0x10A, 0x10C, 0x10D, 0x10E} (12 keys). All exist — the table
carries every key 0x100..0x10F (records 1..16) — so the walker's fetches
**never miss**. Unreachable via the walker: 0x103, 0x107, 0x10B, 0x10F.

**Site 2** (func_8002F418): key = `(short)a1` (sll/sra extract); its 3
callers are the stream player's cases 4/5/7, passing `lh 0x2(rec)` — the
stream record's own key field. See §5 for why this path is unfed.

**Site 3** (the func_8002F53C chain): see §3.

**Sites 4–6** (the UI constants): each fetches a static template, bails on
miss, copies the 0x24-byte GsSPRITE into two stack buffers and patches:

- func_8002FC2C (0x700 = record 239, idx 0x2E): x = 0, y = −0x68,
  scalex = −0x8000, scaley = 0x1000; bail tail func_8002FD34.
- func_8002FD44 (0x708 = record 247, idx 0x36): gated on `lh D_800B9100`;
  x = −0x7D, y = 0, scalex = −0x8000, scaley = 0x6000; bail tail
  func_8002FE58. The whole func_8002FD44..func_8002FF78 band is ONE
  program (splat splits; the countdown band 8002FF40/54/78 sits in its
  tail and func_8002FF78 is entered by the `bnez` @8002FF64 when the
  gp+0x110 counter < 5 — with pre-calls func_80048E90(0) +
  func_800490B8(sp+0x38, sp+0x40)).
- func_8002FF78 (0x707 = record 246, idx 0x35): the countdown mode-0/2 arm.

The dispatcher func_80023100 calls the chain (800239C8), the 0x700
consumer (80023A78), the 0x708 consumer (80023AB8) and the four-bank
walker (80023AD8); the two constant consumers receive
`&D_80178BD4[D_800B8978·5·4]` (the ×5<<2 = ×0x14 object stride).

**Site 7 is dead**: func_800303A0 has **zero refs of every class** — no
jal, no j, no branch, no jtbl row, no raw word, no materialized %hi/%lo
pair — and its predecessor func_8003037C ends `jr $ra` @80030398, so there
is no fall-through either. The D_800B9118-gated 0x700 fetch is unreachable
in the retail flow (a compiler-emitted leftover twin of func_8002FC2C).

## 3. The 6-byte list pipeline (tag C)

The chain's source is the mode machine's second append list:

- reset func_80041978 zeroes the count cell (`sh zero, 0x934(gp)`, gp =
  0x800B8FA4) and stores `&D_80151E50` into the cursor cell D_800B8B48
  (a twin list at D_801520A8 hangs off D_800B8B50 with count gp+0x936).
- **func_80041AB0 = the appender wrapper, 64 callers**: sign-guard
  (`sll a0,16; bgez` — key bit15 set appends key 0, a getter-miss skip
  marker) then func_80041AC8: cap `count < 0x64` (else the printf
  overflow arm), entry `{key@+0 = a3, x@+2 = a1, y@+4 = a2}`, cursor
  advance 6.
- func_80041B38 returns `&D_80151E50`; func_80041B2C returns
  `lh 0x934(gp)` — the chain's (base, count).

The consumer func_8002F53C (called by the dispatcher with no args, result
word stored to D_800B89A8; fall-through split at func_8002F58C): per
entry — key = `lh 0(s2)`, getter(key, sp+0x10); miss advances (no bail!);
hit copies the 9-word template to D_801506D8 (dest stride **0x28** =
0x24 template + 4), patches x = entry+2, y = entry+4 with the **±0x12
law** (the D_800B8F78 byte class: 2 → func_800265EC(1) gate first,
7 → unconditional, else none), stores the getter's rec+0xC at dest+0x24,
and advances (s1 += 6, s2 += 6, s4 += 1, s3/s0 += 0x28) while s4 < count.

**The 64 callers' key census**: 47 static-key sites (distinct keys 0x11,
0x65, 0x144, 0x147, 0x14B, 0x183..0x18A, 0x1B9, 0x1BD, 0x1C1, 0x1E7,
0x1E8, 0x1FB, 0x1FC, 0x3B0, 0x3B1, 0x3BD, 0x3D0, 0x3D3, 0x3DC, 0x3DD,
0x3DE, 0x3DF, 0x3E0, 0x3E1, 0x3E8, 0x3E9, 0x3EA, 0x3EC, 0x3EE, 0x3EF,
0x3F6, 0x3F8, 0x3F9), 15 runtime digit-selector sites, 2 reg-copy. The
digit-selector laws: 0x3BF + nibble(lhu D_800B94F0), a1 + 0x3B2, a1 +
0x3FA, a0 + 0x1CB, a0 + 0x1B7, 0x1FB + nibble(div), 0x1CB +
lbu D_80172EA4[i], 0x148|xori families — bands 0x3BF..0x3CE, 0x1B7..0x1C6,
0x1CB..0x1DA, 0x1FB..0x20A and the 0x3B2/0x3FA bases. **None of the 47
static keys, none of the digit bands, overlaps the flagged set.**

## 4. The flag delivery (tag D)

Walker 2's per-record law (the init-time sprite-table filler): s4 =
0x80000000 (lui @8002EBDC); per record (s0 = rec+0x10):

- idx ≥ 0 ∧ resolver(idx) ≠ 0: builder(template, blob) @8002EC2C, then
  **template+0 |= rec+8** (`lw v1, -0x8(s0)` + `or` @8002EC38/EC40) —
  the flags word lands in **GsSPRITE.attribute**;
- idx ≥ 0 ∧ blob = 0, or idx < 0: template+0 |= 0x80000000
  (@8002EC0C/EC20 arms) — **PSBANK** per LIBGS.H:23.

All 52 flagged rows have idx ≥ 0 (byte-checked), so **every flag reaches
its runtime template attribute at fill time** — regardless of who fetches
the row. The sandbox psyq 3.3 LIBGS.H names **no macro for 0x40000000**
(PSBANK 0x80000000 is the only high bit); the bit's per-pixel semantic
stays the fire-66 Next-(2) question — but its delivery path is now closed:
rec+8 → attribute at init, never through the getter.

## 5. The ownership verdict + the duplicate-key erratum (tag E)

- pass 145's "284 distinct, no duplicates" counted the sentinel: the real
  census is **283 distinct keys over 284 rows**; key 0x3A0 = records 179
  AND 180, byte-identical 13-word rows (key 0x3A0, idx 0x79, flags 0,
  +0xC = 2, template zeros). The forward key walk always returns record
  179 → **record 180 is getter-shadowed**, its template fetched by nobody.
- The static consumers (walker 12-key set + 0x700/0x707/0x708) never touch
  a flagged key; the 6-byte list's 47 static keys and 6 digit bands avoid
  the flagged set; the stream player's sprite arms need type-4/5/7 records
  and **no producer writes them** (func_80032C60 = exactly the 8
  fixed-type wrappers writing 0x0/0x1/0x2/0x3/0x20/0x21/0x22/0x23;
  func_8003C290 writes 0xE).
- **VERDICT: 53 of the 284 rows have no getter path to their template**
  (52 flagged + 1 shadowed). The 0x40000000 annotation is delivered into
  the runtime attribute at init and consumed by nothing this campaign has
  traced.

## 6. rec+0xC (tag F)

The getter's `*a1` out is a **static small-int marker**: {0:116, 1:16,
2:138, 12:10, 14:4} over the 284 rows (pass 145's parse missed record 0's
key 0x65 = the `.asciz "e"` row — the corrected totals shift one row from
"unaccounted" to c=2). c=12 = keys 0x1FB..0x204 (the results digit band —
and 0x1FB/0x1FC ARE list-appended statically); c=14 = keys 0x3FA..0x3FD.
Consumers: the chain stores it at dest+0x24; the walker's miss arm loads
it (sp+0x5C) as GsSortSprite's a2 @8002EA74.

## 7. The EU mirror (tag G)

The EU getter = **func_8002FE04** (reads D_800B92D8), **6 call sites**:
trampoline 8002E698, materializer twin 8002F1D4, chain twin 8002F318,
0x700 @8002F9C8, 0x708 @8002FAEC, 0x707 @8002FD18. JP's dead 0x700 site
(func_800303A0) has **no EU counterpart** — the JP/EU site counts are 7
vs 6 with the difference exactly the dead entry. The EU constant keys
match JP (0x700/0x708/0x707 ori pairs byte-checked). Tables stay
byte-equal jp/eu per pass 145, so the flagged set, the duplicate pair and
the rec+0xC markers all hold for EU too.

## 8. The 0x7 band (tag H)

The 0x7 band = **33 dense keys 0x700..0x720** (records 239..271); only
0x700/0x707/0x708 are statically consumed — the other 30
(0x701..0x706, 0x709..0x720) have no traced consumer (candidates for the
mode machine's runtime key spaces, like the stream's src+0x30 ids).

## 9. Next

1. fire 66's Next (2): the 0x40000000 bit's runtime SEMANTIC (no LIBGS.H
   macro; the GsSPRITE attribute high bits' per-pixel meaning) + the
   mx/my = w>>1/h>>1 store semantics — the builder-side half.
2. The 30 unconsumed 0x7-band keys' consumers (mode-machine runtime key
   spaces? the D_800B8978-driven UI objects?).
3. The twin list D_801520A8 (count gp+0x936, appender func_80041B48 with
   1 caller): who consumes it — a second func_8002F53C-shaped chain?
4. The dest D_801506D8's renderer (the 0x28-stride records' sort walk) and
   D_800B89A8's readers.
5. fire 65's standing items: the trio-cell writers, the mode-machine gate
   contexts, the eu 13-step chain, the per-module encoding sweep, the
   0x80022DF8 retitle (owner-relevant).
6. Links return → fresh-set FIRST, then runbook Phase A/B (ladder CLOSED,
   C owner-gated).
7. The standing fresh-set request (day ~75).
8. Do-NOT-grab list unchanged (mainmenu_jp lane, shared names,
   owner-gated rows, parked lanes per WORK_QUEUE.md).
