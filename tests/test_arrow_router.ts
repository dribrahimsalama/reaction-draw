// SPDX-License-Identifier: Apache-2.0
// Modified by Codex for Ibrahim Salama, 2026-12-07: pure router contract tests.
import {strict as a} from 'node:assert';
import * as R from '../skills/reaction-draw/scripts/octet/arrow_router';
let count=0;const test=(name:string,f:()=>void)=>{f();count++;console.log(`ok ${name}`);};
test('cubic endpoints are exact anchors',()=>{const c=R.controls([2,3],[60,3],.4,1);a.deepEqual(R.at(c,0),[2,3]);a.deepEqual(R.at(c,1),[60,3]);});
test('symmetric curve reaches requested height',()=>{const c=R.controls([0,0],[100,0],.4,1);a.equal(R.at(c,.5)[1],40);});
test('sides are mirror images',()=>{const c=R.controls([0,0],[100,0],.35,1),d=R.controls([0,0],[100,0],.35,-1);a.equal(R.at(c,.3)[1],-R.at(d,.3)[1]);});
test('target edge uses measured rectangular label',()=>a.deepEqual(R.edge([0,0],[-5,-10,5,10],0,2),[7,0]));
test('fishhook respects chord and bond minima',()=>{a.equal(R.headLength(100,58,900),30);a.equal(R.headLength(10,58,900),26.1);});
test('nine export pixels even on wide page',()=>a.equal(R.headLength(10,10,1800),18));
test('no candidate below minimum chord',()=>a.throws(()=>R.route([[0,0]],[{point:[30,0]}],58,900,()=>0),/spacing/));
test('candidate ties have stable side and curvature',()=>{const r=R.route([[0,0]],[{point:[100,0]}],58,900,()=>0);a.equal(r.side,1);a.equal(r.height,.35);});
test('obstacles change chosen side',()=>{const r=R.route([[0,0]],[{point:[100,0]}],58,900,c=>R.at(c,.5)[1]>0?100:0);a.equal(r.side,-1);a.equal(r.needsSpace,false);});
test('all collisions explicitly request spacing',()=>a.equal(R.route([[0,0]],[{point:[100,0]}],58,900,()=>100).needsSpace,true));
test('pure routing byte determinism',()=>{const f=()=>JSON.stringify(R.route([[0,0]],[{point:[100,0]}],58,900,c=>Math.abs(R.at(c,.5)[1]-40)));a.equal(f(),f());});
test('seats align reactive heights and whole box gap',()=>{const s=R.speciesSeats([[0,-20,50,20],[0,-10,30,30]],[[25,5],[0,10]],58,100);a.deepEqual(s,[[0,-5],[150,-10]]);});
test('plus fits whole boxes at common height',()=>{a.deepEqual(R.plusSeat([0,-10,50,10],[70,-5,100,20],10,58),[60,2.5]);a.throws(()=>R.plusSeat([0,0,50,10],[55,0,80,10],10,58));});
test('arrival tangent points towards target symbol',()=>{const c=R.controls([0,0],[100,0],.4,1,[0,1]);a.equal(c.c2[0],100);a.ok(c.c2[1]<0);});
console.log(`${count}/${count} router tests pass`);
