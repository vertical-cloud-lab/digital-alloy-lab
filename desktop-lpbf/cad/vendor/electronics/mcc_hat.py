"""The MCC 134 and MCC 128 DAQ HATs (Digilent / Measurement Computing) and the hardware that stacks them on the Pi 5
(#363, fidelity wave 2).

Drawn from Digilent's customer drawings, CU_MCC_134 (10/18/2019) and CU_MCC_128 (02/03/2021), and measured off
Digilent's STEP files: MCC_134.stp, and MCC_118.stp for the MCC 128's terminal blocks (Digilent: the MCC 118 has the
MCC 128's dimensions; the two customer drawings put the same blocks at the same places, to the 0.01 mm). The stack
hardware is from MCC's install page (hardware.html): a Samtec SSQ-120-03-T-D 2x20 receptacle with extended leads
under each HAT and four standoffs per board, with Samtec's catalog page F-214 (SSW/SSQ series) for the receptacle.
The files' URLs and sha256 are in vendor_cad.py (MCC_134.stp, swapped in when cached) and in FIDELITY.md.

HAT frame = the drawings' top view: x along the 65 edge, y along the 56.5 edge with the 40-way header at the top
(rows at y 51.23 and 53.77), the screw terminals on the bottom edge (y 0), z up from the board's bottom face. The
board is 1.57 thick (the STEP). Numbers marked est. are not from these sources.
"""
from __future__ import annotations

import cadquery as cq

from .geom import Item, box, comp, cut_all, cyl, hexagon

T_PCB = 1.57                       # the STEP's board
HOLES = ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5))   # 4X dia. 2.75 (the drawings; the HAT spec's pattern)
HOLE_D = 2.75
PITCH = 3.50                       # terminal pitch: the drawings' screw positions, and the STEP's
# the block profile, measured off both STEP files (a section between two screws): (v back from the wire-entry face,
# z up from the board's bottom face). The face is vertical to z 6.57, then chamfers back 1.20 to the top at z 10.07
# (the drawings' 10.07); the block is 7.20 deep.
BLOCK_PROFILE = ((0.0, T_PCB), (0.0, 6.57), (1.20, 10.07), (7.20, 10.07), (7.20, T_PCB))
ENTRY = dict(w=2.51, z0=2.05, z1=5.20, lip=0.38, depth=3.81, c0=2.43, c1=4.18)   # the wire entry (STEP, both
# files): 2.51 wide and 3.15 tall at the face for 0.38, then the clamp's cage 1.75 tall back to 3.81
SCREW_V = 3.60                     # the screw axis behind the face (the drawings' 3.60)
RECESS = dict(d=2.80, z0=9.27)     # the screw's recess in the top (STEP: dia. 2.80, its floor at z 9.27)
PIN = dict(w=0.98, z0=-1.93)       # one solder pin per way, 1.93 below the board (STEP)
TAB = 0.56                         # the interlock tab on a block's left end, above the face's chamfer (STEP)

# Per board: blocks as (x or y of the first way's screw, ways, side). side "bottom": the row along y 0, its face at
# y 0 facing -y; side "notch": the block in the left edge's notch, its face at x 5.00 facing -x.
BOARDS = {
    "mcc134": dict(name="MCC 134", blocks=((11.36, 4, "bottom"), (28.61, 4, "bottom")),
                   posts=((7.98, 3.50), (25.23, 3.50), (42.48, 3.50)),       # STEP: dia. 2.42, z -1.19 to 8.07
                   slots=(((6.29, 7.96), (10.37, 9.71)),),                    # isolation slots (STEP, first only)
                   pin2=False),
    "mcc128": dict(name="MCC 128", blocks=((9.48, 6, "bottom"), (30.48, 4, "bottom"), (36.75, 6, "notch")),
                   posts=(), slots=(), pin2=True),
}
NOTCH = dict(x=5.00, y0=19.50, y1=36.50, r=1.0)        # the left edge's notch (both STEP files, both drawings)
HEADER40 = dict(x0=7.10, x1=57.90, y0=50.00, y1=55.00, z1=5.23, row_y=(51.23, 53.77), pin1_x=8.37)
JUMPERS = dict(x=(56.18, 58.72), y=(36.34, 38.88, 41.42), base=(54.96, 59.99, 35.07, 42.69), top=9.96,
               pin2_y=33.01)
# Samtec SSQ-120-03-T-D (catalog F-214): body 2.54 x 20 + 0.51 = 51.31 long, 4.95 wide (-D), 8.51 tall; -03 tails
# 10.00 long, 0.64 square; insertion depth 3.68 to 6.35
SSQ = dict(L=51.31, W=4.95, H=8.51, tail=10.00, pin=0.64, max_insert=6.35)
PI_HEADER = dict(base=2.50, top=8.50)          # the Pi's 2x20 male header: 2.5 base, pins to 8.5 (standard, est.)
STANDOFF = dict(L=11.0, af=5.0, thread=2.5)     # M2.5 x 11 male-female, 5 mm hex: see stack_heights()


