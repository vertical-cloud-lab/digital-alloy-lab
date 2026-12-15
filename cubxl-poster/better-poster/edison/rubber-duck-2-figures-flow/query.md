Please act as a critical design reviewer of a research poster, using the attached files:

- poster_100ppi.png: the poster (26.7 x 20 in) at 100 px per inch.
- glance_600px.png: the same poster at 600 px wide (what a passer-by sees from about 3 m).
- poster_brief.md: the audience, the format rules the lab follows (#betterposter and Jean-luc Doumont), what is real versus planned, and six candidate titles.

Please look at the images themselves (zoom into each card), not only the brief, and answer:

1. Figure quality, card by card (the ship and DED drawing; the bar chart of how long each step takes; the four CubXL frames; the three pictures of what Jarrett did; the "days until we know" pictograph in the left column). For each: does it carry exactly one message, is it readable at 1.5-2 m, are the labels big enough and on the figure, is anything ambiguous, cluttered or misleading (for example a scale, a bar length, a picture that looks like a photo but is a render)? Give the single most valuable fix for each.
2. Fit: does every element fit its space with sensible margins, alignment and white space? Point to anything cramped, empty, misaligned or visually heavier than its importance.
3. Flow: does the reader's path (billboard, then the four cards, then the footer) tell one story from why (Navy copper parts, 3D printing) to the problem (slow tests) to the solution (the CubXL) to progress (what Jarrett did, what's next)? Where does the story break or repeat? Is the pictograph at the bottom of the left column redundant with the top-right card, or useful repetition?
4. Wording: flag any claim that reads as a result when it is a plan or estimate, and any jargon a mechanical engineering undergraduate wouldn't know (for example DED, potentiostat, electrochemical test). Suggest exact replacements that keep each line about the same length.
5. Titles: rank the six candidate titles in poster_brief.md for a five-second read and for accuracy, and propose one better option if you have it (25 words or fewer).
6. Surprise and delight: Morrison says a poster should surprise and delight, but the delight should carry the finding. Does anything here do that (the ship in the waves at the bottom of the left column, the moon in the "by morning" square, the presenter's headshot taken on a ship's deck)? Suggest at most two additions that would delight without clutter.
7. A prioritized list of at most eight concrete edits (exact text or exact change), most important first.

Please be concrete and brief.

Note on the files: the upload service rejected the image files, so each image is attached as a base64-encoded text file. Decode them first in Python, for example `open('glance_600px.png','wb').write(base64.b64decode(open('glance_600px.png.b64.txt').read()))`, then view them: glance_600px.png.b64.txt is the 600 px glance image (PNG), and poster_100ppi.jpg.b64.txt is the 100 px per inch image (JPEG; the text calls it poster_100ppi.png).
