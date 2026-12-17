"""CuDED-1 powder feeders and gas (issue 518): derived models of the bought parts, the lab-built weighing feeder,
the powder lines and the gas panel, with their sources and grades.

`model.py` calls `feeder_parts`, `head_feed_parts` and `gas_parts` here, passing itself as `M`, so these builders
use the model's own helpers and parameters whichever way the model was loaded (as a script or imported by
`checks.py`). Vendor files are never committed: their URLs and sha256 are in `VENDOR_FG`, and the shapes below are
this repo's own simplified models built from the numbers read off them.

Grades: A maker's CAD, B dimensioned drawing or data sheet, C scaled from photos from a named known dimension,
M made (designed here). Every dimension has a source key in `SRC_FG`, comes from this design, or is labeled an
estimate.
"""
from __future__ import annotations

import math

import numpy as np
import cadquery as cq

import feeders_gas_flow as FL

# ------------------------------------------------------------------------------------------------ sources
R = "read 2026-12-17"
SRC_FG = {
    "fg": "custom-ded/cad/feeders_gas.py (designed here, issue 518)",
    "gt350": "ESAB/Victor Gas Equipment catalog 2023 p. 2-38 (172.5 x 134.9 x 172.7 mm, 1.70 kg), https://cdn.shopify."
             "com/s/files/1/2778/4524/files/Victor-ESAB_GasEquipment_Section_catalog-2023.pdf, " + R + "; gauges, "
             "inlet and outlet scaled from Cyberweld's product photo at 0.151 mm/px from the maker's width (C)",
    "asco": "ASCO Series 8262/8263 H-series catalog pp. 31-34 (8262H022, construction ref 4: L 40, W 43, H 75, K 44), "
            "https://s3.amazonaws.com/s3.supplyhouse.com/product_files/Asco-RedHat-8262H202-240V-Submittal-Sheet.pdf, "
            + R + "; mass from https://discreteautomation.emerson.com/product/asco-sku-8262h022dc24dcd",
    "dwyer": "Dwyer's STEP of the RMC series (2485_RMC.STEP, one solid without the valve; measured: back 384.17 x "
             "50.80 x 36.51 mm, cover 390.53 x 57.15 mm with R 5.08 corners, front face 50.01 mm deep at the inlet end "
             "rising 1.98 deg to 63.50 mm, 1/2 NPT ports in the back at 25.39 and 336.59 mm, blind 3/8-24 mounting "
             "holes), linked from the RMC-104-SSV page, https://assets.dwyeromega.com/0/technical-drawings/"
             "2485_RMC.STEP, " + R + " 07:03Z; valve knob on the inlet axis, tip 100 mm from the back (G + I, "
             "outline drawing 2484_RM_DD, B), its diameters scaled from that drawing, which is not to scale (C)",
    "alicat": "Alicat BASIS 2 spec sheet DOC-SPECS-BASIS rev 19 Aug 2026 p. 3, https://documents.alicat.com/"
              "specifications/DOC-SPECS-BASIS.pdf, " + R + "; base holes from its bottom view (2x M3 x 0.5 tapped 6 mm "
              "deep, 2x 3.18 mm through, dimensions C to L, read 07:40Z); JST GH connector position scaled from the "
              "drawing (C)",
    "smc_kq2": "SMC KQ2 catalog, July 2025 edition, printed p. 128 (KQ2E06-00A: M14x1, hex 17, L 27.3 mm, M 13.3 mm, "
               "28 g, panel hole 15 mm, panel up to 11 mm), https://content2.smcetech.com/pdf/KQ2_New.pdf, " + R +
               " 07:07Z. It replaces the KQ2E06-00 (L 34.5 mm in the older catalog), discontinued in 5/2012",
    "smc_tau": "SMC tubing catalog, Series TAU antistatic polyurethane (TAU0604: 6 x 4 mm, min. bend radius 15 mm), "
               "https://static.smc.eu/pdf/Tubing.pdf, " + R,
    "smc_tu": "SMC Series TU (TU0604: 6 x 4 mm, min. bend radius 15 mm), https://content2.smcetech.com/pdf/TU.pdf, " + R,
    "tal220b": "HT Sensor TAL220B data sheet (55 x 12.7 x 12.7 mm, 2-M5 40 mm apart) via SparkFun SEN-14729, "
               "https://cdn.sparkfun.com/assets/e/5/f/5/6/TAL220B.pdf, " + R,
    "nau7802": "Adafruit's STEP of 4538 NAU7802 Rev C (adafruit/Adafruit_CAD_Parts at 0be074c1, measured: 25.40 x "
               "22.86 mm, terminal block 10.1 mm tall), https://github.com/adafruit/Adafruit_CAD_Parts/tree/"
               "0be074c1c4855bdb660f1d18809d5897756d6f3c/4538%20NAU7802, " + R,
    "tic": "Pololu's STEP of the Tic T500 (measured: 38.10 x 28.04 mm, 10.1 mm tall), https://www.pololu.com/file/"
           "0J1746/tic-stepper-motor-controller-models.zip, " + R,
    "pololu2267": "Pololu 2267 (SOYO SY42STH38-1684A) data sheet and dimension diagram: 42.3 x 42.3 x 38 mm, 285 g, "
                  "https://www.pololu.com/product/2267, " + R,
    "iso4762": "ISO 4762 M5 socket head cap screw (head 8.5 x 5 mm, the standard's table: dk max 8.50, k max 5.00 at "
               "https://www.fasteners.eu/standards/ISO/4762/, " + R + " 08:29Z)",
    "iso4762_m3": "ISO 4762 M3 socket head cap screw (head 5.5 x 3 mm, the standard's table: dk max 5.50, k max 3.00 "
                  "at https://www.fasteners.eu/standards/ISO/4762/, " + R + " 08:29Z); 8 mm long: 3 mm shelf and 5 mm "
                  "into the MFC's 6 mm tapped hole",
    "raycham_pgf": "class proxy, not the NTO unit: Raycham RC-PGF-S maker's page (35 x 45 x 100 cm, 3 L hopper, "
                   "10 x 0.8 mm groove), https://www.raycham.com/index.php?c=show&id=57, " + R + ", its stack scaled "
                   "from the maker's photo at 2.01 mm/px. The NTO listing (BOM H03) was behind Alibaba's captcha "
                   "from the runner and through the Pi on 2026-12-17; searched again 06:53-07:11Z: the unit is "
                   "listed only on Alibaba (captcha on every route), and the NTO family's double-barrel cabinet on its "
                   "reseller's page (https://www.demarkchina.cn/laser-surface-treatmenta/laser-cladding-head/"
                   "nto-laser-cladding-head-quenching-head.html) shows the look but no dimensions",
}


def resolve_src(parts):
    """Turn this module's source keys into the full source text that parts.json and FIDELITY.md show."""
    for p in parts:
        p.src = SRC_FG.get(p.src, p.src)
    return parts


