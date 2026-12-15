# R1 pass 81 — the pump mode-3 census and the engine's movie-id producer

Closes pass 77's remaining next-question / the worklog Next (3): which caller
(if any) passes pump mode 3 — the rewind arm's reachability — and the G3ORG
start chain's movie-file id (a1) producer. All addresses g3_jp.

## 1. The pump mode-3 census: mode 3 is never passed — the rewind arm is dead

The pump func_8002ADA0(ctx, sentinel, mode) has exactly FOUR call sites in the
g3_jp carve (named jal sweep + the raw-word 0x0C00AB68 sweep, all files):

| site | context | mode |
|------|---------|------|
| 0x8002FD94 | func_8002FD0C, the engine's init arm (after the ctx bind func_8002A720 and before the re-seek func_8002B0CC) | a2 = s5 |
| 0x8002FE0C | func_8002FDB8, the engine's per-frame arm | a2 = s5 |
| 0x80022EA4 | func_80022E24, the boot-row loop (sentinel = lw D_800ABA9C, the budget CELL) | a2 = 2 (delay slot ori) |
| 0x800226A4 | the code-as-data band's twin of the boot-row loop (data_80022878.data.s:283; same ctx D_8016AEA8, same budget cell) | a2 = 2 (delay slot ori) |

s5 = 1 (fp == 0) or 2 (fp != 0) by the engine's selector arms (§2). **No site
passes mode 3**: the rewind arm (func_8002AEA0's mode == 3 branch — the mute
func_8002AD24 + seek back to the saved start loc func_8002AD54(D_800ABB84, 1)
+ restore) is STATICALLY UNREACHED in g3_jp. Pass 77's rewind decoding stands
as the arm's semantics; its trigger does not exist in this build.

## 2. The engine's movie-file id is an output of the selector, not a parameter

func_8002FC68 has EXACTLY ONE caller: the boot band's raw jal 0x0C00BF1A at
0x80022594 with delay `addu a0, zero, zero` (a0 = 0; no j/pointer refs
anywhere — swept 0x0800BF1A and the pointer word 0x8002FC68, zero hits). And
the engine's prologue:

```
fp = a0;
if (fp != 0) goto func_8002FCB8;
  /* fp == 0 */ a1 = 4;  s5 = 1;  s1 = 0x8BE; goto func_8002FCCC;
  /* fp != 0 */ a1 = 2;  s5 = 2;  s1 = 0xA4E;
func_8002FCCC: func_8002A8AC(sp+0x18, a1) ...
```

**a1 is overwritten by BOTH selector arms before any use** (ori a1, 4 / ori
a1, 2 at 0x8002FCA0/0x8002FCB8) — pass 77's two-argument signature
"func_8002FC68(selector, movieFileId)" is CORRECTED to **func_8002FC68(fp)**:
one argument, the movie-file id (4 = \DRAGOON\BRIEFN.STR;1, 2 = the fp != 0
pick) is produced INSIDE the engine by the fp arm and feeds the stream-record
resolver func_8002A8AC.

Consequences (both static-only, stated per Law-Zero discipline):

- The sole call passes a0 = 0, so **the fp != 0 (G3ORG) arm is statically
  unreached too** — the G3ORG.STR start chain has no caller in this build.
  The boot plays \DRAGOON\BRIEFN.STR;1 and nothing else; id 2's arm joins the
  never-wired set (the EU strip-lane fp == 1 pattern, pass 71's verdict
  class).
- The boot band row at 0x8002259C-A8 then re-opens via func_8002A8AC(sp+0x20,
  ...) with the resolver's own path (pass 72's "SEARCH FILE VIOLATION" chain)
  — the boot's independent re-open, unchanged from pass 77's reading.

## 3. Verified vs inferred, and the open questions

VERIFIED: the four pump call sites with their mode arguments (two read from
the engine's s5, two hardcoded 2 in the delay slots, one in the code-as-data
band decoded from the word column), the engine's single caller, the a1
overwrite in both selector arms.

INFERRED (labeled): the band rows at 0x800226A4/0x80022594 are the boot
loop/engine-call twins rendered as data (the same addresses appear in the
pre-0x80022AFC band; the owning function boundaries are the scan lane's
material — pass 79 §6's finding).

OPEN QUESTIONS:
1. Recover the band's owning function(s) (scan lane) — it carries the boot's
   engine call and the boot-row pump call as data words.
2. The mode-3 rewind arm stays decoded-but-unreached; if a future pass finds
   a fifth pump site (EU twins, other modules), re-run this census there.
