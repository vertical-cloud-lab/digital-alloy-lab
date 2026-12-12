# Vendor reads for an argon gas sheet over a 112 x 51 mm plate (25-100 L/min)

Read 2026-12-12, 07:04-07:23 UTC, with WebSearch and WebFetch only. No logins, carts, quotes, uploads or
contact with vendors. Every row in `vendor_reads.csv` gives its source URL and read time. The times come
from `date -u` checkpoints taken between reads, so each is good to about a minute.

- **`status = read`** means the cited page or file was fetched live. `price_usd` holds only live-read
  prices. Non-USD prices are written with their currency (EUR, GBP).
- **Prices seen only in search-engine snippets** (the page itself was blocked) go in `notes` and are marked
  "snippet". Treat them as unverified.
- **Two PDFs could not be parsed by WebFetch** (Mott permeability data, Nex Flow X-Stream data). WebFetch
  saved both, and their text streams were extracted locally with a short Python stdlib script.
- **The Loc-Line 2026 price list** is the public `PriceList.xlsx`. It was downloaded with one plain HTTP
  GET (curl) because WebFetch cannot parse xlsx. Its manifold and nozzle prices match the live
  loc-line.com category pages read with WebFetch.

**Sites that blocked the fetcher:**
- 403: Zoro, Online Metals, Metals Depot, Motion/MSC, Misumi, the Spraying Systems portal, silvent.com,
  Keg Outlet, IMS Supply.
- 429: several Shopify stores (MoreBeer, Weldmonger, Canada Welding Supply, a Lechler reseller).
- No prices: McMaster-Carr renders specs to a non-browser fetch but not prices.

## Scale check

At 100 L/min, a 112 mm wide sheet leaves the outlet at:
- about 1.5 m/s if the outlet is 10 mm tall;
- about 0.75 m/s if it is 20 mm tall.

At 25 L/min, divide those by 4. The dynamic pressure of 1.5 m/s argon is only about 2 Pa, so an even
sheet needs an outlet face whose pressure drop is much larger than that. This favors porous or
fine-mesh faces over jets.

## 1. Compressed-air knives (6 in)

- **EXAIR Super Air Knife, live list prices (exair.com):**

  | Model | Material | Knife only | Kit |
  |---|---|---|---|
  | 110006 / 110206 | aluminum | $322 | $627 |
  | 110006SS / 110206SS | 303 stainless | $589 | $928 |
  | 110006SS-316 / 110206SS-316 | 316 stainless | $869 | $1,231 |

  - Global Industrial sells the 110006SS-316 for $829 and says it ships in 3 business days.
  - EXAIR says stock lengths of 3-108 in ship the same day if ordered by 2:00 ET (EXAIR blog, via search).
  - Catalog data with the standard .002 in shim:
    - 1.1 SCFM per inch at 20 psig, so 6.6 SCFM (187 SLPM) for a 6 in knife;
    - velocity 25 m/s at 6 in from the knife.
  - Aluminum shim sets include a .001 in shim. Stainless knives are rated to 800 F with stainless shims.
- **EXAIR Standard Air Knife:** 6 in, $234 aluminum or $406 for the 303 stainless (2006 / 2006SS). It uses
  3.4 SCFM per inch at 80 psig.
- **Nex Flow X-Stream 6 in** (10006X / XS / XHA): the data sheet lists 2.4 SCFM (68 SLPM) at 10 psig and
  5.6 SCFM (159 SLPM) at 20 psig. That is the only low-pressure data found, and it is inside the
  25-100 L/min budget. The price could not be read live (the product pages return 404). Snippets showed
  $446, and $315 on a 2017 price sheet.
- **Not readable:** McMaster (no prices), Silvent and Streamtek (no public USD price).
- **Verdict:** if a knife is used, take the EXAIR 110006 at $322 for a cheap test, or the 316 one at $829
  from Global Industrial. A Coanda knife is built to entrain about 30-40 times its own flow and to blow
  hard. At these flows the slot exit is near sonic (a .05 mm x 152 mm slot), so the sheet would be fast
  and would pull chamber gas in. It is a poor match for a low-velocity sheet over powder.

## 2. Flat-fan air nozzles and Loc-Line

- **Spraying Systems WindJet AA727-1/4-SS (11/15/23):** the smallest, size 11, gives 5.0 SCFM (142 SLPM)
  at 10 psi. Stainless is rated to 500 F. No public price: the portal blocked the fetcher, and pricing
  goes through sales.
- **Lechler Whisperblast 600.130.1Y (316L):** 12 m3/h (200 L/min) at 2 bar, rated to 550 C. No price
  shown; the e-shop link returned 404.
- **EXAIR flat Super Air Nozzles, 316 stainless:** 1126SS (1 in) $133, using 10.5 SCFM at 80 psig.
  1122SS (2 in) $173.
