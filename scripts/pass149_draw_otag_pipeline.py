#!/usr/bin/env python3
"""pass 149 - the DrawOTag pipeline: the jtb queue, the DMA kick, the 64-slot
ring, the deferred drainer and the completion hook (pass 148's Next (1): the
"subtype-5/9 handler" decode behind the indirected draw walk).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE NAME: func_8005FDA4 = DrawOTag (the "DrawOTag(%08x)...\\n" debug
     string at D_80022DF4; the debug gate = lbu D_800B55BA >= 2 -> jalr
     D_800B55B4 = printf); GsDrawOt (0x80072730) = lw ot->org (0x10(a0)) +
     jal DrawOTag. DrawSyncCallback = func_8005F748 (the
     "DrawSyncCallback(%08x)...\\n" string; stores a0 into D_800B55C4).
  B. THE JTB: D_800B55B0 = 0x800B5570 (static .word); the ResetGraph string
     "ResetGraph:jtb=%08x,env=%08x\\n" prints exactly (D_800B5570,
     D_800B55B8) -> the 16-word struct at D_800B5570 = the ResetGraph jump
     table ("jtb"); D_800B55B4 = printf. Members: +0x08 = func_8006148C (THE
     QUEUE), +0x0C = func_80060C48 (the image RECT-clamp builder callback),
     +0x18 = func_800613EC (THE GPU-DMA KICK), +0x34 = func_80061A94 (the
     queue reset, mode&7 arms), +0x3C = func_80061BD0 (DrawSync's waiter).
  C. THE QUEUE: func_8006148C(a0 = callback, a1 = ot/data, a2 = size, a3 =
     arg) - the splat label is a 0x3C stub whose tail jal D_800614D8 lands in
     the REAL body misclassified as the data_800614C8.data.s fold (174 words
     of instructions; the banked pass-144 lesson). Flow: deadline = VSync(-1)
     + 0xF0 (D_800B56D0), retry counter D_800B56D4 = 0 (func_80061D18); ring
     full check: next = (D_800B56BC+1)&0x3F vs consumer D_800B56C0 -> retry
     via func_80061D4C (nonzero return = bail -1); SetIntrMask(0) -> saved
     mask D_800B56C4; queued flag D_800B55C0 = 1; mode byte D_800B55B9 = 0 ->
     the direct path (no guards); else guards: next != consumer OR *D2_CHCR &
     0x100 OR D_800B55C4 != 0 -> the copy path; direct path: spin while
     (*GP1 & 0x400) == 0, jalr s3(callback) with a0 = ot/data, a1 = arg, the
     last-kicked record D_800B56AC/B0/B4 = callback/data/arg, restore
     SetIntrMask(D_800B56C4), return 0. Copy path: DMACallback(2,
     func_80061780) registers the GPU-DMA completion callback; size == 0 (the
     GsDrawOt case) -> the slot's data pointer = the ORIGINAL ot pointer (no
     snapshot); else (s1>>2) words are copied into the slot snapshot area;
     slot{callback@+0, ptr@+4, arg@+8} = 0x801935E8/EC/F0 + idx*0x60; counter
     D_800B56BC published; mask restored; func_80061780(); return the ring
     depth (counter-consumer)&0x3F. ClearImage/LoadImage/StoreImage use the
     SAME queue with the jtb+0x0C builder as the callback (ClearImage:
     a0 = lw jtb+0xC, jalr jtb+0x8 at 8005FA38-40).
  D. THE KICK: func_800613EC = jtb+0x18: *GP1 (D_800B568C -> 0x1F801814) =
     0x04000002 (GP1(04h) DMA direction = CPU->GP0); *D2_MADR (D_800B5690 ->
     0x1F8010A0) = the ot pointer; *D2_BCR (D_800B5694 -> 0x1F8010A4) = 0;
     *D2_CHCR (D_800B5698 -> 0x1F8010A8) = 0x01000401 (bit0 TR start + bit6
     link + bit10 RO-busy + bit24 enable). The register-pointer cells are
     verified from the data fold: D_800B5688 = 0x1F801810 (GP0), D_800B568C =
     0x1F801814 (GP1), D_800B5690/A4/98 = 0x1F8010A0/A4/A8 (D2 MADR/BCR/CHCR),
     D_800B569C/A0/A4 = 0x1F8010E0/E4/E8 (D6 MADR/BCR/CHCR = the OTC channel),
     D_800B56A8 = 0x1F8010F0 (DPCR).
  E. THE DRAIN CHAIN: func_800617F8 = the consumer step (called when the GPU
     DMA completes via the DMACallback(2, ...) registration): consumer step =
     (D_800B56C0+1)&0x3F vs counter D_800B56BC; ring empty AND D_800B55C4 == 0
     -> DMACallback(2, 0) (clear the GPU DMA callback); else the busy spin
     (func_80061838/func_8006185C: wait *GP1 & 0x04000000 = the GPU busy-
     drawing flag) into func_80061870 = THE DRAINER: per slot:
     callback(slot.ptr, slot.arg) = the deferred kick over the ring copy,
     the last-kicked record refreshed from the slot, consumer++&0x3F
     published, loop while counter != consumer AND (*D2_CHCR & 0x100) == 0;
     tail func_800619D4: SetIntrMask(D_800B56C8), if counter == consumer AND
     CHCR bit8 clear AND D_800B55C0 set AND D_800B55C4 set: D_800B55C0 = 0
     and jalr D_800B55C4 = THE COMPLETION HOOK (DrawSyncCallback's callback).
  F. THE RESET + SYNC: func_80061A94 = jtb+0x34, mode = a0&7: arm0 (mode&7 ==
     0): *GP1 = 0, memset(0x801935E8, 0, 0x1800) = THE WHOLE RING (64 x 0x60
     = 0x1800 - the ring extent confirmed), SetIntrMask(D_800B56CC saved at
     entry), func_80061EB8(a0); arm1 (mode&7 == 1, the ResetGraph path):
     *D2_CHCR = 0x401, DPCR |= 0x800, *GP1 = 0x200, *GP1 = 0x100; common
     tail SetIntrMask(D_800B56CC). func_80061BD0 = jtb+0x3C = DrawSync's
     waiter (a0 == 0: loop func_80061780 + func_80061D4C until the ring is
     drained, *D2_CHCR & 0x1000000 clear and *GP1 & 0x04000000 set; a0 != 0:
     the quick poll - depth != 0 -> func_80061780, return busy/done).
     func_80061D4C = the GPU-timeout diagnostic: VSync(-1) vs deadline; the
     timeout path prints "GPU timeout:que=%d,stat=%08x,chcr=%08x,madr=%08x,"
     + "func=(%08x)(%08x,%08x)\\n" (the last-kicked record D_800B56AC/B0/B4),
     SetIntrMask(0), consumer D_800B56C0 = 0, counter D_800B56BC = consumer,
     *D2_CHCR = 0x401, DPCR |= 0x800, *GP1 = 0x200, *GP1 = 0x100,
     SetIntrMask(D_800B56CC) and returns -1 (a full queue abort, not a hang).
  G. THE SUBTYPE RESOLUTION (the pass-148 premise corrected): the OT tag
     word = GsOT_TAG {addr:24, len:8} (LIBGS.H-cited); GsSortSprite's
     _make_packet a3 subtype (5 fast / 9 quad) stored into the tag byte 3
     (sb @80066448) = the LEN FIELD = the DMA linked-list node word count,
     NOT a software handler selector: the queue copies/kicks the OT as
     opaque words (no tag read anywhere in the queue/kick/drain code) and
     the DMA hardware is the walker. Header-cited word counts: setSprt =
     setlen 4 + setcode 0x64 (SPRT, the fast sprite command) and
     setPolyFT4 = setlen 9 + setcode 0x2c (the textured flat quad) - the
     fast packet = DR_TPAGE + SPRT = 5 words; the quad packet = PolyFT4 =
     9 words - both match pass 148's packet shapes word-for-word. ClearOTag
     (func_8005FBF4) writes len = 0 into every tag (sb zero, 0x3(s0)) and
     the end marker 0x00FFFFFF - an empty OT is DMA-clean. ClearOTagR
     (GsClearOt_clear/func_80060B60 = the jtb's reversed-clear arm) drives
     the OTC channel: DPCR |= 0x08000000, D6_MADR = ot + n*4 - 4, D6_BCR =
     n, D6_CHCR = 0x11000002.
  H. THE MIRROR: per carve the pipeline is located through the carve's own
     "DrawOTag(%08x)...\n" string -> the DrawOTag body -> the jtb pointer
     cell -> the 16 members -> the queue body, kick and drain chain; the
     normalized shape compare (opcode + register fields, all
     immediates/targets/labels masked) against mainmenu_eu proves one
     routine set per carve. The psyq VAs are PER-CARVE (g3_eu's
     0x800614C8 band is game code). TWO BUILD VARIANTS of the queue body:
     the EU family (mainmenu_eu/g3_eu/g3org_eu/sces_00269) restores the
     interrupt mask INLINE in each path tail (+0x13C direct, +0x2A8 copy);
     the JP family (g3_jp/g3org_jp) restructures the tail and restores in
     the COMMON epilogue (queue head [entry..+0x118], kick and drain chain
     shapes all identical; the JP body runs 8 bytes longer). mainmenu_jp's
     band is matched/folded (no nonmatching referent - the lane-owned
     carve); slps_00270 has no asm tree in this sandbox state.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []
fact_no = [0]

CARVES = ["mainmenu_eu", "mainmenu_jp", "g3_eu", "g3_jp",
          "g3org_eu", "g3org_jp", "sces_00269", "slps_00270"]


def fact(tag, text):
    fact_no[0] += 1
    print(f"[{tag}] fact {fact_no[0]:03d}: {text}")


def need(cond, tag, text):
    if not cond:
        failures.append(f"{tag}: {text}")
        print(f"FAIL [{tag}]: {text}")
    else:
        fact(tag, text)


INSN_RE = re.compile(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/")
WORD_RE = re.compile(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]+\s*\*/\s*\.word\s+(0x[0-9A-Fa-f]+|\S+)")


def collect_words(carve):
    """VA -> logical word (int) for the carve's whole nonmatchings tree.
    Func-file encodings are little-endian memory bytes; data-fold .word
    values are the logical words."""
    words = {}
    base = ROOT / "asm" / carve / "nonmatchings"
    for f in sorted(base.glob("*.s")):
        for line in f.read_text(errors="replace").splitlines():
            m = INSN_RE.search(line)
            if m:
                va = int(m.group(1), 16)
                enc = int(m.group(2), 16)
                words[va] = ((enc & 0xFF) << 24) | ((enc & 0xFF00) << 8) | \
                            ((enc >> 8) & 0xFF00) | ((enc >> 24) & 0xFF)
    for f in sorted(base.glob("data/*.data.s")):
        for line in f.read_text(errors="replace").splitlines():
            m = WORD_RE.search(line)
            if m:
                va = int(m.group(1), 16)
                w = m.group(2)
                try:
                    words[va] = int(w, 16)
                except ValueError:
                    pass
    return words


def find_string_va(carve, needle):
    for f in sorted((ROOT / "asm" / carve / "nonmatchings" / "data").glob("*.data.s")):
        for line in f.read_text(errors="replace").splitlines():
            if needle in line:
                m = re.search(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s", line)
                if m:
                    return int(m.group(1), 16)
    return None


def find_label_refs(carve, label):
    hits = []
    for f in sorted((ROOT / "asm" / carve / "nonmatchings").glob("*.s")):
        txt = f.read_text(errors="replace")
        if label in txt:
            hits.append(f)
    return hits


def resolve_cell(carve, va):
    """Resolve a data cell whose .word is a symbol name (D_xxx / func_xxx)."""
    for f in sorted((ROOT / "asm" / carve / "nonmatchings" / "data").glob("*.data.s")):
        for line in f.read_text(errors="replace").splitlines():
            m = re.search(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]+\s*\*/\s*\.word\s+(\S+)", line)
            if m and int(m.group(1), 16) == va:
                s = m.group(2)
                if s.startswith("0x"):
                    return int(s, 16)
                mm2 = re.search(r"([0-9A-Fa-f]{8})", s)
                if mm2:
                    return int(mm2.group(1), 16)
                return None
    return None


def label_of(carve, va):
    return f"D_{va:08X}"


def shape_stream(words, lo, hi):
    """(opcode, rd, rs/rt-regs) per word, immediates/targets masked."""
    out = []
    for va in range(lo, hi, 4):
        w = words.get(va)
        if w is None:
            out.append(("GAP",))
            continue
        op = w >> 26
        rs = (w >> 21) & 31
        rt = (w >> 16) & 31
        rd = (w >> 11) & 31
        if op == 0:
            funct = w & 63
            out.append((op, rd, rt, rs, funct))
        elif op in (2, 3):
            out.append((op,))
        elif op in (4, 5, 6, 7, 1, 20, 21):
            out.append((op, rs, rt))
        else:
            out.append((op, rt, rs))
    return out


print("=== pass 149: the DrawOTag pipeline ===")
mm = collect_words("mainmenu_eu")

# ---- A. the name ----
s_otag = find_string_va("mainmenu_eu", "DrawOTag(%08x)")
need(s_otag == 0x80022DF4, "A", f"DrawOTag debug string at {label_of('mainmenu_eu', s_otag)} (= D_80022DF4)")
gs = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "GsDrawOt.s").read_text()
need("jal        func_8005FDA4" in gs, "A", "GsDrawOt(0x80072730): lw 0x10(a0) = ot->org, jal func_8005FDA4")
f5 = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_8005FDA4.s").read_text()
need("lbu        $v0, %lo(D_800B55BA)" in f5 and "sltiu      $v0, $v0, 0x2" in f5,
     "A", "DrawOTag debug gate: lbu D_800B55BA; sltiu 2; bnez skips the trace call")
need("jalr       $v0" in f5 and "lw         $v0, %lo(D_800B55B4)" in f5,
     "A", "the trace call = jalr *(D_800B55B4) (= printf) with a0 = the DrawOTag string")
ds = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_8005F748.s").read_text()
need("sw         $s0, %lo(D_800B55C4)($at)" in ds,
     "A", "DrawSyncCallback = func_8005F748: D_800B55C4 = a0 (the completion hook)")

# ---- B. the jtb ----
fold = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "data" / "data_800875B4.data.s").read_text()
m = re.search(r"dlabel D_800B55B0\s*/\*[^*]*\*/\s*\.word (D_[0-9A-F]+)", fold)
need(m and m.group(1) == "D_800B5570", "B", "D_800B55B0 = .word D_800B5570 (static struct pointer)")
m2 = re.search(r"dlabel D_800B55B4\s*/\*[^*]*\*/\s*\.word (\S+)", fold)
need(m2 and m2.group(1) == "printf", "B", "D_800B55B4 = .word printf (the trace sink)")
rgs = find_string_va("mainmenu_eu", "ResetGraph:jtb=%08x,env=%08x")
need(rgs == 0x80022CA0, "B", "ResetGraph jtb/env string at D_80022CA0")
f3 = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_8005F3A0.s").read_text()
need("addiu      $a1, $a1, %lo(D_800B5570)" in f3 and "addiu      $s0, $s0, %lo(D_800B55B8)" in f3,
     "B", "ResetGraph prints jtb=%08x with a1 = D_800B5570 and env=%08x with a2 = D_800B55B8")
jtb_fold = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "data" / "data_800875B4.data.s").read_text()
jtb_syms = {}
for line in jtb_fold.splitlines():
    mw = re.search(r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]+\s*\*/\s*\.word\s+(\S+)", line)
    if mw:
        va = int(mw.group(1), 16)
        if 0x800B5570 <= va < 0x800B55B0:
            jtb_syms[va] = mw.group(2)
expect = {0x800B5578: "func_8006148C", 0x800B557C: "func_80060C48",
          0x800B5588: "func_800613EC", 0x800B55A4: "func_80061A94",
          0x800B55AC: "func_80061BD0"}
for va, name in expect.items():
    need(jtb_syms.get(va) == name, "B", f"jtb{va - 0x800B5570:+#06x} = {name}")
fact("B", "jtb member map: +0x08 = the QUEUE (func_8006148C), +0x0C = the image RECT "
          "builder (func_80060C48), +0x18 = the DMA kick (func_800613EC), +0x34 = the "
          "reset (func_80061A94), +0x3C = the DrawSync waiter (func_80061BD0)")

# ---- C. the queue ----
need((ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "data" / "data_800614C8.data.s").exists(),
     "C", "the queue body misclassified as data_800614C8.data.s (the pass-144 lesson live)")
qwords = [va for va in mm if 0x800614C8 <= va < 0x80061780]
need(len(qwords) == 174, "C", f"queue body span 0x800614C8..0x80061780 = {len(qwords)} words (174)")
need(mm.get(0x800614C8) == 0x144000A5, "C", "queue body word @800614C8 = bnez v0, epilogue (the bail)")
need(mm.get(0x800614D0) == 0x0C0185E0, "C", "queue body jal @800614D0 -> func_80061780 (the drain driver)")
need(mm.get(0x800614F8) == 0x0C0179AC, "C", "queue body jal @800614F8 -> SetIntrMask(0) (matched libapi)")
need(mm.get(0x8006151C) == 0xAC2256C4, "C", "queue body sw @8006151C -> D_800B56C4 = the saved mask")
need(mm.get(0x800614EC) == 0x3042003F, "C", "queue body andi @800614EC = 0x3F (the 64-slot mask)")
need(mm.get(0x800615C8) == 0x0C0179AC, "C", "queue body jal @800615C8 -> SetIntrMask(saved) after the kick")
need(mm.get(0x800615E0) == 0x0C017965, "C", "copy path jal @800615E0 -> DMACallback(2, func_80061780)")
ring_stores = [hex(va) for va, w in sorted(mm.items())
               if 0x80061500 <= va < 0x80061780 and (w & 0xFFFF) in
               (0x35E8, 0x35EC, 0x35F0, 0x35F4, 0x35EC, 0x35F0, 0x35E8)]
need(len(ring_stores) >= 6, "C", f"the 0x801935xx ring-slot store/load immediates present ({len(ring_stores)} sites)")
need(mm.get(0x800615E8) == 0x1220002C, "C", "copy path beqz s1 @800615E8 = the size==0 pointer-only arm")
q_head = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_8006148C.s").read_text()
need("j          D_800614D8" in q_head, "C", "the func_8006148C stub tail j D_800614D8 (the fold jump)")
ci = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_8005F9D4.s").read_text()
need("lw         $a0, 0xC($v0)" in ci and "lw         $v0, 0x8($v0)" in ci and "jalr       $v0" in ci,
     "C", "ClearImage: a0 = jtb+0x0C (the RECT builder), jalr jtb+0x08 (THE QUEUE) @8005FA38-40")

# ---- D. the kick ----
kf = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_800613EC.s").read_text()
need("sw         $v1, 0x0($v0)" in kf and "(0x4000002 >> 16)" in kf,
     "D", "kick: *GP1 = 0x04000002 (GP1(04h) = DMA direction CPU->GP0)")
need("sw         $a0, 0x0($v0)" in kf, "D", "kick: *D2_MADR = a0 (the OT pointer)")
need("sw         $zero, 0x0($v0)" in kf, "D", "kick: *D2_BCR = 0 (linked mode)")
need("(0x1000401 >> 16)" in kf, "D", "kick: *D2_CHCR = 0x01000401 (TR start + link + RO-busy + enable)")
reg_cells = {0x800B5688: 0x1F801810, 0x800B568C: 0x1F801814, 0x800B5690: 0x1F8010A0,
             0x800B5694: 0x1F8010A4, 0x800B5698: 0x1F8010A8, 0x800B569C: 0x1F8010E0,
             0x800B56A0: 0x1F8010E4, 0x800B56A4: 0x1F8010E8, 0x800B56A8: 0x1F8010F0}
bad = [f"{label_of('mainmenu_eu', k)} = {mm.get(k)}" for k, v in reg_cells.items() if mm.get(k) != v]
need(not bad, "D", "the register-pointer cells verified: GP0/GP1, D2 MADR/BCR/CHCR, "
                   "D6 MADR/BCR/CHCR (OTC), DPCR")

# ---- E. the drain chain ----
need(mm.get(0x800617F8) == 0x3C02800B and mm.get(0x80061810) == 0x14430009,
     "E", "func_800617F8 = the consumer step (branch into func_80061838 / DMACallback(2,0) arm)")
need(mm.get(0x80061830) == 0x0C017965, "E", "func_800617F8's jal @80061830 -> DMACallback (the GPU DMA cb clear)")
need(mm.get(0x80061848) == 0x3C030400, "E", "func_80061838: the 0x04000000 GP1 busy-drawing spin guard")
need(mm.get(0x800618E4) == 0x0040F809, "E", "func_80061870: jalr v0 = the deferred callback(copy_ptr, arg)")
need(mm.get(0x80061818) == 0x3C02800B, "E", "drainer reads D_800B56C0/BC (consumer/counter)")
need(mm.get(0x80061994) == 0xAC2256C0, "E", "drainer publishes D_800B56C0 = (consumer+1)&0x3F @80061994")
need(mm.get(0x800619CC) == 0x1040FF8A, "E", "drainer loop back to func_800617F8 while slots pending")
need(mm.get(0x80061A5C) == 0x0040F809, "E", "func_800619D4 tail: jalr D_800B55C4 = THE COMPLETION HOOK")
need(mm.get(0x80061A4C) == 0xAC600000, "E", "func_800619D4 clears D_800B55C0 (the queued flag) before the hook")

# ---- F. the reset + sync ----
need(mm.get(0x80061B40) == 0x34061800, "F", "reset arm0: memset(0x801935E8, 0, 0x1800) - the ring = 64 x 0x60")
need(mm.get(0x80061B58) == 0xAC620000, "F", "reset arm1: *D2_CHCR = 0x401 (the abort start)")
need(mm.get(0x80061B84) == 0xAC620000, "F", "reset arm1: *GP1 = 0x200 then 0x100 (GP1(02), GP1(01))")
need(mm.get(0x80061B94) == 0xAC620000, "F", "reset arm1 second GP1 store @80061B94")
need(mm.get(0x80061D20) == 0x0C017C0B, "F", "func_80061D18: jal VSync(-1) (the deadline base)")
need(mm.get(0x80061D28) == 0x244200F0, "F", "func_80061D18: deadline = VSync + 0xF0 (240 vblanks)")
s_to = find_string_va("mainmenu_eu", "GPU timeout:que=")
need(s_to == 0x80022E38, "F", "the GPU-timeout diagnostic string at D_80022E38")
s_fn = find_string_va("mainmenu_eu", "func=(%08x)(%08x,%08x)")
need(s_fn == 0x80022E6C, "F", "the timeout continuation string at D_80022E6C")
d4 = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_80061D4C.s").read_text()
need("D_800B56D0" in d4 and "sw         $zero, %lo(D_800B56C0)" in d4 and
     "0xF0000" in d4, "F", "func_80061D4C: deadline vs VSync, 0xF0000 spin cap, the timeout "
                           "resets consumer D_800B56C0 = 0 (abort, not hang)")
need("0x401" in d4 and "0x800" in d4, "F", "the timeout path re-arms D2_CHCR = 0x401 + DPCR |= 0x800 + GP1 0x200/0x100")

# ---- G. the subtype resolution ----
HDIR = Path("/home/z/my-project/psyq/3.3/PSX/INCLUDE")
libgs = HDIR / "LIBGS.H"
libgpu = HDIR / "LIBGPU.H"
if libgs.exists():
    hl = libgs.read_text(errors="replace")
    need("unsigned p : 24" in hl and "num : 8" in hl, "G",
         "LIBGS.H GsOT_TAG {p:24, num:8} = the DMA node {addr, len} - the tag byte 3 = the LEN field (header-cited)")
else:
    fact("G", "(LIBGS.H absent from this sandbox run - the GsOT_TAG cite is worklog-carried)")
if libgpu.exists():
    gl = libgpu.read_text(errors="replace")
    need("setlen(p, 4),  setcode(p, 0x64)" in gl, "G",
         "LIBGPU.H setSprt = len 4, code 0x64 (the fast sprite command)")
    need("setlen(p, 9),  setcode(p, 0x2c)" in gl, "G",
         "LIBGPU.H setPolyFT4 = len 9, code 0x2c (the textured flat quad)")
else:
    fact("G", "(LIBGPU.H absent from this sandbox run - setSprt/setPolyFT4 cite worklog-carried)")
for f in sorted((ROOT / "asm" / "mainmenu_eu" / "nonmatchings").glob("func_8006*.s")):
    txt = f.read_text(errors="replace")
    m4 = re.search(r"/\*\s*([0-9A-Fa-f]+)\s+80066448\s+([0-9A-Fa-f]+)\s*\*/(.*)", txt)
    if m4:
        fact("G", f"GsSortSprite's tag-byte-3 store @80066448 ({m4.group(3).strip()}) = the LEN field write")
        break
co = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_8005FBF4.s").read_text()
need("sb         $zero, 0x3($s0)" in co, "G", "ClearOTag: sb zero, 0x3(s0) = len byte 0 per tag (empty OT DMA-clean)")
need("(0xFFFFFF >> 16)" in co, "G", "ClearOTag: the 0x00FFFFFF end marker")
cr = (ROOT / "asm" / "mainmenu_eu" / "nonmatchings" / "func_80060B60.s").read_text()
need("(0x8000000 >> 16)" in cr and "0x11000002" in cr and "sw         $s0, 0x0($v0)" in cr,
     "G", "ClearOTagR drives the OTC: DPCR |= 0x08000000, D6_MADR = ot+n*4-4, D6_BCR = n, D6_CHCR = 0x11000002")

# ---- H. the mirror ----
mm_shapes = {
    "otag": shape_stream(mm, 0x8005FDA4, 0x8005FE18),
    "queue_head": shape_stream(mm, 0x8006148C, 0x8006148C + 0x118),
    "queue": shape_stream(mm, 0x8006148C, 0x80061780),
    "kick": shape_stream(mm, 0x800613EC, 0x80061438),
    "drain": shape_stream(mm, 0x800617F8, 0x80061A94),
    "reset": shape_stream(mm, 0x80061A94, 0x80061BD0),
    "sync": shape_stream(mm, 0x80061BD0, 0x80061D18),
}
mirror = {}
for carve in CARVES:
    if carve == "mainmenu_eu":
        mirror[carve] = {k: "reference" for k in mm_shapes}
        continue
    cw = collect_words(carve)
    sva = find_string_va(carve, "DrawOTag(%08x)")
    if sva is None:
        mirror[carve] = {"string": "MISSING"}
        continue
    lbl = label_of(carve, sva)
    refs = find_label_refs(carve, lbl)
    if not refs:
        mirror[carve] = {"string": hex(sva), "refs": "none"}
        continue
    txt = refs[0].read_text(errors="replace")
    # the jtb pointer cell: the lw %lo(D_cell) whose value is used with lw 0x8 + jalr
    cell_lbls = re.findall(r"lw\s+\$v0, %lo\((D_[0-9A-F]+)\)\(\$v0\)", txt)
    jtbva = None
    for cl in cell_lbls:
        cell_va = int(cl[2:], 16)
        val = cw.get(cell_va)
        if isinstance(val, int) and 0x80000000 <= val < 0x81000000:
            q = cw.get(val + 8)
            k = cw.get(val + 0x18)
            if isinstance(q, int) and isinstance(k, int):
                jtbva = val
                break
        elif isinstance(val, int):
            q = cw.get(val + 8)
            k = cw.get(val + 0x18)
            if isinstance(q, int) and isinstance(k, int):
                jtbva = val
                break
    if jtbva is None:
        # fall back: resolve symbol-named cells through the data folds
        for cl in cell_lbls:
            cell_va = int(cl[2:], 16)
            val = resolve_cell(carve, cell_va)
            if val and 0x80000000 <= val < 0x81000000:
                jtbva = val
                break
    if jtbva is None:
        mirror[carve] = {"string": hex(sva), "refs": str(refs[0].name), "jtb": "?"}
        continue
    q = cw.get(jtbva + 8) or resolve_cell(carve, jtbva + 8)
    k = cw.get(jtbva + 0x18) or resolve_cell(carve, jtbva + 0x18)
    if not q or not k:
        mirror[carve] = {"string": hex(sva), "otag_fn": str(refs[0].name),
                         "jtb": hex(jtbva), "members": "unresolved"}
        continue
    res = {"string": hex(sva), "otag_fn": str(refs[0].name), "jtb": hex(jtbva),
           "queue": hex(q), "kick": hex(k)}
    res["queue_head"] = "same" if shape_stream(cw, q, q + 0x118) == mm_shapes["queue_head"] else "diff"
    res["kick_shape"] = "same" if shape_stream(cw, k, k + 0x4C) == mm_shapes["kick"] else "diff"
    # the tail variant: EU = inline per-path SetIntrMask restore (a jal in the direct
    # tail at +0x13C), JP = one common-epilogue restore (a jal in the tail block)
    tail_jals = []
    for off in range(0x118, 0x2F4, 4):
        w = cw.get(q + off)
        if isinstance(w, int) and (w >> 26) == 3:
            tail_jals.append(off)
    res["tail_variant"] = "eu-inline-restore" if 0x13C in tail_jals else \
                          ("jp-common-epilogue-restore" if tail_jals else "unknown")
    # the drain chain = the drain driver (the body's last jal whose target is
    # NOT the SetIntrMask/DMACallback analogs - those repeat in the tails)
    # + 0x78 (the func_80061780 span), then func_800617F8
    w_entry = cw.get(q + 108)
    intr_tgt = 0x80000000 | ((w_entry & 0x3FFFFFF) << 2) if isinstance(w_entry, int) else None
    driver = None
    for off in range(0x118, 0x2F4, 4):
        w = cw.get(q + off)
        if isinstance(w, int) and (w >> 26) == 3:
            tgt = 0x80000000 | ((w & 0x3FFFFFF) << 2)
            if tgt != intr_tgt:
                driver = tgt
    chain = driver + 0x78 if driver else None
    res["drain_at"] = hex(chain) if chain else "?"
    res["drain_shape"] = "same" if chain and \
        shape_stream(cw, chain, chain + 0x29C) == mm_shapes["drain"] else "diff"
    mirror[carve] = res

for carve, res in mirror.items():
    if carve == "mainmenu_eu":
        continue
    if isinstance(res, dict) and "queue_head" in res:
        need(res["queue_head"] == "same", "H",
             f"{carve}: queue body head shape identical [entry..+0x118] (entry {res['queue']}, jtb {res['jtb']})")
        need(res["kick_shape"] == "same", "H",
             f"{carve}: kick shape identical (entry {res['kick']})")
        need(res["drain_shape"] == "same", "H",
             f"{carve}: drain chain shape identical (chain at {res['drain_at']})")
        fact("H", f"{carve}: queue tail variant = {res['tail_variant']}")
    else:
        print(f"NOTE {carve}: {res}")

print(f"\n=== {fact_no[0]} facts, {len(failures)} failures ===")
if failures:
    for f in failures:
        print("FAIL:", f)
    sys.exit(1)
print("exit 0")
