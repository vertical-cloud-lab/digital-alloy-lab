"""Gas ablation cases (issue 558): the repo's buoyant purge case (analysis/cfd/make_case.py) with variants, no edits to it.

  --vent   door | wall | none   door: 40 x 20 mm hole in the door's inner face (the dish's top, parts.csv G9);
                                wall: the repo's own vent_high (right wall, 3 mm under the rim lip; round 3's baseline);
                                none: the collector's port is the only exit (G1 no_door_vent)
  --inlet  diffuser | bare      diffuser: the repo's 40 x 40 mm face low on the left wall; bare: a 7 x 7 mm port
                                (49 mm2, a 3/8 in. bulkhead's bore) at the same centre, a jet (G2 bare_inlet)
Extra probes: the bed at 1 and 3 mm over the plate; a cell zone 'bedslab' (|x|,|y| < 20 mm of the bed's centre,
0-6 mm over the plate) averaged every 5 steps.
"""
import argparse, json, pathlib, sys
CFD = pathlib.Path(sys.argv[sys.argv.index("--cfd") + 1]) if "--cfd" in sys.argv else None
sys.path.insert(0, str(CFD)); import make_case as mc

ap = argparse.ArgumentParser()
ap.add_argument("--cfd"); ap.add_argument("--geom"); ap.add_argument("--out")
ap.add_argument("--vent", default="door"); ap.add_argument("--inlet", default="diffuser")
ap.add_argument("--lpm", type=float, default=20.0); ap.add_argument("--res", default="coarse")
ap.add_argument("--t-end", type=float, default=420.0); ap.add_argument("--max-co", type=float, default=30.0)
a = ap.parse_args()
BARE = a.inlet == "bare"
orig_ports, orig_mesh = mc.ports, mc.mesh_files

def ports(g):
    P = orig_ports(g)
    x0, x1, y0, y1, z0, z1 = g["enclosure"]
    P["vent_door"] = (x1 - 60, x1 - 20, y1 - 65, y1 - 25, z1 - 1, z1 + 1)
    if BARE:
        ym = 0.5 * (y0 + y1); zc = z0 + g.get("port_margin", 3.0) + 20
        P["purge_low"] = (x0 - 1, x0 + 1, ym - 3.5, ym + 3.5, zc - 3.5, zc + 3.5)
    return P

def mesh_files(g, res, profile="cross"):
    files, meta = orig_mesh(g, res, profile)
    x0, x1, y0, y1, z0, z1 = g["enclosure"]
    m = 1e-3
    if BARE:
        ym = 0.5 * (y0 + y1); zc = z0 + g.get("port_margin", 3.0) + 20
        lo = ((x0 - 1) * m, (ym - 10) * m, (zc - 10) * m); hi = ((x0 + 25) * m, (ym + 10) * m, (zc + 10) * m)
        s = files["system/snappyHexMeshDict"]
        s = s.replace("    top  { type searchableBox", f"    portb {{ type searchableBox; min ({lo[0]:.6g} {lo[1]:.6g} {lo[2]:.6g}); max ({hi[0]:.6g} {hi[1]:.6g} {hi[2]:.6g}); }}\n    top  {{ type searchableBox", 1)
        s = s.replace("        top  { mode inside; levels ((1e15 1)); }", "        portb { mode inside; levels ((1e15 3)); }\n        top  { mode inside; levels ((1e15 1)); }", 1)
        assert "portb" in s.split("refinementRegions")[1]
        files["system/snappyHexMeshDict"] = s
    zb = g["zb"]; bx, by = [v * m for v in g.get("block_c", (0.0, 0.0))]
    t = files["system/topoSetDict"]
    t = t.rstrip().rstrip(";").rstrip().rstrip(")") + (
        f"\n    {{ name bedslabCells; type cellSet; action new; source boxToCell; box ({bx-20*m:.6g} {by-20*m:.6g} {zb*m:.6g}) ({bx+20*m:.6g} {by+20*m:.6g} {(zb+6)*m:.6g}); }}\n"
        "    { name bedslab; type cellZoneSet; action new; source setToCellZone; set bedslabCells; }\n);\n")
    files["system/topoSetDict"] = t
    return files, meta

mc.ports, mc.mesh_files = ports, mesh_files
mc.PORTS = mc.PORTS + ("vent_door",)
_g = json.loads((pathlib.Path(a.geom) / "geom.json").read_text())
T3 = _g.get("bed") == "t3"
if T3:
    mc.PORTS = mc.PORTS + ("outlet_l|outlet_r",)
out = {"door": "vent_door", "wall": "vent_high", "none": "outlet_l|outlet_r" if T3 else "outlet"}[a.vent]
sys.argv = ["make_case", "--geom", a.geom, "--out", a.out, "--kind", "buoyant", "--profile", "purge", "--res", a.res,
            "--nozzle-lpm", "0", "--purge-lpm", str(a.lpm), "--inlet", "purge_low", "--outlet", out,
            "--bed", "t3" if T3 else "d40", "--t-end", str(a.t_end), "--t-write", "30", "--max-co", str(a.max_co)]
# make_case's argparse limits --outlet to PORTS[2:] at parse time: PORTS was extended above
mc_main = open(CFD / "make_case.py").read().split('if __name__ == "__main__":')[1]
exec(mc_main.replace("\n    ", "\n").strip(), vars(mc))
# post-edit: probes and the slab average
out_p = pathlib.Path(a.out); g = json.loads((pathlib.Path(a.geom) / "geom.json").read_text()); zb = g["zb"]
cd = (out_p / "system/controlDict").read_text()
i = cd.index("probeLocations"); j = cd.index(")", cd.index("(", i) + 1)
# replace the whole probeLocations list: find its closing ");"
k = cd.index(");", i)
bx, by = g.get("block_c", (0.0, 0.0))
pts = f"({bx*1e-3:.6g} {by*1e-3:.6g} {(zb+3)*1e-3:.6g}) ({bx*1e-3:.6g} {by*1e-3:.6g} {(zb+1)*1e-3:.6g}) {mc.slide_pt(g)}"
cd = cd[:i] + f"probeLocations ({pts}" + cd[k:]
cd = cd.replace("    probes {", "    bedslab { type volFieldValue; libs (fieldFunctionObjects); fields (O2 N2 Ar); operation volAverage; regionType cellZone; name bedslab; writeFields false; writeControl timeStep; writeInterval 5; log false; }\n    probes {", 1)
(out_p / "system/controlDict").write_text(cd)
meta = json.loads((out_p / "case_meta.json").read_text()); meta["variant"] = dict(vent=a.vent, inlet=a.inlet, lpm=a.lpm)
(out_p / "case_meta.json").write_text(json.dumps(meta, indent=1, default=float))
if T3 and "|" in out:      # the collector's two end ports: a quoted regex as the BC key; the analyzer is the left port
    q = '"(outlet_l|outlet_r)"'
    for f in (out_p / "0").iterdir():
        f.write_text(f.read_text().replace("    outlet_l|outlet_r {", f"    {q} {{"))
    cd = (out_p / "system/controlDict").read_text().replace("name outlet_l|outlet_r;", "name outlet_l;")
    (out_p / "system/controlDict").write_text(cd)
