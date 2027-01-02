# Recompute R13: The chiller now: its circuit, its pump against the laser's pressure limit, and its heat in the room

For issue 560's assumptions audit. This brief is all the design information the checker got.

## Ground rules

- **You are an independent checker.** Work from first principles and primary sources only: makers' datasheets and
  manuals, standards, peer-reviewed papers, and textbooks. **Do not open, grep or list any file in this repository
  outside this folder**, and don't search GitHub or the web for this project (the "desktop LPBF" or "FT-1" of
  vertical-cloud-lab). The point is an answer that doesn't lean on the design's own analysis. The design facts below
  are all you get from the design.
- **Read the primary sources, don't recall them.** Load the web tools first (ToolSearch with the query
  `select:WebSearch,WebFetch`), then search for and open the datasheets, standards and papers you cite. Mark any
  value you couldn't open as "from memory, unverified".
- Write only in this folder: `recompute.py` (a self-contained Python script, numpy/scipy are fine, that computes every
  number in your answer and prints it; run it) and `result.md` (your answer).
- `result.md`: start with a short answer (the numbers, each as low / expected / high). Then each assumption with its
  source (URL or DOI, with the page, table or clause), what you couldn't pin down and how you bounded it, and the
  threshold at which your answer would change the decision named in the question.
- Use US spelling. The repository is public: write no personal details or secrets, and never print environment
  variables.
- Finish by 12:30 UTC at the latest (check `date -u`). Your final reply: a summary of your numbers in 250 words or less.

## The design (facts only)

- The plan buys a TEYU (S&A) CW-6000DN recirculating chiller, 110 V 60 Hz version, as the `now` cooling, to cool an IPG
  YLR-400-SM-EOS fiber laser (400 W out; its label reads 200-240 VAC, 10 A, water connections at 3.5 bar) and a
  water-cooled scan head aperture, plus a calorimetric beam dump on a branch during the power check (up to 400 W).
- The chiller gets a dedicated 120 V, 20 A circuit (a Facilities job).
- The laser stands inside a containment enclosure of about 1,300 ft³ (37 m³) in room CB 154; the enclosure's air is
  recirculated through a dehumidifier at 337-391 CFM; its fresh-air supply and its cooling aren't known. The room's
  temperature is assumed 20-26 °C.
- A closed loop on the building's chilled water is the later alternative.

## The question

1. From TEYU's own data for the CW-6000DN (110 V model): cooling capacity, rated current and maximum current, the plug,
   the pump's maximum pressure and flow, the temperature stability. Cite the datasheet or manual.
2. Is a dedicated 120 V 20 A circuit enough under the NEC (210.19-210.23 for cord-and-plug equipment, and Article 440
   for hermetic refrigerant motor-compressors, MCA/MOP if the nameplate gives them)? If not, what circuit is needed?
3. The laser's allowed inlet pressure (IPG's sheets for this family give a 3.5 bar maximum on many models; check): does
   the chiller's pump exceed it with the laser's branch closed or partly closed, and what bypass or relief does that
   need?
4. The heat the chiller rejects into the enclosure (the laser's and head's heat plus the compressor's), and the
   enclosure's temperature rise for a plausible fresh-air or cooling rate. Does it push the room past 26 °C, or the
   dew point past the laser's water temperature?

**The decisions these numbers drive:** buying the chiller now (about $1,000) rather than the building loop (about
$3,500) later; the circuit to ask Facilities for on day 0; whether the chiller needs a bypass or a relief valve.
