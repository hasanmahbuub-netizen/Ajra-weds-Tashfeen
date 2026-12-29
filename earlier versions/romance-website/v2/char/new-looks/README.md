# LATEST (28 Dec, 14:15 Dhaka): the cartoon pair now has drawn faces
Anik asked for cute eyes and a cartoon face. Stills: face-sit.jpg, face-walk.jpg, face-expressions.jpg. Waiting for Anik's yes.
build/face.py draws each expression as one transparent picture (smile, blink, glance, laugh, wonder, cheeky) and lays it on the head; swap the picture in the image node named FACE to change expression. Env EXA / EXT pick Ajra's and Tashfeen's.

# CURRENT DESIGN (28 Dec 2026, afternoon): cartoon pair with plain faces
Anik asked for cartoonish characters without faces, Tashfeen with straight messy hair, in a Real Madrid shirt (Ronaldo's 7) and trousers. The three looks further down were passed over.
Stills: toon-sit.jpg, toon-walk.jpg, toon-back.jpg. Waiting for Anik's yes. Nothing is rigged or animated yet.
Script: build/toon2.py (scene) with build/toon.py (heads, hair, shirt) and asm.py. `POSE=walk CX=-1.5 WIDE=3.15 python3 toon2.py 1400 1080 22 out.png [back] [noset]`.
Skin hidden by clothes is always removed, and the script stops if the clothes are not on the figure. Settled cloth is saved per pose AND position.
Badge is invented, no sponsor or maker mark. Skull tops in these stills are 1.69 m and 1.91 m: set exactly 1.68 m and 1.88 m in the rig.

---
# Earlier: New looks for Ajra and Tashfeen (28 Dec 2026)
Anik rejected couple_faces.blend and friends.blend as a design. Do not use them for the film. Anik also asked for faces properly mapped from the pictures, Ajra 1.68 m, Tashfeen 1.88 m.

Stills: look-1-film-characters.jpg, look-2-knitted.jpg, look-3-painted.jpg. Waiting for Anik's pick. Nothing is rigged or animated yet.

How the faces are made (build/): lm.py finds 478 face points in every picture on this machine (MediaPipe, no upload); fit.py fits the ICT-FaceKit scanned face model (MIT licence, github USC-ICT/ICT-FaceKit) to 14 pictures of Ajra and 15 of Tashfeen -> fit.pkl; tex.py/paint.py measure colour and brow/lip position, then paint clean skin maps (no photo pixels are used); base.py adds the light stylising; cast1.py + groom.py head, eyes, hair strands, glasses; asm.py puts the heads on the old rigged bodies and lets the clothes settle again; look1.py, look2.py (knit.py), grade3.py + paint3.py + bulbs3.py render the looks.
fit.pkl is the thing to keep: it is their true face shape, with 53 expression shapes ready for animation.
Scripts expect /tmp/d as working folder and /tmp/plaza.blend = v2/campus/plaza.blend.