- **Silvent 971:** £378.22 UK list price.
- **Loc-Line 1/4 in system, 2026 list prices:**
  - flat slot 40 or 60, flat 5-hole and flat 7-hole nozzles: $8.15 per 4;
  - hose segments: $7.72 per 2;
  - Y: $7.72 per 2, and T: $8.53 per 2;
  - Modular Manifold Kit 21199: $17.17;
  - magnetic manifold kits: $41.53, $65.10 and $117.82.

  Loc-Line sells no fixed 2-, 4- or 8-outlet 1/4 in manifold; you build one from the modular pieces.
  Acetal is rated to 170 F at most, and the 1/4 in system to 55 psi.
- **Verdict:** Loc-Line is by far the cheapest way to try a row of fans (about $30 for 4-8 outlets), if the
  nozzle stays below 170 F. All of these are jets that merge downstream; none gives a uniform 112 mm
  sheet close to the outlet. Use them for quick tests, not as the final design.

## 3. Perforated sheet and wire cloth

- **McMaster-Carr** specs were read but not prices. The closest matches:
  - 9358T63: 304, 0.024 in thick, 0.045 in holes on 0.066 in centers, 37% open;
  - 9358T21: 0.03 in thick, 1/16 in holes, 23% open;
  - 9358T11: 0.024 in thick, 1/16 in holes, 30% open;
  - 3671T11: 316, 1/16 in holes, 41% open.

  The sheets come in 24x24 in and larger.
- **Online Metals and Metals Depot** list 20 ga sheet with 1/16 in holes and 23% open, but both blocked
  the fetcher (403).
- **TWP 100 x 100 mesh, 0.0045 in 304 (100X100S0045):** 140 um opening, 30% open, "from $10". The price of
  the 12 x 12 in option was not displayed.
- **Verdict:**
  - Mesh: buy TWP 100 mesh to layer behind a perforated face.
  - Perforated face: either buy McMaster 9358T63 (look up the price in a browser), or have SendCutSend
    or OSH Cut laser-cut the hole pattern into 0.030 in 304 (see item 6). That gives exactly the hole
    size and pitch wanted in a part already the right size.
  - A perforated face alone has a pressure drop of only a few Pa at these flows, so it needs a screen
    or porous layer behind it to spread the flow.

## 4. Porous sintered metal

- **Reichelt Chemietechnik (rct-online.de):** THOMAPOR 1.4404 (316L) plates with public prices:
  - 125 x 125 x 3 mm, 13, 20 or 32 um: EUR 251 net each;
  - 250 x 250 x 3 mm: EUR 582.

  Rated to 500 C in air. The page shows no stock or lead time, and no permeability data.
- **Mott 316L rolled sheet:** quote only. Its data sheet gives gas pressure drop (psid) =
  K_G x flux (acfm/ft2) x viscosity (cP) x thickness (in), with:

  | Grade | Thickness | K_G |
  |---|---|---|
  | 10 | 0.062 in | 7.0 |
  | 20 | 0.062 in | 4.7 |
  | 40 | 0.078 in | 2.9 |
  | 100 | 0.093 in | 1.9 |

  - **Worked example** (argon at 0.0225 cP, face 112 x 10 mm): 100 L/min gives about 13 kPa for grade 20
    and about 8 kPa for grade 100. 25 L/min gives 2-3 kPa.
  - That drop is thousands of times the exit dynamic pressure (about 2 Pa), so flow out of the face is
    very even. It also fits the few-kPa-to-1-bar supply.
- **TWP sintered multi-layer mesh, 10 um:** from $10 for the 2-layer (0.42 mm thick), or from $115 for the
  1-layer.
- **Not found or blocked:**
  - McMaster has no porous powder-metal sheet; it sells sintered 316 wire mesh, 5260N12/N13, with no
    price shown.
  - Misumi was blocked.
  - GKN, Porvair and Mott publish no prices.
- **Verdict: this is the best route to a low-velocity, even sheet.**
  - A slot plenum whose face is a porous strip about 112 x 10-20 mm.
  - One RCT 125 x 125 x 3 mm, 20 or 32 um plate (EUR 251) yields several such strips, cut by wire EDM.
  - The same face serves the 40 and 25 mm plates.
  - TWP's 2-layer sintered mesh is a cheap first test.
  - Delivery time to the US and the plate's permeability need to be confirmed.

## 5. Tube for a drilled-hole manifold, and spargers

- **U.S. Plastic 33105:** 3/8 in OD x 0.035 in wall, 316 seamless, 6 ft, $29.85. It is drop-shipped; no
  ship time is shown.
- **1/2 in tube:** U.S. Plastic 33111, 1/2 in OD x 0.049 in wall, 316 seamless, 6 ft, $62.11 (drop-shipped).
  The 0.035 in wall page returned 404, and Zoro (snippet $51.35) was blocked.