# Vendor files read for this subsystem (never committed; kept in /tmp/vendor-cad/feeders-gas on the runner):
# (title, url, {file: sha256}, note). report() writes them to out/vendor-feeders-gas.json for fidelity.py.
VENDOR_FG = [
    ("Adafruit 4538 NAU7802 Rev C STEP (Adafruit_CAD_Parts at 0be074c1)",
     "https://raw.githubusercontent.com/adafruit/Adafruit_CAD_Parts/0be074c1c4855bdb660f1d18809d5897756d6f3c/"
     "4538%20NAU7802/4538%20NAU7802%20Rev%20C.step",
     {"4538_NAU7802_Rev_C.step": "4ed18913702f1db5e1ec20fcfe7f8f4008ddfa6c002ec3c573c8d59ff26b04bf"},
     "Read 2026-12-17 04:10Z. Measured: board 25.40 x 22.86 x 1.57 mm, 4 x 2.5 mm holes on 20.32 x 17.78 mm, "
     "terminal block top 10.12 mm."),
    ("Pololu Tic stepper controller STEP models (zip)", "https://www.pololu.com/file/0J1746/tic-stepper-motor-"
     "controller-models.zip",
     {"tic-stepper-motor-controller-models.zip": "b947e262efdbfd54aade07a69f7ab9ce9f4c173c814aad85d497f0c1038a03cf",
      "tic-t500-usb-multi-interface-stepper-motor-controller.step":
          "da943d7a0375ab9eb311bb57738d238a8a083aefd0fe6f4446e195dd20eee66a"},
     "Read 2026-12-17 04:12Z. Measured: T500 board 38.10 x 28.04 mm, 2 x 2.18 mm holes at (5.08, 2.54) and "
     "(35.56, 24.13) mm."),
    ("Alicat BASIS 2 spec sheet DOC-SPECS-BASIS", "https://documents.alicat.com/specifications/DOC-SPECS-BASIS.pdf",
     {"DOC-SPECS-BASIS.pdf": "f3f11b4c949caf92b6952b8a6f5cc0b9b2ca4d6a325d4ea3b878c6db51d9a507"},
     "Read 2026-12-17 04:07Z. Alicat gives STEP files only on request through a form (not used)."),
    ("Alicat BASIS 2 manual with its specifications", "https://documents.alicat.com/specifications/"
     "MANUAL+SPECS_BASIS2.pdf",
     {"MANUAL+SPECS_BASIS2.pdf": "f8ec4537221306cac68f851ef9a4dfb6886a75f6c8e6dcb6eef648e306c4c988"},
     "Read 2026-12-17 07:06Z and 08:31Z. P. 5 is the March 2024 revision (rev 16) of the spec sheet: the same "
     "bottom-view holes, but I is measured from the outlet end (13.1 mm on the 5-20 SLPM body, 38.1 mm on the 50 "
     "SLPM controller; the current sheet's J puts the same holes 13.1 and 39.2 mm from that end). P. 9: 'Use the (2) "
     "M3 threaded mounting holes on the bottom to mount the instrument to flat panels'."),
    ("ASCO 8262/8263 H-series catalog pages", "https://s3.amazonaws.com/s3.supplyhouse.com/product_files/"
     "Asco-RedHat-8262H202-240V-Submittal-Sheet.pdf",
     {"Asco-RedHat-8262H202-240V-Submittal-Sheet.pdf":
          "7cf37c1ad2da9bfdfdb6ac9b1e9218c22ae6bbbd0309f00844f0260e03f17ceb"},
     "Read 2026-12-17 04:11Z. ASCO's own catalog pages, on a distributor's server."),
    ("Dwyer Rate-Master Bulletin F-43", "https://assets.omega.com/manuals/RM-Series_manual.pdf",
     {"RM-Series_manual.pdf": "aeda55eef0c8d0424e7cc02f40f5c39281220842dbcfac501bfc3c76cfc988ba"},
     "Read 2026-12-17 04:13Z."),
    ("ESAB/Victor Gas Equipment section catalog 2023", "https://cdn.shopify.com/s/files/1/2778/4524/files/"
     "Victor-ESAB_GasEquipment_Section_catalog-2023.pdf",
     {"Victor-ESAB_GasEquipment_Section_catalog-2023.pdf":
          "995765094981dcab81a7458d0f10182228afea9c8ac9419bf4c2fa914c416052"},
     "Read 2026-12-17 04:15Z. The front-view photo used for the gauge and port layout is Cyberweld's image of the "
     "GT350-30-580 (same body), sha256 920d88700c0e0398c1c2a5265c18f58efddbf1774269e77256ec580513731e8c."),
    ("SMC KQ2 one-touch fittings catalog", "https://content2.smcetech.com/pdf/KQ2.pdf",
     {"SMC_KQ2.pdf": "4cfb36b27dc51a8f88b9660d24ac05184f4068e7b651363267f5d772960fe8e1"}, "Read 2026-12-17 04:17Z."),
    ("SMC TU polyurethane tubing catalog", "https://content2.smcetech.com/pdf/TU.pdf",
     {"SMC_TU.pdf": "29f83aec0dbd74168356851a4da6f546989b30b982b529f445f64db5a1a156ab"}, "Read 2026-12-17 04:18Z."),
    ("TAL220B load cell data sheet (SparkFun)", "https://cdn.sparkfun.com/assets/e/5/f/5/6/TAL220B.pdf",
     {"TAL220B.pdf": "641b4150169e53e4e1fd33bc859d30ca371204243dc30b9987d6048ffd021181"}, "Read 2026-12-17 04:07Z."),
    ("Pololu 2267 stepper data sheet", "https://www.pololu.com/file/0J714/SY42STH38-1684A.pdf",
     {"SY42STH38-1684A.pdf": "0c0d8e87a3c910433468c3f66562952f9219169c345c478929999e25f3c8f94a"},
     "Read 2026-12-17 04:11Z."),
    ("Raycham RC-PGF-S maker's photo (class proxy for the NTO feeder)",
     "https://www.raycham.com/uploadfile/thumb/0266e33d3f546cb5436a10798e657d97/580x580_auto.jpg",
     {"rc-pgf-s_580.jpg": "51bde29480aba33e27addc34d1a24ed327278da11783ce1cabdb53b8d47c71bd"},
     "Read 2026-12-17 04:09Z. Scaled at 2.01 mm/px from the published 100 cm height; the cabinet width checks at "
     "351 mm against the published 35 cm."),
    ("NTO-family double-barrel disc feeder, photo on the brand reseller's page (Demark, 'Laser Cladding Powder Feeder' section of its NTO head page)",
     "https://www.demarkchina.cn/uploads/28903/products/20241217113445717f4.jpg",
     {"20241217113445717f4.jpg": "cdffb66e7767f3c46b5b4ba83f0e9da3c458bb5724a0ed9a7394bac62c40b13c"},
     "Read 2026-12-17 06:57Z. White cabinet on four casters, a 7 in. class touch screen with a selector and green and "
     "red buttons, a rotameter on each side panel, and two clear tube hoppers on round disc housings. Scaled at about "
     "1.45 mm/px from an assumed 200 mm screen bezel, checked against the buttons' 22 mm-type bezels (estimate): "
     "about 455 mm wide over the side rotameters and 0.83-0.9 m to the hopper caps; depth not visible. Not the H03 "
     "unit itself (hopper count and size unconfirmed), so the feeders stay D."),
    ("Oerlikon Metco Twin 150-LC data sheet DSE-0122.2", "https://www.metcojoiningcladding.com/ecoma/files/"
     "DSE-0122_Twin150-LC_EN.pdf?download=true",
     {"DSE-0122_Twin150-LC_EN.pdf": "f2a461e71e9df1680ad2597f0cdc1594850016bbe350ff596df52f8fc23cad9c"},
     "Read 2026-12-17 04:14Z. Disc grooves and spreader heights used for the weighing feeder's disc."),
    ("Guosheng-size two-tube powder feeder, photo on Demark's laser cladding powder conveyor page (https://www."
     "demarkchina.cn/laser-surface-treatmenta/laser-cladding-head/laser-cladding-powder-conveyor.html)",
     "https://www.demarkchina.cn/uploads/202228903/laser-cladding-powder-conveyor55131633061.jpg",
     {"laser-cladding-powder-conveyor55131633061.jpg":
          "007d137138b6cfeaa732cbad41c2a6ae937b78757ba91b211e6fe3f695c915bc"},
     "Read 2026-12-17 08:41Z. The page gives 2 x 6 L tubes, 533 x 480 x 1617 mm and 75 kg, the numbers Guosheng "
     "gives for the same cabinet with one tube or two. The photo shows a gray cabinet with a red control panel, "
     "not the white NTO-family cabinet on Demark's NTO head page, so the feeders stay D. Used only in the fit "
     "table (out/feeders-gas.md)."),
    ("Dwyer RMC series STEP and RMA/RMB/RMC outline drawing (linked from the RMC-104-SSV page, https://www.dwyeromega.com/en-us/precision-flowmeters-2-5-10-scales-nist-calibration-available-mountable/Series-RM/p/RMC-104-SSV)",
     "https://assets.dwyeromega.com/0/technical-drawings/2485_RMC.STEP",
     {"2485_RMC.STEP": "42f7e984ae4155cdafed0385a4325dc7af1b5b12b85020a19857541274df0ea2",
      "2484_RM_DD.pdf (https://assets.dwyeromega.com/0/technical-drawings/2484_RM_DD.pdf)":
          "1d496ad091fd379fefa4c15f4ad7aaff454695f3572a7d085b8bca43f902ce22"},
     "Read 2026-12-17 07:03Z. The STEP is one solid for the whole RMC series, without the valve; rmc_104() is "
     "built from its measured numbers and matches it to 0.1 % by volume (body, knob region excluded). The "
     "drawing gives the knob's position (D 25.40 mm, I 63.50 mm full open); it is not to scale, so the knob's "
     "diameters are scaled from it (C). The page states no CAD license and the drawing is marked Dwyer's "
     "property, so neither file is committed."),
    ("SMC KQ2 one-touch fittings catalog, July 2025 edition (linked from SMC USA's KQ2E page)",
     "https://content2.smcetech.com/pdf/KQ2_New.pdf",
     {"KQ2_New.pdf": "73a6ebd83050b7c474a84a2368b353f8bb17da4f2f3675d4db87b76b73020719"},
     "Read 2026-12-17 07:07Z. Printed p. 128 (PDF p. 129): KQ2E06-00A/-00N, L 27.3 mm, M 13.3 mm, 28 g. SMC's "
     "CAD needs a login (SMC USA, SMC World), so not used."),
    ("HT Sensor catalog, December 2024 (TAL220B row)",
     "http://www.htc-sensor.com/uploadfile/download/202412261734333660.pdf",
     {"202412261734333660.pdf": "e2a3487b0f71c8682ec0bc295e48bc13b4d99cdc126682372a77b0cff502c4f5"},
     "Read 2026-12-17 07:08Z. Agrees with the data sheet: 55 x 12.7 x 12.7 mm. No CAD from HT Sensor or SparkFun."),
    ("Alicat BASIS 2 operation manual rev 4", "https://documents.alicat.com/manuals/DOC-MANUAL-BASIS2.pdf",
     {"DOC-MANUAL-BASIS2.pdf": "0f6b51bd13b98c2b4387b55a4c58aa19780db43371dbbb2d59123837e0b53c2e"},
     "Read 2026-12-17. P. 5: the flow body must be mounted horizontally, flow arrow parallel to the ground (why the "
     "MFCs sit on shelves); p. 6: 3/8 in. NPT ports on the 5-20 SLPM units."),
    ("Dwyer Rate-Master spec sheet", "https://assets.omega.com/spec/RM-Series_spec.pdf",
     {"RM-Series_spec.pdf": "960bcd66c8713a41416733c189e15f4d97c3c114efc595d2624b66b7547ddbf8"},
     "Read 2026-12-17. RMC range chart (104: 40-400, 105: 60-600 SCFH air) and 1/2 in. female NPT connections."),
    ("NIST Chemistry WebBook, argon isotherm at 20 C, 1.01-6.01 bar (tab-separated data)",
     "https://webbook.nist.gov/cgi/fluid.cgi?Action=Data&Wide=on&ID=C7440371&Type=IsoTherm&Digits=5&PLow=1.01325&"
     "PHigh=6.01325&PInc=0.5&T=20&RefState=DEF&TUnit=C&PUnit=bar&DUnit=kg%2Fm3&HUnit=kJ%2Fmol&WUnit=m%2Fs&"
     "VisUnit=uPa*s&STUnit=N%2Fm",
     {"ar20.txt": "3756e5ff03031744cd3b4ac6cc84d40cb5053c9b07a434286c4a0d7baad53506"},
     "Read 2026-12-17 06:03Z. Density and viscosity for feeders_gas_flow (line speed, Reynolds, plumbing)."),
    ("Swagelok Valve Sizing Technical Bulletin MS-06-84 rev 4",
     "https://www.swagelok.com/downloads/webcatalogs/EN/MS-06-84.pdf",
     {"MS-06-84.pdf": "78dd9398c3eb025f8fc3c7bcf11b91789c76b993599c054a53ffa864994919ae"},
     "Read 2026-12-17. Gas flow equation and N2 = 6950 (std L/min, bar, K) for the valve pressure drop."),
    ("ESAB G-series regulator manual 0056-3764 rev AB (G350, not the GT350)",
     "https://ldgsesabwe.blob.core.windows.net/instructionmanuals/BrandsVictor/0056-3764_AB.pdf",
     {"0056-3764_AB.pdf": "ee02ed145f7760a056bfe3cedc31292b4b18aa30cb06a4ea888e38793d0a08ec"},
     "Read 2026-12-17 05:38Z. Fig. 7-2, the single-stage G350's basic dimensions: the nearest drawing found for "
     "the GT350, used only to check the outlet angle (45 deg). No GT350 drawing or CAD was found without a login."),
]

COLF = {"feeder": "#3f9e5a", "feeder_dark": "#2b6e3f", "hopper": "#c9d6df", "steel": "#9aa3ab", "al": "#b8c0c8",
        "black": "#262626", "motor": "#3a3a3a", "pcb": "#1e5aa8", "hose": "#5fb8e6", "brass": "#c9a23f",
        "mfc": "#d8dde2", "valve": "#2d2d2d", "panel": "#7d8790", "gas": "#3d7ea6", "rubber": "#4a4a4a",
        "acrylic": "#d6eef5", "stand": "#5b6470"}


# ------------------------------------------------------------------------------------------------ small helpers
def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _cyl(p, d, r, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


def _cylz(cx, cy, z0, z1, r):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1))


def _cone(p, d, r1, r2, h):
    return cq.Solid.makeCone(r1, r2, h, cq.Vector(*p), cq.Vector(*d))


