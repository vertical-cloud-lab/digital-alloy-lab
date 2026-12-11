# Printed-polymer parts for a small LPBF machine: sourced facts

Gathered 2026-12-11 from public pages and PDFs only. Every number below is from the page cited at
the end of its bullet. Where a topic had nothing public, the bullet says so.

## 1. What ULTEM / PEKK / PEEK need in a printer; annealing printed PEEK

- **Stratasys F900 sets a hot oven for each material.** The user guide's Table 2-1 ("Material Build
  Temperatures") gives maximum extrusion and maximum oven temperatures, set automatically by the
  system: ULTEM 9085 385 °C / 185 °C; ULTEM 1010 405 °C / 220 °C; PPSF 415 °C / 220 °C; Antero 800NA
  (PEKK) 395 °C / 155 °C; Antero 840CN03 405 °C / 155 °C; Nylon 12 355 °C / 120 °C; Nylon 6
  340 °C / 100 °C. A safety thermal breaker shuts the oven off at 260 °C (500 °F). Source: Stratasys F900
  user guide (© 2024, reseller-hosted copy), PDF pp. 13 and 25,
  https://cdn.goengineer.com/f900-3d-printer-user-guide_goengineer.pdf
- **Victrex's PEEK filament asks for a chamber of at least 150 °C.** VICTREX AM 450 FIL (based on
  450G) TDS, extrusion notes: "Chamber/Build-Space Temperature: Not less than 150°C. Bed
  Temperature: >150°C. Best results may be expected from elevated build-space temperatures and are
  machine specific." Melt temperature 340-450 °C. Dry at 120 °C for 5.0 h to <0.020 % moisture.
  Printed yield stress is 60-80 MPa in XY and 20-85 MPa in ZX, against 98 MPa injection-moulded.
  https://www.victrex.com/-/media/downloads/datasheets/tds-am-450-fil.pdf
- **3DXTech says desktop printers can't reliably hold PEEK's conditions.** The ThermaX PEEK product page
  says: "Plan on a 360–450°C hot end, 120–160°C bed, and a fully enclosed, actively heated chamber
  (70–150°C) to control warping and ensure strong layer adhesion … Most standard desktop printers can't
  reliably maintain these conditions." The same page's settings box gives different numbers: extruder
  400-480 °C, bed 140-180 °C, heated chamber "recommended 70-140C if possible", drying 120 °C for 4 h.
  Its TDS bars were printed on an "Open Source FDM/FFF" printer at 380-400 °C with a 130-140 °C bed,
  and give HDT 140 °C at 0.45 MPa (ISO 75) and Tg 143 °C (DSC). No annealing is stated.
  https://www.3dxtech.com/product/thermax-peek/ ;
  https://cdn.shopify.com/s/files/1/0625/4185/6821/files/Themax_PEEK_TDS_v3.pdf
- **Printed PEEK left about half its crystallinity unformed, and annealing recovered it (DSC).** This is
  a TU Clausthal study reported in Kunststoffe international 8/2022, pp. 106-109 (Carl Hanser
  Verlag). PEEK was printed at 400 °C nozzle, 140 °C bed and 80 °C chamber. The article notes the chamber
  was below PEEK's Tg of about 145 °C, so the crystallization range is "only passed through in the course
  of cooling".
  - **As printed:** the first DSC heat shows a post-crystallization exotherm of 20.25 J/g (Xm ≈ 15.6 %),
    annotated "absent crystallization due to FDM printing process (approx. -50 %)". Melting was
    39.27 J/g (Xm ≈ 30.2 %), against 43.20 J/g (Xm ≈ 33.2 %) in the controlled cycle.
  - **The anneal:** heat at 25 °C/h to 150 °C and hold 2 h, heat at 25 °C/h to 200 °C and hold 2 h,
    then cool at about 30 °C/h.
  - **Annealed:** Xm ≈ 33.95 % and 34.55 %, "comparable" to the ideally controlled material. Tensile
    modulus rose by up to 22 %, strength by up to 34 % and elongation by up to 29 %.

  https://res.cloudinary.com/sternwald-systems/raw/upload/v1/hugoprd/ARTIKEL_ATTACH/0030FCDB_1FB248F36BE2/9d280258c93f52a54e71cdf020754f6ecef45f0d/Higher%20Crystallinity%20through%20%20Post%20Heat%20Treatment%20-%20KUint%2008%202022.pdf
