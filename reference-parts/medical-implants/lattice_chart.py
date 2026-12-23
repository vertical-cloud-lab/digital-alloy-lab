"""Chart the solved implant lattices against FT-1's estimated limits (for PRINT_FIRST.md).

    python lattice_chart.py        (any env with PyYAML and matplotlib)

Reads every `<slug>/part.yaml` that has a solved lattice, merges products that share the same solved cell (for example
the four OsseoTi products), and plots strut diameter against pore size (mean local thickness) with FT-1's estimated
wall and pore limits from `_lib/refpart.py`. Writes `lattice-limits.png` and `lattice-limits.csv`.
"""
import csv
import glob
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import yaml  # noqa: E402

HERE = Path(__file__).resolve().parent
WALL_NEAR, WALL_BELOW = 0.40, 0.20  # mm, as in _lib/refpart.py (estimates, not FT-1 measurements)
HOLE_NEAR, HOLE_BELOW = 0.80, 0.40

# Short label per lattice family, and whether its inputs are single stated numbers (maker or measured study) or a
# range midpoint, threshold, transfer from a sibling product, or estimate. Keyed by the first slug of each family.
FAMILY = {
    "medacta-mpact-3d-metal-acetabular-shell": ("Medacta Mpact 3D Metal (octet)", True, True),
    "limacorporate-delta-tt-acetabular-cup": ("Lima Trabecular Titanium (hexagonal)", True, True),
    "adler-ortho-fixa-ti-por-acetabular-cup": ("Adler Fixa Ti-Por (dodecahedron)", True, True),
    "spineart-juliet-ti": ("SpineArt JULIET Ti (dodecahedron)", True, True),
    "zimmer-biomet-g7-osseoti-acetabular-shell": ("Zimmer Biomet OsseoTi (Voronoi)", True, True),
    "stryker-tritanium-c-anterior-cervical-cage": ("Stryker Tritanium cages (Voronoi)", False, True),
    "stryker-trident-ii-tritanium-acetabular-shell": ("Stryker Trident II Tritanium (Voronoi)", True, True),
    "k2m-cascadia-an-3d-interbody": ("K2M Cascadia (cubic)", False, True),
    "globus-hedron-a-ia-alif-spacers": ("Globus HEDRON (Voronoi)", False, True),
    "si-bone-ifuse-3d": ("SI-BONE iFuse-3D (dodecahedron)", True, True),
    "stryker-triathlon-tritanium-cone-augments": ("Stryker Triathlon Tritanium (Voronoi)", True, False),
    "camber-spira-open-matrix-family": ("Camber SPIRA (diamond)", True, False),
    "link-trabeculink-tibial-and-femoral-cones": ("Link TrabecuLink (diamond)", False, False),
    "ak-medical-3d-act-acetabular-cup": ("AK Medical 3D ACT (Voronoi)", False, False),
    "smith-nephew-legion-conceloc-porous-tibia-baseplate-and-patella": ("Smith+Nephew CONCELOC (Voronoi)", False, False),
    "nexxt-spine-matrixx": ("Nexxt MATRIXX (octet)", False, False),
    "onkos-surgical-my3d-personalized-pelvic-reconstruction": ("Onkos My3D (typical values)", False, False),
    "limacorporate-delta-revision-tt-cup-cage": ("Lima Delta Revision TT (hexagonal)", False, False),
    "army-medical-university-3d-printed-porous-tantalum-acetabular-buttress-and-cones": ("Army Medical University tantalum buttress (octet)", False, False),
    "permedica-jump-system-traser-acetabular-cup": ("Permedica TRASER (Voronoi)", False, False),
}
# label positions in data units (x, y, ha) for the labeled points, placed by hand to avoid collisions; a thin leader
# line is drawn when the label sits away from its point
LABEL_AT = {
    "medacta-mpact-3d-metal-acetabular-shell": (0.397, 1.0, "left"),
    "limacorporate-delta-tt-acetabular-cup": (0.453, 0.841, "left"),
    "adler-ortho-fixa-ti-por-acetabular-cup": (0.33, 0.745, "right"),
    "spineart-juliet-ti": (0.236, 0.65, "right"),
    "zimmer-biomet-g7-osseoti-acetabular-shell": (0.262, 0.565, "right"),
    "stryker-tritanium-c-anterior-cervical-cage": (0.388, 0.447, "left"),
    "stryker-trident-ii-tritanium-acetabular-shell": (0.364, 0.355, "left"),
    "k2m-cascadia-an-3d-interbody": (0.205, 0.394, "left"),
    "globus-hedron-a-ia-alif-spacers": (0.193, 0.307, "left"),
    "si-bone-ifuse-3d": (0.168, 0.268, "left"),
}
OFF_CHART = ("onkos-surgical-my3d-personalized-pelvic-reconstruction",)  # typical values, not a product's own

INK, INK2, BLUE, SURF = "#191919", "#666666", "#257de0", "#ffffff"


