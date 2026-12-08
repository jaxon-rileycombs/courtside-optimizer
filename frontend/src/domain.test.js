import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {ATTRS,coefficient,assess,matchupWeights,additions} from './domain.js';
const cases=JSON.parse(fs.readFileSync(new URL('../../overhaul_results.json',import.meta.url))).scenarios;
const samples=JSON.parse(fs.readFileSync(new URL('../../data/matchups.json',import.meta.url)));
test('JS matchup coefficients reproduce every saved Python policy',()=>{
 for(const b of Object.values(cases)){
  const sample=samples.find(s=>s.id===b.inputs.context.opponent_id),w=matchupWeights(sample,samples);
  for(const a of ATTRS)assert.ok(Math.abs(w[a]-b.inputs.config.weights[a])<1e-10);
 }
});
test('JS preference decomposition reconciles actual backend raw objectives',()=>{
 for(const b of Object.values(cases).filter(b=>b.result.status==='OPTIMAL')){
  const raw=b.inputs.players.reduce((v,p)=>v+b.result.minutes[p.id]*coefficient(p,b.inputs.config),0);
  assert.ok(Math.abs(raw-b.result.raw_score_minutes)<1e-7);
 }
});
test('manual proposal catches cardinality and next-stint exclusion conflicts',()=>{
 const b=cases.Baseline,q=b.result.lineups[0];
 assert.equal(assess(b.inputs,q).feasible,true);
 assert.equal(assess(b.inputs,q.slice(0,4)).feasible,false);
 const altered=structuredClone(b.inputs);altered.config.next_exclusions=[q[0]];
 assert.equal(assess(altered,q).feasible,false);
});
test('timeline entry accounting matches independently audited Python result',()=>{
 for(const b of Object.values(cases).filter(b=>b.result.status==='OPTIMAL')){
  const entries=b.result.lineups.reduce((sum,q,t)=>{const a=additions(b.result.lineups,t,b.inputs.players);return sum+(a.initial?0:a.enter.length)},0);
  assert.equal(entries,b.result.entrants);
 }
});
const v3=JSON.parse(fs.readFileSync(new URL('../../v3_results.json',import.meta.url)));
test('V3 server-provided policies and every actual raw result reconcile in the browser',()=>{
 for(const b of Object.values(v3.records)){
  const supplied={season_weights:b.inputs.config.weights},w=matchupWeights(supplied,[]);
  assert.deepEqual(w,b.inputs.config.weights);w.shooting+=1;assert.notEqual(w.shooting,supplied.season_weights.shooting);
  const raw=b.inputs.players.reduce((sum,p)=>sum+b.result.minutes[p.id]*coefficient(p,b.inputs.config),0);
  assert.ok(Math.abs(raw-b.result.raw_score_minutes)<1e-7);
 }
});
