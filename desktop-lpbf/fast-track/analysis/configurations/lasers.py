"""The laser candidates compared in analysis/out/configurations (PR 294, 2026-12-11).

One row per candidate, from parts.csv L1/L1b on this branch and from the three sourcing runs of 2026-12-11:
  PR 375 (branch claude/ft1-laser-sourcing-20261211): used 400-500 W units, rows L1c-L1j
  PR 374 (branch claude/ft1-prc-sourcing-20261211):   PRC-made units, rows L1p1-L1p8
  the 120 V run (branch claude/ft1-120v-lasers-20261211): rows L1v1-L1v9

Beam at the bed: spot (1/e2 diameter) = 4 M2 lambda f / (pi D) with f = 254.4 mm (LINOS F-Theta-Ronar) and D the
collimated 1/e2 beam diameter at the scan head. IPG's single-mode YLRs up to 400 W have an affixed 5 mm collimator.
Units that end in a QBH, QCS or HLC-8 connector need a collimator; "beam_basis" says what D assumes:
  'affixed'   the maker's 5 mm collimator
  'fit 5 mm'  a collimator chosen to give the design's 5 mm beam (focal length to be picked for the fiber)
  'f50 QBH'   a standard f = 50 mm QBH collimator (parts.csv L2p1), D from PR 374's estimate for the fiber's core
M2 marked 'assumed' is not on any data sheet read: the process numbers for those rows are estimates.
Prices are the asking prices as read on 2026-12-11, rounded to the nearest $500; None = sold by quote.

Run: python lasers.py  -> writes analysis/out/configurations/lasers.csv
"""
from __future__ import annotations

import csv
import math
import pathlib

F_LENS_MM = 254.4
FIELDS = ["laser_id", "name", "group", "condition", "origin", "power_W", "wavelength_nm", "M2", "M2_basis", "core_um",
          "delivery_end", "beam_mm", "beam_basis", "spot_um", "rayleigh_mm", "cooling", "chiller", "mains",
          "input_W", "amps_120V", "amps_208V", "circuit", "price_usd", "price_note", "time_to_working_unit",
          "head_load", "control_change", "source"]

