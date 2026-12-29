// The walk, from the first step to the last. Each part is a stretch of standing points in one place.
// link: how a part begins. 'turn' = the same spot in another season, 'door' = another place.
// pace: the most standing points a second. tie: where the red thread ends (page coordinates).
// thread: its own way, where it does not follow the points.
// rests: where a swipe comes to rest, counted in points from the beginning of the part; without it: the beginning and the middle.
// seat: at the end they sit on the steps: metres beyond the last point, and the height of the step under their feet.
// look (optional) = where the eye rests at each point, in the set's Blender coordinates; otherwise it looks ahead and glances at pictures.
const run = (a, b) => Array.from({ length: Math.abs(b - a) + 1 }, (_, i) => a + Math.sign(b - a) * i);
export const PARTS = new URLSearchParams(location.search).has('fake') ? [
  { id: 'a', name: 'First', place: 'zz_a', set: 'fair', air: 'fair', nodes: run(1, 6), ahead: [0, -36, 1.6], diary: true },
  { id: 'b', name: 'Second', place: 'zz_b', set: 'morning', air: 'rain', link: 'turn', nodes: [6, 6, ...run(5, 2)], ahead: [0, 14, 1.6] },
  { id: 'c', name: 'Third', place: 'zz_a', set: 'fair', air: 'evening', link: 'door', nodes: run(1, 5), ahead: [0, -36, 1.6], diary: true },
] : [
  { id: 'opening', pace: 2.2, rests: [0, 14], place: 'plaza', thread: [[2.3, 4.7, 36.1], [2, 1.5, 32], [1.4, .5, 25], [.7, .6, 17]], tie: [0, .7, 11.5], set: 'fair', air: 'fair', nodes: [...run(22, 35), 8], quiet: true,
    look: [[2.3, -36.2, 7], [2.3, -36.2, 6.95], [2.28, -36.2, 6.85], [2.2, -36.2, 6.6], [2.1, -36.2, 6.2], [1.9, -36.2, 5.7], [1.7, -36.2, 5.2], [1.5, -36.2, 4.7], [1.3, -36.2, 4.2], [1.1, -36, 3.7], [.9, -36, 3.2], [.7, -36, 2.8], [.5, -36, 2.4], [.3, -36, 2.1], [0, -36, 1.9]], fov: [40, 46, 52, 56, 59, 61, 63, 64, 65, 66, 66, 66, 66, 66, 66] },
  { id: 'morning', pace: 1.8, rests: [0, 4, 8], name: 'First morning', place: 'plaza_morning', set: 'morning', air: 'morning', link: 'turn', nodes: [8, 8, ...run(7, 1)], ahead: [0, 14, 1.6], seat: [2, .32], tie: [0, .74, .95] },
  { id: 'classroom', pace: 1.5, rests: [0, 5, 9], name: 'Classroom', place: 'classroom', set: 'classroom', air: 'room', link: 'door', nodes: run(1, 10),
    look: [[-2.2, 1.6, 1.0], [-3.2, 1.2, 1.1], [-2.8, 2.2, 1.1], [-2, 3.3, 1.4], [-1.2, 3.36, 1.55], [-.7, 3.36, 1.62], [-.5, 3.36, 1.62], [-2.4, -5.1, 1.7], [-1.6, -5.1, 1.5], [-1.2, -4.2, 1.15]], fov: [70, 70, 68, 64, 60, 58, 56, 62, 60, 58], diary: true },
  { id: 'falgun', pace: 2.6, name: 'Falgun', place: 'plaza_falgun', set: 'falgun', air: 'falgun', link: 'door', nodes: run(1, 7), ahead: [0, -36, 1.6] },
  { id: 'boishakh', pace: 2.6, name: 'Boishakh', place: 'plaza_boishakh', set: 'boishakh', air: 'boishakh', link: 'turn', nodes: run(7, 14), ahead: [0, -36, 1.6] },
  { id: 'rain', pace: 2, name: 'Rain', place: 'plaza_rain', set: 'rain', air: 'rain', link: 'turn', nodes: run(14, 21), ahead: [0, -44, 1.6] },
  { id: 'canteen', pace: 1.8, name: 'Canteen', place: 'canteen', set: 'canteen', air: 'canteen', link: 'door', nodes: 'all' },
  { id: 'gallery', pace: 1.8, name: 'Gallery', place: 'gallery', set: 'gallery', air: 'room', link: 'door', nodes: 'all' },
  { id: 'fair', pace: 2.6, name: 'Club fair', place: 'plaza', set: 'fair', air: 'fair', link: 'door', nodes: run(21, 14), ahead: [0, 14, 2.4] },
  { id: 'company', pace: 2.6, name: 'Company fair', place: 'plaza_company', set: 'company', air: 'company', link: 'turn', nodes: run(14, 8), ahead: [0, 14, 2.2] },
  { id: 'audi', pace: 1.8, rests: [0, 12], name: 'AUDI 801', place: 'audi', set: 'audi', air: 'audi', link: 'door', nodes: [...run(1, 7), ...run(30, 35), 34, 33],
    // one goes along the row, sits down at 35 and the film begins; the two sit two rows ahead, in the middle
    sit: 35, film: 'film/film.mp4', knot: [0, 1.25, -6.3], seats: [[-.29, 6.12, .54], [.29, 6.12, .54]],
    eyes: { 7: [0, -4.95, 2.4], 30: [0, -4.95, 2.4], 31: [0, -4.95, 2.5], 32: [0, -4.95, 2.6], 33: [0, -4.95, 2.6], 34: [0, -4.95, 2.6], 35: [0, -4.95, 2.45] }, wide: { 34: 60, 35: 40 } },
  { id: 'hallway', pace: 2, name: 'Hallway', place: 'corridor', set: 'hallway', air: 'hallway', link: 'door', nodes: run(1, 16), ahead: [0, 40, 1.6] },
  { id: 'bridge', pace: 0.8, name: 'Bridge', place: 'bridge', set: 'bridge', air: 'twilight', link: 'door', nodes: run(1, 13), ahead: [0, 30, 1.6] },
  { id: 'evening', pace: 1.6, rests: [0, 7, 13, 14], name: 'Last evening', place: 'plaza_evening', set: 'evening', air: 'evening', link: 'door', nodes: [...run(14, 1), 1], look: [...run(14, 1).map(() => [0, 14, 2.4]), [-4, 14, 6.6]], tie: [0, .74, .95], seat: [2, .32], ahead: [0, 14, 1.5] },
];
// Particular pictures for particular frames. Everything else comes from the place's set in pictures.js.
export const HANG = { plaza: { PHOTO_67: 'banner' } };
// Used until pictures.js is there.
export const POOL = [61, 81, 70, 16, 22, 19, 28, 58, 23, 45, 21, 20, 55, 57, 44, 26, 79, 17, 73, 52, 29, 27, 46, 35, 65, 62, 63, 71, 66, 68, 34, 67, 74, 41, 40, 30, 37, 53, 15, 39, 72, 59, 60, 24, 25, 47, 49, 31, 48, 51, 50];
