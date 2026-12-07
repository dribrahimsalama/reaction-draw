// Modified by Codex for Ibrahim Salama, 2026-12-06: opt-in teaching arrow styles.
// Source-level adapter extensions; Octet Draw itself remains unmodified.
import {arrowShapes as nativeArrowShapes, arrowPath as nativeArrowPath, headOfLength, headSize, headsOf} from 'octet-src/render.ts';
export const arrowPath = (a: any, k: number) => nativeArrowPath(a.curve ? {...a, kind: 'curve'} : a, k);
const electron = (a: any) => a.kind === 'fishhook' || a.kind === 'curved' || (a.kind === 'curve' && a.curve && a.end && a.end !== 'none');
export function electronAppearance(a: any, f: any) {
  if (!electron(a)) return a;
  if (a.curve && f.electronArrowStyle?.electron_arrow_router) return {...a, colour: f.electronArrowStyle.electron_arrow_color ?? a.colour};
  const scale = f.electronArrowStyle?.electron_arrow_head_scale ?? 1;
  const color = f.electronArrowStyle?.electron_arrow_color;
  const width = f.electronArrowStyle?.electron_arrow_line_width_pt;
  const basePt = f.line / ((4/3)*f.k);
  if (width !== undefined) return {...a, width, headSize: headOfLength(8 * scale * basePt / width), ...(color ? {colour: color} : {})};
  return scale === 1 && !color ? a : {...a, ...(scale !== 1 ? {headSize: headOfLength(8 * scale)} : {}), ...(color ? {colour: color} : {})};
}
export function arrowShapes(a: any, f: any, k: number): number[][][] {
  const styled = electronAppearance(a, f);
  if (electron(a) && styled.width !== undefined) f = {...f, line: styled.width * (4/3)*f.k};
  const shapes = nativeArrowShapes(styled.curve ? {...styled, kind: 'curve'} : styled, f, k);
  if (!electron(a) || !f.electronArrowStyle?.electron_arrow_continuous) return shapes;
  // No label mask exists in v1.1.0. Use one joined shaft instead of separate
  // quadrilaterals; endpoint clearance and routing constraints remain intact.
  let pts = arrowPath(styled, k) as number[][];
  const {start, end} = headsOf(styled), hs = headSize(styled);
  const factor = styled.bend ? 1 : Math.min(1, 2*Math.hypot(styled.to[0]-styled.from[0], styled.to[1]-styled.from[1])*k/3/(hs.length*f.line || 1));
  const trim = (points: number[][], length: number) => {
    const p = points.map(q=>[...q]);
    while (length > 0 && p.length>1) {
      const q=p[p.length-1], r=p[p.length-2], d=Math.hypot(q[0]-r[0],q[1]-r[1]);
      if(d>length){p[p.length-1]=q.map((v,j)=>v+(r[j]-v)*length/d);break;}
      length-=d;p.pop();
    }
    return p;
  };
  const notch=hs.centre*f.line*(styled.scale ?? 1)*factor;
  if(end==='full')pts=trim(pts,notch);
  if(start==='full')pts=trim(pts.reverse(),notch).reverse();
  const unit = (p: number[]) => {const n = Math.hypot(...p) || 1; return p.map(v => v / n);};
  const normals = pts.slice(1).map((q, i) => {const u = unit([q[0]-pts[i][0], q[1]-pts[i][1]]); return [-u[1], u[0]];});
  const hw = f.line * (styled.scale ?? 1) / 2;
  const offsets = pts.map((p, i) => {
    const n = normals[Math.min(i, normals.length-1)], prev = normals[Math.max(0,i-1)];
    const m = unit([n[0]+prev[0], n[1]+prev[1]]), d = Math.max(.25, m[0]*n[0]+m[1]*n[1]);
    return m.map(v => v*hw/d);
  });
  const side = (sign: number) => pts.map((p,i) => p.map((v,j) => v+sign*offsets[i][j]));
  // Native solid heads are the final polygons; retain their exact geometry.
  if (styled.head && styled.head !== 'solid') return shapes;
  const count = (start === 'none' ? 0 : 1) + (end === 'none' ? 0 : 1);
  const shaft=[...side(1), ...side(-1).reverse()], heads=count ? shapes.slice(-count) : [];
  // The native direction reader selects the first polygon containing the tip.
  // On a tight cubic a sampled shaft corner can also approach the tip: expose the actual head first.
  return f.electronArrowStyle?.electron_arrow_router ? [...heads,shaft] : [shaft,...heads];
}
