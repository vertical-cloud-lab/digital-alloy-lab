"""CuDED-1 coaxial head subsystem, drawn from real sources (issue 516, CAD fidelity 2 of 6).

The bought head is the Edinburgh (Nanjing) Opto-Electronic coaxial cladding head CL100 / FL200 with a QBH receiver:
QBH receiver, collimator, beam-splitter cube carrying the back mounting plate, focusing module, protective-window
block with its centering ring, slotted nozzle holder and the water-cooled copper 4-jet nozzle with its powder,
water and gas ports. Its outline comes from the maker's dimensioned drawing (printed numbers are grade B, the
rest is scaled from it, grade C). The QBH plug on the fiber is Coherent's (formerly Optoskand) QBH datasheet (B).

Around it, this file designs (grade M):
- a remote-center tilt mount: an adapter plate on the head's 4 x M6 back plate, clamped through four arc slots in a
  fixed bracket on the Z arm. The arcs are centered on the powder focus, so tilting 0-6 degrees (index holes at 0,
  3, 4.5 and 6) moves neither the spot nor the stand-off (US 5,961,858 tilts its head about the focal point the
  same way);
- a return-photodiode boss on the beam splitter's side port, where the maker's optional CCD camera would go (the
  safety study's "pick-off at the beam splitter");
- the seal plate (the bellows' top flange), a molded silicone boot from the plate to a collar on the focusing
  module (it takes the tilt), the bellows' lower flange and a deeper seat collar;
- the fabric bellows itself, built to PEI's published fold formula (grade C: the maker's construction rule, our
  size).

Head frame: origin at the nozzle tip's center, s (= z) up the beam axis, +y toward the mounting plate (world +Y,
the machine's back), +x = world +X; the splitter's side port faces -x. `Placement` puts the frame in the world:
the tip at (hx, hy, tip_z) when vertical, then tilted by `tilt` degrees about a world-Y line through the powder
focus (14 mm below the tip). A positive tilt moves the head's top toward +X.

`model.py` calls `head_assembly()` from `head_parts()` and wraps each record in its own `Part`, so this file never
imports `model`. Every dimension is in DIM with its source key (SRC) or the label "estimate"; vendor files are never
committed (VENDOR lists their URLs and sha256).

Run:  python custom-ded/cad/coaxial_head.py        # builds the head alone, prints each part's extent and the checks
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np

READ = "read 2026-12-17"

# ------------------------------------------------------------------------------------------------ sources
SRC = {
    "estimate": "estimate",
    "model": "this model (computed)",
    "eoe": "https://njedboe.en.made-in-china.com/product/vpQURoYrBnYR/China-12000W-High-Power-Coaxial-Laser-Cladding-"
           "Head-with-Qbh-Interface-Internal-Water-Cooling.html (Edinburgh OE CL100/FL200, QBH, 900-1100 nm, "
           "<= 12 kW, clear aperture D50.8; " + READ + ")",
    "eoe_dwg": "Edinburgh OE CL100 outline drawing, printed dimension (listing vpQURoYrBnYR, image 3; " + READ + ")",
    "eoe_scaled": "Edinburgh OE CL100 outline drawing, scaled at 0.913 px/mm from its printed 174, 100, 120, 80 and "
                  "619 (+-2 mm; listing vpQURoYrBnYR, image 3; " + READ + ")",
    "eoe_photo": "Edinburgh OE CL100 photo (listing vpQURoYrBnYR, image 4), scaled from the drawing's 80 mm nozzle "
                 "flange (" + READ + ")",
    "gs_nozzle": "https://www.greenstone-tech.com/machinery-equipment/four-jet-coaxial-laser-cladding-nozzle/ "
                 "(Greenstone GSTN-C46K 4-jet nozzle: light aperture 7.5, jet inserts 1.2/1.5, powder focus 16-18, "
                 "water >= 2 L/min, 1.25 kg; " + READ + ")",
    "aurora": "https://auroralaser.en.made-in-china.com/product/hNZTzbeMwFGB/China-Laser-Cladding-Head-for-Laser-"
              "Cladding-Machine.html (Nanjing Aurora 4-jet nozzle: powder focal length 13-16, spot 1.5-2.0, outlet 8; "
              + READ + ")",
    "yc52": "https://www.precitec.com/laser-welding/products/additive-manufacturing/variocladder-yc52/ (Precitec "
            "YC52: 4-jet working distance 12-14, min powder focus 2 mm; protective glass 50 x 2 on Precitec's shop; "
            + READ + ")",
    "gs_head": "https://www.greenstone-tech.com/machinery-equipment/straight-laser-cladding-head/ (Greenstone "
               "GLAM-SLV straight head with splitter: 200 x 102 x 364 mm, 5 kg; " + READ + ")",
    "qbh": "https://www.coherent.com/media/resources/datasheet/components-and-accessories/qbh-fiber-optic-cable-"
           "1030-1090nm-ds.pdf (QBH plug: body 22, water block 51.9-69.4 behind the fiber end plane, 38 across, "
           "42.9 envelope, rear end 157.9 behind; 0.3 kg; " + READ + ")",
    "qbh_rx": "https://www.coherent.com/resources/datasheet/components-and-accessories/fiber-cable-receivers-ds.pdf "
              "(QBH receivers: rear 49.2 behind the fiber end plane; " + READ + ")",
    "pei": "https://souzimport.ru/upload/files/7-Round_bellows_2016_En.pdf (PEI round bellows, catalog p. 49: sewn "
           "fold opening AP = (OD - ID - 6) / 2 x 1.2, folds NP = open length / AP + 1; mirror of PEI's catalog; "
           + READ + ")",
    "hamamatsu": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/"
                 "g12180_series_kird1121e.pdf (G12180-010A InGaAs PIN, TO-18, flange 5.4, about 0.6 A/W at "
                 "1,064-1,080 nm; " + READ + ")",
    "patent": "https://patents.google.com/patent/US5961858 (tilts the laser head about its focal point; " + READ + ")",
    "safety": "custom-ded/safety/README.md (3-6 degree head tilt; a return photodiode at the beam splitter)",
}

# Vendor files read for this subsystem (never committed). (title, url, {file: sha256}, note)
VENDOR = [
    ("Edinburgh OE coaxial cladding head CL100, outline drawing (listing image 3)",
     "https://image.made-in-china.com/2f0j00JPqBIQeFfOrU/12000W-High-Power-Coaxial-Laser-Cladding-Head-with-Qbh-"
     "Interface-Internal-Water-Cooling.webp",
     {"edinburgh-oe_coax-cladding-head-CL100_outline-drawing_img3.webp":
      "81c5dd25b88e911ef5b3b377b57acd8282b85eecfd259c6c701f4c413b1f6d6b"},
     "Read 2026-12-17 from the listing (no login). Printed: 619 tall (QBH receiver top to nozzle tip), 174 wide "
     "with the camera, body 100, depth 116 including the 16 mm mounting plate, 4 x 6.5 through holes with 11 x 7.5 "
     "counterbores on 120 x 80, lower hole row 329.09 above the tip, working distance 0-15. The rest is scaled at "
     "0.913 px/mm (+-2 mm)."),
    ("Edinburgh OE coaxial cladding head CL100, outline drawing and photo (listing image 5)",
     "https://image.made-in-china.com/2f0j00OLbvPWedkFrU/12000W-High-Power-Coaxial-Laser-Cladding-Head-with-Qbh-"
     "Interface-Internal-Water-Cooling.webp",
     {"edinburgh-oe_coax-cladding-head-CL100_outline-drawing-and-photo_img5.webp":
      "530b78388b3ae20dea933cbe7f7461b2f7093e56dfc78b58c5828cad6f75021e"},
     "Read 2026-12-17. The same drawing beside a photo."),
    ("Edinburgh OE coaxial cladding head CL100, photo (listing image 4)",
     "https://image.made-in-china.com/2f0j00ODbvIFMgryrG/12000W-High-Power-Coaxial-Laser-Cladding-Head-with-Qbh-"
     "Interface-Internal-Water-Cooling.webp",
     {"edinburgh-oe_coax-cladding-head-CL100_photo_img4.webp":
      "7cea0332609456186f6cfba43fc0a6033439e9500b3b5b5fd6664c00f082280e"},
     "Read 2026-12-17. Shows the copper nozzle's inclined inlet stubs on its flange, the slotted holder, the "
     "centering ring's thumb screws and the window block's two push-in fittings."),
    ("Edinburgh OE listing page (specification table)",
     "https://njedboe.en.made-in-china.com/product/vpQURoYrBnYR/China-12000W-High-Power-Coaxial-Laser-Cladding-Head-"
     "with-Qbh-Interface-Internal-Water-Cooling.html",
     {"mic_edinburgh_12kW-coax-cladding-head_vpQURoYrBnYR.html":
      "62e1d29271b10499847c0e0a883312c7c4e0902f5e0ffe2ba3e35043947bc224"},
     "Read 2026-12-17: QBH, 900-1100 nm, up to 12 kW, clear aperture D50.8, CL100 with FL200/300/500."),
    ("Greenstone GSTN-C46K 4-jet nozzle page (specification table)",
     "https://www.greenstone-tech.com/machinery-equipment/four-jet-coaxial-laser-cladding-nozzle/",
     {"greenstone_four-jet-coaxial-nozzle.html": "4b3af5f8db76cd60fd285f2bd50fe474ba63dcb141332ff9d0c34f68551884d8"},
     "Read 2026-12-17: 4 jets, light aperture 7.5, jet inserts 1.2 and 1.5, powder focus 16-18 mm, spot "
     "2.5-4.0 mm, 1.25 kg, up to 6 kW, cooling water >= 2 L/min. Used for the bore and jets, which the Edinburgh "
     "listing does not give."),
    ("Nanjing Aurora 4-jet cladding nozzle listing",
     "https://auroralaser.en.made-in-china.com/product/hNZTzbeMwFGB/China-Laser-Cladding-Head-for-Laser-Cladding-"
     "Machine.html",
     {"mic_aurora_cladding-nozzle_hNZTzbeMwFGB.html":
      "1de92032396ad962afa65c42c8e19eccfb5325128f5a180ae49164edee4e74ec"},
     "Read 2026-12-17: up to 5 kW, powder focal length 13-16 mm, powder spot 1.5-2.0 mm, outlet 8 mm, about 1 kg."),
    ("Greenstone straight cladding heads (GLAM-SL/SLV table)",
     "https://www.greenstone-tech.com/machinery-equipment/straight-laser-cladding-head/",
     {"greenstone_straight-laser-cladding-head.html":
      "dc83d196549e83cb3d5feff3d0db2c6d6e66afd5ebd83db4a0a3f5ee8056a784"},
     "Read 2026-12-17: straight head with beam splitter (SLV) 200 x 102 x 364 mm, 5 kg; QBH; CL 100-200; "
     "FL 200-300. Used for the head's mass."),
    ("Precitec YC52 product page and YC52 spare-parts list",
     "https://www.precitec.com/laser-welding/products/additive-manufacturing/variocladder-yc52/",
     {"precitec_variocladder-yc52.html": "aaa604d49dc950900c928a808dc10f6537259e3ee3cd7e325fc40793032ddc67",
      "precitec-shop_YC52-parts.html": "38ee9f5a15d47aae870c256379812171067d31878c2d86e07c2881c232099196"},
     "Read 2026-12-17: 4-jet working distance 12-14 mm, min powder focus 2 mm; protective glass 50 x 2 "
     "(P0251-1070-00001). Used only to bracket the stand-off and the window size."),
    ("Coherent QBH fiber cable datasheet (QBH plug outline)",
     "https://www.coherent.com/media/resources/datasheet/components-and-accessories/qbh-fiber-optic-cable-1030-"
     "1090nm-ds.pdf",
     {"coherent_qbh_fiber_cable_1030-1090nm_ds.pdf":
      "18e39efc6fed9d324cd06f85e603cdee5125506a110c51c4ed1c9ef15c105da1"},
     "Read 2026-12-17, p. 3: body 22, cable 13, water block 51.9-69.4 behind the fiber end plane (38 across, 42.9 "
     "envelope), rear end 157.9 behind, nose 16.1 ahead; 0.3 kg; water 2.0 L/min."),
    ("Coherent fiber cable receivers datasheet (QBH receiver interface)",
     "https://www.coherent.com/resources/datasheet/components-and-accessories/fiber-cable-receivers-ds.pdf",
     {"coherent_fiber_cable_receivers_ds.pdf": "9f9b81806e76da492c6db2d5c6610c14b3d4220007aa218a51338e5f0a854b97"},
     "Read 2026-12-17, p. 4: the receiver's rear face is 49.2 behind the fiber end plane. Used to seat the plug in "
     "the Edinburgh receiver."),
    ("PEI round bellows catalog pages (mirror)", "https://souzimport.ru/upload/files/7-Round_bellows_2016_En.pdf",
     {"pei_round_bellows_2016_en_mirror_souzimport.pdf":
      "406ec5e82462e9abaff7be3b8a4b6b2818a1c220bedfcc0fe3b2dc4d8ccb519e"},
     "Read 2026-12-17, p. 2 (catalog p. 49): closed length = folds x fold thickness; folds = open length / fold "
     "opening + 1; sewn fold opening = (OD - ID - 6) / 2 x 1.2. Fold thickness is on pages the mirror lacks."),
    ("Hamamatsu G12180 series datasheet",
     "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/"
     "g12180_series_kird1121e.pdf",
     {"hamamatsu_g12180_series_kird1121e.pdf": "56e5bc1bf52382b16f785cf7a7b5344642a11987b02aa526cf9188c15cceb562"},
     "Read 2026-12-17: G12180-010A, TO-18, 1 mm InGaAs, cap 4.7, flange 5.4, about 0.6 A/W at 1,064-1,080 nm. "
     "Sizes the photodiode holder in the boss."),
]

# (value, source key). All lengths in mm, angles in degrees. Head frame: s = height above the nozzle tip.
DIM = {
    # whole head (Edinburgh OE CL100 drawing)
    "L": (619.0, "eoe_dwg"), "W_body": (100.0, "eoe_dwg"), "D_total": (116.0, "eoe_dwg"),
    "mount_t": (16.0, "eoe_dwg"), "hole_d": (6.5, "eoe_dwg"), "cbore_d": (11.0, "eoe_dwg"),
    "cbore_t": (7.5, "eoe_dwg"), "hole_dx": (120.0, "eoe_dwg"), "hole_ds": (80.0, "eoe_dwg"),
    "hole_s0": (329.09, "eoe_dwg"), "wd_max": (15.0, "eoe_dwg"), "clear_ap": (50.8, "eoe"),
    "f_col": (100.0, "eoe"), "f_foc": (200.0, "eoe"), "mass": (5.0, "gs_head"),
    # modules, scaled from the drawing (s ranges are heights above the tip)
    "qbh_rx_d": (44.6, "eoe_scaled"), "qbh_rx_s0": (554.5, "eoe_scaled"), "qbh_cap_d": (38.0, "eoe_scaled"),
    "col_w": (85.0, "eoe_scaled"), "col_dp": (82.0, "eoe_scaled"), "col_s0": (439.0, "eoe_scaled"),
    "cube_s0": (295.5, "eoe_scaled"), "mnt_s0": (319.0, "eoe_scaled"), "mnt_s1": (419.5, "eoe_scaled"),
    "mnt_w": (140.0, "eoe_scaled"), "port_s": (368.0, "eoe_scaled"),
    "foc_w": (83.0, "eoe_scaled"), "foc_dp": (81.0, "eoe_scaled"), "foc_s0": (165.2, "eoe_scaled"),
    "trans_s0": (160.2, "eoe_scaled"), "trans_w": (76.0, "eoe_scaled"),
    "win_s0": (133.4, "eoe_scaled"), "win_w": (76.0, "eoe_scaled"), "win_dp": (69.0, "eoe_scaled"),
    "ring_s0": (119.2, "eoe_scaled"), "ring_d": (74.0, "eoe_scaled"), "knob_r": (61.0, "eoe_scaled"),
    "hold_s0": (71.0, "eoe_scaled"), "hold_d": (52.0, "eoe_scaled"),
    "neck_d": (44.0, "eoe_scaled"), "fl_s1": (48.5, "eoe_scaled"), "fl_s0": (39.5, "eoe_scaled"),
    "fl_d": (80.0, "eoe_scaled"), "cone_d0": (60.0, "eoe_scaled"), "tip_d": (16.0, "eoe_scaled"),
    # nozzle internals (not on the Edinburgh drawing): other makers' 4-jet nozzles
    "bore_d": (7.5, "gs_nozzle"), "jet_d": (1.5, "gs_nozzle"), "n_jets": (4, "gs_nozzle"),
    "jet_r_exit": (6.0, "estimate (between the 7.5 bore and the 16 tip face)"),
    "powder_focus": (14.0, "aurora (13-16) and yc52 (12-14): the middle of the 12-16 mm range"),
    "stub_d": (6.0, "eoe_photo"), "stub_l": (16.0, "eoe_photo"),
    "window": (37.0, "estimate (a D37 x 7 cover glass; the listing gives none, Precitec's YC52 takes 50 x 2)"),
    # QBH plug (Coherent; the receiver's rear face is 49.2 above the fiber end plane)
    "fep_below_rx_top": (49.2, "qbh_rx"), "plug_d": (22.0, "qbh"), "plug_rear": (157.9, "qbh"),
    "plug_blk0": (51.9, "qbh"), "plug_blk1": (69.4, "qbh"), "plug_blk_w": (38.0, "qbh"),
    "plug_blk_env": (42.9, "qbh"),
    # parts designed here (M)
    "tilt": (6.0, "safety (3-6 degrees); the export shows the mount at its 6 degree end"),
    "tilt_steps": ((0.0, 3.0, 4.5, 6.0), "this model (index holes)"),
    "adapter_t": (12.0, "estimate"), "bracket_t": (15.0, "estimate"),
    "plate_s0": (262.0, "this model (seal plate just below the cube, with room for the bracket's legs)"),
    "plate_t": (10.0, "estimate"), "plate_od": (310.0, "estimate (bellows OD 300 + rim)"),
    "plate_hole_r": (80.0, "this model (clears the focusing module from 0 to 6 degrees)"),
    "plate_hole_dx": (15.0, "this model (hole centered between the 0 and 6 degree axes)"),
    "boot_s": ((200.0, 212.0), "this model (boot collar on the focusing module)"),
    "boot_r": (64.0, "this model"), "boot_t": (3.0, "estimate (molded silicone)"),
    "gland_xy": ((15.0, -95.0), "this model (inside the bellows ID, outside the boot)"),
    "gland_riser": (120.0, "this model (the elbow clears the roof at Z = 0)"),
    "gland_dir": (30.0, "this model (elbow outlet 30 degrees toward +Y, so the main hose meets the hood's slot)"),
    "feed_az": (200.0, "this model (the water hose's bulkhead in the boot collar, clear of the thumb screws)"),
    "arm_s": (382.0, "model.py's Z arm height above the tip, kept so the Z carriage does not move"),
    "bel_folds": (7, "pei (open 260: AP = (300 - 220 - 6) / 2 x 1.2 = 44.4, NP = 260 / 44.4 + 1 = 6.9 -> 7)"),
    "bel_sp": (2.0, "estimate (fold thickness; PEI's material pages are not in the mirror)"),
}


def V(k):
    return DIM[k][0]


TILT_DEG = V("tilt")       # model.py exports and checks the head at this tilt; 0 is checked too (checks below)
PIVOT_S = -V("powder_focus")


# ------------------------------------------------------------------------------------------------ helpers
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cylz(cx, cy, z0, z1, r):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1))


def cyl(p, d, r, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d))


def cone(p, d, r1, r2, h):
    return cq.Solid.makeCone(r1, r2, h, cq.Vector(*p), cq.Vector(*d))


def ringz(cx, cy, z0, z1, ri, ro):
    return cylz(cx, cy, z0, z1, ro).cut(cylz(cx, cy, z0 - 1, z1 + 1, ri))


def fuse(*shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def revolve_z(profile, cx=0.0, cy=0.0):
    """Solid of revolution about the z axis through (cx, cy) from a closed (r, z) polyline."""
    wp = cq.Workplane("XZ").polyline([(r, z) for r, z in profile]).close()
    s = wp.revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return s.translate(cq.Vector(cx, cy, 0)) if (cx or cy) else s


def chamfer_box(x0, x1, y0, y1, z0, z1, c):
    """A box with its four vertical edges chamfered by c (the head's square modules have broken corners)."""
    b = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).edges("|Z").chamfer(c).val()
    return b.translate(cq.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def rot_y(v, deg):
    """Rotate a vector about +Y by deg (a positive angle turns +z toward +x)."""
    t = math.radians(deg)
    x, y, z = v
    return np.array([x * math.cos(t) + z * math.sin(t), y, -x * math.sin(t) + z * math.cos(t)])


class Placement:
    """Head frame -> world: translate the tip to (hx, hy, tip_z), then tilt by `tilt` degrees about a world-Y line
    through the pivot, which lies on the head axis `pivot_s` above the tip (negative: below it)."""

    def __init__(self, hx, hy, tip_z, tilt=0.0, pivot_s=PIVOT_S):
        self.hx, self.hy, self.tip_z, self.tilt, self.pivot_s = hx, hy, tip_z, tilt, pivot_s
        self.piv = np.array([hx, hy, tip_z + pivot_s])

    def pt(self, p):
        w = np.array([self.hx, self.hy, self.tip_z]) + np.asarray(p, float)
        return self.piv + rot_y(w - self.piv, self.tilt)

    def vec(self, d):
        return rot_y(np.asarray(d, float), self.tilt)

    def shape(self, s):
        s = s.translate(cq.Vector(self.hx, self.hy, self.tip_z))
        if self.tilt:
            p = cq.Vector(*self.piv)
            s = s.rotate(p, p + cq.Vector(0, 1, 0), self.tilt)
        return s

    def mesh(self, m):
        m = m.copy()
        m.apply_translation([self.hx, self.hy, self.tip_z])
        if self.tilt:
            t = math.radians(self.tilt)
            T = np.eye(4)
            T[:3, :3] = [[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]]
            T[:3, 3] = self.piv - T[:3, :3] @ self.piv
            m.apply_transform(T)
        return m


def tube_mesh(pts, radius, nseg=14):
    """Closed tube mesh along a polyline (the same construction as model.tube_mesh, kept here so this file does not
    import model)."""
    import trimesh
    pts = np.asarray(pts, float)
    keep = [0]
    for i in range(1, len(pts)):
        if np.linalg.norm(pts[i] - pts[keep[-1]]) > 0.5:
            keep.append(i)
    pts = pts[keep]
    tang = np.gradient(pts, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    ref = np.array([0, 0, 1.0]) if abs(tang[0][2]) < 0.9 else np.array([1.0, 0, 0])
    nrm = np.cross(tang[0], ref)
    nrm /= np.linalg.norm(nrm)
    frames = []
    for i, t in enumerate(tang):
        if i > 0:
            nrm = nrm - np.dot(nrm, t) * t
            nrm /= np.linalg.norm(nrm)
        frames.append((nrm.copy(), np.cross(t, nrm)))
    ang = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    verts = [p + radius * (math.cos(a) * n1 + math.sin(a) * n2) for p, (n1, n2) in zip(pts, frames) for a in ang]
    verts = np.array(verts)
    faces, m = [], len(pts)
    for i in range(m - 1):
        for j in range(nseg):
            a, b = i * nseg + j, i * nseg + (j + 1) % nseg
            faces += [[a, a + nseg, b], [b, a + nseg, b + nseg]]
    c0, c1 = len(verts), len(verts) + 1
    verts = np.vstack([verts, pts[0], pts[-1]])
    for j in range(nseg):
        faces.append([c0, j, (j + 1) % nseg])
        faces.append([c1, (m - 1) * nseg + (j + 1) % nseg, (m - 1) * nseg + j])
    mesh = trimesh.Trimesh(verts, np.array(faces), process=True)
    if mesh.volume < 0:
        mesh.invert()
    return mesh


def smooth_path(pts, R, ds=3.0):
    """Polyline with each corner replaced by an arc of radius R (as model.fillet_path)."""
    pts = [np.asarray(p, float) for p in pts]
    out, cur = [pts[0]], pts[0]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u = (b - a) / np.linalg.norm(b - a)
        v = (c - b) / np.linalg.norm(c - b)
        th = math.acos(float(np.clip(np.dot(u, v), -1, 1)))
        if th < 1e-6:
            continue
        t = R * math.tan(th / 2)
        p1 = b - u * t
        n = max(1, int(np.linalg.norm(p1 - cur) / ds))
        out += [cur + (p1 - cur) * k / n for k in range(1, n + 1)]
        nn = v - u * np.dot(u, v)
        nn /= np.linalg.norm(nn)
        ctr = p1 + nn * R
        k = max(2, int(math.ceil(R * th / ds)))
        out += [ctr - nn * R * math.cos(th * j / k) + u * R * math.sin(th * j / k) for j in range(1, k + 1)]
        cur = b + v * t
    n = max(1, int(np.linalg.norm(pts[-1] - cur) / ds))
    out += [cur + (pts[-1] - cur) * k / n for k in range(1, n + 1)]
    return np.array(out)


# ------------------------------------------------------------------------------------------------ the bought head
def jet_lines():
    """The four powder jets: (exit point on the tip face, unit direction toward the powder focus), head frame."""
    out = []
    f = np.array([0.0, 0.0, -V("powder_focus")])
    for k in range(V("n_jets")):
        a = math.radians(45 + 90 * k)
        e = np.array([V("jet_r_exit") * math.cos(a), V("jet_r_exit") * math.sin(a), 0.0])
        d = (f - e) / np.linalg.norm(f - e)
        out.append((e, d))
    return out


def stub_axes():
    """Inlet stubs on the nozzle flange: 4 powder (on the jet lines, 45 + 90k degrees) and 2 water (0 and 180
    degrees), each inclined outward like the jets. Returns [(kind, base point, unit axis)] in the head frame."""
    out = []
    s0 = V("fl_s1")
    for e, d in jet_lines():
        u = -d                                       # up and outward along the jet line
        t = (s0 - e[2]) / u[2]
        out.append(("powder", e + u * t, u))
    for a in (0.0, 180.0):
        r = 30.0
        u = np.array([math.cos(math.radians(a)) * math.sin(math.radians(25)), math.sin(math.radians(a)) *
                      math.sin(math.radians(25)), math.cos(math.radians(25))])
        out.append(("water", np.array([r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), s0]), u))
    return out


def nozzle_local():
    """Copper cone, flange and neck, with the light bore and the four powder channels cut (head frame)."""
    prof = [(V("tip_d") / 2, 0.0), (V("cone_d0") / 2, V("fl_s0")), (V("fl_d") / 2, V("fl_s0")),
            (V("fl_d") / 2, V("fl_s1")), (V("neck_d") / 2, V("fl_s1")), (V("neck_d") / 2, V("hold_s0")),
            (0.0, V("hold_s0")), (0.0, 0.0)]
    body = revolve_z(prof)
    # light bore: 7.5 at the tip, opening to 30 at the neck (the beam's cone plus margin, estimate)
    bore = revolve_z([(0.0, -1.0), (V("bore_d") / 2, -1.0), (V("bore_d") / 2, 0.5), (15.0, V("fl_s1")),
                      (17.0, V("hold_s0") + 1), (0.0, V("hold_s0") + 1)])
    body = body.cut(bore)
    for e, d in jet_lines():
        u = -d
        body = body.cut(cyl(tuple(e - u * 1.0), tuple(u), V("jet_d") / 2, 70.0))
    return body


def head_local():
    """The bought head's parts in the head frame: [(key, name, shape, color, mass, grade, src, note)]."""
    out = []
    w2 = V("W_body") / 2
    # nozzle
    noz = nozzle_local()
    out.append(("nozzle", "Water-cooled 4-jet nozzle (copper, Edinburgh OE)", noz, "#b87333", 0.9, "C",
                "eoe_scaled",
                "cone 60 -> 16 over 39.5, flange 80 x 9, neck 44 (scaled); bore 7.5 and 1.5 mm jets from gs_nozzle; "
                "jets aimed at the powder focus 14 below the tip (aurora, yc52)"))
    stubs = []
    for kind, p, u in stub_axes():
        tube = cyl(tuple(p - u * 4.0), tuple(u), V("stub_d") / 2, V("stub_l") + 4.0)
        stubs.append((kind, tube.cut(cyl(tuple(p - u * 5.0), tuple(u), 1.5, V("stub_l") + 6.0))))
    out.append(("pstubs", "Powder inlet stubs (4, on the nozzle flange)", fuse(*[t for k, t in stubs if k == "powder"]),
                "#9a9a9a", 0.04, "C", "eoe_photo", "6 mm stubs on the jet lines (estimate: their size from the photo)"))
    out.append(("wstubs", "Nozzle water stubs (2)", fuse(*[t for k, t in stubs if k == "water"]), "#8fb9d6", 0.03,
                "C", "eoe_photo", "in at -x from the head's water hose, out at +x (estimate)"))
    # holder, centering ring with four thumb screws, window block, transition
    hold = cylz(0, 0, V("hold_s0"), V("ring_s0"), V("hold_d") / 2)
    for k in range(8):                                  # the holder's slots (photo), 3 mm deep
        a = math.radians(22.5 + 45 * k)
        hold = hold.cut(box(-1.5, 1.5, V("hold_d") / 2 - 3, V("hold_d") / 2 + 1, V("hold_s0") + 8, V("ring_s0") - 8)
                        .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(a)))
    out.append(("holder", "Nozzle holder (slotted, Edinburgh OE)", hold, "#c9c9c9", 0.25, "C", "eoe_scaled",
                "52 x 48 (scaled)"))
    ring = cylz(0, 0, V("ring_s0"), V("win_s0"), V("ring_d") / 2)
    knobs = []
    for a in (0, 90, 180, 270):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        sc = ((V("ring_d") / 2 - 1) * d[0], (V("ring_d") / 2 - 1) * d[1], (V("ring_s0") + V("win_s0")) / 2)
        knobs.append(cyl(sc, d, 3.0, V("knob_r") - V("ring_d") / 2 - 9))
        kc = ((V("knob_r") - 10) * d[0], (V("knob_r") - 10) * d[1], sc[2])
        knobs.append(cyl(kc, d, 6.0, 10.0))
    win = chamfer_box(-V("win_w") / 2, V("win_w") / 2, -V("win_dp") / 2, V("win_dp") / 2, V("win_s0"),
                      V("trans_s0"), 6.0)
    drawer = box(-20, 20, -V("win_dp") / 2 - 8, -V("win_dp") / 2 + 1, V("win_s0") + 6, V("trans_s0") - 6)
    trans = chamfer_box(-V("trans_w") / 2, V("trans_w") / 2, -V("trans_w") / 2 + 2, V("trans_w") / 2 - 2,
                        V("trans_s0"), V("foc_s0"), 5.0)
    out.append(("window", "Protective window cartridge (centering ring and window drawer, Edinburgh OE)",
                fuse(ring, *knobs, win, drawer, trans), "#d4b25c", 0.6, "C", "eoe_scaled",
                "block 76 x 69 x 27, centering ring 74 with four thumb screws to r 61 (scaled); drawer pulls out "
                "toward the door (estimate); window " + f"D{V('window'):.0f}" + " (estimate)"))
    # gas push-in fittings on the window block: an elbow at +x (shielding gas) and a 45 degree one at the front
    sg = (V("win_s0") + V("trans_s0")) / 2
    f1 = fuse(cyl((V("win_w") / 2 - 1, 0, sg), (1, 0, 0), 5.0, 9.0), cylz(V("win_w") / 2 + 8, 0, sg - 5, sg + 14, 5.0))
    u45 = np.array([0, -math.sin(math.radians(45)), math.cos(math.radians(45))])
    f2 = cyl((12.0, -V("win_dp") / 2 + 1, sg - 4), tuple(u45), 5.0, 18.0)
    out.append(("gasfit", "Gas push-in fittings (2, window block)", fuse(f1, f2), "#3d6e9e", 0.04, "C", "eoe_photo",
                "6 mm push-in (estimate); shielding gas at +x, the window's cross-jet at the front (estimate)"))
    # focusing module and collimator (square, broken corners)
    out.append(("focus", "Focusing module (f 200, Edinburgh OE)",
                chamfer_box(-V("foc_w") / 2, V("foc_w") / 2, -V("foc_dp") / 2, V("foc_dp") / 2, V("foc_s0"),
                            V("cube_s0"), 6.0), "#e7e3da", 1.1, "C", "eoe_scaled", "83 x 81 x 130 (scaled); f 200 (eoe)"))
    out.append(("collim", "Collimator (f 100, Edinburgh OE)",
                chamfer_box(-V("col_w") / 2, V("col_w") / 2, -V("col_dp") / 2, V("col_dp") / 2, V("col_s0"),
                            V("qbh_rx_s0"), 6.0), "#e7e3da", 0.9, "C", "eoe_scaled", "85 x 82 x 115 (scaled); f 100 (eoe)"))
    # beam-splitter cube with the 16 mm back mounting plate (4 x 6.5 through, 11 x 7.5 counterbores on 120 x 80)
    cube = chamfer_box(-w2, w2, -w2, w2, V("cube_s0"), V("col_s0"), 4.0)
    mp = box(-V("mnt_w") / 2, V("mnt_w") / 2, w2, w2 + V("mount_t"), V("mnt_s0"), V("mnt_s1"))
    mp = cq.Workplane().add(mp).edges("|Y").fillet(10.0).val()
    cube = cube.fuse(mp)
    for hx_ in (-V("hole_dx") / 2, V("hole_dx") / 2):
        for hs in (V("hole_s0"), V("hole_s0") + V("hole_ds")):
            cube = cube.cut(cyl((hx_, w2 - 1, hs), (0, 1, 0), V("hole_d") / 2, V("mount_t") + 2))
            cube = cube.cut(cyl((hx_, w2 - 1, hs), (0, 1, 0), V("cbore_d") / 2, V("cbore_t") + 1))
    # the side port the maker's CCD would use: a 30 mm bore in the -x face, at the 45 degree mirror's height
    cube = cube.cut(cyl((-w2 - 1, 0, V("port_s")), (1, 0, 0), 15.0, 12.0))
    out.append(("cube", "Beam-splitter cube with back mounting plate (Edinburgh OE)", cube, "#e7e3da", 1.3, "B",
                "eoe_dwg", "body 100, plate 16 with 4 x 6.5 (11 x 7.5 c'bore) on 120 x 80, lower row 329.09 above the "
                "tip (printed); height and plate outline scaled"))
    # QBH receiver
    rx = cylz(0, 0, V("qbh_rx_s0"), V("L") - 12, V("qbh_rx_d") / 2).fuse(
        cylz(0, 0, V("L") - 12, V("L"), V("qbh_cap_d") / 2))
    out.append(("qbhrx", "QBH receiver (Edinburgh OE)", rx, "#a33a3a", 0.4, "C", "eoe_scaled",
                "44.6 body, 38 cap, 64.5 tall (scaled)"))
    # head water: fittings on the collimator's back corners and the hose down the -x side to the nozzle
    fit = []
    for xx in (-28.0, 28.0):
        fit.append(cyl((xx, V("col_dp") / 2 - 1, 535.0), (0, 1, 0), 5.0, 9.0))
        fit.append(cylz(xx, V("col_dp") / 2 + 8, 520.0, 541.0, 5.0))
    out.append(("waterfit", "Head water fittings (2, collimator)", fuse(*fit), "#3d6e9e", 0.03, "C", "eoe_dwg",
                "the drawing's side view shows the water fitting at the collimator's top back; 6 mm (estimate)"))
    return out