- **Annealed vs unannealed HDT for printed PEEK: no single public source gives both for the same
  part.** Here is what the sheets state, at 1.8 MPa (ISO 75):
  - Victrex 450G / AM 450 FIL: 152 °C "unannealed". The 450G datasheet also lists a mould temperature
    of 170-200 °C, Tg onset 143 °C and Tm 343 °C.
  - INTAMSYS PEEK TDS V3: 152 °C. The sheet says all specimens were printed at 400 °C and annealed at
    200 °C for 2 h before testing; it does not say whether the HDT row was measured on printed bars.
  - Zortrax PEEK TDS (2021): "Deflection Temperature, annealed" 160 °C.

  https://www.victrex.com/en/downloads/datasheets/victrex-peek-450g ;
  https://cdn.shopify.com/s/files/1/0022/2671/6784/files/INTAMSYS_PEEK_TDS_V3.pdf ;
  https://cdn.shopify.com/s/files/1/1339/4265/files/Z-PEEK_Technical_Data_Sheet_eng.pdf

- **Printed high-temperature FDM parts lose much of their upright (ZX) strength well below their
  HDT.** Stratasys tested ZX ASTM D638 bars from an F900 after 24 h at temperature (no test above each
  material's HDT, so nothing at 200 °C). Strength at break as a share of room-temperature strength:
  - ULTEM 9085: 87 % at 104 °C, 70 % at 132 °C, 55 % at 149 °C (21.6 MPa).
  - Antero 800NA (PEKK): 82 % at 104 °C, 63 % at 132 °C (37.7 MPa).
  - Antero 840CN03 (ESD PEKK): 96 % at 104 °C, 76 % at 132 °C.
  - Nylon 12CF: 50 % at 104 °C, 34 % at 132 °C, with modulus down to 0.63 GPa.

  https://prod.stratasys.com/contentassets/70f1601700ab4fd6aaf649cabd6c0490/wp_fdm_temp-vs-material_0824a.pdf
- **Annealing printed PEKK raises HDT but makes upright bars brittle.** Stratasys anneals Antero 800NA at
  200 °C for 3 h, packed in sand (or salt) so parts don't move or warp as they pass the
  recrystallization point, then lets them cool in the sand (at least about 1 h). Printed HDT at 66 psi goes
  from 158 °C to 170-177 °C and at 264 psi from 156-157 °C to 155-159 °C, and E595 TML falls from 0.347 %
  to 0.27 %. Upright (ZX) tensile strength drops to 36.7 MPa at 0.83 % elongation (Fortus 450mc, T20D),
  against 49.4-59.7 MPa unannealed.
  https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/antero-800na/mds_fdm_antero-800na_1026a.pdf ;
  https://support.stratasys.com/-/preview-pdf/public1/materials/fdm/antero-800na/antero-800na---en-fdm-material-best-practice.pdf

## 2. Moisture, drying and vacuum outgassing

- **PEEK takes up little water.** Victrex PEEK 450G absorbs 0.45 % at saturation at 23 °C and 0.55 % at
  100 °C (immersion, ISO 62). Drying: "150°C / 3h or 120°C / 5h (residual moisture <0.02%)".
  https://www.victrex.com/en/downloads/datasheets/victrex-peek-450g
- **PEI and PA12 take up more.**
  - SABIC ULTEM 1010M (copy hosted by a datasheet site): water absorption 0.25 % at 24 h and 1.25 % at
    equilibrium at 23 °C (ASTM D570); HDT 198 °C at 1.82 MPa, unannealed.
    https://static.datasheets.com/doc/2330865-saudi-basic-industries-1010m-ds.pdf
  - Arkema RILSAMID AMNO TLD (natural PA12): 0.7 % at equilibrium at 23 °C / 50 % RH and 1.8 % at
    immersion equilibrium (ISO 62). Drying 80-90 °C for 4-6 h.
    https://hpp.arkema.com/assets/arkema/TDS_RILSAMID%C2%AE%20AMNO%20TLD_en_WW.pdf
- **3DXTech's filament drying table:**

  | Material | Drying |
  |---|---|
  | PEEK | 150 °C, 3 h |
  | PEI 1010 | 150 °C, 4-6 h |
  | PEI 9085 | 130 °C, 4-6 h |
  | PEKK-A | 120 °C, 6-8 h |
  | Nylon 12 | 80 °C, 4 h |
  | Nylon 6 | 90 °C, 4-6 h |

  Note that 150 °C / 3 h for PEEK differs from the PEEK product page's 120 °C / 4 h. The page also says:
  - "Saturated nylon may take 24+ hours to dry."
  - PEKK, PEEK and PEI "are slow to pick up moisture, but also slow to give moisture up when drying."

  https://www.3dxtech.com/pages/filament-drying-instructions
- **The NASA outgassing database lists ULTEM 9085 and PEEK, but no ULTEM 1010 or Antero.** Data are
  from ASTM E595: 24 h at 125 °C in vacuum. WVR is the water regained in 24 h at 25 °C / 50 % RH.
  outgassing.nasa.gov now redirects to the GSFC page below. Entries found:
  - "ULTEM 9085" (SABIC, molding compound, 2011): TML 0.40 %, CVCM 0.00 %, WVR 0.32 %.
  - ULTEM 1000 unfilled (2005): 0.69 / 0.00 / 0.27.
  - Victrex PEEK 450G brown (1989): 0.26 / 0.00 / 0.12.
  - Victrex PEEK 450G903 black (2010): 0.06 / 0.00 / 0.04.
  - Unfilled PEEK sheet (2012): 0.31 / 0.01 / 0.25.
  - The only PEKK entry, "CA3030 ESD PEKK" (coating, 2015): 0.41 / 0.00 / 0.00.
  - Searches for "ULTEM 1010" and "Antero" return no entries.

  The user guide cites a screening level of TML ≤ 1.0 % and CVCM ≤ 0.10 %.
  https://etd.gsfc.nasa.gov/capabilities/outgassing-database/ ;
  https://etd.gsfc.nasa.gov/capabilities/outgassing-database/user-guide/
- **Nylon-based additive-manufacturing materials in the same database lose much more mass.** Values are
  TML / CVCM / WVR in %:
  - "Markforged Onyx, nylon with micro-chopped carbon fiber" (2018): 5.04 / 0.03 / 0.31.
  - Onyx with continuous carbon fiber: 3.45 / 0.01 / 0.90.
  - Onyx with fiberglass: 3.66 / 0.02 / 0.84.
  - "HP PA12, Nylon" (2021): 1.01 / 0.02 / 0.28.
  - HP PA12 40 % glass filled: 0.90 / 0.01 / 0.19.
  - "Formlabs Fuse 1 Nylon 12" (2018): 0.75 / 0.02 / 0.31.
  - Sinterit PA12 (2019): TML 1.03, CVCM 0.06.
  - "3D printed ABS (Red)" (2020): 0.59 / 0.01 / 0.25.

  The entries don't say whether the PA12 samples were printed parts or powder.
  https://etd.gsfc.nasa.gov/capabilities/outgassing-database/

- **Makers' own E595 results for printed grades (none of these are in the NASA database).** TML / CVCM /
  WVR in %:
  - Antero 800NA, F900: 0.347 / 0.004 / 0.267; annealed: 0.27 / 0.006 / 0.152.
  - Antero 840CN03: 0.41-0.45 / <0.01-0.01 / 0.15-0.17.
  - ULTEM 1010, Fortus 450mc: 0.55-0.58 / 0.02-0.03 / 0.33-0.39.
  - ULTEM 9085, F900: 0.33-0.37 / <0.01-0.02 / 0.22-0.38.
  - Carbon EPX 150 (DLS epoxy, nitrogen-baked): 0.96 / 0.05 / 0.51, just under the 1.0 % TML screen.

  https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/antero-800na/mds_fdm_antero-800na_1026a.pdf ;
  https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/antero-840cn03/mds_fdm_antero840cn03_0824a.pdf ;
  https://www.stratasys.com/siteassets/materials/materials-catalog/fdm-materials/ultem1010/mds_fdm_ultem-1010-resin_1126a.pdf ;
  https://www.stratasys.com/contentassets/264560ca109a4876a3761fde68c3ab5e/mds_fdm_ultem9085_0426a.pdf ;
  https://docs.carbon3d.com/files/technical-data-sheets/tds_carbon_epx-150.pdf
- **Moisture changes heat resistance in nylons and some resins, and drying needs a real oven.**
  - Bambu's saturated water uptake at 25 °C / 55 % RH: PA6-GF 2.56 %, PA6-CF 2.35 %, PPA-CF 1.30 %,
    PAHT-CF 0.88 %, PPS-CF 0.05 %. Its PA6-CF, PAHT-CF and PA6-GF sheets report dry-state properties,
    after 12 h at 80 °C.
  - Bambu dries PPS-CF and PPA-CF at 100-140 °C for 8-12 h and the nylons at 80 °C for 8-12 h, in a
    forced-air ("blast drying") oven. It says a microwave or kitchen oven will damage filament and prints.
  - Annealing: PPS-CF 180-220 °C for 6-12 h, PPA-CF 120-140 °C, the nylons 80-130 °C. Prints may deform,
    warp and lose toughness.
  - Carbon EPX 82 (DLS epoxy) takes up about 2 % water at equilibrium at 23 °C / 50 % RH. That drops its
    HDT at 0.455 MPa from 130 °C (dry, within 24 h of baking) to about 105 °C.

  https://cdn.shopify.com/s/files/1/0574/3116/2995/files/Bambu_PPS-CF_Technical_Data_Sheet.pdf ;
  https://cdn.shopify.com/s/files/1/0651/1555/4032/files/Bambu_PA6-CF_Technical_Data_Sheet-v2.pdf ;
  https://docs.carbon3d.com/files/technical-data-sheets/tds_carbon_epx-82.pdf

## 3. Printed parts inside laser powder-bed machines; ~1 µm optics of PEEK, PA and carbon-filled polymers

- **The one documented machine with printed parts in its powder module is a polymer sintering machine,
  not metal LPBF.** OpenSLS (PLOS ONE, 2016) is built on a CO2 laser cutter: 10.6 µm, a 40 W tube that
  replaced an 80 W tube which would not fire below 2.5 W, and a spot of about 375 µm. Its powder module
  was made "from laser-cut acrylic and 3D printed parts". The recoater is "a curved metal spatula mounted
  on a 3D-printed distributor". It cost about $2,000 plus the laser cutter, and sinters nylon and PCL.
  https://doi.org/10.1371/journal.pone.0147399
- **No public metal LPBF machine was found with polymer-printed recoater blades, gas nozzles or
  manifolds.** DTU's open-source OpenAM-PBF (CERN-OHL-P v2) is the closest open metal machine: 300 W,
  1080 nm, a 250 × 150 mm build volume and a closed-loop gas cross-flow. Its repository landing page says
  nothing about polymer-printed parts; its BOM and CAD were not checked. Its Rapid Prototyping Journal
  2024 paper is paywalled, and only the landing page was seen.
  https://github.com/DTU-OpenAM/OpenAM-PBF ; https://doi.org/10.1108/RPJ-12-2023-0422
- **PEEK near 1 µm: only qualitative statements are public; no transmittance or absorption coefficient
  for natural PEEK at 1064-1070 nm was found.**
  - Machine Design (2012): "Natural PEEK grades are transparent, and black or dark grades are
    absorptive"; current laser welding limits the transparent top piece to "<1 mm (0.039 in.)".
    https://www.machinedesign.com/archive/advanced-assembly-techniques-high-performance-plastics
  - TWI: a 940 nm diode laser welded natural to black APTIV PEEK film, 25-200 µm thick; the black film
    "acted as an absorber for the laser source". Typical settings were 75 W, 3.0 m/min, a 5 × 5 mm spot
    and a 400 N load. The page gives no transmittance values.
    https://www.twi-global.com/media-and-events/insights/laser-welding-of-peek-for-inflatable-bag-manufacture
- **PA and carbon black near 1 µm (no PA-specific absorption coefficient was found):**
  - Avient (PA66 laser-welding grades): the transparent part "must allow a minimum 20% transmission
    rate for laser energy".
    https://avient.com/sites/default/files/2022-01/Bergamid%20Laser%20Welding%20Solutions%20Product%20Bulletin.pdf
  - Frontiers in Materials (2021), polypropylene at 980 nm: model absorption coefficients of 35, 70 and
    105 mm⁻¹ for 0.5, 1.0 and 1.5 wt % carbon black. That is 1/e depths of about 29, 14 and 10 µm.
    No value is given for natural PP. https://doi.org/10.3389/fmats.2021.737689
  - DTU, SFF Symposium 2022, PA11 with a 1080 nm fiber laser: "the absorptivity of polymeric materials
    is very low" at 1080 nm, and most energy "is lost in reflectance and transmittance". The black
    powder's filler was 6.9 wt %. A 95/5 white/black mix needed "a large increase in the laser power".
    https://utw10945.utweb.utexas.edu/sites/default/files/2022/Process%20Optimisation%20of%20PA11%20in%20Fiber-Laser%20Powder.pdf

## 4. Heat-set threaded inserts in printed parts

- **Stratasys: install temperature and which insert style suits which material.** For heat-set inserts
  in FDM parts, pre-heat the iron or heat-staking press to "approximately 170% of the glass transition
  temperature (Tg)"; the example is 288 °C for polycarbonate with a Tg of 161 °C. Nylon 12 is "best
  suited for interference style inserts such as compression inserts and helical inserts". PC "retains
  surface stress" and is "best suited for the low-stress or stress-relieving application methods such
  as adhesive bonding or heat set".
  https://stratasys.com/siteassets/abm-pages/aerospace/bp_fdm_inserting-hardware-post-build.pdf
- **SPIROL's design rules for inserts in printed parts:**
  - Make the solid boss at least 1.5 × the insert's knurl diameter (6 wall loops for M6 with a 0.4 mm
    nozzle). Maximum performance comes at 2 × or more.
  - Insert performance "increases linearly with infill density"; use more than 50 % infill.
  - Layers of 0.16-0.2 mm give the best results.
  - Print tolerances are ±0.2 mm on industrial FDM and ±0.3-0.5 mm on desktop printers, against the
    catalogue's +0.08 mm hole tolerance.
  - The plastic's HDT "will influence the temperature for heat or ultrasonic installation".
  - Microporosity reduces insert performance in SLS parts.

  https://www.spirol.com/assets/files/inserts-for-3d-printed-assemblies-us.pdf
- **Measured pull-out at room temperature only (J. Manuf. Mater. Process., 2023).** The setup:
  - Brass inserts heated to 165 °C and pressed into an 8 mm pre-hole at 0.5 kN.
  - Parts printed in a lignin-based filament on an enclosed desktop printer.
  - Quasi-static pull-out at 2 mm/min.

  Raising infill from 30 % to 70 % raised pull-out about 2.5×, to a mean of 3.5 kN. Walls needed to be
  at least 2.4 mm; thicker walls gave no further gain. No elevated-temperature or creep tests were done.
  https://doi.org/10.3390/jmmp7010042
- **Not found: pull-out or torque-out vs temperature, or insert creep at temperature, in PEI, PEEK or
  other high-temperature thermoplastics.** Nothing turned up from insert makers (PEM/PennEngineering,
  SPIROL, Tappex) or in open-access papers, for printed or moulded parts. The public guides above give
  only install temperatures and geometry rules. PEM's own engineering-guide page returned no content to
  the fetcher.
