"""Credential-free, fail-closed season snapshot. Never writes V2 data files.

Raw responses are immutable content-addressed cache entries with URL/time/hash sidecars.
--offline replays that cache; --refresh fetches again; no silent stale network fallback.
Only validated profiles enter an atomic snapshot. Conflicting teams use the V2
fallback. A failed CU refresh or fewer than three profiles preserves the last snapshot.
"""
import argparse,hashlib,io,json,math,re,sys,urllib.request
from collections import defaultdict
from datetime import date,datetime,timezone
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
import pandas as pd
from lxml import html

ROOT=Path(__file__).resolve().parents[1]
VERSION='1.0'
BASE='https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/'
COUNTS=['minutes','points','fgm','fga','three_pm','three_pa','ftm','fta','orb','drb','reb','fouls','assists','turnovers','steals','blocks']
ATTRIBUTABLE=['points','fgm','fga','three_pm','three_pa','ftm','fta','assists','steals','blocks']
ESPN={'gamesPlayed':'games','minutes':'minutes','points':'points','fieldGoalsMade':'fgm','fieldGoalsAttempted':'fga','threePointFieldGoalsMade':'three_pm','threePointFieldGoalsAttempted':'three_pa','freeThrowsMade':'ftm','freeThrowsAttempted':'fta','offensiveRebounds':'orb','defensiveRebounds':'drb','totalRebounds':'reb','assists':'assists','turnovers':'turnovers','steals':'steals','blocks':'blocks'}

def integer(v):
    n=float(v)
    if not math.isfinite(n) or n<0 or not n.is_integer():raise ValueError('Invalid count: '+str(v))
    return int(n)

def pair(v):
    m=re.fullmatch(r'\s*(\d+)\s*-\s*(\d+)\s*',str(v))
    if not m:raise ValueError('Invalid made-attempted pair: '+str(v))
    return [int(x) for x in m.groups()]

def validate_counts(r):
    for k in COUNTS:integer(r[k])
    if not (r['three_pm']<=r['three_pa']<=r['fga'] and r['three_pm']<=r['fgm']<=r['fga'] and r['ftm']<=r['fta']):raise ValueError('Makes/attempts inconsistent')
    if r['fgm']-r['three_pm']>r['fga']-r['three_pa']:raise ValueError('Two-point makes exceed attempts')
    if r['points']!=2*r['fgm']+r['three_pm']+r['ftm']:raise ValueError('Points identity failed')
    if r['reb']!=r['orb']+r['drb']:raise ValueError('Rebound identity failed')

def reconcile_players(players,team,minute_tolerance):
    if not players or len({p['id'] for p in players})!=len(players):raise ValueError('Missing/duplicate players')
    for p in players:
        validate_counts(p)
        if p.get('games',0)>team.get('games',p.get('games',0)) or p['minutes']>team['minutes']/5+minute_tolerance:raise ValueError('Player participation exceeds team coverage')
    for k in ATTRIBUTABLE:
        if sum(p[k] for p in players)!=team[k]:raise ValueError('Player total mismatch: '+k)
    if abs(sum(p['minutes'] for p in players)-team['minutes'])>minute_tolerance:raise ValueError('Player minutes mismatch')
    residual={k:team[k]-sum(p[k] for p in players) for k in ['orb','drb','reb','turnovers','fouls']}
    if any(v<0 for v in residual.values()):raise ValueError('Negative team-event residual')
    return residual

