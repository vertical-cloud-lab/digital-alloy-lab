# Sites that could not be read, and what was used instead

Each research pass kept its own list of pages that refused the runner, timed out or returned nothing usable. They are
joined here unchanged apart from headings. Rows in the `.jsonl` files carry `fetched: true` only when the page itself was
read; a row built from a search summary says so in its `support` field.

## Community checklists, educators and forums (`A-community.jsonl`)

Each line: URL, what happened, and where the same content was looked for instead.

### Reddit (r/PrintedCircuitBoard wiki and review threads): not reachable by any route tried

- https://old.reddit.com/r/PrintedCircuitBoard/wiki/pcb_review_tips : WebFetch refuses the domain ("unable to fetch from old.reddit.com").
- https://www.reddit.com/r/PrintedCircuitBoard/wiki/pcb_review_tips.json : WebFetch refuses the domain ("unable to fetch from www.reddit.com").
- https://web.archive.org/web/2025/https://old.reddit.com/r/PrintedCircuitBoard/wiki/pcb_review_tips : WebFetch refuses the domain ("unable to fetch from web.archive.org").
- https://axebps-redlib.hf.space/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror on Hugging Face; returned only a "Preparing Space" loading page (tried twice, minutes apart), no wiki text.
- https://lr.us.psf.lt/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror, connection timed out / refused.
- https://redlib.hackliberty.org/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror, DNS lookup failed.
- https://reddit.birdcat.cafe/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror, HTTP 403.
- https://red.127.pp.ua/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror, DNS lookup failed.
- https://redlib.catsarch.com/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror, HTTP 429.
- https://redlib.perennialte.ch/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror, HTTP 410.
- https://l.opnxng.com/r/PrintedCircuitBoard/wiki/pcb_review_tips : Redlib mirror, socket hang up.

Result: no item in A-community.jsonl cites Reddit. The only view of the wiki was a search snippet (review-posting rules and layout cleanup tips), which is not cited.

### Electronics Stack Exchange: not reachable by any route tried

- https://electronics.stackexchange.com/search?q=pcb+design+review+checklist : WebFetch refuses the domain ("unable to fetch from electronics.stackexchange.com").
- https://api.stackexchange.com/2.3/search/advanced?...&site=electronics : WebFetch refuses the domain ("unable to fetch from api.stackexchange.com").
- WebSearch with allowed_domains ["electronics.stackexchange.com"] returned no links; with "stackexchange.com" the search API answered "domains are not accessible to our user agent". General searches that named Stack Exchange returned no Stack Exchange pages.
- https://html.duckduckgo.com/html/?q=site:electronics.stackexchange.com+... : bot-check challenge page, no results.
- https://www.bing.com/search?q=site:electronics.stackexchange.com+... : returned unrelated results (site filter ignored), so no question URLs could be found.
- https://www.mojeek.com/search?q=site:electronics.stackexchange.com+... : HTTP 403.

Result: no item cites Stack Exchange. The same topics (decoupling, test points, reset and strap pins, pull resistors, connector pinouts, footprints) were covered from EEVblog threads, the azonenberg checklist, FEDEVEL, Altium and Hackaday instead.

### Other

- https://pcbchecklist.com/ (Henrik Enggaard Hansen's checklist site, named in two EEVblog/rocketry pages) : domain has expired; 301 redirect to expireddomains.com. https://henrikh.github.io/pcb-checklist/ redirects to the same dead domain; https://raw.githubusercontent.com/henrikh/pcb-checklist/master/index.html and https://github.com/henrikh/pcb-checklist/tree/gh-pages returned 404; https://github.com/henrikh/pcb-checklist opened but shows only the README, not the checklist items.
- https://klc.kicad.org/footprint/f5/f5.1.html and https://klc.kicad.org/footprint/f5/f5.1 (KiCad Library Convention, silkscreen and pin-1 rules) : HTTP 403 both times. Only a search snippet was seen; not cited.
- https://community.element14.com/technologies/embedded/b/blog/posts/12-biggest-pcb-mistakes-from-layout-to-manufacturing : no data for 30 s (timeout).
- https://community.element14.com/technologies/experts/f/forum/50765/how-do-you-start-up-an-untested-circuit-board : no data for 30 s (timeout).
- https://fedevel.com/blog/how-to-improve-your-pcb-designs-common-mistakes-phils-lab-18 : opened, but the page holds only the video's chapter list (trace width, clearance, via placement, copper fills, silkscreen), not the rules themselves; not cited for any rule.
- https://news.sparkfun.com/3931 (SparkFun news post on common PCB design mistakes) : HTTP 403 (tried twice). SparkFun's own forum thread https://community.sparkfun.com/t/pcb-design-tips-and-tricks/21883 opened and was used instead.

