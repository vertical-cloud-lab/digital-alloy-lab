"""Used single-mode fiber lasers of 300-500 W from sellers who take returns or give a warranty (issue 447).

One row per listing (or per seller's group of identical listings), as read on 2026-12-15. eBay was read through
PicClick's mirror over the lab's Pi tunnel (eBay itself returns an error page to the runner and to the tunnel);
dealers were read directly or through the tunnel. Prices are as listed. "unverified" marks anything not seen.

Risk classes are the cost model's (desktop-lpbf/pareto/front/space.py RISK):
  new 0.02 (time only), guarantee 0.15 (returns or a guarantee: time lost, price refunded),
  demonstrated 0.10 (shown running, no returns: price lost), as_is 0.25 (price lost), unverified 0.35.

Spot: 4 M2 lambda f / (pi D), f = 254.4 mm (LINOS F-Theta-Ronar), as fast-track/analysis/configurations/lasers.py.

    python candidates.py      # writes candidates.csv next to this file
"""
from __future__ import annotations

import csv
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
F_LENS_MM = 254.4
CARD_LIMIT = 3500.0          # BYU's purchasing card limit, about (issue 447); a PO above it
EBAY = "https://www.ebay.com/itm/"
PC = "PicClick's eBay mirror through the lab's Pi tunnel"


def spot_um(m2, lam_nm, d_mm, f_mm=F_LENS_MM):
    return 4 * m2 * lam_nm * 1e-9 * f_mm * 1e-3 / (math.pi * d_mm * 1e-3) * 1e6


FIELDS = ["id", "status", "model", "power_W", "single_mode", "cooling", "label_supply", "runs_on_120V",
          "price_usd", "shipping_usd", "landed_low_usd", "landed_high_usd", "over_card_limit", "location", "seller",
          "returns_or_warranty_verbatim", "tested", "hours", "label_date", "collimator_and_fiber", "days_listed",
          "po_or_invoice", "risk_class", "model_level", "beam_mm", "spot_um", "interface", "interlocks",
          "fit_notes", "source", "read_utc", "unverified"]

