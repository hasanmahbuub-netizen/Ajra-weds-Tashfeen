# Ajra and Tashfeen, moving (28 Dec 2026). Look approved by Anik at 14:13 Dhaka.
- ajra.glb (3.1 MB, 60k triangles), tashfeen.glb (2.8 MB, 58k). Metres, feet at the origin, facing -Z, skull top 1.68 m and 1.88 m in the rest pose. One armature each, skinned meshes, no Draco, textures 2048 at most.
- couple.blend: same pair for Blender (4.4 or newer: slotted actions). Collections AJRA and TASHFEEN, rigs AJRA_rig and TASHFEEN_rig, all the old actions (sit_steps, sit_wave, laugh, sit_chair_write, sit_chair_look_up, carry, meet, walk, ...). Keep the rig scale as it is, it sets the height. Face: node FACE_MAP in material toonskin_ajra / toonskin_tash, Location x = 0, 1/3, 2/3 and y = .5 (top row: smile, blink, glance) or 0 (bottom row: laugh, wonder, cheeky).

## Clips in both GLBs (24 fps, all loop, in place, same length for both, so start them together)
walk 1.17 s | walk_together 4.67 s (four strides, they turn to each other now and then) | idle 4 s | wave 4 s | laugh 3 s (standing) | look_at_each_other 4 s | sit 8 s | sit_wave 4 s | sit_laugh 3 s | carry 1.17 s
Travel for walk: 1.15 m per loop for Ajra, 1.13 m for Tashfeen; use 1.14 for both (0.98 m/s). walk_together: 4.57 m per loop.
Ajra must stand on Tashfeen's right (seen from the front: Ajra left, Tashfeen right), about 0.66 m apart, or they turn away from each other.

## Faces
Meshes ajra_face_* and tash_face_*: smile, blink, glance (toward the other one), happy (closed smiling eyes), laugh, wonder. Show exactly ONE at a time; all are visible when the file loads:
    gltf.scene.traverse(o => { if (/_face_/.test(o.name)) o.visible = o.name.endsWith('_smile') })
Blink: show blink for about 0.12 s every 3 to 5 s. No shadow casting for the face meshes. Set frustumCulled = false on the skinned meshes.
Working example: build/viewer-test.html (three.js).
The badge on the shirt is invented. No festival outfits yet.
