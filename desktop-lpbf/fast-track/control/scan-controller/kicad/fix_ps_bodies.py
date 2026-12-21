"""Give PS1 and PS2 (Mornsun B0505S-1WR3 / B0512S-1WR3, SIP-4) their real body and move the three capacitors it
landed on (issue 551, JLCPCB order hold of 2026-12-21).

JLCPCB held the PCBA order: "PS1 has a component collision issue with nearby components. The same applies to PS2."
The custom footprint drew the 6.00 mm thick body centered on the pin row. Mornsun's datasheet (B_S-1WR3, "Dimensions
and Recommended Layout", bottom view) puts the pins 0.90 mm from one face, so the body is off-center by 2.10 mm, and
JLC's library footprints for both parts (C512048 PWRM-TH_BXXXXS-1WR3, C7465188 PWRM-TH_B0512S-1WR3_C3019592) agree.
Seen from the top with pin 1 on the left, the body reaches 5.10 mm above the pin row and 0.90 mm below it. On this
board pin 1 is at the top of a vertical row, so the body reaches 5.10 mm to the right (+x) and 0.90 mm to the left,
where it sat on C18 and C19 (PS1) and on C33 (PS2).

This script edits the routed board in place:

- PS1, PS2: fab, silkscreen and courtyard redrawn around the real body (x -0.90..+5.10 mm from the pin row), the 3D
  model shifted +2.10 mm to match, and the drills opened from 0.8 to 1.0 mm (the datasheet's recommended hole; the
  1.6 mm pads, and so the 0.94 mm copper gap across the barrier between pins 2 and 3, are unchanged).
- C18 (PS1's input capacitor) moves 1.55 mm right; its +5V pad drops straight onto the +5V track, and its GND via
  moves with its GND pad.
- C19 (PS1's output capacitor) turns 90 degrees and sits between the module and the HEAD/LASER barrier B1.
- D7 (the HEAD-side power LED) moves 0.40 mm down, clear of the new courtyard, with its via and tracks.
- C33 (PS2's input capacitor) moves 3.98 mm up, clear of the module's top end, with a straight +5V track down to the
  old junction and its GND via moved with its pad.

Then it refills the zones and saves. Run once, on the board as merged in PR 555 (it checks the starting positions
and refuses to run twice):

    python3 fix_ps_bodies.py            # edits scan-controller.kicad_pcb
    python3 export.py drc gerbers jlc   # then DRC, Gerbers, drill, BOM and CPL
"""
from __future__ import annotations

import pathlib
import re

import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
PCB = HERE / "scan-controller.kicad_pcb"

MM = pcbnew.FromMM
TOL = 0.005  # mm

# Body of the module relative to the footprint origin (the pin row's midpoint), pins along +y, pin 1 at the top.
BODY = (-0.90, -5.80, 5.10, 5.80)  # x0, y0, x1, y1, mm (datasheet: 11.60 x 6.00 x 10.16 mm, pins 0.90 mm from a face)
SILK_GROW = 0.12
CRT = (-1.15, -6.05, 5.35, 6.05)  # body + 0.25 mm (KLC), which also clears the 1.6 mm pads by >= 0.25 mm
MODEL_DX = 2.10  # mm, the .wrl body is centered on the origin
DRILL = 1.00  # mm, datasheet's recommended hole (pins are 0.50 x 0.30 mm)


def pt(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def mm(v):
    return pcbnew.ToMM(v)


def same(p, x, y):
    return abs(mm(p.x) - x) < TOL and abs(mm(p.y) - y) < TOL


def find_track(tracks, net, a, b):
    """The track segment between points a and b (either direction) on net."""
    for t in tracks:
        if t.GetClass() == "PCB_VIA" or t.GetNetname() != net:
            continue
        s, e = t.GetStart(), t.GetEnd()
        if (same(s, *a) and same(e, *b)) or (same(s, *b) and same(e, *a)):
            return t
    raise SystemExit(f"no {net} track {a} -> {b}: is the board already fixed?")


def find_via(tracks, net, at):
    for t in tracks:
        if t.GetClass() == "PCB_VIA" and t.GetNetname() == net and same(t.GetPosition(), *at):
            return t
    raise SystemExit(f"no {net} via at {at}: is the board already fixed?")


def add_track(board, net, a, b, width):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pt(*a))
    t.SetEnd(pt(*b))
    t.SetWidth(MM(width))
    t.SetLayer(pcbnew.F_Cu)
    t.SetNet(board.FindNet(net))
    board.Add(t)
    return t


