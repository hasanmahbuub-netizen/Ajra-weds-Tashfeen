const PARTS = [
  ['The campus', [{ id: 'campus', name: 'The whole campus', s: 10,
    way: 'High over all of it, down past the entrance with its name, over the roofs into the court, under the bridge, across the ringed plaza, to the steps.',
    two: 'They have just sat down on the steps. They turn to each other, talk and laugh.',
    look: 'The same painted model in every direction: the ring and its columns, the bridge, the court one came through.',
    use: 'Your first painted campus, with its own light and colours, and the pair you chose.', need: 'Nothing.',
    honest: 'Good. For about a second one sees mostly roofs.' }]],
  ['Its places', [{ id: 'classroom', name: 'Classroom', s: 9,
    way: 'From the last row, round the aisle, with the board, the screen and the windows in view, to the front corner where both faces are seen.',
    two: 'Tashfeen writes and explains, Ajra looks over and laughs.', look: 'The board with its writing, the screen, the windows, the board of photographs at the back.',
    use: 'The finished classroom in look-around pictures, six standing points, the pair, your photographs.', need: 'Thirteen more standing points along the aisle, about 11 minutes of rendering. For “everybody is there”: the seven friends that already exist, brought over from Blender. That is an export, not a render; I have not tried it yet.',
    honest: 'Not good enough yet. While the camera moves, the chairs tear, because the standing points are too far apart. The start and the end are clean.' },
  { id: 'canteen', name: 'Tea', s: 9, way: 'In from the entrance, between the pillars, along the tables, to one table.',
    two: 'They sit opposite each other over tea and shingara, talk with their hands, laugh.', look: 'The counter, the long tables, the bare tiled walls.',
    use: 'The finished canteen, twelve standing points, the pair. The photographs are off the walls and pillars.', need: 'Four more points beside the last table and the empty walls, about 13 minutes.', honest: 'Good. Where the frames hung, one can still find faint seams in the tiles, and table edges are jagged for a moment.' },
  { id: 'hall', name: 'Presentation', s: 10, way: 'From the back of AUDI 801 down the aisle. The lights go down on the way, the screen stays bright.',
    two: 'They are on the screen: their photographs run as a moving film, sliding, zooming, two and three at a time, then a long strip. It goes round every 21 seconds.', look: 'The hall. The lights come up a little when one turns round, and the film goes on.',
    use: 'The finished hall, fourteen standing points, 26 of your photographs.', need: 'Nothing.', honest: 'Good. Which photographs, and in which order, is easy to change.' },
  { id: 'expo', name: 'Exhibition', s: 9, way: 'In through the door, along the pictures on the right wall, to the two of them in front of the last one.',
    two: 'Ajra points at something in the picture, Tashfeen bends to see it, both laugh.', look: 'Photographs on all the walls, a table with a white paper model of the campus, a table with prints.',
    use: 'The real NSU Exhibition Hall. No model of it existed, so I built it after newspaper photographs: the light stone walls between darker pillars, the light from above, the square ceiling. It is drawn live, without rendering.', need: 'Nothing.',
    honest: 'New and rougher than the other rooms. The stone, lights and ceiling follow the photographs; the length, the width and the door are my guess. One photo of the room from you would settle that.' }]],
  ['Their connection', [{ id: 'rain', same: true, name: 'Rain', text: 'Stays as it is: the painted film with the yellow umbrella. No looking around, because it is a painting.' },
  { id: 'gallery', name: 'The gallery', s: 8, way: 'Across the ringed plaza, straight towards the round steps, to where they sit.',
    two: 'Ajra leans over and whispers something behind her hand. Tashfeen’s eyes go wide, then both laugh.', look: 'The curve of the steps on both sides, the library, the plaza with its notice boards.',
    use: 'The real place now: the round steps at the side of the plaza, on a winter morning. Six finished standing points, the pair. The invented room is gone.', need: 'Nothing.', honest: 'Good, and clean while moving.' },
  { id: 'mirrors', same: true, name: 'Mirrors', text: 'Stays as it is: real photographs behind steam, and one wipes the glass.' }]],
  ['Being together', [{ id: 'falgun', name: 'Falgun', s: 9, way: 'The whole dressed plaza from the steps, between the red trees and under the balloons, up to the gate, where they stand just behind it.',
    two: 'Tashfeen takes Ajra’s picture. She waves, poses, laughs. Nobody else is there.', look: 'Red trees, club booths, the photo frame, the steps behind.',
    use: 'The dressed Falgun plaza, seven standing points, the pair.', need: 'Six points in between, about 5 minutes, so the leaves stay sharp.', honest: 'Good, but the leaves of the red trees smear when the camera passes them.' },
  { id: 'boishakh', name: 'Boishakh', s: 9, way: 'The whole dressed plaza first, then along the stalls from one to the next, closer and closer, until the last stall fills the picture.',
    two: 'They are not walking there any more. They are in the pictures: three big prints hang in every stall and swing a little on their rope.', look: 'All nine stalls with their prints, the gate, the peacock, the masks, the clay pots.',
    use: 'The dressed Boishakh plaza, eight standing points, 27 large prints of your photographs.', need: 'Eight points closer to the stalls, about 7 minutes. Then nothing stands between one and the pictures, and the roofs stay sharp.', honest: 'The idea works. For a moment a banner and a mask on its pole pass in front, and the striped roof smears behind them.' },
  { id: 'everybody', same: true, name: 'Everybody', text: 'Stays as it is: the real photographs of all the friends.' },
  { id: 'lights', name: 'Lights', s: 9, way: 'Under the lamps and coloured cloth, between the small flames, towards them.', two: 'They come walking towards us, stop, and stand hand in hand, looking at each other.',
    look: 'The evening plaza, the lamps, the photographs on their strings.', use: 'The evening plaza, nine standing points, the pair.', need: 'Nothing.', honest: 'Good.' },
  { id: 'end', same: true, name: 'Ajra weds Tashfeen', text: 'Stays as it is: one ties the ribbon and the diary closes.' }]],
];
const el = (h) => { const t = document.createElement('template'); t.innerHTML = h.trim(); return t.content.firstChild; }, main = document.getElementById('worlds'), order = document.getElementById('order'), needs = document.getElementById('needs'); let n = 0, open = null;
const pic = (f, alt, w, h) => `<img src="pictures/${f}.jpg" alt="${alt}" width="${w}" height="${h}" loading="lazy">`;
function shut() { if (!open) return; open.f.remove(); open.a.querySelector('.stage').classList.remove('tall'); open.a.querySelector('.time').textContent = open.a.dataset.s + ' seconds, then look around by dragging'; open.a.querySelector('.go').textContent = 'Play the glide'; open = null; }
function play(a, w, tall) { shut(); const st = a.querySelector('.stage'), f = document.createElement('iframe'); f.title = w.name; f.src = w.id === 'campus' || w.id === 'expo' ? w.id + '.html' : `place.html?w=${w.id}`; st.classList.toggle('tall', tall); st.append(f); open = { a, f, id: w.id, s: w.s }; a.querySelector('.go').textContent = 'Play again'; a.querySelector('.time').textContent = 'Loading'; st.scrollIntoView({ block: 'nearest' }); }
addEventListener('message', (e) => { if (e.origin !== location.origin || !open || e.source !== open.f.contentWindow) return; open.a.querySelector('.time').textContent = e.data.t < open.s ? `${Math.floor(e.data.t)} of ${open.s} seconds` : 'Now drag to look around'; });
for (const [part, list] of PARTS) { const col = el(`<div><b>${part}</b></div>`); order.append(col); main.append(el(`<p class="part">${part}</p>`));
  for (const w of list) { n++; col.append(el(`<a href="#${w.id}">${n} ${w.name}</a>`));
    if (w.same) { main.append(el(`<article id="${w.id}" class="same"><figure>${pic('now_' + w.id, w.name + ', as it is on the website now', 1440, 810)}</figure><div><h2>${n} ${w.name}</h2><p>${w.text}</p></div></article>`)); continue; }
    const k = w.id, a = el(`<article id="${k}" data-s="${w.s}"><h2>${n} ${w.name}</h2><div class="stage">${pic(k + '_wide_1', w.name + ', first picture', 1440, 810)}</div>
      <div class="bar"><button class="go">Play the glide</button><button class="second">Play it as on a phone</button><span class="time">${w.s} seconds, then look around by dragging</span></div>
      <div class="wide">${['1. Start', '2. On the way', '3. End'].map((c, i) => `<figure>${pic(`${k}_wide_${i + 1}`, `${w.name}: ${c}`, 1440, 810)}<figcaption>${c}${k === 'classroom' && i === 1 ? ', at a clean moment. Between such moments the chairs tear; play it to see.' : ''}</figcaption></figure>`).join('')}</div>
      <div class="low"><div><div class="tallrow">${[1, 2, 3].map((i) => `<figure>${pic(`${k}_tall_${i}`, `${w.name} on a phone, ${i}`, 390, 844)}</figure>`).join('')}</div><figure><figcaption>The same three on a phone</figcaption></figure></div>
      <figure class="plan"><img src="plans/${k}.jpg" alt="Way of the camera from above" loading="lazy"><figcaption class="key">From above. The line is the camera, the fans show where it looks.${k === 'hall' || k === 'boishakh' ? '' : '<br><i style="background:var(--ajra);margin-left:0"></i>Ajra<i style="background:var(--tash)"></i>Tashfeen'}</figcaption></figure></div>
      <div class="look">${[1, 2].map((i) => `<figure>${pic(`${k}_look_${i}`, `${w.name}, looking around`, 1440, 810)}${i === 1 ? '<figcaption>Looking around afterwards</figcaption>' : ''}</figure>`).join('')}</div>
      <dl><dt>The glide</dt><dd>${w.way}</dd><dt>The two of them</dt><dd>${w.two}</dd><dt>Looking around</dt><dd>${w.look}</dd><dt>Made from</dt><dd>${w.use}</dd><dt>How good it is now</dt><dd>${w.honest}</dd><dt>Blender</dt><dd>${w.need}</dd></dl></article>`);
    a.querySelector('.go').onclick = () => play(a, w, open?.a === a && a.querySelector('.stage').classList.contains('tall')); a.querySelector('.second').onclick = () => play(a, w, true); main.append(a); } }
for (const r of [['Boishakh', 'A banner and a mask pass in front of the stalls', 'Close along the stalls, everything sharp', '7 minutes'], ['Classroom', 'The chairs tear while the camera moves', 'A clean glide; the friends in the other seats', '11 minutes, and the export'], ['Tea', 'Faint seams where the frames were, jagged table edges', 'Clean walls and edges', '13 minutes'], ['Falgun', 'Leaves smear for a moment', 'Sharp trees all the way', '5 minutes'], ['Campus, presentation, exhibition, gallery, lights', 'Good as they are', '', 'None']]) needs.append(el(`<table><tr>${r.map((c) => `<td>${c}</td>`).join('')}</tr></table>`).querySelector('tr'));
if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