def head_water_hose_local():
    """The head's own water hose: from the collimator's back-left fitting, down outside the mounting plate's left
    ear, then along the -x side to the nozzle's -x water stub (route as in the drawing's two views)."""
    st = [s for s in stub_axes() if s[0] == "water" and s[1][0] < 0][0]
    end = st[1] + st[2] * (V("stub_l") - 6.0)
    fx, fy = feedthrough_xy()
    pts = [(-28.0, V("col_dp") / 2 + 8, 520.0), (-28.0, V("col_dp") / 2 + 8, 470.0), (-80.0, 58.0, 430.0),
           (-80.0, 58.0, 318.0), (-52.0, 12.0, 290.0), (fx, fy, 240.0), (fx, fy, 160.0), (-44.0, -8.0, 100.0),
           tuple(end + st[2] * 14.0), tuple(end)]
    return smooth_path(pts, 20.0)


def feedthrough_xy():
    """Where the head's water hose passes the boot collar (a bulkhead in the collar ring), head frame."""
    a = math.radians(V("feed_az"))
    return 54.0 * math.cos(a), 54.0 * math.sin(a)


def qbh_plug_local():
    """The QBH plug on the fiber, seated in the receiver: its fiber end plane 49.2 below the receiver's top."""
    fep = V("L") - V("fep_below_rx_top")
    body = cylz(0, 0, V("L") - 0.5, fep + V("plug_rear"), V("plug_d") / 2)
    blk = box(-V("plug_blk_w") / 2, V("plug_blk_w") / 2, -V("plug_blk_w") / 2, V("plug_blk_w") / 2,
              fep + V("plug_blk0"), fep + V("plug_blk1"))
    blk = blk.intersect(cylz(0, 0, fep + V("plug_blk0") - 1, fep + V("plug_blk1") + 1, V("plug_blk_env") / 2))
    fits = [cyl((s * V("plug_blk_w") / 2 - s * 1, 0, fep + 60.6), (s, 0, 0), 4.0, 9.0) for s in (-1, 1)]
    return fuse(body, blk, *fits), fep + V("plug_rear")


