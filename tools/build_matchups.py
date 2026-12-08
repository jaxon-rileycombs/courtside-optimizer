"""Build opponent scouting samples from the same official, reconciled game snapshots."""
import argparse,io,json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def build(cache_dir):
    audits=json.loads((ROOT/'data/cu_game_audit.json').read_text())
    season=pd.read_html(io.StringIO((cache_dir/'season.html').read_text()))[2]
    records=[]
    for a in audits:
        if a['status']!='VERIFIED':continue
        tables=pd.read_html(io.StringIO((cache_dir/f'game_{a["game_id"]}.html').read_text()))
        boxes=[t for t in tables if 'Player' in t and 'gs' in t and 'pts' in t]
        summary=tables[0]
        if len(boxes)!=2:raise ValueError('Expected two team box scores')
        teams=[]
        for index,b in enumerate(boxes):
            total=b[b['#'].astype(str)=='Totals'].iloc[0]
            name=str(summary.iloc[index]['Team'])
            def pair(k):return [int(x.strip()) for x in str(total[k]).split('-')]
            fg=pair('fg');three=pair('3pt');ft=pair('ft');reb=pair('orb-drb')
            data=dict(name=name,minutes=int(total['min']),points=int(total['pts']),fgm=fg[0],fga=fg[1],three_pm=three[0],three_pa=three[1],ftm=ft[0],fta=ft[1],orb=reb[0],drb=reb[1],assists=int(total['a']),turnovers=int(total['to']),steals=int(total['stl']),blocks=int(total['blk']))
            if data['points']!=2*fg[0]+three[0]+ft[0] or data['points']!=int(summary.iloc[index]['Total']):raise ValueError('Scoring mismatch')
            teams.append(data)
        cu=next(t for t in teams if t['name']=='Colorado');opp=next(t for t in teams if t['name']!='Colorado')
        relevant=season[season.Opponent.astype(str).str.replace('vs ','',regex=False).str.replace('at ','',regex=False)==opp['name']]
        if len(relevant)!=1:raise ValueError('Cannot match game date '+opp['name'])
        records.append(dict(id=a['game_id'],opponent=opp['name'],date=pd.to_datetime(relevant.iloc[0].Date,format='%m/%d/%y').strftime('%Y-%m-%d'),games=1,scope='One official game against Colorado; not opponent season statistics',source=a['source'],cu=cu,opponent_stats=opp))
    meta=json.loads((ROOT/'data/cu_provenance.json').read_text())
    for k in ['points','fgm','fga','three_pm','three_pa','ftm','fta','assists','steals','blocks']:
        if sum(r['cu'][k] for r in records)!=meta['season_totals'][k]['published']:raise ValueError('Game-to-season mismatch: '+k)
    (ROOT/'data/matchups.json').write_text(json.dumps(records,indent=2)+'\n')
    print(f'{len(records)} matchup samples reconciled to official CU season totals')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache-dir',type=Path,required=True);build(p.parse_args().cache_dir)
