import {personnel} from './scouting.js';
import {ATTRS} from './domain.js';

const rate=(a,b)=>Number.isFinite(a)&&Number.isFinite(b)&&b>0?100*a/b:null;
// Display-only calculations. Never replace the frozen V3 .475 paired-possession policy.
export function fourFactors(profile,defense=false){
 if(!profile)return null;
 const t=defense?profile.opponents:profile.team,o=defense?profile.team:profile.opponents;
 return {efg:rate(t.fgm+.5*t.three_pm,t.fga),tov:rate(t.turnovers,t.fga+.44*t.fta+t.turnovers),orb:rate(t.orb,t.orb+o.drb),ft:rate(t.ftm,t.fga)};
}
export const FACTORS=[
 ['efg','Shooting efficiency','100 × (FGM + 0.5 × 3PM) / FGA',1],
 ['tov','Turnover percentage','100 × TO / (FGA + 0.44 × FTA + TO)',-1],
 ['orb','Offensive rebound percentage','100 × ORB / (ORB + opposing DRB)',1],
 ['ft','Free-throw production','100 × FTM / FGA',1]
];
export function factorEdge(a,b,direction,defense=false){
 if(!Number.isFinite(a)||!Number.isFinite(b))return 'Unavailable';
 if(Math.abs(a-b)<.05)return 'Even';
 return (a-b)*direction*(defense?-1:1)>0?'Colorado':'Opponent';
}
export function scoutingFive(profile,identity){
 const rows=personnel(profile,identity);
 const accepted=rows.filter(p=>p.stats&&p.stats.games>0&&p.stats.minutes>0)
  .sort((a,b)=>b.stats.minutes-a.stats.minutes||a.id.localeCompare(b.id));
 return {players:accepted.slice(0,5),label:accepted.length>=5?'Estimated five · season-minute leaders':'Starting five unavailable',
  method:'Five highest total minutes among accepted season statistical identities; ties use stable identity order. No starts data is available in this snapshot. This is an estimate, not a confirmed lineup or availability report.'};
}
export function threats(rows){
 const eligible=rows.filter(p=>p.stats?.minutes>=60&&p.stats.games>0);
 return [['Scoring','points','PPG'],['Shooting','three_pm','3PM / game'],['Creation','assists','AST / game'],['Rebounding','reb','REB / game']].map(([label,key,unit])=>({label,key,unit,player:eligible.slice().sort((a,b)=>b.stats[key]/b.stats.games-a.stats[key]/a.stats.games||b.stats.minutes-a.stats.minutes||a.id.localeCompare(b.id))[0]}));
}
export const COACHING_PRIORITIES=[
 {id:'matchup',name:'Documented matchup response',purpose:'Use the existing frozen team-tendency response.',detail:'Sets the six weights to the documented matchup policy; all other inputs stay as proposed.'},
 {id:'balanced',name:'Balanced ratings',values:[1,1,1,1,1,1],purpose:'Give all six rating categories equal weight.'},
 {id:'perimeter',name:'Protect the perimeter',values:[1,1,1,3,1,1],purpose:'Emphasize perimeter-defense scouting.',limit:'Neutral defensive ratings do not distinguish individual defenders.'},
 {id:'glass',name:'Control the glass',values:[1,1,1,1,1,3],purpose:'Prioritize the existing rebounding ratings.'},
 {id:'possession',name:'Protect possession',values:[1,2,3,1,1,1],purpose:'Prioritize ball security and creation.'},
 {id:'shooting',name:'Shooting and creation',values:[3,2,1,1,1,1],purpose:'Prioritize shooting and creation ratings.'},
 {id:'continuity',name:'Maintain lineup continuity',penalty:8,purpose:'Increase the cost per entering player.',detail:'Sets entry penalty to 8 preference score-minutes per entry; weights and restrictions stay as proposed.'}
];
export function priorityConfig(config,id,matchup){
 const choice=COACHING_PRIORITIES.find(p=>p.id===id);if(!choice)throw new Error('Unknown coaching priority');
 const next={...config,weights:{...config.weights}};
 if(choice.values)next.weights=Object.fromEntries(ATTRS.map((a,i)=>[a,choice.values[i]]));
 if(id==='matchup')next.weights={...matchup};
 if(choice.penalty!=null)next.continuity=choice.penalty;
 return next;
}
