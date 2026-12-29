import re, glob, csv, sys, pcbnew
d = sys.argv[1]
sch = {}
for f in glob.glob(d + '/*.kicad_sch'):
    txt = open(f).read()
    # each placed symbol: (symbol (lib_id ...) ... (property "Reference" "X") ... (property "LCSC" "C..")
    for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id "([^"]+)"(.*?)\n\t\)', txt, re.S):
        body = m.group(2)
        ref = re.search(r'\(property "Reference" "([^"]+)"', body); lc = re.search(r'\(property "LCSC" "([^"]*)"', body)
        val = re.search(r'\(property "Value" "([^"]*)"', body); dnp = re.search(r'\(dnp (yes|no)\)', body)
        if ref: sch[ref.group(1)] = (lc.group(1) if lc else None, val.group(1) if val else None, dnp.group(1) if dnp else None)
b = pcbnew.LoadBoard(d + '/scan-controller.kicad_pcb')
bom = {}
for r in csv.DictReader(open(d + '/order/jlc/scan-controller-bom.csv')):
    for x in r['Designator'].split(','): bom[x] = (r['LCSC Part #'], r['Comment'])
mis = []
for fp in b.GetFootprints():
    r = fp.GetReference(); blc = fp.GetFieldText('LCSC') if fp.HasField('LCSC') else None
    s = sch.get(r)
    if s is None: mis.append((r, 'not in schematic')); continue
    if (s[0] or None) != (blc or None): mis.append((r, 'LCSC sch', s[0], 'board', blc))
    if s[1] != fp.GetValue(): mis.append((r, 'value sch', s[1], 'board', fp.GetValue()))
    if r in bom and bom[r][0] != blc: mis.append((r, 'LCSC bom', bom[r][0], 'board', blc))
    if (s[2] == 'yes') != fp.IsDNP(): mis.append((r, 'dnp sch', s[2], 'board', fp.IsDNP()))
print('schematic symbols', len(sch), 'board fps', len(list(b.GetFootprints())), 'mismatches', len(mis))
for m in mis[:30]: print(' ', m)
for r in ['U20','U21','Q2','U50','R8','R9','C79']: print(r, 'sch', sch.get(r), 'bom', bom.get(r))
