#!/usr/bin/env python3
"""Census all memory accesses into the state-block window 0x80010000..0x80011000.

Abstract-interpreter over the spimdisasm .s rows (TU-scope register tracking;
per-function precision is recovered by manual audit of each hit):
  lui $r, K / %hi(sym)  -> $r = K<<16  (numeric or in-window symbol)
  ori/addiu $r,$r,K     -> $r += K     (addiu sign-extends; mask 0xFFFF applies)
  ld/st $t, OFF($r)     -> record effective addr when $r in-window
"""
import re
import sys
import glob
import collections

WIN_LO = 0x80010000
WIN_HI = 0x80011000

HI_RE = re.compile(r'lui\s+\$(\w+),\s*(?:%hi\((\w+)\)|\(?0x(\w+)\s*>>\s*16\)?)')
LO_RE = re.compile(r'(ori|addiu)\s+\$(\w+),\s*\$(\w+),\s*(?:%lo\((\w+)\)|\(?0x(\w+)\s*&\s*0xFFFF\)?)')
LD_RE = re.compile(r'(lh|lhu|lb|lbu|lw|sb|sh|sw)\s+\$(\w+),\s*(-?0x[0-9A-Fa-f]+|-?\d+|%lo\((\w+)\))\(\$(\w+)\)')
GLAB_RE = re.compile(r'glabel\s+(\w+)')

def parse_int(tok):
    if tok is None:
        return None
    try:
        return int(tok, 0)
    except ValueError:
        return None

def sign16(v):
    return v - 0x10000 if v & 0x8000 else v

def load_symbols(target):
    syms = {}
    for p in [f'config/symbols.{target}.txt']:
        try:
            with open(p, errors='replace') as fh:
                for line in fh:
                    m = re.match(r'(\w+) = 0x([0-9A-Fa-f]+)', line)
                    if m:
                        syms[m.group(1)] = int(m.group(2), 16)
        except FileNotFoundError:
            pass
    return syms

def scan_file(path, syms):
    hits = []
    regs = {}
    cur_func = '?'
    with open(path, 'r', errors='replace') as fh:
        for ln, line in enumerate(fh, 1):
            m = GLAB_RE.search(line)
            if m:
                cur_func = m.group(1)
                continue
            im = re.match(r'\s*/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]+)\s+([0-9A-Fa-f]+)\s*\*/\s*(.*\S)\s*$', line)
            if im:
                va = int(im.group(2), 16)
                body = im.group(3)
            else:
                continue

            hm = HI_RE.match(body)
            if hm:
                rd, sym, num = hm.group(1), hm.group(2), hm.group(3)
                val = parse_int(num)
                if val is not None:
                    # annotated numeric form: the constant is the FULL address
                    regs[rd] = val & 0xFFFF0000
                elif sym:
                    sa = syms.get(sym)
                    if sym == 'D_80010000':
                        sa = 0x80010000
                    if sa is not None and WIN_LO <= sa < WIN_HI:
                        regs[rd] = sa & 0xFFFF0000
                    else:
                        regs.pop(rd, None)
                continue

            lm = LO_RE.match(body)
            if lm:
                op, rd, rs, sym, num = lm.groups()
                k = parse_int(num)
                if k is not None:
                    k &= 0xFFFF
                elif sym:
                    sa = syms.get(sym)
                    if sa is not None:
                        k = sa & 0xFFFF
                base = regs.get(rs)
                if base is not None and k is not None:
                    add = sign16(k) if op == 'addiu' else k
                    regs[rd] = (base + add) & 0xFFFFFFFF
                else:
                    regs.pop(rd, None)
                continue

            mv = re.match(r'move\s+\$(\w+),\s*\$(\w+)$', body)
            if mv:
                if mv.group(2) in regs:
                    regs[mv.group(1)] = regs[mv.group(2)]
                else:
                    regs.pop(mv.group(1), None)
                continue
            inv = re.match(r'(?:addu|subu|sll|srl|sra|and|or|xor|nor|slt|sltu|mult|div|addi|li|la|lw|lh|lhu|lb|lbu)\s+\$(\w+)', body)
            if inv:
                regs.pop(inv.group(1), None)

            dm = LD_RE.match(body)
            if dm:
                op, rt, offtok, losym, rs = dm.groups()
                base = regs.get(rs)
                if base is None or not (WIN_LO <= base < WIN_HI):
                    continue
                off = parse_int(offtok)
                if off is None:
                    if losym:
                        sa = syms.get(losym)
                        if sa is not None and (base & 0xFFFF0000) == (sa & 0xFFFF0000):
                            off = sa & 0xFFFF
                            off = sign16(off)
                        else:
                            continue
                    else:
                        continue
                else:
                    off = sign16(off)
                ea = base + off
                if WIN_LO <= ea < WIN_HI:
                    hits.append((va, op, ea, cur_func, path))
    return hits

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else 'g3_jp'
    syms = load_symbols(target)
    paths = sorted(glob.glob(f'asm/{target}/nonmatchings/**/*.s', recursive=True))
    hits = []
    for p in paths:
        hits.extend(scan_file(p, syms))
    by_ea = collections.defaultdict(list)
    for va, op, ea, func, path in hits:
        by_ea[ea].append((va, op, func, path.split('/')[-1]))
    print(f'target {target}: {len(hits)} in-window accesses across {len(by_ea)} addresses; {len(syms)} symbols loaded')
    for ea in sorted(by_ea):
        lst = by_ea[ea]
        w = [h for h in lst if h[1][0] == 's']
        flag = 'W' if w else ' '
        def fmt(h):
            return f'{h[1]}@{h[0]:08X}({h[2]})'
        print(f'{ea:08X} [{flag}] n={len(lst):3d}  ' + ' '.join(fmt(h) for h in lst[:8]) + (' ...' if len(lst) > 8 else ''))

if __name__ == '__main__':
    main()