def _fuse(*shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def _move(shape, dx=0.0, dy=0.0, dz=0.0, rot_z_deg=0.0, about=(0.0, 0.0)):
    if rot_z_deg:
        shape = shape.rotate(cq.Vector(about[0], about[1], 0), cq.Vector(about[0], about[1], 1), rot_z_deg)
    return shape.translate(cq.Vector(dx, dy, dz))


# ------------------------------------------------------------------------------------------------ bought parts
# Dimensions read off the makers' drawings and data sheets (sources in SRC_FG; files in VENDOR_FG).
NEMA17 = {  # Pololu 2267 = SY42STH38-1684A
    "sq": 42.3, "len": 38.0, "boss_d": 22.0, "boss_h": 2.0, "shaft_d": 5.0, "shaft_l": 24.0, "hole_pitch": 31.0,
    "hole": "M3", "mass": 0.285, "src": "pololu2267", "grade": "B",
}
TAL220B = {  # SparkFun SEN-14729 = HT Sensor TAL220B 5 kg: data sheet (grade B)
    "l": 55.0, "w": 12.7, "h": 12.7, "holes": [(7.5, "M5"), (47.5, "M5")], "bore_r": 4.5, "bore_dx": 3.4,
    "cap_kg": 5.0, "mass": 0.03, "src": "tal220b", "grade": "B",
}
NAU7802 = {"l": 25.40, "w": 22.86, "t": 1.57, "tb": (4.86, 20.54, 16.46, 22.66, 10.12), "src": "nau7802", "grade": "A"}
TIC_T500 = {"l": 38.10, "w": 28.04, "t": 1.57, "top": 10.08, "src": "tic", "grade": "A"}


def nema17(face_center, up=True):
    """NEMA 17 body hanging below its mounting face (shaft up). face_center = (x, y, z) of the mounting face."""
    d = NEMA17
    x, y, z = face_center
    s = d["sq"] / 2
    body = _box(x - s, x + s, y - s, y + s, z - d["len"], z)
    # chamfered corners of the end caps (estimate: 4 mm at 45 deg on the 42.3 mm square)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cut = _box(-3, 3, -3, 3, -1, d["len"] + 1).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45)
            body = body.cut(cut.translate(cq.Vector(x + sx * s, y + sy * s, z - d["len"] - 0.5)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            body = body.cut(_cylz(x + sx * d["hole_pitch"] / 2, y + sy * d["hole_pitch"] / 2, z - 4.5, z + 1, 1.25))
    boss = _cylz(x, y, z, z + d["boss_h"], d["boss_d"] / 2)
    shaft = _cylz(x, y, z, z + d["shaft_l"], d["shaft_d"] / 2)
    # 4 bare leads leave the middle of one side face (-Y) 4.6 mm from the rear face (data sheet, scaled: C)
    grom = _cyl((x, y - s + 0.5, z - d["len"] + 4.6), (0, -1, 0), 3.0, 3.0)
    return _fuse(body, boss, shaft, grom)


def load_cell(x0, y, z0):
    """TAL220B straight-bar cell lying along +X from x0, bottom at z0, centered on y: the binocular bore across
    the width at mid-length and one M5 through-hole 7.5 mm from each end (data sheet)."""
    d = TAL220B
    bar = _box(x0, x0 + d["l"], y - d["w"] / 2, y + d["w"] / 2, z0, z0 + d["h"])
    for dx in (-d["bore_dx"], d["bore_dx"]):
        bar = bar.cut(_cyl((x0 + d["l"] / 2 + dx, y - 10, z0 + d["h"] / 2), (0, 1, 0), d["bore_r"], 20))
    for xh, _ in d["holes"]:
        bar = bar.cut(_cylz(x0 + xh, y, z0 - 1, z0 + d["h"] + 1, 2.5))
    return bar


def board(x0, y0, z0, d, top):
    """A PCB with its tallest connector as a block (outline from the maker's STEP, measured)."""
    pcb = _box(x0, x0 + d["l"], y0, y0 + d["w"], z0, z0 + d["t"])
    return pcb.fuse(_box(x0 + 3, x0 + d["l"] - 3, y0 + d["w"] - 7, y0 + d["w"] - 1, z0 + d["t"], z0 + top))


# ------------------------------------------------------------------------------------------------ weighing feeder
# The lab-built small-lot feeder (BOM H05), designed here. Loss-in-weight feeders weigh the whole feeder, not just
# the hopper (Coperion K-Tron 2016, 2018), and the powder column rests on the disc, so a hopper-only scale would miss
# an estimated 15-30 g that drifts with fill level. So the whole module (hopper, housing, grooved disc, stepper)
# stands on one TAL220B parallel-beam cell. Fixed: pad, base plate, cell shim, two overload stops, electronics box
# and a clip post. The module touches them only through the cell and three slack loops (powder out, carrier in,
# motor leads), its only force shunts. With the whole module weighed, gas drag on the powder bed and the housing
# pressure are internal forces. The hopper is a removable 176 mL canister with a screw cap, filled and capped in the
# glovebox (the safety plan's loading rule) and dropped into the lid's collar.
# Local frame: origin at the pad's bottom center, X right, Y back, Z up.
WF = {
    "pad": (-262.0, 145.0, 85.0, 10.0),    # x0, x1, half-width in Y, thickness (neoprene isolation pad)
    "base_t": 8.0, "shim_t": 4.0,
    "cell_x0": -15.0,                      # cell along +X from here: fixed end at -X, loaded end at +X
    "motor_gap": 3.0,                      # stepper's rear face over the cell
    "plate": (80.0, 10.0),                 # module plate (= housing floor) half-size, thickness
    "disc_r": 50.0, "disc_t": 8.0, "disc_gap": 2.0, "hub_r": 8.0, "hub_h": 4.0,
    "groove_r": 32.0, "groove_w": 3.5, "groove_d": 0.3,    # Metco's 3.5 x 0.3 mm groove for <= 5 g/min
    "housing_r": 75.0, "wall": 4.0, "housing_top": 200.0, "ring": (71.0, 85.0, 8.0), "lid_t": 8.0,
    "hopper_R": 30.0, "hopper_wall": 1.0, "hopper_r0": 3.0, "hopper_theta": 15.0, "hopper_tube": 12.0,
    "hopper_cyl": 25.0, "hopper_gap": 0.3,  # outlet 0.3 mm over the disc (Metco units: d = -0.2 to +1.5 mm)
    "collar": (33.0, 40.0), "hopper_flange": (40.0, 3.0), "cap": (35.0, 14.0),
    "stop_gap": 1.0, "stops_at": ((-70.0, -70.0), (-70.0, 70.0)), "stop_r": 6.0,
    "ebox": (95.0, 138.0, -45.0, 45.0, 30.0, 2.0),          # x0, x1, y0, y1, height, wall
    "post": (-258.0, -246.0, -22.0, 22.0, 250.0),           # clip post x0, x1, y0, y1, top
    "pickup_z": 7.0,                                        # pickup tube axis over the disc face
    "gas_in_deg": 156.0, "gas_in_z": 170.0,
}


def wf_levels():
    w, z = WF, {}
    z["pad1"] = w["pad"][3]
    z["base1"] = z["pad1"] + w["base_t"]
    z["cell0"] = z["base1"] + w["shim_t"]
    z["cell1"] = z["cell0"] + TAL220B["h"]
    z["plate0"] = z["cell1"] + w["motor_gap"] + NEMA17["len"]          # the stepper's face under the plate
    z["plate1"] = z["plate0"] + w["plate"][1]
    z["disc0"] = z["plate1"] + w["disc_gap"]
    z["disc1"] = z["disc0"] + w["disc_t"]
    z["tube0"] = z["disc1"] + w["hopper_gap"]
    z["cone0"] = z["tube0"] + w["hopper_tube"]
    z["cone1"] = z["cone0"] + (w["hopper_R"] - w["hopper_r0"]) / math.tan(math.radians(w["hopper_theta"]))
    z["cyl1"] = z["cone1"] + w["hopper_cyl"]
    z["wall1"] = w["housing_top"]
    z["lid1"] = z["wall1"] + w["lid_t"]
    z["flange1"] = z["cyl1"] + w["hopper_flange"][1]
    z["cap1"] = z["flange1"] + w["cap"][1]
    return z


def wf_hopper_volume_ml():
    w = WF
    cone = FL.cone_volume_mm3(w["hopper_R"], w["hopper_r0"], w["hopper_theta"])
    cyl = math.pi * w["hopper_R"] ** 2 * w["hopper_cyl"]
    tube = math.pi * w["hopper_r0"] ** 2 * w["hopper_tube"]
    return (cone + cyl + tube) / 1000.0


def wf_hopper_dict():
    """The weighing feeder's hopper in the form feeders_gas_flow.heel() takes."""
    w = WF
    return {"R": w["hopper_R"], "r0": w["hopper_r0"], "theta": w["hopper_theta"], "gap": w["hopper_gap"],
            "tube": w["hopper_tube"], "vol_ml": wf_hopper_volume_ml(),
            "note": "15 deg cone; outlet tube 0.3 mm over the 3.5 x 0.3 mm groove (no shoe)"}


def _revolve_profile(pts, cx, cy):
    """Solid of revolution about the vertical axis through (cx, cy) from a closed (r, z) profile."""
    wp = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return wp.val().translate(cq.Vector(cx, cy, 0))


def wf_ports(origin=(0.0, 0.0, 0.0)):
    """World points where the feeder's lines leave its clip post (upward), for the hoses to the mixer and panel."""
    w, ox, oy, oz = WF, *origin
    x = w["post"][1] + 8.0
    return {"powder": np.array([ox + x, oy - 10.0, oz + w["post"][4] - 20.0]),
            "gas": np.array([ox + x, oy + 10.0, oz + w["post"][4] - 20.0])}


def weighing_feeder(M, origin, state=5, name="Weighing feeder"):
    """Parts of the lab-built weighing feeder with its local origin (pad bottom center) at `origin`.
    Returns (parts, info): info has the weighed-module mass, the cell load and the loop radii."""
    w, z = WF, wf_levels()
    ox, oy, oz = origin
    T = lambda s: s.translate(cq.Vector(ox, oy, oz))           # noqa: E731
    Tp = lambda pts: np.asarray(pts, float) + np.array([ox, oy, oz])   # noqa: E731
    P, weighed = [], []

    def add(label, shape, color, *, wgt, **kw):
        part = M.Part(f"{name}: {label}", "feed", color, state, None if shape is None else T(shape), **kw)
        P.append(part)
        if wgt:
            weighed.append(part)
        return part

    px0, px1, py, pt = w["pad"]
    add("isolation pad (10 mm neoprene)", _box(px0, px1, -py, py, 0, z["pad1"]), COLF["rubber"], wgt=False,
        mass=round((px1 - px0) * 2 * py * pt * 1.25e-6, 2), grade="M", src="fg")
    add("base plate", _box(px0, px1, -py, py, z["pad1"], z["base1"]), COLF["al"], wgt=False, material="al",
        grade="M", src="fg")
    cx0 = w["cell_x0"]
    add("load-cell shim", _box(cx0, cx0 + 15, -8, 8, z["base1"], z["cell0"]), COLF["al"], wgt=False, material="al",
        grade="M", src="fg")
    add(f"load cell (TAL220B 5 kg, 55 x 12.7 x 12.7)", load_cell(cx0, 0.0, z["cell0"]), "#b9c3cc", wgt=False,
        mass=TAL220B["mass"], grade="B", src="tal220b")
    stops = [_cylz(sx, sy, z["base1"], z["plate0"] - w["stop_gap"], w["stop_r"]) for sx, sy in w["stops_at"]]
    add(f"overload stops (2, {w['stop_gap']:.0f} mm under the module)", _fuse(*stops), COLF["steel"], wgt=False,
        material="steel", grade="M", src="fg")
    ex0, ex1, ey0, ey1, eh, et = w["ebox"]
    shell = _box(ex0, ex1, ey0, ey1, z["base1"], z["base1"] + eh).cut(
        _box(ex0 + et, ex1 - et, ey0 + et, ey1 - et, z["base1"] + et, z["base1"] + eh - et))
    add("electronics box (ABS)", shell, "#3b3f44", wgt=False, mass=0.12, grade="M", src="fg")
    bz = z["base1"] + et + 1.0
    add("load-cell amplifier (Adafruit 4538 NAU7802 Rev C)", board(ex0 + 5, ey0 + 5, bz, NAU7802, NAU7802["tb"][4]),
        COLF["pcb"], wgt=False, mass=0.0023, grade="A", src="nau7802")
    add("stepper controller (Pololu Tic T500)", board(ex0 + 2.5, -8.0, bz, TIC_T500, TIC_T500["top"]), "#2a7a3a",
        wgt=False, mass=0.006, grade="A", src="tic")
    qx0, qx1, qy0, qy1, qz1 = w["post"]
    post = _box(qx0, qx1, qy0, qy1, z["base1"], qz1).fuse(_box(qx0, qx1 + 4, qy0, qy1, qz1 - 30, qz1))
    add("clip post (slack loops to the fixed lines)", post, COLF["al"], wgt=False, material="al", grade="M",
        src="fg")
    # ---- the weighed module
    hp, ht = w["plate"]
    add("module plate (housing floor)", _box(-hp, hp, -hp, hp, z["plate0"], z["plate1"]).cut(
        _cylz(0, 0, z["plate0"] - 1, z["plate1"] + 1, 3.0)).cut(
        _cylz(0, 0, z["plate0"] - 1, z["plate0"] + NEMA17["boss_h"], NEMA17["boss_d"] / 2 + 0.25)),
        COLF["al"], wgt=True, material="al", grade="M", src="fg")
    xl = cx0 + TAL220B["holes"][1][0]
    add("load post (cell to module)", _box(xl - 7.5, xl + 7.5, -8, 8, z["cell1"], z["plate0"]), COLF["al"],
        wgt=True, material="al", grade="M", src="fg")
    add("stepper (Pololu 2267, NEMA 17, 42 x 38)", nema17((0, 0, z["plate0"])), COLF["motor"], wgt=True,
        mass=NEMA17["mass"], grade=NEMA17["grade"], src=NEMA17["src"])
    disc = _cylz(0, 0, z["disc0"], z["disc1"], w["disc_r"]).fuse(
        _cylz(0, 0, z["disc1"], z["disc1"] + w["hub_h"], w["hub_r"]))
    gr = w["groove_r"]
    disc = disc.cut(_cylz(0, 0, z["disc1"] - w["groove_d"], z["disc1"] + 0.01, gr + w["groove_w"] / 2).cut(
        _cylz(0, 0, z["disc1"] - 1, z["disc1"] + 1, gr - w["groove_w"] / 2)))
    disc = disc.cut(_cylz(0, 0, z["disc0"] - 1, z["disc1"] + w["hub_h"] + 1, NEMA17["shaft_d"] / 2))
    add(f"grooved disc (stainless, {w['groove_w']} x {w['groove_d']} mm groove at R {gr:.0f})", disc, "#aab4bd",
        wgt=True, material="ss", grade="M", src="fg")
    hr, wt = w["housing_r"], w["wall"]
    r0, r1, rt = w["ring"]
    hous = _cylz(0, 0, z["plate1"], z["wall1"], hr).cut(_cylz(0, 0, z["plate1"] - 1, z["wall1"] + 1, hr - wt))
    hous = hous.fuse(_cylz(0, 0, z["wall1"] - rt, z["wall1"], r1).cut(_cylz(0, 0, z["wall1"] - rt - 1,
                                                                            z["wall1"] + 1, r0)))
    a = math.radians(w["gas_in_deg"])
    pz = z["disc1"] + w["pickup_z"]
    for (cx_, cy_, cz_, dx_, dy_) in ((-hr + wt / 2, 0.0, pz, -1.0, 0.0),
                                      (hr * math.cos(a), hr * math.sin(a), w["gas_in_z"], math.cos(a), math.sin(a))):
        hous = hous.cut(_cyl((cx_ - dx_ * 10, cy_ - dy_ * 10, cz_), (dx_, dy_, 0), 3.2, 20))
    add("housing (aluminum tube, 150 OD)", hous, "#8c99a6", wgt=True, material="al", grade="M", src="fg")
    hx = gr                                                        # hopper axis over the groove, at +X
    lid = _cylz(0, 0, z["wall1"], z["lid1"], r1).cut(_cylz(hx, 0, z["wall1"] - 1, z["lid1"] + 1, w["collar"][0]))
    lid = lid.fuse(_cylz(hx, 0, z["lid1"], z["cyl1"], w["collar"][1]).cut(
        _cylz(hx, 0, z["lid1"] - 1, z["cyl1"] + 1, w["collar"][0])))
    add("lid with hopper collar", lid, COLF["al"], wgt=True, material="al", grade="M", src="fg")
    sc = [_cylz(80 * math.cos(math.radians(d)), 80 * math.sin(math.radians(d)), z["lid1"], z["lid1"] + 5, 4.25)
          for d in (30, 90, 150, 210, 270, 330)]
    add("lid screws (6, ISO 4762 M5 x 16)", _fuse(*sc), COLF["steel"], wgt=True, mass=6 * 0.004, grade="B",
        src="iso4762")
    add("pressure port (1/8 NPT, for a transducer: pressure and buoyancy correction)",
        _cylz(-45, -45, z["lid1"], z["lid1"] + 12, 6.0), COLF["brass"], wgt=True, mass=0.02, grade="M", src="fg")
    R, r0h, wl = w["hopper_R"], w["hopper_r0"], w["hopper_wall"]
    prof = [(r0h, z["tube0"]), (r0h + wl, z["tube0"]), (r0h + wl, z["cone0"]), (R + wl, z["cone1"]),
            (R + wl, z["cyl1"]), (w["hopper_flange"][0], z["cyl1"]), (w["hopper_flange"][0], z["flange1"]),
            (R, z["flange1"]), (R, z["cone1"]), (r0h, z["cone0"])]
    add(f"hopper canister ({wf_hopper_volume_ml():.0f} mL, {w['hopper_theta']:.0f} deg cone, 316L)",
        _revolve_profile(prof, hx, 0.0), COLF["hopper"], wgt=True, material="ss", grade="M", src="fg")
    add("hopper cap (screw cap, sealed for transfer from the glovebox)",
        _cylz(hx, 0, z["flange1"], z["cap1"], w["cap"][0]), "#d9d9d9", wgt=True, mass=0.03, grade="M", src="fg")
    pk = _box(-gr - 8, -gr + 8, -8, 8, z["tube0"], pz + 5).cut(_cylz(-gr, 0, z["tube0"] - 1, pz, 2.0))
    add("suction pickup (PTFE)", pk, "#f2f2f2", wgt=True, mass=0.005, grade="M", src="fg")
    tube = _cyl((-gr - 8, 0, pz), (-1, 0, 0), 3.0, hr - gr - 8 + 4).cut(
        _cyl((-gr - 9, 0, pz), (-1, 0, 0), 2.0, hr - gr + 6))
    add("pickup tube (6 x 4 stainless)", tube, "#c0c6cc", wgt=True, material="ss", grade="M", src="fg")
    fit = [_cyl((-hr, 0, pz), (-1, 0, 0), 6.0, 16.0).cut(_cyl((-hr + 1, 0, pz), (-1, 0, 0), 3.0, 18.0)),
           _cyl((hr * math.cos(a), hr * math.sin(a), w["gas_in_z"]), (math.cos(a), math.sin(a), 0), 6.0, 16.0).cut(
               _cyl((hr * math.cos(a), hr * math.sin(a), w["gas_in_z"]), (math.cos(a), math.sin(a), 0), 3.0, 18.0))]
    add("compression fittings (2, 6 mm tube, powder out and gas in)", _fuse(*fit), COLF["brass"], wgt=True,
        mass=0.04, grade="M", src="fg")
    # ---- slack loops from the module's fittings to the clip post (they continue as the fixed lines)
    ports = wf_ports((0, 0, 0))
    pp = ports["powder"]
    p_out = np.array([-hr - 12.0, 0.0, pz])
    loop_p, _ = M.fillet_path([p_out, np.array([pp[0], pp[1], pz]), pp], 110.0)
    g0 = np.array([(hr + 12.0) * math.cos(a), (hr + 12.0) * math.sin(a), w["gas_in_z"]])
    loop_g = M.hermite(g0, (math.cos(a) * 150, math.sin(a) * 150, 0), ports["gas"], (0, 0, 150.0), 60)
    add("powder loop (antistatic 6 x 4 PU)", None, COLF["hose"], wgt=False, mass=0.01, grade="B", src="smc_tau")
    P[-1].mesh = M.tube_mesh(Tp(loop_p), 3.0)
    add("carrier-gas loop (6 x 4 PU)", None, COLF["gas"], wgt=False, mass=0.01, grade="B", src="smc_tu")
    P[-1].mesh = M.tube_mesh(Tp(loop_g), 3.0)
    clip = [_cyl((qx1 + 4, pp[1], pp[2]), (1, 0, 0), 5.5, 9.0),
            _cyl((qx1 + 4, ports["gas"][1], ports["gas"][2]), (1, 0, 0), 5.5, 9.0)]
    add("P-clips (2)", _fuse(*clip).cut(_cylz(pp[0], pp[1], pp[2] - 20, pp[2] + 20, 3.6)).cut(
        _cylz(ports["gas"][0], ports["gas"][1], pp[2] - 20, pp[2] + 20, 3.6)), COLF["steel"], wgt=False,
        mass=0.01, grade="M", src="fg")
    lead = M.hermite(np.array([0.0, -NEMA17["sq"] / 2 - 3.2, z["plate0"] - NEMA17["len"] + 4.6]), (0, -60.0, 0),
                     np.array([ex0 - 1.0, -30.0, z["base1"] + 15]), (120.0, 0, 0), 40)
    add("motor leads (4 x AWG 26, slack)", None, COLF["black"], wgt=False, mass=0.01, grade="B", src="pololu2267")
    P[-1].mesh = M.tube_mesh(Tp(lead), 2.0)
    m_w = sum(p.mass_kg() if hasattr(p, "mass_kg") else (p.mass or 0) for p in weighed)
    info = {"weighed_kg": m_w, "weighed_parts": [p.name for p in weighed],
            "loop_powder": Tp(loop_p),
            "loop_min_r": {"powder": float(np.min(M.radii_along(loop_p))),
                           "gas": float(np.min(M.radii_along(loop_g)))},
            "levels": z}
    return P, info


def polyline_radii(pts):
    """Minimum radius of curvature along a polyline (circumcircle of points ~10 mm apart), mm."""
    pts = np.asarray(pts, float)
    if len(pts) < 3:
        return float("inf")
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    rmin = float("inf")
    for i in range(1, len(pts) - 1):
        j0 = min(int(np.searchsorted(s, s[i] - 10.0)), i - 1)
        j1 = max(min(len(pts) - 1, int(np.searchsorted(s, s[i] + 10.0))), i + 1)
        a, b, c = pts[j0], pts[i], pts[j1]
        ab, bc, ca = np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)
        area2 = np.linalg.norm(np.cross(b - a, c - a))
        if area2 > 1e-9:
            rmin = min(rmin, ab * bc * ca / (2 * area2))
    return rmin


def polyline_length(pts):
    pts = np.asarray(pts, float)
    return float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())


def rise(pts):
    """Largest climb along the line in the flow direction (mm): powder must be lifted by the gas there."""
    z = np.asarray(pts, float)[:, 2]
    return float(max(0.0, z.max() - z[0])), float(z[-1] - z[0])


# ------------------------------------------------------------------------------------------------ gas-panel parts
# Local frames: flow along +X, mounting face on Z = 0 (MFC base, valve body bottom), Y across.
ALICAT = {   # Alicat BASIS 2 spec sheet DOC-SPECS-BASIS rev 19 Aug 2026, p. 3 (grade B; connector position C)
    # holes: the bottom view's C, E, F, G, I, J, K, L (rows "5 SLPM-20 SLPM" and "50 SLPM-100SLPM Controller")
    "10": {"W": 84.0, "D": 25.4, "H": 45.7, "port_z": 14.8, "mass": 0.171, "pn": "BC-010L-N2V25A-00LV05",
           "holes": (3.7, 21.7, 12.0, 72.0, 13.1, 70.9, 2.7, 22.7)},
    "50": {"W": 114.8, "D": 35.0, "H": 52.3, "port_z": 14.7, "mass": 0.350, "pn": "BC-050L-N2V25A-00FV18",
           "holes": (2.7, 32.3, 18.8, 76.5, 18.8, 75.6, 2.7, 32.3)},
    "conn_from_outlet": 7.5, "conn_from_side": 8.3, "conn": (10.75, 4.25, 4.05), "plug_room": 20.0,
    "tap": (2.5, 6.0), "thru": 3.18,        # M3 x 0.5 tap drill and depth; through-hole diameter
    "screw": (5.5, 3.0, 0.001, 3.4),       # ISO 4762 M3 x 8 head (dia, height), mass (estimate), shelf hole (ISO 273)
}
ASCO = {     # ASCO 8262/8263 H-series catalog p. 34, construction ref 4 (1/4 NPT), 8262H022 24/DC (grade B)
    "L": 40.0, "W": 43.0, "H": 75.0, "port_z": 9.0, "K": 44.0, "hub": 19.0, "coil_l": 40.0, "mass": 0.46,
    "pn": "8262H022 24/DC",
}
RMC = {      # Dwyer's STEP 2485_RMC (grade A) and Bulletin F-43 rev 26, fig. 2; valve knob from 2484_RM_DD (B/C)
    "A": 384.17, "J": 50.8, "K": 390.53, "L": 57.15, "F": 63.5, "H": 50.01, "G": 36.51, "knob": 100.0,
    "overhang": 3.18, "corner_r": 5.08,
    "port": ((19.8, 13.6), (17.9, 9.0)),     # 1/2 NPT in the back face: thread (dia, depth), then the bore (STEP)
    "tap": (8.44, 24.3),                     # 3/8-24 blind mounting holes: tap drill, depth (STEP, drawing)
    "knob_d": ((24.0, 13.0), (14.0, 6.0), (30.0, 38.0)),   # stem (dia, length), neck, knob (dia near, far) (C)
    "inlet_z": 25.4, "outlet_z": 336.6, "holes_z": (69.85, 292.15), "mass": 1.106, "pn": "RMC-104-SSV",
}
GT350 = {    # ESAB/Victor 2023 catalog p. 2-38 (overall size, mass) + scaled Cyberweld photo (grade C)
    "W": 172.5, "H": 134.9, "D": 172.7, "bonnet_d": 79.0, "gauge_bezel": 59.5, "mass": 1.70,
    "gauges": ((-37.0, 68.0), (41.0, 66.0)), "inlet": (64.0, 106.0), "outlet": (-41.0, -32.0),
    "pn": "GT350-60-580 (0781-4264)",
}
KQ2E06 = {   # SMC KQ2 catalog (KQ2_New.pdf, July 2025) p. 128: bulkhead union for 6 mm tube (grade B)
    "thread": 14.0, "hex": 17.0, "L": 27.3, "M": 13.3, "hole": 15.0, "max_panel": 11.0, "mass": 0.028,
    "pn": "KQ2E06-00A",
}


def alicat_holes(size="10"):
    """Base holes in alicat()'s frame (x from the inlet end, +y the LED side, -y the connector side): two M3 tapped
    and two through, each pair diagonally opposite. The sheet's bottom view keeps the inlet on the left with the LED
    side at the top (third-angle), so x = F, G, I, J and y = D/2 - C, E, K, L."""
    C, E, F, G, I, J, K, L = ALICAT[size]["holes"]
    y0 = ALICAT[size]["D"] / 2
    return {"m3": ((F, y0 - C), (G, y0 - E)), "thru": ((J, y0 - K), (I, y0 - L))}


def alicat(size="10"):
    d = ALICAT[size]
    W, Dd, H = d["W"], d["D"], d["H"]
    body = _box(0, W, -Dd / 2, Dd / 2, 0, H)
    hl = alicat_holes(size)
    for x, y in hl["m3"]:
        body = body.cut(_cylz(x, y, -1, ALICAT["tap"][1], ALICAT["tap"][0] / 2))
    for x, y in hl["thru"]:   # open at the top too: the sheet's top view shows them at the corners
        body = body.cut(_cylz(x, y, -1, H + 1, ALICAT["thru"] / 2))
    # top cover sits slightly inside the flow block at both ends (assumption, see FIDELITY)
    body = body.cut(_box(-1, 3, -Dd / 2 - 1, Dd / 2 + 1, H - 6, H + 1)).cut(
        _box(W - 3, W + 1, -Dd / 2 - 1, Dd / 2 + 1, H - 6, H + 1))
    for x0, dirn in ((0.0, (1, 0, 0)), (W, (-1, 0, 0))):
        body = body.cut(_cyl((x0, 0, d["port_z"]), dirn, 8.5, 14))           # 3/8 NPT ports (tap drill)
    a = ALICAT
    cx = W - a["conn_from_outlet"]
    cy = -Dd / 2 + a["conn_from_side"]
    cw, cdp, ch = a["conn"]
    conn = _box(cx - cw / 2, cx + cw / 2, cy - cdp / 2, cy + cdp / 2, H, H + ch)
    return body.fuse(conn)


def asco_8262():
    d = ASCO
    body = _box(0, d["L"], -d["L"] / 2, d["L"] / 2, 0, 22.0)                     # brass body, ports 9 mm up
    for x0, dirn in ((0.0, (1, 0, 0)), (d["L"], (-1, 0, 0))):
        body = body.cut(_cyl((x0, 0, d["port_z"]), dirn, 5.6, 12))           # 1/4 NPT (tap drill)
    coil = _box(d["L"] / 2 - d["coil_l"] / 2, d["L"] / 2 + d["coil_l"] / 2, -d["W"] / 2, d["W"] / 2, 22.0, 66.0)
    nut = _cylz(d["L"] / 2, 0, 66.0, d["H"], 9.0)
    hub = _cyl((d["L"] / 2 + d["coil_l"] / 2, 0, d["port_z"] + d["K"]), (1, 0, 0), 8.0, d["hub"])
    return _fuse(body, coil, nut, hub)


def rmc_104():
    """Rotameter standing on its back face (Z = 0 is the back, Z up the depth), length along +X (its height).
    Body from Dwyer's STEP (2485_RMC, grade A): the back block, then the cover, whose front face rises 1.98 deg from
    the inlet end to the outlet end, with R 5.08 corners seen from the front; 1/2 NPT ports and blind 3/8-24 mounting
    holes in the back. The valve knob (not in the STEP) sits on the inlet axis with its tip 100 mm from the back."""
    d = RMC
    o = d["overhang"]
    back = _box(0, d["A"], -d["J"] / 2, d["J"] / 2, 0, d["G"])
    x0, x1 = -o, d["A"] + o
    prof = [(x0, d["G"]), (x1, d["G"]), (x1, d["F"]), (x0, d["H"])]
    cover = (cq.Workplane("XZ").polyline(prof).close().extrude(d["L"] / 2, both=True)
             .edges("|Z").fillet(d["corner_r"]).val())
    body = back.fuse(cover)
    for xx in (d["inlet_z"], d["outlet_z"]):                                 # 1/2 NPT ports, from the back
        (dt, ht), (db, hb) = d["port"]
        body = body.cut(_cylz(xx, 0, -1.0, ht, dt / 2)).cut(_cylz(xx, 0, ht - 0.5, ht + hb, db / 2))
    for xx in d["holes_z"]:                                                   # blind tapped mounting holes
        body = body.cut(_cylz(xx, 0, -1.0, d["tap"][1], d["tap"][0] / 2))
    zf = d["H"] + (d["inlet_z"] - x0) * (d["F"] - d["H"]) / (x1 - x0)           # front face at the knob
    (ds, ls), (dn, ln), (dk0, dk1) = d["knob_d"]
    xk = d["inlet_z"]
    stem = _cylz(xk, 0, zf - 1.0, zf + ls, ds / 2)
    neck = _cylz(xk, 0, zf + ls, zf + ls + ln, dn / 2)
    knob = _cone((xk, 0, zf + ls + ln), (0, 0, 1), dk0 / 2, dk1 / 2, d["knob"] - (zf + ls + ln))
    return _fuse(body, stem, neck, knob)


def gt350():
    """Regulator: body center at the origin; bonnet axis along +Z (out of the panel); gauges up (+Y)."""
    d = GT350
    body = _cylz(0, 0, 40.0, 120.0, d["bonnet_d"] / 2)                          # bonnet
    body = body.fuse(_cylz(0, 0, 120.0, 150.0, 16.0)).fuse(_cylz(0, 0, 150.0, d["D"], 22.0))   # knob
    body = body.fuse(_box(-45, 45, -40, 40, 0.0, 60.0))                         # forged body (estimate from photo)
    for gx, gy in d["gauges"]:
        body = body.fuse(_cylz(gx, gy, 22.0, 52.0, d["gauge_bezel"] / 2)).fuse(
            _cyl((gx * 0.5, gy * 0.5, 30.0), (gx, gy, 0), 6.0, math.hypot(gx, gy) * 0.5))
    body = body.fuse(_cyl((45, 0, 30.0), (1, 0, 0), 9.0, d["inlet"][1] - 45))    # inlet stem to the CGA 580 nipple
    body = body.fuse(_cyl((d["inlet"][0], 0, 30.0), (1, 0, 0), 16.0, 14.0))      # CGA 580 nut (1-1/8 in. hex)
    ox, oy = d["outlet"]
    body = body.fuse(_cyl((-30, -20, 30.0), (ox + 30, oy + 20, 0), 8.0, 25.0))   # outlet, 48 deg below horizontal (photo)
    return body


def kq2e06(t_panel=3.0):
    """Bulkhead union through a panel: axis along +Z from the panel's back face (Z = 0) to the front."""
    d = KQ2E06
    z0 = -(d["L"] - t_panel) / 2
    body = _cylz(0, 0, z0, z0 + d["L"], 6.0)
    nuts = [cq.Solid.makeCylinder(d["hex"] / 2 / math.cos(math.pi / 6), 5.0, cq.Vector(0, 0, zz), cq.Vector(0, 0, 1))
            for zz in (-5.0, t_panel)]
    return _fuse(body, *nuts)


def frame_matrix(origin, u, v, w):
    """4x4 matrix mapping local (x, y, z) to world origin + x u + y v + z w."""
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = u, v, w, origin
    return T


def place(shape, T):
    """Rigid placement of a CadQuery shape by a 4x4 rotation + translation matrix."""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    tr = gp_Trsf()
    tr.SetValues(*[float(T[i, j]) for i in range(3) for j in range(4)])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


def to_world(T, p):
    return (T @ np.array([p[0], p[1], p[2], 1.0]))[:3]


# Gas panel layout in the panel's own frame: u right, v up, w out of the front face; origin at the front face's
# bottom-left corner. Designed here (M) around the makers' outlines above. Flow: cylinder pigtail -> regulator ->
# main valve -> manifold -> purge valve -> rotameter (behind the panel, through-panel ports) and carrier and shield
# valves -> MFCs on two shelves -> bulkhead unions along the top edge. Shelf 2 keeps room for two more carrier MFCs.
GP = {"PU": 600.0, "PV": 520.0, "t": 3.0,
      "reg": (95.0, 100.0),
      "valves_u": (275.0, 335.0, 395.0, 455.0), "valve_v0": 60.0,
      "rmc_u": 545.0, "rmc_v0": 30.0,
      "shelves_v": (225.0, 345.0), "shelf_u": (15.0, 480.0), "shelf_d": 62.0, "shelf_flange": 30.0,
      "mfc": (("10", 30.0, 0), ("10", 175.0, 0), ("10", 320.0, 0), ("50", 30.0, 1)),
      "fitting_l": 20.0,                      # 3/8 NPT x 6 mm push-in adapter past the MFC port face (estimate)
      "outlets_u": (60.0, 140.0, 220.0, 300.0, 380.0, 460.0), "outlet_v": 490.0}
GP_NAMES = ("main", "purge", "carrier", "shield")
GP_OUT = ("carrier 2", "carrier 1", "carrier 3 (weighing feeder)", "shield / center gas", "chamber purge",
          "spare (plugged)")   # in this order so the three carrier lines leave the panel without crossing
GP_MFC = ("carrier 1", "carrier 2", "carrier 3", "shield")


def gas_panel_local():
    """The panel's parts in its own frame: list of (label, shape, kwargs)."""
    g = GP
    out = []
    plate = _box(0, g["PU"], 0, g["PV"], -g["t"], 0)
    for uu in g["outlets_u"]:
        plate = plate.cut(_cylz(uu, g["outlet_v"], -10, 10, KQ2E06["hole"] / 2))
    ru0, rv0 = g["rmc_u"], g["rmc_v0"]
    for vz, dia in ((RMC["inlet_z"], 23.8), (RMC["outlet_z"], 23.8), (RMC["holes_z"][0], 10.3),
                    (RMC["holes_z"][1], 10.3)):                           # Dwyer surface-mount holes (F-43)
        plate = plate.cut(_cylz(ru0, rv0 + vz, -10, 10, dia / 2))
    for cu, cv in ((15, 15), (g["PU"] - 15, 15), (15, g["PV"] - 15), (g["PU"] - 15, g["PV"] - 15)):
        plate = plate.cut(_cylz(cu, cv, -10, 10, 3.3))                       # M6 mounting holes
    out.append(("panel plate (3 mm aluminum)", plate, dict(material="al", grade="M", src="fg", color="panel")))
    ru, rv = g["reg"]
    out.append((f"two-stage argon regulator (Victor {GT350['pn']}, on a CGA 580 pigtail)",
                gt350().translate(cq.Vector(ru, rv, 0)),
                dict(mass=GT350["mass"], grade="C", src="gt350", color="brass")))
    brk = _box(ru - 5, ru + 45, rv - 70, rv - 40, 0, 60).fuse(_box(ru - 5, ru + 45, rv - 70, rv - 40, 0, 3))
    out.append(("regulator bracket", brk, dict(material="steel", grade="M", src="fg", color="steel")))
    for nm, uu in zip(GP_NAMES, g["valves_u"]):
        v = asco_8262().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90).translate(cq.Vector(uu, g["valve_v0"], 0))
        out.append((f"solenoid valve, {nm} (ASCO {ASCO['pn']}, NC)", v,
                    dict(mass=ASCO["mass"], grade="B", src="asco", color="valve")))
    rm = rmc_104().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90).translate(cq.Vector(ru0, rv0, 0))
    out.append((f"purge rotameter (Dwyer {RMC['pn']}, 40-400 SCFH)", rm,
                dict(mass=RMC["mass"], grade="A", src="dwyer", color="rmc")))
    u0, u1 = g["shelf_u"]
    sd, sh_, sm, so_d = ALICAT["screw"]
    # MFC base screws from under the shelf: the MFC's local (x, y) is (u - uu, shelf_d / 2 - w) on the panel
    scr = [(uu + x, row, g["shelf_d"] / 2 - y) for size, uu, row in g["mfc"] for x, y in alicat_holes(size)["m3"]]
    for k, sv in enumerate(g["shelves_v"]):
        sh = _box(u0, u1, sv - 3, sv, 0, g["shelf_d"]).fuse(_box(u0, u1, sv - g["shelf_flange"], sv, 0, 3))
        for su, row, sw in scr:
            if row == k:
                sh = sh.cut(_cyl((su, sv - 4, sw), (0, 1, 0), so_d / 2, 5))
        out.append((f"MFC shelf {k + 1}", sh, dict(material="al", grade="M", src="fg", color="steel")))
    heads = [_cyl((su, g["shelves_v"][row] - 3 - sh_, sw), (0, 1, 0), sd / 2, sh_) for su, row, sw in scr]
    out.append((f"MFC screws ({len(heads)}, ISO 4762 M3 x 8)", _fuse(*heads),
                dict(mass=len(heads) * sm, grade="B", src="iso4762_m3", color="steel")))
    for (size, uu, row), lab in zip(g["mfc"], GP_MFC):
        a = ALICAT[size]
        m = alicat(size).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90).translate(
            cq.Vector(uu, g["shelves_v"][row], g["shelf_d"] / 2))
        out.append((f"MFC, {lab} (Alicat BASIS {a['pn']})", m, dict(mass=a["mass"], grade="B", src="alicat",
                                                                    color="mfc")))
    so = [_cylz(cu, cv, -g["t"] - LAY["panel_standoff"], -g["t"], 6.0)
          for cu, cv in ((15, 15), (g["PU"] - 15, 15), (15, g["PV"] - 15), (g["PU"] - 15, g["PV"] - 15))]
    out.append(("standoffs (4, M6, 40 mm)", _fuse(*so), dict(material="al", grade="M", src="fg", color="steel")))
    bh = [kq2e06(g["t"]).translate(cq.Vector(uu, g["outlet_v"], -g["t"])) for uu in g["outlets_u"]]
    out.append((f"bulkhead unions ({len(bh)}, SMC {KQ2E06['pn']})", _fuse(*bh),
                dict(mass=len(bh) * KQ2E06["mass"], grade="B", src="smc_kq2", color="brass")))
    return out


