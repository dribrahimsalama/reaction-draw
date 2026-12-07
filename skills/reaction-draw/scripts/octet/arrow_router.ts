// SPDX-License-Identifier: Apache-2.0
// Modified by Codex for Ibrahim Salama, 2026-12-07: deterministic cubic electron router.
// Pure geometry. No browser, chemical identities, random state or per-figure cases.
export type Point = [number, number];
export type Box = [number, number, number, number];
export type Cubic = {from: Point; c1: Point; c2: Point; to: Point};
export const distance = (p: Point, q: Point) => Math.hypot(p[0]-q[0],p[1]-q[1]);
export const unit = (p: Point): Point => {const d=Math.hypot(...p)||1;return [p[0]/d,p[1]/d];};
export function at(c: Cubic,t: number): Point {
  const u=1-t; return [0,1].map(k=>u*u*u*c.from[k]+3*u*u*t*c.c1[k]+3*u*t*t*c.c2[k]+t*t*t*c.to[k]) as Point;
}
export function controls(from: Point,to: Point,height: number,side: number,arrival?: Point): Cubic {
  const d=distance(from,to),v=unit([to[0]-from[0],to[1]-from[1]]),n: Point=[-v[1],v[0]];
  const c1: Point=[from[0]+v[0]*d/3+n[0]*side*height*d*4/3,from[1]+v[1]*d/3+n[1]*side*height*d*4/3];
  let c2: Point=[to[0]-v[0]*d/3+n[0]*side*height*d*4/3,to[1]-v[1]*d/3+n[1]*side*height*d*4/3];
  if(arrival){
    const u=unit(arrival);c2=[to[0]-u[0]*d*.6,to[1]-u[1]*d*.6];
    // Preserve the requested maximum normal displacement even with a label-facing end tangent.
    const b=((c2[0]-from[0])*n[0]+(c2[1]-from[1])*n[1])*side;
    const peak=(a:number)=>{
      const A=9*(a-b),B=6*(b-2*a),C=3*a,roots:number[]=[];
      if(Math.abs(A)<1e-10){if(B)roots.push(-C/B);}else{const disc=B*B-4*A*C;if(disc>=0)roots.push((-B+Math.sqrt(disc))/(2*A),(-B-Math.sqrt(disc))/(2*A));}
      return Math.max(0,...roots.filter(t=>t>0&&t<1).map(t=>3*(1-t)*(1-t)*t*a+3*(1-t)*t*t*b));
    };
    let lo=0,hi=3*d;
    for(let i=0;i<24;i++){const mid=(lo+hi)/2;if(peak(mid)<height*d)lo=mid;else hi=mid;}
    c1[0]=from[0]+v[0]*d/3+n[0]*side*(lo+hi)/2;c1[1]=from[1]+v[1]*d/3+n[1]*side*(lo+hi)/2;
  }
  return {from,c1,c2,to};
}
export function edge(center: Point,box: Box|null,angle: number,gap: number): Point {
  const u: Point=[Math.cos(angle),Math.sin(angle)];
  const radius=box?Math.min(Math.abs((u[0]>=0?box[2]-center[0]:box[0]-center[0])/(u[0]||1e-12)),Math.abs((u[1]>=0?box[3]-center[1]:box[1]-center[1])/(u[1]||1e-12))):0;
  return [center[0]+u[0]*(radius+gap),center[1]+u[1]*(radius+gap)];
}
export function headLength(chord: number,bond: number,exportWidth: number): number {
  return Math.max(.3*chord,.45*bond,9*exportWidth/900);
}
export function segmentDistance(p: Point,a: Point,b: Point): number {
  const dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy||1)));
  return distance(p,[a[0]+t*dx,a[1]+t*dy]);
}
export function boxDistance(p: Point,b: Box): number {return Math.hypot(Math.max(b[0]-p[0],0,p[0]-b[2]),Math.max(b[1]-p[1],0,p[1]-b[3]));}
export type Route = {curve: Cubic; head: number; cost: number; chord: number; height: number; side: number; needsSpace: boolean};
export function route(sources: Point[],targets: {point: Point;arrival?: Point}[],bond: number,width: number,cost: (c: Cubic,h: number,side: number)=>number): Route {
  let best: Route|undefined;
  // Stable enumeration is also the tie breaker. No rounded or random sorting.
  for(const from of sources)for(const target of targets)for(const side of [1,-1])for(const height of [.35,.4,.45,.5]){
    const chord=distance(from,target.point);if(chord<.6*bond)continue;
    const curve=controls(from,target.point,height,side,target.arrival),head=headLength(chord,bond,width);
    const value=cost(curve,head,side);const r={curve,head,cost:value,chord,height,side,needsSpace:value>0};
    if(!best||value<best.cost)best=r;
  }
  if(!best)throw new Error('router: minimum 0.6-bond chord cannot be anchored; local spacing must grow');
  return best;
}
export function speciesSeats(boxes: Box[],anchors: Point[],bond: number,gap: number): Point[] {
  let x=0;return boxes.map((b,i)=>{const dx=x-b[0],dy=-anchors[i][1];x=b[2]+dx+gap;return [dx,dy];});
}
export function plusSeat(a: Box,b: Box,width: number,bond: number): Point {
  if(b[0]-a[2]<width)throw new Error('router: insufficient species gap for plus');
  const lo=Math.max(a[1],b[1])-.5*bond,hi=Math.min(a[3],b[3])+.5*bond;
  if(lo>hi)throw new Error('router: no common plus height');
  return [(a[2]+b[0])/2,(lo+hi)/2];
}
