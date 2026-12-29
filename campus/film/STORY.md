# The short film for AUDI 801
Anik, 28 Dec: a cute short film of the two of them, shown in the hall like a cinema, made with Google Flow.
State, 28 Dec 16:55: **finished.** `the_other_end.mp4` (28.5 seconds, 1920 x 1080, quiet natural sound), the same file as `campus/site/film/film.mp4`. Anik chose the painted look, `look_A_painted.jpg`. The six opening pictures are in `opening/`, the six clips as they came from Flow in `clips/`, the wording in `pictures.json`. `python3 join.py` joins the clips again and copies the film into the site.

## The film: "The Other End" (28.5 seconds, no talking)
One end of a red thread is on the steps. Ajra picks it up and follows it. It is the same thread that leads the visitor through the campus.

| # | Seconds | What happens | Motion |
|---|---|---|---|
| 1 | 5 | Early morning on the steps. She finds the thread and gives it a tug. It tugs back. | Still, then a slow push in |
| 2 | 5 | She runs along the corridor with the thread in her hand, faster and faster. | Gliding sideways with her, pillars flash past |
| 3 | 5 | Sudden rain. The thread goes under an umbrella that is much too small for the tall person holding it. | Straight on, still |
| 4 | 5 | They share it. His whole left side gets wet. The sky runs from grey to gold behind them. | They stay, the day goes by |
| 5 | 5 | A door slides open on a dark hall with two free seats and popcorn. | Slow push through the door |
| 6 | 7 | They sit, seen from behind. On the screen in front of them: the two of them, sitting, seen from behind. She waves. So does she. | Very slow pull back, until their row meets the visitor's row |

The last picture looks like the hall the visitor is standing in, so the film ends where the walk goes on.

## Rules kept
- Drawn from words only. No photo, no name and no university name goes to Google.
- The pair with simple drawn faces and cute eyes. Ajra 1.68 m: blue, navy and white striped kurti, black trousers, red bow. Tashfeen 1.88 m: round glasses, messy straight hair, white football jersey with navy trim and 7, charcoal trousers. No club badge, no artwork from any film.
- In the last scene Ajra sits on the right, as in the hall on the site.
- The scenes are invented and playful. The site must not present them as things that happened.

## In the hall
- The film goes on the stage screen of `audi` (its photo plane with `screen=1`).
- It starts when the visitor sits down in the middle row, and the lights go down softly. Muted unless the sound is on. It can be left at any time.
- One mp4 in `campus/site/film/`, and a still for people who prefer less motion.
- The screen takes a video texture in `main.js`, so that part belongs to the lead.

## Cost
Stills were free. Six clips, 32 seconds x 3 credits = **96 credits spent**, no clip had to be repeated. 96 of the 192 allowed are left, 954 are in the account.

## Different from the plan
- Scene 5 shows the hall and the screen, without the popcorn and the two free seats; it dissolves softly once, from the door to the aisle.
- A few seconds were cut in `join.py`: the start of 1 (a branch faded in), a quarter second of 2 (a small jump), the start of 6 (the small screen changed).
