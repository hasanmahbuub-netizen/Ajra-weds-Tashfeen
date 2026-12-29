# Status: Ajra & Tashfeen's website
Updated 28 Dec 2026, 17:30 (Dhaka)

**Handed over.** The whole website now belongs to Anik's own Claude Code session in this folder. The project thread and its agents have stopped and change nothing here any more. Everything the site needs is inside this folder. To go on, paste the first prompt in `PROMPTS.md`.

## Open it
```bash
cd "/Users/Anik/My Space/Personal/Ajra weds Tashfeen /campus/site" && node serve.mjs
```
Then http://localhost:4321. It may already be running, so try the address first. It is on this Mac only. Nothing is published.

## What it is
A wedding gift. Ajra and Tashfeen walk through the NSU campus by scrolling, look around by dragging, and press any picture to hold it. The campus changes with time as they go: winter morning, Falgun, Boishakh, rain, club fair, company fair, last evening. In the classroom they open a notebook that holds their pictures.

Each place is a Blender set, pictured in every direction from standing points about 1.3 m apart, with depth. The page blends between points, so walking looks as good as the render and stays smooth. The photographs are placed live, so they can be changed without rendering again.

## Taken now
**Anik's Claude Code session (29 Dec) has the page, the diary, the worlds and the tidying: `campus/site/`, `campus/diary/`, `campus/render/scenes.py` `worlds.sh`. Plan: `PLAN.md`. This file gets rewritten when it is done.**

## Sections: all free
Several sessions can work at once if each takes its own line. Put your name in "Who" and touch only those files.

| Section | Files | Who | Finished | Half done or next |
|---|---|---|---|---|
| Walk, places, story order, flow | `campus/site/main.js` `world.js` `mesh.js` `story.js` `thread.js` `tale.js` `index.html` `style.css` `banner.js` | The page session (28 Dec, 19:45) has `index.html` `page.js` `page.css` `stills/`, see "The page now". The walk's files are FREE | Opening, winter morning, Falgun, club fair and hallway walked in Chrome at laptop and phone size, about 50 to 58 frames a second. Red thread, sweep of light between seasons, sliding doors | Each new place joins by itself when its last picture is there: walk it and look. Last evening is rendered but nobody has walked it. The notebook has to be tried from inside the classroom |
| Ajra and Tashfeen in the walk | `campus/site/couple.js` `char/`, sources in `campus/characters/` | FREE | The chosen pair walks ahead, looks at each other, blinks, sits on the steps | No festival clothes. They are not in the opening yet. Not used: the carry clip. Their light in the rooms is unchecked |
| Renders of the places | `campus/render/` | AUDI session (28 Dec, 15:58) | Plaza, winter morning, Falgun, last evening, hallway, AUDI 801 (all 35) | See "Rendering now" |
| Diary | `campus/diary/` `campus/site/diary.js` `diary.css` `diary/` | FREE | 9 spreads, laptop and phone. Try http://localhost:4321/diary-test.html | A sharper picture of the desk comes by itself after the queue. Nobody has seen it: look at it once |
| Pictures: choice, crops, order | `campus/site/photos.py` `photos/` `pictures.js`, originals in `campus/originals/` | FREE | 222 pictures in 14 sets, contact sheets in `campus/site/shots/pictures/` | |
| Sound and air | `campus/site/sound.js` `life.js` `air/` | FREE | Sound and weather for each place, steps, paper | Nobody has listened. Judge the crowd murmur, flute and koel first (`life-test.html`) |
| AUDI 801: sitting down, short film | `campus/film/` `campus/check/audi/` | FREE | The film is finished and switched on (`film:` in `story.js`), 28.5 s, 96 credits, see `campus/film/STORY.md`. One sits, the lights go down, it plays, also while the hand still scrolls. Tried in Chrome with the small test hall, laptop and phone size | The real hall is rendering (24 of 35 at 16:53); it joins by itself. Then walk it, and look at the edges of the two between the seats at phone size |
| Safari and phone check | `campus/check/` | FREE | The earlier walk was checked in Safari | The walk with the flow was not checked in Safari, and never on a real phone |
| Review | `campus/notes/REVIEW.md` | FREE, prompt 1 | | |
| Words | `campus/notes/WORDS.md` | FREE, prompt 2 | | |
| Small things to find | `campus/render/finds.blend` `campus/notes/FINDS.md` | FREE, prompt 3 | | |
| Art direction | `campus/notes/ART.md` | FREE, prompt 4 | | |

