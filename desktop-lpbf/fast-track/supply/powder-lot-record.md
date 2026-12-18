# FT-1's first powder lot record (issue 495)

The lot record of [`powder-spec.md`](../../powder-spec.md) §8, for the first lot FT-1 melts: the bought AlSi10Mg of
parts.csv P2 ([`README.md`](README.md) §1). powder-spec.md §8 names three sources of a lot; this one is "one supplier
lot". Copy this file for each new lot (`powder-lot-<lot id>.md`), and keep it with the powder log.

Fill in each blank (`…`) when the powder arrives, from its certificate of analysis or from the lab's checks. Lines
already filled come from the order (P2) and the product page (source: Additive Plus, read 2026-12-17T04:10Z). Nothing
has been ordered, so the lot doesn't exist yet. The FT-1 lot id below is a proposal.

| Group | Field | This lot | How | Where |
|---|---|---|---|---|
| Identity | lot id | `AP-AlSi10Mg-01` (proposed; the reservoir's NFC tag and every can carry it) | - | lab |
| Identity | alloy, nominal composition | AlSi10Mg: Si 9.00-11.00, Mg 0.20-0.45, Fe ≤ 0.55, Mn ≤ 0.45, Ti ≤ 0.15, O ≤ 0.10, Zn ≤ 0.10, Cu ≤ 0.05 wt% (the product page's type analysis) | certificate | lab |
| Identity | source | Carpenter Additive PowderRange AlSi10Mg, bought from Additive Plus; heat …, lot …, certificate no. … | certificate | lab |
| Identity | received | date …, by …, 2 × 5 kg sealed containers, seals intact (yes/no) …; PO … | receiving log | lab |
| Method | how it was made | vacuum-induction melted, nitrogen gas atomized; classified to 20-63 µm (the product page); the classifier, sieve or air, … | certificate | lab |
| Cut | fraction masses | not applicable to a bought lot (no fractions are cut here); net mass received … g each container | balance (P4) | lab |
| Size | D10, D50, D90 by volume | … / … / … µm (the certificate). No D10 window yet: powder-spec.md sets D10, D50 and D90 windows after three lots (§7, row d); ultrasonically atomized aluminum in the literature has D10 36-45 µm (§1) | laser diffraction, ASTM B822 / ISO 13320 | supplier |
| Size | % below 20 µm (vol), % below 10 µm | … / … (supplier's limit ≤ 10 vol% under 20 µm; FT-1's spec ≤ 5 vol%) | laser diffraction | supplier |
| Oversize | % retained on 63 µm | … (supplier's limit ≤ 10 wt%; FT-1's spec ≤ 5 wt%) | sieve, ASTM B214, No. 230 (P5) | supplier; repeat in the lab |
| Shape | SEM, about 100× and 500×, three fields | … (satellites, agglomerates, splats) | SEM; ASTM F1877 terms | BYU microscopy |
| Chemistry | major and minor elements; O, H; N | … (certificate); O … wt% against ≤ 0.10 %; H … ppm | ICP-OES; inert-gas fusion | supplier; O and H outside if the certificate lacks H |
| Flow and density | Hall or Carney flow; apparent and tap density; Hausner ratio | Carney … s/50 g (certificate, ASTM B964); apparent … g/cm³ (B212); tap … g/cm³ (B527); Hausner … | funnels, cup, cylinder | supplier; lab |
| Moisture | exposure history; drying | sealed from the supplier; opened in the glove bag (A01) on … ; dried … °C, … h, under vacuum, vented with argon (P3) | log | lab |
| Use | reuse count; builds; days since first filled; sieved at 63 µm after each build | R0 (virgin); builds …; first filled …; machine hours … | machine and powder log | lab |
| Storage | container, gas, place, opened or sealed, dates | supplier's containers in the atomizer's powder storage, CB 154 (or where EHS says: README §9.1); container 1 opened …, container 2 sealed | log | lab |
| Decision | accepted for development builds, for qualification builds, or rejected; by whom; date | development builds (FT-1's builds are development builds) unless the certificate shows more than 5 vol% under 20 µm or 5 wt% over 63 µm, in which case "development builds only, over the fines cap"; by …; date … | - | lab |

**Checks on this lot** (powder-spec.md §8, "every run and every lot"):

- on arrival: the certificate against the limits above; Hall or Carney flow, apparent and tap density, in the glove bag
  (the powder goes back to the lot); the time in air logged;
- at BYU: SEM, three fields;
- before the first build: the dose calibration (video beat 6.0074) and the "does it run free" check (beat 6.0075).

**The reused lot** keeps the id with a suffix: `AP-AlSi10Mg-01-R1` after its first build and 63 µm sieve, `-R2` after
the second (powder-spec.md §8). Its reuse limit is the written-procedures run's.
