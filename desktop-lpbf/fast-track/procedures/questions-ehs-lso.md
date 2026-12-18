# Questions only EHS or the laser safety officer can answer

> **For the review of the FT-1 procedure drafts** (issue 491). The drafts don't answer these; each says what it assumes
> until the answer comes. Send them with the drafts, in one message per office. Several restate day 0's questions
> (`day0/safety-equipment.md` §5) in the procedures' terms: the last column says which, so nobody answers twice.

**The four the request named** are EHS-P1 (respirator), EHS-P2 (flame-resistant coat), EHS-P3 (grounding the person) and
EHS-P5 (whether the room's vacuum is listed for Class II Group E).

**The machine these are asked for** is the `now` machine of the $35,000 plan
([`budget-35k/README.md`](../budget-35k/README.md)): powder loaded in an argon-flushed glove bag (no glovebox yet), the
room's Amerex B570 Class D, the lab's Nilfisk vacuum and full-face respirators, one argon cylinder, and no exhaust
percent-range O₂ transmitter (G6), layer camera or extra thermocouples until after the first coupons. EHS-O4 and
EHS-O5 come from that plan.

**The LSO's e-mail of 2026-12-16** asked for written alignment procedures, alignment training and its records, an
emission light and signage, and lockout wherever maintenance has a shock hazard. The drafts that answer it are
[P-06d](06d-alignment.md), [P-06c](06c-training-records.md)'s level L, [P-06e](06e-emission-light-signs.md) and
[P-06f](06f-lockout-tagout.md); what they leave for the LSO and EHS is LSO-L1 to L7, LSO-S1 to S5, EHS-L1 to L4 and
EHS-O8. **Three of them block S2's first emission:** LSO-L4 (how the beam's gate is permitted before the gas exists),
LSO-L5 (a PERMIT RESET outside the board's box) and LSO-L7 (who may align before anyone has level L).

## For EHS (BYU Risk Management and Safety)

### Powder handling and PPE

| ID | Question | Where it matters | Meanwhile the drafts assume | Day 0 |
|---|---|---|---|---|
| EHS-P1 | **Respirator:** is a respirator required, or voluntary, for opening FT-1 after a build, filling the hopper, depowdering, sieving and the HEPA change with 20–63 µm aluminum powder? Does that need a workplace assessment? The lab has two full-face respirators, with two people fit-tested on them (`budget-35k/README.md` calls their filters P3, the European class; the drafts ask for NIOSH P100 on the label); the parts list had a P100 half mask worn with goggles (parts.csv S13, S14). Is the full face piece what you want, and does each new operator need a fit test on it? | [P-07a](07a-hopper-fill.md) §2, [P-07e](07e-depowder.md), [P-08a](08a-hepa-change.md) §4, [P-06c](06c-training-records.md) | the lab's full-face respirator with NIOSH P100 filters, worn for every open-powder step, inside BYU's respirator program (medical clearance, training, fit test, yearly) | EHS 2 |
| EHS-P2 | **Flame-resistant coat:** is one required for powder work (parts.csv S15, Nomex IIIA)? | P-07a §2, P-08a §4 | worn for all open powder | EHS 2 |
| EHS-P3 | **Grounding the person:** is personnel grounding required for powder transfers (a wrist strap or heel grounder, S17's note)? | P-07a, [P-08b](08b-dust-hazard-analysis.md) §5 | not required; bonded cans and tools only | EHS 2 |
| EHS-P4 | **Second person:** must a second person be in the room while powder is open (the hopper fill, depowdering)? | P-07a §2, P-07i §2.D | required at the machine, and while the glove bag is open or being emptied | – |
| EHS-P5 | **The room's vacuum:** is the lab's Nilfisk CFM 118EXP, CB 154's explosion-proof vacuum, listed for Class II, Division 1, Group E (aluminum), and will Nilfisk accept AlSi10Mg in writing? We'll read its nameplate and ask Nilfisk if you'd rather. If not, is McMaster 5572N116 the one you want? | [P-07b](07b-spill-response.md), [P-07e](07e-depowder.md), [P-06a](06a-operating-sop.md) §4.2 | no vacuuming of powder until both are confirmed; brushing and oil-damp wipes only (EHS-W5) | EHS 1 |
| EHS-P6 | **How much powder:** the most aluminum powder (with fines and waste) FT-1's area and CB 154 may hold, counted with the atomizer's | [P-07f](07f-powder-reuse.md) §4, P-08b §4 | one build's powder plus the recovered lot at the machine; the rest sealed in the atomizer's powder storage | EHS 3 |
| EHS-P7 | **Drying the powder:** P-07a dries each lot under vacuum before use. May a general-purpose vacuum oven dry aluminum powder at all (it isn't rated for combustible dust, and its pump can draw fines), and if so, which oven and where? The powder goes from the glove bag to the oven and back in a closed, bonded metal vessel. | [P-07a](07a-hopper-fill.md) §3 | no lot is dried until you answer and an oven is found (`tools-and-supplies.csv`; PR 517, open, keeps its oven `later`) | – |

### Receiving

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| EHS-R1 | Where do argon cylinders and sealed aluminum powder go on the day they arrive, before the room is ready? The cylinder supplier delivers straight to CB 154 (PR 517, open, `supply/README.md` §8): may a cylinder be accepted before S22's wall bracket is anchored, and who must meet it? | [P-01](01-receiving.md) §6 | they wait for your review, strapped and sealed; no cylinder is accepted until S22's bracket is anchored and a trained person meets the delivery | EHS 1 (partly) |
| EHS-R2 | Which powder storage do you want: the atomizer's powder storage in CB 154, sealed bottles only (the $35,000 plan's choice), or a cabinet of FT-1's own (the steel cabinet we found, rated for flammable liquids, S21)? | P-01 §6.2 | the atomizer's storage, sealed; spent powder in sealed steel cans (B0500) | EHS 4 |
| EHS-R3 | Where does the lab's SDS file live, and does it need anything for the Class D agent, the argon, the mineral oil and (when it comes, S23) the bump-test gas? | P-01 §6.1, §6.3 | a binder by the strip doors | – |
| EHS-R4 | **The powder's delivery.** PR 517 (open) plans the first lot as 10 kg (22 lb) in two sealed 5 kg containers, shipped as a hazmat parcel (UN 1309 or UN 1396), so the room passes 5 lb the day it lands. May the parcel come through Mail Services to 350 EB, or must it come to CB 154? And is the 5 lb notice (EHS-I1) made before the order? | P-01 §6.2, [P-08c](08c-incident-plan.md) §2 | not ordered until EHS-R2 and this are answered and the notice is made | EHS 3, 4 |

### Spills and waste

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| EHS-S1 | **Spill size:** up to what size may a trained user clean up a powder spill, and must a second person be in the room? | P-07b §2 | about 60 g (one Ø40 hopper load, *estimate*), on a hard, dry surface, with a second person in the room | – |
| EHS-S2 | **Spill kit:** is the kit in parts.csv S19 (Class D agent, bronze dustpan, horsehair brushes, bags) what you want by the machine? | P-07b §7 | S19 | – |
| EHS-S3 | **Swept powder:** does swept or spilled powder go as hazardous waste, or may it be passivated with the fines first? | P-07b §3, [P-07h](07h-fines-waste.md) | waste, passivated in oil first | – |
| EHS-W1 | **Passivation:** do you accept mineral oil for fines, sieve oversize and the HEPA element (NFPA 660 22.15 names oil or water)? | P-07h §3, P-08a | oil, in steel cans, in the glove bag (EHS-H2) | – |
| EHS-W2 | **Where waste waits:** where do closed cans of passivated fines wait for pickup? | P-07h §4 | apart from the sealed powder in the atomizer's storage (no cabinet of FT-1's own in the `now` set), away from water | – |
| EHS-W3 | **Who takes it:** which contractor, how is a pickup asked for, and what label do they want? | P-07h §4 | BYU's unwanted-lab-material process | – |
| EHS-W4 | **Oil or water:** if the contractor wants water, how is the hydrogen to be vented and assessed? | P-07h §3 step 6, P-08a §3 | not used | – |
| EHS-W5 | **Wipes, and the oil itself:** after each build the box walls are wiped of fresh condensate (P-07e §5), and spills end with a wipe (P-07b). Water on aluminum fines makes hydrogen, so the drafts damp the wipes with mineral oil and put them in the oil can, as P-08a does inside the HEPA housing. Do you accept oil-damp wipes, or do you want water-damp ones (held in a vented, never sealed container)? Mineral oil is combustible: what flash point and storage do you want for it? | [P-07b](07b-spill-response.md), [P-07e](07e-depowder.md) §5, P-07h §3, P-08a | oil-damp wipes into the oil can; the oil in its own closed can, away from heat | – |

### Running: the SOP, attendance and service

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| EHS-O1 | **O₂ alarm:** who resets the room O₂ monitor's alarm and clears re-entry? Who bump-tests it, and how often? Where should its sensor sit for argon (about 5 ft, as Macurco says, or 12–18 in.), and at what set point? FT-1's bump-test kit (S23) waits until the first scheduled test: may we borrow EHS's test gas, or does EHS test the room's monitors? | P-06a §4.1, §9.2 | the person in charge, after O₂ reads 20.5 % or more; the first bump test within the first month | EHS 5 |
| EHS-O2 | **First aid:** is the posted first-aid text right (burns, powder in the eyes), and what must be posted in CB 154? | P-06a §9 | as drafted | EHS 6 |
| EHS-O3 | **Changes:** does EHS re-approve the SOP after each change, or only at the yearly review? | P-06a §11 | yearly, and after any change or incident | – |
| EHS-O4 | **Venting without a percent-range O₂ reading:** until the exhaust's transmitter (G6) is fitted, the lid opens after a timed air purge. Is a set time acceptable, and how long? Should someone read a portable O₂ meter at the lid as it opens? | P-06a §6, §7 | at least the model's 19 min for the first coupon build (at the model's 10 L/min vent flow, an *estimate*), and a portable O₂ meter read at the lid before it opens (borrowed from EHS, if you can lend one); the room monitor guards people after that | – |
| EHS-O5 | **One cylinder:** FT-1's Ø40 bed runs on one argon cylinder, changed between builds. A second cylinder on a header (the T3 bed) needs the College's industrial hygienist; FT-1's cylinders count toward the booth's two if they stand there; PR 517 (open) counts FT-1's one cylinder as a third in CB 154, beside the atomizer's two. Where should FT-1's cylinder stand, and who answers for the second? | P-06a §4.1, P-01 | one cylinder, in S22's wall bracket | EHS 5 |
| EHS-O6 | **A whole cylinder released.** The room monitor closes FT-1's argon solenoids, but the cylinder valve, the regulator and the line up to them stay pressurized. If a full cylinder (about 9.5 std m³, parts.csv G2b) emptied into the powder enclosure (about 1,300 ft³, 37 m³, from its dehumidifier's flow, `day0/cb154-facility.md`) and mixed with no fresh air, O₂ would fall to about 17 % (*model*: 20.9 % × 37 / (37 + 9.5)), below the 19.5 % alarm. Is the enclosure's ventilation enough, who closes the cylinder valve after an alarm, and who decides re-entry? | [P-06a](06a-operating-sop.md) §9.2, [P-08c](08c-incident-plan.md) | nobody goes back in to close anything; the fire department and you are told the cylinder valve is open; re-entry is yours | EHS 5 |
| EHS-O7 | **What CB 154 already has, confirmed before the first powder:** the room's Amerex B570 Class D (its place within 75 ft of travel, its mounting and its inspection tag; `budget-35k/README.md` counts it as the room's, while `day0/safety-equipment.md` §3.4 still lists the room's Class D as unknown), a plumbed eyewash reachable within 10 s (ANSI Z358.1, as day 0 asks) and its weekly flush, a first-aid kit, and the nearest AED. Will you walk the room with us? | P-06a §4.1 and §9, [P-07b](07b-spill-response.md) §1, P-08c §2 | no powder in the room until each is confirmed | EHS 1, 6 |
| EHS-O8 | **The room O₂ monitor goes dark during most lockouts.** FT-1's room monitor (S4, a Macurco OX-6) runs on FT-1's cabinet supply (*source*: `control/power-budget.csv`, `control/io-list.csv` G-07), and it is the only O₂ monitor the repo knows of in CB 154 (S4's note in parts.csv: none is listed for the atomizer's argon; EHS-O1 asks what the room has). So whenever FT-1's cabinet is locked out (most service, the HEPA change) or unplugged, or the power is cut, the room has none. Must the atomizer stop using argon then? Do you want a portable O₂ monitor at the work, or the room monitor on a supply that no FT-1 lockout touches (for the wiring thread, PR 506)? | [P-06f](06f-lockout-tagout.md) §3 E6 and §5 step 3, P-06b §3, [P-08a](08a-hepa-change.md) | the argon closed and bled before the cabinet is locked; no argon used in the room while it is dark, unless a portable meter reads where people work; the atomizer's users told | EHS 1 |
| EHS-A1 | **Lone work:** may one trained person run FT-1 alone in CB 154 (outside powder handling)? | [P-07i](07i-attendance.md) §2.D, P-06b §3 | someone knows the operator is there | – |
| EHS-A2 | **Detection:** does CB 154 have a smoke or heat detector that covers the machine, and does it reach someone after hours? | P-07i §2.C | not known; no overnight builds | – |
| EHS-A3 | **Overnight:** under what conditions, if any, would EHS accept an unattended or overnight build? | P-07i §2.C | not allowed until EHS and the LSO agree in writing | – |
| EHS-V1 | **Lockout:** is unplugging and locking the plug enough under the cord-and-plug exception for FT-1's 120 V equipment? Does each person need their own lock? Is BYU's lockout training needed for level C? And would you send BYU's lockout program and its forms, so [P-06f](06f-lockout-tagout.md) can move into them? | [P-06f](06f-lockout-tagout.md), P-06c §2 | plug lockouts; one lock a person | EHS 7 |
| EHS-V2 | **Electrical:** may the lab open FT-1's electrical enclosures at all, or only Physical Facilities' electricians? | [P-06f](06f-lockout-tagout.md) §4 | the 208/240 V circuit is Facilities' only | – |
| EHS-L1 | **Personal locks:** does BYU's lockout program issue each authorized person a lock, keyed differently? The kit (S26) has three keyed-alike padlocks, so one key opens all three | P-06f §6 | one person uses the kit's three at a time; anyone else locks on with their own BYU lock | EHS 7 |
| EHS-L2 | **The meter test and energized work:** who is a qualified person for testing absence of voltage on FT-1's 120 V cabinet and 240 V laser circuit, with what meter and PPE? And whom do we call if a fault can only be found live? | P-06f §2, §5 step 7 | a qualified person, a CAT III meter, live-dead-live; no live work by the lab | – |
| EHS-L3 | **The argon cylinder:** is a tag on the closed cylinder valve enough during gas-panel work, or do you want a valve lockout? | P-06f §3 (E8) | a tag | – |
| EHS-L4 | **An absent person's lock:** what is BYU's procedure for removing it? | P-06f §6 | the person in charge of FT-1 asks you first | – |

### Training

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| EHS-T1 | **Class D extinguisher:** who trains users on it, and must every operator be trained, or only some? | P-06c §2, P-07b §1 | every level B user | – |
| EHS-T2 | **HEPA change:** does EHS want to sign off the people who change the HEPA, or watch the first change? | P-06c §2, P-08a §4 | EHS told before the first change | – |
| EHS-T3 | **Records:** where should training records be kept, and for how long? | P-06c §4 | by the lab, off the public repo | – |

### The HEPA change

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| EHS-H1 | Do you want to be there for the first HEPA change after an aluminum build? | P-08a §4 | EHS told in advance | – |
| EHS-H2 | **The glove bag in place of a glovebox.** The `now` set has no glovebox (P1 is `later`): weighing out, sieving, depowdering, passivating fines and opening the HEPA housing happen in an argon-flushed polyethylene glove bag (Sigma-Aldrich AtmosBag Z530212, `budget-35k/adds.csv` A01). It is purged by three fills, nothing reads the O₂ inside, and the cans, tools and housing are bonded by cables led out through its closure. Its film isn't static-dissipative, and filter fines ignite below 3 mJ, condensate below 1 mJ (P-07h §1). Is the bag acceptable for each of those tasks? If not for some (the fines, the HEPA element), do you want a static-dissipative bag (we found none for sale) or the glovebox first, and how are those tasks done meanwhile? What percent-O₂ reading in the bag, read with a handheld meter, must be reached before powder or the HEPA housing is opened in it? (The bag evidence in `pareto/safety/options.csv` is for a different polyethylene bag, Thermo 092717.LK, not this one.) And CB 154's work order planned a glovebox circuit (`day0/cb154-facility.md`): is there a glovebox in the room we could use? | [P-07a](07a-hopper-fill.md) §1, [P-07e](07e-depowder.md) §1, [P-07f](07f-powder-reuse.md) §2, [P-07h](07h-fines-waste.md), [P-08a](08a-hepa-change.md) §3 and §7, [P-08b](08b-dust-hazard-analysis.md) §3 | the AtmosBag, bonded, for weighing out and depowdering; **no HEPA change after an aluminum build until EHS-H1, H2, H3 and H5 are answered** | – |
| EHS-H3 | Until the isolation valves are fitted, may the element be changed after an aluminum build by any other route? | P-08a §7 | no | – |
| EHS-H4 | Do you prefer controlled oxidation or water to mineral oil for the element? | P-08a §3 | oil | – |
| EHS-H5 | **Argon for the bag during a HEPA change.** The HEPA change locks FT-1's one cylinder shut ([P-06f](06f-lockout-tagout.md) §3, E8), and no hose from a cylinder to the bag is drawn. Where may the bag's argon come from: a second cylinder (a fourth in CB 154, since PR 517 counts FT-1's own as a third beside the atomizer's two), the atomizer's supply, or a tee upstream of the locked valve? Three fills of the 280 L bag take about 0.85 m³, about 9 % of a 9.5 std m³ cylinder (*model*). | P-08a §3 and §5, P-07a §1 | the change waits until one of them is agreed | – |

### The dust hazard analysis

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| EHS-D1 | Will EHS do the DHA, or name a consultant? Should samples of our virgin, used, oversize and filter powder be tested (KSt, MIE, MEC)? | P-08b §2, §10 | published values for AlSi10Mg | EHS 3 |
| EHS-D2 | Which edition of NFPA 660 (or 484 and 652) does BYU's fire marshal enforce? | P-08b §1 | NFPA 660 (2025) | – |
| EHS-D3 | Is the inside of FT-1's box, the open box, or the place the glove bag is used a classified location (NEC Articles 500–503)? What does that ask of the motors and heaters inside? | P-08b §5 | not classified; the box is inert while anything is powered and hot | – |
| EHS-D4 | FT-1's HEPA is a dry media filter on an argon exhaust that collects aluminum condensate (KSt likely over 150). Does it need the authority's acceptance, a settling trap ahead of it, or a liquid stage? | P-08b §6, P-08a | as designed, with P-08a's change | – |
| EHS-D5 | FT-1 starts a layer below 1000 ppm O₂ and aborts above 1500 ppm. Is that enough under NFPA 69, or do you want the powder's limiting oxygen concentration in argon measured or cited? | P-08b §7 | the limits in `ftctl` | – |
| EHS-D6 | How often should the bonds be checked (each shift, monthly), and are the 10 Ω and 1 MΩ targets right? | P-08b §8 | monthly, logged | – |

### The incident plan

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| EHS-I1 | Who notifies the local emergency response agency at 5 lb (NFPA 660 22.10.1.1), and does the fire department want a walk-through? | [P-08c](08c-incident-plan.md) §2 | EHS sends it | – |
| EHS-I2 | How do students report incidents and near misses: the Incident Reporting System directly, or through their supervisor? | P-08c §1 | through the supervisor | – |
| EHS-I3 | Who signs the restart after an incident? | P-08c §4 | EHS (and the LSO for a laser incident) | – |
| EHS-I4 | What signs do EHS and the fire marshal want on CB 154's door (combustible metal, no water; argon; laser)? | P-08c §2 | "combustible metal powder: no water" | – (laser signs: LSO 5) |

## For the LSO (Lab, Laser and Radiation Safety)

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| LSO-O1 | **The key:** where is the key switch's key kept between builds, and who may hold it? | P-06a §2 | with the person responsible during a build; otherwise where you say | – |
| LSO-O2 | **Stops to report:** which faults do you want to hear about (an interlock opening with nobody at the lid, a stray-beam trip, back reflection), and do you want to see the machine before it re-arms? | P-06a §7 | those three, before re-arming | – |
| LSO-O3 | **Laser training:** which of BYU's laser courses do operators of a Class 1 machine with an embedded Class 4 laser need? And those who service it with the box open (guide laser only)? | P-06a §2, P-06c §2 | your standard course for both | LSO 7 |
| LSO-O4 | **The SOP:** must it be in your template, and who signs it? | P-06a §11 | this format until the template arrives | LSO 7 |
| LSO-O5 | **Holding a build after an interlock opens:** PR 510 (still open) would let `ftctl` hold a build after some faults instead of ending it, and lists INTERLOCK_OPEN among them; the hold keeps the beam off, and resuming needs SAFETY RESET and LASER START by hand. It is off by default until you and EHS have reviewed it. May an opened interlock hold a build, or must it always end it? | P-06a §7, [P-07c](07c-cup-overflow-refill.md) §4 | every fault ends the build (the hold stays off) | – |
| LSO-O6 | **Class 1 in operation:** is the closed machine Class 1 in operation once the Class 1 check (P-06d A15) passes, so that the powder enclosure needs no controlled area then? Which measurement do you want for it? Until it passes, the drafts treat every closed-box emission as Class 4 | [P-06d](06d-alignment.md) §2 rule 4, A15; P-06a §4.2 | eyewear and the NOTICE sign for every emission until the check passes | LSO 1, 3 |
| LSO-O7 | **Eyewear:** are three pairs of LG1 (S2, OD 7+ at 1070 nm) enough for everyone inside the strip doors while emissions count as Class 4? | P-06a §4.2, P-06d §2 rule 4 | nobody beyond the three wearers inside the strip doors during an emission | LSO 4 |
| LSO-O8 | **The scan controller board** (issue 551) gates the laser in hardware (two watchdogs, an O₂ and sample-valve permit, a host heartbeat and a dwell limit, latched until a RESET), but it isn't part of the interlock chain, which still opens the laser's own loops. Do you want its gate tests witnessed before S2 (custom-control's bench proof of a dead host, with the chain open so nothing can emit)? | P-06a §3 and §7, [P-06e](06e-emission-light-signs.md) §2 | told before the bench proof; the chain, not the board, is what the procedures rely on for people | – |
| LSO-R1 | **Registration, and power before it:** what must be registered, and when? May the laser be powered for the no-emission check on arrival and S1's guide-laser checks (loops open, no jumpers) before it is registered? | [P-01](01-receiving.md) §5.1, P-06d A1 | no emission before registration; power for those checks only if you agree | LSO 7, 8 |
| LSO-V1 | **Repeating the Class 1 check:** which changes need it repeated (the window, its ring, the camera port, a box panel, the beam tube, the head)? Which need a new registration? | P-06b §6 | tell you after any of them; you decide | LSO 1 |
| LSO-V2 | **The guide laser:** is service with the box open on the guide laser alone fine with the NOTICE sign and no eyewear (its class from IPG's manual)? | P-06b §2 | yes, no staring into apertures | LSO 2, 5 |
| LSO-V3 | **The chain:** who may work on the interlock chain, and do you want to witness its re-test after a change? | P-06b §4, §5 | level C, with you told before | LSO 6 |
| LSO-T1 | **The authorized-user list:** what format, and do you sign each addition? | P-06c §4 | name, level, next due date | LSO 7 |
| LSO-A1 | **Attendance:** do you agree with the attendance rule, and would you ever accept an unattended or overnight build once the machine is accepted as Class 1? | P-07i | not allowed until EHS and you agree in writing | – |
| LSO-I1 | **Laser incidents:** which clinic sees laser eye injuries, and what do you need in the report? | P-08c §5 | the nearest eye doctor, the same hour | – |

### Alignment, the emission light and the signs (your e-mail of 2026-12-16)

| ID | Question | Where it matters | Meanwhile | Day 0 |
|---|---|---|---|---|
| LSO-L1 | **Alignment training:** is level L's checklist enough, which of BYU's laser courses does it need, and do you sign each person onto the list for alignment? Who may train others? | [P-06c](06c-training-records.md) §2, §3; [P-06d](06d-alignment.md) §3, §8 | the checklist as drafted; your standard course; you sign | LSO 7 |
| LSO-L2 | **Being there:** do you want to be present for S2's first emission, the first focus ladder, the first burned grid and the Class 1 check, or told before? And as the second person in the room? | P-06d §2 rule 6, §3, §5 step 5 | told before each; present for the Class 1 check | LSO 1, 3 |
| LSO-L3 | **Open alignment:** P-06d allows the guide laser alone with the box open, and nothing else. Is that the rule you want, and is the alignment log's content what you need to see? | P-06d §2, §7 | yes | LSO 2, 8 |
| LSO-L4 | **The beam's gate before the gas exists.** The scan controller board fires the beam only with its permits made, and permit P1 needs the trace O₂ analyzer's relay and the sample valve's coil. At S2 neither exists, and from FT-0 the sample valve opens only once G6 reads under 1.5 % O₂, and G6 is cut, so no closed-box task can fire as the board is built (*source*: `control/scan-controller/design/spec.md` P1; `cad/README.md` S2). P-06d drafts an LSO-approved test plug on IN1/IN2, labeled "P1 BYPASS: commissioning only", logged, and removed and checked before any build; never a function generator, a jumper or a wire on the laser's modulation input. The monthly and after-service tasks (P-06d A8, A9, A14 and A16) need P1 too: under argon after a purge, or with the same plug, which then isn't for commissioning only. Do you accept that, and which gate source do you want for the laser's 30-day check, the one-time test inside the used laser's return window (`execution-plan.md` §1.2)? PR 556 drafts it with the head parked and a function generator on the gate, both of which P-06d rules out (rules 10 and 12). Also: `ftctl` can't run at S2 as configured (it would fault on the missing thermocouples, the room monitor and G6), so S2 needs a named configuration you have seen | [P-06d](06d-alignment.md) §2, §4, §5 | no closed-box emission until you answer | – |
| LSO-L5 | **PERMIT RESET.** The board's beam permit latches off at power-up and after any permit drop, and a person must press RESET: SW2 inside the board's box (six screws), or a panel button on J9 that no BOM or station has yet. SW2 can't serve meanwhile: P-06f §4 opens the board's box only under lockout, with the board off, so the drafts hold every emission, builds included, until the button is wired (P-06d rule 14). Do you want a panel button, next to SAFETY RESET, before S2? If you'd allow SW2 meanwhile (say, the box opened with the key out; it holds 24 V at 4 W at most, *source*: the enclosure's lid label), say how. And after a permit drop, may the operator press it once the cause is found and logged? | P-06d §5, [P-06e](06e-emission-light-signs.md) §2 and §7 finding 3, P-06a §4.2 step 9 | no emission until the button is wired or you answer; the cause found and logged before each RESET | – |
| LSO-L6 | **The Class 1 check's positions and duty** (A15). Beyond the dump: where do you want the beam for it (the field's edge, a bead-blasted plate, the worst seams)? P-06d never puts a polished plate in the beam and never parks it (rules 8 and 10), and the board ends any single gate-on after about 100 ms (430 ms with JP2), so the beam keeps moving, in gates of 50 ms or less; is that acceptable for the measurement? | P-06d A15 | the positions as P-06d lists them | LSO 1, 3 |
| LSO-L7 | **Who aligns first.** Level L needs level B, and level B's supervised builds need an aligned machine. Will you authorize the named commissioning team, in writing, for A1 to A16 before S2? Should A10 (the back-reflection test) and A15 (the Class 1 check) be done only by a trainer with you there? Do you want a baseline eye exam for the people who align? | [P-06c](06c-training-records.md) §2, P-06d §3 | the team named before S2; A10 and A15 with you there; no eye exam unless you ask | LSO 7 |
| LSO-S1 | **The NOTICE sign:** is the wording on S10 right (its printed face isn't confirmed), and should it be up all the time, or only for first light, service and open alignment, as drafted? While every closed-box emission is treated as Class 4 and LG1 is worn (until the Class 1 check passes), do you want a DANGER sign instead of NOTICE? (From memory, not checked: Z136.1 uses DANGER for Class 4 areas and NOTICE for temporary service areas; the standard is sold and wasn't read.) | [P-06e](06e-emission-light-signs.md) §4 #1 | posted only for those, stored in the holder otherwise | LSO 5 |
| LSO-S2 | **The emission light:** is the stack light's red tier with the EMISSION ON lamp the emission light you asked for? Will you check at S2 that both can be seen through LG1 and from the strip doors? | P-06e §2 | yes; checked at S2 with you | LSO 5 |
| LSO-S3 | **Labels:** which parts of the enclosure need the "when open" and the "when open and interlock defeated" labels, and do you want a Class 1 label with the embedded laser's data on the machine? Do you supply the labels? | P-06e §4 #2 to #5 | the list in P-06e §4; S25's labels | LSO 5 |
| LSO-S4 | **A lit sign at the entry:** do you want one that lights while the laser can emit (S7 and S8, about $500)? It isn't in the `now` set: under the $35,000 cap it would need a matching cut | P-06e §5 | no | LSO 5 |
| LSO-S5 | **Where `ftctl` is run from.** With the Windows PC gone, `ftctl` runs on the Pi at the machine. A terminal anywhere else (a laptop over SSH) would be an operating control more than 2 m from the emission indicator (21 CFR 1040.10(f)(5)(iii)). P-06e says `ftctl` is run only from the screen at the machine: is that your rule too? | P-06e §2 | only at the machine | – |

## Not for EHS or the LSO (other threads)

These came up while drafting; they belong to other runs, so the drafts leave them as gaps:
- the disc's screw torque and the tool (the fasteners run, PR 498, which sets 0.15 N·m; [P-07d](07d-substrate-disc.md) uses it);
- the hopper's capacity and the powder per build (the hopper run, PR 511; P-07a, P-07c);
- the HEPA element, its final pressure drop and the gauge (the remaining-gaps run, PR 517, which proposes them; P-08a quotes them);
- the coupons' acceptance limit (the commissioning run, PR 508, which proposes it; [P-07g](07g-coupon-removal.md) points to it);
- the receiving address and storage plan (the remaining-gaps run, PR 517; P-01);
- the operator station: the board's J9 PERMIT RESET is on no station, and until it is wired nothing fires (P-06d rule
  14; the wiring run, PR 506, which now adds LASER START, a five-hole station and a 3-NO key in `now`; issue 551;
  P-06e §7 finding 3);