## One page, one story (28 Dec, 16:55)
Anik asked for everything on one page, following one storyline, with a flow like unitedcarriers.com. There one object is handed from scene to scene; here it is the red thread. Nothing of that site's design, pictures or words is used.
- One scroll goes through all of it: their picture, the places and seasons, the notebook (the next scroll at the desk opens it, each scroll turns a page, the last page leads on), the film in AUDI 801, the friends in the hallway, and the last evening, where their names come back under the sky with "Walk again".
- `tale.js`: the name of each place as one comes in, the thread along the side with a knot for each place (press one to go there), the ending.
- The side thread, the names and the Places list take in new places by themselves as the queue finishes them.
- On a phone the opening now shows both faces. The two no longer enter the hallway crouched from their seats.
- Tried with the wheel in Chrome, 1440 x 810 and 390 x 844. The notebook was tried in the test walk (`?fake`), because the classroom is not finished.

## Smoothness (28 Dec, 17:15)
Anik: everything is slow and stutters. Measured in Chrome at 1440 x 810, sharp screen, walking without a stop:
| | Frames a second | Frames over 0.1 s |
|---|---|---|
| Before, Blender rendering | 35 | 16 in 18 s |
| Before, Blender paused | 60 | 0 |
| Now, queue running | 60 | 0 |

- **The render rests while somebody walks.** The page tells `serve.mjs` that a visitor is there (`/here`); it stops the queue's Blender by its process id and wakes it 25 seconds after the last movement. If the site is ever killed hard while Blender rests, run `./start_queue.sh`: it wakes it.
- Pictures are unpacked beside the page (`face.js`, three workers) and go to the graphics chip in strips (`carry` in `world.js`).
- The view turns in one line through the standing points (`flow` in `main.js`); before, it stopped and started at each one. Glances at pictures are smaller.
- The canvas is never finer than the pictures.
- Safari: runs without errors, but its frame rate could not be measured, because its window was covered.

## The page is a diary now (28 Dec, 23:12)
**Still held by the page session until the last four sharp stills are in: `index.html` `page.js` `page.css` `stills/` `film/`.** This section replaces what the next two say about the page.
- **Order:** the 8-second opening (Ajra opens the diary in the classroom), the painted spread, their picture with the names, eleven places as double pages (single pages on a phone), the painted spread again, she closes the diary, the red thread writes the "&".
- **Opening video:** Google Flow, 24 credits, painted Ajra only. Source `campus/film/diary-opening/opening_flow.mp4`; `fill.py` makes the full pages from our own film pictures and ink drawings. `site/film/closing.mp4` is a piece of the same video backwards.
- **Code:** `Place` (a page: `bed` places it, `REST` and `TURN` say how much scroll it gets), `desk` (opening), `turner` (the turning page, made of copies), `shut` (end). Ordinary scrolling, 15 windows long.
- **Not used by the page any more:** `frames/open`, `frames/last` (copies) and the two camera moves; they were taken out of the render queue. The page before is in `campus/notes/old-page/before-diary/`.
- **Checked in Chrome at 1440x810 and 390x844:** no errors, film, menu, pictures, notebook, reduced motion; 60 pictures a second on the laptop size. **Not checked:** Safari, a real phone.
- **Rough until rendered:** Falgun, Boishakh, rain, last evening. Then `hang.py` for gate, alpana, rain, lights (and `_t`), and look at the titles over Falgun.

