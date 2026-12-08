"""Refresh V4 presentation-only identities and 2021-22..2025-26 program context.

Reuses V3's immutable raw cache and count validators. Never changes optimization
facts, coefficients, policies or historical experiment files. Failed teams/seasons
remain explicit gaps. Network traffic is bounded to the configured 13 programs.
"""
import argparse,concurrent.futures,hashlib,io,json,re,sys,unicodedata
from datetime import datetime,timedelta,date
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
import pandas as pd
from lxml import html
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.refresh_intelligence import Cache,BASE,COUNTS,integer,pair,validate_counts
from intelligence import measures,ratio
ROOT=Path(__file__).resolve().parents[1]
PARSER='1.0'
YEARS=range(2022,2027)

def canonical_name(name):
    name=unicodedata.normalize('NFKD',name).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z]','',name)

def season_name(year):return f'{year-1}-{str(year)[-2:]}'

def historical_games(data,year,team_id):
    # ESPN's wrapper "season" can remain current. Require requestedSeason and
    # each actual event's season/calendar instead, corroborated by official totals.
    if str(data.get('team',{}).get('id'))!=team_id:raise ValueError('Historical schedule team mismatch')
    events=data.get('events',[])
    if events and data.get('requestedSeason',{}).get('year')!=year:raise ValueError('Missing requested historical season evidence')
    games=[]
    for e in events:
        c=e['competitions'][0]
        if not c['status']['type']['completed']:continue
        if e.get('season',{}).get('year')!=year:raise ValueError('Historical event season mismatch')
        utc=datetime.fromisoformat(e['date'].replace('Z','+00:00'))
        day=utc.astimezone(ZoneInfo('America/Denver')).date().isoformat()
        if not f'{year-1}-07-01'<=day<=f'{year}-06-30':raise ValueError('Historical event outside season calendar')
        own=next(x for x in c['competitors'] if x['id']==team_id);other=next(x for x in c['competitors'] if x['id']!=team_id)
        def score(x):return integer(x['score']['value'] if isinstance(x['score'],dict) else x['score'])
        a,b=score(own),score(other)
        if a==b:raise ValueError('Completed basketball game tied')
        games.append(dict(id=e['id'],date=day,utc=e['date'],points=a,against=b,opponent=other['team']['displayName']))
    return games

def schedule_panel(cache,spec,year):
    out={}
    urls=[BASE+f"teams/{spec['espn_id']}/schedule?season={year}",BASE+f"teams/{spec['espn_id']}/schedule?season={year}&seasontype=3"]
    for url in urls:
        for g in historical_games(cache.json(url),year,spec['espn_id']):
            if g['id'] in out and out[g['id']]!=g:raise ValueError('Conflicting duplicate event')
            out[g['id']]=g
    return sorted(out.values(),key=lambda g:g['utc']),urls

