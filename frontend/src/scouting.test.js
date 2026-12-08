import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import{programSeries,historicalComparison,personnel,leaders}from'./scouting.js';
const data=JSON.parse(fs.readFileSync(new URL('../../data/scouting.json',import.meta.url))),v3=JSON.parse(fs.readFileSync(new URL('../../data/intelligence.json',import.meta.url)));
data.teams=Object.fromEntries(data.identities.map(p=>[p.id,p]));
const profiles=v3.profiles;
test('five completed seasons and partial current season remain separate',()=>{
 const series=programSeries(data,'csu',profiles);assert.equal(series.length,6);assert.deepEqual(series.map(s=>s.complete),[true,true,true,true,true,false]);assert.deepEqual(series.map(s=>s.year),[2022,2023,2024,2025,2026,2027]);
 const comparison=historicalComparison(series,'win_pct');assert.equal(comparison.n,5);assert.equal(comparison.current,60);assert.equal(comparison.mean,series.slice(0,5).reduce((s,p)=>s+p.metrics.win_pct,0)/5);
});
test('missing and rejected historical metrics are omitted rather than plotted as zero',()=>{
 const csu=programSeries(data,'csu',profiles),margin=historicalComparison(csu,'scoring_margin');assert.equal(csu[3].metrics.scoring_margin,null);assert.equal(margin.n,4);
 const gcu=programSeries(data,'gcu',profiles);assert.equal(gcu[0].status,'Unavailable');assert.equal(gcu[1].status,'Unavailable');assert.equal(historicalComparison(gcu,'win_pct').n,3);
 assert.equal(historicalComparison([{complete:true,metrics:{m:0}},{complete:true,metrics:{m:null}},{complete:false,metrics:{m:2}}],'m').delta,2);
});
test('roster profiles join only accepted statistical identities',()=>{
 const p=profiles.find(p=>p.id==='csu'),rows=personnel(p,data.teams.csu);assert.equal(rows.filter(p=>p.stats).length,p.players.length);assert.ok(rows.some(p=>p.stats===null));assert.equal(personnel(null,data.teams.providence).filter(p=>p.stats).length,0);
 assert.equal(personnel(p,null).filter(p=>p.stats).length,p.players.length);
 const report=leaders(rows);assert.equal(report[0].player.name,'Carey Booth');assert.equal(report[1].player.name,'Jase Butler');assert.equal(report[2].player.name,'Carey Booth');
});
test('tiny samples never displace qualified observed personnel leaders',()=>{
 const rows=[{id:'qualified',stats:{games:10,minutes:100,points:100,assists:30,reb:40}},{id:'tiny',stats:{games:1,minutes:1,points:200,assists:100,reb:100}}];assert.ok(leaders(rows).every(l=>l.player.id==='qualified'));assert.ok(leaders([{id:'unknown',stats:null}]).every(l=>l.player===undefined));
});
test('historical inspection leaves current model inputs and counts immutable',()=>{
 const before=JSON.stringify({data,profiles});for(const id of Object.keys(data.teams)){const s=programSeries(data,id,profiles);historicalComparison(s,'off_efficiency');personnel(profiles.find(p=>p.id===id),data.teams[id]);}assert.equal(JSON.stringify({data,profiles}),before);
});
