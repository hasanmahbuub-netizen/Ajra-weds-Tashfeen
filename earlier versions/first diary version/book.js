// What is stuck on each page. [picture, centre x, centre y, width of the print, tilt in degrees, which tape, what it shows]
// Page units: 5 wide, 7 tall, from the top left of that page. The words and drawings are in campus/diary/pages.mjs.
// A picture named w-... is the print of a world; it and the button open that world (worlds.js).
const world = (name, tilt, tape, what) => ['w-' + name, 2.62, 3.98, 3.95, tilt, tape, what];
export const PRINTS = {
  '0R': [[107, 2.62, 3.0, 3.72, -2, 0, 'Tashfeen in a red panjabi and Ajra in a purple sari on a swing seat, painted boards behind them']],
  '1L': [[0, 2.5, 2.95, 3.6, 2, 1, 'The two of them in front of a wall of green leaves']],
  '1R': [world('morning', -1.2, 0, 'The empty plaza in the morning')],
  '2L': [[229, 2.55, 1.6, 3.9, -1.5, 0, 'Six of them in black and white, lined up at the whiteboard'], [14, 3.18, 5.05, 2.6, 3, 1, 'Both with a thumb up']],
  '2R': [world('classroom', 1.2, 1, 'A classroom, every chair taken')],
  '3L': [[104, 2.0, 1.86, 2.52, -4, 0, 'Under a palm tree, Tashfeen with a thumb up'], [101, 3.22, 5.17, 2.52, 3, 1, 'Ajra holding two roses, Tashfeen beside her']],
  '3R': [world('gallery', -1, 0, 'The two of them on the wide steps of the gallery')],
  '4L': [[102, 2.02, 1.88, 2.54, -3, 1, 'Ajra leaning on Tashfeen’s shoulder at a wooden counter'], [105, 3.3, 5.1, 2.6, 2.5, 0, 'At a food court in two Spider-Man shirts']],
  '4R': [world('tea', 1.4, 0, 'Seven small glasses of tea')],
  '5L': [[7, 2.05, 1.92, 2.6, -2.5, 1, 'In a lift, the arrow pointing down'], [8, 3.42, 5.02, 1.95, 3, 0, 'Two Spider-Man masks drawn over a black and white picture of them']],
  '5R': [world('lift', -1, 1, 'The doors of a lift')],
  '6L': [[1, 2.45, 2.92, 3.62, -2, 1, 'Marigolds around Ajra’s wrist, Tashfeen in a grey panjabi']],
  '6R': [world('falgun', 1.2, 0, 'A red tree on the plaza, Tashfeen with a camera, Ajra in front of it')],
  '7L': [[12, 2.02, 1.87, 2.54, 2.5, 0, 'On a sofa, his arms folded'], [103, 3.24, 5.17, 2.52, -3, 1, 'Paper flags and lamps above the two of them']],
  '7R': [world('boishakh', -1.4, 1, 'The two of them at a stall of clay pots')],
  '8L': [[9, 2.5, 3.1, 3.0, -2, 1, 'Pixel sunglasses drawn on Tashfeen, a green marble table']],
  '8R': [world('rain', 1, 0, 'Two painted people under a yellow umbrella')],
  '9L': [[13, 2.02, 1.88, 2.56, 3, 1, 'Ajra knotting Tashfeen’s tie'], [109, 3.22, 5.17, 2.52, -3, 0, 'Tashfeen in a black jacket and Ajra in a white shirt']],
  '9R': [world('hall', -1, 0, 'The two of them on the slide in the hall')],
  '10L': [[50, 2.45, 2.98, 3.7, 1.5, 1, 'All of the friends across the floor of the corridor']],
  '10R': [world('everybody', 1.3, 1, 'A large group of friends in the garden')],
  '11L': [[3, 2.5, 3.65, 3.55, 2, 0, 'Lamps and coloured cloth hung over wide steps at night']],
  '11R': [world('lights', -1.2, 0, 'The same lamps, waiting to be switched on')],
  '12L': [[2, 2.42, 2.95, 3.66, -1.5, 0, 'Below the sign of the Office of Student Affairs']],
};
// The painted buttons: [centre x, centre y, width, height, what it says, what it does]
const press = (what, does, y = 5.98) => [2.62, y, Math.max(1.75, what.length * .172 + .75), .62, what, does];
export const BUTTONS = {
  '0R': press('turn the page', 'next', 6.42), '1R': press('walk in', 'morning'), '2R': press('take a seat', 'classroom'), '3R': press('listen in', 'gallery'), '4R': press('sit down', 'tea'), '5R': press('call the lift', 'lift'), '6R': press('take her picture', 'falgun'),
  '7R': press('see the stall', 'boishakh'), '8R': press('wait it out', 'rain'), '9R': press('next slide', 'hall'), '10R': press('come in, all of you', 'everybody'), '11R': press('switch them on', 'lights'), '12R': press('close the diary', 'end', 6.05),
};
export const RATIO = { 5: .9146, 8: .5625, 9: .5625, 229: 1.7777 };   // width over height; the prints of the worlds are 8 to 5, every other print is 3 to 4
export const ratio = (n) => String(n).startsWith('w-') ? 1.6 : RATIO[n] || .75;
export const SPREADS = 13;
