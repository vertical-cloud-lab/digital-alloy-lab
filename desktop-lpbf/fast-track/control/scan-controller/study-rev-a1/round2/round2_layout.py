"""Round 2 of the refined scan board: layout fixes only, same circuit and same parts list.

    <KiCad's python> round2_layout.py after-vias.kicad_pcb out.kicad_pcb

Input: the released board after the pcb-design skill's move_vias_off_pads.py. Changes:
- J1's holes 1.4 -> 1.6 mm, J3's and J4's 1.2 -> 1.4 mm (KEFA's recommended sizes), pads widened to keep the ring;
- no solder paste on the Pico's two isolated USB test pads, 0.5 mm apart under the module, where a bridge can't be seen;
- title "rev A1".
"""
import sys

import pcbnew

MM, mm = pcbnew.FromMM, pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
for ref, hole, wide in (("J1", 1.6, 2.4), ("J3", 1.4, 2.1), ("J4", 1.4, 2.1)):
    for p in b.FindFootprintByReference(ref).Pads():
        p.SetDrillSize(pcbnew.VECTOR2I(MM(hole), MM(hole)))
        p.SetSize(pcbnew.VECTOR2I(MM(wide), p.GetSize().y))
n = 0
for p in b.FindFootprintByReference("A1").Pads():
    q = p.GetPosition()
    if not p.GetNetCode() and p.GetNumber() in ("TP2", "TP3"):
        ls = p.GetLayerSet(); ls.removeLayer(pcbnew.F_Paste); p.SetLayerSet(ls); n += 1
print("test pads without paste:", n)
for g in b.GetDrawings():
    if g.GetClass() == "PCB_TEXT" and "rev A" in g.GetText():
        g.SetText(g.GetText().replace("rev A", "rev A1")); print(g.GetText())
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[2], b)
