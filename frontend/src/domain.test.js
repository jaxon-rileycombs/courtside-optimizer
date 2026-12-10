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

test('availability presentation matches foul-out and exclusion eligibility without changing coach flags',async()=>{const {playerAvailability}=await import('./domain.js');const p={id:'p',available:1,fouls:5},c={exclusions:[]};assert.equal(playerAvailability(p,c),'Fouled out');assert.equal(p.available,1);assert.equal(playerAvailability({...p,fouls:4},c),'Available');assert.equal(playerAvailability({...p,fouls:4,available:0},c),'Unavailable');assert.equal(playerAvailability({...p,fouls:4},{exclusions:['p']}),'Excluded')});

test('roster expansion preserves actual history pending caps ratings and restrictions',async()=>{const {changeRosterPool}=await import('./domain.js');const i={players:[{id:'p',name:'Player',minutes_played:2,prior_run:1,minutes_cap:18,fouls:4,available:0,shooting:9}],config:{stints:19,locks:['p'],exclusions:[],next_exclusions:['p'],weights:{shooting:2}},context:{game_elapsed:2}};const before=JSON.stringify(i),r=changeRosterPool(i,[{id:'p',name:'Player',minutes_played:0,prior_run:0,minutes_cap:32,fouls:0,available:1,shooting:5},{id:'q',name:'New player',minutes_played:0,prior_run:0}],'CU official statistics',true);assert.deepEqual(r.players[0],i.players[0]);assert.equal(r.players[1].minutes_played,0);assert.equal(r.context.game_elapsed,2);assert.equal(r.config.stints,19);assert.deepEqual(r.config,i.config);assert.equal(JSON.stringify(i),before)});
test('roster reduction cannot discard recorded players or proposed locks',async()=>{const {changeRosterPool}=await import('./domain.js');const i={players:[{id:'p',name:'Played',minutes_played:2,prior_run:1},{id:'q',name:'Unused',minutes_played:0,prior_run:0}],config:{locks:[],exclusions:['q'],next_exclusions:['q']},context:{game_elapsed:2}};assert.throws(()=>changeRosterPool(i,[i.players[1]],'CU',false),/recorded play/);const kept=changeRosterPool(i,[i.players[0]],'CU',false);assert.deepEqual(kept.config.exclusions,[]);assert.equal(kept.players[0].minutes_played,2);i.config.locks=['q'];assert.throws(()=>changeRosterPool(i,[i.players[0]],'CU',false),/lock/)});
