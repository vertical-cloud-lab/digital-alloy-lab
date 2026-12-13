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

1. **The maker is Suzhou Tianhong Laser Co., Ltd.** (苏州天弘激光股份有限公司), a laser equipment maker (battery and
   EV-motor production lines, laser welding, cutting and marking machines) founded in 2001 in Suzhou Industrial Park,
   Jiangsu, and listed on China's NEEQ (430549). Its powder-bed line dates from about 2023–24, after earlier DED and
   cladding work [openness 41, 54, 74]. In 2024 it set up a metal-AM subsidiary, Suzhou Linmu Additive Technology
   (苏州蔺沐增材技术有限公司, brand "LiMN"), but still sells mainly under its own name; LiMN's own revenue in 2025 was
   CNY 2.77 million [prices 103]. Metal AM was 2.5 % of its 2024 revenue, CNY 8.26 million of CNY 327.4 million
   [regulatory 57]. A trade report on its 2025 accounts puts it at CNY 21.2 million, up 157 % "mainly from opening the
   overseas medical/dental market" [openness 69].
2. **The MX100 is the LM-M100D Lite, as far as public specifications and images can show.**
   - The maker's English page and Mastrex's MX100 page give the same machine size, 600 × 640 × 900 mm, and so does
     the maker's 2026 video of the Lite [lead 2, 3; limn 33]. Both give the same Ø100 × 80 mm build and 300 W laser,
     and the maker's Chinese page the same 20–60 µm layers and 7 m/s scan speed [maker 7, 19].
   - The launch image of Vulcan (Mastrex's former name) shows the LM-M100D Lite's front layout, recolored. A photo
     of a real MX100 shows the same chamber door [maker 49, 56, 82; shows 535].
   - VoxelMatters corrected its Vulcan launch story to say that Vulcan resells "Chinese-made systems" [maker 27].
   - LiMN's "Join Us" page pins four companies on a world map as its "offices and teams", one of them SwiftShape LLC
     of Northvale, New Jersey, and pitches "Exclusive Regional Rights" to partners in general [limn 29]. In April
     2026 Mastrex's site ran a WordPress theme named "hello-theme-child-swift", carried SwiftShape LX30 blocks on its
     metal-printer and FX12 pages, and had its review widget set to sign replies "SwiftShape" [limn 52; lead 8]. So
     LiMN's one US company and Mastrex appear connected, though nothing public shows who owns what.
   - Two things differ: weight (125 kg against 150 kg, or 180 kg in the maker's 2026 brochure; the new LM-M100D Gen.2
     is 130 kg) and supply (120 V against 220 V).
   - Neither company says the two are the same machine. 3DPrint.com named the Tianhong model as "LM110DLite" [lead 4];
     the maker lists no such model, and a search found nothing [maker 31]. The repo's "LM-M100D Lite" is the right
     model.
   - The same check matches the MX120 to the maker's dental LM-M100D (700 × 700 × 1300 mm, 180 kg) and the MX150 to
     its LM-M150, by specs only ([section 1](#1-the-maker-and-its-small-machines)).
3. **The maker lists the LM-M100D Lite at US$18,000 FOB China** for one to three units (120,251 CNY at the ECB rate of
   2026-12-11), on its own Alibaba.com store, read six times today, the last at 08:04 UTC [prices 11, 31; lead 1, 9, 12,
   15]. That listing gives a 1-year warranty with free parts and online support, and names no installation or training.
   Mastrex lists the MX100 at $39,000, which includes installation, training, transport and a 2-year warranty. The
   maker's Made-in-China showroom asks as little as US$15,000 for a listing it describes with a 200 W laser, which would
   cut the all-in by about $5,500 [prices 117] ([`out/landed.md`](out/landed.md)). No other seller showing a Tianhong
   machine or its price was found besides Mastrex and its US distributors. LiMN's "Join Us" page lists four companies,
   in Ukraine, the UAE, Israel and New Jersey, with no machine or price, and the New Jersey one's own site shows no
   metal printer [limn 29, 31] ([sections 2](#2-prices-the-maker-other-sellers-and-mastrex) and
   [8](#8-other-sellers-and-look-alikes)).

   | Bought from | Price as listed | Landed at CB 154's dock | All-in (`commercial.py`) | With direct-import items | First print |
   |---|---|---|---|---|---|
   | Mastrex, MX100 | $39,000 | $40,500 | $61,500 ($51,500–80,500) | not needed | 12.0 weeks |
   | The maker, LM-M100D Lite, by air | $18,000 | $32,000 | $50,000 ($37,500–75,500) | $58,000 ($38,000–103,500) | 17.9 weeks |
   | The maker, LM-M100D Lite, by ocean | $18,000 | $31,000 | $49,000 ($37,000–73,500) | $57,000 | 22.1 weeks |
   | Mastrex, MX120 (April 2026 list) | $49,000 | $50,500 | $73,000 ($63,000–93,000) | not needed | 12.0 weeks |
   | The maker, LM-M100D (dental), by air | $33,000 | $55,000 | $76,500 ($61,000–107,000) | $84,500 | 16.9 weeks |

   "Landed" is the machine (at its price-basis factor), freight, 40 % duty, MPF and the broker. The direct-import
   items are this study's estimates of what a direct purchase needs beyond `commercial.py`'s basis: the maker's
   engineer on site, a 60 Hz chiller, a buck-boost transformer for a 208 V circuit, spares, and the second
   warranty year ([section 3.4](#34-what-a-direct-import-adds)).
4. **Most of the gap between $18,000 and $39,000 is the import, not Mastrex's margin.** Landed at a US dock by air, the
   maker's one-unit price comes to about $29,500. That leaves Mastrex about $9,500 (24 % of its list) for US delivery,
   installation and training, the second warranty year, support and margin, if it pays the one-unit price.
   - The MX150's $89,000 list is 3.6 times the LM-M150's $25,000, which leaves about $44,000 for the same items.
   - The MX120's April 2026 list of $49,000 was below the landed cost of the maker's $33,000 one-unit price for the
     dental LM-M100D, so Mastrex must pay the maker less than that; the maker's ladder goes down to $31,000 for six or
     more, which lands at about $47,700 [prices 13]. The MX120 is gone from Mastrex's October catalog [maker 14].
5. **The same machine has the same safety and documentation gaps either way.**
   - No page from the maker or from Mastrex states a laser class, the viewing window's OD at 1064–1070 nm, or the
     interlock circuit's rating. Without them, both fail safety-gate items LAS-03, LAS-07 and LAS-13 as documented.
   - No CSA listing was found for either. UL's directory blocked the runner, and the Intertek (ETL) directory that was
     read covers building products only. Absent a listing, the IFC §319.3.2 field evaluation applies to both. LiMN says
     its new Gen.2 is CE certified, but for this kind of machine CE is the maker's own declaration, and OSHA doesn't
     accept it.
   - No FDA record of any kind was found: no import alert, refusal or report number. FDA publishes no lookup of
     laser product reports.
   - Bought directly, BYU becomes the importer, which the law treats as a manufacturer. Entry needs the maker's report
     accession number on Form FDA 2877. Without one, the machine can only enter under bond, to be brought into
     compliance under an FDA-approved plan, or temporarily for research and then exported or destroyed
     ([section 4](#4-what-a-direct-import-needs-and-lacks)).
   - The maker publishes 220 V only, and China's grid is 50 Hz. The Alibaba listing gives a 1-year warranty and online
     support only; LiMN's FAQ, Chinese service page and news also promise on-site installation and training, unpriced
     [limn 5, 21, 44]. No US office, parts stock or service center was found. The warranty excludes damage from
     "使用非原厂耗材" ("use of non-original consumables"), while the FAQ allows third-party powder that meets the
     maker's particle-size and flowability standards [limn 7, 44].
6. **Openness: the maker claims it and a booth photo shows some of it, but neither seller documents it.**
   - The maker's own software, TH-3D print (an in-house C++/Qt Windows application), runs the machine. The Lite's
     February 2025 brochure shows an English build-prep screen branded "Shape X CAM" [limn 27]; for the dental LM-M100D,
     build preparation runs in Magics or VoxelDance on the buyer's license [openness 16].
   - The maker's 2026 English brochure for the Lite offers an "Open API interface, supports secondary development".
     Its Chinese research page, which recommends the Lite, promises low-level adjustment of laser power, scan strategy
     and layer thickness [limn 12, 49].
   - A training slide photographed at the maker's 2026 Istanbul booth shows a machine-control program in English,
     presumably the maker's, with fields for fill power, speed, hatch distance, rotation angle and strip width
     [limn 36]. The photo names neither the program nor the machine, and no Lite manual, spec sheet or quote says
     which parameters a buyer may edit.
   - Mastrex promises "your preferred slicing software" and any powder, not open laser parameters, and says it is
     writing its own control software.
   - The maker claims a per-layer print report (O₂, pressure, temperatures, axis positions) for its larger machine,
     and the Gen.2's screen has a "日志" ("Log") tab; no export format is given [openness 46; limn 47].
   - Neither names the scanner card, scan head or laser. The maker's Alibaba listings say "IPG"; its 2024 annual report
     says the core light source was switched to customized domestic brands. LiMN's two websites name none in the
     pages read.
   - Edison and this study found no paper, thesis or conference paper that names a Tianhong or LiMN powder-bed
     machine, for aluminum or any other alloy ([section 5](#5-openness)).
7. **Front:** `N-TH-M100DL`, the LM-M100D Lite bought from the maker by air, joins the front if documented.
   - At $50,000 and 17.9 weeks it is the cheapest new machine on the front. Only the Metal 1.0 kit and the SnowPod
     are cheaper, and both are slower.
   - It joins on two conditions. The maker must document Class 1, the window's OD and the interlock's PL, as for
     every bought machine but the XM200G. The maker must also have an FDA laser product report (an accession number)
     for it.
   - `N-TH-M100D` and `N-TH-M150` are dominated: the MX120 and the MX100 PRO, among others, are cheaper and sooner
     than either and also make bars ([section 6](#6-the-front)).
8. **Recommendation: neither, until a seller documents the machine; then buy it from Mastrex, not from the maker.**
   - Bought directly, the same machine costs about $3,500 less, expected, once the direct-import items are counted
     ($11,500 less on `commercial.py`'s basis alone). At the $15,000 Made-in-China ask, for a listing that says
     200 W, the saving would be about $9,000.
   - For that, the lab waits about 6 weeks longer, becomes the importer of record for a laser product with no known
     FDA report, takes a 220 V machine with no published 60 Hz version, and gets 1 year of warranty with remote
     support (on-site visits unpriced) instead of 2 years with US installation and support.
   - A direct purchase makes sense only if all five of section 7's conditions hold: the maker supplies the accession
     number, the Class 1 documents and a 60 Hz build; it sells to the lab itself; BYU Purchasing accepts a T/T
     payment to a Chinese seller; the lab doesn't need the machine before about April 2027; and the lab accepts
     remote support. Even then, the saving is within the cost range.
   - LiMN's one US company appears connected to Mastrex (item 2). If it holds exclusive US rights of the kind LiMN
     offers partners, a direct order may be referred to it anyway; only the maker can say.
   - Openness doesn't separate them yet: the maker advertises open parameters and an API for research users, and
     Mastrex says it is writing its own control software ([section 7](#7-recommendation)).
   - The maker's $18,000 price is useful leverage with Mastrex. Since most of the $21,000 gap is duty and freight,
     ask Mastrex for its Class 1 documents and FDA accession number, not for a deep discount.
   - For DoD-funded work, FY2026 NDAA §849 rules out both, since both are made in China
     ([section 7](#7-recommendation)).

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
  - A trade report on the 2025 annual report gives Linmu's 2025 revenue as CNY 2.77 million and its net loss as CNY
    2.01 million [prices 103].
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
| LM-M100D Gen.2 (launched at Formnext 2026) [shows 153, 154] | Ø100 × 80 mm | 300 W | 700 × 650 × 900 mm, 130 kg | 220 V | not found | none yet | |
| LM-M120D Lite [maker 8; limn 13, 32] | Ø120 × 100 mm | 300/500 or 500/1000 W (its pages disagree) | 650 × 600 × 930 mm, 180 kg | 220 V | not found | none clear | |
| LM-M150 / TH-M150 [maker 9] | 153 × 153 × 120 mm | 500 W | 1000 × 730 × 1788 mm, 0.8 t | 380 V, 4.1 kW | $25,000 [prices 10] | MX150: 150 × 150 × 120 (April) or × 170 (October), 500 W, 960 × 730 × 1790 mm, 800 kg [maker 14, 40] | $89,000 |
| LM-M280 / TH-M280 [maker 18] | 286 × 286 × 380 mm | 1 or 2 × 500 W | 2.1 t | 380 V, 14 kW | $96,000 (March 2026 capture) [prices 9] | 3DPrint.com compares it with the MX280 [lead 4]; the MX280 is gone from Mastrex's menu | |
| LM-M400 / TH-M400 [maker 18] | 406 × 406 × 450 mm | 1, 2 or 4 × 500 W | 4.2 t | 27 kW | $179,000–207,000 (March 2026 capture) [prices 9] | MX400: 420 × 300 × 400 or 420 × 350 × 400 mm (both on its page) [maker 62]; 4 × 500 W, 4,200 kg [shows 514] | not priced |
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
  within 10 mm of the "55*55*80cm" in the maker's own July 2025 LM-M100D Lite brochure and on its Alibaba listing
  [shows 174; prices 31]. The Chinese page gives "L(630)xW(600)xH(850)" [maker 7].
  - The Lite's 2026 product video on LiMN's English site labels the machine "L: 600mm", "W: 640mm", "H: 900mm"
    [limn 33], Mastrex's figures exactly. The same site's product page gives 630 × 600 × 850 mm, and LiMN's Chinese
    page both "0.6m*0.635m*0.85m" and "L(630)xW(600)xH(850/930)" [limn 2, 43].
- **The same face.** The launch images of Vulcan, Mastrex's former name, show the smallest machine with the
  LINMU-badged LM-M100D Lite's front, recolored dark gray [maker 56; shows 535]. That front is on the maker's renders
  [maker 49; shows 510]: a top band with a centered touchscreen, a latched window, a row of round buttons with a laser
  warning triangle, a lamp on top, and a separate low cabinet.
  - Vulcan's MX-280 and MX-400 copy the TH-M400's layout too [maker 56].
  - In the one photo of a real MX100 (3DPrint.com, RAPID + TCT 2026), the outer shell is new. The open chamber door
    has the render's green laser-filter window, two hinge blocks on the left and a latch on the right [maker 82].
- **The same family.** The MX120 matches the maker's dental LM-M100D in size and weight. The MX150 matches the
  LM-M150 (the English page's 960 × 730 × 1788 mm against Mastrex's 960 × 730 × 1790) [maker 65, 74]. The MX300 and
  MX400 weigh what the LM-M280 and LM-M400 weigh, 2,100 and 4,200 kg [maker 61, 62]. Vulcan's MX800 (800 × 600 ×
  900 mm) matches the LM-M800 (807 × 607 × 900 mm) [shows 534].
- **A business link.** LiMN's "Join Us" page says "We're a distributed team / We have offices and teams all around
  the worid" [sic] and pins four companies on a world map, one of them SwiftShape LLC of Northvale, NJ. Lower down,
  it pitches partners "Exclusive Regional Rights: Gain priority access to your local market with protected
  distribution rights", without saying who holds them [limn 29]. SwiftShape's own site sells desktop CO₂ laser
  cutters and no metal printer [limn 31].
  - An April 2026 archive copy of Mastrex's "Metal 3D Printers" page ran a WordPress theme named
    "hello-theme-child-swift" and had its review widget set to sign replies "SwiftShape". Under the MX-400's
    "What's In the Box?" it carried a "SwiftShape LX30 Plus" block, template text from SwiftShape's LX30 page
    [limn 52].
  - In the same month Mastrex's fiber-laser FX12 page sat at `mastrex.com/product/swiftshape-fx12`, and its list of
    what is included ran on into the "SwiftShape LX30 Pro". The only manual the site listed was for the LX30
    [lead 7, 8; regulatory 101].
  - Mastrex's address is in Mount Laurel, NJ, not Northvale [maker 94], and its live home page shows none of this
    [limn 51].

  So in spring 2026 Mastrex's site was built from SwiftShape's shop setup, which suggests a shared operator or web
  team. Nothing public shows ownership or who buys from whom.
- **The press and Mastrex.**
  - VoxelMatters corrected its Vulcan launch story: "this article has been modified from its original version on
    October 18th to reflect the fact that Vulcan is a US-based entity reselling Chinese-made systems and not a local
    US-based hardware manufacturer as originally stated" [maker 27].
  - vulcanusa.com now redirects to mastrex.com, at the same Mount Laurel address [maker 94, 95].
  - Mastrex's founder told 3DPrint.com: "We have suppliers from China, like any other OEM" and "Entry-level models,
    MX150 and smaller, use lasers from China as standard, with IPG and Scanlab optional. We are developing our own
    firmware/control software." [maker 24]

Against, or unknown:

- **Weight and supply differ.** The MX100 is 125 kg at 120 V; the LM-M100D Lite is 150 kg at 220 V. The 2026
  brochure says 180 kg, and LiMN's Chinese page gives "150KG/180KG"; 180 kg is also the LM-M120D Lite's weight
  [limn 2, 12, 32, 43]. 3DPrint.com noticed that "Mastrex systems are remarkably lighter than Tianhong ones"
  [maker 24]. The maker's newer LM-M100D Gen.2 weighs 130 kg, but in a 700 × 650 × 900 mm frame [shows 154], so the
  MX100 matches neither version on both counts.
- **No statement or nameplate.** No photo of a nameplate or the inside was found, and neither company says the two
  are the same machine. Mastrex says its machines are "Designed, Assembled, and Tested in the U.S." [maker 79]. The
  weight and the supply show that something was changed. "Sourced and adapted" fits the evidence as well as a plain
  rebadge.
- **The comparison images.** The maker's image server refused hotlinks [maker 23], so the comparison uses renders
  hosted elsewhere (FOBShanghai, TCT Asia) and the press images. They are linked, not copied here.
- **The order of launches is odd.** Vulcan launched the MX Series "with prices starting at $39,000" in October 2025
  [maker 26; shows 534]. The maker's TCT Asia 2026 entry tags the LM-M100DLite "全球首发 / 亚洲首发" ("world premiere /
  Asia premiere") [shows 14]. The tag is the exhibitor's own; it may mark an update.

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
| Mastrex (Mount Laurel, NJ), October 2026 catalog | MX100 | $39,000 | 260,543 | installation, training, transport, touchscreen PC, 3 build plates, tools; 2-year warranty | [maker 13, 14, 38; regulatory 47] |
| Mastrex | MX100 PRO, MX150 | $49,000; $89,000 | 327,349; 594,573 | as the MX100 | [maker 14] |
| Mastrex, April 2026 catalog (Tech-Labs copy) | MX120 | $49,000 | 327,349 | as the MX100 | [maker 39, 40] |
| The maker, Made-in-China showroom (cntianhonglaser), two listings | LM-M100DLite | US$15,000; US$18,000 | 100,209; 120,251 | FOB, per the showroom's product list [lead 10]; the listings say "200W fiber laser", Ø100 × 50 or 80 mm, 55 × 55 × 80 cm, 220 V | [prices 116, 117] (04:34) |
| The maker, Made-in-China, two listings | "LM-M100D", with the Lite's specs (Ø100 × 50 mm, 55 × 55 × 80 cm, "Dual 200W") | US$17,000; US$19,000 | 113,570; 126,931 | port Shanghai; T/T or PayPal | [prices 112, 114, 115] (04:33) |
| The maker, Made-in-China, three listings | TH-M150 | US$25,000 | 167,015 | "light source: 200" (200 W; Alibaba says 500 W) | [prices 120, 121] (04:34) |
| The maker, Alibaba listing 1601422248852 | TH-M150 | US$22,500 (10 % off $25,000) | 150,313 | "Ready to Ship" | [prices 85] (04:07) |

- **The lowest ask.** The Made-in-China showroom's US$15,000 is the lowest public ask for the Lite, but for a
  listing that gives a 200 W laser and the Ø100 × 50 mm build, where Alibaba gives 300 W and a 50 or 80 mm build
  [prices 117, 31]. `options.csv` keeps the $18,000 Alibaba price, which matches the MX100's 300 W. Costed the same
  way, $15,000 would cut the all-in by about $5,500, to $44,500 ([`out/landed.md`](out/landed.md)). The showroom
  lists FOB, CFR, CIF, CPT and EXW terms and a lead time of one month off-season, 1–3 months in peak season
  [prices 119].
- **Re-read later.** At 05:58, 07:43 and 08:04 UTC, about 1.5 to 4.3 hours after the first reads, the maker's Alibaba
  listings, its Made-in-China showroom and Mastrex's MX100 page and October catalogs were re-read, and no price had
  changed [lead 9–17]. The last pass added the second Alibaba TH-M150 listing and the other two Made-in-China TH-M150
  listings, so every live listing in the table has been re-read at least once [lead 15, 16]; the SourceReady capture and
  the April catalog are dated documents. The showroom still had no LM-M100D Gen.2 listing [lead 13, 16]; the Alibaba
  re-reads opened only the listings.
- **Asks, not sale prices.** The Alibaba store, which also sells the maker's laser welders, markers and cutters,
  shows an online revenue band of "$50K-$100K" [prices 81]. A TH-M150 listing at $4,000 looks like a placeholder
  [prices 80, 81]. No listing date is shown.

**Other sellers.** No other seller showing a Tianhong machine or its price was found, in the US or anywhere else
([section 8](#8-other-sellers-and-look-alikes)). Mastrex's US distributors show no price: Tech-Labs, a US education
distributor, shows "Get a Quote" [maker 38; lead 6], and Ugogo3D and NeoMetrix show none [shows 574, 583, 584]. LiMN's
"Join Us" page gives no machine or price for its four companies (of their own sites, only SwiftShape's was read). Of the
two distributors named on the maker's Made-in-China profile, the Czech one's home pages show no Tianhong printer or
price, and no site was found for the Australian one [limn 29, 31; prices 114, 122, 123]. Vulcan was Mastrex's earlier
name [maker 37]. The machines 3DPrint.com grouped with Mastrex are other makers' designs: Riton's MLAB ($65,000 from a
US dental dealer), Matrix's SLM 120D ($24,888 on Alibaba), FastForm's DeskFab X1 and Avimetal's MT100.

**Procurement notices.** No Chinese government, university or hospital award notice (中标公告, 成交公告) for a Tianhong or
LiMN printer was found. ccgp.gov.cn blocked the runner on the first request [prices 18]. ebnew.com's tender search
found only laser welders and a tube cutter for "天弘激光", and nothing for "蔺沐" or "LM-M100D" [prices 40]. Search extracts
found no award either [prices 42], and neither did Edison
([`edison/tianhong-lm-m100d/answer.md`](edison/tianhong-lm-m100d/answer.md)).

**For scale.** At TCT Asia 2025, Chinese desktop dental LPBF machines were "priced around 100,000 CNY" (about
$15,000) [prices 46]. On Made-in-China, Procisio's Prs-M100 dental machine asks US$14,000–22,000, and a Wuhan seller
lists FastForm's DeskFab X1 model at US$16,800–18,800 [prices 126, 127].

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
- Section 232: the robotics and industrial machinery investigation led to negotiations, with no tariff so far
  [import 13].

The risk is upward. USTR proposed a further Section 301 action on Dec 3, 2026: tariffs of "up to 20 percent, net of"
the 12.5 % forced-labor duty, on goods not in its annexes, which include these machines. That would add up to 7.5
points, or up to 27.5 under its alternative [import 17, 72]. Hearings start Jan 25, 2027.

### 3.2 Freight, entry and fees

`commercial.py`'s freight bands look high against this month's market:

| Mode | `commercial.py` (low / exp / high) | This month's rates, built up for a 150 kg crate | Source |
|---|---|---|---|
| Air | $2,000 / $3,500 / $6,000 | $1,520 / $2,500 / $3,900; $10.33 per kg China–North America | [import 30, 33, 59] |
| Ocean LCL | $1,500 / $2,500 / $4,000 | $660 / $1,200 / $2,550; $477 per CBM Shanghai–Los Angeles | [import 47, 62, 33] |

So the direct options are about $1,000 cheaper than the tables here show. Entry and fees:

- A formal entry and a bond are required [import 20, 21].
- MPF is 0.3464 %, with a minimum of $34.58 and a maximum of $670.86 for FY2027 [import 18]. `commercial.py` carries
  FY2026's limits, which makes no difference at these prices.
- HMF is 0.125 %, on ocean only [import 19].
- Published broker price lists come to about $1,000 for a $27,500 machine (the TH-M150 at its price-basis factor),
  including a 5 % fee on duty the broker advances; for the LM-M100D Lite it is closer to `commercial.py`'s expected
  $700 [import 26, 56]. `commercial.py` carries $400 / $700 / $1,200.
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
| The maker's engineer on site to commission it (air fare, hotel, visa, service days), on top of `commercial.py`'s install line | $0 | $4,000 | $12,000 | The listings offer online support only; LiMN says installation takes 1–3 days, and that it sent three engineers from China to install two machines in Eastern Europe [limn 5, 21]. Low: commissioning by video |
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

The short version: the FDA entry and the power supply are problems only for a direct import. The safety gate's three
items and the electrical listing are the same gap for both routes. Support is thinner direct.

### 4.1 FDA/CDRH

- **What entry needs.** A laser product needs Form FDA 2877 at entry; CBP's system declares it as affirmation RB1
  with the report's accession number [regulatory 29; import 41]. Declaration B1 reads "COMPLY WITH THE PERFORMANCE
  STANDARDS … COMPLIANCE DOCUMENTED IN: … ACCESSION NUMBER of Report … Name of MANUFACTURER OF RECORD"
  [regulatory 29]. FDA asks for an imported product's report "at least one month before you present your products
  for import" [regulatory 34].
- **Without a report**, the routes are narrow [regulatory 15, 20, 22, 29]:
  - Declaration C lets a noncompliant product in "only for research, investigations/studies, demonstration or
    training", under a Temporary Import Bond, then it must be exported or destroyed. That is not ownership.
  - Declaration D lets it in to be "brought into compliance with standards under FDA supervision" under an approved
    plan (Form FDA 766). It is "also made for failure to provide reports, failure to certify", for occasional
    shipments only.
  - Otherwise FDA detains the entry, offers a hearing, and without an approved plan refuses it; it must then be
    exported or destroyed within 90 days.
  - A variance under 21 CFR 1010.4 allows alternative safety measures, not entry without a report, and the 1010.5
    exemption covers US Government use only.
  - False declarations on the form carry up to $10,000 or 5 years; civil penalties are $1,000 per violation, up to
    $300,000 [regulatory 29].
- **Who is responsible.** FDA counts importers as manufacturers: "any person engaged in the business of
  manufacturing, assembling, or importing electronic products" [regulatory 34]. So buying direct makes BYU the party
  that must hold the report, the certification label (1010.2) and the identification label (1010.3) [regulatory 22].
  Every foreign maker must name a permanent US resident as its agent before offering a product for import, under
  21 CFR 1005.25 [regulatory 20]. The report covers the worst hazard inside, so a Class 1 machine with a Class 4 laser
  reports in the Class IIIb/IV category [regulatory 21].
- **An IEC report is not enough on its own.** Laser Notice 56 lets a maker meet 21 CFR 1040.10 by conforming to
  IEC 60825-1 Ed. 3, but an import must still be certified, identified and reported to FDA [regulatory 27]. FDA's FAQ
  says neither the acknowledgement letter nor the accession number is an approval [regulatory 34].
- **What was found.** No FDA record exists for Tianhong, LiMN, Mastrex or Vulcan:
  - none on the red lists of Import Alerts 95-04 or 95-05 [regulatory 12, 14];
  - none of the 276,459 import refusal lines from 2014 to November 2026 [regulatory 16];
  - no device establishment registration (openFDA) [regulatory 96];
  - FDA publishes no lookup of report accession numbers [regulatory 31, 34]. Its import guidance says officers use
    the number "to query the CDRH computer data base to verify that the product being imported has been certified
    and reported", an internal check [regulatory 113]. Only the maker's CDRH acknowledgement letter can show one.

  The absence of refusals says nothing about a report: a product never shipped to the US leaves no record. Nor does
  the maker's RAPID + TCT 2025 booth: a noncompliant product may enter for a trade show under bond, and "Class IIIb
  and IV lasers may NOT operate (turn on product(s)) at trade shows" [regulatory 114]. FDA does
  refuse Chinese laser machines: 54 refusal lines for laser cutters since 2024, mostly charged NON STD-47 (not meeting
  the standard) and NO TAG-278 (no certification label), some NO REGISTR-476 ("no reporting has been provided")
  [regulatory 16]. Since March 2026, Import Alert 95-05 also lists Sino-Galvo, a
  Chinese scanner maker, for its own laser markers [regulatory 14].
- **Mastrex.** Its pages and catalogs state no laser class, accession number, UL, ETL or CE listing
  [regulatory 46–51, 76–79]. 3DPrint.com saw ISO 9001, CE and FDA logos on its site in September 2026 [regulatory 75];
  they are gone now [regulatory 76]. As importer, Mastrex carries the FDA duties for the MX100. Under 21 CFR
  1040.10(i), anyone "engaged in the business of manufacturing, assembling, or modifying laser products" who changes
  a certified product in a way that affects the standard "shall recertify and reidentify the product"
  [regulatory 23]. If Mastrex's 120 V build or its own control software changes the interlock or control logic, it
  would need its own report (this study's reading).

### 4.2 Listing and CE

No UL, ETL, CSA or TÜV record was found for Tianhong, LiMN or Mastrex.

- **CSA's Certified Product Listing**, searched through its own search service with known makers as a control, has
  none of them [regulatory 104].
- **Intertek's directory** lists none of them, but it covers building products only, so it would not list an LPBF
  machine anyway [regulatory 53].
- **Blocked or down:** UL Product iQ blocked the runner, TÜV Rheinland's Certipedia was down twice, and SGS's
  directory blocked it [regulatory 54, 56, 105, 106].
- **The maker's own pages** list Chinese government titles only, and its Made-in-China profile lists ISO 9001 only
  [regulatory 39, 92].
- **CE.** LiMN says the new LM-M100D Gen.2 "设备通过CE认证" ("is CE certified") [shows 153]; a DirectIndustry profile
  (seen only as a search extract) claims "EU CE certification" for the company [regulatory 3, 55]. No certificate,
  declaration of conformity or notified-body number was found for any Tianhong machine. For machinery outside Annex IV
  of the Machinery Directive, which lists no laser or additive machines, CE is the maker's own declaration after
  internal checks [regulatory 82, 83].
- **Aggregators.** SourceReady lists "ISO 9001, ISO 13485, CE, FDA, UL" for the maker, but its own data marks each
  one unverified [regulatory 89].

OSHA's NRTL FAQ says the CE mark "is unrelated to the requirements for product safety in the United States"; equipment
must carry an NRTL's mark or, for a kind no NRTL lists, be inspected by the authority having jurisdiction
[regulatory 67, 68, 107]. The IFC §319.3.2 field evaluation in the safety gate applies either way.

### 4.3 The safety gate's three items

The safety gate needs three things. No page from the maker or from Mastrex gives any of them:

- LAS-03: the viewing window's OD at 1064–1070 nm;
- LAS-07: the interlock circuit's ISO 13849-1 PL;
- LAS-13: a Class 1 statement at full laser power, which would settle what is reachable through the window.

The maker's spec tables, honors page and annual report state no laser class, window or interlock [regulatory 35,
36, 39, 40, 43, 57]. Its brochure download needs a login [regulatory 38]. Mastrex's catalogs and FAQ don't state
them either; the FAQ requires "laser safety protocols and appropriate PPE" for all operators [regulatory 78]. Its
only published manual is for a laser engraver, not the MX100 [regulatory 101]. The dental LM-M100D's screen monitors
"PLC connection status" and the emergency stop [openness 16], which is not by itself evidence of a PL d circuit.

For reference, Laser Notice 56 notes that IEC 60825-1 Ed. 3 "indirectly requires redundancy or safe-failure for
safety interlocks" [regulatory 27]. 21 CFR 1040.10(f)(2) requires redundant interlocks where one failure would allow
access above Class IIIa, and (f)(8) requires viewing windows to keep accessible radiation below the Class I limits
[regulatory 23].

Both options fail these three items as documented and pass once documented, as the MX100 row already does.

### 4.4 Power

- **Voltage.** The maker publishes "220V" ("电力消耗 220V") for the LM-M100D Lite and LM-M120D Lite, and 380 V for the
  LM-M150 [regulatory 35, 36, 40, 41]; its Alibaba listings give 220 V for the LM-M100D too [prices 31, 34;
  regulatory 108]. It publishes no frequency, current or tolerance, and no 110/120 V or 60 Hz version. LiMN's FAQ
  says "Typically 220V single-phase or 380V three-phase (depends on model)" and "Stable power supply (220V or 380V)",
  and the 2026 brochure gives a draw under 3 kW [limn 5, 6, 12]. Neither the English site's FAQ and 108 posts nor
  the Chinese site's product, service and news pages that were read mention 110/120 V or 60 Hz [limn 5, 6, 15, 43,
  44, 50]. Mastrex lists the MX100, and the MX120, at 120 V [regulatory 46–48, 50, 51]. The MX120's size and weight
  match the maker's 220 V machine, so either Mastrex re-specifies parts or the 120 V figure is wrong; only Mastrex
  can say.
- **Frequency.** A 50 Hz motor runs about 20 % faster on 60 Hz, and single-phase 50 Hz motors may not start properly
  [regulatory 63]. Fiber-laser chillers come in separate 50 Hz and 60 Hz versions (TEYU's CWFL "A" and "B")
  [regulatory 60, 61]. So the chiller, vacuum pump, fans and powder-handling motors must be ordered for 60 Hz.
- **In CB 154.** A 220 V machine needs a two-pole circuit, 1PA-3,5 if it is free. On a 208Y/120 panel, the
  utilization range is 187–218 V, the low edge for a "220 V" nameplate, so it may need a buck-boost transformer
  [regulatory 65]. Section 3.4 costs both. The 2026 brochure's draw of under 3 kW [limn 12] is under 14 A at 220 V,
  so a 20 A two-pole circuit would likely do, if the chiller is included in that figure; the brochure doesn't say.

### 4.5 Warranty, spares and service

- **The maker's terms.**
  - Its Alibaba listings give "1年质保" ("1-year warranty"), "免费配件更换，包含配件寄送费用和维修服务费用" ("free
    parts replacement, including parts shipping and repair service fees"), plus "免费更换零部件和在线技术支持" ("free
    replacement parts and online technical support") [regulatory 108; prices 31].
  - Its export site said "Tianhong laser provides one-year warranty and life-long maintenance service" and "We
    provide our customers with installation, commissioning and training services" [regulatory 94]. Who pays for an
    engineer to travel is not stated.
  - LiMN's FAQ: "We provide a 12-month warranty for all major components, including the laser, control system, and
    motion parts", with "free replacement for non-human-caused failures", remote support by video, remote desktop
    and e-mail, and downloadable "parameter packages" with "material parameter presets" [limn 4]. Installation
    "usually takes 1–3 days"; training courses run 1, 2–3 or 5 days, unpriced [limn 3, 5].
  - LiMN's Chinese service page adds a response "2小时内" ("within 2 hours") and a solution "24小时内" ("within 24
    hours"), and excludes from free repair damage from "使用非原厂耗材" ("use of non-original consumables") [limn 44].
    Its FAQ says "We support third-party powders as long as they meet our particle size and flowability standards"
    [limn 7]. Whether third-party powder voids the warranty is a question for the maker.
  - LiMN says an LM-M280 and an LM-M400 abroad were installed by three engineers sent from China [limn 21].
  - A December 2025 job post for Linmu lists after-sales installation, commissioning, repair, operator training,
    "线上远程" ("online remote") and on-site support, and has its overseas sales staff work with "国外代理" ("foreign
    agents") [regulatory 99].
- **Mastrex's terms.** 2 years, "Free On-Site Installation and Training", "Lifetime Support" and US-based support
  [regulatory 47, 49, 51, 79]. Its earlier generic warranty, written for laser cutters and since removed, gave the
  "Laser source, laser power supply" and mainboard 1 year only, motion parts 3 years, and after year one parts and
  their shipping, with the customer doing the repair under remote guidance and paying shipping both ways only if
  "in-lab service" is needed [regulatory 100, 102]. Get the MX100's laser-source
  term in writing.
- **US service.** No US office or service center of the maker was found [regulatory 84, 92]. Its machine is sold in
  the US by Mastrex and Mastrex's distributors Tech-Labs, Ugogo3D and NeoMetrix [maker 38; shows 574], and LiMN
  lists one US company, SwiftShape, which shows no metal printer and appears connected to Mastrex [limn 29, 31, 52].
  The maker's Made-in-China profile gives 1–3 foreign-trade staff, 11–20 %
  exports, main markets the Middle East, East Asia and Western Europe, and "Exportation via agency" [regulatory 92].
  It exhibited at RAPID + TCT 2025 in Detroit [shows 34].
- **A failed laser or scanner.** Neither is named for any Tianhong machine (section 5), so the route is the maker:
  - for a Chinese part, a swap shipped from China by air, with a formal entry and about 40 % duty on the part;
  - Raycus lists no US office ("North and South America" are served from China) [regulatory 71];
  - JPT lists a US e-mail contact only [regulatory 73];
  - SCANLAB has a US subsidiary in Rock Hill, SC, but says warranty repairs "will be performed at SCANLAB", with no
    published turnaround [regulatory 69, 70];
  - IPG has US service staff in Massachusetts [regulatory 74].

  A replacement laser is outside the 1040.10 standard only if it carries the "solely as a component" label and its
  maker has registered it with CDRH [regulatory 97]; whether Chinese source makers have done so isn't public.

### 4.6 Software language

A machine-control program in English, presumably the maker's, was shown on a training slide at its 2026 Istanbul
booth [limn 36]. Whether the LM-M100D Lite ships with an English interface, or can switch languages, is not
documented.

- **The name.** The Lite's control software is "TH-3D print" on the maker's English and Chinese pages and LiMN's
  Chinese page [maker 7, 19; limn 43], and "TH-3Dprint (developed in-house by Tianhong)" in the 2026 brochure
  [limn 12; also limn 16]. LiMN's industrial machines use
  "LM-3Dprint (developed in-house by limn)", and LiMN's Chinese Lite page also says "自主研发LM3D软件" ("self-developed
  LM3D software") [limn 17, 35, 43].
- **English, seen once.** LiMN's own photos from its IDEX Istanbul booth (April 2026) show a training slide,
  "2.Operation process | 2.2Use the software", over a screenshot of a machine-control program in English [limn 36]:
  - a "Part List" of .slc files, and tabs "Type", "Global", "Contour", "Advanced" and "Special";
  - the fields "Fill Power(W) 80.00", "Fill Speed(mm/s) 1000.00", "Fill Distance(mm) 0.040", "Rotation Angle(°)
    67.000", "Strip Scan", "Strip Width(mm) 20.000" and "Overlap Width(mm) 0.100", with "Save As" and "Apply";
  - readouts of chamber pressure, filter pressure and "Oxygen Content(%)".

  It runs on Windows with a Chinese input method, and its clock reads 2025/4/10. The slide names neither the
  program nor the machine; the maker's events page tags that show "LM-M100DLite" [shows 167].
- **Chinese on the touchscreen.** In a render of the Gen.2, the touchscreen's tabs read "打印" ("Print"), "文件"
  ("File"), "任务管理" ("Task management") and "日志" ("Log"), with buttons "停止" ("Stop") and "复位" ("Reset")
  [limn 47]. The Lite's still renders show a placeholder graphic with Chinese labels [limn 10, 22, 25]; in its 2026
  video the screen shows a dark layer view with unreadable labels, and the PC build-prep program has Chinese-looking
  labels, too blurred to read [limn 33].
- **Build preparation.** The February 2025 brochure's build-prep screen is in English, with the steps "Import >
  Materials > Parameters > Align > Support > Print" and a "Shape X CAM" logo [limn 27]; the July 2025 brochure has what
  looks like the same screen, too small to read [limn 11]. For the dental LM-M100D, build preparation is "Magics, Mange
  (provided by the client)", so the buyer supplies that license [openness 16]. LiMN trains users on Magics [limn 3, 8].
- **No manual.** LiMN's downloads, among them an "LM-M100D Lite 产品介绍" ("product introduction"), sit behind a
  form, which this study didn't fill in [limn 45]. The maker's 54.5 MB brochure sits behind a login and its CDN copy
  returns 403 [regulatory 37, 38; openness 117–119]; its product images return 403 too, and the archive has no copy
  of them [openness 150].
- **Mastrex.** Its product images show an English, Mastrex-branded touchscreen (Load Job, Preheat, Maintenance, O₂ in
  ppm), but the same mock-up appears on the MX100 and MX120 images [openness 148, 149]. Mastrex says it is
  "developing our own firmware/control software" [maker 24] and supports Netfabb, Magics, Fusion 360 and 3DXpert
  [openness 87].

## 5. Openness

Short version: the maker writes its own control software. For the dental LM-M100D, build preparation runs in Magics or
VoxelDance on the buyer's license; the Lite's February 2025 brochure shows an English build-prep screen branded "Shape X
CAM". The maker claims open parameters and an "Open API" for research users, and a photo from its booth shows a
machine-control program, presumably its own, with fields for fill power, speed and hatch distance. No Lite manual, spec
sheet or quote says what a buyer may change, what the logs export as, or which laser and scanner are inside. Mastrex
promises open slicing and powder, but not open parameters.

- **Control software: the maker's own.** Every current model page names "TH-3D print" / "TH-3Dprint" as the control
  system, and most call it "天弘自主研发" ("developed by Tianhong itself") [openness 6–9, 15, 17, 18, 45, 46, 88, 102,
  104]. The older dental LM-M100D page
  says "Tianhong customized" [openness 16].
  - A December 2025 job post for Linmu seeks developers with "五年以上C++、QT开发经验" ("5+ years of C++/Qt") and Visual
    Studio and WinDbg to build "公司3D打印软件核心服务" ("the core services of the company's 3D printing software"), so
    it is an in-house Windows application [openness 71]. The group reports 70 software copyrights and 138 patents
    [openness 143, 144].
  - The English LM-M100D Lite page offers "Up to 100 slicing parameter settings … completing all slicing processes
    with one click" and takes STL files [openness 8, 15].
- **Build preparation for the dental LM-M100D: third-party, on the buyer's license.** Its page: "Data processing
  software: Magics, Mange (provided by the client)" [openness 16]. Mange (漫格科技) makes VoxelDance Additive [openness
  72]. The same job post asks process engineers for "3-magic或漫格切片软件" ("Magics or Mange slicing software") and to
  build "工艺数据库" ("the process database") [openness 71]. A 2024 patent's method starts from a "CL切片数据文件" ("CL
  slice data file"), very likely CLI, the layer format Magics and VoxelDance export [openness 52]. If so, hatch and scan
  strategy are set in software the user licenses; that is this study's inference. For the Lite, the February 2025
  brochure shows an English build-prep screen branded "Shape X CAM" instead (section 4.6) [limn 27].
- **Parameters.** The maker says they are open. No Lite manual, spec sheet or quote says which ones a user may edit
  per part or region, or whether its profiles are locked; the research page's promise below is general [limn 49].
  - The Lite's 2026 English brochure: "Open API interface, supports secondary development, suitable for teaching and
    research experiments in metal additive manufacturing" [limn 12]. The LM-M120D Lite's says the same [limn 13].
    This confirms a DirectIndustry catalog seen earlier only as a search extract [openness 76, 77].
  - LiMN's Chinese research page recommends the Lite first. It promises "开放工艺参数权限，兼容自研或非标金属粉末"
    ("opens process-parameter permissions, compatible with self-developed or non-standard metal powders") and
    "提供底层激光功率、扫描策略、层厚等参数调节接口" ("provides low-level adjustment interfaces for laser power, scan
    strategy, layer thickness and other parameters") [limn 49].
  - LiMN's FAQ: "We offer open parameter settings and technical support for R&D institutions and advanced users",
    and "Advanced users can access expert-level settings for more control" [limn 5, 7]. Its blog posts, generic or
    about the multi-laser machines, say power, speed, hatch and scan strategy can be adjusted, and call the
    parameters "open source" [limn 18–20, 41].
  - Seen: the booth slide in section 4.6 shows fill power, speed, hatch distance, rotation angle, strip width and
    overlap in input fields, with "Save As" and "Apply" and tabs for contour and advanced settings, so they look
    editable [limn 36]. Layer thickness isn't on it, and the photo names neither the program nor the machine.
  - The green-laser LM-M250G: "开源系统开放更多參数设定" ("an open-source system opens more parameter settings")
    [openness 5, 9]. The Formnext 2026 news offers universities "a flexible, open printing platform" [openness 14].
  - The maker's own marketing faults rival machines whose buyers lack "针对特定材料的标准化工艺参数" ("standardized
    process parameters for specific materials") [openness 128]. So it ships ready-made sets per material; whether a
    user can change them isn't said.
  - Mastrex: "You can use almost any LPBF software and material. We don't lock users into only our solutions"
    [openness 87]. Its October 2026 catalogs say "use your preferred slicing software. Our open approach…"
    [openness 130, 137], and its MX100 FAQ says "Engineers can investigate process windows" [openness 129]. That
    implies open slicing input and user-set layers, not editable laser power, speed or scan strategy.
- **Logs.** The maker claims a print report generated after each build and that "process parameters can be traced"
  [openness 13, 46, 88, 123]. For the TH-M280 it claims a per-layer log of "part temperature, chamber pressure, oxygen
  content, molding cylinder position, material cylinder position, powder spreading car position, processing time"
  [openness 46, 102]. LiMN claims "实时监控可追溯" ("real-time monitoring and traceability") for the Lite and remote
  "detailed diagnostic reports", and the Gen.2's screen has a "日志" ("Log") tab [limn 3, 43, 47]. No export format,
  raw O₂ trend, laser-power log, layer image or melt-pool monitor is stated for any model.
- **Controller.** The dental LM-M100D lists "PLC connection status" among the monitored states, and Ethernet and USB
  ports [openness 16], so there is a PLC and a PC; neither brand is named. The TH-M150 claims "one-button printing and
  remote operation and maintenance" [openness 45].
- **Scanner and laser.** No maker page names the scanner card, scan head or laser [openness 7]. The maker claims a
  "self-designed optical system" (TH-M280) and "customized core optics" (LM-M150) [openness 46, 88]; its patents show a
  galvanometer head [openness 53]. The sources disagree on the laser:
  - the maker's Alibaba listings say "IPG Fiber Laser" (IPG光纤激光器) on all five listings seen [openness 122, 136;
    prices 31–35], a seller-picked attribute;
  - the 2024 annual report says "设备核心光源及部分器件定制国产品牌替代" ("the machines' core light source and some
    components have been replaced with customized domestic brands") [regulatory 57; openness 74];
  - the maker's marketing faults machines that "依赖进口核心部件" ("rely on imported core components") [openness 128];
  - Mastrex's founder says Chinese lasers are standard on the MX150 and smaller, with IPG and SCANLAB optional
    [maker 24]. Its October 2026 catalog prints "Built with premium German-made Scanlab scan heads and IPG lasers"
    only on the MX220, MX300 and MX400 pages [openness 137].

  A SourceReady page lists Raycus, JPT, MAX and IPG sources with Sino-Galvo scanners, but those records come from a
  different seller merged into the maker's entry [openness 146]. Neither LiMN site names a laser, scan head or card
  brand in the pages read: nine brochures, 108 posts, the index of the English site's media library (1,024 of 1,088
  files), and the Chinese product and about pages. The FAQ says only "fiber lasers" [limn 6, 11–13, 15, 23, 27, 35,
  43, 46, 50]. The group's patents include "振镜加工的四坐标系校正方法" ("a
  four-coordinate-system calibration method for galvanometer processing") [limn 50]. So the laser and scan head in an
  LM-M100D Lite are unknown; ask for their nameplates or a parts list in a quote.
- **Aluminum.** The LM-M100D Lite's own pages, the dental explainer, its TCT Asia 2026 entry and the sibling
  LM-M120D Lite list only titanium, cobalt-chrome and stainless steel [openness 8, 15, 96, 104, 134]. Its YouTube
  demo prints CoCr crowns, "One full build in approximately 5.5 hours" [openness 79].
  - LiMN's 2026 Lite brochure lists "Titanium alloys, cobalt-chromium alloys, etc." [limn 12], and its Gen.2 page
    "钛合金、钴铬合金等" ("titanium alloys, cobalt-chromium alloys, etc.") [limn 46]. Its FAQ lists "Aluminum Alloy
    (AlSi10Mg, optional)" among the powders for "our machines" in general [limn 7], and its dental page lists
    "Aluminum Alloys (" (cut off) among the materials of "our SLM system", above the Lite's card [limn 26]. The
    AlSi10Mg part on its research page was printed on the four-laser LM-M400 [limn 49].
  - The maker's export site listed "AlSi10Mg (A)", "AlSi7Mg0.6 (A)", "A6061-RAM2 (A)" and "AlSi12 (B)" for its metal
    printers in general [openness 41]. One of the maker's Alibaba listings for the Lite (LIMU-100DLite) names
    "铝合金" ("aluminum alloy") among its materials, in a mislabeled field [openness 136]. The LM-M280, LM-M400,
    LM-M800 and English LM-M150 pages list aluminum alloys
    [openness 7, 17, 18, 88]. Linmu's test engineers run "铝基" ("aluminum-based") process tests [openness 71].
  - Mastrex lists aluminum for the MX100, sells AlSi10Mg powder at $24/lb, and its materials page lists AlSi10Mg and
    ZY6061 for MX systems in general [openness 57, 59, 130, 133]. Its MX100 FAQ tells aluminum buyers to "confirm the
    exact alloy and process parameters required for their application" [openness 129].
  - No density, strength or parameter set for aluminum on any Tianhong machine was found.
- **Published work.** No paper, thesis or conference paper naming a Tianhong or LiMN powder-bed machine was found, for
  aluminum or any other alloy; the Chinese databases couldn't be reached from the runner (below).
  - Edison's search found Chinese papers on Farsoon, BLT and Aerospace Additive machines instead
    ([`edison/tianhong-lm-m100d/answer.md`](edison/tianhong-lm-m100d/answer.md)).
  - Europe PMC and OpenAlex full-text searches found Tianhong only in laser welding, texturing and cutting work
    [openness 31–34].
  - Baidu Scholar, Google Scholar and Wanfang blocked the runner, and CNKI failed TLS [openness 25–30, 36, 37, 82]. So
    Chinese theses are the main gap.
  - The SLM line went on sale about 2024, and AM revenue was CNY 8–21 million a year in 2024–2025 [openness 69, 97],
    so a thin record is expected. The maker names Zhejiang University, Soochow University and Zhejiang University of
    Technology as R&D partners [openness 63]; they are the likeliest future sources.
- **Patents.** The maker filed powder-bed patents in 2024–2025, two granted and three still applications, all with
  苏州天弘激光股份有限公司 as assignee [openness 48–54]:

  | Number | Filed | Status | Title (translation) | Covers |
  |---|---|---|---|---|
  | CN118107176A/B; WO2025194859A1 | 2024-03-19 | CN granted 2024-11-05 | 恒功率密度变焦斑的系统、方法及应用其的3D打印方法 (system and method for a variable spot at constant power density, and a 3D printing method using it) | beam shaping to change spot size at constant energy density |
  | CN118616736A | 2024-05-28 | application | 多重风场模组的打印仓装置及应用其的金属增材制造设备 (print chamber with multiple gas-flow modules, and metal AM equipment) | gas flow: three inlets at different heights |
  | CN222567181U | 2024-05-28 | utility model, granted 2025-03-07 | 不间断运行的过滤循环装置及应用其的金属增材制造设备 (uninterrupted filter-circulation unit, and metal AM equipment) | filtration: three stages, back-flush, twin waste canisters swappable mid-build |
  | CN119501098A | 2024-11-25 | application | 3D打印方法、激光输出装置及应用其的3D打印设备 (3D printing method, laser output device and 3D printer) | a CW laser for the core and a pulsed MOPA laser for skin cleaning |
  | CN120620646A | 2025-06-30 | application | 一种多激光3D打印设备 (a multi-laser 3D printing machine) | removable build module, powder-cleaning station, O₂ sensor purge |

  An older utility model, CN214214763U (2020), covers a laser cladding remanufacturing machine, not powder bed
  [openness 54]. Google blocked the runner before it could read three more of the maker's laser patents (CN103008878B,
  CN114649726A and CN219561800U) [openness 94]. None was found under
  Linmu or LiMN; the company dates only from 2024 [openness 48, 74].

## 6. The front

`listings.py` appends this folder's three rows to its listings, so `python3 commercial.py` costs them with the rest and
writes them to `options.csv` and `out/summary.md`. On the rerun:

| Option | All-in, expected (low–high) | First print, weeks | E8 bars a build | Front |
|---|---|---|---|---|
| `N-TH-M100DL`, LM-M100D Lite from the maker, by air | $50,000 ($37,500–75,500) | 17.9 (7.9–39.3) | 0 flat; one fits tilted 22° | **if documented** |
| `N-TH-M100D`, LM-M100D from the maker, by air | $76,500 ($61,000–107,000) | 16.9 (6.1–39.3) | 3 / 4 / 0 | no: the MX120 and the MX100 PRO cost less, print sooner and also make bars |
| `N-TH-M150`, LM-M150 from the maker, by air | $93,500 ($69,000–141,000) | 18.4 (8.9–39.3) | 9 / 11 / 176 | no: the MX120 and the MX100 PRO cost less, print sooner and also make bars |

- **`N-TH-M100DL` joins the front if documented.** It is the third-cheapest option on it, after the SnowPod ($17,500,
  47.3 weeks) and the Metal 1.0 kit ($23,000, 29.2 weeks). It is the cheapest new machine on it, ahead of the
  FastForm X1 ($58,500, 13.9 weeks) and the MX100 ($61,500, 12.0 weeks). No option left the front.
- **Its conditions:**
  - the seller documents what the gate asks of every bought machine but the XM200G: Class 1 at full power, the
    interlock's PL, and the window's OD;
  - the maker has an FDA laser product report for the machine, with the accession number to put on Form FDA 2877.
    Without the report, a direct import can't enter as a complying product (section 4.1).
- **With the direct-import items** ($58,000), it would sit level with the FastForm X1 ($58,500). The FastForm X1 is
  also an import and would need most of the same items.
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
     At the $15,000 Made-in-China ask (a 200 W listing), the expected saving would be about $9,000
     ([`out/landed.md`](out/landed.md)).
   - For that saving the lab waits about 6 weeks longer, or 10 by ocean, with Lunar New Year in the way.
   - It becomes the importer of record, and so a manufacturer under FDA's rules, for a laser product with no known
     report.
   - It takes a 220 V build with no published 60 Hz version, and a 1-year warranty with remote support (on-site
     visits unpriced), instead of a 120 V machine with US installation, training and 2 years of warranty.
3. **Mastrex's price is mostly import costs.** Of its $21,000 premium over the maker's one-unit price, about $8,000
   is the 40 % duty, MPF and broker, and $3,500 is air freight. That leaves about $9,500 for US delivery,
   installation, training, the second warranty year, support and margin. A direct purchase would also have to buy
   most of those, as section 3.4 does.
4. **When buying direct would make sense.** All five must hold:
   - the maker provides an FDA accession number for the LM-M100D Lite, its Class 1 documents and a 60 Hz build;
   - the maker sells to the lab itself, rather than referring it to the New Jersey company on LiMN's "Join Us" page
     (section 8);
   - BYU Purchasing accepts a T/T payment to a Chinese seller;
   - the lab can wait until about April 2027 for a first print;
   - the lab accepts remote support.

   Even then, the saving is within the cost range.
5. **The larger machine is different.** The MX150's $89,000 is 3.6 times the maker's $25,000 for the LM-M150, leaving
   $44,000 for delivery, installation, warranty, support and margin. If the lab ever wants a 150 mm machine with
   flat E8 bars, buying that one direct is worth costing properly. It needs 380 V three-phase power (about $20,000
   of work in CB 154) and is off the front today.
6. **DoD money.** FY2026 NDAA §849 bars DoD from buying AM machines made in China (see the commercial study), so
   neither option fits DoD-funded work.
7. **Openness doesn't separate them yet.** The maker advertises an "Open API" and open process parameters for research
   users, and a booth photo shows a machine-control program, presumably its own, with fill-parameter fields [limn 12,
   36, 49]. Mastrex promises open slicing and powder, and says it is writing its own control software [openness 87;
   maker 24]. If the MX100 runs the maker's software unchanged, the two are equally open; question 3 below asks Mastrex.

**Questions a person could put to the maker.** This study contacted no one; these are for a person to ask.

1. Is there an FDA/CDRH laser product report for the LM-M100D Lite, and what is its accession number? Who is the
   US agent under 21 CFR 1005.25?
2. Is the machine Class 1 at full power under IEC 60825-1 or 21 CFR 1040.10? Please send the report.
3. What is the viewing window's OD at 1064–1070 nm, and what is the door interlock's ISO 13849-1 category and PL?
4. Which laser, scan head and scanner card are inside?
5. Can it be built for 208–240 V at 60 Hz, or 120 V, as Mastrex's version is? What are the current and the chiller
   model?
6. Is the program on the Istanbul booth's training slide TH-3D print? Can power, speed, hatch, layer thickness and
   scan strategy be set per part? What does the "Open API" give access to? Are the build logs exported, and in what
   format?
7. Is the $18,000 for the Ø100 × 80 mm build? What does it include: chiller, sieve, filter, software license,
   crating?
8. Who services it in the US, and what do an on-site commissioning visit and a second warranty year cost?
9. Does the LM-M100D Gen.2 replace the Lite, and at what price? Please send the Gen.2's CE declaration of conformity,
   with the standards it cites.
10. Does third-party powder, such as AlSi10Mg from a US atomizer, void the warranty's cover, given its exclusion of
    "非原厂耗材" ("non-original consumables")?
11. Does SwiftShape LLC, or anyone else, hold rights to sell the maker's printers in the US? Would the maker sell to
    a US university directly?

And to Mastrex:

1. Which FDA accession number covers the MX100, and who filed it? If Mastrex changed the supply to 120 V or the
   control software, did it file its own report?
2. Is the MX100's laser source under the 2-year warranty, or 1 year, as in Mastrex's earlier generic terms?
3. Can the user edit laser power, scan speed, hatch and scan strategy, or only choose the slicer and layer? Does the
   MX100 run the maker's TH-3Dprint, and does it keep the maker's "Open API" and open parameter settings?

## 8. Other sellers and look-alikes

No seller showing a Tianhong or LiMN machine or its price was found other than Mastrex and its US distributors:
Tech-Labs, which lists the MX100 and MX120 with no price [maker 38], and Ugogo3D (Boston) and NeoMetrix Technologies
(Florida), which Mastrex named as distributors in February 2026 [shows 574]. Ugogo3D has a Mastrex page with no price,
and NeoMetrix's site doesn't mention Mastrex [shows 583, 584].

- **The four companies on LiMN's "Join Us" page.** Under "We're a distributed team / We have offices and teams all
  around the worid" [sic], the page pins four companies on a world map. Lower down, it pitches partners "Exclusive
  Regional Rights: Gain priority access to your local market with protected distribution rights", without saying
  who holds them [limn 29]:
  - CAD CAM Market (Kyiv, Ukraine);
  - ALIBDAA AL RAQMI GOODS WHOLESALERS, branded VCeramShop (Dubai, UAE);
  - SwiftShape LLC (Northvale, NJ, USA);
  - Fritech import and marketing ltd (Ginaton, Israel).

  None is tied to a machine or a price, and only SwiftShape's own site was read: it sells desktop CO₂ laser
  cutters, no metal printer, and its "Industrial" link returns 404 [limn 31]. In April 2026 Mastrex's site ran a
  "hello-theme-child-swift" WordPress theme, carried SwiftShape LX30 template text, and had its review widget set to
  sign replies "SwiftShape" [limn 52; lead 8]. So in spring 2026 Mastrex's site was built from SwiftShape's shop
  setup (section 1.3); nothing public shows ownership.
- **No other agent shows its printers.** LiMN's contact page lists service points in China only: Suzhou, Wenling,
  Huizhou, Xi'an and Quanzhou (Jinjiang) [shows 156]. Its English export site, limn3d.com, says it publishes no machine
  prices and quotes by configuration, and its store-locator map holds only two unrelated placeholder entries [shows 166,
  168, 172; limn 30]. Neither LiMN site gives a price; both offer only a quote form [limn 2, 43]. No distributor was
  named at any show. The maker's Made-in-China profile names distributors for Australia and New Zealand and for Belarus
  and the Czech Republic. The Czech one's home pages show no Tianhong printer or price, and no site was found for the
  Australian one [prices 114, 122, 123].
- **The filings mention agents but don't name them.** The 2025 annual report says the overseas dental market was
  opened "结合当地代理合作模式" ("through local agent partnerships") [prices 54]. The 2026 interim report plans
  "通过不同国家、区域经销商合作模式……构建经销商网络" ("to build a dealer network through dealers in different
  countries and regions") [prices 55].
- **Customers abroad, but no reseller.**
  - LiMN's English site tells of LM-M100D Lites sold directly to a dental equipment supplier in Lahore, Pakistan,
    and a dental CAD/CAM center in Ukraine, with no dealer named [shows 169, 170].
  - A maker video of April 2026 shows "10 Units of LM100D-LITE Heading to the Philippines", crated for "our customers
    in the Philippines", ending "Wishing our partners a thriving business!" [openness 78; shows 178]. That suggests a
    dealer buying in volume, but none is named.
  - An LM-M280 and an LM-M400 went to Belarus [shows 157, 179].
  - SourceReady, a sourcing aggregator, credits the maker with 57 recorded shipments, "key market Mexico", and "key
    customer CNPEM" (Brazil's national research center for energy and materials) [prices 8]. Alibaba gives the store's
    main markets as the UAE, Serbia, Venezuela and the US [prices 79].
  - DHgate and IndiaMART list no Tianhong printer [prices 99, 128].
- **Not at the shows.** Mastrex, Matrix Technology Global and "Fluidform" are not among TCT Asia 2026's 537
  exhibitors [shows 143].

The machines 3DPrint.com grouped with Mastrex, and others in the same Ø100 mm, 300 W class, are other makers' designs:

| Machine | Seller found | Price | The same machine as a Tianhong? | Source |
|---|---|---|---|---|
| Mastrex MX100, MX120, MX150 (formerly Vulcan's MX Series) | Mastrex (NJ); its distributors Tech-Labs, Ugogo3D and NeoMetrix (no prices) | $39,000 / $49,000 / $89,000 | yes: the MX100 by specs and render, the MX120 and MX150 by specs (section 1.3) | [maker 12–14, 38–41; shows 534, 535, 574, 583, 584] |
| Riton MLAB (Riton 3D, Guangzhou) | 3DNA Dental (US distributor); Starcona Dental Supply (Miami) | $65,000, with an N₂ generator, furnace, cutter and vacuum | no: different screen, door and specs (100 × 80 mm, 250 W, 135 kg; Φ100 × 90 mm at TCT Asia 2026) | [shows 516, 517, 112] |
| Matrix "New SLM 120D" (MTX-H120D; Hong Kong seller, made in Guangdong) | Alibaba | $24,888 for 1–4 | no: 700 × 700 × 900 mm, 200 kg, different cabinet | [shows 507, 508; prices 26] |
| FastForm DeskFab X1 (美光(江苏)三维科技, also in Suzhou Industrial Park) | dealers in Ukraine and Taiwan | ₴1,607,894 (Ukraine). 3DPrint.com says FastForm's site gave "starts at $14,000" and elsewhere "$25,000" | no: its own maker, software and footprint | [shows 518–522, 540, 144] |
| Avimetal MT100 (中航迈特, Beijing) | Alibaba | a $2,900 deposit only | no: 675 × 675 × 920 mm, its own cabinet | [shows 525–527] |
| Kings 3D DiMetal-100 (Shenzhen) | none found | not announced | no: Φ120 × 100 mm, 140 kg, three-phase 6 kW | [shows 541] |
| Phrozen FORGE | none found | "around $50,000" (3DPrint.com, for the class) | unknown: 100 × 80 mm, 300 W IPG; no layout compared | [shows 539] |
| Hangzhou Yixing "M120" | Alibaba | $42,000 for 1–2 | no evidence it is | [shows 530; prices 27] |
| "Fluidform" | — | — | no metal LPBF company of that name found; probably FastForm | [shows 524] |

**For scale.** At TCT Asia 2025, Chinese desktop dental LPBF machines were "priced around 100,000 CNY" (about
$15,000). The GLB-120M (120 × 80 mm) was "starting at just 99,000 CNY", and the DeskFab X1 was "under 100,000 CNY"
(tax status not stated) [prices 46]. On Alibaba, Matrix asks $41,500 for its 150 mm cube machine [prices 67]. So the
maker's $18,000 sits at the low end of Chinese asking prices for this class, and well below US resellers' (the
MX100's $39,000 and the Riton MLAB's $65,000 with accessories).

## 9. Trade shows

The maker shows its metal machines in China every year and at Formnext in Frankfurt; it was at RAPID + TCT once.

| Show | Booth | Small machine shown | Source |
|---|---|---|---|
| TCT Asia 2024, Shanghai, from May 7 | not read | no: TH-M400 and TH-M150 printed live; TH-M250, TH-M280 and TH-M800 launched | [shows 80, 82, 83, 124] |
| Formnext + PM South China 2024, Shenzhen, Aug 28–30 | Hall 13, C81 | no: TH-M400, TH-M150 | [shows 92, 6] |
| Formnext 2024, Frankfurt | 12.0-B62 | not stated | [shows 77, 66, 93] |
| TCT Asia 2025, Shanghai, Mar 17–19 | 8.1 / 8C30 | **yes:** a "齿科专用桌面金属3D打印机" ("dental-specific desktop metal 3D printer"), no model named; also TH-M150 and the TH-S400 shoe-mold machine. The organizer's page lists only the TH-S400 | [shows 108, 46] |
| RAPID + TCT 2025, Detroit, Apr 8–10 | 1320 | categories include "Dental" and "metal laser sintering"; no products named | [shows 34, 36, 109; openness 99] |
| Turbine show 2025, Suzhou, May 27–29 | not given | no: TH-M280 | [shows 125] |
| Medtec China 2025, Shanghai, Sep 24–26 | Hall 1, 1K407 (the organizer's list agrees) | **yes:** "LM-M100金属3D打印齿科专机" ("LM-M100 metal 3D printing dental machine"), the booth's focus, with a CoCr tooth "3.5小时完成" ("completed in 3.5 hours") | [shows 115, 116, 146] |
| 25th International Shoes & Leather Exhibition, Ho Chi Minh City, Jul 9–11 | Hall A, H16 | no (shoe molds) | [shows 167] |
| Formnext + PM South China 2025, Shenzhen, Aug 26–28 | not given | not stated; only a card on the maker's English site, with this show's dates and venue | [shows 167] |
| Formnext 2025, Frankfurt, Nov 18–21 | 12.0-B18 | **yes:** "its upgraded dental metal 3D printer – LM-M100DLite" | [shows 72, 117, 171] |
| LMAM 2025 (laser and AM show, November) | not given | no: the LM-M250G green-laser machine | [shows 118, 119] |
| Asiamold Select 2026, Guangzhou, Mar 4–6 | not given | not stated | [shows 68, 130] |
| TCT Asia 2026, Shanghai, Mar 17–19 | 7.1 / 7Q55 | **yes: the LM-M100DLite**, "desktop" dental machine, "p100*80mm, laser power of 300W", "World Premier / Asia Premier"; also the LM-M400 | [shows 7, 8, 13, 14, 132] |
| IDEX Istanbul (International Dental Exhibition & Conference), Istanbul Expo Center, Apr 15–18, 2026 | Hall 4, B28 | **yes:** tagged "Dental" and "LM-M100DLite" on the maker's events page; LiMN's two photos filed under the event show the software slide of section 4.6. No organizer page found | [shows 167, 175; limn 36, 37] |
| Jinjiang footwear expo 2026, Apr 19–22 (with LiMN) | not given | no: LM-M400 and the LM-S400 shoe-mold machine | [shows 133] |
| Formnext 2026, Frankfurt, Nov 17–20 (as Suzhou Linmu / LiMN) | 11.0-C73 (3Dnatives' list agrees) | **yes:** the launch of the "LM-M100D Gen.2" with top powder feed, and a "消费级金属3D打印机" ("consumer-grade metal 3D printer"), named "LM-DC1" (Φ80 × 50 mm, stainless steel only) in LiMN's images and "LM-M080" on a booth sign | [shows 17, 79, 152, 153, 161; prices 111] |

- **No show page gave a price.** The Formnext 2026 news pitches the consumer machine at "个人用户、手工爱好者及新手"
  ("individuals, hobbyists and beginners") with "低成本入门" ("a low-cost entry") [shows 153]. A cheaper Tianhong
  metal printer is coming, Φ80 × 50 mm in stainless steel, but no price or date was found [shows 161].
- **The small machine has been shown since March 2025,** mostly at AM and dental shows: TCT Asia 2025, Medtec China
  2025, Formnext 2025, TCT Asia 2026, IDEX Istanbul 2026 and Formnext 2026. No distributor was named at any of them.
- **The LM-M100D Gen.2** has the same Ø100 × 80 mm build, 300 W laser and 7 m/s, in a 700 × 650 × 900 mm, 130 kg
  machine at 220 V, with O₂ ≤ 100 ppm and the TH-3D print control system [shows 154]. LiMN says "设备通过CE认证" ("the
  machine is CE certified") [shows 153]. The MX100's 125 kg is closer to the Gen.2's 130 kg than to the Lite's 150 kg,
  but its 600 × 640 × 900 mm is the Lite's.
- **The "World Premier" tag** on the LM-M100DLite at TCT Asia 2026 doesn't fit the maker's own record of showing a
  dental desktop machine in March, September and November 2025 [shows 14, 108, 116, 171]. It is the exhibitor's own
  label.
- **US shows.** The maker was at RAPID + TCT 2025 (booth 1320). LiMN's events page titles it "Rapid + TCT 2025 – Los
  Angeles, USA" but gives Huntington Place, Detroit, April 8–10 and booth 1320, and names no machine [shows 167;
  limn 38]. Its 2026 news lists no RAPID + TCT 2026, and
  SME's 2026 exhibitor list refused the runner (HTTP 406) [shows 121, 141].
- **Not found** (the maker's own news, 383 items, lists none of these either) [shows 127, 141]:
  Formnext Asia Shenzhen 2026; TCT Shenzhen 2024; LASER World of PHOTONICS CHINA 2026; CIIF; the dental
  shows Sino-Dental, DenTech China, Dental South China and IDS; AM China; the Xi'an and Beijing AM shows; the Canton
  Fair. Absence from the maker's news is not proof it wasn't there.

## How this was read

- **From the Actions runner only.** Every page was read on 2026-12-13 from this job's GitHub-hosted runner, whose exit
  network is AS8075 (Microsoft). The tools were WebSearch, WebFetch, plain HTTP fetches without a proxy, and headless
  Chrome for screenshots. Nothing went through the lab Pi, its SOCKS tunnel or any other tailnet device, even where a
  site blocked the runner. Each block was screenshotted once and not retried
  ([Sites that blocked the runner](#sites-that-blocked-the-runner)).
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
- **A follow-up worker,** from 04:50 to 05:20 UTC, read LiMN's English site, limn3d.com, through its public WordPress
  JSON indexes, and its Chinese site, limnam.com, for the interface language, the laser and scanner, parameters, logs,
  aluminum, partners, prices and power: the `[limn n]` rows. It read SwiftShape's home and "Industrial" pages and
  Mastrex's home page once each, and an archive copy of Mastrex's "Metal 3D Printers" page, to check the link to
  SwiftShape on LiMN's "Join Us" page. Street addresses and personal names on that page are not recorded.
- **An independent fact-check** of this README against `reads.csv` and the CSVs finished at about 04:45 UTC; its
  fixes are in.
- **The lead's own reads** are the `[lead n]` rows: the 3DPrint.com article; the maker's price and machine size and
  Mastrex's size, re-read at 04:01–04:02 UTC as cross-checks; the Lunar New Year dates; a Tech-Labs page; two archive
  reads of Mastrex's site at 05:33 UTC; and three re-reads of the live listings and catalogs, at 05:58, 07:43 and 08:04
  UTC.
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

Each block was screenshotted once, from the runner, and not retried; nothing was routed through the Pi or any other
tailnet device. The 49 screenshots are in [`img/`](img).

- **Painted over in gray:** the runner's IP address, which five pages printed (two of them in a letter code); the
  login QR codes on four pages; and eBay's stock photo of a child.
- **Left out:** duplicates (six more Alibaba pages, a second ASU host, two more DirectIndustry pages, a second fda.gov
  capture and a second brochure page; `reads.csv` points each to the screenshot kept). Also left out are four captures
  that show no block: a trade-fair article with photos of people, a university instrument page that lists a staff
  contact, an empty CBP rulings search and a blank PDF viewer.

| Site | What the runner got | Read (UTC) | Row | Screenshot |
|---|---|---|---|---|
| 1688.com (Alibaba's domestic marketplace) | login wall | 03:55 | [prices 51] | [1688](img/block-1688-2026-12-13.png) |
| Alibaba.com: the maker's store, product pages, search and mobile store (7 pages) | slider CAPTCHA | 03:42 | [prices 7] | [alibaba](img/block-alibaba-2026-12-13.png) |
| American Bar Association article on tariffs | Cloudflare check | 03:42 | [import 5] | [americanbar](img/block-americanbar-2026-12-13.png) |
| ASU copy of Form FDA 2877 | Cloudflare block | 03:48 | [regulatory 28] | [asu](img/block-asu-2026-12-13.png) |
| B2USA page for the maker | Cloudflare check | 04:00 | [shows 95] | [b2usa](img/block-b2usa-2026-12-13.png) |
| bidcenter.com.cn (采招网) tender search | human verification | 03:46 | [prices 20] | [bidcenter](img/block-bidcenter-2026-12-13.png) |
| ccgp.gov.cn, China's government procurement search | "frequent access" block | 03:45 | [prices 18] | [ccgp-search](img/block-ccgp-search-2026-12-13.png) |
| cebpubservice.com, China's public tender platform | WAF 405 | 03:59 | [prices 62] | [cebpubservice](img/block-cebpubservice-2026-12-13.png) |
| chinabidding.cn | WAF 405 | 03:46 | [prices 21] | [chinabidding](img/block-chinabidding-2026-12-13.png) |
| cn.made-in-china.com product search | jigsaw CAPTCHA | 04:03 | [prices 77] | [cn-made-in-china](img/block-cn-made-in-china-2026-12-13.png) |
| cnthlaser.com, the maker's old export site | hosting expired (site down, not a bot block) | 03:49 | [openness 40] | [cnthlaser](img/block-cnthlaser-2026-12-13.png) |
| Container News freight update | Cloudflare check | 03:50 | [import 29] | [container-news](img/block-container-news-2026-12-13.png) |
| DirectIndustry (.com, 3 pages) | Cloudflare check | 03:41 | [maker 3] | [directindustry](img/block-directindustry-2026-12-13.png) |
| DirectIndustry (.de) | Cloudflare check | 03:58 | [prices 57] | [directindustry-de](img/block-directindustry-de-2026-12-13.png) |
| DuckDuckGo | image CAPTCHA | 03:48 | [openness 37] | [duckduckgo](img/block-duckduckgo-2026-12-13.png) |
| eBay search | error page (stock photo painted over) | 04:10 | [prices 91] | [ebay](img/block-ebay-2026-12-13.png) |
| EC21 storefront for the maker | Cloudflare block | 04:09 | [prices 88] | [ec21](img/block-ec21-2026-12-13.png) |
| fda.gov (every page, home page included) | plain "Not found" (404) | 03:43 | [regulatory 10] | [fda](img/block-fda-2026-12-13.png) |
| FedEx clearance fees | permission denied | 03:49 | [import 24] | [fedex](img/block-fedex-2026-12-13.png) |
| Flexport help center (customs bond) | Cloudflare check | 03:49 | [import 25] | [flexport](img/block-flexport-2026-12-13.png) |
| Global Sources page for the maker | CloudFront 403 (429 to plain HTTP) | 03:48 | [prices 29] | [globalsources](img/block-globalsources-2026-12-13.png) |
| ImportYeti (US bills of lading) for the maker | Cloudflare check | 03:58 | [prices 58] | [importyeti-prices](img/block-importyeti-prices-2026-12-13.png) |
| JD.com search | risk verification and login | 03:56 | [prices 52] | [jd](img/block-jd-2026-12-13.png) |
| LinkedIn page for Linmu | login wall | 04:11 | [shows 150] | [linkedin](img/block-linkedin-2026-12-13.png) |
| madeinchina.com (ZRapid iDen160 listing) | Cloudflare check | 03:51 | [prices 39] | [madeinchina-mall](img/block-madeinchina-mall-2026-12-13.png) |
| ManualsLib | Cloudflare check | 04:05 | [regulatory 93] | [manualslib](img/block-manualslib-2026-12-13.png) |
| MedicalExpo | Cloudflare check | 04:08 | [shows 566] | [medicalexpo](img/block-medicalexpo-2026-12-13.png) |
| MercadoLibre Mexico search | error page | 04:10 | [prices 90] | [mercadolibre](img/block-mercadolibre-2026-12-13.png) |
| Metal AM magazine | Cloudflare check | 03:51 | [maker 36] | [metal-am](img/block-metal-am-2026-12-13.png) |
| OFweek 3D printing article | access denied | 04:01 | [maker 71] | [ofweek](img/block-ofweek-2026-12-13.png) |
| TCT Asia online showroom, in headless Chrome (plain HTTP worked) | WAF 405 | 03:52 | [shows 509] | [online.tctasia](img/block-online.tctasia-2026-12-13.png) |
| Google Patents, after the first pass | "unusual traffic" | 04:01 | [openness 95] | [patents.google](img/block-patents.google-2026-12-13.png) |
| DirectIndustry catalogs (pdf.) | Cloudflare check | 03:41 | [maker 2] | [pdf.directindustry](img/block-pdf.directindustry-2026-12-13.png) |
| Phrozen (the FORGE look-alike) | CloudFront 403 | 04:09 | [shows 567] | [phrozen3d](img/block-phrozen3d-2026-12-13.png) |
| Qichacha (company registry) | anti-bot 405 | 04:03 | [maker 80] | [qcc](img/block-qcc-2026-12-13.png) |
| Google Scholar | reCAPTCHA | 03:48 | [openness 30] | [scholar.google](img/block-scholar.google-2026-12-13.png) |
| SGS certified-client directory | Akamai 403 | 04:14 | [regulatory 106] | [sgs](img/block-sgs-2026-12-13.png) |
| Taobao search | slider CAPTCHA | 04:27 | [prices 98] | [taobao](img/block-taobao-2026-12-13.png) |
| the maker's 54.5 MB brochure on its file CDN | 403, PDF won't load | 04:08 | [openness 119] | [thefastfile-brochure](img/block-thefastfile-brochure-2026-12-13.png) |
| the maker's image CDN (hotlinks) | HTTP 403 | 03:47 | [maker 23] | [thefastimg-cdn](img/block-thefastimg-cdn-2026-12-13.png) |
| tianhonglaser.com in headless Chrome (plain HTTP worked) | WAF 403 | 03:46 | [maker 22] | [tianhonglaser](img/block-tianhonglaser-2026-12-13.png) |
| tianhonglaser.com brochure download (2 pages) | WAF 403; login needed | 03:44 | [openness 12] | [tianhonglaser-brochure-login](img/block-tianhonglaser-brochure-login-2026-12-13.png) |
| UL Product iQ | Cloudflare block; needs a login | 03:54 | [regulatory 54] | [ulproductiq](img/block-ulproductiq-2026-12-13.png) |
| USITC publication 5823 | Akamai 403 | 03:56 | [import 45] | [usitc-pub](img/block-usitc-pub-2026-12-13.png) |
| USPTO patent PDFs | HTTP 403 | 04:06 | [openness 114] | [uspto-ppubs](img/block-uspto-ppubs-2026-12-13.png) |
| Wanfang Data (Chinese papers) | "fault filter abort" | 03:46 | [openness 28] | [wanfangdata](img/block-wanfangdata-2026-12-13.png) |
| Wayback copy of an FDA import page | FDA's bot check, archived | 03:53 | [import 40] | [webarchive](img/block-webarchive-2026-12-13.png) |
| Baidu Scholar | slider verification | 03:46 | [openness 26] | [xueshu.baidu](img/block-xueshu.baidu-2026-12-13.png) |
| Zhihu | API refusal 40362 | 04:06 | [openness 116] | [zhihu](img/block-zhihu-2026-12-13.png) |

These also failed, without a screenshot:

- **Errors and refusals:** CNKI and researching.cn (TLS errors) [openness 82, 85]; TÜV Certipedia (503, twice)
  [regulatory 56, 105]; SME's RAPID + TCT exhibitor lists (406) [shows 121]; EUR-Lex and NLM (empty 202 replies)
  [regulatory 80, 25]; Max Photonics and ECPlaza (connection refused) [regulatory 72, 91].
- **Behind a check:** YouTube watch pages (sign-in) [openness 79]; UPS's brokerage rates (Akamai) [import 23]; the
  Jiangsu procurement search (an image code on every search) [prices 63].
- **Gone:** the national public-resource trading platform and HC360 (DNS) [prices 89, 78]; the LiMN domain on
  its Formnext profile (DNS) [shows 149].
- **Search budget:** the session's shared WebSearch budget ran out at about 03:57–03:59 UTC [maker 92; shows 90;
  regulatory 66].

## Not found or not done

**Not found** (absence from public pages is not proof):

- an FDA accession number or CDRH acknowledgement for the maker or Mastrex;
- a Class 1 statement, the window's OD or material, or the interlock's PL, for the LM-M100D Lite or the MX100;
- a CE declaration or certificate, or a UL, ETL, CSA or TÜV listing, for any Tianhong or LiMN machine;
- a 120 V or 60 Hz version from the maker, and the machine's current draw (a 2026 brochure gives only a draw under
  3 kW);
- the laser, scan head, scanner card, PLC and PC brands;
- a photo of the LM-M100D Lite's own control screen, a manual, or any statement of the languages its software offers;
- a Lite manual, spec sheet or quote saying which parameters a buyer may edit (the booth slide in section 4.6 names
  neither the program nor the machine), what the "Open API" exposes, and the format the logs export in;
- which machines and which region, if any, LiMN's New Jersey company covers;
- a Chinese procurement award, or a price in CNY, for any Tianhong metal printer;
- a seller other than Mastrex and its US distributors, and who bought the ten LM-M100D Lites shipped to the
  Philippines;
- any paper, thesis or conference paper that used a Tianhong or LiMN powder-bed machine, and any aluminum result on
  one;
- an MX100 manual, or a photo of an MX100 nameplate or interior;
- a price for the LM-M100D Gen.2, the LM-M120D Lite or the new consumer machine (LM-DC1 or LM-M080), and parts lead
  times;
- the organizer's record of the Istanbul dental show, and the maker at RAPID + TCT 2026 or Medtec China 2026.

**Not done:**

- **No one was contacted,** by rule. Every price is a public asking price, and nothing was confirmed with the maker
  or Mastrex; section 7 lists the questions a person could ask.
- **Chinese sources the runner couldn't reach** were not tried another way, by rule: CNKI, Wanfang, Baidu Scholar,
  1688, JD, ccgp.gov.cn and the provincial procurement searches
  ([Sites that blocked the runner](#sites-that-blocked-the-runner)).
- **Some of LiMN's files were not read:** its downloads sit behind a form [limn 45]; the non-Lite LM-M100D brochure's
  text couldn't be extracted [limn 28]; and the Lite's 75 MB video on limnam.com is HEVC, which nothing on the
  runner could decode [limn 56].
- **No web searches after about 03:58 UTC,** when the session's shared search budget ran out; later reads fetched
  pages whose addresses were already known.
- **`commercial.py` was not edited.** So:
  - the new points in `out/front.png` are unlabeled;
  - its MPF limits are FY2026's ($33.58 and $651.50); FY2027's are $34.58 and $670.86, which changes nothing at these
    prices [import 18];
  - its freight bands are above this month's published rates for a 150 kg crate: about $1,520 / $2,500 / $3,900 by
    air and $660 / $1,200 / $2,550 by ocean LCL, door to dock [import 30, 33, 47, 59, 62]. At those rates the direct
    option would cost about $1,000 less than shown.
- **A proposed Section 301 action** on Chinese excess capacity (December 3, 2026) is not in the costs. If made final
  as proposed, it would add up to 7.5 points of duty on these machines, or up to 27.5 under USTR's alternative;
  hearings start in late January 2027 [import 17, 72].
- **The direct-import items in section 3.4 are this study's estimates,** not quotes, and they stay outside
  `options.csv`'s totals, so the front is computed on `commercial.py`'s basis alone.
- **Not costed:** the LM-M100D Gen.2 and the LM-M120D Lite, for want of a price.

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
