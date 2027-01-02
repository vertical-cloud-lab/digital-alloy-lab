# R19 result: the vacuum for aluminum powder

## Short answer

| Quantity | Low | Expected | High |
|---|---|---|---|
| Does the existing CFM 118 EXP qualify for AlSi10Mg? | Yes, if Nilfisk's application engineer approves AlSi10Mg in writing | Conditional (nameplate Group E carries an asterisk) | No, if Nilfisk declines or requires an immersion separator |
| Extra spend to buy a listed Group E unit | $3,200 (the brief's figure) | about $4,560 | about $5,000 |
| Extra spend to retrofit the existing unit (immersion separator) | about $1,500 | about $2,500 | about $3,500 (all three unverified, no price found) |
| Interim hand-cleanup kit (scoops, natural-fiber brushes) | $100 | $250 | $500 (my estimate, unverified) |

Bottom line: do not count on the existing vacuum as a given. The nameplate says Class II Group E, but with an asterisk and a
Nilfisk footnote that sends metal alloys to "individual approval by our application engineer". Get that approval in writing
before relying on it. Until then, carry the roughly $3,200 line, or run the interim practice below, which needs no vacuum.

## Q1. What NFPA requires of a portable vacuum for aluminum powder

Source: NFPA 484, 2015 edition (full text, preview copy), https://avadocuments2026.com/preview/nfpa-484-2015.pdf, which I opened.
NFPA 484 is now folded into NFPA 660; I could not open the 660 text (the annex and the current edition's clause numbers are
not verified here). The 2020 committee document confirms the vacuum rules live in 484 Chapter 13/Section 11.6 and 15.3.1.5
(additive manufacturing portable vacuums comply with 13.4), and that a task group was reworking them
(https://www.nfpa.org/api/files?path=%2Ffiles%2FAboutTheCodes%2F484%2F484_CMD_CMM_A2021_SDAgenda_07_20.pdf).

- 9.5.6.1: portable vacuums for combustible metal powder and dust "shall be used only if listed or approved for use with
  Group E dusts (combustible metal dust) and shall be identified for use with specific metals only." Note the wording is
  "listed or approved", so a Group E rating is the test, not a wet-type separator in the 2015 text.
- 7.5.4: portable only for small residual amounts after preliminary cleanup; emptied at the end of each shift; not a primary collector.
- 7.5.2 / 9.5.2: bonded and grounded. 9.5.6.3: conductive hose, conductive spark-resistant nozzles; 9.5.6.3.1 components bonded;
  9.5.6.3.2 periodic continuity tests. 7.5.5 / 9.5.6.2: a vacuum used for other materials is cleaned first and labeled.
- 7.3.3, 7.4.1-7.4.2: periodic cleanup uses conductive nonsparking scoops and soft brooms, or natural-fiber brushes, or a
  dedicated vacuum system; vacuums only for residual amounts.
- Not found in the text: an explicit "wet-type" requirement. Industry practice and vendors (Nilfisk, Dynabrade, Tiger-Vac) pair
  Group E metal dust with an immersion separator, and the NFPA 660 task includes UL 4040 (wet-type collectors for combustible
  metals), cited in a 2020 public comment. Treat wet-type as common practice, not as a clause I verified.
- OSHA: an interpretation letter says aluminum dust requires equipment approved for Class II Division 1, 29 CFR 1910.307(b)(2)
  (https://www.osha.gov/laws-regs/standardinterpretations/2003-08-22; seen in a search summary only).
- Aluminum Association guidance: "Standard commercial industrial vacuum cleaners must not be used... Vacuum cleaning systems,
  designed and certified for use with Group E combustible dusts may be used, with limitations (see NFPA 484)"
  (https://www.aluminum.org/sites/default/files/2021-11/Safe_Handling-Aluminum_Fine_Particles.pdf).
- NFPA 652: I did not open it; it points to the metals standard for metal dusts (from memory, unverified).

## Q2. The CFM 118 EXP

Source: Nilfisk 118 EXP brochure (opened): "CSA certified for use in Class I, Group D, and Class II, Groups E*, F, and G
environments"; stainless 304; 1000 W, 10 A, 115 V; "Non-sparking, conductive accessory kit included"; footnote "Collection of
commercial alloys is subject to individual approval by our application engineer."
Fisher Scientific's listing repeats "E*" with "additional equipment may be necessary to meet Group E requirements" (search
summary; the page itself timed out). Nilfisk's 2026 combustible dust brochure (opened) uses that same footnote for its other EXP
models and sells integrated and stand-alone immersion separators "for Group E metal dust" for its VHS110EXP, VHT and VHC lines,
and states these comply with NFPA 484. The CFM 118 EXP is not on that separator compatibility list (the list names VHS110EXP, VHT437/456EXP,
VHC110/120/200EXP). That omission is a risk: the old 118 line may have no immersion retrofit.

Verdict, aluminum (AlSi10Mg, plus fine condensate): conditional. Group E is on the nameplate (meets 9.5.6.1's "listed" prong), and
hose, kit and stainless body fit 9.5.6.3. Open: the asterisk, "identified for specific metals" (no per-metal identification found),
and Nilfisk's alloy approval. Operating limits (residual only, empty each shift, bonding, continuity tests) are your obligations.
Verdict, 316L: lower risk. Stainless steel powder is generally a weak or non-explosible dust (from memory, unverified);
test it per NFPA 484 Chapter 4 (ASTM E1226) before assuming. If it tests combustible, it is a metal dust and the same Group E rule applies;
if not, Group G/F ratings on the nameplate cover ordinary cleaning. Clean the unit between AlSi10Mg and 316L (7.5.5).

## Q3. Compliant units and interim practice

- Dynabrade electric Division 1 water immersion system 61517: $4,559.50 at A.M. Industrial (search snippet, not opened);
  Dynabrade 61495/61496 (compact electric/pneumatic Division 1 immersion) price on request; zoro page returned 403.
- McMaster-Carr 3527N1 metal-powder vacuum: NFPA 484 listed, Class II Div 1 and 2 (page opened, price hidden), dust bagged
  and submerged in a water or oil bath.
- Nilfisk VHS110EXP with immersion separator, QPS-certified for Group E (brochure opened, no price). Brief's ~$3,200 sits at the
  low end of what I found; I expect about $4,500.
- Interim practice the standard accepts (7.3.3, 7.4.1): conductive nonsparking scoops and soft or natural-fiber brushes; no
  vacuum at all. Compressed air blowdown is allowed only under 7.6 conditions. Water cleaning is 7.7 (not read). This is the
  zero-purchase fallback for residual powder cleanup; keep spilled powder in a conductive sealed container.

## Thresholds that change the decision

- If Nilfisk approves AlSi10Mg in writing and the unit is grounded and continuity-tested: existing vacuum counts, $0 extra.
- If Nilfisk refuses or asks for an immersion separator the 118 line cannot take: spend $3,200 to $5,000 (9% to 14% of the cap).
- If the plan has under $3,200 of slack, use hand cleanup only (about $250) and do not vacuum aluminum at all.

## Unverified items

NFPA 660 current clause numbers; NFPA 652 text; the 484 annexes (A.7.5.4, A.9.5.6); the Fisher page; Dynabrade and Nilfisk
prices beyond the snippet; the separator and interim-kit costs (my bounds); stainless explosibility (memory).
