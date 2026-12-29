# Status: Ajra & Tashfeen's website
Updated 29 Dec 2026, afternoon

## Open it
```bash
cd "/Users/Anik/My Space/Personal/Ajra weds Tashfeen /campus/site" && node serve.mjs
```
Then http://localhost:4321. It may already be running, so try the address first. On this Mac only, nothing is published. `#7` after the address opens page 7 at once.

## What it is
The painted Ajra opens her diary (video), and the picture blends into the real diary on the wooden desk. From there it leads by itself: a page rests, its ink drawing moves, and one falls into the picture until it fills the screen. One stays inside until one scrolls (any direction, about 100 px), presses "Back to the diary", Escape, Enter, Space or the browser's back button (phone: a swipe up or down, or a pinch; sideways looks around); then the page turns. A hand takes over at any time; after nine quiet seconds it goes on. Pause stops the leading. With reduced motion it never leads. Page by page: `PLAN.md`.

## Files in `campus/site`
| What | Where |
|---|---|
| The way: video, diary, leading, ending | `site.js` `index.html` `site.css` |
| The diary (3D book), and falling into a print | `diary.js` (`dive`, `hole`) `diary.css`; photos and which drawing opens what: `diary/book.js` |
| Falling in, going back, looking round; the painted rain, the mirrors, everybody | `scenes.js` |
| The nine live worlds (glide of 8 to 10 s, then look around): each runs in a page of its own that goes when one leaves | `worlds/`: camera and moments `worlds.js`, `campus.js`, `expo.js`; the two `people.js`; pictures `places/` (made by `render/pack.py`) |
| Every handwritten word across the worlds, with its second and place | `words.js`, drawn by `lettering.js` |
| The ink drawings one moves by hand | `ink.js` |
| Films | `film/` |
| Music for every section and the sound of the place under it | `sound.js`; the pieces are written and played by `air/music.py`, the places by `air/make.py` |
| Tests, run in `campus/site` | `node tests/hands.mjs 1440x810` (every gesture, keyboard, ending), `tests/leads.mjs 1440x810 0 60` (what it does alone), `tests/scenes.mjs 1440x810 3@2,5` (pictures in `shots/`), `tests/touch.mjs` (fingers on a phone), `tests/speed.mjs 1440x810 4` (pictures per second), `tests/music.mjs 4` (which piece plays), `tests/prints.mjs falgun` (cuts the small print of a world again) |

## Make a film again
- **A Blender place:** standing points in `render/specs/<place>_way.json`, `render/way.sh` renders them one at a time (finished pictures are skipped), `python3 render/pack.py <place>` puts them in the site. The classroom: `./turn.sh big ./pano.sh classroom_doll 1536 32 --engine CYCLES` (about an hour; without Cycles the room comes out dark and grey).
- **Remotion:** `campus/motion`, `./render.sh Slides`.
- **Words or drawings on a page:** `campus/diary/pages.mjs`, then in `campus/diary`: `node pages.mjs 7R && python3 paper.py 7R`.
- **A photograph on a page:** number in `site/diary/book.js` and `campus/diary/prints.py`.

## Sections
| Section | Who |
|---|---|
| Third plan: the worlds (`PLAN.md`) | finished 29 Dec, all 13 pages in `campus/site`, music and handwritten words in. Free |
| Second-version renders (`campus/render/v2`) | stopped 29 Dec 15:35, not to be continued. Finished pictures stay in `render/out/v2` |

## Checked and not checked
- Chrome at 1440x810 and 390x844: every drawing by hand, every world and back in every way, keyboard, Pause, a turned screen, closing, opening again. Swipe and pinch on an imitated phone. Pictures looked at on 820x1180 too, three pages tried at 1024x768.
- All 13 pages, by hand and by themselves, on 1440x810 and 390x844: tests all good, 60 pictures a second in every live world (this Mac; the phone is imitated).
- **Not checked:** a real phone, Safari. **Nobody has listened to the music**, only its loudness, loop and key are measured.
- **Known:** edges of chairs, benches and tables look rough for a moment while the camera moves, most on a phone. The classroom has only the two of them: the friends' figures are of the rejected realistic kind.

## Git and hosting
- Online, browsers keep `places/` for a week; `host/build.py` gives a place a new address (`?v=`) when its pictures change. Everything else is asked for anew at every visit.
- Git: `origin` is Anik's `hasanmahbuub-netizen/Ajra-weds-Tashfeen`. It is **public**; Anik was told and wants it pushed so. Push in parts of less than 2 GB. Three files over 100 MB stand in pieces: `./git-big.sh join` after a clone, `split` before a commit.
- **Online: https://ajra-weds-tashfeen.pages.dev** (Anik's Cloudflare account, Pages project `ajra-weds-tashfeen`), since 29 Dec, open for everybody with the link: Anik wants no password now. Search engines are asked not to list it. After a change in `campus/site`: `campus/host/online.sh` (if other photographs are used, first `node walk.mjs` on both sizes). With a password again: set the secret `PASSWORD` of the project, then `online.sh locked`; `node gate.mjs` tests that gate here. `node live.mjs 1440x810 0,1,2` tries the site as it is online.

## Other folders
`campus/render` the Blender sets, `campus/motion` Remotion, `campus/characters` the 3D pair, `campus/originals` the original pictures. `earlier versions/first diary version` has the diary with red buttons and stick figures, `earlier versions/scenes lying on the paper` the code from before diving in, `earlier versions/before the diary` the scrolling page and the walk. `WhatsApp Pictures/` is read only. The PDFs are the wedding magazine, separate work.