def collect():
    groups = {}
    for f in sorted(glob.glob(str(HERE / "*" / "part.yaml"))):
        slug = Path(f).parent.name
        d = yaml.safe_load(open(f))
        lat = d.get("lattice") or {}
        m = lat.get("model") or {}
        if not m:
            continue
        c = m.get("computed", {})
        key = (lat.get("cell_type"), round(float(m["strut_dia_mm"]), 3), round(float(c["pore_mean_local_thickness_um"])))
        g = groups.setdefault(key, {"cell": key[0], "strut_mm": key[1], "pore_mm": key[2] / 1000.0,
                                    "porosity_pct": c.get("porosity_pct"), "slugs": []})
        g["slugs"].append(slug)
    return list(groups.values())


def main():
    groups = collect()
    for g in groups:
        fam = next((s for s in g["slugs"] if s in FAMILY), None)
        g["family"] = fam
        g["label"], g["stated"], g["on_plate"] = FAMILY.get(fam, (g["slugs"][0], False, False))
    n_products = sum(len(g["slugs"]) for g in groups)

    with open(HERE / "lattice-limits.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lattice", "cell", "strut_mm", "pore_mm", "porosity_pct", "inputs", "on_lattice_plate", "products"])
        for g in sorted(groups, key=lambda g: -g["pore_mm"]):
            w.writerow([g["label"], g["cell"], g["strut_mm"], g["pore_mm"], g["porosity_pct"],
                        "stated" if g["stated"] else "range midpoint, threshold or estimate",
                        "yes" if g["on_plate"] else "no", " ".join(g["slugs"])])

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig, ax = plt.subplots(figsize=(8.6, 5.8), dpi=150)
    fig.patch.set_facecolor(SURF)
    xmin, xmax, ymin, ymax = 0.0, 0.75, 0.25, 1.06
    # FT-1 zones: neutral grays, darker where FT-1 is further from resolving the feature; overlaps read darker
    for x0, x1, a in ((xmin, WALL_BELOW, 0.55), (WALL_BELOW, WALL_NEAR, 0.25)):
        ax.axvspan(x0, x1, color="#bdbdbd", alpha=a, lw=0, zorder=0)
    for y0, y1, a in ((ymin, HOLE_BELOW, 0.55), (HOLE_BELOW, HOLE_NEAR, 0.25)):
        ax.axhspan(y0, y1, color="#bdbdbd", alpha=a, lw=0, zorder=0)
    kw = dict(fontsize=7.5, color=INK2, zorder=1)
    ax.text(0.008, 1.05, "struts < 0.2 mm:\nbelow FT-1's\nresolution", va="top", **kw)
    ax.text(0.208, 1.05, "struts 0.2 to 0.4 mm:\nnear it", va="top", **kw)
    ax.text(0.745, 0.262, "pores < 0.4 mm: below FT-1's resolution", ha="right", **kw)
    ax.text(0.745, 0.79, "pores 0.4 to 0.8 mm: near it", ha="right", va="top", **kw)

    shown = [g for g in groups if g["family"] not in OFF_CHART]
    for g in shown:
        face = BLUE if g["stated"] else SURF
        ax.scatter(g["strut_mm"], g["pore_mm"], s=70, facecolor=face, edgecolor=BLUE if not g["stated"] else SURF,
                   linewidth=2.0 if not g["stated"] else 1.5, zorder=3)
        if g["on_plate"] and g["family"] in LABEL_AT:
            x, y, ha = LABEL_AT[g["family"]]
            far = abs(y - g["pore_mm"]) > 0.03
            ax.annotate(g["label"], (g["strut_mm"], g["pore_mm"]), xytext=(x, y), textcoords="data", ha=ha,
                        va="center", fontsize=7.8, color=INK, zorder=4,
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7, shrinkA=2, shrinkB=5) if far else None)
    # legend for the fill encoding (a secondary encoding, so it needs a key)
    ax.scatter([], [], s=70, facecolor=BLUE, edgecolor=SURF, linewidth=1.5,
               label="pore size and porosity stated as single numbers (maker or a measured study)")
    ax.scatter([], [], s=70, facecolor=SURF, edgecolor=BLUE, linewidth=2.0,
               label="from a range midpoint, a design threshold, a sibling product or an estimate")
    ax.legend(loc="center right", bbox_to_anchor=(1.0, (0.925 - ymin) / (ymax - ymin)), fontsize=7.5, frameon=True,
              facecolor=SURF, edgecolor="#d9d9d9", framealpha=1.0, labelcolor=INK)
    n_shown = sum(len(g["slugs"]) for g in shown)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_xlabel("strut diameter of the solved unit cell (mm)", color=INK)
    ax.set_ylabel("pore size, mean local thickness (mm)", color=INK)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=8)
    ax.set_title("Published implant lattices against FT-1's estimated limits\n"
                 f"{len(shown)} distinct unit cells, solved to the published pore size and porosity of {n_shown} products. "
                 "The ten labeled\ncells make up the lattice plate in PRINT_FIRST.md.", fontsize=9.5, color=INK, loc="left")
    fig.text(0.01, 0.012, "FT-1 limits are our estimates from the 76 um spot and common LPBF practice, not FT-1 measurements. "
             "Unlabeled points, and Onkos My3D\n(typical values for patient-specific cups, off the chart at 1.08 mm "
             "struts and 1.3 mm pores), are listed in lattice-limits.csv.", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(HERE / "lattice-limits.png", facecolor=SURF)
    print(len(groups), "lattices,", n_products, "products -> lattice-limits.png, lattice-limits.csv")


if __name__ == "__main__":
    main()