## Part makers' data sheets and application notes (`B-manufacturer.jsonl`)

Each line gives the URL tried with WebFetch, what happened, and what was used instead (if anything).
Nothing in `B-manufacturer.jsonl` cites a document listed here as "not opened".

### Not opened at all (no substitute copy found)

| Document | URL tried | What happened |
|---|---|---|
| Analog Devices AN-1109 (iCoupler radiated-emissions layout) | https://www.analog.com/media/en/technical-documentation/application-notes/AN-1109.pdf | "No data for 30s" timeout |
| same | https://www.analog.com/media/en/technical-documentation/application-notes/an-1109.pdf | "No data for 30s" timeout |
| same | https://www.analog.com/en/resources/app-notes/an-1109.html | "No data for 30s" timeout |
| Analog Devices / Linear Technology AN88 (ceramic input capacitors, hot-plug overshoot) | https://www.analog.com/media/en/technical-documentation/application-notes/an88f.pdf | "No data for 30s" timeout |
| same, mirror | https://www-cce.cldnet.analog.com/media/en/technical-documentation/application-notes/an88f.pdf | "No data for 30s" timeout |
| same, third-party copy | https://manualmachine.com/noty/an88f/7757706-linear-technology | HTTP 403 |
| Nexperia 74LVC1G123 data sheet | https://assets.nexperia.com/documents/data-sheet/74LVC1G123.pdf | HTTP 403 |
| Nexperia 74LVC1G123 product page | https://www.nexperia.com/product/74LVC1G123DC | HTTP 403 |
| Diodes Inc. 74LVC1G123 data sheet | https://www.diodes.com/assets/Datasheets/74LVC1G123.pdf | HTTP 404 |
| Broadcom 6N137 family data sheet | https://docs.broadcom.com/doc/AV02-0940EN | HTTP 404 |
| same | https://docs.broadcom.com/docs/6N137-HCNW137-2601-2611-HCPL-0600-0601-0611-0630-0631-0661-2601-2611-2630-2631-4661-High-CMR-High-Speed-TTL-Compatible-Optocouplers-DS | returned the title only, no body |
| Avago 6N137 data sheet (Farnell copy) | https://www.farnell.com/datasheets/1266214.pdf | timeout |
| onsemi 2N7002 data sheet | https://www.onsemi.com/pdf/datasheet/2n7002-d.pdf | returned an HTML shell without the data sheet |

Effect: no Analog Devices or Nexperia document could be cited. The hot-plug item cites TI SLUAAL8 and the
LM5164 data sheet instead of AN88; the isolator layout items cite TI SLLA284 and the TI and Chipanalog data
sheets instead of AN-1109; the one-shot items cite TI's SN74LVC1G123 and SN74LV123A data sheets and SLVA720
(the Schmitt-trigger status of CLR on a Nexperia part is therefore unconfirmed); the 6N137 items cite the
Vishay data sheet and an RS-hosted copy of the HP/Agilent data sheet; the 2N7002 items cite Vishay's.

### Failed at the first URL, opened through another

