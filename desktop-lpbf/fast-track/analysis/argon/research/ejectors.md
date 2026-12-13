# Ejectors, vacuum generators and air amplifiers as the FT-1 loop mover (scope item 4)

> Curated from the step 1 search for issue 426. Row ids (E01, ...) are in [`../blowers.csv`](../blowers.csv) with the prefix `SM-`. Quote texts here were drafted, not sent.

Read 2026-12-12, 23:01-23:12 UTC. All vendor numbers are for **air**. Snippets, URLs and read
times are in `ejectors.csv` (rows E01-E08) and `ejectors_notes.txt`. The web-search budget ran
out at about 23:07 UTC, so Vaccon, Schmalz, Festo and Piab prices were not reached. vaccon.com
also failed to load ("certificate has expired").

## Bottom line

An ejector driven by the cylinder's argon can move the loop, but it **cannot reach "a few L/min"
of make-up**. Every published multi-stage ejector curve gives an entrainment ratio (ER, entrained
flow / motive flow) of about **1.6-2.9 at 3-8 kPa lift** (2.2-2.9 for the best two units) and
about 3 at 1.5 kPa. A simple 1-D model with good efficiencies tops out at ER 2.2-4.2 at 3-8 kPa. Since nozzle flow = suction + motive,
the motive argon, which also has to be vented, is 1/(1+ER) of the nozzle flow:

| Case | Argon ER (my estimate), best two / all five | Make-up argon, best two / all five | Per ~150 min build (all five) |
|---|---|---|---|
| 100-120 L/min at 3 kPa | 2.8-2.9 / 1.9-2.9 | **26-32 / 26-41 std L/min** | ~3.9-6.1 std m3 |
| 100-120 L/min at 5 kPa | 2.6 / 1.8-2.6 | **28-34 / 28-43 std L/min** | ~4.2-6.4 std m3 |
| 100-120 L/min at 8 kPa | 2.2-2.3 / 1.6-2.3 | **30-38 / 30-46 std L/min** | ~4.5-6.8 std m3 |
| 43-47 L/min at 1.5-3 kPa | 2.8-3.1 / 1.9-3.1 | **11-13 / 11-16 std L/min** | ~1.6-2.4 std m3 |

The best two are Piab Si32-3 at 0.6 MPa and Anver MSP025. All five adds Piab Xi40-3 at 0.45 MPa,
Anver MSP050 and Anver MSP020L. A build at today's once-through 86-110 L/min uses ~15 std m3
(~150 min), so an ejector loop would cut argon use by roughly **55-75 %**, not by ~95 %.
Single-stage ejectors (SMC ZH, ER <= 1) and air amplifiers, which can't develop 3-8 kPa, are
worse.

## How the ejector sits in the loop, and why "vacuum level" = lift

The ejector takes the place of the BLOWER. Its suction port draws from the cooler outlet, and its
discharge (motive plus entrained gas) feeds the check valve and slot nozzle. Vendor tables give
suction flow against "vacuum level" with the exhaust at atmosphere. The FT-1 chamber sits at only
+0.5-1.5 kPa, so the discharge is near atmospheric, and the loop lift (3-8 kPa) is the table's
vacuum level. The return side (collector, cyclone, HEPA, cooler) then runs up to ~2.5-7 kPa
**below room pressure**, so fittings there would draw air *in*. That holds for any mover placed
at that point, but an ejector has no way to pressurize the return leg.

## Published data used (air, vendor tables)

- **Piab COAX MIDI 3-stage cartridges.** The P6040 metric datasheet (en-gb, 23:11:25Z) gives a
  per-cartridge table with columns at 0/10/20 ... 90 kPa. The US datasheet labels the same
  columns 0/2/5 ... inHg, which is wrong for the second column: it is 10 kPa, not 6.8.
  - Si32-3 at 0.6 MPa uses 1.75 Nl/s and draws 6.0 Nl/s at 0 kPa, 3.5 at 10 kPa and 2.6 at 20 kPa. ER is 3.43, 2.00 and 1.49.
  - Xi40-3 at 0.45 MPa uses 1.83 Nl/s and draws 5.9 / 3.0 / 2.0 Nl/s. ER is 3.22, 1.64 and 1.09.
  - Xi40-3 at 0.6 MPa uses 2.33 Nl/s and draws 5.9 / 3.2. ER is 2.53 and 1.37.
  - Pi48-3 at 0.31 MPa uses 2.0 Nl/s and draws 5.6 / 2.5. ER is 2.80 and 1.25.
  - Rated -10 to 80 C, feed pressure max 0.7 MPa, noise 57-76 dBA.
