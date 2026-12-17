# Draft: request to the University of Utah for the InssTek MX-Lab

**To:** the faculty lead of the powder metallurgy group in the University of Utah's Department of Metallurgical
Engineering, who lists the department's InssTek DED unit on its
[DED page](https://3dprinting.metallurgy.utah.edu/direct_energy_deposition/index.php). Sterling adds the recipient.
**Status: draft, not sent.**

**Subject:** BYU request: two days on your InssTek DED for copper-alloy single tracks and small walls (late
January to February 2027)

---

Hello,

I lead a group at BYU that is designing a small blown-powder DED machine for copper alloys: nickel-aluminum bronze
(NAB) and copper-nickel. Before we buy a laser, we would like to measure the laser power at which these alloys
first fuse. Your InssTek unit's small spot lets it bracket that threshold within its power range, which a larger
machine cannot do on a cold plate. We would like to ask about using it for about two days in late January or
February 2027.

**What we would bring:**

- two 0.5 kg powder lots: NAB C63000 from our own atomizer, and gas-atomized CuNi;
- substrate plates and 3° and 6° wedge fixtures;
- two students.

We would take every specimen back to BYU for sectioning and testing, and share the results with you.

**What we would like to run** (about 5.5 machine hours per alloy; full matrix attached):

- single tracks over 150–500 W at 5, 10 and 15 mm/s and two layer heights;
- a few tracks on tilted plates;
- four thin walls;
- one 30 × 5 × 10 mm wall;
- three 8 mm cubes per alloy.

As an option, we would like one 60 × 10 × 30 mm wall per alloy. At the MX-Lab's rated build rate this is an
overnight build.

**Questions:**

- **U1. Laser.** Is your unit's laser 500 W or 300 W? (We have seen both figures for the MX-Lab.) What is its lowest
  stable power?
- **U2. Optics.** Is the spot 0.4 mm (the SDM 400 module)? What is the working distance? Are other optics installed?
- **U3. Powder.**
  - What size range do you accept? We would bring 45–150 µm, or a finer cut if you prefer.
  - What are the smallest charge per hopper and the heel left after a run, and how much powder goes to purging?
  - May we take unused powder home?
- **U4. Atmosphere.** Does the unit purge a chamber, and to what oxygen level? Or is there shielding gas only at the
  nozzle?
- **U5. Preheat.** Is there a substrate heater (we would like about 400 °C)? If not, may we bring a plate heater?
- **U6. Runs.** May a build of about 12 hours run unattended or overnight? Is the DMT closed loop installed, and
  could we take its logs?
- **U7. Access and cost.** What rate applies to BYU, how is the operator's time covered, and how do you bill? Which
  dates in late January or February 2027 might work?
- **U8. Safety and cleaning.**
  - What does your EHS require for nickel-bearing powders: SDSs in advance, loading, PPE?
  - The unit also runs titanium, so how are feeders, hoses and nozzle cleaned between copper and titanium powders,
    and who does it?
  - How is waste handled, and at what cost?
- **U9. Data, specimens and people.** May we record video and logs, take all specimens home, and publish with your
  group acknowledged (or as co-authors where you contribute)? Can two of our students attend?

Thank you for considering this. I would be glad to visit to talk it through.

Best regards,

[Name, title, BYU department]

**Attachment:** the trial summary, a PDF of [`../README.md`](../README.md) with the MX rows of
[`../matrix.csv`](../matrix.csv).

---

**Notes for Sterling, not for the e-mail:**

- **U1 and U2 set every MX threshold.** At 300 W the MX would cover only the lower part of the cold-plate band
  (NAB 336–580 W at 10 mm/s, model). The 400 °C option and the thin walls would then carry the Utah session.
- **The ONR YIP Facilities attachment** (branch `onr-yip-figs-oct27-integrate` at `b553306`) is the source for the
  500 W laser, six feeders, 150 mm travel and about 0.5 kg lots. The 2020 MX-Lab datasheet is the source for the
  300 W figure, the 0.4 mm spot and 1.5 cm³/h
  ([datasheet](https://dipaul.ru/upload/iblock/c19/74xw2oocyxtfsb060f664hnz00l0ya8i.pdf)).