| Document | URL that failed | What happened | URL that worked |
|---|---|---|---|
| TI REF30xx data sheet | https://www.ti.com/lit/ds/symlink/ref3025.pdf, https://www.ti.com/lit/gpn/ref3025, https://www.ti.com/lit/ds/symlink/ref3030.pdf | HTTP 404 | https://www.ti.com/lit/pdf/SBVS032 |
| AMS1117 data sheet | http://www.advanced-monolithic.com/pdf/ds1117.pdf (also https) | SSL handshake failure | https://files.waveshare.com/upload/b/b8/AMS1117-datasheet.pdf |
| Mornsun B0505S-1WR3 data sheet | https://www.mornsun-power.com/html/pdf/B0505S-1WR3.html | navigation page only | https://www.mornsun-power.com/public/uploads/pdf/B_S-1WR3.pdf |
| Chipanalog CA-IS374x data sheet | https://www.promelec.ru/fs/sources/84/c9/da/2c/bef1f3be34ba0b7eef74be2a.pdf | HTTP 404 | https://static.chipdip.ru/lib/312/DOC018312073.pdf (Chinese edition) |
| Littelfuse Fuseology guide | https://www.littelfuse.com/~/media/electronics/product_catalogs/littelfuse_fuseology_selection_guide.pdf.pdf | HTTP 403 | https://info.littelfuse.com/hubfs/Fuseology%20Design%20Guide.pdf |
| Littelfuse SMBJ data sheet | https://www.littelfuse.com/~/media/electronics/datasheets/tvs_diodes/littelfuse_tvs_diode_smbj_datasheet.pdf.pdf | HTTP 403 | Vishay SMBJ: https://www.vishay.com/docs/88392/smbj.pdf |
| Vishay SMAJ data sheet | https://www.vishay.com/docs/88390/smaj.pdf | HTTP 404 | https://www.vishay.com/docs/88390/smaj50a.pdf |

### Opened, but not the document that was wanted

| Wanted | URL | What it turned out to be |
|---|---|---|
| Mornsun application notes for isolated fixed-input modules (minimum load, no-load voltage) | https://mornsun-power.com/index/support_category/download/vid/592.html | Mornsun's "Non-isolated Switching Regulators Application Guide 2020" (K78 series); not cited. Murata DCAN-68 was used for general guidance on unregulated isolated converters. |

### Not attempted or not found (gaps to be aware of)