def photodiode_boss_local():
    """Return-photodiode boss on the splitter's side port: a 36 mm spigot into the port, a filter and TO-18 holder,
    and the signal connector (designed here; the diode is Hamamatsu's G12180-010A)."""
    x0 = -V("W_body") / 2
    s = V("port_s")
    spig = cyl((x0 + 10, 0, s), (-1, 0, 0), 14.8, 10.0)
    flange = cyl((x0, 0, s), (-1, 0, 0), 20.0, 8.0)
    tube = cyl((x0 - 8, 0, s), (-1, 0, 0), 12.5, 26.0)
    conn = cyl((x0 - 34, 0, s), (-1, 0, 0), 5.0, 12.0)
    body = fuse(spig, flange, tube, conn)
    return body.cut(cyl((x0 + 11, 0, s), (-1, 0, 0), 3.0, 46.0))


# ------------------------------------------------------------------------------------------------ the tilt mount
def tilt_xs(p, deg):
    """A head-frame point turned by the tilt about the powder focus (the frame's tilt pivot)."""
    q = np.asarray(p, float) - np.array([0, 0, PIVOT_S])
    return rot_y(q, deg) + np.array([0, 0, PIVOT_S])


ADAPT = {"x": (-88.0, 88.0), "s": (304.0, 434.0)}               # adapter plate outline (head frame), estimate
CLAMP_PTS = [(-76.0, 316.0), (76.0, 316.0), (-76.0, 422.0), (76.0, 422.0)]   # M8 clamp screws through the arcs
DOWEL_PTS = [(0.0, 312.0), (0.0, 426.0)]                         # 8 mm dowels into the index holes


