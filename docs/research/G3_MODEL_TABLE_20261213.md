# R1 pass 65 — the D_800ABBE4 sibling table is the 3D MODEL table: a
# 307-node array at 0x800717C4 (stride 0x14: {sw model-id @+0x0, sw
# asset-id @+4, sw attr word @+0x8 (0x40 or 0), sw small count @+0xC,
# sw texrec payload @+0x10}, model-id = -1 sentinel at node 307 =
# 0x80072FC0); the pointer is set ONCE by the standalone setter
# 0x8002DE2C (raw jal 0x0C00B78B at 0x80022574, a0 = 0x800717C4); the
# BOOT walk (0x8002DE3C, raw-called at 0x8002257C) fills each payload
# from the ASSET-id namespace — texrec = func_80024910(asset-id) (the
# same gp+0x54 pointer array the sprite table's build uses) then
# GsMapModelingData(texrec + 4), i.e. one asset record serves BOTH the
# sprite texture build AND the model TMD; the RUNTIME lookup
# func_8002F368(model_id, out1, out2) scans by model-id and returns
# the texrec with *out1 = the attr word and *out2 = the count — TWO
# callers, both feeding a0 = (lhu record+0x2) + 8

Date: 2026-12-13 (window cron-202612130610, job 540513's thirty-second
fire, fourth item). Scope: g3_jp the D_800ABBE4 pointer cell (full
reference set), the model table at 0x800717C4 (all 308 nodes parsed),
the boot map walk (0x8002DE3C-0x8002DEB4), the runtime lookup
func_8002F368 and its two call sites, and the shared asset-record
namespace behind func_80024910. Docs only; zero source, YAML, asm or
oracle change; zero renames.

## The question this pass closes

Pass 64's next-question (1): **the D_800ABBE4 sibling table — its
base (who sets the pointer), its node array's id set, and the
func_8002F368 band's consumer — the second sprite/asset namespace**.

## 1. The pointer cell and the array

D_800ABBE4: ONE store (the standalone setter 0x8002DE2C — lui/sw/jr,
same shape as the sprite-table setter; its only caller is the raw
word 0x0C00B78B at **0x80022574** in the launcher band, argument
setup `lui a0, 0x8007; addiu a0, a0, 0x17C4` -> **a0 = 0x800717C4**),
and TWO loads (0x8002DE48 = the boot map walk's head, 0x8002F36C =
the runtime lookup). Set once at boot, never re-pointed.

The array: **307 nodes + the sentinel** (node 307 at 0x80072FC0,
model-id = asset-id = -1), stride 0x14 = 5 words:

| offset | field | role |
|---|---|---|
| +0x00 | sw model-id | the runtime lookup's key; -1 = sentinel |
| +0x04 | sw asset-id | the BOOT walk's key into func_80024910 |
| +0x08 | sw attr word | 0x40 on most nodes, 0 on 28 (read out as *out1) |
| +0x0C | sw small count | 0/A/B/8/9 (read out as *out2) |
| +0x10 | sw texrec | ROM-zero, filled at boot from the asset-id |

The model-id column is its own sparse curated namespace (1; 8-0x18;
0x20-0x25; 0x30-0x37; 0x50-0x55; 0x70-0x71; 0x80-0x8E; 0x90-0x9F;
0xA0-0xA1; 0xB0-0xBE; 0xC0-0xCA; 0xD0-0xEE; 0xF0-0xFF; 0x100-0x122;
0x130-0x13B; 0x140-0x14A; 0x150-0x16C; 0x170-0x17A; 0x180-0x182;
0x190-0x19B; 0x1A0-0x1A5; 0x1B0-0x1B6; 0x1C0-0x1E9; 0x218-0x238...)
with explicit gaps carrying id = -1 at +0x4 (nodes 0, 5, 6, 27, 28,
93, 155, 156, 238-240, 249 = "no model" placeholders whose payload
the boot walk marks -1).

## 2. The boot walk: payload fill via the shared asset namespace

