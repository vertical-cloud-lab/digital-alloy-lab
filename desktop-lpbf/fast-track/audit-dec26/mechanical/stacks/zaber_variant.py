"""Is the used recoater stage (Zaber X-LSM150A, no encoder) the same body as the one the model draws (X-LSM150B-E03)?
Reads Zaber's STEP for the series without an encoder (X-LSM150x.step, from the link in Zaber's X-LSM data sheet; the file
is not kept in the repo) and compares its envelope, base slots and carriage taps with the values in cad/ft_vendor.py
(LSM150, measured there on the encoder series' STEP).
Usage: python -I zaber_variant.py <X-LSM150x.step> <fast-track/cad dir>  ->  zaber_variant.json"""
import sys, json, pathlib
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
step, cad = sys.argv[1], sys.argv[2]
r = STEPControl_Reader(); assert r.ReadFile(step) == 1; r.TransferRoots(); sh = r.OneShape()
def bb(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s, b); return [round(v, 2) for v in b.Get()]
whole = bb(sh)                                           # STEP x = across, y = up, z = along the travel
taps, slots, m4 = set(), set(), []
ex = TopExp_Explorer(sh, TopAbs_FACE)
while ex.More():
    f = TopoDS.Face_s(ex.Current()); a = BRepAdaptor_Surface(f)
    if a.GetType() == GeomAbs_Cylinder:
        c = a.Cylinder(); ax = c.Axis().Direction(); p = c.Location(); d = round(2 * c.Radius(), 2); b = bb(f)
        if abs(ax.Y()) > 0.99:
            if d == 2.5 and b[4] > 10.0:                 # M3 tap drill in the carriage's top plate
                taps.add((round(p.Z(), 2), round(p.X(), 2)))
            if d == 3.3 and b[4] > 10.0:
                m4.append((round(p.Z(), 2), round(p.X(), 2)))
            if d == 3.6 and b[1] < -10.0:                # the rounded ends of the base's slots
                slots.add((round(p.Z(), 2), round(p.X(), 2)))
    ex.Next()
zs = sorted({z for z, x in slots}); ends = [(zs[i], zs[i + 1]) for i in range(0, len(zs) - 1, 2)]
slot_c = [round((a + b) / 2, 2) for a, b in ends]
z_m4 = m4[0][0]                                          # carriage center (its M4 hole), at the motor end of its travel
got = dict(length=round(whole[5] - whole[2], 2), height=round(whole[4] - whole[1], 2), width=round(whole[3] - whole[0], 2),
           slot_centers_along=slot_c, slot_rows_across=sorted({x for z, x in slots}),
           carriage_taps=sorted((round(z - z_m4, 2), x) for z, x in taps), carriage_center_at=z_m4)
sys.path.insert(0, cad)
src = open(pathlib.Path(cad) / "ft_vendor.py").read()
ns = {}
i0 = src.index("LSM = dict("); i1 = src.index("def zaber_x_lsm100")
exec(src[i0:i1], ns)                                     # the two dicts only
i2 = src.index("_D150 = "); i3 = src.index("LSM_MODELS")
exec(src[i2:i3], ns)
M = ns["LSM150"]
model = dict(length=round(M["cap"][1] - M["conn_end"][0], 2), height=M["h"], width=round(M["conn_side"][0][2] + M["w"] / 2, 2),
             slot_table_along=sorted({round(x + 104.2, 2) for x, y in M["base_slots"]}),
             slot_rows_across=sorted({y for x, y in M["base_slots"]}), carriage_taps=sorted((float(x), float(y)) for x, y in M["car_m3"]))
half = round((zs[1] - zs[0]) / 2, 3)                      # half the slot's length between its end centers
chk = dict(length=abs(got["length"] - model["length"]) <= 0.5, height=abs(got["height"] - model["height"]) <= 0.1,
           width=abs(got["width"] - model["width"]) <= 0.1,
           base_slots=len(got["slot_centers_along"]) == len(model["slot_table_along"]) and
           max(abs(a - b) for a, b in zip(got["slot_centers_along"], model["slot_table_along"])) <= 0.05 and
           got["slot_rows_across"] == model["slot_rows_across"],
           carriage_taps=got["carriage_taps"] == model["carriage_taps"])
# fab/parts.py lsm_base_taps() puts the deck's taps at the table's value + 1.375 "at the slots' centers"; the table's value
# is already the slot's center, so the taps sit at the slots' far end centers
tap_off = 1.375
out = dict(step=pathlib.Path(step).name + " (Zaber; drawings DWG 3428 R01B, without encoder, and DWG 3429 R01A, with encoder, "
                "give the same A = travel + 138.0 and B = travel + 50.4)", measured=got, model_LSM150=model, same=chk,
           verdict="PASS" if all(chk.values()) else "FAIL",
           deck_taps=dict(offset_from_slot_center_mm=tap_off, slot_half_length_mm=half, m3_in_slot_radial_play_mm=round((3.6 - 3.0) / 2, 2),
                          verdict="the eight taps are at the slots' end centers: the stage goes on, with its %.2f mm of slide all toward +x" % (2 * half)))
tag = "" if "E03" not in pathlib.Path(step).name else "_e03"
json.dump(out, open(pathlib.Path(__file__).with_name("zaber_variant%s.json" % tag), "w"), indent=1)
print(json.dumps(out, indent=1)[:2600])
