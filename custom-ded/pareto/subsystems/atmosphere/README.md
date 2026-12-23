# CuDED-1 atmosphere: Pareto study (issue 522)

What gas atmosphere CuDED-1 needs for NAB and CuNi, and what it costs: the flow purge in the welded steel Class 1
chamber, a commercial glovebox with a purifier, a purifier bolted to the chamber, local shielding only, and an argon
tent. Prices were read live on 2026-12-17 unless a row says otherwise. [`atmos.py`](atmos.py) is the gas model (it
imports [`purge.py`](../../../sim/stream-gas/purge.py) and [`shield.py`](../../../sim/stream-gas/shield.py) read-only
and writes [`out/atmos.json`](out/atmos.json)); [`build_options.py`](build_options.py) writes
[`options.csv`](options.csv); [`front.py`](front.py) the front; [`make_pick.py`](make_pick.py) writes
[`pick.json`](pick.json). Every read is in [`reads.csv`](reads.csv).

## Answer

- **Keep the flow purge in CuDED-1's steel chamber (`E-DIYBOX`): about $11,000 expected ($5,000-22,000), and about
  $12,500 with the gas panel (`X-GAS`), 3 weeks.** It passes every gate (Class 1, Ni fume through the HEPA vent, CB 154
  power, fit) and is the cheapest option that meets the NAB target at the pool.
- **Count a ppm O2 analyzer that lives in the chamber** (`Q-O2ZR`, PureAire 99097: zirconia, 0-1000 ppm, a diffusion
  sensor on a KF fitting, 4-20 mA and two relays to gate the laser, in stock, about $5,500). The fast track's
  `E-DIYBOX` had none; the BOM's Alibaba unit (G05) has unconfirmed outputs and 'Delivery by Mar 17'.
- **Seal and purge the carrier path.** With the chamber at 100 ppm the pool sees about 8 ppm O2 if the carrier path
  is sealed and about 77 ppm if it is not (`atmos.py`): once the chamber is clean, the carrier sets the pool O2 in
  every inert option. A purifier or glovebox buys argon and purge time, not a cleaner pool.
