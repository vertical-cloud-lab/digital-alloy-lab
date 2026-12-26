#!/usr/bin/env python3
"""Round 5 board review: read the round 4 board file with KiCad's own loader (pcbnew 9.0.8)
and a fresh schematic netlist (kicad-cli sch export netlist --format kicadxml), and write one
JSON with every part, pad, pin function and net.  Nothing here uses the repo's check scripts.

usage: extract_board.py <board.kicad_pcb> <netlist.xml> <out.json>
"""
import json, sys, math
import xml.etree.ElementTree as ET
import pcbnew

def mm(v):
    return round(pcbnew.ToMM(v), 4)

def main(pcb_path, xml_path, out_path):
    b = pcbnew.LoadBoard(pcb_path)
    root = ET.parse(xml_path).getroot()
    comps = {}
    for c in root.iter('comp'):
        ref = c.get('ref')
        fields = {f.get('name'): (f.text or '') for f in c.iter('field')}
        props = {p.get('name'): p.get('value') for p in c.findall('property')}
        lib = c.find('libsource')
        comps[ref] = dict(value=(c.findtext('value') or ''), footprint=(c.findtext('footprint') or ''),
                          fields=fields, props=props,
                          lib=(lib.get('lib') + ':' + lib.get('part')) if lib is not None else '',
                          sheet=c.find('sheetpath').get('names') if c.find('sheetpath') is not None else '')
    pins = {}   # (ref, pin) -> dict(net, function, type)
    nets = {}
    for n in root.iter('net'):
        name = n.get('name')
        nodes = []
        for nd in n.findall('node'):
            pins[(nd.get('ref'), nd.get('pin'))] = dict(net=name, function=nd.get('pinfunction') or '', type=nd.get('pintype') or '')
            nodes.append([nd.get('ref'), nd.get('pin')])
        nets[name] = nodes
    # library pin lists (so unconnected pins are seen too)
    libpins = {}
    for lp in root.iter('libpart'):
        key = lp.get('lib') + ':' + lp.get('part')
        libpins[key] = [(p.get('num'), p.get('name'), p.get('type')) for p in lp.iter('pin')]

    out = dict(board=dict(), parts={}, sch_only=[], pcb_only=[])
    bb = b.GetBoardEdgesBoundingBox()
    out['board'] = dict(x0=mm(bb.GetX()), y0=mm(bb.GetY()), w=mm(bb.GetWidth()), h=mm(bb.GetHeight()),
                        copper_layers=b.GetCopperLayerCount(), thickness=mm(b.GetDesignSettings().GetBoardThickness()))
    seen = set()
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        seen.add(ref)
        pos = fp.GetPosition()
        d = dict(value=fp.GetValue(), fpid=str(fp.GetFPID().GetUniStringLibId()), layer=b.GetLayerName(fp.GetLayer()),
                 x=mm(pos.x), y=mm(pos.y), rot=fp.GetOrientationDegrees(),
                 attrs=dict(smd=bool(fp.GetAttributes() & pcbnew.FP_SMD), tht=bool(fp.GetAttributes() & pcbnew.FP_THROUGH_HOLE),
                            no_bom=bool(fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM),
                            no_pos=bool(fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES),
                            dnp=bool(fp.GetAttributes() & pcbnew.FP_DNP)),
                 fields={f.GetName(): f.GetText() for f in fp.GetFields()},
                 models=[dict(file=m.m_Filename, off=[m.m_Offset.x, m.m_Offset.y, m.m_Offset.z],
                              rot=[m.m_Rotation.x, m.m_Rotation.y, m.m_Rotation.z], show=m.m_Show) for m in fp.Models()],
                 pads=[])
        # courtyard bbox in board frame
        cy = fp.GetCourtyard(pcbnew.F_CrtYd) if fp.GetLayer() == pcbnew.F_Cu else fp.GetCourtyard(pcbnew.B_CrtYd)
        if cy.OutlineCount():
            cb = cy.BBox()
            d['courtyard'] = [mm(cb.GetX()), mm(cb.GetY()), mm(cb.GetX() + cb.GetWidth()), mm(cb.GetY() + cb.GetHeight())]
        rot = math.radians(fp.GetOrientationDegrees())
        for p in fp.Pads():
            pp = p.GetPosition()
            # position in the footprint's own frame (undo placement rotation); KiCad: +y down, rotation CCW positive on screen
            dx, dy = pcbnew.ToMM(pp.x - pos.x), pcbnew.ToMM(pp.y - pos.y)
            lx = dx * math.cos(rot) - dy * math.sin(rot)
            ly = dx * math.sin(rot) + dy * math.cos(rot)
            sz = p.GetSize(pcbnew.F_Cu) if hasattr(p, 'GetSize') else None
            try:
                sx, sy = mm(sz.x), mm(sz.y)
            except Exception:
                sx = sy = None
            ds = p.GetDrillSize()
            num = p.GetNumber()
            pin = pins.get((ref, num), {})
            d['pads'].append(dict(num=num, x=mm(pp.x), y=mm(pp.y), lx=round(lx, 4), ly=round(ly, 4),
                                  sx=sx, sy=sy, pad_rot=p.GetOrientationDegrees(),
                                  shape=p.ShowPadShape(pcbnew.F_Cu) if hasattr(p, 'ShowPadShape') else '',
                                  attr=p.ShowPadAttr(), drill=[mm(ds.x), mm(ds.y)],
                                  net=p.GetNetname(), sch_net=pin.get('net'), function=pin.get('function', ''),
                                  pintype=pin.get('type', ''),
                                  layers=[b.GetLayerName(l) for l in p.GetLayerSet().Seq()][:6],
                                  mask_margin=mm(p.GetLocalSolderMaskMargin() or 0) if p.GetLocalSolderMaskMargin() is not None else None))
        c = comps.get(ref)
        if c:
            d['sch'] = c
            d['libpins'] = libpins.get(c['lib'], [])
        out['parts'][ref] = d
    out['sch_only'] = sorted(set(comps) - seen)
    out['pcb_only'] = sorted(seen - set(comps))
    out['nets'] = nets
    json.dump(out, open(out_path, 'w'), indent=1, sort_keys=True)
    print(len(out['parts']), 'footprints;', len(comps), 'schematic parts;', len(nets), 'nets; sch_only', out['sch_only'], 'pcb_only', out['pcb_only'])

if __name__ == '__main__':
    main(*sys.argv[1:4])