## The page now (28 Dec, 19:45): stills of the campus
**Being worked on by the page session (28 Dec, 19:45): `index.html` `page.js` `page.css` `stills/` `frames/open` `frames/last`, `campus/render/shots.py` `shots.json` `hang.py` `move.py` `full.sh`. Please leave these alone.**
Anik: use the renders properly, the whole site should look like the campus, some places can stand still, photos were placed badly, the camera was too fast. No more reports. So each place is now one sharp still from Blender with the photographs hanging in its light. Only the opening and the last evening are camera moves.
- **Compose:** `campus/render/shots.json` holds each camera, wide and upright (`_t`), and which photo hangs where. A small look: `./turn.sh small <Blender> -b --python shots.py -- shots.json <place> out/shots/try --scale .2`. Full size: `./full.sh <place>[:shot,shot]` in `campus/render`, results in `out/shots/full`.
- **Hang the photos:** `python3 hang.py shots.json out/shots/full ../site/stills <shot> ...` lays the light of the render over each photo and writes `stills.json` for the page. Camera moves: `python3 move.py out/shots/full ../site/frames open` (or `last`).
- **Page:** `Place` in `page.js` shows a still, slides near and far a little apart (`Deep`, from the depth of the render), and lays the string from photo to photo. Where words stand: top of the block in `page.css`.
- The page before this one is in `campus/notes/old-page/`; its camera moves stay in `frames/`. The old 3D walk is at `/walk.html`, unlinked.

## The diary holds everything (28 Dec, 20:30)
Anik: somebody, for example Ajra, sits in an NSU classroom and opens the diary, and the diary's pages hold the whole thing: pictures, story and renders. **The opening act is to be a Google Flow video** (Anik's words). Only the painted Ajra of the film and an empty classroom without names go to Flow, never a photo or a name.
- Sample of the pages: `campus/notes/diary-idea/sample.jpg` (`spread.py`). A campus still has the shape of an open double page.
- Flow, 28 Dec 20:30: first and last picture of the opening are in `campus/film/diary-opening/` (free). Flow quotes 24 credits for the 8 second clip (Omni 1.2 Flash, 720p, first and last frame). Not generated: waits for Anik's yes. References must go in as small files; Flow's own list does not open.
- The page itself is not rebuilt for this yet. Sharp stills in: hallway, AUDI 801, canteen, bridge, first morning, classroom, club fair. The others and the two camera moves are rendering.

## New direction (28 Dec, 17:40): a website, not a 3D world
See rules 2 and 10 in INSTRUCTIONS.md. A new session builds the page. "The flow" below describes the full 3D walk that it replaces; its files stay as the source of the campus pieces.

## The flow (28 Dec, 17:30)
Anik: too many scrolls, fingers hurt; follow the flow of unitedcarriers.com. How that page moves: a scroll glides on by itself, one thing (the truck) stays on the screen while the world behind it changes, large words slide past behind it, each scene comes to rest. The same here:
- **One light swipe plays one scene** and comes to rest by itself (`walk`, `wheel` in `main.js`). Where it rests: `rests` in `story.js`; without it, the beginning and the middle of a part. A trackpad's after-run counts as the same swipe; a hand that keeps scrolling keeps going, never more than two rests ahead. Space and the arrow keys do the same.
- **The two of them stay on the screen** while one place turns into the next (`across` in `couple.js`, `over` in `world.js`).
- **The name of the place** slides in large behind them (`name` in `tale.js`).
- **It never waits for pictures**: every point is there first in a small version (`low` in `world.js`) and grows sharp when the large one arrives.

AUDI 801 is in the walk since 17:26: walked in Chrome, laptop and phone size (walk in, sit, film, on to the hallway, from Places). Whole walk now: 16 swipes. Not measured: Safari, a real phone.

## Next, in this order
1. Look at last evening and the classroom in the walk, with the notebook opened there.
2. Walk each place as the queue finishes it: Boishakh, AUDI 801, bridge, canteen, rain, company fair, gallery. For rain look at the joins between the picture sides.
3. The half-way points between two standing points: thin things still smear a little, most in the Falgun leaves and the edges of the notice board in the winter morning.
   Also seen at 15:45: going straight to First morning (`#morning`) the two are not in view until one starts to walk.