def reshape(track, a, b):
    """Reuse a segment that has to go (BOARD.Remove() crashes KiCad 9.0.8's Python 3.14 bindings on the next
    GetTracks()), keeping its net, layer and width."""
    track.SetStart(pt(*a))
    track.SetEnd(pt(*b))


def set_endpoint(track, old, new):
    if same(track.GetStart(), *old):
        track.SetStart(pt(*new))
    elif same(track.GetEnd(), *old):
        track.SetEnd(pt(*new))
    else:
        raise SystemExit(f"track has no end at {old}")


def redraw_module(fp):
    """Fab, silk and courtyard around the real body; 3D model offset; 1.0 mm drills.

    The footprint (lib/scan_controller.pretty) has exactly four shapes: a fab rectangle, a silk rectangle, a silk
    pin-1 tick and a courtyard rectangle. They are reshaped in place: removing shapes from a footprint breaks
    KiCad 9.0.8's SWIG type table for the rest of the session."""
    assert abs(fp.GetOrientationDegrees()) < 1e-6, "the redraw assumes the module is at 0 degrees"
    ox, oy = mm(fp.GetPosition().x), mm(fp.GetPosition().y)
    shapes = {}
    for g in fp.GraphicalItems():
        if g.GetClass() == "PCB_SHAPE":
            key = (g.GetLayer(), "rect" if g.GetShape() == pcbnew.SHAPE_T_RECT else "line")
            shapes.setdefault(key, []).append(g)
    want = {(pcbnew.F_Fab, "rect"), (pcbnew.F_SilkS, "rect"), (pcbnew.F_SilkS, "line"), (pcbnew.F_CrtYd, "rect")}
    if set(shapes) != want or any(len(v) != 1 for v in shapes.values()):
        raise SystemExit(f"{fp.GetReference()}: unexpected footprint shapes {sorted(shapes)}")

    def put(key, a, b):
        s = shapes[key][0]
        s.SetStart(pt(ox + a[0], oy + a[1]))
        s.SetEnd(pt(ox + b[0], oy + b[1]))

    x0, y0, x1, y1 = BODY
    g = SILK_GROW
    put((pcbnew.F_Fab, "rect"), (x0, y0), (x1, y1))
    put((pcbnew.F_SilkS, "rect"), (x0 - g, y0 - g), (x1 + g, y1 + g))
    # pin-1 mark: a chamfer across the silk corner next to pin 1, on the face the pins sit 0.90 mm from
    put((pcbnew.F_SilkS, "line"), (x0 - g, y0 - g + 0.95), (x0 - g + 0.95, y0 - g))
    put((pcbnew.F_CrtYd, "rect"), CRT[:2], CRT[2:])
    for p in fp.Pads():
        p.SetDrillSize(pcbnew.VECTOR2I(MM(DRILL), MM(DRILL)))


