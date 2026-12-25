# Start-up in every order

Every order of the ordinary actions (nine operator actions, plus time passing in the program), walked by `run.py` from everything off. "Marking" means the supervisor is in a layer, the laser gives light and the mirrors are moving.

## As planned today: no source for the host beat (S1), firmware head check off (S2), no step for the board's RESET (S4)

- States reached: 114.
- Marking reached: **no, in no order**.
- States with light nobody asked for: 0.
- States with light on a beam that is not moving: 0.
- States where the program has ended and the laser is still enabled (EMON): 0.

Ways the program stops, each with the shortest order that gets there:

| Stop reason | Shortest order |
|---|---|
| laser not answering at connect | host on → start the program |
| operator prompt not answered | cabinet 24 V on → host on → laser mains and key on → start the program → (time) purge done → (time) heat and home done → (time) a prompt times out |
| SCANNER_FAULT at arm | cabinet 24 V on → host on → laser mains and key on → lid closed, key on → SAFETY RESET → LASER START → start the program → (time) purge done → (time) heat and home done → (time) arming steps run |
| ARM refused: PERMIT | cabinet 24 V on → host on → laser mains and key on → head +/-15 V on → lid closed, key on → SAFETY RESET → LASER START → start the program → (time) purge done → (time) heat and home done → (time) arming steps run → (time) first scan starts |

## The host beat added (toggled by the supervisor's loop); the rest as planned

- States reached: 132.
- Marking reached: **yes**.
- Shortest order that marks: cabinet 24 V on → host on → laser mains and key on → head +/-15 V on → lid closed, key on → SAFETY RESET → LASER START → start the program → (time) purge done → board RESET → (time) heat and home done → (time) arming steps run → (time) first scan starts.
- States with light nobody asked for: 0.
- States with light on a beam that is not moving: 0.
- States where the program has ended and the laser is still enabled (EMON): 0.

Ways the program stops, each with the shortest order that gets there:

| Stop reason | Shortest order |
|---|---|
| laser not answering at connect | host on → start the program |
| operator prompt not answered | cabinet 24 V on → host on → laser mains and key on → start the program → (time) purge done → (time) heat and home done → (time) a prompt times out |
| SCANNER_FAULT at arm | cabinet 24 V on → host on → laser mains and key on → lid closed, key on → SAFETY RESET → LASER START → start the program → (time) purge done → (time) heat and home done → (time) arming steps run |
| ARM refused: PERMIT | cabinet 24 V on → host on → laser mains and key on → head +/-15 V on → lid closed, key on → SAFETY RESET → LASER START → start the program → (time) purge done → (time) heat and home done → (time) arming steps run → (time) first scan starts |

Order rules found (the first must come before the second, or that run never marks; rules that follow from two others are left out):

- cabinet 24 V on before SAFETY RESET
- cabinet 24 V on before board RESET
- cabinet 24 V on before (time) purge done
- cabinet 24 V on before (time) heat and home done
- host on before start the program
- laser mains and key on before LASER START
- laser mains and key on before start the program
- head +/-15 V on before (time) arming steps run
- head +/-15 V on before (time) first scan starts
- lid closed, key on before SAFETY RESET
- SAFETY RESET before LASER START
- LASER START before (time) arming steps run
- LASER START before (time) first scan starts
- board RESET before (time) first scan starts
- start the program before board RESET
- start the program before (time) purge done
- start the program before (time) heat and home done
- start the program before (time) arming steps run

## With the fixes: host beat, RESET step and fault reset in the supervisor, head mask set, laser mode confirmed

- States reached: 135.
- Marking reached: **yes**.
- Shortest order that marks: cabinet 24 V on → host on → laser mains and key on → head +/-15 V on → lid closed, key on → SAFETY RESET → LASER START → start the program → (time) purge done → board RESET → (time) heat and home done → (time) arming steps run → (time) first scan starts.
- States with light nobody asked for: 0.
- States with light on a beam that is not moving: 0.
- States where the program has ended and the laser is still enabled (EMON): 0.

Ways the program stops, each with the shortest order that gets there:

| Stop reason | Shortest order |
|---|---|
| laser not answering at connect | host on → start the program |
| operator prompt not answered | cabinet 24 V on → host on → laser mains and key on → start the program → (time) purge done → (time) heat and home done → (time) a prompt times out |
| SCANNER_FAULT at arm | cabinet 24 V on → host on → laser mains and key on → lid closed, key on → SAFETY RESET → LASER START → start the program → (time) purge done → (time) heat and home done → (time) arming steps run |

Order rules found (the first must come before the second, or that run never marks; rules that follow from two others are left out):

- cabinet 24 V on before SAFETY RESET
- cabinet 24 V on before board RESET
- cabinet 24 V on before (time) purge done
- cabinet 24 V on before (time) heat and home done
- host on before start the program
- laser mains and key on before LASER START
- laser mains and key on before start the program
- head +/-15 V on before (time) arming steps run
- head +/-15 V on before (time) first scan starts
- lid closed, key on before SAFETY RESET
- SAFETY RESET before LASER START
- LASER START before (time) arming steps run
- LASER START before (time) first scan starts
- board RESET before (time) first scan starts
- start the program before board RESET
- start the program before (time) purge done
- start the program before (time) heat and home done
- start the program before (time) arming steps run

