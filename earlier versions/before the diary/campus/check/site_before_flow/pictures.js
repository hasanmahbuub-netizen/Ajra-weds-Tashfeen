// Which pictures hang where. Numbers are files in photos/ (NNN.jpg, NNN_s.jpg); sizes and the height of the faces ("y") are in photos/list.json.
// A picture hangs in one set only. slides, bridge and gallery repeat pictures from the others.
export const PICTURES = {
  // Winter mornings and plain campus life: steps, plaza, the lane beside the wall
  morning: [0, 202, 204, 61, 200, 73, 207, 104, 58, 213, 214, 57, 72, 215, 81, 219, 71, 101, 216, 79, 212, 205, 52, 210],
  // Classes, presentations, the study hall, the window
  classroom: [224, 229, 222, 232, 220, 236, 75, 234, 227, 32, 221, 239, 237, 80, 223, 235, 33, 233, 84],
  // The projector: couple and class, landscape or near-square
  slides: [4, 229, 106, 80, 100, 232, 5, 236],
  // Yellow, orange and flowers
  falgun: [12, 253, 243, 1, 252, 20, 245, 248, 244, 241, 19, 10, 22, 250, 21, 247, 246],
  // Red and white
  boishakh: [107, 28, 258, 263, 259, 53, 103, 270, 260, 262, 267, 256, 261, 29, 268, 266, 272],
  // Wet street, cafes, long tables by the window, days out
  rain: [273, 276, 9, 66, 278, 280, 6, 275, 106, 281, 34, 277, 62, 65, 294, 7, 292, 287, 282, 42, 284, 48, 283, 68, 108, 288, 49, 286],
  // Booths, games, club days, birthdays, the football turf
  fair: [74, 295, 297, 301, 8, 30, 300, 305, 82, 308, 302, 24, 304, 38, 309],
  // Suits, sarees, contests
  company: [13, 314, 316, 315, 70, 317, 109, 45, 322, 319, 14, 313, 25, 44, 320, 318, 46],
  // Food, tea, long tables, adda
  canteen: [105, 323, 327, 37, 335, 326, 5, 41, 334, 331, 64, 54, 328, 40, 333, 325, 102, 332, 330, 338, 56, 342, 329, 341, 340],
  // The whole group, no couple portraits
  hallway: [343, 344, 47, 26, 15, 50, 346, 17, 39, 209, 16, 345, 63, 298, 43, 55, 348, 201, 67, 347, 31, 303, 27, 296],
  // Seats, screens, crowds and cheering
  audi: [349, 353, 60, 352, 69, 355, 350, 351, 59],
  // The couple
  bridge: [0, 2, 107, 9, 3, 109],
  // Night, lights, the way home
  evening: [3, 356, 35, 83, 4, 362, 370, 357, 361, 2, 360, 364, 100, 373, 369, 363, 367, 372],
  // The most beautiful single pictures
  gallery: [356, 253, 278, 0, 263, 273, 369, 248, 61, 107, 349, 237, 28, 328, 343, 3, 234, 224, 362, 83],
};