class Cache:
    def __init__(self,path,offline=False,refresh=False):
        self.path=path;path.mkdir(parents=True,exist_ok=True);self.offline=offline;self.refresh=refresh;self.sources={}
    def get(self,url):
        key=hashlib.sha256(url.encode()).hexdigest();meta=self.path/(key+'.json')
        if meta.exists() and not self.refresh:
            m=json.loads(meta.read_text());raw=(self.path/(m['sha256']+'.raw')).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=m['sha256'] or m['url']!=url:raise ValueError('Cache integrity failed')
        else:
            if self.offline:raise ValueError('No offline cache for '+url)
            req=urllib.request.Request(url,headers={'User-Agent':'CourtsideOptimizer academic data audit; low-volume public statistics'})
            with urllib.request.urlopen(req,timeout=25) as response:
                raw=response.read();m=dict(url=url,final_url=response.url,status=response.status,sha256=hashlib.sha256(raw).hexdigest(),retrieved_at_utc=datetime.now(timezone.utc).isoformat())
            (self.path/(m['sha256']+'.raw')).write_bytes(raw);meta.write_text(json.dumps(m,indent=2)+'\n')
        self.sources[url]=m
        return raw.decode('utf-8')
    def json(self,url):return json.loads(self.get(url))

def sidearm(text,spec,cutoff):
    page=html.fromstring(text)
    headings=' '.join(page.xpath('//h1//text()'))
    if '2026-27' not in headings:raise ValueError('Visible season heading does not match 2026-27')
    tables=pd.read_html(io.StringIO(text))
    t=next(t for t in tables if isinstance(t.columns,pd.MultiIndex) and ('FG','FGM') in t.columns and any(c in t.columns for c in [('REBOUNDS','OFF'),('Rebounds','OFF')]))
    def column(*options):
        for c in t.columns:
            if tuple(str(s).upper() for s in c) in options:return c
        raise ValueError('Required column missing '+str(options))
    names=column(('PLAYER NAME','PLAYER'),('PLAYER','PLAYER'));jersey=t.columns[0]
    cols={k:column(*opts) for k,opts in {
        'games':[("GP","GP")],'minutes':[("MINUTES","MIN"),("MINUTES","TOT")],
        'points':[("SCORING","PTS")],'fgm':[("FG","FGM")],'fga':[("FG","FGA")],
        'three_pm':[("3PT","3PT")],'three_pa':[("3PT","3PTA")],'ftm':[("FT","FTM")],'fta':[("FT","FTA")],
        'orb':[("REBOUNDS","OFF")],'drb':[("REBOUNDS","DEF")],'reb':[("REBOUNDS","TOT")],
        'fouls':[("PF","PF")],'assists':[("AST","AST")],'turnovers':[("TO","TO")],'steals':[("STL","STL")],'blocks':[("BLK","BLK")]
    }.items()}
    rows={};players=[]
    for _,r in t.iterrows():
        label=str(r[names]) if pd.notna(r[names]) else str(r[jersey])
        if label in ['Total','Opponents']:rows[label]={k:integer(r[c]) for k,c in cols.items()};continue
        if str(r[jersey])=='TM':continue
        name=re.split(r'\s+\d{1,2}\s+',label)[0].strip()
        if ',' in name:
            last,first=name.split(',',1);name=first.strip()+' '+last.strip()
        p={k:integer(r[c]) for k,c in cols.items()};p.update(id=spec['id']+':'+str(integer(r[jersey])).zfill(2),name=name)
        players.append(p)
    team,opp=rows['Total'],rows['Opponents']
    validate_counts(team);validate_counts(opp)
    residual=reconcile_players(players,team,len(players))
    games_table=next(t for t in tables if all(c in t.columns for c in ['Date','FGM/A','OFF','DEF','W/L']))
    games=[]
    for _,r in games_table.iterrows():
        if pd.isna(r['Date']):continue
        day=datetime.strptime(str(r['Date']),'%m/%d/%y').date().isoformat()
        if not '2026-07-01'<=day<=cutoff:raise ValueError('Game outside requested season/cutoff: '+day)
        fg=pair(r['FGM/A']);th=pair(r['3FG/A']);ft=pair(r['FTM/A']);score=pair(r['Score'])
        g=dict(date=day,opponent=re.sub(r'^(vs|at)\s+','',str(r['Opponent'])),points=integer(r['PTS']),against=score[1],fgm=fg[0],fga=fg[1],three_pm=th[0],three_pa=th[1],ftm=ft[0],fta=ft[1],orb=integer(r['OFF']),drb=integer(r['DEF']),reb=integer(r['TOT']),fouls=integer(r['PF']),assists=integer(r['AST']),turnovers=integer(r['TO']),steals=integer(r['STL']),blocks=integer(r['BLK']))
        if g['points']!=score[0]:raise ValueError('Game result inconsistent')
        # Game minutes are supplied only when explicitly reconciled to ESPN periods.
        validate_counts(dict(g,minutes=0));games.append(g)
    if len(games)!=team['games']:raise ValueError('Games count differs from cumulative total')
    for k in COUNTS:
        if k!='minutes' and sum(g[k] for g in games)!=team[k]:raise ValueError('Game-to-season mismatch '+k)
    if sum(g['against'] for g in games)!=opp['points']:raise ValueError('Opponent season scoring mismatch')
    return dict(team=team,opponents=opp,players=players,games=sorted(games,key=lambda g:g['date']),team_events=residual,validation=['Season and date cutoff','Shooting/scoring/rebound identities','Individual-to-team counts','Game-to-season team counts and opponent points'])