# shipping: (low, high) in USD; import: (low, high) customs and brokerage for imports (estimate)
ROWS = [
    dict(id="OCO-M6860", status="candidate", model="IPG YLR-400-SM-EOS (serial 15012220)", power_W=400,
         single_mode="yes: SM in the model; IPG gives M2 < 1.1 for single-mode YLRs", cooling="water: 'INPUT' and 'OUTPUT' hose barbs on the rear panel (photo 2, read 04:44Z)",
         label_supply="1/N/PE 200-240 VAC, 10 A, 50/60 Hz (label photo)", runs_on_120V="no",
         price=2099.99, ship=(300.0, 600.0), ship_basis="LTL freight by quote; $300-600 is space.py's estimate",
         imp=(0.0, 0.0), location="El Paso, TX",
         seller="OCO Industrial (eBay ocoindustrial, 24,624 ratings, 99.8 %); also its own store, 1 in stock",
         returns=("eBay: '30-Day Returns, eBay Money Back Guarantee'. OCO's store: '30-day guarantee from delivery, "
                  "with an RMA. \"As Is\" and \"For Parts\" items are sold without warranty.' OCO's FAQ: 'Most items "
                  "carry a 30-day guarantee from the delivery date - we'll repair, replace, or refund at our "
                  "discretion for defects or undisclosed issues.' and 'A 10% restocking fee applies to \"change of "
                  "mind\" returns, and the buyer covers return shipping and any loss or damage in transit.'"),
         tested="not stated; 'Unit in mint condition. All warranty seals are in place.' No video, no power reading",
         hours="not stated", label_date="Feb 2015, Made in Germany (label photo)",
         collimator="yellow fiber coiled on top, ending in a capped steel cylinder the size of IPG's collimators (photos 1-2); "
                    "IPG's affixed 5 mm collimator by its data sheet for single-mode units up to 400 W; part number not read",
         days_listed="9 on eBay (relisted; the earlier listing ended Dec 6); OCO's store: '1 in stock'",
         po=("OCO's FAQ: buy 'by contacting our sales team for a direct invoice'; pays by 'Credit and debit cards, "
             "PayPal, ACH bank transfer, company check, or pay over the phone'. A PO isn't mentioned: ask. Under "
             "the card limit with freight"),
         risk="guarantee", level="L1", D=5.0, m2=1.1, lam=1070,
         interface="rear INTERLOCK, MODULATION INPUT, RS-232, ANALOG CONTROL connectors (photo); the EOS variant FT-1 "
                   "was drawn for",
         interlocks="separate INTERLOCK connector (photo); hw/ipg.py and control/README.md section 5 were written for it",
         fit="the lean FT-1's own laser (parts.csv L1): beam path, ftctl and arrival checks unchanged. Brings back a "
             "chiller (or the chilled-water loop) and a 208/240 V circuit",
         source=[EBAY + "366864369774", "https://ocoindustrial.com/ipg-laser-ylr-400-sm-eos-single-mode-fiber-laser-400w-m6860",
                 "https://ocoindustrial.com/faq", "https://ocoindustrial.com/policies/returns"],
         read="2026-12-15T04:12Z (eBay via PicClick, photos 04:31Z); store 04:24Z",
         unverified="collimator part number and beam size; hours; output power; who pays freight back on a defect"),
    dict(id="RKL-400WC", status="candidate", model="IPG YLR-400-WC x 3 (serials 19024028 Mar 2019; 17055828 and "
         "17055723 Jul 2017)", power_W=400,
         single_mode="probably: IPG's YLR without -MM; the listing doesn't say. Ask for the test report's M2",
         cooling="water", label_supply="200-240 VAC, 1PH, 50/60 Hz, 1,600 VA (label photo, 2019 unit); the 2017 "
         "units' text says the same", runs_on_120V="no",
         price=4500.0, ship=(400.0, 900.0), ship_basis="freight by quote ('contact us for a quote'); estimate",
         imp=(0.0, 0.0), location="Rocklin, CA (local pickup in Rio Linda, CA)",
         seller="eBay vangheli777 (2,230 ratings, 99.7 %)",
         returns="'30-Day Returns, eBay Money Back Guarantee' (who pays return freight: unverified)",
         tested=("'Condition: Used. Operational status has not been verified - please review all photos.' No video, "
                 "no power reading"),
         hours="not stated", label_date="Mar 2019 (label photo), Jul 2017 (text); 'Made in Germany'",
         collimator=("'Includes laser unit, fiber delivery cable with process head, and documentation. Ships in its "
                     "wooden crate as pictured.' Photos: thin yellow fiber ending in a slim steel head with a red cap, "
                     "in foam. Head type and beam size not readable"),
         days_listed="25 each (items 800942937465, 800942937461, 800942937474)",
         po="not stated; eBay checkout. Over the card limit unless an offer under about $3,000 is accepted",
         risk="guarantee", level="L1h (as YLR-400-WC) with returns", D=5.0, m2=1.1, lam=1070,
         interface="Ethernet and the YLR interface connector (Lamon's text for the same model); not shown here",
         interlocks="not shown; the standard YLR's interlock pins (IPG's YLR guide)",
         fit=("serials run next to the Tennessee seller's (19024028 here, 19024029 there): one source. The standard "
              "YLR interface, not the EOS unit's connectors, so ftctl's wiring changes (hw/ipg.py's RS-232 commands are "
              "common to the YLR family). Chiller and 208/240 V circuit as OCO-M6860"),
         source=[EBAY + "800942937465", EBAY + "800942937461", EBAY + "800942937474"],
         read="2026-12-15T04:15Z (via PicClick; photos 04:19Z)",
         unverified="single-mode; collimator; whether it lases; return freight terms; hours"),
    dict(id="HOU-400SM", status="candidate", model="IPG YLR-400-SM-EOS", power_W=400,
         single_mode="yes: SM in the model", cooling="water (water in/out, 3.5 bar, on the label panel; PR 375)",
         label_supply="1/N/PE 200-240 VAC, 10 A (label; PR 375, Dec 11)", runs_on_120V="no",
         price=3995.0, ship=(500.0, 500.0), ship_basis="freight; $500 is space.py's estimate", imp=(0.0, 0.0),
         location="Houston, TX", seller="eBay howfactor (26,198 ratings, 100 %; on eBay since 1999 per PR 375)",
         returns="'14-Day Returns, eBay Money Back Guarantee'; buyer pays return shipping (PR 375)",
         tested="'Condition: Used ... removed working from a large shop.' No video, no power reading",
         hours="not stated", label_date="Apr 2016, Made in Germany (PR 375)",
         collimator="no fiber in the photos (PR 375): if it was cut, IPG must fit a new fiber and collimator",
         days_listed="772", po="not stated; eBay checkout. Over the card limit at its asking price",
         risk="guarantee", level="L1d", D=5.0, m2=1.1, lam=1070,
         interface="INTERLOCK, MODULATION, RS-232, ANALOG CONTROL (label panel; PR 375): as L1",
         interlocks="as L1", fit="as OCO-M6860 if its fiber is intact; 14-day returns is half the window",
         source=[EBAY + "387576560381"], read="2026-12-15T04:14Z (via PicClick)",
         unverified="fiber and collimator; hours; output power"),
    dict(id="MAV-400WC-Y14", status="candidate (price)", model="IPG YLR-400-WC-Y14 with an IPG P30-001214 collimator, "
         "new, open box (serial 21112225, Dec 2021)", power_W=400,
         single_mode="probably (no -MM); not stated", cooling="water", label_supply="not read (IPG sheet: 200-240 V)",
         runs_on_120V="no", price=20899.99, ship=(300.0, 800.0), ship_basis="freight at the buyer's expense, by quote; "
         "estimate", imp=(0.0, 0.0), location="Baroda, MI", seller="Maverick Industrial Sales (eBay, 36,878 ratings, 100 %)",
         returns=("'Warranty: We offer a 30 day warranty on all of our products, unless listed as a parts/not working "
                  "or specified in our return policy at the top of the page or the item description. If your item is "
                  "defective on arrival, please contact us directly for return/refund instructions.' (eBay's line "
                  "shows no returns, only the Money Back Guarantee)"),
         tested="'New item as seen in the images. Built in December of 2021. Buyer may inspect prior to purchasing.'",
         hours="new", label_date="Dec 2021 (text)", collimator="IPG P30-001214 collimator included (title)",
         days_listed="88", po="not stated; eBay checkout", risk="guarantee", level="", D=5.0, m2=1.1, lam=1070,
         interface="standard YLR (not shown)", interlocks="standard YLR (not shown)",
         fit="costs more than a new YLR-300-AC's estimate; water and 208/240 V", source=[EBAY + "298685514606"],
         read="2026-12-15T04:13Z (via PicClick)", unverified="label; collimator's beam size; single-mode"),
    dict(id="LR-7622", status="candidate (price)", model="IPG YLR-500-AC-Y11 (2018)", power_W=500,
         single_mode="yes: '500 Watt rack mount single mode ytterbium fiber laser' (listing)", cooling="air",
         label_supply="not shown; IPG's sheet and the Seoul YLR-500-AC's label: 200-240 V", runs_on_120V="no (probably)",
         price=14000.0, ship=(300.0, 800.0), ship_basis="freight; estimate", imp=(0.0, 0.0), location="San Francisco area",
         seller="Laser Resale item 7622 (broker marketplace)",
         returns="Included extras: only 'Demonstratable' ticked; 'Manual', 'Warranty', 'Training' and 'Installation' "
                 "unticked (screenshot)",
         tested="'Can provide video of laser operating.'", hours="not stated", label_date="2018",
         collimator="'Output beam fiber optic cable with Beam delivery ... HLC-8 connector': needs an HLC-8 collimator "
                    "that gives about 5 mm",
         days_listed="listed since at least Dec 11 (PR 375)", po="not stated ('Inquire')", risk="demonstrated",
         level="L1c", D=5.0, m2=1.1, lam=1070, interface="YLR-AC interface connector (PR 375)",
         interlocks="standard YLR", fit="HLC-8 collimator to buy; cap at 400 W in ftctl as PR 375 suggested",
         source=["https://www.laserresale.com/?fa=app.view&it=7622"], read="2026-12-15T04:22Z (through the tunnel)",
         unverified="label; hours; return terms beyond the unticked boxes"),
    dict(id="SEOUL-300", status="baseline (LO-LAS-02)", model="IPG YLR-300-AC (Mar 2020)", power_W=300,
         single_mode="yes (title; IPG)", cooling="air",
         label_supply="100-120/200-240 VAC, 1-ph, 1,250 VA max (label photo; process run, Dec 12)", runs_on_120V="yes",
         price=2999.90, ship=(1265.80, 1265.80), ship_basis="listed", imp=(0.0, 500.0), location="Seoul, KR",
         seller="eBay dy-global (10,800 ratings, 100 %)",
         returns="no returns shown; 'Power on tested, not functional tested. selling as it is' and 'Technical support "
                 "is not available.'",
         tested="power-on only; one photo shows 'Error: Fiber Interlock' (process run)", hours="not stated",
         label_date="Mar 2020", collimator="fiber coiled at the rear; no photo of its end",
         days_listed="698", po="eBay checkout; over the card limit, so it waits for a PO (process run)",
         risk="as_is", level="L1v2", D=5.0, m2=1.1, lam=1070,
         interface="INTERFACE (heavy-duty rectangular), REMOTE E-STOP, ETHERNET (photos)", interlocks="REMOTE E-STOP; "
         "fiber interlock in error in one photo", fit="cord ends bare: an electrician fits a plug",
         source=[EBAY + "205227463478"], read="2026-12-15T04:13Z (via PicClick)",
         unverified="what caused the fiber-interlock error; collimator; hours"),
    dict(id="SEOUL-500", status="comparison", model="IPG YLR-500-AC (serial PLMP32100999, Apr 2021)", power_W=500,
         single_mode="yes (title; item number YLRXS500AXXXX01U)", cooling="air",
         label_supply="200-240 VAC, 1PH, 50/60Hz, 1800 VA (label photo)", runs_on_120V="no",
         price=4999.90, ship=(1953.0, 1953.0), ship_basis="listed", imp=(0.0, 500.0), location="Seoul, KR",
         seller="eBay dy-global (10,800 ratings, 100 %)",
         returns="no returns shown; 'Power on tested, not functional tested. selling as it is' and 'Technical support "
                 "is not available.'",
         tested="power-on only; photos show the unit with its covers off", hours="not stated",
         label_date="Apr 2021, Made in USA", collimator="armored fiber from OPTICAL OUTPUT; end not shown (IPG: HLC-8 "
         "from 500 W)", days_listed="698", po="eBay checkout; over the card limit", risk="as_is", level="",
         D=5.0, m2=1.1, lam=1070, interface="ETHERNET, INTERFACE, REMOTE E-STOP (photos)", interlocks="REMOTE E-STOP",
         fit="HLC-8 collimator to buy; 208/240 V despite GoPhotonics' 100-240 V", source=[EBAY + "226548728754"],
         read="2026-12-15T04:13Z (via PicClick; label 04:17Z)", unverified="whether it lases; fiber end; why opened"),
    dict(id="TN-400WC", status="208/240 V, no returns", model="IPG YLR-400-WC x 4 (serials 20019220 Mar 2020, "
         "19024029 Mar 2019, 18034823 May 2018, 17092629 Oct 2017)", power_W=400,
         single_mode="probably (no -MM); not stated", cooling="water",
         label_supply="200-240 VAC, single phase, 1600 VA (listing text; 2020 unit's label in PR 375)", runs_on_120V="no",
         price=4500.0, ship=(400.0, 900.0), ship_basis="freight; estimate", imp=(0.0, 0.0), location="Springfield, TN",
         seller="eBay lamonindustrialsurplus (78 ratings, 100 %)",
         returns="no returns shown (only 'eBay Money Back Guarantee')", tested="not stated", hours="not stated",
         label_date="2017-2020, Germany", collimator="'Attached fiber optic output cable and termination'",
         days_listed="32 each (366807456317, 366807457643, 366807459056, 366807460019)", po="not stated",
         risk="as_is", level="L1h", D=5.0, m2=1.1, lam=1070, interface="Ethernet, remote interface (text)",
         interlocks="standard YLR", fit="as RKL-400WC, without returns",
         source=[EBAY + "366807456317", EBAY + "366807457643", EBAY + "366807459056", EBAY + "366807460019"],
         read="2026-12-15T04:14Z (via PicClick)", unverified="single-mode; whether it lases"),
    dict(id="VAL-500WC", status="208/240 V, no returns", model="IPG YLR-500-WC", power_W=500,
         single_mode="not stated", cooling="water", label_supply="not shown (IPG sheet: 200-240 V)", runs_on_120V="no",
         price=900.0, ship=(300.0, 700.0), ship_basis="not stated; estimate", imp=(0.0, 0.0), location="Vallejo, CA",
         seller="eBay chillandown8 (86 ratings, 100 %)", returns="no returns shown (only 'eBay Money Back Guarantee')",
         tested="'Unit works and functional.'", hours="not stated", label_date="not shown",
         collimator="fiber leaves the back panel; end not shown", days_listed="228 (price down from $1,300 OBO on Dec 11)",
         po="not stated", risk="as_is", level="L1g", D=5.0, m2=1.1, lam=1070, interface="Ethernet (title)",
         interlocks="not shown", fit="HLC-8 or other end: a collimator to find", source=[EBAY + "397901546949"],
         read="2026-12-15T04:15Z (via PicClick)", unverified="label; mode; fiber end"),
    dict(id="OCO-M6861", status="needs repair", model="IPG YLR-400-SM-EOS x 2", power_W=400,
         single_mode="yes (SM)", cooling="water (probably)", label_supply="200-240 V (same model as L1)",
         runs_on_120V="no", price=1299.99, ship=(300.0, 600.0), ship_basis="LTL freight; estimate", imp=(0.0, 0.0),
         location="El Paso, TX", seller="OCO Industrial (eBay ocoindustrial)",
         returns="'30-Day Returns' (eBay); the store's 30-day guarantee",
         tested="'Removed from working production line. All warranty seals are in place. Laser cable was cut'",
         hours="not stated", label_date="not read", collimator="cut: IPG must fit a new fiber and collimator "
         "(price and lead time unknown)", days_listed="9 (2 available)", po="as OCO-M6860", risk="guarantee",
         level="", D=5.0, m2=1.1, lam=1070, interface="as L1", interlocks="as L1",
         fit="only with IPG's repair", source=[EBAY + "820445948859"], read="2026-12-15T04:16Z (via PicClick)",
         unverified="IPG's repair price and time"),
    dict(id="LR-7955", status="120 V (48 V DC module), no warranty", model="Raycus RFL-C330-LM (2021), new old stock, "
         "15 available", power_W=350,
         single_mode="not stated; 'Beam delivery cable (yellow): 10 meters of 125um fiber' (a small core, so few-mode "
         "at most: inference)", cooling="water (listing)", label_supply="'48 volts DC Max 30A' (listing; label photo)",
         runs_on_120V="yes, through a 48 V 30 A supply (parts.csv L1v10): about 13.7 A at 120 V (2026-12-11 notes)",
         price=3100.0, ship=(300.0, 600.0), ship_basis="freight; space.py's estimate", imp=(0.0, 0.0),
         location="Eastern Massachusetts", seller="Laser Resale item 7955 (broker marketplace)",
         returns="Included extras: 'Manual' and 'Demonstratable' ticked, 'Warranty' unticked (screenshot)",
         tested=("'All these lasers are 0min run time and still in unopened packaging ... They should all function and "
                 "still have the \"Inspection Record Sheets\" from the manufacturer' and 'I could likely demonstrate "
                 "functionality in a few months'"),
         hours="0 ('0min run time')", label_date="2021, Made in China (label photo)",
         collimator="bare fiber end: connector and collimator not stated; a collimator to buy and fit",
         days_listed="listed since at least Dec 11 (parts.csv L1v9, read 2026-12-11T16:40Z)",
         po="not stated ('Inquire')", risk="as_is", level="L1v9", D=5.0, m2=1.1, lam=1080,
         interface="not documented: a Raycus module's own control port", interlocks="not documented (LASER_GATE: "
         "'interlock loop and collimator are ours to add')",
         fit="the only US-sold unit of 300 W or more that runs from 120 V besides the Seoul one, but no warranty, "
             "mode not stated, and the interlock and collimator are the lab's to add; the safety gate fails it",
         source=["https://www.laserresale.com/?fa=app.view&it=7955"], read="2026-12-15T04:47Z (through the tunnel)",
         unverified="mode and M2; fiber connector; interface; whether it lases; the 76 um spot (assumes a 5 mm "
                    "collimated beam and M2 1.1)"),
    dict(id="NEW-300AC", status="reference (new)", model="IPG YLR-300-AC, new, by quote", power_W=300,
         single_mode="yes (maker)", cooling="air", label_supply="100-240 V (IPG sheet)", runs_on_120V="yes",
         price=16000.0, ship=(300.0, 800.0), ship_basis="estimate", imp=(0.0, 0.0), location="IPG, Oxford MA",
         seller="IPG Photonics", returns="new, with IPG's warranty (term by quote)",
         tested="new", hours="0", label_date="new", collimator="affixed 5 mm", days_listed="",
         po="yes (a maker's quote)", risk="new", level="L1v1",
         D=5.0, m2=1.1, lam=1070, interface="analog, RS-232 or Ethernet", interlocks="two-loop hardware interlock",
         fit="estimate $12,000 / 16,000 / 23,000 and 77-105 days (process run LO-LAS-01)",
         source=["desktop-lpbf/pareto/process/options.csv LO-LAS-01"], read="estimate (process run, 2026-12-12)",
         unverified="price (no quote yet)"),
    dict(id="CN-500WC", status="non-US seller", model="IPG YLR-500-WC (several Shenzhen and Hong Kong sellers)",
         power_W=500, single_mode="one seller claims 'Single-mode 14μm Core Diam'", cooling="water",
         label_supply="not read (IPG sheet: 200-240 V)", runs_on_120V="no", price=5999.0, ship=(0.0, 500.0),
         ship_basis="free to $500 listed", imp=(0.0, 800.0), location="Shenzhen, CN; Hong Kong",
         seller="eBay autoelectro-hub (124 ratings), tongxun (15), instrutech-store (18), oiru-dev (88)",
         returns=("autoelectro-hub and tongxun: '30-Day Returns'; instrutech-store: '30-day return policy is "
                  "available. Return shipping fee is borne by the buyer.'; oiru-dev: '14-Day Returns'"),
         tested="'TESTED OK' in some titles; 'covered by our DOA warranty' (instrutech-store)", hours="not stated",
         label_date="not read", collimator="not read", days_listed="69-705",
         po="eBay checkout", risk="guarantee", level="", D=5.0, m2=1.1, lam=1070, interface="not read",
         interlocks="not read", fit="outside the US-seller scope: return freight abroad, customs; $5,999-7,370",
         source=[EBAY + "358609950640", EBAY + "366688661245", EBAY + "147623540855", EBAY + "396107965411"],
         read="2026-12-15T04:12-04:15Z (via PicClick)", unverified="nearly everything"),
]