- **Anver MSP multi-stage** (13600114C, at 87 psi, 23:06:15Z):
  - MSP025 uses 95 L/min and draws 300 L/min at 0, 210 at 3 inHg (10.2 kPa) and 141 at 6 inHg. ER is 3.16, 2.21 and 1.48.
  - MSP050 uses 190 L/min and draws 500 / 398 L/min. ER is 2.63 and 2.09.
  - MSP020L uses 72 L/min and draws 160 / 114 L/min. ER is 2.22 and 1.58.
  - MSP010 uses 32 L/min and draws 56 / 28 L/min. ER is 1.75 and 0.88.
  - Rated -10 to 80 C.
- **SMC ZH single-stage, type L** (0.45 MPa, 23:03:39Z): ZH10 draws 52 L/min ANR for 52
  consumed, ZH13 78 for 88, ZH20 155 for 201. ER is at most 1.0 even at zero lift.

Air ER, linearly interpolated between the tabulated points:

| Lift | Piab Si32-3, 0.6 MPa | Piab Xi40-3, 0.45 MPa | Anver MSP025 | Anver MSP050 | Anver MSP020L |
|---|---|---|---|---|---|
| 1.5 kPa | 3.21 | 2.99 | 3.02 | 2.55 | 2.13 |
| 3 kPa | 3.00 | 2.75 | 2.88 | 2.47 | 2.03 |
| 5 kPa | 2.71 | 2.43 | 2.69 | 2.37 | 1.91 |
| 8 kPa | 2.29 | 1.96 | 2.41 | 2.21 | 1.72 |

Linear interpolation between 0 and 10 kPa is the main uncertainty. A real curve that sags early
would lower these numbers.

## Argon correction (assumptions stated)

1. **Motive gas.** The nozzle is choked at the same feed pressure and geometry. Mass flow scales
   with Gamma(gamma)*sqrt(M), so argon (gamma 1.667, M 39.95) passes **1.245x the mass** of air,
   which is **0.90x the standard volume**. Read argon consumption in std L/min as 0.90 x the air
   figure.
2. **Entrained gas.** For a given motive thrust and lift, momentum balance gives entrained actual
   volume proportional to 1/sqrt(rho), so argon is **0.85x** the air figure. Choked thrust at
   equal P0 is 2.5 % higher for argon, which barely matters.
3. **Net effect.** ER for argon is about **0.95x ER for air** (0.954), which is within the
   tables' ±10 % accuracy. Gas at 40-60 C at the suction would cut entrained mass a few percent
   more.

## Make-up per candidate (argon, nozzle flow 100-120 L/min)

| Candidate | 3 kPa | 5 kPa | 8 kPa | Small bed (43-47 L/min, 1.5-3 kPa) |
|---|---|---|---|---|
| Piab Si32-3 | 26-31 | 28-33 | 31-38 | 11-12 |
| Piab Xi40-3 (0.45 MPa) | 28-33 | 30-36 | 35-42 | 11-13 |
| Anver MSP025 | 27-32 | 28-34 | 30-36 | 11-13 |
| Anver MSP020L | 34-41 | 35-43 | 38-45 | 14-16 |
| Anver MSP010 | 41-50 | 44-53 | 50-60 | 17-19 |

All figures are std L/min.

These ratios hold across a cartridge family, but the units come in fixed sizes. At full feed, one
Si32-3 or MSP025 feeds a nozzle with about **320-420 L/min** (suction plus motive at 3-8 kPa),
about 3x too much. A quarter-size Si08-3 (0.93 scfm) is about the right scale. Its own
auto-generated datasheet (Piab item 01.13.579) shows an implausible table with ER 0.43 and mixed-up
units, so its curve is unverified.

## Simple 1-D check (my model, not vendor data)

This is a constant-pressure-mixing ejector with argon as both motive and suction gas, with
nozzle/mixing/diffuser efficiencies of 0.9/0.85/0.8. For 110 L/min at 6 bar g motive it gives:

| Lift | ER | Make-up |
|---|---|---|
| 1.5 kPa | 6.3 | 15 L/min |
| 3 kPa | 4.2 | 21 L/min |
| 5 kPa | 3.0 | 27 L/min |
| 8 kPa | 2.2 | 34 L/min |

