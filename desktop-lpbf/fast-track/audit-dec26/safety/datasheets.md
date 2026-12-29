# Data-sheet facts for the LPBF safety audit

> **Where this file comes from.** A helper agent compiled it from the web for the FT-1 safety audit of Dec 26
> (issue 664): makers' data sheets. Each entry says whether the source was opened and read, relayed by a fetch tool, seen only in a
> search result, or recalled from memory. Nothing here was read by the auditor at first hand; the audit's README names
> the entries it relies on.


Compiled 2026-12-28 from web sources only. US spelling.

How each source was read (used in the "Confidence" column and in every section):

- **Direct**: I downloaded the PDF and extracted its text myself (or viewed the rendered page). Quotes are exact.
- **Fetch tool**: read through the web-fetch tool, which returns short verbatim fragments (under about 120
  characters each). Fragments of one sentence are joined here with ` | `. I could not view the page image, so
  table cells could not always be tied to a row; this is said where it matters.
- **Search extract**: I only have a search engine's extract of the document. Not read by me. Treat as unverified.
- "Maker's document, reseller-hosted" means the maker's own PDF, served from a distributor's site.

## Summary table

| # | Part | Three most safety-relevant facts | Confidence |
|---|---|---|---|
| 1a | Hubbell-Wiegmann SSN4161208 | (1) Hubbell's current catalog (2021 and 2023 editions), spec sheet and product page give **no gauge**: "Bodies and doors fabricated from 304 or 316L stainless steel". Only an older Wiegmann catalog page (about 2010-2012) says "14 gauge". Nothing says 16 gauge; no decimal thickness is published. (2) Alloy 304 (the "A" suffix part is 316L); door held by stainless screw clamps plus hasp, "poured in place gasket" (older page: polyurethane), no temperature rating given. (3) No inner panel ("Back panels must be ordered separately"), collar studs provided; weight 24 lb. | Maker's documents read directly (spec sheet, two catalog editions); 14 gauge from an older maker's page hosted by a distributor; clamp count and hinge type only from the catalog photo |
| 1b | Saginaw SCE-16EL1208SSLP | (1) "0.075 In. stainless steel Type 304" confirmed for the series (maker's page print for the 6-in-deep sibling; reseller sheets for the exact part). (2) Closes with **one** quarter-turn latch, screwdriver-operated; two concealed hinges. (3) Subpanel not included; collar studs 3/8-16. | Maker's page for the exact part is script-rendered and could not be read; maker's print for sibling part + reseller cut sheet and maker's drawing for the exact part |
| 2 | IPG YLR-Series User Guide (P21-010078 Rev A, 2012) | (1) Opening the interlock removes power to the diodes **and** switches off the internal main power supply; response "500 ms under normal conditions", "≤1000 ms" if one discharge channel has failed. (2) "ISO 13849-1 Cat 3 PL d"; B10d value garbled in the text layer (reads as 10^7), "50 cycles/min" max. One pair open: supply cannot be switched on again "until the second pair is opened and then both pairs are closed". (3) Loop contacts: "potential free contacts only ... rated to > 1A /24 VDC". Nothing on the **YLR-400-SM-EOS** variant was found anywhere. | Maker's document on ManualsLib, read through the fetch tool (short quotes, tables scrambled); EOS variant NOT FOUND |
| 3 | Omron G9SE-201 | (1) "Response time (ON to OFF state) 15 ms Max." including bounce. (2) Operating time 100 ms max (500 ms max during non-regular self-diagnosis); safety outputs DPST-NO, 250 VAC 5 A / 30 VDC 5 A resistive, DC13 24 VDC 1.5 A, minimum load 24 VDC 4 mA. (3) Certified "PL e Safety Category 4", SIL3, but only if wiring prevents a short between the safety-input wires; X1 is a non-safety PNP output, 100 mA. No selectable cross-fault setting is described; PFHd not published in these documents. | Maker's data sheet (reseller-hosted) and maker's instruction sheet (Omron Europe), both read directly |
| 4 | Sensata / Airpax 67L075 | (1) "L = Limit (open on rise)", "F = Fan (close on rise)": a 67L is closed when cold and opens on temperature rise. (2) Opens at 75 °C ±5 °C; recloses at least 4 °C lower and no lower than 50 °C. (3) 0.5 A resistive at 48 VDC (20,000 cycles), gold contacts down to 0.001 A at 5 VDC; copper tab is insulated from the terminals (1480 VAC, 1 s). | Maker's data sheet (rev 2/15/18), reseller-hosted, read directly |
| 5 | Omron D4NS-2CF + D4DS-K1 | (1) -2CF = G1/2 conduit, "2NC/1NO" slow-action (the final F is the head direction, not the contact code); "NC contacts 11-12 and 21-22 have a certified direct opening mechanism". (2) Direct opening needs "60 N min." and "10 mm min."; pretravel "6±3 mm"; key extraction force "30 N max.". (3) Key insertion radius with D4DS-K1 "R ≥ 200" mm in both directions; mechanical durability 1,000,000 operations min. B10d not in the data sheet. | Maker's data sheet (2015, Omron's asset server) read directly |
| 6a | IDEC XW1E-BV403M-R | (1) This exact part number is **not** in the two IDEC part tables I could read (they list BV402M-R = 2NC, BV413M-R = 1NO+3NC, BV404M-R = 4NC, and "3NC ... XW1E-BV403M-RH-EMO"); 3NC with no NO is from a reseller listing plus the numbering pattern. (2) "Direct opening action mechanism (IEC60947-5-5, 5.2, IEC60947-5-1, Annex K)", 80 N / 4 mm. (3) "Push-to-lock, Pull or Turn-to-reset"; mechanical life 250,000 operations min. B10d NOT FOUND. | Maker's catalog (2012, reseller-hosted) and maker's 2019 brochure read directly; contact count for this exact part: reseller + pattern |
| 6b | IDEC HW1K-2PB11 | (1) By IDEC's ordering key: "2" = 2-position maintained (90°), "B" = key "Removable in left only", "11" = 1NO-1NC. (2) The "P" is not in the key I read (resellers describe P versions as push-in terminals). (3) Direct opening of its contacts: NOT FOUND. | Maker's catalog page (APAC edition, reseller-hosted) read directly; "P" from reseller |
| 7 | Macurco OX-6 | (1) Range 0-25 % v/v; low alarm default 19.5 % (selectable disabled/18.5/19/19.5/20/20.5), high alarm fixed at 23.5 %. (2) Alarm relay 0.5 A 120 V, configurable N.O. (default) or N.C., described as "activated" on alarm and on any internal fault (with 24 mA on the loop); behavior on loss of power is not stated. (3) Mount "at breathing level, about 5 feet (1.5 meters) above the floor"; no argon-specific guidance, no response time, no fixed calibration interval; sensor life 2-3 years. | Maker's user instructions (Rev 02.13.2015), reseller-hosted, read directly; current revision on the maker's site not located |
| 8 | Thorlabs LG1 | (1) Spec sheet extract: ">950 – 1080 nm" OD "7+", "D LB6", "IRM LB7" (so 1070 nm is covered, 10 nm inside the band edge; a Thorlabs selection guide puts the edge at 1070 nm). (2) D LB6 in 315-1400 nm = 10^7 W/m² (1 kW/cm²), tested for 5 s: a 400 W beam under about 7 mm diameter exceeds that. (3) Any Thorlabs statement about direct exposure: NOT FOUND. | Maker's pages could not be opened; **search extract** of the spec sheet only; EN 207 figures secondary / from memory |
| 9 | Kentek TRAP-IT ABD-2CNP | (1) "Maximum average power: 1,000 watts". (2) "Maximum damage threshold: 150 watts/cm²" (400 W needs a spot of at least about 18 mm diameter). (3) Water flow for 201-500 W: "3/4 gallon per minute [2.83 litters]", max 50 psi; target 2.00 in (50.8 mm). | Kentek-branded drawing of the with-stand version (ABD-2C), distributor-hosted, read directly from the rendered page; Kentek's store returned 403 |
| 10 | SCANLAB hurrySCAN 25 | (1) XY2-100 version returns status only on the differential STATUS pair (pins 6/19). (2) Discrete PWROK / TEMPOK / POSACK lines exist only on the analog-interface version. (3) Mirror behavior on loss of supply or signal: NOT FOUND. | Maker's pin-out sheet read directly; manual not found |

---

## 1. Hubbell-Wiegmann SSN4161208 (and Saginaw SCE-16EL1208SSLP)

### 1a. SSN4161208

**Sources**