- Chipanalog CA-IS372x data sheet (the CA-IS3722 items rest on the CA-IS374x sheet of the same family).
- The data sheet of the SS210 actually fitted (onsemi SSA210, a 2 A 100 V SMA Schottky of the same class, was used).
- The data sheet of the 1 A 63 V 1206 fuse actually fitted (Yageo JB12F was used as a representative part).
- Analog Devices AN-960, AN-727 and MT-101 were not attempted, because analog.com was not answering.
- The Broadcom product page for the 6N137
  (https://www.broadcom.com/products/optocouplers/industrial-plastic/digital-optocouplers/10mbd/6n137) opened
  and gave the data-sheet link, but that link returned only a title (see the first table).

### Reading method

WebFetch's summarizer cannot read PDF text, but it saves the fetched PDF locally; those saved files were read
with `pdftotext` (poppler-utils, installed on the runner for this purpose). Two HTML pages (Murata's DC-bias FAQ
and Renesas's optocoupler design page) were read through the fetch tool's own rendering.

## JLCPCB and Raspberry Pi (`C-jlc-rp2350.jsonl`)

Each line gives the URL, what happened, and the other route taken.

### Raspberry Pi

- https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf
  (redirects to https://pip.raspberrypi.com/documents/RP-008373-DS-rp2350-datasheet.pdf, then to
  https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008373-DS-4-rp2350-datasheet.pdf):
  WebFetch refused it with "maxContentLength size of 10485760 exceeded" (the PDF is about 11 MB; the
  accessibility-tagged copy is 38 MB). Other route: streamed with `curl | pdftotext` (no file saved) and read
  as text: release 9, build 19 November 2026, 1371 pages. Every checklist line that rests on this data sheet
  is marked `fetched: false` and says so at the start of its `support` field, because it was not opened with
  WebFetch. The text was read in full, not from a search snippet.
- WebFetch cannot read text inside PDFs (its summarizer sees compressed streams and reports "raw PDF data").
  This affected the Pico 2 data sheet, "Hardware design with RP2350", PCN 32, PCN 28 and the Pico 2 product
  brief. Other route: WebFetch saves the binary it downloaded, and those saved copies were read with
  `pdftotext` and, for the figures, as page images. These lines are marked `fetched: true`.
- https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf and the other datasheets.raspberrypi.com links
  redirect across hosts (pip.raspberrypi.com, then pip-assets.raspberrypi.com); WebFetch returns the redirect
  instead of following it, so each hop was fetched by hand. The checklist cites the final pip-assets URLs.
- https://pip.raspberrypi.com/categories/1262-pcn lists only the Pico 2 notice (PCN 32). The chip notice
  (PCN 28) is under https://pip.raspberrypi.com/categories/1263-pcn.

### Independent write-ups on RP2350-E9

- https://www.cnx-software.com/2025/07/29/raspberry-pi-rp2350-a4-stepping-fixes-e9-gpio-erratum-9-glitching-bugs-introduces-2mb-flash-variants/
  : HTTP 403. Other route: Raspberry Pi's own news post and Hackaday's article on the A4 stepping.
- https://www.hackster.io/news/ian-lesnet-works-around-the-rp2350-s-erratum-e9-to-fix-the-six-with-two-resistor-packs-a79802492c7b
  : HTTP 403. Other route: the same account in GitHub pico-feedback issue 401 and the Raspberry Pi forum thread
  t=375631.
- https://community.element14.com/products/raspberry-pi/f/forum/55046/rp2350-gpio-pull-down-latching-bug
  : timed out ("No data for 30s"). Other route: Raspberry Pi forum threads and the Pimoroni forum thread.

### JLCPCB

- https://jlcpcb.com/blog/optimizing-dfm-for-pcb-assembly : HTTP 404. Other route: the assembly FAQ pages,
  the assembly terms and the component spacing article.
- https://jlcpcb.com/help/article/How-to-remove-order-number-from-your-PCB : HTTP 404. Its rule (the
  "JLCJLCJLCJLC" placeholder) was seen only in a search snippet and is not cited. Other route: the current
  article https://jlcpcb.com/help/article/How-to-mark-on-PCB, which replaces it.
- https://dfm.jlcpcb.com : redirects to https://jlcdfm.com/, whose landing page describes the tool but does not
  list the individual checks or limits (the tool itself is a JavaScript application behind an upload). Other
  route: the help articles under https://jlcpcb.com/help/catalog/2061-DFM-Tool-Help.
- https://jlcpcb.com/help/answers/detail/792-Order-number-printed-on-pcb : loads, but it is a customer question
  with no answer on the page. Not cited.
- https://jlcpcb.com/help/article/review-before-payment-service-for-pcba-orders : loads, but has almost no
  content and no list of reasons an order is held. Other route: the after-sales FAQ and assembly FAQ pages.
- No JLCPCB quote, order or account page was opened.

## Galvo scan heads, XY2-100 and laser gating (`D-galvo-laser.jsonl`)

- https://manualshive.com/en/manual/scannermax/mach-dsp/1206772?page=13 : "Access Denied" page from the Anubis bot check (v1.27.0); no manual text returned.
- https://manualshive.com/en/manual/raylase/sp-ice-2/789721?page=11 : same Anubis "Access Denied" page; no manual text returned.
- https://manuals.plus/m/b847ec1af7e6139571fcaabb452e831351756287f54c875c1e292fc8a9b76e69 : HTTP 403 Forbidden (HALaser DS4/DS9 test station manual).
- https://forum.digilent.com/topic/12882-protocol-development/ : HTTP 403 Forbidden.
- https://forums.parallax.com/discussion/90522/minimum-cycletime-for-xy2-100-protocol and https://forums.parallax.com/discussion/comment/653208 : page returned with empty body (thread text not delivered).
- http://www.alaser.com.tw/db/upload/webdata4/5alaser_201412422541519318.pdf : connection reset (ECONNRESET) twice (Raylase SS-III XY2-100-E interface document, mirror copy).
- https://web.archive.org/... : the fetch tool refuses web.archive.org outright, so no archived copies could be used.
- https://novantaphotonics.com/wp-content/uploads/2023/06/VERSIA_2-Axis_Scan_Head_Technical_Manual.pdf : HTTP 404.
- https://novantaphotonics.com/wp-content/uploads/2021/12/ARGES_Scan_Head_Manual_for_InScript3.pdf : HTTP 404 (the copy at novanta.com/precision-manufacturing/wp-content/uploads/sites/28/2026/04/ did open).
- https://pjrc.com/opengalvo : TLS certificate name mismatch; https://www.pjrc.com/opengalvo opened instead.
- https://physics.nyu.edu/grierlab/manuals/IPG_YLR-10-1064-LP.pdf (https and http) : "unable to verify the first certificate"; the IPG YLR-10-1064-LP manual (the one search results say describes BNC modulation and analog inputs) could not be opened.
- https://wiki.asmbly.org/images/3/35/IPG_YLR_Series.pdf : HTTP 404.
- https://manuals.online/sino-galvo/scanner/sg7310/user-manual/1u4fo : HTTP 403 (Sino-Galvo SG7310 manual with DB25 wiring).
- https://mftest.danlj.org/t/laser-begins-firing-on-startup-after-c3d-install/83430?page=6 : HTTP 404.
- https://www.ganssle.com/watchdogs.htm and https://www.ganssle.com/item/great-watchdog-timers.htm : both redirect (302) to the site index; article text not delivered.
- https://webstore.ansi.org/preview-pages/ISO/preview_ISO+11553-1-2020.pdf : HTTP 403 (official preview of ISO 11553-1:2020).
- https://www.iso.org/standard/67658.html : HTTP 403 (ISO catalog page for ISO 11553-1:2020).
- https://ez.analog.com/ez-blogs/b/engineerzone-spotlight/posts/an-introduction-to-machine-safety-standard-iso-13849 : no data for 30 s (timeout).
- https://www.analog.com/en/technical-articles/the-basics-of-windowed-watchdogs.html : no data for 30 s (timeout); no window-watchdog primary source could be opened, so the watchdog items rest on a patent and a Hackaday summary.
- Raylase scan head pinouts (SUPERSCAN, SS-II, SP-ICE-2) were only reachable on manualshive.com (blocked above); no Raylase pinout is cited. Search snippets suggested Raylase cards use extra status pairs, but that could not be verified.
- Sino-Galvo and Sunny pinouts: no vendor sheet could be opened (manuals.online 403); the Ray-Motion sheet and a Hackaday.io project note stand in for the "Chinese head" DB-25 convention.
- nLIGHT and Max Photonics interface documents: one search for nLIGHT returned no vendor document and Max Photonics was not searched separately; nothing is cited for either.
- Note on method: many vendor PDFs opened by the fetch tool came back as unreadable compressed streams; their text was then extracted locally from the copy the fetch tool saved (pdftotext), so those items are marked fetched = true.

## Standards and disputed rules (`E-standards-debates.jsonl`)

One line per URL: what happened, and what was used instead where there was a substitute.

### Blocked or failed

- https://webstore.ansi.org/preview-pages/IPC/preview_IPC+7525B-2011.pdf : HTTP 403. Used the IPC-7525C table of contents (electronics.org) plus TI SLUA271C and JLCPCB for the ratios.
- https://workmanship.nasa.gov/lib/insp/2%20books/links/sections/files/705.pdf : DNS failure (host not found).
- https://www-eng.lbl.gov/~shuman/NEXT/CURRENT_DESIGN/TP/MATERIALS/IPC-2221A(L).pdf : HTTP 404. Table 6-1 values taken from the EMA and Altair reproductions instead.
- https://recom-power.com/en/rec-n-the-importance-of-isolation-(working-vs.-test-voltages)-427.html : HTTP 400. Used the TI DCP02 data sheet and Flex TP018.
- https://de.farnell.com/wcsstore/ExtendedSitesCatalogAssetStore/cms/asset/pdf/common/landing/murata-power/dcan-68.pdf : timeout. The same Murata note opened from murata.com.
- https://www.analog.com/media/en/training-seminars/tutorials/MT-031.pdf : timeout (analog.com hosts did not respond). ADI's position taken from its guide as published by Electronic Design.
- https://www.analog.com/en/resources/faqs/faq_what_is_relationship_between_working_voltage.html : timeout.
- https://www-cce.cldnet.analog.com/media/en/analog-dialogue/raqs/raq-issue-164.pdf : timeout (ADI RAQ 164, ground under inductors). Not read; only a search summary was seen.
- https://ez.analog.com/ez-blogs/b/engineerzone-spotlight/posts/hft-vs-two-channel-safety-the-same-or-different : timeout.
- https://www.hottconsultants.com/techtips/split-gnd-plane.html : 301 redirect to an unrelated domain; Henry Ott's site appears to be gone. Ott's position taken from TI SLYT512 (which cites him) and a quotation on makezine.com.
- https://web.archive.org/web/2019/http://www.hottconsultants.com/techtips/split-gnd-plane.html : the fetch tool cannot open web.archive.org.
- https://web.archive.org/web/2023/https://www.analog.com/media/en/training-seminars/tutorials/MT-031.pdf : the fetch tool cannot open web.archive.org.
- https://www.scribd.com/doc/283002193/PCBStackups-Ott : page did not load (error body). Ott's four-layer stack-up article was therefore not read; no item cites it.
- https://www.allaboutcircuits.com/technical-articles/common-layer-stack-ups-for-a-four-layer-board/ : HTTP 403.
- https://www.autodesk.com/products/fusion-360/blog/everyday-app-note-successfully-design-mixed-signal-pcb-partitioning/ : HTTP 403.
- https://cecas.clemson.edu/cvel/emc/FAQ/question-pcb03.html : TLS error (certificate chain could not be verified).
- https://cecas.clemson.edu/cvel/emc/FAQ/question-pcb04.html : TLS error (certificate chain could not be verified).
- https://incompliancemag.com/most-important-pcb-layer-stack-up-considerations-that-achieve-optimal-emc-performance/ : empty body returned.
- https://incompliancemag.com/where-to-ground-cable-shields/ : empty body returned. Armstrong's shield article opened from digital.incompliancemag.com instead.
- https://incompliancemag.com/?p=44880 : empty body returned.
- https://www.edn.com/electronics-blogs/all-aboard-/4438573/when-to-worry-about-trace-corners--rule-of-thumb--24 : timeout (Bogatin rule of thumb). Used Howard Johnson's bend article instead.
- https://www.edn.com/electronics-blogs/all-aboard-/4437717/how-far-is-far-enough--signal-line-spacing-for-acceptable-near-end-crosstalk--rule-of-thumb--20 : timeout.
- https://e2e.ti.com/support/logic-group/logic/f/logic-forum/1594319/sn74lvc1g17-rise-time : HTTP 403. The statement that TI does not specify LVC output transition times is from a search summary only.
- https://e2e.ti.com/support/isolation-group/isolation/f/isolation-forum/770765/emi-rfi-shielding : HTTP 403 (thread with resistor-capacitor chassis values).
- https://productinfo.se.com/tesys_island_guides/ (Schneider functional safety guide page, reached by redirect from productinfo.schneider-electric.com) : HTTP 403.
- https://www.emerson.com/proof-testing : HTTP 404.
- https://hse.gov.uk/foi/internalops/og/og-00054.htm : HTTP 404.
- https://www.festo.com/PDF_Flip/safety/en/files/assets/basic-html/page24.html : HTTP 403.
- https://community.element14.com/products/manufacturers/wuerth-elektronik/b/blog/posts/ans022-bridge-capacitor-for-isolated-power-modules-the-whole-truth-no-myths : timeout (Würth note on bridge capacitors). Used Murata's DC-DC application notes and TI SLLA368C.
- https://resources.pcb.cadence.com/blog/are-acid-traps-still-a-problem-for-pcbs : HTTP 503. Its claim appears in one item's disagreement field marked as unverified.
- https://resources.pcb.cadence.com/blog/2020-acid-traps-embrace-optimal-etchant-usage-by-fabricators : HTTP 503. Used the NextPCB article.
- https://resources.pcb.cadence.com/i/1541046/59 : HTTP 503 (Cadence e-book page on test points). Used JLCPCB's test point article.
- https://eepower.com/technical-articles/single-point-and-multi-point-signal-grounding/ : HTTP 403.
- https://www.eeworldonline.com/circuit-boards-dont-behave-the-way-you-think-they-do/ : HTTP 403.
- https://www.intel.com/content/www/us/en/support/programmable/articles/000076336.html : 301 redirect to a not-found redirector; not followed.
- https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf (redirects to https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008373-DS-4-rp2350-datasheet.pdf) : WebFetch refused the file (over its 10 MB limit). The pad-control text was read by streaming the PDF through pdftotext without saving it; the one item that uses it is marked `fetched: false`.

### Opened, but the needed content was not there

- https://resources.altium.com/p/using-an-ipc-2221-calculator-for-high-voltage-design : the spacing table is an image; no values readable.
- https://blogs.sw.siemens.com/electronic-systems-design/2025/04/29/pcb-high-voltage-spacing-what-every-engineer-should-know/ : the spacing table is an image; no values readable.
- https://www.ti.com/document-viewer/DCP020509/datasheet/GUID-F82A5E46-2A05-4698-9B09-7E5139D18958 and https://www.ti.com/document-viewer/DCP020503/datasheet/GUID-BBB047D9-4701-4DBE-B350-B6267D89151A : only part of the section rendered. Used the full data sheet PDF.
- https://ti.com/document-viewer/lit/html/scla038 : only part of the note rendered; no edge-rate or termination numbers.
- https://fedevel.com/blog/do-you-connect-pcb-mounting-holes-correctly-keith-armstrong-highlights : a video teaser with no text of the answer.
- https://colorado.edu/faculty/bogatin/publications/rules-thumb : an index of rule titles linking to edn.com pages, which timed out.
- https://r6.ieee.org/scv-emcs/wp-content/uploads/sites/111/download20020212.pdf : a 2002 chapter presentation on EMC modeling, not the Ott stack-up article the search result suggested. Not used.
- https://en.wikipedia.org/wiki/IEC_61508 and https://onlinedocs.microchip.com/oxy/GUID-C9AA612F-1EF5-42B0-9AE3-2B853C438183-en-US-2/GUID-DCACD6A7-C3E0-4829-AE05-9D2EB937A7AF.html : no hardware fault tolerance table. Used the PR electronics poster.
- https://resources.altium.com/p/stubs-transmission-lines-what-do-they-do-and-how-do-you-keep-them-happening : nothing on test points. Not used.
- https://docs.embassy.dev/rp-pac/git/rp235x/pads/regs/struct.GpioCtrl.html : register field names only, no drive levels or reset values. Not used.

### Sources named in the task that were not reached in their own words

- Henry Ott: site gone, Scribd copy would not load. Represented through TI SLYT512 and a quotation on makezine.com.
- Analog Devices MT-031: analog.com unreachable. Represented through ADI's layout guide on electronicdesign.com.
- Ralph Morrison: no text of his own opened. Represented through Barry Olney's column on iconnect007.com.
- Rick Hartley: the podcast transcript lists the four-layer stacks he rejects but does not state the one he recommends; the ground-on-outer-layers attribution in one item comes from a forum thread and is marked as unconfirmed.
- IPC-2152, IPC-7351/7352, IPC-A-610, J-STD-001, IEC 60664-1, IEC 62368-1, IEC 61000-4-x, ISO 13849-1 and IEC 61508 are paywalled. Values come from tables of contents on the publisher's site or from pages that reproduce the tables with attribution; each item says which.