def adapter_local():
    """Tilt adapter plate, bolted to the head's back plate (4 x M6 tapped on the head's 120 x 80) and clamped to
    the bracket by four M8 screws; two dowels set the angle. Head frame (it tilts with the head)."""
    y0 = V("W_body") / 2 + V("mount_t")
    t = V("adapter_t")
    p = box(ADAPT["x"][0], ADAPT["x"][1], y0, y0 + t, ADAPT["s"][0], ADAPT["s"][1])
    for hx_ in (-V("hole_dx") / 2, V("hole_dx") / 2):
        for hs in (V("hole_s0"), V("hole_s0") + V("hole_ds")):
            p = p.cut(cyl((hx_, y0 - 1, hs), (0, 1, 0), 2.5, t + 2))       # M6 tap drill
    for x, s in CLAMP_PTS:
        p = p.cut(cyl((x, y0 - 1, s), (0, 1, 0), 3.4, t + 2))              # M8 tap drill
    for x, s in DOWEL_PTS:
        p = p.cut(cyl((x, y0 - 1, s), (0, 1, 0), 4.0, t + 2))
    return p


def bracket_local():
    """Fixed tilt bracket (does not tilt): four arc slots for the clamp screws, centered on the powder focus, and
    index holes for the dowels at 0, 3, 4.5 and 6 degrees; two legs down to the seal plate. Head frame of the
    untilted head."""
    y0 = V("W_body") / 2 + V("mount_t") + V("adapter_t")
    t = V("bracket_t")
    x0, x1, s0, s1 = -100.0, 128.0, 294.0, 456.0
    b = box(x0, x1, y0, y0 + t, s0, s1)
    ps0 = V("plate_s0") + V("plate_t")
    for lx0, lx1 in ((x0, x0 + 32), (x1 - 32, x1)):
        b = b.fuse(box(lx0, lx1, y0, y0 + t, ps0, s0 + 1))
    steps = np.linspace(0.0, max(V("tilt_steps")), 13)
    for x, s in CLAMP_PTS:
        for a in steps:
            q = tilt_xs((x, 0, s), a)
            b = b.cut(cyl((q[0], y0 - 1, q[2]), (0, 1, 0), 4.5, t + 2))
    for x, s in DOWEL_PTS:
        for a in V("tilt_steps"):
            q = tilt_xs((x, 0, s), a)
            b = b.cut(cyl((q[0], y0 - 1, q[2]), (0, 1, 0), 4.0, t + 2))
    return b.clean()


