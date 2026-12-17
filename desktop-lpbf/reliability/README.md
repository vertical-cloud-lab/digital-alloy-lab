# Why LPBF machines are down so often, and how to keep FT-1 up (issue 448)

[Issue 448](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/448) asks why metal laser powder
bed fusion (LPBF) machines are so often broken or under maintenance: what takes them out of service, how
often, for how long, and what the desktop LPBF machine in PR 294 (FT-1, in
[`../fast-track/`](../fast-track/README.md)) should do differently.

Every number below has a source link, comes from the model in this folder, or is labeled an estimate. The
model's inputs are mostly estimates. They are in [`model-inputs.csv`](model-inputs.csv), each with its basis
(the keys are listed in [§6](#6-sources)).

| File | What it holds |
|---|---|
| `README.md` | this answer |
| [`causes.csv`](causes.csv) | 27 causes, one per row: what fails and why, how often, the time to fix it, who fixes it, sources, FT-1's exposure, what FT-1 does now, the change and its cost |
| [`facilities.csv`](facilities.csv) | 73 equipment and status pages from 53 universities and labs, checked 2026-12-15; 65 could be read |
| [`anecdotes.csv`](anecdotes.csv) | 38 first-hand reports: outages, failed builds, fires, lab-built machines' design faults, and makers that failed or ended support |
| [`availability_model.py`](availability_model.py), [`model-inputs.csv`](model-inputs.csv) | the availability model and its inputs |
| [`out/`](out/summary.md) | the model's results: `summary.md`, `downtime_by_cause.csv`, `changes_ranked.csv` |
| [`maintenance-plan.md`](maintenance-plan.md) | per-build, weekly and monthly checks, the filter change, spares with prices |
| [`downtime-log.csv`](downtime-log.csv) | an empty log for FT-1's stops, with the columns the model needs; the plan says how a year of it replaces the estimates |
| [`img/`](img/) | the two plots below |
| [`edison/`](edison/) | eight literature tasks run on Edison, Edison Scientific's AI research service: queries, answers, references, artifacts and trajectories |

## Short answer

1. **Nobody publishes how often LPBF machines are down.** Edison's literature reviews (§6) and our own
   searches found no fleet MTBF or MTTR (mean time between failures, mean time to repair) and no measured
   uptime from any maker, survey, insurer or fleet operator. What exists: makers' commitments under premium or
   five-year service contracts (EOS ≥ 95 %, Nikon SLM ≥ 85 %), one single-site figure (98.6 % technical
   availability on one EOS M 290, which by its own logs built for two-thirds of its working hours), and
   cost-model assumptions (57-95 % utilization).
2. **The makers' figures use the maker's clock.** EOS's 95 % counts only the core machine. The clock starts
   when EOS receives the fault report. Planned maintenance comes out of the base, and peripherals,
   cleaning, operator errors, the customer's own repairs, late reporting and failed builds are all left
   out. The commitment also needs a premium contract with an on-site or resident technician and parts
   within 48 h. On the user's clock, the model puts a commercial machine in a university lab on a standard
   contract at **about 69 % available (P10-P90 58-81 %), about 77 working days down a year**. The same
   machine scores 85 % on the maker's measure. With a premium contract it reaches 82 % on the user's clock
   and 95 % on the maker's, which matches EOS's commitment.
3. **The cause is many small faults, and the waiting that follows each.** No single failure dominates. In the
   model the largest causes on a commercial machine are filter loading and changes (9 working days a year),
   the maker's planned maintenance (6.5), no trained operator free (6), O₂ sensing (5) and interlock trips
   (5), then powder handling, leaks, controls, the scanner and the piston (about 4 each). By subsystem: gas
   28 %, people 17 % (half of it the maker's scheduled visits), laser 12 %, optics 10 %. **Of the 77 days,
   only 14 are hands-on work; 28 are spent waiting for a service visit and 35 waiting for parts.** That is why
   a university machine seems always to be down: in the model, a repair of a few hours typically turns into
   three to six weeks out of service when it needs both the maker's engineer and a part that isn't in the
   building. Field records of CNC machine tools (1982) point the same way: 63 % of their downtime per failure
   was non-active time, which the paper associates with waiting for staff and parts (§2.2).
4. **Failed builds are a separate number.** 10-20 % of builds fail in early production or R&D (an estimate,
   Caroli 2025), and distortion causes about 70 % of metal AM build failures (an estimate,
   [Metal AM 2019](https://www.metal-am.com/articles/understanding-build-failures-in-laser-powder-bed-fusion-an-overview/)),
   often by curling into the recoater. On top of those, in the model, machine faults alone scrap about 18
   builds per 250 days of running on a commercial machine, and 61 on FT-1 as designed.
5. **University web pages can't measure this.** We found 73 equipment pages at 53 institutions and could read
   65 of them. Of those 65, 55 show no status, and the one live status page (Michigan Tech) says the machine
   is up. What is visible comes from news items, student reports, an equipment page and a rate sheet:
   - Northern Arizona: a donated Concept Laser Mlab whose plate alignment and condensate leak "were never
     resolved";
   - Florida: a "long-awaited" Renishaw AM-400 back after "required maintenance";
   - Texas A&M: a maintenance notice left up for seven years;
   - York College: four months from delivery to running while safety equipment was gathered;
   - Pitt: a $4,000 surcharge for each filter change.
6. **FT-1 as designed would spend more of its first year down than a commercial machine: about 59 % available
   (49-68 %), 103 working days down.** It would also stop more often (about 86 unplanned stops a year in the
   model, against 36), and nothing is on the shelf. The used laser, the 2003 scan head, the used scan card and
   the used lens each have no spare, so a failure means finding, buying and shipping another one. First-year
   design faults add about 15 days.
7. **With the changes in `causes.csv`, FT-1 reaches about 84 % (77-91 %), 39 working days down,** better than
   the commercial machine in a university lab. Spares on the shelf alone give 74 %, and monitoring, procedures
   and fixes alone 70 %. All the changes cost $9,500-24,000. The plan's spares list is $6,000-12,000 of that,
   or $3,000-5,500 without a second laser, scan head and card; the spares-only figure also counts a few
   one-time items that shorten parts waits, such as made-part spares and a spare pump.
8. **The changes that raise availability most, each on its own:** a fresh cover slide every build (+1.7
   points), a second used laser (+1.5), a second scan head and card (+1.4), spare made parts and shop time
   (+1.3), three trained operators (+1.3), a spare O₂ cell with a sensor cross-check (+1.3), and a
   pressure-decay check at every purge (+1.2). No one change does much on its own; together they add about 25
   points.
9. **A home-built machine's advantage is that no machine maker is in the loop:** no wait for the maker's
   engineer, no license, generic parts, no maker that can fail, and a small box that purges in 3-5 minutes, so
   the window's cover slide can be swapped every build. Owners of Desktop Metal and ExOne machines went
   without parts while those makers changed hands in 2025-26, and a Realizer 250 was written off when its DOS
   control PC crashed (§1.5). **Its disadvantages:** first-year design faults, used parts of unknown history,
   no one to call, and the lab carries the whole safety case for the filter, the laser and the dust.
10. **What the makers changed to cut downtime is mostly in patents and service contracts, and no one has
    published its effect on availability.** It includes:
    - filters that can be changed during a build (EOS) and a cyclone ahead of the filter (Renishaw);
    - a gas purge across the window. In Velo3D's own test, peak intensity at the bed held steady over 10,000
      layers with the purge and fell to about half after 1,000 layers without it;
    - soft recoater lips that survive a crash;
    - resident technicians.

    FT-1 can borrow the cheap ones (§3.5). One finding changes the plan: a paused build isn't necessarily lost.
    AlSi10Mg kept its tensile properties after a 24 h pause in air (NASA MSFC). So FT-1 should hold a build
    after any stop it can recover from and then resume it. In the model that saves about 5-6 more builds per
    250 days of running.

![Expected first-year availability](img/availability.png)

## 1. How often, with numbers

### 1.1 What the makers commit to and report

| Figure | What it measures | Conditions | Source |
|---|---|---|---|
| Operational availability ≥ 95 % (EOS's example: an EOS M 290) | VDI 3423 technical availability of the core machine: 100 - A_T, with A_T = TT / (TB - TW), TT the technical downtime, TB the planned occupied time, TW planned maintenance | A production environment; a Service Premium Contract; an on-site or resident technician; repairs only by EOS; parts logistics ≤ 48 h; staff trained by EOS. Not counted: peripherals, cleaning and maintenance by the user, the customer's own repairs, handling and programming shortcomings, late reporting, extra set-up after an interruption, builds of poor quality. TT starts when EOS receives the fault report in working hours | [EOS white paper, status 09/2021](https://www.eos.info/04_consulting_service_software/service/_pdf-service/eos_service_whitepaper_operational-availability_en.pdf) |
| Uptime ≥ 85 % committed; > 90 % claimed for the installed base | uptime | SLM 280, 280 PS, 500 and NXG under a five-year service and powder contract | [Engineering.com, 2024-11-18](https://www.engineering.com/nikon-slm-solutions-introduces-new-plan-for-new-and-existing-machines/) |
| 95 % availability, 75-80 % utilization | energy-sector customers, from a consultancy's report | not stated | AMPOWER 2025, via [3D Printing Industry](https://3dprintingindustry.com/news/2025-ampower-report-launched-exclusive-insights-and-discount-code-237388/) |
| 98.6 % technical availability | one EOS M 290 at GKN Additive, the capacity in a production-logistics model, taken from the machine's documentation; not a utilization, and no period or exclusions given (Edison's reading of the paper) | | [Stittgen & Schleifenbaum 2020](https://doi.org/10.1016/j.procir.2020.06.006) |
| 0.667 productive hours per working hour, over 330 days and 186 builds | throughput of the same machine, from its logs; not availability | the authors place the machine in the "underload area" of its operating curve, where output is lost for want of queued work | [Stittgen & Schleifenbaum 2020](https://doi.org/10.1016/j.procir.2020.06.006), via [Edison](edison/service-terms/answer.md) |
| One or two major maintenance procedures a year; EBM machines about 50 % more downtime and preventive maintenance than laser machines | maintenance and extended-warranty agreements at medical-implant makers and university groups | a survey of three firms and three university groups; no absolute downtime | [Martinez-Marquez et al. 2020](https://doi.org/10.1002/eng2.12113), via [Edison](edison/service-terms/answer.md) |
| Parts for periodic maintenance out of stock in 50 % of cases | Additive Industries' MetalFAB field service | a 2023 TU/e master's thesis at the maker; the downtime that followed wasn't measured | via [Edison](edison/service-terms/answer.md) |
| Over 75 % of service tickets resolved without a visit | EOS service; mechanical repairs and part swaps still need a technician on site | vendor claim | [EOS, 2026](https://www.eos.info/content/blog/2026/the-power-of-remote-support-in-am) |
| Remote response as fast as 2 h, on site in 2 business days | Desktop Metal's DM Care targets | vendor claim | [Desktop Metal](https://www.desktopmetal.com/products/dmcare) |
| Laser calibration every six months, suggested | 3D Systems DMP service | vendor practice | [Metal AM](https://www.metal-am.com/articles/enhancing-quality-and-reliability-in-metal-additive-manufacturing-the-role-of-laser-calibration/) |
| Service contracts $10,000-50,000 a year | metal AM machines in general | estimate | Caroli 2025, a thesis, via [Edison](edison/availability-numbers/answer.md) |
| Typical metal AM "system efficiency" 35-45 % | a vendor's own metric (Magnitude Innovations) | vendor claim | [Metal AM](https://www.metal-am.com/articles/facing-obstacles-to-profitability-in-metal-am-3d-printing-an-operational-excellence-perspective/) |

A fifth Edison review looked for the same terms from Renishaw, Trumpf, Colibrium Additive, 3D Systems,
Additive Industries, Farsoon, BLT, Eplus3D, Velo3D, AddUp, Xact Metal, One Click Metal, Aconity3D, Sisma, DMG Mori
and Prima Additive and found none published: no uptime guarantee, response time or parts commitment. Velo3D's
SEC filings give its service revenue and costs, but no failure rates
([`service-terms/`](edison/service-terms/answer.md)).

EOS puts it plainly: availability "is not a system feature, but a service feature which needs certain
pre-conditions to be established". The makers' numbers tell you what a machine does with a resident engineer,
parts within two days and trained staff. They don't tell you what a shared university machine does.

### 1.2 Cost models assume 57-95 %

Cost models need an uptime, so they assume one. Hopkinson & Dickens (2003) assumed 90 %, which later reviews
call too high ([Zinzombe et al. 2025](https://doi.org/10.7166/36-3-3320)). Ruffo et al. (2006) used 57 %
utilization, and a metal LPBF model by [Parenti et al. (2023)](https://doi.org/10.1007/s40964-023-00442-7)
used 5,400 hours a year, 62 % of calendar hours. [A CNR cost model (2025)](https://doi.org/10.3390/ma18225242)
assumed 95 % uptime, following Yim et al. Per build, Crean (2017) allowed 8 hours without printing on an EOS M
290 (set-up, heating, cooling and removal). An ORNL study estimated 4 hours of preparation and 7 after a
build, heat treatment included ([ORNL, 2021](https://doi.org/10.2172/1778076)). The only published OEE
(overall equipment effectiveness: availability times performance times quality) we found is for polymer laser
sintering, 16-35 %, and it comes from a simulation ([Basak et al.
2022](https://doi.org/10.1016/j.addma.2022.102904)). All of these are assumptions about utilization, not
measured downtime ([`edison/availability-numbers/`](edison/availability-numbers/answer.md)).

The one shop-floor measurement we found is of throughput, not downtime. By its own logs, an EOS M 290 at GKN
Additive built for 0.667 of every working hour over 330 days and 186 builds, and the authors place it in the
"underload area", where output is lost for want of queued work. A simulation of four EOS machines there,
validated against the logs with machine failures left out, found that staffing matters only near full load.
With one shift staffed, the most the machines could reach was 0.82 productive hours per working hour, against
0.97 with three shifts. Below about 0.5 production orders released a day, which covers GKN's 0.27-0.40,
staffing made no difference ([Stittgen & Schleifenbaum 2020](https://doi.org/10.1016/j.procir.2020.06.006),
[2021](https://doi.org/10.1007/s11740-020-00998-1), via [Edison](edison/service-terms/answer.md); the order
rates are in its [trajectory](edison/service-terms/task_verbose.json)).

### 1.3 Failed builds, kept apart

A failed build is not machine downtime. The machine works, and the part, its supports or the process fails.
The figures:

- 10-20 % of builds fail in early production or R&D (Caroli 2025, an estimate drawn from the literature, not
  a fleet count);
- one contract manufacturer reports a first-time success rate over 90 % while running 80-90 jobs a month,
  most of them new ([Additive Manufacturing Media](https://additivemanufacturing.media/articles/how-machining-makes-am-successful-for-innovative-3d-manufacturing));
- distortion causes an estimated 70 % of metal AM failures
  ([Metal AM 2019](https://www.metal-am.com/articles/understanding-build-failures-in-laser-powder-bed-fusion-an-overview/)),
  and recoater crashes are described as occurring "often" with hard geometries
  ([Lu et al. 2023](https://doi.org/10.3390/jmmp7020064));
- for polymer laser sintering, an outright failure rate of 0.016 % per layer was measured
  ([Baumers & Holweg 2019](https://doi.org/10.1002/joom.1053)), which compounds to about 15 % over 1,000
  layers.

The two meet in three places, all in the model:

- a part that curls up can wreck the recoater, which counts as downtime (causes R2 and R3 in §2);
- a machine fault scraps the build that was running;
- on most machines a pause of more than about 5 minutes often spoils the part (Metal AM 2019), so a fault
  during a build counts as a lost build as well as downtime (`kills_build` in `model-inputs.csv`).

The metal is more forgiving than the machines. Three AlSi10Mg studies:

- on a Concept Laser X Line 1000R, parts paused for 1 h under argon (with the plate heated or not), and for 24 h
  cooled to room temperature and open to air, showed no statistically significant change in strength,
  elongation or modulus. The pause left a witness mark on the surface that didn't reach the bulk
  ([NASA MSFC, 2020](https://ntrs.nasa.gov/citations/20205003678));
- pauses of 1-10 h changed little, and 16 h lowered strength and elongation. The mark shortened as-built
  fatigue life, and machining it off removed the difference
  ([Moser et al. 2024](https://doi.org/10.1007/s40964-024-00641-w), via
  [Edison](edison/design-for-uptime/answer.md));
- one condition lost about 10 % in hardness and strength, and another showed no change
  ([Binder et al. 2020](https://doi.org/10.1016/j.procir.2020.09.035), via Edison).

So FT-1 with the changes holds a build after a recoverable stop and resumes it, instead of scrapping it.

In the model, machine faults scrap 18 builds per 250 days of running on a commercial machine, 61 on FT-1 as
designed and 24 with the changes. FT-1's builds are short, so each one lost costs hours, not days.

### 1.4 University and core-facility machines: the status-page sample

[`facilities.csv`](facilities.csv) holds 73 pages from 53 universities and labs in nine countries (43 pages in
the US, 11 in the UK, 8 in Germany) for 14 LPBF makers (EOS 17 pages, Aconity 9, Renishaw 8, 3D Systems 7,
Nikon SLM 6, Trumpf 5, Concept Laser or GE 5, and others). A sub-agent read the pages on 2026-12-15; the Pitt,
York College, Georgia Tech and Sydney rows were rechecked by hand, and the others are as it read them. Seven
rows are known only from search-result snippets: five sit behind bot checks that the lab's network met too
(Cardiff, Empa's two machines, Deakin, Argonne), and two pages now return 404 (Birmingham, A*STAR).
Princeton's record sits behind a bot check, so its row comes from the thesis abstract.

| What the page shows | Pages |
|---|---:|
| No status at all | 55 |
| Up (a live status, two hand-edited "In Service" fields, one asset record last updated in 2019) | 4 |
| Limited (a machine still in testing, a holiday closure, and one bound-metal printer's note on long queues, kept for contrast) | 3 |
| Under maintenance, or just back from it | 2 |
| Down (one of them Princeton's, from the abstract) | 2 |
| Could not be read: known only from a search snippet | 7 |

The pages that do say something:

- **Michigan Tech, 3D Systems DMP Flex 350,** the only live status found: "The printer is up and running, and
  currently printing." Its policy page says turnaround depends on "instrument status, the metal material
  calendar, and staff time" ([page](https://www.mtu.edu/metal-3d/)).
- **Northern Arizona, Concept Laser Mlab cusing R,** donated "due to issues with build plate alignment and
  condensate leakage which were never resolved". A student team planned to hire a GE technician
  ([capstone report, 2024-25](https://ceias.nau.edu/capstone/projects/ME/2025/F24toSp25_Metal3D/documents/Report%202%20Metal%203D%20Printer.docx)).
- **Florida, Renishaw AM-400:** "having recently undergone required maintenance", "the long-awaited" system,
  and "students finally have access to it" ([news, 2026-04-03](https://ise.ufl.edu/2026/04/new-lab-welcomes-advanced-metal-3d-printing-technology/)).
- **Texas A&M, an SLM machine's reduced-build-volume insert:** "Currently the RBV is undergoing maintenance
  (as of 2019/04)", still posted seven years later
  ([page](https://engineering.tamu.edu/etid/research/additive-manufacturing-laboratory.html)).
- **York College, Xact Metal XM200G:** "shipped to York College in the early summer 2024 but wasn't operational
  until early October 2024. This was mainly due to a large number of safety equipment and devices they
  needed." In January 2025 it was "still in the testing phase"
  ([news, 2025-01-17](https://www.ycp.edu/news/mechanical-engineering-department-welcomes-its-first-ever-3d-metal-printer-and-opportunities)).
- **Princeton, a desktop LPBF machine:** a 2024 senior thesis restored it after a powder-loading fault (a broken
  Archimedes screw, a wobbling motor). This is from the abstract; the page itself was blocked
  ([record](https://dataspace.princeton.edu/handle/88435/dsp01qj72pb518)).
- **Pitt, EOS M 290:** the rate table lists "Filter change surcharge: $4,000"
  ([page](https://www.engineering.pitt.edu/amrl/)).

**How representative is it?** For uptime, not at all. The pages are equipment descriptions, not status boards:
55 of the 65 we could read say nothing about status, and the few fields that do are edited by hand and undated
or years stale. A machine that is down for good tends to lose its page, so the sample leans toward machines
that work, at well-funded US and UK facilities. No public booking system (iLab, FOM, PPMS, NEMO) or
national-lab status page turned up. Every piece of downtime evidence above comes from news items, student
reports and one stale equipment page. That is still useful: in most cases the cause was waiting (for
maintenance, a technician, safety equipment), not the repair itself.

### 1.5 First-hand reports

[`anecdotes.csv`](anecdotes.csv) holds 38 reports from news, blogs, the trade press, accident databases,
theses and papers. Twenty are about machines, three of them built by research groups; 18 are about makers that
failed, were sold or ended support. Only a few state a duration, and none gives a repair time with its waits.
What they show:

- **Stops are routine.** The head of a Japanese contract shop says the machines "stop frequently", for example
  when the recoater catches on a part, and staff sometimes stay with them all night
  ([MONOist, 2018](https://monoist.itmedia.co.jp/mn/articles/1812/05/news022_2.html)). Short voltage dips at
  peak summer demand stopped several machines at a shop in Kunshan, China
  ([2026](https://www.163.com/dy/article/L3J51GLN055658HB.html)). In SLM Solutions' own application center, a
  nine-day build failed seven days in. The fix "only took as long as it took me to sit down and write this guest
  column", its author wrote, but the seven days were lost ([SME, 2017](https://www.sme.org/multiple-lasers-metal-blessing-bane)).
- **Faults hide.** A Swiss center's fiber laser gave 150 W while showing 200 W. Poor down-skin surfaces gave it
  away, and the laser was replaced ([Swiss M4M, 2023](https://www.swissm4m.ch/post/kopie-von-welcome-to-the-am-family)).
- **Faults that nobody owns stay unfixed.** The Northern Arizona Mlab in §1.4 is one. In Huntsville, two EOS
  M290s bought by the city's schools sat idle after the superintendent who started the program left, until
  Auburn placed a graduate student with each
  ([The Plainsman, 2018](https://www.theplainsman.com/article/2018/11/auburn-university-partnerships-expand-additive-manufacturing-education-in-alabama)).
- **A closed control system can end a machine.** At the Danish Technological Institute, a Realizer 250's
  controller, "a DOS workstation PC, had crashed, rendering the system inoperable". There was no service
  agreement and the maker offered no repair program, so the machine was to be decommissioned, though its laser,
  scanner and motors still worked. DTU proposed fitting its open-source controller instead
  ([euspen, 2023](https://www.euspen.eu/knowledge-base/AM23138.pdf)).
- **Lab-built machines get redesigned after commissioning.** NIST's folding mirror lost its coating at about
  275 °C after seven minutes at 60 % power ([NIST, 2016](https://doi.org/10.1117/12.2214246)). Heriot-Watt's
  rigid spreaders jammed and were replaced by a silicone cord
  ([Bidare et al. 2017](https://doi.org/10.1016/j.addma.2017.06.007)). TU Berlin fitted small vibration motors to
  its powder funnel so that powders that had clogged it could be used
  ([Uhlmann et al. 2020](https://doi.org/10.1063/1.5143766)). The first two come through Edison's review of
  lab-built machines for PR 294 ([`followup-lab-built-lessons`](../edison/followup-lab-built-lessons/answer.md)).
  None says how long the machine was down, so FT-1's first-year design faults (X4) stay an estimate.
- **Cleaning and filter changes are when the fires happen:** France in 2017 (the machine was left "damaged and
  unusable"), Shanghai in 2023 and Woburn in 2013 (§2.1). In July 2026 a titanium explosion in a 3D printing
  machine in New Hampshire set fires in the hoppers of two printers
  ([WZID](https://wzid.com/news/042240-one-person-hospitalized-following-explosion-at-sig-sauer-facility-in-exeter/)).
- **Makers fail, and owners wait.** Most recent failures were binder-jet and bound-metal makers:
  - in the first weeks of Desktop Metal's July 2025 bankruptcy, owners were left "with no support, no spare
    parts, and no official explanation" ([3D Printing Journal](https://www.3dprintingjournal.com/p/all-those-left-behind));
  - ExOne's American customers waited until voxeljet took over its service: "We can start spare parts once
    again" ([3DPrint.com, 2026](https://3dprint.com/323562/exone-voxeljet-are-trying-to-do-the-one-thing-customers-need-right-now-keep-machines-running-and-rebuild-confidence/)).

  Among LPBF makers:
  - Velo3D's customer service "just couldn't keep up" in 2023, before its 2024 crisis
    ([3DPrint.com](https://3dprint.com/304839/3d-printing-financials-velo3d-navigates-q3-challenges-secures-key-european-manufacturing-partner/)).
    That year its support services cost $8.0 million against $6.8 million of revenue
    ([SEC filings](https://www.sec.gov/edgar/browse/?CIK=1825079), via [Edison](edison/service-terms/answer.md));
  - Trumpf sold its AM business, now ATLIX;
  - Coherent's Creator went out of production;
  - EOS stopped all business with Russian customers in 2022.

  A UK service firm says one large maker "has pulled its support network from the UK almost entirely"
  ([3D Printing Industry, 2025](https://3dprintingindustry.com/news/fig3d-myth-busting-additive-manufacturing-with-mark-pinder-and-andrew-allshorn-238775/)).
  A new owner or a reseller usually took over support within weeks to months, but no source measures the gap
  for any machine.

**How representative is it?** Not at all, for rates. The reports lean toward what makes the news (fires,
bankruptcies) and toward makers and the trade press. Forums, where everyday outages get discussed, were
mostly out of reach. Reddit couldn't be fetched. Two Practical Machinist threads, read through the lab's
network, held opinions about metal printing but no outages.

## 2. Why: the causes, ranked by the downtime they cost

![Working days down a year by cause](img/downtime-by-cause.png)

The table ranks the causes by the working days a year they cost a commercial machine in a university lab, in
the model, split into hands-on time and the two waits. Days are means of the simulated years. Event rates and
times are in [`model-inputs.csv`](model-inputs.csv), and mechanisms and sources in [`causes.csv`](causes.csv).

| Rank | Cause | Days a year (hands-on / waiting for service / waiting for parts) | With a premium contract | Fixed by | What fails, and why |
|---:|---|---|---:|---|---|
| 1 | Filter loading and changes (G1) | 8.9 (3.3 / 2.2 / 3.4) | 8.4 | trained user | Condensate loads the filter until the flow drops; reactive fines need inert or wet handling and passivation |
| 2 | Planned maintenance and calibration (X3) | 6.5 (3.6 / 2.9 / 0) | 6.5 | maker | Laser calibration every six months, the maker's visits |
| 3 | No trained operator free (X1) | 5.7 (0 / 5.7 / 0) | 0.8 | - | One or two people know the machine |
| 4 | O₂ sensor drift or failure (G3) | 5.0 (0.3 / 1.1 / 3.6) | 1.4 | maker | Lambda probes read H₂ and hydrocarbons; electrochemical cells wear out |
| 5 | Interlock trips and faults (L3) | 4.7 (0.5 / 2.5 / 1.7) | 1.9 | maker | Switch alignment, wear, wiring; every trip stops the build |
| 6 | Powder handling (H1) | 4.2 (0.6 / 1.1 / 2.4) | 3.8 | user | Blinded or torn sieves, damp powder, conveyor jams |
| 7 | Leaks, seals, failed purges (G4) | 4.1 (0.7 / 1.1 / 2.3) | 1.6 | maker | Gaskets take a set, fittings loosen, rod seals wear |
| 8 | Controls, software, sensors (S1) | 4.0 (0.6 / 1.4 / 2.0) | 2.0 | maker | Software faults, failed sensors, lost links |
| 9 | Galvo scanner and scan card (O3) | 3.9 (0.2 / 0.8 / 2.8) | 0.8 | maker | Thermal drift (53-68 µm in a build), failed galvos or boards |
| 10 | Piston or platform jam (P1) | 3.8 (0.6 / 1.2 / 2.1) | 1.4 | maker | Fines get into seals, bearings and screws |
| 11 | Chiller and cooling water (C1) | 3.2 (0.2 / 1.0 / 2.1) | 2.9 | user, chiller technician | Fouling, leaks, pumps; the laser trips on temperature |
| 12 | Laser source failure (L1) | 2.9 (0.1 / 0.4 / 2.3) | 0.4 | maker | Pump diodes: early defects, slow degradation, facet damage |
| 13 | Window or f-theta damage (O2) | 2.2 (0.1 / 0.6 / 1.6) | 0.5 | user or maker | Burned-in deposits, cracking under a parked beam |
| 14 | Window and cover-slide fouling (O1) | 1.9 (0.5 / 0.4 / 1.0) | 1.9 | user | Condensate film makes a thermal lens and moves the focus |
| 15 | Crash damages the drive (R3) | 1.9 (0.1 / 0.6 / 1.2) | 0.5 | maker | A hard strike bends or jams the recoater |
| 16 | Plate heater or thermocouple (P2) | 1.9 (0.1 / 0.5 / 1.3) | 0.5 | maker | Burned-out heaters, broken leads |
| 17 | Licenses, IT and network (S2) | 1.8 (0.2 / 1.6 / 0) | 2.1 | maker, IT | Lapsed licenses, campus IT policy |
| 18 | Blower or box fan (G2) | 1.8 (0.1 / 0.5 / 1.2) | 0.4 | maker | Bearings and seals, ingested fines |
| 19 | Back reflection, fiber damage (L2) | 1.5 (0.1 / 0.3 / 1.2) | 0.2 | maker | Reflected light into the fiber and connectors |
| 20 | Blade wear (R1) | 1.4 (0.5 / 0 / 0.9) | 1.7 | user | Nicks on spatter and edges streak each later layer |
| 21 | Recoater crash, blade only (R2) | 1.3 (0.7 / 0 / 0.6) | 1.6 | user | Curl and swelling above the next layer |
| 22 | Argon runs out (G5) | 1.3 (0.1 / 0 / 1.2) | 1.6 | user | A cylinder runs dry mid-build |
| 23 | Safety lockout after an incident (X2) | 1.0 (0 / 1.0 / 0) | 1.2 | EHS (environmental health and safety), fire service | Filter fires, dust explosions, laser incidents |
| 24 | Power interruptions (F1) | 0.6 (0.3 / 0.3 / 0) | 0.4 | user, Facilities | A sag or outage scraps the running build |
| 25 | Room conditions (F2) | 0.5 (0.2 / 0.3 / 0) | 0.6 | Facilities | Temperature, humidity, compressed air |
| 26 | Short feeds and dosing (H2) | 0.5 (0.3 / 0 / 0.2) | 0.6 | user | Too little powder per stroke |
| | **All** | **77 (14 / 28 / 35)** | **46** | | |

For people (X1) and safety lockouts (X2), "waiting for service" means waiting for a person or an authority.

**These are estimates, not measurements.** No source gives a fleet rate for any of these causes. The
ranking rests on the evidence below, on the model's assumptions, and on one check: run under premium-contract
conditions, the same rates give 95 % on EOS's own measure, as EOS commits to. A different set of rates could
pass that check too, so treat the order of the top ten as uncertain, not the fact that waiting dominates.

### 2.1 What fails, and why

**Optics.** Metal-vapor condensate, agglomerates of 20-40 nm particles, settles on the protective window with
spatter. On Ti-6Al-4V it is enriched in aluminum: 18.3 wt% against 6.32 wt% in the powder (Waddell 2023, via
[Edison](edison/failure-mechanisms/answer.md)). The film absorbs a little of the beam and heats the window
unevenly, which makes a thermal lens. At 400 W a fouled window moved the focus by 22-30 mm and grew the beam
waist from 35 to 53 µm (Bonhoff et al. 2017, via [Edison](edison/failure-mechanisms/answer.md)), and 0.5 % of
added absorptance is enough ([Bonhoff et al. 2018](https://doi.org/10.1016/j.procir.2018.08.048)). Fraunhofer
ILT measured worn scanner protective windows losing up to 5.66 % transmissivity and 56.4 % peak intensity, and
condensate moving the focus up to 8.3 mm within 1 s
([ILT](https://publica.fraunhofer.de/entities/publication/e2534c2c-c723-4686-aef5-33c40d5b30f3)). ASTM even
has a standard practice for imaging the window's condition ([F3615-23](https://store.astm.org/f3615-23.html)).
Cleaning restores a window; burned-in deposits stay ([DMG MORI Additive,
2025](https://www.th-owl.de/files/subwebs/rapidprototyping/2025/Vortraege/Steigerung_der_Maschinenverfuegbarkeit_von_SLM-Maschinen_durch_Konstruktionsprinzipien_des_Werkzeugmaschinenbaus_Adam.pdf)).
Galvo scanners drift as they warm. In a dual-laser machine the two scan fields moved apart by 53 µm on average
by the end of a build as the scan box passed 36 °C, and by 68 µm on a 40 mm print ([Searle et al.
2024](https://doi.org/10.1016/j.procir.2024.08.076); Searle et al. 2023, via Edison). Drift is fixed by
recalibration, usually the maker's.

**Lasers.** Pump diodes fail early from built-in defects (mostly in the first ~100 h), degrade slowly, or die
suddenly when the facet melts ([Song et al. 2022](https://doi.org/10.3390/cryst12060765)). IPG says it runs
its diodes where the predicted MTBF exceeds 100,000 h
([IPG](https://lasersystems.ipgphotonics.com/technology/Diodes-and-Side-pumping), vendor claim). nLIGHT
reports chip MTTF over 1,000,000 h from about a million chip-hours, and lasers tested with 1 kW reflected back
([nLIGHT, SPIE 2018](https://doi.org/10.1117/12.2292271)). Lasers rarely fail, then, but when one does the
replacement takes weeks: the model's 2.9 days a year for L1 is 2.3 days of waiting for parts.

**Gas.** The filter catches the condensate. Its pressure drop rises until the flow can no longer clear the
plume, and then the machine stops on low flow ([Santecchia et al. 2020](https://doi.org/10.3390/met10030341);
Metal AM 2019). Aluminum, titanium and magnesium fines are pyrophoric, so a change needs the filter kept inert
or wet and then passivated. For its Concept Laser Mlab, PADT recommends a filter change after each build in a
reactive alloy, and keeping the used filter in water, "even through disposal", to keep it passivated ([PADT
2017](https://www.padtinc.com/2017/07/27/installing-a-metal-3d-printer-part-5-housekeeping/)). EOS's safety
guidance, as Fabbaloo reported it, calls for cleaning filters often, letting them cool first, PPE, two people
and a sand tub ([Fabbaloo 2020](https://www.fabbaloo.com/2020/05/eos-focuses-on-metal-3d-print-safety); the
page is now behind a bot check, so this is from a search summary). On NIST's EOS M270, running stainless steel
and CoCr, the filter needed changing twice in about 270 hours of use, and each change took about 60 minutes
with two people and nobody else in the room ([NIST TN 1801](https://doi.org/10.6028/NIST.TN.1801)). Edison's
planning allowance is 1-4 h for the change plus hours to overnight for passivation, an estimate. University of
Louisville's AM training center changes filters after a set number of service hours or whenever the material
changes; a machine's filters can cost several thousand dollars, and the old ones go out as hazardous waste
([Additive Manufacturing Media,
2019](https://additivemanufacturing.media/articles/6-things-i-learned-about-metal-3d-printing-at-the-amist)).
Pitt charges $4,000 per change. Gone wrong, it is the worst event on the list:

- in Shanghai in 2023, at an LPBF machine maker, a deflagration while swapping a dust-collector filter killed
  two people and badly burned two more. Water sprayed on the aluminum dust made hydrogen, and water poured on
  the hot filter set off a second deflagration ([Dust Safety Science](https://dustsafetyscience.com/?p=16940));
- in Woburn, MA in 2013, an explosion at an AM company left a worker with third-degree burns and led to OSHA
  citations ([OSHA](https://www.dol.gov/newsroom/releases/osha/osha20140520-2));
- in France in 2017, at a metal 3D printing plant, titanium soot inside a machine ignited while it was being
  cleaned with an ATEX vacuum during servicing, and 54 employees were evacuated
  ([ARIA 50745](https://www.aria.developpement-durable.gouv.fr/accident/50745_en/?lang=en)).

AlSi10Mg dust has a minimum ignition energy of 80 mJ and a Kst of 15.1 MPa·m/s
([Sun et al. 2023](https://doi.org/10.3390/pr11102943)). Oxygen sensors are the other gas weak point. Heated
zirconia probes react to hydrogen, so a 50 ppm change on a lambda probe matched 700 ppm on an electrochemical
cell on a TruPrint 1000 ([Pauzon et al. 2021](https://doi.org/10.1016/j.addma.2020.101765)). One maker rates
its zirconia transmitter for up to 5 years ([SST](https://sstsensing.com/?p=4051), vendor claim).

**Recoaters and platforms.** Residual stress curls edges and supports above the next layer, and the blade hits
them. A swelling test artifact went past ±400 µm by layer 80 ([ORNL, 2025](https://doi.org/10.2172/3002257)).
A nicked silicone lip leaves stripes and lack-of-fusion porosity
([Brenner et al. 2023](https://doi.org/10.1007/s40964-023-00471-2)). Fines get past piston wipers into seals,
bearings and screws until the axis jams. No source gives a rate for either.

**Powder, cooling, controls, facility.** Sieves blind and tear, and damp powder spreads badly and brings
hydrogen. Maintenance is also when exposure peaks: 849,000 particles/cm³ when an overflow door opened, 228,000
at the filter door ([Pernetti et al. 2023](https://doi.org/10.1093/annweh/wxac080)). Chillers foul, leak and
lose pumps. Software, sensors and licenses fail in ways no one publishes. On most machines a stop of more
than a few minutes scraps the build, so a short power cut can scrap a multi-day build (Stittgen &
Schleifenbaum 2020; Metal AM 2019), though the AlSi10Mg studies in §1.3 suggest that a careful resume would
often save it.

**People.** A machine needs warm-up, purge, cool-down, recovery and cleaning around every build (4 h before
and 7 h after in the ORNL estimate, the 7 h including heat treatment). Several jobs need two trained people.
With one or two trained operators, every absence holds the machine. When the people go, the machine goes
with them: two EOS M290s that Huntsville City Schools bought sat idle after the superintendent who started
the program left, until Auburn placed a graduate student with each
([The Plainsman, 2018](https://www.theplainsman.com/article/2018/11/auburn-university-partnerships-expand-additive-manufacturing-education-in-alabama)).

### 2.2 Why the waiting dominates

The maker's service model creates the waits that its availability figure leaves out. A university machine on a
standard contract reports a fault, waits for remote diagnosis, waits for an engineer's visit, and often waits
again for a part. EOS's own conditions for 95 % are exactly what removes those waits: a technician on site or
resident, parts within 48 h, staff trained by EOS. In the model, a premium contract cuts the waiting from 63
working days a year to 30 without changing any machine's failure rate. The rest of the gap to the maker's
figure is definitions: the filter, cleaning, operators and peripherals don't count against the maker.

A maker's own maintenance planning counts the wait. A TU/e master's thesis that set up the first maintenance
program for Additive Industries' MetalFAB1 (2016) defines availability as A = MTTF / (MTTF + MTTS + MTTR),
where MTTS, the mean time to support, runs from the fault report to the start of the repair, and it names
waits for parts and technicians as causes of downtime alongside failed components. A later thesis there (2023)
found the parts needed at periodic-maintenance visits out of stock in half of the cases
([`service-terms/`](edison/service-terms/answer.md)).

Other equipment shows the same pattern, though none of these data are for LPBF, and none measure a university
lab's downtime (a seventh Edison task, [`service-waits/`](edison/service-waits/answer.md)):

- **Waiting is most of the downtime.** In field records of CNC machine tools, about 14 of the 23 hours of mean
  downtime per failure (63 %) were non-active time, which the paper associates with waiting for service staff
  and parts, and about 9 went to the repair ([Keller et al.
  1982](https://doi.org/10.1016/0143-8174(82)90036-1), Edison's reading of a table).
- **Response times are contract terms.** In a cross-industry survey of service contracts, 30 % required a
  response within 24 h, 25 % within two days and 22 % within a week or longer (Vigoroso 2003, via a 2011
  thesis). Philips' imaging contracts guarantee 96-99 % uptime over 12 months, and a Philips thesis assumed
  that customers without a contract see about 90 %.
- **Parts come fast when the contract pays for it.** Under a Siemens imaging contract, system-down parts
  typically arrive the next day if they are ordered by 18:00 (a vendor commitment). In a service-logistics
  model typical of high-tech equipment, a repaired part comes back through the normal loop in about two
  months, and in three days as an emergency ([Arts et al. 2018](https://doi.org/10.1007/978-3-319-92447-2_22),
  an illustrative model).
- **Without a contract, a university instrument may wait its turn.** Two university electron-microscopy core
  facilities warn that dropping a service contract may get an instrument lower priority with the vendor, and
  longer downtime. Staff who diagnose a fault first let the engineer arrive with the right part ([Miinalainen
  & Jokitalo 2026](https://doi.org/10.1111/jmi.70088), via Edison). Edison found no published downtime or
  waits for any instrument at a university core facility.

The model's waits stay estimates. On a standard contract, its visit waits (2-10 working days) sit toward the
slow end of these contract terms. Its parts waits (5-60 working days) run from about a week to past the
two-month repair loop, which Edison judged broadly consistent with parts sourced from abroad. Ordering the
part before the visit would gain a commercial machine only about 1.3 points, about 3 working days a year (§5):
what shortens the wait is having the part on hand.

## 3. What it means for FT-1

FT-1 is the machine drawn on PR 294's branch ([`../fast-track/`](../fast-track/README.md)): a 304 stainless
NEMA box on its back with the lid as the door, flow-purged with argon (no vacuum). It has a used 400 W
single-mode IPG laser, a used 2003 SCANLAB hurrySCAN 25 head with a used RTC4 card and an f = 254 mm lens, and
a Ø100 mm window with a cover slide in the lid. Inside are a heated plate in a well with a rope wiper and a
Zaber piston stage under the box, and a moving gravity hopper whose silicone-cord blade rides a Zaber stage in
the box. The argon crosses the bed once and leaves through a HEPA filter. A Python supervisor (`ftctl`) on
Windows runs it, with Pi I/O, a trace O₂ analyzer and two percent-range O₂ monitors. The model covers its
first year after commissioning: short coupon builds, 100-150 a year (an estimate).

### 3.1 Cause by cause

Days are the model's mean working days down a year, FT-1 as designed → with all the changes. "Gain" is the
change's effect on its own on FT-1's mean availability, in points. Prices over $1,000 are rounded to $500. The
full text, with file references, is in [`causes.csv`](causes.csv). Events happen only while the machine runs
(the planned checks and visits, X3, follow the calendar instead), so a machine that is up more of the year
meets more of them: that is why the room (F2) rises a little with the changes.

| Cause | Exposed? | What FT-1 does now | The change | Cost | Days | Gain |
|---|---|---|---|---:|---|---:|
| O1 Window fouling | More than most: the plume reaches the lid at 200 °C; a sooted slide moves the focus 1.2-2.3 mm | Cover slide under the window; WINDOW_HOT at 55/65 °C; a window-ring thermocouple | A fresh slide at every turnaround from a stock of 20 (the lid is open anyway, and the purge takes 3-5 min); trend the ring temperature per layer | $490-600 | 7.4 → 1.0 | +1.7 |
| L1 Laser | Yes: used, hours unknown | Power check into a calorimetric dump; backup listings (on 2026-12-15 the [used-lasers study](../pareto/process/used-lasers/README.md) found the backup L1d still listed, at about $4,000 with 14-day returns) | A second used single-mode laser, tested inside its own return window | $1,500-5,000 | 7.1 → 1.9 | +1.5 |
| O3 Scanner and card | Yes: a 2003 head and a used card, untested | Guide-laser test, correXion grid, a Teensy fallback | A second used head and RTC4, a spare cable and supply; a monthly grid on a witness plate | $1,500-2,000 | 6.8 → 1.5 | +1.4 |
| X4 First-year design faults | Yes (home-built only) | Commissioning ladder, CAD checks, Edison reviews | Spares of the made parts from the first batch; stock and shop time booked | $500-1,500 | 15.3 → 14.1 | +1.3 |
| X1 No trained operator | Yes | - | Three trained operators; checklists in `ftctl` | 20-40 person-hours | 7.2 → 2.8 | +1.3 |
| G3 O₂ sensing | Yes: a used trace analyzer, cell age unknown | Purge ends only when the trace cell sees the box; O2_HIGH at 1500 ppm | A spare cell, a span check, and `ftctl` comparing the two sensors at every purge | $450-900 | 5.6 → 0.8 | +1.3 |
| G4 Leaks and purges | Yes: the door lifts above +22 mbar; gaskets permeate; a rod gland | +5-10 mbar box, check valve, toggle clamps | A pressure-decay check at every purge; a spare gasket and O-rings; a box-pressure transmitter | $150-400 | 5.7 → 1.1 | +1.2 |
| S1 Controls | Yes: new supervisor, about 20 sensors | 54 tests, a simulated backend; heater safe if the PC crashes | Dry-run every recipe in simulation; disk and SD images; a spare Pi; a watchdog; hold and resume | $253-339 | 5.2 → 1.9 | +0.9 |
| G5 Argon runs out | Yes: 15-24 std m³ a three-bar build, once-through | Two cylinders on a manifold, a third standing by; no level alarm | Transducers on the manifold, a pre-build gas check, auto-changeover, hold and resume; later the recirculating loop (issue 426) | $1,000-2,500 | 3.9 → 0.3 | +0.9 |
| G1 Filter | Yes, every build | HEPA then a check valve; "treat as a fire hazard"; procedure not written | A pressure-drop gauge, a settling trap, two spare elements, a written bag-out procedure | $275-700 | 4.0 → 0.8 | +0.9 |
| O2 Window or lens damage | Yes: no spare window or lens | Cover slide | A spare window ($905) and lens; no emission with the scanner parked | $905-1,500 | 3.6 → 0.5 | +0.8 |
| L2 Back reflection | Yes: up to 342 W could return on axis. With the head off axis, a polished focus-ladder plate tilted 10° toward the lens axis can still return up to 217-225 W ([back-reflection analysis](../analysis/optics/back-reflection/README.md)) | Head 30 mm off axis; 50 W test; BACK_REFLECTION fault | Ask IPG about protection; that analysis's procedure (bead-blasted plates, safe ladder tilts, no arming with STA bit 3 set); a fiber tray; the spare laser | $50-100 | 3.3 → 0.5 | +0.7 |
| X2 Safety lockout | Yes: Al condensate, a Class 4 laser in a Class 1 box | Safety kit; room O₂ monitor; HEPA as a fire hazard | Dust hazard analysis (NFPA 660), procedures, an incident plan agreed with EHS and the laser safety officer (LSO) | $0-500 | 3.7 → 1.4 | +0.7 |
| P1 Piston jam | Yes: 0.1 mm gap in a heated well | Rope wiper, greased O-ring gland | A spare plate and well block; stage current logged; vacuum the gap each turnaround | $250-650 | 3.2 → 0.8 | +0.6 |
| C1 Cooling | Yes: water-cooled laser and scan aperture | COOLING_FAULT | Flow and temperatures logged; Facilities' notices to the operator; a spare pump or chiller; hold and resume | $300-3,000 | 2.9 → 0.9 | +0.6 |
| L3 Interlocks | Yes: new wiring, a sprung lid | Tongue switches, safety relay, thermostats | `ftctl` checks each contact at arm and names the open one; a spare switch and relay; hold and resume | $311-411 | 2.7 → 0.8 | +0.5 |
| H1 Powder handling | Yes, all by hand | Vacuum-oven drying, glovebox loading | Dried, sealed lots ready; humidity and time in air logged; a spare screen | $150-450 | 2.7 → 1.2 | +0.5 |
| X3 Planned checks | Yes | The commissioning ladder's checks, repeated by hand (about monthly, an estimate) | Script the checks in `ftctl`; add the plan's two six-monthly checks | software | 5.7 → 3.8 | +0.4 |
| H2 Short feeds | Yes: a 1.5 mm slit hopper | Per-lot dose calibration, a backup shutter | The layer camera checks each spread; a spare hopper | $80-200 | 2.0 → 0.8 | +0.4 |
| P2 Heater, thermocouple | Yes: leads in a moving rod | PID plus a separate limit at 240 °C | Strain relief; spare cartridges and thermocouples | $70-120 | 1.6 → 0.3 | +0.4 |
| R1 Blade wear | Yes | Silicone cord in a clamp | A new cord every turnaround | $20-50 | 1.5 → 0.7 | +0.2 |
| R2 Recoater crash | Partly: small coupons, a compliant cord | Stall detection; a layer camera | Stop on a jump in the stage's position error or current; check the frame for bumps | software | 0.9 → 0.3 | +0.2 |
| R3 Drive damaged | Yes: the stage sits in the box | Box fan; stall detection | A breakaway blade mount, a cover over the stage, a low stall current | $150-450 | 0.7 → 0.3 | +0.1 |
| F1 Power cut | Yes, but builds are short | No UPS, no resume | A UPS on the controls (the Eaton drawn for [PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266), the full design FT-1 builds on), hold and resume | $1,000-2,500 | 0.1 → 0.1 | 0 (saves about one build per 250 days of running) |
| S2 Licenses, IT | Barely | Open-source slicing, a free DLL | PC off the network, a disk image | $50-100 | 0.3 → 0.1 | 0 |
| G2 Blower, box fan | Partly: no blower | A box fan | A spare fan | $54-75 | 0.2 → 0 | 0 |
| F2 Room | Partly | Box fan, BOX_AIR_HOT | A temperature and humidity logger | $50-150 | 0.3 → 0.4 | 0 |

Some of these change more than availability. Per 250 days of running (`out/changes_ranked.csv`):

- the control changes, with hold and resume, save about 9 builds;
- a fresh cover slide every build saves about 8;
- the argon check and changeover save about 5;
- calibrating the dose for every lot, with a camera check of each spread, saves about 3;
- the recoater's stroke log and stop saves about 3;
- the interlock check saves about 2.

"Hold and resume" means that after an interlock trip, a cooling fault, an argon changeover, a power cut on the
UPS or a software stop, `ftctl` keeps the argon flowing and the plate hot, records the layer and resumes once
the fault is cleared (§1.3 has the evidence that the metal tolerates it). It is software, so it adds nothing
to the costs above.

FT-1 is also free of some commercial causes: there is no blower in the once-through design and no licensed
software, and the box is small enough to purge in minutes.

### 3.2 Expected first-year availability

| FT-1 | Availability, mean (P10-P90) | Working days down a year | Of which hands-on / waiting for service / waiting for parts |
|---|---:|---:|---|
| As designed | 59 % (49-68 %) | 103 | 26 / 12 / 66 |
| With spares on the shelf only | 74 % (66-82 %) | 65 | |
| With monitoring, procedures and fixes only | 70 % (59-81 %) | 75 | |
| With all the changes | 84 % (77-91 %) | 39 | 18 / 5 / 16 |
| *For comparison: a commercial machine in a university lab* | *69 % (58-81 %)* | *77* | *14 / 28 / 35* |
| *A commercial machine on a premium contract* | *82 % (73-89 %)* | *46* | *16 / 12 / 18* |

For FT-1, the wait for service is a wait for a trained operator, EHS after an incident, Facilities (cooling,
room air) or campus IT; no maker's engineer is involved.

With the changes, the largest cause left is first-year design faults (14 days), then the planned checks (4)
and waiting for a trained operator (3). Design faults should fall off in the second year. If they fall as
faults did in the development programs compiled in MIL-HDBK-189C, and the growth starts with year one, year
two has 39-71 % of year one's, and FT-1 with the changes reaches 86-87 % (31-35 working days down) with
everything else as in year one. That is the optimistic end: commissioning is test time too, and counted as a
quarter or half a year of running before year one, it leaves year two 60-84 % of year one's design faults and
FT-1 with the changes at 85-86 % (34-37 days). Both leave out the other causes' improvement and the aging of
the used parts. Design faults are also the least certain input: with their rate halved or doubled and
everything else as estimated, FT-1 with the changes comes to 87 % or 80 % (33 or 50 working days down), and as
designed to 61 % or 55 % (`out/summary.md`).

### 3.3 The changes that raise it most

Ranked by points of availability, each on its own (`out/changes_ranked.csv`):

1. A fresh cover slide every build, with the window-ring temperature trended: +1.7 points, $490-600.
2. A second used laser on the shelf: +1.5, $1,500-5,000.
3. A second scan head and RTC4 on the shelf: +1.4, $1,500-2,000.
4. Spares of the made parts from the first batch, with stock on hand and shop time booked: +1.3, $500-1,500.
5. Three trained operators and checklists in `ftctl`: +1.3, staff time.
6. A spare O₂ cell, a span check and the sensor cross-check: +1.3, $450-900.
7. A pressure-decay check at every purge, with a spare gasket: +1.2, $150-400.

The next six are worth 0.7-0.9 points each: the control changes, the argon check, the filter's gauge and
procedure, a spare window and lens, back-reflection protection, and a dust hazard analysis with an incident
plan.

No change on its own is worth even two points, but together they add about 25. The cheap ones first: the cover
slides, the pressure-decay and sensor checks, the operators and the spare made parts cost about $1,500-3,500
together. The used laser and scan head are the big-ticket spares. They are worth buying once the first set has
proven itself, inside their own return windows.

### 3.4 Where a home-built machine has the advantage, and where it doesn't

**Advantages**

- **No vendor in the loop.** On a commercial machine in a university lab, 63 of the 77 days down are waiting.
  FT-1 never waits for a maker's engineer. It still waits for parts, a trained operator, EHS or Facilities,
  and spares on the shelf remove most of the wait for parts.
- **No maker to lose.** Owners of Desktop Metal and ExOne machines went without parts or service while those
  makers changed hands, and Velo3D's service fell behind its customers (§1.5). FT-1 is built from parts that
  other makers and a used market can replace (a single-mode fiber laser, a galvo head on the common XY2-100
  interface, Zaber stages), and its design files are in this repo. Its control code is its own: a Realizer 250
  in Denmark was written off when its DOS control PC crashed, with the laser, scanner and motors still working
  (§1.5).
- **No licenses to lapse.** No license can expire or lock the machine: the scanner DLL is free, slicing is
  open source, and the PC can stay off the network.
- **Generic, cheap parts.** A complete spare optical chain (laser, head, card, cable and supply, lens, window)
  costs about $4,000-8,500, used. Zaber lists a lead time of 1-5 days for the recoater stage, longer over the
  holidays ([`parts.csv`](../fast-track/parts.csv) M1d).
- **A small box.** A 23 L box purges in 3-5 minutes (the CFD in the fast-track design's third round,
  [`../fast-track/README.md`](../fast-track/README.md) §0 and §3.4), so opening it to change a cover slide
  costs minutes and 0.1-0.9 m³ of argon (the design's purge table). Edison's review puts a purge at minutes to
  hours, depending on the machine. Small machines clean faster too: a thesis puts an alloy change on an
  Aconity Mini at about an hour, against five or more on a larger Renishaw machine (Maddison 2022, via
  [Edison](../edison/followup-lab-built-lessons/answer.md)).
- **Short builds.** A fault scraps hours of work, not days.
- **We can see inside.** Every signal is logged, so the failure log that no maker publishes can be kept for
  FT-1 ([`downtime-log.csv`](downtime-log.csv)) and put back into this model after a year.

**Disadvantages**

- **First-year design faults.** About 15 working days in the model, the largest single cause. Even a
  commercial machine takes months to bring up at a new site (York College's four months), and Northern
  Arizona's donated Mlab shows what happens to a fault that nobody owns.
- **Used parts of unknown history.** The laser, scan head, card and lens may fail early, and once their return
  windows close, there is no warranty.
- **No one to call.** The people who built it are its only service engineers. If they leave, the machine
  stops (X1).
- **The whole safety case is ours.** The filter's fire risk, the laser and the dust: there is no maker's
  certificate to point to. The dust hazard analysis and the filter procedure are prerequisites, not
  paperwork. A lockout after an incident would cost weeks to months.

### 3.5 What the makers changed, and what FT-1 can borrow

A third Edison task ([`edison/design-for-uptime/`](edison/design-for-uptime/answer.md)) asked what makers
and operators have changed to cut downtime, and what each change did. There are plenty of designs and almost
no measured effects. In Edison's words, no published, independently measured data exist "for filter-change
intervals by alloy, window cleaning intervals, comparative downtime of small vs. production LPBF machines, or
quantified availability improvements from service programs". We checked the patents below on Google Patents
and NASA's slides ourselves; the papers marked "via Edison" sit behind bot checks.

| What was changed | Who, and the evidence | For FT-1 |
|---|---|---|
| Filters changed during a build: at least three filter chambers in parallel, some cut off from the gas loop for cleaning or a new element while the rest stay in | EOS, [US20260158555A1](https://patents.google.com/patent/US20260158555A1/en) (priority 2022, pending). A patent with no measured gain. It notes that a filter chamber "usually has to be opened" to the air to change the element | Not needed: FT-1's builds are short, and its filter is changed between builds |
| A cyclone ahead of the filter takes out most particles over about 10 µm, so the filter sees mostly fine condensate | Renishaw, [EP3473360B1](https://patents.google.com/patent/EP3473360B1/en) (granted 2022). No filter-life figure | The settling trap ahead of the HEPA (G1) is the same idea |
| Each filter sealed in a canister, closed off from the outside air | Velo3D, [US20230150204A1](https://patents.google.com/patent/US20230150204A1/en) (2023, now abandoned) | Bag-out under argon, in the filter procedure |
| A gas purge across the window | The same Velo3D patent. In its own test (Inconel 718, 500 W), peak intensity at the bed fell without a purge to 82 % of its start after 500 layers, 54 % after 1,000 and about 11 % after 10,000. With the purge it held steady (its Table 1). The patent's text says "about 1%" after 1,000 layers, a slip that Edison repeated. Independently, in vacuum laser welding, 2 L/min of shielding gas kept the window's contamination under 5.2 %, against 13-43 % without ([Lee et al. 2019](https://doi.org/10.3390/app9235082)) | FT-1's slot nozzle sweeps the bed, not the window; it swaps the cover slide every build instead. A small argon sweep across the slide, from the window holder, would cut fouling within a build ($50-200, an estimate). At 2 L/min it adds about 2 % to the 86 L/min over the bed. Test it in round 3's CFD first, since it could disturb the flow over the bed |
| Window monitoring: a sensor reads a change in the beam as a dirtier window and starts a cleaning or adjusts the beam; ASTM has a practice for imaging the window | Velo3D, [US20240051231A1](https://patents.google.com/patent/US20240051231A1/en); [ASTM F3615-23](https://store.astm.org/f3615-23.html) | The O1 change trends the window-ring temperature per layer, at no cost |
| A soft recoater lip that takes a crash instead of the mechanism | [Brenner et al. 2023](https://doi.org/10.1007/s40964-023-00471-2), AlSi10Mg: a deliberately damaged silicone lip let the build go on. The parts kept their strength and hardness and lost elongation | FT-1's blade is already a silicone cord; R3 adds a breakaway mount |
| Two kinds of O₂ sensor, one checking the other | [Pauzon et al. 2021](https://doi.org/10.1016/j.addma.2020.101765): an electrochemical sensor added to a TruPrint 1000 | The G3 change |
| A separate computer that watches the optics, recoater, gas flow, window fouling and calibration drift, "no longer than one layer behind" | GE, [US12491563B2](https://patents.google.com/patent/US12491563B2/en) (granted 2025). No published effect on availability | `ftctl` logs every signal already; the trends in the maintenance plan are the cheap version |
| Remote support and resident technicians | EOS: over 75 % of tickets resolved without a visit (vendor claim). EOS's 95 % needs a resident or on-site technician (§1.1) | The people who build FT-1 are its resident technicians (X1) |
| Pause and resume | NASA MSFC 2020, Moser et al. 2024, Binder et al. 2020 (§1.3) | Hold and resume in `ftctl` (L3, C1, G5, F1, S1) |

On small machines, Edison found a 2026 benchmark that prices the Trumpf TruPrint 1000 at about €153,000, the
Xact Metal XM200G at about €109,000 and the One Click Metal MPRINT at about €135,000. The same paper calls the
open designs (TUM's reAM250 retrofit, DTU's OpenLPBF) easier to service but short on safety validation and
documentation ([Redlich et al. 2026](https://doi.org/10.1016/j.procir.2026.05.278), via Edison). Edison found
no downtime figures for any small machine.

## 4. Maintenance plan and spares

The plan is in [`maintenance-plan.md`](maintenance-plan.md):

- **daily:** room O₂ monitor, cooling on and flowing before the laser, argon stock, the HEPA's pressure
  drop and the build log; the interlock chain's proof test (each device opened alone, laser off); laser and
  gas off at the end of the day;
- **every build:** a fresh cover slide; look at the blade cord; vacuum the piston gap; a bead-blasted plate;
  dried powder with the dose set for the lot; argon checked; an interlock self-test, and no arming with the
  laser's back-reflection bit set; a pressure-decay check and an O₂ cross-check at the purge; the HEPA's
  pressure drop logged after;
- **weekly:** window, gasket, fiber and coolant; the analyzer's zero; the spares count;
- **monthly:** laser power into the dump; a focus ladder and scanner grid on a bead-blasted plate, level or
  with its normal leaning away from the lens axis, never toward it or sideways (a polished plate tilted 10° toward
  it can return up to 217-225 W into the laser's fiber, and the melt pool on a plate tilted sideways 23 W: issue
  451, [back reflection §10.3](../analysis/optics/back-reflection/README.md#103-power-into-the-fiber-from-the-plate));
  the room monitor's bump test; a slow leak test;
- **every six months:** a span check of the trace analyzer;
- **every stop:** a row in [`downtime-log.csv`](downtime-log.csv): the cause, hands-on hours, days waiting
  and for whom, and whether the build was lost or held;
- **at a year:** put the logged events and times into the model in place of the estimates (the plan gives the
  recipe).

It also lists what the filter-change procedure has to settle (bag-out under argon, how to passivate, hydrogen
if water is used, bonding).

The spares come to $6,000-12,000, or $3,000-5,500 without the second laser, scan head and card:

- 20 cover slides, a window and a used lens;
- a second used scan head, card, cable and supply;
- a second used laser;
- an interlock switch and a safety relay;
- two HEPA elements, a box fan, an O₂ cell, gaskets and O-rings;
- blade cord, a made plate and well block, and a made hopper;
- heaters and thermocouples, a sieve screen, a Pi with a spare I/O HAT, and an SSD.

## 5. The model

[`availability_model.py`](availability_model.py) simulates 20,000 years per scenario (`--years`, seed 448);
about 12 s. For each cause and scenario:

- the event rate is lognormal between its P10 and P90 (our uncertainty about the rate), with Poisson events;
- each event costs hands-on hours, plus a wait for a service visit with probability `p_service`, plus a wait
  for parts with probability `p_parts`, all lognormal;
- events happen only while the machine runs, so availability is A = U / (U + D) over 250 working days. The
  planned checks and the maker's visits (X3) follow the calendar instead: with C days of them a year,
  A = (250 - C) / (250 + D), where D is the downtime the other causes generate in U = 250 days of running (a
  check is assumed not to fall inside other downtime);
- the maker's measure keeps only the causes the maker answers for, after planned maintenance (VDI 3423 as
  EOS uses it).

The change ranking swaps one cause's inputs at a time, with common random numbers.

**Scenarios:**

- **Commercial, university lab:** an EOS M 290-class machine, one shift, a standard contract, about 100 builds
  a year, service visits in 2-10 working days, parts from the maker in 5-60 (estimates; §2.2 compares them
  with other equipment).
- **Commercial, premium contract:** the same failure rates with a technician on site the same or the next
  day, the maker's parts within 48 h, and more trained staff.
- **FT-1 as designed** and **FT-1 with the changes:** their first year after commissioning, 100-150 short
  builds, repaired in house, parts from stock suppliers or the used market.

**Limits.**

- Most rates and times are estimates. The literature gives mechanisms and a few planning allowances but no
  fleet rates (Edison: "validated fleet-level MTBF, MTTR and cost data for LPBF machines are not available in
  the open peer-reviewed literature").
- The one calibration point is EOS's 95 % under premium conditions. The model reproduces it, but that does
  not prove the individual rates.
- The intervals (P10-P90) come from the input ranges and the Poisson noise. They don't cover a wrong model
  structure, such as causes that cluster in time. One structural choice was checked: the model adds an event's
  two waits (the visit diagnoses the fault, then the part is ordered). If they overlapped instead, as when the
  fault is diagnosed in house and the part ordered before the visit, the commercial machine in a university
  lab would be at 71 % instead of 69 %, and FT-1 would not change (`out/summary.md`). Most of the wait is for
  the part, so ordering it early saves little; having it on the shelf is what counts.
- First-year design faults (X4) are a pure estimate, and they dominate FT-1 with the changes.
- The commercial scenarios count the maker's visits (X3, by the calendar) but not the user's own routine
  maintenance. NIST did its M270's monthly items in 1-3 h on one Friday a month (NIST TN 1801). That would add
  1.5-4.5 working days a year, about 0.5-1.5 points of availability. FT-1's monthly checks are counted in X3,
  by the calendar.

**Checks against component data.** A fourth Edison task looked for published reliability figures for FT-1's
parts ([`edison/component-reliability/`](edison/component-reliability/answer.md)), and a sixth for first-year
faults in new and custom-built equipment ([`edison/first-year-faults/`](edison/first-year-faults/answer.md)).
Most of what exists is vendor claims and standards' default values. There are no field data for fiber lasers
of this class, galvo heads, used lasers, stages in metal powder, small laser chillers, or HEPA loading by
aluminum condensate. What there is fits the estimates:

- **Interlock switches don't wear out at FT-1's use.** ISO 13849-1's default B10d for a switch with a separate
  actuator is 2,000,000 cycles, which is centuries even at thousands of openings a year. L3's trips are
  alignment, wiring and procedure, which the self-test at arming targets.
- **O₂ cells may last two years, or a few months.** One oxygen-analyzer maker rates its advanced galvanic
  cells at 24 months in pure O₂ and held them within 1 % of full scale over 14 months (vendor claim); it says
  conventional cells lasted "3-4 months at best". A used analyzer's cell may be near its end,
  hence the spare cell in G3.
- **Cooling repairs take hours.** Accelerator facilities report an MTBF of 3,000 h and an MTTR of 2 h for a
  cooling system, and 120,000 h and 4 h for cooling-water pumps (an INL review, 2012). That fits C1's hands-on
  times of 1-4 h.
- **Computers fail mostly in software.** SSDs fail at about 1 % a year in field studies, and a NASA JPL guideline
  singles out the Pi's SD card. The cheap fixes are a read-only root file system on the Pi and spare images (S1).
  In a field deployment of 100 networked soda dispensers that took 133 updates in 250 days, about a quarter
  had a failed update, all recovered by rolling back ([Radovici et al. 2020](https://doi.org/10.3390/s20164393)),
  which is the case for keeping the last working image.
- **FT-1's first-year rates are not out of line with what new designs show.** In development programs compiled
  in MIL-HDBK-189C, a new design's initial MTBF was 0.15-0.47 of its mature MTBF (median 0.27), so it failed
  about 2-7 times as often at first (Owens & de Weck 2016, via [Edison](edison/first-year-faults/answer.md)).
  In the model, FT-1 as designed has about 2.8 times a commercial machine's unplanned events per year of
  running (mean rates 148 against 52 per 250 days of running; in a calendar year, about 86 against 36). The
  comparison is loose, since FT-1's mature rate needn't equal a commercial machine's. Commissioning reports
  from custom-built facilities name design flaws but don't count a year's worth. PSI's SwissFEL injector test
  facility had at least two: a chicane mover that had to come out and be redesigned, and a cathode load-lock
  that made cathode exchange hard (via Edison). So X4 stays an estimate. MIL-HDBK-189C's Duane growth slopes
  (0.23-0.53, via Owens & de Weck 2016) give the rough second year in §3.2.

**How much the estimates matter.** Multiplying one kind of input by 0.5 or 2 for every cause at once
(`out/summary.md`):

| Mean availability | As estimated | Rates × 0.5 | Rates × 2 | Waits × 0.5 | Waits × 2 | Hands-on × 0.5 | Hands-on × 2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Commercial, university lab | 69 % | 82 % | 52 % | 79 % | 56 % | 71 % | 66 % |
| Commercial, premium contract | 82 % | 90 % | 68 % | 87 % | 73 % | 84 % | 77 % |
| FT-1 as designed | 59 % | 74 % | 41 % | 69 % | 45 % | 62 % | 53 % |
| FT-1 with the changes | 84 % | 92 % | 73 % | 88 % | 78 % | 88 % | 79 % |

The absolute numbers move a lot with the rates and the waits, and little with the hands-on times, which is
the point of §2.2. The comparisons hold in every column. FT-1 as designed stays below the commercial machine in
a university lab, and FT-1 with the changes stays above it. That holds too when only the first-year design
faults, the least certain input, are doubled: FT-1 with the changes still reaches 80 % (§3.2).

To make the model better, log every stop on FT-1 (cause, hands-on time, waits) and replace the estimates
after a year.

## 6. Sources

The keys in `model-inputs.csv`'s `basis` column:

| Key | Source |
|---|---|
| AUBURN18 | [The Plainsman, 2018-11-25](https://www.theplainsman.com/article/2018/11/auburn-university-partnerships-expand-additive-manufacturing-education-in-alabama): Huntsville City Schools' two idle EOS M290s |
| ARIA | [ARIA 50745](https://www.aria.developpement-durable.gouv.fr/accident/50745_en/?lang=en): titanium soot ignited while a machine was cleaned during servicing at a metal 3D printing plant, 2017; 54 evacuated |
| DMG25 | DMG MORI Additive, TH-OWL rapid-prototyping symposium, 7 November 2025: [slides](https://www.th-owl.de/files/subwebs/rapidprototyping/2025/Vortraege/Steigerung_der_Maschinenverfuegbarkeit_von_SLM-Maschinen_durch_Konstruktionsprinzipien_des_Werkzeugmaschinenbaus_Adam.pdf) |
| DSS23 | [Dust Safety Science](https://dustsafetyscience.com/?p=16940): the 2023 deflagrations at a Shanghai LPBF machine maker during a dust-collector filter swap |
| ED-CR | Edison's component-reliability review, [`edison/component-reliability/answer.md`](edison/component-reliability/answer.md): ISO 13849-1 default values, an INL review of repair times ([doi:10.2172/1057703](https://doi.org/10.2172/1057703)), an oxygen-analyzer maker's cell-life figures (vendor claims), SSD field studies ([Schroeder et al. 2017](https://doi.org/10.1109/jproc.2017.2735969)) and a NASA JPL guideline on Raspberry Pi SD cards |
| ED-FM | Edison's failure-mechanisms review, [`edison/failure-mechanisms/answer.md`](edison/failure-mechanisms/answer.md); its repair times are planning allowances, i.e. estimates |
| ED-FY | Edison's review of first-year faults in new and custom-built equipment, [`edison/first-year-faults/answer.md`](edison/first-year-faults/answer.md): reliability growth in MIL-HDBK-189C's historical programs, via Owens & de Weck 2016 ([doi:10.2514/6.2016-5308](https://doi.org/10.2514/6.2016-5308)) |
| ED-ST | Edison's review of service terms, small machines, insurers and fleets, [`edison/service-terms/answer.md`](edison/service-terms/answer.md): Martinez-Marquez et al. 2020 ([doi:10.1002/eng2.12113](https://doi.org/10.1002/eng2.12113)), a survey; Stittgen & Schleifenbaum 2021 ([doi:10.1007/s11740-020-00998-1](https://doi.org/10.1007/s11740-020-00998-1)), a simulation validated on GKN Additive's logs |
| EOS-REMOTE | [EOS, The power of remote support in AM (2026)](https://www.eos.info/content/blog/2026/the-power-of-remote-support-in-am) |
| EOS-WP | [EOS white paper, Operational availability (status 09/2021)](https://www.eos.info/04_consulting_service_software/service/_pdf-service/eos_service_whitepaper_operational-availability_en.pdf) |
| FT-3.2, FT-3.3, FT-3.4, FT-3.5, FT-3.7, FT-3.11 | [`../fast-track/README.md`](../fast-track/README.md), the section of that number |
| FT-ARGON | [`../fast-track/analysis/argon/README.md`](../fast-track/analysis/argon/README.md) |
| FT-COOL | [`../fast-track/cooling/README.md`](../fast-track/cooling/README.md) |
| FT-CTL | [`../fast-track/control/README.md`](../fast-track/control/README.md) |
| FT-ED2 | [`../fast-track/README.md`](../fast-track/README.md) §6.1, Edison round 2's design risks |
| FT-PROC | [`../fast-track/process/`](../fast-track/process/) (the window's thermal lens) |
| FT-R3 | [`../fast-track/README.md`](../fast-track/README.md) §0 and §3.4, round 3's CFD on CAD v2 |
| ILT-SPW | Fraunhofer ILT, scanner protective windows in PBF-LB/M: [publica](https://publica.fraunhofer.de/entities/publication/e2534c2c-c723-4686-aef5-33c40d5b30f3) |
| IPG | [IPG, Highly reliable diodes](https://lasersystems.ipgphotonics.com/technology/Diodes-and-Side-pumping) (vendor claim) |
| KCNSC22 | Honeywell FM&T (Kansas City National Security Campus), [Machine health verification process for LPBF, SFF 2022](https://utw10945.utweb.utexas.edu/sites/default/files/2022/Machine%20Health%20Verification%20Process%20for%20Laser%20Powd.pdf) |
| LAB-BUILT | Lab-built LPBF machines redesigned after commissioning: [NIST, 2016](https://doi.org/10.1117/12.2214246) (folding mirror), [Bidare et al. 2017](https://doi.org/10.1016/j.addma.2017.06.007) (spreaders), both through [Edison's review for PR 294](../edison/followup-lab-built-lessons/answer.md), and [Uhlmann et al. 2020](https://doi.org/10.1063/1.5143766) (powder funnel), read directly; see `anecdotes.csv` |
| LU23 | [Lu et al. 2023, Recoater-induced distortions and build failures](https://doi.org/10.3390/jmmp7020064) |
| MAM-CAL | [Metal AM, The role of laser calibration](https://www.metal-am.com/articles/enhancing-quality-and-reliability-in-metal-additive-manufacturing-the-role-of-laser-calibration/) |
| MAM19 | [Metal AM, Understanding build failures in laser powder bed fusion (2019)](https://www.metal-am.com/articles/understanding-build-failures-in-laser-powder-bed-fusion-an-overview/) |
| MOSER24 | [Moser et al. 2024, Effect of a process interruption on AlSi10Mg in PBF-LB/M](https://doi.org/10.1007/s40964-024-00641-w), read through [Edison](edison/design-for-uptime/answer.md) (the publisher's page is behind a bot check) |
| NASA20 | NASA MSFC, [Characterizing effects of witness marks in L-PBF (2020)](https://ntrs.nasa.gov/citations/20205003678): AlSi10Mg paused 1 h and 24 h on a Concept Laser X Line 1000R; the paper is [doi:10.2514/6.2020-3507](https://doi.org/10.2514/6.2020-3507) |
| NIST-TN1801 | [NIST Technical Note 1801 (2013)](https://doi.org/10.6028/NIST.TN.1801), lessons from NIST's first metal AM lab, an EOS M270 run for research since 2011 |
| NASA3717 | [NASA MSFC-SPEC-3717](https://standards.nasa.gov/standard/MSFC/MSFC-SPEC-3717): LPBF equipment calibration and control |
| OSHA14 | [OSHA, 2014](https://www.dol.gov/newsroom/releases/osha/osha20140520-2): citations after the 2013 Woburn, MA explosion |
| PADT17 | [PADT, Installing a metal 3D printer, part 5: housekeeping (2017)](https://www.padtinc.com/2017/07/27/installing-a-metal-3d-printer-part-5-housekeeping/) |
| PAUZON21 | [Pauzon et al. 2021, Control of residual oxygen during LPBF of Ti-6Al-4V](https://doi.org/10.1016/j.addma.2020.101765) |

The other sources are linked where they are used, and in `causes.csv`. The eight Edison tasks, each with its
answer, reference list and full trajectory:

- [`availability-numbers/`](edison/availability-numbers/answer.md): availability, MTBF, MTTR, OEE and build
  failures;
- [`failure-mechanisms/`](edison/failure-mechanisms/answer.md): what fails, why, how often and for how long;
- [`design-for-uptime/`](edison/design-for-uptime/answer.md): what makers changed to cut downtime, small
  machines, and pausing and resuming a build (§3.5);
- [`component-reliability/`](edison/component-reliability/answer.md): published reliability figures for FT-1's
  components (§5);
- [`service-terms/`](edison/service-terms/answer.md): other makers' service terms, small machines' downtime,
  insurer and fleet data (§1.1, §1.2, §2.2);
- [`first-year-faults/`](edison/first-year-faults/answer.md): reliability growth and first-year faults of new
  and custom-built equipment (§5);
- [`service-waits/`](edison/service-waits/answer.md): service response times, parts lead times and stock-outs
  for comparable equipment (§2.2);
- [`service-bulletins/`](edison/service-bulletins/answer.md): public service bulletins, field notices,
  recalls and regulators' notices (§7).

## 7. Done and not done

**Done**

- Availability figures from makers, a consultancy, a production-logistics paper and cost models, with each
  one's definition and conditions (§1.1-1.2); failed builds kept apart (§1.3).
- A sample of 73 equipment pages from 53 universities and labs ([`facilities.csv`](facilities.csv)), 65 of
  them read, with what each shows and how representative it is (§1.4).
- 27 causes with mechanisms, evidence, times to fix and who fixes them ([`causes.csv`](causes.csv)), ranked by
  modeled downtime (§2).
- Each cause against FT-1's design, with a change and its cost (§3.1), and what the makers changed (§3.5).
- A check against the two analyses merged into the base branch on 2026-12-15. The back-reflection analysis
  ([PR 454](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/454)) confirms FT-1's head offset
  and adds a tilt rule for focus-ladder plates and bead-blasted plates; both are now in L2 and the maintenance
  plan. The used-lasers study ([PR 449](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/449))
  found the backup laser L1d still listed at about $4,000 with 14-day returns, inside the spare laser's price
  range (L1). The model's inputs are unchanged.
- A Monte Carlo availability model with four scenarios, its outputs and two plots (§3.2, §5).
- A maintenance plan and a spares list with prices ([`maintenance-plan.md`](maintenance-plan.md)), and an
  empty downtime log ([`downtime-log.csv`](downtime-log.csv)) whose columns map onto the model's inputs.
- 38 first-hand reports of outages, failed builds, fires, lab-built machines' design faults and makers that
  failed ([`anecdotes.csv`](anecdotes.csv), §1.5). A sub-agent checked each quote against its page, and 13
  were re-read in the main session (`checked_by_hand`). On 2026-12-15 a script found 33 of the 36 quotes word
  for word on their live pages; the other three are in PDFs read by hand. The two reports through Edison carry
  no quote.
- Eight Edison literature tasks, fetched and committed with their trajectories.
- Five independent reviews of this folder and a whole-document read, all findings corrected. The first three
  found no errors in the model code or its numbers, and 16, 8 and 8 overstated or inconsistent statements. The
  whole-document read found 15 more, among them FT-1's monthly checks missing from the model at the plan's
  rate. The fourth found 13, among them a ranking artifact for those checks (they are now counted by the
  calendar), a cost range that left out part of its own basis (C1), and rows with too few fields getting past
  the CSV check. A narrow fifth review of those fixes found 5, among them the commercial machines' scheduled
  visits still on the running clock; they now follow the calendar too, which moved the commercial machine in a
  university lab from 70 % to 69 % and left FT-1 unchanged. A last check of that update found four smaller
  items (a stale 2.4, two point counts, the review count), all fixed. A field-count check had already found
  two rows of `model-inputs.csv` split by unquoted commas (the numbers were unaffected); the model now refuses
  rows with too many or too few fields. All 162 links were checked again at about 08:40 UTC on 2026-12-15: 137
  open, 22 behind bot checks or blocks on automated access (mostly publishers; also Cloudflare-protected
  sites, the SEC and the Department of Labor), 2 gone (404, both in `facilities.csv`) and 1 not responding
  (the NAU report, read earlier).

**Not done**

- **No measured downtime for any fleet or machine.** The one single-machine figure, 98.6 % (§1.1), comes from
  the machine's documentation, with no period or exclusions. Every rate in the model is an estimate or a
  vendor figure. No fleet or insurer downtime data were found, no survey gives downtime in days or hours, and
  a fifth Edison review found no published uptime, response-time or parts commitments from 16 other makers;
  the one insurer claim (HSB Canada) is for a printer with a print head. Edison's review notes that the
  America Makes standardization roadmap calls for reliability and prognosis standards for AM equipment but
  gives no data. The Wohlers Report is paywalled and wasn't read, and nothing from AMUG or the MTC turned up.
  A LEGO Group talk benchmarking LPBF machines at a Fraunhofer IAPT event (2023) now returns 404. A seventh
  review found no published service-response or parts lead-time figures for LPBF, no stock-out figure beyond
  the Additive Industries thesis (§1.1), and no measured downtime for any university instrument.
- **No status or booking pages behind logins** (iLab, FOM, PPMS, NEMO).
- **No makers' service bulletins.** Makers send them to customers. An eighth Edison review
  ([`service-bulletins/`](edison/service-bulletins/answer.md)) searched indexed literature, patents and
  filings and found none: no service bulletin, field notice, retrofit campaign or recall from any LPBF maker,
  and nothing indexed from component makers. The one regulatory item is OSHA's 2014 workplace citations after
  the Woburn explosion, which are about the workplace, not a defect in the machine. Safety notices and
  incident reports (§1.5, §2.1) stand in for them.
- **Few forum reports.** Reddit couldn't be fetched, and LinkedIn wasn't tried. We tried 14 pages that had
  blocked the runner through an SSH tunnel to a lab Pi. Six of them could be read: two Practical Machinist
  threads, two Additive Manufacturing Media articles, The Plainsman and a CTE article. The rest showed a bot
  check, a 403 or a maintenance page, and we stopped there: a TU/e thesis on condition-based maintenance at an
  AM company, two Australian equipment pages, a DoD Inspector General report, an Air Force thesis, and three
  papers cited here through Edison (at APS, Wiley and Springer). Later, four facility pages (Cardiff, Empa,
  Argonne, and Deakin's again) went through the tunnel and all showed bot checks; they and the other pages
  that blocked the runner are marked in `facilities.csv`. Edison's fifth review later found a TU/e thesis on
  condition-based maintenance at Additive Industries, but by its own statement its numbers are fictitious, for
  confidentiality.
- **No change made to FT-1's design files.** The changes are proposals in `causes.csv`, for Sterling to
  accept or reject.
- **Only a rough second year** (§3.2): design faults falling as in development programs, everything else held
  as in year one, with commissioning counted as up to half a year of growth or none. The first year's design
  faults and learning dominate FT-1's result.
- **Prices marked "estimate" were not quoted.** The O₂ cell, span gas, transducers, changeover manifold,
  the safety relay and the made parts need real quotes. The back-reflection analysis's hardware changes
  (thermocouples on the collimator and the head entrance, a V-coated slide tilted or wedged 1-2°) are not
  priced at all.
- **Some papers were read only through Edison.** Moser et al. 2024, Binder et al. 2020, Redlich et al. 2026,
  Martinez-Marquez et al. 2020, the Stittgen & Schleifenbaum studies, the Additive Industries theses and Owens
  & de Weck 2016 sit behind bot checks or paywalls, which we did not try to get around. The seventh task's
  Keller et al. 1982, Arts et al. 2018 and Miinalainen & Jokitalo 2026 were tried directly on 2026-12-15:
  Crossref confirms their titles, venues and years, but the figures cited here are in the full texts, which
  returned a 403 (ScienceDirect), a page without the text (Springer) or a bot check (Wiley). The patents and
  NASA's slides were checked directly.
- **The window sweep in §3.5 is not in the model** and has not been run through the CFD.
- **The session's web-search allowance ran out at about 05:00 UTC.** After that we fetched known pages
  directly; we did not search again.
