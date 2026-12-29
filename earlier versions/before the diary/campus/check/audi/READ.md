# Sitting down in AUDI 801 and seeing the film
Anik, 28 Dec: the walk itself goes into the hall, the two sit there, one sits down and the film plays. It can also be opened at any time.

**What happens.** One comes in by the door, walks down the aisle and along the row, and sits down two rows behind the two of them. The lights go down, the view moves slowly towards the screen, the film plays and its light falls on the seats. At the end the lights come up and the next scroll goes on to the stage; from there the two wave from their seats.
- One comes to rest in the seat; scrolling on after that leaves at any time and stops the film.
- "AUDI 801" in the Places list goes to the hall from anywhere. A press on the screen sits one down at once; seated, it pauses and goes on.
- The film has sound only when "Music on" is chosen.

**In the site since 28 Dec, 16:00**
- `render/specs/audi.json` has the six points (30-35). The walk uses them once `audi` is fully rendered.
- `python3 build.py` puts the changes into copies of the site's files as they were BEFORE the seat (`.orig/`, 15:58). The site has them now, so do not copy the site into `.orig/` and run it again. `--film` switches the film on, `--trial` makes the small test hall, `--full` the test copy with the real renders.
- In the code `part.seat` is sitting on the plaza steps; the seat in the hall is `part.stop`.
- The film goes to `site/film/film.mp4`. Then add `film: 'film/film.mp4',` after `sit: 35,` in the `audi` line of `site/story.js`. Without it one can still sit down and go on.
- With "reduce motion" switched on, the film waits for a press on the screen.

**Try it:** `cd campus/check/audi && PORT=4398 node serve.mjs`, then http://localhost:4398/#audi. The hall is a small test render and `standin.mp4` is two still pictures, not the film. Tests: `OUT=<folder> node walk.mjs` (phone: `W=390 H=844`), `shot.mjs`.