- the plug lockouts: PR 506 drops B0522 to one, and P-06f needs three, one for each 120 V plug (P-06f §8; EHS-V1);
- the room O₂ monitor's supply, now the cabinet's 24 V, so any cabinet lockout turns it off (PR 506; EHS-O8);
- the power ladder circles the dump with the gate on for 5 s lists, and the dump circle for about 1 s, past the
  board's 100 ms dwell limit; and the 300 W re-check follows every cover-slide change, which is every build for now
  (the commissioning run, PR 508; P-06d §4 A7 and A8);
- PR 556's plan of power into the dump "with the head parked" and a function generator on the gate: the firmware
  refuses marks near the lens axis, and P-06d asks for the board's gate (LSO-L4). Its correXion grid puts 12 of its
  113 crosses within 15 mm of the lens axis, one on it (P-06d §2 rule 9), and neither it nor `ftctl` sends the host
  heartbeat the board's P2 needs on IN4 (its 20 Hz heartbeat is a status request over USB), or has a guide-laser
  command (P-06d rule 12, §6);
- a command in `ftctl` that opens one argon valve by hand, to bleed the line before a lockout, a timed vent, and a way
  to run without G6: as written, `ftctl` faults on G6's missing signal and opens the trace sample valve only on G6's
  reading, so the `now` machine can't purge (the supervisor run, PR 510; P-06f §5 step 3, P-06a §4.2 step 9 and §7
  step 3; README §4 finding 20);
- `process/README.md` §6's telecentricity crosses at r = 10 mm and `control/README.md` §5's function generator on the
  gate (P-06d §2 rules 9 and 12; README §4 finding 26).