# ------------------------------------------------------------------------------------------------ seal and bellows
def seal_plate(hx, hy, z0):
    """Bellows top flange / seal plate (level, moves with Z): the boot's hole, the powder gland's hole and the
    bracket legs' landing (world)."""
    t = V("plate_t")
    p = cylz(hx, hy, z0, z0 + t, V("plate_od") / 2)
    p = p.cut(cylz(hx + V("plate_hole_dx"), hy, z0 - 1, z0 + t + 1, V("plate_hole_r")))
    gx, gy = V("gland_xy")
    return p.cut(cylz(hx + gx, hy + gy, z0 - 1, z0 + t + 1, 6.0))


def boot(hx, hy, plate_z0, place):
    """Molded silicone boot from the seal plate's hole (level) down to the collar on the focusing module (tilted
    with the head): a lofted shell, drawn without its convolutions."""
    r_top, r_bot, t = V("plate_hole_r") + 2.0, V("boot_r") + 2.0, V("boot_t")
    c_top = np.array([hx + V("plate_hole_dx"), hy, plate_z0])
    c_bot = place.pt((0, 0, V("boot_s")[1] - 2.0))
    n_bot = place.vec((0, 0, 1))

    def wire(c, n, r):
        return cq.Wire.makeCircle(r, cq.Vector(*c), cq.Vector(*n))

    outer = cq.Solid.makeLoft([wire(c_bot, n_bot, r_bot), wire(c_top, (0, 0, 1), r_top)], True)
    inner = cq.Solid.makeLoft([wire(c_bot - n_bot * 1.0, n_bot, r_bot - t), wire(c_top + np.array([0, 0, 1.0]),
                                                                               (0, 0, 1), r_top - t)], True)
    return outer.cut(inner)


