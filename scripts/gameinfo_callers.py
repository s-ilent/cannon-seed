#!/usr/bin/env python3
"""Census call sites of the gameinfo accessors (getter func_80025944,
setter func_80025590, base getter func_800252A0, init func_800252A8)
with the a0-setup context (3 instructions before the jal)."""
import re
import sys
import glob

TARGETS = {
    'func_80025944': 'get_game_info (getter)',
    'func_80025590': 'set_game_info (setter)',
    'func_800252A0': 'gameinfo base getter (&D_80010000)',
    'func_800252A8': 'gameinfo init',
}

def scan(target):
    rows = []
    for path in sorted(glob.glob(f'asm/{target}/nonmatchings/**/*.s', recursive=True)):
        lines = open(path, errors='replace').readlines()
        cur = '?'
        for i, line in enumerate(lines):
            m = re.search(r'glabel\s+(\w+)', line)
            if m:
                cur = m.group(1)
            jm = re.search(r'\*/\s+(jal|j)\s+(func_80025944|func_80025590|func_800252A0|func_800252A8)\b', line)
            if not jm:
                continue
            vm = re.search(r'/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]+)\s+', line)
            va = vm.group(1) if vm else '?'
            ctx = []
            for k in range(max(0, i - 4), i):
                cm = re.search(r'\*/\s+(.*\S)\s*$', lines[k])
                if cm:
                    ctx.append(cm.group(1))
            rows.append((path.split('/')[-1], va, jm.group(2), cur, ctx))
    return rows

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else 'g3_jp'
    rows = scan(target)
    print(f'== {target}: {len(rows)} call sites ==')
    for fname, va, callee, func, ctx in rows:
        print(f'{callee} @{va} in {func} ({fname})')
        for c in ctx:
            print(f'    | {c}')

if __name__ == '__main__':
    main()
