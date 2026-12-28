# Vendor page reads, 2026-12-28 (23:07Z to 23:23Z)

Read-only, anonymous visitor. Nothing was added to a cart, no sign-in, no quote or contact form.
Rows are in `results.csv` (27 rows). Prices are what the page showed at the read time.

## Read
- **IDEC US store** (us.idec.com now redirects to www.idec.com/en-us), through the rig: MSRP each for
  HW1K-2PB11 $247.52, XW1E-BV403M-R $83.47, FB3W-413Z $54.87, FB3W-512Z $59.09. "Check Availability" was
  pressed once (HW1K-2PB11): it went to the "Login to IDEC Portal" page, so no stock number without a login.
  The pages' structured data says "InStock" for all four; that is a flag, not a count.
- **Sager**, through the rig: D4NS-4CF $69.78 at qty 1, "In Stock: 4 Ready to Ship", "Tariff May Apply".
  HW1K-2PB11 $153.57 at qty 1, "In Stock: 0 / On Order: 0 / Factory Stock: 0", "10 Week Lead Time".
- **DwyerOmega**, through the rig: TC-T-NPT-U-72 $98.78, made to order, "Lead Time: 4 weeks".
  KMTXL-062U-6 $80.22, "1 In Stock", "Additional stock ships in 4 weeks".
- **Gems**, through the rig: 173931 $204.54 and 173931-C $212.79, both "Lead time: 20 days", no stock count.
  The two spec tables differ in two rows: 173931 has spade terminals and 180 F maximum, 173931-C has a
  3 ft 24 AWG 3-conductor PVC cable and 212 F maximum. The other 15 rows are the same.
- **Additive Plus**, from the runner: Carpenter Additive AlSi10Mg (PowderRange), 20-63 um, 10 kg is $830
  ($83.00/kg), "In stock", "In US stock - ready to ship", "Order today -> ships by Dec 30", made in Austria,
  ships as 2 x 5 kg containers. "Shipping cost is calculated at checkout." The page says the safety data
  sheet classes the powder as a flammable solid (H228); it states no hazmat fee or carrier limit.
  The same site lists two made-to-order alternatives (1-2 weeks): CNPC $410 and A-Powder $380 per 10 kg.
- **Global Industrial**, through the rig: WB606987BL bench $769.00, "Ships within 1 Business Day", no freight
  wording in the page text. Justrite 08496 appears in search as "Justrite 8496 10' Coiled Flexible
  Antistatic Wire Hand Clamp", model WBB875290, $57.56, "Ships in 5 Business Days".
- **JLCPCB news**, from the runner: no 2027 Spring Festival notice yet. Newest is "2026 Christmas and 2027
  New Year Holiday Notice" (Dec 24, 2026): PCB, SMT and stencil lines run as usual. Next is "Notice on
  Lead Time Adjustments for Multilayer and HDI PCB Orders" (Dec 22, 2026). Only the first news page was read.

## Not readable
- **RS Americas** (all 6 parts): 403 from the runner (tried on item 1), and 403 through the rig on all
  six. Item 1's page showed "Access is temporarily restricted - We detected unusual activity from your
  device or network"; the other five gave the same empty-body 403 and were not looked at.
- **Master Electronics** and **Onlinecomponents.com**: 403 from the runner, and through the rig
  "Access Denied - You do not have permission to access this resource". One page each was tried.
- **Zoro** (G0851855): 403 from the runner, and through the rig a 403 captcha page (DataDome), left untouched.

## Things to know
- The first loader pass did not recognize the RS block page (empty body text), so all 6 RS addresses were
  each loaded once before the block was noticed. None was loaded again. The loader now stops a site at
  the first 403 with an empty page.
- Global Industrial's first page (the bench search) came back as a 403 captcha page; the next page of the
  same list loaded normally, so the bench search was loaded one more time 5 minutes later and worked.
  Nothing was done to the captcha.
- The RS, Master Electronics and Onlinecomponents block pages print the visitor's network address. Their
  screenshots and saved copies were deleted, and the remaining files were checked for the tunnel's exit
  address (none found). One RS block-page screenshot was opened in the session before this was noticed.
- Inferred, not read: that "Check Availability" needs a login on the three IDEC pages where it was not
  pressed; that the Global Industrial search row "Justrite 8496" is part 08496 (product page not opened);
  that Additive Plus adds no hazmat charge (the page is only silent on it).
- Gems lists "Standard Flow Range 0.13 - 1.3" for both parts with no unit printed (GPM would be 0.5-5 L/min).
- Sager's D4NS-4CF search row showed prices but no stock; the stock came from its product page.
