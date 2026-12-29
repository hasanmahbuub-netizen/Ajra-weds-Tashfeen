# Direction 2: The Cut

## Governing idea
An architect's section cuts a building open along one line. Ours runs exactly **between the two of them**: Ajra on one side, Tashfeen on the other, often one wall apart and unaware. Every wall and floor the camera passes through is seen in its cut thickness, and **it is made of photographs**, hundreds deep, packed edge to edge like brick. Their friends are what the campus is built from.

NSU already has the plot: two long wings and one bridge. On the bridge there is no wall left to cut. They meet there, and from then on they share one side.

No captions explain this. The only words are their names and the set's own signs.

## The route: one camera move, 1,440 frames, morning to dusk
| Frames | Place | The two of them |
|---|---|---|
| 0–200 | **Plaza rings.** Low camera. Club booths with things on the tables, X-banners; their names are on two banners. | First frame: both, walking towards us, looking around. The central column slides between them. They part. |
| 200–340 | **Down through the paving.** First cut: a metre of photographs. Then the lower level, looking up at the plaza's underside. | Two sets of steps overhead, heading apart. |
| 340–620 | **Two classrooms, one wall.** The wall stands dead centre, edge-on. Tablet-arm chairs, whiteboards, projectors. | Each at a desk with an open notebook. Real pictures of them change as slides. Ajra looks up; a beat later, Tashfeen does. |
| 620–850 | **Up through three floors.** Slab, corridor, slab, coffered terrace, library windows. Notice boards pass close enough to read. | Glimpsed at opposite edges, always one floor or doorway apart. |
| 850–1080 | **The bridge.** We come from beneath its golden belly, then up through the deck. | They enter from opposite ends and stop in the middle. The camera finally stops too. |
| 1080–1270 | **Stairs to the roof.** The section closes behind us; the building becomes whole. | Side by side, same side of frame. |
| 1270–1440 | **Roof, sky, whole campus.** Straight up to the plan view, windows lighting, then into the painted sky. | Two small figures at the parapet. |

The last frames are only sky, so scrolling on dissolves back to the plaza.

## Why it won't feel like scrubbing
- **Scroll moves you; time moves them.** Scroll has weight: it accelerates, coasts and settles. At six rests (plaza, each classroom, terrace, bridge, roof) the film passes invisibly into a two-second living loop: breathing, writing, a page turning. Between rests, the sky and dust keep moving.
- **No backwards walking.** Reversed footsteps expose a scrubbed film. Walking shots hide feet behind booths, parapets and bridge trusses.
- **Pointer or tilt** shifts the view a degree or two with true depth: near columns move more than far walls.
- **Touch a picture** on a board and it opens, sharp, at full size.
- **Sound** starts on a tap. It is spatial: Ajra's room left, Tashfeen's right, muffled by the wall. On the bridge both sides become one.
- **Play** walks the route in about 70 seconds.

## Where pictures live
Slides, notice boards, banners, booth prints, and the cut walls. The walls can carry well over a thousand small ones; about 60 are shown large. Every wall sheet is checked by eye against the excluded pictures.

## The second visit
- The crocheted dolls hang from their bags: Hello Kitty on Ajra's, Spider-Man on Tashfeen's. **After the bridge, they have swapped.**
- The unfinished margin drawings in the two notebooks join into one across the wall.
- Notice boards hold different friends each time.

## Technical form: pre-rendered film with live layers
Real-time would sacrifice light, faces and phones. Film alone dies when you stop. So:
- **Film:** Eevee, 1600×900, H.264, keyframe every 8, no B-frames, decoded to canvas with WebCodecs. Fallback: the same file, seeked as ordinary video.
- **Depth:** a 480×270 stream from the same render, driving parallax, dust and moving sky.
- **Live pictures:** the largest unobstructed boards render blank; the page places photographs using exported corner positions and the baked light.

**Weight (targets, untested):** film 26 MB, loops 4, depth 4, phone 10, pictures 8, sound 3: **55 MB**. Each device fetches only its own cut.

**Render:** 1,440 film + 288 loop + 864 phone = 2,592 frames. At 8 seconds each, 5.8 hours. That speed is a guess: time 20 real frames before locking. Above 10 seconds, reduce to 1,080 film frames. Render every fourth frame first, so a complete film exists early.

## Phone
A separate portrait camera, 720×1280. **The cut turns:** the classrooms stack, one above the other, with the floor between them. Half the frames, blended. Tilt only if permitted; drag otherwise.

## Loading
First view under 2 MB: a still, then the plaza loop, so they are moving before anyone scrolls. No percentage screen. Later segments load ahead; on a slow line the walk gently slows.

## Cut first, in order
1. The lower level (140 frames).
2. Depth and pointer movement.
3. Live boards; bake them.

**Never cut:** the two rooms, the photograph walls, the bridge.

**Biggest risk:** the characters. If the likeness fails as a still, keep them mid-distance and in profile. No close-ups.
