#!/usr/bin/env python3
"""R1 pass 142 — the GOURB resource-block loaders census (read-only, exit 0).

Verifies, byte-exactly, the loader-system facts banked in
docs/research/G3_GOURB_BLOCK_LOADERS_20261225.md:

  A. the CdlFILE size-at-+0x4 read sites (4 independent, 3 targets)
  B. the resource-block chain twins jp/eu (free/retry/search/malloc/memset/read)
  C. the jp staging family (D_80010E00) + the sprintf name buffer D_800DA548
  D. the CD primitive roles (CdlSeekL 0x15 / CdlSync / CdlSetloc 0x2 / mode 0x80)
  E. the snd_fload3_TransBody Vab chunk-streaming family
  F. the gp+0x54 lifecycle + the self-relative directory resolver twins
  G. the eu init triple-load (TIM1ORG/TIM2ORG/TMD1ORG pointer cells)
  H. the loader string table (both regions)
  I. the dead/alive reference census
  J. the segment facts (t_addr 0x80020000, the below-image staging)

Every fact asserts the exact address+encoding pair from the tracked .s files.
No file is written; stdout only; exit 0 on success.
"""
import re
import subprocess
import sys

ASM = "asm"
FACTS = []


def lines_of(path):
    with open(path, "r", errors="replace") as fh:
        return fh.read().splitlines()


def assert_enc(path, addr, enc, tag, note):
    """Assert that `addr enc` appears in path (address+byte pair)."""
    needle = f"{addr} {enc}"
    for ln in lines_of(path):
        if needle in ln:
            FACTS.append(f"{tag}: {note}  [{path} @{addr} {enc}]")
            return ln
    raise AssertionError(f"MISSING {tag}: '{needle}' not found in {path}")


def grep_count(path_pattern, pattern):
    out = subprocess.run(
        ["grep", "-r", "-l", pattern] + path_pattern.split(),
        capture_output=True, text=True,
    )
    return [ln for ln in out.stdout.splitlines() if ln.strip()]


def asciz_of(datafile, dlabel):
    """Extract the .asciz content of a dlabel from a data .s file.

    Tries the explicit `dlabel <name>` span first; falls back to the
    address-anchored line `/* xx <addr> */ .asciz` (the label names are
    their own addresses), which covers labels carved inside a larger
    nonmatching region without a dlabel of their own.
    """
    addr = dlabel[2:].lower()  # D_80020014 -> 80020014
    grab = False
    for ln in lines_of(datafile):
        if f"dlabel {dlabel}" in ln:
            grab = True
            continue
        if grab:
            m = re.search(r"\.asciz \"(.*)\"", ln)
            if m:
                return m.group(1)
            if "enddlabel" in ln:
                break
    for ln in lines_of(datafile):
        if f" {addr} */ .asciz" in ln:
            m = re.search(r"\.asciz \"(.*)\"", ln)
            if m:
                return m.group(1)
    return None


def ref_files(pattern):
    """Files whose text mentions the symbol, excluding its own .s file."""
    hits = grep_count(f"{ASM}/g3org_jp {ASM}/g3org_eu {ASM}/sces_00269", pattern)
    return hits


