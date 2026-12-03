# Narration: From grams to production (#320)

The narrated video for [`advanced-manufacturing/`](../README.md). [`make_video.py`](make_video.py) reads this
file: each `##` heading is a scene (`id | title on screen`) and each line under it is one sentence, spoken by
Kokoro TTS and shown as a caption. `{written|spoken}` shows the first form on screen and speaks the second.
Numbers are as in the README, [`equipment.csv`](../equipment.csv) and [`costs.csv`](../costs.csv).

## intro | From grams to production
This video walks through the equipment and workflows that take a new alloy from a lab's gram-scale discovery loop to pilot and production scale.
It also gives rough prices for that equipment, new and used, with a source for every number.

## today | Where the lab sits today
Every discovery step the lab runs now works on grams to about a kilogram.
Ultrasonic atomizer charges are {0.2 to 1 kilogram|point two to one kilogram}, the laser powder bed fusion hopper takes about a kilogram, and the {DED|directed energy deposition} hoppers about two.
Pilot processing starts at 5 to 500 kilograms, and production runs in tonnes.
That is a gap of about a thousand times in mass.

## cooling | Cooling rate: the other half of the gap
Mass is only half of the gap, because cooling rate during solidification sets the microstructure.
Sand castings, die castings and direct-chill billets solidify at {0.1 to about 100 K/s|a tenth of a kelvin per second to about a hundred}.
No bulk casting in this table is faster than about {130 K/s|a hundred and thirty}.
Laser powder bed fusion of aluminum solidifies at a hundred thousand to ten million {K/s|kelvin per second}.
So an alloy found on prints is not automatically a casting or wrought alloy, and that is worth testing early, on grams.
A copper wedge mold covers {0.25 to 100 K/s|a quarter of a kelvin per second to a hundred} in a single pour.

## ladder | What the processing equipment costs
Here is the processing equipment ladder, with approximate prices.
On the left is how much metal one run handles, and on the right the price, both on log scales.
Blue bars span new prices from federal purchase records, public tenders, list prices and press releases, and orange rings are used listings on second-hand marketplaces.
At the discovery end, arc melters, jeweler's rolling mills and heated bench presses cost about 5 to 30 thousand dollars new, and lab spark plasma sintering presses 135 thousand to 1.4 million.
Screening tools span used induction melters at 5 to 13 thousand dollars, lab hot isostatic presses at 150 thousand to 1.4 million, and printers in the {EOS M 290|E-O-S M 290} class, which federal buyers paid half a million to 1.4 million for.
Pilot melting, forging and extrusion equipment costs about half a million to five million dollars.
Production presses, hot isostatic presses and extrusion lines cost tens of millions, and one aluminum heat-treatment line about 180 million.
Used machines often list for a tenth to a fifth of the cheapest new price, such as an {SLM 280|S-L-M 280} printer at 71 thousand dollars and a spark plasma sintering press at 25 thousand.
Large melting furnaces hold their value better: a used vacuum arc remelting furnace lists at 1.1 million dollars, about 60 percent of the one new price found.

## testkit | What the test and characterization kit costs
Testing has its own price ladder, and here the used market is deep.
Conductivity meters, ultrasonic flaw detectors and ultrasonic processors for cavitation tests cost under twenty thousand dollars.
Salt-fog and cyclic corrosion cabinets mostly cost 9 to 52 thousand dollars, with one chamber at 230 thousand, and tribometers and Charpy testers 54 to 130 thousand.
Spark emission spectrometers, laser flash instruments and indentation plastometers run about 50 to 270 thousand.
Servo-hydraulic frames cost 150 to 360 thousand, and Gleebles, serial-sectioning robots and {CT|C-T} scanners 400 thousand to two million.
Used test equipment also lists well below new: salt spray cabinets for about 3 to 14 thousand dollars, spark spectrometers for 16 to 41 thousand, and a servo-hydraulic frame for 37 thousand, a quarter of the cheapest new one.
Used listings are asking prices, often without installation, service or software, so they are a floor rather than a quote.

