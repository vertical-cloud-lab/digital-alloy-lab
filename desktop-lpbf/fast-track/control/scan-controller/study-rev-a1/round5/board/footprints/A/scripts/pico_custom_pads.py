#!/usr/bin/env python3
"""A1 (Pico 2): copper bounding box of every numbered pad and of the custom-shape pads, from the board file
(pcbnew), to confirm that the square-cornered ground pads are full size. Read-only."""
import pcbnew, collections
BOARD = "/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/round4/scan-controller.kicad_pcb"
b = pcbnew.LoadBoard(BOARD); mm = pcbnew.ToMM
fp = b.FindFootprintByReference("A1")
sizes = collections.Counter(); custom = []
for pad in fp.Pads():
    if not pad.GetNumber(): continue
    bb = pad.GetBoundingBox()
    w, h = round(mm(bb.GetWidth()), 2), round(mm(bb.GetHeight()), 2)
    shape = pad.ShowPadShape(pcbnew.F_Cu) if hasattr(pad, "ShowPadShape") else "?"
    sizes[(shape, w, h)] += 1
    if "ustom" in str(shape) or pad.GetNumber() in ("D2",):
        custom.append((pad.GetNumber(), w, h, pad.GetNetname()))
for k, v in sorted(sizes.items(), key=str): print(v, k)
print("custom-shape pads:", custom)
