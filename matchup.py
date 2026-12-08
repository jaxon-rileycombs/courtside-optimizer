"""Transparent scouting-to-objective policy. No fitted matchup or outcome effects."""
import json
from pathlib import Path
from backend import ATTRS

def samples():return json.loads((Path(__file__).parent/'data/matchups.json').read_text())
def metrics(team,other):
    return dict(efg=100*(team['fgm']+.5*team['three_pm'])/team['fga'],
                three_pct=100*team['three_pm']/team['three_pa'] if team['three_pa'] else None,
                three_share=100*team['three_pa']/team['fga'],
                offensive_rebound_pct=100*team['orb']/(team['orb']+other['drb']) if team['orb']+other['drb'] else 0,
                steals_per40=team['steals']*200/team['minutes'])

def scouting_weights(sample):
    """Bounded response to observed pressure, shot mix and offensive rebounding.
    Reference is other opponents in the nine-game CU sample, not a national percentile.
    """
    pool=samples();observed=metrics(sample['opponent_stats'],sample['cu'])
    peers=[metrics(r['opponent_stats'],r['cu']) for r in pool if r['id']!=sample['id']]
    def factor(k):
        reference=sum(v[k] for v in peers)/len(peers)
        return max(.75,min(1.5,observed[k]/reference)) if reference else 1
    weights=dict.fromkeys(ATTRS,1.0)
    weights.update(security=factor('steals_per40'),perimeter=factor('three_share'),rebounding=factor('offensive_rebound_pct'))
    return weights

def weight_evidence(sample):
    obs=metrics(sample['opponent_stats'],sample['cu']);peers=[metrics(r['opponent_stats'],r['cu']) for r in samples() if r['id']!=sample['id']]
    keys={'security':'steals_per40','perimeter':'three_share','rebounding':'offensive_rebound_pct'}
    return [{'Attribute':a.capitalize(),'Observed measure':k.replace('_',' '),'Opponent sample':round(obs[k],3),'Other-opponent mean':round(sum(p[k] for p in peers)/len(peers),3),'Weight':round(scouting_weights(sample)[a],3)} for a,k in keys.items()]