def boot_collar_local():
    s0, s1 = V("boot_s")[0], V("boot_s")[1]
    c = cylz(0, 0, s0, s1, V("boot_r"))
    c = c.cut(box(-V("foc_w") / 2, V("foc_w") / 2, -V("foc_dp") / 2, V("foc_dp") / 2, s0 - 1, s1 + 1))
    fx, fy = feedthrough_xy()
    return c.cut(cylz(fx, fy, s0 - 1, s1 + 1, 4.0))       # the water hose's bulkhead


def bellows_shell(cx, cy, z0, z1, ri, ro, n_folds, t=1.5, cuff=10.0):
    """Round fabric bellows between z0 and z1: n_folds pleats between ri and ro, a fabric shell t thick, and a plain
    cuff at each end (clamped on the flanges' spigots). A solid of revolution."""
    zz0, zz1 = z0 + cuff, z1 - cuff
    p = (zz1 - zz0) / n_folds
    fwd = [(ri, z0), (ri, zz0)]
    for k in range(n_folds):
        fwd += [(ro - t, zz0 + (k + 0.5) * p), (ri, zz0 + (k + 1) * p)]
    fwd += [(ri, z1)]
    back = [(r + t, z) for r, z in reversed(fwd)]
    prof = fwd + back
    clean = [prof[0]]
    for q in prof[1:]:
        if abs(q[0] - clean[-1][0]) > 1e-6 or abs(q[1] - clean[-1][1]) > 1e-6:
            clean.append(q)
    return revolve_z(clean, cx, cy)


