# Mutation test of the order gate (assembly_checks.run_all, as export.py's gate() calls it) on scratch copies.
import sys, os, shutil, csv, json, re
name = sys.argv[1]
SRC = '/tmp/pass2/a/r4'
W = '/tmp/pass2/a/mut/' + name.replace(':', '_').replace(',', '-')
if os.path.exists(W): shutil.rmtree(W)
shutil.copytree(SRC, W, ignore=shutil.ignore_patterns('out', 'renders', 'adversarial', '__pycache__'))
os.chdir(W); sys.path.insert(0, W)
pcb = f'{W}/scan-controller.kicad_pcb'; bom = f'{W}/order/jlc/scan-controller-bom.csv'; cpl = f'{W}/order/jlc/scan-controller-cpl.csv'
def edit_cpl(fn):
    rows = list(csv.DictReader(open(cpl))); hdr = list(rows[0].keys())
    rows = fn(rows)
    with open(cpl, 'w', newline='') as f:
        w = csv.DictWriter(f, hdr); w.writeheader(); w.writerows(rows)
def edit_bom(fn):
    rows = list(csv.DictReader(open(bom))); hdr = list(rows[0].keys())
    rows = fn(rows)
    with open(bom, 'w', newline='') as f:
        w = csv.DictWriter(f, hdr); w.writeheader(); w.writerows(rows)
def setrot(ref, rot):
    def f(rows):
        for r in rows:
            if r['Designator'] == ref: r['Rotation'] = str(rot)
        return rows
    edit_cpl(f)
if name == 'none':
    pass
elif name == 'via_in_pad':
    import pcbnew
    b = pcbnew.LoadBoard(pcb)
    fp = b.FindFootprintByReference('R8'); p = fp.FindPadByNumber('1')
    v = pcbnew.PCB_VIA(b); v.SetPosition(p.GetPosition()); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(p.GetNet())
    b.Add(v); b.Save(pcb)
elif name == 'via_in_pad_U20':
    import pcbnew
    b = pcbnew.LoadBoard(pcb)
    fp = b.FindFootprintByReference('U20'); p = fp.FindPadByNumber('3')
    v = pcbnew.PCB_VIA(b); v.SetPosition(p.GetPosition()); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNet(p.GetNet())
    b.Add(v); b.Save(pcb)
elif name == 'U20_rot180': setrot('U20', 0)
elif name == 'U21_rot90': setrot('U21', 90)
elif name == 'Q2_rot180': setrot('Q2', 0)
elif name == 'U50_rot180': setrot('U50', 0)
elif name == 'R8_rot180': setrot('R8', 180)
elif name == 'lcsc_U50':
    def f(rows):
        for r in rows:
            if r['Designator'] == 'U50': r['LCSC Part #'] = 'C16360'
        return rows
    edit_bom(f)
elif name == 'lcsc_U20U21_to_C20':
    def f(rows):
        for r in rows:
            if r['Designator'] == 'U20,U21': r['LCSC Part #'] = 'C2859595'
        return rows
    edit_bom(f)
elif name == 'move_cpl_U50_onto_C65':
    rows = list(csv.DictReader(open(cpl))); c65 = next(r for r in rows if r['Designator'] == 'C65')
    def f(rows):
        for r in rows:
            if r['Designator'] == 'U50': r['Mid X'], r['Mid Y'] = c65['Mid X'], c65['Mid Y']
        return rows
    edit_cpl(f)
elif name == 'move_board_Q2_onto_C50':
    import pcbnew
    b = pcbnew.LoadBoard(pcb)
    q = b.FindFootprintByReference('Q2'); c = b.FindFootprintByReference('C50')
    q.SetPosition(c.GetPosition()); b.Save(pcb)
elif name == 'drop_cpl_U21':
    edit_cpl(lambda rows: [r for r in rows if r['Designator'] != 'U21'])
elif name == 'C79_fitted_in_bom':
    def f(rows):
        rows.append({'Comment': '10nF 50V', 'Designator': 'C79', 'Footprint': 'C_0603_1608Metric', 'LCSC Part #': 'C57112'})
        return rows
    edit_bom(f)
    def g(rows):
        rows.append({'Designator': 'C79', 'Mid X': '88.500mm', 'Mid Y': '-89.900mm', 'Layer': 'Top', 'Rotation': '180'}); return rows
    edit_cpl(g)
elif name.startswith('lcsc_row:'):
    _, desig, new = name.split(':')
    def f(rows):
        for r in rows:
            if r['Designator'] == desig: r['LCSC Part #'] = new
        return rows
    edit_bom(f)
else:
    raise SystemExit('unknown mutation')
import assembly_checks as A
res = A.run_all(pcb, bom, cpl, out_dir=None)
fails = [(r['check'], r.get('count'), r.get('summary', '')[:160]) for r in res if r['status'] == 'fail']
print(json.dumps(dict(mutation=name, fails=fails, statuses={r['check']: r['status'] for r in res})))