# Seen and ruled out (not single-mode 300-500 W, or not a laser source you can buy)
OUT = [
    ("nevadasurplus YLM-100-AC '450W' (Sparks, NV; $3,999.99, 30-day returns)", "a 100 W module: its label reads "
     "24 VDC and 'MAX. RATED POWER 450 W', the electrical input", EBAY + "198840559164", "04:12Z"),
    ("Next Day Automation YLR-100-SM-C, 120 VAC ($3,900, 30-day returns)", "100 W", EBAY + "406326471084", "04:22Z"),
    ("YLR-200-AC-Y11 ($5,999) and YLR-200 ($3,200), Perkasie, PA", "200 W (dropped by the follow-up)",
     EBAY + "226967377561", "04:21Z"),
    ("L1b, YLR-200-SM-EOS, refurbished, Houston ($2,450, 30-day returns)", "200 W: design K's current laser",
     EBAY + "257041174571", "04:18Z (search result)"),
    ("YLR-700-WC-Y11, Scottsburg, IN ($8,000 + $125)", "700 W; no returns shown", EBAY + "186363459018", "04:21Z"),
    ("SPI 1 kW 'Red Cube', QBH end, Bedford, NH ($12,000)", "1 kW, QBH (multimode)", EBAY + "365958057514", "04:22Z"),
    ("SPI SP-400C PT-P00271-A x 6, Siek, Germany ($13,481-15,328 + about $870; 14-day returns)",
     "mode not stated; water; import from Germany at about three times the price", EBAY + "133838245614", "04:20Z"),
    ("YLR-400-WC 'Singelmode (3D Drucker)', Germany ($16,177.50)", "ships to Germany only", EBAY + "267720314545",
     "04:13Z"),
    ("EOS M280 printer, 400 W, Singapore ($99,999)", "a whole printer", EBAY + "277609945120", "04:22Z"),
    ("YLR-500-MM-WC and YLR-300-MM-WC units (many)", "multimode: no 76 um spot", "PicClick searches", "04:08-04:20Z"),
    ("Langer Engineering 'ipg laser 65' (Odoo shop)", "the '30-day money-back guarantee' is the shop template's text; "
     "the page returned HTTP 500 through the tunnel", "https://langer-engineering.odoo.com/shop/ipg-laser-65",
     "04:22Z"),
    ("Artisan Technology Group", "no unit of 300 W or more in stock (YLR-200-SM-EOS, out of stock); terms: 1-year "
     "warranty, 30-day returns with up to 25 % restocking", "https://www.artisantg.com/Terms", "04:08Z (sub-agent)"),
    # second pass, 04:39-04:42Z
    ("GSI JK200FL-EVA-5FWE, used", "200 W (dropped by the follow-up)", EBAY + "236801444536", "04:39Z (search result)"),
    ("LaserStar FiberStar 7601 fiber welders x 2 (EquipNet; model code 514-761-150-S-120-32-85-AC1-Q4)",
     "a welding workstation; its model code suggests 150 W at 120 V: below 300 W",
     "https://www.equipnet.com/laserstar-fiberstar-7601-514-761-150-s-120-32-listid-1091941/", "04:41Z (search result)"),
    ("Concept Laser X Line 2000R printers x 2, Hawthorne, CA (GovDeals lots 24854-908 and -909, make offer)",
     "whole large-format printers; their lasers are kW-class (maker's spec, not re-read here): outside 300-500 W",
     "https://www.govdeals.com/en/search?kWord=fiber%20laser", "04:41Z (search result)"),
    ("IPG YLM-900B, YLM-900D and YLM-700-PLD40-PC modules", "modules out of kW-class lasers, not lasers you can run",
     EBAY + "900031716411", "04:40Z (search result)"),
    ("IPG YLR-300-AC-ILT boards (a parted-out unit, several listings)", "boards only, no laser", EBAY + "336585028806",
     "04:40Z (search result)"),
    ("IPG YLR-150/1500-QCW-MM, 100-120 VAC", "quasi-CW and multimode", EBAY + "227568528565", "04:40Z (search result)"),
    ("IPG P30-001277 collimator, Minneapolis ($495, free shipping, 30-day returns, 44 days listed)",
     "an accessory, not a laser: its connector and beam size aren't stated. A possible collimator for an HLC-8 unit "
     "(SEOUL-500, LR-7622) once those are known", EBAY + "287696901872", "04:42Z"),
    ("Laser Resale 5974, SPI SP-400C-W-S6-A-A (redPOWER HS 400 W, Oct 2010, refurbished by SPI 2012), Minneapolis "
     "($19,950)", "costs more than a new YLR-300-AC's estimate; 'Warranty' is ticked, but the text's 'approx 6 month "
     "warranty left from original purchase' dates from a 2011 purchase; water; supply and mode not stated",
     "https://www.laserresale.com/?fa=app.view&it=5974", "04:47Z (screenshot)"),
    ("Laser Resale 6252, 7064 and 7027: SPI redPOWER R4 and SP-500C (Germany, Texas, Czech Republic; "
     "$17,500-32,725)", "all over $17,000, two outside the US, and the SP-500Cs have QBH ends (multimode by inference)",
     "https://www.laserresale.com/?fa=app.view&it=6252", "04:07-04:10Z (sub-agent; not re-read)"),
    ("CAE 9222198, IPG YLR-300-SM (2007)", "'Request Price'; no price, terms, label or photos on the page",
     "https://caeonline.com/buy/lasers/ipg-photonics-ylr-300-sm/9222198", "04:47Z"),
    ("CAE 293747895, IPG YLR-500-WC with a 'D25-F50 WC Collimator'", "'Request Price'; no terms; 208/240 V by IPG's "
     "sheet", "https://caeonline.com/buy/lasers/ipg-photonics-ylr-500-wc/293747895", "04:07-04:10Z (sub-agent)"),
]