def stack_heights():
    """Heights above the Pi's top face (mm), from the parts: the receptacle plugs onto the Pi's header and seats on
    its 2.5 base, so its body spans 2.5..11.01 and the first HAT rests on it at 11.0, which is the standoff length
    (MCC does not give it). Each next receptacle plugs onto the leads standing up through the board below; they stand
    8.44 proud of it, past the 6.35 the socket takes, so it sits 2.09 up on them. The pitch is 11.0 + 1.57."""
    b0 = PI_HEADER["base"]
    ssq1 = (b0, b0 + SSQ["H"])
    hat = [STANDOFF["L"] + k * (STANDOFF["L"] + T_PCB) for k in range(2)]
    proud = ssq1[1] + SSQ["tail"] - (hat[0] + T_PCB)
    lift = max(0.0, proud - SSQ["max_insert"])
    ssq2 = (hat[0] + T_PCB + lift, hat[0] + T_PCB + lift + SSQ["H"])
    return dict(ssq=(ssq1, ssq2), hat=hat, pitch=STANDOFF["L"] + T_PCB, proud=proud, lift=lift,
                gap_top=hat[1] - ssq2[1])


def _pcb(spec):
    b = box(0.0, 65.0, 0.0, 56.5, 0.0, T_PCB)
    b = cq.Workplane("XY").add(b).edges("|Z").fillet(3.0).val()
    n = NOTCH
    notch = cq.Workplane("XY").box(n["x"] + 2.0, n["y1"] - n["y0"], 4.0, centered=False).edges("|Z").fillet(n["r"])
    cuts = [notch.val().translate(cq.Vector(-2.0, n["y0"], -1.0))]
    cuts += [cyl(HOLE_D / 2, (x, y, -1.0), "z", 4.0) for x, y in HOLES]
    for (x0, y0), (x1, y1) in spec["slots"]:
        r = (y1 - y0) / 2
        cuts.append(cq.Workplane("XY").box(x1 - x0, y1 - y0, 4.0, centered=False).edges("|Z").fillet(r * 0.99)
                    .val().translate(cq.Vector(x0, y0, -1.0)))
    for row in HEADER40["row_y"]:                                   # the 40 plated holes
        cuts += [cyl(0.5, (HEADER40["pin1_x"] + 2.54 * k, row, -1.0), "z", 4.0) for k in range(20)]
    return cut_all(b, cuts)


def _block(n, side, first):
    """One terminal block: (body, screws, pins), in the HAT frame."""
    L = n * PITCH
    prof = cq.Workplane("YZ").polyline(BLOCK_PROFILE).close().extrude(L).val()      # x along the row, y = v
    tab = box(-TAB, 0.0, 1.20 + 0.5, 7.20, 6.57, 10.07)
    body = prof.fuse(tab)
    cuts, screws, pins = [], [], []
    for k in range(n):
        u = (k + 0.5) * PITCH
        cuts.append(box(u - ENTRY["w"] / 2, u + ENTRY["w"] / 2, -0.1, ENTRY["lip"], ENTRY["z0"], ENTRY["z1"]))
        cuts.append(box(u - ENTRY["w"] / 2, u + ENTRY["w"] / 2, ENTRY["lip"] - 0.01, ENTRY["depth"], ENTRY["c0"],
                        ENTRY["c1"]))
        cuts.append(cyl(RECESS["d"] / 2, (u, SCREW_V, RECESS["z0"]), "z", 2.0))
        screws.append(cyl(RECESS["d"] / 2 - 0.15, (u, SCREW_V, RECESS["z0"] - 0.6), "z", 0.6).cut(
            box(u - 0.3, u + 0.3, SCREW_V - 1.5, SCREW_V + 1.5, RECESS["z0"] - 0.35, RECESS["z0"] + 0.1)))
        pins.append(box(u - PIN["w"] / 2, u + PIN["w"] / 2, SCREW_V - PIN["w"] / 2, SCREW_V + PIN["w"] / 2,
                        PIN["z0"], T_PCB))
    body = cut_all(body, cuts)
    if side == "bottom":            # local x -> +x, v -> +y; the first way's screw at x = first
        loc = cq.Location(cq.Vector(first - PITCH / 2, 0.0, 0.0))
    else:                           # "notch": local x -> -y (way 1 at the top), v -> +x; the face at x 5.00
        loc = cq.Location(cq.Vector(NOTCH["x"], first + PITCH / 2, 0.0), cq.Vector(0, 0, 1), -90)
    return body.moved(loc), comp(screws).moved(loc), comp(pins).moved(loc)


