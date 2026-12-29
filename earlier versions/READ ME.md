# Earlier versions
Everything that was built before the website in `campus/`. Copied here on 28 Dec 2026 and checked file by file. Nothing here is used by the current site, so it can be moved or deleted without breaking it. Take from it what is useful; do not build on it.

| Folder | What it is | Open it | Worth reusing | Leave |
|---|---|---|---|---|
| `romance-website/build/` | Version 1. Private page claude.ai/artifact/BykK4dcYEya4crnVD1HD9e. `site/` is the page, the rest is Blender and test scripts | `cd "earlier versions/romance-website/build/site" && python3 -m http.server 8761 --bind 127.0.0.1` | The painted sky (`site/sky/`), `air.js` and `sound.js`, the bridge | Pictures that come one by one |
| `romance-website/v2/web/` | Version 2. Private page claude.ai/artifact/CDczfK69Xs7CnYahz3ZRv4. A Blender film that plays while one scrolls; `memories.js` has a notebook, wall, slides and board; `film/hd/` is the film | `cd "earlier versions/romance-website/v2/web" && python3 -m http.server 8762 --bind 127.0.0.1` | Way of packing pictures, the notebook and slides code | The hallway made of pictures and the realistic people: Anik rejected both |
| `romance-website/v2/film/` | Cameras, light and shots of that film | | Already copied to `campus/render/film/`, which the current renders need | |
| `romance-website/v2/campus/` | How the campus sets were built (`src/`) and stills | | `src/` to change a building. The .blend files themselves are in `campus/render/film/sets/` and `campus/render/sets/` | |
| `romance-website/v2/char/` | Characters. `pair/` is the chosen pair, also in `campus/characters/`. `new-looks/` are the designs Anik chose from | | `pair/`, and the two crocheted dolls in `campus/render/film/sets/couple.blend` | All other people |
| `romance-website/v2/ref/` | Photos of the real NSU, and `all.tar`: about 2,000 of the friends' pictures at 1000 px with contact sheets | | Both | |
| `romance-website/v2/photos.json`, `PHOTOS.md` | Every picture described and graded | | To find a picture quickly | |
| `before the diary/` | The scrolling page and the 3D walk of 28 Dec, with their renders (`render/out`), notes, prompts and checks. Moved here 29 Dec | `cd "earlier versions/before the diary/site" && PORT=4322 node serve.mjs`, then /walk.html (not tried since the move) | The renders of the places | The walk itself |
| `nsu-campus/` | The 3D campus viewer. Private page claude.ai/artifact/1c7746PM2PuMvv8sgH1RrS. `web/` is the viewer, `render/` the Blender scene and pictures | `cd "earlier versions/nsu-campus/web" && python3 -m http.server 8763 --bind 127.0.0.1` | The model of the whole campus, for a view from above or a map | |
| `couple-photos/` | The picture folder of the project | | | It holds pictures that must never be used: `WhatsApp Image 2026-12-26 at 23.42.23.jpeg`, `IMG_2686`, `IMG_2705`, `IMG_2733` |
| `notes/` | STATUS and PROMPTS as they were before the handover, and three site files from before the flow was added | | | |

The three private pages stay as they are. Not copied a second time: the .blend sets and texture packs, because the same files are in `campus/render/`.