- **Swagelok SS-T6-S-035-20** (20 ft): about $236 at a reseller, but its page shows the price ambiguously.
  This is overkill here.
- **Pre-made spargers:**
  - Chemglass CLS-1380-15M porous tip, 15 um (Mott media): $274.40, 124 in stock.
  - Brewing "diffusion stones" (2 um, 316): about $8-20 by snippet.

  Both are point sources. No off-the-shelf perforated tube with about 1 mm holes and a public price was
  found; Mott's in-line spargers are quote-only.
- **Verdict:** U.S. Plastic 3/8 in 316 tube ($29.85) if a drilled-hole manifold is wanted. Expect jets from
  the holes unless the tube feeds a porous or mesh face (item 4).

## 6. Laser-cut sheet services (public pages only; nothing uploaded)

- **SendCutSend:**
  - 304 comes in .030, .048 and .060 in (no .036); 316 also comes in .060 in.
  - Minimum hole size (from its public specs file):

    | Material | Thickness | Min hole |
    |---|---|---|
    | 304 | .030 in | 0.015 in (0.38 mm) |
    | 304 | .048 in | 0.019 in (0.48 mm) |
    | 304 | .060 in | 0.024 in (0.61 mm) |
    | 316 | .060 in | 0.024 in (0.61 mm) |

  - Bending is offered for all three 304 thicknesses (bend radius 0.070-0.080 in, minimum flange 0.255 in).
  - Parts can be 0.375 x 0.25 in up to 44 x 30 in.
  - No minimum order. Shipping in the US is free on orders of $39 or more.
  - Production takes 2-4 business days; rush tiers go down to 24 h.
  - Prices come only from the instant quote, which needs a file.
- **OSH Cut, 304 #2B:**

  | Thickness | Recommended min hole | Absolute min hole |
  |---|---|---|
  | 0.036 in | 0.020 in | 0.010 in |
  | 0.048 in | 0.024 in | 0.012 in |
  | 0.060 in | 0.030 in | 0.015 in |

  - Bending is available.
  - Lead time is about 3 business days, or 1 day with expedite. Quotes need a file.
- **Verdict:** both can cut 0.5-1.0 mm holes in 0.030-0.060 in stainless. A perforated face with 1 mm
  holes in 0.030 in 304 is well within both shops' limits. Neither publishes a price per part.

## 7. Off-the-shelf laminar gas shrouds (welding)

- **Arc-Zone prices:**
  - CK TC-3S 3 in straight trailing shield: $900;
  - CK PC-4S 4 in rectangular back-purge shield: $550;
  - CK TC-3R radius shield: $1,025;
  - Argweld (HFT) flat or curved trailing shields, 4-12 in: $615-760 (popular sizes ship in 3-5
    business days, custom sizes in 2-4 weeks);
  - high-purity trail shields: $730-860;
  - flooding cups: $350-560;
  - CK large-diameter gas lens bodies: $20.77 each, sold in pairs.
- **Rapid Welding (UK):** CK TS200 torch-mounted trailing shield, £79.55 ex VAT.
- **Blocked:** Weldmonger and TIG Aesthetics (429).
- **Verdict:** these are proven laminar argon shrouds. The only maker found that states a flow gives
  15-20 SCFH (7-9 L/min) per shield (TIG Aesthetics, snippet). But they blow down onto a weld, not
  across a plate, and cost $550-900. A cheap $20 gas-lens screen stack, or the
  porous face in item 4, is the better thing to copy.

## 8. Vendor CAD (checked by name only, 2026-12-12 about 10:40 UTC)

Searched by part name with WebSearch only; no files were downloaded and no accounts were made. The study
does not need vendor CAD, since each nozzle family enters the model as its exit (see the README's Limits).

- **EXAIR** keeps 3D models and 2D drawings of its stock products, the Super Air Knife included, in a CAD
  library on exair.com that needs a free registration ([EXAIR blog, "CAD" tag](https://blog.exair.com/tag/cad/)).
  Not opened, by this run's rule against making accounts.
- **Spraying Systems** has a CAD library, CAD File Central, that lists models for its WindJet air
  nozzles, the AA727 included ([spray.com CAD Central](https://spray.com/resources/cad-central)). Its
  product portal returned 403 to the fetcher earlier (above).
- **Loc-Line:** no CAD was found on Loc-Line's own site by search. McMaster-Carr offers downloadable models
  of some Loc-Line nozzles (for example its stream-spray nozzle, [10095K24](https://www.mcmaster.com/product/10095K24/)),
  but none was found for the flat nozzles.
- **The recommended parts** (the laser-cut stacks and the DMLS nozzles) have no vendor CAD: each needs a new
  drawing, as their rows in `options.csv` say.
