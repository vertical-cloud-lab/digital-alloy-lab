# Jython 2.7 script for NIST DTSA-II Polaris 2026-10-07 (EPQ 15.1.58). Run with scripts/run_dtsa2.sh.
#
# Step 1 of reproducing Ronnie's Dec 17, 2026 DTSA-II analysis (issue 159): take the k-ratios printed in his
# report (measured MgO, Al and Si standards at 15 keV, XPP, "Non-normal") and redo the matrix correction
# with the same EPQ version. If the mass fractions match his report, the correction step is reproduced and
# any problem lies upstream, in the k-ratios (the spectra and standards).
#
# Writes ../data/dtsa2/matrix_check.csv
import os
import sys

import gov.nist.microanalysis.EPQLibrary as epq

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
OUT = os.path.join(HERE, "..", "data", "dtsa2")
if not os.path.isdir(OUT):
    os.makedirs(OUT)

# k-ratios (value, 1-sigma) and the mass fractions DTSA-II reported, read off the PDF report
# "Al Atomized samples Dec 17 2026.pdf" (github.com/user-attachments/files/36518083), pages 2-16.
REPORT = [
    # spectrum, kMg, kAl, kSi, reported (Mg, Al, Si) mass fraction
    ("9fxeqt_cluster", (0.0041, 0.0001), (0.0767, 0.0002), (0.0011, 0.0000), (0.0018, 0.0790, 0.0024)),
    ("c3k0n5_cluster", (0.0056, 0.0001), (0.0616, 0.0001), (0.0011, 0.0000), (0.0024, 0.0647, 0.0024)),
    ("u23y78_cluster", (0.0019, 0.0001), (0.0570, 0.0001), (0.0005, 0.0000), (0.0008, 0.0581, 0.0012)),
    ("u23y78_broad", (0.0018, 0.0000), (0.0417, 0.0001), (0.0004, 0.0000), (0.0008, 0.0427, 0.0008)),
    ("c3k0n5_broad", (0.0034, 0.0001), (0.0432, 0.0001), (0.0008, 0.0000), (0.0015, 0.0451, 0.0017)),
    ("9fxeqt_broad", (0.0025, 0.0001), (0.0394, 0.0001), (0.0007, 0.0000), (0.0011, 0.0408, 0.0016)),
    ("4yghtr_cluster", (0.0022, 0.0001), (0.0583, 0.0001), (0.0006, 0.0000), (0.0009, 0.0595, 0.0013)),
    ("4yghtr_broad", (0.0013, 0.0000), (0.0374, 0.0001), (0.0004, 0.0000), (0.0006, 0.0382, 0.0008)),
]


def props(e0_kev, toa_deg):
    p = epq.SpectrumProperties()
    p.setNumericProperty(epq.SpectrumProperties.BeamEnergy, e0_kev)
    p.setNumericProperty(epq.SpectrumProperties.TakeOffAngle, toa_deg)
    return p


def standards():
    mgo = epq.Composition([epq.Element.Mg, epq.Element.O], [0.6030, 0.3970])
    al = epq.Composition([epq.Element.Al], [1.0])
    si = epq.Composition([epq.Element.Si], [1.0])
    return [(epq.Element.Mg, mgo), (epq.Element.Al, al), (epq.Element.Si, si)]


def quant(kr, e0, toa):
    p = props(e0, toa)
    cfk = epq.CompositionFromKRatios()
    krs = epq.KRatioSet()
    xs = {}
    for (el, comp), (k, dk) in zip(standards(), kr):
        x = epq.XRayTransitionSet(el, epq.XRayTransitionSet.K_FAMILY)
        xs[el] = x
        cfk.addStandard(x, comp, p)
        krs.addKRatio(x, k, dk)
    res = cfk.compute(krs, p)
    return [res.weightFraction(el, False) for el, _ in standards()], cfk


def main():
    alg = epq.AlgorithmUser.getDefaultCorrectionAlgorithm()
    mac = epq.AlgorithmUser.getDefaultMAC()
    print("EPQ default correction: %s; MAC: %s" % (alg.getName(), mac.getName()))
    rows = ["spectrum,toa_deg,beam_keV,Mg_wf,Al_wf,Si_wf,sum,report_Mg,report_Al,report_Si,report_sum"]
    for name, kmg, kal, ksi, rep in REPORT:
        for toa in (35.0, 38.7):
            wf, _ = quant([kmg, kal, ksi], 15.0, toa)
            rows.append("%s,%.1f,15.0,%.5f,%.5f,%.5f,%.5f,%.4f,%.4f,%.4f,%.4f" % (
                name, toa, wf[0], wf[1], wf[2], sum(wf), rep[0], rep[1], rep[2], sum(rep)))
            print(rows[-1])
    f = open(os.path.join(OUT, "matrix_check.csv"), "w")
    f.write("\n".join(rows) + "\n")
    f.close()


main()