def bellows_closed_length():
    """PEI: closed length = folds x fold thickness, plus the two cuffs."""
    return V("bel_folds") * V("bel_sp") + 2 * 10.0


# ------------------------------------------------------------------------------------------------ the assembly
def collar_depth(roof_top, tip_low, bel_min, bel_flange_t):
    """How deep the seat collar must sink so the compressed bellows (bel_min) ends at the seal plate at Z = 0."""
    return roof_top - (tip_low + V("plate_s0") - bel_min - bel_flange_t)


def placement(hx, hy, tip_z, tilt=None):
    return Placement(hx, hy, tip_z, TILT_DEG if tilt is None else tilt)


def qbh_top(hx, hy, tip_z, tilt=None):
    """World position of the QBH plug's top (where the fiber leaves it) and the plug's axis."""
    pl = placement(hx, hy, tip_z, tilt)
    top = V("L") - V("fep_below_rx_top") + V("plug_rear")
    return pl.pt((0, 0, top)), pl.vec((0, 0, 1))


def ports(hx, hy, tip_z, tilt=None):
    """World positions of the head's ports for the hoses that meet it (end of each stub, its axis)."""
    pl = placement(hx, hy, tip_z, tilt)
    out = {"powder": [], "water": []}
    for kind, p, u in stub_axes():
        out[kind].append((pl.pt(p + u * V("stub_l")), pl.vec(u)))
    return out


def head_assembly(hx, hy, h, D, z=0.0, state=4, tilt=None):
    """Records for model.Part: dict(name, sub, color, state, shape | mesh, group, mass, material, grade, src, note).
    h is model.head_z(z) (tip, plate0, ...), D is model.D (bellows seat and flange)."""
    pl = placement(hx, hy, h["tip"], tilt)
    recs = []

    def rec(name, shape=None, mesh=None, color="#c8a04a", group="z", mass=None, material=None, grade="M",
            src="model", note="", sub="head", st=None):
        recs.append(dict(name=name, sub=sub, color=color, state=state if st is None else st, shape=shape, mesh=mesh,
                         group=group, mass=mass, material=material, grade=grade, src=SRC.get(src, src), note=note))

    for key, name, shp, col, mass, grade, src, note in head_local():
        rec(name, pl.shape(shp), color=col, mass=mass, grade=grade, src=src, note=note)
    plug, _ = qbh_plug_local()
    rec("QBH connector on the fiber (Coherent QBH plug)", pl.shape(plug), color="#444444", mass=0.3, grade="B",
        src="qbh", note="seated with its fiber end plane 49.2 below the receiver's top (qbh_rx)")
    rec("Head water hose (collimator to nozzle)", mesh=pl.mesh(tube_mesh(head_water_hose_local(), 3.0)),
        color="#5fb8e6", mass=0.03, grade="C", src="eoe_dwg",
        note="route as the drawing's two views show it, 6 mm hose (estimate)")
    rec("Return-photodiode boss on the splitter port", pl.shape(photodiode_boss_local()), color="#2b2b2b", mass=0.08,
        material=None, grade="M", src="safety",
        note="holds a Hamamatsu G12180-010A InGaAs diode (TO-18) behind a 1064 nm bandpass filter in the port the "
             "maker's optional CCD camera uses (hamamatsu)")
    rec("Tilt adapter plate (0-6 deg, on the head)", pl.shape(adapter_local()), color="#5a6570", material="al",
        note="4 x M6 into the head's 120 x 80; 4 x M8 and 2 dowels to the bracket")
    br = bracket_local().translate(cq.Vector(hx, hy, h["tip"]))
    rec("Tilt bracket (arc slots about the powder focus)", br, color="#4b5560", material="al",
        note="slots and index holes at 0, 3, 4.5, 6 deg, all centered on the powder focus (patent)")
    rec("Seal boot collar (on the focusing module)", pl.shape(boot_collar_local()), color="#5a6570", material="al")
    rec("Seal boot (molded silicone, plate to focusing module)", boot(hx, hy, h["plate0"], pl), color="#7a2e2e",
        mass=0.15, note="takes the 0-6 degree tilt and the axis shift; 2-3 convolutions in the real part (estimate)")
    rec("Bellows top flange / seal plate", seal_plate(hx, hy, h["plate0"]), color="#9aa3ab", material="al",
        note="level; moves with Z on the bracket's legs")
    seat = D["bel_seat"]
    lf = ringz(hx, hy, seat, seat + D["bel_flange_t"], 106.0, 158.0).fuse(
        ringz(hx, hy, seat + D["bel_flange_t"] - 1, seat + D["bel_flange_t"] + 10, 106.0, 110.0))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        lf = lf.cut(cylz(hx + 135 * math.cos(a), hy + 135 * math.sin(a), seat - 1, seat + D["bel_flange_t"] + 1, 4.5))
    rec("Bellows lower flange (with cuff spigot)", lf, color="#9aa3ab", group="static", material="al",
        note="8 x M8 on PCD 270 to the collar's seat")
    z0, z1 = seat + D["bel_flange_t"], h["plate0"]
    rec("Fabric bellows (ID 220 / OD 300, 7 sewn folds)",
        bellows_shell(hx, hy, z0, z1, 110.0, 150.0, V("bel_folds")), color="#3b3b3b", group="bellows", mass=1.0,
        grade="C", src="pei", note=f"length {z1 - z0:.0f} mm (60-260 over the stroke); PEI's sewn-fold formula gives "
                                   f"7 folds; closed about {bellows_closed_length():.0f} mm (fold thickness estimate)")
    return recs


