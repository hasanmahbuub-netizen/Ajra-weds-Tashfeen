// measuring a line, by the browser itself
const memo = new Map<string, SVGPathElement>(); const el = (d: string) => { let p = memo.get(d); if (!p) { p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('d', d); memo.set(d, p); } return p; };
export const getLength = (d: string) => el(d).getTotalLength(), getPointAtLength = (d: string, l: number) => el(d).getPointAtLength(l);
export const evolvePath = (t: number, d: string) => { const l = getLength(d); return { strokeDasharray: `${l} ${l}`, strokeDashoffset: l * (1 - t) }; };
