# PLAN: THE SAVED PLACE (locked 22:00 UTC, 27 Dec). Lead: the website thread
Merged from dir1 (cloth wipe into the real photograph), dir2 (cut walls packed with friends' photographs, hybrid film) and dir3 (the saved place). Deadline 06:00 UTC.

**What it is.** Early morning. Ajra and Tashfeen on the plaza steps, a red backpack holding the place beside them. We cross their day in one move. At dusk the steps are full of friends, the bag is lifted, we sit down. A festival drape passes the lens and the characters have become the real photograph. The saved place was the giver's.

**Form.** One film rendered in Blender (Eevee, 24 fps, ~1,320 frames, 1600x900 + phone portrait 720x1280 at every second frame), driven by scroll with weight; short living loops where it rests. Built as separate SETS joined by invisible hinges, so each set is its own .blend.

| # | Set | Frames | What happens | Hinge out |
|---|---|---|---|---|
| 1 | PLAZA morning | 1-200 | Both seated on granite steps, facing us, bag beside them, look up and wave. We rise backwards: booths, X-banners, students, brick wings, bridge | Up to a facade and in at a classroom window |
| 2 | CLASS_A | 201-390 | Along tablet-arm chairs; Ajra writes in a diary, looks up; Spider-Man doll on the next chair; pictures of them on the screen as slides | Through the side wall |
| 3 | WALL | 391-440 | The wall's thickness is hundreds of friends' photographs packed like bricks | Out the other side |
| 4 | CLASS_B | 441-620 | Mirror room: Tashfeen, spiral notebook; Hello Kitty doll on the next chair; other slides | Out by the door |
| 5 | CORRIDOR | 621-750 | Waffle ceiling, notice boards pinned deep with prints, posters on brick | Ends at the bridge doors |
| 6 | BRIDGE | 751-940 | They walk in from both ends, each carrying the doll, meet, fall into step | Up through the roof |
| 7 | AERIAL dusk to night | 941-1080 | Painted living sky; whole campus; windows light up, many are photographs | Falls to a string of bulbs |
| 8 | PLAZA dusk | 1081-1320 | Same steps, festival drapes and bulbs, friends packed in, two pressed close, bag lifted; drape wipes to the real photograph | Holds |

Words on the page: names on the two ID cards; "Taken." on a note under the bag strap; the last note. Signs belong to the building. Nothing else.

## Shared conventions (both build threads)
- Blender 5.3, metres, Z up, 1 unit = 1 m, transforms applied, all images packed, no absolute paths, no add-ons, no drivers that need scripts. Must render in EEVEE on an M4 with 16 GB: under 2.5M tris per set, textures 2k at most. Test on the Mac GPU, only in ~/Downloads/campus-website-temp/night/<char|campus>/. The lead owns the Mac GPU from 02:00 UTC.
- Save working versions early and often (same file name), one line per milestone in v2/HANDOVER.md (append only).

## CHARACTERS thread → v2/char/couple.blend
- Collections AJRA and TASHFEEN, each: one armature (AJRA_rig, TASHFEEN_rig), feet at origin, facing -Y, real heights (about 1.60 and 1.80 scaled to the style). Stylised animated-feature figures, matte, believable cloth; likeness from hair, glasses, brows, build. Never photoreal.
- Actions, looped where natural, at 24 fps: walk (in place, state metres per cycle), idle_stand, sit_steps (seat height 0.32), wave, sit_chair_write (seat 0.45, tablet arm 0.70), look_up_smile, laugh, lean_together, carry (doll held against the chest, walking). Blinks as a shape key.
- Clothes: Ajra blue printed kurta, long hair. Tashfeen white shirt and tie, round glasses. Evening versions as in WhatsApp 23.42.29 (2): match that photograph's clothes and pose (lean_together), because the film dissolves into it.
- DOLL_KITTY and DOLL_SPIDER: the crocheted dolls from ../build/doll.py, 0.28 m, sitting and held.
- FRIENDS: 6 simple stylised students (varied hair, clothes, backpacks, lanyards), sit, stand and walk; faces simple, seen from behind or turned aside; nobody recognisable.
- First priority: AJRA and TASHFEEN with walk, sit_steps, sit_chair_write. First usable file 00:00 UTC, better ones after.

## CAMPUS thread → v2/campus/{plaza,classroom,corridor,bridge,aerial}.blend
- Follow NSU.md and its "10 biggest gaps"; taupe brick tile, dark-glass bridge, rounded waffle ceilings, granite steps, tablet-arm chairs, white tent booths with navy boards, X-banners, soft hazy Dhaka light.
- plaza: steps with clear seats for 2 people + bag + 10 friends, centre seat at origin, seats facing -Y, 25 m of open floor in front, wings and bridge behind and around. Two lighting collections: LIGHT_MORNING, LIGHT_DUSK (bulbs, yellow and violet drapes). BOOTHS collection. Lower priority: alpona.
- classroom: 9 x 7 x 3.4 m, front wall at -Y with whiteboard and pull-down screen, window wall at -X, door at +X, 30 chairs, hero chair at origin with the empty one beside it at +0.75 X. The +X wall is one separate object WALL_CUT so I can open it.
- corridor: 24 m long, 3 m wide, notice boards on one side, brick and openings on the other. bridge: 26 x 3.2 x 3.2 m interior along Y, glass both sides, truss.
- aerial: the whole campus from above with NSU.md corrections; window panes split off as WINDOWS objects so I can light them.
- Every place a photograph goes is a plane named PHOTO_<n> (0-1 UVs, upright, real print size): 2 slide screens, 60+ corridor prints, 12 banners, booth prints. I fill them.
- Props: BAG (red backpack with a folded note under its strap), notebook, diary, paper cups, ID cards with lanyards.
- First priority: classroom, then plaza, then bridge, corridor, aerial. First usable files 00:00 UTC.

## LEAD
Pictures and atlases, WALL set, sky, camera path, assembly, sound, page, renders, reviewers.
