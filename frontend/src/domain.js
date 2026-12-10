export const ATTRS=['shooting','creation','security','perimeter','interior','rebounding'];
export const LABELS={shooting:'Shooting',creation:'Creation',security:'Ball security',perimeter:'Perimeter defense',interior:'Interior defense',rebounding:'Rebounding'};
export const copy=x=>JSON.parse(JSON.stringify(x));
// Full-horizon availability only; workload, rest and role checks remain separate.
export function playerAvailability(p,c){return p.fouls>=5?'Fouled out':!p.available?'Unavailable':c.exclusions.includes(p.id)?'Excluded':'Available';}
export function changeRosterPool(inputs,incoming,roster,includeLimited){
 const ids=new Set(incoming.map(p=>p.id)),prior=new Map(inputs.players.map(p=>[p.id,p]));
 const blocked=inputs.players.filter(p=>!ids.has(p.id)&&(p.minutes_played>0||p.prior_run>0||inputs.config.locks.includes(p.id)));
 if(blocked.length)throw new Error(`Cannot remove ${blocked.map(p=>p.name).join(', ')}: recorded play or a next-stint lock must be retained. Keep this roster and mark players unavailable, or remove a proposed lock first.`);
 const next=copy(inputs);
 next.players=incoming.map(p=>({...p,...(prior.get(p.id)||{})}));
 next.context.roster=roster;next.context.include_limited=includeLimited;
 for(const key of ['locks','exclusions','next_exclusions'])next.config[key]=(next.config[key]||[]).filter(id=>ids.has(id));
 return next;
}
export const coefficient=(p,c)=>ATTRS.reduce((v,a)=>v+p[a]*c.weights[a],0)/Object.values(c.weights).reduce((a,b)=>a+b,0);
export function assess(inputs,q){
 const c=inputs.config,rows=inputs.players.filter(p=>q.includes(p.id));
 const rules=[['Five players',new Set(q).size===5&&q.length===5,`${new Set(q).size}/5`],['Handler',rows.reduce((v,p)=>v+p.handler,0)>=1,`${rows.reduce((v,p)=>v+p.handler,0)}/1`],['Interior',rows.reduce((v,p)=>v+p.big,0)>=1,`${rows.reduce((v,p)=>v+p.big,0)}/1`],['Shooters',rows.filter(p=>p.shooting>=7).length>=c.min_shooters,`${rows.filter(p=>p.shooting>=7).length}/${c.min_shooters}`],['Eligibility',rows.every(p=>p.available&&p.fouls<5&&!c.exclusions.includes(p.id)),'Available'],['Minutes',rows.every(p=>p.minutes_cap-p.minutes_played>=2),'2 min'],['Run / rest',rows.every(p=>p.prior_run<c.max_run&&(p.prior_run>0||p.prior_rest>=c.min_rest)),`${c.max_run}/${c.min_rest}`],['Restrictions',c.locks.every(i=>q.includes(i))&&!(c.next_exclusions||[]).some(i=>q.includes(i)),'Next stint']];
 const prev=inputs.players.filter(p=>p.prior_run>0).map(p=>p.id),entries=prev.length?q.filter(i=>!prev.includes(i)).length:0;
 const raw=2*rows.reduce((v,p)=>v+coefficient(p,c),0);
 return {rules,feasible:rules.every(r=>r[1]),raw,entries,penalized:raw-c.continuity*entries};
}
export function matchupWeights(sample,all){
 if(sample.season_weights)return copy(sample.season_weights);
 const metric=s=>({security:s.opponent_stats.steals*200/s.opponent_stats.minutes,perimeter:s.opponent_stats.three_pa/s.opponent_stats.fga,rebounding:s.opponent_stats.orb/(s.opponent_stats.orb+s.cu.drb)});
 const own=metric(sample),peers=all.filter(p=>p.id!==sample.id).map(metric),w=Object.fromEntries(ATTRS.map(a=>[a,1]));
 for(const a of ['security','perimeter','rebounding']){const mean=peers.reduce((n,p)=>n+p[a],0)/peers.length;w[a]=mean?Math.max(.75,Math.min(1.5,own[a]/mean)):1;}return w;
}
export function additions(plan,t,players){const prev=t?plan[t-1]:players.filter(p=>p.prior_run>0).map(p=>p.id);return {enter:plan[t].filter(i=>!prev.includes(i)),leave:prev.filter(i=>!plan[t].includes(i)),initial:t===0&&prev.length===0};}
export const signed=(x,n=2)=>`${x>0?'+':''}${Number(x).toFixed(n)}`;
