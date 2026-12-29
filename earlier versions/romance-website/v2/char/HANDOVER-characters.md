> 28 Dec, 13:30 Dhaka: Anik REJECTED this character design. Nothing below is locked any more. New design: new-looks/README.md.

# Characters: handover note (28 Dec, 05:45 Dhaka)
- couple_faces.blend and friends.blend are LOCKED: the final film render uses them (website thread, 06:09 Dhaka). couple.blend and couple_closed.blend are older versions, kept as fallback. Do not save over any of them.
- couple_closed.blend: same as version 4 except (1) both keep a closed-mouth smile in `meet`, better in profile, (2) handwriting strokes in sit_chair_write / sit_chair_look_up are slower, so the hand does not buzz, (3) thinner eyeliner at the inner corner of the eye.
- Use: README.md (placement, actions, doll offsets). Stills: contact-sheet.jpg (made from couple_closed.blend), preview.jpg (version 4).
- build/ holds the scripts and cached cloth simulations of couple_closed.blend. They use the path /tmp/c and need: pip bpy 5.3.1, the makehumancommunity/makehuman repository cloned to /home/user/makehumancommunity/makehuman. Run `bash all.sh 2048` (about 75 s), `python3 friend.py 1` to 6, then `python3 fmerge.py`. Delete a sim_*.npy only if clothes geometry or leg poses change; Tashfeen's seated simulations take about 5 minutes.
- Checked: stills in Cycles here; full-size Eevee frames of version 4 on the Mac by the website thread; frame-to-frame movement by numbers. Not checked here: playback as video.
- Known small flaws: pointed folds at the back hem of the seated coat; shirt sleeves are smooth, with few folds.

# New faces (28 Dec, 06:10 Dhaka)
- couple_faces.blend: built on couple_closed.blend, with resculpted faces after comparing with the couple's pictures. Same names, actions, frame ranges. Stills: faces-check.jpg (Cycles; this machine cannot run Eevee).
- Hands sit up to 8 mm (Ajra) and 3 mm (Tashfeen) from the closed version in meet and carry: follow the hand bones for the dolls. Heads are held about 5 cm higher while writing.
- "tuck" (property on the head bone, hair shape key) sweeps Ajra's hair back; on for the whole of meet and carry, off elsewhere.
- build/ now holds the scripts of this version; build/closed-version/ holds the scripts of couple_closed.blend. friends.blend was made with the earlier ones: do not rebuild it with the new spec.py.
