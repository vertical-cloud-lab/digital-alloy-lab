## Shipping the list does not carry: a count of vendor orders (shipping_estimate.py)

384 lines to buy, $25,571 of goods, 67 vendor cells. Charges per class are assumed (see the script's header).

| class | vendor orders | goods | assumed charge each | shipping |
|---|---:|---:|---|---|
| small parcel | 44 | $10,278 | $9 to $15 | $396 to $660 |
| heavy or long parcel | 14 | $6,531 | $25 to $60 | $350 to $840 |
| freight | 1 | $1,144 | $150 to $300 | $150 to $300 |
| free delivery, pickup, or no vendor yet | 7 | $5,973 | $0 to $0 | $0 to $0 |
| freight already a list line | 1 | $1,645 | $0 to $0 | $0 to $0 |
| **all** | **67** | **$25,571** | | **$896 to $1,800** (3.5% to 7.0% of the goods) |

Of the small parcels, 23 are orders under $100 that carry $974 of goods between them: at $9 to $15 each their shipping is $207 to $345, 21% to 35% of what is in them.

Heavy or long: 80/20 Inc., Alcobra Metals, Baker's Gas & Welding (Harris), DENIOS, Electric Motor Warehouse, Harris Products (Lincoln Electric), MSC Industrial Supply, McMaster-Carr, Sigma-Aldrich, Speedy Metals, Uline, Unistrut (Unistrut Ohio), Unistrut (distributor), local gas supplier.

Not in this count: tariffs (Digi-Key flags 10 of its 13 lines), hazmat fees on the powder and on any chemical line, a liftgate or inside delivery for the bench, and return shipping.
