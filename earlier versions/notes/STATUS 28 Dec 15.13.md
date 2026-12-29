# Status: Ajra & Tashfeen's website
Updated 28 Dec 2026, 14:50 (Dhaka)

## Open it
```bash
cd "/Users/Anik/My Space/Personal/Ajra weds Tashfeen /campus/site" && node serve.mjs
```
Then http://localhost:4321. It may already be running, so try the address first. It is on this Mac only. Nothing is published.

## What it is
A wedding gift. Ajra and Tashfeen walk through the NSU campus by scrolling, look around by dragging, and press any picture to hold it. The campus changes with time as they go: winter morning, Falgun, Boishakh, rain, club fair, company fair, last evening. In the classroom they open a notebook that holds their pictures.

Each place is a Blender set, pictured in every direction from standing points about 1.3 m apart, with depth. The page blends between points, so walking looks as good as the render and stays smooth. The photographs are placed live, so they can be changed without rendering again.

## Sections: one session or agent per section
| Section | Files | Who | State |
|---|---|---|---|
| Walk, places, story order | `campus/site/main.js` `world.js` `story.js` `index.html` `style.css` `banner.js` | Claude, website thread (lead) | Walking and holding pictures work on the plaza. Next: season changes, doors, opening |
| Plaza seasons | `campus/render/season_*.py`, `campus/render/specs/plaza_*.json` | Claude, seasons agent | Morning (points 1-8), evening (1-14) and rain (14-21) are designed and checked in quick looks. No full-size pictures yet. In `campus/render`, one after another: `./turn.sh big ./pano.sh plaza_morning 2048 32`, `./turn.sh big ./pano.sh plaza_evening 2048 32`, `./turn.sh big ./pano.sh plaza_rain 2048 32 --engine CYCLES` (rain needs Cycles for the puddles) |
| Diary | `campus/diary/`, `campus/site/diary.js` `diary.css` `diary/` | finished, website thread keeps it | 9 spreads, works on laptop and phone sizes. Try it: http://localhost:4321/diary-test.html. A last sharper desk picture comes by itself after the winter morning render; look at it once |
| Pictures: choice, crops, order | `campus/site/photos.py` `photos/`, `campus/site/pictures.js` | finished, website thread keeps it | 222 pictures, 14 sets in `pictures.js`, one contact sheet for each set in `campus/site/shots/pictures/` |
| The two of them walking ahead | `campus/site/couple.js`, `campus/site/char/ajra.glb` `tashfeen.glb` | Claude, website thread (lead) | The walking works with stand-ins (`?fake`). Waiting for the two files from the characters thread; until then the real walk shows no figures |
| Sound and air | `campus/site/sound.js` `life.js` | finished, website thread keeps it | A sound and weather for every place, footsteps and paper sounds connected. Nobody has listened yet: judge the crowd murmur, flute and koel first (test page `life-test.html`) |
| Classroom, hallway, bridge renders | `campus/render/specs/` for those three | Claude, website thread (lead) | Looks judged, in the render queue |
| Falgun, Boishakh, company fair, gallery, canteen, AUDI 801 | `campus/render/sets/` | Claude, campus thread | All arrived and in the render queue; Boishakh and company fair may still improve |
| Ajra and Tashfeen as characters | arrive from the characters thread | Claude, characters thread | Design chosen by Anik on 28 Dec. Walk, sit, wave and laugh are being made; the website thread puts them into the walk |
| Review on laptop and phone | reads everything, edits nothing | FREE, prompt 1 | Best once the first places are in the walk |
| Words | `campus/notes/WORDS.md` | FREE, prompt 2 | |
| Small things to find | `campus/render/finds.blend`, `campus/notes/FINDS.md` | FREE, prompt 3 | |
| Art direction | `campus/notes/ART.md` | FREE, prompt 4 | |
| Flow and motion (after Your Name) | `campus/notes/FLOW.md`, `campus/check/flow/` (a private trial copy); edits no site files | Claude, Safari and phone thread | Written, trial works at http://localhost:4399/#morning. Anik asked for this flow for the whole walk; he has not judged the trial yet. Smooth in Chrome, but very slow in the one Safari try: measure again with the Mac idle before using it. **Lead: read FLOW.md before the bridge renders** (it wants even twilight, not low sun) |
| Short film for AUDI 801, and sitting down to see it | `campus/film/`, `campus/check/audi/` (private copy) | Claude, Safari and phone thread | Anik approved the film on 28 Dec and wants the walk to go into the hall, where the two sit and one sees it with them. The sitting down works in the private copy. **Lead: read `campus/check/audi/READ.md` and add its six points to `specs/audi.json` before `audi` renders.** Film: not animated, no credits spent. Anik decided: the film uses the pair he chose at 14:13. The words for all pictures are ready in `campus/film/pictures.json`; drawing waits until the magazine session has finished with Google Flow. Seat, film and red thread were walked in Chrome only, not yet in Safari |
| Check in Safari and at phone size | `campus/check/` only; edits no site files | Claude, Safari and phone thread | Test walk and Club fair checked 28 Dec. Every other place needs a pass once it is rendered |

