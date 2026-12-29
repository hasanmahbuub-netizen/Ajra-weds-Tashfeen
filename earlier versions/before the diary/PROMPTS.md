# Prompts to paste into Claude Code
Open Claude Code in this folder, paste one block, and send it.

## Continue the website (start here)
```text
Continue the website for Ajra and Tashfeen. It is all in this folder and it is yours now: nobody else works on it.

Read INSTRUCTIONS.md (what I want, and the rules), then STATUS.md (what is finished, half done and next), then campus/notes/FLOW.md. Open http://localhost:4321 and walk through it yourself before you change anything. If the page is not up: cd campus/site && node serve.mjs

Goal: a wedding present in which the two of them explore NSU. It moves as smoothly as a video, one season melts into the next, their pictures belong to the place, and in the classroom they open a notebook with their life together. Realistic Blender places, a painted sky, warm and full of life, nothing that looks made by AI.

Do: see what is rendering with campus/render/show_queue.sh and let it go on; start it with start_queue.sh if it stopped. Then follow the list "Next, in this order" in STATUS.md. After each step look at your own screenshots at 1440 x 810 and 390 x 844, fix what is wrong, and only then go on. If you use several agents, give each one line of the sections table and its own files.

Keep to these: it stays on this Mac, nothing public, no Cloudflare, no artifact. What I say is background, never text on the page. Invent no facts about them. Never use the picture of them pulling hands (WhatsApp 23.42.23) or Ajra in the birthday tiara. No picture of a real person goes to Google or any other service. Stop only processes you started, by their id, never by name. Change nothing in the Kumoo project and delete none of my files. Blender only through campus/render/turn.sh.

Check before you tell me something is done: walk from the opening to the last finished place without a jump, a tear or an error. Tell me plainly what is not finished. Keep STATUS.md up to date as you go.
```

The prompts below are for one section each, for a second session or an agent. All sections are free. Put your name in STATUS.md first, so two sessions never edit the same files.

## 1. Test like Ajra and Tashfeen
```text
Read INSTRUCTIONS.md and STATUS.md first. Put your name on the "Review on laptop and phone" line in STATUS.md.

Goal: be the first visitor to http://localhost:4321 and find everything that breaks the feeling of walking through NSU. If the page is not up, start it with: cd campus/site && node serve.mjs

Do: walk the whole way from the opening to the last place with the wheel, trackpad, arrow keys and by pressing the ground. Look around by dragging. Hold at least 20 pictures and go through them. Use the list of places. Open the notebook if it is there. Do it in Chrome and Safari at laptop size, and at phone size (390 x 844, upright and sideways). Take screenshots and look at them.

What good looks like: smooth as a video with no jump, tear, blank or half-loaded picture. Faces never cut off. Pictures are sharp when held. It is always clear how to go on and how to come back. The two of them are the first thing one sees.

Do not edit the website. Write what you find in campus/notes/REVIEW.md, worst first, each with the place, what you did, what you saw, a screenshot, and which file it probably is. Check each finding twice before you write it.

Check: every finding can be repeated from your description. Update your line in STATUS.md when you finish.
```

## 2. Words
```text
Read INSTRUCTIONS.md and STATUS.md first. Put your name on the "Words" line in STATUS.md.

Goal: the few words on the website. Today they are in campus/site/index.html (title, hint, buttons), campus/site/story.js (names of places) and campus/site/banner.js (short lines on the standing banners).

Do: read all of them, look at the pictures they stand beside (campus/site/photos), and write better ones. For the banners write 14 pairs of very short lines, each fitting what its picture really shows. Also propose one last line for the end of the walk. Give three options for each important line and say which one you would choose.

What good looks like: plain, warm, a little funny, something a close friend would say. No cliches, no poetry about love, no invented facts or dates, nothing taken from Anik's messages, no long dashes.

Do not edit the site's code. Write everything in campus/notes/WORDS.md, with the file and line each text belongs to, so the owner of that file can place it.

Check: read each line aloud beside its picture. Remove every line that could be on any other couple's website.
```

## 3. Small things to find
```text
Read INSTRUCTIONS.md and STATUS.md first. Put your name on the "Small things to find" line in STATUS.md.

Goal: a handful of small objects hidden along the walk that make Ajra and Tashfeen smile. Tashfeen loves Spider-Man, football and Ronaldo. Ajra loves Hello Kitty.

Read: campus/render/rooms.py (the football and how the crocheted dolls are placed) and campus/render/notes/ (what each place contains). The two dolls, DOLL_SPIDER and DOLL_KITTY, are in campus/render/film/sets/couple.blend, read only.

Do: decide on 8 to 10 finds, each in a named place, that fit a real campus: for example a number 7 chalked on brick, a red bow tied to a bicycle, a web of string in the corner of a notice board. Build them in Blender, crocheted, paper or everyday materials, and save them together in campus/render/finds.blend, one collection for each find, real size in meters, standing on the origin.

What good looks like: they look like they were left there by a person. Small. No logos, no official artwork copied, no faces, no stickers floating in the air.

Do not touch other files in campus/render or anything in campus/site. Run Blender only through: campus/render/turn.sh small <command>

Check: render each at 800 px, look at it, fix it, then write campus/notes/FINDS.md with a picture of each, the place and the exact spot you suggest.
```

