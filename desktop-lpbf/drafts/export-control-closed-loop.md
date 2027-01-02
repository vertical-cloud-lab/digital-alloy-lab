# Draft: question to BYU's export-control office about a closed-loop-capable metal printer (decisions.md item 14)

**Status: draft only, rewritten 2026-12-09 for Sterling to send. Not sent; nobody has been contacted.** The first version
(written earlier on 2026-12-09, when monitoring was to stay open-loop) asked the office to confirm that the machine was
*not* 2B910 equipment. Sterling reversed item 14 the same day: the machine is to be able to run closed-loop once its
sensors are in ([`decisions.md`](../decisions.md) item 14; README [§3.8](../README.md#38-in-situ-monitoring-closed-loop-capable);
[`monitoring/closed-loop.md`](../monitoring/closed-loop.md)). With that, the full machine meets all four elements of ECCN
2B910 as written, so this version says so and asks what follows. It goes before the coaxial sensors (BOM lines T2 and T4)
and the closed-loop control hardware are ordered. Fill in the bracketed parts.

---

**To:** BYU's export-control office

**Subject:** Export classification and handling for a lab-built, closed-loop-capable metal 3D printer (ECCN 2B910)

Hello,

Our lab is building a small laser powder-bed fusion machine (metal 3D printing) for research on aluminum alloys, on
campus. Its design, software and data are open-source and public on GitHub, and we have no plans to ship it, or any part
of it, outside the US. Because we are designing its control software to be able to act on its in-process sensors during
a build, we read it as meeting all four elements of ECCN 2B910 (interim final rule of 2024-09-06, 89 FR 72926, FR Doc.
2024-19633, as corrected on 2024-12-27, 89 FR 105448):

- **(a)** a laser: a continuous-wave ytterbium fiber laser, 400-500 W at 1070 nm;
- **(b)** a controlled atmosphere: the chamber is pumped down and back-filled with argon;
- **(c)** in-process monitoring in a co-axial configuration: silicon photodiodes for two-color pyrometry and a small
  camera, looking back along the laser's path through the scan head, and later possibly an infrared pyrometer on the
  same path. Other sensors (a layer camera, a thermal camera, a side camera and an acoustic sensor) are fixed to the
  chamber or the build module;
- **(d)** closed-loop control: the software will be able to change the laser power, the scan path or the machine's
  settings during a build in response to those sensors. A person turns each mode on, one at a time: first supervised (the
  software proposes, a person accepts), then layer to layer (it sets the next layer within limits a person set), then
  within a layer (a controller beside the scan card adjusts power along the path). The safety interlocks (the laser's hardware interlock loop,
  the shutter, the guard switches, the E-stop and key switch) stay in hardware outside the software.

Our questions:

1. **Classification.** Do you agree that the built machine is 2B910 equipment? From which point: when the coaxial sensors
   are installed, when the closed-loop software exists, or only when a closed-loop mode is enabled? Should we record a
   classification now, and in what form?
2. **On campus.** Building and running it at BYU is not an export as we read 15 CFR 734.13 and 742.4(a)(5). Does BYU need
   any internal process for a 2B910 item in a lab (a technology control plan, a list of users, labels on the machine)?
3. **Our own design, software and data.** We publish everything on a public GitHub repository and in papers. We read it as
   "published" (15 CFR 734.7) and as fundamental research (734.8), and so not subject to the EAR, including the closed-loop
   control software. Do you agree? Is there anything we should keep out of the repository?
4. **Foreign-national students.** Several students of different nationalities work on the design. While everything they
   see is public, we read this as raising no deemed-export question. Is that right? If any 2D910 or 2E910 technology were
   not public, a student whose most recent citizenship or permanent residency is in Country Group D:1 or D:5 would need a
   license (742.4(a)(5)(ii)(B)). How should we keep the line clear?
5. **Vendor information.** Some vendor documents and software development kits (the scan card's SDK and manual, the
   laser's interface manual, a camera or pyrometer vendor's firmware notes) may come under license terms or be
   non-public. How should we handle them so that our own published work stays outside the EAR, and so that the students
   in question 4 can keep working?
6. **Purchases.** When a sensor, scan-card or laser vendor asks for an end-use or end-user statement, what should we say
   about the closed-loop capability, and who at BYU signs it?
7. **Parts leaving the US.** We don't plan to ship anything abroad. If a part has to go (a scan head back to its maker in
   Germany for repair, a module to a collaborator, a demonstration at a conference abroad), what is the process? Would
   the parts we design for this machine (the coaxial sensor cage, the control electronics) count as "specially designed"
   components under 2B910's heading? Does License Exception IEC (740.24) matter for any of this?
8. **The smaller machine.** The lab is building a smaller purge-box machine first (a used 400 W laser, argon purge, one
   coaxial photodiode). Is the answer the same if its software also becomes closed-loop capable, and is it different while
   its software stays open-loop?
9. **Records.** What should we keep on file (a classification memo, end-use statements, a list of who has worked on the
   machine)?

We understand that this is BYU's call, not ours. Thank you,
[name, lab, contact]

---

**Background for the sender (not part of the message):**
- [`monitoring/closed-loop.md`](../monitoring/closed-loop.md) §6 quotes 2B910, 15 CFR 734.7, 734.8 and 742.4(a)(5) as read on
  2026-12-09 (eCFR text dated 2026-12-03), and says plainly what the classification does and doesn't mean for the lab.
- The lab's earlier reading is issue 305's export-control review (linked from README §3.8). Neither it nor this draft is
  legal advice; the office decides.
- The coaxial sensors: T2's photodiode (in the base design), and T4's second photodiode for two-color pyrometry and the
  coaxial camera ([`monitoring.md`](../monitoring.md) §4, steps 5 and 6; [`monitoring-bom.csv`](../monitoring-bom.csv)). The
  closed-loop control hardware is in [`monitoring/closed-loop.md`](../monitoring/closed-loop.md) §3.
