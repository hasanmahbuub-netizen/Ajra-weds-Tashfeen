// Where the paths run and what hangs along them. Points are Blender coordinates of each set.
// nodes = standing points in walking order; look = where the eye rests at each of them.
export const PATHS = {
  arrive: { place: 'plaza', name: 'Plaza', nodes: [12, 13, 14, 15, 16, 4, 3, 2], fov: [40, 52, 60, 64, 66, 66, 64, 62], start: 0,
    look: [[2.3, -36.2, 7.0], [2.3, -36.2, 6.9], [2.2, -36.2, 6.4], [1.6, -36.2, 5.2], [1.0, -36, 3.6], [.6, -36, 2.6], [.3, -30, 1.6], [0, -30, 1.3]], next: ['lane', 1], quiet: true },
  lane: { place: 'plaza', name: 'Plaza', nodes: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], start: 1,
    look: [[0, -20, 1.2], [-1.5, -14, 1.1], [-4.6, -14, .9], [-6, -14.6, .9], [4.6, -17, .9], [6, -19.5, .9], [-4.6, -22, .9], [-6, -24, .9], [4, -28.5, .9], [2, -36, 3.6], [2.3, -36, 5.6]] },
};
export const ORDER = ['lane'];
// Pictures for each place, by number. Anything not listed is filled from the group's pictures by shape.
export const HANG = {
  plaza: { PHOTO_67: 'banner', PHOTO_68: 61 },
};
export const POOL = {
  plaza: [61, 81, 70, 16, 22, 19, 28, 58, 23, 45, 21, 20, 55, 57, 44, 26, 79, 17, 73, 52, 29, 27, 46, 35, 65, 62, 63, 71, 66, 68, 34, 67, 74, 41, 40, 30, 37, 53, 15, 39, 72, 59, 60, 24, 25, 47, 49, 31, 48, 51, 50],
};
