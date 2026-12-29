// What is stuck on each page. [picture, centre x, centre y, width of the print, tilt in degrees, which tape, what it shows]
// Page units: 5 wide, 7 tall, from the top left of that page. The words and drawings are in campus/diary/pages.mjs.
export const PRINTS = {
  '0R': [[107, 2.62, 3.15, 3.72, -2, 0, 'Tashfeen in a red panjabi and Ajra in a purple sari on a swing seat, painted boards behind them']],
  '1L': [[0, 2.5, 2.95, 3.6, 2, 1, 'The two of them in front of a wall of green leaves']],
  '1R': [[104, 2.0, 1.86, 2.52, -4, 0, 'Under a palm tree, Tashfeen with a thumb up'], [101, 3.22, 5.17, 2.52, 3, 1, 'Ajra holding two roses, Tashfeen beside her']],
  '2L': [[109, 2.42, 2.92, 3.66, -1.5, 0, 'Tashfeen in a black jacket and Ajra in a white shirt outside, yellow flowers behind']],
  '2R': [[13, 2.02, 1.88, 2.56, 3, 1, 'Ajra knotting Tashfeen’s tie'], [14, 3.22, 5.17, 2.52, -3, 0, 'Both with a thumb up']],
  '3L': [[7, 2.4, 2.95, 3.66, 1.5, 1, 'In a lift, the arrow pointing down']],
  '3R': [[6, 1.92, 1.86, 2.5, -3, 0, 'A mirror picture, her phone case covered in bows'], [5, 3.28, 5.2, 2.72, 3, 1, 'Below a yellow sign that reads Say Cheeeez']],
  '4L': [[8, 2.72, 3.25, 2.95, 3, 0, 'Two Spider-Man masks drawn over a black and white picture of them']],
  '4R': [[105, 2.5, 3.2, 3.5, -2, 1, 'At a food court in two Spider-Man shirts']],
  '5L': [[1, 2.45, 2.92, 3.62, -2, 1, 'Marigolds around Ajra’s wrist, Tashfeen in a grey panjabi']],
  '5R': [[12, 2.02, 1.87, 2.54, 2.5, 0, 'On a sofa, his arms folded'], [103, 3.24, 5.17, 2.52, -3, 1, 'Paper flags and lamps above the two of them']],
  '6L': [[102, 2.45, 2.95, 3.6, 2, 0, 'Ajra leaning on Tashfeen’s shoulder at a wooden counter']],
  '6R': [[106, 2.62, 1.98, 3.9, -1.5, 1, 'Two round lamps on a dark green wall'], [11, 1.85, 5.46, 1.98, 3, 0, 'A mirror picture with a blue phone']],
  '7L': [[9, 2.5, 3.1, 3.0, -2, 1, 'Pixel sunglasses drawn on Tashfeen, a green marble table']],
  '7R': [[3, 2.6, 3.65, 3.55, 2, 0, 'Lamps and coloured cloth hung over wide steps at night']],
  '8L': [[2, 2.42, 2.95, 3.66, -1.5, 0, 'Below the sign of the Office of Student Affairs']],
};
export const RATIO = { 5: .9146, 8: .5625, 9: .5625, 106: 1.3333 };   // width over height; every other print is 3 to 4
export const SPREADS = 9;