def table_counts(text,season):
    page=html.fromstring(text)
    if season not in ' '.join(page.xpath('//h1//text()')):raise ValueError('Archived official heading does not match '+season)
    tables=pd.read_html(io.StringIO(text));t=next(t for t in tables if isinstance(t.columns,pd.MultiIndex) and ('FG','FGM') in t.columns and any(c in t.columns for c in [('REBOUNDS','OFF'),('Rebounds','OFF')]))
    def col(group,label):
        return next(c for c in t.columns if str(c[0]).upper()==group and str(c[1]).upper()==label)
    mapping={'games':('GP','GP'),'points':('SCORING','PTS'),'fgm':('FG','FGM'),'fga':('FG','FGA'),'three_pm':('3PT','3PT'),'three_pa':('3PT','3PTA'),'ftm':('FT','FTM'),'fta':('FT','FTA'),'orb':('REBOUNDS','OFF'),'drb':('REBOUNDS','DEF'),'reb':('REBOUNDS','TOT'),'fouls':('PF','PF'),'assists':('AST','AST'),'turnovers':('TO','TO'),'steals':('STL','STL'),'blocks':('BLK','BLK')}
    mapping={k:col(*v) for k,v in mapping.items()};mapping['minutes']=next(c for c in t.columns if str(c[0]).upper()=='MINUTES' and str(c[1]).upper() in ['MIN','TOT'])
    teams=[]
    for label in ['Total','Opponents']:
        rs=t[t.apply(lambda row:any(str(v)==label for v in row.iloc[:2]),axis=1)]
        if len(rs)!=1:raise ValueError('Missing unique official total')
        r={k:integer(rs.iloc[0][c]) for k,c in mapping.items()};validate_counts(r);teams.append(r)
    gtab=next(t for t in tables if all(c in t.columns for c in ['Date','Score','FGM/A','OFF','DEF']))
    games=[]
    for _,r in gtab.iterrows():
        if pd.isna(r['Date']):continue
        day=pd.to_datetime(str(r['Date'])).date().isoformat()
        year=int(season[:4])+1
        if not f'{year-1}-07-01'<=day<=f'{year}-06-30':raise ValueError('Official game in wrong season')
        fg=pair(r['FGM/A']);th=pair(r['3FG/A']);ft=pair(r['FTM/A']);a,b=pair(r['Score'])
        g=dict(date=day,opponent=str(r['Opponent']),points=integer(r['PTS']),against=b,fgm=fg[0],fga=fg[1],three_pm=th[0],three_pa=th[1],ftm=ft[0],fta=ft[1],orb=integer(r['OFF']),drb=integer(r['DEF']),reb=integer(r['TOT']),fouls=integer(r['PF']),assists=integer(r['AST']),turnovers=integer(r['TO']),steals=integer(r['STL']),blocks=integer(r['BLK']))
        if a!=g['points'] or a==b:raise ValueError('Official result/points conflict')
        validate_counts(dict(g,minutes=0));games.append(g)
    if len(games)!=teams[0]['games']:raise ValueError('Official games/season count mismatch')
    for k in COUNTS:
        if k!='minutes' and sum(g[k] for g in games)!=teams[0][k]:raise ValueError('Official game sum mismatch '+k)
    if sum(g['against'] for g in games)!=teams[1]['points']:raise ValueError('Official allowed-points sum mismatch')
    return teams,games

def corroborate_games(official,espn,team,other):
    if len(official)!=len(espn) or len(espn)!=team['games']:raise ValueError('Official/ESPN full-season game count conflict')
    if sum(g['points'] for g in espn)!=team['points'] or sum(g['against'] for g in espn)!=other['points']:raise ValueError('Official/ESPN full-season score conflict')
    matched=set();offsets=[]
    for g in official:
        matches=[e for e in espn if (e['points'],e['against'])==(g['points'],g['against']) and abs((date.fromisoformat(e['date'])-date.fromisoformat(g['date'])).days)<=1]
        if len(matches)!=1 or matches[0]['id'] in matched:raise ValueError('Ambiguous or conflicting archived game')
        matched.add(matches[0]['id'])
        if matches[0]['date']!=g['date']:offsets.append(dict(id=matches[0]['id'],official_date=g['date'],mountain_date=matches[0]['date'],utc=matches[0]['utc']))
    return offsets

def partial_wmt(text,season):
    page=html.fromstring(text)
    if season not in page.text_content():raise ValueError('Embedded archive has wrong season')
    ts=pd.read_html(io.StringIO(text));out=[{},{}]
    for side in range(2):
        for i,t in enumerate(ts):
            vals={str(r.iloc[0]):str(r.iloc[side+1]) for _,r in t.iterrows()}
            if i==0:out[side]['points']=integer(vals['Total Points'])
            if i==1:
                for label,keys in [('FG: Made-Attempted',['fgm','fga']),('3PT: Made-Attempted',['three_pm','three_pa']),('FT: Made-Attempted',['ftm','fta'])]:out[side].update(zip(keys,pair(vals[label])))
            if i in [2,3,4,5,6]:out[side][{2:'reb',3:'assists',4:'turnovers',5:'steals',6:'blocks'}[i]]=integer(vals['Total'])
        r=out[side]
        if r['points']!=2*r['fgm']+r['three_pm']+r['ftm'] or not r['three_pm']<=r['fgm']<=r['fga'] or not r['three_pm']<=r['three_pa']<=r['fga'] or r['ftm']>r['fta']:raise ValueError('Embedded count identity failed')
    return out