- S1. "SSN4161208 by Wiegmann, N4X Single Door Wall-Mount Clamp 16X12X8 304 Stainless Steel" (Hubbell spec sheet,
  generated 8/14/2018), <https://hubbellcdn.com/specsheet/SSN4161208.pdf>, pp. 1-2. Direct. (The fetch tool got 403;
  a normal download worked.)
- S2. Hubbell Wiegmann catalog, Section E, full-catalog file (PDF dated 2023-08/09),
  <https://hubbellcdn.com/catalogfull/WIEG_SectionE_FullCat.pdf>, catalog p. E36 (PDF p. 36), "SSN4 SERIES ENCLOSURES,
  NEMA 4X SINGLE DOOR WALL-MOUNT". Direct. The 2021 edition
  (<https://hubbellcdn.com/ohwassets/HCI/Wiegmann/catalog-pages/SectionE_Rev1.pdf>, p. E34) has the same wording.
- S3. Older Wiegmann catalog page E28 (PDF title "2010_Wieg", created 2012-06-12, footer www.hubbell-wiegmann.com),
  hosted by a distributor: <https://assets.usesi.com/product-media/brochures/USESI_109097_brochure.pdf>. Direct.
  Maker's document, reseller-hosted, superseded.
- S4. Hubbell's current product page for the exact part,
  <https://www.hubbell.com/wiegmann/en/products/n4x-single-door-wall-mount-clamp-16x12x8-304-stainless-steel/p/273283>.
  Direct. It shows "Catalog ID: SSN4161208", "Latches Type: Clamps", "Material: Stainless Steel", "Mounting Type:
  External Mounting Feet", "Weight: 24 lb", and no gauge or thickness.
- Also searched for the word "gauge": Hubbell's 2017 Section E
  (<https://hubbellcdn.com/ohwassets/HCI/Wiegmann/catalog-pages/WIEGMANN_CATALOG_2017_Section_E1.pdf>) and its 2016
  NEMA 4X brochure (<https://hubbellcdn.com/brochure/NEMA_4X_SS_ALUM_ENCLOSURES.pdf>). Neither gives a gauge for the
  SSN4 series. So the maker has not published a gauge for this series since at least 2016-2017.

| Item | Value as stated | Source |
|---|---|---|
| Body and door gauge (current) | "Bodies and doors fabricated from 304 or 316L stainless steel" (no gauge, no thickness) | S2 p. E36; same in 2021 edition p. E34 |
| Body and door gauge (older page) | "Bodies and doors fabricated from 14 gauge type 304 or 316L stainless steel." | S3 p. E28 |
| Gauge by size range | No size rule is given in any of the three documents. The older page states 14 gauge for the whole series, so it applies to 16 x 12 x 8. Only stiffeners vary with size: "Door and body stiffeners are added in larger enclosures for extra rigidity" (S2); the older table row for SSN4161208 shows stiffener door "No", body "No" (S3). | S2, S3 |
| Thickness in inches / mm | NOT FOUND. The maker never states a decimal thickness. From memory, unverified: 14 gauge stainless (US Standard gauge) is nominally 0.0781 in (1.98 mm); 14 gauge carbon steel (Manufacturers' Standard) is 0.0747 in (1.90 mm). Measure the box. | - |
| Alloy | Spec sheet: "Material: 304 Stainless Steel". Catalog columns "304 SS" = SSN4161208, "316L SS" = SSN4161208A. | S1 p. 1; S2 p. E36 |
| Door closure | "Latches Type: Clamps" (S1). "Quick and easy to operate stainless steel door clamps are provided"; "Hasp and staple are provided for padlocking" (S2). | S1, S2 |
| Number of clamps | NOT stated in text. The catalog photo of the sibling SSN4161206 (16 x 12 x 6) on p. E36 appears to show four screw clamps (one top, two on the opening side, one bottom) plus the hasp. Read from a photo of a sibling size, so check the part. | S2 p. E36 photo |
| Hinge type | NOT stated in the SSN4 text of S2 or S3. The same photo shows a continuous (piano-type) hinge with exposed knuckles on the side opposite the clamps. | S2 p. E36 photo |
| Door lip | "Rolled lip around three sides of the door and all sides of the enclosure opening to exclude liquids and contaminants" | S2 |
| Seams | "Seams are continuously welded and ground smooth" (S2); older: "Continuously plasma welded seams" (S3) | S2, S3 |
| Gasket | "Doors are sealed with a poured in place gasket" (S2); older page: "Doors are sealed with poured-in-place polyurethane gasket" (S3). Temperature rating: NOT FOUND. | S2, S3 |
| Inner panel and studs | "Collar studs for mounting optional back panels are provided"; "*Back panels must be ordered separately." Row: "SSN4161208 / SSN4161208A / 16.00x12.00x8.00 (406x305x203) / NP1612 / NP1612SS / NP1612G / 13.00x 9.00 (330x229)". | S2 p. E36 |
| Other | "External mounting feet are provided"; "Grounding provisions are provided"; older page also "Print pocket is provided". | S2, S3 |
| Weight | "Weight: 24 lb" | S1 p. 1 |
| Ratings | "cULus, Type 3R, 4, 4X, 12 & 13"; "NEMA/EEMAC Type 3R, 4, 4X, 12 & 13"; "IEC 60529, IP66" | S2 |

### 1b. Saginaw SCE-16EL1208SSLP

**Sources**

- Saginaw's own page for the exact part, <https://www.saginawcontrol.com/partnumber_info/?n=SCE-16EL1208SSLP>, is
  filled in by script; the download is an empty shell. Not read.
- G1. Print of Saginaw's own page for the sibling SCE-16EL1206SSLP (same series, 6 in deep), dated 7/14/2021, header
  `https://www.saginawcontrol.com/partnumber_info/?n=SCE-16EL1206SSLP`, hosted at
  <https://www.cochranesupply.com/media/assets/product/documents/Saginaw/SCE-16EL1206SSLP.pdf>. Direct. It lists
  "SCE-16EL1208SSLP S.S. EL Enclosure" under "Similar Part Numbers".
- G2. AutomationDirect cut sheet for the exact part (reseller), generated July 16, 2024,
  <https://cdn.automationdirect.com/static/specs/cutsheet/SCE-16EL1208SSLP_cutsheet.pdf>. Direct.
- G3. Saginaw drawing for the exact part (title block "SAGINAW CONTROL & ENGINEERING SCE-16EL1208SSLP"), hosted at
  <https://cdn.automationdirect.com/static/drawings/SCE-16EL1208SSLP.pdf>. Direct.
- G4. "SCE-EL Series" sheet hosted by Omega (reseller, 2012), <https://assets.dwyeromega.com/spec/SCE_EL.pdf>. Direct.

| Item | Value as stated | Source |
|---|---|---|
| Wall | "0.075 In. stainless steel Type 304." (0.075 in = 1.905 mm, my conversion). Saginaw does not name a gauge. | G1 "Construction"; G4 says "0.075" Stainless Steel Type 304" |
| Claim "0.075 in 304" | **Confirmed** for the series; not read on a maker's page for the exact 8-in-deep part. | G1, G2 ("Material 304 stainless steel") |
| Door closure | "Black quarter turn latches."; "Latches are opened or closed with a screwdriver (optional tamper-resistant inserts are available)." Exact part: "Latch Type 1/4-turn semi-flush latch", "Number Of Latches 1", "Padlockable No". | G1; G2; G3 labels "1/4-TURN LATCH" |
| Hinges | "Stainless steel concealed hinges."; "Removable and interchangeable doors."; exact part: "Hinge Type Concealed hinges", "Number of Hinges Per Door 2". | G1; G2 |
| Gasket | "Pour in place oil & water resistant gasket". Temperature rating: NOT FOUND. | G1 |
| Door opening | "Flange trough collar around all sides of door opening." | G1 |
| Panel and studs | "Collar studs 3/8-16 provided for mounting optional panels."; exact part: "Subpanel: Purchase subpanel separately"; drawing: "SUBPANEL NOT INCLUDED", "8.30 USABLE DEPTH". | G1; G2; G3 |
| Weight | NOT FOUND for the 1208. The 6-in-deep sibling shows "Est. Ship Weight: 17.00 lbs". | G1 |
| Ratings | "NEMA Type 3R, 4, 4X, 12 and Type 13"; "UL Listed Type 3R, 4, 4X and 12"; "IP 66" | G1 |

---

## 2. IPG Photonics YLR-Series User Guide

**Source.** "YLR-Series User Guide", IPG Photonics, cover text "P21-010078", "REV. A", "02/07/2012", "DCO 524"; 102
pages; ManualsLib copy, <https://www.manualslib.com/manual/1315720/Ipg-Ylr-Series.html> (add `?page=N`). Printed
page = viewer page minus 14. **Fetch tool only**: a direct download is blocked, so quotes are short fragments and the
two pin-out tables came through with their columns interleaved. ManualsHive's copy sits behind a bot check (not
attempted further); manuals.online returned 403/404. I did not find the guide on IPG's own site.

**Everything in this section is generic to the YLR series of that generation (24-pin plus 8-pin interface).** Nothing
is specific to the EOS variant; see the end of the section.

### Interlock

| Item | Value as stated | Where |
|---|---|---|
| Type | "YLR lasers incorporate an interlock safety circuit that utilizes a dual channel system with monitored output \| and manual reset." | printed p. 29 (viewer 43), "Interlock Description" |
| What is removed (diodes) | "Upon opening the interlock, the safety circuit will open and power to the laser diodes will \| be removed." | p. 29 |
| What is removed (supply) | "When the interlock is opened or a fault is detected, the laser diodes will be disconnected from the main power supply" ... "Power Supply Active signal will go to a low state." | p. 29 |
| Main supply | "To have a possibility of the internal main power supply activation it is necessary to close the \| dual channel interlock (pin1 is connected with pin4 and pin2 is connected with pin3)." "Otherwise, the internal main power supply is switched off and the emission cannot be turned on." | p. 30 (viewer 44), Table 4 note 1 |
| Response time, normal | "Interlock response time (500 ms under normal conditions) \| must be additionally considered to ensure the safe state of the device." Table 4 also contains a cell "< 500 ms" (the tool could not tie it to a row; its position fits the interlock rows). | p. 31 (viewer 45) footnote 1; p. 30 Table 4 |
| Response time, single fault | "If one of the two discharging channels fails (single fault condition) the interlock response time will be \| increased to ≤1000 ms." | p. 30, Table 4 note 3 |
| ISO 13849 | "Interlock safety circuit is designed for emergency shutdown according to ISO 13849-1 Cat 3 PL d with B \| 10d" then, garbled, "7 of 10", then "and absolute maxim frequency of safety interlock operations 50 cycles/min based on specifications for electro-mechanical components used in the circuit." | p. 29 |
| B10d | The text layer has a displaced superscript: it reads "B10d ... 7 ... of 10", which is almost certainly "B10d of 10^7". **Reconstruction, not confirmed against the page image.** | p. 29 |
| Standards table | Functional safety: "EN ISO 13849-1:2008 + A1:2009", "Cat.3 / PL d". | printed p. 1 (viewer 15) |
| Table 4 cell | "Emergency shutdown according to EN 954-1 or \| ISO 13849-1 Cat.3 PL d. The 24VDC signal will \| be isolated from the laser system." | p. 30 |
| One channel open, other closed | "Once either of these connection pairs is opened, it is impossible to switch the lasers power supply on \| until the second pair is opened and then both pairs are closed." | p. 30, Table 4 note 1 |
| Latching | "A detected fault will be latched and onboard relays will open the monitored manual reset loop \| thus preventing the laser from being restarted until the fault is addressed." | p. 29 |
| Shorted channel or START | "If a fault is detected, such as a shorted interlock channel" (the sentence goes on to say the safety circuit will not reset until the fault is corrected; that part is the tool's paraphrase). "In the case of a shorted remote START pushbutton (this is the equivalent of holding the START" ... "the circuit will not reset when the interlocks are closed." | p. 29 |
| Contact rating | "Connection of potential free contacts only. External contact closure must be rated to > 1A /24 VDC." The interlock rows also show "24 VDC" and "<1A" cells (row mapping uncertain). | p. 30, Table 4 note 2 |
| Wiring | Minimum 18 AWG up to 15 m, maximum 30 m, overall shield (tool's paraphrase, not a quote). | p. 29 |

### Key switch, remote key, remote start, E-stop

| Item | Value as stated | Where |
|---|---|---|
| Key switch | "3-position key switch controls the laser operation mode:" "Left position – Remote mode, Central position – laser Off, Right position – Local mode." | printed p. 20 (viewer 34) |
| Remote key | Table 4: "Provides AC power to the laser in REMOTE mode". Procedure: "Close contact pins eight and nine to provide remote keyswitch function." | p. 30; p. 32 (viewer 46) |
| Remote start | Table 4: "Activates the internal main power supply in REMOTE mode". Procedure: "Make momentary closure of pins 10 and 11 to activate the main power supply." | p. 30; p. 32 |
| START (local) | "Press the START button to turn the main power supply on." | p. 32 |
| Front-panel E-stop | "Temporarily suspends power to the laser module." "When active, main DC power supply is disabled." | p. 20 |
| 8-pin connector, pins 1-4 | "Direct connection to E-Stop push- \| button on the front panel. If E-Stop on \| the front panel is pressed, channels 3 \| and 4 are open." These are the E-stop button's own contacts brought out, not an input. | p. 31, Table 5 |
| 8-pin connector, pins 5-6 | PS_Active1/2: "A high condition indicates that the \| internal main power supply is active." | p. 31, Table 5 |
| Table 5 values | Cells "< 250 VDC", "24 VDC", "<3A", "100mA", "120 ms" are present, but the tool could not tie them to rows. | p. 31 |

Pin numbers for the remote key and remote start are taken from the sentences on p. 32, because the tool's reading of
Table 4 was off by one pin in places.

### EMOFF, emission enable, modulation and gate timing

| Item | Value as stated | Where |
|---|---|---|
| "EMOFF" | The word does not appear on the pages read (it is not a pin name in this guide). NOT FOUND. | - |
| Emission enable, pin 18 | "Positive edge activates emission in REMOTE mode"; "To use this pin external emission control must be enabled (ELE command)." | p. 30, Table 4 and note 5 |
| Modulation, pins 15-16 | "5 -24 VDC Input"; "Return for signal on pin 15". "Laser emission is turned on/off by the user-generated "modulation" signal applied to pins 15-16 of \| External Interface Connector." | p. 30; p. 35 (viewer 49) |
| Gate | "Laser emission is controlled both, externally and internally - the user-generated "gate" signal \| applied to pins 15-16 of External Interface Connector starts and stops internal generation of pulses" | p. 35 |
| Time to stop emission | **Not stated in the text of the guide.** Table 4's current/timing column contains "100 µs", "20 µs (source)", "20 µs" and several "120 ms" cells that could not be tied to rows. The guide defers specifications: "Refer to the SPECIFICATION YTTERBIUM FIBER LASER document included with this product." | p. 30; p. 23 (viewer 37) |
| Example specification (different model) | IPG "SPECIFICATION YTTERBIUM FIBER LASER Model YLR-500-WC-Y14", G22-15681 rev 05, 19.12.14 (copy on a university server, marked confidential by IPG; read directly, unit checked on the rendered page): "Switching ON/OFF Time" at "Output power: 500 W": typ 30, max 50 µs; "Power Modulation Rate" max 50 kHz; cooling "Tap or DI-water", "Water Flow 3.5 l/min"; "Operating Voltage, single-phase 200-240 VAC, 50/60 Hz"; "Control: Analog / RS-232 / Ethernet". This is a 500 W water-cooled model, not the 400 W unit in the audit. | <https://sbgysfw.sysc.tsinghua.edu.cn/tsinghua.war/tsinghua.api/file/d88d332569db465e91cdf90bfba95fd5>, pp. 1-2 |

### Back reflection

| Item | Value as stated | Where |
|---|---|---|
| Protection | Error table: "The back reflected power exceeded the preinstalled maximal applicable level." Reaction: "Laser emission is switched off." (Reset by the RERR command or the front panel, tool's paraphrase.) | printed p. 71 (viewer 85), Table 17 |
| Warning | "Warning: You must exercise caution to avoid/minimize specular reflections as these reflections \| occur at the laser's wavelength and are invisible!" | printed p. 4 (viewer 18) |
| Threshold, isolator | No threshold value and no isolator are mentioned on the pages read. NOT FOUND. | - |
| Related errors | "The power supply and laser emission will be switched off"; "The internal main power supply will be automatically deactivated."; "The system has detected an error that is considered critical." | p. 71 |

### YLR-400-SM-EOS (the OEM variant in EOS M-series machines)

**NOT FOUND.** Three searches on the exact model string and on EOS-related terms returned no IPG or EOS document, and
no reseller page with technical content. So for the EOS variant I have nothing on its connectors (INTERLOCK,
MODULATION INPUT, RESET), its interlock behavior, cooling (air or water) or mains rating.

The connector names in the brief (INTERLOCK, MODULATION INPUT, RESET) do not match the 24-pin plus 8-pin layout of
the generic guide above, so the generic interlock description (response times, Cat 3 PL d, pin numbers) cannot be
assumed to apply to the EOS unit without its own documentation.

---

## 3. Omron G9SE-201

**Sources**

- O1. Omron data sheet "Safety Relay Unit G9SE", Cat. No. J198-E1-03 (file CSM_G9SE_J198-E1_4_4), 20 pages,
  reseller-hosted: <https://www.farnell.com/datasheets/2993683.pdf>. Direct.
- O2. Omron instruction sheet "G9SE-□□1(-T□)", Omron Europe:
  <https://files.omron.eu/downloads/latest/manual/en/4022078_g9se-201_g9se-221-t_instruction_sheet_en.pdf>. Direct.
- Omron's own page <https://www.ia.omron.com/products/family/3419/specification.html> returned 403.

| Item | Value as stated | Where |
|---|---|---|
| Response time on input off | "Response time (ON to OFF state) *4: 15 ms Max."; "*4 The response time is the time it takes for the safety main contact to open after the safety input is turned OFF. Includes bouncetime." | O1 p. 9 |
| Operating time on input on | "Operating time (OFF to ON state) *2: 100 ms Max. *3"; "*2 ... the time it takes for the safety contact to close after the safety inputs and feedback-reset input are turned ON. Not includes bounce time."; "*3 This is in normal operation. When executing non-regular self-diagnosis for Safety output circuit, G9SE operating time become 500 ms max.." | O1 p. 9 |
| Reset | "Reset input time 250 ms Min."; manual reset needs T32 to "change from OFF state to ON state, and then to OFF state". | O1 pp. 9, 11 |
| Start-up | "Start entire system after more than 2s have passed since applying supply voltage to G9SE." | O2 p. 1 |
| Safety outputs | G9SE-201: "DPST-NO" instantaneous. "Contact output 250 VAC 5 A 30 VDC 5 A (resistive load)"; "AC15: 240 VAC 2 A, DC13: 24 VDC 1.5 A"; "Minimum applicable load 24 VDC 4 mA"; "Mechanical durability 5,000,000 operations Min."; "Electrical durability 50,000 operations Min."; "*6 Use for each contact output an 8A fuse that conforms to IEC 60127 as a short-circuit protection device." | O1 pp. 8-9 |
| Derating | "When mounting multiple units close to each other, the rated current will be 3 A." | O2 p. 1 |
| Auxiliary output X1 | "1 (Solid-state)", "*3 PNP transistor output"; "Auxiliary output: PNP transistor output Load current: 100 mA DC max."; "Outputs a signal of the same logic as Safety outputs"; "(11) Auxiliary monitoring outputs are NOT safety outputs. Do not use auxiliary outputs as any safety output." | O1 pp. 8, 9, 11, 16 |
| Supply | "Rated supply voltage 24 VDC"; "Operating voltage range -15% to 10% of rated supply voltage" (20.4 to 26.4 V, my arithmetic); "Rated power consumption 3 W max."; "Be sure to connect the negative terminal of DC power supply to ground." | O1 pp. 9, 18 |
| Inputs | "Input current 5 mA Min."; "ON voltage 11 VDC Min."; "OFF voltage 5 VDC Max."; "OFF current 1 mA Max."; "Maximum cable length 100 m Max." | O1 p. 9 |
| Certified level | "EN ISO13849-1: 2015 PL e Safety Category 4, IEC/EN 60947-5-1, IEC/EN 62061 SIL3"; "G9SE Safety Relay Units can be applied to PLe/Safety Category 4." | O1 p. 18 |
| Conditions for that level | "(2) Input a signal to the Safety inputs (T11-T12 and T21-T22) through switches with Direct Opening Mechanism." "And wiring must be done in a way that a short circuit between the wires of Safety input can be prevented." "(5) Use two Safety outputs (e.g. 13-14 and 23-24) to construct the system." "(6) ... it is mandatory to use G9SE only together with contactors or relays with forcibly guided contacts." "(7) Input the signal through NC contacts of the contactors to Feedback/Reset input (T31-T32 for manual reset or T31-T33 for auto reset)." | O1 p. 18 |
| PFHd | NOT FOUND in O1 or O2. | - |
| Cross-channel short detection | No selectable setting is described (no jumper or terminal for it). What the documents do say: the wiring table shows two-channel contact inputs wired one contact between T11 and T12 and the other between T21 and T22, and safety-sensor outputs wired OSSD1 to T12 and OSSD2 to T22 (O1 p. 11, read from the figure). The brochure page names "Short circuit between safety inputs" as an input error the LEDs indicate (O1 p. 5). The fault table lists "Failures involving the wiring of Safety input 1" with "Check the wiring to T11 and T12" and "Mismatch between Safety input 1 and Safety input 2. (OFF timing)" (O2 p. 2). Whether a short between channels is detected in every wiring is not specified; Omron instead requires wiring that prevents it (quote above). | O1 pp. 5, 11, 18; O2 p. 2 |

---

## 4. Sensata / Airpax 67L075 (6700 series, TO-220)

**Source.** "Sensata 6700 Series Subminiature Bimetal Disc Thermostat Datasheet" (page title "6700 SERIES, TO-220,
Subminiature Bimetal Disc Thermostat"), Sensata Technologies, "Revised 2/15/18", 6 pages; maker's PDF hosted by a
reseller: <https://static.chipdip.ru/lib/822/DOC031822369.pdf>. Direct. Sensata's page
<https://www.sensata.com/products/temperature/6700-series-220-subminiture-thermostat> returned 403 and Mouser's copy
returned a bot page.

| Item | Value as stated | Where |
|---|---|---|
| Part-number key | "Example : 67L090P-5588". "Basic Product Series: 67". "Contact Operation: F = Fan (close on rise), L = Limit (open on rise)". "Mounting Bracket Designation: Blank or no entry for a standard nickel-plated copper bracket; P = Plastic mounting bracket (VDE approved)". "Operating Temperature: in °C, 3 digits (from above table, put "0" in front of 2 digit temps)". "Factory Assigned Number: Nondescript, 4 digit dash number assigned for a customer's special requirements. The dash and factory assigned number is not required for ordering a standard product". | p. 5, "Ordering Options" |
| 67L = ? | **Normally closed: opens on temperature rise.** 67F is the opposite (closes on rise). So 67L075 = Limit, open on rise, standard copper bracket, 75 °C. | p. 5 |
| Worked example | "A 67L060P thermostat has a plastic mounting bracket with 2000 VAC dielectric strength and VDE approval.The thermostat will open (break contact) on a rising temperature from 55°C to 65°C and will reset close (make contact) on a falling temperature within a window of no greater than 4°C lower than the actual open temperature and no less than 40°C ambient temperature." | p. 4, Example 2 |
| Row for 75 °C | "OPERATE (±5°C) 75; MIN DIFFERENTIAL (°C) 4; MIN RESET (°C) 50". Read with the example: opens between 70 and 80 °C, recloses at least 4 °C below the actual opening temperature and no lower than 50 °C. | p. 4 table |
| Tolerance | "Standard of ±5°C (±9°F) with nominal operating temperature settings in 5°C increments"; "a typical variance allowed for correlation is ±1°C." | pp. 2, 4 |
| Contact rating | "Cycles 20,000 / 100,000; Voltage 48 VDC / 5 VDC; Amps (resistive) 0.5 / 0.001 (gold)". Intro: "a switch capability of up to 0.5 amp for 48 VDC, and achieves low-level switching down to 0.001A to 0.020A at 5 VDC for 100,000 cycles." | pp. 1-2 |
| Gold vs silver minimum current | Contact material is "Gold-plated or overlay, silver crossbar"; features list "Gold-plated contacts". The only low-level figure is "0.001 (gold)" at 5 VDC. A separate minimum for silver contacts is NOT stated. | p. 2 |
| Contact resistance, bounce | "50 milliohms max (before and after rated life)"; "Contact Bounce 3 milliseconds max (make)" | p. 2 |
| Tab live or isolated | "Nickel-plated copper bracket has 1480 VAC 60Hz, 1 second duration terminals to case. Plastic bracket has 2000 VAC 60Hz, 1 second duration terminals to case."; "Insulation Resistance 100 Mohms at 500 VDC". The bracket (tab) is therefore insulated from the terminals, not live. The sheet does not use the word "isolated". | p. 2 |
| Thermal path | "Thermal conductivity is mainly through the terminals and the mounting bracket" | p. 1 |
| Exposure limits | "Short = 260°C (500°F), 10 second duration; Long = -55°C to 160°C (-67°F to 320°F)"; operating range "40°C to 130°C" | p. 2 |
| Setting | "Temperature is pre-set at the factory and is non-adjustable in the field." | p. 1 |

Note: an older Airpax ordering guide (2013, third-party hosted,
<https://irp.cdn-website.com/e7a7b959/files/uploaded/8664-Airpax-Thermostats-Ordering-Guide.pdf>, p. 1) says "up to
1 amp for 48 VDC or 120 VAC for 30,000 cycles". The 2018 Sensata sheet says 0.5 A at 48 VDC for 20,000 cycles. Use
the 2018 figure.

---

## 5. Omron D4NS-2CF with D4DS-K1 operation key

**Sources**

- D1. Omron "D4NS Multi-contact Safety-door Switch, D4NS-SK Slide Locks Datasheet", C23I-E-02, 07/15, 17 pages,
  Omron's asset server:
  <https://assets.omron.com/m/7967720f50378da1/original/D4NS_D4NS-SK_Datasheet_en_201507_C23I-E-01_rev8-pdf.pdf>. Direct.
- D2. Older Omron data sheet "Safety-door Switch D4NS", Cat. No. C128-E1-01 (2003), reseller-hosted:
  <https://www.farnell.com/datasheets/35392.pdf>. Direct, page 5 viewed as an image.
- Omron Japan's current sheet (`fa.omron.co.jp ... csm1235.pdf`) returned 403.

| Item | Value as stated | Where |
|---|---|---|
| What -2CF means | Ordering table: 1-Conduit, Slow-action, "2NC/1NO", "G1/2", "D4NS-2CF". Legend: "2:G1/2 (1-conduit)"; "C:2NC/1NO (slow-action)"; "F:Four mounting directions possible (Front-side mounting at shipping)/plastic". The last letter is the head direction; the MBB contact code "F:2NC/1NO (MBB contact)" sits in the second position and does not apply here. Key legend: "1:Horizontal mounting" (D4DS-K1). | D1 pp. 1-2; D2 pp. 1-2 |
| Contact form | Two NC (11-12, 21-22) and one NO (33-34), slow-action. "NC contacts 11-12 and 21-22 have a certified direct opening mechanism." "The terminals 11-12, 21-22 and 33-34 can be used as unlike poles." | D1 p. 7; D2 p. 5 |
| Direct opening | "Direct opening force *4 <Standard type> 60 N min."; "Direct opening travel *4 10 mm min."; D2 note 6: "These figures are minimum requirements for safe operation." | D1 p. 6; D2 p. 4 |
| Operating characteristics | "Key insertion force 15 N max."; "Key extraction force 30 N max."; "Pretravel (PT) 6±3 mm"; "Total travel (TT) (28 mm)"; "Direct opening force * 60 N min."; "Direct opening stroke * 10 mm min."; "* Always maintain the above operating characteristics for safe use." | D1 p. 8 |
| Key travel at which NC opens | The contact-form diagram has no millimeter scale. It shows 11-12 and 21-22 closed from the "Operation Key insertion completion position" over roughly the first third of the stroke, and 33-34 closed only near the "Extraction completion position" (read from the figure). The numeric values are the pretravel 6±3 mm and the 10 mm minimum direct-opening stroke above. | D2 p. 5 figure; D1 p. 7 |
| Minimum key insertion radius, D4DS-K1 | "Horizontal key insertion radius R ≥ 200"; "Vertical key insertion radius R ≥ 200" (mm); "Permissible difference in center lines between the Operation Key and key hole is ±1."; key insertion face at "44 to 46.5" (front insertion). D4DS-K1 is the "Horizontal mounting" key. (R ≥ 50 appears only for the adjustable keys.) | D1 p. 11; D2 pp. 3, 7 |
| Durability | "Mechanical <Standard type> 1,000,000 operations min."; "Electrical <Standard type> 500,000 operations min. (3 A resistive load at 250 VAC); 300,000 operations min. (10 A resistive load at 250 VAC)" | D1 p. 6 |
| Other | "Operating speed 0.05 to 0.5 m/s"; "Operating frequency 30 operations/minute max." (D2); "Minimum applicable load: 1 mA resistive load at 5 VDC (N-level reference value)"; "Contact resistance 25 mΩ max."; "IP67 (EN60947-5-1) (This applies for the Switch only. The degree of protection for the key hole is IP00.)" | D1 p. 6; D2 p. 4 |
| B10d | NOT FOUND in D1 or D2. From memory, unverified: Omron lists B10d for the D4NS in a separate reliability-data document as 2,000,000 operations. | - |

---

## 6. IDEC XW1E-BV403M-R and HW1K-2PB11

### 6a. XW1E-BV403M-R emergency stop

**Sources**

- I1. IDEC US catalog section "X Series E-Stops / 22mm XW E-Stops" (PDF dated 2012), reseller-hosted:
  <https://www.farnell.com/datasheets/2621840.pdf>, catalog pp. 261, 263, 264. Direct.
- I2. IDEC E-stop brochure (2019), reseller-hosted: <https://mouser.com/pdfDocs/E-Stop-Brochure-2019-Final-5-web.pdf>. Direct.
- I3. IDEC-APEM XW page (maker), <https://www.apem.com/industrial-controls/emergency-stop/xw>. Direct.
- The IDEC US product URL I tried redirected to the home page.

| Item | Value as stated | Where |
|---|---|---|
| Is the part in the maker's tables? | **No.** I1 lists for the non-illuminated 40 mm "-R" type: "1NO 1NC XW1E-BV411M-R", "– 2NC XW1E-BV402M-R", "2NO 2NC XW1E-BV422M-R", "1NO 3NC XW1E-BV413M-R", "– 4NC XW1E-BV404M-R", and its overview gives "Contact Configuration: 1NO - 1NC, 2NC, 1NO-3NC, 4NC". The only "403" is the EMO version: "3NC \| - \| XW1E-BV403M-RH-EMO". I2 lists the same -R parts. | I1 pp. 262, 264; I2 |
| Contact arrangement | 3NC, no NO: from a reseller listing (search extract of Wolf Automation: "22mm Emergency Stop, 3NC, 40mm Operator, Red Button, w/Terminal Cover") and the numbering pattern (digits 4-0-3 = 40 mm, no NO monitor contact, 3 NC main contacts, as in BV403M-RH-EMO). **Reseller, not a maker's table.** | reseller; I1 p. 264 |
| Direct opening | "Direct opening action mechanism (IEC60947-5-5, 5.2, IEC60947-5-1, Annex K)"; "Even if the contacts are welded, the force applied on the button directly opens the contact."; "Minimum Force Required for Direct Opening Action 80N"; "Min Operator Stroke Required for Direct Opening Action 4mm"; "Maximum Operator Stroke 4.5mm". I3: "Direct opening action mechanism (IEC 60947-5-1, Annex K);" | I1 pp. 261, 263; I3 |
| Safe break action | "IDEC's original "Safe break action" ensures that the NC contacts open when the contact block is detached from the operator." | I1 p. 263 |
| Reset | "Push-to-lock, Pull or Turn-to-reset operator"; "Pushlock Pull or Turn Reset (both actions available in each switch, except XN4E)"; "Push-to-lock: 32N; Pull-to-reset: 21N; Turn-to-reset: 0.27N·m" | I1 pp. 262, 263 |
| Latching | "Safety lock mechanism (IEC60947-5-5, 6.2)"; "Contacts are opened when the operator is locked, and remain opened until the operator is unlocked intentionally." | I1 pp. 261, 263 |
| Life | "Mechanical Life 250,000 operations minimum"; "Electrical Life 100,000 operations minimum, (250,000 operations minimum @ 24V AC/DC, 100mA)"; "Contact Material: Gold plated silver"; "Operation Frequency 900 operations/hour" | I1 p. 263 |
| B10d | NOT FOUND (no "B10" in I1, I2 or the technical-information PDF linked from I3). From memory, unverified: IDEC gives B10d = 100,000 for its X-series E-stops in newer catalogs. | - |

### 6b. HW1K-2PB11 key selector

**Source.** IDEC catalog page B-206, "ø22 HW Series Key Selector Switches" (APAC edition, footer apac.idec.com),
reseller-hosted: <https://my.c.misumi-ec.com/book/IDC1_ENG_E33/pdf/0275.pdf>. Direct. No maker's page for the exact
string "HW1K-2PB11" was found.

| Item | Value as stated | Where |
|---|---|---|
| Ordering key | "Example: HW1K - 2 J A 01 - 1H"; "Operator position code: 2: 2-position, maintained; 21: 2-position, spring return from right"; "Maintained (90° 2-position)"; "Cam code: Blank or J". | p. B-206 |
| Key removal | "Key removal/retained positions: A: Removable in all positions, B: Removable in left only, C: Removable in right only"; "Note: The key cannot be removed in a spring return position." | p. B-206 |
| Contacts | Contact code 11 = "1NO-1NC" (rows "HW1K-2A11", "HW1K-21B11"); "Key selector switches with one or three contact blocks contain a dummy block." | p. B-206 |
| Reading of HW1K-2PB11 | By this key: 2 positions, maintained; key removable in the **left** position only; one NO and one NC. The letter "P" is not in this key. Resellers describe the P versions as push-in-terminal versions (RSP Supply listing for HW1K-2PB11-504, "22mm 2-Pos Key Switch 1no1nc"; reseller, unverified). | p. B-206; reseller |
| Direct opening of its contacts | NOT FOUND. | - |
| Which position is "left" electrically | NOT FOUND on the page read (the contact chart was not legible in the text layer). | - |

---

## 7. Macurco OX-6 oxygen monitor

**Source.** "Macurco™ OX-6 Oxygen Detector, Controller and Transducer, User Instructions", "Rev 02.13.2015",
"© Aerionics 2015", 20 pages; maker's manual hosted by a reseller:
<https://www.gasdetectorsusa.com/gdusa/download/Macurco_OX6_UserManual.pdf>. Direct. I did not locate the current
revision on the maker's site (a guessed URL returned 404), so this may be superseded.

| Item | Value as stated | Where |
|---|---|---|
| Range | "The OX-6 is a low level meter capable of detecting from 0-25% by volume of oxygen." | p. 3 |
| Low alarm | "Alarm relay settings: "dIS" (disabled), 18.5, 19, 19.5 (default), 20, 20.5 and high 23.5 % v/v (preset)"; "The default Alarm Relay Setting is activation at 19.5% v/v" | pp. 5, 11 |
| High alarm | "If oxygen levels rise to 23.5% v/v the Fan Relay and Alarm Relay will be activated. This is a preset function and is not selectable." | p. 7 |
| Alarm relay | "Alarm relay: 0.5A 120 V, 60 VA"; "Alarm relay actuation: selectable N.O. (default) or N.C."; "There are two terminals for the dry alarm relay contacts"; "The alarm relay can be configured to normally open (default) (N.O.) or normally closed (N.C.) and will activate if the gas concentration drops below alarm set point. It will deactivate once the gas concentration exceeds the alarm set point. Note that the "disable" setting will cause the alarm relay not to engage at all." | pp. 5, 6 |
| Fan relay | "Fan relay: 5 A, 240 VAC, pilot duty, SPDT"; "Fan relay actuation: selectable at "dIS" (disabled), 18, 18.1… , 20.2 (default), 20.3, 20.4 & 20.5% v/v and high 23.5 % v/v (preset)"; "Fan Delay Settings of 0, 1, 3 (default), 5 and 10 minutes"; "Fan relay latching or not latching (default) selectable" | p. 5 |
| Fail-safe on fault | "Supervised system: any internal detector problem will cause the fan & alarm relay to activate". "If a problem is found, the unit will switch to a fail-safe/error mode or trouble condition. In this error mode, the Alarm relay will be activated, the 4-20 mA current loop will go to 24 mA, the unit will display the error code, the green status indicator LED light will flash and the buzzer will chirp intermittently. The Fan relay will also engage if the Trouble Fan Setting Option is set to "On"." Error codes include "t01 Sensor missing", "t80 Read ADC failure", "t100 Under range", "t200 Sensor warranty expired". | pp. 5, 13, 14 |
| Fail-safe on power loss | **NOT stated.** The manual always describes the alarm relay as being "activated" on alarm or fault and does not say what the N.C. setting does when power is lost. The only related line: "0 mA is most likely a connection problem". | p. 13 |
| Power-up | "The OX-6 steps through an internal self-test cycle for the first 1 minute that it is powered."; "The alarm relay will be activated for 10 seconds and the fan relay for 60 seconds during the power-up cycle unless the "Power Up Test" (PUt) option is OFF." | p. 10 |
| Response time (T90) | NOT FOUND in the manual. | - |
| Sensor life | "field replaceable, electrochemical sensor (expected life of 2+ years)"; "an electrochemical sensor with a 2-3 year life expectancy"; "Two years after the OX-6 is installed the sensor end-of-warranty signal will be activated ... error code t200"; after 29 days "the OX-6 can no longer be silenced and the sensor must be replaced or the sensor life reset." | pp. 4, 14 |
| Calibration interval | No fixed interval. "The detector's performance should be tested regularly by using gas as detailed in the Testing and Field Calibration sections."; "The OX-6 is factory calibrated and 100% tested for proper operation, but can also be calibrated in the field." | pp. 3, 14 |
| 4-20 mA | "Current Loop: 4-20 mA for 0-25% v/v O2, selectable to off (default) or on"; "The Current Loop is 4 mA at 0% v/v, 17.4 mA in clean air (20.9 v/v) and 20 mA at 25% v/v."; "24 mA indicates a Trouble condition". The manual contradicts itself on the default: p. 5 says off, p. 11 says "The default 4-20mA Output setting is ON". | pp. 5, 7, 11, 13 |
| Operating temperature | "Operating environ: 0°F to 125°F (-18C to 52°C).10 to 90% RH non-condensing" | p. 5 |
| Power | "Power: 3 W (max) from 12 to 24 VAC or 12 to 32 VDC"; "Current @ 24 VDC: 75 mA in alarm (two relays), 50 mA (fan relay only) and 23 mA stand by"; "Connect the OX-6 to Class 2 power supply only." | pp. 5, 6 |
| Mounting height | "An OX-6 is normally mounted at breathing level, about 5 feet (1.5 meters) above the floor on a wall or column in a central area where air movement is generally good. The unit, on average, can cover about 900 sq. ft. (84 sq. meters)."; "Extra detectors may be needed near any areas where people work or where the air is stagnant." | p. 6 |
| Argon-specific guidance | **None.** The word "argon" does not occur in the manual, and nothing is said about gases heavier than air. | whole text searched |
| Listing | "ETL Listed to UL 61010-1 and CAN/CSA C22.2 No 61010-1" | p. 5 |

---

## 8. Thorlabs LG1 laser safety glasses

**Access.** Thorlabs' product page, group page, catalog page and spec-sheet link all returned only a script shell
(the single word "Thorlabs") to both tools. A copy of the LG1 spec sheet on a university server
(<https://elog.lal.in2p3.fr/FPC/THOMX+orders/211012_165131/LG1-SpecSheet.pdf>) timed out. The Internet Archive could
not be reached. **I did not read any LG1 document.** What follows is the search engine's extract of that spec sheet
(described as Rev K, March 2018) and of a Thorlabs selection guide. Secondary.

| Item | Value | Source and status |
|---|---|---|
| OD at 1070 nm | ">950 – 1080 nm", "7+" | search extract of the LG1 spec sheet; not read by me |
| EN 207 marking at 1070 nm | ">950 – 1080 nm", "D LB6" and ">950 – 1080 nm", "IRM LB7". So the marking is D LB6 + IRM LB7 (the brief's example "D LB6 + IR LB7" is the same levels; the sheet adds M). | same |
| Next band | Above 1080 to 1090 nm: OD 5+ and DIRM LB5 (extract's paraphrase, not a quote). | same |
| Band edge | A Thorlabs selection guide lists "Useful Range: 190 - 400 nm OD5+, 840 - 950 nm OD5+, 950 - 1070 nm OD7+, 1064 nm OD7+". Its OD 7+ band ends at 1070 nm, the spec sheet's at 1080 nm. | search extract of <https://thorlabs.com/catalogPages/v20/1235.pdf>; not read by me |
| What Thorlabs says about direct exposure | NOT FOUND. A Thorlabs spec sheet of the same format that I could read (LG3B, TTN031266-S01 Rev B, March 9, 2018, <https://www.hep.phy.cam.ac.uk/laser_safety/LG3B-SpecSheet.pdf>) contains only this: "These laser safety glasses provide CE certified and ANSI Z136 compliant laser radiation protection; these ratings are indelibly printed on the laser safety lenses to indicate the level of protection provided for specific wavelength ranges." No statement on direct exposure. | direct, different product |

**What "D LB6" means**

| Item | Value | Source and status |
|---|---|---|
| Power density | For >315 to 1400 nm, D (continuous wave), scale number LBn corresponds to 10^(n+1) W/m², so **D LB6 = 10^7 W/m² (1 kW/cm²)**. | From memory of EN 207 Table 1; agrees with a search extract of the Wikipedia EN 207 table ("1×10^(n+1) W/m²"). Not read from the standard. The fetch tool's reading of a university tutorial table was garbled and gave a different number, which I believe is the pulsed column. |
| Test duration | "Certified goggles can sustain their advertised optical depth for 5 seconds of direct exposure to a CW laser", and 50 pulses for pulsed lasers. | University of Innsbruck, "Introduction to Laser Safety Goggles", <https://www.uibk.ac.at/en/exphys/research/quantumoptics/laser-goggle-calculator/tutorial/>, fetch tool. Secondary. |
| IRM LB7 | 5×10^4 J/m² per pulse for I and R in the same band. | From memory, unverified. |
| Older edition | Earlier editions of EN 207 used 10 s and 100 pulses. | From memory, unverified. |

Arithmetic for the audit (mine, not from a document): 400 W at 10^7 W/m² is a spot of 0.4 cm², about 7.1 mm
diameter if uniform. A smaller spot than that is above the D LB6 test level, and the rating covers 5 s at most.

---

## 9. Kentek TRAP-IT ABD-2CNP

**Access.** Kentek's store pages returned 403; the photonics.com listing returned 403; the Internet Archive could not
be reached. Read directly: a Kentek-branded drawing of the 2-inch liquid-cooled dump **with stand**, redistributed by
Kentek's European distributor as "LC-ABD-2C" (footer "12/23 / V6"):
<https://www.lasercomponents.com/fileadmin/user_upload/home/Datasheets/kentek/beam-dumps/lc-abd-2c-beam-dumps-drawing.pdf>.
The notes are image text, read from the rendered page. That ABD-2CNP is the same head without the post is inferred
from Kentek's naming (store slug "trap-ittm-laser-beam-dump-2-0-inch-target-liquid-cooled-no-stand"; the store listed
"abd-2c" and "abd-2cnp" side by side); I did not read a page that says so.

Spelling inside the quotes ("Recommened", "litters") is as printed on the drawing.

| Item | Value as stated (drawing notes) |
|---|---|
| Maximum power | "3. Maximum average power: 1,000 watts." |
| Maximum irradiance | "4. Maximum damage threshold: 150 watts/cm²" |
| Water flow | "10. Recommened water flow: 1–200 watts; 1/4 gallon per minute [0.94 litters]. 201–500 watts; 3/4 gallon per minute [2.83 litters]. 501–1000 watts; 1 1/2 gallon per minute [5.67 litters]." |
| Pressure | "9. Maximum pressure: 50psi [3.5 bar]." |
| Target size | Front view: "ø2.00 [50.8mm]" aperture in a "ø2.75 [69.8mm]" body; body length 4.50 in, 5.43 in with fittings |
| Wavelength | "2. Spectral sensitivity: 190–10,600nm." |
| Cooling, material | "5. Thermal management: Liquid cooled."; "6. Material and finish: Aluminum matte black anodize." |
| Fittings | "7. Fitting thread: 1/4 inch British standard pipe parallel thread."; "8. Fittings supplied: (2) John Guest quick disconnect PM011012E 10mm tube OD." |

Arithmetic for the audit (mine): 400 W at 150 W/cm² needs at least 2.67 cm² of beam on the target, about 18.4 mm
diameter if uniform. The flow band for 400 W is 3/4 gallon per minute (2.83 L/min).

---

## 10. SCANLAB hurrySCAN 25 (XY2-100)

**Source read.** SCANLAB, "hurrySCAN 20, 25, 30, Standard Connector Positions and Pin-Outs" (© SCANLAB GmbH 2021),
<https://www.scanlab.de/sites/default/files/2020-10/pin-out-hurrySCAN-20-30mm.pdf>, 2 pages. Direct. This is a
current sheet, not the 2003 manual. No hurrySCAN manual could be opened (the copies found sit behind a bot check or
returned 403).

| Item | Value as stated | Where |
|---|---|---|
| XY2-100 status | DIGITAL IN, 25-pin female D-SUB: "(6) STATUS –" and "STATUS+ (19)", next to CLOCK, SYNC, CHAN1, CHAN2 (and CHAN3 "Only with optional z-out connector"). Status comes back on this one differential pair; there are no discrete PowerOK or TempOK pins on the XY2-100 version. | p. 1 |
| Discrete status lines | Analog-interface version only, ANALOG IN connector: "(11) PWROK_1", "(5) PWROK_2", "TEMPOK_1 (23)", "TEMPOK_2 (17)", "POSACK_1 (24)", "POSACK_2 (18)". | p. 2 |
| Supply | POWER IN, 9-pin male D-SUB: "– 15 V", "GND", "+15 V" | pp. 1-2 |
| Mirrors on loss of supply or position signal | **NOT FOUND** in any maker's document. | - |
| Meaning of the status bits | Not in the pin-out sheet. A search extract of a hurrySCAN manual copy (not opened) says the head "provides three status signals available via the XY2 100 protocol", names PWROK, and says that after an over-temperature shutdown the drive stages restart automatically once the temperature falls. Secondary, unverified. | search extract |

From memory, unverified: galvanometer scanners of this kind have no brake and no return spring that defines a rest
position, so treat the mirror position as undefined once the servo loses power, and do not rely on the head to park
the beam.

---

## Things that contradict or qualify the assumptions in the brief

1. **"SSN4161208 wall is 14 or 16 gauge."** Hubbell's current documents do not give a gauge at all. The only gauge
   statement is on an older Wiegmann catalog page: 14 gauge, bodies and doors, whole series, no size rule. No source
   says 16 gauge. No decimal thickness is published, so the real thickness has to be measured.
2. **"IPG interlock removes diode power within 500 ms."** The generic 2012 guide says the diodes are disconnected and
   the internal main power supply is switched off, with "500 ms under normal conditions" and "≤1000 ms" after a single
   fault in one discharge channel. This is for the generic 24-pin YLR; nothing was found for the YLR-400-SM-EOS, whose
   connector names do not match this guide.
3. **"G9SE-201 responds within 15 ms."** Confirmed: 15 ms max, bounce included. Turn-on is much slower (100 ms max,
   500 ms max during self-diagnosis). Category 4 / PL e is conditional on wiring that prevents shorts between the
   input wires; no selectable cross-fault function is described.
4. **"67L075 is normally closed."** Confirmed by the maker's key: "L = Limit (open on rise)". Rating is 0.5 A at
   48 VDC in the 2018 sheet (older literature said 1 A).
5. **"LG1 is OD 7+ and D LB6 at 1070 nm."** Consistent with the search extract of the spec sheet (>950-1080 nm: OD 7+,
   D LB6, IRM LB7), but I could not open any Thorlabs document, and one Thorlabs guide ends the OD 7+ band at 1070 nm
   exactly. D LB6 is a 10^7 W/m², 5-second test level.

Other things worth knowing:

- The Saginaw box closes with a single screwdriver-operated quarter-turn latch on concealed hinges; the Wiegmann box
  closes with screw clamps and a hasp. Neither includes an inner panel.
- The IPG guide's B10d figure is garbled in the copy I could read, and the modulation or gate response time is not in
  the guide's text (it defers to a per-model specification).
- IPG's 8-pin connector brings out the front-panel E-stop's own contacts; it is not an E-stop input.
- D4NS-2CF: the trailing F is the head direction. The key needs a swing radius of at least 200 mm with D4DS-K1.
- XW1E-BV403M-R does not appear in the IDEC tables I could read; the nearest listed parts have 2NC, 1NO+3NC or 4NC.
- HW1K "B" means the key comes out in the left position only; the "P" is undocumented in the key I read.
- OX-6: no statement on relay state at power loss, no response time, no argon guidance, alarm relay only 0.5 A at
  120 V, and the manual is from 2015.
- Kentek: 150 W/cm² means a 400 W beam must be spread to about 18 mm or more on the target.

## Read at first hand in the fourth pass (by the auditing session itself, not a helper)

Two documents were fetched as PDFs and read page by page, because two findings rest on them.

### Hubbell-Wiegmann SSN4161208: the maker's drawing and AutomationDirect's cut sheet

Sources: `https://cdn.automationdirect.com/static/drawings/SSN4161208.pdf` (drawing, one sheet, marked "PART#:
SSN4161208" and "property of Hubbell Inc. Wiegmann") and
`https://cdn.automationdirect.com/static/specs/cutsheet/SSN4161208_cutsheet.pdf`. Fetched 2026-12-29.

| Fact | Where | Value |
|---|---|---|
| Description | cut sheet | "Wiegmann enclosure, NEMA 4/4X/12/13, 16 x 12 x 8in (HxWxD), wall mount, 304 stainless steel, No. 3 intermediate polished finish, single-door, (4) stainless steel clamps, padlock hasp and staple" |
| Wall or door gauge | both | **not given** |
| Outside | drawing | 16.00 × 12.00 × 8.00 in.; 9.03 in. deep over the door and clamps |
| Hinge | drawing, front view | "CONTINUOUS HINGE" on one 16 in. side (14.19 in. long in the side view) |
| Clamps | drawing, front view | four: one centered on each 12 in. end (6.00 in. from the side), two on the opening side 9.25 in. apart, the lower 3.38 in. from the end |
| Hasp | drawing, right view | "HASP & STAPLE" on the opening side, 8.00 in. from the end, between the two clamps |
| Ground stud on the door | drawing, front view | "1/4-20 X 1/2 S.S. GROUND STUD", 2.00 in. from the hinge-side edge and 2.00 in. from one end |
| Panel studs | drawing, section A-A | "3/8-16 X 5/8 COLLAR STUD (TYP. 4 PL.)", 2.38 in. from each side wall and 2.38 in. from each end: 7.24 × 11.24 in. between centers |
| Outside mounting feet | drawing, section A-A | four, holes 9.50 in. apart across, 1.25 in. in from each side, 0.63 in. beyond the body |

The 9.50 in. is the feet, not the studs. I first took it for the stud spacing, which would have put the studs at
the deck's edges; an enlarged view of section A-A showed the mistake before it was written into the report.

Not on either document: the gauge, the gasket's material, the clamps' rating, any pressure rating.

### Macurco OX-6 user manual, rev. 02.13.2015 (20 pages)

Source: `https://www.gasdetectorsusa.com/gdusa/download/Macurco_OX6_UserManual.pdf`. Fetched 2026-12-29. The maker's
current manual may differ; this is the newest one found.

| Fact | Quote |
|---|---|
| Supply | "Power: 3 W (max) from 12 to 24 VAC or 12 to 32 VDC"; "Connect the OX-6 to Class 2 power supply only. It is suggested to use a separate transformer for powering the unit or units" |
| Current | "Current @ 24 VDC: 75 mA in alarm (two relays), 50 mA (fan relay only) and 23 mA stand by" |
| Alarm relay | "Alarm relay: 0.5A 120 V, 60 VA"; "Alarm relay actuation: selectable N.O. (default) or N.C."; "There are two terminals for the dry alarm relay contacts" |
| Alarm set points | "“dIS” (disabled), 18.5, 19, 19.5 (default), 20, 20.5 and high 23.5 % v/v (preset)" |
| Fan relay | "Fan relay: 5 A, 240 VAC, pilot duty, SPDT"; set points 18 to 20.5 % (default 20.2 %), delay 0 to 10 minutes (default 3) |
| Fault behavior | "Supervised system: any internal detector problem will cause the fan & alarm relay to activate"; "In this error mode, the Alarm relay will be activated, the 4-20 mA current loop will go to 24 mA"; "0 mA is most likely a connection problem" |
| After a power loss | "The unit will execute the test cycle any time power is dropped and reapplied (i.e. power failure)"; "At the end of the 1 minute cycle, the unit will take its first sample of the air"; "The alarm relay will be activated for 10 seconds and the fan relay for 60 seconds during the power-up cycle unless the “Power Up Test” (PUt) option is OFF" |
| Buzzer | "Buzzer: 85 dBA at 10cm settable to on (default) or off" |
| Sensor | "field replaceable, electrochemical sensor (expected life of 2+ years)"; trouble code "t200 Sensor warranty expired" puts the unit in its error mode |
| Calibration | "Calibrating the Sensor to Clean Air": from the keypad, "max 165 sec", ending in "20.9 alternating with PAS"; "the unit must be in clean air" |
| Mounting | "normally mounted at breathing level, about 5 feet (1.5 meters) above the floor"; "can cover about 900 sq. ft." |
| Loop | "4 mA at 0% v/v, 17.4 mA in clean air (20.9 v/v) and 20 mA at 25% v/v" |

Not in the manual: what either relay's contact does with the power off; the standing current with the alarm relay
set to N.C.; the kind of oxygen cell; any word on altitude or air pressure; a response time; anything about argon.

## Thorlabs' laser safety glasses, read at first hand in the seventh pass (for F7)

Section 8 above records that the helper could not open any Thorlabs document. On Dec 29 I opened Thorlabs' page for
its certified laser safety glasses (<https://www.thorlabs.com/certified-laser-safety-glasses>, reached from the LG1
item page) in a headed browser through the lab's network, and read the page's text. No file was downloaded and
nothing is kept. The spec sheet and the raw transmission data linked from the page were not opened.

| Item | What the page says | Note |
|---|---|---|
| LG1 (light green lenses, "59% Visible Light Transmission"), OD | "190 to 400 nm, OD = 5+"; "808 to 840 nm, OD = 4+"; ">840 to 950 nm, OD = 5+"; ">950 to 1080 nm, OD = 7+"; ">1080 to 1090 nm, OD = 5+" | under "OD Specs (ANSI Z136)". The repo's figure for 1070 nm is right |
| LG1, EN 207 | ">840 to 950 nm (DIRM LB5)"; ">950 to 1080 nm (D LB6 + IRM LB7b)"; ">1080 to 1090 nm (DIRM LB5 S)" | under "LB-Rating Specs (EN 207)". The b after LB7 is the page's footnote mark: "For the M rating of LB7 in the wavelength range of >950 to 1064 nm, the glasses were tested at pulses between 12 ps and 170 fs." |
| LG1, the filter | "The OD and LB-Rating Specifications are determined by the filters in the glasses, NoIR model # YG3." | |
| The family | "Protection Lasts for a Minimum of 10 seconds at Maximum EN 207 Rated Exposure (See Specs Tutorial Tab)"; "Plotted Values are Nominal; Refer to Printed Specifications" | the tutorial tab was not opened |
| LG20 (green lenses, "45% Visible Light Transmission"), OD | "190 to 420 nm, OD = 5+"; "765 to 1100 nm, OD = 5+"; "775 to 1085 nm, OD = 6+"; "790 to 1080 nm, OD = 7+" | a pair whose marking runs further past 1080 nm |
| LG20, EN 207 | "765 to 1100 nm (DIRM LB5)"; "775 to 1085 nm (D LB5 + IRM LB6)"; "790 to 1080 nm (D LB6 + IR LB7 + M LB7Y)"; "950 to 1085 nm (DIRM LB6 S)" | filter "NoIR model # ML1" |

So the search extract in section 8 was right about the LG1 (OD 7+ and D LB6 from above 950 to 1080 nm, then OD 5+ to
1090 nm), and the selection guide that ends the OD 7+ band at 1070 nm is not what the product page says.

## Two standards, checked in the sixth pass (for F1)

Read by the audit's main session on Dec 29, 2026.

| Standard | What it says | Source | Read how |
|---|---|---|---|
| ISO 14119:2013, clause 4.2, "Principles of guard interlocking without guard locking" | "When guard interlocking function without guard locking is used, the guard can be opened at any time regardless of the function of the machine." "The access time shall be longer than the overall system stopping performance." | a standards store's free preview of the standard (its first pages, through clause 4.3): `https://cdn.standards.iteh.ai/samples/45291/2ccb8a5584d84afe8ec324cbf6f99ce4/ISO-14119-2013.pdf` | at first hand, from the preview's text |
| ISO 14119:2013, definitions 3.21 and 3.22 | Overall system stopping performance: "time interval between the stop command given by opening the guard and the termination of the hazardous machine function". Access time: "time taken by a person to reach the hazard zone after initiation of the stop command by the interlocking device, as calculated on the basis of an approach speed of the body or part of the body"; "For the selection of the approach speed and the calculation, see ISO 13855." | the same preview | at first hand |
| ISO 13855, approach speeds | 2,000 mm/s for a hand, 1,600 mm/s for walking; with K = 2,000 mm/s, if the distance comes out over 500 mm, 1,600 mm/s may be used | Pilz's published summary of the standard: `https://www.pilz.com/en-INT/support/law-standards-norms/iso-standards/efficiency-guards/safety-distance` | second hand, from a search extract of that page; the standard itself was not read |

Not found in the preview: the slow-release ("delay") fastener that F1 offers as one of three choices. That part of
F1 is from memory of the standard and of its predecessor, EN 1088, and should be read before it is relied on. The
preview is of the 2013 edition; a 2024 edition exists and was not read.

Applied to FT-1's beam tube: the half-shells are a guard interlocked without guard locking. The stopping
performance by the makers' figures is up to 515 ms. The access time is about 75 ms (150 mm at 2,000 mm/s; the
150 mm is my estimate). So clause 4.2 is not met as drawn, unless the laser's measured stop is far shorter than its
maker's bound.
