"""Fab-limit checks on a routed board (read-only): solder-mask dams between neighboring pads of each fine-pitch part,
via sizes, stub length of each protection part off the connector-to-receiver path, mounting-hole pad size.

    python3 check_fab.py board.kicad_pcb out.json
"""
import collections, json, sys
import pcbnew
from geom import Board, mm
import power_net

B = Board(sys.argv[1]); b = B.b; ds = b.GetDesignSettings(); OUT = {}
OUT["board_mask_expansion_mm"] = mm(ds.m_SolderMaskExpansion); OUT["board_mask_min_width_mm"] = mm(ds.m_SolderMaskMinWidth)

# mask dam between neighboring pads of one footprint: gap between the pads minus twice the mask expansion
dams = []
for f in b.GetFootprints():
    pads = [p for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    if len(pads) < 5: continue
    best = None
    shapes = [(p.GetNumber(), B.pad_shape(p, "F.Cu") if hasattr(B, "pad_shape") else None, p) for p in pads]
    for i in range(len(pads)):
        for j in range(i + 1, len(pads)):
            a, c = pads[i], pads[j]
            ba, bc = a.GetBoundingBox(), c.GetBoundingBox()
            dx = max(ba.GetLeft() - bc.GetRight(), bc.GetLeft() - ba.GetRight(), 0); dy = max(ba.GetTop() - bc.GetBottom(), bc.GetTop() - ba.GetBottom(), 0)
            gap = mm((dx * dx + dy * dy) ** 0.5)
            if best is None or gap < best[0]:
                ma = a.GetLocalSolderMaskMargin(); 
                best = (gap, a.GetNumber(), c.GetNumber())
    if best and best[0] < 0.45:
        exp = mm(ds.m_SolderMaskExpansion)
        dams.append(dict(ref=f.GetReference(), value=f.GetValue(), footprint=str(f.GetFPID().GetLibItemName()), pads=len(pads), pad_gap_mm=round(best[0], 3), mask_dam_mm=round(best[0] - 2 * exp, 3)))
OUT["mask_dams_under_0.45mm_gap"] = sorted(dams, key=lambda d: d["mask_dam_mm"])

vs = collections.Counter()
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA": vs[(mm(t.GetDrillValue()), mm(t.GetWidth(pcbnew.F_Cu)))] += 1
OUT["via_drill_diameter_count"] = {f"{k[0]}/{k[1]}": v for k, v in vs.items()}

stubs = {}
for net, src, clamp, dst in (("CLK_P", "J2.14", "D20.2", "U33.6"), ("CLK_N", "J2.1", "D20.1", "U33.7"), ("SYNC_P", "J2.15", "D21.2", "U34.6"), ("SYNC_N", "J2.2", "D21.1", "U34.7"),
                             ("X_P", "J2.16", "D22.2", "U35.6"), ("X_N", "J2.3", "D22.1", "U35.7"), ("Y_P", "J2.17", "D23.2", "U36.6"), ("Y_N", "J2.4", "D23.1", "U36.7"),
                             ("ST_P", "J2.19", "D25.2", "U38.6"), ("ST_N", "J2.6", "D25.1", "U38.7"), ("GATE_OUT", "J3.1", "D11.1", "R34.2"), ("AOUT", "J3.3", "D10.1", "R29.2")):
    n = power_net.extract(B, net)
    a, c, d = power_net.path(n, src, clamp), power_net.path(n, clamp, dst), power_net.path(n, src, dst)
    stubs[net] = dict(connector_to_clamp_mm=a["mm"], clamp_to_part_mm=c["mm"], connector_to_part_mm=d["mm"], clamp_stub_mm=round((a["mm"] + c["mm"] - d["mm"]) / 2, 2))
OUT["protection_stubs"] = stubs

OUT["mounting_pads"] = {f.GetReference(): sorted({(round(mm(p.GetSize().x), 2), round(mm(p.GetDrillSize().x), 2), p.GetNetname()) for p in f.Pads()}, reverse=True)[:2] for f in b.GetFootprints() if f.GetReference().startswith("MH")}
json.dump(OUT, open(sys.argv[2], "w"), indent=1, default=str)
print(json.dumps({k: OUT[k] for k in ("board_mask_expansion_mm", "board_mask_min_width_mm", "via_drill_diameter_count", "mounting_pads")}))
for d in OUT["mask_dams_under_0.45mm_gap"]: print(d)
for k, v in stubs.items(): print(k, v)
