#!/usr/bin/env python3
"""Compare the released JLC BOM and CPL with the schematic netlist (schematic.json) and the KiCad board.
Usage: compare_bom.py <bom.csv> <cpl.csv> <schematic.json> <board.kicad_pcb> <outdir>"""
import csv, json, re, sys
from pathlib import Path
import sexpdata

bom_p, cpl_p, sch_p, pcb_p, out = map(Path, sys.argv[1:6])
bom = list(csv.DictReader(open(bom_p, newline='')))
cpl = list(csv.DictReader(open(cpl_p, newline='')))
sch = json.load(open(sch_p))['components']

# --- board footprints (lib:name, value, attributes) ---
pcb = sexpdata.loads(open(pcb_p).read())
S = sexpdata.Symbol
board = {}
for e in pcb:
    if isinstance(e, list) and e and e[0] == S('footprint'):
        name = e[1]
        ref = val = None; attrs = []; layer = None
        for x in e[2:]:
            if isinstance(x, list) and x:
                if x[0] == S('property') and x[1] == 'Reference': ref = x[2]
                if x[0] == S('property') and x[1] == 'Value': val = x[2]
                if x[0] == S('attr'): attrs = [str(a) for a in x[1:]]
                if x[0] == S('layer'): layer = x[1]
        board[ref] = dict(fp=name, value=val, attrs=attrs, layer=layer)

def key(r):
    m = re.match(r'([A-Z]+)(\d+)$', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)

lines = []
bom_refs = {}
for i, r in enumerate(bom, 2):
    refs = [x.strip() for x in r['Designator'].split(',')]
    for ref in refs:
        if ref in bom_refs: lines.append(f'DUPLICATE in BOM: {ref} rows {bom_refs[ref][0]} and {i}')
        bom_refs[ref] = (i, r)
cpl_refs = [r['Designator'] for r in cpl]
print('BOM rows', len(bom), 'BOM designators', len(bom_refs), 'CPL rows', len(cpl), 'unique', len(set(cpl_refs)))
lines.append(f'BOM rows {len(bom)}, designators {len(bom_refs)}; CPL rows {len(cpl)}, unique {len(set(cpl_refs))}')
d = sorted(set(bom_refs) - set(cpl_refs), key=key); lines.append(f'In BOM not CPL: {d}')
d = sorted(set(cpl_refs) - set(bom_refs), key=key); lines.append(f'In CPL not BOM: {d}')
lines.append(f'CPL layers: {sorted({r["Layer"] for r in cpl})}')

# --- BOM vs schematic ---
mism = []
for ref, (i, r) in sorted(bom_refs.items(), key=lambda kv: key(kv[0])):
    c = sch.get(ref)
    if c is None:
        mism.append(f'{ref}: in BOM, NOT in schematic'); continue
    f = c.get('fields', {})
    sv = c['value']; sfp = c['footprint'].split(':')[-1]
    if sv != r['Comment']: mism.append(f'{ref}: BOM comment {r["Comment"]!r} != schematic value {sv!r}')
    if sfp != r['Footprint']: mism.append(f'{ref}: BOM footprint {r["Footprint"]!r} != schematic {sfp!r}')
    b = board.get(ref)
    if b is None: mism.append(f'{ref}: not on board')
    else:
        bfp = b['fp'].split(':')[-1]
        if bfp != r['Footprint']: mism.append(f'{ref}: BOM footprint {r["Footprint"]!r} != board {bfp!r}')
        if b['value'] != r['Comment']: mism.append(f'{ref}: BOM comment {r["Comment"]!r} != board value {b["value"]!r}')
        if 'dnp' in b['attrs'] or 'exclude_from_bom' in b['attrs']: mism.append(f'{ref}: board attrs {b["attrs"]} but in BOM')
        if b['layer'] != 'F.Cu': mism.append(f'{ref}: board layer {b["layer"]}')
    if 'dnp' in f or 'exclude_from_bom' in f: mism.append(f'{ref}: schematic dnp/exclude {list(f)} but in BOM')
    sl = f.get('LCSC', '')
    if sl and sl != r['LCSC Part #']: mism.append(f'{ref}: schematic LCSC {sl} != BOM {r["LCSC Part #"]}')
lines.append('--- BOM vs schematic/board mismatches ---')
lines += mism or ['none']

# --- schematic parts not in BOM ---
lines.append('--- schematic parts not in BOM ---')
for ref in sorted(set(sch) - set(bom_refs), key=key):
    c = sch[ref]; f = c.get('fields', {})
    flags = [k for k in ('dnp', 'exclude_from_bom') if k in f]
    b = board.get(ref, {})
    lines.append(f'{ref}: value {c["value"]!r} fp {c["footprint"].split(":")[-1]} sch flags {flags} board attrs {b.get("attrs")} LCSC field {f.get("LCSC","")!r}')
lines.append('--- board footprints not in schematic ---')
lines += [f'{r}: {board[r]}' for r in sorted(set(board) - set(sch), key=key)] or ['none']
# --- board footprints without dnp/exclude but missing from BOM ---
lines.append('--- board footprints that are not DNP/excluded but are missing from BOM ---')
x = [r for r in board if r not in bom_refs and not ({'dnp', 'exclude_from_bom'} & set(board[r]['attrs']))]
lines += [f'{r}: {board[r]}' for r in sorted(x, key=key)] or ['none']
out.mkdir(parents=True, exist_ok=True)
(out / 'bom_vs_schematic.txt').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
