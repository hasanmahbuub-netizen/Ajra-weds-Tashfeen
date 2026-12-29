// The walk, from the first step to the last. Each part is a stretch of standing points in one place.
// link: how a part begins. 'turn' = the same spot in another season, 'door' = another place.
// look (optional) = where the eye rests at each point, in the set's Blender coordinates; otherwise it looks ahead and glances at pictures.
const run = (a, b) => Array.from({ length: Math.abs(b - a) + 1 }, (_, i) => a + Math.sign(b - a) * i);
export const PARTS = new URLSearchParams(location.search).has('fake') ? [
  { id: 'a', name: 'First', place: 'zz_a', set: 'fair', air: 'fair', nodes: run(1, 6), ahead: [0, -36, 1.6] },
  { id: 'b', name: 'Second', place: 'zz_b', set: 'morning', air: 'rain', link: 'turn', nodes: [6, 6, ...run(5, 2)], ahead: [0, 14, 1.6] },
  { id: 'c', name: 'Third', place: 'zz_a', set: 'fair', air: 'evening', link: 'door', nodes: run(1, 5), ahead: [0, -36, 1.6], diary: true },
] : [
  { id: 'opening', place: 'plaza', set: 'fair', air: 'fair', nodes: [...run(22, 35), 8], quiet: true,
    look: [[2.3, -36.2, 7], [2.3, -36.2, 6.95], [2.28, -36.2, 6.85], [2.2, -36.2, 6.6], [2.1, -36.2, 6.2], [1.9, -36.2, 5.7], [1.7, -36.2, 5.2], [1.5, -36.2, 4.7], [1.3, -36.2, 4.2], [1.1, -36, 3.7], [.9, -36, 3.2], [.7, -36, 2.8], [.5, -36, 2.4], [.3, -36, 2.1], [0, -36, 1.9]], fov: [40, 46, 52, 56, 59, 61, 63, 64, 65, 66, 66, 66, 66, 66, 66] },
  { id: 'morning', name: 'First morning', place: 'plaza_morning', set: 'morning', air: 'morning', link: 'turn', nodes: [8, 8, ...run(7, 1)], ahead: [0, 14, 1.6] },
  { id: 'classroom', name: 'Classroom', place: 'classroom', set: 'classroom', air: 'room', link: 'door', nodes: run(1, 10),
    look: [[-2.2, 1.6, 1.0], [-3.2, 1.2, 1.1], [-2.8, 2.2, 1.1], [-2, 3.3, 1.4], [-1.2, 3.36, 1.55], [-.7, 3.36, 1.62], [-.5, 3.36, 1.62], [-2.4, -5.1, 1.7], [-1.6, -5.1, 1.5], [-1.2, -4.2, 1.15]], fov: [70, 70, 68, 64, 60, 58, 56, 62, 60, 58], diary: true },
  { id: 'falgun', name: 'Falgun', place: 'plaza_falgun', set: 'falgun', air: 'falgun', link: 'door', nodes: run(1, 7), ahead: [0, -36, 1.6] },
  { id: 'boishakh', name: 'Boishakh', place: 'plaza_boishakh', set: 'boishakh', air: 'boishakh', link: 'turn', nodes: run(7, 14), ahead: [0, -36, 1.6] },
  { id: 'rain', name: 'Rain', place: 'plaza_rain', set: 'rain', air: 'rain', link: 'turn', nodes: run(14, 21), ahead: [0, -44, 1.6] },
  { id: 'canteen', name: 'Canteen', place: 'canteen', set: 'canteen', air: 'canteen', link: 'door', nodes: 'all' },
  { id: 'gallery', name: 'Gallery', place: 'gallery', set: 'gallery', air: 'room', link: 'door', nodes: 'all' },
  { id: 'fair', name: 'Club fair', place: 'plaza', set: 'fair', air: 'fair', link: 'door', nodes: run(21, 14), ahead: [0, 14, 2.4] },
  { id: 'company', name: 'Company fair', place: 'plaza_company', set: 'company', air: 'company', link: 'turn', nodes: run(14, 8), ahead: [0, 14, 2.2] },
  { id: 'audi', name: 'AUDI 801', place: 'audi', set: 'audi', air: 'audi', link: 'door', nodes: 'all' },
  { id: 'hallway', name: 'Hallway', place: 'corridor', set: 'hallway', air: 'hallway', link: 'door', nodes: run(1, 16), ahead: [0, 40, 1.6] },
  { id: 'bridge', name: 'Bridge', place: 'bridge', set: 'bridge', air: 'company', link: 'door', nodes: run(1, 13), ahead: [0, 30, 1.6] },
  { id: 'evening', name: 'Last evening', place: 'plaza_evening', set: 'evening', air: 'evening', link: 'door', nodes: run(14, 1), ahead: [0, 6, 1.5] },
];
// Particular pictures for particular frames. Everything else comes from the place's set in pictures.js.
export const HANG = { plaza: { PHOTO_67: 'banner' } };
// Used until pictures.js is there.
export const POOL = [61, 81, 70, 16, 22, 19, 28, 58, 23, 45, 21, 20, 55, 57, 44, 26, 79, 17, 73, 52, 29, 27, 46, 35, 65, 62, 63, 71, 66, 68, 34, 67, 74, 41, 40, 30, 37, 53, 15, 39, 72, 59, 60, 24, 25, 47, 49, 31, 48, 51, 50];
