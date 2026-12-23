# Draft: request to Colorado School of Mines (ADAPT) for the FormAlloy X2 and the WAAM cobot

**To:** the ADAPT center's facility manager for the FormAlloy X2 and the wire arc additive manufacturing cobot
(Sterling adds the recipient). **Status: draft, not sent.**

**Subject:** BYU request: two days on the FormAlloy X2 and a day on the WAAM cobot for copper-alloy DED trials
(February 2027)

---

Hello,

I lead a group at BYU that is designing a small blown-powder DED machine for copper alloys: nickel-aluminum bronze
(NAB) and copper-nickel. Before we buy a laser, we would like to measure the process window on machines that
already exist. Your FormAlloy X2 and WAAM cobot are the closest match to what we are building, and we would like to
ask about outside academic use in February 2027.

**What we would bring:**

- NAB C63000 powder from our own atomizer;
- gas-atomized CuNi powder;
- Cu and CuNi 70/30 powders for a two-feeder gradient;
- ERCuNiAl wire;
- 99.99 % Cu wire;
- our own substrate plates and fixtures;
- two students to help and to learn the machines.

We would take every specimen back to BYU for sectioning and testing.

**What we would like to run** (about 13 machine hours on the X2 and about 3 on the cobot; full matrix attached):

1. **X2, NAB and CuNi:**
   - single tracks over a power ladder of 500–1,000 W at 5, 10 and 15 mm/s;
   - tracks on 3° and 6° tilted plates;
   - four thin walls at 300–750 W;
   - one 60 × 10 × 30 mm wall;
   - four 12 mm density cubes.
2. **X2, two-feeder gradient:** a nine-step thin wall from Cu-30Ni to pure Cu.
3. **X2, feeder test:** a run-down on one feeder to measure the heel.
4. **Cobot, CMT with ERCuNiAl:** nine beads, two torch angles, and two 100 mm walls at 150 and 300 °C interpass.
5. **Cobot, TIG** (if it has TIG; see M8): 99.99 % Cu beads and walls inside an argon tent that we would bring.

**Questions** (any answers help, even partial ones):

- **M1. Access and cost.** Can an outside academic group use the X2 for about two days and the cobot for one to one
  and a half days in February 2027? How are outside users charged (machine time, operator time, setup), and how do
  you bill (purchase order or invoice)? Who runs the machines: your staff, or our students after training?
- **M2. The X2's laser and optics.**
  - What are the wavelength, the spot size at the working plane, and the lowest stable power?
  - Can power change from track to track within one job?
  - Does the X2 log delivered power and melt-pool signals that we could take home?
- **M3. Powder.**
  - What is the smallest charge a feeder can run from? We were told about 2 kg to fill a hopper. Would 300–500 g
    work?
  - How large is the heel left in a feeder? Is our 45–150 µm cut acceptable?
  - Which feeders and hoses could we use, and how are they cleaned between users?
  - May we take unused powder home?
  - Do you already hold pure Cu, CuNi 70/30 or CuNi 90/10 powder that we could buy or borrow for the gradient?
  - Is pure Cu powder allowed on the X2's IR laser, given back reflection?
- **M4. Preheat.** Does the X2 have a heated build plate or substrate heater, and how hot does it get? If not, may
  we bring a plate heater (about 400 °C)?
- **M5. Tilt.** Does the X2's head tilt? If not, may we bring 3° and 6° wedge fixtures?
- **M6. Atmosphere.** What oxygen level does the chamber reach, and how long does the purge take? Could one CuNi
  wall be built with the chamber unpurged and shielding only at the nozzle, to compare with a purged build?
- **M7. Ni-bearing powders.**
  - What does Mines' EHS require: SDSs in advance, loading in a glovebox or under exhaust, PPE?
  - How is overspray collected, and how is waste disposed of, at what cost?
  - May we ship powder ahead, and where should it go?
- **M8. The WAAM cobot.**
  - Can it run 1.2 mm ERCuNiAl by CMT (liner, drive rolls, a synergic line for aluminum bronze)? Do you stock that
    wire?
  - Does the TPS/i have TIG and a cold-wire feeder that could take 1.0 mm Cu wire?
  - Can it measure interpass temperature?
  - May we put an argon tent around a build?
- **M9. Data and specimens.**
  - May we record video and the machines' logs, take all specimens home, and publish the results? We would
    acknowledge Mines, and include Mines staff as co-authors where they contribute.
  - Is a facility-use agreement needed?
- **M10. Dates and people.** Which weeks in February 2027 might work? Can two of our students attend and run builds
  under supervision?

Thank you for considering this. I am happy to talk by phone or video if that is easier.

Best regards,

[Name, title, BYU department]

**Attachment:** the trial summary, a PDF of [`../README.md`](../README.md) with the X2 and cobot rows of
[`../matrix.csv`](../matrix.csv).

---

**Notes for Sterling, not for the e-mail:**

- **M3 matters most.** If the X2 can run from a small charge, the lab's current NAB stock covers both sessions
  (697 g needed at 50 % catchment against about 703 g on hand). If it can't, three more atomizer runs are needed.
- **M2 sets the X2's thresholds.** The plan uses Purdue's 1.2 mm spot as a proxy. With a 2 mm spot every threshold
  rises about 1.8 times (`plan.py` summary section 1c).
- ADAPT's [capabilities page](https://adapt.mines.edu/capabilities/) is the public source for the X2 (1 kW, four
  feeders, 250 × 250 × 300 mm, closed-loop melt-pool control) and the cobot (UR10e with a Fronius TPSi400 CMT,
  G-code from Cura).
