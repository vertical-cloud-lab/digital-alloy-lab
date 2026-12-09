# Draft: question to BYU's export-control office about the coaxial sensors (decisions.md item 14)

**Status: draft only, written 2026-12-09. Not sent.** Sterling confirmed on 2026-12-09 that the machine's monitoring stays
open-loop ([`decisions.md`](../decisions.md) item 14; README [§3.8](../README.md#38-in-situ-monitoring-is-open-loop-and-why)).
This asks the office to confirm that reading before the coaxial sensors (BOM lines T2 and T4) are ordered. Nothing has been
ordered.

---

**To:** BYU's export-control office

**Subject:** Classification check for a lab-built metal 3D printer with coaxial sensors and open-loop monitoring

Hello,

Our lab is designing a small laser powder-bed fusion machine (metal 3D printing) for research on aluminum alloys, to be
built and used on campus. Before we order its in-process sensors, we'd like the office to confirm how it is classified,
in particular against ECCN 2B910 (added by the interim final rule of 2024-09-06, 89 FR 72926).

As designed, the machine has:

- **(a)** a laser: a continuous-wave ytterbium fiber laser, 400-500 W at 1070 nm;
- **(b)** a controlled atmosphere: the chamber is pumped down and back-filled with argon;
- **(c)** in-process monitoring in a co-axial configuration: silicon photodiodes, and later a small camera, looking back
  along the laser's path through the scan head (steps 5 and 6 of our monitoring plan). Other sensors (a layer camera, a
  side camera and an acoustic sensor) are fixed to the chamber or the build module and don't move with the beam;
- **(d) no closed-loop control from those sensors.** The build recipe (power, speed, path, layer, plate temperature, gas)
  is fixed before each build starts. The monitoring may log, flag, and ask for a hold or a stop; after a hold or a stop a
  person decides what happens next. Data from one build may choose the recipe of the next build, between builds. Loops on
  other sensors stay (plate temperature from thermocouples, oxygen make-up from a gas analyzer, powder dose from a load
  cell).

Our questions:

1. Do you agree that, with (d) absent as described, the machine is not 2B910 equipment? If it is classified some other
   way (for example EAR99), what record should we keep of that?
2. Is a written design rule enough to keep (d) out, or do you want the control software to enforce it (for example, no
   write path from the coaxial channels to the laser or scan controller during a build)?
3. Do the coaxial sensors, the scan head (made in Germany) or the scan controller need anything when we buy them?
4. The design is published in a public repository, and students of several nationalities work on it. Does publishing it,
   or their work on the software and hardware, raise any deemed-export question while the machine stays open-loop?
5. If we later want closed-loop control during a build, what should we send you first?

Thank you,
[name, lab, contact]

---

**Background for the sender (not part of the message):**
- README [§3.8](../README.md#38-in-situ-monitoring-is-open-loop-and-why) quotes the control text and lists what would cross
  the line; [`monitoring/sync-and-data.md`](../monitoring/sync-and-data.md) §4.3 is the supervisor's hold and stop logic.
- The lab's own reading is in issue 305's export-control review (linked from README §3.8). It is not legal advice; the office
  decides.
- The coaxial sensors on order: T2's photodiode (in the base design), and T4's second photodiode for two-color pyrometry and
  the coaxial camera ([`monitoring.md`](../monitoring.md) §4, steps 5 and 6; [`monitoring-bom.csv`](../monitoring-bom.csv)).