def gas_panel_ports():
    """Named connection points in the panel frame (for hoses leaving the panel): bulkhead backs (w < 0)."""
    g = GP
    return {nm: (uu, g["outlet_v"], -g["t"] - (KQ2E06["L"] - g["t"]) / 2) for nm, uu in zip(GP_OUT, g["outlets_u"])}


def carrier_lines(M, T=None):
    """The three carrier lines, panel to feeders, in final world mm (both variants: the panel stays in the rack
    variant and the floor parts land where they are in the baseline). Returns [(bulkhead, target, points)]."""
    T = panel_T() if T is None else T
    g, L = GP, LAY
    ports = dict(zip(GP_OUT, g["outlets_u"]))
    yb, zl, R = L["carrier_y"], L["carrier_z"], L["carrier_r"]
    w_in = -(KQ2E06["L"] - g["t"]) / 2 + 8.0                  # tube end 8 mm inside the union's back end
    out = []
    for bulk, target, xl, zk in L["carrier"]:
        p0 = to_world(T, (ports[bulk], g["outlet_v"], w_in))
        pts = [p0, (p0[0], yb, p0[2]), (p0[0], yb, zk), (xl, yb, zk), (xl, yb, zl)]
        if target.startswith("Powder feeder"):
            cb = [c for c in L["cab"] if c["name"] == target][0]
            x_face = cb["xy"][0] - CAB["d"] / 2                 # back face (yaw 0)
            pts += [(xl, cb["xy"][1], zl), (x_face - 2.0, cb["xy"][1], CAB["gas_in_z"])]
        else:
            gp = wf_ports((L["wf_origin"][0], L["wf_origin"][1], L["wf_stand"][4]))["gas"]
            yr, zt = L["carrier_rise_y"], L["carrier_top_z"]
            pts += [(xl, yr, zl), (xl, yr, zt), (gp[0], gp[1], zt), tuple(gp)]
        path, probs = M.fillet_path([np.asarray(p, float) for p in pts], R)
        assert not probs, f"carrier line {bulk}: corners {probs} do not fit R {R}"
        out.append((bulk, target, path))
    return out


