# READ FIRST: state at 28 Dec 2026, 12:55 Dhaka (06:55 UTC). This thread has stopped; "Build explorable NSU romance website" takes over.

What Anik said last (28 Dec, 12:53 Dhaka): the pictures "are flowing very bluntly"; the hallway made of pictures looks bad; explore NSU as in the first direction; no artifact, localhost; NSU culture (Audi 801, events, clubs, canteen, gallery, company booths, Boishakh and Falgun); a diary like the one in the Kumoo project, holding their pictures. Earlier: 3D characters rejected; Ajra 5'6", Tashfeen 6'2"; memories at their own pace; hallway shows the group.

Here in v2/
- web/ : the complete site as on the private link (index.html, app.js = scroll film player, memories.js = notebook, wall, slides, board; m/ pictures; film/hd = sharp film as base64 text). Open: `cd web && python3 -m http.server 8765 --bind 127.0.0.1`, then http://127.0.0.1:8765. pictures.py lists which photos were used; photos.json = every photo described and graded.
- campus/ : five Blender sets (plaza, classroom, corridor, bridge, aerial) and CAMPUS.md. Reusable; Anik has not rejected these.
- film/ : film.py (newest; shots, cameras, lights; --empty, --people), join2.py, redo.sh, tex*.tar (picture textures), empty/ (five frames without people).
- char/ : the REJECTED characters. The two crocheted dolls in couple.blend are fine to reuse.
- packed-old-characters/ : packed sharp film (.bin).
- ../../nsu-campus/ : Anik's own campus model and an explorable viewer (web/), the nearest starting point for an explorable campus.

- ref/all.tar : all 2,017 of Anik's pictures at 1000 px (pictures/) and 26 contact sheets with file names (sheets/).

On Anik's Mac: ~/Downloads/campus-website-temp/night/ (film/ = scripts, sets/, tex/, rendered frames fin* ; web/ = older copy of the site, use v2/web instead). Nothing of mine is running there. Friends' photos: ~/Downloads/biaitta (2,000+).
Private link, leave as it is: https://claude.ai/artifact/CDczfK69Xs7CnYahz3ZRv4

Picture rules: never the hand-holding photo (WhatsApp 23.42.23), no birthday tiara pictures (IMG_2686, 2705, 2733), crop the crutches in the mirror picture, no prize cheque. No invented facts. Anik's words are never copy. No couple photos to Google.
Mac rule: stop only your own processes, by exact PID. Its Claude app drops the connection when it restarts.

---- older log below ----