- **Local shielding alone fails the targets:** about 1,900 ppm at the pool with 3 L/min carrier and a 15 L/min
  shroud, about 19,000 ppm at 4.5 and 10 L/min (`shield.py`'s fit to Keller 2023).
- **Runner-up: a commercial glovebox with purifier (`E-GLOVEBOX`, MTI VGB-6-LD class), about $30,000 expected.** It
  uses half the argon (4.5-6.2 std m3 a 4-hour day against 8.4-11.3) and holds under 10 ppm, but costs about $18,500
  more, takes about 5 weeks longer, limits plates to about 250 mm (360 mm antechamber), has a glass front to cover
  for Class 1, and means redoing the chamber CAD. It wins if pure Cu becomes a requirement (decision 6).

## The fast track's assumption: partly confirmed

The fast track put CuDED-1's atmosphere at `E-DIYBOX`, about $6,500 expected ($4,000-11,000), plus `X-GAS`, $700
($300-1,500), both estimates, 3 weeks: 19 min to 500 ppm well mixed, 25-40 min to NAB's 100 ppm in practice, 1.0-1.2 size-300
cylinders a 4-hour day, and "keep the purged chamber" because open air puts 1,900-53,000 ppm at the pool.

- **Purge physics: confirmed.** `atmos.py` (0.372 m3, 100 L/min, 5 ppm supply): 19.1 min to 500 ppm and 24.3 min
  to 100 ppm well mixed, 34.8 min at a mixing efficiency of 0.7 and 53.0 min with a 15 % dead zone (`purge.two_zone`).
  With 25 L/min of process gas for 4 hours that is 8.4-11.3 std m3 a day, 0.98-1.31 size-300 cylinders (9.6 std m3,
  90 % usable, estimate). The dead-zone case is past the fast track's 40 min: the diffuser (E09) matters.
- **Pool O2: confirmed, and sharper.** At a 100 ppm chamber the pool sees 8.4 ppm (sealed carrier path, 20 ppm in the
  carrier, estimate) to 76.7 ppm (open path, 430 ppm in the carrier, from Keller 2023's in-chamber data in the
  [stream-gas README](../../../sim/stream-gas/README.md)); open air gives 1,892 ppm at 3 and 15 L/min.
- **Cost: refuted.** The audited enclosure lines E01-E09 alone are about $5,500 expected
  ([`bom_audited.csv`](../../../design/audit/bom_audited.csv)); with the HEPA housing (G07), the relief valve (S11),
  the chamber analyzer and the carrier-path parts `E-DIYBOX` is about $11,000 expected. `X-GAS` from the live
  regulator ($474.10, Cyberweld) and rotameter ($180.54, Global Test Supply) plus the BOM's manifold and tubing is
  about $1,500. Pick against fast track: about $12,500 against $7,000, **about $5,500 more expected** (exact figure in `pick.json`).
- **Glovebox price: confirmed.** MTI's VGB-6-LD with purifier is about $26,000 in its store's JSON (the page shows RFQ);
  Chinese gloveboxes with purifiers list at about $10,000-20,000 on Alibaba (via the lab Pi); Western makers are
  quote only. As installed: about $16,000/$30,000/$65,000 against the fast track's about $23,500/$35,000/$60,000.
- **Stainless purge glovebox: refuted for CuDED-1.** Cleatech's 2800-2-B is 762 x 610 x 660 mm inside, smaller than
  CuDED-1's 850 x 750 x 600 mm chamber, and about $13,500 installed with its purge controller, not about $10,000.
- **Sealed chamber with gloves: confirmed** (about $12,000 against $11,500), but no better than `E-DIYBOX` on any
  objective here: glove ports pay off only for work between layers without a re-purge.

**What NAB and CuNi need.** No paper or standard found gives an O2 limit for laser powder DED of NAB or CuNi (four
searches). Commercial chamber DED machines quote 50-100 ppm (InssTek 50 or less, Meltio 50, FormAlloy under 100;
stream-gas README), and LPBF of NAB ran under argon at under 50 ppm
([Materials 19 (2026) 208](https://www.mdpi.com/1996-1944/19/1/208), seen in a search result). Arc and laser-wire
NAB and CuNi come out dense with only the torch's or head's argon ([Ding et al. 2016](https://doi.org/10.3390/ma9080652);
survey rows W08-W10 and W17-W21 in [`cu-ded-record.csv`](../../../survey/cu-ded-record.csv)), and CuCrZr powder DED
reached 99.99 % with coaxial shielding in air ([Zardoshtian et al. 2023](https://doi.org/10.3390/jmmp7040151)). But
powder DED with local shielding alone oxidizes between layers: 300M repairs had large gas pores that a chamber
removed ([Barr et al. 2023](https://doi.org/10.1017/aer.2023.102)), and CuNi from blended powders was porous from
NiO on the Ni powder (row L22, [Karnati et al. 2019](https://doi.org/10.1007/s00170-019-03553-0)). CuDED-1's gates
(NAB 100 ppm, CuNi 500 ppm in the chamber) stay estimates; the chamber is the conservative choice.

## Options and front

Pool O2 is at the chamber's NAB gate with a sealed carrier path; argon is std m3 per 4-hour build day (one purge,
`atmos.py`, well mixed to poor mixing). Costs in USD as installed, with 25 % duty on Chinese parts (estimate).

| Option | What | Cost expected (low-high) | Lead, wk | Min to gate | Pool O2, ppm | Argon/day | Front | Status |
|---|---|---|---|---|---|---|---|---|
| **E-DIYBOX** | flow purge, steel chamber, zirconia analyzer | 11,229.66 (5,136.57-22,049) | 3 | 24-53 | 8.4 | 8.4-11.3 | **pick** | listing + estimate |
| E-DIYSHROUD | E-DIYBOX + 15 L/min coaxial shroud, NAB at 500 ppm | 12,090.66 (5,410.57-23,110) | 3 | 19-36 | 7.6 | 11.5-13.2 | front | listing + estimate |
| E-DIYCHAMBER | sealed chamber, glove ports | 12,229.66 (5,836.52-23,649) | 3 | 24-53 | 8.4 | 8.4-11.3 | dominated | listing + estimate |
| E-TENTBOX | 0.1 m3 argon tent in an unsealed Class 1 box | 12,949.66 (6,006.57-24,499) | 4 | 5-9 | 12 | 7.7-9.3 | front | estimate (tent quote only) |
| E-GLOVEBOX | glovebox with purifier, window retrofit | 29,798 (15,750-65,000) | 8 | 10-20 | 7.5 | 4.5-6.2 | front, runner-up | listing (JSON, via Pi) |
| E-PURIFCN | chamber + bolt-on purifier (China) | 31,579.66 (20,236.57-47,496.50) | 12 | 13-27 | 7.5 | 5.3-7.0 | dominated | listing (via Pi) |
| E-PURIFUS | chamber + bolt-on purifier (MTI EQ-RMP-1) | 36,739.66 (29,146.57-72,999) | 10 | 13-27 | 7.5 | 5.3-7.0 | front | listing (JSON) |
| E-LOCAL | Class 1 box, no purge, local shroud only | 8,845.36 (4,124-18,011) | 3 | 0 | 1,892 | 9.6 | front, fails NAB | listing + estimate |
| E-SSGLOVEBOX | stainless purge glovebox, no purifier | 13,390 (9,880-19,919) | 4 | 18-37 | 8.4 | 7.8-9.7 | gated: fit | listing |
| E-BOOTH, E-TENT, E-ROBOTCELL | fast track's, not re-read | 5,700; 7,700; 20,000 | 2-4 | | | | gated: Class 1 or fume, fit | estimate |
| X-GAS | regulator, rotameter, manifold, tubing | 1,504.64 (874-2,800) | 1 | | | | with all | listing + estimate |
| Q-O2ZR | PureAire 99097 zirconia, 2 relays | 5,260 (5,260-5,395) | 1 | | | | in E-DIYBOX | listing |
| Q-O2GALV | AII GPR-1500 GB (galvanic, KF-40) | 2,659 (2,500-3,759) | 5 | | | | trace cell vs daily air | listing |
| Q-O2CN | JK-210T (BOM G05), Alibaba | 4,582.50 (3,666-5,082.50) | 13 | | | | outputs unconfirmed | listing 2026-12-16 |
| Q-O2ZRMI | Michell XZR401 zirconia | 8,249 | 4 | | | | | listing |
| X-ARCYL | first month of size-300 cylinders | 951.21 (281.46-1,921) | 1 | | | | | price lists |
| X-ARDEWAR | 180 L liquid cylinder, first fill | 748.41 (296.40-892.07) | 2 | | | | EHS: 12.3 % O2 if released | price lists |

**Objectives** (`front.py`, all minimized): expected cost; expected lead; pool O2 (function); argon per build day
(running cost and supply logistics); risk = 1 - P(density at least 99 %), with density ~ N(99.5 % + the fast track's
atmosphere shift, 0.5) (local -0.3, purge 0, sealed +0.1, glovebox +0.2 points for Cu alloys, from
[`pareto.py`](../../../fast-track/pareto.py)), times estimated factors for glove ports near the beam (0.95), fume
loading a purifier (0.95), a made chamber that must be purifier-tight (0.95), a marketplace import (0.95), an
interlock for the purifier's 1.5 kW regeneration (0.98), a fabric tent near the beam (0.85) and the glovebox's
footprint and antechamber (0.97). **Gates:** Class 1; Ni fume capture; CB 154 power (CuDED-1's 5.8 kW from the fast
track's [`all_configs`](../../../fast-track/out/all_configs.csv.gz), less the 0.3 kW already counted, plus the
option's draw, within the new 40 A circuit's 6.66 kW); fit of CuDED-1's 850 x 750 x 600 mm chamber. The pick is the
cheapest gated option that meets the NAB pool target with risk within 0.02 of the lowest.

![Expected cost against argon per build day](out/front.png)

On the front: E-LOCAL (cheapest, fails the target), E-DIYBOX, E-DIYSHROUD (a little lower pool O2, more argon),
E-TENTBOX (least argon of the cheap ones, fire risk from fabric), E-GLOVEBOX, E-PURIFUS. E-DIYCHAMBER and E-PURIFCN
are dominated. The pool O2 differences among the inert options (7.5-12 ppm) are inside the model's error: the choice
is cost and lead against argon. At $10.04 a std m3 (Utah's stockroom list) the glovebox saves about $40 a build day,
so its extra cost takes several hundred build days to pay back.

## Proposed BOM changes

Old values from the audited BOM (low / expected / high, extended). Machine-readable in [`pick.json`](pick.json).

| Line | Change | Old | New | Source |
|---|---|---|---|---|
| G05 | Chamber analyzer: PureAire 99097 zirconia (in stock, relays) in place of the JK-210T | $350 / $3,666 / $5,395 | $2,500 / $5,260 / $8,249 (AII / PureAire / Michell) | [PureAire](https://www.pureairemonitoring.com/oxygen-analyzer-0-1000ppm/) 04:38 UTC; [AII](https://www.instrumart.com/products/46334/aii-gpr-1500-gb-gpr-2500-gb-oxygen-monitors), [Michell](https://www.instrumart.com/categories/6204) |
| G06 | Sample pump: none expected (diffusion sensor in the chamber); keep the high for a sample-draw analyzer | $0 / $150 / $800 | $0 / $0 / $800 | PureAire page, 04:38 UTC |
| G09 | Carrier lines in PTFE (not PU) and an argon purge on the hopper | $150 / $250 / $400 | $200 / $400 / $700 (estimate) | `atmos.py`: 8 against 77 ppm at the pool |
| P01 | Argon priced at Utah's stockroom list ($10.04 a std m3), not Washington's contract ($3.34) | $170.80 / $320.40 / $3,600 | $170.80 / $963.84 / $3,600 | [Utah stockroom](https://www.physics.utah.edu/rooms-buildings/materials-supplies/gas-cylinder-order-form/) 04:21 UTC; `atmos.py` 84-113 std m3 a month |

For the fast track's model (`pareto.py`), use this folder's rows E-DIYBOX, E-DIYCHAMBER, E-SSGLOVEBOX, E-GLOVEBOX and
X-GAS in place of its own. The new E- rows need `ENC_KIND` entries before `pareto.py` can rank them: E-DIYSHROUD,
E-LOCAL and E-TENTBOX as "box", E-PURIFCN and E-PURIFUS as "chamber". `E-DIYBOX` now carries the chamber analyzer,
so its BOM counterpart is G05, not a new line.

## Open questions

- **Sterling:** what BYU pays for argon and from whom (a size-300 cylinder delivered to CB 154): a build day costs
  $28-38 at Washington's contract and $85-113 at Utah's stockroom list. Will pure Cu (under 10 ppm) become a
  requirement (decision 6)? Will plates over about 250 mm be needed (a glovebox's antechamber)?
- **EHS:** two size-300 cylinders on a manifold, if both released, leave 19.1 % O2 in CB 154
  ([`gas_fume.md`](../../../safety/out/gas_fume.md)), under OSHA's 19.5 %: the room monitor (S08) is a gate. A 180 L
  liquid cylinder (12.3 %) belongs outside the room.
- **Facilities:** the 100 L/min purge vent, through the HEPA housing (G07), into the building exhaust (FW-EXHAUST).
- **LSO:** the analyzer's KF port and the window are wall penetrations of the Class 1 chamber.
- **Head and powder study:** can the hopper be purged (or evacuated and backfilled) with argon before a build, and
  can the carrier lines be PTFE? **CAD reconstructions:** a diffuser (E09) that keeps the dead zone under about 15 %.
  **Build plan:** budget 25-55 min of purge after each door opening, or use glove ports (S10) between layers.

## Done / not done

- Done: 20 rows in `options.csv` (12 enclosures, X-GAS, FW-EXHAUST, 2 argon supplies, 4 analyzers), the gas model,
  the front, `pick.json`, the BOM proposals.
- Done: copies of the stream-gas results the local-shielding rows use are in `out/stream-gas-shield.json` and
  `out/stream-gas-purge.json` (the sim folder itself is untouched). Lead times for the glovebox and purifier rows stay
  estimates: MTI's page states none (re-read 05:12 UTC), and Western makers quote only.
- Not done: E-BOOTH, E-TENT, E-ROBOTCELL and FW-EXHAUST carried from the fast track without a re-read (all gated
  out or facility work). Resume: re-read their `source_url`s with WebFetch, then
  `python3 build_options.py && python3 front.py && python3 make_pick.py`.
- Not done: the JK-210T (Q-O2CN) re-read; Alibaba showed a CAPTCHA at 04:22 UTC, so it was not retried this session.
  Resume next session: `python3 /tmp/dal-tools/pi_fetch.py "<the G05 url>" --who atmosphere`.
- Not done: Western glovebox and purifier prices (MBraun, Inert, VAC: quote only; no quotes requested).

## Reads

36 reads logged in [`reads.csv`](reads.csv): 16 plain `curl` reads (store JSON, price lists), 11 `WebFetch`,
5 `WebSearch` queries (4 of them for the O2 literature) and 3 Alibaba searches through the lab Pi. Blocked: Alibaba
(CAPTCHA on the third search, not retried), DTIC's NAB report (403), Springer's PDF (cookie wall), Meltio's NAB
datasheet PDF (no text extracted; the survey's 2026-12-16 read used instead), LabX's used-glovebox page (empty).
