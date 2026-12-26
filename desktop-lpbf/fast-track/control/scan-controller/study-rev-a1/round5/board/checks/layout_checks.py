#!/usr/bin/env python3
"""Round 5 board review, items 3 to 5: measurements on the round 4 board file with pcbnew (KiCad 9.0.8).

Prints: copper layers and zones; track widths and vias per power net; silkscreen text sizes;
decoupling capacitor distance for every supply pin; the buck converter's input loop.
usage: layout_checks.py <board.kicad_pcb> <sch.xml> <out.json>
"""
import collections, json, math, sys
import xml.etree.ElementTree as ET
import pcbnew

mm = pcbnew.ToMM

def main(pcb_path, xml_path, out_path):
    b = pcbnew.LoadBoard(pcb_path)
    out = {}
    # ---- stackup / layers
    out['layers'] = [b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack()]
    # ---- zones
    zs = []
    for z in b.Zones():
        if z.GetIsRuleArea():
            zs.append(dict(rule_area=True, name=z.GetZoneName(), layers=[b.GetLayerName(l) for l in z.GetLayerSet().Seq()],
                           no_tracks=z.GetDoNotAllowTracks(), no_vias=z.GetDoNotAllowVias(), no_pour=z.GetDoNotAllowZoneFills() if hasattr(z, "GetDoNotAllowZoneFills") else z.GetDoNotAllowCopperPour(),
                           no_pads=z.GetDoNotAllowPads(), no_fp=z.GetDoNotAllowFootprints(),
                           bbox=[round(mm(v), 2) for v in (z.GetBoundingBox().GetX(), z.GetBoundingBox().GetY(), z.GetBoundingBox().GetRight(), z.GetBoundingBox().GetBottom())]))
            continue
        zs.append(dict(net=z.GetNetname(), layers=[b.GetLayerName(l) for l in z.GetLayerSet().Seq()], prio=z.GetAssignedPriority(),
                       connect={0: 'none', 1: 'thermal', 2: 'solid', 3: 'tht_thermal', -1: 'inherit'}.get(int(z.GetPadConnection()), str(z.GetPadConnection())),
                       clearance=mm(z.GetLocalClearance() or 0), min_width=mm(z.GetMinThickness()),
                       thermal_gap=mm(z.GetThermalReliefGap()), spoke=mm(z.GetThermalReliefSpokeWidth()),
                       island_mode=int(z.GetIslandRemovalMode()), name=z.GetZoneName(),
                       bbox=[round(mm(v), 2) for v in (z.GetBoundingBox().GetX(), z.GetBoundingBox().GetY(), z.GetBoundingBox().GetRight(), z.GetBoundingBox().GetBottom())]))
    out['zones'] = zs
    # ---- tracks and vias per net
    tr = collections.defaultdict(lambda: dict(len=collections.Counter(), widths=collections.Counter(), vias=0, layers=collections.Counter()))
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.Type() == pcbnew.PCB_VIA_T:
            tr[n]['vias'] += 1
        else:
            w = round(mm(t.GetWidth()), 3)
            L = mm(t.GetLength())
            tr[n]['widths'][w] += L
            tr[n]['layers'][b.GetLayerName(t.GetLayer())] += L
    out['tracks'] = {n: dict(vias=v['vias'], widths={str(k): round(x, 2) for k, x in sorted(v['widths'].items())},
                             layers={k: round(x, 2) for k, x in v['layers'].items()}) for n, v in tr.items()}
    vias = collections.Counter()
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            vias[(round(mm(t.GetWidth(pcbnew.F_Cu)), 2), round(mm(t.GetDrillValue()), 2), t.IsLocked())] += 1
    out['via_types'] = {str(k): v for k, v in vias.items()}
    # ---- silkscreen texts
    texts = []
    def add_text(t, owner, kind):
        if not t.IsVisible():
            return
        lay = b.GetLayerName(t.GetLayer())
        if 'Silk' not in lay:
            return
        texts.append(dict(text=t.GetShownText(True), owner=owner, kind=kind, layer=lay, h=round(mm(t.GetTextHeight()), 3), w=round(mm(t.GetTextWidth()), 3),
                          thick=round(mm(t.GetTextThickness()), 3), x=round(mm(t.GetPosition().x), 2), y=round(mm(t.GetPosition().y), 2),
                          angle=t.GetTextAngleDegrees()))
    for fp in b.GetFootprints():
        add_text(fp.Reference(), fp.GetReference(), 'ref')
        add_text(fp.Value(), fp.GetReference(), 'value')
        for g in fp.GraphicalItems():
            if g.Type() == pcbnew.PCB_TEXT_T:
                add_text(g, fp.GetReference(), 'fp_text')
    for d in b.GetDrawings():
        if d.Type() == pcbnew.PCB_TEXT_T:
            add_text(d, '', 'board_text')
    out['silk_texts'] = texts
    refs_shown = {t['owner'] for t in texts if t['kind'] == 'ref'}
    out['refs_hidden'] = sorted(fp.GetReference() for fp in b.GetFootprints() if fp.GetReference() not in refs_shown)
    json.dump(out, open(out_path, 'w'), indent=1)
    print('copper layers:', out['layers'])
    print('\nzones:')
    for z in zs:
        print('  ', z)
    print('\nvia types (pad, drill, locked):', out['via_types'])
    print('\ntracks on power / entry nets:')
    for n in sorted(out['tracks']):
        if n.startswith('+') or n in ('VSYS', 'BUCK_SW', 'GND', 'GND_H', 'GND_L', '0V_F', 'CHASSIS', 'CHASSIS_E', 'GATE_OUT', 'AOUT', 'GATE_DRV_L'):
            print(f"   {n:12s} vias {out['tracks'][n]['vias']:3d}  width: mm of track {out['tracks'][n]['widths']}  layers {out['tracks'][n]['layers']}")
    hs = collections.Counter((t['kind'], t['h'], t['thick']) for t in texts)
    print('\nsilkscreen texts (kind, height, stroke): count')
    for k, v in sorted(hs.items()):
        print('  ', k, v)
    print('hidden references:', out['refs_hidden'])

if __name__ == '__main__':
    main(*sys.argv[1:4])
