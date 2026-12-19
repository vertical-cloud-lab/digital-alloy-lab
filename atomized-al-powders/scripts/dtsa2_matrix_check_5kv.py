# Jython 2.7 script for NIST DTSA-II Polaris 2026-10-07 (EPQ 15.1.58). Run with scripts/run_dtsa2.sh.
#
# Reproduces Ronnie's Dec 18, 2026 DTSA-II requant of the Dec 17 powder spectra (issue 159), the one made on
# copies of the .msa files whose header says 5 kV instead of 15 kV, quantified against MgO, Al and Si
# standards measured at 5 kV. The k-ratios printed in that report ("5kV edited Al Atomized samples Dec 17
# 2026.pdf", github.com/user-attachments/files/36576965, pages 2-9) are put back through the matrix
# correction (XPP, standards and unknown both at 5 keV, MgO entered as MgO). If the mass fractions match the
# report, the correction step is reproduced.
#
# Writes ../data/dtsa2/matrix_check_5kV.csv
import os
import sys

import gov.nist.microanalysis.EPQLibrary as epq

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
OUT = os.path.join(HERE, "..", "data", "dtsa2")
if not os.path.isdir(OUT):
    os.makedirs(OUT)

E0 = 5.0  # keV, unknowns and standards alike
# spectrum, (kMg, s), (kAl, s), (kSi, s), reported mass fractions (Mg, Al, Si), reported sum
REPORT = [
    ("9fxeqt_cluster", (0.0188, 0.0003), (0.4473, 0.0009), (0.0088, 0.0002), (0.0096, 0.4497, 0.0100), 0.4693),
    ("9fxeqt_broad", (0.0111, 0.0002), (0.2297, 0.0005), (0.0057, 0.0001), (0.0057, 0.2311, 0.0065), 0.2433),
    ("c3k0n5_cluster", (0.0240, 0.0003), (0.3588, 0.0008), (0.0090, 0.0002), (0.0123, 0.3617, 0.0102), 0.3843),
    ("c3k0n5_broad", (0.0149, 0.0002), (0.2519, 0.0006), (0.0062, 0.0001), (0.0077, 0.2538, 0.0070), 0.2685),
    ("u23y78_cluster", (0.0094, 0.0002), (0.3325, 0.0007), (0.0046, 0.0001), (0.0048, 0.3337, 0.0052), 0.3437),
    ("u23y78_broad", (0.0085, 0.0002), (0.2428, 0.0005), (0.0033, 0.0001), (0.0043, 0.2439, 0.0038), 0.2520),
    ("4yghtr_cluster", (0.0104, 0.0002), (0.3403, 0.0007), (0.0053, 0.0002), (0.0053, 0.3417, 0.0060), 0.3530),
    ("4yghtr_broad", (0.0062, 0.0002), (0.2186, 0.0005), (0.0033, 0.0001), (0.0032, 0.2194, 0.0037), 0.2263),
]


def props(e0_kev, toa_deg):
    p = epq.SpectrumProperties()
    p.setNumericProperty(epq.SpectrumProperties.BeamEnergy, e0_kev)
    p.setNumericProperty(epq.SpectrumProperties.TakeOffAngle, toa_deg)
    return p


def standards(mg_as_mgo=True):
    if mg_as_mgo:
        mg = epq.Composition([epq.Element.Mg, epq.Element.O], [0.6030, 0.3970])  # MgO, as in the report
    else:
        mg = epq.Composition([epq.Element.Mg], [1.0])  # the mistake to avoid: the MgO spectrum entered as pure Mg
    al = epq.Composition([epq.Element.Al], [1.0])
    si = epq.Composition([epq.Element.Si], [1.0])
    return [(epq.Element.Mg, mg), (epq.Element.Al, al), (epq.Element.Si, si)]


def quant(kr, e0, toa, mg_as_mgo=True):
    p = props(e0, toa)
    cfk = epq.CompositionFromKRatios()
    krs = epq.KRatioSet()
    stds = standards(mg_as_mgo)
    for (el, comp), (k, dk) in zip(stds, kr):
        x = epq.XRayTransitionSet(el, epq.XRayTransitionSet.K_FAMILY)
        cfk.addStandard(x, comp, p)
        krs.addKRatio(x, k, dk)
    res = cfk.compute(krs, p)
    return [res.weightFraction(el, False) for el, _ in stds]


def main():
    alg = epq.AlgorithmUser.getDefaultCorrectionAlgorithm()
    mac = epq.AlgorithmUser.getDefaultMAC()
    print("EPQ default correction: %s; MAC: %s" % (alg.getName(), mac.getName()))
    rows = ["spectrum,mg_standard,toa_deg,beam_keV,Mg_wf,Al_wf,Si_wf,sum,Mg_norm,Si_norm,"
            "report_Mg,report_Al,report_Si,report_sum"]
    for name, kmg, kal, ksi, rep, rep_sum in REPORT:
        for mg_as_mgo, toa in ((True, 35.0), (True, 38.7), (False, 35.0)):
            wf = quant([kmg, kal, ksi], E0, toa, mg_as_mgo)
            tot = sum(wf)
            rows.append("%s,%s,%.1f,%.1f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.4f,%.4f,%.4f,%.4f" % (
                name, "MgO" if mg_as_mgo else "pure Mg (wrong)", toa, E0, wf[0], wf[1], wf[2], tot,
                wf[0] / tot, wf[2] / tot, rep[0], rep[1], rep[2], rep_sum))
            print(rows[-1])
    f = open(os.path.join(OUT, "matrix_check_5kV.csv"), "w")
    f.write("\n".join(rows) + "\n")
    f.close()


main()