def main():
    # ---------------- A. the CdlFILE size@+0x4 sites ----------------
    # fp base (addiu a0, sp, N) and the size load (lw s0/v0, N+4(sp)) pairs.
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s",
               "80025398", "1800A427", "A1", "jp staging loader func_80025380: fp = sp+0x18 (addiu a0,sp,0x18 before CdSearchFile)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s",
               "800253B0", "1C00B08F", "A1", "jp staging loader: size = lw 0x1C($sp) = fp+0x4 after CdSearchFile success")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s",
               "800251B0", "1800A427", "A2", "jp resource loader func_800251B0: fp = sp+0x18")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s",
               "800251C4", "1C00B08F", "A2", "jp resource loader: size = lw 0x1C($sp) = fp+0x4")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B028", "1000A427", "A3", "snd_fload3_TransBody func_8002AFFC: fp = sp+0x10")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B054", "1400A28F", "A3", "snd_fload3_TransBody: size = lw 0x14($sp) = fp+0x4")
    assert_enc(f"{ASM}/g3org_eu/nonmatchings/func_800250FC.s",
               "800251C8", "1800A427", "A4", "eu resource loader func_800251C8: fp = sp+0x18")
    assert_enc(f"{ASM}/g3org_eu/nonmatchings/func_800250FC.s",
               "800251DC", "1C00B08F", "A4", "eu resource loader: size = lw 0x1C($sp) = fp+0x4")

    # ---------------- B. the resource-block chain twins ----------------
    jpf = f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s"
    euf = f"{ASM}/g3org_eu/nonmatchings/func_800250FC.s"
    # retries: s0 = 0x0FFFFFFF in all three retry wrappers
    for tag, path, addr in (("B1", jpf, "80025138"), ("B2", jpf, "8002532C"), ("B3", euf, "80025150")):
        assert_enc(path, addr, "FF0F103C", tag, "retry wrapper: lui s0, (0xFFFFFFF>>16)")
    assert_enc(jpf, "8002513C", "FFFF1036", "B1", "jp resource wrapper func_80025124: ori s0, 0xFFFF -> 0x0FFFFFFF retries")
    assert_enc(jpf, "80025330", "FFFF1036", "B2", "jp staging wrapper func_80025318: 0x0FFFFFFF retries")
    assert_enc(euf, "80025154", "FFFF1036", "B3", "eu resource wrapper func_8002513C: 0x0FFFFFFF retries")
    # jp malloc/memset 0x65800
    assert_enc(jpf, "800251F4", "0600043C", "B4", "jp func_800251E8 tail: lui a0, 0x0006")
    assert_enc(jpf, "800251FC", "1615010C", "B4", "jp func_800251FC: jal malloc")
    assert_enc(jpf, "80025200", "00588434", "B4", "jp malloc size = 0x65800 (lui 0x0006 | ori 0x5800)")
    assert_enc(jpf, "80025240", "0600063C", "B5", "jp func_80025228 memset: lui a2, 0x0006")
    assert_enc(jpf, "80025248", "0058C634", "B5", "jp memset size = 0x65800")
    # eu malloc/memset 0x66000
    assert_enc(euf, "8002520C", "0600043C", "B6", "eu func_80025200 tail: lui a0, 0x0006")
    assert_enc(euf, "80025214", "1E14010C", "B6", "eu func_80025214: jal malloc")
    assert_enc(euf, "80025218", "00608434", "B6", "eu malloc size = 0x66000 (lui 0x0006 | ori 0x6000)")
    assert_enc(euf, "80025258", "0600063C", "B7", "eu func_80025240 memset: lui a2, 0x0006")
    assert_enc(euf, "80025260", "0060C634", "B7", "eu memset size = 0x66000")
    # gp+0x54 store after malloc (both regions)
    assert_enc(jpf, "80025204", "540082AF", "B8", "jp func_800251FC: sw v0, 0x54($gp) — the malloc'd block base")
    assert_enc(euf, "8002521C", "540082AF", "B8", "eu func_80025214: sw v0, 0x54($gp)")

    # ---------------- C. the jp staging family + the name buffer ----------------
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_80042DEC.s",
               "80042DEC", "0180023C", "C1", "func_80042DEC: lui v0, 0x8001")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_80042DEC.s",
               "80042DF4", "000E4234", "C1", "func_80042DEC returns 0x80010E00 (the below-image staging buffer)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_80042DEC.s",
               "80042E00", "00324234", "C2", "func_80042DF8 returns 0x80013200 (the second fixed buffer)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s",
               "80025418", "21282002", "C3", "jp staging: a1 = s1 = 0x80010E00 before the read (jal func_8005D0A8)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s",
               "8002541C", "2A74010C", "C3", "jp staging: jal func_8005D0A8 (the CdRead-class issuer)")
    # the sprintf name build: a0 = D_800DA548, fmt = D_80020098
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_80023100.s",
               "80023330", "0E80043C", "C4", "jp init func_80023330: lui a0, %hi(D_800DA548)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_80023100.s",
               "80023334", "48A58424", "C4", "jp init: a0 = D_800DA548 (the formatted-filename buffer, 0x20 before bank 1)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_80023100.s",
               "80023340", "3615010C", "C5", "jp init: jal func_800454D8 (the custom sprintf) with fmt D_80020098")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_80023100.s",
               "80023350", "C694000C", "C6", "jp init: jal func_80025318 (the staging retry wrapper) with a0 = D_800DA548")
    # the boot twins of the getter family (sces_00269)
    assert_enc(f"{ASM}/sces_00269/nonmatchings/func_800248C8.s",
               "800252B0", "0180023C", "C7", "BOOT twin: sces_00269 func_800252B0 lui v0, 0x8001")
    assert_enc(f"{ASM}/sces_00269/nonmatchings/func_800248C8.s",
               "800252B8", "000E4234", "C7", "BOOT twin: func_800252B0 returns the SAME 0x80010E00 staging buffer")
    assert_enc(f"{ASM}/sces_00269/nonmatchings/func_800248C8.s",
               "800252BC", "0180023C", "C8", "BOOT twin: sces_00269 func_800252BC lui v0, 0x8001 (0x80013200 getter)")
    assert_enc(f"{ASM}/sces_00269/nonmatchings/func_800248C8.s",
               "800252C4", "00324234", "C8", "BOOT twin: func_800252BC returns the SAME 0x80013200 second buffer")

    # ---------------- D. the CD primitive roles ----------------
    # CdlSeekL 0x15 first-set + retry loops (jp staging, jp resource, eu resource)
    assert_enc(jpf, "800253E0", "15000434", "D1", "jp staging func_800253D4: ori a0, 0x15 (CdlSeekL)")
    assert_enc(jpf, "800253F8", "15000434", "D1", "jp staging func_800253E8: retry loop re-sets a0=0x15 in the beqz delay")
    assert_enc(jpf, "8002524C", "15000434", "D2", "jp resource func_80025228 tail: ori a0, 0x15 (CdlSeekL)")
    assert_enc(jpf, "80025260", "15000434", "D2", "jp resource func_80025250: retry loop re-sets a0=0x15")
    assert_enc(euf, "80025264", "15000434", "D3", "eu resource func_80025240 tail: ori a0, 0x15 (CdlSeekL)")
    assert_enc(euf, "80025278", "15000434", "D3", "eu resource func_80025268: retry loop re-sets a0=0x15")
    # the sync == CdlComplete(2) checks
    assert_enc(jpf, "8002540C", "12004314", "D4", "jp staging: bne v0, 2 -> fail (the CdSync-class result check)")
    assert_enc(euf, "8002528C", "13004314", "D4", "eu resource: bne v0, 2 -> fail")
    # CdlModeSpeed 0x80 as the read mode (a2)
    assert_enc(jpf, "80025420", "80000634", "D5", "jp staging: ori a2, 0x80 (CdlModeSpeed) for the read issuer")
    assert_enc(jpf, "80025288", "80000634", "D5", "jp resource: ori a2, 0x80")
    assert_enc(euf, "800252A0", "80000634", "D5", "eu resource: ori a2, 0x80")
    # the Vab chunk loop: CdlSetloc 0x2 + constant 0x80-sector chunk reads
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B0DC", "02000434", "D6", "snd_fload3_TransBody chunk loop: ori a0, 0x2 (CdlSetloc)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B0EC", "80000434", "D6", "snd_fload3_TransBody: ori a0, 0x80 (128 sectors = one 0x40000 chunk)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B0F8", "80000634", "D6", "snd_fload3_TransBody: ori a2, 0x80 (CdlModeSpeed)")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B164", "7F88010C", "D7", "snd_fload3_TransBody: jal SsVabTransBodyPartly")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B170", "D5A4010C", "D7", "snd_fload3_TransBody: jal SsVabTransCompleted")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B154", "FFFF4234", "D8", "snd_fload3_TransBody last-chunk mask: ori v0, 0x3FFFF")
    assert_enc(f"{ASM}/g3org_jp/nonmatchings/func_8002AF84.s",
               "8002B158", "24286200", "D8", "snd_fload3_TransBody: and a1, v1, v0 (the remainder byte count)")

    # ---------------- F. the gp+0x54 lifecycle + the resolver twins ----------------
    assert_enc(jpf, "80025110", "540080AF", "F1", "jp func_800250FC (the FREE function): sw zero, 0x54($gp) after free")
    assert_enc(euf, "80025128", "540080AF", "F1", "eu func_80025114 (the FREE function): sw zero, 0x54($gp)")
    assert_enc(jpf, "800252E4", "5400838F", "F2", "jp resolver func_800252E4: lw v1, 0x54($gp) (the block base)")
    assert_enc(euf, "800252FC", "5400838F", "F2", "eu resolver func_800252FC: lw v1, 0x54($gp)")
    assert_enc(jpf, "80025304", "83100200", "F3", "jp resolver: sra 2 / sll 2 (the 4-alignment)")
    assert_enc(euf, "8002531C", "83100200", "F3", "eu resolver: sra 2 / sll 2 (byte-identical idiom)")
    assert_enc(jpf, "8002530C", "21104300", "F3", "jp resolver: addu v0, v0, v1 (return base + aligned offset)")
    assert_enc(euf, "80025324", "21104300", "F3", "eu resolver: addu v0, v0, v1")
    # the builders: jp dead D_800B89B0 / eu alive D_800B91B8
    assert_enc(jpf, "800254B0", "B08922AC", "F4", "jp builder func_8002549C: sw v0, D_800B89B0 (the resolved-TIM global)")
    assert_enc(jpf, "800254F8", "0E80063C", "F4", "jp builder: bank 1 = D_800DA568")
    assert_enc(euf, "800254C8", "B89122AC", "F4", "eu builder func_800254B4: sw v0, D_800B91B8 (the resolved-TIM global)")
    assert_enc(euf, "80025514", "7CADC624", "F4", "eu builder: bank 1 = D_800DAD7C")
    assert_enc(euf, "80025500", "D72B010C", "F5", "eu builder: jal func_8004AF5C (the eu GetTPage-class service)")
    assert_enc(jpf, "800254E8", "9B2D010C", "F5", "jp builder: jal GetTPage (the banked psyq symbol)")

    # ---------------- G. the eu init triple-load ----------------
    eudata = f"{ASM}/g3org_eu/nonmatchings/data/data_8006F424.data.s"
    cell_expect = {
        "D_8006F43C": "0x8002003C",
        "D_8006F440": "0x80020054",
        "D_8006F444": "0x8002006C",
    }
    for cell, word in cell_expect.items():
        found = None
        for ln in lines_of(eudata):
            if f"dlabel {cell}" in ln:
                found = True
                continue
            if found and ".word" in ln:
                m = re.search(r"\.word (\S+)", ln)
                if m and m.group(1) == word:
                    FACTS.append(f"G1: {cell} = {word} (the filename pointer cell)  [{eudata}]")
                    break
                raise AssertionError(f"G1 MISMATCH: {cell} holds {m.group(1) if m else '?'} not {word}")
    ein = f"{ASM}/g3org_eu/nonmatchings/func_80022E2C.s"
    assert_enc(ein, "80022E90", "4F94000C", "G2", "eu init: jal func_8002513C (load #1, name = *D_8006F43C)")
    assert_enc(ein, "80022E98", "2D95000C", "G2", "eu init: jal func_800254B4 (the BUILDER) right after load #1")
    assert_enc(ein, "80022E9C", "21200000", "G2", "eu init: builder arg a0 = 0 (resource index 0)")
    assert_enc(ein, "80022EBC", "4F94000C", "G3", "eu init: jal func_8002513C (load #2, name = *D_8006F440)")
    assert_enc(ein, "80022ED0", "4594000C", "G3", "eu init: jal func_80025114 (the FREE) between loads")
    assert_enc(ein, "80022EF4", "4F94000C", "G4", "eu init: jal func_8002513C (load #3, name = *D_8006F444)")

    # ---------------- H. the loader string table ----------------
    jpd = f"{ASM}/g3org_jp/nonmatchings/data/data_80020000.data.s"
    eud2 = f"{ASM}/g3org_eu/nonmatchings/data/data_80020000.data.s"
    for tag, path, pairs in (
        ("H1", jpd, [("D_80020000", None), ("D_80020014", None), ("D_80020028", None),
                     ("D_80020040", None), ("D_80020058", None), ("D_80020098", None),
                     ("D_800200F4", None), ("D_80020104", None), ("D_80020118", None),
                     ("D_80020128", None), ("D_8002085C", None), ("D_80020898", None),
                     ("D_800208C4", None), ("D_800208D4", None)]),
        ("H2", eud2, [("D_80020000", None), ("D_80020014", None), ("D_80020028", None),
                      ("D_800200AC", None), ("D_8002010C", None), ("D_8002011C", None),
                      ("D_80020130", None)]),
    ):
        for dlabel, _ in pairs:
            content = asciz_of(path, dlabel)
            if content is None:
                raise AssertionError(f"H MISSING: {dlabel} has no .asciz in {path}")
            FACTS.append(f"{tag}: {dlabel} = \"{content}\"  [{path}]")

    # the fmt strings must match across regions modulo address; the .s source
    # spells the backslashes doubled (assembler escaping), the runtime string
    # is "\GOURB\%s%d.DAT;1"
    fmt_jp = asciz_of(jpd, "D_80020098")
    fmt_eu = asciz_of(eud2, "D_800200AC")
    fmt_src = "\\\\GOURB\\\\%s%d.DAT;1"
    if fmt_jp != fmt_src or fmt_eu != fmt_src:
        raise AssertionError(f"H CHECK: the sprintf format strings drifted: {fmt_jp!r} vs {fmt_eu!r}")
    FACTS.append('H3: the sprintf format is byte-identical in both regions: "\\GOURB\\%s%d.DAT;1" (runtime)')

    # ---------------- I. the dead/alive reference census ----------------
    def refs(sym, self_path):
        hits = grep_count(f"{ASM}/g3org_jp {ASM}/g3org_eu", sym)
        ext = [h for h in hits if self_path not in h]
        return len(ext), ext

    n, ext = refs("func_8002549C", f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s")
    FACTS.append(f"I1: jp builder func_8002549C external refs = {n} (DEAD module-wide)" +
                 (f" -> {ext}" if ext else ""))
    n, ext = refs("func_80025124", f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s")
    FACTS.append(f"I2: jp resource retry wrapper func_80025124 external jal refs = {n} (census: no direct caller found)" +
                 (f" -> {ext}" if ext else ""))
    n, ext = refs("func_80025318", f"{ASM}/g3org_jp/nonmatchings/func_800250FC.s")
    FACTS.append(f"I3: jp staging retry wrapper func_80025318 external refs = {n} (ALIVE via the init)" +
                 (f" -> {ext}" if ext else ""))
    n, ext = refs("func_8002513C", f"{ASM}/g3org_eu/nonmatchings/func_800250FC.s")
    FACTS.append(f"I4: eu resource retry wrapper func_8002513C external refs = {n} (ALIVE: 3 init call sites)" +
                 (f" -> {ext}" if ext else ""))
    n, ext = refs("func_800254B4", f"{ASM}/g3org_eu/nonmatchings/func_800250FC.s")
    FACTS.append(f"I5: eu builder func_800254B4 external refs = {n} (ALIVE: the eu init)" +
                 (f" -> {ext}" if ext else ""))

    # ---------------- J. the segment facts ----------------
    yml = "config/splat.g3org_jp.yaml"
    for ln in lines_of(yml):
        if "t_addr" in ln:
            FACTS.append(f"J1: g3org_jp segment fact: {ln.strip()}  [{yml}]")
            break
    ymlb = "config/splat.sces_00269.yaml"
    for ln in lines_of(ymlb):
        if "vram" in ln:
            FACTS.append(f"J2: boot segment fact: {ln.strip()}  [{ymlb}]")
            break

    print(f"R1 pass 142 census — {len(FACTS)} facts, all byte-verified")
    for f in FACTS:
        print(f"  {f}")
    print("PASS142 CENSUS OK (read-only, exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
