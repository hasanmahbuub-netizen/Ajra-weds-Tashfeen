# The flow of the walk, after Your Name
Anik, 28 Dec: understand the whole film, then the motion around it, and follow that flow.
This is about rhythm and light. It is not a copy: none of its characters, shots, comet, drawings or music.

## The film in short
Mitsuha lives in a mountain town, Taki in Tokyo. They wake in each other's bodies and leave notes for each other. The swaps stop. Taki looks for the town and learns that a comet destroyed it three years earlier. A braided red cord has linked them across that gap. They meet once, at twilight, when their two times touch, and Taki goes on to help save the town. Then both forget. Years later they see each other from passing trains, and at last meet on a flight of steps, asking each other's name at the same moment.

**The shape:** two separate days, many quick shared days, a missing piece, one still twilight, then the steps.

## How it moves
Marked [S] when a source below supports it. The rest is my own reading of the film.
1. The place stays and the light travels. Sky, sun and shadows run while the view hardly moves.
2. Doors and trains slide across the middle of the picture and change the world behind them [S]. Shinkai speaks of them as images of chance meetings [S].
3. The view glides sideways, then pushes in slowly when something matters [S].
4. Quick, quick, quick, then still. The many days are fast [S], so the one quiet moment is felt.
5. At twilight nothing is brighter than anything else [S].
6. Red is the one colour that always means the two of them [S].
7. The sky is half of the story.

## What it becomes here
| Motion | In the walk |
|---|---|
| **Red thread** | One thread in the air ahead, in every place. It shows the way, so no arrows are needed. It ends on the steps. |
| **The day goes by** | Where a season changes on the same spot, a warm band of light crosses the place and leaves the next season behind it. |
| **Sliding door** | Where a new place begins, two leaves slide apart from the middle. |
| **Rhythm** | Each part has its own pace. Festivals run, the bridge and the last evening almost float. |
| **The last look** | On the steps the view rises by itself to the open sky, and stays. |

## Part by part
| Part | Pace | Light and motion |
|---|---|---|
| Opening | 1.0 | The two of them first. The view comes down from their picture to the plaza, and the thread begins there. |
| First morning | 1.6 | Pale, cool, long shadows. Few pictures. |
| Classroom | 1.4 | One window of light. The notebook is this film's exchanged diary: give it time. |
| Falgun, Boishakh, rain | 2.6 | The quick shared days. One spot, the day going by twice. Rain ends the run and slows it. |
| Canteen, gallery | 1.8 | Breath between. |
| Club fair, company fair | 2.6 | Quick again, brightest colours. |
| AUDI 801 | 1.2 | Dark, like a cinema. The short film plays on the screen. |
| Hallway | 2.0 | Friends on both sides, sideways glances. |
| **Bridge** | 0.8 | **The still twilight.** It joins two buildings, as twilight joins two days. Even light, nothing brighter than anything else, almost no sound. |
| Last evening | 0.95 | The thread leads to the steps. The view rises to the sky. End. |

## What we leave out
The disaster, the parting and the forgetting. This is a wedding present, so the thread never breaks. No line on the page may suggest that they were ever lost to each other: nobody told us that.

## The trial
`campus/check/flow/` is a private copy of the site. Start it with `cd campus/check/flow && PORT=4399 node serve.mjs`, then open http://localhost:4399/#morning.
It uses the Club fair three times with coloured light laid over it, as a stand-in until the real morning and evening are rendered. The colouring (`HOUR` in `world.js`) must not go into the site. What should go in:
- `thread.js`, all of it
- `world.js`: `this.thread` in `pass`, and `kind` in the last shader (1 = door, 2 = the day goes by)
- `main.js`: the four lines with `thread` and `kind`, the softer spring (5 and 4.5), and `pace`, and `S.lim`. On the site today the pace drops at once at every door and season, which is a jolt; with `S.lim` the largest jump went from 1.72 to 0.19
- `story.js`: `pace`, `tie` (where the thread ends), and the extra last point that looks up

Measured in hidden Chrome at 1440 x 810 with Blender rendering: the whole trial takes 20 seconds without stopping, 60 frames a second, one hitch of 0.4 s. **Safari is not cleared yet:** the one full try there was very slow (about 8 frames a second, only as far as point 2 in 60 s) with Blender rendering, Google Flow working and other windows in front. The cause is not known. Measure again with the Mac idle and Safari in front before any of this goes into the site.

## For the lead, soon
The bridge is in the render queue with low sun. It wants even twilight instead. Decide before it renders.

## Sources
[Wikipedia](https://en.wikipedia.org/wiki/Your_Name) · [Film Colossus](https://filmcolossus.com/your-name-explained/) · [BFI, Shinkai interview](https://www.bfi.org.uk/sight-and-sound/interviews/trading-places-makoto-shinkai-your-name) · [Anime News Network, Shinkai interview](https://www.animenewsnetwork.com/feature/2016-12-20/interview-makoto-shinkai/.110150) · [Film Daze](https://filmdaze.substack.com/p/exploring-the-visual-themes-of-makoto) · [Color Culture](https://colorculture.org/your-name-cinematography-analysis/)
