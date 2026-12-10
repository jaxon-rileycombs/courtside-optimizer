import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {fourFactors,factorEdge,scoutingFive,priorityConfig,threats} from './basketball.js';
const data=JSON.parse(fs.readFileSync(new URL('../../data/intelligence.json',import.meta.url)));
const teams=JSON.parse(fs.readFileSync(new URL('../../data/scouting.json',import.meta.url))).identities;
test('Four Factors reconcile every frozen offensive and defensive count without changing V3 data',()=>{
 const before=JSON.stringify(data);
 for(const p of data.profiles)for(const defense of [false,true]){
  const t=defense?p.opponents:p.team,o=defense?p.team:p.opponents,r=fourFactors(p,defense);
  assert.equal(r.efg,100*(t.fgm+.5*t.three_pm)/t.fga);
  assert.equal(r.tov,100*t.turnovers/(t.fga+.44*t.fta+t.turnovers));
  assert.equal(r.orb,100*t.orb/(t.orb+o.drb));assert.equal(r.ft,100*t.ftm/t.fga);
 }
 assert.equal(JSON.stringify(data),before);assert.equal(fourFactors(null),null);
 const z=Object.fromEntries(Object.keys(data.profiles[0].team).map(k=>[k,0]));
 assert.deepEqual(fourFactors({team:z,opponents:z}),{efg:null,tov:null,orb:null,ft:null});
 assert.equal(factorEdge(60,50,1),'Colorado');assert.equal(factorEdge(60,50,1,true),'Opponent');
 assert.equal(factorEdge(10,20,-1),'Colorado');assert.equal(factorEdge(10,20,-1,true),'Opponent');
 assert.equal(factorEdge(null,20,-1),'Unavailable');assert.equal(factorEdge(20,20,1),'Even');
});
test('opponent switching selects accepted minutes leaders and never fabricates starters',()=>{
 for(const p of data.profiles){const team=teams.find(t=>t.id===p.id),five=scoutingFive(p,team);
  assert.equal(five.players.length,5);assert.match(five.label,/Estimated/);
  assert.deepEqual(five.players.map(p=>p.stats.minutes),p.players.filter(p=>p.minutes>0).sort((a,b)=>b.minutes-a.minutes).slice(0,5).map(p=>p.minutes));
  assert.ok(five.players.every(q=>p.players.some(s=>s.id===q.stats.id)));
  for(const t of threats(five.players))if(t.player)assert.ok(t.player.stats.minutes>=60);
 }
 assert.equal(scoutingFive(null,teams.find(t=>t.id==='providence')).players.length,0);
 assert.equal(scoutingFive(null,null).label,'Starting five unavailable');
});
test('coaching proposals preserve pending restrictions, history, caps and unrelated settings',()=>{
 const c={stints:3,continuity:1.5,locks:['a'],next_exclusions:['b'],weights:{shooting:1,creation:1,security:2,perimeter:1,interior:1,rebounding:1}},before=JSON.stringify(c);
 const n=priorityConfig(c,'shooting',{});assert.equal(n.weights.shooting,3);assert.equal(n.weights.creation,2);
 assert.equal(n.stints,3);assert.deepEqual(n.locks,['a']);assert.deepEqual(n.next_exclusions,['b']);assert.equal(n.continuity,1.5);
 const k=priorityConfig(c,'continuity',{});assert.deepEqual(k.weights,c.weights);assert.equal(k.continuity,8);
 const match={...c.weights,perimeter:1.2};assert.deepEqual(priorityConfig(c,'matchup',match).weights,match);
 assert.equal(JSON.stringify(c),before);assert.throws(()=>priorityConfig(c,'bad',{}));
});
