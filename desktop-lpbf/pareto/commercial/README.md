# Commercial, used and kit LPBF machines on the desktop-LPBF Pareto front

Issue [#393](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/393), 2026-12-12. **First push, partial
(07:40 UTC).** The answer, tables and seller questions are filled in as the run goes on. The numbers come from
[`commercial.py`](commercial.py), which reads [`listings.py`](listings.py) and writes [`options.csv`](options.csv),
[`out/summary.md`](out/summary.md), [`out/breakdown.csv`](out/breakdown.csv) and [`out/front.png`](out/front.png).
[`reads.csv`](reads.csv) logs every page this run opened through the lab Pi rig (exit AS6510, BYU).

## Answer so far

- **No machine that arrives working comes in under $35,000 all-in.** The cheapest is the Mastrex MX100. Its list
  price is $39,000, and all-in it comes to about $60,000 at the expected values ($50,000–79,500). It can't make a
  flat sub-size E8 bar: Ø100 × 80 mm fits one only tilted about 22°.
- **Two Mastrex units make E8 bars flat: the MX120 (Ø120) and the MX100 PRO (100 × 100 mm, 500 W).** Each lists at
  $49,000 and comes to about $71,500 all-in. They take 3 of FT-1T3's blanks a build, or 4 near-net bars.
- **Used machines cost more all-in than their asking prices suggest.** The cheapest priced compact units are in
  Europe: an Mlab 100R at €40,000, an EOS M 100 Dental at €45,000 or near offer, and a TruPrint 1000 at €75,000 or
  near offer. Import duty, freight, a recommissioning visit and software take each of them to $100,000–145,000.
  The one priced US unit is an untested Mlab cusing 200R in Maryland at $44,000, about $104,000 all-in.
- **Under $35,000 there are only a kit and crowdfunding pledges:** the Scrap 1 kit (US, $14,200), the SnowPod
  (Kickstarter, $5,299) and the Metal 1.0 (Kickstarter, about €8,500). None ships before mid-2027, and none
  publishes a laser class, interlocks or an O₂ level, so all three fail the safety gate as published.

All of this is preliminary: see `options.csv` for the rows. Cost is on `fast-track/lean/`'s basis, explained in
Methods below.

## Methods (short)

- **All-in cost** uses `fast-track/lean/`'s basis: the machine, freight, import duty and fees, rigging, install and
  commissioning, software, the room safety items S3 and S4, consumables for the first builds, 7.45 % Provo tax on
  goods, contingency (10 %; 20 % for an untested machine) and BYU hours at $30/h.
  - It adds the electrical work a machine needs beyond the existing 120 V circuit FT-1 assumes.
  - It leaves out a field evaluation (IFC 2024 §319.3.2), which FT-1 needs too. `function_metrics` reports that
    separately.
- **Time to first print** is counted from a Dec 14 order:
  - BYU Purchasing, the seller's lead time, transit and delivery;
  - Facilities' circuit, run in parallel;
  - installation or a recommissioning visit;
  - approvals in parallel (1–3 weeks, as `fast-track/` assumes);
  - the first build.

  The weeks don't count BYU's holidays.
- **E8 bars a build** come from [`bars.py`](bars.py), which packs bars in each build area:
  - FT-1T3's 104 × 13 × 11 mm blanks flat, which is the `bars_per_build` metric;
  - 100 × 10 × 6 mm near-net bars flat;
  - bars upright;
  - failing those, the smallest tilt at which one bar fits.
- Estimates are labeled in `commercial.py` and `listings.py`; read values carry their URL and read time.