def main():
    board = pcbnew.LoadBoard(str(PCB))
    fp = board.FindFootprintByReference

    # starting state (PR 555): refuse to run on anything else
    start = {"C18": (68.75, 46.73, 0), "C19": (68.75, 53.81, 0), "C33": (115.7, 45.98, 90), "D7": (68.85, 57.175, 270),
             "PS1": (63.0, 50.0, 0), "PS2": (110.7, 50.0, 0)}
    for ref, (x, y, r) in start.items():
        f = fp(ref)
        if not same(f.GetPosition(), x, y) or abs((f.GetOrientationDegrees() - r) % 360) > 1e-6:
            raise SystemExit(f"{ref} is not where PR 555 left it; is the board already fixed?")

    for ref in ("PS1", "PS2"):
        redraw_module(fp(ref))

    # --- PS1's input capacitor C18: 1.55 mm right, pads (69.35, 46.73) +5V and (71.25, 46.73) GND ---
    fp("C18").SetPosition(pt(70.30, 46.73))
    tracks = list(board.GetTracks())  # look everything up before editing anything
    t_in = find_track(tracks, "+5V", (65.0, 46.73), (67.8, 46.73))
    t_diag = find_track(tracks, "+5V", (68.922, 47.852), (67.8, 46.73))
    t_rail = find_track(tracks, "+5V", (110.7, 47.852), (68.922, 47.852))
    v18 = find_via(tracks, "GND", (69.7, 46.73))
    t_h = find_track(tracks, "+5V_H", (63.0, 53.81), (67.8, 53.81))
    t_g1 = find_track(tracks, "GND_H", (69.7, 55.538), (69.7, 53.81))
    t_g2 = find_track(tracks, "GND_H", (68.85, 56.388), (69.7, 55.538))
    v7 = find_via(tracks, "GND_H", (68.85, 56.388))
    t_led = find_track(tracks, "LED_HEAD", (68.85, 59.925), (68.85, 57.962))
    v33 = find_via(tracks, "GND", (115.7, 45.03))

    set_endpoint(t_in, (67.8, 46.73), (69.35, 46.73))
    reshape(t_diag, (69.35, 46.73), (69.35, 47.852))  # was the diagonal into the old pad; now a drop onto the rail
    set_endpoint(t_rail, (68.922, 47.852), (69.35, 47.852))
    v18.SetPosition(pt(71.25, 46.73))

    # --- PS1's output capacitor C19: turned to 270 degrees at (69.55, 53.81); pad 1 +5V_H on top, pad 2 GND_H below
    c19 = fp("C19")
    c19.SetPosition(pt(69.55, 53.81))
    c19.SetOrientationDegrees(270)
    pads = {p.GetNumber(): (round(mm(p.GetPosition().x), 3), round(mm(p.GetPosition().y), 3)) for p in c19.Pads()}
    assert pads == {"1": (69.55, 52.86), "2": (69.55, 54.76)}, pads
    reshape(t_h, (63.0, 53.81), (67.65, 53.81))
    add_track(board, "+5V_H", (67.65, 53.81), (68.60, 52.86), 0.40)
    add_track(board, "+5V_H", (68.60, 52.86), (69.55, 52.86), 0.40)
    reshape(t_g1, (69.55, 54.76), (69.55, 56.088))
    reshape(t_g2, (69.55, 56.088), (68.85, 56.788))  # to the via in D7's cathode pad

    # --- D7 0.40 mm down: its courtyard touched the module's new courtyard (the bodies were 0.67 mm apart) ---
    d7 = fp("D7")
    d7.SetPosition(pt(mm(d7.GetPosition().x), mm(d7.GetPosition().y) + 0.40))
    v7.SetPosition(pt(68.85, 56.788))
    set_endpoint(t_led, (68.85, 57.962), (68.85, 58.362))

    # --- PS2's input capacitor C33: 3.98 mm up at (115.7, 42.0), still at 90 degrees; pad 1 +5V below, pad 2 GND above
    c33 = fp("C33")
    c33.SetPosition(pt(115.7, 42.0))
    pads = {p.GetNumber(): (round(mm(p.GetPosition().x), 3), round(mm(p.GetPosition().y), 3)) for p in c33.Pads()}
    assert pads == {"1": (115.7, 42.95), "2": (115.7, 41.05)}, pads
    v33.SetPosition(pt(115.7, 41.05))
    add_track(board, "+5V", (115.7, 42.95), (115.7, 46.93), 0.40)  # to the old junction of the +5V tracks

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    pro = PCB.with_suffix(".kicad_pro")
    keep = pro.read_text()  # BOARD.Save() rewrites the project file with every default; keep the checked-in one
    board.Save(str(PCB))
    pro.write_text(keep)
    PCB.with_suffix(".kicad_prl").unlink(missing_ok=True)
    # the 3D model offset: FOOTPRINT.Models() hands Python copies, so set it in the saved file
    text = PCB.read_text()
    pat = re.compile(r'(\(model "\$\{KIPRJMOD\}/lib/3d/SIP-4_B05xxS-1WR3\.wrl"\s*\(offset\s*\(xyz) 0 0 0\)')
    text, n = pat.subn(rf"\1 {MODEL_DX:g} 0 0)", text)
    if n != 2:
        raise SystemExit(f"expected the two modules' 3D models, found {n}")
    PCB.write_text(text)
    print("saved", PCB.name)


if __name__ == "__main__":
    main()
