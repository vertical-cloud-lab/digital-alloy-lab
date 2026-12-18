# Outreach e-mails, one per target type

*DAL issue 573. Drafts only: none has been sent. The `outreach_email` column of [`loi_targets.csv`](loi_targets.csv)
names the draft for each target, picked by part and target type: the part's own designers, testers and printers get
draft 7, Air Force offices asked about titanium brackets get draft 5, consortia and Wichita State's NIAR get draft 8,
and everyone else gets their part's draft. Each draft has one bracketed sentence about the reader (marked
`<!-- hook -->` in the source): replace it with the target's `email_hook` from the CSV, a sentence on what that
target makes, buys or tests, taken from the row's sources. Every draft, and every target's e-mail with its hook in
place, is under 170 words (checked by `python market/build_loi_targets.py`). Fill the other brackets, keep the public
source the e-mail points to, and send from a lab or BYU address. Attach the proposal's one-page summary, or send it
after the call: each letter says the signer has read it.*

| Draft | Who gets it | Parts |
|---|---|---|
| [1. Rocket engine and thruster makers](#1-rocket-engine-and-thruster-makers) | `launch-propulsion`, `in-space-propulsion`, `engine-oem` and `gov-lab` rows of P1 | P1 |
| [2. Spacecraft tank makers and buyers](#2-spacecraft-tank-makers-and-buyers) | every P2 row except the tank's own team | P2 |
| [3. Engine makers and engine-part suppliers](#3-engine-makers-and-engine-part-suppliers) | every P3 row | P3 |
| [4. Airframe, aerostructure and replacement-part makers](#4-airframe-aerostructure-and-replacement-part-makers) | company rows of P4 and P5 | P4, P5 |
| [5. Air Force depots and program offices](#5-air-force-depots-and-program-offices) | `defense-depot` and `defense-program-office` rows of P4 and P5 | P4, P5 |
| [6. RF hardware and instrument makers](#6-rf-hardware-and-instrument-makers) | every P6 row except the horn's own team | P6 |
| [7. The part's own designers, testers and printers](#7-the-parts-own-designers-testers-and-printers) | NASA Marshall (P1); SDL, Velo3D and ATI (P2); Howmet, formerly Arconic (P4); CU Boulder and NIST (P6) | P1, P2, P4, P6 |
| [8. Consortia and institutes](#8-consortia-and-institutes) | `industry-consortium` rows, and Wichita State's NIAR | P4, P5 |

<!-- BEGIN:emails -->
## 1. Rocket engine and thruster makers

**Subject:** Printed injector faces: a small study, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer and using it
to find where printed injector faces stop working. Our test piece reconstructs the 36 mm core of NASA's public 1.2K
lbf shear-coax injector (PC020): 12 coax elements with 0.35 mm fuel gaps, in Inconel 625.

<!-- hook -->[Organization] [prints / buys] [engine or thruster], so you know which of these features matter.<!-- /hook --> We're applying to
[program] and would like a short, non-binding letter naming the part, about how many you'd need a year, how you'd
qualify it, and anything you could offer: requirements, test time or a releasable geometry. We'd draft it for you
to edit.

You'd get our feature-limit and alloy data on that piece.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 2. Spacecraft tank makers and buyers

**Subject:** Printed titanium tanks: coupon data, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer for alloy
and process studies. One of our first test pieces reconstructs the wall-and-vane joint of the half-ESPA titanium
tank that Space Dynamics Laboratory and Velo3D qualified in 2024: the fillet where that tank failed, as
predicted, in its burst test.

<!-- hook -->[Organization] [builds spacecraft that carry / makes] propellant tanks.<!-- /hook --> We're applying to [program] and would like
a short, non-binding letter: the tank you'd want, roughly how many a year, how you'd qualify it, and anything you
could offer, such as requirements, test time or a design to print. We'd draft it for you to edit.

You'd get coupon data on that joint, and alloy options, at no cost to you.

Could we talk for 20 minutes before [date]?

Thanks,
[name]

## 3. Engine makers and engine-part suppliers

**Subject:** Printed fuel-nozzle tips: small-feature data, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer to map how
fine features print in cobalt-chrome and nickel alloys. Our test piece reconstructs the exit end of the dual-fuel
nozzle tip in Delavan's patent application US 2014/0367494: swirl vanes, 0.6 mm ports and a fuel prefilmer, the
same class as the printed LEAP tip.

<!-- hook -->[Organization] makes [fuel nozzles or engines], so you know which features limit a printed tip.<!-- /hook --> We're applying
to [program] and would like a short, non-binding letter naming the part family, a rough yearly volume, the
qualification route you'd require, and anything you could offer: requirements, flow-bench time or a releasable
geometry. We'd draft it for you to edit.

You'd get our feature and alloy data on that piece.

Could we talk for 20 minutes before [date]?

Thanks,
[name]

## 4. Airframe, aerostructure and replacement-part makers

**Subject:** Printed titanium brackets: a Utah study, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer for alloy
and process work. Two of our test parts reconstruct titanium brackets: the A350 XWB pylon bracket that Arconic
printed for Airbus in 2017, and the F-22 cockpit kick-panel bracket installed at Hill AFB in 2018.

<!-- hook -->[Organization] [makes, supplies or replaces] titanium airframe parts, so you'd know where a printed bracket saves
money and what it takes to qualify one.<!-- /hook --> We're applying to [program] and would like a short, non-binding letter
naming a bracket family, a rough yearly volume, the route you'd use (your customer's process approval, an FAA PMA
or an Air Force source approval), and anything you could offer: a drawing, load cases or test support. We'd draft
it for you to edit.

You'd get coupon and section data on both.

Could we talk for 20 minutes before [date]?

Thanks,
[name]

## 5. Air Force depots and program offices

**Subject:** Printed titanium spares: a customer memorandum for [program]?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer for alloy
and process work. One of our first test parts reconstructs the titanium F-22 cockpit kick-panel bracket
installed at Hill in December 2018.

<!-- hook -->[Your office] [sustains or buys] [fleet or parts], so you know which spares are hard to get.<!-- /hook --> We're applying
to [program and topic] and would like a short memorandum stating the need: small titanium or aluminum spares with
long lead times or corrosion problems, how [your office] would accept them, and what you could provide, such as a
part list, drawings and fit checks. It is not a commitment to buy, and we'd draft it in the format the topic asks
for.

You'd get printed first articles and coupon data on parts you choose, made in Utah.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 6. RF hardware and instrument makers

**Subject:** Printed aluminum feed horns: corrugation limits, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer, first in
AlSi10Mg, and developing aluminum alloys for space. Our first print reconstructs the aperture end of the PolarCube
118.75 GHz corrugated feed horn that CU Boulder designed and NIST measured in 2017: 0.28 mm teeth on a 0.84 mm pitch.

<!-- hook -->[Organization] builds [antennas, radiometers or payloads], so you know how fine a printed horn has to be.<!-- /hook --> We're
applying to [program] and would like a short, non-binding letter: the horns or waveguides you'd want, roughly how
many a year, how you'd accept them (RF range, vibration, thermal vacuum), and what you could offer: requirements,
a design to print or range time. We'd draft it for you to edit.

You'd get our print and its dimensional and roughness data.

Could we talk for 20 minutes before [date]?

Thanks,
[name]

## 7. The part's own designers, testers and printers

**Subject:** Reprinting your [part] on a desktop printer: a letter for [program]?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer for alloy
and process studies, and your [part] is one of our first test pieces, reconstructed from [the public paper or
release]. <!-- hook -->It's the best-documented part of its kind we found.<!-- /hook -->

We're applying to [program] and would like a short letter saying the part is a useful reference and what you
could offer, if anything: a check of our reconstruction, test time ([hot-fire stand, antenna range, or proof and
burst]), or requirements. If your office can't sign letters for outside proposals, a short technical
conversation would still help.

You'd get our print and inspection data on your geometry.

Could we talk for 20 minutes before [date]?

Thanks,
[name]

## 8. Consortia and institutes

**Subject:** A Utah desktop metal-printing lab: a letter of support for [program]?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer with
small-lot alloy powders and in-situ monitoring, and we're testing it on six real aerospace parts, among them two
titanium brackets: Airbus's A350 pylon bracket (2017) and the F-22 kick-panel bracket installed at Hill AFB in 2018.

<!-- hook -->[Organization] [convenes or tests for] [members], so you'd know [who has the right parts, or what data
they need].<!-- /hook --> We're applying to [program] and would like a short letter saying how this work fits [your
members' or your programs'] needs, and anything you could offer: introductions, a seat on a project review, a test
plan, or in-kind support. We'd draft it for you to edit.

You'd get early results, and a Utah capability to point members and partners to.

Could we talk for 20 minutes before [date]?

Thanks,
[name]
<!-- END:emails -->

## In the 20-minute call

The call collects what the letter needs: the signer's own reason, their volume, their acceptance route and what
they could offer. Ask, listen, and leave out any question they have already answered. Write nothing in the letter
they did not say.

- **P1, injectors.** Which injector features (element type, gap size, face cooling) cost you the most redesign
  loops? Which alloys do you print injectors in, and which would you use with better data? How many injectors a
  year do you build, and how many are printed? What would you accept as first-article evidence: CT flaw size, flow
  coefficient, cold flow or hot fire? Could you offer stand time or a releasable element geometry?
- **P2, tanks.** What MEOP, propellant, alloy and envelope do your tanks have, and what do tank cost and lead time
  do to your schedule? Would a conformal printed tank with a vane PMD change a design, or would printed domes or
  walls for your current tanks come first? Do you weld a PMD or diaphragm into your tanks today (Moog has printed
  and tested a titanium tank with its diaphragm built in)? Which proof, burst, cycle and vibration results would you
  need to see? Could you share load cases or test time?
- **P3, nozzle tips.** Which tip features (swirl vanes, small ports, prefilmers) and which failures (coking,
  cracking, braze joints) drive your cost and overhaul interval? Cobalt-chrome or nickel? What is the smallest port
  or metering hole you need printed (Beehive's 2026 patent application says direct printing stops at about 0.33
  mm)? What flow-number tolerance and spray checks would a printed tip have to pass, and must it be interchangeable
  with the current part (the bar Solar Turbines set for its printed injector in 2024)? Could you offer flow-bench or
  spray-rig time?
- **P4, titanium brackets.** Which brackets are machined from billet or forged today, and with what lead time and
  buy-to-fly? Which allowables path would you accept (your own specification, NCAMP or JMADD data, MMPDS)? Could
  you offer drawings, load cases or static and fatigue tests?
- **P5, sustainment spares.** Which small parts have long lead times, no source or corrosion problems? Who is the
  engineering authority for a substitution, and under which bulletin? Would your office sign a Government
  Engagement Memorandum if the solicitation asks for one? Could you offer fit checks at the next depot visit?
- **P6, feed horns and waveguides.** Which bands and horn types do you build, and what surface roughness and
  dimensional limits matter at those bands? What do machined or electroformed horns cost you in lead time, where are
  they made, and would a US source matter to you or your customers (TROPICS' horns were made in the UK)? For a
  constellation, how many horns does each satellite carry, and how many satellites a year? Would a horn printed in
  one piece with its waveguide transition replace an assembly (for INCUS, JPL chose a one-piece cast feed over
  printed horns with separate copper waveguides)? Could you offer antenna-range time or a horn design to print?
