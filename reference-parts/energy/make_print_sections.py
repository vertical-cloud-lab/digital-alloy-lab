"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md, and a few more, out of their reconstructions.

Energy field (digital-alloy-lab issue 578); copied from vertical-cloud-lab/aerospace-am-reference-parts@561a5fa
(`make_print_sections.py`). Changes: the SECTIONS table names the energy parts' pieces, and a "cyl" piece may be
off-center (optional cx, cy; default 0, so the aerospace entries would cut the same). The pieces' STEP and STL files
are gitignored here and go in the release zip with the full models; the preview PNG and JSON are committed.

    python make_print_sections.py <slug> [<slug> ...]     (CadQuery env; one part per call keeps memory bounded)

For each slug in SECTIONS this imports `<slug>/<slug>.step`, keeps the part inside a box or cylinder given in the
model's own coordinates (or the whole part), scales it if asked, and writes `<slug>/print/<name>.step`, `.stl`, a
preview `.png` and `<name>.json` (size, FT-1 bed and fit, fine features). The pieces are geometry for test prints:
cut faces are flat and open any internal channels they cross, which is what lets the powder out of a coupon.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import _vtk_render, ft1_fit  # noqa: E402

# name, kind ("whole" | "box" | "cyl"), params (model mm), scale, what it tests
SECTIONS = {
    "stuttgart-am-micro-injector-porous-pilot": [
        ("tip-15mm", "box", dict(x0=-4, x1=4, y0=-4, y1=4, z0=72, z1=88), 1.0,
         "the top 15 mm at full size: 19 micro-tubes (0.2 mm walls, 0.4 mm bores) with 342 holes of 250 um, below FT-1's "
         "limits; a resolution and powder-removal benchmark"),
    ],
    "lancaster-slm-316l-pemfc-bipolar-plate": [
        ("whole-plate-46mm", "box", dict(x0=-24, x1=24, y0=-24, y1=24, z0=-1, z1=6), 1.0,
         "the whole fuel-cell bipolar plate at full size: the 1 mm serpentine on one face and 1 mm air grooves on the "
         "other, in 316L as the original"),
    ],
    "utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate": [
        ("flow-field-46mm", "box", dict(x0=-23, x1=23, y0=-23, y1=23, z0=-1, z1=6), 1.0,
         "a 46 mm square of the cathode plate through the parallel flow field at full size, in 316L as the original"),
    ],
    "baker-hughes-novalt12-am-s1n-nozzle-sector": [
        ("midspan-slice-11mm", "box", dict(x0=-23, x1=29, y0=-32, y1=28, z0=-5.5, z1=5.5), 1.0,
         "an 11 mm mid-span slice of the nozzle sector: the hollow airfoil walls, internal cooling cavity and film "
         "holes, cut open so the powder can be cleared"),
    ],
    "siemens-sgt-800-am-vane-1": [
        ("airfoil-slice-11mm", "box", dict(x0=-48, x1=30, y0=-42, y1=28, z0=31, z1=42), 1.0,
         "an 11 mm mid-span slice of the airfoil: the in-wall cooling channels near the hot surface, the central "
         "cavity and the trailing edge"),
    ],
    "dow-tarragona-ti64-vacuum-pump-impeller": [
        ("rim-sector-11mm", "box", dict(x0=58, x1=115.5, y0=-23, y1=23, z0=-0.5, z1=10.5), 1.0,
         "the outer 57 mm of the disc with the vane roots and tips at full size, 11 mm tall"),
    ],
    "umd-in718-manifold-microchannel-hx": [
        ("core-slab-11mm", "box", dict(x0=-0.5, x1=67.5, y0=13.5, y1=60.5, z0=-0.5, z1=10.5), 1.0,
         "the bottom 10.5 mm at full size: skin, hot manifold, 45 degree hot fins, 0.5 mm sheet and cold fins, open at both cut faces"),
    ],
    "cmu-ucdavis-micro-pin-sco2-receiver-panel": [
        ("pin-field-50x40", "box", dict(x0=-25, x1=25, y0=-20, y1=20, z0=-0.5, z1=4.6), 1.0,
         "a 50 x 40 mm piece of the pin field at full size: 0.5 mm plates, 1.2 mm pins in the 2.1 mm channel, back ribs"),
    ],
    "sandia-fractal-csp-receiver-prototypes": [
        ("tube-slice-11mm", "box", dict(x0=-23, x1=23, y0=-7, y1=15, z0=20, z1=31), 1.0,
         "an 11 mm slice of the five light-trapping tubes at full size"),
    ],
    "mcgill-nrc-premix-micromix-h2-injector-array": [
        ("exit-wall-14mm", "box", dict(x0=3.0, x1=12.5, y0=-12.5, y1=12.5, z0=-14.5, z1=0.5), 1.0,
         "a segment of the center injector's exit wall at full size: micromix gallery, 0.6 mm jets and the feed passage"),
    ],
    "ge-gt13e2-amp-first-stage-stator-heat-shield": [
        ("midaxial-slab-11mm", "box", dict(x0=-2.5, x1=25.5, y0=-52, y1=52, z0=-5.5, z1=5.5), 1.0,
         "an 11 mm slab across the shield at mid-axial position: the cooling cavity, hot wall and effusion holes"),
    ],
    "siemens-sgt-600-700-800-am-dle-burner": [
        ("swirler-sector-11mm", "box", dict(x0=40, x1=86, y0=-22, y1=22, z0=8, z1=19), 1.0,
         "an 11 mm slice of the swirler head at full size: the back plate with its fuel gallery and the roots of two hollow vanes with their fuel bores"),
    ],
    "shell-bonney-forge-gate-valve-1p5-in-class150": [
        ("run-slab-11mm", "box", dict(x0=-83, x1=25, y0=-5.5, y1=5.5, z0=-23.5, z1=23.5), 1.0,
         "an 11 mm slab through the bore along the run at full size: the flange with its raised face, the hub, the "
         "38 mm bore and the chamber wall of the printed 316L body"),
    ],
    "ge-research-binder-jet-sco2-recuperator": [
        ("cross-slice-11mm", "box", dict(x0=-5.5, x1=5.5, y0=-23, y1=23, z0=-20, z1=20), 1.0,
         "an 11 mm slice across the hexagonal core at full size: 173 channels of 1.8 mm with 0.8 mm walls, open at "
         "both cut faces"),
    ],
    "ucdavis-cmu-molten-salt-sco2-primary-hx": [
        ("two-plates-50x46", "box", dict(x0=-25, x1=25, y0=-23, y1=23, z0=-0.5, z1=7.4), 1.0,
         "two sCO2 plates and the salt channel between them at full size: 1.2 mm pins in closed 1.8 mm channels "
         "between 0.5 mm walls, and the 45 degree salt-side struts"),
    ],
    "liburdi-laser-ded-igt-blade-tip-repair": [
        ("tip-region-11mm", "box", dict(x0=-32, x1=26, y0=-22, y1=14, z0=33.5, z1=44.5), 1.0,
         "the rebuilt blade tip at full size: squealer rim, tip cap and cooling holes; the deposit zone of the repair"),
    ],
    # pieces for parts added on 2026-12-18 (second resume of issue 578)
    "baker-hughes-fluid-analysis-tool-filter-screen": [
        ("whole-screen", "whole", {}, 1.0,
         "the whole 16 mm screen at full size: 0.30 mm openings between 0.10 mm walls, below FT-1's estimated "
         "resolution, so it shows where the walls merge or the openings close"),
    ],
    "baker-hughes-formation-testing-buffer-tube": [
        ("coil-length-14mm", "box", dict(x0=67.75, x1=82.25, y0=-12, y1=12, z0=-12, z1=12), 1.0,
         "a 14.5 mm length of the 22 mm body standing on its axis on D40: about two and a half turns of the "
         "enclosed 2 mm helical channel, open at both cut faces so it can be blown or flushed clean"),
    ],
    "siemens-energy-hyflexpower-sgt-400-am-hydrogen-burner": [
        ("pilot-face-slab-11mm", "box", dict(x0=-52, x1=52, y0=-23, y1=23, z0=17.5, z1=28.5), 1.0,
         "an 11 mm slab of the base plate under the pilot face at full size: the 4 mm central feed, the sixteen "
         "0.8 mm radial cooling channels and their outlet holes, with the roots of the swirler vanes"),
    ],
    "halliburton-hydraulic-manifold-test-valve": [
        ("passage-slab-11mm", "box", dict(x0=-0.5, x1=84.5, y0=-23, y1=23, z0=-5.5, z1=5.5), 1.0,
         "an 11 mm slab through the manifold's mid-plane at full size: three of the curved 2.5 mm passages cross "
         "it and are cut open where they leave it, which is also how the powder gets out"),
    ],
    "siemens-energy-sgt-600-hybridtech-lpbf-blade-tip-repair": [
        ("printed-tip-11mm", "box", dict(x0=-25, x1=19, y0=-19, y1=12, z0=27, z1=38.5), 1.0,
         "the top 11 mm of the blade at full size: the cut-down plane, the printed tip cap with its 0.8 mm "
         "cooling channel and the squealer rim"),
    ],
    "equinor-troll-a-in718-lifeboat-diesel-nozzle": [
        ("passage-slab-11mm", "box", dict(x0=-5.5, x1=5.5, y0=-12, y1=21, z0=-0.5, z1=85.5), 1.0,
         "an 11 mm slab through the holder's axis at full size, lying on its side: the side inlet, the 2.5 mm "
         "offset fuel passage and the 8 mm spring chamber, in Inconel 718 as the original"),
    ],
    "ksb-eam-goettingen-condensate-pump-impellers": [
        ("rim-slab-11mm", "box", dict(x0=70, x1=121, y0=-5.5, y1=5.5, z0=-0.5, z1=45.5), 1.0,
         "an 11 mm radial slab of the closed impeller's outer 50 mm at full size, lying on its side: hub disc, "
         "shroud and the vane passage between them, the down-facing shroud being the hard part"),
    ],
    # pieces for parts raised to grade C later on 2026-12-18
    "imi-critical-in718-choke-valve-cage": [
        ("wall-slab-11mm", "box", dict(x0=28.5, x1=54.5, y0=-5.5, y1=5.5, z0=43.5, z1=150.5), 1.0,
         "an 11 mm axial slab through the wall at full size, lying on its side: one column of eleven 1 mm outlet "
         "holes, the 2 mm channel behind it and its inner ports, a castellation lug with its U-slot and the top seal "
         "groove, in Inconel 718 as the original"),
    ],
    "ornl-sandia-auto-indexer-vane-motor-rotor": [
        ("cell-slab-11mm", "box", dict(x0=107.2, x1=118.2, y0=-33, y1=33, z0=4, z1=39), 1.0,
         "an 11 mm slab across the body through the middle row of cells at full size: three closed cells cut open at "
         "both faces, two 4.0 x 16.7 mm vane slots with 2 mm walls beside them, the 3 mm skin and half the 26.4 mm bore"),
    ],
    # piece for the subsea flange raised to grade B on 2026-12-18
    "baker-hughes-am-centrifugal-compressor-impeller": [
        ("rim-window-11mm", "box", dict(x0=176, x1=187, y0=-54, y1=54, z0=11, z1=58), 1.0,
         "an 11 mm radial slab just inside the rim at full size, lying flat: the outer half of the hub disc, the vanes "
         "crossing the 31 mm exit passage and the 5 mm shroud over it, in IN718 as the original"),
    ],
    "chevron-lincoln-electric-hydrogen-furnace-pressure-components": [
        ("cone-wall-slab-11mm", "box", dict(x0=178, x1=258, y0=-5.5, y1=5.5, z0=376.5, z1=423.5), 1.0,
         "an 11 mm slab at full size through the branch's 44 mm cone wall, lying on its side: the outer and inner tapers "
         "of the redesigned tee; FT-1 can match the thick section and a nickel alloy, not the WAAM bead structure"),
    ],
    "vallourec-waam-vam21-crossover-api5c5": [
        ("box-wall-slab-11mm", "box", dict(x0=1100, x1=1208, y0=-5.5, y1=5.5, z0=80, z1=140), 1.0,
         "an 11 mm axial-plane slab of the 9 5/8 in box wall at full size, lying on its side: the seal-groove stand-in and "
         "the first 57 mm of thread teeth (5 mm pitch, 1.7 mm deep); checks the thread form, not FT-1's limit"),
    ],
    "vallourec-weatherford-viv-ttr-hw-lifting-plug": [
        ("pin-wall-slab-11mm", "box", dict(x0=165, x1=205, y0=-5.5, y1=5.5, z0=270, z1=378), 1.0,
         "an 11 mm slab at full size through the top 108 mm of the pin, lying on its side: the 26 mm wall with its "
         "photo-scaled 7.9 mm-pitch thread teeth (2 mm deep, plausible); checks the thread form, not FT-1's limit"),
    ],
    "vallourec-dnv-gl-jip-waam-circulating-head": [
        ("cone-wall-slab-11mm", "box", dict(x0=770, x1=878, y0=-5.5, y1=5.5, z0=49, z1=96), 1.0,
         "an 11 mm axial slab at full size, lying on its side: the outer cone from the 83 mm neck up to the 190 mm body, "
         "the bore's step inside it and 51 mm of the 20 mm body wall (bore plausible)"),
    ],
    "vallourec-waam-hydro-valve-sealing-ring": [
        ("section-slice-0p65x", "box", dict(x0=390, x1=455, y0=-8.46, y1=8.46, z0=-1, z1=69), 0.65,
         "a radial slice of the 55 x 68 mm ring section at 0.65x, 11 mm thick, lying on its side: the off-center outer "
         "groove, the inner chamfer and the edge chamfers of the 900 mm ring"),
    ],
    "vallourec-waam-pipeline-anchor-flange": [
        ("collar-slab-0p35x", "box", dict(x0=405, x1=713, y0=-15.71, y1=15.71, z0=125, z1=237), 0.35,
         "an axial slab through the collar and hub at 0.35x, 11 mm thick, lying on its side: the 470 mm collar with its "
         "chamfers stepping down through the conical hub to the 9.3 mm pipe wall"),
    ],
    "vallourec-totalenergies-waam-waterbushing": [
        ("wall-disc-d40", "cyl", dict(cx=420, cy=0, r=17.9, z0=116.5, z1=131.6), 1.0,
         "a 35.8 mm disc cut radially from the body wall at full size, 15 mm tall: the curved bore surface and the inner "
         "15 mm of the 37 mm wall (bore estimated), for D40"),
    ],
    "ornl-siemens-waam-steam-turbine-blade": [
        ("midspan-slab-0p75x", "box", dict(x0=-300, x1=300, y0=-300, y1=300, z0=287.7, z1=302.3), 0.75,
         "an airfoil slab at mid-span at 0.75x, 11 mm thick, lying flat: the 138 mm chord section with its thin leading "
         "and trailing edges, in 17-4PH as the original"),
    ],
    "waam-subsea-flange-otc-32364": [
        ("groove-slab-11mm", "box", dict(x0=138, x1=246, y0=-5.5, y1=5.5, z0=0, z1=47), 1.0,
         "an 11 mm radial slab at full size, lying on its side: the bore edge, the raised face with its step, the BX-158 "
         "ring groove (29.2 mm wide, 14.2 mm deep) and 47 mm of the flange body, inside the bolt circle"),
    ],
}


