# Recompute R05: Bed heater power, warm-up, and the 120 V circuit's load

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

- The heated bed for three tensile bars: a 6061 well block, 136 × 91 × 40 mm, with a 112.2 × 51.2 mm bore through it.
  In the bore, a 112 × 51 × 6 mm 6061 build plate (substrate) sits on a 24 mm thick 6061 heater platen; a gap of about
  0.1 mm of argon separates the platen's sides from the bore.
- Heaters: Ø6 × 20 mm cartridge heaters, 24 V, 50 W each: four in the platen and four in the block's walls (eight in
  all). Set point: 200 °C. Type K thermocouples.
- The block stands on four Macor standoffs over a radiation shield, on a stainless deck, inside a 16 × 12 × 8 in.
  304 stainless box filled with argon. While lasing, 86 L/min of argon crosses the plate from a 120 × 4 mm slot.
- The heater supply is a 24 V DC supply; the heaters are switched by SSRs.
- The rest of the 120 V, 20 A circuit that feeds the heater supply: a PC with the scan card (up to 400 W), the scan
  head's ±15 V supplies (up to 200 W), a 24 V control supply (up to 140 W), the motion stages' 48 V supply (up to
  70 W), a Raspberry Pi (up to 27 W) and monitoring (up to 15 W).

## The question

1. The bed's heat loss at 200 °C with the argon flowing and with it off (conduction through the standoffs and the
   heater platen's mount, convection to the argon, radiation to the box): the heater power held at steady state.
2. The warm-up time of the plate and the block to 200 °C with all eight heaters on.
3. The DC current of the eight heaters at 24 V, and what size of 24 V supply it needs (continuous and with margin).
4. The circuit's AC load at maximum (W and A, with each supply's efficiency and power factor), against the NEC
   continuous-load rule for a 20 A branch circuit (80 %, 16 A). Is the circuit enough? Count inrush.
5. The laser's heat into the bed while building (absorbed power about 0.3-0.6 of 255-400 W, at about 80 % duty): does
   the bed then need cooling or dwell time to stay near 200 °C?

**The decisions these numbers drive:** the heater supply's size (a 350 W or a 600 W supply); whether one 120 V circuit
is enough; the bed's warm-up in the schedule; whether the build needs dwell time.