def schedule(data,team_id,cutoff):
    if data['season']['year']!=2027 or str(data['team']['id'])!=team_id:raise ValueError('ESPN season/team mismatch')
    games=[]
    for event in data['events']:
        c=event['competitions'][0]
        if not c['status']['type']['completed']:continue
        # Local game dates may differ from UTC. This panel uses Mountain time consistently.
        day=datetime.fromisoformat(event['date'].replace('Z','+00:00')).astimezone(ZoneInfo('America/Denver')).date().isoformat()
        if day>cutoff:raise ValueError('Cumulative source has completed games beyond cutoff')
        if day<'2026-07-01':raise ValueError('Wrong season game')
        own=next(x for x in c['competitors'] if x['id']==team_id);opp=next(x for x in c['competitors'] if x['id']!=team_id)
        def score(x):return integer(x['score']['value'] if isinstance(x['score'],dict) else x['score'])
        games.append(dict(id=event['id'],date=day,opponent=opp['team']['displayName'],opponent_id=opp['id'],points=score(own),against=score(opp)))
    return games

def wmt_team(text):
    page=html.fromstring(text);tables=pd.read_html(io.StringIO(text));out=[{},{}]
    # Data on the official site's embedded public WMT page is rendered in team tables.
    for i,t in enumerate(tables):
        for j in range(2):
            target=out[j]
            values={str(r.iloc[0]):str(r.iloc[j+1]) for _,r in t.iterrows()}
            if i==0:target['points']=integer(values['Total Points'])
            if i==1:
                for label,ks in [('FG: Made-Attempted',['fgm','fga']),('3PT: Made-Attempted',['three_pm','three_pa']),('FT: Made-Attempted',['ftm','fta'])]:target.update(zip(ks,pair(values[label])))
            if i in [2,3,4,5,6]:target[{2:'reb',3:'assists',4:'turnovers',5:'steals',6:'blocks'}[i]]=integer(values['Total'])
    if '2026-27' not in page.text_content():raise ValueError('Wrong WMT season')
    return out