# Handover log
- 20:50 UTC: permissions done. Mac terminal, Blender GPU, wrangler signed in (Cloudflare deploy ONLY if Anik taps yes on the card). caffeinate running 10 h. Next: research + 3 directors + character R&D + photo sort, then PLAN.md.
- 22:00 UTC: PLAN.md locked. Characters and campus are built by two other threads (ids in project). Lead now: picture edit (subagent), animatic with stand-ins, page player. Cloudflare: Anik said NO for tonight, keep private. Google Flow window is shared with the magazine thread (project 'VOWS magazine'): never switch its project.
- 22:03 UTC: v2/film/film.py renders all 8 shots (stand-ins when a set is missing); full rough cut done on the Mac at night/film (0.12 s/frame at 480x270). Copy the threads' .blend files to Mac night/film/sets/ under the same names and re-run. Next: page player (/root/w, backed up to v2/web).
- 22:07 UTC: page player works in Chrome on the Mac (59 fps, no missed frames; real picture + "Save me a seat. Anik" note at the end). Mac: night/web (serve.mjs on 127.0.0.1:8765, test.mjs W H frames name [play], pack.py frames out step crf WxH). film.py now has sky(), bulb(). Waiting for couple.blend and campus sets; when one arrives: copy to night/film/sets, render `--step 5 --size 800x450`, fix cameras.
- 22:22 UTC campus: classroom.blend v1 usable (see campus/CAMPUS.md). Plaza next.
- 22:15 UTC (characters): first usable v2/char/couple.blend, both characters, 12 actions each, see char/README.md. Next: dolls, friends, face and cloth fixes, same file name.
- 22:26 UTC lead: classroom A, photo tunnel, classroom B are blocked with real sets and look great (about 3 s/frame at 960x540, 24 samples, ray tracing). Joins use `--plate name frame` images (a = steps 200, b = class_b 441): re-render plates (wide and tall) after any change to the shot they show, class_b before class_a/wall, steps before class_a. Files over 25 MB go to the Mac in parts (/root/f/ship.sh -> v2/send). Commit film.py to the Mac under a NEW stamped name each time (old names come back stale).
- 22:35 UTC campus: plaza.blend and corridor.blend v1 usable. Bridge, then aerial.
- 22:38 UTC (characters): v2 of char/couple.blend: resculpted faces, new hair, simulated kurta/coat, dolls. Same names.
- 22:42 UTC lead: plaza morning, corridor and dusk are in the film too and look excellent (1.5-5 s/frame at 960x540). Only bridge and aerial are stand-ins. Plate c = bridge frame 751 (for the corridor doors). Ending changed: the bag keeps the empty seat all day; friends fill every other seat.
- 22:46 UTC lead: opening now pulls back down a street of club booths (street() moves booths/banners in; banners turned 55 deg to the lane); dusk exposure bug fixed (final settings line used to reset it). Dolls: on the empty chairs and carried on the bridge (each carries the other's). crowd() waits for char/friends.blend with FRIEND_n_walk / _idle_stand / _sit_steps. Newest film.py is the latest film_HHMMSS.py in film/.
- 22:45 UTC campus: bridge.blend, aerial.blend v1 usable; corridor doors now show the real bridge.
- 22:52 UTC lead: MISTAKE: `pkill -f r.sh` matched and restarted helper processes of Granola, Claude and the Flow Chrome on the Mac (told Anik). RULE: never pkill by pattern; save the pid ($!) and kill only that.
- friends.blend, bridge.blend, aerial.blend, new corridor.blend are in. bridge in Eevee took ~24 s/frame at 960x540 (others 1.5-5): find out why before the final render. Never commit a file name the Mac may read as 404: use the film_HHMMSS.py that `ls` shows.
- 22:52 UTC campus: classroom (whiteboard writing, cleaner walls, finer GI) and plaza dusk (violet drape lower, brighter key) updated in place; dusk + aerial checked in Eevee.
- 23:03 UTC lead: every shot now uses real sets, dolls, students. film/all.sh OUT WxH SAMPLES STEP renders everything (overlap frames for dissolves in OUT_x). Bridge: camera orbits the couple at the meeting, then up through ROOF_CUT into the painted sky, aerial falls through photo windows to the steps, dusk continues on the same camera path. Waiting: AJRA_meet/TASHFEEN_meet actions. Final render from ~01:15 UTC: plates a,b (and _t) first, then all.sh.
- 23:05 UTC (characters): v3 of char/couple.blend: new action meet (bridge, 72 frames, table in char/README.md), sit_steps is 192 frames with glances, new lanyards (hide AJRA_DAY in the evening), skin, shirt, eyes. friends.blend: walk no longer blinks every step. Same names.
- 23:07 UTC campus: plaza, aerial, bridge, corridor updated in place (fast bridge glass, sky, walls, banners, varied city). See CAMPUS.md.
- 23:12 UTC lead: couple v3 + friends in; bridge meeting reshot from the sunny side (Tashfeen left, Ajra right, dolls held out): superb. Campus v2 of plaza/aerial/bridge/corridor being copied to the Mac. Rough cut in night/film/dr (640x360, step 3).
- 23:19 UTC lead: rough cut judged good. Final notes sent to both threads (save by 00:20). 1600x900 frames take about 5-9 s alone. Next: test page with rough cut, fresh critic, then plates + final.
- 23:28 UTC lead: critic's 10 notes applied (portrait framing, saved seat clear, dolls swapped beside them at night, bigger "Taken." note, bridge exposure, clear sky). film_232339.py is current. Waiting for last character/campus saves (~00:20), then: copy blends, plates a,b wide+tall, all.sh fin 1600x900 24 1, all.sh fin_t 720x1280 20 2, join.py both, web/pack.py, test, publish private artifact.
- 23:32 UTC (characters): v4 of char/couple.blend and char/friends.blend saved: eyes open in the laughs, softer seated evening coat, Ajra's hair, lashes, neckline and grin, pens (hidden by default), friend 4 cream trousers, neck bands. Same names.
- 23:34 UTC campus: final aerial, plaza, corridor saved (own picture per pane, roof terraces, softer dusk light, corridor bridge matches bridge.blend). See CAMPUS.md.
- 23:38 UTC lead: couple v4, friends v2, plaza/aerial/corridor v3 all in and approved at 1600x900 (4-8 s/frame). Starting the final render once corridor speed is checked.
- 23:42 UTC lead: FINAL RENDER STARTED on the Mac: night/film/final.sh > final.log (pid in final.pid). Do not change film.py or sets/ on the Mac while it runs. After: join.py fin, join.py fin_t, pack.py.
- 23:42 UTC (characters): saved char/couple_closed.blend (closed smile in meet, calmer handwriting). couple.blend and friends.blend untouched since v4. Note: char/HANDOVER-characters.md, stills: char/contact-sheet.jpg.
- 23:47 UTC lead: characters thread is making char/couple_faces.blend (deadline 01:15 UTC). Render reordered: night/film/final2.sh (corridor, aerial, wall first, wide+tall, then everything with couple_closed as fallback; log final.log, pid final.pid). When faces arrive: judge, stop final2 by pid, put file in sets/couple.blend, move fin*/ frames of steps, class_a, class_b, bridge, dusk aside, run all.sh fin and fin_t again. Frames of steps 1-120 in fin/ were made with v4.
- 00:05 UTC (characters): saved char/couple_faces.blend (new faces, drop-in for couple_closed.blend) and char/faces-check.jpg. Notes in char/HANDOVER-characters.md.
- 00:12 UTC lead: couple_faces.blend accepted and in sets/couple.blend on the Mac (old: night/film/couple_closed.blend, couple_v4.blend). film.py gets softer bridge exposure at 850-905. final2.sh keeps running.
- 01:11 UTC lead: steps, class_a, wall, class_b, corridor, aerial wide frames checked and good; bridge at 876. Expected end about 02:20 UTC. Next: python3 join.py fin; python3 join.py fin_t; pack.py in night/web; test.mjs; reviewers; publish_files private.
- 02:36 UTC lead: BOTH FILMS RENDERED once (fin 1320, fin_t 660). Found: dusk shadow buffer overflow = blinking light patches; fixed in film.py (coarser small-lamp shadows), dusk re-rendering: night/film/dusk.sh, dusk.log, dusk.pid (WIDE DUSK DONE / DUSK DONE). Window entry frames 201-245 redone (starts outside the window; patch.log). Then: join.py fin / fin_t; pack.py ../film/fin_j film/w 1 23 1600x900 and ../film/fin_t_j film/t 2 23 720x1280; test.mjs; reviewers; publish.
- 02:42 UTC lead: visual review gave 8 findings, fixing: bridge exit = dissolve to clean sky (908-922), Ajra's shoes + head turn on the bridge, phone framing of the photo at 597-640, slide changes as cuts, dusk laugh earlier + hijab friend moved, tunnel posts, corridor notes, library panes. dusk.sh stopped; will rerun all changed shots.
- 02:52 UTC lead: film_023925.py = all review fixes; testing (night/film/n1.jpg). Then render changed ranges with redo.sh (to write), join with join2.py (also takes OUT_s = '--sky' pass 904-940).
- 02:57 UTC lead: fixes approved. night/film/redo.sh running (redo.log, redo.pid, redo.ok lists finished parts; can be restarted). Then: join2.py fin && join2.py fin_t, pack.py, test, publish.
- 02:48 UTC lead: Safari 27 decodes the film fine. web/test2.mjs = sound + ending test. Waiting for redo.sh.
- 04:12 UTC lead: wide film complete and packed (a full version exists). Second reviewer: story and ending land. Last touch: friends in different clothes, no second pair of glasses: dusk rendered again (dusk2.sh) after redo.sh.
- 04:12 UTC lead: dusk2.sh waits for redo.sh then renders the wide dusk with film_040654.py (dusk2.log: DUSK2 DONE ~04:48). Then join2.py fin + fin_t, pack.py both, test, publish_files private (2-3 calls, 64 MB each).
- 04:33 UTC lead: MAC UNREACHABLE (bridge not connected). Last known: phone parts t1-t3 done, t4 running; dusk2.sh queued. Packed wide film exists only on the Mac (night/web/film/w): stage a backup as soon as it is back.
- 04:47 UTC lead: STOPGAP ONLINE (private): https://claude.ai/artifact/CDczfK69Xs7CnYahz3ZRv4 slug 5ad7a1f7-67ef-4f3d-a4c4-8f09365518a5, wide film 960x540 from rev3.mp4, source v2/site-lite. Phones get the wide film cropped. Film chunks are now base64 .json (public-link visitors are not served .bin): Mac night/web needs the new app.js + pack.py from v2/web before packing. When the Mac is back: replace film/w by the 1600 one, add film/t, restore dir line (v2/web/app.js has it).
- 05:08 UTC lead: Mac still off. site-lite app.js shows the wide film whole on phones (stopgap only; v2/web/app.js is the final one).
- 05:36 UTC lead: Mac still off, stopped checking. Resume when Anik writes / the Mac is back: copy v2/web files to night/web, check redo.log + dusk2.log, join2 both, pack, test, update the artifact.
- 06:08 UTC lead: Anik REJECTED the 3D characters ("looks very bad", faces not mapped properly). Character thread makes new looks as stills first; no renders with people until Anik picks one. Mac renders are all stopped (app restart); phone film parts t1-t10 exist, not needed now.
  film.py (film_055726.py): --people PATH (another cast), --empty (place without anybody). Empty frames in film/empty/. Heights: Ajra 1.68 m, Tashfeen 1.88 m: reframe steps, class_b, bridge, dusk. People-free frames that can stay: about 343-440, 558-715, 917-1050.
  NEW: scrollable memories (web/memories.js): film holds at 308 (notebook on the desk opens, 12 couple pictures), 415 (photo wall, 10), 584 (slides, 8), 668 (hallway board, group only, 14). Picture list: web/pictures.py -> web/m/. app.js uses film/t if it exists, else film/hd. Arrow keys, click and sideways swipe turn one picture. If shot frames move, change f/from in PLACES.
  Artifact updated with the sharp wide film (1600) as film/hd.

- Characters: old design rejected by Anik. New design: cartoon pair with simple drawn faces, Tashfeen in a white 7 shirt; APPROVED by Anik 28 Dec 14:13 Dhaka. Moving versions (GLB + .blend) and how to use them: v2/char/pair/README.md. Hold all character renders.
