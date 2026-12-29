# The plan, third version (29 Dec 2026, from Anik's answers)
Organise and use what exists. **No Blender without a storyboard that Anik has approved.** The overview picture `what already exists.jpg` shows the sets.

## Decided by Anik
1. **The campus is the first model, exactly as it is:** `NSU_Campus_Painted_v8`, the light painted daylight look of the artifact "NSU campus in 3D". Not remodelled, not made misty or realistic. The two sit on the steps of that same model.
2. **In a world: first a film, then look around.** One directed move brings one in; then one stands there and looks around freely until one goes back. Full screen, the diary gone; back only by scrolling back or the back button.
3. **Camera: one long glide.** The whole place first, wide; one unbroken smooth move through it; it ends close to the two of them.
4. **Festivals: the whole plaza, only the two of them.** Through the gate, past the stalls, to them. No crowd.
5. **Story order:** the whole campus, then the places in it (classroom and the others), then their connection, then being together.
6. **Storyboard first:** for every world a start, middle and end picture and the camera path, small and quick. Long work starts after Anik's yes.

What was wrong before (Anik chose all four): too close, the place not visible; too little happens; stiff figures; wrong angles and height.

## Rules for every world
- The first picture shows the whole place. Nothing is hidden or cropped to a corner.
- The camera is at a height that makes sense: from the air, or a person's eyes (about 1.6 m). No bare walls, no backs of things. It starts and stops softly and never cuts.
- The two always do something: walk together, turn to each other, laugh, point, take a picture, sit down. Never stand like dolls. They breathe and blink also when one looks around.
- The end picture of the glide is exactly the first picture of the looking around.
- Works in 1440x810 and on an upright phone (390x844); each storyboard shows both.

## What exists and must be used
| What | Where |
|---|---|
| Painted campus in the browser, with a camera tour, walking and named places | `earlier versions/nsu-campus/web` (`app.js`, `campus.json`, `tour.json`) |
| The same as a Blender scene, eight cameras, pictures in 2.5K and 4K | `earlier versions/nsu-campus/render` |
| Look-around pictures **with depth** at many walk points: AUDI, bridge, canteen, classroom, corridor, gallery, plaza in the morning, evening, rain, Falgun, Boishakh | `earlier versions/before the diary/site/places`; how they are shown: `world.js` `walk.js` `main.js` beside it |
| The pair, moving, for the browser: walk_together, look_at_each_other, laugh, wave, sit, sit_laugh, sit_wave, carry, idle; six faces | `campus/characters/ajra.glb` `tashfeen.glb`, `README.md`; earlier use: `couple.js` `face.js` `life.js` in `before the diary/site` |
| Realistic sets, plaza dressings with gate, alpona, elephant, horse, nine stalls; red trees, balloons, kites | `campus/render/film/sets`, `campus/render/sets`; notes `campus/notes/CAMPUS.md` |
| Films: opening, closing, rain, the short film "The Other End", slides, everybody | `campus/site/film`, `campus/film` |
| Diary, diving in and out, ink drawings, tests | `campus/site` (see STATUS.md) |

So the campus film can run in the browser from the painted model with the tour path as a base, and the pair as GLB on its steps. For the rooms, try first: the panoramas with depth and the walk points for the glide, and the pair standing in them. Blender only where the storyboard shows that this is not good enough.

## Page by page (proposal, for the storyboard)
| Part | Page | The glide | The two of them | Then look around |
|---|---|---|---|---|
| **The campus** | 1 The campus | High over the whole campus, down past the entrance, over the courtyard and under the bridge, across the ringed plaza, to the steps | Come from two sides, sit down, turn to each other | The whole painted campus, turn and walk |
| **Its places** | 2 Classroom | From the door, along the full room with board, windows and projector, to their seats | He writes, she looks over and laughs | The room; writing on the board stays |
| | 3 Tea | Through the whole canteen, between the tables, to one table | Sit opposite each other, laugh | The canteen, the photographs on the walls and table |
| | 4 Presentation | From the back of the full hall down the aisle; the lights go down | They are on the slides, not in the seats | The hall |
| **Their connection** | 5 Rain | The painted film as it is | Umbrella | Painted picture, no looking around |
| | 6 The gallery | The whole gallery with steps, bamboo and light, to the steps where they sit | Gossip: she leans in, he laughs | The gallery |
| | 7 Mirrors | Photographs, as now | Real photographs | Wipe the glass |
| **Being together** | 8 Falgun | Through the gate, under balloons and red trees | He takes her picture, then the real photographs | The Falgun plaza |
| | 9 Boishakh | Through the gate, over the alpona, past elephant and horse and all stalls, to one stall | Walk together, stop, choose something, look at each other | The Boishakh plaza |
| | 10 Everybody | As now | Real photographs | |
| | 11 Lights | Photographs, then the evening plaza | Walk together | The evening plaza |
| | 12 Ajra weds Tashfeen | The diary closes | | |

Corridor and bridge appear inside page 1 or as the way between places. The order of the pages changes, so `diary/book.js` and `campus/diary/pages.mjs` change with it, after the storyboard is approved.

## Approved by Anik on 29 Dec, after two storyboards (this replaces the table above where they differ)
1 Campus, 2 Classroom, 3 Tea, 4 Presentation (AUDI 801, the photographs run as a moving film), 5 Exhibition (the NSU Exhibition Hall, new), 6 Rain, 7 The gallery (the round steps beside the plaza, not a picture gallery), 8 Mirrors, 9 Falgun, 10 Boishakh (about the pictures in the stalls, nobody walks in front), 11 Everybody, 12 Lights, 13 Ajra weds Tashfeen. No pictures on the canteen walls. Every glide 8 to 10 seconds. Music of its own for every section. Handwritten brush words inside the scenes, gentle, that lead one through.

## Steps
1. Storyboard: one page with, per world, start, middle, end picture, the path drawn on a plan, what the two do, what is reused, and what (if anything) needs Blender and how long that takes. Pictures are taken in the browser from what exists. **Stop and show Anik.**
2. After the yes: page 1 completely, look at it, fix it. Then the other worlds in story order.
3. New page order in the diary. All tests, screenshots of every world on both sizes, Safari and a real phone.
