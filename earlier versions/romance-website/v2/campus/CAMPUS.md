# Campus sets: how to use them (campus thread)
Every set: metres, Z up, images packed, Eevee settings stored (ray tracing on), AgX, a baked GI volume named GI_VOLUME inside the file.
**Keep GI_VOLUME.** Without it Eevee lets sky light through walls and rooms go flat white. If you move big walls or change the lights a lot, select it and Object > Light Probe > Bake (bpy.ops.object.lightprobe_cache_bake(subset='ACTIVE'), about 20 s on a cloud CPU). Characters are lit by it without a new bake.
PHOTO_<n>: upright planes, 0-1 UVs, size in custom props width_m / height_m; replace the material slot. Numbers restart in each file.
## classroom.blend
- Hero seat CHAIR_HERO at the origin, sitter faces -Y; seat 0.45, writing arm top 0.708 on the -X side (the sitter's right hand). CHAIR_EMPTY at +0.75 X. Room: X -4 to 3, Y -5.6 to 3.4, 3.4 high.
- PHOTO_1 = slide screen (2.12 x 1.42, emission 1.6: keep a little emission on the slide). PHOTO_2..11 = prints on the cork board, back wall.
- WALL_CUT = the whole +X wall (door is a separate object DOOR). FAN_1..4 spin about local Z.
- DIARY (open) lies on the hero arm; NOTEBOOK (spiral, open) is in the same place, hidden: swap for CLASS_B. PEN beside them. Test cameras: CAM_*.
## plaza.blend (whole campus around the amphitheatre steps)
- Origin = the tread under the couple's feet. Seat edge at y=0, z=0.32, seats face -Y. Tiers rise 0.32 every 0.85 m behind (0.64, 0.96, 1.28), two tiers below; plaza floor z=-0.64. Steps are 22 m wide: room for everyone.
- Free seat from x=-3 to x=0.7. BAG at x=0.95 (its note NOTE has 0-1 UVs, 11 x 7.5 cm), CUPS 1.4, ID_1/ID_2 1.7-1.9 (card faces ID_1_FACE / ID_2_FACE).
- Camera path back to y=-26, z=11 is clear (keep |x| < 3). The bridge starts at y=-36.3, soffit z=9.36, so it never blocks it.
- Two moods: show one collection and set its world. Morning: LIGHT_MORNING + WORLD_MORNING, exposure 0.3. Dusk: LIGHT_DUSK + WORLD_DUSK, exposure 1.1. For lit windows at dusk set every material node named LIT (Value) to 3; morning 0.
- No GI volume here on purpose: Eevee loses the open sky in it. SKY_ZENITH / SKY_WEST / SKY_EAST are soft suns that give real sky shade; keep them. Shadow pool is 1 GB; if frames are slow, hide SKY_EAST first.
- Swap the sky picture freely: the world's Light Path split keeps ambient light separate from what the camera sees.
- Photos: PHOTO_1-54 = 9 booths x 6 (4 on the back cloth, 2 table frames), PHOTO_55-66 = 12 X-banners (0.62 x 1.62), PHOTO_67 = vinyl on the bridge (8.6 x 4.9), PHOTO_68 = court railing banner (7.2 x 1.05).
## corridor.blend
- Walk along +Y from y=0 to the open bridge doors at y=24; x -1.5 (boards) to 1.5 (brick piers, rail, court). Ceiling 3.05. PHOTO_1-106 = pinned prints, PHOTO_107-111 = posters taped to the piers. GI_VOLUME baked: keep.
- (22:55) The end doors now open onto the real bridge interior (collection BRIDGE_BEYOND), so corridor y=24.12 continues as bridge.blend y=-13.12: corridor (x, y, z) = bridge (x, y - 37.24, z).
## bridge.blend
- Interior centred on the origin, floor z=0, along Y from -13 to 13, clear width 3.2, height 3.2. Glass both sides, low sun from -X. The real plaza and the steps are visible to +X.
- ROOF_CUT = ceiling and roof between y=-2 and y=2: hide or slide it to leave upwards. Light tubes keep clear of it.
- PHOTO_1/4 = lobby wall prints (1.5 x 1.0), others = A2 posters beside the doors. GI_VOLUME baked: keep.
## aerial.blend
- True campus frame: X east, Y north, court centre near (0,0), bridge at x=18.7. The steps are at (57, 3.5, 0.64); plaza.blend (x,y,z) = aerial (57 + y, 3.5 - x, z + 0.64).
- WINDOWS_1..6 = every pane, random groups. Light them by keying each object's viewport colour (Object Properties > Viewport Display > Color): red channel 0 = dark, 1 = lit, more = brighter. No material copies needed.
- Lit panes can already show photographs: replace the image WINDOW_ATLAS with a square contact sheet of ATLAS_N x ATLAS_N equal pictures (Value nodes in the three WINDOW_* materials: ATLAS_N=16, LIT=share of rooms lit, PHOTO_SHARE, GAIN).
- PHOTO_1..40 = whole windows facing the south-east high camera (CAM_hero). FESTIVAL = the drapes over the steps. City windows: LIT nodes in city0-5.
- (23:20 UTC) Bridge: BRIDGE_GLASS is hidden; BRIDGE_REFLECTIONS (thin dithered streaks) replaces it; door panes dithered too. Plaza: new WORLD_MORNING sky with clouds, weathered brick with floor bands, sky in the window panes, collection HANGING_BANNERS. Aerial/plaza: 530 neighbours with varied height, tone and window grid (materials city0-11, node LIT). All earlier object names and positions unchanged.

## 23:34 UTC, last touches (aerial, plaza, corridor; classroom and bridge unchanged)
- aerial: every window pane stores its own values on its faces ("cell" = atlas cell, "rnd"); no pane repeats the picture of its 40 nearest panes. PHOTO_1..40 have not moved. New in ROOFTOPS: ROOF_SURFACES, ROOF_TERRACES, ROOF_BULBS (material bulbroof), ROOF_SHRUB/ROOF_TREE, plus 10 TERRACE_GLOW lamps in LIGHT. Source: roofs.py.
- plaza: DUSK_WARM_FILL #FFE0BC at 125, BULB_L lamps #FFCF9A (both much less orange).
- corridor: BRIDGE_VIEW = the campus outside the bridge panes. BRIDGE_SUN, BRIDGE_FILL_*, BRIDGE_LOBBY are light-linked to the bridge only (collections LL_BRIDGE / LL_CORRIDOR), second baked volume GI_BRIDGE. Tuned so corridor at exposure .35 equals bridge at 1.0. Test cameras CAM_door, CAM_door_far.

## New places (28 Dec): gallery, canteen, audi801
All: metres, Z up, floor at 0, baked GI_VOLUME, own light in LIGHT, WALK_nn at eye height 1.3 m apart (-Z = best view), SPOT_, DOOR_, SEAT_n, PHOTO_n plain white. No people. Walk points checked: nothing solid within 0.5 m.
- **gallery.blend** (28 walk, 28 photos). From Anik's pictures 2022-23: tiled tiers, stone wall, black board with newspaper flowers, brown curved balcony, bamboo. Guess: easels, hanging prints, back of the hall.
- **canteen.blend** (25 walk, 54 photos, 2 with screen=1). From Anik's pictures 2023-24: diamond slate walls and columns, cream tables with fixed benches, waffle ceiling, high part with sandstone band and louvres. Guess: serving counter, menu, room size and plan.
- **audi801.blend** (29 walk, 38 photos, screen=1 on the stage screen). From Anik's pictures 6 Dec 2022: crimson seats, black headrests, wooden tablets, honey walls, terracotta/honey back wall, dark ceiling. Guess: the whole stage end, seat count, and that this room is AUDI 801. Small photo planes on the tablets are notebook pages.

## Plaza dressings (28 Dec): plaza_dress.blend
Append or link the collections **DRESS_BOISHAKH**, **DRESS_FALGUN**, **DRESS_COMPANY** into plaza.blend (`bpy.data.libraries.load`). Same coordinates; plaza.blend itself is unchanged. Show one at a time. No lights inside, so they work with LIGHT_MORNING, LIGHT_DUSK or your own.
- Nothing solid within 1.2 m of x=0 below 2.6 m, y -3 to -30.3 (checked). Paint, petals and carpet follow the paving; the ring paving stands about 5 cm above the plaza paving.
- **BOISHAKH**: hide collection BOOTHS and PHOTO_1 to PHOTO_54 (the booths' pictures). Its own planes: PHOTO_101 to 145. Alpona on the paving and step risers, bamboo gate, masks on poles, horse, elephant, peacock, nine stalls (clay, sweets, bangles, pinwheels, fans).
- **FALGUN**: keep BOOTHS and their pictures, this adds to them. Own planes: PHOTO_201 to 205. Marigold strings, palash trees, balloon mast and red photo frame as in Anik's pictures of 14 Feb 2023, kites, gate.
- **COMPANY**: hide BOOTHS and PHOTO_1 to PHOTO_54. Own planes: PHOTO_301 to 335 (screen=1 on the nine booth screens). Names are exhibitors The Financial Express listed for NSU's 10th National Career Fair, in plain type, no logos. The booth design is a guess.
- Verified from pictures: navy booth boards with club names, balloon mast, flags, kites, red frame. Guess: the rest of the layout; Boishakh follows the usual Dhaka procession style, not a picture from NSU.
- Build: src/art.py (paint), then src/dress.py.