def gas_panel_parts(M, T, state=6, name="Gas panel"):
    """Gas panel parts placed by the 4x4 matrix T (panel frame -> world), and the carrier lines to the feeders."""
    P = []
    for lab, shp, kw in gas_panel_local():
        kw = dict(kw)
        col = COLF.get(kw.pop("color"), "#999999")
        P.append(M.Part(f"{name}: {lab}", "gas", col, state, place(shp, T), **kw))
    for bulk, target, pts in carrier_lines(M, T):
        P.append(M.Part(f"{name}: {bulk} line to {target} (6 x 4 PU)", "gas", COLF["gas"], state, None,
                        mesh=M.tube_mesh(pts, 3.0), mass=round(polyline_length(pts) * 2.6e-5, 3), grade="B",
                        src="smc_tu"))
    return resolve_src(P)


# ------------------------------------------------------------------------------------------------ bought disc feeder
# Class proxy for BOM H03 until the NTO listing is read: Raycham RC-PGF-S, a single-hopper touch-screen disc feeder
# (maker's page: 35 x 45 x 100 cm, 3 L hopper, 10 x 0.8 mm groove; grade B), its stack scaled from the maker's photo
# at 2.01 mm/px (C). The NTO unit itself is D. Local frame: x toward the front (touch screen), y to its left, z up,
# origin at the footprint center on the floor.
CAB = {"w": 351.0, "d": 450.0, "h": 1000.0, "body_h": 526.0, "caster_h": 75.0, "bevel": 20.0,
       "disc_housing": (93.5, 48.0), "neck": (60.0, 72.0), "cap_lo": (78.5, 40.0), "tube": (64.0, 257.0),
       "cap_hi": (78.5, 32.0), "knob": (15.0, 24.0),
       "outlet_dz": 22.0, "outlet_len": 35.0, "screen": (180.0, 130.0, 8.0), "mass": 45.0,
       "hopper_l": 3.0, "groove": (10.0, 0.8), "rpm": (0.0, 10.0),
       "gas_in_z": 150.0, "gas_in_len": 8.0}     # carrier-gas inlet on the back face (estimate)