def historical_profile(cache,spec,year):
    season=season_name(year);url=spec['url'].split('/stats')[0]+'/stats/'+('season/' if spec.get('adapter')=='wmt' else '')+season
    text=cache.get(url);games,schedule_sources=schedule_panel(cache,spec,year);checks=[];sources=[url]+schedule_sources
    if len(games)<15:raise ValueError('Insufficient completed-season game coverage')
    if spec.get('adapter')=='wmt':
        page=html.fromstring(text)
        if season not in ' '.join(page.xpath('//h1//text()')):raise ValueError('Official archive season mismatch')
        embedded=page.xpath('//*[@title="Statistics"]/@src')[0];sources.append(embedded);team,other=partial_wmt(cache.get(embedded),season)
        if sum(g['points'] for g in games)!=team['points'] or sum(g['against'] for g in games)!=other['points']:raise ValueError('WMT/ESPN full-season scoring conflict')
        team['games']=other['games']=len(games)
        m={k:None for k in measures(dict(minutes=1,points=0,fgm=0,fga=1,three_pm=0,three_pa=0,orb=0,drb=0,turnovers=0,fta=0),dict(minutes=1,points=0,fgm=0,fga=1,three_pm=0,three_pa=0,orb=0,drb=0,turnovers=0,fta=0))}
        m.update(efg=ratio(team['fgm']+.5*team['three_pm'],team['fga']),three_share=ratio(team['three_pa'],team['fga']),three_pct=ratio(team['three_pm'],team['three_pa']),two_pct=ratio(team['fgm']-team['three_pm'],team['fga']-team['three_pa']))
        checks=['Explicit official and embedded season labels','Made/attempted/scoring identities','Full regular-plus-postseason ESPN game dates and scoring sums']
        missing='ORB/DRB and exact minutes absent from the accessible archived team table; possession/rebound/turnover rates unavailable.';offsets=[]
    else:
        (team,other),official=table_counts(text,season);offsets=corroborate_games(official,games,team,other);m=measures(team,other)
        checks=['Explicit official season heading','All count identities','Game-by-game team counts reconcile to cumulative counts','Full regular-plus-postseason ESPN game dates, counts and scores'];missing=None
    wins=sum(g['points']>g['against'] for g in games);losses=len(games)-wins
    m.update(win_pct=ratio(wins,len(games)),scoring_margin=(team['points']-other['points'])/len(games))
    return dict(team_id=spec['id'],season=season,year=year,status='VERIFIED',scope='Completed season',games=len(games),wins=wins,losses=losses,through=max(g['date'] for g in games),metrics=m,team=team,opponents=other,sources=sources,validation=checks,missing_reason=missing,date_offsets=offsets)

