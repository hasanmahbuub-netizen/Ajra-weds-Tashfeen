# couple.blend (characters)
Blender 5.3, 24 fps, metres, feet at origin, facing -Y. All images packed, no add-ons, no script drivers.
- Collections AJRA (AJRA_rig) and TASHFEEN (TASHFEEN_rig). Move/rotate the rig OBJECT to place them.
- Clothes: TASHFEEN_DAY (shirt, tie, belt, lanyard and card) and TASHFEEN_EVENING (long coat). Show one, hide the other (hide_render and hide_viewport on the collection). Ajra wears the blue kurta day and evening, as in the photograph; hide AJRA_DAY (lanyard and card) in the evening.
- Appending: append both collections AND the actions (they have fake users). Set `animation_data.action` and then `action_slot = action.slots[0]`.
- Everything, face included, is in the one armature action. Face sliders are custom properties on the pose bone "head": blink, smile, grin, open, browup, look_down (0 to 1).
- Ajra stands or sits on the viewer's left (-X), Tashfeen on the right (+X).

| Action (prefix AJRA_ or TASHFEEN_) | Frames | Loop | Notes |
|---|---|---|---|
| walk | 1-28 | yes | in place; 1.12 m per cycle = 0.04 m per frame, along -Y. Both in step |
| walk_together | 1-112 | yes | 4 cycles, 4.48 m; they glance at each other. Place about 0.64 m apart |
| carry | 1-28 | yes | walk with both hands holding something at the chest |
| idle_stand, wave | 1-96 | yes | |
| sit_steps | 1-192 | yes | same seat as sit_wave; now and then they turn to each other and lean in |
| sit_wave | 1-96 | yes | seat 0.32, back of the seat behind them; feet on z=0 about 0.45 in front |
| look_up_smile | 1-72 | no | sit_steps: from looking at each other to the camera |
| laugh | 1-72 | yes | sit_steps |
| sit_chair_write, sit_chair_look_up | 1-96 | yes | seat 0.45, writing surface 0.70, page centre about x -0.06, y -0.32 |
| meet | 1-72 | no | bridge: face to face, each holds a doll out to the other. See below |
| lean_together | 1-96 | yes | the photograph pose: Ajra x -0.20, Tashfeen x +0.19, y +0.05 |
The kurta and the long coat carry real simulated cloth for walk, seat, chair and standing (shape keys ck_*, driven by properties on the pose bone "hips", already keyed in every action). If you blend two actions, blend those too.
- Pens: collections AJRA_PEN and TASHFEEN_PEN (inside each character's collection), hidden by default. Show them (hide_render and hide_viewport off) for sit_chair_write; the nib touches the page at height 0.70. For sit_chair_look_up they also stay in the hand.
- Slider "blink" can go down to about -0.25 to open the eyes wider (used in laugh and meet).
Dolls: collections DOLL_KITTY and DOLL_SPIDER, one mesh each, seated, origin at the seat, about 0.3 m.
Rebuild: build/ (build.py A, build.py T, merge.py). Base body: MakeHuman base mesh (CC0).

# friends.blend (six students, 18 MB)
Collections FRIEND_1 to FRIEND_6, rigs FRIEND_n_rig, about 52,000 to 70,000 triangles each as rendered. Actions FRIEND_n_sit_steps (1-192, loop, each looks about at its own times), _laugh (1-72), _walk (1-28, 1.12 m per cycle), _idle_stand (1-96). Same placement rules as the couple. 1 yellow tee, 2 teal kurta with pink hijab, 3 checked shirt, 4 orange kurta, 5 green hoodie and glasses, 6 maroon tee and bob.

# meet (both rigs, frames 1-72)
Best view found: stand them 1.00 m apart (at 0.80 the dolls run into each other), camera on the side where Tashfeen is on the viewer's left and Ajra on the right, each rig turned 25 degrees from full profile toward the camera. Ajra's hair falls forward on the other side and hides more of the face. The dolls then meet nose to nose, level. Tashfeen starts 3 frames after Ajra.
Safest way to attach a doll: every frame, take the midpoint of the tails of pose bones hand.L and hand.R (rig space). Test placement used: doll origin = midpoint + (0, -0.02, -0.09), same rotation as the rig. At frame 1 the midpoint is 0.250 forward and 1.192 up for Ajra, 0.242 and 1.328 for Tashfeen.
Movement of that midpoint since frame 1, metres:

| Frame | Ajra forward | Ajra up | Tashfeen forward | Tashfeen up |
|---|---|---|---|---|
| 1 | 0.000 | +0.000 | 0.000 | +0.000 |
| 16 | 0.000 | +0.000 | 0.000 | +0.000 |
| 18 | 0.000 | +0.000 | 0.000 | +0.000 |
| 20 | 0.000 | +0.000 | 0.000 | +0.000 |
| 22 | 0.004 | +0.001 | 0.000 | +0.000 |
| 24 | 0.013 | +0.005 | 0.001 | -0.000 |
| 26 | 0.027 | +0.010 | 0.007 | -0.003 |
| 28 | 0.045 | +0.016 | 0.018 | -0.008 |
| 30 | 0.065 | +0.024 | 0.033 | -0.016 |
| 32 | 0.085 | +0.031 | 0.051 | -0.024 |
| 34 | 0.105 | +0.038 | 0.070 | -0.033 |
| 36 | 0.123 | +0.045 | 0.089 | -0.042 |
| 38 | 0.137 | +0.050 | 0.108 | -0.050 |
| 40 | 0.146 | +0.054 | 0.125 | -0.058 |
| 42 | 0.150 | +0.055 | 0.138 | -0.064 |
| 44 | 0.150 | +0.055 | 0.147 | -0.069 |
| 46 | 0.150 | +0.055 | 0.150 | -0.070 |
| 48 | 0.150 | +0.055 | 0.150 | -0.070 |
| 72 | 0.150 | +0.055 | 0.150 | -0.070 |