def cabinet_levels():
    c = CAB
    z = {"body1": c["body_h"]}
    z["disc1"] = z["body1"] + c["disc_housing"][1]
    z["neck1"] = z["disc1"] + c["neck"][1]
    z["caplo1"] = z["neck1"] + c["cap_lo"][1]
    z["tube1"] = z["caplo1"] + c["tube"][1]
    z["caphi1"] = z["tube1"] + c["cap_hi"][1]
    z["knob1"] = z["caphi1"] + c["knob"][1]
    z["outlet"] = z["disc1"] + c["outlet_dz"]
    return z


def cabinet_local(outlet_side=+1):
    """Shapes of one cabinet feeder in its local frame: [(label, shape, kw)], and the outlet point and direction."""
    c, z = CAB, cabinet_levels()
    d2, w2 = c["d"] / 2, c["w"] / 2
    out = []
    b = c["bevel"]
    prof = [(-d2, c["caster_h"]), (d2, c["caster_h"]), (d2, c["body_h"] - b), (d2 - b, c["body_h"]),
            (-d2 + b, c["body_h"]), (-d2, c["body_h"] - b)]
    body = cq.Workplane("XZ").polyline(prof).close().extrude(c["w"]).val()
    bb = body.BoundingBox()
    body = body.translate(cq.Vector(0, -(bb.ymin + bb.ymax) / 2, 0))                 # top edges beveled (photo)
    out.append(("cabinet (touch screen, PLC, disc drive)", body, dict(color="feeder", mass=c["mass"] - 6.0)))
    cw = [_cylz(sx * (d2 - 45), sy * (w2 - 45), 0, c["caster_h"], 30.0) for sx in (-1, 1) for sy in (-1, 1)]
    out.append(("casters (4)", _fuse(*cw), dict(color="black", mass=2.0)))
    sw, sh, st = c["screen"]
    out.append(("touch screen (7 in. class, estimate)", _box(d2, d2 + st, -sw / 2, sw / 2, c["body_h"] - 60 - sh,
                                                             c["body_h"] - 60), dict(color="black", mass=0.6)))
    hd = [_box(-60, 60, min(sy * w2, sy * (w2 + 25)), max(sy * w2, sy * (w2 + 25)), c["body_h"] - 90,
               c["body_h"] - 70) for sy in (-1, 1)]
    out.append(("side handles (2, estimate)", _fuse(*hd), dict(color="steel", mass=0.4)))
    stack = _fuse(_cylz(0, 0, z["body1"], z["disc1"], c["disc_housing"][0]),
                  _cylz(0, 0, z["disc1"], z["neck1"], c["neck"][0]),
                  _cylz(0, 0, z["neck1"], z["caplo1"], c["cap_lo"][0]),
                  _cylz(0, 0, z["tube1"], z["caphi1"], c["cap_hi"][0]),
                  _cylz(0, 0, z["caphi1"], z["knob1"], c["knob"][0]))
    out.append(("disc housing, neck and hopper caps", stack, dict(color="feeder_dark", mass=2.5)))
    out.append((f"hopper tube ({c['hopper_l']:.0f} L, clear)", _cylz(0, 0, z["caplo1"], z["tube1"], c["tube"][0]),
                dict(color="acrylic", mass=0.9)))
    gi = _cyl((-d2 - c["gas_in_len"], 0.0, c["gas_in_z"]), (1, 0, 0), 5.5, c["gas_in_len"] + 1.0).cut(
        _cyl((-d2 - c["gas_in_len"] - 1.0, 0.0, c["gas_in_z"]), (1, 0, 0), 3.0, c["gas_in_len"] + 3.0))
    out.append(("carrier-gas inlet fitting (6 mm, estimate)", gi, dict(color="brass", mass=0.03)))
    s = outlet_side
    n0 = np.array([0.0, s * c["neck"][0] - s * 2.0, z["outlet"]])
    dn = np.array([0.0, s * math.cos(math.radians(45)), math.sin(math.radians(45))])
    fit = _cyl(tuple(n0), tuple(dn), 6.0, c["outlet_len"] + 2.0).cut(
        _cyl(tuple(n0 + dn * 3), tuple(dn), 3.0, c["outlet_len"] + 2.0))
    out.append(("powder outlet fitting (compression, 6 mm)", fit, dict(color="brass", mass=0.05)))
    return out, n0 + dn * (c["outlet_len"] + 2.0), dn


