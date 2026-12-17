# Recompute R19: The vacuum for aluminum powder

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

- The lab plans to use an existing vacuum, a Nilfisk CFM 118 EXP (a 120 VAC electric industrial vacuum sold for
  hazardous locations), as the vacuum for cleaning up AlSi10Mg powder (20-63 µm, and finer condensate and spatter
  from the LPBF process) and later 316L. If it doesn't qualify, the alternative is buying a listed combustible-dust
  vacuum (about $3,200).
- The room: a powder lab with a containment enclosure.

## The question

1. What do NFPA 484 (now consolidated into NFPA 660) and NFPA 652 require of a portable vacuum used to collect
   aluminum powder and fines (listed for Class II Division 1 Group E? a wet-type separator? bonding and grounding?
   other conditions)? Cite the clauses as far as you can find them.
2. What is the Nilfisk CFM 118 EXP rated for (its listing, hazardous-location classes and groups, and any footnote on
   Group E)? Does it meet question 1 for aluminum powder, and for 316L?
3. If it doesn't, what does a compliant unit cost (a few examples with prices), and what interim practice (wet
   wiping, no vacuuming) would the standard accept?

**The decisions these numbers drive:** whether the $35,000 plan can count on the existing vacuum, or needs about
$3,200 more (which breaks the cap).
