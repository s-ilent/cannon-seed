# Research log index

The original [TASKS.md](TASKS.md) is retained **verbatim** as the
16,366-line historical laboratory notebook (through 2026-11-21). Its
`## Queued` section was assembled in October and contains **completed,
superseded or owner-gated tasks**; it is **not the current queue**.
Use [STATUS.md](STATUS.md) for the current evidence-qualified picture
and [WORK_QUEUE.md](WORK_QUEUE.md) for new work.

The notebook is valuable as a record of successful experiments,
failed hypotheses, reversals, reproducible byte-match checks and
toolchain incidents. Keep it accessible rather than rewriting or
silently deleting apparent duplicates.

## New game-specific static investigations

- [G3 JP/EU graphics preparation and display-submit atlas (2026-11-22)](research/G3_RENDER_PREP_ATLAS_20261122.md): measured 299-instruction cross-region skeleton over two complete function bodies; buffer-indexed ordering-table clearing, VSync/swap/draw submission, and a non-game formatting false positive. **Static only**; no new retail or runtime witness.
- [G3 HUD font queue and main frame loop (2026-11-22)](research/G3_HUD_QUEUE_FRAME_LOOP_20261122.md): resolves the 20-byte OT record to `GsOT`, reconstructs bounded 10-entry `{text,x,y}` queue and 64-glyph sprites, identifies both first draw callees and traces the JP/EU outer frame loop and mode dispatch. **Static only**.
- [G3 main-mode sequence controller (2026-11-22)](research/G3_MODE_SEQUENCE_ATLAS_20261122.md): enumerates the full JP/EU 8-slot dispatch (7 distinct handlers), identifies named start/main/restart states and nested jump tables, and traces timer/record state transitions. **Static only**; mode-specific OT packet producer remains unproven.
- [G3 FOBJ sprite queue and slave-system dispatch (2026-11-22)](research/G3_FOBJ_SPRITE_PATH_20261122.md): verifies a separate 100-entry/6-byte sprite command queue (JP/EU), 12-way display-state producers, 36-byte GsSPRITE lookup/staging and direct `GsSortSprite` OT edge; distinguishes HUD from later scene geometry. **Static only**.
- [G3 TMD scene geometry to OT (2026-11-22)](research/G3_TMD_GEOMETRY_TO_OT_20261122.md): maps game descriptor traversal, GsLinkObject4, 0x6C world scene records, linked TMD dispatch through named Psy-Q callbacks, 20-byte GPU polygon packets, OT links and GsDrawOt; separates 0x7C projected sprites. **Static only**; EU existing matching C dispatcher is an unadjudicated SDK ownership candidate.
- [G3 communication buffer schema (2026-11-22)](research/G3_COMM_BUFFER_SCHEMA_20261122.md): proves `D_80166360` is the literal "Communication Buffer" (source error string) — a per-frame 0x18-byte request pool with bump allocator `func_8003EE70`, 756-record capacity gate, laser (`mylaser.c` evidence) and object-spawn producer systems, the corrected 15-way dispatch consumption rule (0xE/!bit4 → world, bit4 → projected) and the 0x6C record field map; render arrays are immediate-mode staging rebuilt every frame. **Static only**.
- [G3 producer-side records (2026-11-22)](research/G3_PRODUCER_RECORDS_20261122.md): decodes the two producer pools — the `D_8016B014` object pool (124 slots × 0xAC, two scan bounds 124/74, 256-way type dispatch `D_8008A2F4`, three creation paths, complete field map incl. the per-frame `+0x2A` flag and `+0x64` laser back-link) and the `D_80163944` laser pool (32 × 0x84, `lsr_mode` dispatch, aim/integrate lifecycle, complete field map); fully decodes the `D_800ABBE4` 0x14-row model table, the `func_80024910` offset-directory resolver and the `\DRAGOON\TMD.DAT;1` loader family; **records the negative result that the table setter + loaders are unreached** in the static g3_jp image with the concrete next check. **Static only**.
- [G3 script interpreter + 4-lane rank (2026-11-24)](research/G3_SCRIPT_INTERP_LANE_RANK_20261124.md): decodes the two remaining unnamed slot-4 MAIN_SEQUENCE stage helpers — `func_80044F60` (the per-frame sequence-script interpreter: 0x20-gate, committed-cursor discipline, frame-wait and mode-gated opcodes, short/long command forms) and `func_80044B7C` (the 4-lane descending metric rank with live-mask gating); fully decodes the 46-record command table `D_800772F4`, the per-handler multiplier table `D_80076CEC` (neutral 0x7F), the script stream base `D_800ABA08` and its reset chain `func_80044A90`; EU twins mapped (interpreter `func_80044BC8`, lookup `func_8002F72C`, table `D_80077B34`). **Static only**; the stream content and per-handler semantics are the next read.
- [G3 script stream corpus (2026-11-24)](research/G3_SCRIPT_STREAM_CORPUS_20261124.md): establishes the {frame-gate, payload} pair stream format shared by TWO channels — the pass-12 interpreter (dispatches payloads through the command table) and the newly-identified ticker `func_80042BF0` (blind timeline commits); decodes the selector `func_80044AC0` pointer tables (`D_8008AF9C` 12 / `D_8008B1A8` 24×4-word) and the whole mapped corpus (4 ticker scripts, 9 interpreter scripts incl. twin ladders with present-vs-absent payload sets, 11 default stubs); banks the structured absent-command bands (0x1E..0x21, 0x24, 0x26..0x38, 0xF3..0xFB, long 0x8009/0x800A) as the open question; also decodes the metric collector `func_80044D2C`. **Static only**; corrects two pass-12 flow readings.
- [G3 script absent-command resolution + EU pin (2026-11-25)](research/G3_SCRIPT_ABSENT_COMMANDS_20261125.md): closes both pass-13 open questions at the static-image level — the 38-symbol full-image reference census proves NO second consumer of either cursor, the stream content, or any script label, and NO store ever reaches the command-table region (no runtime patcher); the interpreter's commit is proven unconditional on the dispatch path, so absent commands ADVANCE the stream and short absent commands consume the per-frame once-latch (lifecycle decoded: set before the table walk, cleared each frame by func_800450C4 from the func_80042C90 dispatcher whose 8-slot mode-handler vector D_8008AF1C is newly decoded); the shared counter's clock is found (func_8002334C/384/C8/D8: +2 free-run, or timer−start-offset inside the 10001-timer window — the selector's D_800ABEAC store is the script start offset); the outside-state consumers are classified script-blind (func_80044514 state snapshot, func_80022BBC metric ×10 results formatter); corrects the pass-13 selector formula to mode*48 + slot*4 (mode-major 12-entry groups); pins the COMPLETE EU twin machinery (18 aliases incl. ticker func_80042858, reset func_800446F8, selector func_80044728, short executor func_80044CF0, latch D_800ACDDC) and machine-compares the full EU corpus: region A 4/4 + stubs 14/14 + region B 5/8 byte-twins, with the 3 mode-1 variant scripts the ONLY divergence — JP carries the absent band (0x26..0x38), EU carries present payloads over the SAME frame gates. **Static only**; the absent-band intent stays recorded as two data-shaped readings (silent mode-1 timeline vs stale annotations), no mechanism invented.
- [G3 script note-on semantics (2026-11-25)](research/G3_SCRIPT_NOTE_ON_20261125.md): decodes the handler executor `func_80029FC0` end to end — every dispatchable script command is a psyq **SsUtKeyOn VAB note-on** keyed by the command's handler id (`SsUtKeyOn(vabId, prog, 0, noteByte-0x18, fineByte, volL, volR)` -> per-program voice cache -> `SsUtSetVVol(voice, volL, volR)`, with the mapped error strings "keyon err\n"/"set VVol err\n" at the failure printfs); the callee identity rests on four independent legs (sig-db 27/27 row-start alignment across the whole VMANAGER block, LIBSND.H prototypes incl. the SsUtKeyOnV parameter order, the strings, and the single-caller census proving the game's ENTIRE note-on path runs through the script executor); the multiplier table D_80076CEC is the per-program base volume (corrects pass 12's "rate scale" reading), D_800ABB54/B5C the global L/R volume scalers, the vab id the below-image runtime word at 0x80016600 (the first below-image reference found); the tone bytes (note/fine) live in the runtime-RAM stride-0x20 table D_800CFF88 (values = the open next read); the direct-fire census finds 10 direct callers with hardcoded progs (0x0A/0x0B direct-only with the outlier multipliers x1.39/x0.35, 10 progs unreachable). **Static only; identity recorded, NOT renamed.**
- [G3 sound boot chain (2026-11-25)](research/G3_SOUND_BOOT_CHAIN_20261125.md): closes pass-15's tone-table writer question — the full sound init at 0x80029C24 boots the system end to end: fload3("\SE.VH;1") loads the 0x8620-byte 63-program VAB header, an inlined alignment-selected copy parks it in the BELOW-IMAGE resident region at 0x80016604 (0x80016600 = the vab id word, 0x8001EC24 = the SPU body address — all three survive module swaps), SsVabOpenHead opens it, snd_fload3_TransBody("\SE.VB;1", vabId) streams the body to SPU, and the SsUtGetVagAtr loop (progs 0..0x3D) fills the tone array D_800CFF84..0x800D0744 — whose record bytes +4/+5 are psyq 3.3's VagAtr.center/.shift, exactly what the executor reads as noteByte/fineByte; the voice cache D_800D0744 is written ONLY by the executor's post-keyon store and read ONLY by the keyoff wrapper (strict reference census: 2 real refs JP + 4 EU twins, the earlier loose-sweep "consumers" exposed as byte-column false positives); the boot-chain caller census: slps 0x80021838 / sces 0x80021854 / mainmenu_eu 0x800241AC run the full init, while the g3-family modules boot via the re-attach path only (main 0x80022548 jal word 0x0C00A78B found by a data-row j/jal encoding sweep) — SsInitHot + SsVabFakeHead(resident header, resident vab id, resident SPU addr) + SsVabFakeBody, then the re-attach's OWN SsUtGetVagAtr loop (progs 0..0x3D, reached through the success branch bne -1 → func_80029EC0 that the chunk split hides) re-fills all 62 tone records from the FakeHead-registered resident header — the crt0 bss-zero (0x800ABA8C..0x80171F04) wipes the array per module load and the re-attach repairs it before any script runs: the module-swap sound model closes with no open remainder (a same-window correction to this note's first reading, the pass-14 precedent). **Static only; zero renames.**
- [R3 shared-name decision brief (2026-11-22)](research/R3_SHARED_NAME_DECISION_BRIEF_20261122.md): the owner-gated naming call's options paper — the 13 cross-target names decompose into travelling definition names (Class A: one root C definition, N consumers, 15 by-construction mismatches) and the mainmenu pair-family (Class B: 8 woven-era stale names, uniform twin deltas, empty graveyard stubs); documents the new `func_80030990` sces **asm-row third holder**, the zero-curated/zero-caller reference surface, four options with costs, a four-rule collision policy, and the unchanged parked/laned exceptions. **Read-only; no renames.**
- [R1 pass 50 — the transition table in full (2026-12-11)](research/G3_TRANSITION_TABLE_20261211.md): all eight linear row transitions wait on D_800AC16C marks (0x152..0x21AA) and every one writes step offset 2 (pass 49's "row-specific offsets" refuted); the seven wait stubs are identical epilogue-only returns; the unclamped dispatcher lets scene 0's walk overrun its row into row 1's entries (the flattened-table mechanism); WARP_CHU's tail = damper store + the D_800AC17C demo-bit scan + always-advance; DUCT's tail omits the selector call; the "fail-path" chunks are alternate advance routes (0x21/0x22; func_800413F0 enters row 5 at step 0); the clock cell corrected — no per-tick increment, func_80022EC8 stores 2 * lhu(D_801387C4+0x10) gate-gated plus three zero-resets; D_8008AF9C's full ticker-stream map and all 8 D_8008AF1C handlers named. **Static only; zero renames.**
- [R1 pass 49 — the scene-advance mechanics (2026-12-11)](research/G3_SCENE_ADVANCE_20261211.md): the 12 scene rows are walked linearly by the rows' own final steps — wait for the global frame counter D_800AC16C's per-row mark, write the next row's step offset into D_800AC43C, increment D_800ABE94, jal the target chunk directly; 33 scene-counter writers; func_800423C0 = the jump-to-DEAD path; DEFEAT_SET6 branches via the D_800AC124 timer-value map. **Static only; zero renames.**
- [R1 pass 48 — the pair-half pattern machine (2026-12-11)](research/G3_PAIRHALF_PATTERN_MACHINE_20261211.md): the +0x84 pair-half ROM block = a 0xA-byte emitter-pattern array walked by a cursor; func_80039694 paces on +0x6C, kills on negative entries, and func_800396F0 emits type-0x31 records per entry through the 124-slot allocator; the +0x90 flag dispatch (func_80039268) routes the pair-half-stamped records in; the kind 0x20/0x21 thunks confirmed at the banked single-ref site; +0x84 gains its third flavor, +0x90 and +0x6C mapped. **Static only; zero renames.**
- [R1 pass 47 — the attract step table (2026-12-11)](research/G3_ATTRACT_STEP_TABLE_20261211.md): D_8008AEDC = 12-scene x 62-step 2-D jump table, every step names its script (the nine stage families + VICTORY/DEFEAT/DEAD rows; the five D_800AB9xx bare stage-name literals resolve pass 43's AB-page residue); the tick chain = mode vector D_8008AF1C slot 4 -> func_80042A20 (MAIN_SEQUENCE, hold gate D_800ABF9C) -> func_80040460 (+2 tick, three-way gate, outcome rows ungated) -> func_800404D8 jalr -> the pass-45 orchestrator; D_8008AF0C = the paired per-mode halfword table. **Static only; zero renames.**
- [R1 pass 46 — the attract-timeline sequencer cells (2026-12-10)](research/G3_ATTRACT_SEQUENCER_CELLS_20261210.md): closes pass 42's per-cell residue — D_800AC43C = the per-scene step index (func_800404D8 jalr's the 2-D step table D_8008AEDC[scene][step], scene axis = the checkpoint counter D_800ABE94; 31 chunks increment; launcher resets), D_800AC494 = the attract gate (11 arm chunks sh 1, reset chunks sh 0) gating the script clock (func_8002334C) and fire control (func_8003F658), EU twins event-identical at +0x850. **Static only; zero renames.**
- [R1 pass 45 — the object pool's head machinery (2026-12-10)](research/G3_FOBJ_POOL_HEAD_AND_SPAWN_20261210.md): closes the FOBJ loader-side question — nothing loads D_8016B014 from disc; 27 static allocator sites in the dispatcher row fill it in-process (12 via the 74-slot bound, 15 via the 124-slot bound); the pass-44 pump walks only the first 4 slots (s1 < 4), the pool layers into 62 x 0x158 pair-records (the mfhi alignment test selects D_800AB994[0/1] into +0x84 — a second writer of the clone-link field), the live def-spawn family is the dispatcher row's func_800360F4 -> func_80036210 (def+0x2C key, +0x28 = 1), the per-tick orchestrator func_80042A78 runs the 124-slot sweeper walk TWICE per tick around the phase cell, and the banked def-spawn machine func_800312E4/func_80031338 is recorded as statically unreached (reachability erratum; body decode stands). **Static only; zero renames; EU untouched (residue).**
- [R2 shared-SDK C-row classification sample (2026-11-23)](research/G3_R2_SOURCE_REUSE_CLASSIFICATION_20261123.md): the first bounded R2 passes — pass 1: 16 shared C rows (x5–x8 target instances) fully read and tiered from the live coverage JSON: 7 semantic_c (LIBGS/LIBSND walkers+setters), 9 asm_preserved (the whole sampled GTE math family, asm by toolchain necessity), 0 hybrid; pass 2: the origin-unattributed C frame — the g3_jp 0x1CC hand-asm four-up is GAME-owned recursive triangle-subdivision rendering, SetVertex0-2/ReadSZfifo3/4 are SDK members in an evidence gap, and func_800642A0 (g3_eu) is the first live hybrid (real decompiled SPU-init driver, zero-byte barrier asm); pass 3: the g3_eu/mainmenu_eu unattributed-C singletons — 13 rows fully read and placed (11 semantic_c: the palette-fade wrapper family, CD glue, init-driver wrappers; 2 hybrid: the identity-proven SVM init func_80067690 and the _SN_write write-all loop); pass 4 (same window): the mainmenu_eu 8-byte mini family — 8 empty void rows, the empty body IS the retail return; pass 5 (same window): the wave/fifo INSTANCE registration — all 30 pending instances of pass 2's classifications at the four lane-free targets (g3_eu 9, mainmenu_eu 6, g3org_jp 9, g3org_eu 6; wave 16/20 instances, every body byte-identical to g3_jp func_8005A13C modulo the row name; fifo 19 instances), placements double-checked against the live report and target YAMLs, mainmenu_jp lane-owned; mainmenu_eu's unattributed-C frame fully reviewed AND registered (4,224/4,224), g3_eu's only unreviewed unattributed-C rows are the two gated ones, the g3org singleton populations are the last unregistered non-lane frames. Registry 90 entries (34 semantic_c / 5 hybrid / 51 asm_preserved, 22,092 reviewed bytes). **Read-only; no source/yaml/oracle change; not a retail witness.**

## Fast navigation

```sh
# List dated historical research windows without opening the whole file:
rg -n '^## 2026-' docs/TASKS.md | tail -60

# Find one exact function, problem class or tool:
rg -n -i 'func_8006AF70|SsSetTickMode' docs/TASKS.md
rg -n -i 'carve-name|--adjudicate|name==VMA' docs/TASKS.md
rg -n -i 'SpuVmDamperOn|VM_DON|memclr' docs/TASKS.md
rg -n -i 'ORACLE DOWN|guarded-cc1|rehydrate' docs/TASKS.md

# Look at a bounded section (use the actual line numbers from rg):
sed -n '16354,16365p' docs/TASKS.md
```

## Where the reliable starting evidence lives

| Topic | Primary references | State/reading guidance |
| --- | --- | --- |
| **Most recent work** | TASKS.md, November 21 final window (`cron-202611211415`), [last recorded section](TASKS.md) | Six VM_DON C-row repaints and final non-lane name sweep, `a13c6f92`; 8/8 historical oracle reported |
| Region/executable maps and provenance | [RECON.md](RECON.md), [LOADMAP.md](LOADMAP.md) | Measure with current configs and committed SHA-1 witnesses; legacy prose may describe prior carve |
| The actual compiler/assembler pipeline | [TOOLCHAIN.md](TOOLCHAIN.md), [CI.md](CI.md), tools/toolchain_preflight.py | Current effective guarded compiler **overrides stock-cc1 descriptions**; source-only CI does not assert retail match |
| Carve-name repair and exception classes | TASKS.md November 18–21, tools/audit_c_names.py, config/sdk_anchors.txt, config/symbols.curated.txt | 75 historical mismatches were **not** 75 unattended rename opportunities; see [WORK_QUEUE.md](WORK_QUEUE.md) |
| Cross-region identity and matching | tools/pair_report.py, tools/near_twin_census.py, docs/MATCHING.md | Requires live witnessed baselines/build ELFs; identity percentages do not prove function ownership |
| SDK member ownership, archives, relocations | tools/sdk_members.py, tools/omf_pubsyms.py, tools/sdk_anchors.py | Distinguish real Psy-Q members, veneers, game code and library member tails |
| Main-menu continuation web | [FABRIC.md](FABRIC.md) | Addresses and frame/continuation assumptions already investigated; read before another flattening or naive C conversion |
| Read-only game-code boundaries | [GRID.md](GRID.md), [G3 render path](research/G3_RENDER_PREP_ATLAS_20261122.md), [HUD + frame loop](research/G3_HUD_QUEUE_FRAME_LOOP_20261122.md), tools/invariant_census.py, tools/xref_census.py | Preparation/submission incoming callers, typed OT record and two HUD callees now resolved; next is game-mode dispatch table and gameplay ownership |
| Unit-code diff and postprocessing | [CC_POST_RULE_CLASSES.md](CC_POST_RULE_CLASSES.md), tools/wordmap.py, tools/cc_post.py | Many speculative register/allocation fixes already tested; no fresh attempt without a new hypothesis |
| Disc recovery and parked oracle work | [DISC_RETURN_RUNBOOK.md](DISC_RETURN_RUNBOOK.md) | **Landing ladder mostly closed**, Phase C remains owner-gated; don't restart retired Phase D/E/F/H |
| Runtime evidence | [RUNTIME.md](RUNTIME.md) | Optional observed execution only, not full program coverage or proof of match |

## Recent chronology / supersession map

- **October 15–24:** initial Psy-Q windows, symbol adoptions and scan
  campaign. The opening TASKS.md `## Queued` section still describes
  parts of this campaign, including partial 5/8 scan status that later
  entries explicitly superseded.
- **Late October–early November:** sector-frame extraction correction,
  deep linker/assembler research, maspsx patch classes and large
  SDK-linked member campaign. Match claims were repeatedly corrected
  when baseline provenance or compiler fallbacks changed.
- **November 6–9:** the seven `SsVabOpenHeadWithMode` targets and
  name-respelling/zero-edit/shared-merge campaigns. Recent entries
  explicitly mark ZEROEDIT, SHAREDMERGE, RESPELL, RIDER and SELF
  queues **complete**. Do not relaunch them from older subheadings.
- **November 17–18:** carve-name discrepancy investigations and
  scoped cleanup; the clean-extract carrier-list issue closed.
- **November 21, first windows:** `tools/audit_c_names.py`
  `--adjudicate` tool landed; the original name mismatch counts were
  divided into shared, SDK-parked, own-name-holder and real carve cases.
  Six C-row VM_DON renames were prepared, temporarily blocked while
  the witnessed oracle was unavailable.
- **November 21, final window:** oracle recovered from preserved CHD
  inputs; six VM_DON copies landed; g3_eu and mainmenu_eu non-lane stale
  C families repaired; last log reports **8/8 full-image matching
  at `a13c6f92`** and explicitly parks remaining cases.
- **November 22 documentation review:** [STATUS.md](STATUS.md) and
  [WORK_QUEUE.md](WORK_QUEUE.md) become the current entry points.
  Separately, CI and toolchain integrity were improved in
  `dfd10e79` and `2d5e0673` but the retail 8/8 gate has **not
  been independently rerun on those newer commits**.

## Writing future research

Prefer a focused file for new subsystem evidence, with:
target/ROM/VA, original file or yaml rows, exact cross-region mapping,
verified/inferred/refuted labels, a concise conclusion, and the next
specific research question. Cross-link it here and update
[WORK_QUEUE.md](WORK_QUEUE.md) when a task closes.

Do not grow the two-million-character TASKS.md just to narrate
every compiler experiment or duplicate an older checkpoint. Existing
historical contents remain available for citation and provenance.
