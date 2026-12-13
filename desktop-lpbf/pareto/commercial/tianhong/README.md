# The machine inside the Mastrex MX100: Tianhong Laser's LM-M100D Lite, and what the original costs in CB 154

For [PR #294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294), 2026-12-13. The commercial study
([`../README.md`](../README.md)) lists the Mastrex MX100 at $39,000 and $61,500 all-in, with the attribution
"China-made (Tianhong LM-M100D Lite per 3DPrint.com)". This folder asks what that machine is, what it costs bought from
its maker or another seller and landed in CB 154, and what a direct import gives up in documentation, safety, support
and openness.

Every page was read on 2026-12-13 from the GitHub Actions runner, never through the lab Pi or any tailnet device, and
no one was contacted ([How this was read](#how-this-was-read)). Sources are cited as `[area n]`, a row of
[`reads.csv`](reads.csv), which gives each page's URL, read time, what it showed, and any Chinese text verbatim beside
its translation. All-in figures are rounded to $500 in prose; exact figures are in the CSVs. Listing prices and
constants are given as published.

![Expected all-in cost of the MX100 and MX120 against the same machines bought from the maker](img/landed.png)

## Answer first

1. **The maker is Suzhou Tianhong Laser Co., Ltd.** (苏州天弘激光股份有限公司), a laser cutting, marking and welding
   company founded in 2001 in Suzhou Industrial Park, Jiangsu, and listed on China's NEEQ (430549). It entered metal
   additive manufacturing in 2024 and sells its machines through a subsidiary, Suzhou Linmu Additive Technology
   (苏州蔺沐增材技术有限公司, brand "LiMN"). Metal AM was 2.5 % of its 2024 revenue, CNY 8.26 million of CNY 327.4 million
   [regulatory 57]. A trade report on its 2025 accounts puts it at CNY 21.2 million, up 157 % "mainly from opening the
   overseas medical/dental market" [openness 69].
2. **The MX100 is the LM-M100D Lite, as far as public specifications and images can show.**
   - The maker's English page and Mastrex's MX100 page give the same machine size, 600 × 640 × 900 mm [lead 2, 3].
     Both also give the same Ø100 × 80 mm build, 300 W laser, 20–60 µm layers and 7 m/s scan speed.
   - The launch image of Vulcan (Mastrex's former name) shows the LM-M100D Lite's front layout, recolored. A photo
     of a real MX100 shows the same chamber door [maker 49, 56, 82; shows 535].
   - VoxelMatters corrected its Vulcan launch story to say that Vulcan resells "Chinese-made systems" [maker 27].
   - Two things differ: weight (125 kg against 150 kg) and supply (120 V against 220 V).
   - Neither company says the two are the same machine. 3DPrint.com named the Tianhong model as "LM110DLite"
     [lead 4]; no such model exists [maker 31]. The repo's "LM-M100D Lite" is the right model.
   - The same check matches the MX120 to the maker's dental LM-M100D (700 × 700 × 1300 mm, 180 kg) and the MX150 to
     its LM-M150 ([section 1](#1-the-maker-and-its-small-machines)).
3. **The maker lists the LM-M100D Lite at US$18,000 FOB China** for one to three units (120,251 CNY at the ECB rate of
   2026-12-11), on its own Alibaba.com store, read twice today [prices 11, 31; lead 1]. That price includes a
   1-year warranty with free parts and online support, and no installation or training. Mastrex lists the MX100 at
   $39,000, which includes installation, training, transport and a 2-year warranty. No other seller of a Tianhong
   machine was found ([section 2](#2-prices-the-maker-other-sellers-and-mastrex)).

   | Bought from | Price as listed | Landed at CB 154's dock | All-in (`commercial.py`) | With direct-import items | First print |
   |---|---|---|---|---|---|
   | Mastrex, MX100 | $39,000 | $40,500 | $61,500 ($51,500–80,500) | not needed | 12.0 weeks |
   | The maker, LM-M100D Lite, by air | $18,000 | $32,000 | $50,000 ($37,500–75,500) | $58,000 ($38,000–103,500) | 17.9 weeks |
   | The maker, LM-M100D Lite, by ocean | $18,000 | $31,000 | $49,000 ($36,500–73,500) | $57,000 | 22.1 weeks |
   | Mastrex, MX120 (April 2026 list) | $49,000 | $50,500 | $73,000 ($63,000–93,000) | not needed | 12.0 weeks |
   | The maker, LM-M100D (dental), by air | $33,000 | $55,000 | $76,500 ($61,000–107,000) | $84,500 | 16.9 weeks |

   "Landed" is the machine (at its price-basis factor), freight, 40 % duty, MPF and the broker. The direct-import
   items are this study's estimates of what a direct purchase needs beyond `commercial.py`'s basis: the maker's
   engineer on site, a 60 Hz chiller, a buck-boost transformer for a 208 V circuit, spares, and the second
   warranty year ([section 3.4](#34-what-a-direct-import-adds)).
4. **Most of the gap between $18,000 and $39,000 is the import, not Mastrex's margin.** Landed at a US dock by air, the
   maker's one-unit price comes to about $29,500. That leaves Mastrex about $9,500 (24 % of its list) for US delivery,
   installation and training, the second warranty year, support and margin, if it pays the one-unit price.
   - The MX150's $89,000 list is 3.6 times the LM-M150's $25,000, which leaves about $44,000.
   - The MX120's old $49,000 list was below the landed cost of the maker's $33,000 LM-M100D. It predates the 12.5 %
     duty of July 24, 2026, and the MX120 is gone from Mastrex's October catalog.
5. **The same machine has the same safety and documentation gaps either way.**
   - No page from the maker or from Mastrex states a laser class, the viewing window's OD at 1070 nm, or the
     interlock circuit's rating. Without them, both fail safety-gate items LAS-03, LAS-07 and LAS-13 as documented.
   - No UL, ETL or CSA listing was found for either, so the IFC §319.3.2 field evaluation applies to both.
   - No FDA record of any kind was found: no import alert, refusal or report number. FDA publishes no lookup of
     laser product reports.
   - Bought directly, BYU becomes the importer, which the law treats as a manufacturer. Entry needs the maker's report
     accession number on Form FDA 2877. Without one, the machine can only enter under bond, to be brought into
     compliance under an FDA-approved plan, or temporarily for research and then exported or destroyed
     ([section 4](#4-what-a-direct-import-needs-and-lacks)).
   - The maker publishes 220 V only, and China's grid is 50 Hz. The machine comes with a 1-year warranty and online
     support only; no US office, parts stock or service center was found.
6. **Openness is unknown for both.**
   - The maker's own software, TH-3D print, slices and runs the machine and offers "up to 100 slicing parameter
     settings". No page says whether power, speed, hatch, layer thickness and scan strategy can be edited freely.
     Mastrex says it is writing its own control software.
   - The maker claims a per-layer print report (O₂, pressure, temperatures, axis positions) for its larger machine,
     with no export format given.
   - Neither names the scanner card, scan head or laser. The maker's Alibaba listings say "IPG"; its 2024 annual report
     says the core light source was switched to customized domestic brands.
   - Edison and this study found no paper, thesis or patent that names a Tianhong or LiMN machine, for aluminum or any
     other alloy ([section 5](#5-openness)).
7. **Front:** `N-TH-M100DL`, the LM-M100D Lite bought from the maker by air, joins the front if documented.
   - At $50,000 and 17.9 weeks it is the cheapest new machine on the front. Only the Metal 1.0 kit and the SnowPod
     are cheaper, and both are slower.
   - It joins on two conditions. The maker must document Class 1, the window's OD and the interlock's PL, as for
     every bought machine but the XM200G. The maker must also have an FDA laser product report (an accession number)
     for it.
   - `N-TH-M100D` and `N-TH-M150` are dominated: the MX120 is cheaper and sooner than either
     ([section 6](#6-the-front)).
8. **Recommendation: neither, until a seller documents the machine; then buy it from Mastrex, not from the maker.**
   - Bought directly, the same machine costs about $3,500 less, expected, once the direct-import items are counted
     ($11,500 less on `commercial.py`'s basis alone). For that, the lab waits about 6 weeks longer, becomes the
     importer of record for a laser product with no known FDA report, takes a 220 V/50 Hz machine, and gets 1 year
     of warranty with online support instead of 2 years with US installation and support.
   - A direct purchase makes sense only if the maker supplies the accession number, the Class 1 documents and a 60 Hz
     build, and only if the lab doesn't need the machine before about April 2027.
   - The maker's $18,000 price is useful leverage with Mastrex. Since most of the $21,000 gap is duty and freight,
     ask Mastrex for its Class 1 documents and FDA accession number, not for a deep discount.
   - For DoD-funded work, FY2026 NDAA §849 rules out both, since both are made in China ([section 7](#7-recommendation)).

## 1. The maker and its small machines

### 1.1 The company

- **Name and place.** The 2024 annual report gives "公司中文全称 苏州天弘激光股份有限公司 Suzhou Tianhong Laser Co., Ltd.",
  founded 2001-01-09, registered at 江苏省苏州市工业园区唯亭镇通和路 66 号 (No. 66 Tonghe Road, Weiting Town, Suzhou
  Industrial Park, Suzhou, Jiangsu) [maker 35].
  - It has companies in Wenling (Zhejiang) and Huizhou (Guangdong), and a laser-source company, 苏州衡快激光科技有限公司
    (Suzhou Hengkuai Laser Technology), at the Suzhou address [maker 66].
  - Its sites are [tianhonglaser.com](https://www.tianhonglaser.com) (Chinese),
    [en.tianhonglaser.com](https://en.tianhonglaser.com) (English) and an older export site, cnthlaser.com [shows 34].
- **Listing and size.**
  - It has been on China's NEEQ since 2014-01-24, code 430549, base tier, with CNY 72.32 million of registered capital
    [maker 32, 35].
  - Its products are battery and EV-motor production lines, laser welding and fine-processing machines, and laser
    metal AM machines [maker 35]. Made-in-China shows its laser cutting, marking and welding machines [prices 16].
  - 2024 revenue was CNY 327,428,241.35. "激光金属增材制造设备及加工" (laser metal additive manufacturing equipment and
    processing) was CNY 8,258,412.39 of that, about 2.5 %, at a 49 % gross margin [regulatory 57; openness 97].
  - For 2025, Nanjixiong reports from the annual report "激光金属增材制造设备及加工业务实现收入 2121.54万元，较上年同期的826万元猛增
    156.89%" (laser metal AM equipment and processing earned CNY 21.2154 million, up 156.89 % from CNY 8.26 million),
    "主要得益于成功开拓海外医疗齿科行业市场" (mainly from opening the overseas medical/dental market) [openness 69].
  - The maker's YouTube channel shows "10 Units of LM100D-LITE Heading to the Philippines" [openness 78].
- **The metal-AM subsidiaries.**
  - The board approved 苏州蔺沐增材技术有限公司 (Suzhou Linmu Additive Technology Co., Ltd.) on 2024-08-07, with RMB 50
    million of registered capital, saying "公司拟布局金属激光 3D 打印业务市场" ("the company plans to enter the metal laser 3D
    printing market") [prices 19].
  - A Xi'an print-service company, 蔺沐（西安）增材制造有限公司, opened on 2024-10-21 [shows 94; maker 35]. Linmu had no
    revenue in 2024 [regulatory 57].
  - The maker's own article of 2026-09-10 names the machine "LIMN 3D LM-M100D Lite（牙科金属打印专用）" ("LIMN 3D LM-M100D
    Lite (dedicated dental metal printer)") and credits it to 蔺沐增材 [maker 67]. So "LiMN" is Linmu's brand. Renders
    and one Alibaba listing spell it "LINMU" or "LIMU" [maker 49; shows 510; prices 12].
- **Sales.** "产品销售模式采用直销为主，部分标准化设备则通过代理模式实现" ("sales are mainly direct; some standardized
  equipment is sold through agents") [regulatory 57]. The annual report names no agent.

### 1.2 The line, matched to Mastrex's models

| Tianhong model (maker's data) | Build | Laser | Machine, weight | Supply | Maker's price, 1–3 units, FOB | Mastrex match | Mastrex list |
|---|---|---|---|---|---|---|---|
| LM-M100D Lite [maker 7, 19] | Ø100 × 80 mm | 300 W (500 W option on the Chinese page) | 600 × 640 × 900 mm, 150 kg | 220 V | $18,000 [prices 11] | MX100: Ø100 × 80, 300 W, 600 × 640 × 900 mm, 125 kg, 120 V [maker 12] | $39,000 |
| LM-M100D, dental [maker 20] | Ø120 × 100 or Ø100 × 80 mm | 300 W | 700 × 700 × 1300 mm, 180 kg | 220 V [prices 34] | $33,000 [prices 13] | MX120: Ø120 × 100, 300 W, 700 × 700 × 1300 mm, 180 kg, 120 V [maker 39] | $49,000 (April 2026) |
| LM-M120D Lite [maker 8] | Ø120 × 100 mm | 500 or 1000 W | 650 × 600 × 930 mm, 180 kg | 220 V | not found | none clear | |
| LM-M150 / TH-M150 [maker 9] | 153 × 153 × 120 mm | 500 W | 1000 × 730 × 1788 mm, 0.8 t | 380 V, 4.1 kW | $25,000 [prices 10] | MX150: 150 × 150 × 120 (April) or × 170 (October), 500 W, 960 × 730 × 1790 mm, 800 kg [maker 14, 40] | $89,000 |
| LM-M280 / TH-M280 [maker 18] | 286 × 286 × 380 mm | 1 or 2 × 500 W | 2.1 t | 380 V, 14 kW | $96,000 (March 2026 capture) [prices 8] | 3DPrint.com compares it with the MX280 [lead 4]; the MX280 is gone from Mastrex's menu | |
| LM-M400 / TH-M400 [maker 18] | 406 × 406 × 450 mm | 1, 2 or 4 × 500 W | 4.2 t | 27 kW | $179,000–207,000 (March 2026 capture) [prices 8] | MX400: 420 × 350 × 400 mm, 4 × 500 W, 4,200 kg [shows 514] | not priced |
| LM-M800 [maker 18] | 807 × 607 × 900 mm | 4, 6 or 8 lasers | | | not found | MX800: 800 × 600 × 900 mm (Vulcan, 2025) [shows 534] | not priced |

The MX100 PRO (100 × 100 × 80 mm, 500 W) matches no published Tianhong build; the LM-M100D Lite's 500 W option is
round. The maker's AM page also lists the LM-M250G (green laser) and the LM-S400 (shoe molds) [maker 6]. It lists no
"LM-110D" or "LM110DLite", and a search for those names found nothing [maker 31].

### 1.3 Is the MX100 the LM-M100D Lite?

For:

- **The same numbers.** Both companies' web pages give the same machine size, 600 × 640 × 900 mm:
  - the maker: "Machine size | 600*640*900mm | Forming dimensions | φ | 100*80 | Laser power | 300w" [maker 19; lead 2];
  - Mastrex: "600x640x900mm" [maker 12; lead 3].

  The build, laser, layer range and scan speed match too. Mastrex's catalogs give 560 × 560 × 800 mm [maker 13, 41],
  close to the 55 × 55 × 80 cm on the maker's Alibaba listing [prices 31]. The Chinese page gives
  "L(630)xW(600)xH(850)" [maker 7].
- **The same face.** The launch images of Vulcan, Mastrex's former name, show the smallest machine with the
  LINMU-badged LM-M100D Lite's front, recolored dark gray [maker 56; shows 535]. That front is on the maker's renders
  [maker 49; shows 510]: a top band with a centered touchscreen, a latched window, a row of round buttons with a laser
  warning triangle, a lamp on top, and a separate low cabinet.
  - Vulcan's MX-280 and MX-400 copy the TH-M400's layout too [maker 56].
  - In the one photo of a real MX100 (3DPrint.com, RAPID + TCT 2026), the outer shell is new. The open chamber door
    has the render's green laser-filter window, two hinge blocks on the left and a latch on the right [maker 82].
  - Mastrex's current render is a restyled skin [shows 503].
- **The same family.** The MX120 matches the maker's dental LM-M100D in size and weight. The MX150 matches the
  LM-M150 (the English page's 960 × 730 × 1788 mm against Mastrex's 960 × 730 × 1790) [maker 65, 74]. The MX300 and
  MX400 weigh what the LM-M280 and LM-M400 weigh, 2,100 and 4,200 kg [maker 61, 62]. Vulcan's MX800 (800 × 600 ×
  900 mm) matches the LM-M800 (807 × 607 × 900 mm) [shows 534].
- **The press and Mastrex.**
  - VoxelMatters corrected its Vulcan launch story: "this article has been modified from its original version on
    October 18th to reflect the fact that Vulcan is a US-based entity reselling Chinese-made systems and not a local
    US-based hardware manufacturer as originally stated" [maker 27].
  - vulcanusa.com now redirects to mastrex.com, at the same Mount Laurel address [maker 94, 95].
  - Mastrex's founder told 3DPrint.com: "We have suppliers from China, like any other OEM" and "Entry-level models,
    MX150 and smaller, use lasers from China as standard, with IPG and Scanlab optional. We are developing our own
    firmware/control software." [maker 24]

Against, or unknown:

- **Weight and supply differ.** The MX100 is 125 kg at 120 V; the LM-M100D Lite is 150 kg at 220 V. 3DPrint.com
  noticed that "Mastrex systems are remarkably lighter than Tianhong ones" [maker 24].
- **No statement or nameplate.** No photo of a nameplate or the inside was found, and neither company says the two
  are the same machine. Mastrex says its machines are "Designed, Assembled, and Tested in the U.S." [maker 79]. The
  weight and the supply show that something was changed. "Sourced and adapted" fits the evidence as well as a plain
  rebadge.
- **The comparison images.** The maker's image server refused hotlinks [maker 23], so the comparison uses renders
  hosted elsewhere (FOBShanghai, TCT Asia) and the press images. They are linked, not copied here.
- **The order of launches is odd.** Vulcan launched the MX100 at "from $39,000" in October 2025 [maker 26; shows 534].
  The maker's TCT Asia 2026 entry tags the LM-M100DLite "全球首发 / 亚洲首发" ("world premiere / Asia premiere")
  [shows 14]. The tag is the exhibitor's own; it may mark an update.

## 2. Prices: the maker, other sellers and Mastrex

Every price below is as listed. CNY figures use the ECB reference rates of 2026-12-11 (6.6806 CNY per dollar,
[`fx.py`](fx.py)). The maker's Alibaba pages give `tradePriceType` FOB and no tax line (an export sale)
[prices 31–35]. None states the port; the maker's Made-in-China profile gives Shanghai, with FOB, CFR or CIF terms,
T/T or L/C payment and a 1–3 month lead time [prices 16].

| Seller | Model | Price as listed | CNY | Terms and what is included | Source (read, UTC) |
|---|---|---|---|---|---|
| The maker, Alibaba.com listing 1601396045022 | "Metal 3d Printer for Dental Prosthesis LM-M100DLite" | US$18,000 for 1–3; $17,000 for 4–5; $16,000 for 6 or more | 120,251 | FOB; Ø100 × 50 or × 80 mm at one price; "IPG Fiber Laser"; 220 V; 1-year warranty (free parts, online support); lead time 20 days for 1–3 | [prices 11, 31] (03:43, 03:49); [lead 1] (04:01) |
| The maker, listing 10000024464694 | "LM-M100D Litepiocreat Dental 3D Printer" | US$18,000 / $17,000 / $16,000 | 120,251 | FOB; as above | [prices 14, 32] (03:43, 03:49) |
| The maker, listing 1601406790842 | "Professional Tianhong LIMU-100DLite Desktop Metal 3D Printer" | US$20,000 for 1–2; $19,000 for 3–5; $18,000 for 6 or more | 133,612 | FOB; lead time 31 days | [prices 12, 33] (03:43, 03:49) |
| SourceReady (a sourcing aggregator), capture of 2026-03-16 | LM-M100DLite and LIMU-100DLite | US$20,000 | 133,612 | MOQ 1, 220 V, 1-year warranty | [prices 8] (03:42) |
| The maker, listing 10000024450738 | LM-M100D (dental) | US$33,000 / $32,000 / $31,000 | 220,460 | FOB; "Ready to Ship", 7 days; Ø120 × 100 or Ø100 × 80 | [prices 13, 34] (03:43, 03:49) |
| The maker, listings 1601349968123 and 11000019722605 | TH-M150 | US$25,000 / $23,000 / $20,500 | 167,015 | FOB; 380 V; lead time 30 days | [prices 10, 28, 35] (03:43–03:50) |
| Mastrex (Mount Laurel, NJ), October 2026 catalog | MX100 | $39,000 | 260,543 | installation, training, transport, touchscreen PC, 3 build plates, tools; 2-year warranty | [maker 13, 14] |
| Mastrex | MX100 PRO, MX150 | $49,000; $89,000 | 327,349; 594,573 | as the MX100 | [maker 14] |
| Mastrex, April 2026 catalog (Tech-Labs copy) | MX120 | $49,000 | 327,349 | as the MX100 | [maker 39, 40] |

**Other sellers.** No other seller or rebrand of a Tianhong machine was found, in the US or anywhere else
([section 8](#8-other-sellers-and-look-alikes)). Tech-Labs, a US education distributor, sells Mastrex's machines
and shows no price, only "Get a Quote" [maker 38; lead 6]. Vulcan was Mastrex's earlier name [maker 37]. The machines 3DPrint.com grouped with Mastrex are other
makers' designs: Riton's MLAB ($65,000 from a US dental dealer), Matrix's SLM 120D ($24,888 on Alibaba), FastForm's
DeskFab X1 and Avimetal's MT100.

**Procurement notices.** No Chinese government, university or hospital award notice (中标公告, 成交公告) for a Tianhong or
LiMN printer was found. ccgp.gov.cn blocked the runner on the first request [prices 18]. ebnew.com's tender search
found only laser welders and a tube cutter for "天弘激光", and nothing for "蔺沐" or "LM-M100D" [prices 40]. Search extracts
found no award either [prices 42], and neither did Edison
([`edison/tianhong-lm-m100d/answer.md`](edison/tianhong-lm-m100d/answer.md)).

**For scale.** At TCT Asia 2025, Chinese desktop dental LPBF machines were "priced around 100,000 CNY" (about
$15,000) [prices 46].

## 3. Landed and all-in in CB 154

`landed.py` costs each machine with `commercial.evaluate()`, the function that writes `options.csv`, so its totals
are `options.csv`'s. `commercial.py` costs a new machine from abroad by air only; `landed.py` also runs ocean. Every
line, low / expected / high, is in [`out/landed.csv`](out/landed.csv), and the tables are in
[`out/landed.md`](out/landed.md).

### 3.1 Duty

| Part | Rate | Source |
|---|---|---|
| Column 1 rate, HTS 8485.10.01.00, "Machines for additive manufacturing: By metal deposit" | 2.5 % | USITC HTS, 2026 Revision 24, current since Dec 7 [import 1–3] |
| Section 301 List 3, heading 9903.88.03 (chapter 99, U.S. note 20(f) lists 8485.10.01; no exclusion) | 25 % | [import 9, 10] |
| Section 301 forced-labor action, heading 9903.05.31, entries from 2026-07-24 | 12.5 % | CBP CSMS # 69326983; 91 FR 47318 [import 6, 7, 11] |
| **Total, on the price paid** | **40 %** | stacks per U.S. note 52(a) [import 12]; a tariff calculator agrees [import 44] |

`commercial.py` applies 37.5 / 40 / 45 % (low / expected / high), so the import line for the LM-M100D Lite is about
$8,700, expected. What no longer applies:

- the IEEPA duties, which stopped for entries from Feb 24, 2026 [import 14];
- the Section 122 surcharge, which expired at the end of July 23, 2026 [import 15];
- Section 232: the robotics and industrial machinery investigation ended in negotiations, with no tariff
  [import 13].

The risk is upward. USTR proposed a further Section 301 action on Dec 3, 2026, which would add 7.5 points, or 27.5
under its alternative [import 17, 72]. Hearings start Jan 25, 2027.

### 3.2 Freight, entry and fees

`commercial.py`'s freight bands look high against this month's market:

| Mode | `commercial.py` (low / exp / high) | This month's rates, built up for a 150 kg crate | Source |
|---|---|---|---|
| Air | $2,000 / $3,500 / $6,000 | $1,500 / $2,500 / $3,900; $10.33 per kg China–North America | [import 30, 33, 59] |
| Ocean LCL | $1,500 / $2,500 / $4,000 | $660 / $1,200 / $2,550; $477 per CBM Shanghai–Los Angeles | [import 47, 62, 33] |

So the direct options are about $1,000 cheaper than the tables here show. Entry and fees:

- A formal entry and a bond are required [import 20, 21].
- MPF is 0.3464 %, with a minimum of $34.58 and a maximum of $670.86 for FY2027 [import 18]. `commercial.py` carries
  FY2026's limits, which makes no difference at these prices.
- HMF is 0.125 %, on ocean only [import 19].
- Published broker price lists come to about $1,000 for a $27,500 machine, including a 5 % fee on duty the broker
  advances [import 26, 56]. `commercial.py` carries $400 / $700 / $1,200.
- Provo's sales and use tax is 7.45 % in both the October 2026 and January 2027 charts [import 35, 36].

### 3.3 All-in

Expected values. The low–high ranges are in the next rows and in [`out/landed.csv`](out/landed.csv).

| Line | MX100 (US) | LM-M100D Lite, air | LM-M100D Lite, ocean | MX120 (US) | LM-M100D, air |
|---|---|---|---|---|---|
| Machine (price × price-basis factor) | $39,000 | $19,800 | $19,800 | $49,000 | $36,300 |
| Freight to CB 154's dock | $1,500 | $3,500 | $2,500 | $1,500 | $3,500 |
| Duty, MPF, HMF, broker | $0 | $8,689 | $8,713 | $0 | $15,346 |
| Rigging | $500 | $500 | $500 | $500 | $500 |
| Facilities electrical | $3,000 (120 V, 35 A) | $2,500 (two-pole) | $2,500 | $3,000 | $2,500 |
| Install visit, argon hookup, lab safety items, labor | $7,368 | $7,368 | $7,368 | $7,368 | $7,368 |
| Consumables, sales tax, contingency | $9,983 | $7,509 | $7,411 | $11,803 | $11,177 |
| **All-in** | **$61,352** | **$49,866** | **$48,793** | **$73,171** | **$76,691** |
| All-in, low–high | $51,639–80,551 | $37,276–75,687 | $36,751–73,518 | $62,867–92,962 | $61,250–107,202 |
| Machine in hand, days | 44 | 86 | 116 | 44 | 79 |
| First print, weeks (low / exp / high) | 4.6 / 12.0 / 30.6 | 7.9 / 17.9 / 39.3 | 11.1 / 22.1 / 45.0 | 4.6 / 12.0 / 30.6 | 6.1 / 16.9 / 39.3 |

Outside every total, as in the commercial study, are the field evaluation (about $6,000) and the exhaust run
($800).

**Basis.** The maker's price is costed as a "from" price: one price covers both build heights, and the three listings
run $18,000–20,000. That puts the machine at $18,000 / $19,800 / $22,500. The lead time is 3–13 weeks: the listing
says 20 days, the company profile 1–3 months.

### 3.4 What a direct import adds

`commercial.py` costs any imported machine the same way, so the items below are not in `options.csv`. These are this
study's estimates, with `commercial.py`'s 10 % contingency added on top:

| Item | Low | Expected | High | Why |
|---|---|---|---|---|
| The maker's engineer on site to commission it (air fare, hotel, visa, service days), on top of `commercial.py`'s install line | $0 | $4,000 | $12,000 | The listings offer online support only. Low: commissioning by video |
| A 60 Hz chiller and 60 Hz motors, ordered with the machine | $0 | $500 | $3,000 | China's grid is 50 Hz. Chiller makers sell 50 Hz and 60 Hz versions, chosen at order [regulatory 60, 61], and a 50 Hz single-phase motor may not start properly on 60 Hz [regulatory 62, 63] |
| A 208-to-230 V buck-boost transformer, if CB 154's two-pole circuit is 208 V | $0 | $800 | $1,500 | A 208Y/120 V service gives 187–218 V at the outlet [regulatory 65], up to 15 % under 220 V |
| Spares bought with the machine (windows, recoater blades, filters, seals) | $500 | $1,500 | $3,000 | No US stock or service center found for the maker |
| The second warranty year, as an expected cost of a laser, scanner or controller fault | $0 | $500 | $6,000 | A part from China by air, with about 40 % duty and an entry; downtime not costed. Mastrex's catalogs promise 2 years, but its earlier generic warranty covered the laser source and its power supply for 1 year only [regulatory 102] |
| **Sum** | **$500** | **$7,300** | **$25,500** | |

With these, the LM-M100D Lite by air comes to **$58,000 ($38,000–103,500)**, against the MX100's $61,500
($51,500–80,500). The same items would apply to the other imports in `options.csv` (the FastForm X1, Matrix SLM 120D,
ZRapid and metalONE), so they don't change how those rank against each other.

### 3.5 Time

By air, the machine is in hand 86 days after the order, against 44 for the MX100. First print is 17.9 weeks
expected, against 12.0. By ocean it is 22.1 weeks. An order placed mid-December with a 3–13 week lead would ship
around Lunar New Year (Saturday, February 6, 2027). Many Chinese companies close from its eve to the seventh day
[lead 5], and forwarders are busy for weeks around it. A maker
without an FDA report would add at least a month: FDA asks for the report a month before import [regulatory 34].

## 4. What a direct import needs and lacks

<!-- regulatory worker's final findings to be merged here -->

### 4.1 FDA/CDRH

- **What entry needs.** A laser product needs Form FDA 2877 at entry; CBP's system declares it as affirmation RB1
  with the report's accession number [regulatory 29; import 41]. Declaration B1 reads "COMPLY WITH THE PERFORMANCE
  STANDARDS … COMPLIANCE DOCUMENTED IN: … ACCESSION NUMBER of Report … Name of MANUFACTURER OF RECORD"
  [regulatory 29].
  - Without a report, declaration C allows a noncompliant product in "only for research, investigations/studies,
    demonstration or training", under a Temporary Import Bond, then export or destruction.
  - Declaration D allows it in to be "brought into compliance with standards under FDA supervision" under an approved
    plan. It is "also made for failure to provide reports, failure to certify" [regulatory 29].
  - An uncertified product is refused, then destroyed or exported, unless FDA grants a petition to bring it into
    compliance [regulatory 20; import 38].
- **Who is responsible.** FDA counts importers as manufacturers: "any person engaged in the business of
  manufacturing, assembling, or importing electronic products" [regulatory 34]. Every foreign maker must name a
  permanent US resident as its agent before offering a product for import, under 21 CFR 1005.25 [regulatory 20].
  The report covers the worst hazard inside, so a Class 1 machine with a Class 4 laser reports as Class 4
  [regulatory 21].
- **What was found.** No FDA record exists for Tianhong, LiMN, Mastrex or Vulcan:
  - none on the red lists of Import Alerts 95-04 or 95-05 [regulatory 12, 14];
  - none of the 276,459 import refusal lines from 2014 to November 2026 [regulatory 16];
  - FDA publishes no lookup of report accession numbers [regulatory 31, 34].

  The absence of refusals says nothing about a report: a product never shipped to the US leaves no record. FDA does
  refuse Chinese laser machines for missing reports ("NO REGISTR-476": "no reporting has been provided"), 54 laser
  cutters since 2024 among them [regulatory 16].
- **Mastrex.** Its pages and catalogs state no laser class, accession number, UL, ETL or CE listing
  [regulatory 46–51, 76–79]. 3DPrint.com saw ISO 9001, CE and FDA logos on its site in September 2026 [maker 24];
  they are gone now [regulatory 76].

### 4.2 Listing

No UL, ETL, CSA or TÜV record was found for Tianhong, LiMN or Mastrex.

- Intertek's directory lists none of them [regulatory 53].
- UL Product iQ blocked the runner [regulatory 54].
- TÜV Rheinland's Certipedia was down [regulatory 56].
- The maker's honors page lists Chinese government titles only [regulatory 39].

OSHA accepts electrical equipment that an NRTL lists, or, for a kind no NRTL lists, equipment inspected by the
authority having jurisdiction [regulatory 67, 68]. The IFC §319.3.2 field evaluation in the safety gate applies
either way.

### 4.3 The safety gate's three items

The safety gate needs three things. No page from the maker or from Mastrex gives any of them:

- LAS-03: the viewing window's OD at 1064–1070 nm;
- LAS-07: the interlock circuit's ISO 13849-1 PL;
- LAS-13: a Class 1 statement at full laser power, which would settle what is reachable through the window.

The maker's spec tables, honors page and annual report state no laser class, window or interlock [regulatory 35,
36, 39, 40, 43, 57]. Mastrex's catalogs and FAQ don't either; the FAQ requires "laser safety protocols and PPE" for
all operators [regulatory 78]. Both options fail these three items as documented and pass once documented, as the
MX100 row already does.

### 4.4 Power

- **Voltage.** The maker publishes 220 V for the LM-M100D Lite, LM-M100D and LM-M120D Lite, and 380 V for the LM-M150
  [regulatory 36, 40, 41; prices 31]. It publishes no frequency or current. Mastrex lists the MX100 at 120 V.
- **What that means.** The maker can apparently build other voltages, but the only published 120 V version is
  Mastrex's.
- **In CB 154.** A 220 V machine needs a two-pole circuit, 1PA-3,5 if it is free. If the panel is 208Y/120, it may
  also need a buck-boost transformer; the chiller must be the 60 Hz version.

### 4.5 Warranty, spares and service

- **Warranty.** The maker's listings give 1 year, "free parts replacement + online support" [prices 31; regulatory
  44, 45]. Mastrex gives 2 years, "Free On-Site Installation and Training" and "Lifetime Support", with US-based
  support [regulatory 51].
- **Service.** No US office, distributor or service center was found for the maker. It exhibited at RAPID + TCT 2025
  in Detroit [shows 34].
- **A failed laser or scanner.** Neither is named, so the route is the maker:
  - for a Chinese part, a swap shipped from China by air, with a formal entry and about 40 % duty on the part;
  - SCANLAB repairs only at its own plant, under an RMA [regulatory 69, 70];
  - Raycus lists no US service center [regulatory 71];
  - JPT lists a US e-mail contact only [regulatory 73];
  - IPG has US service staff [regulatory 74].

### 4.6 Software language

The maker's software, TH-3D print, appears on both its English and Chinese pages [maker 7, 19]. No screenshot or
manual was readable to check the interface language; the maker's 54.5 MB brochure sits behind a login
[regulatory 37, 38].

## 5. Openness

<!-- openness worker's final findings to be merged here -->

- **Software.** The maker's own software is "TH-3D print", described as "天弘自主研发" (developed by Tianhong itself) on
  every current model page [openness 6–9, 15, 17, 18, 45, 46].
  - The English LM-M100D Lite page: "Up to 100 slicing parameter settings … completing all slicing processes with one
    click" [openness 15]. So the machine slices STL files itself.
  - The older dental LM-M100D page: "Control software: Tianhong customized", and "Data processing software: Magics,
    Mange (provided by the client)", so Magics is supported if the customer brings the licence [openness 16].
- **Parameters.** The only explicit "open" claim is for the green-laser LM-M250G: "开源系统开放更多参数设定" ("an
  open-source system opens more parameter settings") [openness 5, 9]. The Formnext 2026 news offers universities "a
  flexible, open printing platform" [openness 14].
  - No page says whether power, speed, hatch, layer thickness and scan strategy can be edited per part or region, and
    none says they are locked.
  - Mastrex supports third-party build preparation (Netfabb, Magics, Fusion 360, 3DXpert) and says it is writing its
    own control software [maker 24].
- **Logs.** For the TH-M280, the maker claims "automatic generation of electronic version of the print report" and a
  per-layer log of "part temperature, chamber pressure, oxygen content, molding cylinder position, material cylinder
  position, powder spreading car position, processing time" [openness 46]. No export format is stated, and no
  melt-pool or layer camera is claimed for any model.
- **Controller, scanner and laser.** No maker page names the scanner card, scan head or laser [openness 7]. The
  sources disagree on the laser:
  - the Alibaba listings say "IPG Fiber Laser" [prices 31–35];
  - the 2024 annual report says "设备核心光源及部分器件定制国产品牌替代" ("the machines' core light source and some
    components have been replaced with customized domestic brands") [regulatory 57];
  - Mastrex's founder says Chinese lasers are standard on the MX150 and smaller [maker 24].

  Broker research cited in a search extract says Chinese AM makers are moving to domestic lasers (Raycus) and that
  JCZ leads galvo control [regulatory 59]; that is the industry, not this maker.
- **Published work.** Edison's literature search found no paper, thesis or patent that names a Tianhong or LiMN
  powder-bed machine, for aluminum or any other alloy. The Chinese papers it found name Farsoon, BLT and Aerospace
  Additive machines instead ([`edison/tianhong-lm-m100d/answer.md`](edison/tianhong-lm-m100d/answer.md)).
  Europe PMC and OpenAlex found Tianhong only in laser welding, texturing and cutting work [openness 32–34]. Baidu
  Scholar, Google Scholar and Wanfang blocked the runner [openness 25–30, 36, 37].
- **Patents.** The maker holds powder-bed patents from 2024–2025, all with 苏州天弘激光股份有限公司 as assignee [openness 48–54]:

  | Number | Filed | Status | Title (translation) | Covers |
  |---|---|---|---|---|
  | CN118107176A/B; WO2025194859A1 | 2024-03-19 | CN granted 2024-11-05 | 恒功率密度变焦斑的系统、方法及应用其的3D打印方法 (system and method for a variable spot at constant power density, and a 3D printing method using it) | beam shaping to change spot size at constant energy density |
  | CN118616736A | 2024-05-28 | application | 多重风场模组的打印仓装置及应用其的金属增材制造设备 (print chamber with multiple gas-flow modules, and metal AM equipment) | gas flow: three inlets at different heights |
  | CN222567181U | 2024-05-28 | utility model, granted 2025-03-07 | 不间断运行的过滤循环装置及应用其的金属增材制造设备 (uninterrupted filter-circulation unit, and metal AM equipment) | filtration: three stages, back-flush, twin waste canisters swappable mid-build |
  | CN119501098A | 2024-11-25 | application | 3D打印方法、激光输出装置及应用其的3D打印设备 (3D printing method, laser output device and 3D printer) | a CW laser for the core and a pulsed MOPA laser for skin cleaning |
  | CN120620646A | 2025-06-30 | application | 一种多激光3D打印设备 (a multi-laser 3D printing machine) | removable build module, powder-cleaning station, O₂ sensor purge |

## 6. The front

`listings.py` appends this folder's three rows to its listings, so `python3 commercial.py` costs them with the rest and
writes them to `options.csv` and `out/summary.md`. On the rerun:

| Option | All-in, expected (low–high) | First print, weeks | E8 bars a build | Front |
|---|---|---|---|---|
| `N-TH-M100DL`, LM-M100D Lite from the maker, by air | $50,000 ($37,500–75,500) | 17.9 (7.9–39.3) | 0 flat; one fits tilted 22° | **if documented** |
| `N-TH-M100D`, LM-M100D from the maker, by air | $76,500 ($61,000–107,000) | 16.9 (6.1–39.3) | 3 / 4 / 0 | no: the MX120 is cheaper and sooner |
| `N-TH-M150`, LM-M150 from the maker, by air | $93,500 ($69,000–141,000) | 18.4 (8.9–39.3) | 9 / 11 / 176 | no: the MX120 is cheaper and sooner and also makes bars |

- **`N-TH-M100DL` joins the front if documented.** It is the third-cheapest option on it, after the SnowPod ($17,500,
  47.3 weeks) and the Metal 1.0 kit ($23,000, 29.2 weeks). It is the cheapest new machine on it, ahead of the
  FastForm X1 ($58,500, 13.9 weeks) and the MX100 ($61,500, 12.0 weeks). No option left the front.
- **Its conditions:**
  - the seller documents what the gate asks of every bought machine but the XM200G: Class 1 at full power, the
    interlock's PL, and the window's OD;
  - the maker has an FDA laser product report for the machine, with the accession number to put on Form FDA 2877.
    Without the report, a direct import can't enter as a complying product (section 4.1).
- **With the direct-import items** ($58,000), it would sit level with the FastForm X1 ($58,500). The FastForm X1 is also an
  import and would need most of the same items.
- **Other effects of the rerun:**
  - The gate-source label in every row changed, from the old branch name to `desktop-lpbf/pareto/safety/gate.py`,
    since the gate is now on this branch; no number changed.
  - `out/front.png` shows the three new points unlabeled. `commercial.py` labels only the options in its `LABEL`
    dict, which this folder doesn't edit. `N-TH-M100DL` is the triangle at 17.9 weeks and $50,000.
  - `pareto/front/siblings.py` will read the new rows as design-space levels the next time the front is rebuilt.

## 7. Recommendation

**Neither, until a seller documents the machine. If the lab still wants this machine then, buy it from Mastrex.**

1. **It is one machine with one set of gaps.** Whoever sells it, the LM-M100D Lite fails LAS-03, LAS-07 and LAS-13
   until someone documents Class 1, the interlock and the window. Mastrex is the seller with the most to gain from
   doing so, and with US staff to do it.
2. **Buying direct saves little.**
   - The saving is about $11,500 expected on `commercial.py`'s basis. It is about $3,500 once the direct import's
     own costs are counted, and up to $14,000 at the low end. At the high end, the direct option costs $23,000 more.
   - For that saving the lab waits about 6 weeks longer, or 10 by ocean, with Lunar New Year in the way.
   - It becomes the importer of record, and so a manufacturer under FDA's rules, for a laser product with no known
     report.
   - It takes a 220 V/50 Hz build and a 1-year warranty with online support, instead of a 120 V machine with US
     installation, training and 2 years of warranty.
3. **Mastrex's price is mostly duty.** About $8,700 of its $21,000 premium over the maker's price is the 40 % duty
   and fees, and $3,500 is freight. Its remaining $9,500 pays for installation, the second warranty year and support.
   A direct purchase would also have to buy those, as section 3.4 does.
4. **When buying direct would make sense.** All four must hold:
   - the maker provides an FDA accession number for the LM-M100D Lite, its Class 1 documents and a 60 Hz build;
   - BYU Purchasing accepts a T/T payment to a Chinese seller;
   - the lab can wait until about April 2027 for a first print;
   - the lab accepts remote support.

   Even then, the saving is within the cost range.
5. **The larger machine is different.** The MX150's $89,000 is 3.6 times the maker's $25,000 for the LM-M150, a $44,000
   margin. If the lab ever wants a 150 mm machine with flat E8 bars, buying that one direct is worth costing
   properly. It needs 380 V three-phase power (about $20,000 of work in CB 154) and is off the front today.
6. **DoD money.** FY2026 NDAA §849 bars DoD from buying AM machines made in China (see the commercial study), so
   neither option fits DoD-funded work.

**Questions a person could put to the maker.** This study contacted no one; these are for a person to ask.

1. Is there an FDA/CDRH laser product report for the LM-M100D Lite, and what is its accession number? Who is the
   US agent under 21 CFR 1005.25?
2. Is the machine Class 1 at full power under IEC 60825-1 or 21 CFR 1040.10? Please send the report.
3. What is the viewing window's OD at 1064–1070 nm, and what is the door interlock's ISO 13849-1 category and PL?
4. Which laser, scan head and scanner card are inside?
5. Can it be built for 208–240 V at 60 Hz, or 120 V, as Mastrex's version is? What are the current and the chiller
   model?
6. In TH-3D print, can power, speed, hatch, layer thickness and scan strategy be set per part? Are the build logs
   exported, and in what format?
7. Is the $18,000 for the Ø100 × 80 mm build? What does it include: chiller, sieve, filter, software licence,
   crating?
8. Who services it in the US, and what do an on-site commissioning visit and a second warranty year cost?

## 8. Other sellers and look-alikes

<!-- shows worker's reseller findings to be merged here -->

| Machine | Seller found | Price | The same machine as a Tianhong? | Source |
|---|---|---|---|---|
| Mastrex MX100, MX120, MX150 (formerly Vulcan's MX Series) | Mastrex (NJ); Tech-Labs (US education distributor) | $39,000 / $49,000 / $89,000 | yes, by specs and render (section 1.3) | [maker 12–14, 38–41; shows 534, 535] |
| Riton MLAB (Riton 3D, Guangzhou) | 3DNA Dental (US distributor); Starcona Dental Supply (Miami) | $65,000, with an N₂ generator, furnace, cutter and vacuum | no: different screen, door and specs (100 × 80 mm, 250 W, 135 kg) | [shows 516, 517] |
| Matrix "New SLM 120D" (MTX-H120D; Hong Kong seller, made in Guangdong) | Alibaba | $24,888 for 1–4 | no: 700 × 700 × 900 mm, 200 kg, different cabinet | [shows 507, 508] |
| FastForm DeskFab X1 (美光(江苏)三维科技) | dealers in Ukraine and Taiwan | ₴1,607,894 (Ukraine) | no: its own maker, software and footprint | [shows 518–522] |
| Avimetal MT100 (中航迈特, Beijing) | Alibaba | a $2,900 deposit only | no: 675 × 675 × 920 mm, its own cabinet | [shows 525–527] |
| "Fluidform" | — | — | no metal LPBF company of that name found; probably FastForm | [shows 524] |

## 9. Trade shows

<!-- shows worker's final trade-show table to be merged here -->

| Show | Booth | Small machine shown | Source |
|---|---|---|---|
| TCT Asia 2024, Shanghai | not read | no: TH-M400 and TH-M150 printed live; TH-M250, TH-M280 and TH-M800 launched | [shows 80, 82, 83] |
| Formnext + PM South China 2024, Shenzhen, Aug 28–30 | Hall 13, C81 | no: TH-M400, TH-M150 | [shows 92, 6] |
| Formnext 2024, Frankfurt | 12.0-B62 | not stated | [shows 77, 66, 93] |
| RAPID + TCT 2025, Detroit, Apr 8–10 | 1320 | categories include "Dental" and "Metal Laser Sintering"; no products named | [shows 34, 36, 37] |
| TCT Asia 2025, Shanghai | 8.1 / 8C30 | no: the TH-S400 shoe-mold machine only | [shows 46, 104] |
| Formnext 2025, Frankfurt | 12.0-B18 | not stated | [shows 72] |
| TCT Asia 2026, Shanghai | 7.1 / 7Q55 | **yes: the LM-M100DLite**, "desktop" dental machine, "p100*80mm, laser power of 300W", "World Premier / Asia Premier" | [shows 7, 8, 13, 14] |
| Formnext 2026, Frankfurt, Nov 17–20 (as LiMN) | 11.0-C73 | **yes:** an "upgraded desktop metal 3D printer" with top powder feed, and a new "consumer-grade" metal printer; no model or price | [shows 17, 79] |

No show page gave a price. The Formnext 2026 news calls the consumer machine "高性价比 … 低成本入门" ("high value for
money … a low-cost entry") [shows 17]. A cheaper Tianhong desktop machine may be coming, but no price or date was
found.

## How this was read

- **From the Actions runner only.** Every page was read on 2026-12-13 from this job's GitHub-hosted runner, whose exit
  network is AS8075 (Microsoft). The tools were WebSearch, WebFetch, plain HTTP fetches without a proxy, and headless
  Chrome for screenshots. Nothing went through the lab Pi, its SOCKS tunnel or any other tailnet device, even where a
  site blocked the runner. Each block was screenshotted once and not retried ([Sites that blocked the runner](#sites-that-blocked-the-runner)).
- **No contact.** No form, inquiry button, chat, account, sign-in, quote request or cart was used. Prices are what
  public pages showed.
- **Six workers in parallel,** each searching in English and Chinese:
  - the maker and its line;
  - prices: the maker's stores, marketplaces and Chinese procurement notices;
  - trade shows and other sellers;
  - the import: classification, tariffs, freight, broker and tax;
  - regulatory and support: FDA/CDRH, NRTL listings, the gate's three items, voltage and warranty;
  - openness, papers and patents.

  An Edison `LITERATURE_HIGH` query ran alongside ([`edison/tianhong-lm-m100d/`](edison/tianhong-lm-m100d)). The
  shared web-search budget ran out at about 03:57 UTC. After that, the workers fetched only pages whose addresses
  they had.
- **The lead's cross-checks** are `[lead n]` rows: the maker's price and machine size, and Mastrex's size, re-read at
  04:01–04:02 UTC.
- **Quotes.** Chinese text is quoted verbatim from the page as fetched (not from a model's summary), with an English
  translation beside it. [`reads.csv`](reads.csv) has every page read: its time, how it was read, the result, what it
  showed, and the quote and translation.
- **Currency.** A price listed in USD is used as listed; the maker lists USD on Alibaba. CNY equivalents use the ECB
  reference rates of 2026-12-11, the latest before these Sunday reads: 7.2284 CNY and 1.0820 USD per euro, so 6.6806
  CNY per dollar. They come from [`../reads/ecb-eurofxref-2026-12-11.xml`](../reads/ecb-eurofxref-2026-12-11.xml)
  ([`fx.py`](fx.py)).
- **Rounding.** As in the commercial study: all-in figures to the nearest $500 in prose, exact figures in the CSVs;
  listing prices and constants as published.

## Sites that blocked the runner

<!-- table of block screenshots to be added -->

## Not found or not done

<!-- to be completed -->

## Files

| File | What it is |
|---|---|
| [`listings_tianhong.py`](listings_tianhong.py) | The three options as read (`LISTINGS_TH`), the aluminum evidence, the duty split, the Mastrex twins and the direct-import items; `../listings.py` appends them |
| [`landed.py`](landed.py) | Landed and all-in cost by air and ocean on `commercial.py`'s basis, beside the MX100 and MX120; writes `out/` |
| [`out/landed.md`](out/landed.md), [`out/landed.csv`](out/landed.csv) | Every cost line and time step, low / expected / high; the duty split; the direct-import items; the markup |
| [`plot_landed.py`](plot_landed.py), [`img/landed.png`](img/landed.png) | The chart above |
| [`fx.py`](fx.py) | ECB reference rates (CNY and USD per euro) |
| [`reads.csv`](reads.csv) | Every page read: area, row, URL, read time (UTC), method, result, what it showed, the original text and its translation |
| [`edison/tianhong-lm-m100d/`](edison/tianhong-lm-m100d) | The Edison literature query, answer, references, artifacts and full trajectory |
| [`img/`](img) | The chart and the block screenshots |

Run from `desktop-lpbf/pareto/commercial`: `python3 commercial.py`, then `python3 tianhong/landed.py` and
`python3 tianhong/plot_landed.py`.