def basic_context(cache,spec,year,reason):
    """Keep only independently corroborated record/scoring when detailed counts fail.
    Never patch a discrepant box count or calculate advanced metrics from it.
    """
    season=season_name(year);url=spec['url'].split('/stats')[0]+'/stats/'+('season/' if spec.get('adapter')=='wmt' else '')+season
    text=cache.get(url);page=html.fromstring(text);games,urls=schedule_panel(cache,spec,year)
    if season not in ' '.join(page.xpath('//h1//text()')):raise ValueError('Basic-context season mismatch')
    if len(games)<15:raise ValueError('Basic-context completed coverage insufficient')
    wins=sum(g['points']>g['against'] for g in games);losses=len(games)-wins
    if spec.get('adapter')=='wmt':
        embedded=page.xpath('//*[@title="Statistics"]/@src')[0];body=cache.get(embedded);urls.append(embedded)
        t=pd.read_html(io.StringIO(body))[0];points=integer(t.iloc[0,1]);against=integer(t.iloc[0,2])
        a=json.loads(html.fromstring(body).xpath('//script[@id="__NUXT_DATA__"]/text()')[0]);idx=next(v for k,v in a[3].items() if k.startswith('team-season'))
        team=a[a[idx]['team']];record={k:a[team[k]] for k in ['wins','losses','academicYear']}
        if record!={'wins':wins,'losses':losses,'academicYear':year}:raise ValueError('Official basic record mismatch')
    else:
        ts=pd.read_html(io.StringIO(text));t=next(t for t in ts if isinstance(t.columns,pd.MultiIndex) and ('FG','FGM') in t.columns)
        points_col=next(c for c in t.columns if c[0].upper()=='SCORING' and c[1]=='PTS')
        totals=[t[t.apply(lambda row:any(str(v)==label for v in row.iloc[:2]),axis=1)].iloc[0] for label in ['Total','Opponents']]
        points,against=[integer(t[points_col]) for t in totals]
        record=re.search(r'Overall Team Stats\s*\((\d+)-(\d+)',page.text_content())
        if not record or tuple(map(int,record.groups()))!=(wins,losses):raise ValueError('Official basic record mismatch')
    scoring_verified=(points,against)==(sum(g['points'] for g in games),sum(g['against'] for g in games))
    m=dict.fromkeys(['efg','three_share','three_pct','two_pct','orb_pct','drb_pct','turnover_pct','forced_turnover_pct','free_throw_rate','pace','off_efficiency','def_efficiency','estimated_possessions'])
    m.update(win_pct=ratio(wins,len(games)),scoring_margin=(points-against)/len(games) if scoring_verified else None)
    checks=['Official season label and published record','Full regular-plus-postseason ESPN calendar and record']
    if scoring_verified:checks.append('Official/ESPN full-season scoring sums')
    return dict(team_id=spec['id'],season=season,year=year,status='VERIFIED BASIC CONTEXT' if scoring_verified else 'VERIFIED RECORD ONLY',scope='Completed season',games=len(games),wins=wins,losses=losses,through=max(g['date'] for g in games),metrics=m,team={'games':len(games),'points':points if scoring_verified else None},opponents={'games':len(games),'points':against if scoring_verified else None},sources=[url]+urls,validation=checks,missing_reason='Detailed counts excluded: '+reason+('' if scoring_verified else '; official/ESPN scoring totals also disagree, so scoring margin is unavailable.'),date_offsets=[])

def trusted_image(url):
    from urllib.parse import urlparse
    p=urlparse(url or '')
    return p.scheme=='https' and p.hostname in ['a.espncdn.com','a1.espncdn.com','a2.espncdn.com']

def normalize_roster(data,spec,verified):
    if data.get('season',{}).get('year')!=2027 or str(data.get('team',{}).get('id'))!=spec['espn_id']:raise ValueError('Current roster season/team mismatch')
    roster=[];athletes=data['athletes']
    if len({str(p['id']) for p in athletes})!=len(athletes):raise ValueError('Duplicate roster identity')
    for a in athletes:
        name=a['displayName'];url=a.get('headshot',{}).get('href');asset=dict(id='ESPN:'+str(a['id']),name=name,jersey=a.get('jersey'),position=a.get('position',{}).get('abbreviation'),height=a.get('displayHeight'),experience=a.get('experience',{}).get('displayValue'),portrait=url if trusted_image(url) else None,source=BASE+f"teams/{spec['espn_id']}/roster?season=2027",player_url=next((l['href'] for l in a.get('links',[]) if 'playercard' in l.get('rel',[]) and l['href'].startswith('https://www.espn.com/')),None))
        matches=[p for p in verified if p['id']==asset['id'] or canonical_name(p['name'])==canonical_name(name)]
        if len(matches)>1:raise ValueError('Ambiguous roster/statistics join')
        if matches:asset['stats_id']=matches[0]['id'];asset['match_method']='ESPN athlete ID' if matches[0]['id']==asset['id'] else 'Unique exact normalized name within team/season'
        roster.append(asset)
    # Every accepted statistical identity appears, even when its portrait cannot be safely joined.
    for p in verified:
        if not any(a.get('stats_id')==p['id'] for a in roster):roster.append(dict(id='stats:'+p['id'],stats_id=p['id'],name=p['name'],jersey=None,position=None,height=None,experience=None,portrait=None,source=spec['url'],player_url=None,match_method='Unmatched statistical identity; initials fallback'))
    joined=[p['stats_id'] for p in roster if p.get('stats_id')]
    if len(joined)!=len(set(joined)):raise ValueError('Multiple roster identities match one statistical player')
    return roster

