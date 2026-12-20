#!/usr/bin/env python3
"""Map runtime sites to their enclosing splat glabels (pass 122 helper)."""
import re
import sys

txt = open("asm/g3_jp/nonmatchings/func_800280A4.s").read()
labels = sorted(set(int(m, 16) for m in re.findall(r"glabel func_([0-9A-F]+)", txt)))
print("labels:", len(labels), "first 0x%08X last 0x%08X" % (labels[0], labels[-1]))

sites = [0x80028A48, 0x80028B44, 0x80028B64, 0x80029044, 0x80029118,
         0x80028394, 0x800283A4, 0x8002840C, 0x80028424, 0x80028484,
         0x8002704C, 0x80027090, 0x8002954C, 0x80029474, 0x800294E8,
         0x80027AB8, 0x80029D9C, 0x80029F24, 0x80029588, 0x80029858,
         0x80029BB4, 0x80029BD8, 0x80029268, 0x80029334, 0x800291D8]
for want in sites:
    enc = None
    for v in labels:
        if v <= want:
            enc = v
    if enc is None:
        print("0x%08X -> (no enclosing glabel)" % want)
    else:
        print("0x%08X -> func_%08X" % (want, enc))
