"""Fetch the vendor files the gas, vacuum and O2 parts were drawn from, and check each one's sha256 (issue #351).

None of these files is in the repo: McMaster-Carr, Ideal Vacuum, Swagelok, Brennan, Dwyer, ASCO, Harris (Lincoln
Electric), Accu-Glass, INFICON, Macurco, Alpha Omega, Parker, Dixon, Pexco and Control Devices don't license their
CAD or documents for redistribution, so gv_parts.py is our own geometry, with each part's source in its src()
record and in FIDELITY.md. This script gets the same files again so the comparison (gv_verify.py) and the readings
can be repeated.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/fetch_vendor.py [--dir /tmp/gv-vendor] [--only mcmaster,swagelok]

'curl' rows download directly. 'browser' rows are McMaster-Carr CAD: McMaster serves its STEP files only to a browser
session (Product Detail -> CAD -> 3-D STEP) and refuses datacenter addresses, so on 2026-12-10 and 2026-12-11 they were fetched with
headed Chrome whose traffic went out through a lab Pi (the SOCKS-tunnel pattern in CLAUDE.md's Onshape section). Save
each to <dir>/mcmaster/<part number>/ and re-run to check it (7915A3: pick the 12-1/2 ft length first; McMaster
names that file 7915A32). Northstock's Control Devices catalog (the CB75) is a 'browser' row for the same reason
(2026-12-11). A vendor can revise a PDF; a sha256 mismatch is reported, not fatal: read the new file's numbers against
the src() record before trusting either.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import sys
import urllib.request

# (path under --dir, URL, size in bytes, sha256, how) as read on 2026-12-10
MANIFEST = [
    ('argon/airgas/GasCylinderSizesAirgasSpecial_lbl.pdf',
     'https://amo-csd.lbl.gov/downloads/GasCylinderSizesAirgasSpecial.pdf',
     1079595, '7c3ad7ba8748b6fcb6cbb222d9372379c73a081f96c49ee1fd5aa15dea6c4350', 'curl'),
    ('argon/airgas/SpecialtyGasCylinderDimensions_illinois.pdf',
     'https://drs.illinois.edu/site-documents/SpecialtyGasCylinderDimensions.pdf',
     67165, '97838f24029f591f184fd76a57511f5879c366937a7aa789d33bccc02c4f74ed', 'curl'),
    ('argon/airgas-catalog/E88_TAG_850.pdf',
     'https://www.airgas.com/airgascatalog/catalog/E88_TAG_850.pdf',
     485847, '2c05fca47ace06dc768f63d7c41f2a570d9c5c5c48f7b94ab98b469b1bfd55f6', 'curl'),
    ('argon/alicat/Alicat-MC_MCR-datasheet_instrumart.pdf',
     'https://www.instrumart.com/assets/Alicat-MC_MCR-datasheet.pdf',
     1330215, 'c15149c7de94b0632f9ec76812524f57f6d245145b49bfcde69438d520eb743c', 'curl'),
    ('argon/alicat/DOC-SPECS-MC-HIGH.pdf',
     'https://documents.alicat.com/specifications/DOC-SPECS-MC-HIGH.pdf',
     579158, '737005b4a88fb3e305f2d866419fcd19de9956c19a06fd63b78dab5c70c82ae9', 'curl'),
    ('argon/asco/Asco_8262_8263_Series_T.pdf',
     'https://cdn.shopify.com/s/files/1/1467/2928/files/Asco_8262_8263_Series_T.pdf',
     620711, 'd32da9cebcd3efa879c31184925a2175a50d42fdbf0d3f142c84951cccc5cb99', 'curl'),
    ('argon/asco/Asco_Red_Hat_ii_8262_8263_Datasheet.pdf',
     'https://www.artisantg.com/info/Asco_Red_Hat_ii_8262_8263_Datasheet.PDF',
     3520744, 'bf2560be7d0e03a62e50a20176348b14fcfb7151feef581b52ebebacbce34eab', 'curl'),
    ('argon/cavagna/CNA_Cat_HP_2023-24_CATALOG.pdf',
     'https://cdn.shopify.com/s/files/1/0727/2467/6889/files/CNA_Cat_HP_2023-24_CATALOG.pdf',
     6154061, '1c5c534c95c10845c9613a4d9937d89bedc493b93b7558fecf37591a38f6cc57', 'curl'),
    ('argon/cga/CGAValveFittingSpecs_lbl.pdf',
     'https://amo-csd.lbl.gov/downloads/CGAValveFittingSpecs.pdf',
     212655, '1fff906e85ec3356a9194daa98b9aa0ba41a80a4e4589e269c06d241a44dd89c', 'curl'),
    ('argon/cga/Matheson_Cylinder-Connections.pdf',
     'https://www.mathesongas.com/pdfs/gasequipment/Cylinder-Connections.pdf',
     85341, '19f9c683767954dc4bdfc4dbc394d384567532c9161a0038566f09eaea29a4db', 'curl'),
    ('argon/dwyer/RM-Series_manual.pdf',
     'https://assets.omega.com/manuals/RM-Series_manual.pdf',
     539665, 'aeda55eef0c8d0424e7cc02f40f5c39281220842dbcfac501bfc3c76cfc988ba', 'curl'),
    ('argon/dwyer/RM-Series_spec.pdf',
     'https://assets.omega.com/spec/RM-Series_spec.pdf',
     604150, '960bcd66c8713a41416733c189e15f4d97c3c114efc595d2624b66b7547ddbf8', 'curl'),
    ('argon/harris/lincoln_39505c61.pdf',
     'https://ch-delivery.lincolnelectric.com/api/public/content/39505c6182c64bc4ad815ef6580f19dc',
     9078594, '644d9e4376c5e3740339e686b14592143425acb2db18851911b6264fb319f944', 'curl'),
    ('argon/harris/lincoln_600f2718.pdf',
     'https://ch-delivery.lincolnelectric.com/api/public/content/600f271854624b2885e20b3a5af12cbc',
     1306115, '6ff93178a4f1c47bb0be5394b4e0a1f03947c600c8847974b72debde62dfa27a', 'curl'),
    ('argon/harris/lincoln_7c9a3f68.pdf',
     'https://ch-delivery.lincolnelectric.com/api/public/content/7c9a3f686a694d70a00400c57083b312',
     4430885, '2dcc3ca11d800eec8e5b1a1b3bd6d2a31e8f3469bd394a8b25975b0a90183c70', 'curl'),
    ('argon/harris/lincoln_f9577ea1.pdf',
     'https://ch-delivery.lincolnelectric.com/api/public/content/f9577ea1f1584582b8ad494e41bef35e',
     1286748, '3b532d7359b427dae1078253caa8cb3031982a64b623c9708330126bcb703e8b', 'curl'),
    ('argon/harris-photo/airgas_HCL3000540_1200.jpg',
     'https://www.airgas.com/medias/CM-0000002VEF-Product-HCL3000540-1200Wx1200H?context=bWFzdGVyfHByb2R1Y3R8MTg2MjY3fGltYWdlL2pwZWd8cHJvZHVjdC9oOGEvaDQ4LzExNDc0ODQyMDU4NzgyLmpwZ3w4YTBjMTA1N2NmYThjZWMxZDc3ZmM3NmNiNTdhZGZlZjdhZGU5MzVlMzNiZGU2ZjYzYjc1ZGUyNWViZGFjODYx',
     186267, '13ea663ff7e4340e7324f5fdfb86e5e0da3b3d47cb3fe197d9857a56ffbc395e', 'curl'),
    ('argon/justrite/Justrite_Gas_Cylinder_Brochure.pdf',
     'https://www.cisco-eagle.com/uploads/JustRite/Justrite_Gas_Cylinder_Brochure.pdf',
     34199553, 'af58f93744f52234506001245f68313ac88aaf2afe3430095e3a2737a8d47b1c', 'curl'),
    ('argon/raymurray/Edition_11_pgs_200-212.pdf',
     'https://www.raymurray.com/PDFs/RMI_Catalog/Edition_11_pgs_200-212.pdf',
     46665934, '58ca3cbe2f93126c42368ebbf41fb227c19b7a2ca1d282006bce33469d028ed1', 'curl'),
    ('argon/sherwood/GSV-STANDARD-CYLINDER-VALVE-JULY-2024.pdf',
     'https://sherwoodvalve.com/wp-content/uploads/GSV-STANDARD-CYLINDER-VALVE-JULY-2024.pdf',
     657856, '58623a0473b08eaa809f66cb46f9f313b32d28b53e1d8991837998a31e7d3822', 'curl'),
    ('argon/sherwood/compressed-gas-gsv-series-cylinders-datasheet_b.pdf',
     'https://sherwoodvalve.com/wp-content/uploads/compressed-gas-gsv-series-cylinders-datasheet_b.pdf',
     443655, '145d5027a5ea9b110d4dff0a8dd1771ed767ba2890a8f82938c0eda4af355624', 'curl'),
    ('argon/swagelok/ms-01-164.pdf',
     'https://www.swagelok.com/downloads/webcatalogs/en/ms-01-164.pdf',
     1177636, '33c49e8405a11d20840d73efb8cc23a988cf6688256bee84783e37172d793a24', 'curl'),
    ('fittings/brennan/Hosetail_Catalog.pdf',
     'https://brennaninc.com/content/pdf/UPDATED%20CATALOGS/Hosetail%20Catalog.pdf',
     1392139, 'ac48d69097caa4f50c3d9df30517c7886930854ef74649b3598d805e40582652', 'curl'),
    ('fittings/brennan/Instrumentation_Catalog.pdf',
     'https://brennaninc.com/content/pdf/UPDATED%20CATALOGS/Instrumentation%20Catalog.pdf',
     2387667, '8fb610303d1ae5a8ccecdff7597aa759bfaf7864d0afd8118cb6a4cc77a39cd4', 'curl'),
    ('fittings/nasa/ksc-spec-z-0008_rev_d_chg_1.pdf',
     'https://standards.nasa.gov/sites/default/files/standards/KSC/D/1/ksc-spec-z-0008_rev_d_chg_1.pdf',
     1311837, '0bc25ce7a352a4825448091921a078d8b00d5306efc0e43b588207bf1bdfbd7a', 'curl'),
    ('fittings/swagelok/MS-01-107.pdf',
     'https://www.swagelok.com/downloads/webcatalogs/EN/MS-01-107.PDF',
     515229, 'f1faa23db140718fdea722930e74dcd6df434b04595696e5191f2708c890ee01', 'curl'),
    ('fittings/swagelok/MS-01-140.pdf',
     'https://www.swagelok.com/downloads/webcatalogs/en/MS-01-140.pdf',
     8783568, 'f505fc7d584b1aa4f054be7225ef6be88e133e2830a3079aadec5b5ec7d626e8', 'curl'),
    ('fittings/swagelok/MS-01-179.pdf',
     'https://www.swagelok.com/downloads/webcatalogs/EN/MS-01-179.PDF',
     366271, 'd56149dc5934cfadbbfb5e67a6ad7886e0660c67e814e6da98bb7448578fa818', 'curl'),
    ('fittings/swagelok/MS-13-138.pdf',
     'https://www.swagelok.com/downloads/webcatalogs/EN/MS-13-138.PDF',
     2020306, 'a3f5e4b0bcf2538ea2578d5d0a6af7c50f72e536c3c43843054dd065c0b496bc', 'curl'),
    ('fittings/swagelok/MS-13-145.pdf',
     'https://www.swagelok.com/downloads/webcatalogs/EN/MS-13-145.PDF',
     2947096, 'c7442327feca464044be79edce1d82e79ffc870c2dcee3c67d522829e9de8561', 'curl'),
    ('fittings/swagelok/MS-13-43.pdf',
     'https://www.swagelok.com/downloads/webcatalogs/EN/MS-13-43.PDF',
     1529206, '5cbc581564e009b51f6a232bbe2c5c245f2979ba36dbf4ef10fc26d168e02604', 'curl'),
    ('fittings/wright/WRI-0403_FULL_CATALOG_2024_FINAL.pdf',
     'https://www.wrighttool.com/assets/catalog/WRI-0403_FULL_CATALOG_2024_FINAL.pdf',
     14650262, 'cfac82eff10033ab3c5adfdad8bd1672d4a0188b9f5617723da6f7fc90afa63c', 'curl'),
    ('mcmaster/3861N11/3861N11_Absolute Pressure Transmitter.STEP',
     'https://www.mcmaster.com/3861N11/',
     2139602, 'b26f3a72c8835a16e725ca88e8bd1857f5bd1179eb72d8e223eabfaa16d78d23', 'browser'),
    ('mcmaster/4123K45/4123K45_On-Off Valve with Ultra-High-Vacuum Fittings.STEP',
     'https://www.mcmaster.com/4123K45/',
     2820860, '048676e30cbae66297a9488b47009484f7cd78477d51e66183b718c283c0b347', 'browser'),
    ('mcmaster/4518K21/4518K21_Quick-Clamp High-Vacuum Fitting.STEP',
     'https://www.mcmaster.com/4518K21/',
     249035, '9c5677d6352fa10cc19d610c27f8a8a373511f4eaf8ee9e36513fe731cad5d06', 'browser'),
    ('mcmaster/4518K63/4518K63_Fluoroelastomer Rubber O-Ring for 1 Tube OD Quick-Clamp High-Vacuum Fitting.STEP',
     'https://www.mcmaster.com/4518K63/',
     266022, '4b3d66948331584dbaceebbd618f9e87df4237f206deb99b8d436cc6caed19cf', 'browser'),
    ('mcmaster/4518K72/4518K72_Wing Nut Clamp for 1 Tube OD Quick-Clamp High-Vacuum Fitting.STEP',
     'https://www.mcmaster.com/4518K72/',
     819591, '911c4c3e4d8aa77c27d84f54f6b025ca6f33b3758a8d46bf63cb227e2fe269be', 'browser'),
    ('mcmaster/50785K66/50785K66_High-Pressure Brass Pipe Fitting.STEP',
     'https://www.mcmaster.com/50785K66/',
     1482313, 'b3804b6e07f68c0e5a4dc38b086a201bd1c49a1eb8a7c752c0b28cb5bda7d86d', 'browser'),
    ('mcmaster/5169K72/5169K72_Vacuum-Rated Air-Intake Filter.STEP',
     'https://www.mcmaster.com/5169K72/',
     2456188, 'b2e98dcf424317b518c9d0fa44523157bec8d6029477fbbc9a92717156de0f29', 'browser'),
    ('mcmaster/5786N23/5786N23_Quick-Clamp High-Vacuum Fitting.STEP',
     'https://www.mcmaster.com/5786N23/',
     257073, 'ff02ab013ef02b8b4979e0662d65b96506329fc14378d5abbf98772c1fbb1971', 'browser'),
    ('mcmaster/7833K76/7833K76_High-Pressure Precision Flow-Adjustment Valve.STEP',
     'https://www.mcmaster.com/7833K76/',
     1310911, '845d4d248ccab6911bb00333364074570678f21e5c039f3d850357e9ef29b6e9', 'browser'),
    ('mcmaster/78595A5/78595A5_Easy-Read Tank-Mount Pressure-Regulating Valve.STEP',
     'https://www.mcmaster.com/78595A5/',
     90858757, 'ea4b91f9cac617a5d87a4fe173c61cc86a6b1ca1b11b89fab407a479a1b6510e', 'browser'),
    ('mcmaster/7915A3/7915A32_Welding Gas Hose.STEP',
     'https://www.mcmaster.com/7915A3/',
     2193680, 'd995d40ffe3b0de3db9bfd732fd310e2e570c6dd4bc70a6e5a3551a663fa4745', 'browser'),
    ('mcmaster/7919A26/7919A26_Hose Fitting for Compressed Gas.STEP',
     'https://www.mcmaster.com/7919A26/',
     1070894, '2307ecbac1d47d0b7de1924f02c3e4c9dc8e10898128c0a5c49507991fbfbf63', 'browser'),
    ('mcmaster/79215A713/79215A713_Hose Fitting for Compressed Gas.STEP',
     'https://www.mcmaster.com/79215A713/',
     1364607, '3674e5b981a5cdbb464f9b31b38e6e176d1cc31f58103d83c5942dbe90653abe', 'browser'),
    ('mcmaster/8077K237/8077K237_Brass Body Compact Solenoid On-Off Valve.STEP',
     'https://www.mcmaster.com/8077K237/',
     5296511, 'ff344f29cb525b28bfb632f107c1da30d71ba3bda205ffc2aded8aa8357287b2', 'browser'),
    ('sensing/accuglass/100016_2.pdf',
     'https://api.swarm.accuglassproducts.com/sites/default/files/PDF/Partpdf/100016_2.pdf',
     63748, '686595d06417de3356419d35cb14e260d6b77ce68b379d9ccf493359cb9502ea', 'curl'),
    ('sensing/accuglass/mil_c_26482_circular.pdf',
     'https://www.accuglassproducts.com/sites/default/files/catalog/mil_c_26482_circular.pdf',
     859918, '4a421c33d06807401885bb4a1a7d6d32a2a78a74f50d8fe78aa569864d84e089', 'curl'),
    ('sensing/accuglass/subminiature_c_specifications.pdf',
     'https://www.accuglassproducts.com/sites/default/files/catalog/subminiature_c_specifications.pdf',
     932789, '884e9a89ada74b6a4494b78eeda998cead31f67610fc1a0a2661541ee02ab0e0', 'curl'),
    ('sensing/accuglass/subminiature_d_feedthroughs.pdf',
     'https://www.accuglassproducts.com/sites/default/files/catalog/subminiature_d_feedthroughs.pdf',
     1823570, '39d9e859346839d846d77e98cefb5df6a79a24c3e0eeb5f646ba86d9df006d89', 'curl'),
    ('sensing/agilent/idealvac_Varian_Agilent_PVG-500_Pirani_Gauge.pdf',
     'https://www.idealvac.com/files/brochures/Varian_Agilent_PVG-500_Pirani_Gauge.pdf',
     499085, '2d5061113b39e5fbb880f470a0158598b19f17b3081bad8e1d7c0927af8db547', 'curl'),
    ('sensing/agilent-idp3/Agilent-IDP3-Dry-Scroll-Vacuum-Pump-User-Manual_2023.pdf',
     'https://www.idealvac.com/files/manuals/Agilent-IDP3-Dry-Scroll-Vacuum-Pump-User-Manual_2023.pdf',
     3795226, 'bd409ce236a7d2787469cbad3d015724b2606beb1b6c6f60f4346675ac6d0e85', 'curl'),
    ('sensing/alphaomega/Alpha-Omega-Series-3000-Datasheet.pdf',
     'https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Datasheet.pdf',
     411894, 'edf815b85b7bd589568e6433c50544495ab171f3a97e51e2b6ceb2b1496e2ef9', 'curl'),
    ('sensing/alphaomega/Alpha-Omega-Series-3000-Manual.pdf',
     'https://core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf',
     2052383, '81be100dbe821935722a0bfc88ee5dbb1509e4ee215fe7ad855a4d839940de43', 'curl'),
    ('sensing/alphaomega/Process-Insights_Series-3000_Datasheet_EN_4PP_US_v23.1.pdf',
     'https://www.process-insights.com/wp-content/uploads/2023/03/Process-Insights_Series-3000_Datasheet_EN_4PP_US_v23.1.pdf',
     352812, 'dfa742a6e672bdc6f6f2414c8b008e8d5e5d1c9dbd9877d9f481dcb104f49e57', 'curl'),
    ('sensing/idealvac/KF_Flange_Size_Chart.pdf',
     'https://www.idealvac.com/files/technotes//KF_Flange_Size_Chart.pdf',
     290358, 'a16fff2db2d03751e7d514fd594c4c3cde84bcc5da4cfa33fe9d829549ffa560', 'curl'),
    ('sensing/idealvac-cad/P101199.step',
     'https://www.idealvac.com/files/cad/P101199.step',
     1090734, 'defab4d8f209d00dcf3b51c00f5eb515a14a38134e5126182ac36919279f8d94', 'curl'),
    ('sensing/idealvac-cad/P101227.step',
     'https://www.idealvac.com/files/cad/P101227.step',
     55549, '5dc8953876253b929d8cde0e6ba59fe6fe39e7aa1de22630a2da06d7dc2337bf', 'curl'),
    ('sensing/idealvac-cad/P101238.step',
     'https://www.idealvac.com/files/cad/P101238.step',
     834543, '71f46c30ca667030047bbd04c71208c93a386a2b0ecae978fad801b61c574a60', 'curl'),
    ('sensing/idealvac-cad/P101225.step',
     'https://www.idealvac.com/files/cad/P101225.step',
     96951, 'd8e624dcbf1c97005defdded015334d274944c1a2a8f5176e806978f4e9d791c', 'curl'),
    ('sensing/idealvac-cad/P101972.step',
     'https://www.idealvac.com/files/cad/P101972.step',
     544662, '690bbb75e5a1b508625d3657fe4c9277305977f36e01fe742245ea20b041a443', 'curl'),
    ('sensing/idealvac-cad/P103462.step',
     'https://www.idealvac.com/files/cad/P103462.step',
     34830, '283f583afc48ac731df259f79925c05d9933e77d7f38e5c318e73c5755f4e04d', 'curl'),
    ('sensing/idealvac-cad/P104210.step',
     'https://www.idealvac.com/files/cad/P104210.step',
     67339, '6eef400559c5690f93768ee6b848cbd866e8519f46ac2bc050897478e0544e68', 'curl'),
    ('sensing/idealvac-cad/P108107.step',
     'https://www.idealvac.com/files/cad/P108107.step',
     1216916, '677d95d805f30372e8cfa747a2e8d65307cc5c5e27f73fb04e138d1392185b0c', 'curl'),
    ('sensing/idealvac-pages/tcs.pdf',
     'https://www.idealvac.com/tcs.pdf',
     172733, '3c8e09bac3eed84da86eafb30c0c4dfdb891a118bb78fd24f17d66639ef3ccf3', 'curl'),
    ('sensing/inficon/Datasheet_Adaptor-ISO-KF-Swagelok_en-us.pdf',
     'https://www.inficon.com/media/5475/download/Datasheet_Adaptor-ISO-KF-Swagelok_en-us.pdf?latest=1',
     321441, 'b6e3d29f317520f0a1dc1b65cf6ba03270ebb1f22a3a13e7e85acfa0c14607ca', 'curl'),
    ('sensing/inficon/Datasheet_Metal-Hose-Flexible_en-us.pdf',
     'https://www.inficon.com/media/5656/download/Datasheet_Metal-Hose-Flexible_en-us.pdf?latest=1',
     281305, '1aa9d3150e975c2f2f0e4b6a7a0dcb064d8c49e003a6792108ad65597feceafb', 'curl'),
    ('sensing/inficon/Inficon-Pirani-PSG500-Manual.pdf',
     'https://www.idealvac.com/files/manuals/Inficon-Pirani-PSG500-Manual.pdf',
     605751, 'af43edd662bdbaa90273a509856ee11f39e94c2a75bb446ac3575502e8a3b6da', 'curl'),
    ('sensing/inficon/TDS-PSG-5xx_1633507807.pdf',
     'https://www.neyco.fr/uploads/media/product/0001/07/TDS-PSG-5xx_1633507807.pdf',
     440918, 'b52cd3eda1ea33d7c56f488271e77026baac2e711a6c28265e2abeb9cae4174f', 'curl'),
    ('sensing/jb/DV200N_DataSheet.pdf',
     'https://controlscentral.com/Portals/0/data_sheets/DV200N_DataSheet.pdf',
     427220, '46fa5a4d40c72967b8603250b6bc651df320ad539b425bd15a2467a3d8a04abb', 'curl'),
    ('sensing/jb/JB_Industries_A31656_Manual.pdf',
     'https://econtent.adhq.com/dam/Original/172/JB_Industries_A31656_Manual.pdf',
     3923567, 'c9379b6a967551c539df30d33113a219dacf4c4a46d6ffcfc11e31bec2d901d0', 'curl'),
    ('sensing/macurco/Macurco_6_Series_12_Series_Datasheet.pdf',
     'https://www.gasdetectorsusa.com/GDUSA/download/Macurco_6_Series_12_Series_Datasheet.pdf',
     2138248, 'd8f6dbc72cbf934d3ed1ed30536fb51a7fab44d6ef2b7f5504d92de7f0ec218b', 'curl'),
    ('sensing/macurco/Macurco_OX6_UserManual.pdf',
     'https://www.gasdetectorsusa.com/gdusa/download/Macurco_OX6_UserManual.pdf',
     699260, 'fddcb5ca9aff99a920c0ac8260041a4a89695522928f440ee5a71e19be47ea7e', 'curl'),
    ('sensing/mks/isokf.pdf',
     'https://www.MKS.com/mam/celum/celum_assets/resources/isokf.pdf',
     2815888, '8cf8203081a7e1594f849075c79a64e9a9b9542cd6d715516cb875241e2e37b7', 'curl'),
    # #363 child 4 (read 2026-12-11): the pump-side adapters, valves and fittings
    ('fittings/parker/3501E-H.pdf',
     'https://www.wilson-company.com/images/document/FSC/3501E-H.pdf',
     2468238, '9c872575b47300ee9bc794a5ca7359d76b11f331051a3e30c0af21f51c88b963', 'curl'),
    ('fittings/parker/3501E-J.pdf',
     'https://www.wilson-company.com/images/document/FSC/3501E-J.pdf',
     3106735, '47ab3a32ebaa65599901a1a62d2ff689dca9b9a4eea84444d2dffddc1a24ecdd', 'curl'),
    ('fittings/parker/Parker_EM_Series_Mufflers_Brochure_JEC.pdf',
     'https://catalog.jamiesonequipment.com/Asset/Parker%20EM%20Series%20Mufflers%20Brochure%20JEC.pdf',
     380776, 'f74e25b7a1b0e5b85339cfd6ec6322439c04d0af6c8fc024c0addf8d19f6b3ad', 'curl'),
    ('fittings/dixon/1021608C.PDF',
     'https://api.dixonvalve.com/sites/default/files/dixon_dim_spec/1021608C.PDF',
     116110, '1c1277689250c1e61284338f78015e0814dbe0be9866a3874ea1cc4a0d8f512f', 'curl'),
    ('sensing/pexco/Altaflo-Fluoropolymer-Tubing_productcatalog_Nov2025.pdf',
     'https://www.pexco.com/wp-content/uploads/2025/09/Altaflo-Fluoropolymer-Tubing_productcatalog_Nov2025.pdf',
     1065434, '3934c0f4b8f0c7f8b60d4304d171772c9349408149ccec345328885b05ff651c', 'curl'),
    ('valves/control-devices/control-devices-all-product-catalog.pdf',
     'https://northstock.com/content/product-catalogs/control-devices/control-devices-all-product-catalog.pdf',
     7261907, '5413b3f35d87c928b1b7ad92a0cacd38af07d831a0e205fe963571f2d8c6475f', 'browser'),
    ('argon/harris/harris_gas_distribution_catalog.pdf',
     'https://ch-delivery.lincolnelectric.com/api/public/content/39505c6182c64bc4ad815ef6580f19dc',
     9078594, '644d9e4376c5e3740339e686b14592143425acb2db18851911b6264fb319f944', 'curl'),
]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="/tmp/gv-vendor")
    ap.add_argument("--only", default="", help="comma-separated path prefixes (e.g. mcmaster,fittings/swagelok)")
    a = ap.parse_args()
    root = pathlib.Path(a.dir)
    only = tuple(x for x in a.only.split(",") if x)
    ok = bad = todo = 0
    for rel, url, size, h, how in MANIFEST:
        if only and not rel.startswith(only):
            continue
        p = root / rel
        if not p.exists() and how == "curl":
            p.parent.mkdir(parents=True, exist_ok=True)
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (vendor-file fetch)"})
            try:
                with urllib.request.urlopen(req, timeout=120) as r, open(p, "wb") as f:
                    f.write(r.read())
            except Exception as e:                                    # noqa: BLE001
                print(f"FAIL  {rel}: {e}")
                bad += 1
                continue
        if not p.exists():
            print(f"TODO  {rel}: open {url} in a browser (McMaster: CAD -> 3-D STEP) and save it here")
            todo += 1
            continue
        got = sha256(p)
        if got == h:
            ok += 1
        else:
            print(f"DIFF  {rel}: sha256 {got[:16]}... (2026-12-10: {h[:16]}...), {p.stat().st_size} bytes "
                  f"(was {size})")
            bad += 1
    print(f"{ok} match, {bad} differ or failed, {todo} to fetch by hand")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