# (id, name, group, condition, origin, P, lam, M2, M2_basis, core, delivery, D, D_basis, cooling, chiller, mains, input_W,
#  on120 (can it run on 120 V), price, price_note, time, head_load, control_change, source)
ROWS = [
    ("L1", "IPG YLR-400-SM-EOS (OCO M6860)", "planned", "used, 2015", "not recorded", 400, 1070, 1.1, "maker spec", None,
     "fiber + affixed 5 mm collimator (in the photos)", 5.0, "affixed", "probably water", "probably", "200-240 V 1-phase, 10 A (label)",
     1600, False, 2000, "eBay listing ended Dec 6; the dealer's own store still shows 1 in stock", "about 1-2 weeks (LTL freight, bench test in the 30-day guarantee)",
     "light: affixed collimator", "none (designed for it)", "PR 375 rank 1"),
    ("L1b", "IPG YLR-200-SM-EOS (Houston)", "backup", "refurbished", "not recorded", 200, 1070, 1.1, "maker spec", None,
     "fiber + affixed 5 mm collimator", 5.0, "affixed", "probably water", "probably", "110-230 V 1-phase, 800 W typical (older IPG sheet)",
     800, True, 2500, "listed, 30-day returns", "about 1-2 weeks",
     "light: affixed collimator", "none", "parts.csv L1b; 120 V run rank 2"),
    ("L1c", "IPG YLR-500-AC-Y11 (Laser Resale 7622)", "used 400-500 W", "used, 2018", "not stated", 500, 1070, 1.1, "maker spec", None,
     "HLC-8 connector: needs a collimator", 5.0, "fit 5 mm", "air", "no", "100-240 V per GoPhotonics; IPG's own sheet says 200-240 V from 400 W up",
     1600, None, 14000, "asking; no warranty ticked", "about 2-3 weeks (freight, plus finding an HLC-8 collimator)",
     "medium: HLC-8 collimator", "interface wiring; cap at 400 W in ftctl", "PR 375 rank 2"),
    ("L1d", "IPG YLR-400-SM-EOS (eBay, Houston)", "used 400-500 W", "used, 2016", "Germany (label)", 400, 1070, 1.1, "maker spec", None,
     "no fiber in the photos", 5.0, "affixed", "water", "yes", "200-240 V 1-phase, 10 A (label)",
     1600, False, 4000, "or best offer; 14-day returns", "about 1-2 weeks if the fiber is intact; unknown if IPG must refit it",
     "light: affixed collimator", "none", "PR 375 rank 3"),
    ("L1j", "SPI redPOWER R4 400 W (Laser Resale 6252)", "used 400-500 W", "used, 2009, 34 h emission", "not stated (unit in Germany)", 400, 1070, 1.1, "maker spec", None,
     "10 m fiber + 5 mm collimator", 5.0, "affixed", "water", "yes", "240 VAC, phase and current not stated",
     1600, False, 32500, "asking; import duty on top", "about 3-6 weeks (import from Germany)",
     "light: 5 mm collimator", "an SPI backend for ftctl; SPI wiring", "PR 375 rank 4"),
    ("L1e", "IPG YLR-500-AC (eBay, Seoul)", "used 400-500 W", "used, as is, power-on tested only", "United States (listing)", 500, 1070, 1.1, "maker spec", None,
     "not checked", 5.0, "fit 5 mm", "air", "no", "100-240 V per GoPhotonics; IPG's own sheet says 200-240 V from 400 W up",
     1600, None, 7000, "$5,000 + about $2,000 shipping; duties on top; no returns", "about 2-4 weeks (import)",
     "medium: HLC-8 collimator", "interface wiring; cap at 400 W", "PR 375 rank 5"),
    ("L1g", "IPG YLR-500-WC (eBay, Vallejo)", "used 400-500 W", "used, no label shown", "not shown", 500, 1070, 1.1, "maker spec for the model; unit not confirmed", None,
     "fiber leaves the back panel; end not shown", 5.0, "fit 5 mm", "water", "yes", "not read (IPG sheet: 200-240 V)",
     2000, False, 1500, "or best offer; no returns", "about 1-2 weeks; collimator unknown",
     "medium: collimator unknown", "interface wiring", "PR 375 rank 6"),
    ("L1f", "SPI SP-400C-W redPOWER HS (Laser Resale 5974)", "used 400-500 W", "used, 2010, under 10 h", "not stated", 400, 1070, 1.1, "maker spec", None,
     "not stated", 5.0, "fit 5 mm", "water", "yes", "not read",
     1600, False, 20000, "asking; no warranty ticked", "about 2-3 weeks",
     "medium: collimator unknown", "an SPI backend for ftctl; SPI wiring", "PR 375 rank 7"),
    ("L1h", "IPG YLR-400-WC (eBay, Tennessee; three units)", "used 400-500 W", "used, 2017-2020", "Germany (2020 unit's label)", 400, 1070, 1.1, "maker spec for the model", None,
     "armored fiber, capped cylindrical head", 5.0, "fit 5 mm", "water", "yes", "200-240 V 1-phase, 1,600 VA (label)",
     1600, False, 4500, "or best offer, each; no returns", "about 1-2 weeks; collimator unknown",
     "medium: collimator unknown", "interface wiring", "PR 375 rank 8"),
    ("L1i", "IPG YLR-400-WC-Y14 + IPG collimator, new (Maverick)", "used 400-500 W", "new, built 2021; availability unclear", "not stated", 400, 1070, 1.1, "maker spec", None,
     "fiber + IPG P30-001214 collimator", 5.0, "fit 5 mm", "water", "yes", "200-240 V 1-phase, 1,600 VA",
     1600, False, 21000, "Machinio lists it; the dealer's page returns 404", "unknown until the dealer confirms",
     "medium: IPG collimator", "interface wiring", "PR 375, not ranked"),
    ("L1p1", "Maxphotonics Elite MFSC 500", "PRC-made", "new", "PRC", 500, 1080, 1.1, "maker spec", 10,
     "QBH or QCS: needs a collimator", 6.2, "f50 QBH", "water", "yes", "220 V 1-phase, 1.5 kW typical (208 V not confirmed)",
     1500, False, None, "by quote", "not published",
     "heavy: QBH collimator + armored cable", "a new ftctl driver; 24 V gate; 1080 nm coating check", "PR 374 rank 1"),
    ("L1p8", "Raycus RFL-C500AM", "PRC-made", "new", "PRC", 500, 1080, 1.1, "distributor data sheet", 14,
     "QBH or QCS, 5 m: needs a collimator", 5.5, "f50 QBH", "water", "yes", "230 V +-10 % 1-phase (208 V is at the bottom edge)",
     1700, False, None, "by quote", "not published",
     "heavy: QBH collimator + armored cable", "a new ftctl driver (Ethernet, RS-232, analog); 1080 nm coating check", "PR 374 rank 2"),
    ("L1p7", "Huaray YFCW500", "PRC-made", "new", "PRC", 500, 1080, 1.1, "maker's page", 14,
     "connector not stated", 5.5, "f50 QBH", "water", "yes", "not stated",
     1700, False, None, "by quote", "not published",
     "heavy: QBH collimator + armored cable", "a new ftctl driver; interface not stated", "PR 374 rank 3"),
    ("L1p2", "BWT Ventus BFL-ACW500-1", "PRC-made", "new", "PRC", 500, 1080, 1.2, "assumed (maker: 'close to the diffraction limit', 14 um core)", 14,
     "QBH or QCS, 8 m: needs a collimator", 5.5, "f50 QBH", "air", "no", "220 +-20 V 1-phase, 1.8 kW",
     1800, False, None, "by quote", "not published",
     "heavy: QBH collimator + armored cable", "a new ftctl driver; 24 V gate needs a level shifter; QBH purge gas", "PR 374 rank 4"),
    ("L1p3", "Raycus RFL-C500 (Laser Resale 7529)", "PRC-made", "used, 2018", "PRC", 500, 1080, 1.3, "resellers' figure for the model", 25,
     "QBH, 10 m: needs a collimator", 4.4, "f50 QBH", "water", "yes", "220-240 V (listing); 208 V not confirmed",
     2000, False, 5000, "asking; no warranty", "about 1-2 weeks (in Pittsburgh)",
     "heavy: QBH collimator + armored cable", "a new ftctl driver (RS-232, analog)", "PR 374 rank 5"),
    ("L1p4", "GW Laser YLLS-500-F", "PRC-made", "new", "PRC", 500, 1080, 1.3, "maker spec", 20,
     "RQB or QBH, 10 m: needs a collimator", 5.1, "f50 QBH", "air", "no", "220 V 50/60 Hz (range not stated)",
     1800, False, None, "by quote", "not published",
     "heavy: QBH collimator + armored cable", "a new ftctl driver; interface not stated", "PR 374 rank 6"),
    ("L1p5", "GW Laser YLLS-500-W", "PRC-made", "new", "PRC", 500, 1080, 1.4, "maker spec", 14,
     "QBH, 5 m: needs a collimator", 5.5, "f50 QBH", "water", "yes", "220 V 50 Hz, under 1.4 kW (60 Hz not stated)",
     1400, False, None, "by quote", "not published",
     "heavy: QBH collimator + armored cable", "a new ftctl driver", "PR 374 rank 7"),
    ("L1p6", "JPT YDFLC-500-L2-W (Alibaba)", "PRC-made", "new", "PRC", 500, 1080, 1.5, "assumed (maker publishes no M2 or core)", None,
     "QBH: needs a collimator", 5.0, "fit 5 mm", "water", "yes", "not stated",
     1800, False, 4000, "$3,500-5,000 on Alibaba, before duty; delivery shown as Mar 12", "about 13 weeks (the listing's delivery date)",
     "heavy: QBH collimator + armored cable", "a new ftctl driver; interface not stated", "PR 374 rank 8"),
    ("L1v1", "IPG YLR-300-AC, new", "120 V", "new", "US (maker)", 300, 1070, 1.1, "maker spec", None,
     "fiber + affixed 5 mm collimator", 5.0, "affixed", "air", "no", "100-240 V 1-phase, 1,000 W",
     1000, True, None, "by quote", "probably 10-12 weeks after the order (as for IPG's 500 W quote)",
     "light: affixed collimator", "none: same series and interface as L1", "120 V run rank 1"),
    ("L1v2", "IPG YLR-300-AC, used (eBay, abroad)", "120 V", "used, as is", "not stated", 300, 1070, 1.1, "maker spec", None,
     "collimator not confirmed", 5.0, "affixed", "air", "no", "100-240 V 1-phase, 1,000 W",
     1000, True, 4500, "$3,000 + about $1,500 shipping; listing not opened; as is", "about 2-4 weeks (import)",
     "light: affixed collimator", "none if the collimator is there", "120 V run rank 3"),
    ("L1v3", "IPG YLR-200-AC, used (eBay)", "120 V", "used", "not stated", 200, 1070, 1.1, "maker spec", None,
     "not read", 5.0, "affixed", "air", "no", "100-240 V 1-phase, 700 W",
     700, True, 2500, "$2,500-6,000 in two search results; listing not opened", "about 1-3 weeks",
     "light: affixed collimator", "none", "120 V run rank 6"),
    ("L1v4", "SPI redPOWER QUBE AC 300 (TruFiber 300 P compact)", "120 V", "new", "UK (maker)", 300, 1080, 1.1, "maker spec (1.1 +-0.1, 20 um fiber)", 20,
     "needs a collimator for about 5 mm", 5.0, "fit 5 mm", "air", "no", "100-240 V 1-phase, 5-12 A",
     1140, True, None, "by quote", "not published",
     "medium: collimator", "an SPI backend for ftctl; 1080 nm coating check", "120 V run rank 4"),
    ("L1v6", "IPG YLM-400-AC + 48 V supply", "120 V", "new (2012 OEM series; may be discontinued)", "not stated", 400, 1070, 1.05, "maker spec", None,
     "fiber end not stated", 5.0, "fit 5 mm", "air", "no", "48 V DC, 1,200 W; 120 V through a Mean Well RSP-1600-48",
     1300, True, None, "by quote", "not published",
     "medium: collimator unknown", "Ethernet, RS-232 or analog; a 48 V supply to fit", "120 V run rank 5"),
    ("L1v8", "JPT CW-300 single-mode + 48 V supply", "120 V", "new", "PRC", 300, 1080, 1.2, "from BPP <= 0.4 at a 14 um core", 14,
     "needs a collimator", 5.5, "f50 QBH", "air", "no", "48 V DC, 1,200 W max; 120 V through a 48 V supply",
     1300, True, None, "price not found", "not published",
     "heavy: QBH collimator + armored cable", "a new ftctl driver; 1080 nm coating check", "120 V run rank 7"),
    ("L1v9", "Raycus RFL-C330-LM + 48 V supply (Laser Resale 7955)", "120 V", "new old stock, 2021", "PRC", 350, 1080, 1.3, "assumed (mode not stated)", None,
     "not stated", 5.0, "fit 5 mm", "water", "yes", "48 V DC, 30 A max; 120 V through a 48 V supply",
     1560, True, 3000, "asking, 15 available", "about 1-2 weeks (in Massachusetts)",
     "heavy: QBH collimator + armored cable", "a new ftctl driver; chiller", "120 V run rank 8"),
    ("L1v5", "SPI redPOWER QUBE AC 500 (TruFiber 500 P compact)", "120 V", "new", "UK (maker)", 500, 1080, 1.1, "maker spec (1.1 +-0.1, 20 um fiber)", 20,
     "needs a collimator for about 5 mm", 5.0, "fit 5 mm", "air", "no", "100-240 V 1-phase, 8-20 A",
     1900, True, None, "by quote", "not published",
     "medium: collimator", "an SPI backend for ftctl; 1080 nm coating check", "120 V run rank 9"),
]


