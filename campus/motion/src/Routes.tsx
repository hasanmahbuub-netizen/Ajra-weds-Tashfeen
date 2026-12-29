// Two ways through the campus, drawn over it from straight above. They nearly touch twice, and end on the same step.
import React from 'react'; import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion'; import { evolvePath, getPointAtLength, getLength } from './path'; import { at, io, mix } from './kit';
const K = 1600 / (36 / 30 * 185), X = (x: number) => 800 + (x - 2) * K, Y = (y: number) => 560 - y * K;
const line = (p: number[][]) => { const q = p.map(([x, y]) => [X(x), Y(y)]); let d = `M${q[0][0]} ${q[0][1]}`; for (let i = 0; i < q.length - 1; i++) { const a = q[Math.max(0, i - 1)], b = q[i], c = q[i + 1], e = q[Math.min(q.length - 1, i + 2)], s = 5.2; d += `C${b[0] + (c[0] - a[0]) / s} ${b[1] + (c[1] - a[1]) / s} ${c[0] - (e[0] - b[0]) / s} ${c[1] - (e[1] - b[1]) / s} ${c[0]} ${c[1]}`; } return d; };
const HERS = line([[-107, 0], [-88, 0], [-66, 6], [-52, 15], [-30, 15.5], [-6, 15], [10, 14.5], [16, 5], [22, -4], [34, -5], [46, 0], [56, 3.9]]);
const HIS = line([[12, -62], [8, -44], [-4, -30], [-10, -16], [2, -14.5], [15, -13], [18.7, -3], [18.7, 9], [26, 14], [40, 13], [49, 8], [56, 3.1]]);
export const Routes: React.FC = () => {
  const f = useCurrentFrame(), { durationInFrames: N } = useVideoConfig(), a = at(f, 6, N - 26), b = at(f, 14, N - 22), z = mix(1, 1.0, 0), end = at(f, N - 40, N), k = mix(1.02, 2.7, Math.pow(end, 2.2)), cx = X(56.5), cy = Y(3.5), near = at(f, N - 25, N - 10);
  const L = [[HERS, a, '#ff5a52'], [HIS, b, '#ffd27a']] as const;
  return <AbsoluteFill style={{ background: '#0d0b12' }}><div style={{ position: 'absolute', inset: 0, transformOrigin: `${mix(800, cx, Math.min(1, end * 1.4))}px ${mix(560, cy, Math.min(1, end * 1.4))}px`, transform: `scale(${k * z})` }}>
    <Img src={staticFile('plan.jpg')} style={{ width: 1600, height: 1120 }} />
    <svg width={1600} height={1120} style={{ position: 'absolute', inset: 0, overflow: 'visible' }} fill="none" strokeLinecap="round">
      <defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" /></filter></defs>
      {L.map(([d, t, c]) => { const e = evolvePath(t, d), p = getPointAtLength(d, getLength(d) * t); return <g key={c}><path d={d} stroke={c} strokeWidth={13} opacity={.55} filter="url(#g)" {...e} /><path d={d} stroke="#fff6e6" strokeWidth={5.5} {...e} /><path d={d} stroke={c} strokeWidth={3} {...e} />{t > 0 && <><circle cx={p.x} cy={p.y} r={26} fill={c} opacity={.5} filter="url(#g)" /><circle cx={p.x} cy={p.y} r={9} fill="#fff" /><circle cx={p.x} cy={p.y} r={5.5} fill={c} /></>}</g>; })}
      {[0, 7, 14].map((d) => { const r = at(f, N - 24 + d, N + d, (x) => 1 - Math.pow(1 - x, 3)); return <circle key={d} cx={cx} cy={cy} r={r * 150} stroke="#fff1cf" strokeWidth={3 * (1 - r)} opacity={(1 - r) * near} />; })}
    </svg></div></AbsoluteFill>;
};
// an upright phone: the campus is long, so it stands up
export const RoutesTall: React.FC = () => <AbsoluteFill style={{ background: '#0d0b12' }}><div style={{ position: 'absolute', left: 450 - 800, top: 975 - 560, width: 1600, height: 1120, transform: 'rotate(90deg) scale(1.22)' }}><Routes /></div></AbsoluteFill>;
