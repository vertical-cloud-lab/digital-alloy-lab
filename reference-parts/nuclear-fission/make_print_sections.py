"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md out of their reconstructions.

Nuclear-fission copy (issue 576) of vertical-cloud-lab/aerospace-am-reference-parts `make_print_sections.py` at
commit 561a5fa; only `_lib`'s location (one level up, shared by every field) and the SECTIONS table differ.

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
sys.path.insert(0, str(HERE))
import nf_common  # noqa: E402
nf_common.setup()
import cadquery as cq  # noqa: E402
from refpart import _vtk_render, ft1_fit  # noqa: E402

# name, kind ("whole" | "box" | "cyl"), params (model mm), scale, what it tests
SECTIONS = {
    "ornl-lpbf-316h-hfir-rabbit-irradiation-capsule": [
        ("whole-part", "whole", {}, 1.0,
         "the whole part at full size, laid on its side: the 11 mm thin-walled 316H housing (the top of the "
         "horizontal bore is an unsupported overhang) and the perforated end cap, which also lets the powder out"),
    ],
    "ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule": [
        ("whole-part", "whole", {}, 1.0,
         "the whole part at full size, laid on its side: thin-walled 316L housing and end caps; compare wall "
         "thickness and bore roundness with the drawing values in part.yaml"),
    ],
    "westinghouse-am-bottom-nozzle-ambn-farley": [
        ("filter-strip-8x3-cells", "box", dict(x0=-56.69, x1=44.09, y0=-18.9, y1=18.9, z0=59.0, z1=70.0), 1.0,
         "an 8 x 3-cell strip of the top filter at full size, its top 11 mm: the 12.6 mm cell walls, the 1 mm "
         "debris-mesh struts spanning the open cells 4 mm below the top face (horizontal bridges), and the "
         "instrument-tube boss with two guide-thimble bosses and their screw holes"),
    ],
    "siemens-am-fire-pump-impeller-krsko": [
        ("whole-part-0.36x", "whole", {}, 0.36,
         "the whole closed impeller at 0.36x (39 mm across, 11 mm tall): six log-spiral blades between the back "
         "and front shrouds, with closed passages that must be cleared of powder through the eye and the rim"),
    ],
    "ornl-lpbf-316h-inl-atr-molten-salt-corrosion-liner-capsule": [
        ("axial-slab-108mm", "box", dict(x0=4.5, x1=112.5, y0=-10.8, y1=10.8, z0=-5.5, z1=5.5), 1.0,
         "an 11 mm slab through the axis of the capsule at full size, 108 of its 117 mm: the cut opens the "
         "internal cavities, so it shows how the liner and housing walls build lying down"),
    ],
    "epri-westinghouse-lpbf-316l-ring-flange-end-connection-asme-data-package": [
        ("flange-face-coupon", "box", dict(x0=40.0, x1=108.0, y0=8.0, y1=55.0, z0=0.0, z1=11.0), 1.0,
         "the gasket face of the ring flange at full size, 11 mm deep: part of the octagonal ring-joint groove and "
         "one 25.4 mm bolt hole, the features a Section III data package measures after machining"),
    ],
    "nucobam-framatome-lpbf-316l-debris-filter-demonstrator": [
        ("whole-patch", "whole", {}, 1.0,
         "the modeled 11 x 11-cell patch of the debris filter at full size: 0.45 mm ribs (the drawing's callout), "
         "two lattice layers and a ringed through-hole; the open cells must be cleared of powder"),
    ],
    "ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes": [
        ("ring-15mm", "cyl", dict(r=6.0, z0=0.0, z1=15.0), 1.0,
         "a 15 mm length of the thinnest burst tube at full size: 9.525 mm OD with a 0.254 mm wall, below FT-1's "
         "0.4 mm near-limit line; the report's other walls (0.381, 0.508 mm) bracket the limit"),
    ],
    "westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article": [
        ("gt-strip-7.5x3.5-pitch", "box", dict(x0=-47.25, x1=47.25, y0=15.75, y1=59.85, z0=6.0, z1=17.0), 1.0,
         "a full-size strip of the plate's top 11 mm (94.5 x 44.1 mm), cut between hole rows: three guide-thimble "
         "features (5.4 mm bore in an 11.3 mm ringed recess) among the 4.6 mm flow holes on the half-pitch grid, "
         "the hole pattern of the Alloy 718 plate in ANL's NDT study"),
    ],
    "westinghouse-am-flow-plates-vver-440-nova-e": [
        ("bottom-plate-strip-100x45", "box", dict(x0=-135.09, x1=-35.09, y0=-22.5, y1=22.5, z0=21.5, z1=32.5), 1.0,
         "a full-size 100 x 45 mm strip of the bottom plate through the hub, its top 11 mm: the 6 mm face sheet with "
         "5.5 mm rod holes and 5.6 mm flow holes on the 12.2 mm triangular lattice (about 1.5 mm ligaments) and 5 mm "
         "of the 9.4 mm tubes below; flip it to print face down"),
        ("top-plate-corner-pin", "box", dict(x0=133.9, x1=161.9, y0=-12.0, y1=12.0, z0=18.5, z1=33.0), 1.0,
         "one full-size corner of the top plate: the 9 mm corner boss with the last 9.5 mm of its integral 5 mm pin "
         "(the one-piece pin is what removed the welds), the spoke end and the corners of rings 5 and 6 (1.5 x 5 mm "
         "ribs); flip it to print ribs down, pin up"),
    ],
    "epri-auburn-rolls-royce-lpbf-316l-straight-pipe-tee-asme-data-package": [
        ("crotch-slab-11mm", "box", dict(x0=40.0, x1=110.0, y0=-5.5, y1=5.5, z0=145.0, z1=190.0), 1.0,
         "a full-size 11 mm slab through the run and branch axes at the upper crotch: the 11 mm run wall turning into "
         "the 11 mm branch wall over the 15 mm outer blend, with the sharp inner corner where the branch bore breaks "
         "into the run; print it lying flat"),
    ],
    "lanl-ornl-lpbf-316l-microreactor-seven-hole-monolith-block": [
        ("seven-hole-slice-0.8x", "box", dict(x0=-34.0, x1=34.0, y0=-30.0, y1=30.0, z0=0.0, z1=13.75), 0.8,
         "a slice across the hex block at 0.8x (53 x 46 x 11 mm): the central heat-pipe hole and six heater holes "
         "with the thin webs between them, the feature that warped in LANL's larger printed sections"),
    ],
    "westinghouse-am-thimble-plugging-device-byron-1": [
        ("rodlet-tip-15mm", "box", dict(x0=-44.8, x1=-30.8, y0=68.6, y1=82.6, z0=-180.0, z1=-165.0), 1.0,
         "the last 15 mm of one printed 316L rodlet at full size: the reduced tip and conical point (print it "
         "point-up)"),
    ],
    "kaeri-ded-3in-safety-class-1-valve-prototype": [
        ("half-section-0.21x", "box", dict(x0=-151.0, x1=151.0, y0=0.0, y1=52.0, z0=-80.0, z1=140.0), 0.21,
         "the whole body at 0.21x (63 x 46 x 11 mm), as the 52 mm slab behind its axis plane: the cut face shows the "
         "S-shaped flow path (inlet bore down into the chamber under the deck, up through the seat port and cage, out "
         "through the outlet bore) inside the scaled outline; print it cut face down, which lets the powder out"),
    ],
    "epri-ornl-lpbf-316l-class-300-gate-valve-body-asme-data-package": [
        ("half-section-0.27x", "box", dict(x0=-102.0, x1=102.0, y0=0.0, y1=40.7, z0=-51.0, z1=119.0), 0.27,
         "the whole body at 0.27x (55 x 46 x 11 mm), as the 41 mm slab behind its axis plane: the cut face shows the "
         "2 in run bore, the bonnet bore and the gate pocket below the run, inside the stated 4 in run OD and the 1/2 in "
         "neck wall; print it cut face down, which lets the powder out"),
    ],
    "epri-lincoln-electric-gma-ded-316lsi-8-inch-valve-body": [
        ("wall-block-46mm", "box", dict(x0=-23.0, x1=23.0, y0=95.0, y1=175.0, z0=150.0, z1=161.0), 1.0,
         "a full-size 11 mm block across the main body's wall, 46 mm wide: the model's 68.5 mm wall (340 mm OD scaled "
         "from the photo, 8 in bore estimated), close to the 3.1 in (78.7 mm) thick wall Lincoln deposited for its "
         "ASME IX qualification; built in the valve's own build direction, it gives LPBF 316L to set against the GMA-DED "
         "wall's tensile data"),
    ],
}


def cut_piece(slug, name, kind, p, scale):
    shape = cq.importers.importStep(str(HERE / slug / f"{slug}.step"))
    if kind == "box":
        tool = cq.Workplane("XY").box(p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"], centered=False) \
            .translate((p["x0"], p["y0"], p["z0"]))
        shape = shape.intersect(tool)
    elif kind == "cyl":
        tool = cq.Workplane("XY").workplane(offset=p["z0"]).circle(p["r"]).extrude(p["z1"] - p["z0"])
        shape = shape.intersect(tool)
    solid = shape.val()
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