def spot_um(m2, lam_nm, d_mm, f_mm=F_LENS_MM):
    return 4 * m2 * lam_nm * 1e-9 * f_mm * 1e-3 / (math.pi * d_mm * 1e-3) * 1e6


def rayleigh_mm(m2, lam_nm, d_mm, f_mm=F_LENS_MM):
    w0 = spot_um(m2, lam_nm, d_mm, f_mm) * 1e-6 / 2
    return math.pi * w0 ** 2 / (m2 * lam_nm * 1e-9) * 1e3


def lasers():
    out = []
    for (lid, name, group, cond, origin, P, lam, m2, m2b, core, deliv, D, Db, cool, chil, mains, inW, on120, price, pnote,
         t, head, ctrl, src) in ROWS:
        pf = 0.95
        a120 = round(inW / (120 * pf), 1) if on120 else None
        a208 = round(inW / (208 * pf), 1)
        if on120 is True:
            circuit = "120 V: its own 20 A circuit" if a120 <= 16 else "120 V: a new 30 A circuit"
        elif on120 is None:
            circuit = "208/240 V two-pole 15 A; 120 V 20 A only if the label says 100-240 V"
        else:
            circuit = "208/240 V two-pole 15 A (circuit A)"
        if chil in ("yes", "probably"):
            circuit += "; plus a 120 V circuit for the chiller"
        out.append(dict(laser_id=lid, name=name, group=group, condition=cond, origin=origin, power_W=P, wavelength_nm=lam,
                        M2=m2, M2_basis=m2b, core_um=core if core else "", delivery_end=deliv, beam_mm=D, beam_basis=Db,
                        spot_um=round(spot_um(m2, lam, D), 1), rayleigh_mm=round(rayleigh_mm(m2, lam, D), 2),
                        cooling=cool, chiller=chil, mains=mains, input_W=inW, amps_120V=a120 if a120 else "",
                        amps_208V=a208, circuit=circuit, price_usd=price if price is not None else "",
                        price_note=pnote, time_to_working_unit=t, head_load=head, control_change=ctrl, source=src))
    return out


if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parents[1] / "out" / "configurations"
    out.mkdir(parents=True, exist_ok=True)
    rows = lasers()
    with open(out / "lasers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['laser_id']:5s} {r['power_W']:4d} W  M2 {r['M2']:<4}  D {r['beam_mm']:<4} spot {r['spot_um']:6.1f} um  zR {r['rayleigh_mm']:5.2f} mm  "
              f"{r['cooling']:15s} {r['amps_120V'] or '-':>5} A@120  {r['name']}")
