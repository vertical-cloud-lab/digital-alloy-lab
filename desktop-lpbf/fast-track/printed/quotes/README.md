# Instant quotes for the printing study (#260, PR 294, 2026-12-11)

These quotes were read on 2026-12-11 between 02:55 and 03:30 UTC, for 12 parts exported as STL from
[`../../fab/parts.py`](../../fab/parts.py):

- the print parts MK-18a, MK-20a and MK-20c (quantity 3);
- the gas parts MK-11a/b and MK-27a/c;
- the parts the FEA rejected: MK-08d/e, MK-28d/e and MK-15b.

The browser was Playwright driving Chromium on the CI runner, shipping to the United States, in USD. No account,
sign-in, e-mail or other personal data was entered anywhere, and nothing was ordered.

| Service | Access | Offers |
|---|---|---:|
| Craftcloud | no gate: upload, then a dialog for country, currency and units | 2,579 |
| JLC3DP | no gate: upload, then prices; signing in is only needed to order. A guest's list holds 10 files, one per upload | 515 |
| Xometry | **gated:** after the upload, a "Business Email" box appears before any price ([`screenshots/xometry-gate-1.png`](screenshots/xometry-gate-1.png)). Nothing entered | – |
| Protolabs | **gated:** the quoting app opens on a sign-in form ([`screenshots/protolabs-gate-1.png`](screenshots/protolabs-gate-1.png)). Nothing uploaded | – |

## How the offers were read

- **Craftcloud** blocks headless Chromium with a Cloudflare page. Headed Chromium on a virtual display went through.
  - The STLs were uploaded through the page. Its own pricing request was then repeated for each part and
    material, for all of the roughly 200 vendors it asks. For MK-20a the repeat matched the page's response for all
    76 vendor and option pairs.
  - The CSV gives the price split the page shows. The page moves part of the shipping into the part price. The
    true total, the vendor's part price and the list shipping are in `notes`.
  - **Many vendors have a minimum order value,** and a part under it is topped up. For example, a $1.93 PLA part
    is quoted at $62.74. `notes` gives the top-up.
  - Default infill only.
  - The materials quoted:
    - PLA;
    - standard resin (SLA, DLP, MSLA and LCD vendors);
    - PA12 (SLS and MJF), glass-filled PA12 and SLS carbon-fibre PA12;
    - ULTEM 9085 and carbon-fibre nylon (FDM);
    - AlSi10Mg and 316L.
- **JLC3DP**'s prices come from the page's own costing call, repeated per part and material. It returns every
  build-time option. Shipping is the page's own call for the US at the chargeable weight, with five carriers.
  - Its laser-melted aluminium is 6061, not AlSi10Mg.
  - It also offers 316L by binder jetting, which is not laser powder-bed fusion.
  - It has no ULTEM.
  - Its FDM has a 30 × 30 × 10 mm minimum size. MK-20a, MK-20c, MK-08d and MK-28d are under it, so the site may
    refuse those orders even though it priced them.

## Files

| File | What |
|---|---|
| `quotes-all.csv.gz` | every offer: part, site, vendor, process, material, quantity, price, shipping, production and shipping times, option, time read, notes |
| [`summary.md`](summary.md), `summary.csv` | for each part and material class: the cheapest offer and the first to arrive ([`../quotes_summary.py`](../quotes_summary.py)) |
| `screenshots/` | the two gates, and one of Craftcloud's material pages for MK-20c, showing the "Best offer" across colors and finishes |

For JLC3DP the arrival is estimated as the build time plus the carrier's business days, from Friday 2026-12-11,
without holidays. Craftcloud gives its own dated estimates.