## bridges | The cheapest bridges between scales take grams
The cheapest bridges between scales take grams, not tonnes.
Copper wedge and step molds test cooling-rate sensitivity on less than a kilogram.
A constrained-rod mold with a load cell ranks hot tearing.
A Gleeble or dilatometer runs rolling and forging schedules on a few grams per specimen.
Laser single tracks on a cast plate give the printing microstructure of the same chemistry, and small punch and indentation plastometry stand in for tensile tests.

## gates | Gates for an alloy found on prints
Put together, this becomes a set of gates for each alloy found on prints.
Gate zero is computation, {CALPHAD|calphad} screening for castability and workability, in hours.
Gate one is arc-melted buttons, tens of grams, in days.
Gate two is a cast or rolled ingot of one to five kilograms, in weeks.
Gate three is a pilot heat of 10 to 500 kilograms, in months, and gate four is production heats, a specification and design allowables, over years.
Most alloys should stop at gate zero or one on the casting and wrought branches, and the point is to know which ones should not.

## access | Pilot scale you can rent instead of buy
Pilot scale can be rented rather than bought.
Ames Laboratory's Materials Preparation Center melts grams to 25 kilograms at cost recovery.
{NETL|N-E-T-L} Albany has vacuum induction melting up to 500 pounds, a press forge and rolling mills.
The Department of Energy's {METALLIC|metallic} center offers solid-phase processing from half a kilogram to a tonne, and {PNNL|P-N-N-L}'s shear-assisted extrusion turns powder or chips straight into tube and rod.
In Utah, {BYU|B-Y-U} already has a rolling mill, furnaces, load frames, an impact tester and a friction stir deposition machine.

## rent | Renting against buying
Renting is far cheaper than buying when only a few runs are needed.
Gleeble time at university facilities costs about 50 to 280 dollars an hour, against 0.6 to 2 million dollars to buy one.
Laser powder bed fusion time runs 105 to 300 dollars an hour plus powder, against half a million or more for a printer.
A commercial hot isostatic pressing run cost {NASA|NASA} about 2,600 to 4,300 dollars, and a lab {HIP|hip} run at Northwestern costs 525 to 1,050.
A contract vacuum induction melting order cost {NASA|NASA} about 18 to 19 thousand dollars, against half a million to 1.3 million for a furnace.

## qualify | Qualification sets the timeline
Qualification sets the timeline, not discovery.
Aerospace design allowables in {MMPDS|M-M-P-D-S} need 10 heats and 10 lots, at least 100 tests, all on production material.
{QuesTek|Quest-tek}'s computationally designed M54 steel went from a clean-sheet design to flight qualification in under six years.
The Materials Genome Initiative puts first use typically 10 to 20 years after initial research.
So the lab's job at scale is to hand over a ranked, de-risked alloy and its process window, not an allowable.

## options | Options, in order
In order, the options are these.
First, give each process route its own branch in the optimization graph, and screen every campaign alloy with {CALPHAD|calphad}, at no cost.
Second, buy a small casting kit: wedge, step and hot-tear molds, and a melting furnace, where used induction melters list for 5 to 13 thousand dollars.
Third, find a Gleeble to rent, at {BYU|B-Y-U}, at Colorado School of Mines, or by toll testing, before anyone buys one.
Fourth, check whether {BYU|B-Y-U}'s rolling mill rolls hot, and fifth, contact {METALLIC|metallic} and Ames about pilot heats for finalists.
Then plan the application tests for each target sector early, and fund in-house pilot pieces through {DURIP|D-U-R-I-P} or {MRI|M-R-I} in the 2027 cycles.

## outro | Sources
Every number in this video has a source in the advanced manufacturing folder of the digital alloy lab repository, linked in the description.
