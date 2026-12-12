# Sources for the safety gate

Everything here was read on 2026-12-12 from the runner, unless a line says otherwise. Each rule's source and how it
was read are also in `gate.py`'s `RULES` and in the README's rule table. The vendor reads for `options.csv` are in
[`reads/`](reads), one row per page, with its URL, read time and method.

## Spot checks of the vendor reads

At 2026-12-12T07:39Z, three rows from `reads/` were re-read directly from the runner, and all three matched:

- NoIR YAGW125: "As low as $175.00", in stock, made to order in 7–10 days, OD 7+ at 850–1100 nm, 3000 kW/m² (T2,
  100 s) at 1070 nm.
- Macurco OX-6 at JMAC: "Now: $553.50", "Limited Stock", free shipping, alarm at 19.5 %.
- Dold LG5925-48-61-24 at AutomationDirect: $143.00, "370 Available", 3 NO safety outputs. Its PL isn't on the page.

## Codes and regulations that were read

| Source | What it gave the gate | How it was read |
|---|---|---|
| [Utah HB 45 (2026), enrolled](https://le.utah.gov/Session/2026/bills/enrolled/HB0045.pdf), and [Utah Code 15A-5-103](https://le.utah.gov/xcode/Title15A/Chapter5/C15A-5-S103_2026050620260701.html) | Utah adopts the 2024 IFC as the State Fire Code from 2026-07-01; no amendment to §319 was found | PDF text extracted locally (pdfminer); the code page read directly |
| [IFC 2024 §319 (additive manufacturing), as carried in the 2025 California Fire Code](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing) | §319.2.1 item 4 (inert gas means industrial), 319.3.1 permit, 319.3.2 UL 2011 or field evaluation, 319.3.4 powder evaluation, 319.3.6 NFPA 484, 319.3.7 ancillary equipment, 319.3.8 MAQ, 319.3.9 inert gas, 319.3.12 occupancy | read; ICC's own page ([codes.iccsafe.org](https://codes.iccsafe.org/content/IFC2024P1/chapter-3-general-requirements)) returned HTTP 403. California's text matches the model code for these sections, as far as the UL summary below shows |
| [IFC 2024 §5307 (compressed gases not otherwise regulated), as carried in the 2025 California Fire Code](https://gocodebook.com/library/us/ca/ca-fire-code/chapter-53-compressed-gases/section-5307-compressed-gases-not-otherwise-regulated) | §5307.1 covers asphyxiant gases such as argon. §5307.2 asks for ventilation per §5004.3, run whenever the room is occupied. §5307.2.1: where that ventilation isn't provided, a gas detection system (per §916) or an approved oxygen-depletion alarm, audible and visible in the room. No O₂ set point is given | read (AI-assisted page summary checked against the quoted text) |
| [21 CFR 1040.10](https://www.law.cornell.edu/cfr/text/21/1040.10) (LII) | (a) applicability; (f)(1) housing, (f)(2) interlocks, (f)(3) remote interlock connector, (f)(4) key, (f)(5) emission indicator, (f)(10) manual reset | read; eCFR redirected to a bot check, which was not bypassed |
| [FDA, notices to the laser industry](https://www.fda.gov/radiation-emitting-products/laser-products-and-instruments/notices-laser-industry) | Laser Notice 50 (IEC conformance) withdrawn 2024-12-31 and replaced by Laser Notice 56 | search result summary of FDA's pages |
| [OSHA 1910.399](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.399) | "Acceptable": listed, or custom-made equipment shown safe by its maker's test data, which the employer keeps | read |
| [OSHA 1910.134](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134) | oxygen-deficient atmosphere: below 19.5 % O₂; respirator program | read |
| [OSHA 1910.147](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147) | lockout for service on the machine. (a)(2)(iii)(A): cord-and-plug equipment is excluded when it is unplugged and the plug stays under the servicer's exclusive control. (c)(2)(iii): new machines' energy isolating devices "shall be designed to accept a lockout device". (b): a manually operated circuit breaker and a disconnect switch are energy isolating devices; push buttons and selector switches are not. Gate 1.9's ELE-05 rests on these: a hardwired circuit has no plug, so it needs a lockable disconnect or breaker | read (re-read 2026-12-12 for 1.9, through an AI page summary that quoted (c)(2)(iii) in full) |

## Not read (paywalled, behind a login, or blocked)

- **BYU's laser safety program** ([risk.byu.edu](https://risk.byu.edu/ehs/shp/laser-safety)): needs a BYU login.
- **ANSI Z136.1-2022 and Z136.9-2013:** paywalled. Their working parts were read through university laser manuals,
  via PR 266's source log, and through DOE's guidance below.
- **IEC 60825-1:2014 and IEC 60825-4:** paywalled. The Class 1 limit of 1.95 mW at 1070 nm is quoted from secondary
  sources.
- **ISO 13849-1:2023, ISO 13849-2 and ISO 14119:2024:** paywalled. PL d is our risk-graph estimate (S2-F1-P2).
- **NFPA 484, 652, 660, 69, 77, 79, 790 and 791:** paywalled. Their content came through IFC §319, the NFPA 484
  committee record (via Edison), and university manuals.
- **UL 508A and UL 2011:** paywalled.
- **IFC 2024 §5004.3 (ventilation of hazardous-material storage and use areas):** ICC's page returned HTTP 403.
  §5307.2 points to it.
- **Which metals nitrogen can't inert (gate 1.10 and 1.11, GAS-06):** no public standard was found that says it outright.
  NFPA 484 and 69, where it would sit, are paywalled. A search summary of
  [AIST's *Safety First*, November 2020](https://www.aist.org/AIST/aist/AIST/Publications/safety%20first/Safety-First-November-2020.pdf)
  says the cover gas must not react with the material and that some metals react with nitrogen, so argon is the
  better choice (not read in full). The National Oceanic and Atmospheric Administration's CAMEO datasheet for
  magnesium powder doesn't mention nitrogen. So GAS-06's "argon for every reactive powder" (1.11; 1.10 named
  titanium, magnesium, zirconium and lithium) is a conservative program rule, not a cited requirement. Aluminum dust
  has a limiting O₂ concentration of about 8 % in nitrogen (Reding and Shiflett 2018, below), so nitrogen may well
  serve for aluminum; the gate doesn't try to decide that.

## Institutional practice for unlisted lab equipment

| Source | What it says | How it was read |
|---|---|---|
| [Penn EHRS, Electrical Safety: Research Labs and Support Shops](https://ehrs.upenn.edu/sites/default/files/inline-files/Electrical%20Safety%20-%20Research%20Labs%20and%20Support%20Shops_2.pdf) | NRTL-listed equipment is used whenever available. Equipment the lab builds or modifies is field-evaluated by the lab's designated competent person and documented on a custom-equipment form | PDF read |
| [SLAC, electrical requirements for unlisted equipment](https://www-group.slac.stanford.edu/esh/eshmanual/references/electricalReqEquipUnlistedProcure.pdf) | before first energization: listed by an NRTL, or field-evaluated under NFPA 791 by an NRTL or an NFPA 790 field evaluation body | PDF read |
| [UL, field evaluations](https://www.ul.com/services/field-evaluations) | the label is applied on site if the equipment complies; no price or duration published | read |
| [UL, code requirements for industrial AM equipment](https://www.ul.com/thecodeauthority/knowledgecenter/code-requirements-industrial-additive-manufacturing-and-3d-printing-equipment) | summary of IFC §319 and the UL 2011 route | read |
| Virginia Tech procurement, [UL equipment evaluation overview](https://www.procurement.vt.edu/content/dam/procurement_vt_edu/procedures/ul-equipment-evaluation-overview.pdf) | about $2,500 for a field evaluation | **search snippet only, unverified:** the PDF returned 404 |

## Literature (Edison, task `7b2fd203`)

[`desktop-lpbf/edison/pareto-safety-approval/`](../../edison/pareto-safety-approval) holds the query, the answer, the
references and the whole trajectory. The parts the gate uses:

- **Woods, Casson, King and Roth (2023)**, *Guidance on laser safety requirements for laser safety programs at DOE
  facilities*, ILSC 2023, [doi:10.2351/7.0001452](https://doi.org/10.2351/7.0001452). It covers LSO approval of
  user-built Class 1 enclosures with embedded Class 3B/4 lasers: measured classification, rated enclosure materials and
  viewports, interlock rules, labels, documentation and training. It records an in-house FDA provision for DOE
  facilities only (Laser Notice 14).
- **The NFPA 484 Technical Committee's second-draft record (2020):** the UL 2011 / field-evaluation route for AM
  printers, vacuum and housekeeping rules, and the doubled Kst for aluminum unless tested in a 1 m³ vessel.
- **Reding and Shiflett (2018)**, *Metal dust explosion hazards: a technical review*, Ind. Eng. Chem. Res. 57,
  11473, [doi:10.1021/acs.iecr.8b02465](https://doi.org/10.1021/acs.iecr.8b02465). Gives a limiting O₂ concentration
  for aluminum dust in nitrogen of about 8 %.
- **Edison's own estimates** (field evaluation $5,000–25,000+ and 4–16 weeks, permits 4–12 weeks, DHA $5,000–30,000)
  have no source. The gate uses them only to widen its ranges.
- **Edison's claim that Laser Notice 50 covers research builds is wrong.** See the FDA line above.

## Literature on passive guards (Edison, task `d071c346`)

[`desktop-lpbf/edison/pareto-safety-guards/`](../../edison/pareto-safety-guards) holds the query, the answer, the
references and the whole trajectory (contact e-mails and phone numbers quoted from the papers are redacted). It
checks gate 1.7's beam-catch screening (`guard_screen`, LAS-13; 1.8 changed the plate properties, below):

- **Wolfrum et al. (2025)**, *Standardization of high-energy laser impact tests with respect to temperature,
  reflection and perforation time*, Meas. Sci. Technol., [doi:10.1088/1361-6501/adb171](https://doi.org/10.1088/1361-6501/adb171).
  Polished 10 mm aluminum alloy under a 10 mm spot at 1030/1070 nm wasn't perforated at 0.5 kW or 1.5 kW; at 5 kW it
  was, after 45–57.5 s. This supports the screening's credit for 1/4 in. 6061 at 300–500 W.
- **Lugauer, Moosbauer and Zaeh**, on the statistics of protection times for passive laser safety barriers (IEC
  60825-4 testing): 1.5 mm coated steel failed in 11.5–23 s at 3–7 kW under 60–80 mm spots. They warn against
  designing guards from irradiance alone.
- **Keyhole thresholds.** About 100 kW/cm² for steels at 1 µm (Kleine 2010,
  [doi:10.17638/00001295](https://doi.org/10.17638/00001295)). For aluminum, a P/d of about 3–4 kW/mm (Guo et al.
  2020, [doi:10.1063/1.5132776](https://doi.org/10.1063/1.5132776)). FT-1's stalled beam at deck level (about 70 kW/cm²
  at 300 W, a 1 mm spot) is in conduction mode, where the screening's model applies. Edison writes that Okon (2023)'s
  ">10⁶ W/cm²" is ">100 kW/cm²". That is wrong: 10⁶ W/cm² is 1,000 kW/cm².
- **Absorptance at 1053–1070 nm** (Bergström, Powell and Kaplan 2007; Rubenchik et al. 2014,
  [doi:10.1117/1.oe.53.12.122506](https://doi.org/10.1117/1.oe.53.12.122506); Volpp 2023,
  [doi:10.2139/ssrn.4243716](https://doi.org/10.2139/ssrn.4243716)):
  - mild steel: 52 % cold-rolled, 86–88 % with mill scale or rust;
  - 304/316 stainless: 37 % cold-rolled, 56 % hot-rolled;
  - iron, solid or molten: 35–38 %.

  1.7's hot values (0.40 aluminum, 0.60 steels) were upper values for clean metal but not for mild steel with mill
  scale, so gate 1.8 takes 0.86 for mild steel (3 mm then holds to about 330 W rather than 470 W) and keeps 0.60 for
  304. Even at 0.37, 3 mm 304 holds only to about 230 W by the screening, so it still fails at 300 W.
- **Aluminum alloy properties** (gate 1.8's envelope, after the second review noted that 1.7's "aluminum" was 6061,
  and 5083 or 7075 plate holds less). Typical values, read through search results on 2026-12-12, not the full
  sheets: 6061-T6 solidus 582 °C and 167 W/m·K (ASM sheet via MatWeb, Aluminum Association typical values; copy at
  [Quickparts](https://quickparts.com/wp-content/uploads/2024/05/Aluminum-6061.pdf)); 7075-T6 solidus 477 °C and
  130 W/m·K (same source,
  [copy](https://quickparts.com/wp-content/uploads/2024/05/Aluminum-7075.pdf)); 5083 117 W/m·K at 25 °C
  ([Atlas Steels data sheet](https://atlassteels.com.au/wp-content/uploads/2021/08/Aluminium-Alloy-5083-Data-Sheet-24-06-21.pdf)),
  with a solidus of 570–591 °C depending on the source. The envelope pairs the lowest conductivity (5083) with the
  lowest solidus (7075): 1/4 in. holds to ~1.3 kW by the screening, where 6061 holds to ~2.2 kW. The sheets say the
  Association's typical values are not for design; a screening is what they're used for here.
- **Copper's hot absorptance** of 0.80 (gate 1.8) assumes a black oxide surface. No measurement at 1070 nm was read;
  1.7 assumed 0.40, aluminum's value.
- **IEC 60825-4** asks for a test, not a calculation: T1 = 30,000 s, T2 = 100 s, T3 = 10 s, and a protection time of
  0.7 (μ − 3σ) from at least six samples. That is why the LSO request asks whether a burn test is wanted.

## Repo sources

- [`desktop-lpbf/safety_calcs.py`](../../safety_calcs.py) and [`safety.md`](../../safety.md) (PR 266): the laser,
  burn-through and argon methods.
- [`fast-track/day0/lso_numbers.py`](../../fast-track/day0/lso_numbers.py): the 400 W numbers that `nhz.py`
  reproduces at 300 W.
- [`fast-track/day0/cb154-facility.md`](../../fast-track/day0/cb154-facility.md): CB 154's circuits, air, glovebox,
  vacuum and enclosure air.
- [`fast-track/cad/`](../../fast-track/cad) and [`process/out/ft1t3-optics.md`](../../fast-track/process/out/ft1t3-optics.md):
  box, deck, window and scan-field geometry.
- [`fast-track/parts.csv`](../../fast-track/parts.csv) and [`control/README.md`](../../fast-track/control/README.md):
  FT-1's safety parts and interlock chain.
- PR 419's [`fast-track/day0/safety_kit.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/ft-safety-kit-20261212/desktop-lpbf/fast-track/day0/safety_kit.py)
  and [`safety-kit-numbers.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/ft-safety-kit-20261212/desktop-lpbf/fast-track/day0/safety-kit-numbers.md)
  (issue 412, branch `claude/ft-safety-kit-20261212` at `4637f2bb`, read 2026-12-12): the EN 12254 beam-size factor
  that gate 1.13 uses for panels and windows (§D), and the EN 207 damage ratings of FT-1's LG1 eyewear (§B), which the
  gate doesn't check (README, Limits). Gate 1.13's `rating_irradiance_w_cm2` reproduces §D's 1 mm equivalents.

## The beam-size factor (gate 1.13)

- Gappenach et al. 2015, [doi:10.1515/aot-2015-0043](https://doi.org/10.1515/aot-2015-0043) (Advanced Optical
  Technologies): F(d) = d^1.2233 for the beam-diameter dependence of laser-protection filters, d the 1/e diameter in
  mm, 1–15 mm. Read through PR 419, which cites it; the paper itself wasn't read. It was fitted on eyewear plastics,
  so applying it to panels and windows is an estimate (PR 419's and this gate's).
- EN 12254 and EN 207: paywalled. That EN 12254 tests a screen with a 1 mm beam, and that its power density is the
  power over the 1/e area, come from PR 419 and the makers' pages (LSI states its 4,000 W/cm² for a 1 mm beam).
