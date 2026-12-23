"""KSB SupremeServ printed impellers for a 1967 Halberg vertical condensate pump at the Göttingen combined heat and power
plant (EAM Natur Energie, 2020): two impellers no longer available, re-modeled from fragments of the old ones, with the
vane curvature, vane count and outlet width redesigned to match the nameplate duty, and printed by laser powder bed
fusion at KSB Pegnitz. Reconstruction for issue 578 (grade D): S1 gives the pump, the plant, the process, the redesign
and the 75% cost saving, but no dimensions or alloy. The model is a plausible closed condensate-pump impeller (one of
the two). Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from impeller import closed_pump_impeller  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "KSB SupremeServ and 3D printing for EAM Natur Energie GmbH", "KSB", "2025-07-24 (project 2020)",
           "https://www.ksb.com/en-at/magazine/news-on-applications/ksb-supremeserv-and-3d-printing-for-eam-energie-gmbh",
           "copyrighted, cited only",
           "1967 Halberg vertical centrifugal pump for turbine condensate at HKW Göttingen; the two impellers no longer available were "
           "re-modeled in CAD from fragments, with vane curvature, vane count and outlet width redesigned to the nameplate duty; laser "
           "powder bed printing at KSB Pegnitz (TÜV-certified for PED parts); procurement in a few days; three quarters of the cost saved"),
]
d = {
    "od": Dim(240.0, "est.: impeller of a vertical condensate pump for a CHP plant (S1 gives no size)", "+-60"),
    "eye": Dim(110.0, "est.: about 0.45 x OD for a low-NPSH condensate first stage", "+-20"),
    "hub": Dim(70.0, "est.", "+-12"),
    "bore": Dim(45.0, "est.", "+-10"),
    "hub_len": Dim(60.0, "est.", "+-15"),
    "b2": Dim(18.0, "est.: outlet width (S1: redesigned, value not given)", "+-6"),
    "b1": Dim(42.0, "est.: inlet width", "+-10"),
    "shroud_t": Dim(5.0, "est.", "+-1.5"),
    "n_vanes": Dim(7, "est. (S1: vane count redesigned, value not given)", "+-2", unit="count"),
    "vane_t": Dim(5.0, "est.", "+-1.5"),
    "wrap": Dim(100.0, "est.: vane wrap angle (S1: curvature redesigned)", "+-25", unit="deg"),
    "r_in": Dim(58.0, "est.: vane leading-edge radius", "+-10"),
    "ring_od": Dim(130.0, "est.: front wear-ring land", "+-15"),
}
v = {k: float(x.value) for k, x in d.items()}
body = closed_pump_impeller(v["od"], v["eye"], v["hub"], v["bore"], v["hub_len"], v["b2"], v["b1"], v["shroud_t"],
                            v["n_vanes"], v["vane_t"], v["wrap"], v["r_in"], v["ring_od"])

part = Part(
    slug="ksb-eam-goettingen-condensate-pump-impellers",
    name="KSB printed condensate pump impeller for EAM's Göttingen CHP plant (reverse-engineered from fragments, 2020)",
    catalog_id="ksb-eam-goettingen-condensate-pump-impellers",
    material="Steel (grade not stated)",
    process="LPBF (laser beam on metal powder, KSB Pegnitz)",
    grade="D",
    grade_reason="S1 describes the pump, the reverse engineering and the redesign, and shows a photo of a printed impeller, but gives no "
                 "dimension, vane count or alloy. The model is a plausible closed condensate-pump impeller.",
    sources=S,
    dims=d,
    plausible=["240 mm closed impeller with a 110 mm eye", "seven backward-swept 5 mm vanes with 100 degrees of wrap", "18 mm outlet width, "
               "5 mm shrouds, front wear-ring land, keyed 45 mm bore"],
    pins_down=["two impellers of a 1967 Halberg vertical condensate pump at HKW Göttingen, re-modeled from fragments, with vane curvature, "
               "vane count and outlet width redesigned to the nameplate duty (S1)", "laser powder bed printing at KSB Pegnitz; three quarters "
               "of the cost saved; procurement in a few days (S1)"],
    still_guessed=["every dimension", "the vane count and shape", "the alloy"],
    min_wall=v["shroud_t"],
    min_hole=v["bore"],
    section_axis="y",
    section_at=0.3,
    view=(1.0, -1.1, 1.0),
    role="Impeller of the turbine-condensate pump of a 1960s CHP plant: with no spares available, KSB re-modeled it from fragments of the "
         "old one and printed it, saving three quarters of the cost (S1).",
    method="""
1. S1 gives the pump, the reverse engineering from fragments and the redesigned vane curvature, vane count and outlet width; no dimensions.
2. The model uses this folder's closed-impeller generator (`_lib/impeller.py`): a 240 mm back shroud with hub, a conical front shroud with a wear-ring land, seven backward-swept vanes, a keyed bore and a balancing recess.
""",
    section_suggestion="a full-size 11 mm slab through the hub and one vane passage (104 x 47 mm) on T3; or a 0.15x scale model on D40",
    print_note="""
The impeller is about 240 mm across, so on FT-1 it is a 0.15x model on D40 or a full-size slab on T3 through the hub, both shrouds
and a vane passage. The closed passages are what make printing worthwhile: they need no core and no casting pattern, which is why a
one-off spare for a 1967 pump was affordable.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
