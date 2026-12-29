# The plan, second version (29 Dec 2026, afternoon)
**The idea:** the campus is the one who arranges it. It wakes, switches on its lights and opens its doors, and two people who came in by different ways end up on the same steps. After that every page is one more thing the campus did for them.

## Into the picture, and back to the diary (Anik, 29 Dec, 15:00)
- Every world lies behind the little print on its own page. The view falls into the print until it is the whole screen; the diary is gone.
- One stays as long as one likes: look round with the mouse or a finger, touch what can be touched. A world never closes itself; when it has shown everything, the back button glows softly.
- Back: scroll back, "Back to the diary", Escape, the browser's back button; on a phone also swipe down or pinch. The view rises out of the print again, and the print keeps the last picture seen. Then the page turns.
- What you do on a page (sun, cord, shutter, umbrella ...) is drawn in ink on its paper. The line inside a world is in the diary's handwriting and fades after a few seconds.

## What was wrong with the first version, and what replaces it
| Wrong | Now |
|---|---|
| Waited for a button on every page | It leads: a page rests, then falls into its picture by itself; one goes back when one likes, and the page turns by itself. Touch it and it is yours; leave it alone and it goes on. One Pause control |
| Good sets with everything hidden and the camera at a bare wall | The original sets, whole: campus and city, full AUDI 801, classroom towards the board and the windows |
| Paper stick figures | The 3D pair Anik approved (28 Dec, 14:13), sitting, writing, leaning in. No stick figures anywhere |
| Flat light | Path traced (Cycles), real sky, wet paving that reflects, lit windows that glow, sun through mist, one film grade |
| Eleven identical red buttons | A different thing to do on every page |
| No beginning to the story | Right after the first page: the campus film |

## Page by page
| # | Page | On the page you ... | What happens | Made of |
|---|---|---|---|---|
| 0 | Ajra & Tashfeen | lift the corner | the page turns | |
| 1 | The campus | raise the sun | **The campus film**: city and campus at first light, windows come on, the entrance, two routes drawn over the plan from above, she walks down the corridor on the left while he crosses the bridge on the right, the plaza, the steps: they sit | Blender film + Remotion routes |
| 2 | Classroom | pull the cord | The classroom from the back row, the two in their seats, the friends on the projector. Their names are written on the whiteboard; you can write there too | Blender + photographs |
| 3 | The gallery | press and hold to listen | The two on the wide steps, telling each other something; the camera leans in as long as you hold | Blender |
| 4 | Tea | stir the glass | The real tables and glasses, prints you can push around | Photographs |
| 5 | Mirrors | wipe the steam off | Every wipe clears another mirror picture | Photographs |
| 6 | Falgun | press the shutter | Tashfeen with the camera, Ajra under the red tree; the real pictures develop | Blender + photographs |
| 7 | Boishakh | spin the paper wheel | Only the two of them at one stall | Blender |
| 8 | Rain | open the umbrella | The umbrella scene | Painted film |
| 9 | Presentation | flick the light switch | AUDI 801, the whole hall. The lights go down, the projector starts, they are the slides | Blender + Remotion |
| 10 | Everybody | pull the string | The friends, one picture after another, then a wall of them: an A on the left, a T on the right | Remotion + photographs |
| 11 | Lights | run along the wire | Bulb after bulb comes on, then the campus at night | Photographs + Blender |
| 12 | Ajra weds Tashfeen | tie the ribbon | The diary closes | Film |

## Where the six techniques go
1. Instancing: the city round the campus. 2. PBR: brick, paving, concrete, wood. 3. Reflections: paving still wet at dawn. 4. Glow: windows, bulbs, projector. 5. Light through mist: sunrise, projector beam. 6. Grade: one for all films (`render/v2/grade.sh`).
