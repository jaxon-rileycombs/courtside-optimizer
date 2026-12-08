export const HISTORY_METRICS=[
 ['win_pct','Win percentage','%',true],['scoring_margin','Scoring margin','points / game',false],
 ['off_efficiency','Offensive efficiency','points / 100 estimated possessions',false],
 ['def_efficiency','Defensive efficiency','points allowed / 100 estimated possessions',false],
 ['three_share','Three-point attempt share','%',true],['efg','Effective field-goal percentage','%',true],
 ['orb_pct','Offensive rebound rate','%',true],['drb_pct','Defensive rebound rate','%',true],
 ['turnover_pct','Turnover rate','% of estimated possessions',true],['forced_turnover_pct','Forced turnover rate','% of estimated possessions',true],
 ['pace','Pace','estimated possessions / 40 minutes',false]
];
export function programSeries(scouting,teamId,profiles){
 const result=Array.from({length:5},(_,i)=>{const year=2022+i,found=scouting?.history.find(r=>r.team_id===teamId&&r.year===year);return found?{...found,complete:true}:{year,season:`${year-1}–${String(year).slice(-2)}`,complete:true,status:'Unavailable',metrics:{},missing_reason:scouting?.gaps.find(g=>g.team_id===teamId&&g.year===year)?.reason||'No verified archive',sources:[]}});
 const p=profiles?.find(p=>p.id===teamId),record=scouting?.teams?.[teamId]?.record;
 result.push(p?{year:2027,season:'2026–27',complete:false,status:'Partial current season',games:p.team.games,wins:p.wins,losses:p.losses,through:p.through,metrics:{...p.metrics,win_pct:100*p.wins/p.team.games,scoring_margin:(p.team.points-p.opponents.points)/p.team.games},sources:[p.url],validation:p.validation}:{year:2027,season:'2026–27',complete:false,status:'Current record only · V3 season statistics unavailable',games:record?record.wins+record.losses:null,wins:record?.wins,losses:record?.losses,through:record?.through,metrics:record?{win_pct:100*record.wins/(record.wins+record.losses)}:{},sources:[],missing_reason:'Detailed season counts are not accepted in V3.'});
 return result;
}
export function historicalComparison(series,metric){
 const completed=series.filter(s=>s.complete&&Number.isFinite(s.metrics[metric]));
 const mean=completed.length?completed.reduce((sum,s)=>sum+s.metrics[metric],0)/completed.length:null;
 const current=series.find(s=>!s.complete)?.metrics[metric];
 return {n:completed.length,mean,current:Number.isFinite(current)?current:null,delta:Number.isFinite(current)&&mean!==null?current-mean:null};
}
export function personnel(profile,identity){
 const statistics=new Map((profile?.players||[]).map(p=>[p.id,p]));
 const rows=(identity?.roster||[]).map(p=>({...p,stats:statistics.get(p.stats_id)||null}));
 for(const p of statistics.values())if(!rows.some(r=>r.stats_id===p.id))rows.push({id:'stats:'+p.id,stats_id:p.id,name:p.name,portrait:null,source:profile.url,stats:p,match_method:'Verified V3 statistical identity; no external portrait join'});
 return rows;
}
export function leaders(rows){
 const eligible=rows.filter(p=>p.stats&&p.stats.minutes>=60&&p.stats.games>0);
 return [['Scoring','points','PPG'],['Creation','assists','AST / game'],['Rebounding','reb','REB / game']].map(([label,key,unit])=>({label,unit,player:eligible.slice().sort((a,b)=>b.stats[key]/b.stats.games-a.stats[key]/a.stats.games||b.stats.minutes-a.stats.minutes)[0],key}));
}
