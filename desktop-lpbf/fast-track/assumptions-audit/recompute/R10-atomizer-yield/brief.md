# Recompute R10: The atomizer's yield in 15-63 µm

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

- The lab's atomizer is an ultrasonic atomizer: a rod of the alloy is melted by induction and the melt drips onto a
  sonotrode plate vibrating at tens of kHz (20-40 kHz class; the exact frequency of this unit isn't given), which
  breaks it into droplets that solidify in flight in argon. A run takes a charge of about 300 g (a 19 mm rod).
- The alloys: AlSi10Mg and other Al-Si alloys (a 319-type Al-Si-Cu), later 316L.
- FT-1's powder specification: 20-63 µm (at most 5 wt % over 63 µm by sieve, at most 5 vol % under 20 µm); a
  campaign of first builds needs on the order of 1 kg of in-spec powder.

## The question

1. What particle size distribution does ultrasonic atomization give for an Al-Si melt at 20, 35 and 40 kHz? Use Lang's
   capillary-wave relation (d ≈ 0.34·(8πσ/(ρf²))^(1/3)) with the melt's surface tension and density, and the spreads
   published for ultrasonic atomizers (cite measured PSDs for Al alloys where you can find them).
2. The mass fraction of a run that ends up in 15-63 µm and in 20-63 µm, low / expected / high, and how much of the
   charge is lost (skull, satellites, splats, the crucible's heel).
3. How many runs make 1 kg of 20-63 µm powder? When is buying commercial powder the better choice?

**The decisions these numbers drive:** whether FT-1's first builds can use the lab's own powder or need a purchase;
how many atomizer runs (and days) the powder for a campaign takes.
