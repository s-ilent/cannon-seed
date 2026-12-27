#!/usr/bin/env python3
"""pass 148 - the GsSortSprite attribute-bit consumption map and the mx/my
pivot law (worklog fire 68 Next (1): the 0x40000000 bit's runtime semantic +
the mx/my = w>>1/h>>1 builder-side store semantics).

Read-only, byte-verified facts, exit 0. No tree edits; no match claim changed.

Facts tagged:
  A. THE ROUTINE + THE STRUCT: GsSortSprite(sprite, ot, side) = libgs,
     0x4FC bytes; the GsSPRITE field map derived from its own reads
     (attribute@+0, x/y@+4/6, w/h@+8/A, tpage-param@+0xC (&0x1F used),
     u/v@+0xE/F (bytes), tpage@+0x10 (bits 4-9 used), brid@+0x12, r/g/b@+0x14
     /15/16, mx/my@+0x18/1A, scalex/scaley@+0x1C/1E, rotated@+0x20; 0x24
     bytes = the template stride).
  B. THE SUPPRESSION + SELECT LAWS: attribute bit31 set -> the sprite is
     never sorted (bltz -> epilogue); w or h zero -> skip; the fast/slow
     select law.
  C. THE FAST PATH: no camera transform; screen = x + drawbuff offset - mx,
     y + offset - my; packet words +0x04 (0xE1000200-family DR_TPAGE word),
     +0x08 (0x64000000-family command word carrying bit30 -> bit25, bit6 ->
     bit24, r/g/b), +0x0C (screen xy), +0x10 (u|v<<8|tpage[4:9]<<16|brid<<22),
     +0x14 (w|h<<16, no attribute bits - the fast path jumps past the attr
     tail); the _make_packet a3 subtype = 5.
  D. THE SLOW PATH: the four pivot-relative corners through RotTransPers4;
     packet +0x04 = 0x2C000000-family command word (bit30 -> bit25, bit6 ->
     bit24, rgb), the four SXYs interleaved with the four uv corners; the
     uv endpoint swap law (attr bit23 = U swap, bit22 = V swap - the flips
     also force the slow path via the select law); the attr tail ORs
     bits 24/25 (bpp mode) and 27/28/29 into the +0x14 word; subtype = 9.
  E. THE PIVOT + BUILDER: mx/my = the pivot (fast: subtracted from screen
     x/y; slow: the corner origin); the builder finisher func_800305F8
     stores mx = w>>1, my = h>>1, scalex/scaley = 0x1000/0x1000 (1.0),
     rotated = 0, r=g=b=0x80 -> (x,y) = the CENTER anchor for every
     walker-built template; the attribute bits 24/25 = the TIM color mode
     (mode & 3) << 24 from the builder head func_800304E0.
  F. THE ROTATION ARM: rotated/360 via the verified signed-mult magic
     0xB60B60B7 (2^40/360 + 1 as unsigned; mult is signed so the +v add-back
     compensates; q = v/360 numerically over the sweep); the z angle read by
     func_80066150's lh 0x4(a0); the D_800B0470 lookup = one word per
     &0xFFF index, {low16 = sin, high16 = cos}; the sra-12 fixed-point
     matrix multiplies; the base matrix copied from D_8018DF0C (the
     Gssub_make_matrix source cell); retail templates always carry
     rotated = 0 so the arm is unreachable for walker-built templates.
  G. THE RETAIL CROSS-LINK: the sprite table (0x80070A38, 0x34 stride,
     284 rows + sentinel) carries rec+8 flags in exactly two values
     (0x00000000 and 0x40000000 - bit30 is the ONLY high bit any retail row
     delivers); walker 2 ORs rec+8 into template+0 for resolved rows and
     0x80000000 for idx<0/unresolved rows (s4 = 0x80000000 set at 8002EBDC);
     PSBANK templates are suppressed at GsSortSprite's bltz (never sorted,
     never drawn) and flagged-key templates are never fetched (pass 147's
     ownership verdict) - both classes inert on retail; had a consumer
     fetched one, bit30 would ride into the packet command word bit25 on
     both paths.
  H. THE MIRROR: 8 GsSortSprite instances across the carves; the
     normalized-encoding compare (addresses, %hi/%lo labels and branch/jal
     targets masked) shows one instruction stream -> one libgs routine,
     eight linked copies; the draw-walk consumer is indirected
     (GsDrawOt -> func_8005FDA4 -> jalr through the D_800B55B0/D_800B55B4
     pointer cells) - the subtype-5/9 handler decode = the next pass.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []
fact_no = [0]

WORD_RE = re.compile(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/(.*)")


def grab(path, va, n=1):
    """Return the n instruction texts starting at vaddr, whitespace-normalized
    (splat delay-slot lines carry one fewer mnemonic-space - collapse them)."""
    lines = Path(path).read_text(errors="replace").splitlines()
    out = []
    for i, l in enumerate(lines):
        m = WORD_RE.search(l)
        if m and int(m.group(2), 16) == va:
            for x in lines[i:i + n]:
                mx = WORD_RE.search(x)
                if mx:
                    out.append(" ".join(mx.group(4).split()))
            break
    return out


def at(path, va):
    """The single whitespace-normalized instruction text at vaddr ('' if absent)."""
    g = grab(path, va, 1)
    return g[0] if g else ""


def check(cond, tag, msg):
    if cond:
        fact_no[0] += 1
        print(f"[{tag}] {msg}")
    else:
        failures.append(f"{tag}: {msg}")
        print(f"FAIL [{tag}] {msg}")


def fact(tag, msg):
    fact_no[0] += 1
    print(f"[{tag}] {msg}")


GS = ROOT / "asm/mainmenu_eu/nonmatchings/GsSortSprite.s"
WALK = ROOT / "asm/g3org_jp/nonmatchings/func_8002AF84.s"
ROT = ROOT / "asm/mainmenu_eu/nonmatchings/func_80066150.s"
MAKM = ROOT / "asm/mainmenu_eu/nonmatchings/Gssub_make_matrix.s"
MKP = ROOT / "asm/mainmenu_eu/nonmatchings/_make_packet.s"
DRAWOT = ROOT / "asm/mainmenu_eu/nonmatchings/GsDrawOt.s"
FDA4 = ROOT / "asm/mainmenu_eu/nonmatchings/func_8005FDA4.s"
SDBO = ROOT / "asm/mainmenu_eu/nonmatchings/GsSetDrawBuffOffset.s"
TABLE = ROOT / "asm/g3org_jp/nonmatchings/data/data_8006EC2C.data.s"

# ---------------------------------------------------------------- A
print("== A: the routine + the struct ==")
check(grab(GS, 0x80065B54, 1) == ["addiu $sp, $sp, -0xB0"], "A",
      "GsSortSprite entry @80065B54 (mainmenu_eu, 0x4FC bytes, splat size)")
check("lw $s1, 0x0($s0)" in grab(GS, 0x80065B78, 1), "A",
      "attribute = lw 0x0(sprite) -> s1")
check("lh $t0, 0x4($s0)" in grab(GS, 0x80065C14, 1)
      and "lh $t1, 0x6($s0)" in grab(GS, 0x80065C18, 1), "A",
      "x@+0x4 / y@+0x6 (lh)")
check("lhu $v0, 0x8($s0)" in grab(GS, 0x80065B88, 1)
      and "lhu $v0, 0xA($s0)" in grab(GS, 0x80065B98, 1), "A",
      "w@+0x8 / h@+0xA (lhu)")
check("lbu $v1, 0xF($s0)" in grab(GS, 0x80065CB4, 1)
      and "lbu $v0, 0xE($s0)" in grab(GS, 0x80065CB8, 1), "A",
      "u@+0xE / v@+0xF read as BYTES (the texture origin pair)")
check("lh $v1, 0x10($s0)" in grab(GS, 0x80065CD0, 1)
      and "lh $t0, 0x12($s0)" in grab(GS, 0x80065CBC, 1), "A",
      "tpage@+0x10 / brid@+0x12 (lh)")
check("lbu $a3, 0x16($s0)" in grab(GS, 0x80065C54, 1)
      and "lbu $v0, 0x15($s0)" in grab(GS, 0x80065C58, 1)
      and "lbu $v0, 0x14($s0)" in grab(GS, 0x80065C6C, 1), "A",
      "r/g/b@+0x14/15/16 (lbu)")
check("lh $v1, 0x18($s0)" in grab(GS, 0x80065C90, 1)
      and "lh $v0, 0x1A($s0)" in grab(GS, 0x80065C9C, 1), "A",
      "mx@+0x18 / my@+0x1A (lh)")
check("lw $a0, 0x1C($s0)" in grab(GS, 0x80065BB4, 1)
      and "lh $v0, 0x1E($s0)" in grab(GS, 0x80065DB0, 1), "A",
      "scalex@+0x1C (lw + lh halves) / scaley@+0x1E")
check("lw $v0, 0x20($s0)" in grab(GS, 0x80065CF8, 1)
      and "lw $v1, 0x20($s0)" in grab(GS, 0x80065D60, 1), "A",
      "rotated@+0x20 (lw, read on both arms)")
check("lhu $v1, 0xC($s0)" in grab(GS, 0x80065C10, 1)
      and "lhu $t0, 0xC($s0)" in grab(GS, 0x80065FB4, 1), "A",
      "the +0xC tpage-parameter field (lhu; only &0x1F consumed, both paths)")
fact("A", "struct = 0x24 bytes: {attr@0, x@4, y@6, w@8, h@A, tpage-param@C, "
          "u@E, v@F, tpage@10, brid@12, r@14, g@15, b@16, mx@18, my@1A, "
          "scalex@1C, scaley@1E, rotated@20} - the template stride")

# ---------------------------------------------------------------- B
print("== B: the suppression + select laws ==")
check("bltz $s1, .L8006602C" in grab(GS, 0x80065B80, 1), "B",
      "attribute bit31 set -> bltz to the epilogue = the sprite is NEVER sorted "
      "(PSBANK 0x80000000 = sort-time draw suppression)")
check("beqz $v0, .L8006602C" in grab(GS, 0x80065B90, 1)
      and "beqz $v0, .L8006602C" in grab(GS, 0x80065BA0, 1), "B",
      "w == 0 or h == 0 -> skip (two zero-size guards)")
check("lui $v0, (0x10001000 >> 16)" in grab(GS, 0x80065BA8, 1), "B",
      "the default-scale sentinel word = 0x10001000 (scalex = scaley = 0x1000)")
check("srl $v1, $s1, 27" in grab(GS, 0x80065BB0, 1)
      and "andi $v1, $v1, 0x1" in grab(GS, 0x80065BC4, 1), "B",
      "attr bit27 (0x08000000) extracted as the force-fast flag")
check("bne $a0, $v0, .L80065BE4" in grab(GS, 0x80065BC0, 1), "B",
      "scalex word != 0x10001000 -> straight to the fast test (v0 = bit27 only)")
check("lw $v0, 0x20($s0)" in grab(GS, 0x80065BC8, 1)
      and "bnez $v0, .L80065BE8" in grab(GS, 0x80065BD0, 1), "B",
      "rotated != 0 -> v0 = bit27 only (slow unless bit27 set)")
check("lui $v0, (0xC00000 >> 16)" in grab(GS, 0x80065BD8, 1)
      and "sltiu $a1, $v0, 0x1" in grab(GS, 0x80065BE0, 1), "B",
      "(attr & 0x00C00000) == 0 -> fast allowed (bits 22/23 = the flip pair "
      "force the slow path)")
check("beqz $v0, .L80065CF8" in grab(GS, 0x80065BE8, 1), "B",
      "SELECT LAW: fast iff bit27 set OR (scale word == 0x10001000 AND "
      "rotated == 0 AND (attr & 0x00C00000) == 0); else the transform path")

# ---------------------------------------------------------------- C
print("== C: the fast path ==")
check("lui $a3, (0xE1000200 >> 16)" in grab(GS, 0x80065BEC, 1)
      and "ori $a3, $a3, (0xE1000200 & 0xFFFF)" in grab(GS, 0x80065BF0, 1), "C",
      "fast packet +0x04 base = 0xE1000200 (the DR_TPAGE-family word)")
check("srl $v0, $s1, 17" in grab(GS, 0x80065C00, 1)
      and "andi $v0, $v0, 0x180" in grab(GS, 0x80065C04, 1), "C",
      "attr bits 24/25 -> +0x04 bits 7/8 (bpp-mode forwarding, fast)")
check("srl $v0, $s1, 23" in grab(GS, 0x80065C24, 1)
      and "andi $v0, $v0, 0x60" in grab(GS, 0x80065C28, 1), "C",
      "attr bits 27/28 -> +0x04 bits 5/6 (fast)")
check("sw $v1, 0x4($a0)" in grab(GS, 0x80065C30, 1), "C",
      "+0x04 = 0xE1000200 | attr24,25<<7,8 | attr27,28<<5,6 | (+0xC & 0x1F)")
check("srl $v1, $s1, 5" in at(GS, 0x80065C34)
      and "and $v1, $v1, $v0" in at(GS, 0x80065C3C)
      and "(0x2000000 >> 16)" in at(GS, 0x80065C38), "C",
      "attr bit30 (0x40000000) -> +0x08 bit25 (0x02000000) - the flag RIDES "
      "on the fast path")
check("sll $v0, $s1, 18" in at(GS, 0x80065C40)
      and "(0x1000000 >> 16)" in at(GS, 0x80065C0C), "C",
      "attr bit6 (0x40) -> +0x08 bit24 (0x01000000)")
check("lui $a3, (0x64000000 >> 16)" in grab(GS, 0x80065C48, 1), "C",
      "fast packet +0x08 command base = 0x64000000 (the rect-family word)")
check("sw $v1, 0x8($a0)" in grab(GS, 0x80065C8C, 1), "C",
      "+0x08 = 0x64000000 | bit30<<25 | bit6<<24 | b<<16 | g<<8 | r")
check("ori $a3, $zero, 0x5" in grab(GS, 0x80065C88, 1), "C",
      "the _make_packet a3 SUBTYPE = 5 on the fast path")
check("addu $t0, $t0, $a3" in grab(GS, 0x80065C7C, 1)
      and "subu $t0, $t0, $v1" in grab(GS, 0x80065C98, 1)
      and "subu $t1, $t1, $v0" in grab(GS, 0x80065CA4, 1), "C",
      "screen = (x + D_8018DC30 - mx, y + D_8018DC34 - my): the drawbuff "
      "offsets added, the PIVOT subtracted, no camera transform")
check("sw $t0, 0xC($a0)" in grab(GS, 0x80065CB0, 1), "C",
      "+0x0C = (screen_x & 0xFFFF) | (screen_y << 16)")
check("lh $a3, %lo(D_8018DC30)($a3)" in grab(GS, 0x80065C74, 1)
      and "lh $v0, %lo(D_8018DC34)($v0)" in grab(GS, 0x80065C84, 1), "C",
      "the offsets read from D_8018DC30/D_8018DC34")
check("sh $s1, %lo(D_8018DC30)($at)" in grab(SDBO, 0x800733D8, 1)
      and "sh $s0, %lo(D_8018DC34)($at)" in grab(SDBO, 0x800733E0, 1), "C",
      "GsSetDrawBuffOffset writes those same two cells - the fast path honors "
      "the draw-buff offset")
check("sll $t0, $t0, 22" in at(GS, 0x80065CC8)
      and "sll $v1, $v1, 12" in at(GS, 0x80065CD8)
      and "and $v1, $v1, $t0" in at(GS, 0x80065CDC)
      and "(0x3F0000 >> 16)" in at(GS, 0x80065CD4), "C",
      "+0x10 = u | v<<8 | tpage[4:9]<<16 | brid<<22")
check("sw $v0, 0x10($a0)" in grab(GS, 0x80065CE4, 1), "C",
      "+0x10 stored (the uv/tpage/brid word)")
check("j .L80066014" in grab(GS, 0x80065CF0, 1), "C",
      "the fast path JUMPS to the join, skipping the attr tail -> +0x14 carries "
      "NO attribute bits on the fast path")
check("or $v1, $v1, $v0" in grab(GS, 0x80066014, 1)
      and "sw $v1, 0x14($a0)" in grab(GS, 0x8006601C, 1), "C",
      "the join: +0x14 = w | h<<16 (fast) - the sprite size word")

# ---------------------------------------------------------------- D
print("== D: the slow path (the transform) ==")
check("lh $v1, 0x18($s0)" in grab(GS, 0x80065DF8, 1)
      and "lh $t0, 0x1A($s0)" in grab(GS, 0x80065DFC, 1)
      and "negu $v1, $v1" in grab(GS, 0x80065E04, 1)
      and "negu $t0, $t0" in grab(GS, 0x80065E08, 1), "D",
      "slow path: (-mx, -my) as the corner origin - the PIVOT is the "
      "transform's origin")
check("sh $v0, 0x68($sp)" in grab(GS, 0x80065E2C, 1)
      and "sh $v0, 0x72($sp)" in grab(GS, 0x80065E40, 1)
      and "sh $v1, 0x78($sp)" in grab(GS, 0x80065E50, 1)
      and "sh $t0, 0x7A($sp)" in at(GS, 0x80065E68), "D",
      "the four corners = (-mx,-my), (-mx+w,-my), (-mx,-my+h), (-mx+w,-my+h)")
check("jal RotTransPers4" in grab(GS, 0x80065E94, 1), "D",
      "RotTransPers4 over the four corners (stack args = the 4 SXY + flag "
      "outputs at sp+0x80..0x94)")
check("jal ReadGeomScreen" in grab(GS, 0x80065DD0, 1)
      and "jal SetTransMatrix" in grab(GS, 0x80065DF0, 1), "D",
      "the GTE environment: ReadGeomScreen + SetTransMatrix on the built matrix")
check("lui $v0, (0x800000 >> 16)" in grab(GS, 0x80065E9C, 1)
      and "lui $v0, (0x400000 >> 16)" in grab(GS, 0x80065EDC, 1), "D",
      "attr bits 23/22 re-tested on the slow path for the uv endpoint swaps")
check("lbu $v1, 0xE($s0)" in grab(GS, 0x80065EAC, 1)
      and "addiu $t1, $v0, -0x1" in grab(GS, 0x80065EBC, 1), "D",
      "bit23 set: uA = u + w - 1 (the max-u endpoint goes to corner 1)")
check("lbu $t1, 0xE($s0)" in grab(GS, 0x80065EC8, 1)
      and "addiu $t4, $v0, -0x1" in grab(GS, 0x80065ED8, 1), "D",
      "bit23 clear: uB = u + w - 1 goes to corner 4 instead - the U endpoints "
      "SWAP = horizontal mirror")
check("lbu $v1, 0xF($s0)" in grab(GS, 0x80065EEC, 1)
      and "addiu $t2, $v0, -0x1" in grab(GS, 0x80065EFC, 1), "D",
      "bit22 set: vA = v + h - 1 (corner 1)")
check("lbu $t2, 0xF($s0)" in grab(GS, 0x80065F08, 1)
      and "addiu $t3, $v0, -0x1" in grab(GS, 0x80065F18, 1), "D",
      "bit22 clear: vB = v + h - 1 goes to the opposite corner - the V "
      "endpoints SWAP = vertical mirror")
check("lui $a2, (0x2C000000 >> 16)" in grab(GS, 0x80065F3C, 1), "D",
      "slow packet +0x04 command base = 0x2C000000 (the textured-flat-quad "
      "block)")
check("sw $v1, 0x4($a0)" in grab(GS, 0x80065F80, 1), "D",
      "+0x04 = 0x2C000000 | bit30<<25 (srl 5 + and 0x2000000 @80065F24/2C) | "
      "bit6<<24 (sll 18 + and 0x1000000) | r | g<<8 | b<<16")
check("sw $a2, 0x8($a0)" in grab(GS, 0x80065F78, 1)
      and "lw $a2, 0x80($sp)" in grab(GS, 0x80065F70, 1), "D",
      "+0x08 = SXY corner 1 (sp+0x80)")
check("sw $v0, 0x10($a0)" in grab(GS, 0x80065FA0, 1)
      and "lw $v0, 0x84($sp)" in grab(GS, 0x80065F90, 1), "D",
      "+0x10 = SXY corner 2 (sp+0x84)")
check("sw $v0, 0x18($a0)" in grab(GS, 0x80065FC0, 1)
      and "lw $v0, 0x88($sp)" in grab(GS, 0x80065FB8, 1), "D",
      "+0x18 = SXY corner 3 (sp+0x88)")
check("sw $v1, 0x20($a0)" in grab(GS, 0x80065FE0, 1)
      and "lw $v1, 0x8C($sp)" in grab(GS, 0x80065FD4, 1), "D",
      "+0x20 = SXY corner 4 (sp+0x8C)")
check("sw $v1, 0xC($a0)" in grab(GS, 0x80065FB0, 1), "D",
      "+0x0C = (uA | vA<<8) | tpage[4:9]<<16 | brid<<22 - uv corner 1 rides "
      "with the tpage/brid bits")
check("sw $t1, 0x1C($a0)" in grab(GS, 0x80065FDC, 1), "D",
      "+0x1C = (uA | vB<<8) - uv corner 3 (the other v endpoint)")
check("sw $v0, 0x24($a0)" in grab(GS, 0x80065FF4, 1), "D",
      "+0x24 = (uB | vB<<8) - uv corner 4 (both opposite endpoints)")
check("sw $v1, 0x14($a0)" in grab(GS, 0x8006601C, 1), "D",
      "+0x14 (slow) = (uB | vA<<8) | (+0xC & 0x1F)<<16 | the attribute tail")
check("srl $v0, $s1, 1" in at(GS, 0x80065FF8)
      and "(0x1800000 >> 16)" in at(GS, 0x80065FFC), "D",
      "attr tail: bit25 -> +0x14 bit24 (0x01000000), bit24 -> bit23 (0x00800000)")
check("srl $v0, $s1, 7" in at(GS, 0x80066008)
      and "(0x600000 >> 16)" in at(GS, 0x8006600C), "D",
      "attr tail: bit29 -> +0x14 bit22 (0x400000), bit28 -> bit21 (0x200000)")
check("ori $a3, $zero, 0x9" in grab(GS, 0x80065FBC, 1), "D",
      "the _make_packet a3 SUBTYPE = 9 on the slow path")
fact("D", "uv endpoint law: uA = bit23 ? u+w-1 : u; uB = bit23 ? u : u+w-1; "
          "vA = bit22 ? v+h-1 : v; vB = bit22 ? v : v+h-1; corners "
          "1/2/3/4 = (uA,vA)/(uB,vA)/(uA,vB)/(uB,vB) - bits 23/22 = the "
          "horizontal/vertical mirror pair, and the select law forces "
          "flipped sprites down the quad path")

# ---------------------------------------------------------------- E
print("== E: the pivot + the builder ==")
check("sh $s1, 0xC($s0)" in grab(WALK, 0x800305F8, 1), "E",
      "the builder finisher func_800305F8: +0x0C = the GetTPage value")
check("lhu $v1, 0x8($s0)" in grab(WALK, 0x80030600, 1)
      and "lhu $a0, 0xA($s0)" in grab(WALK, 0x80030604, 1), "E",
      "the finisher re-reads w@+0x8 / h@+0xA")
check("srl $v1, $v1, 1" in grab(WALK, 0x80030620, 1)
      and "sh $v1, 0x18($s0)" in grab(WALK, 0x80030624, 1), "E",
      "mx = w >> 1 -> +0x18")
check("srl $a0, $a0, 1" in grab(WALK, 0x80030628, 1)
      and "sh $a0, 0x1A($s0)" in grab(WALK, 0x8003062C, 1), "E",
      "my = h >> 1 -> +0x1A")
check("ori $v0, $zero, 0x1000" in grab(WALK, 0x80030630, 1)
      and "sh $v0, 0x1C($s0)" in grab(WALK, 0x80030634, 1)
      and "sh $v0, 0x1E($s0)" in grab(WALK, 0x80030638, 1), "E",
      "scalex = scaley = 0x1000 (1.0 in psyq fixed point) -> the 0x10001000 "
      "default word byte-verified at the source")
check("sw $zero, 0x20($s0)" in grab(WALK, 0x8003063C, 1), "E",
      "rotated = 0 -> every walker-built template takes the fast select arm")
check("sb $v0, 0x14($s0)" in grab(WALK, 0x80030614, 1)
      and "ori $v0, $zero, 0x80" in grab(WALK, 0x80030610, 1), "E",
      "r = g = b = 0x80 (neutral modulation)")
fact("E", "THE MX/MY SEMANTIC (fire 68 Next (1), closed): mx/my = the sprite "
          "PIVOT - subtracted from the screen position on the fast path and "
          "the corner origin on the slow path (rotation and scale happen "
          "ABOUT it); the builder stores mx = w>>1, my = h>>1, so (x,y) = "
          "the CENTER anchor for every walker-built template: the fast path "
          "places the sprite center at (x + drawbuff_offset, y + "
          "drawbuff_offset)")
check("andi $v1, $v1, 0x3" in grab(WALK, 0x80030520, 1)
      and "sll $v1, $v1, 24" in grab(WALK, 0x80030524, 1)
      and "sw $v1, 0x0($s0)" in grab(WALK, 0x80030528, 1), "E",
      "the builder head func_800304E0: attribute = (TIM mode & 3) << 24 - "
      "attr bits 24/25 = the TIM color mode (the only attribute bits the "
      "builder itself sets)")

# ---------------------------------------------------------------- F
print("== F: the rotation arm ==")
check("lw $v1, 0x20($s0)" in at(GS, 0x80065D60), "F",
      "the fast-rotated arm reads rotated@+0x20 (lw v1)")
check("lui $v0, (0xB60B60B7 >> 16)" in grab(GS, 0x80065D04, 1)
      and "ori $v0, $v0, (0xB60B60B7 & 0xFFFF)" in grab(GS, 0x80065D64, 1), "F",
      "the magic 0xB60B60B7")
check("mult $v1, $v0" in grab(GS, 0x80065D68, 1)
      and "mfhi $v0" in grab(GS, 0x80065D74, 1)
      and "addu $v0, $v0, $v1" in grab(GS, 0x80065D78, 1)
      and "sra $v0, $v0, 8" in grab(GS, 0x80065D7C, 1)
      and "sra $v1, $v1, 31" in grab(GS, 0x80065D80, 1)
      and "subu $v0, $v0, $v1" in grab(GS, 0x80065D84, 1)
      and "sh $v0, 0x4C($sp)" in grab(GS, 0x80065D8C, 1), "F",
      "q = ((v * magic >> 32) + v) >> 8 with the sign fix, stored to the "
      "z-angle slot sp+0x4C")


def s32(x):
    return ((x & 0xFFFFFFFF) - (1 << 32)) if (x & 0x80000000) else (x & 0xFFFFFFFF)


MC = s32(0xB60B60B7)  # mult is SIGNED: the operand is -1240768329


def q(v):
    hi = s32((v * MC) >> 32)
    t = s32((hi + v) & 0xFFFFFFFF)
    r = t >> 8
    return r + (1 if v < 0 else 0)


def tdiv(v):
    """C-style truncating division by 360 (the MIPS sequence rounds to zero)."""
    return (abs(v) // 360) * (1 if v >= 0 else -1)


sweep_ok = all(q(v) == tdiv(v) for v in list(range(0, 4000)) + [1474559, -360, -1])
check(sweep_ok, "F",
      "the magic verified numerically: q(v) = v/360 (truncating) over "
      "0..3999 + boundary values (mult signed + the add-back = the standard "
      "constant-division sequence; 0xB60B60B7 = 2^40/360 + 1 unsigned)")
check("lh $t7, 0x4($a0)" in grab(ROT, 0x80066220, 1), "F",
      "func_80066150 reads the z angle at +0x4 of the {x@0, y@2, z@4} angle "
      "struct (x/y zeroed at sp+0x48/0x4A)")
check("andi $t9, $t7, 0xFFF" in grab(ROT, 0x80066240, 1), "F",
      "the angle masked & 0xFFF (the 4096-unit psyq angle convention)")
check("sll $t8, $t7, 2" in grab(ROT, 0x8006616C, 1)
      and "lw $t9, %lo(D_800B0470)($t9)" in grab(ROT, 0x80066178, 1), "F",
      "the D_800B0470 lookup: one word per index (index << 2 bytes)")
check("sll $t8, $t9, 16" in grab(ROT, 0x80066180, 1)
      and "sra $t8, $t8, 16" in grab(ROT, 0x80066184, 1)
      and "sra $t0, $t9, 16" in grab(ROT, 0x80066190, 1), "F",
      "the word packs {low16 = sin, high16 = cos} (sll16/sra16 split vs sra16)")
check("sra $t6, $t9, 12" in grab(ROT, 0x80066230, 1), "F",
      "the matrix multiplies shift >> 12 - the 4096 fixed-point convention")
check("lw $v0, 0x0($t0)" in grab(MAKM, 0x80072664, 1)
      and "sw $v0, 0x0($t1)" in grab(MAKM, 0x80072670, 1), "F",
      "D_8018DF0C = the base matrix cell (Gssub_make_matrix copies FROM it "
      "into the caller's matrix); GsSortSprite copies the same cell "
      "(7 words @D_8018DF0C -> sp+0x28) before applying the z rotation")
fact("F", "retail reachability: every walker-built template carries "
          "rotated = 0 (builder sw zero +0x20), so the fast select's "
          "rotated == 0 arm is always taken and the func_80066150 arm is "
          "unreachable for retail-built sprites; consumers that hand-set "
          "rotated would reach it (none found on the getter paths)")

# ---------------------------------------------------------------- G
print("== G: the retail cross-link ==")


def parse_data_words(path):
    out = {}
    for line in Path(path).read_text(errors="replace").splitlines():
        m = re.search(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/\s*\.word\s+0x([0-9A-Fa-f]+)", line)
        if m:
            out[int(m.group(2), 16)] = int(m.group(4), 16)
            continue
        m = re.search(r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/\s*\.asciz\s+\"([^\"]*)\"", line)
        if m and len(m.group(4)) <= 3:
            b = m.group(4).encode("ascii") + b"\x00" * (4 - len(m.group(4)))
            out[int(m.group(2), 16)] = int.from_bytes(b[:4], "little")
    return out


jp_words = parse_data_words(TABLE)
SPRITE = 0x80070A38
rows = {}
for k in range(285):
    a = SPRITE + k * 0x34
    if a in jp_words:
        rows[k] = (jp_words[a], jp_words.get(a + 4), jp_words.get(a + 8), jp_words.get(a + 0xC))
check(len([k for k in rows if k < 284]) == 284, "G",
      f"284 real rows parsed from {TABLE.name} (base 0x80070A38, 0x34 stride)")
flags = {}
for k in range(284):
    if k in rows:
        flags[rows[k][2]] = flags.get(rows[k][2], 0) + 1
check(set(flags) <= {0x00000000, 0x40000000}, "G",
      f"rec+8 flags take exactly two values: " +
      ", ".join(f"0x{v:08X} x{c}" for v, c in sorted(flags.items())) +
      " - bit30 is the ONLY high bit any retail table row delivers")
check("lui $s4, (0x80000000 >> 16)" in grab(WALK, 0x8002EBDC, 1), "G",
      "walker 2: s4 = 0x80000000 (the PSBANK constant)")
check("or $v0, $v0, $s4" in grab(WALK, 0x8002EC0C, 1)
      and "or $v0, $v0, $s4" in grab(WALK, 0x8002EC28, 1), "G",
      "idx<0 (bgez miss) or resolver func_800252D4 == 0 -> attribute |= "
      "0x80000000 (the unresolved-row arm)")
check("lw $v1, -0x8($s0)" in grab(WALK, 0x8002EC38, 1)
      and "or $v0, $v0, $v1" in grab(WALK, 0x8002EC40, 1), "G",
      "resolved rows: attribute |= rec+8 (the flags word) after the builder "
      "func_800304E0 runs")
fact("G", "THE RETAIL CROSS-LINK: PSBANK (0x80000000) templates hit "
          "GsSortSprite's bltz and are NEVER sorted (never drawn) - the "
          "unresolved rows are inert by construction; the flagged "
          "(0x40000000) templates are never FETCHED (pass 147's ownership "
          "verdict) - also inert; had any consumer fetched one, bit30 "
          "would ride into the packet command word bit25 on BOTH paths "
          "(fast +0x08 bit25 via srl 5 + and 0x2000000 @80065C34/3C; slow "
          "+0x04 bit25 via the same masks @80065F24/2C)")

# ---------------------------------------------------------------- H
print("== H: the mirror + the boundary ==")
instances = {
    "mainmenu_eu": ROOT / "asm/mainmenu_eu/nonmatchings/GsSortSprite.s",
    "g3org_eu": ROOT / "asm/g3org_eu/nonmatchings/GsSortSprite.s",
    "g3org_jp": ROOT / "asm/g3org_jp/nonmatchings/GsSortSprite.s",
    "sces_00269": ROOT / "asm/sces_00269/nonmatchings/GsSortSprite.s",
    "g3_eu": ROOT / "asm/g3_eu/nonmatchings/func_80051678.s",
    "g3_jp": ROOT / "asm/g3_jp/nonmatchings/func_80051D14.s",
    "mainmenu_jp": ROOT / "asm/mainmenu_jp/nonmatchings/func_80070998.s",
    "shared": ROOT / "asm/nonmatchings/func_80036D90.s",
}


def normalize(path):
    """Collect the routine's instructions by VA range [entry, entry+0x4FC) -
    splat splits the routine into label islands in some carves (mainmenu_jp's
    copy starts at its own VA with the body in following islands)."""
    txt = Path(path).read_text(errors="replace")
    lines = txt.splitlines()
    entry = None
    for i, l in enumerate(lines):
        if re.search(r"\bglabel GsSortSprite\b", l):
            for x in lines[i:i + 4]:
                mm = WORD_RE.search(x)
                if mm:
                    entry = int(mm.group(2), 16)
                    break
            break
    if entry is None:
        return None
    out = []
    for l in lines:
        mm = WORD_RE.search(l)
        if not mm:
            continue
        va = int(mm.group(2), 16)
        if not (entry <= va < entry + 0x4FC):
            continue
        insn = " ".join(mm.group(4).split())
        insn = re.sub(r"\.L[0-9A-Fa-f]+", "TGT", insn)
        insn = re.sub(r"func_[0-9A-Fa-f]{8}", "TGT", insn)
        insn = re.sub(r"GsSortSprite", "TGT", insn)
        insn = re.sub(r"%[hl][io]\(D_[0-9A-Fa-f]+\)", "DCELL", insn)
        insn = re.sub(r"%[hl][io]\(jtbl_[0-9A-Fa-f]+\)", "JTBL", insn)
        # reconstruct the RAW immediate encodings (spimdisasm renders lui/ori
        # as reconstructed 32-bit constants when the pair is adjacent - the
        # rendering differs across carves while the encoding is identical)
        insn = re.sub(r"\(0x([0-9A-Fa-f]+) >> 16\)",
                      lambda m: hex(int(m.group(1), 16) >> 16), insn)
        insn = re.sub(r"\(0x([0-9A-Fa-f]+) & 0xFFFF\)",
                      lambda m: hex(int(m.group(1), 16) & 0xFFFF), insn)
        # the callee names are curated per-carve (g3_eu names the libgs
        # ScaleMatrix/TransMatrix; other carves carry raw func_ twins) - mask
        # any remaining bare jal/branch target
        insn = re.sub(r"(jal )([A-Za-z_][A-Za-z0-9_]*)$", r"\1TGT", insn)
        out.append(insn)
    return out


norm = {}
for name, p in instances.items():
    n = normalize(p)
    norm[name] = n
    check(n is not None and len(n) > 300, "H",
          f"instance {name}: {len(n) if n else 0} normalized instructions")

streams = {k: v for k, v in norm.items() if v}
base = streams.get("mainmenu_eu")
identical = [k for k, v in streams.items() if v == base]
check(len(identical) == len(streams), "H",
      f"normalized-encoding compare: {len(identical)}/{len(streams)} instances "
      "identical raw-encoding instruction streams (addresses, %hi/%lo cells, "
      "branch/jal targets and lui/ori immediate renderings normalized) - ONE "
      "libgs routine, eight linked copies")
sym_g3eu = (ROOT / "config/symbols.g3_eu.txt").read_text()
check("ScaleMatrix = 0x80049BC8" in sym_g3eu and "TransMatrix = 0x80049BA4" in sym_g3eu,
      "H", "g3_eu curates the callee names (ScaleMatrix@0x80049BC8, "
      "TransMatrix@0x80049BA4) at the same two call slots where other carves "
      "carry raw func_ twins (mainmenu_eu func_8005E0A4/func_8005E1C8) - the "
      "callee-name differences are curation state, not encoding")
check("jal func_8005FDA4" in grab(DRAWOT, 0x8007273C, 1), "H",
      "GsDrawOt = a thin wrapper over func_8005FDA4")
check("lw $v0, %lo(D_800B55B0)($v0)" in at(FDA4, 0x8005FDE8)
      and "jalr $v0" in at(FDA4, 0x8005FDFC), "H",
      "the draw walk is INDIRECTED (D_800B55B0 pointer cell, +0x8 = the "
      "walker function) - the subtype-5/9 handler decode = the next pass")
check("sb $s3, 0x3($s0)" in grab(MKP, 0x80066448, 1), "H",
      "_make_packet stores a3 (the subtype) into the tag word's byte 3 - "
      "the OT link = {next_ptr[23:0], subtype[7:0]}: byte 3 = the handler "
      "selector the walk dispatches on")
fact("H", "the fast/slow packet payloads carry the GPU-family command words "
          "(0xE1000200-family tpage word + 0x64000000-family sprite word on "
          "the fast path; 0x2C000000 textured-quad word on the slow path) - "
          "the authoritative GPU-side decode belongs to the subtype-5/9 "
          "handlers behind the D_800B55B0/B4 indirected walk (open, next "
          "pass)")

# ---------------------------------------------------------------- summary
print(f"\nPASS 148: {fact_no[0]} facts, {len(failures)} failures")
if failures:
    for f in failures:
        print("FAIL:", f)
    sys.exit(1)
sys.exit(0)
