// The walk, from the first step to the last. Each part is a stretch of standing points in one place.
// link: how a part begins. 'turn' = the same spot in another season, 'door' = another place.
// look (optional) = where the eye rests at each point, in the set's Blender coordinates; otherwise it looks ahead and glances at pictures.
const run = (a, b) => Array.from({ length: Math.abs(b - a) + 1 }, (_, i) => a + Math.sign(b - a) * i);
// The trial: one real place, three hours of it. Morning, then the day goes by, then a door opens on the last evening.
const HOURS = {
  morning: { tint: [.86, .94, 1.04], low: [.96, .93, .90], high: [.50, .68, .92], much: .55 },
  gold: { tint: [1.10, .93, .74], low: [1.28, .92, .62], high: [.52, .66, .90], much: .85 },
  twilight: { tint: [.92, .66, .70], low: [1.55, .86, .56], high: [.50, .42, .78], much: .95 },
};
export const PARTS = [
  { id: 'morning', name: 'Morning', place: 'plaza', set: 'fair', air: 'fair', nodes: run(21, 15), ahead: [0, 14, 2.4], hour: HOURS.morning, pace: 2.2 },
  { id: 'day', name: 'Afternoon', place: 'plaza', set: 'fair', air: 'fair', link: 'turn', nodes: run(15, 9), ahead: [0, 14, 2.4], hour: HOURS.gold, pace: 2.6 },
  { id: 'evening', name: 'Last evening', place: 'plaza', set: 'fair', air: 'evening', link: 'door', nodes: [...run(8, 1), 1], look: [...run(8, 1).map(() => [0, 14, 2.4]), [-9.5, 14, 10.5]], tie: [-.6, .96, -.3], hour: HOURS.twilight, pace: .95 },
];
// Particular pictures for particular frames. Everything else comes from the place's set in pictures.js.
export const HANG = { plaza: { PHOTO_67: 'banner' } };
// Used until pictures.js is there.
export const POOL = [61, 81, 70, 16, 22, 19, 28, 58, 23, 45, 21, 20, 55, 57, 44, 26, 79, 17, 73, 52, 29, 27, 46, 35, 65, 62, 63, 71, 66, 68, 34, 67, 74, 41, 40, 30, 37, 53, 15, 39, 72, 59, 60, 24, 25, 47, 49, 31, 48, 51, 50];
