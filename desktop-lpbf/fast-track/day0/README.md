# Day 0: the requests that need a person, ready to send

For [issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), PR 294 round 3 (2026-11-28).

**Why this folder exists:** the PR listed as not done that "nothing is bought, built, quoted by a person, or reviewed
by BYU's LSO or EHS". Those steps need people. This folder makes them a morning's work:
- it lists what each office and each seller needs from us, with the numbers;
- it lists what to ask them.

**Status:** nothing here has been sent. BYU's laser-safety and radiation-safety pages redirect to a BYU sign-in, and so
do their archived copies. So the forms themselves are not known; this folder holds the content any such form asks for.
The office that runs laser safety and its public contact route are known (§1, read 2026-12-09).

**Who sends them:** whoever Sterling names, from a BYU account, to the offices below (§1 for laser safety). Sending
them needs a person; an agent can't do it.

## 1. BYU's laser safety program (the LSO's office)

**To:** BYU Risk Management and Safety (RMS), which runs BYU's Laser Safety program
([risk.byu.edu/ehs/shp/laser-safety](https://risk.byu.edu/ehs/shp/laser-safety); the program page asks for a BYU
sign-in). RMS's public [Who should I contact?](https://risk.byu.edu/training-matrix/who-should-i-contact) page lists a
program manager for laser safety, with laboratory, radiation and reproductive-health safety, in RMS's Academic and
Laboratory Safety office. RMS's public route: its [contact page](https://risk.byu.edu/about/contact-us), the main line
801-422-4468 and risk_mgmt@byu.edu; after hours, campus dispatch relays questions to RMS. Read on 2026-12-09 from BYU's
network (PR 266's `drafts/pr294-changes.md` §1). Nobody has been contacted.

**Send:**
- the machine's description;
- §1.1, the data;
- §1.2's interlocks;
- the hazard numbers in [`lso-numbers.md`](lso-numbers.md) (`lso_numbers.py`: PR 266's method, FT-1's inputs).

**Ask for:**
- the registration form;
- the SOP template;
- whether they will treat the closed machine as Class 1 in operation, and which measurement they want to accept it
  (meter, positions, power);
- the service rules: with the box open, the guide laser only (#412 asked for alignment rules at up to 30 W);
- the eyewear;
- the training;
- whether the room needs to be a controlled area;
- **the safety equipment (#412, trimmed 2026-12-13; [`safety-equipment.md`](safety-equipment.md) §5):**
  - **No open-beam service.** Every step above the guide laser runs in the closed, interlocked box
    ([`safety-equipment.md`](safety-equipment.md) §2), and service with the box open is guide laser only. Do they
    accept that, so that no barrier is needed? If they want one anyway: a ceiling curtain at the strip doors (S9a) or
    Newport's PLSP-02 (S9b)?
  - **First light before the Class 1 check.** Is the closed box enough for S2's first full-power runs, with the
    eyewear worn and the NOTICE sign posted?
  - **The eyewear.** Three pairs of LG1 (OD 7+, EN 207 D LB6 at 1070 nm), for two operators and the LSO.
  - **Signs.** Is the NOTICE sign at the strip doors enough, or do they want the lit door sign (S7, S8)? What
    wording, and a sign on CB 154's own door too? Do they supply the machine's labels?
  - **Interlock proof.** Timing the lid and beam-tube switches with the laser's supply on and emission off (EMOFF).
  - **S1 with the loops open.** At S1 the chain isn't built, so the laser's interlock loops stay open, with no
    jumpers. If the guide laser needs the loops made, how do they want S1 run? We'd wait for the chain.
  - **Beam-catch strip.** The screening calculation, or a burn test run in the closed box?

### 1.1 The laser and the beam path

| Item | Value | Source |
|---|---|---|
| Laser | used IPG YLR-400-SM-EOS, CW fibre laser, 1070 nm, 400 W, single-mode (M² < 1.1), made Feb 2015 | `../parts.csv` L1; rating label in the listing photos |
| Classification | Class 4 | |
| Guide laser | IPG's red guide laser (for alignment) | IPG YLR user guide (`../control/README.md`) |
| Beam delivery | fibre to a 5 mm collimator, then a SCANLAB hurrySCAN 25 galvo head (2003), then a LINOS f = 254 mm f-theta objective. From there an interlocked tube runs to a window in the enclosure's lid, then a cover slide, then the build plate | study README §3.1 |
| Spot, peak irradiance | 76 µm, 1.8 × 10⁷ W/cm² | `lso-numbers.md` |
| Enclosure | Saginaw SCE-16EL1208SSLP, 304 stainless (1.9 mm), with no viewing window: a camera looks through its own window in the lid. The beam is enclosed from the fibre to the plate | `../cad/`, study README §3.7 |
| Scan field | FT-1T3 (FT-1's default bed, 2026-12-09): three 104 × 13 mm tensile-bar blanks on a 112 × 51 mm plate, a 104 × 45 mm field, through a Ø100 mm window; the Ø40 mm plate as a hand swap. The lens axis is offset 30 mm from the plate's centre, so the specular return misses the fibre | `../process/README.md`, `../process/out/ft1t3-optics.md` |

### 1.2 Interlocks and safe state

These are from `../control/README.md` §2 and `io-list.csv`:
- **Switches:** one Omron D4NS-2CF direct-opening tongue switch on the lid, one on the beam tube, an E-stop and a key switch.
- **Stray-beam backstop:** four normally closed 75 °C bimetal switches (Sensata 67L075), on the beam tube and the window ring.
- **Safety relay:** all of these run into an Omron G9SE-201 safety relay. Its two outputs open the laser's two hardware interlock loops. A relay on its auxiliary output pulls the scan card's /STOP input, so the list stops in hardware.
- **Software:** it can only request emission.
- **Checked:** a contact-level model of the chain never emits with a contact open, over 1,048,576 transitions.
- **Emission lamp:** on the frame.
- **Service with the box open is guide laser only (2026-12-13).**
  - **Procedure:** every step above the guide laser runs in the closed, interlocked box: the calorimetric check, the
    focus ladders, the field calibration, the step responses and the Class 1 check
    ([`safety-equipment.md`](safety-equipment.md) §2). `ftctl` has no mode that emits with a guard open.
  - **Controlled area for service:** the enclosure behind the strip doors, posted with the NOTICE sign (S10) while the
    box is open. No barrier, unless the LSO picks a fallback (S9a, S9b).
  - **Eyewear OD at 1070 nm**, worn for first light at S2 until the Class 1 check passes:
    - with the 300 W YLR-300-AC: ≥ 5.2 for the direct beam ([`safety-kit-numbers.md`](safety-kit-numbers.md));
    - with the 400 W L1: ≥ 5.3 (`lso-numbers.md`).
  - **Eyewear damage rating:** LG1's D LB6 holds the collimated beam only up to 98 W, so the beam never leaves the box.
  - **Who decides:** the LSO sets the actual rating and the eyewear.
- **Lit door sign (#412; optional since 2026-12-13):** a Thorlabs LSS10 lightbox outside the strip doors, switched by
  relay K5 on the safety relay's X1 output. It is lit exactly while emission is possible. If the LSO wants it, set
  `Config.door_sign = True`: the supervisor then won't arm, or stops a build, with the sign dark
  (`../control/README.md` §2.1).

## 2. EHS and the Fire Marshal's office: aluminum powder and argon

EHS has already approved the lab's aluminum work (Sterling, 2026-12-09). So this request asks EHS to confirm that the
approval covers FT-1's powder steps and the dust hazard analysis below, rather than for a first review.

**Send:** the powder plan, from the study's §3.7 and PR 266's [`safety.md`](../../safety.md) §5 and §7:
- AlSi10Mg first, then 6061 and 7075;
- a small inventory, loaded in a glovebox;
- the box and stages bonded to ground;
- the HEPA element bagged out under argon;
- a Class D extinguisher;
- a respirator when the lid is opened after a build;
- a vacuum listed for aluminum dust;
- fines kept under argon in small, labeled, bonded containers until passivated (PR 266's
  [`powder-spec.md`](../../powder-spec.md) §6, [`safety.md`](../../safety.md) §7.4);
- the powder held to PR 266's powder specification (20–63 µm; FT-1's first lots set its provisional numbers).

**Argon:**
- the machine holds ~24 L of gas;
- the supply is one cylinder, which is the hazard (PR 266 `safety.md` §5.1). FT-1T3 (2026-12-09) runs 86 L/min while
  lasing, about 15 std m³ a 4.1 h build: two size-300 cylinders on a manifold, or a 180 L liquid cylinder for about
  nine builds (`../out/summary.md`, the gas line);
- a room O₂-deficiency monitor (Macurco OX-6), and the exhaust to the building exhaust.

**Ask:**
- to confirm the dust hazard analysis under NFPA 660 (2025; NFPA 484 is now its Chapter 22): Chapter 7 for the
  analysis, Chapter 22 for metals, 22.15 for AM;
- whether the lab's powder reaches 5 lb, which means notifying the local emergency response agency and keeping a
  written emergency plan (NFPA 660 22.10.1.1);
- whether a UL 2011 field evaluation is needed;
- for the powder storage limits;
- for the respirator program and fit testing;
- where the O₂ monitor and the cylinders go, and whether a 180 L liquid argon cylinder may stand in the lab (it boils
  off about 1.8 std m³ a day);
- **the safety equipment (#412, trimmed 2026-12-13; [`safety-equipment.md`](safety-equipment.md) §3 and §5):**
  - **What CB 154 already has:** a Class D extinguisher within reach of the bench, a fixed O₂ monitor (and who
    bump-tests it), a plumbed eyewash within 10 s, a first aid kit, two free places in R4939's cylinder racks, and
    storage for aluminum powder. Each is priced in the kit until EHS says the room has it.
  - **PPE:** required or voluntary respirator use for the powder; whether a flame-resistant coat and personnel
    grounding are required.
  - **Storage:** which cabinet they want for aluminum powder. The one found is rated for flammable liquids.
  - **The room's air-powered vacuum:** is it listed for Group E dust?
  - **The O₂ sensor's height for argon:** Macurco says about 5 ft, while a vendor chart says 12–18 in. Also who
    bump-tests it.
  - **Cylinders:** whether "double fastened" means two straps per cylinder.
  - **Eyewash:** whether one is required.
  - **First aid kit:** whether one is wanted. BYU's lab safety program and its workers' comp manual disagree.
  - **Lockout:** whether unplugging and locking the plug is enough.
  - **Hot work:** whether laser melting in a closed machine needs a hot-work permit.

## 3. Physical Facilities: the laser's circuit

**Request:** a dedicated 208/240 V, 15 A two-pole circuit at the machine's bench.
- The laser's label reads 1/N/PE 200–240 VAC, 10 A.
- The receptacle depends on the laser's cord. Check the cord on arrival, and let the electrician choose.
- Everything else (~440 W) runs on one 120 V 20 A circuit. L1 is water-cooled and takes the building-water loop below, whose pump plugs into any other receptacle with 5 A to spare. A chiller would need a third circuit, a dedicated 120 V 20 A one (a TEYU CW-6000DN draws up to 17.4 A), only if Facilities refuses the loop (#493).
- **Chilled water instead of a chiller** (#411): a water-cooled laser can take a small closed loop off the building chilled water that feeds the atomizer, with no third circuit ([`../cooling/README.md`](../cooling/README.md)). This is the plan since 2026-12-16: `parts.csv` counts the loop (L10w), not the chiller (L10; #493). Send Facilities [`chilled-water-questions.md`](chilled-water-questions.md) with this request. An air-cooled 300 W laser (the 120 V option L1v1) would need only a small recirculator for the scan head, on an ordinary outlet.
- Source: `../control/README.md` §3, `power-budget.csv`.
- **In CB 154:** the 2026 renovation (Facilities work order R4939) planned no circuit like this, but the atomizer's heat-exchanger circuit (two-pole, 1PA-3,5) may be unused. See [`cb154-facility.md`](cb154-facility.md) for the room's circuits, utilities and the questions to send Facilities with this request.
- **If L1 is replaced** (2026-12-11; see §6 of [`../sourcing/2026-12-11-laser-and-used-parts.md`](../sourcing/2026-12-11-laser-and-used-parts.md)):
  - another YLR-400-SM-EOS, or a YLR-400/500-WC, needs this same circuit and water: the building loop, or a chiller on its own 120 V 20 A circuit. The YLR-400-SM-EOS also looks water-cooled: the same model's label panel has water in and out.
  - The air-cooled YLR-500-AC takes 100–240 V (1.6 kW). It can run on this circuit or on a dedicated 120 V 20 A circuit, and it needs no chiller.
  - No floor-plan photos had been posted in PR 294 by 2026-12-11, so the machine isn't placed yet.

## 4. Questions for sellers and makers, before paying

| To | Ask | Why |
|---|---|---|
| The laser's eBay seller, and IPG with the serial number | Does this unit have back-reflection protection or a back-reflection sensor? What are its hours? Does a test log exist? Which collimator does it have, and what is its beam diameter? | Edison's top risk (study §6.1), `../process/` |
| The laser's eBay seller | A photo of the rating label: which country made the unit? Does it have an analog power input, or only RS-232? | no PRC-made laser, new or used (PR 266's [`decisions.md`](../../decisions.md) item 3); closed-loop control needs the analog input (`../control/README.md` §5, §12) |
| The hurrySCAN 25's seller | Does the head's correction table or calibration sheet come with it? Is it water-cooled, and is the aperture as listed? | `../control/README.md` §6 |
| The RTC4's seller | Does the card come with its driver package and any `.ctb` files? | `../control/README.md` §6. SCANLAB's public RTC4 package (2023-11-02) already has the 64-bit DLL and the x64 driver |
| SCANLAB | correXion for this head and lens, from a burned grid | study README §3.2 |
| Ideal Vacuum (FT-1V only) | the drawing of P107540, the 12 in. cube frame, with its face opening | the deck needs ≥ 247 mm (`../cad/README.md`). The opening isn't published; the estimate is 250–260 mm (`../live-reads-2026-11-28-notes.md`) |
| Zaber | the acceleration limit of the X-LSM150B (FT-1T3's recoat stage) and of the X-LSM100B (FT-1V only), which isn't published | the recoat time (`../process/README.md`) |
| Edmund Optics | the damage threshold of #29-606's broadband NIR II coating at 1070 nm, CW, and whether it comes with a test report | FT-1T3's Ø100 window (`../README.md`, FT-1T3) |
| A wire-EDM shop | a quote and lead time for the T3 well block's 112.2 × 51.2 mm R5 bore through 40 mm of 6061, from a blank we saw and drill for the wire | FT-1T3's block (`../parts.csv` F1e, not quoted; the schedule assumes 1–3 weeks) |
| Harris (or the argon supplier) | the 25GX regulator's flow for argon at 100 std L/min from a 200 psig cylinder: no Cv or capacity is published | FT-1T3's 86 L/min (`../out/summary.md`); Victor's SR450D publishes Cv 0.27 |
| BYU Purchasing | Can eBay listings go on a purchasing card? No public page says. | the used laser chain is on eBay |

**Card limits on BYU's public pages**, from `../live-reads-2026-11-28.csv` (read 2026-11-28):
- **Per purchase:** "up to $3,500". Raises "will not be approved", and split transactions are prohibited. Over $3,500, "Create a Workday requisition instead".
- **Per month:** $10,000 on an individual card, $20,000 on a department custodian card.
- **What that means for FT-1:** its card purchases come to about $49,500 at high prices (`../fast_track.py`, rerun 2026-12-13 with the trimmed safety kit). Plan the day-0 orders across more than one card, or put some vendors on a Workday requisition. McMaster and Zaber (both stages on one order) are each over $3,500 and need one. Since the trim, Thorlabs' lines are under the limit, and there is no Laservision order.

## 5. BYU's metal-AM lab

**Ask:**
- for their Class 4 SOP and their dust hazard analysis, as templates;
- whether their Concept Laser M2 takes a reduced-build-volume insert (alternative G in the study's §2).

## 6. BYU's export control office (before FT-1's closed-loop hardware is ordered)

**Send:** PR 266's question 8 in [`export-control-closed-loop.md`](../../drafts/export-control-closed-loop.md), with
[`closed-loop.md`](../../monitoring/closed-loop.md) §6 and §7. FT-1 has a laser (ECCN 2B910.a) and an argon purge (b: an
inert gas atmosphere); its coaxial photodiode may count under c.3 as a "radiometer"; with closed-loop software (d) it
would meet 2B910 too (`../control/README.md` §12).

**Ask:** whether FT-1 with modes 1–3 falls under 2B910, and what that means for who may work on it and what may be
published. Send it before MON10 (`../parts.csv`) is ordered. Nobody has been contacted.