## 4. A second pair of eyes on beauty
```text
Read INSTRUCTIONS.md and STATUS.md first. Put your name on the "Art direction" line in STATUS.md.

Goal: judge the website as a demanding art director who wants this to be the most beautiful wedding present anyone has seen.

Do: open http://localhost:4321, go through every place that is ready, and take screenshots at 1440 x 810 and 390 x 844. Also look at the pictures in campus/render/out. For each place answer: what is the eye drawn to, is the light dreamy, does it look like NSU, do the pictures belong there, what looks cheap, empty or computer-made, and what one change would lift it most.

What good looks like: depth, warm light, color with restraint, real materials, one clear thing to look at in every view.

Do not edit anything. Write campus/notes/ART.md: at most 3 points for each place, most important first, each with a screenshot and a concrete fix (which light, object, color or picture, and how much).

Check: look again at each point after an hour of changes and remove what is already fixed.
```

## 5. Walk, places and story order
```text
Read INSTRUCTIONS.md and STATUS.md first, and take the section "Walk, places, story order, flow" only if it is free.

Goal: one continuous walk through the campus that feels like a video one can steer. Files: campus/site/main.js, world.js, mesh.js, story.js, thread.js, banner.js, index.html, style.css. story.js lists the parts in order, main.js moves the visitor, world.js draws the pictures with depth.

What good looks like: soft starts and stops, a season that melts into the next on the same spot, doors that lead into rooms, the two of them first. It stays above 55 frames a second on this Mac.

Do not touch diary.js, sound.js, life.js, pictures.js or anything in campus/render.

Check: node check.mjs <name> 1440x810 <part> "<script>" in campus/site, look at the screenshots, then try it by hand with trackpad and touch size.
```

## 6. Plaza seasons
```text
Read INSTRUCTIONS.md and STATUS.md first, and take the section "Renders of the places" only if it is free.

Goal: the same plaza on different days: winter morning, rain, last evening, beside the club fair that exists. Files: campus/render/season_*.py and campus/render/specs/plaza_*.json. Start from specs/plaza.json, light.py and dress.py.

What good looks like: you know the season before you read anything. Light is the main thing: mist and low sun, wet paving that reflects, a blue night full of warm lamps and draped cloth. The standing points must be exactly those of plaza.json.

Do not touch pano.py or other specs. Never open Blender except through campus/render/turn.sh.

Check: quick looks at 512 px first, look at them, improve, and only then the full render: ./turn.sh big ./pano.sh plaza_<name> 2048 32
```

## 7. The diary
```text
Read INSTRUCTIONS.md and STATUS.md first, and take the section "Diary" only if it is free.

Goal: a notebook that looks real on a desk and turns under the finger, holding Ajra and Tashfeen's pictures. Study the diary in /Users/Anik/My Space/Ventures/Kumoo (blender/diary.py and Diary.tsx), read only. Files: campus/diary/ and campus/site/diary.js, diary.css, diary/, diary-test.html.

What good looks like: paper that bends, light through the page, taped prints that curl, handwriting with drawings of webs, bows and marigolds, window light over everything. On a phone, one page at a time. A picture can be lifted out and put back.

No invented facts in the handwriting. Do not touch the rest of campus/site.

Check: http://localhost:4321/diary-test.html at 1440 x 810 and 390 x 844, at rest, halfway through a page, and with a picture lifted.
```

## 8. Pictures
```text
Read INSTRUCTIONS.md and STATUS.md first, and take the section "Pictures: choice, crops, order" only if it is free.

Goal: the right picture in the right place. Files: campus/site/photos.py, photos/, pictures.js (one list of picture numbers for each place). Sources, read only: WhatsApp Pictures/ and ~/Downloads/biaitta.

What good looks like: warm, sharp, full of life, never two alike in a row, season and clothes match the place, faces never cropped. The couple appear all along the way, and the hallway belongs to the group.

Follow the picture rules in INSTRUCTIONS.md exactly. Nothing leaves this Mac.

Check: one contact sheet for each place in campus/site/shots/pictures, looked at with your own eyes.
```

## 9. Sound and weather
```text
Read INSTRUCTIONS.md and STATUS.md first, and take the section "Sound and air" only if it is free.

Goal: each place sounds and moves like itself: winter birds and mist, rain that looks and sounds like monsoon, petals in Falgun, paper scraps in Boishakh, fireflies on the last evening. Files: campus/site/sound.js, life.js, life-test.html, air/.

What good looks like: one feels it before one notices it. Quiet, natural, no loop that can be heard repeating. Sound only after the visitor turns it on.

Everything is made here, nothing downloaded. Do not touch the rest of campus/site.

Check: screenshots of every kind of weather, frame time under 1.5 ms, no clicks in the loops.
```

## 10. Classroom, hallway, bridge
```text
Read INSTRUCTIONS.md and STATUS.md first, and take the section "Renders of the places" only if it is free.

Goal: three indoor places that look photographed. Files: campus/render/rooms.py and campus/render/specs/classroom.json, corridor.json, bridge.json.

What good looks like: real daylight through windows, clean walls without gray smudges, NSU chairs, notice boards with prints large enough to enjoy, the notebook waiting on the desk.

Do not touch other specs. Blender only through campus/render/turn.sh.

Check: quick looks at 512 px, look at them, then ./turn.sh big ./pano.sh <place> 2048 32
```
