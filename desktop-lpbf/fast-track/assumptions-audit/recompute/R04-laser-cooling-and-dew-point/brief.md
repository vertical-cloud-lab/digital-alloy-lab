# Recompute R04: Laser cooling water, the dew point and IPG's inlet spec

For issue 560's assumptions audit. This brief is all the design information the checker got.

## Ground rules

- **You are an independent checker.** Work from first principles and primary sources only: makers' datasheets and
  manuals, standards, peer-reviewed papers, and textbooks. **Do not open, grep or list any file in this repository
  outside this folder**, and don't search GitHub or the web for this project (the "desktop LPBF" or "FT-1" of
  vertical-cloud-lab). The point is an answer that doesn't lean on the design's own analysis. The design facts below
  are all you get from the design.
- Write only in this folder: `recompute.py` (a self-contained Python script, numpy/scipy are fine, that computes every
  number in your answer and prints it; run it) and `result.md` (your answer).
- `result.md`: start with a short answer (the numbers, each as low / expected / high). Then each assumption with its
  source (URL or DOI, with the page, table or clause), what you couldn't pin down and how you bounded it, and the
  threshold at which your answer would change the decision named in the question.
- Use US spelling. The repository is public: write no personal details or secrets, and never print environment
  variables.
- Finish by 11:50 UTC at the latest (check `date -u`). Your final reply: a summary of your numbers in 250 words or less.

## The design (facts only)

- Laser: a used IPG YLR-400-SM-EOS (CW single-mode, 1070 nm, 400 W, 6U rack chassis, water in and out on the back; its
  label reads 200-240 VAC, 10 A, and gives the water connections as 3.5 bar). Its own water-cooling spec sheet wasn't
  found.
- The scan head (SCANLAB hurrySCAN 25) has a water-cooled aperture.
- Site: room CB 154, Clyde Building, BYU, Provo, Utah (elevation about 1,390 m). The laser stands inside a containment
  enclosure in the room, whose air goes through a dehumidifier (recirculating, 337-391 CFM). The atomizer's maker in
  the same room asks for 70 % RH or less. Room temperature is assumed 20-26 °C.
- The building's chilled water is available at a tap in the room. Its supply temperature isn't known yet (Facilities
  hasn't answered).
- The plan: a closed secondary water loop (a brazed-plate heat exchanger, a pump, a 5 gal reservoir, a temperature
  control valve on the building side) serving the laser and the scan head. The fallback is a small recirculating
  chiller on its own circuit.

## The question

1. What does IPG specify for the cooling water of a YLR-series single-mode fiber laser of this size: inlet temperature
   range, flow, pressure, water quality, and the dew-point condition? Find the closest IPG spec sheets or manuals
   (cite each, and say how close the model is).
2. The heat to the water at 400 W output (and at idle), and the flow it needs for a given temperature rise.
3. The room's dew point: indoor Provo conditions over a year, and with the enclosure's dehumidifier. The lowest safe
   inlet water temperature, with a margin.
4. If the building's chilled water is at 5.5-10 °C, what must the secondary loop's set point and low-temperature trip
   be? What happens if the loop runs too cold or too warm (condensation in the laser, power drop, shutdown)?
5. Which day-0 measurement settles it?

**The decisions these numbers drive:** building the secondary loop (about $3,500-5,500) against buying a chiller
($1,000-2,500 plus a circuit); the loop's set point and trips; how much Facilities has to agree to.
