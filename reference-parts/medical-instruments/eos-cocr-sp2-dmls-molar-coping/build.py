"""DMLS CoCr molar crown coping (EOS CobaltChrome SP2 on an EOSINT M270), from the in-vitro fit study of
Ullattuthodi et al. 2017. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices).
The die and coping dimensions are stated in the paper's Methods, so the coping is drawn on its own master die.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Marginal and internal fit of cobalt-chromium copings fabricated using the conventional and the direct "
           "metal laser sintering techniques: a comparative in vitro study (J Indian Prosthodont Soc 17(4):373-380)",
           "Ullattuthodi S, Cherian KP, Anandkumar R, Nambiar MS", "2017", "https://doi.org/10.4103/jips.jips_88_17",
           "CC BY-NC-SA 3.0 (cited only; no figure reproduced)",
           "Methods: master die 5 mm tall, 8 mm across at the occlusal end and 10 mm at the cervical end, 360 deg "
           "chamfer, 16 deg total convergence; coping 0.5 mm thick, 50 um cement space, margin set 0.5 mm short of "
           "the cervical margin; EOSINT M270, 20 um layers, EOS CobaltChrome SP2. Fig. 8 shows the DMLS copings"),
    Source("S2", "EOS CobaltChrome SP2 material data sheet (dental crown and bridge alloy)", "EOS GmbH", "2011",
           "https://www.eos.info/en-us/metal-solutions/metal-materials", "copyrighted, cited only",
           "alloy family (Co-Cr-Mo-W, ISO 22674 type 5, CE marked as a dental alloy)"),
]
d = {
    "die_cervical_dia": Dim(10.0, "S1 Methods (stated): 10 mm at the cervical level", "+-0.1 mm",
                            note="taken as the outer edge of the 360 deg chamfer"),
    "die_occlusal_dia": Dim(8.0, "S1 Methods (stated): 8 mm at the occlusal level", "+-0.1 mm"),
    "die_height": Dim(5.0, "S1 Methods (stated): 5 mm occluso-gingival height", "+-0.1 mm"),
    "convergence_total_deg": Dim(16.0, "S1 Methods (stated): 16 deg total occlusal convergence", "+-2 deg", unit="deg"),
    "chamfer_w": Dim(0.3, "est.: what the stated 16 deg convergence leaves of the 10 mm cervical diameter "
                          "(axial wall base 8 + 2 x 5 x tan 8 deg = 9.4 mm, so a 0.3 mm chamfer)", "+-0.2 mm"),
    "occlusal_edge_r": Dim(0.5, "est.: a turned die's rounded occlusal line angle (not stated)", "+-0.3 mm"),
    "wall": Dim(0.5, "S1 Methods (stated): coping thickness 0.5 mm, axial and occlusal", "+-0.02 mm"),
    "cement_gap": Dim(0.05, "S1 Methods (stated): 50 um cement space set in the design software", "+-0.01 mm"),
    "margin_short": Dim(0.5, "S1 Methods (stated): coping margin 0.5 mm short of the cervical margin", "+-0.1 mm"),
}
v = lambda k: float(d[k].value)
cw = v("chamfer_w")
axial_h = v("die_height") - cw
base_dia = v("die_cervical_dia") - 2 * cw
prof = dental.die_profile(base_dia, v("die_occlusal_dia"), axial_h, margin="chamfer", margin_w=cw,
                          top_round=v("occlusal_edge_r"))
coping, die = dental.revolved_coping(prof, v("wall"), v("cement_gap"), margin_short=v("margin_short"))

part = Part(
    slug="eos-cocr-sp2-dmls-molar-coping",
    name="DMLS CoCr molar crown coping (EOS CobaltChrome SP2, EOSINT M270; in-vitro fit study on a turned master die)",
    catalog_id="eos-cocr-sp2-dmls-molar-coping", material="CoCr", process="DMLS (LPBF)",
    grade="B",
    grade_reason="every dimension that sets the shape is stated in S1's Methods: the die's 10 and 8 mm diameters and "
                 "5 mm height, the 0.5 mm coping, the 50 um cement space and the margin 0.5 mm short. Estimated: "
                 "the chamfer width (0.3 mm, derived from the stated 16 deg convergence) and the 0.5 mm occlusal "
                 "edge radius. This is the study's coping on a round turned die, not an anatomic tooth.",
    sources=S, dims=d,
    plausible=["the rounded occlusal line angle of the die (0.5 mm)"],
    pins_down=["a 0.5 mm CoCr thimble with a 50 um cement gap over a 10/8 mm x 5 mm frustum, its margin 0.5 mm "
               "above the chamfer: about 10.6 mm across and 5 mm tall (S1)",
               "the build: EOSINT M270, 20 um layers (S1)"],
    still_guessed=["the build orientation and supports (not stated)",
                   "the outer surface finish after the carbide-bur polishing (S1 says only that it was polished)"],
    min_wall=v("wall"), min_hole=None, section_axis="y", view=(1, -1.1, 0.9),
    role="The load-bearing metal substructure of a porcelain-fused-to-metal crown: it is cemented on the prepared "
         "tooth, seals the margin and carries the fired porcelain. LPBF has largely replaced lost-wax casting for "
         "CoCr copings in dental labs; this is the coping S1 printed to compare its fit with cast ones.",
    method="""
1. S1 states the master die: a 5 mm tall frustum 10 mm across at the cervical line and 8 mm at the occlusal end,
   with a 360 deg chamfer and 16 deg total convergence. The two diameters, the height and the convergence only
   agree if the chamfer takes up the difference: the axial wall starts at 9.4 mm (8 + 2 x 5 x tan 8 deg), leaving
   a 0.3 mm chamfer out to 10 mm.
2. The coping is the die grown by the 50 um cement space (inside) and by a further 0.5 mm (outside), revolved
   about the die axis, and trimmed 0.5 mm above the cervical margin as S1 states.
3. Shapely buffers the half-profile (round joins) so the coping's inner and outer corners follow the die.
""",
    section_suggestion="the whole coping at full size: about 10.6 mm across and 5 mm tall, on the D25 sleeve or D40 plate",
    print_note="""
The coping is about 10.6 mm across and 5 mm tall, so it fits FT-1 whole at full size on any bed, the D25 sleeve
included. Print it occlusal end up (open margin on the plate, with a few supports inside the dome) or tilted 45 deg
as dental labs do so the dome and margin both get supports. Its 0.5 mm wall is above FT-1's 0.40 mm 'near the
limit' line, so this is a fair test of a real dental wall. CoCr is the real alloy; 316L or 17-4PH are FT-1's
stand-ins until a CoCr powder is run.
""",
)
if __name__ == "__main__":
    finish(part, coping, HERE, tol=0.01, angtol=0.1)
