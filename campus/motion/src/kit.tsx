import React from 'react'; import { continueRender, delayRender, Easing, interpolate, staticFile } from 'remotion';
const h = delayRender('fonts');
Promise.all([['Hand', 'hand.woff2'], ['Serif', 'serif.woff2']].map(async ([n, f]) => { const a = new FontFace(n, `url(${staticFile(f)})`); await a.load(); (document.fonts as any).add(a); })).then(() => continueRender(h));
export const out = Easing.bezier(.16, 1, .3, 1), io = Easing.bezier(.65, 0, .2, 1);
/** 0..1 between two frames */
export const at = (f: number, a: number, b: number, e = io) => interpolate(f, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e });
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const photo = (n: number) => staticFile(`p/${String(n).padStart(3, '0')}.jpg`);
/** Letters that arrive one after another from under a line. */
export const Rise: React.FC<{ text: string; f: number; from: number; size: number; color?: string; font?: string; gap?: number }> = ({ text, f, from, size, color = '#23202a', font = 'Serif', gap = 1.6 }) => <div style={{ display: 'flex', fontFamily: font, fontSize: size, lineHeight: 1.08, color, whiteSpace: 'pre' }}>{[...text].map((c, i) => <span key={i} style={{ display: 'inline-block', overflow: 'hidden', padding: '0 .02em .12em' }}><span style={{ display: 'inline-block', transform: `translateY(${(1 - at(f, from + i * gap, from + i * gap + 20, out)) * 115}%)` }}>{c}</span></span>)}</div>;