def mcc_hat(key="mcc134", jumpers=()):
    """A drawn MCC HAT (grade B, Digilent's drawing and STEP measurements) in the HAT frame. jumpers: the address rows
    with a shunt (0 = A0; the order of the three rows is est.). Ports: "terminals_k", the k-th way's wire entry,
    pointing out of its face."""
    s = BOARDS[key]
    it = Item(key, f"{s['name']} DAQ HAT (Digilent)")
    it.add("board", _pcb(s), "pcb_blue")
    bodies, screws, pins = [], [], []
    k = 0
    for first, n, side in s["blocks"]:
        b, sc, pn = _block(n, side, first)
        bodies.append(b)
        screws.append(sc)
        pins.append(pn)
        for j in range(n):
            if side == "bottom":
                it.port(f"terminal_{k}", (first + j * PITCH, 0.0, (ENTRY["z0"] + ENTRY["z1"]) / 2), (0, -1, 0))
            else:
                it.port(f"terminal_{k}", (NOTCH["x"], first - j * PITCH, (ENTRY["z0"] + ENTRY["z1"]) / 2), (-1, 0, 0))
            k += 1
    it.add("terminal blocks", comp(bodies), "term_green")
    it.add("terminal screws", comp(screws + pins), "steel")
    if s["posts"]:
        it.add("posts", comp([cyl(1.21, (x, y, -1.19), "z", 9.26) for x, y in s["posts"]]), "dark")
    h = HEADER40
    leads = [box(h["pin1_x"] + 2.54 * j - 0.32, h["pin1_x"] + 2.54 * j + 0.32, row - 0.32, row + 0.32, 0.0, h["z1"])
             for row in h["row_y"] for j in range(20)]
    it.add("40-way header", box(h["x0"], h["x1"], h["y0"], h["y1"], T_PCB, T_PCB + 2.5), "black")
    it.add("40-way leads", comp(leads), "brass")
    J = JUMPERS
    x0, x1, y0, y1 = J["base"]
    jb = [box(x0, x1, y0, y1, T_PCB, T_PCB + 2.5)]
    jp = [box(x - 0.32, x + 0.32, y - 0.32, y + 0.32, -0.97, J["top"]) for x in J["x"] for y in J["y"]]
    if s["pin2"]:
        jb.append(box(x0, x1, J["pin2_y"] - 1.27, J["pin2_y"] + 1.27, T_PCB, T_PCB + 2.5))
        jp += [box(x - 0.32, x + 0.32, J["pin2_y"] - 0.32, J["pin2_y"] + 0.32, -0.97, J["top"]) for x in J["x"]]
    it.add("address header", comp(jb), "black")
    it.add("address pins", comp(jp), "brass")
    if jumpers:
        it.add("address shunts", comp([box(x0 + 0.1, x1 - 0.1, J["y"][r] - 1.25, J["y"][r] + 1.25, T_PCB + 2.5,
                                           T_PCB + 2.5 + 6.0) for r in jumpers]), "black")
    it.meta.update(grade="B", W=65.0, H=56.5, t=T_PCB, ways=k, source=f"Digilent CU_{s['name'].replace(' ', '_')}")
    return it


def ssq_receptacle():
    """Samtec SSQ-120-03-T-D in its own frame: the body's bottom (socket face) at z 0, x along its 51.31 centered on
    the HAT header's x, y across centered on the header's rows; the 40 tails from the body's top up 10.00."""
    h = HEADER40
    xc, yc = (h["pin1_x"] + h["pin1_x"] + 19 * 2.54) / 2, sum(h["row_y"]) / 2
    body = box(xc - SSQ["L"] / 2, xc + SSQ["L"] / 2, yc - SSQ["W"] / 2, yc + SSQ["W"] / 2, 0.0, SSQ["H"])
    p = SSQ["pin"] / 2
    tails = [box(h["pin1_x"] + 2.54 * j - p, h["pin1_x"] + 2.54 * j + p, row - p, row + p, SSQ["H"],
                 SSQ["H"] + SSQ["tail"]) for row in h["row_y"] for j in range(20)]
    it = Item("ssq120", "Samtec SSQ-120-03-T-D, 2x20 receptacle with extended leads")
    it.add("body", body, "black")
    it.add("tails", comp(tails), "brass")
    return it


def standoff(L=None):
    """An M2.5 male-female hex standoff, 5 mm across flats (est.), its hex from z 0 to L, the male thread below."""
    L = L or STANDOFF["L"]
    return comp([hexagon(STANDOFF["af"], (0, 0, 0), "z", L), cyl(1.25, (0, 0, -5.0), "z", 5.0)])