def landed(r):
    lo = r["price"] + r["ship"][0] + r["imp"][0]
    hi = r["price"] + r["ship"][1] + r["imp"][1]
    return round(lo, 2), round(hi, 2)


def rows():
    out = []
    for r in ROWS:
        lo, hi = landed(r)
        out.append(dict(
            id=r["id"], status=r["status"], model=r["model"], power_W=r["power_W"], single_mode=r["single_mode"],
            cooling=r["cooling"], label_supply=r["label_supply"], runs_on_120V=r["runs_on_120V"],
            price_usd=f"{r['price']:.2f}", shipping_usd=f"{r['ship'][0]:.0f}-{r['ship'][1]:.0f} ({r['ship_basis']})",
            landed_low_usd=f"{lo:.0f}", landed_high_usd=f"{hi:.0f}",
            over_card_limit="yes" if lo > CARD_LIMIT else ("maybe" if hi > CARD_LIMIT else "no"),
            location=r["location"], seller=r["seller"], returns_or_warranty_verbatim=r["returns"], tested=r["tested"],
            hours=r["hours"], label_date=r["label_date"], collimator_and_fiber=r["collimator"],
            days_listed=r["days_listed"], po_or_invoice=r["po"], risk_class=r["risk"], model_level=r["level"],
            beam_mm=r["D"], spot_um=round(spot_um(r["m2"], r["lam"], r["D"]), 1), interface=r["interface"],
            interlocks=r["interlocks"], fit_notes=r["fit"], source=" ".join(r["source"]), read_utc=r["read"],
            unverified=r["unverified"]))
    for name, why, url, t in OUT:
        out.append({k: "" for k in FIELDS} | dict(id="out", status="ruled out", model=name, fit_notes=why, source=url,
                                                  read_utc=f"2026-12-15T{t}" if t[0].isdigit() else t))
    return out


if __name__ == "__main__":
    rr = rows()
    with open(HERE / "candidates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rr)
    for r in rr:
        if r["id"] != "out":
            print(f"{r['id']:14s} {r['power_W']:>4} W  {r['price_usd']:>10}  landed {r['landed_low_usd']:>6}-"
                  f"{r['landed_high_usd']:>6}  {r['runs_on_120V']:<16} {r['risk_class']:<12} spot {r['spot_um']} um")