**A new session can take:** any line marked FREE. The others are taken right now.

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
- `campus/check/` pictures and tested fixes from the Safari and phone check.
- `campus/site/` the website. `node check.mjs name 1440x810 lane "script"` takes screenshots into `shots/`.
- `campus/render/` turns a Blender set into a place: `./turn.sh big ./pano.sh <place> 2048 32`. The spec is `specs/<place>.json`, the result goes to `out/<place>/`. Finished pictures are skipped, so it can be stopped and started again. `notes/` lists what each set contains, `out/tests/` holds old tests.
- `campus/notes/` about NSU and the pictures, and reviews. `campus/diary/` the notebook. `campus/originals/` picture files copied for the site.
- `WhatsApp Pictures/` Anik's pictures of the couple. Read only.
- `VOWS-the-yes-issue-2-A4.pdf` the wedding magazine. Separate work.
- Outside this folder, read only: Blender sets in `~/Downloads/campus-website-temp/night/film/sets/`, friends' pictures in `~/Downloads/biaitta`, the Kumoo diary in `/Users/Anik/My Space/Ventures/Kumoo`.

## What Anik decided, and the rules
All in `INSTRUCTIONS.md`. Ready prompts for each section are in `PROMPTS.md`.

## Notes for whoever continues (28 Dec, 14:05)
- **Full renders run from a queue:** `campus/render/queue.sh` takes the first line of `queue.txt`, renders it, removes it, goes on. Progress is in `queue.log` and `out/<place>/render.log`. If the Mac restarted, run `cd campus/render && nohup ./queue.sh &` (finished files are skipped; put `plaza 2048 32` first if points 22-35 are missing).
- **The flow after Your Name is in the real site (14:50):** `thread.js`, the sweep of light at a season (`kind` 2), sliding doors (`kind` 1), `pace` for each part. `story.js` explains `thread`, `tie` and `seat`. The bridge spec is now a still twilight (`twilight()` in `rooms.py`); the old one is `specs/bridge_gold.json`. Changes to the flow go into `campus/site`, no longer the trial copy.
- Torn edges between points: sheets stretched from one thing to the next now lie behind everything real (`torn` in `world.js`).
- The moving cartoon pair is in the walk (`campus/site/char/*.glb`, code `couple.js`): Ajra always on Tashfeen's right, they turn as a pair, one face mesh at a time. At the end of First morning and Last evening they sit on the steps (`seat`). Not used yet: the carry clip, and the pair in the opening.
- While the queue runs, `caffeinate` keeps the Mac awake on mains power (it ends with the queue). Closing the lid still stops it.
- A place joins the walk by itself once all of its standing points are there.
- Classroom, gallery and rain use the slower renderer (`--engine CYCLES`): the quick one leaves smudges on their walls and weak puddles.
- Falgun, Boishakh and the company fair use `render/wear.py` with `sets/dress/plaza_dress.blend`; their light is set in the specs and judged.
- Places render at 1536 px first, so the whole walk is there sooner. For a sharper pass, render again at 2048 into a fresh folder.
- Quick looks: `./look.sh <place> <points>`, results in `out/tests/look_<place>/`.
- Not done: opening with the two of them, the couple's figures, tests with the real places on phone, Safari and real scrolling. Nobody has listened to the sounds.