func_8002DE3C (raw-called at 0x8002257C, right after the sprite
table's build walk): per node — key = **asset-id** (a0 = lw -0xC(s0)
with s0 = node+0x10, i.e. node+0x4): negative -> payload = -1;
else texrec = **func_80024910(asset-id)** (the pointer array at
gp+0x54 = D_800AB2C0 — the SAME resolver the sprite table's
descriptor build uses, pass 63 §3); zero -> payload = -1; else
**payload = texrec** and **jal GsMapModelingData(texrec + 4)** — the
psyq TMD mapper over the asset record's +0x4. Advance stride 0x14
until the sentinel.

So ONE asset-record namespace backs BOTH tables: the sprite table's
inline GsSPRITE descriptors build from the record's texture part
(func_8002F9B0's input, pass 63), and the model table's payloads
point at the same records with the TMD at +0x4 (GsMapModelingData's
input). The asset ids the two tables reference overlap by
construction (the sprite table's func_80024910 keys and the model
table's +0x4 column are both func_80024910 indices).

## 3. The runtime lookup and its callers

**func_8002F368(model_id, out1, out2)**: linear scan keyed on
**model-id** (+0x0), sentinel -1; on match: return **node+0x10** (the
texrec), `*out1 = node+0x8` (the attr word), `*out2 = node+0xC` (the
count); on the sentinel: `*out1 = 0` only (out2 untouched). TWO jal
callers (0x8002E38C inside the func_8002E318 band, 0x8002E508 inside
func_8002E4B8's band — both in the 3D object band next to
func_800326A8), both feeding **a0 = sign-extend16(lhu record+0x2) +
8** — the runtime model-id = a FOBJ/record halfword at +0x2 offset by
+8 (record id 0 -> model-id 8, the table's first non-head entry).
Both callers' -1-return path routes into the same zeroed-object
fallback (a0 = 0, v0 = 0).

## 4. Verified vs inferred

Verified (instruction-level + data segment): D_800ABBE4's full
reference set (1 store via the setter, 2 loads); the setter's raw
caller 0x80022574 with the 0x800717C4 argument (lui/addiu decoded
word-by-word); the 308-node array parsed at 0x800717C4 (all five
columns; the sentinel at 0x80072FC0); the boot walk's key position
(+0x4 via the s0/s1 split), its func_80024910 call, the payload
store, and the GsMapModelingData(texrec+4) edge; the runtime lookup's
key (+0x0), return (+0x10), out1 (+0x8), out2 (+0xC) and sentinel
path; both call sites' record+0x2 + 8 id derivation.

Inferred (flagged): the "3D model table" label (GsMapModelingData is
the psyq TMD mapper — verified call; the nodes' screen identity as
FOBJ models rides pass 45's FOBJ pool context); the attr word's 0x40
meaning and the count's semantics (values verified; roles inferred);
the asset record's internal layout beyond "texture part + TMD at
+0x4" (func_8002F9B0's input shape is pass 63's, not re-decoded);
the model-id + 8 offset's reason (the head node 0x1 and the id-1..7
gap suggest a reserved low range — inference); whether the EU image
carries the same 308-node table (EU twin sweep standing).

## 5. Next specific questions

1. The two runtime callers' bands (func_8002E318/func_8002E4B8): the
   FOBJ record's +0x2 halfword producer and what the texrec/attr/
   count triple feeds (the 3D object's render setup).
2. The asset-record array's population (who fills D_800AB2C0[] — the
   disc/boot asset loader) and one record's full layout
   (texture header + TMD + whatever the +0xC count counts).
3. The model-id namespace's curation: the explicit "no model"
   placeholder nodes (id = -1 at +0x4) and the +8 call-site offset.
4. The EU twin sweep (standing): both tables (sprite 0x80072FD4,
   model 0x800717C4) at the EU data bases.
5. When disc links return: the fresh-set FIRST re-provisions
   baselines/ (disc_return's witnessed gates), then runbook Phase
   A/B, then Phase D in order per docs/DISC_RETURN_RUNBOOK.md
   (func_8006AF70 owner-gated SKIP without the owner call).
