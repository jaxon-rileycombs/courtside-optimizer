"""V4 presentation catalog. Historical information never enters model coefficients."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).parent/'data'

def presentation_version():
    path=ROOT/'scouting.json'
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16] if path.exists() else 'no-scouting'

def scouting_catalog():
    try:
        data=json.loads((ROOT/'scouting.json').read_text())
        if data['schema_version']!=1:return None
        if data['current_data_sha256']!=hashlib.sha256((ROOT/'intelligence.json').read_bytes()).hexdigest():return None
        for r in data['history']:
            if r['year'] not in range(2022,2027) or r['scope']!='Completed season':return None
            if r['wins']+r['losses']!=r['games'] or not 0<=r['metrics']['win_pct']<=100:return None
        specs=json.loads((ROOT/'intelligence_sources.json').read_text())
        data['teams']={p['id']:p for p in data['identities']}
        data['matchup_team_ids']={s.get('legacy_id','season:'+s['id']):s['id'] for s in specs}
        return data
    except (OSError,ValueError,KeyError,TypeError):return None
