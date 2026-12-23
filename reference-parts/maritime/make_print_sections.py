"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md out of their reconstructions.

Maritime copy (issue 574) of vertical-cloud-lab/aerospace-am-reference-parts@561a5fa make_print_sections.py; only
the SECTIONS table differs, plus an optional `min_island` (mm3) in a piece's params that drops loose fragments smaller
than that (an 11 mm slab through a hollow valve body can leave slivers too thin to print).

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
from refpart import _vtk_render, export_stl, ft1_fit, volume_mm3  # noqa: E402

# name, kind ("whole" | "box" | "cyl"), params (model mm), scale, what it tests
SECTIONS = {
    "man-es-dtu-am-marine-engine-fuel-injection-nozzle": [
        ("tip-curved-holes-22x14.5", "box", dict(x0=-16, x1=16, y0=-16, y1=16, z0=47.5, z1=62.5), 1.0,
         "the tip at full size (22 mm across, 14.5 mm tall) with the sac and five curved 0.9 mm spray holes: whether FT-1 "
         "keeps curved sub-millimeter channels open and lets their powder out, the feature the printed design changed"),
    ],
    "marotta-ddg102-mv286a-chilled-water-valve": [
        ("flow-axis-slab-108x47", "box", dict(x0=-54, x1=54, y0=-5.5, y1=5.5, z0=-25, z1=22), 1.0,
         "an 11 mm slab through the flow axis at full size: both bores, the seat tube and partition, and the bowl and "
         "block walls of the IN625 body that replaced a sand-cast brass one; built flat, the bores print as open channels"),
    ],
    "sib-seawolf-pl30-flushing-water-prv-body": [
        ("port-axes-slab-108x47", "box", dict(x0=-62, x1=46, y0=-5.5, y1=5.5, z0=36, z1=83, min_island=50.0), 1.0,
         "an 11 mm slab through the port axes at full size: the seat partition, the outlet port and the lower end of the "
         "inclined inlet gooseneck, the features that made the casting hard to source"),
    ],
    "hii-nns-gdeb-ssn802-cuni-deck-drain": [
        ("mouth-slab-108x47", "box", dict(x0=-54, x1=54, y0=-5.5, y1=5.5, z0=31.2, z1=78.2), 1.0,
         "an 11 mm slab through the mouth at full size: the tilted lip, the funnel wall and the strainer cup with its "
         "cross and post"),
    ],
    "lhd5-dbac-sprayer-plate": [
        ("horn-gallery-slice-108x47", "box", dict(x0=-30.5, x1=77.5, y0=0, y1=47, z0=0.5, z1=11.5), 1.0,
         "one horn and half the bar at full size, 11 mm thick around the 5 mm oil gallery, the 4 mm horn passage and "
         "the 2 mm jets: tests whether LPBF can make the passages the crew had to drill in stainless aboard"),
    ],
    "uscg-wmec911-fin-stabilizer-seal-housing": [
        ("flange-arc-2-holes", "box", dict(x0=144, x1=190.5, y0=-9, y1=98, z0=0, z1=11), 1.0,
         "an arc of the flange at full size, 11 mm from the hull-side face, with two countersunk screw holes: flatness "
         "of a thin wide ring segment and countersink geometry"),
    ],
    "man-truck-bus-replique-bronze-cooling-water-manifold": [
        ("flange-plate-slice", "box", dict(x0=-23.5, x1=23.5, y0=-47.8, y1=47.8, z0=0, z1=11), 1.0,
         "the mounting flange at full size (both bolt lobes, the 25 mm bore and the root of the boss): a grade B part "
         "with stated dimensions, so the print can be checked against numbers"),
    ],
    "woodside-okha-fpso-seawater-lift-pump-inducer": [
        ("vane-tip-slice", "box", dict(x0=60, x1=117.5, y0=-23.5, y1=23.5, z0=60, z1=71), 1.0,
         "an 11 mm slice through the hub wall and a vane out to its tip at full size: thin helical vane sections "
         "printed flat, with their overhanging faces"),
    ],
    "fdrmc-ddg51-vcht-eductor": [
        ("neck-chamber-slab", "box", dict(x0=108, x1=155, y0=-5.5, y1=5.5, z0=-54, z1=54), 1.0,
         "an 11 mm slab through the axis where the motive-inlet neck enters the suction chamber, at full size: the "
         "neck wall around the 40 mm motive bore and the cap of the 8 mm spherical chamber wall, from the stainless "
         "eductor that replaced a cast bronze one"),
    ],
    "valland-var-energi-pvt-compact-dbb-valve": [
        ("hub-bosses-slab", "box", dict(x0=-54, x1=54, y0=-5.5, y1=5.5, z0=-1, z1=46), 1.0,
         "an 11 mm slab through the hub and two bosses at full size: the drilled channels between the block and bleed "
         "ports of a super duplex body that replaced a multi-part assembly offshore"),
    ],
    "tkms-submarine-hydraulic-block": [
        ("gallery-slab", "box", dict(x0=-54, x1=54, y0=-40, y1=7, z0=-5.5, z1=5.5), 1.0,
         "an 11 mm slab through the horizontal gallery at full size: port bosses cut through their bores and the branch "
         "tubes to the gallery, the free-form hydraulic routing that LPBF makes possible"),
    ],
    "fmd-hunt-valve-subsafe-level-i-cuni-tailpiece": [
        ("flange-land-spigot-slab", "box", dict(x0=-88, x1=-24, y0=-5.5, y1=5.5, z0=0, z1=47), 1.0,
         "an 11 mm slab on the spigot's axis at full size, from the flange edge to the bore: the square flange's full "
         "thickness, the raised land and the spigot wall down to the 2-inch bore, the thick stepped sections a CuNi "
         "coupon program would test first"),
    ],
    "hii-nns-316l-am-pipefittings": [
        ("cone-wall-slab", "box", dict(x0=10.2, x1=57.2, y0=-5.5, y1=5.5, z0=25, z1=133), 1.0,
         "one wall of the NPS 4 x 3 reducer through its axis at full size: both straight bands and the S-shaped cone, "
         "the wall-thickness transition HII had to qualify for its 316L fittings"),
    ],
    "wilhelmsen-servogear-differential-pressure-tool": [
        ("axial-slab-29x51", "box", dict(x0=-5.5, x1=5.5, y0=-14.5, y1=14.5, z0=-25.5, z1=25.5), 1.0,
         "an 11 mm slab through the turned body's axis at full size, printed flat: the foot, neck, cone, banded cylinder "
         "and square flange of an AlSi LPBF tool, FT-1's own alloy family; the bore prints as an open channel"),
    ],
    "aidro-hd3-ames-316l-directional-valve": [
        ("spool-ports-slab-75x46", "box", dict(x0=-37.5, x1=37.5, y0=-6.25, y1=4.75, z0=-23, z1=23), 1.0,
         "an 11 mm slab along the spool axis through the A and B ports at full size: the 18 mm spool bore with its end "
         "bosses, the two port tubes rising from the ISO 4401-03 interface and the nameplate post, in 316L (FT-1's "
         "second powder and the real part's alloy)"),
    ],
    "wilhelmsen-kawasaki-diesel-engine-spring-base": [
        ("axial-slab-36x66", "box", dict(x0=-18, x1=18, y0=-5.5, y1=5.5, z0=-33, z1=33), 1.0,
         "an 11 mm slab through the axis at full size: the boss, the flange and the slotted tube of a Ti-6Al-4V part; "
         "printed in AlSi10Mg or 316L it tests the slots and the thin tube wall, not titanium"),
    ],
    "french-navy-frigate-shaft-bearing-oil-scraper": [
        ("profile-slab-108x47", "box", dict(x0=-56, x1=51.7, y0=-5.5, y1=5.5, z0=-62.5, z1=-15.3), 1.0,
         "an 11 mm slab of the side-view profile at full size, printed flat: the 2.5 mm end wall, the 3 mm central web "
         "and the pad's R 298.4 convex face of the aluminum scraper, in FT-1's own alloy family (AlSi10Mg); the end "
         "wall prints as a separate strip, because the flange that joins it to the rest lies above the cut"),
    ],
    "lpd22-elemx-sound-powered-phone-cap": [
        ("whole-part-0.93x", "whole", {}, 0.93,
         "the whole cap at 0.93x: a real part printed aboard USS San Diego (11-lobe scalloped rim, recessed face, "
         "central boss), small enough to print whole"),
    ],
    "riptide-darpa-deep-uuv-printed-titanium-tail-section": [
        ("endplate-hub-wall-slab-86x47", "box", dict(x0=0, x1=108, y0=-5.5, y1=5.5, z0=0, z1=47), 1.0,
         "an 11 mm slab at full size, from the hub bore to the outside wall, through the 12 mm end plate, the hub root and the wall of the titanium tail that "
         "passed 1,500 m pressure tests: the wall-to-end-plate corner is the pressure-critical region; printed in "
         "Ti-6Al-4V it is a titanium coupon, in AlSi10Mg or 316L a geometry check"),
    ],
    "toray-in718-pump-casing-integrated-guide-vanes": [
        ("volute-vane-slab-108x47", "box", dict(x0=-54, x1=54, y0=-5.5, y1=5.5, z0=1.5, z1=48.5), 1.0,
         "an 11 mm slab through the axis at full size: the volute wall, the ring of integral guide vanes and the "
         "internal passage whose roughness Toray finished from Ra 3.2 to 1.1 um; an IN718 coupon for the nickel work. "
         "Laid flat it prints as several separate pieces (the cut crosses the hollow volute and the vanes)"),
    ],
    "ran-armidale-hmas-broome-camlock-fitting": [
        ("coupler-half-profile-108x47", "box", dict(x0=0, x1=108, y0=-5.5, y1=5.5, z0=0.5, z1=47.5), 1.0,
         "an 11 mm slab of one side of the fitting at full size: the cam-groove coupler wall, a cam ear and the start "
         "of the hose shank of the 50 mm Type C camlock sprayed in 6061 aboard an Armidale-class boat; printed in "
         "AlSi10Mg it compares FT-1's aluminum with the cold-sprayed part"),
    ],
    "slm-wartsila-in718-lattice-engine-pump-impeller": [
        ("lattice-zone-slab-70x40", "box", dict(x0=30, x1=100, y0=-20, y1=20, z0=1.5, z1=12.5), 1.0,
         "an 11 mm slab of the back disc at full size: the lattice cavity spanned by 3 mm axial struts on three rings, "
         "between skins trimmed to 1.5 mm to fit T3's 11 mm, and opened at the two cut sides so the powder can get out; "
         "tests IN718 struts and thin skins over a cavity, as in the Wärtsilä impeller"),
    ],
    "lpd22-elemx-low-pressure-air-test-fitting": [
        ("whole-part-0.75x", "whole", {}, 0.75,
         "the whole fitting at 0.75x, laid on its side: nose, groove, collar and hex of a part printed aboard USS San Diego"),
    ],
    "jome-caracol-316l-waam-propeller-dubai": [
        ("blade-edge-0.8R-slab-100x47", "box", dict(x0=-44.6, x1=2.6, y0=-69.2, y1=31.3, z0=268.5, z1=279.5), 1.0,
         "an 11 mm radial slab of a blade at full size: 100 mm of chord from the edge toward mid-chord, from the sharp "
         "edge to about 30 mm thick, of the 316L wire-arc propeller JOME printed from a 3D scan; tests the thin edge "
         "(the model's flat-face, circular-arc section is symmetric, so the leading and trailing edges are alike, and the slab is level, so it cuts the blade at about 0.8 R)"),
    ],
    "damen-ramlab-waampeller-stan-tug-1606": [
        ("blade-edge-0.8R-slab-88x46", "box", dict(x0=-111.2, x1=-64.7, y0=-239.4, y1=-150.9, z0=534.5, z1=545.5), 1.0,
         "an 11 mm radial slab of a blade at full size: 88 mm of chord from the edge toward mid-chord, of the first "
         "class-approved printed propeller (wire-arc NAB); tests the thin edge in a part machined and ground after "
         "printing (the model's flat-face, circular-arc section is symmetric, so the leading and trailing edges are alike, and the slab is level, so it cuts the blade at about 0.8 R)"),
    ],
    "naval-group-andromede-m643-waam-propeller": [
        ("blade-edge-0.8R-slab-76x45", "box", dict(x0=-135.2, x1=-89.5, y0=-94.8, y1=-18.3, z0=994.5, z1=1005.5), 1.0,
         "an 11 mm radial slab of a blade at full size: 76 mm of chord from the edge toward mid-chord, of the 2.5 m "
         "wire-arc NAB propeller in service on the minehunter Andromede since 2021; the blade thickens quickly from "
         "the edge, so a longer strip would not fit T3's 47 mm (the model's flat-face, circular-arc section is symmetric, so the leading and trailing edges are alike, and the slab is level, so it cuts the blade at about 0.8 R)"),
    ],
    "wilhelmsen-servogear-electric-motor-flange": [
        ("top-skin-post-slab-94x47", "box", dict(x0=40, x1=136, y0=66, y1=113, z0=122, z1=133), 1.0,
         "an 11 mm slab of the top corner at the back at full size: the 3 mm side skin with two of its 6 mm wavy slots, "
         "held by the back plate and the 24 mm corner post with its bolt hole; an LPBF AlSi part in reality, so FT-1's "
         "own alloy family tests the thin skin and slots as built (print it skin down)"),
    ],
    "huntvalve-lincoln-cuni-submarine-valve-assembly": [
        ("seat-partition-slab-108x47", "box", dict(x0=-54, x1=54, y0=-5.5, y1=5.5, z0=40, z1=87, min_island=50.0), 1.0,
         "an 11 mm slab through the port axes at full size, trimmed to the middle of the body: the 10 mm seat partition "
         "with its 50 mm seat, the lower chamber, the bonnet bore and the two inclined flow passages of the wire-arc CuNi "
         "valve body; it prints as two pieces, split by the seat and chambers"),
    ],
    "mx3d-km-yachtbuilders-waam-aluminum-keel": [
        ("bottom-skin-rib-slab-108x47", "box", dict(x0=1585.7, x1=1693.7, y0=-5.5, y1=5.5, z0=-525, z1=-478), 1.0,
         "an 11 mm slab at full size from the bottom of the bulb at its deepest station: the 8 mm skin and the 8 mm "
         "internal rib that stands on it, as an inverted T; the real keel is wire-arc Al 5356, so AlSi10Mg on FT-1 "
         "tests the wall-to-rib joint in the same alloy family"),
    ],
    "pelagus-wallenius-wilhelmsen-tysla-return-oil-standpipe": [
        ("leg-fin-base-slab-108x47", "box", dict(x0=7, x1=115, y0=-5.5, y1=5.5, z0=0, z1=47), 1.0,
         "an 11 mm slab through the legs' plane at full size: the 10 mm base plate, the 4 mm gusset fins and the 7 mm "
         "wall of the inclined leg tube where it meets the base, of a 316L spare printed for a Wallenius Wilhelmsen "
         "ship's engine; it prints as two pieces, because the leg's bore runs into the base"),
    ],
    "saipem-vallourec-waam-11in-api6a-subsea-flange": [
        ("bx158-groove-slab-108x46", "box", dict(x0=138, x1=246, y0=-5.5, y1=5.5, z0=-1, z1=46), 1.0,
         "an 11 mm radial slab at full size from the 11 in bore out past the ring groove, 46 mm deep from the face: the "
         "API 6A BX-158 groove (29.2 mm wide, 14.2 mm deep, 23 deg walls, from the standard's table) and the thick WAAM "
         "flange wall the qualification tested; the groove's walls and corners show whether FT-1 holds a sealing "
         "profile that would otherwise be machined"),
    ],
    "spanish-navy-f86-canarias-babbitt-journal-bearing-ded": [
        ("shell-rib-slab-66x46", "box", dict(x0=-115.5, x1=-69.5, y0=-5.5, y1=5.5, z0=-207.5, z1=-139.5), 1.0,
         "an 11 mm slab at full size across the bottom of the shell through one rib (from the drawn diameters): the 2 mm "
         "bore lining, the 24 mm shell and the 40 mm rib, 66 mm radially and 46 mm along the axis; one alloy on FT-1, so "
         "it tests the thick DED wall and rib rather than the lining's bond"),
    ],
    "rimpac2026-asterix-al-bronze-junction-box-cover": [
        ("radial-slab-ear-64x24", "box", dict(x0=-2, x1=62, y0=-5.5, y1=5.5, z0=-1, z1=25), 1.0,
         "an 11 mm radial slab at full size from just past the axis out through an ear: the domed top and the bowl "
         "under it, the gasket seat and the M8 bolt hole of the aluminum bronze lid installed on MV Asterix at "
         "RIMPAC 2026 (grade C), printed on its cut face"),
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
    if p.get("min_island"):
        keep = [s for s in shape.solids().vals() if s.Volume() >= p["min_island"]]
        solid = keep[0] if len(keep) == 1 else cq.Compound.makeCompound(keep)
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
            export_stl(piece, stl, tol, 0.15)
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
                   "volume_mm3": round(volume_mm3(piece), 1), "watertight": bool(m.is_watertight),
                   "ft1_verdict": fit["verdict"], "ft1_best_bed": fit["best_bed"],
                   "fits_full_size_on": fit["fits_full_size_on"], "fine_features": fit["fine_features"],
                   "cut": {"kind": kind, **p}}
            (out / f"{name}.json").write_text(json.dumps(rec, indent=1))
            print(slug, name, ext, "watertight" if m.is_watertight else "NOT watertight", "|", fit["verdict"])


if __name__ == "__main__":
    main(sys.argv[1:] or list(SECTIONS))