def identity_profile(cache,spec,current,cutoff):
    url=BASE+f"teams/{spec['espn_id']}?season=2027";data=cache.json(url)['team']
    if str(data['id'])!=spec['espn_id']:raise ValueError('Team identity mismatch')
    roster_url=BASE+f"teams/{spec['espn_id']}/roster?season=2027";roster=normalize_roster(cache.json(roster_url),spec,current['players'] if current else [])
    logo=next((x['href'] for x in data.get('logos',[]) if trusted_image(x['href'])),None)
    record=dict(wins=current['wins'],losses=current['losses'],through=current['through']) if current else None
    if not record:
        games,_=schedule_panel(cache,spec,2027)
        # A record can be reconstructed exactly from dated results; unlike
        # cumulative player statistics, no subtraction or imputation is needed.
        games=[g for g in games if g['date']<=cutoff]
        if not games:raise ValueError('No completed games before identity cutoff')
        record=dict(wins=sum(g['points']>g['against'] for g in games),losses=sum(g['points']<g['against'] for g in games),through=max(g['date'] for g in games))
    links=data.get('links',[])
    return dict(id=spec['id'],espn_id=spec['espn_id'],name=data['displayName'],nickname=data.get('name'),abbreviation=data.get('abbreviation'),color=data.get('color'),logo=logo,record=record,roster=roster,source=url,roster_source=roster_url,roster_page=next((l['href'] for l in links if 'roster' in l.get('rel',[]) and l['href'].startswith('https://www.espn.com/')),None),season='2026-27',statistics_scope='Verified V3 season' if current else 'No accepted season player counts; V3 one-game fallback remains',status='VERIFIED IDENTITY')

def build(cache,output):
    specs=json.loads((ROOT/'data/intelligence_sources.json').read_text());current=json.loads((ROOT/'data/intelligence.json').read_text());profiles={p['id']:p for p in current['profiles']};identities=[];history=[];gaps=[]
    # Bounded I/O parallelism; each task writes only immutable cache blobs.
    jobs=[('identity',s,None) for s in specs]+[('history',s,y) for s in specs for y in YEARS]
    def execute(job):
        kind,s,year=job
        try:
            if kind=='identity':value=identity_profile(cache,s,profiles.get(s['id']),current['as_of'])
            else:
                try:value=historical_profile(cache,s,year)
                except Exception as e:
                    try:value=basic_context(cache,s,year,str(e))
                    except Exception as basic:raise ValueError(str(e)+'; basic context: '+str(basic)) from e
            return kind,value
        except Exception as e:return 'gap',dict(kind=kind,team_id=s['id'],year=year,season=season_name(year) if year else '2026-27',reason=str(e))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        for kind,value in executor.map(execute,jobs):
            {'identity':identities,'history':history,'gap':gaps}[kind].append(value)
            print(kind,value.get('id',value.get('team_id')),value.get('season'),value.get('reason',''),flush=True)
    if len(identities)<2 or not any(p['id']=='cu' for p in identities) or not history:raise ValueError('Insufficient verified presentation data; accepted file preserved')
    payload=dict(schema_version=1,parser_version=PARSER,as_of=current['as_of'],current_data_sha256=hashlib.sha256((ROOT/'data/intelligence.json').read_bytes()).hexdigest(),identities=identities,history=history,gaps=gaps,sources=sorted(cache.sources.values(),key=lambda s:s['url']))
    text=json.dumps(payload,sort_keys=True,indent=2,allow_nan=False)+'\n';tmp=output.with_suffix('.tmp');tmp.write_text(text);tmp.replace(output);print('ACCEPTED',len(identities),'identities',len(history),'historical seasons',len(gaps),'gaps',hashlib.sha256(text.encode()).hexdigest())
    return payload

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache-dir',type=Path,required=True);p.add_argument('--offline',action='store_true');p.add_argument('--refresh',action='store_true');p.add_argument('--output',type=Path,default=ROOT/'data/scouting.json');a=p.parse_args()
    if a.offline and a.refresh:p.error('--offline and --refresh conflict')
    try:build(Cache(a.cache_dir,a.offline,a.refresh),a.output)
    except Exception as e:print(e,file=sys.stderr);sys.exit(1)