4. AUDI 801 with the real hall: walk in, sit, film, walk on, also in Safari.
5. Open points 7, 8, 9 and 11 from the Safari and phone check below.
6. Words, small finds, listening to the sounds.
7. Take out the stand-ins: `?fake` in the code and `campus/render/out/zz_a`, `zz_b`.
8. A sharper pass at 2048 px for the places that are seen longest.

## Rendering now
**Update 28 Dec, 16:05:** the Mac restarted at about 15:51 and stopped the queue and the site. Both were started again at 15:56. `audi` was put first, because the seat needs it; the classroom (6 of 10, no picture cut off) comes after it.

In `campus/render`, one place after another, on its own. At 15:39 the classroom was at 5 of 10 points. Waiting after it: Boishakh, AUDI 801, bridge, canteen, rain, company fair, gallery. My estimate is about 5 hours for all, with the lid open and the Mac on power.

What it is doing:
```bash
cd "/Users/Anik/My Space/Personal/Ajra weds Tashfeen /campus/render" && ./show_queue.sh
```
Stop it (only the queue and its Blender, by their process ids):
```bash
cd "/Users/Anik/My Space/Personal/Ajra weds Tashfeen /campus/render" && ./stop_queue.sh
```
Start it again, also after the Mac restarted:
```bash
cd "/Users/Anik/My Space/Personal/Ajra weds Tashfeen /campus/render" && ./start_queue.sh
```
- Finished pictures are skipped, so nothing is lost by stopping. If a picture looks cut off after a stop, delete that one file and start again.
- `queue.txt` is the waiting list, one place in each line: name, size, samples, options. Change the order at any time, but leave the first line while it renders. `--only 8,9` renders only those points. Classroom, gallery and rain need `--engine CYCLES`.
- To render a place again, move its folder out of `out/` first. To make only the depth finer: `./redepth.sh <place>`.
- Quick look before a full render: `./look.sh <place> <points>`, results in `out/tests/look_<place>/`.
- When the queue ends or is stopped, the last desk picture for the diary renders (it waits in the same line) and goes into the site. After a restart of the Mac that one must be started by hand, in `campus/diary`: `../render/turn.sh big ./run.sh desk.py out final`, then `python3 post.py still`.
- Also running: the site on 4321 and the trial copy of the flow on 4399. The trial is in the real site now; its process id is in `campus/check/flow/serve.pid`.

## Found in Safari and at phone size (28 Dec, 13:35)
Checked in Safari 27.3 on this Mac, at laptop size and at a small phone size (339 x 643). Touch was simulated; no real phone and no iPhone simulator was used. Only the test walk `?fake` could be walked. Pictures are in `campus/check/`.

**Update 14:05:** the fixes for 1 to 5 are in the site now, and 6, 10 and 12 are fixed too. 7, 8, 9 and 11 are open; look at them with the real places.

**Safari thread, 14:06:** 1 to 5 were checked on the real site in Safari and work. Do not run `phone_fixes.patch` again: it would take them out. I did that by mistake at 14:02 for a few seconds and put the same files back; if you had `main.js` or `style.css` open then, read them again before saving. The finished Club fair was walked too:
- 7 is still there at the real spacing. Halfway between points the flags, the round canopy's bars and the tent edges tear; at a point all is clean. See `club_fair_safari.jpg` (top: at a point, bottom: halfway).
- 9 is better: mostly smooth, but 3 frames took over 0.1 s, the longest 0.9 s, with Blender still rendering.
- Anik, 28 Dec: this is a web app opened in the browser. No iOS or Android app.

1. A phone cannot walk by swiping: a swipe only tips the view to the ground. With the fix, up walks on, down walks back, sideways looks around.
2. The opening photo on a phone cuts Ajra's face in half. With the fix both faces show. Look at the real opening on a phone too: its banner view could not be checked.
3. The place name and "Music off" are hard to read on pale ground and sky (contrast 1.8 and 1.7; 4.5 is the usual minimum). The fix puts a dark pill behind them.
4. "Open the notebook" breaks onto two lines on a phone.
5. The wheel over the Places list walks instead of scrolling the list, and 13 places do not fit on a small screen. The fix also makes the list's buttons 44 px tall.

