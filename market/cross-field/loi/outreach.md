# Outreach e-mails, one per target type

*DAL issue 639. Drafts only: none has been sent. The `outreach_email` column of
[`loi_targets.csv`](../loi_targets.csv) names the draft for each target, picked by part and target type: plant
owners get draft 2, test labs and university partners draft 8, consortia and research programs draft 10, the
anchor part's own makers draft 9, and everyone else their part's draft. Each draft has one bracketed sentence about
the reader (marked `<!-- hook -->` in the source): replace it with the target's `email_hook` from the CSV, a sentence
on what that target makes, runs or tests, taken from the row's sources. Every draft, and every target's e-mail with
its hook in place, is under 170 words (checked by `python market/cross-field/loi/build_loi_targets.py`). Fill the
other brackets and send from a lab or BYU address. Attach the proposal's one-page summary, or send it after the
call: each letter says the signer has read it.*

| Draft | Who gets it | Parts |
|---|---|---|
| [1. Gas-turbine and burner makers](#1-gas-turbine-and-burner-makers) | Siemens Energy, Mitsubishi Power, GE Vernova, Solar Turbines | E1 |
| [2. Plant owners and hydrogen projects](#2-plant-owners-and-hydrogen-projects) | IPA, ACES Delta, Xcel Energy, PacifiCorp, Vistra | E1, E2 |
| [3. Hot-section makers, upgraders and alloy makers](#3-hot-section-makers-upgraders-and-alloy-makers) | PSM, Baker Hughes | E2 |
| [4. Spine device makers](#4-spine-device-makers) | the 15 cage makers and printers | I1 |
| [5. Patient-specific implant makers](#5-patient-specific-implant-makers) | every I3 row but KLS Martin and the test lab (ATS) | I3 |
| [6. Fuel vendors and nuclear utilities](#6-fuel-vendors-and-nuclear-utilities) | APS, Framatome, Global Nuclear Fuel, Southern Nuclear, TVA | N1 |
| [7. Test reactors, user facilities and reactor developers](#7-test-reactors-user-facilities-and-reactor-developers) | INL, NSUF, MIT's reactor, Kairos Power | N2 |
| [8. Test and research partners](#8-test-and-research-partners) | universities, test labs, INL's creep testing, NovaTech's flow loops, NSUF's irradiations for N1 | all six |
| [9. The part's own makers](#9-the-parts-own-makers) | VB Spine, Siemens Energy (vanes), ORNL, KLS Martin, Westinghouse | I1, E2, N2, I3, N1 |
| [10. Consortia and research programs](#10-consortia-and-research-programs) | EPRI, DOE-NE's AMMT program | E2, N2 |

<!-- BEGIN:emails -->
## 1. Gas-turbine and burner makers

**Subject:** Printed hydrogen burner tips: a small study, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer to find where
printed burner tips stop working as hydrogen blends rise. Our test piece is the University of Stuttgart's public
micro-injector pilot burner (342 holes of 250 µm): whole in 316L on our printer as a geometry check, and in IN718 on
a partner's machine.

<!-- hook -->[Organization] [designs / makes] [burners or combustors], so you know which of these features limit a hydrogen burner.<!-- /hook -->
We're applying to [program] and would like a short, non-binding letter naming the part, about how many you'd need a
year, how you'd qualify it, and anything you could offer: requirements, rig time or a releasable geometry. We'd
draft it for you to edit.

You'd get our feature-limit and alloy data on that piece.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 2. Plant owners and hydrogen projects

**Subject:** Hot-section parts for your units: a letter of need?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer to screen
nickel alloys for printed turbine parts, such as burner tips for hydrogen blends and cooled first-stage vanes, and to
show which ones last.

<!-- hook -->[Plant] runs [units], so you know which parts wear out first.<!-- /hook -->
We're applying to [program] and would like a short, non-binding letter stating the need: which parts limit your
intervals or your hydrogen plans, roughly how many you replace a year, and anything you could share, such as
operating data or retired hardware to section. No purchase language. We'd draft it for you to edit.

You'd get a lab that can look at your parts and test alloy options.

Could we talk for 20 minutes before [date]?

Thanks,
[name]

## 3. Hot-section makers, upgraders and alloy makers

**Subject:** Printed cooled vanes: alloy screening, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer to screen
nickel superalloys for printed hot-section parts from small powder lots. Our test pieces are crack-screening coupons
from a partner's machine, with creep-rupture tests, and a trailing-edge coupon of a cooled row-1 vane, in 316L on our
printer.

<!-- hook -->[Organization] [makes / upgrades] [vanes or alloys].<!-- /hook -->
We're applying to [program] and would like a short, non-binding letter naming the part, about how many you'd need a
year, how you'd qualify a new alloy, and anything you could offer: requirements, coupons or test time. We'd draft it
for you to edit.

You'd get crack and creep screening data on candidate alloys before a long test campaign.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 4. Spine device makers

**Subject:** Printed titanium cages: lattice data, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer for alloy and
lattice studies. Our first medical test pieces are porous Ti-6Al-4V cages the size of Stryker's public Tritanium PL
and their lattice coupons, from a finer-spot partner machine, measured for strut size and porosity against the design.

<!-- hook -->[Company] sells [printed cage], cleared under [510(k) number].<!-- /hook -->
We're applying to [program] and would like a short, non-binding letter naming the cage family, roughly how many
you'd need a year, how you'd qualify a new source through your 510(k), and anything you could offer: requirements,
test support or a public geometry. We'd draft it for you to edit.

You'd get lattice and alloy data on cages like yours.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 5. Patient-specific implant makers

**Subject:** Patient-specific titanium plates: per-part checks, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer that records
each build, to check every patient-specific part against its design envelope from in-process data. Our test piece is
a Ti-6Al-4V plate like KLS Martin's public IPS mandible plate, printed from a de-identified geometry on a partner's
machine, with 316L geometry checks on ours.

<!-- hook -->[Organization] designs and prints [patient-specific devices].<!-- /hook -->
We're applying to [program] and would like a short, non-binding letter naming the device class, roughly how many
cases a year, how you'd accept parts within your design envelope, and anything you could offer: requirements, a
de-identified geometry or test support. We'd draft it for you to edit.

You'd get per-part check results and titanium process data.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 6. Fuel vendors and nuclear utilities

**Subject:** Printed debris filters: strut and alloy data, and a letter of intent?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer to map how
fine a printed debris filter can be in 316L, then Alloy 718 and low-cobalt 718 on a partner's machine. Our test piece
is a full-size 8 x 3-cell filter strip like Westinghouse's public AMBN, with struts from 0.3 to 1.0 mm.

<!-- hook -->[Organization] [designs / loads] [fuel], so you know what a filter has to stop.<!-- /hook -->
We're applying to [program] and would like a short, non-binding letter naming the part, about how many you'd need a
year, how you'd qualify it, and anything you could offer: requirements, a cobalt limit or test support. We'd draft
it for you to edit.

You'd get strut-size and alloy data before any lead assembly.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 7. Test reactors, user facilities and reactor developers

**Subject:** Printed irradiation capsules: a joint NSUF proposal?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer for stainless
steels and nickel alloys. One test piece is a capsule housing like Oak Ridge's public printed 316H HFIR rabbit
capsule, with burst and weld checks.

<!-- hook -->[Facility] irradiates [capsules or specimens] for outside users.<!-- /hook -->
We're planning a proposal through [NSUF access-only, CINR or another program] and would like a short, non-binding
letter of collaboration: the capsule envelope and checks you'd require, how many capsules a year you might use, and
any support you could offer, such as a design review or a slot. We'd draft it for you to edit.

You'd get a second, small-lot source of printed capsule parts to compare.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 8. Test and research partners

**Subject:** Printed test articles for your rig or lab: a joint proposal?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer that makes new
alloys from small powder lots and records each build. We print the parts, on our printer or a partner's; we need
partners who can test or model them.

<!-- hook -->[Lab] runs [test or model] that our printed parts need.<!-- /hook -->
We're applying to [program] and would like a short letter of collaboration naming the tests you could run on our
parts (for example creep, flow-loop, rig or mechanical tests), roughly how many, and any student or facility time.
We'd draft it for you to edit.

You'd get printed test articles with their build records, and a co-investigator role if it fits.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 9. The part's own makers

**Subject:** Your [part] as our public reference: a letter of support?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer for alloy and
process studies. We picked [part] as a public reference because enough of it is published to reconstruct, and we
print a version of it to test alloys and fine features.

<!-- hook -->[Organization] made [part].<!-- /hook -->
We're applying to [program] and would like a short, non-binding letter of support: the requirements you can
release, whether a public geometry is representative, and whether you'd review our results. No drawings needed.
We'd draft it for you to edit.

You'd get our alloy and process data on your part's features.

Could we have 20 minutes before [date]?

Thanks,
[name]

## 10. Consortia and research programs

**Subject:** Small-lot alloy screening for printed parts: a letter of support?

Hi [name],

I'm [name] at BYU's Vertical Cloud Lab in Provo, Utah. We're building a small laser powder-bed printer that makes new
alloys from small powder lots and records each build, so alloys can be screened before long test campaigns.

<!-- hook -->[Program] [funds / runs] [work on printed parts].<!-- /hook -->
We're applying to [program] and would like a short letter of support or collaboration stating your interest, the
test methods or data you could share, and any route to your members or users. We'd draft it for you to edit, within
your rules on letters.

You'd get screening data that can feed your own qualification work.

Could we have 20 minutes before [date]?

Thanks,
[name]
<!-- END:emails -->

## Questions for the first call

Ask these on the call, not in the e-mail; the answers fill the letter's brackets.

- **Energy (E1, E2):** Which part limits your interval or your hydrogen plan? How many do you replace a year, and at
  what interval? Whose specification governs it (yours, the turbine maker's, an aftermarket supplier's)? Could you
  share retired hardware or inspection findings? Who else should sign (the turbine maker, the service provider)?
- **Medical (I1, I3):** Who prints your devices today, and what limits that supply? What changes would need a new
  510(k) rather than a letter to file? Which tests would you want on our lattice or plates first? Can a
  de-identified or synthetic geometry stand in for a real case?
- **Nuclear (N1, N2):** Which strut size, alloy and cobalt limit would you screen first? Which flow-loop or burst
  tests would you accept as a first step? For capsules, which facility and NSUF route fits, and who reviews the
  experiment safety basis?
- **Everyone:** Does your office have letter rules or a template? Who signs, and how long does approval take?

## Rules for sending

- Send from a lab or BYU address, one person at a time; no mass mailings.
- Never post replies, names of new contacts, e-mail addresses or phone numbers in this public repo or its issues.
  Record who was contacted, and when, in the proposal's private folder.
- Name no national-laboratory staff and no staff of the lab's existing partner companies in this repo; use their
  role.
- FT-1 prints AlSi10Mg and 316L today. Offer IN718, titanium and superalloy pieces from a partner's machine, and
  FT-1's prints as 316L geometry checks; never an alloy part printed on FT-1.
- Contract manufacturers (Zigg Design, and 3D Systems for I1) get e-mail 4 but hold no 510(k) of their own. Ask how
  their customers would qualify a new source instead of "through your 510(k)".
