You are a first-time reader of a research poster at a university poster session (mechanical engineering and materials students and faculty walk past; later the same poster goes to TMS, a metals and materials conference). You know nothing else about the project. Please don't look anything up: judge only what is printed, as a passer-by would. Two files are attached:

- glance_600px.png: the whole poster, 600 px wide. That is about what the eye takes in from 3 m in a few seconds.
- poster_100ppi.png: the same poster (26.7 x 20 in) at 100 px per inch, for reading it up close.

Please answer in this order, and keep the steps apart: answer step 1 from the glance image alone, before you look at the second file.

1. Five seconds (glance image only): in one sentence, what is this poster's message? Where did your eye land first, and where next?
2. Thirty seconds (full image): what are the poster's main claims, and what does it show as evidence for each? In what order did you read the four panels, and did that order tell a story (why, problem, solution, progress)?
3. Claims and limits: list every factual claim (numbers, comparisons, statements about what the robot does or would do). For each, can you tell from the poster whether it is a measurement, an estimate or a plan? Flag anything a sceptical engineer or corrosion scientist could call overclaiming, or that reads as a result when it is a design. Flag the opposite too: a hedge that gets in the way.
4. Confusions: any word, label, symbol, picture or chart you weren't sure how to read, and what you guessed it meant. Include jargon a mechanical engineering undergraduate wouldn't know.
5. The questions you would ask the presenter, most wanted first.
6. VERDICT: print it as it is, or change something first? At most three changes, each with the exact new wording or the exact edit, and only changes that would alter what a reader takes away.

Please be brief and concrete.

Note on the files: the upload service rejected the image files, so each image is attached as a base64-encoded text file. Decode them first in Python, for example `open('glance_600px.png','wb').write(base64.b64decode(open('glance_600px.png.b64.txt').read()))`, then view them: glance_600px.png.b64.txt is the 600 px glance image (PNG), and poster_100ppi.jpg.b64.txt is the 100 px per inch image (JPEG; the text calls it poster_100ppi.png).
