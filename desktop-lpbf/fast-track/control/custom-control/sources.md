# Sources for the custom-control answer (issue 550)

How each source was checked:
- **crossref:** the DOI resolved, and Crossref returned the title, first author, journal, volume and year given here
  (2026-12-17);
- **fetched:** the page was opened and the claim seen on it;
- **snippet:** seen only in search results, so treat it as weaker.

Claims in the README that rest only on a snippet say so, or are worded as a lead.

## Open and custom control in LPBF

| Tag | Source | What it supports | Checked |
|---|---|---|---|
| Martin 2019 | Martin et al., "Dynamics of pore formation during laser powder bed fusion additive manufacturing", *Nat. Commun.* 10, 1987 (2019), [doi:10.1038/s41467-019-10009-2](https://doi.org/10.1038/s41467-019-10009-2) | A power ramp over a few hundred µs at turn points suppresses keyhole pores. The testbed used a 500 W IPG fiber laser and a Nutfield galvo, with a custom NI FPGA module standing in for the scan controller's power output. Mirror position was logged at 1 MHz | fetched, crossref |
| Yeung 2019 | Yeung, Lane, Fox, "Part geometry and conduction-based laser power control for powder bed fusion additive manufacturing", *Addit. Manuf.* 30, 100844 (2019), [doi:10.1016/j.addma.2019.100844](https://doi.org/10.1016/j.addma.2019.100844) | Power set from a geometric conductance factor (solid against powder near the pool) on the NIST AMMT. It cut the variation in melt-pool intensity | crossref; [NIST record](https://www.nist.gov/node/1581676) |
| Yeung 2025 | Yeung et al., "Toward real-time feedback control for powder bed fusion additive manufacturing", *Addit. Manuf.* 114, 105041 (2025), [doi:10.1016/j.addma.2025.105041](https://doi.org/10.1016/j.addma.2025.105041) | NIST AMMT: power corrected about 118 µs after the melt-pool area is measured | crossref; the 118 µs from the [NIST page](https://www.nist.gov/node/1904601) (fetched) |
| Kirschbaum 2025 | Kirschbaum et al. (Okwudire group), [arXiv:2507.12557](https://arxiv.org/abs/2507.12557) (2025) | Vector-level feedforward power on PANDA 11, an open-architecture machine with a 500 W IPG laser, a SCANLAB hurrySCAN with varioSCAN and SCANLAB's Open Interface Extension. Geometric error fell 62 % and porosity 16.5 %. Power schedules were passed as XML | fetched |
| Craeghs 2010 | Craeghs et al., "Feedback control of Layerwise Laser Melting using optical sensors", *Physics Procedia* 5, 505-514 (2010), [doi:10.1016/j.phpro.2010.08.078](https://doi.org/10.1016/j.phpro.2010.08.078) | KU Leuven's real-time melt-pool feedback (camera and photodiode, FPGA) on a custom machine | crossref |
| Renken 2019 | Renken et al., "In-process closed-loop control for stabilising the melt pool temperature in selective laser melting", *Prog. Addit. Manuf.* 4, 411-421 (2019), [doi:10.1007/s40964-019-00083-9](https://doi.org/10.1007/s40964-019-00083-9) | Pyrometer and FPGA closed loop plus feedforward: up to 90 % less melt-pool temperature deviation on a bridge | crossref (title); the 90 % from a snippet |
| Vasileska 2020 | Vasileska et al. (Politecnico di Milano), "Layer-wise control of selective laser melting by means of inline melt pool area measurements", *J. Laser Appl.* 32, 022057 (2020), [doi:10.2351/7.0000108](https://doi.org/10.2351/7.0000108) | Each vector's melt-pool area sets that vector's energy in the next layer | DOI resolves to the title |
| Shkoruta 2021 | Shkoruta, Mishra, Rock, "Real-time image-based feedback control of laser powder bed fusion", *ASME Lett. Dyn. Syst. Control* 2, 021001 (2021), [doi:10.1115/1.4051588](https://doi.org/10.1115/1.4051588) | Laser power from a coaxial melt-pool video stream on RPI's open testbed (2 kHz per a snippet) | crossref (title); rate snippet |
| Shkoruta 2023 | Shkoruta et al., "An empirical model and feedforward control of laser powder bed fusion", *ASME Lett. Dyn. Syst. Control* 3, 041007 (2023), [doi:10.1115/1.4064171](https://doi.org/10.1115/1.4064171) ([arXiv:2201.09978](https://arxiv.org/abs/2201.09978)) | Line-by-line feedforward power suppresses geometry-driven signal deviations | crossref |
| Riensche 2022 | Riensche et al., "Feedforward control of thermal history in laser powder bed fusion", *Mater. Des.* 224, 111351 (2022), [doi:10.1016/j.matdes.2022.111351](https://doi.org/10.1016/j.matdes.2022.111351) | Power and dwell set layer by layer from a thermal model | crossref |
| Lane 2019, 2020 | Lane and Yeung, "Process monitoring dataset from the Additive Manufacturing Metrology Testbed (AMMT)", *J. Res. NIST* 124, 124033 (2019), [doi:10.6028/jres.124.033](https://doi.org/10.6028/jres.124.033); and 125, 125027 (2020), [doi:10.6028/jres.125.027](https://doi.org/10.6028/jres.125.027) | Published command files with coaxial 10 kHz melt-pool imaging and layer images | crossref; contents from a snippet |
| Calta 2018 | Calta et al., "An instrument for in situ time-resolved X-ray imaging and diffraction of laser powder bed fusion additive manufacturing processes", *Rev. Sci. Instrum.* 89, 055101 (2018), [doi:10.1063/1.5017236](https://doi.org/10.1063/1.5017236) | LLNL's open testbed for synchrotron work | DOI resolves to the title |
| Oscillation 2024 | *Prog. Addit. Manuf.* (2024), [doi:10.1007/s40964-024-00899-0](https://link.springer.com/10.1007/s40964-024-00899-0) | Circular beam oscillation on AlSi10Mg, under 0.5 % porosity | snippet |
| RTC4 manual | SCANLAB RTC4 manual Rev. 1.3 e, [p. 13](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=13) | `stop_execution`, or /STOP low for 10 µs, aborts the running list and turns off all laser signals; the mirrors hold where they are. The index lists `laser_on_list` (laser on for a set time) and a wobbel function (pp. 41, 118) | fetched (p. 13); index from a snippet |
| RTC6 | SCANLAB, [RTC6 control boards](https://www.scanlab.de/sites/default/files/2020-08/12_RTC6%20control%20boards.pdf) | Stored jobs run without the PC; Linux and embedded hosts | fetched |
| DTU OpenAM | [DTU-OpenAM/OpenAM-PBF](https://github.com/DTU-OpenAM/OpenAM-PBF); Andersen et al. (2022), the Teensy-based controller in [`../../../edison/answer.md`](../../../edison/answer.md) | An open-source controller for an open PBF machine | snippet; the repo's Edison survey |
| reAM250 | TUM, [reAM250](https://davidwenzler.github.io/reAM250/) | An open-source research machine on Autodesk's Machine Control Framework with a RAYLASE card | snippet |

## Commercial controllers: openness and safeguards

| Tag | Source | What it supports | Checked |
|---|---|---|---|
| EOS-OPEN | EOS, [Software openness in metal additive manufacturing, part 1](https://www.eos.info/content/blog/2025/software-openness-in-metal-additive-manufacturing-part-1) (2025) | Over 200 exposure parameters; validated, locked sets for over 30 materials; third parties build exposure strategies; EOSCONNECT gives REST access to job status and sensor data | fetched |
| EOS Build | EOS store, [EOS Build](https://store.eos.info/products/eos-build) | The Parameter Editor ("laser power, scan speed, hatch distance and layer thickness") comes in the EOS Build plan: an annual license per site, for 1 or 3 years. On cancellation, a standard material set and one EOSPRINT license remain | fetched |
| NSLM | Nikon SLM Solutions, [research institutions](https://nikon-slm-solutions.com/industries/research-institutions/) | "Full control over process parameters" and a material-development module, marketed to research users | fetched |
| Aconity | [aconity-control](https://aconity-control.readthedocs.io/en/latest/overview.html), a community Python wrapper of Aconity's API (AconityMINI) | Start, pause and resume a build; change part parameters for the next layer; layer-wise closed loop from sensor data | fetched |
| Renishaw | Renishaw, [AM software](https://www.renishaw.com/en/additive-manufacturing-software--15255) | QuantAM builds toolpaths slice by slice; DataHUB offers an API for monitoring software | fetched |
| Renishaw points | Porous Inconel 718 on a Renishaw AM250, [arXiv:2308.03536](https://arxiv.org/abs/2308.03536) | Renishaw sets parameters as point distance and exposure time: point-wise exposure is its standard mode | snippet |
| Dyndrite | DEVELOP3D, [Dyndrite and EOS integration](https://develop3d.com/3d-printing/dyndrite-eos-integration/) (November 12, 2025) | Dyndrite LPBF Pro gives "vector-level control over laser speeds, feeds, and exposure strategies on EOS platforms", the M 290 among them, through the EOS Toolpath API alongside the EOS Build plan. Power isn't mentioned | fetched |
| ISO/ASTM 52938-1 | [ISO/ASTM 52938-1:2025](https://www.iso.org/standard/80712.html), *Additive manufacturing of metals: Environment, health and safety, Part 1: Safety requirements for PBF-LB machines* (May 2025, 30 pp.) | The safety standard for laser powder-bed machines: laser radiation (4.8), powder handling (4.11), verification (5). It doesn't apply to machines made before its publication or to explosive atmospheres. Only a preview is free | search and the [ANSI preview](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+ASTM+52938-1-2025.pdf) |
| 21 CFR 1040.10 | [21 CFR 1040.10](https://www.law.cornell.edu/cfr/text/21/1040.10), and FDA's Laser Notice 56 on IEC 60825-1 | What a laser product's maker certifies and reports | snippet |
| Series 3000 | Process Insights, [Series 3000 trace oxygen analyzer](https://www.process-insights.com/products-3/oxygen-analyzers/series-3000-trace-oxygen-analyzer/) and its [datasheet](https://www.process-insights.com/wp-content/uploads/2023/03/Process-Insights_Series-3000_Datasheet_EN_4PP_US_v23.1.pdf) (v23.1) | "Three oxygen alarm relays and one status alarm relay. All four relays are Form C (SPDT) types rated at 10 amps at 115/230 VAC and 30 VDC. The relays are user configurable for fail-safe operation." Outputs 4-20 mA and 0-2 V | fetched (datasheet text) |
| EOS Smart Fusion | EOS, [Smart Fusion: feedback-loop control for homogeneous microstructures](https://www.eos.info/content/blog/2025/smart-fusion-feedback-loop-control-homogeneous-microstructures) (blog, March 24, 2025); EOS store, [EOS Smart Monitoring](https://store.eos.info/products/eos-smart-monitoring) | Smart Fusion compares optical-tomography gray values (EOSTATE Exposure OT) with a material- and process-specific target and "adjusts laser power accordingly on a microvector level in the next layer": layer to layer, not within a layer. It is sold inside EOS Smart Monitoring, with Exposure OT and training: an annual license per machine, a two-year minimum, and an active EOS Build or Build+ plan required | fetched (both) |
| OSHA 2014 | OSHA, [Powderpart citation](https://www.dol.gov/newsroom/releases/osha/osha20140520-2) (2014) | A titanium and aluminum powder fire at an AM shop burned a worker | snippet |

| Therac-25 | Leveson and Turner, "An investigation of the Therac-25 accidents", *Computer* 26(7), 18-41 (1993), [doi:10.1109/MC.1993.274940](https://doi.org/10.1109/MC.1993.274940) | The radiation-therapy machine whose makers dropped the earlier models' hardware interlocks and relied on software; a race condition overdosed patients | crossref |

## Process windows, autonomy and alloys

| Tag | Source | What it supports | Checked |
|---|---|---|---|
| Johnson 2019 | Johnson et al., "Assessing printability maps in additive manufacturing of metal alloys", *Acta Mater.* 176, 199-210 (2019), [doi:10.1016/j.actamat.2019.07.005](https://doi.org/10.1016/j.actamat.2019.07.005) | Printability maps (lack of fusion, balling, keyholing) in power-speed space from single tracks | crossref |
| NiTi maps | [arXiv:2304.04113](https://arxiv.org/abs/2304.04113) | A calibrated NiTi printability map took about 10 days of single tracks; a computed one, 2-3 hours | fetched |
| Gaikwad 2020 | Gaikwad et al., "Heterogeneous sensing and scientific machine learning for quality assurance in laser powder bed fusion: a single-track study", *Addit. Manuf.* 36, 101659 (2020), [doi:10.1016/j.addma.2020.101659](https://doi.org/10.1016/j.addma.2020.101659) | LLNL and Nebraska: pyrometer and high-speed video predict single-track quality across power and speed | crossref |
| Kosiba 2025 | [AAMS 2025 abstract](https://zenodo.org/records/15301681) | Bayesian optimization of AA2024 from 5 Latin-hypercube starting sets to defect-free parts | fetched |
| Ewald 2019 | Ewald et al., "Rapid alloy development of extremely high-alloyed metals using powder blends in laser powder bed fusion", *Materials* 12, 1706 (2019), [doi:10.3390/ma12101706](https://doi.org/10.3390/ma12101706) | In-situ alloying from elemental blends on an AconityMINI with a Ø50 build space and a 400 W single-mode fiber laser | fetched |
| BEAR | Gongora et al., *Sci. Adv.* 6 (2020), [PMC7148087](https://pmc.ncbi.nlm.nih.gov/articles/PMC7148087/) | A self-driving lab on FDM printers: G-code over OctoPrint, a local database, a Gaussian process choosing the next run | fetched |
| AM ARES | Deneault et al., "Toward autonomous additive manufacturing: Bayesian optimization on a 3D printer", *MRS Bull.* 46, 566-575 (2021), [doi:10.1557/s43577-021-00051-1](https://doi.org/10.1557/s43577-021-00051-1) | AFRL's autonomous extrusion printer | crossref |
| GRCop-42 | Fadhel et al., [arXiv:2601.17587](https://arxiv.org/abs/2601.17587) | Bayesian adaptive design found defect-free GRCop-42 by DED in 3 months | fetched |
| PySLM | [PySLM docs](https://pyslm.readthedocs.io/en/latest/) | Slicing, hatching (standard, stripe, island), supports, scan-vector visualization, build-time estimates | fetched |
| libSLM | [drlukeparry/libSLM](https://github.com/drlukeparry/libSLM) | LGPL-2.1, C++ with Python bindings. The translators for commercial build files (Renishaw .mtt, EOS .sli, SLM .slm) are not public; they're given on request | fetched |
| Powder use | [Purdue, Renishaw AM400 RBV](https://engineering.purdue.edu/MMRL/equipment/renishaw-am400); [EPFL LMTM](https://www.epfl.ch/labs/lmtm/?p=62) | A reduced-build-volume kit takes "a few hundred grams"; a Ø30 station runs on about 10 g (the lab's claim) | snippet |

## In this repository

- [`../README.md`](../README.md): the chain, the 26 faults, the field and back-reflection checks (§1.5), the
  closed-loop envelope (§12), the RTC4 choice (§6) and the arrival checks for the laser (§5).
- [`../ftctl/hw/rtc4.py`](../ftctl/hw/rtc4.py): the RTC4 backend. `trace()` and `list_time()` return `None`, and
  `last_error()` returns 0.
- [`../../../analysis/optics/back-reflection/README.md`](../../../analysis/optics/back-reflection/README.md): issue
  451's return estimates.
- [`../../budget-35k/README.md`](../../budget-35k/README.md): the `now` and `later` lists, and the laser safety
  officer's asks of Dec 16.
- [`../../../pareto/process/README.md`](../../../pareto/process/README.md): the scan cards and controllers compared
  (RTC4, RTC5, JCZ DLC-3DP, Mesa with LinuxCNC, OPAL).
- [`../../../doser-line.md`](../../../doser-line.md): three alloys a build on FT-1T3.