def place_local(shape, origin, yaw_deg):
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), yaw_deg).translate(cq.Vector(*origin))


def rot_z(v, yaw_deg):
    c, s = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]])


# ------------------------------------------------------------------------------------------------ layout
# All world mm, baseline frame (origin at the frame's front-left floor corner). The feeders stand on the floor at the
# machine's right side: a 1 m cabinet cannot sit on the old Z 1450 shelf (its hopper lid would be near Z 2450). The
# weighing feeder has its own stand at the front-right, where small lots are loaded most often. The mixer hangs off
# the right top rail; the main hose leaves it up and over the rail to a clamp at the rail, then makes the S-span to
# the head. The gas panel is on the back face, near the chamber's back-wall diffusers and the cylinder.
LAY = {
    "cab": [{"name": "Powder feeder 1", "xy": (1285.0, 190.5), "yaw": 0.0, "outlet": +1},
            {"name": "Powder feeder 2", "xy": (1285.0, 641.5), "yaw": 0.0, "outlet": -1}],
    "wf_stand": (1140.0, 1560.0, -340.0, -40.0, 750.0),     # x0, x1, y0, y1, top
    "wf_origin": (1412.0, -190.0),                          # weighing feeder pad center on the stand
    "mixer": (1110.0, 425.0, 1400.0, 70.0, 25.0),           # x, y, body bottom z, body height, body radius
    "mixer_inlets": 5, "mixer_inlet_r": 14.0,
    "inlet_of": {"Powder feeder 1": 4, "Weighing feeder": 3, "Powder feeder 2": 1},   # inlets 0 and 2: spares
    "clamp": (1000.0, 425.0, 1620.0),                       # main hose clamp on the right top rail
    "bend_r": 110.0,                                        # main hose's fixed bend over the rail
    "hose_k": 500.0,                                        # S-span Hermite tangent length
    "panel_T": ((980.0, 893.0, 600.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0)),
    "panel_standoff": 40.0,
    "hose_r": 110.0, "hose_od": 6.0,
    # carrier lines, 6 x 4 PU (SMC TU0604, 15 mm minimum bend radius): from the panel's bulkhead backs through the
    # 40 mm gap behind the panel (Y 861), down the back-right corner outside the frame, then along the right side at
    # Z 150 (clipped to the frame, clips not drawn) to each feeder. (bulkhead, target, lane X, level Z behind the panel)
    "carrier": [("carrier 2", "Powder feeder 2", 1039.0, 1056.0),
                ("carrier 1", "Powder feeder 1", 1027.0, 1044.0),
                ("carrier 3 (weighing feeder)", "Weighing feeder", 1015.0, 1032.0)],
    "carrier_y": 861.0, "carrier_z": 150.0, "carrier_r": 15.0, "carrier_rise_y": -20.0, "carrier_top_z": 1030.0,
}


def floor_dz(M):
    """Floor-standing parts are pre-raised in the rack variant, which lowers everything not in RACK_KEEP."""
    return M.RACK_DZ if getattr(M, "VARIANT", "baseline") == "rack" else 0.0


def mixer_inlets():
    x, y, z0, h, r = LAY["mixer"]
    n, ri = LAY["mixer_inlets"], LAY["mixer_inlet_r"]
    return [np.array([x + ri * math.cos(2 * math.pi * k / n), y + ri * math.sin(2 * math.pi * k / n), z0 - 20.0])
            for k in range(n)]


def main_hose_fixed(M):
    """Mixer outlet up, a fixed bend over the right top rail, to the clamp."""
    x, y, z0, h, r = LAY["mixer"]
    cx, cy, cz = LAY["clamp"]
    R = LAY["bend_r"]
    top = np.array([x, y, z0 + h + 20.0])
    pts, probs = M.fillet_path([top, np.array([x, y, cz]), np.array([cx, cy, cz])], R)
    return pts, probs


def gland_end(M, z=0.0):
    """End of the plate gland's elbow, where the main hose meets the head, and the hose's direction there.
    When the model has the coaxial head's module (coaxial_head.py, issue 516, PR 531) as M.CH, this uses its gland
    (offset, riser and outlet angle), so the merged model needs no edit here; else the envelope gland's elbow."""
    h = M.head_z(z)
    CH = getattr(M, "CH", None)
    if CH is not None and hasattr(CH, "V"):
        gx, gy = CH.V("gland_xy")
        ga = math.radians(CH.V("gland_dir"))
        p1 = np.array([M.V("head_x") + gx + 30 * math.cos(ga), M.V("head_y") + gy + 30 * math.sin(ga),
                       h["plate0"] + CH.V("gland_riser") + 8])
        return p1, np.array([-math.cos(ga), -math.sin(ga), 0.0])
    return np.array([M.V("head_x") + 115, M.V("head_y"), h["plate0"] + 38]), np.array([-1.0, 0.0, 0.0])


def main_hose_span(M, z=0.0):
    cx, cy, cz = LAY["clamp"]
    p1, d1 = gland_end(M, z)
    K = LAY["hose_k"]
    return M.hermite(np.array([cx, cy, cz]), (-K, 0, 0), p1, tuple(K * d1), 160)


def main_hose_route(M, z=0.0):
    fixed, _ = main_hose_fixed(M)
    span = main_hose_span(M, z)
    return np.vstack([fixed[:-1], span])