def espn_box(data,team_id):
    box=data['boxscore'];bt=next(t for t in box['teams'] if t['team']['id']==team_id)
    stats={x['name']:x['displayValue'] for x in bt['statistics']}
    row={}
    for key,cols in [('fieldGoalsMade-fieldGoalsAttempted',['fgm','fga']),('threePointFieldGoalsMade-threePointFieldGoalsAttempted',['three_pm','three_pa']),('freeThrowsMade-freeThrowsAttempted',['ftm','fta'])]:row.update(zip(cols,pair(stats[key])))
    for key,k in [('offensiveRebounds','orb'),('defensiveRebounds','drb'),('totalRebounds','reb'),('fouls','fouls'),('assists','assists'),('totalTurnovers','turnovers'),('steals','steals'),('blocks','blocks')]:row[k]=integer(stats[key])
    competitors=data['header']['competitions'][0]['competitors'];own=next(t for t in competitors if t['id']==team_id)
    row['points']=integer(own['score']);row['minutes']=200+25*max(0,len(own['linescores'])-2)
    ps=next(t for t in box['players'] if t['team']['id']==team_id)['statistics'][0];players=[]
    for athlete in ps['athletes']:
        if not athlete.get('stats') or athlete.get('didNotPlay'):continue
        a=dict(zip(ps['labels'],athlete['stats']));p=dict(id=str(athlete['athlete']['id']),name=athlete['athlete']['displayName'],games=1)
        for label,ks in [('FG',['fgm','fga']),('3PT',['three_pm','three_pa']),('FT',['ftm','fta'])]:p.update(zip(ks,pair(a[label])))
        for label,k in [('MIN','minutes'),('OREB','orb'),('DREB','drb'),('REB','reb'),('AST','assists'),('TO','turnovers'),('STL','steals'),('BLK','blocks'),('PF','fouls'),('PTS','points')]:p[k]=integer(a[label])
        players.append(p)
    validate_counts(row);reconcile_players(players,row,len(players))
    return row,players

def from_wmt(cache,spec,source_text,scheduled):
    page=html.fromstring(source_text)
    if '2026-27' not in ' '.join(page.xpath('//h1//text()')):raise ValueError('Wrong official season heading')
    url=page.xpath('//*[@title="Statistics"]/@src')[0]
    official=wmt_team(cache.get(url));totals=[dict.fromkeys(COUNTS,0),dict.fromkeys(COUNTS,0)];games=[];players={}
    for g in scheduled:
        detail=cache.json(BASE+'summary?event='+g['id']);own,ps=espn_box(detail,spec['espn_id']);other,_=espn_box(detail,g['opponent_id'])
        if [own['points'],other['points']]!=[g['points'],g['against']]:raise ValueError('Summary/schedule disagreement')
        for target,row in zip(totals,[own,other]):
            for k in COUNTS:target[k]+=row[k]
        games.append(dict(g,**own))
        for p in ps:
            if p['id'] not in players:players[p['id']]=dict(id='ESPN:'+p['id'],name=p['name'],games=0,**dict.fromkeys(COUNTS,0))
            target=players[p['id']];target['games']+=1
            for k in COUNTS:target[k]+=p[k]
    for expected,total in zip(official,totals):
        for k,v in expected.items():
            if total[k]!=v:raise ValueError('WMT/ESPN box season mismatch '+k)
        total['games']=len(games);validate_counts(total)
    ps=list(players.values());residual=reconcile_players(ps,totals[0],len(games)*len(ps))
    return dict(team=totals[0],opponents=totals[1],players=ps,games=sorted(games,key=lambda g:g['date']),team_events=residual,embedded_source=url,validation=['Official WMT current season','All ESPN game boxes sum to official WMT published counts','Each game player/team reconciliation','Game dates and scores match completed schedule'])

def verify_schedule(profile,scheduled):
    actual=profile['games']
    if len(actual)!=len(scheduled):raise ValueError('Official/ESPN game-count conflict')
    # Scores + dates identify games; reject ambiguous matching rather than guessing names.
    for g in actual:
        matches=[s for s in scheduled if [s['date'],s['points'],s['against']]==[g['date'],g['points'],g['against']]]
        if len(matches)!=1:raise ValueError('Official/ESPN game-date or score conflict '+str(g))
        g['espn_game_id']=matches[0]['id']
    if len({g['espn_game_id'] for g in actual})!=len(actual):raise ValueError('Duplicate game identity')
    profile['validation'].append('ESPN completed-game dates and scores')

