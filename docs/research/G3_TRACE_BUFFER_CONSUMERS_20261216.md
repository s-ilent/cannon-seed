# R1 pass 94 — the trace buffers' consumers: three per-tick scrape
# channels with zero in-image readers, and the channel-role map

Pass 90 pinned the two strcat trace channels (func_80022D9C →
D_800CD1E4, func_80022DE0 → D_800CD3E4, both with the D_800AB280 " "
suffix) and left the buffers' consumers open. This pass closes the
census: there are NO in-image readers at all — the buffers are
debugger-facing per-tick scrapes. All addresses g3_jp unless marked;
docs only, zero tree change.

## 1. The complete accessor set — four lui refs per buffer, nothing else

The TRUE-image census (with pass 93's jal channel) gives each of the
three buffers EXACTLY four lui+lo compositions, and the neighborhood
sweep (0x800CCD00..0x800CD4FF) adds no near-base compositions, no
offset-form readers, no word refs, no gp refs (the buffers sit at
0x800CCFE4/0x800CD1E4/0x800CD3E4, +0x1D78.. beyond $gp 0x800AB26C —
outside gp-reach by construction):

1. the buffer's own append twin (two lui refs each — the a0 setup
   runs twice, once per strcat);
2. the boot driver's embedded pre-call clear (pass 93:
   0x800226C8..0x800226DC, sb zero on the three heads);
3. func_80022FE4's per-frame clear block (0x80023154..0x80023168,
   sb zero ×3, order CD3E4/CD1E4/CCFE4).

That is all. Nothing in the image ever LOADS from the buffers: no
lbu/lh/lw of a buffer address, no draw call receives a buffer
pointer, no pointer table holds one. The strings are written,
appended to, cleared — and scraped by nothing on the disc.

## 2. The append twins: three byte-identical 0x44-byte functions

- func_80022D58 → D_800CCFE4 (channel 0)
- func_80022D9C → D_800CD1E4 (channel 1)
- func_80022DE0 → D_800CD3E4 (channel 2)

Each: frame 0x18; a1 = a0; strcat(buffer, a0); strcat(buffer,
D_800AB280 = " "); return. The triple is instruction-identical
except the buffer address. The EU twins sit at +0x60
(func_80022DC4/0x80022E08/0x80022E4C sites in g3_eu's
func_80022B5C row) with the buffer twins at +0x850
(0x800CD834/0x800CDA34/0x800CDC34).

## 3. The channel-role map (the masked jal census of the callers)

- **Channel 0 (D_800CCFE4) — the HUD/results trace: 11 call sites
  → 11 distinct functions, one append each** — func_80046424 /
  func_8004646C / func_8004649C (the func_80044B4C row's
  results-panel cluster) and func_80046CA0 / func_80046CD4 /
  func_80046E48 / func_80046F38 / func_80046FD0 / func_8004709C /
  func_800475B0 / func_80047694 (the func_80046C30 row's HUD
  cluster) — the pass-78 TEXT-queue / pass-82 rank-row region.
- **Channel 1 (D_800CD1E4) — the SEQUENCE state trace: 10 call
  sites, 0x800429C8..0x80043838** — exactly the harness: inside
  func_800429B8 (state 3 INIT_SEQUENCE), func_80042A20 (state 4
  MAIN_SEQUENCE), func_80042E10 (state 2 WAIT_FOR_START), the six
  phase-arm functions func_80042F18 / func_80043040 / func_800430A4
  / func_80043130 / func_8004323C / func_80043290 (the last is
  pass 88's NEXT_SEQUENCE reset), and func_80043828 (state 5, the
  STAR dispatcher). The pass-90 label vocabulary
  (WAIT_FOR_START/INIT_SEQUENCE/MAIN_SEQUENCE/WAIT_FOR_RESTART/
  STAR_MODE0..7) is the CONTENT of this channel.
- **Channel 2 (D_800CD3E4) — the tick-detail trace: 78 call sites
  → 78 DISTINCT functions, exactly one append each** — the
  entry-beacon pattern: every traced function opens with
  `jal func_80022DE0(label)` at its entry. The set: the 70 work
  functions func_8004053C..func_8004293C (the per-tick worker
  region incl. func_80040460's callees AND func_8004235C — pass
  90's DEFEAT_SET6 emitter, now known to be entry-instrumented;
  its own open — the label STRING's table home — stays open),
  func_80043930 (the STAR mode-0 record walk), and the seven STAR
  mode handlers
  func_80043B5C/80043BDC/80043C68/80043CFC/80043D90/80043E2C/80043EEC.

THE PATTERN ACROSS ALL THREE CHANNELS: 99 traced functions, one
entry beacon each (10 + 11 + 78), each beacon appending that
function's own label string plus the D_800AB280 " " separator. The
instrumentation is a per-function run log, not a free-form printf
surface.

Channel 1 = which state the machine is in; channel 2 = what the
handlers did this tick; channel 0 = what the results panels showed.

## 4. The per-tick scrape lifecycle

The master loop's tail pipeline ends with jal func_80022FE4 (pass
90). func_80022FE4 (0x1CC) = the frame-finalize function: the
D_800ABA94-indexed ×20-stride record walk (the render chain
func_8002F200 / func_8002F660 — pass 76's TEXT consumer —
func_8002EF14 / func_800232D0 / func_8002EF84 / func_8002F09C /
func_8002DABC / func_8002E9F4 / func_8002EC7C / func_8002F488),
then the THREE-BUFFER CLEAR (sb zero ×3, 0x80023154..0x80023168),
then jal func_8002334C and the movie-pump tail (the *(gp) =
D_800AB26C comm-buffer gate check — pass 6's cell — and the
func_8002AB5C movie probe feeding the func_8002AD24 exit path).

So the lifecycle per tick: the states append labels → the frame
renders → the buffers are wiped → repeat. The buffers never
accumulate; they hold only the CURRENT tick's trace. The kernel-side
answer to "who consumes them": nobody on the disc — the channels are
a RAM-scrape interface (a debugger or a RAM viewer reads
0x800CCFE4/0x800CD1E4/0x800CD3E4 directly; the game only writes).

## 5. What this changes in the books

- Pass 90's trace-channel consumer question closes: no in-image
  readers, by census (all four channels: exact words, lui
  compositions, near-base neighborhoods, gp — empty).
- The 99 append call sites (11 + 10 + 78) are now a map of the
  game's own debug instrumentation — 99 functions, one entry beacon
  each (every STAR mode handler, every sequence state and phase
  arm, the HUD cluster, the work region, and the DEFEAT_SET6
  emitter). Any future decode of a 0x8004xxxx function can check
  this list to know whether the function traces and through which
  channel.
- The func_80022FE4 body gains its second half (the render chain +
  the clear block + the movie-pump tail) — the frame-finalize role
  complements pass 76's consumer decode (func_8002F660 inside it).
- The mainmenu-boot driver's pre-call clear (pass 93) + the
  per-frame clear (func_80022FE4) = the two wipe points of the
  scrape lifecycle.