def feed_hoses(M, dz=0.0):
    """Hoses from each feeder's outlet to a mixer inlet: list of (label, points). dz pre-raises the floor end."""
    ins = mixer_inlets()
    out = []
    for k, cb in enumerate(LAY["cab"]):
        _, p_out, d_out = cabinet_local(cb["outlet"])
        p0 = rot_z(p_out, cb["yaw"]) + np.array([cb["xy"][0], cb["xy"][1], dz])
        t0 = rot_z(d_out, cb["yaw"])
        pin = ins[LAY["inlet_of"][cb["name"]]]
        out.append((f"{cb['name']} hose to the mixer", M.hermite(p0, t0 * 500.0, pin, (0, 0, 700.0), 120)))
    ports = wf_ports((LAY["wf_origin"][0], LAY["wf_origin"][1], LAY["wf_stand"][4] + dz))
    p0, pin = ports["powder"], ins[LAY["inlet_of"]["Weighing feeder"]]
    zc = (p0[2] + pin[2]) / 2.0                     # two 90 deg bends need 2 R of rise (rack variant: 250 mm)
    pts, _ = M.fillet_path([p0, np.array([p0[0], p0[1], zc]), np.array([pin[0], pin[1], zc]), pin], LAY["hose_r"])
    out.append(("Weighing feeder hose to the mixer", pts))
    return out


def panel_T():
    return frame_matrix(*[np.array(v, float) for v in LAY["panel_T"]])


def mixer_shapes():
    """The 5-into-1 mixer (designed here: a machined aluminum body, inlets from below on a 14 mm circle, outlet on
    top, compression fittings for 6 mm tube), its rail bracket, and the main hose's clamp on the right top rail."""
    x, y, z0, h, r = LAY["mixer"]
    body = _cylz(x, y, z0, z0 + h, r)
    top = np.array([x, y, z0 + h])
    for p in mixer_inlets():
        a = np.array([p[0], p[1], z0])
        d = top - a
        body = body.cut(_cyl(tuple(a - d / np.linalg.norm(d) * 2), tuple(d), 2.0, float(np.linalg.norm(d)) + 4))
    fits = [_cylz(p[0], p[1], z0 - 20.0, z0, 5.5).cut(_cylz(p[0], p[1], z0 - 21.0, z0 + 1, 3.0))
            for p in mixer_inlets()]
    fits.append(_cylz(x, y, z0 + h, z0 + h + 20.0, 5.5).cut(_cylz(x, y, z0 + h - 1, z0 + h + 21, 3.0)))
    used = set(LAY["inlet_of"].values())
    plugs = [_cylz(p[0], p[1], z0 - 18.0, z0 - 2.0, 3.0) for k, p in enumerate(mixer_inlets()) if k not in used]
    brk = _box(1000.0, 1006.0, y - 25, y + 25, z0 + 20, 1600.0).fuse(
        _box(1006.0, x - r, y - 12, y + 12, z0 + 20, z0 + 40))
    cx, cy, cz = LAY["clamp"]
    clamp = _box(cx - 32, cx - 2, cy - 15, cy + 15, 1600.0, 1606.0).fuse(
        _box(cx - 20, cx - 8, cy - 4, cy + 4, 1606.0, cz - 5.9)).fuse(
        _cyl((cx - 20, cy, cz), (1, 0, 0), 6.0, 12.0).cut(_cyl((cx - 21, cy, cz), (1, 0, 0), 3.6, 14.0)))
    return body, _fuse(*fits), _fuse(*plugs), brk, clamp


def wf_stand():
    x0, x1, y0, y1, zt = LAY["wf_stand"]
    legs = [_box(xx, xx + 30, yy, yy + 30, 0, zt - 6) for xx in (x0 + 10, x1 - 40) for yy in (y0 + 10, y1 - 40)]
    shelf = _box(x0 + 10, x1 - 10, y0 + 10, y1 - 10, 150, 156)
    return _fuse(_box(x0, x1, y0, y1, zt - 6, zt), shelf, *legs)


def feeder_parts(M):
    """This subsystem's state-5 parts: floor feeders, weighing feeder and its stand, hoses, mixer, clamp, main hose."""
    dz = floor_dz(M)
    P = []
    for cb in LAY["cab"]:
        shapes, _, _ = cabinet_local(cb["outlet"])
        groups = {"cabinet": [], "stack": [], "outlet": []}
        mass = {"cabinet": 0.0, "stack": 0.0, "outlet": 0.0}
        for lab, s, kw in shapes:
            g = "outlet" if "outlet" in lab else ("stack" if ("hopper" in lab or "disc housing" in lab) else "cabinet")
            groups[g].append(s)
            mass[g] += kw.get("mass", 0.0)
        o = (cb["xy"][0], cb["xy"][1], dz)
        note = ("BOM H03 is the NTO feeder (Alibaba, behind a captcha from the runner and the Pi, 2026-12-17): grade "
                "D. Outline from the class proxy Raycham RC-PGF-S (35 x 45 x 100 cm, maker's page) and its photo")
        P.append(M.Part(f"{cb['name']}: cabinet on casters (touch screen, PLC; NTO class proxy)", "feed",
                        COLF["feeder"], 5, place_local(_fuse(*groups["cabinet"]), o, cb["yaw"]), mass=mass["cabinet"],
                        grade="D", src="raycham_pgf", note=note))
        P.append(M.Part(f"{cb['name']}: disc housing and 3 L hopper (NTO class proxy)", "feed", COLF["acrylic"], 5,
                        place_local(_fuse(*groups["stack"]), o, cb["yaw"]), mass=mass["stack"], grade="D",
                        src="raycham_pgf", note=note))
        P.append(M.Part(f"{cb['name']}: powder outlet fitting", "feed", COLF["brass"], 5,
                        place_local(_fuse(*groups["outlet"]), o, cb["yaw"]), mass=mass["outlet"], grade="D",
                        src="raycham_pgf", note="side and height scaled from the class photo (C for the proxy)"))
    P.append(M.Part("Weighing feeder stand (welded steel table)", "feed", COLF["stand"], 5,
                    wf_stand().translate(cq.Vector(0, 0, dz)), material="steel", grade="M", src="fg"))
    wps, info = weighing_feeder(M, (LAY["wf_origin"][0], LAY["wf_origin"][1], LAY["wf_stand"][4] + dz), 5)
    P += wps
    for lab, pts in feed_hoses(M, dz):
        P.append(M.Part(lab + " (antistatic 6 x 4 PU)", "feed", COLF["hose"], 5, None, mesh=M.tube_mesh(pts, 3.0),
                        mass=round(polyline_length(pts) * 2.6e-5, 3), grade="B", src="smc_tau"))
    body, fits, plugs, brk, clamp = mixer_shapes()
    P.append(M.Part("Y mixer (5 into 1, machined aluminum)", "feed", "#2e7d4f", 5, body, material="al", grade="M",
                    src="fg"))
    P.append(M.Part("Y mixer fittings (6, compression, 6 mm) and 2 plugs", "feed", COLF["brass"], 5,
                    _fuse(fits, plugs), mass=0.12, grade="M", src="fg"))
    P.append(M.Part("Y mixer bracket (on the right top rail)", "feed", COLF["steel"], 5, brk, material="steel",
                    grade="M", src="fg"))
    P.append(M.Part("Main powder hose clamp (on the right top rail)", "feed", COLF["steel"], 5, clamp,
                    material="steel", grade="M", src="fg"))
    P.append(M.Part("Main powder hose (mixer to head, antistatic 6 x 4)", "feed", COLF["hose"], 5, None,
                    group="flexz", mesh=M.tube_mesh(main_hose_route(M, 0.0), 3.0), mass=0.03, grade="B",
                    src="smc_tau"))
    return resolve_src(P)


# Designed contacts of this subsystem, matched by substring like checks.JOINTS (checks.py appends these).
JOINTS_FG = [
    ("disc housing and 3 L hopper", "powder outlet fitting", "outlet fitting threaded into the neck"),
    ("hose to the mixer", "powder outlet fitting", "hose in the feeder's outlet fitting"),
    ("hose to the mixer", "Y mixer fittings", "hose in its mixer fitting"),
    ("Y mixer fittings", "Y mixer (5", "fittings threaded into the body"),
    ("Y mixer (5", "Y mixer bracket", "mixer on its bracket"),
    ("Y mixer bracket", "Frame rails", "bracket bolted to the right top rail"),
    ("Main powder hose clamp", "Frame rails", "clamp bolted on the right top rail"),
    ("Main powder hose clamp", "Main powder hose (", "hose in its clamp"),
    ("Weighing feeder: compression fittings", "Weighing feeder: powder loop", "tube in its fitting"),
    ("Weighing feeder: compression fittings", "Weighing feeder: carrier-gas loop", "tube in its fitting"),
    ("Weighing feeder: compression fittings", "Weighing feeder: pickup tube", "tube in its fitting"),
    ("Weighing feeder: powder loop", "Weighing feeder hose to the mixer", "one hose: the loop continues past the clip"),
    ("Weighing feeder: P-clips", "Weighing feeder hose to the mixer", "hose in its clip"),
    ("Weighing feeder: P-clips", "Weighing feeder: powder loop", "hose in its clip"),
    ("Weighing feeder: P-clips", "Weighing feeder: carrier-gas loop", "hose in its clip"),
    ("Weighing feeder: stepper", "Weighing feeder: motor leads", "leads leave the motor"),
    ("Gas panel: standoffs", "Lower-bay side and back skins", "panel standoffs on the back skin"),
    (" line to ", "Gas panel: bulkhead unions", "line in its push-in union"),
    (" line to Powder feeder", "cabinet on casters", "line in the feeder's carrier-gas inlet"),
    (" line to Weighing feeder", "Weighing feeder: carrier-gas loop", "line continues as the feeder's gas loop"),
    (" line to Weighing feeder", "Weighing feeder: P-clips", "line in its clip"),
]


def powder_lines(M, z=0.0):
    """Every powder line with its points (world, baseline): the main hose at Z position z and the static lines."""
    out = [("Main powder hose (mixer to head)", main_hose_route(M, z))]
    out += feed_hoses(M, 0.0)
    _, info = weighing_feeder(M, (LAY["wf_origin"][0], LAY["wf_origin"][1], LAY["wf_stand"][4]), 5)
    out.append(("Weighing feeder powder loop (slack, weighed side)", info["loop_powder"]))
    return out


CARRIER_L_MIN = 5.0   # carrier argon per line (estimate; Metco Twin 150 allows up to 16 NLPM, Raycham 1-20 L/min)


def powder_line_report(M):
    rows = []
    for z in (0.0, 100.0, 200.0):
        pts = main_hose_route(M, z)
        rows.append(_line_row(M, f"Main powder hose, mixer to gland (z = {z:.0f})", pts))
    for lab, pts in feed_hoses(M, floor_dz(M)):          # the rack variant's floor-to-rail lines are 150 mm shorter
        rows.append(_line_row(M, lab, pts))
    _, info = weighing_feeder(M, (LAY["wf_origin"][0], LAY["wf_origin"][1], LAY["wf_stand"][4]), 5)
    rows.append(_line_row(M, "Weighing feeder powder loop (slack, inside the feeder)", info["loop_powder"]))
    return rows


def _line_row(M, name, pts):
    r = float(np.min(M.radii_along(pts)))
    L = polyline_length(pts)
    idm = LAY["hose_od"] - 2.0
    return {"line": name, "min_radius_mm": round(r, 1), "length_mm": round(L), "rise_mm": round(rise(pts)[0]),
            "gas_m_s": round(FL.line_speed(CARRIER_L_MIN, idm), 2),
            "transit_s": round(FL.transit_s(L, CARRIER_L_MIN, idm), 2), "ok_100": r >= 100.0}