At 15 bar g motive the figures are ER 7.1/4.8/3.5/2.6 and make-up 14/19/25/31 L/min. With poorer
efficiencies (0.7/0.7) the make-up is 18-49 L/min. At 3-8 kPa the model sits close to the vendor
data, which suggests the vendor numbers are already near what a single ejector can do there. So
even a purpose-built low-lift gas ejector (Fox) is bounded near **~20-30 L/min** of make-up at
3-8 kPa. Only cutting the loop's pressure drop to ~1.5 kPa brings it to ~14-18 L/min.

## Air amplifiers (EXAIR, Nex Flow)

Neither vendor publishes performance against back pressure. Both rate amplification at free
discharge only:
- **Nex Flow:** AM10 6.5:1 and AM20 14:1; up to ~16 at 100-120 psig and up to ~20 at 20-30 psig.
  Its Addendum-I says: "Because Air Amplifiers are highly subject to back pressure, the
  'amplification ratio' will go down dramatically if an Air Amplifier is ducted."
- **EXAIR** FAQ: "Air Amplifiers amplify volume, not pressure", with outlet pressures "well below
  1 PSIG".
- A search snippet credits Nex Flow with "Keep back pressure and resistance to under 2″ of water
  column" (0.5 kPa). That page 404'd, so the quote is not verified.

They are unsuitable at 12-32 inH2O. The EXAIR Line Vac (6058, 3/8 in SS, $366) pulls more
vacuum, but its suction curve isn't published. Its motive flow alone (~5.6 scfm at 80 psig,
unverified) is larger than the whole loop flow.

## Best candidates

1. **Anver MSP025** (or a right-sized multi-stage unit). It has the best published ER at 3-8 kPa
   (2.3-2.75 for argon). It has a ported external exhaust silencer, so the exhaust can be piped
   into the loop, and is rated -10 to 80 C. It is about 3x oversized at 87 psi. Quote only.
2. **Piab COAX Si-type cartridge** (Si08-3/Si16-3 size; data are for Si32-3, argon ER 2.2-2.9 at
   3-8 kPa). It is modular, with cartridges in P3010/P6010/P6040 housings. The pump needs a ported
   exhaust adapter (accessory 01.06.344 is listed for MINI). Rated 80 C max. Price not read.
3. **Fox Venturi custom gas ejector.** It is gas-motive and all 316 SS, with flare/NPT/tube ends,
   a fuel-cell H2-recirculation pedigree, stock units shipping in 2-3 business days, and
   prototypes in about a week. It is the only option likely to be both leak-tight and designed
   for a 1.03-1.08 compression ratio. No performance is published. Quote only.

## Unknowns

- No ejector or air amplifier vendor publishes a helium leak rate. They have no shaft seal, only
  static O-rings, threads and NBR flap valves, so this is unknown rather than bad. Standard
  vacuum pumps vent through silencers and need ported exhausts.
- The curve shape between 0 and 10 kPa (linear interpolation used).
- Si08-3 data.
- Prices for Piab, Anver and SMC.
- Vaccon (site certificate expired), and Schmalz and Festo (not reached; search budget used up).
- Every vendor curve is for air at 20 C; the argon correction is theoretical.
- Noise: 57-76 dBA (P6040 datasheet).
- Motive argon at 30-40 L/min and 4-6 bar needs a regulator and line sized for it.

## Quote-request text (quote-only items)

**Fox Venturi Products** (published route: data sheet at https://www.foxvalve.com/air-gas-ejector-data-sheet, or info@foxvalve.com, 973.328.1011):

> We are looking for a gas-motive ejector to recirculate argon in a closed loop of a small laser
> powder-bed fusion machine. Motive gas: argon from a cylinder regulator, 4-10 bar(g) available,
> 20 C. Suction gas: argon with up to ~500 ppm O2, 40-60 C, suction pressure 2-7 kPa below
> atmospheric. Discharge: about +1 kPa(g). Required discharge (mixed) flow 100-120 L/min actual
> (second case: 43-47 L/min at 1.5-3 kPa lift). Please quote the motive flow (std L/min argon)
> and entrainment ratio at 3, 5 and 8 kPa lift, plus a stock or custom 316 SS unit with
> tube-stub or flare ends, the helium leak-test level you can certify the body to, price and lead
> time. [sender name, organization and address to be added by the requester]

**Anver** (published route: "Request for Quote" button on the MSP025 product page):

> Please quote one MSP025 (and an MSP010/MSP020L for comparison) with a ported, threaded exhaust
> instead of an open silencer, for use as a closed-loop argon recirculator. Please confirm the
> vacuum flow at 0, 1 and 3 inHg at 60 and 87 psi feed, the seal materials, whether the body
> can be helium leak tested, and the lead time. [requester details to be added]
