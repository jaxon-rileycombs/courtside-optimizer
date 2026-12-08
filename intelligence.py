"""Descriptive season intelligence and an explicit, optional coaching response policy.

These are unadjusted observations and preferences, never fitted performance predictions.
The frozen V2 data/model remains usable when the optional snapshot is absent or invalid.
"""
import copy,json,math
from pathlib import Path
from backend import ATTRS

PATH=Path(__file__).parent/'data/intelligence.json'
def snapshot(path=PATH):
    try:
        d=json.loads(path.read_text())
        if d['schema_version']!=1 or d['season']!='2026-27' or len(d['profiles'])<3:return None
        if len({p['id'] for p in d['profiles']})!=len(d['profiles']):return None
        for p in d['profiles']:
            if p['status']!='VERIFIED' or p['through']>d['as_of'] or p['as_of']!=d['as_of']:return None
            if p['team']['games']!=len(p['games']):return None
            if not p['games'] or any(g['date']>d['as_of'] for g in p['games']):return None
            for t in [p['team'],p['opponents']]:
                keys=['minutes','points','fgm','fga','three_pm','three_pa','ftm','fta','orb','drb','reb','turnovers','assists','steals','blocks']
                if any(not isinstance(t[k],(int,float)) or not math.isfinite(t[k]) or t[k]<0 or int(t[k])!=t[k] for k in keys):return None
                if t['minutes']<=0 or t['points']!=2*t['fgm']+t['three_pm']+t['ftm'] or t['reb']!=t['orb']+t['drb']:return None
                if not (t['three_pm']<=t['three_pa']<=t['fga'] and t['three_pm']<=t['fgm']<=t['fga'] and t['ftm']<=t['fta']):return None
            if sum(g['points'] for g in p['games'])!=p['team']['points'] or sum(g['against'] for g in p['games'])!=p['opponents']['points']:return None
        if not any(p['id']=='cu' for p in d['profiles']):return None
        return d
    except (OSError,ValueError,KeyError,TypeError):return None

def ratio(a,b,scale=100):return scale*a/b if b else None
def measures(team,other):
    """Paired box-score possession estimate; .475 is a declared college approximation."""
    poss=.5*sum(t['fga']-t['orb']+t['turnovers']+.475*t['fta'] for t in [team,other])
    return dict(efg=ratio(team['fgm']+.5*team['three_pm'],team['fga']),three_share=ratio(team['three_pa'],team['fga']),three_pct=ratio(team['three_pm'],team['three_pa']),two_pct=ratio(team['fgm']-team['three_pm'],team['fga']-team['three_pa']),orb_pct=ratio(team['orb'],team['orb']+other['drb']),drb_pct=ratio(team['drb'],team['drb']+other['orb']),turnover_pct=ratio(team['turnovers'],poss),forced_turnover_pct=ratio(other['turnovers'],poss),free_throw_rate=ratio(team['fta'],team['fga']),pace=ratio(poss,team['minutes']/5,40),off_efficiency=ratio(team['points'],poss),def_efficiency=ratio(other['points'],poss),estimated_possessions=poss)

def enrich(data):
    if not data:return None
    data=copy.deepcopy(data)
    for p in data['profiles']:
        p['metrics']=measures(p['team'],p['opponents'])
        recent=p['games'][-3:];fga=sum(g['fga'] for g in recent)
        p['recent']=dict(games=len(recent),from_date=recent[0]['date'],through=recent[-1]['date'],points_per_game=sum(g['points'] for g in recent)/len(recent),margin_per_game=sum(g['points']-g['against'] for g in recent)/len(recent),efg=ratio(sum(g['fgm']+.5*g['three_pm'] for g in recent),fga))
    return data

