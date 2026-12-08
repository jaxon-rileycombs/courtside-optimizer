"""Reproduce V4 preservation checks and one actual unchanged V3 decision."""
import hashlib,json
from pathlib import Path
from backend import check_plan
from decision import data_version
from workstation import initial_inputs,solve
from scouting import scouting_catalog
ROOT=Path(__file__).parent
def verify():
    frozen=json.loads((ROOT/'tests/fixtures/v3_preserved_manifest.json').read_text())
    preserved={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected for name,expected in frozen.items()}
    if not all(preserved.values()):raise ValueError('V3 protected files changed')
    prior=json.loads((ROOT/'v3_results.json').read_text())['records']['v3-csu']
    inputs=initial_inputs()
    if inputs!=prior['inputs'] or data_version()!=prior['data_version']:raise ValueError('V3 model inputs/data identity changed')
    current=solve(inputs,'V4 final regression baseline');result=current['result']
    if result['status']!='OPTIMAL' or abs(result['objective']-prior['result']['objective'])>1e-6:raise ValueError('V3 baseline regression')
    check_plan(inputs['players'],inputs['config'],result)
    data=scouting_catalog();payload=dict(product='V4 final opponent scouting',optimization_model='Unchanged V3',preserved_files=preserved,optimization_data_version=data_version(),scouting_sha256=hashlib.sha256((ROOT/'data/scouting.json').read_bytes()).hexdigest(),identities=len(data['identities']),roster_identities=sum(len(t['roster']) for t in data['identities']),portrait_urls=sum(bool(p['portrait']) for t in data['identities'] for p in t['roster']),historical_team_seasons=len(data['history']),full_advanced_team_seasons=sum(s['metrics']['pace'] is not None for s in data['history']),historical_gaps=data['gaps'],current_baseline=current)
    (ROOT/'v4_verification.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    print('Verified V3 preservation; V4 baseline objective',result['objective'],'with',result['entrants'],'entries')
    return payload
if __name__=='__main__':verify()
