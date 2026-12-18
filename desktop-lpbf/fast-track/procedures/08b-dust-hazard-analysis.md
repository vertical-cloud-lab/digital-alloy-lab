# P-08b Dust hazard analysis: the lab's input for EHS

> **DRAFT for review with EHS. Not approved, and not itself a dust hazard analysis (DHA).** Version 0.2, 2026-12-18
> (independent review fixes, issue 491: the DHA's scenarios, §11, and recommendations, §12, added).
> Closes, with [P-08c](08c-incident-plan.md), the every-step video's gap at 3:13:14 (beat 8.0064: "Not done
> yet: the dust hazard analysis and the incident plan"), and supplies the analysis beat 6.0009 makes a gate: "No powder
> enters until the hazard analysis and the permit are done". **The DHA is EHS's,** done or led by a qualified person
> (*source*: NFPA 652 as secondary sources summarize it; see §1). This page is what the lab knows and proposes, laid
> out the way a DHA asks, so EHS can start from it. Questions EHS-D1 to EHS-D6 in [`questions-ehs-lso.md`](questions-ehs-lso.md).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17: an argon-flushed glove bag in
> place of the glovebox, the atomizer's powder storage in place of S21's cabinet, the lab's Nilfisk vacuum only once it
> passes its checks, and no exhaust percent-O₂ transmitter (G6) yet.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. What the code asks

The published NFPA texts need an account and weren't read. What follows is from PR 266's
[`powder-spec.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/powder-spec.md)
§6 (the committee's public second-draft text; the same file is on PR 517's
[branch](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/ft1-gas-powder-order-gaps-20261217/desktop-lpbf/powder-spec.md),
both open), the combustible metals committee's
[second-draft report](https://docinfofiles.nfpa.org/files/AboutTheCodes/660/660_F2024_CMD_CMM_SD_SRReport.pdf)
itself (read 2026-12-18 for the quotes below), `desktop-lpbf/safety.md` §7.3, and secondary summaries of NFPA 652 read
on 2026-12-17. The draft numbers its sections 12.x; `powder-spec.md` maps them to the published 22.x by the table of
contents, so every number below is mapped from the committee draft, not read. EHS should check them against the
edition BYU's fire marshal enforces (question EHS-D2).

- **NFPA 660 (2025)** replaced NFPA 61, 484, 652, 654, 655 and 664; it took effect on 2024-12-06. The DHA is its
  Chapter 7; metals are Chapter 22; additive manufacturing is 22.15 (*source*: `powder-spec.md` §6; chapter and section
  numbers mapped from the committee draft, not read).
- **22.15 (AM):** the DHA documents the maximum powder kept in AM areas; oxygen setpoints for inerted enclosures follow
  NFPA 69; condensate on filter media and in containers "shall be passivated using mineral oil or water, unless a DHA
  determines that dry or air passivation methods are as effective as these wet methods in inhibiting the spontaneous
  flash fire hazard" (*source*: the draft report, SR-169, its 12.15.5.4). The exception covers dry or air passivation
  only, not any other method.
- **Other AM items in the same draft** (its 12.15): the DHA documents the O₂ sensors' setpoints and their calibration
  and replacement intervals (SR-167); equipment near a place where parts are removed by hand is designed for a Class
  II, Division 1, Group E location (SR-165, its 12.15.3.1.4; question EHS-D3); and a local and a remote manual
  emergency shutdown device (12.15.2.4.2, as the committee's statement on SR-164 puts it) (*source*: the draft report).
- **22.10.1.1 and 22.10.1.2:** anyone "storing or processing 5 lb (2.27 kg) or more of powder, dusts, fines" notifies
  the local emergency response agency (12.10.1.1 in the draft). The written emergency plan is a separate requirement,
  12.10.1.2, wherever combustible metals "are processed, handled, used, or stored", with no amount (*source*: the draft
  report, SR-147; `powder-spec.md` §6 gives both under 22.10.1.1). No laboratory exemption was found (*source*:
  `powder-spec.md` §6). [P-08c](08c-incident-plan.md) is the draft plan. **The first lot crosses 5 lb on the day it
  arrives:** PR 517 (open) plans 10 kg (22 lb), so the notice is made before the first lot is ordered (question
  EHS-R4).
- **Collectors:** no dry filter collector for metal dust "being collected in air" with a KSt above 150 bar·m/s unless a
  risk assessment the authority accepts supports it (SR-155, its 12.9.4.4.1.1); cyclones are preferred, ideally with a
  liquid last stage (*source*: `powder-spec.md` §6; the draft report). The draft's annex note says why: "Industry
  experience has clearly demonstrated that an eventual explosion can be expected where a bag- or media-type collector
  is used to collect combustible metal fines" (SR-154, its A.12.9.4.3.5.1). §6 below applies this to FT-1's HEPA.
- **Who and how often:** the DHA is done or led by a qualified person and reviewed at least every five years (secondary
  summaries of NFPA 652, *to confirm*).
- **Listing:** the fire code and NFPA 1 ask for UL 2011 listing of the machine or a field evaluation; NEC Article 670 and
  Articles 500–503 apply to the install (*source*: `safety.md` §7.3). Whether FT-1 needs a field evaluation before powder
  is open with the fire code official (*gap*, beat 6.0066).

## 2. The materials

| Material | Where it comes from | KSt (bar·m/s) | MIE (mJ) | MEC (g/m³) | Source |
|---|---|---:|---:|---:|---|
| AlSi10Mg AM powder, D50 33.4 µm | a bought lot, or the atomizer's | 151 (St 1); Pmax 6.1 bar | 80 | 75 | Sun et al. 2023, via `powder-spec.md` §6 |
| FT-1's powder: 20–63 µm, at most 5 vol% under 20 µm | the powder specification (README §3.7) | not tested | not tested | not tested | expected coarser than Sun's (D10 36–45 µm, README §3.7), so likely less sensitive (*estimate*) |
| Sieve oversize: spatter and agglomerates over 63 µm | [P-07f](07f-powder-reuse.md) | not tested | not tested | not tested | still a dust: NFPA 660 counts particles up to 500 µm (*source*: `powder-spec.md` §6) |
| Aluminum filter dust, D50 about 5 µm | the HEPA; the atomizer's filters | 964 | < 3 | – | Leksin and Hohmann 2025, via Scotton 2026, via `powder-spec.md` §6 |
| LPBF condensate | the box's walls, the cover slide, the exhaust line, the HEPA | – | < 1 | – | EOS notice, via `safety.md` §7.1 |

- **Water:** aluminum and water give 1.25 L of hydrogen per gram of aluminum (*source*: `safety.md` §7.2).
- **Oxidation heat:** 31 MJ/kg, so 10 g of condensate is 311 kJ (*source*: `safety.md` §7.2).
- **Made in argon:** "Metal powder produced without oxygen is more highly reactive than metal powder produced by
  conventional means" (*source*: NFPA 484-2019 A.11.5.2.4, via `powder-spec.md` §6). The atomizer makes ours in argon.
- **Test the lab's own samples.** The published numbers depend on the sample; the DHA should test this lab's virgin,
  used, oversize and filter samples, and none of them transfers to other alloys (6061, 7075, Al-Mg-Sc) (*source*:
  `safety.md` §7.1). Question EHS-D1.
- **Minimum ignition temperature, of a cloud and of a layer:** none for these powders is in the repo (*gap*; the 200 W
  induction study found none either, `200w-induction/README.md`). FT-1's plate and block run at 200 °C, with a
  latching limit at 240 °C (*source*: `control/ftctl/config.py`, `limit_C`), and the vacuum oven at about 200 °C
  (beat 7.0006). The DHA needs the layer temperature to show these are safely below it (question EHS-D1).

## 3. Where the dust is

| # | Place | What, and how much | In air or inert | Ignition sources near it | Controls (existing or proposed) | Procedure |
|---:|---|---|---|---|---|---|
| 1 | The atomizer's powder storage in CB 154 (S21's own cabinet isn't bought: `budget-35k/README.md`, the S21 cut) | sealed lots and recovered lots, in steel cans (S21's 1 gal cans, bom-full B0500) | air, sealed | none | closed, labeled steel cans, away from water, acids and oxidizers; the storage itself is cabinets and glass jars, not a double-wall sealed cabinet (*source*: `pareto/byu-built/inventory.csv`), and whether it has room for FT-1's cans is a *gap* (question EHS-R2) | [P-01](01-receiving.md) §6.2, [P-07f](07f-powder-reuse.md) §2 step 7 and §4 |
| 2 | Vacuum oven (none bought: the atomizer's or the ME Project Support Center's, P-07a §1) | one build's powder plus about 10 g (*estimate*) while it dries | vacuum, then argon | the oven's heater, at about 200 °C (*source*: beat 7.0006) | backfilled with argon, cooled before it meets air | [P-07a](07a-hopper-fill.md) §3 |
| 3 | The glove bag (Sigma-Aldrich AtmosBag Z530212, `budget-35k/adds.csv` A01; the glovebox, P1, is `later`, the P1 cut) | weighing, sieving, depowdering a lifted disc, passivating fines, opening the HEPA housing | argon, after three fill-and-flatten purges (*estimate*); nothing in the kit reads its O₂ (*gap*: P-08a adds a handheld meter for the HEPA change, and EHS-H2 asks what reading it must show) | static from sieving and pouring; the bag's polyethylene film, which isn't static-dissipative (*source*: `pareto/safety/options.csv`, SAF-GLOVEBAG, which is about a different polyethylene bag, Thermo 092717.LK); the film itself burns | bonded sieve stack, cans and housing, the cables led out of the bag (*gap*: through the closure); closed sieve stack; whether a plain bag will do is question EHS-H2 | P-07a, [P-07e](07e-depowder.md), P-07f, [P-07h](07h-fines-waste.md), [P-08a](08a-hepa-change.md) |
| 4 | Transfer cans | one build's powder | air outside, argon inside | static when pouring | bonded to the machine when filled or emptied | P-07a |
| 5 | FT-1's hopper and bed | the build's powder (*gap*: the hopper's capacity is the hopper thread's) | argon in a build (below 1000 ppm O₂); air with the lid open, cold, for the fill and depowdering | in a build: the laser (the intended heat source), the plate at 200 °C, the vibrator and stage motors; with the lid open: motors idle, plate under 60 °C (*estimate*) | the closed, inert box; vent only below 60 °C; bronze tools; the lid opens only at SAFE TO OPEN | [P-06a](06a-operating-sop.md), P-07a, P-07e |
| 6 | The overflow and the calibration cup | the excess of each layer | as row 5 | as row 5 | emptied after every build | [P-07c](07c-cup-overflow-refill.md) |
| 7 | The box's walls, window ring and cover slide | condensate: grams or less a build (*estimate*: P-07h) | argon in a build; slow air in the vent | the plate while hot | the vent lets air in slowly through the inlet filter below 60 °C (control README §1.1); damp wipe-down after each build | P-07e |
| 8 | The exhaust line and the HEPA (G4) | condensate gathering over builds (*gap*: never weighed) | argon in a build; air in the vent (P-08a §2); between builds, as drawn, open to the box through the check valve, and at its outlet to the room | none in normal use | the check valve limits backflow into the box (a spring check valve, the CB75, not proven tight); the change procedure | [P-08a](08a-hepa-change.md), §6 below |
| 9 | CB 154 itself | fugitive dust from open handling | air | the room's equipment; the atomizer's | damp wipes; no vacuum until the lab's Nilfisk CFM 118EXP (S20) passes both its checks, a nameplate showing Class II Div 1 Group E and Nilfisk's acceptance of AlSi10Mg in writing (`budget-35k/README.md`, the S20 cut; question EHS-P5); no compressed air | P-07e, [P-07b](07b-spill-response.md) |
| 10 | Waste store | fines in oil, swept powder, wipes, used elements | air, sealed | none | closed, labeled steel cans in the place EHS names | P-07h |
| 11 | The shop: the bead blaster and the saw | a skimmed disc's 6061 dust; coupon chips | air | the shop's | only depowdered, cleaned discs and parts leave the lab, so no loose powder reaches a shop machine (*estimate*) | [P-07d](07d-substrate-disc.md), [P-07g](07g-coupon-removal.md) |

**The room's inventory includes the atomizer's.** CB 154 holds the atomizer's charges, surplus and oversize too, and
they cross 5 lb together with any bought powder (*source*: `powder-spec.md` §6). PR 517's first lot crosses it alone:
10 kg (22 lb) (question EHS-R4). The powder log
([`forms/powder-log.csv`](forms/powder-log.csv)) counts FT-1's side; the atomizer's own records count the rest (*gap*:
one count for the room).

## 4. How much: the maximum kept

22.15 has the DHA set the maximum powder kept in the AM area (*source*: §1). The lab's proposal, for EHS to set
(question EHS-P6) (*estimate*):
- **at FT-1, outside the powder storage,** at most one build's powder plus the recovered lot in its closed can;
- **in the atomizer's powder storage,** what EHS sets for the room, counted with the atomizer's;
- **waste** collected when a can is half full or monthly ([P-07h](07h-fines-waste.md) §4).

The first lot alone is more than 5 lb: PR 517 (open) plans 10 kg (22 lb) in two sealed 5 kg containers, so the room
passes the notice threshold the day it arrives, and the notice is made before it is ordered (§1; question EHS-R4).

## 5. Ignition sources

| Source | Where | Control | Open question |
|---|---|---|---|
| The laser | inside the box only | Class 1 enclosure; the chain; argon below 1000 ppm O₂ before any layer; stray-beam thermostats (README §3.7) | – |
| Hot surfaces | the plate and block (200 °C, latching limit at 240 °C); the vacuum oven | argon while hot; the lid opens below 60 °C (*estimate*) | the powders' cloud and layer ignition temperatures, not in the repo (*gap*, §2) |
| Electrical equipment in the box | the stage motors, the vibrator, the heater cartridges, thermocouples | inert while running; idle and cold when the lid is open with powder in the box | whether the box's inside, the open box or the place the glove bag is used is a classified location, and what that asks of the equipment (question EHS-D3) |
| Static | pouring, sieving, the vibrator, brushing, bags and gloves, the glove bag's polyethylene film, people | bonding (S17), conductive cans and tools (S18), no synthetic outer layers (`safety.md` §7.3); in the glove bag the bonds are the only static control ([P-07a](07a-hopper-fill.md) §4) | personnel grounding (question EHS-P3); whether a plain bag will do (question EHS-H2) |
| Friction and impact sparks | steel on steel | bronze scoop and spatula (S18, which is only those two); the HEPA's unions and valves are worked outside the bag with the housing closed ([P-08a](08a-hepa-change.md) §4 step 4) | – |
| Air on fresh condensate | the vent; the HEPA change | slow vent below 60 °C (a timed air purge until G6 is fitted: [P-06a](06a-operating-sop.md) §7 step 3, `budget-35k/README.md`, the G6 cut); [P-08a](08a-hepa-change.md) | how far the vent passivates the HEPA (*gap*); how long the timed purge runs (question EHS-O4) |
| Water on aluminum | a chiller leak; cleaning; a wrong extinguisher | no water on powder or fines; Class D or sand only; damp wipes, never wet (P-07e) | – |
| Hot work, grinding in the room | other work in CB 154 | no hot work with powder open (*estimate*) | whether laser melting in a closed machine needs a hot-work permit (`day0/safety-equipment.md` §5, EHS question 8) |

## 6. The HEPA as a dry media collector

FT-1's HEPA (G4) is a media filter on the box's exhaust, and what it collects is the finest material in the lab
(filter dust KSt 964, condensate MIE < 1 mJ, §2). Read against §1's collector rule, it is a dry filter collector for a
metal dust with a KSt over 150. The draft's rule names dust "being collected in air"; FT-1's HEPA collects in argon
while building and takes the vent's air after each build ([P-08a](08a-hepa-change.md) §2), so whether the rule reaches
it is EHS's to say. The annex note in §1 applies to it either way: "an eventual explosion can be expected where a bag-
or media-type collector is used to collect combustible metal fines". The same note says such collectors are
customarily kept 50 ft (15 m) from buildings and people, with an alarm on excess pressure drop (*source*: the draft
report, SR-154); FT-1's is at the bench, and its pressure-drop gauge (G4b) is `later` on PR 517. What the lab can say
for the DHA:
- it is under argon in every build; the check valve limits backflow into the box (a spring check valve, the CB75, not
  proven tight). As drawn, the check valve is ahead of the housing, whose outlet is open to the room between builds,
  with no duct to the building exhaust drawn (P-08a §2; §11 row 6);
- it is small: one housing, grams of condensate a build (*estimate*);
- its change follows [P-08a](08a-hepa-change.md): the housing closed by its valves after the vent (its gas argon, air
  or a mix), opened in the argon-flushed glove bag once a handheld meter reads EHS's number, the element into mineral
  oil;
- the recirculating loop's design puts a settling trap ahead of the HEPA (`analysis/argon/`); a trap, or a liquid
  stage, could be added to once-through too (*estimate*: for the gas and filtration thread).

Whether that needs the authority's acceptance, or a different collector, is EHS's to say (question EHS-D4).

## 7. Inerting (NFPA 69)

- **FT-1's limits** (*source*: `control/ftctl/config.py`): a layer starts only below 1000 ppm O₂ (EOS M 290's aluminum
  threshold); a running layer is aborted above 1500 ppm (*estimate*); a hold waits 600 s for O₂ to come back (*estimate*);
  the lid may open at 19.5 % O₂ or more after the vent (NIST AMMT's practice). That reading is G6's, which is `later`
  (`budget-35k/README.md`, the G6 cut): until it is fitted, the lid opens after a timed air purge, and `ftctl` has no
  timed vent yet ([README](README.md) §4, finding 10; [P-06a](06a-operating-sop.md) §7 step 3).
- **What isn't settled:** the limiting oxygen concentration (LOC) of this powder in argon isn't in the repo (*gap*), so
  NFPA 69's margin below it hasn't been shown in writing. FT-1's limits are in parts per million; published LOCs for
  metal dusts are usually in percent (*estimate*). Question EHS-D5.
- **The O₂ measurements:** a trace analyzer on the exhaust (G5); a percent-range transmitter (G6), `later` (the G6
  cut); the room monitor (S4), which runs on FT-1's cabinet supply and so is dark whenever FT-1 is locked out or
  unplugged (question EHS-O8). `ftctl` treats a trace cell that never saw the box as a lost signal, not a good one
  (control README §1.1). Nothing in the kit reads the O₂ inside the glove bag: it is purged by count
  ([P-07a](07a-hopper-fill.md) §1), and P-08a adds a handheld meter for the HEPA change (question EHS-H2).

## 8. Bonding and grounding

- **Bonded to building ground:** the box, the stages' frame, the HEPA housing, and every can and the sieve while powder
  is poured, inside the glove bag too, with the cables led out of it (*gap*: through the closure) (*source*:
  `safety.md` §7.3; parts.csv S17). The bag's film isn't static-dissipative, so in the bag the bonds are the only
  static control ([P-07a](07a-hopper-fill.md) §4). The glovebox and a cabinet of FT-1's own join the list if they are
  bought (P1 is `later`, the P1 cut; S21's cabinet only if EHS asks for one, the S21 cut).
- **Targets:** at most 10 Ω to ground; conductive hoses and containers under 1 MΩ (*source*: `safety.md` §7.3, "values
  from NFPA 77 as usually quoted, to be confirmed").
- **Check:** each bond with an ohmmeter at commissioning, monthly, and after each HEPA change (*estimate*), logged in
  the service log's `bond_ohm` column ([`forms/service-log.csv`](forms/service-log.csv)). Whether EHS wants it each
  shift, as `safety.md` §7.3 proposes, is question EHS-D6.

## 9. Housekeeping, change and review

- **Housekeeping:** the box wiped damp after every build ([P-07e](07e-depowder.md)); no visible layer of powder on any
  surface in CB 154 (*estimate*: the accumulation limit is EHS's); damp wipes only until the lab's Nilfisk (S20) passes
  its two checks, then it or damp wipes (`budget-35k/README.md`, the S20 cut; question EHS-P5); never compressed air.
- **Management of change:** before a change to the powder (alloy, size cut, supplier), the quantity kept, the machine's
  gas path or filter (the loop option, a trap, a new element), the `now` set's stand-ins (the glove bag replaced by a
  glovebox, the timed vent by G6), or these procedures, the DHA is reviewed for it
  (*estimate*, after NFPA 652's management of change as secondary sources summarize it). [P-06b](06b-service.md) §6
  sends machine changes here.
- **Review:** at least every five years (§1, *to confirm*), and after any incident ([P-08c](08c-incident-plan.md)).

## 10. What EHS is asked to do

1. Do or commission the DHA, using this page as input.
2. Set the maximum powder kept (§4) and the waste route ([P-07h](07h-fines-waste.md)).
3. Decide on the HEPA (§6) and the passivation route ([P-08a](08a-hepa-change.md)).
4. Say whether samples are to be tested (§2) and whether a field evaluation is needed (§1).
5. Check §11's scenarios, and take on or reassign §12's recommendations.

## 11. Scenarios

A DHA, as secondary sources summarize NFPA 652 Chapter 7 (the wording is unchecked against the standard), identifies
the material's hazards (§2), the places and steps where a dust and an ignition source can meet (§3, §5), the scenarios
that follow, the safeguards that stop each one, and recommendations, each with someone to act on it (§12); it is
written down and reviewed (§9). This is the lab's first pass at the scenarios, for EHS to check (*estimate*
throughout, unless marked).

| # | Scenario | Consequence | Safeguards that stop it | Gap |
|---:|---|---|---|---|
| 1 | **A flash fire at the open box** during the hopper fill or depowdering: powder poured or brushed in air raises a cloud, and static or a spark lights it | burns to hands and face; a fire in the box or on the bench | the lid opens only at SAFE TO OPEN, below 60 °C, with the motors idle; bonding (S17); bronze tools (S18); a closed transfer can; the FR coat and full-face respirator; the Class D extinguisher and sand at hand ([P-07a](07a-hopper-fill.md), [P-07e](07e-depowder.md)) | personnel grounding (question EHS-P3); the equipment where parts are taken out by hand isn't rated Class II, Division 1, Group E (the draft's 12.15.3.1.4, §1; question EHS-D3); FT-1's own powder untested (question EHS-D1) |
| 2 | **A deflagration in the box:** a cloud raised in the closed box (the recoater, the vibrator) and lit by the laser or the hot plate | the box holds 23.5 L and is built for argon at +5 to +10 mbar behind a relief below +20 mbar (*source*: `config.py`; parts.csv E6), not for a dust deflagration (Pmax 6.1 bar for AlSi10Mg, §2): the door or window could fail toward the operator | argon below 1000 ppm O₂ before any layer and a layer aborted above 1500 ppm (§7); the trace analyzer; the lid shut while lasing (the chain) | no deflagration venting or pressure rating; the powder's LOC in argon (question EHS-D5); the MEC against the cloud the recoater raises isn't known (*gap*) |
| 3 | **Ignition in the HEPA housing during a change:** fines meet air or a spark as the housing is opened | a flash fire in the glove bag, whose film is itself fuel; burns; condensate scattered | [P-08a](08a-hepa-change.md): the valves closed, the housing read cool, bonded, opened only in the argon-flushed bag once a handheld meter reads EHS's number, the element straight into oil; the Class D agent at hand | the film isn't static-dissipative, and there is no O₂ number or meter yet (question EHS-H2); the housing's gas at closing is unknown (P-08a §2); while E2 is locked, the room has no O₂ monitor (question EHS-O8) |
| 4 | **The vacuum oven drying powder:** fines drawn into its pump, or hot powder meeting air when it is opened | a fire in the oven or the pump; a flash fire at its door | backfilled with argon and cooled before it meets air (P-07a §3) | a general-purpose oven isn't rated for combustible dust, and its pump can draw fines (question EHS-P7); its 200 °C against a layer ignition temperature nobody has measured (§2) |
| 5 | **Sieving:** static on the sieve or the bag's film lights fines from the pan | a flash fire in the glove bag | a closed, bonded stack (lid, sieve, pan) in the argon-flushed bag ([P-07f](07f-powder-reuse.md)) | the bag's film (question EHS-H2); no sieve yet (`later`) |
| 6 | **The exhaust past the HEPA:** condensate, or a torn element's fines, carried through | as drawn, fines blown into the room at the bench; with a duct to the building exhaust, fines gathering where nobody cleans or watches, far from the lab, and a path for a fire | the HEPA (99.97 % at 0.3 µm, *source*: PR 517's `gas-monitoring/README.md` §3.1); the check valve limits backflow into the box | no duct is drawn: the housing discharges toward G6's place (P-08a §2); who owns a duct, where it discharges and what else it serves (*gap*: Facilities); a torn element shows only as a drop that falls instead of rising, and G4b is `later` |

## 12. Recommendations

Each has an owner, by role or thread, and the step it must come before (*estimate*: for EHS to change).

| # | Recommendation | Owner | Before |
|---:|---|---|---|
| 1 | Make the 5 lb notice to the local emergency response agency, and agree how the parcel is delivered (§1, §4; questions EHS-I1 and EHS-R4) | EHS, with the person in charge of FT-1 | the first lot is ordered |
| 2 | Confirm the room's Class D extinguisher (place, mounting, inspection), a plumbed eyewash within 10 s, a first-aid kit and the nearest AED (question EHS-O7) | EHS and the person in charge | the first powder |
| 3 | Decide whether the box's inside, the open box and the bag's place are classified locations, and what that asks of the equipment (§1, §5; question EHS-D3) | EHS | the first powder |
| 4 | Accept the glove bag for each task, set the O₂ reading the bag must reach, and name a handheld meter (question EHS-H2) | EHS; the procedures thread for the meter | the first powder |
| 5 | Check and log every bond (`bond_ohm`), and settle how often (§8; question EHS-D6) | the person in charge of FT-1 | the first powder |
| 6 | Test the lab's powders: KSt, MIE, MEC, cloud and layer ignition temperatures, and the LOC in argon (§2, §7; questions EHS-D1 and EHS-D5) | EHS or its consultant | the first build (virgin powder); the first HEPA change (the filter sample) |
| 7 | Rule on the HEPA as a dry media collector: accepted as is, a settling trap, or a liquid stage (§6; question EHS-D4) | EHS; the gas and filtration thread (issue 495) | the first build |
| 8 | Settle the exhaust's order and draw its duct: who owns it and where it discharges (§11 row 6) | the gas and filtration thread; Facilities | the first build |
| 9 | Rule on the vacuum oven (§11 row 4; question EHS-P7) | EHS | the first lot is dried |
| 10 | Fit the HEPA's isolation valves with the open-and-tied check, and position switches into `ftctl` (P-08a §3, §6 and §8) | the gas and filtration thread; the supervisor thread for the switches | the first HEPA change after an aluminum build |
| 11 | Agree the bag's argon and how the room's O₂ is watched while FT-1 is locked out (questions EHS-H5 and EHS-O8) | EHS; the gas and filtration thread | the first HEPA change after an aluminum build |
| 12 | Choose the passivation route (P-08a §3; questions EHS-W1 and EHS-H4) | EHS, with the waste contractor | the first HEPA change after an aluminum build |
