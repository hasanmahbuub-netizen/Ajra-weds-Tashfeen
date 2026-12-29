// The whole story: where the camera is, which picture lights the walls, which photographs appear, and what is said.
// One "t" is one screen of scrolling. Coordinates are metres: x east, y up, z south.
const SKY = [.8829, -.4695];                       // the way we fly through the painted sky, towards the great cloud
const S0 = [0, 84, -6], RISE = .1, T0 = 18, SPEED = 10.5;
const fly = t => { const d = (t - T0) * SPEED; return [S0[0] + SKY[0] * d, S0[1] + d * RISE, S0[2] + SKY[1] * d]; };
const ahead = t => { const p = fly(t); return [p[0] + SKY[0] * 10, p[1] + 1.7, p[2] + SKY[1] * 10]; };
const flyKey = t => [t, ...fly(t), ...ahead(t)];
const n = [-78, 40, 78];                           // a rooftop to the south-west, for the last night
export const KEYS = [ // t, camera, looking at, zoom (smaller is closer), zoom on tall screens
  [0, -127.5, 1.75, 7, -108, 11.6, -9], [1, -127, 1.8, 6.7, -108, 10.4, -6], [2.4, -125, 2.0, 5.8, -107, 8.8, -3],
  [2.5, -11.6, -2.5, 0, -9.9, -3.9, 0], [3.5, -10.6, -2.5, 0, -9.5, -4.15, 0], [4.1, -10.2, -2.5, 0, -9.1, -4.2, 0], [5.3, -7.4, -2.4, 0, 1.6, 7.4, 0], [6.4, -6.5, -2.3, 0, 1.2, 8.0, 0], [7.4, -6.0, -2.1, 0, 1.7, 8.0, 0],
  [9.2, 2.6, 14.6, 4.6, 3.4, 16.4, -12.9], [10.3, 3.3, 15.2, 4.2, 3.8, 16.6, -12.9], [11.5, -4.4, 15, 3.6, -4.9, 16.2, -12.9], [12.4, -5.1, 15.1, 3.3, -5.1, 16.3, -12.9], [13.7, -13.2, 15.2, 4.4, -13.8, 16.7, -12.9], [14.6, -13.9, 15.4, 4.2, -14, 16.8, -12.9],
  [16, -11, 38, 1, -4, 47, -3], [17, -5, 66, -3, 4, 72.5, -7.6], flyKey(18.2), flyKey(21), flyKey(24), flyKey(26.2), flyKey(26.7), [27.3, ...fly(26.95), ...ahead(26.95)], [27.9, ...fly(27.1), ...ahead(27.1)],
  [28, -18, 35, 0, -4, 31.5, 0], [29.2, -16, 24.5, .1, -3, 21.5, 0], [30.4, -14.6, 15.2, .2, 12, 13.4, 0], [31.2, -13.6, 15.1, 0, 12, 13.6, 0],
  [32.4, -12.6, 16.8, -3.6, -13.4, 17.4, 12.9], [33.2, -12, 17, -3.8, -12.6, 17.5, 12.9], [34.4, 1.7, 17.0, -5, 2.6, 15.8, 12.9], [35, 1.9, 17.0, -5, 2.6, 15.8, 12.9],
  [36.2, -4.6, 18.6, -1.2, -5, 19.6, 12.9], [37.6, -5, 19.5, 5.6, -5, 19.6, 12.9], [38.3, -5, 19.6, 7.0, -5, 19.6, 12.9],
  [38.4, 18.75, 12.75, 14.2, 18.5, 12.65, 6], [39.4, 18.85, 12.75, 11.5, 17.75, 12.62, 8, 1, 1.12], [40.6, 18.55, 12.75, 7.5, 19.6, 12.62, 3.8, 1, 1.12], [41.8, 18.85, 12.75, 3.0, 17.75, 12.62, -.5, 1, 1.12], [43, 18.55, 12.75, -1.0, 19.6, 12.62, -4.6, 1, 1.12], [44.3, 18.8, 12.75, -5.3, 18.0, 12.62, -9.2], [45, 18.8, 12.75, -6.4, 18.1, 12.6, -10.4],
  [45.1, -79.4, 39, 79.6, 0, 47, -5], [46.6, -79, 39.6, 79, 0, 50, -5], [49.1, ...n, 0, 51, -5], [52, ...n, 0, 76, -5], [64, ...n, 0, 76, -5],
];
export const PLATES = [ // the path-traced renders: held from a to b, dissolving between
  { n: 'e1', with: 'e0', a: 0, b: 2.42, p: [-127.5, 1.75, 7], l: [-108, 11.2, 0], f: 98, still: 'The campus entrance at dawn under a painted sky' },
  { n: 'c4', a: 2.43, b: 4.3, p: [-10.4, -2.5, 0], l: [-9.3, -4.2, 0], f: 100, still: 'The lower court in soft morning light' },
  { n: 'c3', a: 5.2, b: 7.6, p: [-6.5, -2.3, 0], l: [3.5, 8.6, 0], f: 92 },
  { n: 'w2', a: 8.9, b: 11.2, p: [1, 15, 4.4], l: [.4, 16.2, -12.9], f: 90, still: 'The building at golden hour, its tall halls open' },
  { n: 'w1', a: 12.6, b: 15.4, p: [-12, 15.2, 4.3], l: [-11.4, 16.4, -12.9], f: 90 },
  { n: 'm1', a: 28.2, b: 31.4, p: [-14, 15, .2], l: [12, 13.5, 0], f: 90, still: 'The campus at dusk, every window lit' },
  { n: 's1', a: 32.2, b: 33.4, p: [-11.4, 17, -4], l: [-10.4, 17.4, 12.9], f: 90 },
  { n: 's2', a: 34, b: 38.35, p: [.6, 17, -4.4], l: [0, 17.4, 12.9], f: 90 },
  { n: 'b1', a: 38.36, b: 40.7, p: [18.7, 12.75, 13.6], l: [18.7, 12.55, 0], f: 84, still: 'Inside the bridge at dusk' },
  { n: 'b2', a: 42.5, b: 45.05, p: [18.7, 12.75, 3.2], l: [18.7, 12.55, -12], f: 84 },
  { n: 'n1', a: 45.06, b: 57.4, p: n, l: [0, 58, -5], f: 90, still: 'The campus at night under a painted sky of stars' },
  { n: 'n2', a: 59.2, b: 100, p: n, l: [0, 58, -5], f: 90 },
  { n: 'e0', side: 1, a: 1e3, b: 1e3, p: [-127.5, 1.75, 7], l: [-114, 9.2, -14], f: 98 }, // the left half of the gate, beside e1
];
const N = -12.9, S = 12.9, W = { from: 7, to: 15.6 }, W2 = { from: 27.95, to: 38.38 }, B = { from: 38.38, to: 45.1 };
export const PANELS = [ // f photo, a width/height, c centre, n facing, h height; t when it is read; from/to when it hangs there
  { f: 'p23', a: .75, c: [6.4, 18.6, 0], n: [-.525, -.851, 0], h: 12.5, t: 6, up: 1, from: 2.4, to: 8.6, alt: 'Ajra and Tashfeen among marigolds' },
  { f: 'n1', a: .75, c: [3.7, 17.2, N], n: [0, 0, 1], h: 10, t: 10, ...W, alt: 'Ajra and Tashfeen in front of a wall of green leaves' },
  { f: 'n2', a: .75, c: [-5, 16.2, N], n: [0, 0, 1], h: 8.4, t: 12, ...W, alt: 'Ajra and Tashfeen under a sign that says cheese' },
  { f: 'n3', a: .75, c: [-14, 17.2, N], n: [0, 0, 1], h: 10.2, t: 14.2, ...W, alt: 'Ajra and Tashfeen in red, dressed for a festival' },
  { f: 'g1', a: 4 / 3, c: [-14, 20.9, S], n: [0, 0, -1], h: 5.8, t: 32.8, ...W2, alt: 'Friends sitting together in front of the bamboo' },
  { f: 'g2', a: 4 / 3, c: [-14, 14.7, S], n: [0, 0, -1], h: 5.8, t: 32.8, ...W2, alt: 'The gang, posing in the sun' },
  { f: 'g3', a: .75, c: [-5, 19.95, S], n: [0, 0, -1], h: 8.3, t: 35.5, ...W2, alt: 'Everyone together in this same open hall' },
  { f: 'g4', a: 16 / 9, c: [-5, 13.7, S], n: [0, 0, -1], h: 3.5, t: 33.8, ...W2, alt: 'Friends laughing in a selfie' },
  { f: 'g5', a: 4 / 3, c: [3.7, 20.9, S], n: [0, 0, -1], h: 5.7, t: 34.5, ...W2, alt: 'A big selfie with everyone' },
  { f: 'g6', a: 4 / 3, c: [3.7, 14.8, S], n: [0, 0, -1], h: 5.7, t: 34.5, ...W2, alt: 'Friends at the cinema, in front of a red wall' },
  { f: 'b1', a: 4 / 3, c: [17.55, 12.62, 8.6], n: [.55, 0, .84], h: 1.35, t: 39.4, ...B, alt: 'Ajra looking away, Tashfeen looking down' },
  { f: 'p18', a: .75, c: [19.73, 12.62, 4.4], n: [-.55, 0, .84], h: 2.15, t: 40.6, ...B, alt: 'Holding a trophy and a winner’s cheque' },
  { f: 'b3', a: .75, c: [17.67, 12.62, .2], n: [.55, 0, .84], h: 2.15, t: 41.8, ...B, alt: 'Dressed in orange and rose, sitting close' },
  { f: 'b2', a: .75, c: [19.73, 12.62, -4], n: [-.55, 0, .84], h: 2.15, t: 43, ...B, alt: 'Two cold drinks in the cafeteria' },
  { f: 'p21', a: .75, c: [17.67, 12.62, -8.2], n: [.55, 0, .84], h: 2.15, t: 44.3, ...B, alt: 'At the Office of Student Affairs' },
];
export const MEMORIES = [ // pictures and clips that form out of the brush strokes: t when it is beside us, s side, y lift, h height
  { v: 'v4', a: .5625, t: 19.0, s: -.72, y: .8, h: 6.8, alt: 'The gang in red and yellow, laughing on the steps' },
  { f: 'm5', a: .75, t: 19.8, s: .95, y: .6, h: 6.6, alt: 'Ajra and Tashfeen under strings of lights' },
  { f: 'm6', a: .75, t: 20.7, s: -.85, y: -.1, h: 6.4, alt: 'Side by side at the food court' },
  { v: 'v2', a: .5625, t: 21.5, s: .8, y: .4, h: 7.2, alt: 'Lunch, both of them laughing' },
  { f: 'm3', a: .75, t: 22.5, s: -.8, y: .6, h: 6.6, alt: 'Ajra fixing Tashfeen’s tie' },
  { f: 'm7', a: .75, t: 23.3, s: .9, y: .5, h: 6.6, alt: 'Two thumbs up' },
  { v: 'v1', a: .5625, t: 24.5, s: -.8, y: .3, h: 7.2, alt: 'A small dance of hands in the study hall' },
  { f: 'm8', a: .75, t: 26.7, s: 0, y: .9, h: 7.4, alt: 'Ajra and Tashfeen in red, cheek to cheek' },
];
export const flight = { fly, dir: SKY };
export const SKYLINE = [[0, 'dawn'], [7.2, 'dawn'], [9, 'gold'], [27.2, 'gold'], [27.95, 'dusk'], [44.8, 'dusk'], [45.05, 'night'], [57, 'night'], [59, 'dawn'], [100, 'dawn']];
export const MOODLINE = [...SKYLINE.slice(0, 5), [38.35, 'dusk'], [38.4, 'inside'], [45, 'inside'], ...SKYLINE.slice(6)];
export const LINES = [ // a in, b out, s words
  { a: -1, b: 1.2, h: 'h1', c: 'title ink', s: 'Ajra <em>&amp;</em><br>Tashfeen' },
  { a: -1, b: 1.2, c: 'small ink', s: 'A story we got to watch.' },
  { a: 2.9, b: 4.2, s: 'Look down.' },
  { a: 4.3, b: 5.7, s: 'Now look up.' },
  { a: 9.4, b: 11, c: 'low', s: 'This is what we saw.' },
  { a: 18.3, b: 19.7, c: 'ink', s: 'Some days were loud.' },
  { a: 20.1, b: 21.7, c: 'ink', s: 'Some were just lunch.' },
  { a: 22, b: 23.4, c: 'ink', s: 'Some needed a tie.' },
  { a: 23.7, b: 25.1, c: 'ink', s: 'Some were just silly.' },
  { a: 25.7, b: 27.4, c: 'ink', s: 'All of them had you two.' },
  { a: 33.8, b: 35.7, c: 'low', s: 'We were there too.' },
  { a: 38.7, b: 40.2, s: 'Between one class and the next.' },
  { a: 42.4, b: 44.2, c: 'low', s: 'All those ordinary days.' },
  { a: 45.5, b: 46.6, c: 'low aside', s: 'Ajra loves Hello Kitty.' },
  { a: 46.65, b: 47.75, c: 'low aside', s: 'Tashfeen loves Spider-Man.' },
  { a: 47.8, b: 49.2, c: 'low aside', s: 'Somehow, it works.' },
  { a: 54.8, b: 57, c: 'low', s: 'It was always you two.' },
];
export const WIPES = [[2.42, .5], [27.95, .6], [38.36, .45], [45.05, .5]]; // where the sky is painted across the screen
export const END = {
  f: 'p22', alt: 'Ajra and Tashfeen, both in white shirts, smiling', crop: [.05, .06, .93, .62], tall: [.12, .05, .84, .80],
  rise: 48.7, gather: 50.8, a: 54.4, wave: 57.2, photo: 57.6, photoOn: 59, card: 59.8, last: 60.8,
  linger: [[4.8, 7.2], [18.6, 27.2], [45.3, 49.2], [53.8, 56.8]],
};

// the two crochet dolls on the rooftop: he comes down on his thread, then they stay there, breathing
export const DOLLS = { from: 44.9, to: 52.2, a: 46.45, b: 47.95, drop: 28, frames: 44, fall: [48.9, 51.6] };

// how much scrolling each part takes: [scroll, t]. The way down into the evening goes by quicker.
export const PACE = [[0, 0], [28, 28], [29.7, 31.2], [END.last - 1.5, END.last]];
