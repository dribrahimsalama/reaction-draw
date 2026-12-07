// Modified by Codex for Ibrahim Salama, 2026-12-06: opt-in teaching arrow styles.
// Source-level adapter extensions; Octet Draw itself remains unmodified.
import {arrowShapes as nativeArrowShapes, arrowPath, headOfLength, headSize, headsOf} from 'octet-src/render.ts';
const electron = (a: any) => a.kind === 'fishhook' || a.kind === 'curved';
export function electronAppearance(a: any, f: any) {
  if (!electron(a)) return a;
  const scale = f.electronArrowStyle?.electron_arrow_head_scale ?? 1;
  return scale === 1 ? a : {...a, headSize: headOfLength(8 * scale)};
}
export function arrowShapes(a: any, f: any, k: number): number[][][] {
  return nativeArrowShapes(electronAppearance(a, f), f, k);
}
