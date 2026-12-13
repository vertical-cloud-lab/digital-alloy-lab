"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md out of their reconstructions.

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
    "optisys-ka-band-4x4-monopulse-array": [
        ("tube-mouths-3x3-11mm", "box", dict(x0=-24.6, x1=12.32, y0=-24.6, y1=12.32, z0=17.4, z1=28.5), 1.0,
         "nine of the sixteen horn tubes at full size, their top 11 mm: 0.8 mm walls with 0.6 mm slots between "
         "neighbors (near FT-1's limits; the 11 mm deep slots must be cleared of powder), built mouths-up like the original"),
    ],
    "polarcube-corrugated-feed-horn-118ghz": [
        ("aperture-end-14mm", "cyl", dict(r=12.0, z0=12.97, z1=27.1), 1.0,
         "the plain collar and the last 16 corrugations: 0.28 mm teeth, 0.56 mm slots, built aperture-up as the "
         "real horn was"),
    ],
    "trident-ii-d5-connector-backshell": [
        ("whole-part", "whole", {}, 1.0, "the whole flown backshell at full size: 1 mm hood walls, the cable spout and "
         "1.7 mm holes in the two mounting ears; built base-down, the hood's 6 mm roof span is the overhang to watch "
         "(print it as drawn to see how FT-1 bridges it, or add supports inside)"),
    ],
    "frce-ah1z-pylon-fitting": [
        ("whole-part", "whole", {}, 1.0, "the whole flight-certified fitting at full size"),
    ],
    "perseverance-moxie-heat-exchanger": [
        ("channel-field-56x46", "box", dict(x0=34, x1=90, y0=10, y1=56, z0=-1, z1=9), 1.0,
         "about 46 closed horizontal channels 0.56 mm wide and 1.5 mm tall under a 3.25 mm roof, opened at both cut "
         "ends so the powder can be cleared"),
    ],
    "nasa-1-2k-shear-coax-injector-pc020": [
        ("face-core-36mm", "cyl", dict(r=17.9, z0=-2.0, z1=13.2), 1.0,
         "the 12-element inner ring (14.5 mm radius) with its posts, annular gaps and plenum"),
    ],
    "sdl-velo3d-half-espa-titanium-propellant-tank": [
        ("wall-vane-coupon-100x45x11", "box", dict(x0=-50, x1=50, y0=-140, y1=-95, z0=60, z1=71), 1.0,
         "3.2 mm sidewall with one 2 mm vane root and two exterior ribs, the joint where the burst test yielded"),
    ],
    "f22-cockpit-kick-panel-bracket": [
        ("whole-part-0.6x", "whole", {}, 0.6, "the whole bracket at 0.6x"),
    ],
    "bradford-comet-titanium-brackets": [
        ("whole-part-0.55x", "whole", {}, 0.55, "the whole flown bracket at 0.55x"),
    ],
    "delavan-am-nozzle-tip-us20140367494": [
        ("exit-end-15mm", "cyl", dict(r=17.9, z0=23.0, z1=38.1), 1.0,
         "the exit end: air lip, swirl vanes, fuel conic and exit ports (0.6 mm holes)"),
    ],
    "siemens-sgt-400-am-turbine-blades": [
        ("airfoil-slice-11mm", "box", dict(x0=-30, x1=30, y0=-30, y1=30, z0=12.5, z1=23.5), 1.0,
         "an 11 mm span slice of the cooled airfoil: cavity walls and trailing-edge slots"),
    ],
    "nasa-lox-ch4-gas-generator-injector-pg056": [
        ("face-core-36mm", "cyl", dict(r=17.9, z0=-0.5, z1=15.0), 1.0,
         "the triplet elements and igniter recess of the face"),
    ],
    "nasa-nanolaunch-100lbf-injector": [
        ("face-core-36mm", "cyl", dict(r=17.9, z0=-0.5, z1=15.0), 1.0,
         "the elements, igniter port and film-cooling ring of the face"),
    ],
    "tf33-anti-ice-gasket": [
        ("half-ring", "box", dict(x0=-44, x1=44, y0=0, y1=44, z0=-1, z1=9), 1.0, "half of the ring at full size"),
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
