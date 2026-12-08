"""Refresh public CU facts. Run with optional requirements-data.txt dependencies.
Any rotation failing reconstruction or box-score reconciliation is excluded.
"""
import argparse
import csv
import io
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict
import pandas as pd
from lxml import html

ROOT=Path(__file__).resolve().parents[1]
SEASON='https://cubuffs.com/sports/mens-basketball/stats/2026-27'
ROSTER='https://cubuffs.com/sports/mens-basketball/roster/2026-27'

def clean_name(s):
    return re.sub(r'[^A-Z]','',s.upper())

def normal_name(s):
    if ',' in s:
        last,first=s.split(',',1)
        return first.strip()+' '+last.strip()
    return s.strip()

def write_csv(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def reconstruct(starters, periods, minute_targets, tolerance=61):
    """Independent time accounting, batched substitutions at each clock value.
    periods contains (clock_seconds, OUT/IN, player_id); 20-minute halves only.
    """
    on=set(starters);stints=[];seconds=defaultdict(int)
    if len(on)!=5:raise ValueError('Exactly five starters required')
    for period,events in enumerate(periods,1):
        last=1200
        groups=defaultdict(list)
        for clock,kind,i in events:
            if not 0<=clock<=1200:raise ValueError('Invalid half clock')
            groups[clock].append((kind,i))
        for clock,items in sorted(groups.items(),reverse=True):
            duration=last-clock
            if duration:
                stints.append(dict(period=period,start_clock=last,end_clock=clock,seconds=duration,players=sorted(on)))
                for i in on:seconds[i]+=duration
            outs=[i for k,i in items if k=='OUT'];ins=[i for k,i in items if k=='IN']
            if len(set(outs))!=len(outs) or len(set(ins))!=len(ins):raise ValueError('Duplicate substitution event')
            if not set(outs)<=on:raise ValueError('Exit by player not on court')
            on=on-set(outs)
            if set(ins)&on:raise ValueError('Entry by player already on court')
            on|=set(ins)
            if len(on)!=5:raise ValueError('Substitutions do not preserve five players')
            last=clock
        if last:
            stints.append(dict(period=period,start_clock=last,end_clock=0,seconds=last,players=sorted(on)))
            for i in on:seconds[i]+=last
    if sum(s['seconds'] for s in stints)!=1200*len(periods):raise ValueError('Game clock coverage mismatch')
    if set(seconds)-set(minute_targets):raise ValueError('Unknown player in reconstructed lineup')
    differences={i:seconds.get(i,0)-60*m for i,m in minute_targets.items()}
    if max(abs(v) for v in differences.values())>tolerance:raise ValueError('Reconstructed minutes disagree with box score: '+str(differences))
    return stints,dict(seconds),differences

def fetch(url,cache):
    if cache.exists():return cache.read_text()
    req=urllib.request.Request(url,headers={'User-Agent':'CourtSideOptimizer academic project'})
    text=urllib.request.urlopen(req,timeout=30).read().decode()
    cache.write_text(text)
    return text

def build(cache_dir):
    cache_dir.mkdir(parents=True,exist_ok=True);out=ROOT/'data';out.mkdir(exist_ok=True)
    text=fetch(SEASON,cache_dir/'season.html');page=html.fromstring(text)
    tables=pd.read_html(io.StringIO(text));t=tables[0]
    t.columns=['number','source_name','games','starts','minutes','mpg','points','ppg','fgm','fga','fg_pct','three_pm','three_pa','three_pct','ftm','fta','ft_pct','orb','drb','reb','rpg','fouls','assists','turnovers','steals','blocks']
    team=t[t.number=='Total'].iloc[0]
    observed=t[t.source_name.notna()].copy()
    roster_text=fetch(ROSTER,cache_dir/'roster.html')
    rt=pd.read_html(io.StringIO(roster_text))[0]
    positions={clean_name(str(r['Name'])):str(r['Pos.']) for _,r in rt.iterrows() if str(r['Name'])!='Skip Ad'}
    rows=[]
    for _,r in observed.iterrows():
        name=normal_name(r.source_name);key=clean_name(name)
        if key not in positions:raise ValueError('Unmatched roster identity: '+name)
        row={'id':'CU'+str(int(r.number)).zfill(2),'name':name,'position':positions[key]}
        row.update({k:int(r[k]) for k in ['games','starts','minutes','points','fgm','fga','three_pm','three_pa','ftm','fta','orb','drb','reb','fouls','assists','turnovers','steals','blocks']})
        if row['fgm']>row['fga'] or row['three_pm']>row['three_pa'] or row['three_pm']>row['fgm']:raise ValueError('Inconsistent shooting counts')
        if row['points']!=2*row['fgm']+row['three_pm']+row['ftm']:raise ValueError('Points do not reconcile')
        if row['orb']+row['drb']!=row['reb']:raise ValueError('Rebounds do not reconcile')
        rows.append(row)
    # Team rebounds/turnovers can include unattributed team events. Never distribute them to players.
    additive=['minutes','points','fgm','fga','three_pm','three_pa','ftm','fta','assists','steals','blocks']
    checks={k:dict(players=sum(r[k] for r in rows),published=int(team[k])) for k in additive}
    # Published individual minutes are rounded; tolerate one minute per player.
    for k,v in checks.items():
        if abs(v['players']-v['published'])>(len(rows) if k=='minutes' else 0):raise ValueError('Season totals fail: '+k)
    write_csv(out/'cu_player_stats.csv',rows)
    games=tables[2];dates=pd.to_datetime(games.Date.dropna(),format='%m/%d/%y')
    cutoff=max(dates).strftime('%Y-%m-%d')
    game_links=[]
    for a in page.xpath('//a[contains(@href,"boxscore")]'):
        url='https://cubuffs.com'+a.attrib['href']
        if url not in game_links:game_links.append(url)
    name_ids={clean_name(r['name']):r['id'] for r in rows}
    pbp_name_ids={clean_name(r['source_name']):name_ids[clean_name(normal_name(r['source_name']))] for _,r in observed.iterrows()}
    audits=[];all_stints=[];all_events=[]
    for url in game_links:
        game_id=url.rsplit('/',1)[-1]
        try:
            text=fetch(url,cache_dir/f'game_{game_id}.html');root=html.fromstring(text)
            boxes=pd.read_html(io.StringIO(text))
            box=next(b for b in boxes if 'Player' in b and 'gs' in b and sum(clean_name(normal_name(str(v))) in name_ids for v in b.Player)>=5)
            players=box[box.Player.map(lambda v:clean_name(normal_name(str(v))) in name_ids)]
            starters=[name_ids[clean_name(normal_name(r.Player))] for _,r in players.iterrows() if r.gs=='*']
            targets={name_ids[clean_name(normal_name(r.Player))]:int(r['min']) for _,r in players.iterrows()}
            panels=[p for p in root.xpath('//*[@role="tabpanel"]') if not p.xpath('.//*[@role="tabpanel"]') and p.xpath('.//div[contains(concat(" ",normalize-space(@class)," ")," substitution ")]')]
            if len(panels)!=2:raise ValueError('Expected two half substitution logs; overtime unsupported')
            periods=[]
            for half,p in enumerate(panels,1):
                events=[]
                for n in p.xpath('.//div[contains(concat(" ",normalize-space(@class)," ")," substitution ")]'):
                    if n.xpath('.//img/@alt')!=['Colorado']:continue
                    txt=' '.join(n.itertext());clock=re.search(r'\b(\d\d):(\d\d)\b',txt)
                    action=re.search(r'SUB (IN|OUT) by ([A-Z ,\-.\']+)',txt)
                    if not clock or not action:raise ValueError('Unparseable substitution')
                    key=clean_name(action[2])
                    if key not in pbp_name_ids:raise ValueError('Unknown substitution player '+action[2])
                    sec=int(clock[1])*60+int(clock[2]);events.append((sec,action[1],pbp_name_ids[key]))
                    all_events.append(dict(game_id=game_id,period=half,clock_seconds=sec,action=action[1],player_id=pbp_name_ids[key],source=url))
                periods.append(events)
            stints,seconds,diffs=reconstruct(starters,periods,targets)
            all_stints.extend(dict(game_id=game_id,source=url,**s) for s in stints)
            audits.append(dict(game_id=game_id,source=url,status='VERIFIED',stints=len(stints),max_minutes_error_seconds=max(abs(x) for x in diffs.values()),player_seconds=seconds))
        except Exception as e:
            audits.append(dict(game_id=game_id,source=url,status='EXCLUDED',reason=str(e)))
    (out/'cu_game_audit.json').write_text(json.dumps(audits,indent=2)+'\n')
    (out/'cu_verified_stints.json').write_text(json.dumps(all_stints,indent=2)+'\n')
    if all_events:write_csv(out/'cu_substitutions.csv',all_events)
    metadata=dict(season='2026-27',retrieved_at_utc=datetime.fromtimestamp((cache_dir/'season.html').stat().st_mtime,timezone.utc).isoformat(),prepared_at_utc=datetime.now(timezone.utc).isoformat(),through_date=cutoff,games=int(team.games),source=SEASON,roster_source=ROSTER,players=len(rows),season_totals=checks,team_events_not_attributed={k:int(team[k])-sum(r[k] for r in rows) for k in ['orb','drb','reb','turnovers','fouls']},verified_games=sum(a['status']=='VERIFIED' for a in audits),excluded_games=sum(a['status']=='EXCLUDED' for a in audits),missing_from_stats=[str(r['Name']) for _,r in rt.iterrows() if str(r['Name'])!='Skip Ad' and clean_name(str(r['Name'])) not in name_ids])
    (out/'cu_provenance.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps(metadata,indent=2));print(json.dumps(audits,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--cache-dir',type=Path,required=True)
    build(parser.parse_args().cache_dir)