RESPONSES=[('perimeter','three_share','Perimeter shot volume','Perimeter protection'),('interior','two_share','Two-point shot volume','Interior protection'),('security','forced_turnover_pct','Opponent turnovers forced / estimated possessions','Possession security'),('rebounding','orb_pct','Offensive rebound share','Rebounding control')]
def policy(profile,panel):
    peers=[p for p in panel if p['id'] not in ['cu',profile['id']]]
    weights=dict.fromkeys(ATTRS,1.0);evidence=[]
    reliability=profile['team']['games']/(profile['team']['games']+5)
    for attribute,key,label,response in RESPONSES:
        def value(p):return 100-p['metrics']['three_share'] if key=='two_share' else p['metrics'][key]
        obs=value(profile);valid=[value(p) for p in peers if value(p) is not None];ref=sum(valid)/len(valid) if valid else None
        raw=obs/ref if obs is not None and ref else 1
        w=max(.75,min(1.5,1+reliability*(raw-1)))
        weights[attribute]=w
        evidence.append(dict(attribute=attribute,measure=label,observed=obs,reference=ref,reference_n=len(valid),response=response,games=profile['team']['games'],reliability=reliability,weight=w,identity='Above panel mean' if raw>=1.10 else 'Below panel mean' if raw<=.90 else 'Near panel mean'))
    return weights,evidence

def library(legacy,data=None):
    d=enrich(snapshot() if data is None else data)
    if not d:return copy.deepcopy(legacy),None
    profiles={p['id']:p for p in d['profiles']};by_legacy={p.get('legacy_id'):p for p in d['profiles'] if p.get('legacy_id')};out=copy.deepcopy(legacy)
    for row in out:
        if row['id'] in by_legacy:row['intelligence_id']=by_legacy[row['id']]['id']
    for p in d['profiles']:
        if p.get('upcoming'):
            out.append(dict(id='season:'+p['id'],opponent=p['name'],date=p['upcoming'],games=p['team']['games'],scope='Prospective season-to-date planning',source=p['url'],cu=profiles['cu']['team'],opponent_stats=p['team'],intelligence_id=p['id'],upcoming=True))
    for row in out:
        if row.get('intelligence_id'):
            p=profiles[row['intelligence_id']];row['profile']=p;row['season_weights'],row['season_evidence']=policy(p,d['profiles'])
    return out,d

def defensive_proxies(facts):
    total_minutes=sum(p['minutes'] for p in facts)
    pooled={k:40*sum(p[k] for p in facts)/total_minutes for k in ['steals','blocks','drb']}
    out={}
    for p in facts:
        rates={k:40*(p[k]+100*pooled[k]/40)/(p['minutes']+100) for k in pooled}
        def clamp(v):return round(max(1,min(10,v)),3)
        out[p['id']]=dict(rates=rates,perimeter=clamp(1+9*rates['steals']/4),interior=clamp(1+9*(.7*rates['blocks']/4+.3*rates['drb']/10)))
    return out

def robustness_cases(inputs):
    """Deterministic sensitivity grid, no sampling distribution or probabilities."""
    cases=[('Sensitivity · current inputs',copy.deepcopy(inputs))]
    for scale in [.85,1.15]:
        q=copy.deepcopy(inputs)
        for a in ['perimeter','interior','security','rebounding']:q['config']['weights'][a]*=scale
        cases.append((f'Sensitivity · matchup weights ×{scale}',q))
    focus=max(inputs['players'],key=lambda p:sum(p[a]*inputs['config']['weights'][a] for a in ATTRS))['id']
    for delta in [-1,1]:
        q=copy.deepcopy(inputs)
        for p in q['players']:
            if p['id']==focus:
                for a in ['perimeter','interior']:p[a]=max(1,min(10,p[a]+delta))
                focus_name=p['name'].split()[-1]
        cases.append((f'Sensitivity · {focus_name} defense {delta:+}',q))
    q=copy.deepcopy(inputs)
    for p in q['players']:p['minutes_cap']=max(p['minutes_played'],p['minutes_cap']-2)
    cases.append(('Sensitivity · every minute cap −2',q))
    return cases

def stability(records):
    valid=[b for b in records if b['result']['status']=='OPTIMAL']
    if not valid:return dict(solved=len(records),optimal=0,players=[],first_fives=[])
    ids=[p['id'] for p in valid[0]['inputs']['players']];fives={}
    for b in valid:
        q=tuple(sorted(b['result']['lineups'][0]));fives[q]=fives.get(q,0)+1
    return dict(solved=len(records),optimal=len(valid),players=[dict(id=i,min_minutes=min(b['result']['minutes'][i] for b in valid),max_minutes=max(b['result']['minutes'][i] for b in valid),next_stint_count=sum(i in b['result']['lineups'][0] for b in valid)) for i in ids],first_fives=[dict(players=list(q),count=n) for q,n in fives.items()])
