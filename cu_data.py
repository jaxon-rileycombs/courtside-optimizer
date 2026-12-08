"""Deterministic, disclosed transformations of official CU box-score facts.
Ratings are preference-model assumptions, never trained outcome predictions.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path
from backend import ATTRS
DATA=Path(__file__).parent/'data'

def read_json(name):return json.loads((DATA/name).read_text())
def facts():
    with open(DATA/'cu_player_stats.csv',newline='') as f:rows=list(csv.DictReader(f))
    for p in rows:
        for k in p:
            if k not in ('id','name','position'):p[k]=int(p[k])
    return rows

def bounded(value):return round(max(1,min(10,value)),2)
def evidence(prior_minutes=100,prior_attempts=20):
    if prior_minutes<=0 or prior_attempts<=0:raise ValueError('Prior strengths must be positive')
    rows=facts();total_m=sum(p['minutes'] for p in rows)
    means={k:40*sum(p[k] for p in rows)/total_m for k in ['assists','reb','three_pa']}
    three_mean=sum(p['three_pm'] for p in rows)/sum(p['three_pa'] for p in rows)
    ast_share=sum(p['assists'] for p in rows)/sum(p['assists']+p['turnovers'] for p in rows)
    result=[]
    for p in rows:
        m=p['minutes']
        adjusted={k:40*(p[k]+prior_minutes*means[k]/40)/(m+prior_minutes) for k in means}
        shot=(p['three_pm']+prior_attempts*three_mean)/(p['three_pa']+prior_attempts)
        security=(p['assists']+10*ast_share)/(p['assists']+p['turnovers']+10)
        ratings=dict(shooting=bounded(1+9*(.7*shot/.5+.3*adjusted['three_pa']/8)),
                     creation=bounded(1+9*adjusted['assists']/7),security=bounded(1+9*security),
                     perimeter=5,interior=5,rebounding=bounded(1+9*adjusted['reb']/12))
        result.append(dict(**p,**ratings,adjusted_three_pct=round(100*shot,2),
                           adjusted_assists_per40=round(adjusted['assists'],3),adjusted_rebounds_per40=round(adjusted['reb'],3),
                           sample='Limited (<60 minutes)' if m<60 else '60+ minutes'))
    return result

def load_cu_roster(include_limited=False):
    players=[]
    for p in evidence():
        if p['minutes']<60 and not include_limited:
            continue
        # Initial role hypotheses from listed position + passing evidence, editable by coach.
        handler=int('G' in p['position'] and p['minutes']>=60 and p['adjusted_assists_per40']>=3)
        big=int(p['position'] in ('F','C'))
        players.append(dict(id=p['id'],name=p['name'],**{a:p[a] for a in ATTRS},
                            handler=handler,big=big,available=1,minutes_cap=32,
                            minutes_played=0,prior_run=0,prior_rest=3,fouls=0))
    return players

def historical_lineups():
    grouped={}
    for s in read_json('cu_verified_stints.json'):
        key=tuple(sorted(s['players']))
        if key not in grouped:grouped[key]=dict(players=list(key),seconds=0,games=set())
        grouped[key]['seconds']+=s['seconds'];grouped[key]['games'].add(s['game_id'])
    names={p['id']:p['name'] for p in facts()}
    return [dict(players=v['players'],lineup=', '.join(names[i] for i in v['players']),
                 minutes=round(v['seconds']/60,2),games=len(v['games']))
            for v in sorted(grouped.values(),key=lambda v:-v['seconds'])]

def history_for(q):
    key=set(q)
    return next((r for r in historical_lineups() if set(r['players'])==key),None)