def arm_front_y(hy):
    """Where the Z arm meets the bracket's back face (world Y)."""
    return hy + V("W_body") / 2 + V("mount_t") + V("adapter_t") + V("bracket_t")


# ------------------------------------------------------------------------------------------------ powder lines
def powder_ring_local():
    """The 1-to-4 powder distributor ring rides on the head (head frame): center height and radius."""
    return 172.0, 72.0


def powder_hoses_world(hx, hy, tip_z, tilt=None):
    """Four short hoses from the ring down to the powder stubs (world points), following the tilted head."""
    pl = placement(hx, hy, tip_z, tilt)
    s_ring, r_ring = powder_ring_local()
    out = []
    for kind, p, u in stub_axes():
        if kind != "powder":
            continue
        a = math.atan2(p[1], p[0])
        end = p + u * (V("stub_l") - 5.0)
        top = np.array([r_ring * math.cos(a), r_ring * math.sin(a), s_ring - 7.0])
        mid = np.array([r_ring * math.cos(a), r_ring * math.sin(a), 95.0])
        lead = end + u * 20.0
        loc = smooth_path([top, mid, lead, end], 18.0)
        out.append(np.array([pl.pt(q) for q in loc]))
    return out


# ------------------------------------------------------------------------------------------------ checks
def standoff_check(sub_top, tip_low):
    """Stand-off and powder focus against the real nozzle, at each tilt step."""
    rows = []
    for a in V("tilt_steps"):
        pl = Placement(0.0, 0.0, tip_low - sub_top, a)          # substrate top at Z = 0
        tip_c = pl.pt((0, 0, 0))
        r = V("tip_d") / 2
        low = min(pl.pt((r * math.cos(t), r * math.sin(t), 0))[2] for t in np.linspace(0, 2 * math.pi, 73))
        focus = pl.pt((0, 0, -V("powder_focus")))
        jets = [pl.pt(e) for e, d in jet_lines()]
        rows.append({"tilt_deg": a, "tip_center_above_substrate": round(float(tip_c[2]), 2),
                     "tip_face_lowest_point": round(float(low), 2),
                     "powder_focus_below_surface": round(float(-focus[2]), 2),
                     "spot_shift_x_mm": round(float(focus[0]), 2),
                     "jet_angle_from_axis_deg": round(math.degrees(math.atan(V("jet_r_exit") / V("powder_focus"))), 1),
                     "lowest_jet_exit": round(float(min(j[2] for j in jets)), 2)})
    return rows


def overlay_lines(meta=None, hx=500.0, hy=425.0, tip_z=None, tilt=None):
    """Beam axis and powder-jet lines for the renders: [(kind, points, tube radius)]."""
    if tip_z is None:
        tip_z = 1104.0 + 40.0
    pl = placement(hx, hy, tip_z, tilt)
    out = [("beam", [pl.pt((0, 0, 60)), pl.pt((0, 0, -V("powder_focus") - 2))], 0.8)]
    for e, d in jet_lines():
        out.append(("powder", [pl.pt(e), pl.pt(e + d * float(np.linalg.norm(np.array([0, 0, -V('powder_focus')]) - e)))],
                    0.6))
    return out


JOINTS = [
    ("Water-cooled 4-jet nozzle", "Nozzle holder", "nozzle screwed into its holder"),
    ("Powder inlet stubs", "Water-cooled 4-jet nozzle", "stubs pressed into the flange"),
    ("Nozzle water stubs", "Water-cooled 4-jet nozzle", "stubs pressed into the flange"),
    ("Nozzle holder", "Protective window cartridge", "holder on the centering ring"),
    ("Protective window cartridge", "Focusing module", "stacked head modules"),
    ("Gas push-in fittings", "Protective window cartridge", "fittings in the block"),
    ("Focusing module", "Beam-splitter cube", "stacked head modules"),
    ("Beam-splitter cube", "Collimator", "stacked head modules"),
    ("Collimator", "QBH receiver", "stacked head modules"),
    ("QBH receiver", "QBH connector", "plug in its receiver"),
    ("Head water fittings", "Collimator", "fittings in the module"),
    ("Head water hose", "Head water fittings", "hose on its fitting"),
    ("Head water hose", "Nozzle water stubs", "hose on its stub"),
    ("Head water hose", "Seal boot collar", "hose through the collar's bulkhead"),
    ("Return-photodiode boss", "Beam-splitter cube", "boss in the side port"),
    ("Tilt adapter plate", "Beam-splitter cube", "adapter bolted to the back plate"),
    ("Tilt adapter plate", "Tilt bracket", "adapter clamped to the bracket"),
    ("Seal boot collar", "Focusing module", "collar clamped on the module"),
    ("Seal boot (", "Seal boot collar", "boot on its collar"),
    ("Seal boot (", "Bellows top flange", "boot in the plate's hole"),
    ("Tilt bracket", "Bellows top flange", "bracket legs bolted to the plate"),
    ("Z arm", "Tilt bracket", "arm bolted to the bracket"),
    ("Fabric bellows", "Bellows lower flange", "bellows cuff on its spigot"),
    ("Fabric bellows", "Bellows top flange", "bellows on the seal plate"),
    ("Bellows lower flange", "Bellows seat collar", "flange bolted to the collar's seat"),
    ("Powder hoses, ring to jets", "Powder inlet stubs", "hose on its stub"),
    ("Powder hose, plate gland to ring", "Bellows top flange", "hose through the plate's gland hole"),
]


if __name__ == "__main__":
    import time
    t0 = time.time()
    for key, name, shp, *_ in head_local():
        bb = shp.BoundingBox()
        print(f"{name:70s} x {bb.xmin:7.1f} {bb.xmax:7.1f}  y {bb.ymin:7.1f} {bb.ymax:7.1f}  s {bb.zmin:6.1f} {bb.zmax:6.1f}")
    plug, top = qbh_plug_local()
    print("QBH plug top above the tip:", round(top, 1))
    for nm, f in (("adapter", adapter_local), ("bracket", bracket_local), ("pd boss", photodiode_boss_local)):
        bb = f().BoundingBox()
        print(f"{nm:20s} x {bb.xmin:7.1f} {bb.xmax:7.1f}  y {bb.ymin:7.1f} {bb.ymax:7.1f}  s {bb.zmin:6.1f} {bb.zmax:6.1f}")
    for r in standoff_check(1092.0, 1104.0):
        print(r)
    print("elapsed", round(time.time() - t0, 1), "s")
