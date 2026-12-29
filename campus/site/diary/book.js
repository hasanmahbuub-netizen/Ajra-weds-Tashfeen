// What is stuck on each page. [picture, centre x, centre y, width of the print, tilt in degrees, which tape, what it shows]
// Page units: 5 wide, 7 tall, from the top left of that page. The words and drawings are in campus/diary/pages.mjs.
// A picture named w-... is the print of a world; it opens the scene of that page, on the page itself (scenes.js).
const world = (name, tilt, tape, what) => ['w-' + name, 2.62, 3.98, 3.95, tilt, tape, what];
export const PRINTS = {
  '0R': [[107, 2.62, 3.0, 3.72, -2, 0, 'Tashfeen in a red panjabi and Ajra in a purple sari on a swing seat, painted boards behind them']],
  '1L': [[0, 2.5, 2.95, 3.6, 2, 1, 'The two of them in front of a wall of green leaves']],
  '1R': [world('campus', -1.2, 0, 'The campus and the city at first light')],
  '2L': [[229, 2.55, 1.6, 3.9, -1.5, 0, 'Six of them in black and white, lined up at the whiteboard'], [14, 3.18, 5.05, 2.6, 3, 1, 'Both with a thumb up']],
  '2R': [world('classroom', 1.2, 1, 'A classroom')],
  '3L': [[102, 2.02, 1.88, 2.54, -3, 1, 'Ajra leaning on Tashfeen’s shoulder at a wooden counter'], [105, 3.3, 5.1, 2.6, 2.5, 0, 'At a food court in two Spider-Man shirts']],
  '3R': [world('tea', 1.4, 0, 'The long tables of the canteen')],
  '4L': [[13, 2.02, 1.88, 2.56, 3, 1, 'Ajra knotting Tashfeen’s tie'], [109, 3.22, 5.17, 2.52, -3, 0, 'Tashfeen in a black jacket and Ajra in a white shirt']],
  '4R': [world('hall', -1, 0, 'The rows of red seats in the auditorium and a big screen')],
  '5L': [[4, 2.5, 1.95, 3.6, -2, 0, 'The two of them close together, a red rose between them'], [343, 3.3, 5.2, 2.5, 3, 1, 'Friends in front of a tall wall, thumbs up']],
  '5R': [world('expo', 1.1, 1, 'A long bright hall with photographs on both walls')],
  '6L': [[9, 2.5, 3.1, 3.0, -2, 1, 'Pixel sunglasses drawn on Tashfeen, a green marble table']],
  '6R': [world('rain', 1, 0, 'Two painted people under a yellow umbrella')],
  '7L': [[104, 2.0, 1.86, 2.52, -4, 0, 'Under a palm tree, Tashfeen with a thumb up'], [101, 3.22, 5.17, 2.52, 3, 1, 'Ajra holding two roses, Tashfeen beside her']],
  '7R': [world('gallery', -1, 0, 'The round steps beside the plaza, the two of them sitting there')],
  '8L': [[7, 2.05, 1.92, 2.6, -2.5, 1, 'In a lift, the arrow pointing down'], [8, 3.42, 5.02, 1.95, 3, 0, 'Two Spider-Man masks drawn over a black and white picture of them']],
  '8R': [world('mirrors', -1, 1, 'A mirror full of steam')],
  '9L': [[1, 2.45, 2.92, 3.62, -2, 1, 'Marigolds around Ajra’s wrist, Tashfeen in a grey panjabi']],
  '9R': [world('falgun', 1.2, 0, 'Red trees on the plaza')],
  '10L': [[12, 2.02, 1.87, 2.54, 2.5, 0, 'On a sofa, his arms folded'], [103, 3.24, 5.17, 2.52, -3, 1, 'Paper flags and lamps above the two of them']],
  '10R': [world('boishakh', -1.4, 1, 'Stalls on the plaza with photographs hanging in them')],
  '11L': [[50, 2.45, 2.98, 3.7, 1.5, 1, 'All of the friends across the floor of the corridor']],
  '11R': [world('everybody', 1.3, 1, 'A large group of friends in the garden')],
  '12L': [[3, 2.5, 3.65, 3.55, 2, 0, 'Lamps and coloured cloth hung over wide steps at night']],
  '12R': [world('lights', -1.2, 0, 'The plaza in the evening, lamps on strings')],
  '13L': [[2, 2.42, 2.95, 3.66, -1.5, 0, 'Below the sign of the Office of Student Affairs']],
};
// What one does by hand on a right page, drawn under the print (ink.js): [the thing, the scene it opens (scenes.js), height of its middle]
export const DO = {
  '0R': ['corner', 'next', 6.02], '1R': ['sun', 'campus'], '2R': ['cord', 'classroom'], '3R': ['stir', 'tea'], '4R': ['dim', 'hall'], '5R': ['straighten', 'expo'], '6R': ['umbrella', 'rain'], '7R': ['listen', 'gallery'], '8R': ['wipe', 'mirrors'], '9R': ['shutter', 'falgun'],
  '10R': ['spin', 'boishakh'], '11R': ['string', 'everybody'], '12R': ['wire', 'lights'], '13R': ['ribbon', 'end', 5.8],
};
export const RATIO = { 4: 1.3356, 5: .9146, 8: .5625, 9: .5625, 229: 1.7777 };   // width over height; the prints of the worlds are 8 to 5, every other print is 3 to 4
export const ratio = (n) => String(n).startsWith('w-') ? 1.6 : RATIO[n] || .75;
export const SPREADS = 14;