def verify_espn(profile,data,spec):
    if data['season']['year']!=2027 or str(data['team']['id'])!=spec['espn_id']:raise ValueError('ESPN stats season/team mismatch')
    stats={x['name']:x['value'] for c in data['results']['stats']['categories'] for x in c['stats']}
    for ek,k in ESPN.items():
        if integer(stats[ek])!=profile['team'][k]:raise ValueError('Official/ESPN cumulative conflict '+k)
    profile['validation'].append('ESPN cumulative counts: '+', '.join(ESPN.values()))

def build(cache,cutoff,output):
    sources=json.loads((ROOT/'data/intelligence_sources.json').read_text());profiles=[];errors=[]
    for spec in sources:
        try:
            scheduled=schedule(cache.json(BASE+f"teams/{spec['espn_id']}/schedule?season=2027"),spec['espn_id'],cutoff)
            text=cache.get(spec['url'])
            p=from_wmt(cache,spec,text,scheduled) if spec.get('adapter')=='wmt' else sidearm(text,spec,cutoff)
            verify_schedule(p,scheduled);verify_espn(p,cache.json(BASE+f"teams/{spec['espn_id']}/statistics?season=2027"),spec)
            p.update(spec,status='VERIFIED',season='2026-27',as_of=cutoff,through=max(g['date'] for g in p['games']),wins=sum(g['points']>g['against'] for g in p['games']),losses=sum(g['points']<g['against'] for g in p['games']))
            profiles.append(p);print(spec['id'],'VERIFIED',p['team']['games'],'games',len(p['players']),'players',flush=True)
        except Exception as e:
            errors.append(dict(id=spec['id'],url=spec['url'],status='REJECTED',reason=str(e)));print(spec['id'],'REJECTED',str(e),flush=True)
    report=dict(parser_version=VERSION,as_of=cutoff,accepted=len(profiles),rejected=errors,sources=list(cache.sources.values()))
    output.parent.mkdir(parents=True,exist_ok=True);report_path=output.with_suffix('.attempt.json');report_path.write_text(json.dumps(report,indent=2)+'\n')
    if not any(p['id']=='cu' for p in profiles) or len(profiles)<3:
        raise ValueError('Insufficient validated coverage; accepted snapshot preserved. See '+str(report_path))
    # Independent recovery dataset: only compare CU when cutoffs are equal.
    cu=next(p for p in profiles if p['id']=='cu');fallback=json.loads((ROOT/'data/cu_provenance.json').read_text())
    if cu['through']==fallback['through_date']:
        for k,v in fallback['season_totals'].items():
            if cu['team'][k]!=v['published']:raise ValueError('CU recovery dataset disagreement '+k)
    payload=dict(schema_version=1,parser_version=VERSION,season='2026-27',as_of=cutoff,profiles=profiles,rejected=errors,sources=list(cache.sources.values()))
    encoded=json.dumps(payload,sort_keys=True,allow_nan=False,indent=2)+'\n';tmp=output.with_suffix('.tmp');tmp.write_text(encoded);tmp.replace(output)
    print('Accepted atomic snapshot:',output,hashlib.sha256(encoded.encode()).hexdigest())
    return payload

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--cache-dir',type=Path,required=True);parser.add_argument('--as-of',type=date.fromisoformat,required=True);parser.add_argument('--output',type=Path,default=ROOT/'data/intelligence.json');parser.add_argument('--offline',action='store_true');parser.add_argument('--refresh',action='store_true');args=parser.parse_args()
    if args.offline and args.refresh:parser.error('--offline and --refresh are mutually exclusive')
    if args.as_of>datetime.now(ZoneInfo('America/Denver')).date():parser.error('Cutoff cannot be in the future')
    try:build(Cache(args.cache_dir,args.offline,args.refresh),args.as_of.isoformat(),args.output)
    except Exception as e:print(str(e),file=sys.stderr);sys.exit(1)