Not fixed:
6. `http://localhost:4321` without `?fake` stops with an error while no place is finished (`need(S.s).loading`, `ST` is empty). The photo shows, but nothing responds.
7. Halfway between two points thin things tear: the steel rings, banner legs, roof edges. The test points are 2.8 m apart, so look again at the real 1.3 m. See `tearing_between_points.jpg`.
8. The black banner stands cross in front of the couple's faces and the lettering when a banner is seen from behind.
9. Walking stutters in Safari: 1 frame in 20 took over 0.1 s, and one took 2.5 s. Blender was rendering at the time, so measure again when it is idle. An empty page stayed smooth at that same time.
10. When frames are slow the picture is made less sharp and never becomes sharp again (`scale` in `frame`).
11. Each standing point needs about 100 MB of picture memory and about six are kept. This is a calculation, not a test, but a phone may close the page. Try smaller pictures on phones.
12. "Scroll to walk in" should say "Swipe up" on a phone.

**For the diary agent.** "Open the notebook" does nothing and says nothing until `site/diary.js` exists.

**For the pictures agent.** With no `pictures.js`, the same pictures hang more than once in one place (16, 22 and 45). Picture 016 shows an ID card on a lanyard; please check it against the ID card rule.

## Folders
- `campus/site/` the website. `node check.mjs name 1440x810 lane "script"` takes screenshots into `shots/`. `places` points to `../render/out`.
- `campus/render/` turns a Blender set into a place. `specs/<place>.json` says how, `out/<place>/` has the result. `sets/` and `film/sets/` hold the campus as .blend files, `film/film.py` and `film/tex/` are needed by `pano.py`. `notes/` lists what each set contains.
- `campus/characters/` the pair for Blender and the web, how they were built, and `README.md` with all their movements.
- `campus/diary/` the notebook. `campus/film/` the short film.
- `campus/originals/` the original files of the pictures on the site, `pictures/` most of them.
- `campus/notes/` NSU, the pictures, the campus sets (`CAMPUS.md`), the flow (`FLOW.md`). `campus/check/` Safari, phone and hall checks.
- `earlier versions/` version 1, version 2 and the 3D campus viewer with their code, and what is worth taking from each: `READ ME.md`.
- `WhatsApp Pictures/` Anik's pictures of the couple. Read only. The PDFs are the wedding magazine, separate work.
- Outside, read only: all of the friends' pictures in `~/Downloads/biaitta` (5 GB, only needed to choose new ones), the Kumoo diary in `/Users/Anik/My Space/Ventures/Kumoo`. `~/Downloads/campus-website-temp` is no longer needed by the site; deleting it is for Anik to decide.

## What Anik decided, and the rules
All in `INSTRUCTIONS.md`. Ready prompts for each section are in `PROMPTS.md`.

## How it works, for whoever continues
- Each place is seen from standing points about 1.3 m apart: six pictures and a depth file each. `world.js` bends a sphere by the depth and blends the two nearest points. `mesh.js` builds these shapes beside the page, so walking does not hitch.
- `story.js` is the order of the walk and explains its own words (`pace`, `link`, `seat`, `tie`, `thread`, `diary`). A place joins only when all its points are finished.
- Blender (x, y, z) is (x, z, -y) on the page.
- Torn edges between points: sheets stretched from one thing to the next lie behind everything real (`torn` in `world.js`).
- The bridge is now a still twilight (`twilight()` in `rooms.py`). The old golden sun is `specs/bridge_gold.json`. Its reflections were hidden afterwards; that was not looked at again.
- Falgun, Boishakh and the company fair use `wear.py` with `sets/dress/plaza_dress.blend`.
- One Blender at a time in each lane, through `turn.sh big` or `turn.sh small`: this Mac has 16 GB. About 12 GB of disk are free.
- Ajra is always on Tashfeen's right. Show one face mesh at a time.
- Open downloaded .blend files with automatic scripts turned off.