def cut_piece(slug, name, kind, p, scale):
    shape = cq.importers.importStep(str(HERE / slug / f"{slug}.step"))
    if kind == "box":
        tool = cq.Workplane("XY").box(p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"], centered=False) \
            .translate((p["x0"], p["y0"], p["z0"]))
        shape = shape.intersect(tool)
    elif kind == "cyl":
        tool = cq.Workplane("XY").workplane(offset=p["z0"]).center(p.get("cx", 0.0), p.get("cy", 0.0)) \
            .circle(p["r"]).extrude(p["z1"] - p["z0"])
        shape = shape.intersect(tool)
    solid = shape.val()
    if solid.ShapeType() == "Compound" and len(solid.Solids()) > 1:
        # a part stored as several bodies (the UC Davis panel keeps its pins as separate solids) prints as one
        sols = solid.Solids()
        solid = sols[0].fuse(*sols[1:]).clean()
    if abs(scale - 1.0) > 1e-9:
        solid = solid.scale(scale)
    return cq.Workplane("XY").add(solid)


def main(slugs):
    import trimesh
    import yaml
    for slug in slugs:
        meta = yaml.safe_load((HERE / slug / "part.yaml").read_text())
        import re
        ff = " ".join(meta.get("ft1", {}).get("fine_features", []))
        mw = re.search(r"smallest wall ([0-9.]+) mm full size", ff)
        mh = re.search(r"smallest channel/hole ([0-9.]+) mm full size", ff)
        mw, mh = (float(mw.group(1)) if mw else None), (float(mh.group(1)) if mh else None)
        out = HERE / slug / "print"
        out.mkdir(exist_ok=True)
        for name, kind, p, scale, what in SECTIONS[slug]:
            piece = cut_piece(slug, name, kind, p, scale)
            step, stl, png = out / f"{name}.step", out / f"{name}.stl", out / f"{name}.png"
            cq.exporters.export(piece, str(step))
            bb = piece.val().BoundingBox()
            tol = max(0.01, max(bb.xlen, bb.ylen, bb.zlen) / 4000)
            cq.exporters.export(piece, str(stl), tolerance=tol, angularTolerance=0.15)
            m = trimesh.load(stl, force="mesh")
            if not m.is_watertight:  # fillets meeting at a point can leave zero-area triangles; drop them
                m.merge_vertices()
                m.update_faces(m.nondegenerate_faces(height=1e-9))
                m.remove_unreferenced_vertices()
                m.merge_vertices()
                if m.is_watertight:
                    m.export(stl)
            if not m.is_watertight:  # a fresh boolean result can mesh with T-junctions; the STEP read back meshes clean
                cq.exporters.export(cq.importers.importStep(str(step)), str(stl), tolerance=tol, angularTolerance=0.15)
                m = trimesh.load(stl, force="mesh")
            fit = ft1_fit(m.vertices, mw * scale if mw else None, mh * scale if mh else None)
            img, _ = _vtk_render(stl, (1.0, -1.2, 0.9), size=(520, 420))
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(5.2, 4.4), dpi=100)
            ax.imshow(img)
            ax.set_axis_off()
            ext = (m.bounds[1] - m.bounds[0]).round(1).tolist()
            ax.set_title(f"{slug}\n{name}: {ext[0]} x {ext[1]} x {ext[2]} mm; {fit['verdict'][:60]}", fontsize=7)
            fig.tight_layout()
            fig.savefig(png, facecolor="white")
            plt.close(fig)
            rec = {"slug": slug, "piece": name, "scale": scale, "tests": what, "extent_mm": ext,
                   "volume_mm3": round(float(piece.val().Volume()), 1), "watertight": bool(m.is_watertight),
                   "ft1_verdict": fit["verdict"], "ft1_best_bed": fit["best_bed"],
                   "fits_full_size_on": fit["fits_full_size_on"], "fine_features": fit["fine_features"],
                   "cut": {"kind": kind, **p}}
            (out / f"{name}.json").write_text(json.dumps(rec, indent=1))
            print(slug, name, ext, "watertight" if m.is_watertight else "NOT watertight", "|", fit["verdict"])


if __name__ == "__main__":
    main(sys.argv[1:] or list(SECTIONS))
